"""Simulated-annealing search for a counterexample to TxGraffiti Conjecture 3:
for every r-regular graph G (r >= 1), i(G) <= mu*(G).

State: a random r-regular graph on n vertices. Moves: degree-preserving double-edge swaps.
Score: i(G) - mu*(G) (exact, via CP-SAT). A score > 0 is a counterexample.

usage: python c3_anneal.py r n seconds seed
"""
import random
import sys
import time

import networkx as nx
from ortools.sat.python import cp_model


def solve(build):
    m = cp_model.CpModel()
    obj = build(m)
    m.Minimize(obj)
    s = cp_model.CpSolver()
    s.parameters.num_workers = 1
    s.parameters.max_time_in_seconds = 60
    st = s.Solve(m)
    if st != cp_model.OPTIMAL:
        raise TimeoutError(st)
    return round(s.ObjectiveValue())


def indep_domination(G):
    def build(m):
        x = {v: m.NewBoolVar(f"x{v}") for v in G}
        for u, v in G.edges():
            m.Add(x[u] + x[v] <= 1)
        for v in G:
            m.Add(x[v] + sum(x[u] for u in G[v]) >= 1)
        return sum(x.values())
    return solve(build)


def saturation(G):
    E = [tuple(sorted(e)) for e in G.edges()]
    def build(m):
        y = {e: m.NewBoolVar(f"y{e}") for e in E}
        inc = {v: [] for v in G}
        for e in E:
            inc[e[0]].append(y[e])
            inc[e[1]].append(y[e])
        for v in G:
            m.Add(sum(inc[v]) <= 1)
        for (a, b) in E:  # maximality: every edge touches a matched vertex
            m.Add(sum(inc[a]) + sum(inc[b]) >= 1)
        return sum(y.values())
    return solve(build)


def score(G):
    return indep_domination(G) - saturation(G)


def swap(G, rng):
    H = G.copy()
    for _ in range(100):
        (a, b), (c, d) = rng.sample(list(H.edges()), 2)
        if len({a, b, c, d}) < 4:
            continue
        if rng.random() < 0.5:
            c, d = d, c
        if H.has_edge(a, c) or H.has_edge(b, d):
            continue
        H.remove_edge(a, b); H.remove_edge(c, d)
        H.add_edge(a, c); H.add_edge(b, d)
        if nx.is_connected(H):
            return H
        H = G.copy()
    return G


def main():
    r, n, secs, seed = map(int, sys.argv[1:5])
    rng = random.Random(seed)
    G = nx.random_regular_graph(r, n, seed=seed)
    while not nx.is_connected(G):
        G = nx.random_regular_graph(r, n, seed=rng.randrange(10**9))
    cur = score(G)
    best = cur
    T = 1.0
    t0 = time.time()
    it = 0
    while time.time() - t0 < secs:
        it += 1
        H = swap(G, rng)
        try:
            s = score(H)
        except TimeoutError:
            continue
        if s >= cur or rng.random() < 2.718 ** ((s - cur) / T):
            G, cur = H, s
        if cur > best:
            best = cur
            print(f"r={r} n={n} it={it} best={best}", flush=True)
        if cur > 0:
            print("COUNTEREXAMPLE", nx.to_graph6_bytes(G, header=False).decode().strip(), flush=True)
            return
        T = max(0.05, T * 0.999)
    print(f"# r={r} n={n} seed={seed} iters={it} best i-mu*={best}", flush=True)


if __name__ == "__main__":
    main()
