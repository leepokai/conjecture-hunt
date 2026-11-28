"""
Exact symbolic integrability screening of nearest-neighbour spin-1/2 chains
H = sum_i h_{i,i+1} via the Reshetikhin condition (existence of a 3-local charge
Q3 = sum [h_{i,i+1},h_{i+1,i+2}] + sum X_{i,i+1}):
      [h12 + h23, [h12, h23]] = X12 - X23   for some 4x4 matrix X.
The map X -> X12 - X23 is a constant linear map M (64x16 complex entries), so
solvability <=> N^H b(params) = 0, N = basis of left null space of M.
These are exact polynomial conditions in the couplings; we factor / Groebner them.
"""
import sympy as sp
from sympy import I, Matrix, eye, kronecker_product as kp
import json, sys
X = Matrix([[0,1],[1,0]]); Y = Matrix([[0,-I],[I,0]]); Z = Matrix([[1,0],[0,-1]]); E = eye(2)
def k(*ms):
    r = ms[0]
    for m in ms[1:]: r = kp(r, m)
    return r
def two(a, b): return k(a, b)

def conditions(h):
    h12 = kp(h, E); h23 = kp(E, h)
    C = h12*h23 - h23*h12
    lhs = (h12+h23)*C - C*(h12+h23)
    b = sp.expand(lhs).reshape(64, 1)
    cols = []
    for idx in range(16):
        Xm = sp.zeros(4, 4); Xm[idx//4, idx % 4] = 1
        cols.append((kp(Xm, E) - kp(E, Xm)).reshape(64, 1))
    M = Matrix.hstack(*cols)
    N = M.T.nullspace()  # vectors n with M^T n = 0  -> n^T M = 0
    conds = set()
    for n in N:
        c = sp.factor(sp.expand((n.T*b)[0]))
        if c != 0: conds.add(c)
    return sorted(conds, key=str)

def analyse(name, h, params):
    conds = conditions(h)
    out = {'family': name, 'n_conditions': len(conds)}
    if not conds:
        out['verdict'] = 'Reshetikhin condition holds identically (3-local charge exists for all couplings)'
    else:
        polys = [sp.numer(sp.together(c)) for c in conds]
        polys = [sp.expand(p) for p in polys]
        G = sp.groebner(polys, *params, order='lex')
        out['groebner_basis'] = [str(sp.factor(g)) for g in G.exprs]
        out['factored_conditions_sample'] = [str(c) for c in conds[:6]]
        # solve for the integrable locus
        try:
            sols = sp.solve(G.exprs, params, dict=True)
            out['integrable_locus'] = [ {str(k_): str(v) for k_, v in s.items()} for s in sols]
        except Exception as e:
            out['integrable_locus'] = 'solve failed: %s' % e
    return out

Jx, Jy, Jz, hx, hy, hz, g, hh, D, a, c = sp.symbols('Jx Jy Jz hx hy hz g h D a c', real=True)
fams = []
# (1) XYZ + longitudinal field
fams.append(('XYZ + longitudinal field hz',
             Jx*two(X,X)+Jy*two(Y,Y)+Jz*two(Z,Z)+hz/2*(two(Z,E)+two(E,Z)), [Jx,Jy,Jz,hz]))
# (2) Ising with transverse g and longitudinal h
fams.append(('Ising ZZ + transverse g X + longitudinal h Z',
             two(Z,Z)+g/2*(two(X,E)+two(E,X))+hh/2*(two(Z,E)+two(E,Z)), [g,hh]))
# (3) XXZ + Dzyaloshinskii-Moriya + field
fams.append(('XXZ + DM D(XY-YX) + hz',
             two(X,X)+two(Y,Y)+Jz*two(Z,Z)+D*(two(X,Y)-two(Y,X))+hz/2*(two(Z,E)+two(E,Z)), [Jz,D,hz]))
# (4) XXZ + transverse field
fams.append(('XXZ + transverse field hx',
             two(X,X)+two(Y,Y)+Jz*two(Z,Z)+hx/2*(two(X,E)+two(E,X)), [Jz,hx]))
# (5) exploratory: XX + ZZ + symmetric off-diagonal a(XZ+ZX) + field hx
fams.append(('Jx XX + Jz ZZ + a(XZ+ZX) + hx X (exploratory)',
             Jx*two(X,X)+Jz*two(Z,Z)+a*(two(X,Z)+two(Z,X))+hx/2*(two(X,E)+two(E,X)), [Jx,Jz,a,hx]))
res = []
for name, h, ps in fams:
    r = analyse(name, h, ps); res.append(r); print(json.dumps(r, ensure_ascii=False), flush=True)
json.dump(res, open('reshetikhin_results.json', 'w'), indent=1, ensure_ascii=False)
