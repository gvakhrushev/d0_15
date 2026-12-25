#!/usr/bin/env python3
"""Независимая проверка вывода (Ск36)->(Ск39)->(Ск17) для N мерок.
Плотность берётся буквально из (Ск36):  L = 1/4 sum_a sum_{r,t} det(e) b^r top F_{art} z_{at}.
Поля: случайные рациональные полиномы. Производные Эйлера считаются центральными
разностями при 60 знаках. Тензор Эйнштейна считается отдельно, из метрики.
Проверяется: (1) 56 внутренних уравнений обращаются в нуль на секции (Ск40);
(2) остальные строки дают E = G - k (J - g trJ/2) и box Phi с k = 6/N."""
import sys, random, itertools
from mpmath import mp, mpf, matrix, eye, zeros, det, inverse
mp.dps=60
D=range(4); ETA=[1,-1,-1,-1]
eta=matrix(4,4)
for i in D: eta[i,i]=ETA[i]
PAIRS=list(itertools.combinations(D,2))
def rnd(R,s): return mpf(R.randint(-9,9))/s
class Fields:
    def __init__(self,N,seed):
        R=random.Random(seed); self.N=N
        # e = I + e1.x + x.e2.x ; Phi = c + p.x + x.q.x
        self.e1=[[[rnd(R,60) for r in D] for j in D] for i in D]
        self.e2=[[[[rnd(R,80) for r in D] for s in D] for j in D] for i in D]
        self.p=[[rnd(R,20) for r in D] for a in range(N)]
        self.q=[[[rnd(R,40) for r in D] for s in D] for a in range(N)]
    def e(self,x):
        return matrix(4,4)+matrix([[ (1 if i==j else 0)+sum(self.e1[i][j][r]*x[r] for r in D)
          +sum(self.e2[i][j][r][s]*x[r]*x[s] for r in D for s in D) for j in D] for i in D])
    def Phi(self,a,x):
        return sum(self.p[a][r]*x[r] for r in D)+sum(self.q[a][r][s]*x[r]*x[s] for r in D for s in D)
h=mpf(10)**-12
def shift(x,r,d):
    y=list(x); y[r]+=d; return y
def dd(f,x,r): return (f(shift(x,r,h))-f(shift(x,r,-h)))/(2*h)
def metric(F,x):
    e=F.e(x); return e.T*eta*e
def christoffel(F,x):
    g=metric(F,x); gi=inverse(g); dg=[dd(lambda z:metric(F,z),x,r) for r in D]
    return [[[sum(gi[m,l]*(dg[a][l,b]+dg[b][l,a]-dg[l][a,b]) for l in D)/2 for b in D] for a in D] for m in D]
def spin(F,x):
    """omega_r^a_b = e^a_m Gamma^m_{r n} E^n_b - d_r e^a_n E^n_b  (D e = 0)."""
    G=christoffel(F,x); e=F.e(x); E=inverse(e); out=[]
    for r in D:
        Gm=matrix([[G[m][r][n] for n in D] for m in D])
        out.append(e*Gm*E-dd(F.e,x,r)*E)
    return out
def Ce(e,w):
    g=e.T*eta*e; u=e*inverse(g)*w
    return [(e[:,r]*u.T-u*e[:,r].T)*eta for r in D]
def section(F,x):
    e=F.e(x); Om=spin(F,x); om=[];y=[]
    g=e.T*eta*e
    for a in range(F.N):
        w=matrix([dd(lambda z:F.Phi(a,z),x,r) for r in D])
        C=Ce(e,w); om.append([Om[r]+C[r] for r in D]); y.append(4*e*inverse(g)*w)
    return om,y
def pack(F,x):
    """вектор всех полей: e(16), Phi(N), y(4N), omega(24N)"""
    e=F.e(x); om,y=section(F,x)
    v=[e[i,j] for i in D for j in D]+[F.Phi(a,x) for a in range(F.N)]
    for a in range(F.N): v+=[y[a][i] for i in D]
    for a in range(F.N):
        for r in D: v+=[om[a][r][i,j] for i,j in PAIRS]
    return v
def unpack(v,N):
    e=matrix(4,4)
    for i in D:
        for j in D: e[i,j]=v[4*i+j]
    Phi=v[16:16+N]; y=[matrix(v[16+N+4*a:20+N+4*a]) for a in range(N)]
    om=[];k=16+5*N
    for a in range(N):
        L=[]
        for r in D:
            m=matrix(4,4)
            for i,j in PAIRS:
                m[i,j]=v[k]; m[j,i]=-ETA[i]*ETA[j]*v[k]; k+=1
            L.append(m)
        om.append(L)
    return e,Phi,y,om
def conn(e,om,dPhi,a):
    A=[]
    for r in D:
        m=matrix(5,5)
        for i in D:
            for j in D: m[i,j]=om[a][r][i,j]+(dPhi[r] if i==j else 0)
            m[i,4]=e[i,r]
        A.append(m)
    return A
def dens(v,dv,N,ddPhi=None):
    """v поля, dv[r] их первые производные. Член dd Phi в dA симметричен и сокращается."""
    e,Phi,y,om=unpack(v,N); d=[unpack(dv[r],N) for r in D]
    b=inverse(e); E=det(e); tot=mpf(0)
    for a in range(N):
        dP=[dv[r][16+a] for r in D]
        A=conn(e,om,dP,a)
        dA=[conn(d[r][0],d[r][3],[0]*4,a) for r in D]   # dA[r][t]
        z=[]
        for t in D:
            c=eta*b[t,:].T; al=(b[t,:]*y[a])[0]
            z.append(matrix([c[0],c[1],c[2],c[3],al]))
        for r in D:
            for t in D:
                if r==t: continue
                Fm=dA[r][t]-dA[t][r]+A[r]*A[t]-A[t]*A[r]
                w=Fm*z[t]
                tot+=E*sum(b[r,i]*w[i] for i in D)
    return tot/4
def euler(F,x):
    N=F.N; n=16+29*N; eps=mpf(10)**-15
    def jets(z):
        return pack(F,z),[ [ (p-m)/(2*h) for p,m in zip(pack(F,shift(z,r,h)),pack(F,shift(z,r,-h)))] for r in D]
    J0=jets(x); step=mpf(10)**-6
    # L не более чем квадратична по производным: нужен dL/d(d_r f) в сдвинутых точках
    J={(r,s):jets(shift(x,r,s*step)) for r in D for s in (1,-1,2,-2)}
    def part(J,i,r=None):
        v,dv=J
        def L(q):
            if r is None:
                w=list(v); w[i]+=q; return dens(w,dv,N)
            w=[list(u) for u in dv]; w[r][i]+=q; return dens(v,w,N)
        return (L(eps)-L(-eps))/(2*eps)
    out=[]
    for i in range(n):
        val=part(J0,i)
        if not (16+N<=i<16+5*N):      # y входит без производных
            for r in D:
                f={s:part(J[r,s],i,r) for s in (1,-1,2,-2)}
                val-= (8*(f[1]-f[-1])-(f[2]-f[-2]))/(12*step)
        out.append(val)
    return out
def einstein(F,x):
    st=mpf(10)**-8
    G0=christoffel(F,x)
    dG=[]
    for r in D:
        p,m=christoffel(F,shift(x,r,st)),christoffel(F,shift(x,r,-st))
        dG.append([[[ (p[i][j][k]-m[i][j][k])/(2*st) for k in D] for j in D] for i in D])
    Ric=matrix(4,4)
    for b in D:
        for c in D:
            Ric[b,c]=sum(dG[a][a][b][c]-dG[c][a][b][a] for a in D)+sum(G0[a][a][d]*G0[d][b][c]-G0[a][c][d]*G0[d][b][a] for a in D for d in D)
    g=metric(F,x); gi=inverse(g); R=sum(gi[i,j]*Ric[i,j] for i in D for j in D)
    return Ric-g*R/2,g,gi,G0
def run(N,seed):
    F=Fields(N,seed); x=[mpf(0)]*4
    EL=euler(F,x); G,g,gi,Gam=einstein(F,x); E=F.e(x); dete=det(E)
    P=[[dd(lambda z:F.Phi(a,z),x,r) for r in D] for a in range(N)]
    J=matrix(4,4)
    for a in range(N):
        for m in D:
            for n in D: J[m,n]+=P[a][m]*P[a][n]
    tr=sum(gi[i,j]*J[i,j] for i in D for j in D)
    internal=max(abs(q) for q in EL[16+N:])
    # знак кривизны: dW = det(e)[-1/2 E^{mn} dg_mn + ...] с масштабом N/2 (две мерки = обычная норм.)
    best=None
    for sg in (1,-1):
        for k in (mpf(6)/N,):
            Res=sg*G-k*(J-g*tr/2); Up=gi*Res*gi
            pred=[]
            for i in D:
                for j in D:
                    # dg_mn = de^i_m eta_ii e^i_n + ...
                    pred.append(-mpf(N)/2*dete*sum(Up[j,n]*ETA[i]*E[i,n] for n in D))
            err=max(abs(p-q) for p,q in zip(pred,EL[:16]))
            if best is None or err<best[0]: best=(err,sg,k)
    box=[]
    for a in range(N):
        H=[[F.q[a][m][n]+F.q[a][n][m]-sum(Gam[l][m][n]*P[a][l] for l in D) for n in D] for m in D]
        box.append(sum(gi[m,n]*H[m][n] for m in D for n in D))
    serr=max(abs(EL[16+a]-3*dete*box[a]) for a in range(N))
    print(f"N={N} seed={seed}: max|внутр. и связевые строки|={mp.nstr(internal,3)}; "
          f"k=6/N={mp.nstr(best[2],4)} знак G={best[1]:+d}; ошибка 16 строк репера={mp.nstr(best[0],3)}; "
          f"ошибка скалярных (3 box Phi)={mp.nstr(serr,3)}; контроль |строк репера|={mp.nstr(max(map(abs,EL[:16])),4)}",flush=True)
if __name__=='__main__':
    run(int(sys.argv[1]),int(sys.argv[2]))
