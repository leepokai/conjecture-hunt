// Exhaustive unimodality / log-concavity check of independence polynomials of all trees on N vertices
// using data_N.bin from precompute.py.  Exact 64-bit integer arithmetic (overflow-checked bound below).
#include <cstdio>
#include <cstdint>
#include <cstdlib>
#include <vector>
#include <thread>
#include <atomic>
#include <mutex>
#include <set>
#include <string>
using namespace std;
typedef int64_t i64; typedef __int128 i128;
int N,H,D;
struct Block{int j; vector<i64> G, S; i64 nG,nS;};
mutex mu; set<vector<i64>> nonuni, nonlc, allp; bool COLLECT=false; atomic<long long> checks(0);
static int deg(const i64*p){int d=D-1; while(d>0&&p[d]==0)d--; return d;}
void work(const Block&b, long long lo, long long hi){
  vector<i64> r(D+1); long long cnt=0;
  for(long long g=lo; g<hi; g++){
    const i64*P=&b.G[g*2*D], *Q=P+D; int dP=deg(P), dQ=deg(Q);
    for(long long s=0;s<b.nS;s++){
      const i64*AB=&b.S[s*2*D], *B=AB+D; int dA=deg(AB), dB=deg(B);
      int L=max(dP+dA, dQ+dB+1); for(int i=0;i<=L;i++) r[i]=0;
      for(int i=0;i<=dP;i++){i64 x=P[i]; for(int k=0;k<=dA;k++) r[i+k]+=x*AB[k];}
      for(int i=0;i<=dQ;i++){i64 x=Q[i]; for(int k=0;k<=dB;k++) r[i+k+1]+=x*B[k];}
      // unimodality
      int i=0; while(i<L && r[i]<=r[i+1]) i++; while(i<L && r[i]>=r[i+1]) i++;
      bool uni=(i==L), lc=true;
      for(int t=1;t<L;t++) if((i128)r[t]*r[t] < (i128)r[t-1]*r[t+1]){lc=false;break;}
      if(!uni||!lc){ vector<i64> v(r.begin(), r.begin()+L+1); lock_guard<mutex> l(mu); if(!uni) nonuni.insert(v); if(!lc) nonlc.insert(v);} 
      if(COLLECT){vector<i64> v(r.begin(), r.begin()+L+1); lock_guard<mutex> l(mu); allp.insert(v);}
      cnt++;
    }
  }
  checks+=cnt;
}
int main(int argc,char**argv){
  FILE*f=fopen(argv[1],"rb"); int T=argc>2?atoi(argv[2]):12;
  COLLECT=getenv("COLLECT")!=nullptr;
  fread(&N,4,1,f); fread(&H,4,1,f); D=N+1;
  if(N>60){fprintf(stderr,"N too large for int64\n");return 1;}
  for(int jj=0;jj<H;jj++){
    Block b; fread(&b.j,4,1,f); fread(&b.nG,8,1,f); fread(&b.nS,8,1,f);
    b.G.resize(b.nG*2*D); b.S.resize(b.nS*2*D);
    fread(b.G.data(),8,b.G.size(),f); fread(b.S.data(),8,b.S.size(),f);
    vector<thread> th; long long chunk=(b.nG+T-1)/T;
    for(int t=0;t<T;t++){long long lo=t*chunk, hi=min(b.nG,lo+chunk); if(lo<hi) th.emplace_back(work, cref(b), lo, hi);}
    for(auto&x:th) x.join();
  }
  if(COLLECT) fprintf(stderr,"distinct tree polys: %zu\n",allp.size());
  printf("{\"N\":%d,\"checks\":%lld,\"distinct_nonunimodal\":%zu,\"distinct_non_logconcave\":%zu,\"non_logconcave_polys\":[",N,(long long)checks,nonuni.size(),nonlc.size());
  bool first=true; for(auto&v:nonlc){printf(first?"[":",[");first=false; for(size_t i=0;i<v.size();i++) printf(i?",%lld":"%lld",(long long)v[i]); printf("]");}
  printf("],\"nonunimodal_polys\":[");
  first=true; for(auto&v:nonuni){printf(first?"[":",[");first=false; for(size_t i=0;i<v.size();i++) printf(i?",%lld":"%lld",(long long)v[i]); printf("]");}
  printf("]}\n");
}
