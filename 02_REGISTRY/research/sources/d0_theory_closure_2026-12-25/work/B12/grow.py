# семейство (a,a,b,b): Q_L = наименьшая сумма Y^2 по L следующим записям при Y = 1 на входе; скалярная рекурсия по точным соотношениям
import numpy as np
from sim import halves
np.seterr(all='ignore')
def Q(a,b,L):
    C=np.cos(a/2)**2
    if L==0: return np.ones_like(a)
    k,p,i=halves(a,b,C); q=np.stack([Q(k[j,0],k[j,1],L-1)/np.cos(k[j,0]/2)**4 for j in range(4)])
    A,B,G=(q*i*i).sum(0),(q*p*i).sum(0),(q*p*p).sum(0); return 1+G-B*B/A
def grid(n,z=None):
    """сетка частот; z: доля шага у угла (pi, pi), где энергия и рост малы одновременно"""
    g=(np.arange(-n,n)+.37)*np.pi/n if z is None else np.pi+z*(np.arange(-n,n)+.37)/n; h=g+.0113*(1 if z is None else z); a,b=np.meshgrid(g,h); return a.ravel(),b.ravel()
if __name__=='__main__':
    print('область | L | наибольшее |энергия| / Q_L | где')
    for nm,n,z in (('весь тор, шаг pi/60',60,None),('весь тор, шаг pi/121',121,None),('угол (pi,pi), радиус 0.3',40,.3),('угол, радиус 0.01',40,.01)):
        a,b=grid(n,z); C=np.cos(a/2)**2; E=abs(C*(7*C-4)/8); v=[]
        for L in (0,1,2,3,4,5): q=Q(a,b,L); r=np.where(np.isfinite(q),E/q,0); j=np.argmax(r); print(nm,L,'%.3g'%r[j],(round(a[j],3),round(b[j],3)),flush=True)
    rng=np.random.default_rng(0); print('линия b = 0 с соседями: '); 
    for eps in (1e-1,1e-2,1e-3): a=rng.uniform(.2,3.1,4000); C=np.cos(a/2)**2; E=abs(C*(7*C-4)/8); print('  b =',eps,['%.2g'%np.nanmax(E/Q(a,0*a+eps,L)) for L in (1,2,3,4)]); 
    for eps in (1e-1,1e-2,1e-3): b=rng.uniform(-3.1,3.1,4000); a=0*b+eps; C=np.cos(a/2)**2; E=abs(C*(7*C-4)/8); print('  a =',eps,['%.2g'%np.nanmax(E/Q(a,b,L)) for L in (1,2,3,4)])
