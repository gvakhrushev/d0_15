#!/usr/bin/env python3
"""Прямое чтение метрики из двух половин обхода (Книга 03, §03.27.5) на ложных записях.
D - столбец сдвига слова (d*e_i, затем d*s*e_j) по (Ск21), q=D^T eta D/h^2, p=среднее по d, затем g^ и
тензор E=G-3(J-g tr J/2) по центральным разностям с шагом rho на 33 началах, как в книге.
Запуск: python3 direct_reading.py"""
import numpy as np, itertools, random
eta=np.diag([1.,-1,-1,-1]); D4=range(4)
def ghat(x,n,rec):
    h=1/n
    def step(z,i,sg):                       # B (без поворота, K=0) и сдвиг одного шага
        w=list(z); w[i]+=sg; w=tuple(w)
        e0,l0=rec(z,n); e1,l1=rec(w,n); r=l1/l0
        return w,r,sg*(e0[:,i]+r*e1[:,i])/2  # в единицах h
    def q(i,j,s,d):
        w,r,D=step(x,i,d); _,_,D2=step(w,j,d*s); D=D+r*D2
        return D@eta@D
    p={(i,j,s):(q(i,j,s,1)+q(i,j,s,-1))/2 for i in D4 for j in range(i+1,4) for s in (1,-1)}
    b=lambda i,j:(p[i,j,1]+p[i,j,-1])/2
    g=np.zeros((4,4)); g[0,0]=(b(0,1)+b(0,2)-b(1,2))/2
    for i in (1,2,3): g[i,i]=b(0,i)-g[0,0]
    for i in D4:
        for j in range(i+1,4): g[i,j]=g[j,i]=(p[i,j,1]-g[i,i]-g[j,j])/2
    return g
def Eread(c,n,rec,k=1):
    """k - шаг разностей в узлах; возвращает g^, E и волны"""
    rho=k/n; sh=lambda *a: tuple(c[m]+k*sum(s for (i,s) in a if i==m) for m in D4)
    F=lambda z:(ghat(z,n,rec),np.log(np.array([rec(z,n)[1]])))
    g0,f0=F(c); P={}
    for i in D4:
        for s in (1,-1): P[i,s]=F(sh((i,s)))
    d=lambda w:np.array([(P[i,1][w]-P[i,-1][w])/(2*rho) for i in D4])
    dg,df=d(0),d(1); dd=[[None]*4 for _ in D4]; ddf=np.zeros((4,4))
    for i in D4:
        for j in D4:
            if i==j: a=[(P[i,1][w]+P[i,-1][w]-2*(g0,f0)[w])/rho**2 for w in (0,1)]
            else:
                C={(s,t):F(sh((i,s),(j,t))) for s in (1,-1) for t in (1,-1)}
                a=[sum(s*t*C[s,t][w] for s,t in C)/(4*rho**2) for w in (0,1)]
            dd[i][j]=a[0]; ddf[i,j]=a[1][0]
    dd=np.array(dd); gi=np.linalg.inv(g0)
    Gl=np.zeros((4,4,4))                     # Gamma_{a,bc}
    for a,b,c_ in itertools.product(D4,repeat=3): Gl[a,b,c_]=(dg[b][a,c_]+dg[c_][a,b]-dg[a][b,c_])/2
    Gu=np.einsum('ma,abc->mbc',gi,Gl)
    R=np.zeros((4,)*4)
    for a,b,c_,e in itertools.product(D4,repeat=4):
        R[a,b,c_,e]=(dd[b,c_][a,e]+dd[a,e][b,c_]-dd[b,e][a,c_]-dd[a,c_][b,e])/2
        R[a,b,c_,e]+=Gl[:,a,e]@Gu[:,b,c_]-Gl[:,a,c_]@Gu[:,b,e]
    Ric=np.einsum('ac,abcd->bd',gi,R); S=np.einsum('ab,ab',gi,Ric); G=Ric-g0*S/2
    dphi=df[:,0]; J=np.outer(dphi,dphi)*2     # обе мерки одинаковы
    E=G-3*(J-g0*np.einsum('ab,ab',gi,J)/2)
    H=ddf-np.einsum('mbc,m->bc',Gu,dphi); return g0,E,np.einsum('ab,ab',gi,H)
def famA(seed,amp,mask=range(16),ell=True,hidden=False):
    R=random.Random(seed); T=np.zeros((16,4,4)); L=np.ones(16)
    W=np.array([[(-1)**bin(m&p).count('1') for p in range(16)] for m in range(16)])
    for m in mask:
        c=np.array([[R.uniform(-1,1) for _ in D4] for _ in D4])*amp/4
        if hidden: c=c*np.array([[(m>>r)&1 for r in D4]]*4)   # столбец r чередуется вдоль r
        elif m==0: c=c*0
        T+=W[m][:,None,None]*c
        if ell and m: L*=np.exp(W[m]*R.uniform(-1,1)*amp/4)
    def rec(z,n): p=sum((z[i]%2)<<i for i in D4); return np.eye(4)+T[p],L[p]
    return rec
def famC(A):
    def rec(z,n):
        e=np.eye(4); e[1,0]=A([t/n for t in z])*(-1)**(sum(z)%2); return e,1.
    return rec
def wave(z,n):                               # гладкий контроль: g=diag(1+2a x^2,..), E известен порядком 1
    x=z[1]/n; e=np.diag([np.sqrt(1+.6*x*x),1,1,1]); return e,1.
r2=lambda x:(x[1]-.1)**2+(x[2]+.2)**2+x[3]**2
if __name__=='__main__':
    L=[('гладкий контроль',wave),('C, A=0.3-0.4r^2',famC(lambda x:.3-.4*r2(x))),
       ('A общая',famA(1,.05)),('A только по пространству',famA(2,.05,mask=range(0,16,2))),
       ('A скрытая: столбец r чередуется вдоль r, l=1',famA(3,.05,ell=False,hidden=True))]
    for name,rec in L:
        for n in (16,64,256):
            g,E,w=Eread((0,0,0,0),n,rec); en=rec((0,0,0,0),n)[0]; gn=en.T@eta@en
            print(f'{name:46s} n={n:3d} |g узла-eta|={abs(gn-eta).max():.4f} |g^-eta|={abs(g-eta).max():.2e} |E|={abs(E).max():.3g} |волна|={abs(w):.3g} | шаг rho=sqrt h: |E|={abs(Eread((0,0,0,0),n,rec,int(n**.5))[1]).max():.3g}')
