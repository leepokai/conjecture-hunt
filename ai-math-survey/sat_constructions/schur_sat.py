"""SAT construction search: partition {1..n} into k sum-free classes (Schur numbers).
Known: S(4)=44 (Baumert 1965), S(5)=160 (Heule 2017, 2-petabyte proof).
We (a) find a certificate for n=44,k=4 and verify it independently in plain Python;
(b) try n=45,k=4 (UNSAT expected; solver may or may not finish quickly);
(c) weak Schur WS(4)>=66 (known WS(4)=66): find certificate for n=66.
"""
import sys, time, json
from pysat.solvers import Cadical153
def encode(n, k, weak=False):
    v = lambda i, c: (i-1)*k + c + 1
    cls = [[v(i, c) for c in range(k)] for i in range(1, n+1)]
    for c in range(k):
        for x in range(1, n+1):
            for y in range(x, n+1):
                if x+y > n: break
                if weak and x == y: continue
                cls.append([-v(x, c), -v(y, c), -v(x+y, c)] if x != y else [-v(x, c), -v(2*x, c)])
    # symmetry breaking: 1 in class 0
    cls.append([v(1, 0)])
    return cls, v
def verify(parts, n, weak=False):
    allv = sorted(x for p in parts for x in p)
    assert allv == list(range(1, n+1))
    for p in parts:
        s = set(p)
        for x in p:
            for y in p:
                if weak and x == y: continue
                assert x+y not in s
    return True
def solve(n, k, weak=False, budget=None):
    cls, v = encode(n, k, weak)
    t = time.time()
    with Cadical153(bootstrap_with=cls) as s:
        ok = s.solve()
        m = set(x for x in (s.get_model() or []) if x > 0)
    res = {'n': n, 'k': k, 'weak': weak, 'sat': ok, 'seconds': round(time.time()-t, 2)}
    if ok:
        # an element may satisfy several classes; assign it to the first (subsets of sum-free sets stay sum-free)
        first = {i: min(c for c in range(k) if v(i, c) in m) for i in range(1, n+1)}
        parts = [[i for i in range(1, n+1) if first[i] == c] for c in range(k)]
        res['partition'] = parts; res['independently_verified'] = verify(parts, n, weak)
    return res
out = []
for args in [(44, 4, False), (66, 4, True), (45, 4, False)]:
    r = solve(*args); out.append(r); print(json.dumps({k_: r[k_] for k_ in r if k_ != 'partition'}), flush=True)
json.dump(out, open('schur_results.json', 'w'), indent=1)
