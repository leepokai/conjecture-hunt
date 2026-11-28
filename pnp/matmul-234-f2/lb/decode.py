"""Decode a kissat model for enc2.py variables (first 2mr+mpr+2pr vars in creation order) and verify."""
import sys
from tens import verify
m, p, r, out = int(sys.argv[1]), int(sys.argv[2]), int(sys.argv[3]), sys.argv[4]
val = {}
for line in open(out):
    if line.startswith('v'):
        for t in line.split()[1:]:
            x = int(t)
            if x: val[abs(x)] = x > 0
# enc2 creates: E.true()? no -- U vars first (ids 1..), then V, then W, via E.new() sequentially
nid = 1
def nxt():
    global nid
    v = val.get(nid, False); nid += 1; return v
U = [[[nxt() for j in range(m)] for i in range(2)] for s in range(r)]
V = [[[nxt() for k in range(p)] for j in range(m)] for s in range(r)]
W = [[[nxt() for k in range(p)] for i in range(2)] for s in range(r)]
S = []
for s in range(r):
    u = sum(1 << (i*m+j) for i in range(2) for j in range(m) if U[s][i][j])
    v = sum(1 << (j*p+k) for j in range(m) for k in range(p) if V[s][j][k])
    w = sum(1 << (k*2+i) for i in range(2) for k in range(p) if W[s][i][k])
    S.append((u, v, w))
print('verified', verify(S, m, p))
for t in S: print('%x %x %x' % t)
