"""C11: curved samples on recoded edges, a fold, and two exact operators."""
from pathlib import Path
import sys
import numpy as np
import sympy as sp

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "B4-09"))
from rows import site_rows, cayley
I = np.eye(4)
eta = np.diag([1.,-1,-1,-1])
A = I.copy()
A[0,1] = 1


class Curved:
    def __init__(self, h, scalar, mode):
        self.h = h
        self.p = np.array([1,1,1] if scalar else [-1,2,2])/3
        self.q = np.sqrt(2)/3 if scalar else 0.
        self.mode = mode
        self.A = I if mode == "base" else A

    def time(self, x):
        return 1+(x@self.A.T)[...,0]

    def e(self,x):
        t = self.time(x)
        E = np.broadcast_to(I,x.shape+(4,)).copy()
        E[...,1:,1:] *= (t[...,None]**self.p)[...,None]
        return E@self.A

    def phi(self,x,a):
        return (self.q if a==0 else 0.)*np.log(self.time(x))

    def y(self,x,a):
        v = I[0] if self.mode != "literal" else I[0]@self.A
        return (4*self.q/self.time(x))[...,None]*v if a==0 else 0*x

    def edge(self,x,i,a):
        t = 1+x[...,0]
        g = np.zeros(x.shape+(4,))
        if i:
            p = self.p[i-1]
            k = self.h*(p+(self.q if a==0 else 0.))*t**(p-1)
            g[...,i,0] = g[...,0,i] = k
        return cayley(g,np.array(1.))[0]

    def K(self,x,r,a):
        r = np.broadcast_to(r,x.shape[:-1])
        q = x-self.h*I[r]/2
        w = q@self.A.T
        out = np.zeros(x.shape+(4,))
        for i in range(4):
            if not (r==i).any():
                continue
            p = w[r==i]
            word = list(np.flatnonzero(self.A[:,i]))
            def path(steps):
                R, pos = I, p
                for l in steps:
                    R = R@self.edge(pos+self.h*I[l]/2,l,a)
                    pos = pos+self.h*I[l]
                return R
            R = path(word)
            if self.mode == "reverse":
                R = path(word[::-1])
            if self.mode == "alternating":
                mask = (np.rint(q[r==i][:,0]/self.h).astype(int)%3 == 0)
                R = np.where(mask[:,None,None],R,path(word[::-1]))
            out[r==i] = 2*np.linalg.solve(R+I,R-I)
        return out


def measure(F,x):
    e,k,p,y = site_rows(F,x,F.h,eta,(0,15))
    return np.array([abs(e).max(),abs(k).max()*F.h,abs(p).max(),abs(y).max()])


for scalar in (False,True):
    for mode in ("base","forward","reverse","alternating","literal"):
        if not scalar and mode=="literal":
            continue
        series = []
        for j in (5,7,9,11):
            h = 2.**-j
            R = Curved(h,scalar,mode)
            series.append(measure(R,h*np.arange(3)[:,None]*I[0]))
        series = np.array(series)
        print("matter" if scalar else "vacuum",mode,
              " ".join("%.2e"%t for t in series.max(axis=1)),
              "last e K Phi y", " ".join("%.2e"%t for t in series[-1]))
        if mode in ("base","forward","reverse"):
            assert series[-1].max()<3e-4 and series[-1].max()<series[0].max()/25
        elif mode=="literal":
            assert series[-1,1]>.45
        else:
            assert series[-1,0]>.18

# Exact abelian failure of inversion for one choice of paths.
X,Z=sp.symbols("X Z")
M=sp.Matrix([[1+X+X**2, X**3*(1+Z)],[1+X,X**2]])
assert sp.factor(M.det()-X**2*(1-X*Z-X**2*Z))==0
assert sp.rem(M.det().subs(Z,-1), X**2+X+1, X)==0
print("word matrix:",sp.factor(M.det()))

# Eliminate the linear terms in n for a K-row; and the oscillating ones
# for a y-row. Laurent variables X (direction t) and Z (direction u).
D=lambda n: Z*X**n-1/(Z*X**n)
T=lambda n: D(n+2)-2*D(n+1)+D(n)
H=sp.factor((1+X)*(T(1)-X**-1*T(0)))
assert sp.simplify(H-Z*(X-1)**3*(X+1)**2/X)==0
C=lambda n: 2+Z*X**n+1/(Z*X**n)
F=sp.factor((X-1/X)*(C(2)-(X+1/X)*C(1)+C(0)))
assert sp.simplify(F-2*(X-1/X)*(2-X-1/X))==0
print("K operator:",H,"scalar operator:",F)

class Fold:
    def __init__(self, h, shift):
        self.h = h
        self.A = I.copy()
        self.A[0,1] = shift

    def e(self,x):
        d = (x@self.A.T)[...,:2]-np.array([1/3,1/5])
        a,b = d[...,0],d[...,1]
        f = np.zeros(x.shape+(4,))
        f[...,0,2] = f[...,3,3] = 1
        f[...,1,0] = np.sign(a)
        f[...,1,1] = -np.sign(b)
        f[...,2,0] = (np.sign(a+b)-np.sign(a-b))/np.sqrt(2)
        f[...,2,1] = (np.sign(a+b)+np.sign(a-b))/np.sqrt(2)
        return f@self.A

    def K(self,x,r,a):
        return np.zeros(x.shape+(4,))
    def phi(self,x,a):
        return 0*x[...,0]
    def y(self,x,a):
        return 0*x

for j in (5,8,11):
    h=2.**-j
    vals=[]
    for shift in (0,2):
        rec=Fold(h,shift)
        p=h*np.array([[i,k,0,0] for i in range(-2,3) for k in range(-2,3)])
        x=p+h*np.floor(np.array([1/3,1/5,0,0])/h)
        vals.append(h*measure(rec,x@np.linalg.inv(rec.A).T).max())
    assert vals[0]<1e-12 and vals[1]>.1
    print("fold in step units", j, "base < 1e-12, shear %.4f"%vals[1])
