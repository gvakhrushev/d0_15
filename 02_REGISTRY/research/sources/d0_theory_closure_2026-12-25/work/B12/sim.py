# цепь одиночных волн на семействе (a,a,b,b): на каждом уровне энергия нуль, норма наименьшая
import numpy as np
from scipy.optimize import brentq
def g_of(cx,cy):
    X,Z=cx*cx,cy*cy; n=2*Z-6*X-6*X*Z+3*X**2+7*X**3; d=-2*X*Z+2*X*Z**2+3*X**2+3*X**2*Z-4*X**2*Z**2-8*X**3+X**3*Z+5*X**4
    ca,cb=2*X-1,2*Z-1; return (ca+cb)*(5*ca**2-4*ca*cb-1)*n/(16*cx*d)
def halves(a,b,u):
    """частное решение и невидимая рябь; порядок (00,01,10,11)"""
    x,y=a/2,b/2; cx,cy=np.cos(x),np.cos(y); N=(cx+cy)*(5*cx**2-4*cx*cy-1); D=(cx-cy)*(5*cx**2+4*cx*cy-1); g=g_of(cx,cy)
    al,be=.25*(1/cx+1/cy)*u,.25*(1/cx-1/cy)*u; s=g*u/(N*N+D*D); s1,s2=N*s,D*s
    p=np.array([(s1+al)/2,(s2+be)/2,(s2-be)/2,(s1-al)/2]); i=np.array([D,-N,-N,D])/np.sqrt(N*N+D*D)/np.sqrt(2)
    k=np.array([[x,y],[x,y+np.pi],[x+np.pi,y],[x+np.pi,y+np.pi]]); return k,p,i
def run(a,b,L,E0=0.,seed=0):
    a,b,u=np.array([a]),np.array([b]),np.array([1.]); out=[]
    for l in range(L):
        k,p,i=halves(a,b,u); C=np.cos(k[:,0]/2)**2; w=1/C**2; e=(7-4/C)/8
        Q=lambda q,f,h: (q*f*h).sum(0)
        A,B,G=Q(w,i,i),Q(w,p,i),Q(w,p,p); Ae,Be,Ge=Q(e,i,i),Q(e,p,i),Q(e,p,p)      # e: Ae<0
        en=lambda lam: (Ge+2*Be*t(lam)+Ae*t(lam)**2).sum(); t=lambda lam: -(B+lam*Be)/(A+lam*Ae)
        lo=-1e6; hi=(1/(np.maximum(-Ae/A,1e-300))).min(); 
        f=lambda s: en(hi-np.exp(s)); ss=np.linspace(np.log(1e-9),np.log(1e6),400); v=[f(s) for s in ss]; j=[m for m in range(399) if v[m]*v[m+1]<0]
        emin=en(0.)
        if j: best=min(((G+2*B*t(z)+A*t(z)**2).sum(),z) for z in [hi-np.exp(brentq(f,ss[m],ss[m+1],xtol=1e-14)) for m in j]); z=best[1]
        else: return out+[('нет нуля, наибольшая энергия',max(v))]
        q=p+i*t(z); a,b,u=k[:,0].ravel(),k[:,1].ravel(),q.ravel(); C=np.cos(a/2)**2; out.append((round(float((u*u/C**2).sum()),4),'E без условия %.3f'%emin,'E %.0e'%((7-4/C)/8*u*u).sum()))
    return out
if __name__=='__main__':
    print(g_of(.97938,.98533)/((2*.97938**2-1+2*.98533**2-1)*(5*(2*.97938**2-1)**2-4*(2*.97938**2-1)*(2*.98533**2-1)-1)),'ждём 0.547')
    ac=np.arccos(1/7)
    for a,b in ((ac,.7),(ac,1.5),(ac,2.5),(2.,1.5),(1.,.7),(.3,.2),(2.6,.4)): C=np.cos(a/2)**2; print((round(a,3),b),'Y^2 на входе',round(1/C**2,3)); [print('    ',r) for r in run(a,b,8)]
