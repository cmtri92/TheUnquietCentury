// multi-source cost growth: stdin-less, files. args: W H ngroups
#include <stdio.h>
#include <stdlib.h>
#include <math.h>
#include <string.h>
typedef struct{float c;int i;}N;
static N*h;static int n;
static void push(float c,int i){int k=n++;while(k){int p=(k-1)/2;if(h[p].c<=c)break;h[k]=h[p];k=p;}h[k].c=c;h[k].i=i;}
static N pop(){N r=h[0],l=h[--n];int k=0;for(;;){int c=2*k+1;if(c>=n)break;if(c+1<n&&h[c+1].c<h[c].c)c++;if(h[c].c>=l.c)break;h[k]=h[c];k=c;}h[k]=l;return r;}
int main(int a,char**v){int W=atoi(v[1]),H=atoi(v[2]);size_t S=(size_t)W*H;
int*reg=malloc(S*4),*lab=malloc(S*4);float*cost=malloc(S*4),*d=malloc(S*4);
FILE*f=fopen("reg.bin","rb");fread(reg,4,S,f);fclose(f);f=fopen("lab.bin","rb");fread(lab,4,S,f);fclose(f);f=fopen("cost.bin","rb");fread(cost,4,S,f);fclose(f);
h=malloc(sizeof(N)*S*6);for(size_t i=0;i<S;i++){d[i]=1e30;if(lab[i]){d[i]=0;push(0,i);}}
int dx[]={1,-1,0,0,1,1,-1,-1},dy[]={0,0,1,-1,1,-1,1,-1};
while(n){N t=pop();if(t.c>d[t.i])continue;int x=t.i%W,y=t.i/W;for(int k=0;k<8;k++){int X=(x+dx[k]+W)%W,Y=y+dy[k];if(Y<0||Y>=H)continue;int j=Y*W+X;if(reg[j]!=reg[t.i])continue;float c=t.c+(k<4?1:1.4142f)*(cost[j]+cost[t.i])*.5f;if(c<d[j]){d[j]=c;lab[j]=lab[t.i];push(c,j);}}}
f=fopen("lab.bin","wb");fwrite(lab,4,S,f);fclose(f);}
