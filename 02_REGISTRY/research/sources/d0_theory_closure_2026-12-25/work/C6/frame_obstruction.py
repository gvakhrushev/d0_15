"""C6. Flat rotations in spatial planes. Algebra and finite stencil tests.
Run with python3 -B from the C6 directory. No data files required.
"""
import sys
from fractions import Fraction as Fr
from pathlib import Path

import numpy as np
import sympy as sp

sys.path.insert(0, str(Path(__file__).resolve().parents[1]/"B4-09"))
from rows import site_rows


def algebra():
    # Polynomial identities, with s/h any integer in the telescoping proof.
    z = sp.Symbol("z")
    for n in [1, 2, 4, 8, 16, 32, 64]:
        P = 2*sum(z**(-2*k-1) for k in range(n))
        assert sp.expand((z-z**-1)*P/2-1+z**(-2*n)) == 0
    assert sp.expand((1+z)*(z-z**-1)/4-(z-1) - (z-1)**3/(4*z)) == 0
    # Complementary-minor form. Nonconstant columns 0,1. The column
    # depending only on x2 can be frozen in derivatives along 0,1.
    f = sp.Matrix(4, 4, sp.symbols("f:16"))
    d = [sp.Matrix(4, 4, lambda i,j: sp.Symbol('u%d%d%d' % (i,min(j,r),max(j,r)))
                   if j < 2 else 0) for r in (0,1)]
    for a in range(4):
        for b in range(a+1,4):
            for t in range(4):
                total = 0
                for r in (0,1):
                    if r == t:
                        continue
                    C = (-1)**(r+t+a+b)*f.extract(
                        [i for i in range(4) if i not in (a,b)],
                        [i for i in range(4) if i not in (r,t)]).det()
                    total += (1 if r<t else -1)*sum(
                        C.diff(f[i,j])*d[r][i,j] for i in range(4) for j in (0,1))
                assert sp.expand(total) == 0
    print("symbolic: central primitive, trapezoid defect, 24 minor divergences OK")


# Polynomial transition with derivatives through order four vanishing at ends.
def cut(x):
    z = np.clip(2*np.abs(x)-1,0.,1.)
    return 1-z**5*(126+z*(-420+z*(540+z*(-315+70*z))))


def bump(x):
    return cut(8*x)


def piece(u,v,s,w,h,correct=True):
    """Two columns of the fast x slow y gradient, s/h an integer."""
    n = int(round(s/h))
    x = u/s
    P = sum(2*h*bump(x-(2*j+1)/n) for j in range(n))
    dc = (cut((v+h)/w)-cut((v-h)/w))/(2*h)
    f = (bump(x)-bump(x-2))*cut(v/w)
    return f, P*dc if correct else np.zeros_like(f)


def scaling():
    s, w = 1.,16.
    X,Y = np.meshgrid(np.linspace(-.25,2.25,81),np.linspace(7.,17.,21))
    out = []
    for n in (16,32,64,128,256):
        h = s/n
        a,b = piece(X,Y,s,w,h)
        ax,bx = piece(X+h,Y,s,w,h)
        ay,by = piece(X,Y+h,s,w,h)
        bx0 = piece(X-h,Y,s,w,h)[1]
        ay0 = piece(X,Y-h,s,w,h)[0]
        central = np.max(np.abs(bx-bx0-ay+ay0))/(2*h)
        trap = np.max(np.abs(a+ax+bx+piece(X+h,Y+h,s,w,h)[1]-
                            ay-piece(X+h,Y+h,s,w,h)[0]-b-by))/(2*h)
        assert central < 2.e-11
        out.append(trap)
    assert out[-1] < out[0]/100
    print("one strip, trap curl (16..256):", " ".join("%.4g"%v for v in out))


I = np.eye(4)
ETA = np.diag([1.,-1.,-1.,-1.])
E = I[:,[1,2,3,0]].copy()
E[:,3] *= -1
E[1:3,0:2] = [[1.,.12],[.19,.96]]
E[3,:2] = [-.08,.1]
s,w,angle = 1.,16.,.034
c = np.array([1/3,1/3])
def rotation(x):
    g = np.broadcast_to(I,x.shape+(4,4)).copy()
    g[...,1,1] = g[...,2,2] = np.cos(x)
    g[...,1,2] = -np.sin(x)
    g[...,2,1] = np.sin(x)
    return g
def phase(p):
    return -angle*np.prod(bump((p[...,:2]-c)/s),axis=-1)


class Record:
    def __init__(self,h,correct=True):
        self.h, self.correct = h,correct
    def e(self,p):
        f = np.broadcast_to(E,p.shape[:-1]+(4,4)).copy()
        for r,t in [(0,1),(1,0)]:
            a,b = piece(p[...,r]-c[r],p[...,t]-c[t],s,w,self.h,self.correct)
            d = (rotation(np.array(angle))-I)@E[:,r]
            f[...,r] += a[...,None]*d
            f[...,t] += b[...,None]*d
        f[...,2] *= (1+.001*p[...,2])[...,None]
        return rotation(phase(p))@f
    def K(self,p,r,a):
        q = self.h/2*I[r]
        A = phase(p-q)-phase(p+q)
        J = np.zeros((4,4))
        J[2,1],J[1,2]=1.,-1.
        return (2*np.tan(A/2))[...,None,None]*J
    def phi(self,p,a): return np.zeros(p.shape[:-1])
    def y(self,p,a): return np.zeros(p.shape[:-1]+(4,))


def direct():
    # Include the core and the cutoff, with actual nonzero angle increments.
    for n in (16,32,64):
        h = s/n
        x = np.array([[i,j,.0,.0] for i in (.235,.25,.35,.41,.46,2.23,2.4)
                      for j in (.22,.35,.43,10.,12.,13.2)])
        x = np.rint(x/h)*h
        def residual(correct):
            e,k,p,y = site_rows(Record(h,correct),x,h,ETA,(0,15))
            return [float(np.max(np.abs(v))) for v in (e,k,p,y)]
        ge,gk,gp,gy = residual(True)
        bad = residual(False)[1]
        assert max(ge,gk,gp)<1e-9 and bad>1.e-4 and gy>1.e-10
        print("site_rows n=%d: e,K,Phi < 1e-9, y %.4g; missing transverse column K %.4g"%(n,gy,bad))
    # Test the edge transfer with a varying frame at the midpoint.
    h = 1/32
    u = np.arange(-3,5)*h + 11*h
    grid = np.stack([u,np.full_like(u,11*h),0*u,0*u],axis=1)
    def edge(p,h):
        k = Record(h).K(p+h*I[0]/2,0,0)
        return np.linalg.solve(I-k/2,I+k/2)
    err = np.max(np.abs(edge(grid,h)-edge(grid,h/2)@edge(grid+h*I[0]/2,h/2)))
    assert err < 1e-13 and np.max(np.abs(edge(grid,h)-I)) > .001
    print("edge product at old nodes: error < 1e-13")


def storage():
    for l in range(16):
        for m in range(l+1):
            z = (Fr(2**m,3) + 2**m * 13)
            assert abs(z-round(z)) == Fr(1,3)
    # Include h>s, where the pulse was not stored on the coarser grid.
    def data(x,y,h):
        if h>s:
            return np.zeros((2,x.size))
        return np.stack(piece(x,y,s,w,h))
    ratios=[]
    for j in range(-2,9):
        h=2.**(-j)
        x,y = np.meshgrid(h*np.arange(-1,int(3/h)+2),h*np.arange(int(8/h),int(16/h)+1, max(1,int(.25/h))))
        x=x.ravel()-c[0]
        y=y.ravel()-c[1]
        err = np.max(np.abs(data(x,y,h)-data(x,y,h/2)))
        ratios.append(w*err/h)
    print("old columns w*error/h, h=s/16,...,s/256:", " ".join("%.4g"%v for v in ratios[-5:]))
    assert max(ratios)>0 and ratios[-1]<ratios[-5]/4
    # The next inequality holds algebraically at every depth by taking
    # N >= 4**j * (2+64*sigma/(eps*P)), rounded up to a power of two.
    for j in range(1,21):
        P=Fr(1,2**(10*j))
        sigma=Fr(1,8*2**j)
        eps=Fr(1,2**j)
        A=64*sigma/(eps*P)
        N=1 << int(4**j*(2+A)).bit_length()
        K=-((-A*N)//1)
        assert (K+1)*4**j<=N*N and sigma/K<=eps*P/(64*N)
    print("third-offset grids and branching inequalities OK")


if __name__ == "__main__":
    algebra()
    scaling()
    direct()
    storage()
