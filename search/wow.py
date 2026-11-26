"""Exhaustive checks of open Written-on-the-Wall-II (Graffiti.pc) conjectures,
as formalised in google-deepmind/formal-conjectures.

usage: geng -c 8 | python wow.py
"""
import sys
from math import ceil
from fractions import Fraction
from inv import parse_g6, degrees, alpha, iter_bits

POP = [bin(i).count("1") for i in range(1 << 12)]


def popc(x):
    return bin(x).count("1")


def bfs(n, adj, s, mask=None):
    if mask is None:
        mask = (1 << n) - 1
    dist = [-1] * n
    dist[s] = 0
    frontier = 1 << s
    seen = frontier
    d = 0
    while frontier:
        d += 1
        nxt = 0
        for v in iter_bits(frontier):
            nxt |= adj[v]
        nxt &= mask & ~seen
        for v in iter_bits(nxt):
            dist[v] = d
        seen |= nxt
        frontier = nxt
    return dist, seen


def induced_edges(adj, S):
    return sum(popc(adj[v] & S) for v in iter_bits(S)) // 2


def connected_mask(n, adj, S):
    if S == 0:
        return True
    s = (S & -S).bit_length() - 1
    _, seen = bfs(n, adj, s, S)
    return seen == S


def components(n, adj, S):
    c = 0
    rest = S
    while rest:
        s = (rest & -rest).bit_length() - 1
        _, seen = bfs(n, adj, s, S)
        rest &= ~seen
        c += 1
    return c


def forest_tree(n, adj):
    """largest induced forest, largest induced tree"""
    F = T = 0
    for S in range(1, 1 << n):
        k = popc(S)
        if k <= F and k <= T:
            continue
        e = induced_edges(adj, S)
        if e > k - 1:
            continue
        c = components(n, adj, S)
        if e == k - c:  # acyclic
            F = max(F, k)
            if c == 1:
                T = max(T, k)
    return F, T


def bipartite_mask(n, adj, S):
    color = {}
    for s in iter_bits(S):
        if s in color:
            continue
        color[s] = 0
        stack = [s]
        while stack:
            v = stack.pop()
            for w in iter_bits(adj[v] & S):
                if w not in color:
                    color[w] = 1 - color[v]
                    stack.append(w)
                elif color[w] == color[v]:
                    return False
    return True


def largest_bipartite(n, adj):
    best = 0
    for S in range(1, 1 << n):
        k = popc(S)
        if k > best and bipartite_mask(n, adj, S):
            best = k
    return best


def path_subsets(n, adj):
    """haspath[S] = S induces a subgraph with a spanning (not nec. induced) path."""
    N = 1 << n
    end = [0] * N  # end[S] = bitmask of vertices v such that a Ham path of S ends at v
    for v in range(n):
        end[1 << v] = 1 << v
    for S in range(1, N):
        e = end[S]
        if not e:
            continue
        for v in iter_bits(e):
            for w in iter_bits(adj[v] & ~S):
                end[S | (1 << w)] |= 1 << w
    return [e != 0 for e in end]


def path_cover(n, adj, hp):
    N = 1 << n
    INF = 99
    dp = [INF] * N
    dp[0] = 0
    for S in range(1, N):
        low = S & -S
        rest = S ^ low
        sub = rest
        best = INF
        while True:
            P = sub | low
            if hp[P]:
                best = min(best, dp[S ^ P] + 1)
            if sub == 0:
                break
            sub = (sub - 1) & rest
        dp[S] = best
    return dp[N - 1]


def vertex_connectivity(n, adj):
    full = (1 << n) - 1
    if n <= 1:
        return 0
    for k in range(0, n - 1):
        # does some S of size k disconnect?
        from itertools import combinations
        for Sv in combinations(range(n), k):
            S = 0
            for v in Sv:
                S |= 1 << v
            if not connected_mask(n, adj, full & ~S):
                return k
    return n - 1


def local_indep(n, adj, v):
    nb = list(iter_bits(adj[v]))
    k = len(nb)
    sub = [0] * k
    for i, a in enumerate(nb):
        for j, b in enumerate(nb):
            if adj[a] >> b & 1:
                sub[i] |= 1 << j
    return alpha(k, sub) if k else 0


count = 0
bad = {}
for line in sys.stdin:
    if not line.strip():
        continue
    n, adj = parse_g6(line)
    if n < 2:
        continue
    count += 1
    tag = line.strip()
    deg = degrees(adj)
    dists = [bfs(n, adj, v)[0] for v in range(n)]
    ecc = [max(d) for d in dists]
    diam, rad = max(ecc), min(ecc)
    F, T = forest_tree(n, adj)
    lam = max(local_indep(n, adj, v) for v in range(n))
    dist_even = [sum(1 for x in d if x % 2 == 0) for d in dists]
    hp = path_subsets(n, adj)
    has_ham_path = hp[(1 << n) - 1]
    from inv import residue
    R = residue(adj)
    sd = sorted(deg)
    sigma = sd[1]
    al = alpha(n, adj)

    def report(c, msg):
        bad[c] = bad.get(c, 0) + 1
        print(f"W{c} {tag} {msg}", flush=True)

    # 61: residue + ceil(diam/3) <= F
    if R + ceil(Fraction(diam, 3)) > F:
        report(61, f"R={R} diam={diam} F={F}")
    # 84: 2 rad / delta <= T
    if Fraction(2 * rad, sd[0]) > T:
        report(84, f"rad={rad} delta={sd[0]} T={T}")
    # 72: ceil(avg ecc + maxlambda/3) <= T
    if ceil(Fraction(sum(ecc), n) + Fraction(lam, 3)) > T:
        report(72, f"ecc={ecc} lam={lam} T={T}")
    # 96: alpha <= 1 + min distEven * (max lambda - 1)
    if al > 1 + min(dist_even) * (lam - 1):
        report(96, f"alpha={al} minDE={min(dist_even)} lam={lam}")
    # 189: max distEven <= 1 + sigma  => ham path
    if max(dist_even) <= 1 + sigma and not has_ham_path:
        report(189, f"maxDE={max(dist_even)} sigma={sigma}")
    # 199: T - 2 <= kappa => ham path
    if not has_ham_path:
        if T - 2 <= vertex_connectivity(n, adj):
            report(199, f"T={T}")
    # 40: ceil((pc + b + 1)/2) <= F
    pc = path_cover(n, adj, hp)
    bb = largest_bipartite(n, adj)
    if ceil(Fraction(pc + bb + 1, 2)) > F:
        report(40, f"pc={pc} b={bb} F={F}")
print(f"# checked {count}; bad={bad}", file=sys.stderr)
