/* Depth-first search for ternary aa2f words with three letter orderings.
   mode 0: random order; mode 1: look-ahead (prefer the letter after which the most letters stay allowed);
   mode 2: look-ahead with "pressure" (prefer the letter that creates the fewest near-zero lag vectors).
   usage: guided_dfs mode seed node_budget maxlen  -> prints best length and nodes */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#define MAXN 40000
static int P[MAXN+2][3]; static char W[MAXN+1];
static unsigned long long rs;
static unsigned rnd(void){ rs^=rs<<13; rs^=rs>>7; rs^=rs<<17; return (unsigned)rs; }
/* allowed mask for the letter at position j (word length j so far) */
static int allowed(int j){
  int mask=7;
  for(int n=2; 2*n<=j+1; n++){
    int a=j+1-n, b=j+1-2*n;
    int q0=P[j][0]-2*P[a][0]+P[b][0], q1=P[j][1]-2*P[a][1]+P[b][1], q2=P[j][2]-2*P[a][2]+P[b][2];
    if(q0==-1&&q1==0&&q2==0) mask&=~1; else if(q0==0&&q1==-1&&q2==0) mask&=~2; else if(q0==0&&q1==0&&q2==-1) mask&=~4;
    if(!mask) return 0;
  }
  return mask;
}
/* pressure at position j: number of lags whose vector is one unit step from -e_x for some x (near threats) */
static int pressure(int j){
  int p=0;
  for(int n=2; 2*n<=j+1; n++){
    int a=j+1-n, b=j+1-2*n;
    int q0=P[j][0]-2*P[a][0]+P[b][0], q1=P[j][1]-2*P[a][1]+P[b][1], q2=P[j][2]-2*P[a][2]+P[b][2];
    int s=abs(q0)+abs(q1)+abs(q2); if(s<=1) p+=4; else if(s<=3) p+=1;
  }
  return p;
}
static void put(int j,int x){ for(int k=0;k<3;k++) P[j+1][k]=P[j][k]+(k==x); W[j]='a'+x; }
static int pc(int m){ return (m&1)+((m>>1)&1)+((m>>2)&1); }
int main(int argc,char**argv){
  int mode=atoi(argv[1]); rs=0x9E3779B97F4A7C15ULL*(atoi(argv[2])+1); long long budget=atoll(argv[3]); int maxlen=atoi(argv[4]);
  static int order[MAXN][3], cnt[MAXN], pos[MAXN];
  long long nodes=0; int best=0; int j=0; memset(P,0,sizeof P);
  /* compute candidate order at depth j */
  #define BUILD(jj) do{ int m=allowed(jj); int c[3],k=0; for(int x=0;x<3;x++) if(m>>x&1) c[k++]=x; \
     for(int t=k-1;t>0;t--){int r=rnd()%(t+1); int tmp=c[t];c[t]=c[r];c[r]=tmp;} \
     if(mode>0 && k>1){ int sc[3]; for(int t=0;t<k;t++){ put(jj,c[t]); int f=pc(allowed(jj+1)); sc[t]= mode==1 ? -f*1000 : -f*100000+pressure(jj+1); } \
        for(int t=0;t<k;t++) for(int u=t+1;u<k;u++) if(sc[u]<sc[t]){int s=sc[t];sc[t]=sc[u];sc[u]=s; int cc=c[t];c[t]=c[u];c[u]=cc;} } \
     for(int t=0;t<k;t++) order[jj][t]=c[t]; cnt[jj]=k; pos[jj]=0; }while(0)
  BUILD(0);
  while(nodes<budget){
    if(pos[j]<cnt[j]){ put(j,order[j][pos[j]++]); nodes++; j++; if(j>best){best=j; if(best>=maxlen) break;} BUILD(j); }
    else { if(j==0) break; j--; }
  }
  W[best>j?j:best]=0;
  printf("mode %d best %d nodes %lld\n",mode,best,nodes);
  return 0;
}
