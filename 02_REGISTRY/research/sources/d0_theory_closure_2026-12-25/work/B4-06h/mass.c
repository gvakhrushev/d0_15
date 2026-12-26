/* Связь чтений на разных шагах времени. Запуск: mass L beta отрезков записей_в_отрезке зерно. Поле и обновления из ../B4-06g/gauge.c. */
#define main gauge_main
#include "../B4-06g/gauge.c"
#undef main
#define NS 6
static Q st3(int x,int m){ Q s={{0,0,0,0}}; int xm=up[x][m]; for(int n=0;n<3;n++) if(n!=m){ int d=dn[x][n];
  Q p=mul(mul(U[4*xm+n],cj(U[4*up[x][n]+m])),cj(U[4*x+n])), q=mul(mul(cj(U[4*up[d][m]+n]),cj(U[4*d+m])),U[4*d+n]); for(int i=0;i<4;i++) s.a[i]+=p.a[i]+q.a[i]; } return s; }
static void smooth(void){ for(int x=0;x<V;x++) for(int m=0;m<3;m++){ Q s=cj(st3(x,m)); Q z; for(int i=0;i<4;i++) z.a[i]=U[4*x+m].a[i]+.5*s.a[i]; Z[4*x+m]=unit(z); } for(int x=0;x<V;x++) for(int m=0;m<3;m++) U[4*x+m]=Z[4*x+m]; }
static double box(int x,int m,int q,int z){ Q a=U[4*x+m],b=U[4*x+q]; int y=up[x][m],w=up[x][q]; for(int i=1;i<z;i++){ a=mul(a,U[4*y+m]); y=up[y][m]; } for(int i=0;i<z;i++){ a=mul(a,U[4*y+q]); y=up[y][q]; }
 for(int i=1;i<z;i++){ b=mul(b,U[4*w+q]); w=up[w][q]; } for(int i=0;i<z;i++){ b=mul(b,U[4*w+m]); w=up[w][m]; } return mul(a,cj(b)).a[0]; }
int main(int c,char**v){ L=atoi(v[1]); double beta=atof(v[2]); int nb=atoi(v[3]),n=atoi(v[4]); unsigned long long sd=strtoull(v[5],0,10); st[0]=88172645463325252ULL^(sd*0x9E3779B97F4A7C15ULL); st[1]=0x853c49e6748fea9bULL+sd;
 V=L*L*L*L; up=malloc(sizeof(int)*4*V); dn=malloc(sizeof(int)*4*V); U=malloc(sizeof(Q)*4*V); Z=malloc(sizeof(Q)*4*V); Q*S=malloc(sizeof(Q)*4*V); int P[4]={1,L,L*L,L*L*L}, VS=L*L*L;
 for(int x=0;x<V;x++) for(int m=0;m<4;m++){ int q=x/P[m]%L; up[x][m]=x+(q==L-1?-(L-1)*P[m]:P[m]); dn[x][m]=x-(q==0?-(L-1)*P[m]:P[m]); }
 for(int i=0;i<4*V;i++){ Q e={{1,0,0,0}}; U[i]=e; } for(int i=0;i<50;i++) rnd(); for(int i=0;i<400;i++){ sweep(beta,1); sweep(beta,0); }
 static const int lev[NS]={2,5,5,9,9,14}, sz[NS]={1,1,2,1,2,2}; double (*O)[3][64]=malloc(sizeof(double)*NS*3*64);
 for(int b=0;b<nb;b++){ double C[2][NS][NS][5]={{{{0}}}},M[NS]={0};
  for(int k=0;k<n;k++){ sweep(beta,1); sweep(beta,0); sweep(beta,0); memcpy(S,U,sizeof(Q)*4*V); int done=0;
   for(int a=0;a<NS;a++){ while(done<lev[a]){ smooth(); done++; }
    for(int t=0;t<L;t++){ double p[3]={0,0,0}; for(int x=t*VS;x<(t+1)*VS;x++) for(int j=0;j<3;j++){ int m=j,q=(j+1)%3; p[j]+=box(x,m,q,sz[a]); }
     double f=1/sqrt((double)VS); O[a][0][t]=(p[0]+p[1]+p[2])*f; O[a][1][t]=(p[0]-p[1])*f; O[a][2][t]=(p[0]+p[1]-2*p[2])*f/sqrt(3.); M[a]+=O[a][0][t]/L; } }
   memcpy(U,S,sizeof(Q)*4*V);
   for(int a=0;a<NS;a++) for(int e=0;e<NS;e++) for(int d=0;d<5;d++) for(int t=0;t<L;t++){ int u=(t+d)%L; C[0][a][e][d]+=O[a][0][t]*O[e][0][u]/L; C[1][a][e][d]+=(O[a][1][t]*O[e][1][u]+O[a][2][t]*O[e][2][u])/(2*L); } }
  for(int a=0;a<NS;a++) printf("%.12g ",M[a]/n); for(int q=0;q<2;q++) for(int a=0;a<NS;a++) for(int e=0;e<NS;e++) for(int d=0;d<5;d++) printf("%.12g ",C[q][a][e][d]/n); printf("\n"); fflush(stdout); }
 return 0; }
