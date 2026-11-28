#!/usr/bin/env python3
"""CNF encoder: does <2,m,p> have a rank-r decomposition over F2 (with structure constraints)?
Variables U[s][i][j], V[s][j][k], W[s][i][k].
Brent equations: for all i,j,j2,k,k2,i2:  XOR_s U[s][i][j] V[s][j2][k] W[s][i2][k2] = [i=i2][j=j2][k=k2]
Options:
  --lex      : terms strictly increasing lexicographically (sound: a minimal decomposition has distinct terms)
  --nz       : all factors nonzero (sound for minimal decompositions)
  --gform    : add redundant 'G-columns in ker V' constraints (implied by Brent eqs) -- not implemented in v1
"""
import sys, itertools, argparse
from pysat.formula import IDPool, CNF
from pysat.card import CardEnc, EncType

class Enc:
    def __init__(s):
        s.pool = IDPool(); s.cnf = CNF()
    def v(s, *k): return s.pool.id(k)
    def add(s, c): s.cnf.append(c)
    def AND(s, lits):
        y = s.pool.id(('and',) + tuple(lits))
        for l in lits: s.add([-y, l])
        s.add([y] + [-l for l in lits])
        return y
    def XOR2(s, a, b):
        y = s.pool.id(('xor', a, b))
        s.add([-y, a, b]); s.add([-y, -a, -b]); s.add([y, -a, b]); s.add([y, a, -b])
        return y
    def XOR_eq(s, lits, rhs, chunk=4):
        # direct encoding of xor over small chunks, chained
        lits = list(lits)
        while len(lits) > chunk:
            head, lits = lits[:chunk-1], lits[chunk-1:]
            y = s.pool.id(('xc', len(s.cnf.clauses)))
            s.xor_direct(head + [y], 0)   # y = xor(head)
            lits = [y] + lits
        s.xor_direct(lits, rhs)
    def xor_direct(s, lits, rhs):
        n = len(lits)
        for signs in itertools.product([0, 1], repeat=n):
            # forbid assignments with parity != rhs: assignment x_i = signs[i]
            if sum(signs) % 2 != rhs:
                s.add([(-l if b else l) for l, b in zip(lits, signs)])
    def lex_less(s, A, B):
        """strict lexicographic A < B for bit lists (msb first)"""
        n = len(A)
        eq = None  # literal 'prefix equal so far'
        cl = []    # disjunction: exists position t: prefix equal and A_t=0,B_t=1
        prev = None
        for t in range(n):
            a, b = A[t], B[t]
            lt = s.pool.id(('lt', a, b, t, prev))
            # lt -> prev & ~a & b
            s.add([-lt, -a]); s.add([-lt, b])
            if prev is not None: s.add([-lt, prev])
            cl.append(lt)
            # e_t = prev & (a == b)
            e = s.pool.id(('eqp', a, b, t, prev))
            s.add([-e, -a, b]); s.add([-e, a, -b])
            if prev is not None: s.add([-e, prev])
            # completeness: prev & a==b -> e   (needed so later lt can fire)
            base = [] if prev is None else [-prev]
            s.add(base + [a, b, e]); s.add(base + [-a, -b, e])
            prev = e
        s.add(cl)

def build(m, p, r, lex=True, nz=True):
    E = Enc()
    U = [[[E.v('U', s_, i, j) for j in range(m)] for i in range(2)] for s_ in range(r)]
    V = [[[E.v('V', s_, j, k) for k in range(p)] for j in range(m)] for s_ in range(r)]
    W = [[[E.v('W', s_, i, k) for k in range(p)] for i in range(2)] for s_ in range(r)]
    flat = lambda M: [x for row in M for x in row]
    if nz:
        for s_ in range(r):
            E.add(flat(U[s_])); E.add(flat(V[s_])); E.add(flat(W[s_]))
    for i, j, j2, k, k2, i2 in itertools.product(range(2), range(m), range(m), range(p), range(p), range(2)):
        prods = [E.AND([U[s_][i][j], V[s_][j2][k], W[s_][i2][k2]]) for s_ in range(r)]
        E.XOR_eq(prods, int(i == i2 and j == j2 and k == k2))
    if lex:
        key = lambda s_: flat(U[s_]) + flat(W[s_]) + flat(V[s_])
        for s_ in range(r - 1):
            E.lex_less(key(s_), key(s_ + 1))
    return E, U, V, W

if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('m', type=int); ap.add_argument('p', type=int); ap.add_argument('r', type=int)
    ap.add_argument('out'); ap.add_argument('--nolex', action='store_true')
    a = ap.parse_args()
    E, *_ = build(a.m, a.p, a.r, lex=not a.nolex)
    E.cnf.to_file(a.out)
    print('vars', E.pool.top, 'clauses', len(E.cnf.clauses))
