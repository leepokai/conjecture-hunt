"""Check TxGraffiti open conjectures 1-4 on graphs read as graph6 from stdin.

usage: geng -c 8 | python check.py <conj> [<conj> ...]
"""
import sys
from fractions import Fraction
from inv import *

conjs = set(sys.argv[1:]) or {"1", "2", "3", "4"}
count = 0
found = {c: 0 for c in conjs}
for line in sys.stdin:
    if not line.strip():
        continue
    n, adj = parse_g6(line)
    if n < 2:
        continue
    count += 1
    deg = degrees(adj)
    D = max(deg)
    regular = min(deg) == D
    tag = line.strip()
    if "1" in conjs:
        a, R, al = annihilation(n, adj), residue(adj), alpha(n, adj)
        if Fraction(a + R, D) > al:
            found["1"] += 1
            print(f"C1 {tag} alpha={al} a={a} R={R} Delta={D}", flush=True)
    if "2" in conjs and D <= 3 and not (n == 4 and sum(deg) == 12):
        al = alpha(n, adj)
        z = zero_forcing(n, adj, upto=al + 1)
        if z > al + 1:
            found["2"] += 1
            print(f"C2 {tag} Z>{al+1} alpha={al}", flush=True)
    if "3" in conjs and regular and D > 0:
        i, mu = indep_domination(n, adj), min_maximal_matching(n, adj)
        if i > mu:
            found["3"] += 1
            print(f"C3 {tag} i={i} mu*={mu}", flush=True)
    if "4" in conjs:
        mu, H = min_maximal_matching(n, adj), harmonic(n, adj)
        if mu > H:
            found["4"] += 1
            print(f"C4 {tag} mu*={mu} H={H}", flush=True)
print(f"# checked {count} graphs; counterexamples: {found}", file=sys.stderr)
