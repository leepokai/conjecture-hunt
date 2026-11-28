import sys
from tens import *
m, p, path = int(sys.argv[1]), int(sys.argv[2]), sys.argv[3]
S = read_scheme(path); r = len(S)
print('r', r, 'verified', verify(S, m, p))
G = [gvec(u, w, m, p) for (u, v, w) in S]
print('rank G', rank2(G), ' bound r-mp =', r - m*p)
print('rank V', rank2([v for (_, v, _) in S]))
print('profile', profile(S, m, p))
