// Independent brute-force cross-check: enumerate ALL free trees on n vertices (WROM algorithm,
// port of networkx.nonisomorphic_trees), compute each independence polynomial by tree DP,
// test unimodality & log-concavity. Prints tree count (compare with OEIS A000055).
#include <cstdio>
#include <cstdlib>
#include <cstdint>
#include <vector>
#include <set>
#include <algorithm>
using namespace std; typedef int64_t i64; typedef __int128 i128;
int n; vector<int> L;
bool next_rooted(vector<int>&a, int p){ // Beyer-Hedetniemi from position p (p<0: auto)
  if(p<0){p=n-1; while(a[p]==1)p--;}
  if(p==0) return false;
  int q=p-1; while(a[q]!=a[p]-1) q--;
  for(int i=p;i<n;i++) a[i]=a[i-p+q];
  return true;
}
int split_m(const vector<int>&a){int c=0; for(int i=0;i<n;i++) if(a[i]==1){ if(c) return i; c=1;} return n;}
// returns false if exhausted
bool next_tree(vector<int>&a){
  while(true){
    int m=split_m(a);
    // left = a[1..m-1]-1 ; rest = [0] + a[m..]
    int lh=0; for(int i=1;i<m;i++) lh=max(lh,a[i]-1);
    int rh=0; for(int i=m;i<n;i++) rh=max(rh,a[i]);
    bool valid = rh>=lh;
    if(valid && rh==lh){
      int ll=m-1, rl=1+(n-m);
      if(ll>rl) valid=false;
      else if(ll==rl){ // compare left vs rest lexicographically
        vector<int> left(ll), rest(rl); for(int i=1;i<m;i++) left[i-1]=a[i]-1; rest[0]=0; for(int i=m;i<n;i++) rest[i-m+1]=a[i];
        if(left>rest) valid=false;
      }
    }
    if(valid) return true;
    int p=m-1+1; // len(left) = m-1 ; networkx uses p=len(left)
    p=m-1;
    vector<int> c=a; 
    if(!next_rooted(c,p)) return false;
    if(a[p]>2){
      int m2=split_m(c); int nlh=0; for(int i=1;i<m2;i++) nlh=max(nlh,c[i]-1);
      int len=nlh+1; for(int t=0;t<len;t++) c[n-len+t]=t+1;
    }
    a=c;
  }
}
int main(int argc,char**argv){
  n=atoi(argv[1]);
  vector<int> a; for(int i=0;i<=n/2;i++) a.push_back(i); for(int i=1;i<(n+1)/2;i++) a.push_back(i);
  long long count=0, nonuni=0, nonlc=0; set<vector<i64>> nlcp;
  vector<vector<i64>> A(n), B(n); vector<int> par(n), st;
  while(true){
    if(!next_tree(a)) break;
    count++;
    // parents
    st.clear(); for(int i=0;i<n;i++){ while(!st.empty() && a[st.back()]>=a[i]) st.pop_back(); par[i]=st.empty()?-1:st.back(); st.push_back(i);}    
    for(int i=0;i<n;i++){A[i].assign(2,0); A[i][1]=1; B[i].assign(1,1);}    
    for(int i=n-1;i>0;i--){ int p=par[i];
      vector<i64> s(max(A[i].size(),B[i].size()),0); for(size_t t=0;t<A[i].size();t++) s[t]+=A[i][t]; for(size_t t=0;t<B[i].size();t++) s[t]+=B[i][t];
      vector<i64> na(A[p].size()+B[i].size()-1,0); for(size_t x=0;x<A[p].size();x++) if(A[p][x]) for(size_t y=0;y<B[i].size();y++) na[x+y]+=A[p][x]*B[i][y];
      vector<i64> nb(B[p].size()+s.size()-1,0); for(size_t x=0;x<B[p].size();x++) for(size_t y=0;y<s.size();y++) nb[x+y]+=B[p][x]*s[y];
      A[p]=na; B[p]=nb; }
    vector<i64> r(max(A[0].size(),B[0].size()),0); for(size_t t=0;t<A[0].size();t++) r[t]+=A[0][t]; for(size_t t=0;t<B[0].size();t++) r[t]+=B[0][t];
    while(r.size()>1 && r.back()==0) r.pop_back();
    int Ld=r.size()-1, i=0; while(i<Ld && r[i]<=r[i+1]) i++; while(i<Ld && r[i]>=r[i+1]) i++;
    if(i!=Ld) nonuni++;
    for(int t=1;t<Ld;t++) if((i128)r[t]*r[t] < (i128)r[t-1]*r[t+1]){ nonlc++; nlcp.insert(r); break; }
    if(!next_rooted(a,-1)) break;
  }
  printf("{\"n\":%d,\"trees\":%lld,\"nonunimodal_trees\":%lld,\"non_logconcave_trees\":%lld,\"distinct_non_lc_polys\":%zu}\n",n,count,nonuni,nonlc,nlcp.size());
}
