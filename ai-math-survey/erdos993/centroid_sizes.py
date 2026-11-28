import sys, time
sys.path.insert(0,'.')
from indpoly_dp import mul, add
N=int(sys.argv[1]); h=N//2
# S_m for m<=h (rooted pairs), via unrestricted forests up to h-1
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
# G[j][k]: forests size k, components <= j, stored as (P,Q)
G={0:{0:{((1,),(1,))}}}
for k in range(1,N): G[0][k]=set()
total=0
for j in range(1,h+1):
    G[j]={}
    Sj=[(add(A,B),B) for A,B in S[j]]
    for k in range(0,N):
        s=set(G[j-1][k])
        if k>=j:
            for P,Q in G[j][k-j]:
                for AB,B in Sj: s.add((mul(P,AB),mul(Q,B)))
        G[j][k]=s
    k=N-1-j
    if k>=0:
        work=len(G[j][k])*len(S[j]); total+=work
        print(j,'|G^{<=j}_{N-1-j}|=',len(G[j][k]),'|S_j|=',len(S[j]),'pairs',work,flush=True)
print('N',N,'total candidate checks',total)
