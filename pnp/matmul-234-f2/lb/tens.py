"""Basic utilities for <2,m,p> matrix multiplication schemes over F2.
Convention (same as flipgraph.cpp with N=2, M=m, P=p):
  T = sum_{i<2, j<m, k<p} a_{ij} b_{jk} c_{ki}
  term = (u, v, w) bitmasks; u bit i*m+j, v bit j*p+k, w bit k*2+i.
We write U[i][j], V[j][k], W[i][k] (W transposed from the c_{ki} indexing).
"""
import itertools

def U_of(u, m):  # 2 x m
    return [[(u >> (i*m+j)) & 1 for j in range(m)] for i in range(2)]
def V_of(v, m, p):
    return [[(v >> (j*p+k)) & 1 for k in range(p)] for j in range(m)]
def W_of(w, p):  # 2 x p, W[i][k] = coefficient of c_{ki}
    return [[(w >> (k*2+i)) & 1 for k in range(p)] for i in range(2)]

def verify(S, m, p):
    n = 2
    for i, j, j2, k, k2, i2 in itertools.product(range(n), range(m), range(m), range(p), range(p), range(n)):
        s = 0
        for (u, v, w) in S:
            s ^= (u >> (i*m+j)) & (v >> (j2*p+k)) & (w >> (k2*2+i2)) & 1
        if s != int(j == j2 and k == k2 and i == i2):
            return False
    return True

def rank2(rows):
    """rank over F2 of list of int bitmasks"""
    basis = []
    for r in rows:
        for b in basis:
            r = min(r, r ^ b)
        if r:
            basis.append(r)
    return len(basis)

def vec_bits(bits):
    x = 0
    for t, b in enumerate(bits):
        if b: x |= 1 << t
    return x

def gvec(u, w, m, p):
    """pi(U (x) W) in quotient of (A(x)C) by image R of B-flattening:
    (u1(x)w2, u2(x)w1, u1(x)w1 + u2(x)w2), u_i = row i of U, w_i = row i of W."""
    U = U_of(u, m); W = W_of(w, p)
    out = []
    for (a, b) in [(0, 1), (1, 0)]:
        out += [U[a][j] & W[b][k] for j in range(m) for k in range(p)]
    out += [(U[0][j] & W[0][k]) ^ (U[1][j] & W[1][k]) for j in range(m) for k in range(p)]
    return vec_bits(out)

def mrank(M):  # rank of 2xL matrix rows
    a, b = M
    if not any(a) and not any(b): return 0
    if not any(a) or not any(b) or a == b: return 1
    return 2

def direction(M):
    """for rank-1 2xL matrix return row-direction a in {1,2,3} (bit0=row0, bit1=row1)"""
    a = (1 if any(M[0]) else 0) | (2 if any(M[1]) else 0)
    return a

def profile(S, m, p):
    nU = {1: 0, 2: 0, 3: 0, 'R': 0}; nW = {1: 0, 2: 0, 3: 0, 'R': 0}
    for (u, v, w) in S:
        U = U_of(u, m); W = W_of(w, p)
        nU['R' if mrank(U) == 2 else direction(U)] += 1
        nW['R' if mrank(W) == 2 else direction(W)] += 1
    return nU, nW

def read_scheme(path):
    S = []
    for line in open(path):
        t = line.split()
        if len(t) == 3 and all(all(c in '0123456789abcdef' for c in x) for x in t):
            S.append(tuple(int(x, 16) for x in t))
    return S
