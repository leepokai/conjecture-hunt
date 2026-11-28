"""Soundness test: plug an explicit valid scheme into the enc2 CNF (with all redundant constraints)
as unit clauses; the result must be SAT.  usage: unit_test.py m p scheme.txt out.cnf [--cap] [--lemma L]"""
import sys, argparse
from tens import *
import enc2
ap = argparse.ArgumentParser(); ap.add_argument('m', type=int); ap.add_argument('p', type=int)
ap.add_argument('scheme'); ap.add_argument('out'); ap.add_argument('--cap', action='store_true'); ap.add_argument('--lemma', type=int, default=0)
a = ap.parse_args(); m, p = a.m, a.p
S = read_scheme(a.scheme); r = len(S); assert verify(S, m, p)
def gtype(u):
    U = U_of(u, m)
    if mrank(U) == 2: return 3
    d = direction(U)  # bit0 row0, bit1 row1
    return {1: 0, 2: 1, 3: 2}[d]
def key(t):
    u, v, w = t; U = U_of(u, m); V = V_of(v, m, p); W = W_of(w, p)
    return tuple(x for row in U for x in row) + tuple(x for row in W for x in row) + tuple(x for row in V for x in row)
groups = [sorted([t for t in S if gtype(t[0]) == g], key=key) for g in range(4)]
cube = tuple(len(g) for g in groups)
E = enc2.build(m, p, r, cube, cap=a.cap, lemma=a.lemma)
order = [t for g in groups for t in g]
nid = 1
for (u, v, w) in order:
    pass
# variable ids: U for all terms, then V, then W (creation order in build)
U_ids = [[[1 + s * 2 * m + i * m + j for j in range(m)] for i in range(2)] for s in range(r)]
base = 1 + r * 2 * m
V_ids = [[[base + s * m * p + j * p + k for k in range(p)] for j in range(m)] for s in range(r)]
base2 = base + r * m * p
W_ids = [[[base2 + s * 2 * p + i * p + k for k in range(p)] for i in range(2)] for s in range(r)]
for s, (u, v, w) in enumerate(order):
    U = U_of(u, m); V = V_of(v, m, p); W = W_of(w, p)
    for i in range(2):
        for j in range(m): E.add([U_ids[s][i][j] if U[i][j] else -U_ids[s][i][j]])
        for k in range(p): E.add([W_ids[s][i][k] if W[i][k] else -W_ids[s][i][k]])
    for j in range(m):
        for k in range(p): E.add([V_ids[s][j][k] if V[j][k] else -V_ids[s][j][k]])
E.cnf.to_file(a.out); print('cube', cube, 'r', r)
