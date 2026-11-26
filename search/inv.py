"""Graph invariants for the four open TxGraffiti conjectures (arXiv:2507.17780).

Graphs are given as adjacency bitmasks: adj[v] = bitmask of neighbours of v.
"""
from fractions import Fraction
from functools import lru_cache
from itertools import combinations


def parse_g6(line):
    s = line.strip()
    data = [ord(c) - 63 for c in s]
    n = data[0]
    bits = []
    for x in data[1:]:
        for k in range(5, -1, -1):
            bits.append((x >> k) & 1)
    adj = [0] * n
    idx = 0
    for j in range(1, n):
        for i in range(j):
            if bits[idx]:
                adj[i] |= 1 << j
                adj[j] |= 1 << i
            idx += 1
    return n, adj


def degrees(adj):
    return [bin(a).count("1") for a in adj]


def edges(n, adj):
    return [(i, j) for i in range(n) for j in range(i + 1, n) if adj[i] >> j & 1]


def alpha(n, adj):
    """Independence number (simple branch & bound)."""
    best = 0

    def rec(cand, size):
        nonlocal best
        if size + bin(cand).count("1") <= best:
            return
        if cand == 0:
            best = max(best, size)
            return
        v = (cand & -cand).bit_length() - 1
        rec(cand & ~(1 << v) & ~adj[v], size + 1)
        rec(cand & ~(1 << v), size)

    rec((1 << n) - 1, 0)
    return best


def indep_domination(n, adj):
    """i(G): minimum size of a maximal independent set."""
    full = (1 << n) - 1
    best = n

    def rec(chosen_cnt, dominated, cand):
        # cand: undominated vertices not yet decided
        nonlocal best
        if chosen_cnt >= best:
            return
        if dominated == full:
            best = chosen_cnt
            return
        undom = full & ~dominated
        v = (undom & -undom).bit_length() - 1
        # v must be dominated: choose v or one of its undominated-and-free neighbours
        opts = ((adj[v] | (1 << v)) & undom)
        for u in iter_bits(opts):
            # u must not be adjacent to chosen vertices: guaranteed because u is undominated
            rec(chosen_cnt + 1, dominated | adj[u] | (1 << u), cand)

    rec(0, 0, full)
    return best


def iter_bits(x):
    while x:
        b = x & -x
        yield b.bit_length() - 1
        x ^= b


def line_graph(n, adj):
    E = edges(n, adj)
    m = len(E)
    ladj = [0] * m
    for a in range(m):
        for b in range(a + 1, m):
            if set(E[a]) & set(E[b]):
                ladj[a] |= 1 << b
                ladj[b] |= 1 << a
    return m, ladj


def min_maximal_matching(n, adj):
    m, ladj = line_graph(n, adj)
    if m == 0:
        return 0
    return indep_domination(m, ladj)


def closure(n, adj, blue):
    full = (1 << n) - 1
    changed = True
    while changed:
        changed = False
        b = blue
        while b:
            low = b & -b
            v = low.bit_length() - 1
            b ^= low
            white = adj[v] & ~blue
            if white and (white & (white - 1)) == 0:
                blue |= white
                changed = True
    return blue == full


def zero_forcing(n, adj, upto=None):
    """Z(G). If upto is given, only checks whether Z <= upto (returns upto or upto+1)."""
    lim = n if upto is None else upto
    for k in range(1, lim + 1):
        for S in combinations(range(n), k):
            blue = 0
            for v in S:
                blue |= 1 << v
            if closure(n, adj, blue):
                return k
    return lim + 1


def annihilation(n, adj):
    d = sorted(degrees(adj))
    m = sum(d) // 2
    s, j = 0, 0
    for x in d:
        if s + x <= m:
            s += x
            j += 1
        else:
            break
    return j


def residue(adj):
    d = sorted(degrees(adj), reverse=True)
    while d and d[0] > 0:
        a = d.pop(0)
        for k in range(a):
            d[k] -= 1
        d.sort(reverse=True)
    return len(d)


def harmonic(n, adj):
    deg = degrees(adj)
    return sum((Fraction(2, deg[u] + deg[v]) for u, v in edges(n, adj)), Fraction(0))
