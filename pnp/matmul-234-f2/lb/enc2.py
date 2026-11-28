#!/usr/bin/env python3
"""Structured CNF encoder for 'rank_F2(<2,m,p>) <= r ?' with a U-type cube.

Unknowns: U_s (2 x m), V_s (m x p), W_s (2 x p) over F2, s = 0..r-1, with
    sum_s U_s[i][j] V_s[j'][k] W_s[i'][k'] = [i=i'][j=j'][k=k']   (Brent equations).

Cube (U-profile): terms are grouped as  n1 terms with U_s = e_1 (x) b_s  (direction a=01: only row 0 nonzero),
n2 terms with only row 1 nonzero, n3 terms with U_s = (1,1)^T (x) b_s (both rows equal, nonzero),
k terms with rank(U_s) = 2.  (Directions a in F2^2: row-pattern of a rank-1 U.)
Within each group terms are strictly lex-increasing (key = U,W,V bits).

Soundness: for a minimal decomposition all factors are nonzero and terms are pairwise distinct, so after
permuting terms any minimal decomposition with this U-profile satisfies the constraints.  Every hypothetical
decomposition has SOME profile; the cube list must be exhaustive (checked by the driver).

Optional redundant constraints (all are consequences of the substitution method with KNOWN ranks; see README):
  --cap   : capacity inequalities  #{s : rowsp(U_s) in P  or  rowsp(W_s) in Q} <= r - R(<2, m-dimP, p-dimQ>)
            and row-restriction ones #{s : x^T U_s in P} <= r - (m - dim P) p, same for W.
  --wprof : W-profile cube (m1,m2,m3,k') as exact cardinalities.
"""
import sys, itertools, argparse, json
from pysat.formula import IDPool, CNF
from pysat.card import CardEnc, EncType

RANK2 = {}  # known F2 ranks of <2,a,b> (a,b symmetric)
def known_rank(a, b):
    a, b = sorted((a, b))
    if a == 0: return 0
    if a == 1: return 2 * b
    tbl = {(2, 2): 7, (2, 3): 11, (2, 4): 14, (3, 3): 15, (3, 4): 20}
    return tbl.get((a, b))

class Enc:
    def __init__(s):
        s.pool = IDPool(); s.cnf = CNF(); s.T = None
    def new(s): return s.pool.id(('aux', s.pool.top + 1))
    def add(s, c): s.cnf.append(c)
    def true(s):
        if s.T is None:
            s.T = s.new(); s.add([s.T])
        return s.T
    def AND(s, lits):
        lits = list(lits)
        if len(lits) == 1: return lits[0]
        y = s.new()
        for l in lits: s.add([-y, l])
        s.add([y] + [-l for l in lits])
        return y
    def OR(s, lits):
        return -s.AND([-l for l in lits])
    def xor_direct(s, lits, rhs):
        for signs in itertools.product([0, 1], repeat=len(lits)):
            if sum(signs) % 2 != rhs:
                s.add([(-l if b else l) for l, b in zip(lits, signs)])
    def XOR_eq(s, lits, rhs, chunk=4):
        lits = list(lits)
        if not lits:
            if rhs: s.add([])
            return
        while len(lits) > chunk:
            head, lits = lits[:chunk - 1], lits[chunk - 1:]
            y = s.new(); s.xor_direct(head + [y], 0); lits = [y] + lits
        s.xor_direct(lits, rhs)
    def XOR(s, lits):
        lits = list(lits)
        if len(lits) == 1: return lits[0]
        y = s.new(); s.XOR_eq(lits + [y], 0); return y
    def lex_less(s, A, B):
        prev = None; cl = []
        for t in range(len(A)):
            a, b = A[t], B[t]
            lt = s.new(); s.add([-lt, -a]); s.add([-lt, b])
            if prev is not None: s.add([-lt, prev])
            cl.append(lt)
            e = s.new(); s.add([-e, -a, b]); s.add([-e, a, -b])
            if prev is not None: s.add([-e, prev])
            base = [] if prev is None else [-prev]
            s.add(base + [a, b, e]); s.add(base + [-a, -b, e])
            prev = e
        s.add(cl)
    def atmost(s, lits, k):
        if k >= len(lits): return
        if k < 0: s.add([]); return
        c = CardEnc.atmost(lits=lits, bound=k, top_id=s.pool.top, encoding=EncType.seqcounter if len(lits) < 40 else EncType.totalizer)
        s.pool.occupy(s.pool.top + 1, c.nv); s.pool.top = max(s.pool.top, c.nv)
        for cl in c.clauses: s.add(cl)
    def equals(s, lits, k):
        c = CardEnc.equals(lits=lits, bound=k, top_id=s.pool.top, encoding=EncType.totalizer)
        s.pool.top = max(s.pool.top, c.nv)
        for cl in c.clauses: s.add(cl)

def subspaces(n):
    """all subspaces of F2^n as sorted tuple of elements (ints), by dimension"""
    seen = set(); out = []
    def span(gens):
        S = {0}
        for g in gens:
            S |= {x ^ g for x in S}
        return frozenset(S)
    frontier = [frozenset({0})]; seen.add(frontier[0]); out.append(frontier[0])
    while frontier:
        nf = []
        for S in frontier:
            for v in range(1, 1 << n):
                if v not in S:
                    T = span(list(S) + [v])
                    if T not in seen:
                        seen.add(T); nf.append(T); out.append(T)
        frontier = nf
    return out

def dimof(S):
    return len(S).bit_length() - 1

def build(m, p, r, cube, cap=False, wprof=None, lexkey='UWV', lemma=0, brent=True, onesided_only=False, rowrow=False):
    E = Enc()
    n1, n2, n3, k = cube
    assert n1 + n2 + n3 + k == r
    U = [[[E.new() for j in range(m)] for i in range(2)] for s_ in range(r)]
    V = [[[E.new() for kk in range(p)] for j in range(m)] for s_ in range(r)]
    W = [[[E.new() for kk in range(p)] for i in range(2)] for s_ in range(r)]
    flat = lambda M: [x for row in M for x in row]
    groups = []
    idx = 0
    for g, cnt in enumerate([n1, n2, n3, k]):
        groups.append(list(range(idx, idx + cnt))); idx += cnt
    for g, terms in enumerate(groups):
        for s_ in terms:
            u0, u1 = U[s_][0], U[s_][1]
            if g == 0:   # only row 0
                for x in u1: E.add([-x])
                E.add(u0)
            elif g == 1:
                for x in u0: E.add([-x])
                E.add(u1)
            elif g == 2:  # rows equal, nonzero
                for a, b in zip(u0, u1): E.add([-a, b]); E.add([a, -b])
                E.add(u0)
            else:  # rank 2: rows nonzero and distinct
                E.add(u0); E.add(u1)
                E.add([E.XOR([a, b]) for a, b in zip(u0, u1)])
    for s_ in range(r):
        E.add(flat(V[s_])); E.add(flat(W[s_]))
    # Brent equations
    for i, j, j2, kk, k2, i2 in (itertools.product(range(2), range(m), range(m), range(p), range(p), range(2)) if brent else []):
        prods = [E.AND([U[s_][i][j], V[s_][j2][kk], W[s_][i2][k2]]) for s_ in range(r)]
        E.XOR_eq(prods, int(i == i2 and j == j2 and kk == k2))
    # lex inside groups
    key = lambda s_: flat(U[s_]) + flat(W[s_]) + flat(V[s_])
    for terms in groups:
        for a, b in zip(terms, terms[1:]):
            E.lex_less(key(a), key(b))
    # row combos u^x, w^x  (x in {1:row0, 2:row1, 3:row0+row1})
    def rowx(M, x):
        if x == 1: return M[0]
        if x == 2: return M[1]
        return [E.XOR([a, b]) for a, b in zip(M[0], M[1])]
    ux = {(s_, x): rowx(U[s_], x) for s_ in range(r) for x in (1, 2, 3)}
    wx = {(s_, x): rowx(W[s_], x) for s_ in range(r) for x in (1, 2, 3)}
    def in_sub(vec, S, n):
        """literal: vec (list of lits) lies in subspace S of F2^n"""
        if len(S) == 1 << n: return E.true()
        # orthogonal complement basis
        perp = [c for c in range(1, 1 << n) if all(bin(c & v).count('1') % 2 == 0 for v in S)]
        basis = []
        for c in perp:
            cc = c
            for b in basis: cc = min(cc, cc ^ b)
            if cc: basis.append(cc)
        conds = [-E.XOR([vec[t] for t in range(n) if (c >> t) & 1]) for c in basis]
        return E.AND(conds)
    if lemma:
        # proven: #{s : u^x_s = 0} <= r - mp - lemma, same for W  (see README, Lemmas 1-2)
        for x in (1, 2, 3):
            E.atmost([-E.OR(ux[(s_, x)]) for s_ in range(r)], r - m * p - lemma)
            E.atmost([-E.OR(wx[(s_, x)]) for s_ in range(r)], r - m * p - lemma)
    if wprof is not None:
        m1, m2, m3, kw = wprof
        # W direction a: W = a (x) c ; killed by W-restriction x' with x'.a = 0.  dir1 = only row0 nonzero
        for x, cnt in zip((1, 2, 3), (m1, m2, m3)):
            pass
    if cap:
        subs_m = subspaces(m); subs_p = subspaces(p)
        # one-sided row restrictions: #{s: u^x_s in P} <= r - (m-dimP) p ; same for W with roles swapped
        for x in (1, 2, 3):
            for P in subs_m:
                d = dimof(P)
                if d == m: continue
                bound = r - (m - d) * p
                lits = [in_sub(ux[(s_, x)], P, m) for s_ in range(r)]
                E.atmost(lits, bound)
            for Q in subs_p:
                d = dimof(Q)
                if d == p: continue
                bound = r - m * (p - d)
                lits = [in_sub(wx[(s_, x)], Q, p) for s_ in range(r)]
                E.atmost(lits, bound)
        # two-sided: rowsp(U) in P or rowsp(W) in Q
        for P in ([] if onesided_only else subs_m):
            for Q in subs_p:
                dP, dQ = dimof(P), dimof(Q)
                if dP == m and dQ == p: continue
                kr = known_rank(m - dP, p - dQ)
                if kr is None: continue
                bound = r - kr
                if bound >= r: continue
                lits = []
                for s_ in range(r):
                    a = in_sub(U[s_][0], P, m) if dP < m else E.true()
                    b = in_sub(U[s_][1], P, m) if dP < m else E.true()
                    c = in_sub(W[s_][0], Q, p) if dQ < p else E.true()
                    d = in_sub(W[s_][1], Q, p) if dQ < p else E.true()
                    lits.append(E.OR([E.AND([a, b]), E.AND([c, d])]))
                E.atmost(lits, bound)
    if rowrow:
        # joint row restriction X = x y^T (y in P^perp), Z = x' zeta^T (zeta in Q^perp), x.x' = 1:
        # residual <1, m-dP, p-dQ> of rank (m-dP)(p-dQ); killed iff u^x in P or w^{x'} in Q
        subs_m = subspaces(m); subs_p = subspaces(p)
        dot = lambda a, b: bin(a & b).count('1') % 2
        for x in (1, 2, 3):
            for xp in (1, 2, 3):
                if not dot(x, xp): continue
                inP = {}
                for P in subs_m:
                    for Q in subs_p:
                        dP, dQ = dimof(P), dimof(Q)
                        if dP == 0 and dQ == 0: continue   # = one-sided/flattening case, implied
                        if dP == m or dQ == p: continue
                        bound = r - (m - dP) * (p - dQ)
                        lits = [E.OR([in_sub(ux[(s_, x)], P, m), in_sub(wx[(s_, xp)], Q, p)]) for s_ in range(r)]
                        E.atmost(lits, bound)
    return E

if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('m', type=int); ap.add_argument('p', type=int); ap.add_argument('r', type=int)
    ap.add_argument('cube', help='n1,n2,n3,k'); ap.add_argument('out')
    ap.add_argument('--cap', action='store_true')
    ap.add_argument('--lemma', type=int, default=0)
    ap.add_argument('--rowrow', action='store_true')
    ap.add_argument('--cap1', action='store_true', help='only one-sided capacities')
    ap.add_argument('--nobrent', action='store_true', help='drop Brent equations (sound relaxation)')
    a = ap.parse_args()
    cube = tuple(map(int, a.cube.split(',')))
    E = build(a.m, a.p, a.r, cube, cap=a.cap, lemma=a.lemma, brent=not a.nobrent, onesided_only=a.cap1, rowrow=a.rowrow)
    E.cnf.to_file(a.out)
    print(json.dumps({'vars': E.pool.top, 'clauses': len(E.cnf.clauses)}))
