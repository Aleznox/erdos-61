#include <stdio.h>
#include <stdlib.h>
#include <string.h>
// usage: types8 n adjrows(hex masks) -- print canonical 28-bit codes of induced 8-subgraphs, sorted unique with counts
int n; unsigned adj[32];
int pairs[28][2];
unsigned canon8(int *v){
  // adjacency bitmask in pair order for subset v
  unsigned src=0;
  for(int i=0;i<28;i++) if(adj[v[pairs[i][0]]]>>v[pairs[i][1]]&1) src|=1u<<i;
  // degree of each local vertex
  int deg[8]={0};
  for(int i=0;i<28;i++) if(src>>i&1){deg[pairs[i][0]]++;deg[pairs[i][1]]++;}
  unsigned best=0xffffffffu;
  int p[8]={0,1,2,3,4,5,6,7};
  // iterate perms via recursion with degree-order pruning: target position i gets vertex with degree = sorted deg? canonical min over all perms; restrict p[i] degree nondecreasing? That changes canonical definition but consistently: min over perms where deg sequence sorted ascending. Valid iso invariant.
  int sd[8]; memcpy(sd,deg,sizeof deg);
  for(int i=0;i<8;i++)for(int j=i+1;j<8;j++)if(sd[j]<sd[i]){int t=sd[i];sd[i]=sd[j];sd[j]=t;}
  // generate perms p with deg[p[i]]==sd[i]
  int used[8]={0};
  // iterative recursion
  typedef struct{int pos; int next;} Frame;
  // simple recursive via function-like stack
  int stackp[8]; int stacknext[8]; int depth=0; stacknext[0]=0;
  while(depth>=0){
    if(depth==8){
      unsigned code=0;
      for(int i=0;i<28;i++){
        int a=stackp[pairs[i][0]], b=stackp[pairs[i][1]];
        // edge a-b in src?
        int lo=a<b?a:b, hi=a<b?b:a;
        // find pair index
        // precompute pairidx
        extern int pairidx[8][8];
        if(src>>pairidx[lo][hi]&1) code|=1u<<i;
      }
      if(code<best)best=code;
      depth--; if(depth>=0) used[stackp[depth]]=0;
      continue;
    }
    int found=0;
    while(stacknext[depth]<8){
      int cand=stacknext[depth]++;
      if(!used[cand] && deg[cand]==sd[depth]){ stackp[depth]=cand; used[cand]=1; found=1; break; }
    }
    if(found){ depth++; if(depth<8) stacknext[depth]=0; }
    else { depth--; if(depth>=0) used[stackp[depth]]=0; }
  }
  return best;
}
int pairidx[8][8];
int cmpu(const void*a,const void*b){ unsigned x=*(unsigned*)a,y=*(unsigned*)b; return x<y?-1:x>y; }
int main(int argc,char**argv){
  n=atoi(argv[1]);
  for(int i=0;i<n;i++) adj[i]=strtoul(argv[2+i],0,16);
  int k=0; for(int i=0;i<8;i++)for(int j=i+1;j<8;j++){pairs[k][0]=i;pairs[k][1]=j;pairidx[i][j]=k;k++;}
  int c[8]; for(int i=0;i<8;i++)c[i]=i;
  unsigned *codes=malloc(sizeof(unsigned)*1000000); long m=0;
  while(1){
    codes[m++]=canon8(c);
    int i=7; while(i>=0&&c[i]==n-8+i)i--;
    if(i<0)break;
    c[i]++; for(int j=i+1;j<8;j++)c[j]=c[j-1]+1;
  }
  qsort(codes,m,sizeof(unsigned),cmpu);
  long uniq=0;
  for(long i=0;i<m;){ long j=i; while(j<m&&codes[j]==codes[i])j++; printf("%07x %ld\n",codes[i],j-i); uniq++; i=j; }
  fprintf(stderr,"subsets=%ld types=%ld\n",m,uniq);
  return 0;
}
