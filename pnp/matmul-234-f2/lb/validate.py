"""Check the proven necessary conditions (Lemmas 1-2 of README) on actual minimal-rank schemes.
Lemma 1 (no tight row restriction, r < 2mp):  #{s: x^T U_s = 0} <= r - mp - 1, same for W.
Lemma 2 (excess >= 2, r < 2mp - min(m,p) + 1): #{s: x^T U_s = 0} <= r - mp - 2, same for W.
"""
import sys, glob
from tens import *
def rowx(M, x):
    return [(M[0][t] if x & 1 else 0) ^ (M[1][t] if x & 2 else 0) for t in range(len(M[0]))]
bad = 0; n = 0
for path in sys.argv[1:]:
    head = open(path).readline().split()
    fmt = head[1].strip('<>').split(','); m, p = int(fmt[1]), int(fmt[2])
    S = read_scheme(path); r = len(S); F = m * p
    assert verify(S, m, p)
    zU = [sum(1 for u, v, w in S if not any(rowx(U_of(u, m), x))) for x in (1, 2, 3)]
    zW = [sum(1 for u, v, w in S if not any(rowx(W_of(w, p), x))) for x in (1, 2, 3)]
    k = sum(1 for u, v, w in S if mrank(U_of(u, m)) == 2)
    lim = None
    if r < 2 * F: lim = r - F - 1
    if r < 2 * F - min(m, p) + 1: lim = r - F - 2
    ok = lim is None or (max(zU) <= lim and max(zW) <= lim)
    n += 1; bad += not ok
    print(f'<2,{m},{p}> r={r} zeroU={zU} zeroW={zW} k={k} bound={lim} {"OK" if ok else "VIOLATION"}')
print(f'{n} schemes, {bad} violations')
