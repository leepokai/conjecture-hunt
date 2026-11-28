// Flip-graph random walk (Kauers & Moosbauer 2022) for matrix multiplication
// schemes over F2.  Format <N,M,P>: C(NxP) = A(NxM) * B(MxP).
// Tensor: T = sum_{i<N,j<M,k<P} a_{ij} (x) b_{jk} (x) c_{ki}  (c indexed k,i).
// A scheme of rank r is r triples (u,v,w) of bitmasks with sum u(x)v(x)w = T.
//
// Moves (all preserve the tensor exactly):
//   flip:   u(x)v(x)w + u(x)v'(x)w'  ->  u(x)(v+v')(x)w + u(x)v'(x)(w+w')
//           (and the analogous moves for shared v or shared w)
//   reduce: if two terms share two factors, merge them (rank drops by 1);
//           terms with a zero factor are deleted.
//   plus:   when stuck, split a term (rank +1) to escape plateaus.
// Usage: ./flipgraph N M P target_rank seconds seed [plateau_limit]
// Writes any scheme of rank <= target to stdout after independent verification.
#include <cstdio>
#include <cstdlib>
#include <cstdint>
#include <vector>
#include <random>
#include <chrono>
#include <algorithm>
using namespace std;
typedef uint32_t u32;
int N, M, P;
struct Term { u32 f[3]; };

static inline int bitA(int i, int j) { return i * M + j; }
static inline int bitB(int j, int k) { return j * P + k; }
static inline int bitC(int k, int i) { return k * N + i; }

// verify: expand sum of rank-one tensors and compare with T
bool verify(const vector<Term>& S) {
    int na = N * M, nb = M * P, nc = P * N;
    vector<uint8_t> T((size_t)na * nb * nc, 0);
    for (auto& t : S)
        for (int a = 0; a < na; a++) if (t.f[0] >> a & 1)
            for (int b = 0; b < nb; b++) if (t.f[1] >> b & 1)
                for (int c = 0; c < nc; c++) if (t.f[2] >> c & 1)
                    T[((size_t)a * nb + b) * nc + c] ^= 1;
    for (int a = 0; a < na; a++) for (int b = 0; b < nb; b++) for (int c = 0; c < nc; c++) {
        int i = a / M, j = a % M, j2 = b / P, k = b % P, k2 = c / N, i2 = c % N;
        uint8_t want = (j == j2 && k == k2 && i == i2);
        if (T[((size_t)a * nb + b) * nc + c] != want) return false;
    }
    return true;
}

mt19937_64 rng;

// repeatedly apply reductions; returns true if rank dropped
bool reduce(vector<Term>& S) {
    bool any = false;
    bool changed = true;
    while (changed) {
        changed = false;
        for (size_t i = 0; i < S.size() && !changed; i++) {
            if (!S[i].f[0] || !S[i].f[1] || !S[i].f[2]) { S[i] = S.back(); S.pop_back(); changed = any = true; break; }
            for (size_t j = i + 1; j < S.size() && !changed; j++) {
                for (int x = 0; x < 3; x++) {
                    int y = (x + 1) % 3, z = (x + 2) % 3;
                    if (S[i].f[y] == S[j].f[y] && S[i].f[z] == S[j].f[z]) {
                        S[i].f[x] ^= S[j].f[x];
                        S[j] = S.back(); S.pop_back();
                        changed = any = true; break;
                    }
                }
            }
        }
    }
    return any;
}

int main(int argc, char** argv) {
    if (argc < 7) { fprintf(stderr, "usage: N M P target seconds seed [plateau]\n"); return 1; }
    N = atoi(argv[1]); M = atoi(argv[2]); P = atoi(argv[3]);
    int target = atoi(argv[4]); double secs = atof(argv[5]); rng.seed(atoll(argv[6]));
    long long plateau = argc > 7 ? atoll(argv[7]) : 2000000;
    // standard algorithm: N*M*P terms
    vector<Term> S;
    for (int i = 0; i < N; i++) for (int j = 0; j < M; j++) for (int k = 0; k < P; k++)
        S.push_back({{1u << bitA(i, j), 1u << bitB(j, k), 1u << bitC(k, i)}});
    if (!verify(S)) { fprintf(stderr, "bad init\n"); return 1; }
    int best = S.size();
    vector<Term> bestS = S;
    auto t0 = chrono::steady_clock::now();
    long long steps = 0, sinceImprove = 0;
    int floorRank = S.size();  // rank we are currently trying to beat
    vector<int> cand; cand.reserve(64);
    while (true) {
        if ((steps & 0xFFFF) == 0) {
            double el = chrono::duration<double>(chrono::steady_clock::now() - t0).count();
            if (el > secs) break;
        }
        steps++; sinceImprove++;
        int r = S.size();
        int i = rng() % r, x = rng() % 3;
        cand.clear();
        for (int j = 0; j < r; j++) if (j != i && S[j].f[x] == S[i].f[x]) cand.push_back(j);
        if (cand.empty()) continue;
        int j = cand[rng() % cand.size()];
        int y = (x + 1) % 3, z = (x + 2) % 3;
        if (rng() & 1) swap(y, z);
        // u v w + u v' w' -> u (v+v') w + u v' (w+w')
        S[i].f[y] ^= S[j].f[y];
        S[j].f[z] ^= S[i].f[z];
        if (!S[i].f[y] || !S[j].f[z] || true) {
            if (reduce(S)) {
                if ((int)S.size() < best) {
                    best = S.size(); bestS = S;
                    double el = chrono::duration<double>(chrono::steady_clock::now() - t0).count();
                    fprintf(stderr, "[%.1fs] rank %d (steps %lld) verified=%d\n", el, best, steps, (int)verify(S));
                    if (best <= target) break;
                }
                sinceImprove = 0;
            }
        }
        if (sinceImprove > plateau) {
            // restart from best scheme with a "plus" move: split a random term
            if ((int)S.size() > best + 1 || (rng() % 8) == 0) S = bestS;
            int a = rng() % S.size();
            Term t = S[a];
            u32 mask = t.f[0];
            // split u = u1 + u2 with u1 random nonzero != u
            int na = N * M;
            u32 u1;
            do { u1 = rng() & ((1u << na) - 1); } while (u1 == 0 || u1 == mask);
            S[a].f[0] = u1;
            S.push_back({{u1 ^ mask, t.f[1], t.f[2]}});
            sinceImprove = 0;
        }
    }
    double el = chrono::duration<double>(chrono::steady_clock::now() - t0).count();
    bool ok = verify(bestS);
    printf("format <%d,%d,%d> best_rank %d verified %d steps %lld time %.1fs\n", N, M, P, best, (int)ok, steps, el);
    for (auto& t : bestS) printf("%x %x %x\n", t.f[0], t.f[1], t.f[2]);
    return 0;
}
