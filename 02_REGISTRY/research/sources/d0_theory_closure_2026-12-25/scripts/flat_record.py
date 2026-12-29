"""Один уровень без условия на малый шаг, docs/09.
1. Строка y по точным петлям при любых репере, мерке и поворотах.
2. Тождество теоремы 6: (F + 1/F - 2)(...) = 0 при любом репере и любой мерке.
3. Запись без кривизны, репер с периодом два: строки связи по частотам. Нули только при нулевой частоте, y = 0."""
import itertools
import numpy as np
from loop_rows import site_rows
rng=np.random.default_rng(3); eta=np.diag([1.,-1,-1,-1]); I=np.eye(4); inv=np.linalg.inv
def so(s): A=rng.normal(size=(4,4))*s; return (A-A.T)@eta
def cay(K): return inv(I-K/2)@(I+K/2)
class F:
    def __init__(s): s.t={}
    def g(s,k,f):
        if k not in s.t: s.t[k]=f()
        return s.t[k]
    def fill(s,p,name,f,ex=None):
        fl=p.reshape(-1,4); out=[]
        for i,q in enumerate(fl): out.append(s.g((name,tuple(np.rint(2*q).astype(int)))+(() if ex is None else (int(np.broadcast_to(ex,p.shape[:-1]).ravel()[i]),)),f))
        a=np.array(out); return a.reshape(p.shape[:-1]+a.shape[1:])
    def e(s,p): return s.fill(p,'e',lambda: I+.3*rng.normal(size=(4,4)))
    def phi(s,p,a): return s.fill(p,'f',lambda: rng.normal()*.4)
    def y(s,p,a): return s.fill(p,'y',lambda: rng.normal(size=4))
    def K(s,p,r,a): return s.fill(p,'K',lambda: so(.3),r)
f=F(); x=np.zeros((1,4)); gy=site_rows(f,x,1.,eta)[3][0,0]*32
def hat(q): q=np.array(q,float)[None]; return np.exp(f.phi(q,0))[0]*f.e(q)[0]
def R(p,q,r): p=np.array(p,float);q=np.array(q,float); s=(q-p)[r]; K=f.K(((p+q)/2)[None],np.array([r]),0)[0]; return cay(s*K)
e0=f.e(x)[0]; b=inv(e0); y0=f.y(x,0)[0]; l0=np.exp(f.phi(x,0))[0]; row=np.zeros(4); D=np.linalg.det(e0)
for t in range(4):
    S=np.zeros(4);
    for r in range(4):
        if r==t: continue
        for s in(1,-1):
            for u in(1,-1):
                o=np.zeros(4); a=o+s*I[r]; c=o+u*I[t]; d=a+c
                P,Pq=R(o,a,r),R(c,d,r); U,Uq=R(o,c,t),R(a,d,t); er=lambda q:hat(q)[:,r]*s; et=lambda q:hat(q)[:,t]*u
                H=P@Uq@inv(U@Pq)
                A=er(o)+P@er(a)+P@et(a)+P@Uq@et(d); B=et(o)+U@et(c)+U@er(c)+U@Pq@er(d)
                X=((I+inv(H))@A-(I+H)@B)/2/l0
                S[t]+=s*u*b[r]@X
    row+=D*S[t]*b[t]
print('строка y: петли против формулы сходятся до 1e-12:',bool(np.abs(gy-row).max()<1e-12*np.linalg.norm(row)*10))
# identity
for _ in range(3):
    U,Q,G,tau=[cay(so(.5)) for _ in range(4)]; M=lambda: rng.normal(size=(4,4))
    ex,ep,e1,e2=M(),M(),M(),M(); w0,t=rng.integers(-3,4,4),rng.integers(-3,4,4); w=w0+t
    def dS(Q,G):       # support path Q, the path of p->p+w is replaced by the one with holonomy G
        a=inv(U)@ex@w+Q@e1@w+Q@e1@t+Q@tau@e2@t
        S=lambda g:(I+inv(g))@a-(I+g)@(inv(U)@ex@t+ep@t+ep@w+inv(g)@Q@tau@e2@w)
        return S(G)-S(I)
    lhs=dS(Q,G)+dS(inv(G)@Q,inv(G)); rhs=(G+inv(G)-2*I)@(inv(U)@ex@w0-ep@w0-2*ep@t)
    print('тождество выполнено до 1e-12:',bool(np.abs(lhs-rhs).max()<1e-12*np.abs(rhs).max()),' размер правой части больше 1:',bool(np.abs(rhs).max()>1))
rng=np.random.default_rng(2); GAP=64
C=np.array(list(itertools.product((0,1),repeat=4))); E=np.array([I+0.4*rng.normal(size=(4,4)) for _ in C])
E=np.array([m if abs(np.linalg.det(m))>.2 else I for m in E])
el=[I+s*np.outer(I[a],I[b]) for a,b in itertools.permutations(range(4),2) for s in(1,-1)]
def As(n):
    L=[I]
    while len(L)<n:
        A=I
        for q in rng.integers(0,len(el),rng.integers(1,7)): A=A@el[q]
        if abs(A).max()<=5 and all(abs(A-c).max()>0 for c in L): L.append(A)
    return L
class Rec:
    def __init__(s,A,k): s.A,s.k=A,k
    def g(s,p):
        n=np.rint(p[...,0]/GAP).astype(int); q=p.copy(); q[...,0]-=GAP*n; q=np.rint(q@s.A.T).astype(int)
        c=(q%2)@np.array([8,4,2,1]); u=n//2; ph=q@s.k; w=np.where(n%2==0,np.cos(ph),np.sin(ph)); return c,u//5,u%5,w
    def f(s,p): c,cl,co,w=s.g(p); return 1+.5*w*((c==cl)&(co==4))
    def e(s,p): c,cl,co,w=s.g(p); return E[c]@s.A*np.sqrt(s.f(p))[...,None,None]
    def phi(s,p,a): return -.5*np.log(s.f(p))
    def y(s,p,a): c,cl,co,w=s.g(p); l=s.f(p)**-.5; v=np.zeros(p.shape); np.put_along_axis(v,np.minimum(co,3)[...,None],((c==cl)&(co<4))[...,None]*w[...,None],-1); return v*l[...,None]**3
    def K(s,p,r,a): return np.zeros(p.shape+(4,))
def sym(k,L):
    out=[]
    for A in L:
        Ai=np.rint(np.linalg.inv(A)); x0=C@Ai.T; X=np.concatenate([x0+GAP*n*I[0] for n in range(160)])
        gK=site_rows(Rec(A,k),X,1.,eta)[1][0]*32; v=np.array([gK[:,q,a,b] for q in range(4) for a,b in itertools.combinations(range(4),2)])   # 24 x (160*16)
        v=v.reshape(24,160,16); z=v[:,0::2]+1j*v[:,1::2]; z=z.transpose(0,2,1).reshape(24*16,80); z[:,4::5]*=2; out.append(z)
    return np.concatenate(out)
L=As(4); pi=np.pi
for nm,k in [('нулевая',np.zeros(4)),('общая',np.array([.9,-1.1,.4,1.3])),('малая',np.array([.05,0,0,0])),('четверть оборота по оси',np.array([pi/2,0,0,0]))]:
    s=np.linalg.svd(sym(k,L),compute_uv=False)/2; z=int((s<1e-9).sum()); print(f'частота {nm}: нулей {z}, наименьшее ненулевое больше 0.1: {bool(s[s>=1e-9][-1]>.1)}',flush=True)
