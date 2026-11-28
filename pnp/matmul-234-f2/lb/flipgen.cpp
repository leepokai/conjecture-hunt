// Generic flip-graph search for a tensor given by an initial decomposition, over F2,
// with the first factor taken modulo a fixed form U0 (restriction of the tensor to ker U0).
// usage: flipgen scheme.txt U0hex target seconds seed plateau
// scheme lines: "u v w" hex.  Target tensor = expansion of the canonicalized initial scheme.
#include <cstdio>
#include <cstdlib>
#include <cstdint>
#include <vector>
#include <random>
#include <chrono>
#include <set>
#include <tuple>
#include <cstring>
using namespace std;
typedef uint32_t u32;
struct Term { u32 f[3]; };
u32 U0, piv;
int NA = 8, NB = 16, NC = 8;
u32 canon(u32 u) { return (u >> piv & 1) ? (u ^ U0) : u; }
vector<uint8_t> expand(const vector<Term>& S) {
    vector<uint8_t> T((size_t)NA * NB * NC, 0);
    for (auto& t : S)
        for (int a = 0; a < NA; a++) if (t.f[0] >> a & 1)
            for (int b = 0; b < NB; b++) if (t.f[1] >> b & 1)
                for (int c = 0; c < NC; c++) if (t.f[2] >> c & 1)
                    T[((size_t)a * NB + b) * NC + c] ^= 1;
    return T;
}
mt19937_64 rng;
bool reduce(vector<Term>& S) {
    bool any = false, changed = true;
    while (changed) {
        changed = false;
        for (size_t i = 0; i < S.size() && !changed; i++) {
            if (!S[i].f[0] || !S[i].f[1] || !S[i].f[2]) { S[i] = S.back(); S.pop_back(); changed = any = true; break; }
            for (size_t j = i + 1; j < S.size() && !changed; j++)
                for (int x = 0; x < 3; x++) {
                    int y = (x + 1) % 3, z = (x + 2) % 3;
                    if (S[i].f[y] == S[j].f[y] && S[i].f[z] == S[j].f[z]) {
                        S[i].f[x] ^= S[j].f[x]; S[j] = S.back(); S.pop_back(); changed = any = true; break;
                    }
                }
        }
    }
    return any;
}
int main(int argc, char** argv) {
    if (argc < 7) { fprintf(stderr, "usage\n"); return 1; }
    FILE* fp = fopen(argv[1], "r"); U0 = strtoul(argv[2], 0, 16); piv = __builtin_ctz(U0);
    int target = atoi(argv[3]); double secs = atof(argv[4]); rng.seed(atoll(argv[5])); long long plateau = atoll(argv[6]);
    vector<Term> S; char l[256];
    while (fgets(l, sizeof l, fp)) { unsigned a, b, c; if (sscanf(l, "%x %x %x", &a, &b, &c) == 3 && strlen(l) < 40) S.push_back({{canon(a), b, c}}); }
    reduce(S);
    auto T = expand(S);
    fprintf(stderr, "initial rank %zu\n", S.size());
    int best = S.size(); vector<Term> bestS = S;
    auto t0 = chrono::steady_clock::now(); long long steps = 0, since = 0;
    vector<int> cand;
    while (true) {
        if ((steps & 0xFFFF) == 0 && chrono::duration<double>(chrono::steady_clock::now() - t0).count() > secs) break;
        steps++; since++;
        int r = S.size(), i = rng() % r, x = rng() % 3;
        cand.clear();
        for (int j = 0; j < r; j++) if (j != i && S[j].f[x] == S[i].f[x]) cand.push_back(j);
        if (cand.empty()) continue;
        int j = cand[rng() % cand.size()];
        int y = (x + 1) % 3, z = (x + 2) % 3; if (rng() & 1) swap(y, z);
        S[i].f[y] ^= S[j].f[y]; S[j].f[z] ^= S[i].f[z];
        if (reduce(S)) {
            if ((int)S.size() < best) {
                best = S.size(); bestS = S;
                fprintf(stderr, "[%.1fs] rank %d ok=%d\n", chrono::duration<double>(chrono::steady_clock::now() - t0).count(), best, (int)(expand(S) == T));
                if (best <= target) break;
            }
            since = 0;
        }
        if (since > plateau) {
            if ((int)S.size() > best + 1 || rng() % 8 == 0) S = bestS;
            int a = rng() % S.size(); Term t = S[a]; u32 u1;
            do { u1 = canon(rng() & 0xFF); } while (u1 == 0 || u1 == t.f[0]);
            S[a].f[0] = u1; S.push_back({{u1 ^ t.f[0], t.f[1], t.f[2]}}); since = 0;
        }
    }
    printf("best %d verified %d steps %lld\n", best, (int)(expand(bestS) == T), steps);
    for (auto& t : bestS) printf("%x %x %x\n", t.f[0], t.f[1], t.f[2]);
}
