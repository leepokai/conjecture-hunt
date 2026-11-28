"""Precompute (exact, deduplicated) data for the centroid-based check of Erdős #993.
Writes data_N.bin consumed by check993.cpp.
For every tree on N vertices, root it at a centroid: all branches have size <= h=N//2.
Let j = size of the largest branch. Then the tree = root + one rooted tree R in S_j
+ a rooted forest with N-1-j vertices whose components have size <= j (set G_j).
I(T) = x*Q*B_R + P*(A_R+B_R)  for (P,Q) in G_j, (A_R,B_R) in S_j.
"""
import sys, struct, time
sys.path.insert(0,'.')
from indpoly_dp import mul, add
N=int(sys.argv[1]); h=N//2
t0=time.time()
F={0:{((1,),(1,))}}; S={}
for m in range(1,h+1):
    S[m]={((0,)+Q,P) for P,Q in F[m-1]}
    if m<h:
        Fm=set()
        for j in range(1,m+1):
            Sj=[(add(A,B),B) for A,B in S[j]]
            for P,Q in F[m-j]:
                for AB,B in Sj: Fm.add((mul(P,AB),mul(Q,B)))
        F[m]=Fm
    print('S',m,len(S[m]),round(time.time()-t0,1),file=sys.stderr,flush=True)
prev={0:{((1,),(1,))}}  # G_{j-1}[k]
D=N+1
def pad(p): return list(p)+[0]*(D-len(p))
out=open(f'data_{N}.bin','wb')
out.write(struct.pack('<ii',N,h))
for j in range(1,h+1):
    K=N-1-j
    cur={}
    Sj=[(add(A,B),B) for A,B in S[j]]
    for k in range(0,K+1):
        s=set(prev.get(k,()))
        if k>=j:
            for P,Q in cur[k-j]:
                for AB,B in Sj: s.add((mul(P,AB),mul(Q,B)))
        cur[k]=s
    prev=cur
    G=cur[K] if K>=0 else set()
    out.write(struct.pack('<iqq',j,len(G),len(Sj)))
    for P,Q in G: out.write(struct.pack(f'<{2*D}q',*pad(P),*pad(Q)))
    for AB,B in Sj: out.write(struct.pack(f'<{2*D}q',*pad(AB),*pad(B)))
    print('j',j,'G',len(G),'S',len(Sj),'work',len(G)*len(Sj),round(time.time()-t0,1),file=sys.stderr,flush=True)
out.close()
