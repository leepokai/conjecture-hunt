"""
Gauge-independent test for a genuine 3-local conserved charge.
On a periodic chain of L sites, ansatz Q_r = sum_i T^i (q ⊗ 1...) with q an arbitrary
operator on r consecutive sites (4^r unknowns). Let d_r = dim{q : [H, Q_r] = 0}.
A genuine 3-local charge exists iff d_3 > d_2' where d_2' = dimension coming from
2-local charges embedded in 3 sites (computed as the 3-site ansatz restricted to q = q2⊗1 + 1⊗q2' ...).
Simplest robust version: compare d_3 with d_3^{triv} := dim of solutions spanned by
{q2⊗1 : q2 in 2-local solutions} ∪ {1⊗q2} ∪ identity ... we instead compute the rank of the
projection of 3-local solutions onto the 'genuinely 3-site' subspace (Pauli strings with
non-identity on both site 1 and site 3). >0  <=> genuine 3-local charge.
Floating point SVD; heuristic numerical evidence, cross-checked at several L.
"""
import numpy as np, itertools, json, sys
P = [np.eye(2), np.array([[0,1],[1,0]]), np.array([[0,-1j],[1j,0]]), np.diag([1.,-1])]
def op_on(L, ops):  # ops: dict site->2x2
    m = np.array([[1.0+0j]])
    for s in range(L): m = np.kron(m, ops.get(s, P[0]))
    return m
def ham(L, h4):
    H = np.zeros((2**L, 2**L), complex)
    for i in range(L):
        # expand h4 in Pauli basis
        for a in range(4):
            for b in range(4):
                c = np.trace(np.kron(P[a], P[b]).conj().T @ h4)/4
                if abs(c) > 1e-14: H += c*op_on(L, {i: P[a], (i+1) % L: P[b]})
    return H
def genuine3(h4, L=7, tol=1e-8):
    H = ham(L, h4)
    strings = [s for s in itertools.product(range(4), repeat=3) if s[0] != 0 and s[2] != 0]
    others = [s for s in itertools.product(range(4), repeat=3) if not (s[0] != 0 and s[2] != 0)]
    allS = strings + others
    cols = []
    for s in allS:
        Q = sum(op_on(L, {i: P[s[0]], (i+1) % L: P[s[1]], (i+2) % L: P[s[2]]}) for i in range(L))
        cols.append((H@Q - Q@H).ravel())
    A = np.array(cols).T
    # null space
    u, sv, vh = np.linalg.svd(A, full_matrices=False)
    null = vh[sv < tol*max(1, sv[0])].conj()
    proj = null[:, :len(strings)]
    r = np.linalg.matrix_rank(proj, tol=1e-6) if proj.size else 0
    return int(r), int(null.shape[0])
X, Y, Z, E = P[1], P[2], P[3], P[0]
k = np.kron
def xyz(Jx, Jy, Jz, hx=0, hy=0, hz=0, D=0, a=0):
    return (Jx*k(X,X)+Jy*k(Y,Y)+Jz*k(Z,Z)+D*(k(X,Y)-k(Y,X))+a*(k(X,Z)+k(Z,X))
            + hx/2*(k(X,E)+k(E,X)) + hy/2*(k(Y,E)+k(E,Y)) + hz/2*(k(Z,E)+k(E,Z)))
tests = {
 'XXZ (Jz=0.6) + hz=0.7  [expected integrable]': xyz(1,1,.6,hz=.7),
 'XYZ (1,0.7,0.4) hz=0  [integrable]': xyz(1,.7,.4),
 'XYZ (1,0.7,0.4) + hz=0.5  [expected NOT]': xyz(1,.7,.4,hz=.5),
 'XY (1,0.7,0) + hz=0.5  [free fermion, integrable]': xyz(1,.7,0,hz=.5),
 'Ising ZZ + g=0.9 X  [integrable]': xyz(0,0,1,hx=.9),
 'Ising ZZ + g=0.9 X + h=0.4 Z  [NOT]': xyz(0,0,1,hx=.9,hz=.4),
 'XXX + hx=0.8  [integrable: SU(2)]': xyz(1,1,1,hx=.8),
 'XXZ (Jz=0.6) + hx=0.8  [NOT]': xyz(1,1,.6,hx=.8),
 'XXZ + DM D=0.5 + hz=0.7  [integrable, twist]': xyz(1,1,.6,D=.5,hz=.7),
 'exploratory Jx=1,Jz=0.5,a=0.3,hx=0  [rotated XYZ]': xyz(1,0,.5,a=.3),
 'exploratory Jx=1,Jz=0.5,a=0.3,hx=0.6  [NOT per Groebner]': xyz(1,0,.5,a=.3,hx=.6),
 'exploratory rank-1: Jx=1,Jz=0.25,a=0.5,hx=0.6 (a^2=JxJz)': xyz(1,0,.25,a=.5,hx=.6),
}
res = {}
for name, h in tests.items():
    r = [genuine3(h, L) for L in (6, 7)]
    res[name] = {'L6 (genuine3_rank, nullity)': r[0], 'L7': r[1]}
    print(name, r, flush=True)
json.dump(res, open('local_charge_results.json', 'w'), indent=1)
