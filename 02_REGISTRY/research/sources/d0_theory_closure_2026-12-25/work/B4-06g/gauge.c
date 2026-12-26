/* Поле единичных кватернионов на рёбрах L^4. Вес exp(-beta * sum(1 - Re U_ячейки)).
   Запуск: gauge L beta записей пропуск зерно c1 c2. Строка вывода: доля невернувшихся s, t^2E при c1, при c2,
   сумма s по клеткам без деления, затем связь местных чтений на расстояниях 0..L/2. */
#include <stdio.h>
#include <stdlib.h>
#include <math.h>
#include <stdint.h>
#include <string.h>
typedef double R; typedef struct { R a[4]; } Q;
static int L, V, (*up)[4], (*dn)[4]; static Q *U, *Z;
static uint64_t st[2];
static inline double rnd(void){ uint64_t a=st[0],b=st[1]; st[0]=b; a^=a<<23; st[1]=a^b^(a>>17)^(b>>26); return ((st[1]+b)>>11)*0x1.0p-53+0x1.0p-54; }
static inline Q mul(Q x,Q y){ Q z; R*a=x.a,*b=y.a;
 z.a[0]=a[0]*b[0]-a[1]*b[1]-a[2]*b[2]-a[3]*b[3]; z.a[1]=a[0]*b[1]+a[1]*b[0]+a[2]*b[3]-a[3]*b[2];
 z.a[2]=a[0]*b[2]-a[1]*b[3]+a[2]*b[0]+a[3]*b[1]; z.a[3]=a[0]*b[3]+a[1]*b[2]-a[2]*b[1]+a[3]*b[0]; return z; }
static inline Q cj(Q x){ x.a[1]=-x.a[1]; x.a[2]=-x.a[2]; x.a[3]=-x.a[3]; return x; }
static inline Q staple(int x,int m){ Q s={{0,0,0,0}}; int xm=up[x][m];
 for(int n=0;n<4;n++) if(n!=m){ int d=dn[x][n];
  Q p=mul(mul(U[4*xm+n],cj(U[4*up[x][n]+m])),cj(U[4*x+n])), q=mul(mul(cj(U[4*up[d][m]+n]),cj(U[4*d+m])),U[4*d+n]);
  for(int i=0;i<4;i++) s.a[i]+=p.a[i]+q.a[i]; } return s; }
static inline Q unit(Q x){ R n=0; for(int i=0;i<4;i++) n+=x.a[i]*x.a[i]; n=1/sqrt(n); for(int i=0;i<4;i++) x.a[i]*=n; return x; }
static void sweep(double beta,int hb){ for(int m=0;m<4;m++) for(int x=0;x<V;x++){ Q s=staple(x,m); R k=0; for(int i=0;i<4;i++) k+=s.a[i]*s.a[i]; k=sqrt(k);
  Q v=s; for(int i=0;i<4;i++) v.a[i]/=k; Q g;
  if(hb){ double b=beta*k,dl; do { double c=cos(2*M_PI*rnd()); dl=-(log(rnd())+c*c*log(rnd()))/b; double r=rnd(); if(r*r<=1-dl/2&&dl<=2) break; } while(1);
   double a0=1-dl,rr=sqrt(fmax(0,1-a0*a0)),ct=2*rnd()-1,sn=sqrt(1-ct*ct),ph=2*M_PI*rnd(); g.a[0]=a0; g.a[1]=rr*ct; g.a[2]=rr*sn*cos(ph); g.a[3]=rr*sn*sin(ph); U[4*x+m]=unit(mul(g,cj(v))); }
  else U[4*x+m]=unit(mul(mul(cj(v),cj(U[4*x+m])),cj(v))); } }
static double cells(double*loc){ double t=0; for(int x=0;x<V;x++){ double s=0; for(int m=0;m<4;m++) for(int n=0;n<m;n++) s+=1-mul(mul(U[4*x+m],U[4*up[x][m]+n]),cj(mul(U[4*x+n],U[4*up[x][n]+m]))).a[0]; if(loc) loc[x]=s; t+=s; } return t; }
static void flow(double eps){ /* шаги Люшера третьего порядка */
 /* W1=exp(Z0/4)U; W2=exp(8/9 Z1-17/36 Z0)W1; W3=exp(3/4 Z2-8/9 Z1+17/36 Z0)W2 */
 static const double c1[3]={0.25,8./9,0.75};
 for(int k=0;k<3;k++){ for(int x=0;x<V;x++) for(int m=0;m<4;m++){ Q w=mul(U[4*x+m],staple(x,m)); Q*z=&Z[4*x+m];
   for(int i=1;i<4;i++) z->a[i]=c1[k]*(-eps*w.a[i])+(k==1?-17./9*z->a[i]:k==2?-z->a[i]:0); }
  for(int i=0;i<4*V;i++){ R*z=Z[i].a; double r=sqrt(z[1]*z[1]+z[2]*z[2]+z[3]*z[3]),f=r>1e-9?sin(r)/r:1; Q e={{cos(r),f*z[1],f*z[2],f*z[3]}}; U[i]=unit(mul(e,U[i])); } } }
int main(int c,char**v){ L=atoi(v[1]); double beta=atof(v[2]); int n=atoi(v[3]),sk=atoi(v[4]); st[0]=88172645463325252ULL^(strtoull(v[5],0,10)*0x9E3779B97F4A7C15ULL); st[1]=0x853c49e6748fea9bULL+strtoull(v[5],0,10); double cc[2]={atof(v[6]),atof(v[7])};
 V=L*L*L*L; up=malloc(sizeof(int)*4*V); dn=malloc(sizeof(int)*4*V); U=malloc(sizeof(Q)*4*V); Z=malloc(sizeof(Q)*4*V); Q*S=malloc(sizeof(Q)*4*V); double*s0=malloc(8*V),*s1=malloc(8*V);
 int P[4]={1,L,L*L,L*L*L}; for(int x=0;x<V;x++) for(int m=0;m<4;m++){ int q=x/P[m]%L; up[x][m]=x+(q==L-1?-(L-1)*P[m]:P[m]); dn[x][m]=x-(q==0?-(L-1)*P[m]:P[m]); }
 for(int i=0;i<4*V;i++){ Q e={{1,0,0,0}}; U[i]=e; }
 for(int i=0;i<50;i++) rnd(); int th=100+10*L; for(int k=-th;k<n*sk;k++){ sweep(beta,1); sweep(beta,0); sweep(beta,0); if(k<0||(k+1)%sk) continue;
  double tot=cells(s0); memcpy(S,U,sizeof(Q)*4*V); double t=0,E[2];
  for(int j=0;j<2;j++){ double T=pow(cc[j]*L,2)/8; int N=(int)ceil((T-t)/0.08); double e=(T-t)/N; for(int i=0;i<N;i++) flow(e); t=T; E[j]=t*t*4*cells(s1)/V; }
  printf("%.8f %.8f %.8f %.6f",tot/(6.*V),E[0],E[1],tot);
  double m0=tot/V,m1=0; for(int x=0;x<V;x++) m1+=s1[x]; m1/=V;
  for(int r=0;r<=L/2;r++){ double a=0,b=0; for(int m=0;m<4;m++) for(int x=0;x<V;x++){ int q=x/P[m]%L,y=x+(q+r>=L?r-L:r)*P[m]; a+=(s1[x]-m1)*(s1[y]-m1); b+=(s1[x]-m1)*(s0[y]-m0); } printf(" %.6e %.6e",a/(4.*V),b/(4.*V)); }
  printf("\n"); fflush(stdout); memcpy(U,S,sizeof(Q)*4*V); } return 0; }
