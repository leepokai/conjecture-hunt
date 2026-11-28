import sys
from tens import *
from collections import Counter
m, p, path = int(sys.argv[1]), int(sys.argv[2]), sys.argv[3]
S = read_scheme(path); r = len(S); F = m*p
Us = [U_of(u, m) for u, v, w in S]; Ws = [W_of(w, p) for u, v, w in S]
def rowx(M, x):
    return [ (M[0][t] if x & 1 else 0) ^ (M[1][t] if x & 2 else 0) for t in range(len(M[0]))]
perp = {1: 2, 2: 1, 3: 3}  # x.perp(x) = 0 with x as bitmask (bit0=row0): dot(1,2)=0, dot(3,3)=0
print('r', r)
for x in (1, 2, 3):
    act = [s for s in range(r) if any(rowx(Us[s], x))]
    actW = [s for s in range(r) if any(rowx(Ws[s], x))]
    xp = perp[x]
    rows = [vec_bits([a & b for a in rowx(Us[s], x) for b in rowx(Ws[s], xp)]) for s in range(r)]
    both = [s for s in range(r) if s in act and any(rowx(Ws[s], xp))]
    Vr = rank2([S[s][1] for s in both])
    print(f'x={x}: e_x={len(act)-F} eW_x={len(actW)-F} rank Phi(x,xperp)={rank2(rows)} |I_x cap I\'_xperp|={len(both)} rankV={Vr}')
    for xx in (1,2,3):
        if xx == xp: continue
        J = [s for s in act if any(rowx(Ws[s], xx))]
        print(f'   identity pair ({x},{xx}): |J|={len(J)} rankV={rank2([S[s][1] for s in J])}')
print('U multiplicities', Counter(Counter(u for u,v,w in S).values()), 'W mult', Counter(Counter(w for u,v,w in S).values()))
print('UW pair mult', Counter(Counter((u,w) for u,v,w in S).values()))
