"""
Erdős #993 (Alavi–Malde–Schwenk–Erdős 1987): is the independent-set sequence
of every tree unimodal?

Method (exact, no tree enumeration):
  For a rooted tree T let A_T(x) = indep. poly counting sets containing root,
  B_T(x) = sets avoiding root.  For root r with child subtrees T_1..T_k:
      A_T = x * prod B_{T_i},   B_T = prod (A_{T_i} + B_{T_i}).
  F_k := set of pairs (P,Q) = (prod(A_i+B_i), prod B_i) over all rooted forests
         with k vertices total (F_0 = {(1,1)}).
  F_k = U_{j=1..k} { (P*(A+B), Q*B) : (P,Q) in F_{k-j}, (A,B) in S_j }
  S_m = { (x*Q, P) : (P,Q) in F_{m-1} }.
  Every free tree on n vertices is a rooted tree (root anywhere), so
  { A+B : (A,B) in S_n } is EXACTLY the set of independence polynomials of
  trees on n vertices; first coordinates of F_n give all forest polynomials.
  We only keep *distinct* pairs, which is what makes this feasible.
Polynomials are tuples of ints (coeff of x^0, x^1, ...). Python ints = exact.
"""
import sys, time, json

def mul(a, b):
    r = [0]*(len(a)+len(b)-1)
    for i, x in enumerate(a):
        if x:
            for j, y in enumerate(b):
                r[i+j] += x*y
    return tuple(r)

def add(a, b):
    if len(a) < len(b): a, b = b, a
    return tuple(x + (b[i] if i < len(b) else 0) for i, x in enumerate(a))

def is_unimodal(c):
    c = list(c)
    while c and c[-1] == 0: c.pop()
    i = 0
    while i+1 < len(c) and c[i] <= c[i+1]: i += 1
    while i+1 < len(c) and c[i] >= c[i+1]: i += 1
    return i == len(c)-1

def run(N, out=None):
    F = {0: {((1,), (1,))}}
    S = {}
    log = []
    for m in range(1, N+1):
        t = time.time()
        S[m] = {((0,)+Q, P) for (P, Q) in F[m-1]}
        # tree polys
        treepolys = {add(A, B) for (A, B) in S[m]}
        bad = [p for p in treepolys if not is_unimodal(p)]
        # forests of size m (needed for larger trees, and also a check)
        if m < N:
            Fm = set()
            Sm_sum = None
            for j in range(1, m+1):
                Sj = [(add(A, B), B) for (A, B) in S[j]]
                for (P, Q) in F[m-j]:
                    for (AB, B) in Sj:
                        Fm.add((mul(P, AB), mul(Q, B)))
            F[m] = Fm
            forest_bad = [P for P in {p for p, _ in Fm} if not is_unimodal(P)]
        else:
            forest_bad = None
        rec = dict(n=m, distinct_rooted_pairs=len(S[m]), distinct_tree_polys=len(treepolys),
                   nonunimodal_trees=len(bad), forest_pairs=len(F.get(m, ())) if m < N else None,
                   nonunimodal_forests=(len(forest_bad) if forest_bad is not None else None),
                   seconds=round(time.time()-t, 2))
        if bad: rec['examples'] = bad[:5]
        print(json.dumps(rec), flush=True)
        log.append(rec)
    if out:
        json.dump(log, open(out, 'w'), indent=1)
    return F, S

if __name__ == '__main__':
    run(int(sys.argv[1]), sys.argv[2] if len(sys.argv) > 2 else None)
