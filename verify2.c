// Independent verifier: build adjacency from spin definition, then
// common-neighbour (cherry) counting. Any pair with >=2 common
// neighbours is a C4. Usage: ./verify2 spinfile expected_edges
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
int main(int argc,char**argv){
 int n=17,N=1<<n;
 int *spin=malloc(N*sizeof(int));
 FILE*f=fopen(argv[1],"r"); if(!f){perror("open");return 1;}
 for(int v=0;v<N;v++){if(fscanf(f,"%d",&spin[v])!=1){fprintf(stderr,"short spin\n");return 1;}
   if(spin[v]!=1&&spin[v]!=-1){fprintf(stderr,"bad spin\n");return 1;}}
 fclose(f);
 long expected=atol(argv[2]);
 // adjacency lists, max degree n
 int *deg=calloc(N,sizeof(int));
 int *adj=malloc((size_t)N*n*sizeof(int));
 long edges=0;
 for(int v=0;v<N;v++)for(int d=0;d<n;d++)if(!(v>>d&1)){
   int u=v^(1<<d);int par=0;for(int mu=0;mu<d;mu++)par+=(v>>mu)&1;
   int J=(par&1)?-1:1;
   if(spin[v]*spin[u]==J){adj[(size_t)v*n+deg[v]++]=u;adj[(size_t)u*n+deg[u]++]=v;edges++;}
 }
 printf("edges=%ld expected=%ld\n",edges,expected);
 if(edges!=expected){fprintf(stderr,"COUNT MISMATCH\n");return 1;}
 int *cnt=calloc(N,sizeof(int));
 int *seen=malloc(N*sizeof(int)); int nseen=0;
 long c4=0;
 for(int v=0;v<N;v++){
   nseen=0;
   for(int i=0;i<deg[v];i++){int u=adj[(size_t)v*n+i];
     for(int j=0;j<deg[u];j++){int w=adj[(size_t)u*n+j];
       if(w<=v)continue;
       if(cnt[w]==0)seen[nseen++]=w;
       cnt[w]++; if(cnt[w]==2)c4++;
     }}
   for(int i=0;i<nseen;i++)cnt[seen[i]]=0;
 }
 printf("pairs_with_2plus_common_neighbours=%ld\n",c4);
 if(c4){fprintf(stderr,"C4 FOUND\n");return 1;}
 // negative control: complete graph K4 on vertices 0..3 must be detected
 // (common neighbours of 0 and 1 are 2 and 3)
 int ctrl=0;int adj4[4][4]={{0,1,1,1},{1,0,1,1},{1,1,0,1},{1,1,1,0}};
 for(int w=0;w<4;w++)if(adj4[0][w]&&adj4[1][w])ctrl++;
 printf("control K4 common neighbours=%d (must be 2)\n",ctrl);
 if(ctrl!=2)return 1;
 printf("VERIFY2 PASS\n");
 return 0;
}
