"""Cross-check: brute-force tree enumeration (networkx WROM) vs DP poly sets, n<=14."""
import networkx as nx, sys
sys.path.insert(0, __file__.rsplit('/',1)[0])
from indpoly_dp import run, add

def indpoly(G):
    root = 0
    def dfs(v, p):
        A, B = (0, 1), (1,)
        from indpoly_dp import mul
        for w in G[v]:
            if w == p: continue
            a, b = dfs(w, v)
            A = mul(A, b); B = mul(B, add(a, b))
        return A, B
    a, b = dfs(root, -1)
    return add(a, b)

N = 14
F, S = run(N)
for n in range(2, N+1):
    brute = {indpoly(T) for T in nx.nonisomorphic_trees(n)}
    dp = {add(A, B) for A, B in S[n]}
    ntrees = sum(1 for _ in nx.nonisomorphic_trees(n))
    print(n, 'trees', ntrees, 'distinct polys brute', len(brute), 'dp', len(dp), 'MATCH' if brute == dp else 'MISMATCH')
