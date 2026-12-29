"""C6. Transverse tail of an exact flat connection in a continuous frame."""
from itertools import product
from pathlib import Path
import sys

import numpy as np
import sympy as sp

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'B4-09'))
from rows import site_rows


def exact():
    # Two generators of SO(3) and the Cayley prefactor.
    a, b, p = sp.symbols('a b p', real=True)
    I = sp.eye(3)
    A = sp.Matrix([[0, 0, 0], [0, 0, -1], [0, 1, 0]])
    B = sp.Matrix([[0, 0, 1], [0, 0, 0], [-1, 0, 0]])
    R = I + sp.sin(a)*A + (1-sp.cos(a))*A**2
    D = R*B*R.T-B
    assert sp.trigsimp(sp.trace(D.T*D)/2 - (2-2*sp.cos(a))) == 0
    assert ((R-I)*(1+sp.cos(a))-sp.sin(a)*A*(R+I)).applyfunc(sp.trigsimp).is_zero_matrix
    assert sp.expand(((p+b)**2+(p-b)**2)/2-p**2-b**2) == 0
    print('exact: adjoint chord, Cayley and pair average OK')


def check_rigidity():
    # T[i,j,k] denotes the formal derivative in direction k of A[i,j].
    T = {ijk: sp.Symbol('t%d%d%d' % ijk) for ijk in product(range(4), repeat=3)}

    def sym(i, j, k):
        return T[i,j,k]+T[j,i,k]

    def curl(i, j, k):
        return T[i,k,j]-T[i,j,k]

    for i,j,k in T:
        rhs = (sym(i,j,k)+sym(i,k,j)-sym(j,k,i)
               -curl(i,j,k)-curl(j,k,i)-curl(k,j,i))
        assert sp.expand(rhs-2*T[i,j,k]) == 0
    print('exact: identity (26), 64 derivatives OK')


def check_cutoffs():
    n = 8
    a = np.zeros((4, n, n, n), dtype=np.int64)
    a[:, 2:-2, 2:-2, 2:-2] = np.random.default_rng(42).integers(
        -20, 21, size=(4, n-4, n-4, n-4))

    def delta(u, i):
        return np.roll(u, -1, axis=i)-u if i < 3 else np.zeros_like(u)

    def curl(v, i, j):
        return delta(v[j], i)-delta(v[i], j)

    for r, x in enumerate(np.indices((n, n, n))):
        for t in range(4):
            if t != r:
                rhs = curl(x*a, r, t)-x*curl(a, r, t)
                assert np.array_equal(np.roll(a[t], -1, axis=r), rhs)
    print('exact: cutoffs, including the passive component OK')


def angle(x, j):
    y = np.zeros_like(x)
    for m in range(j):
        z = 2**m*x
        y += 2**(-m/2)*abs(z-np.rint(z))
    return y/8


def rotation(i, j, a):
    R = np.broadcast_to(np.eye(4), a.shape+(4, 4)).copy()
    R[...,i,i] = R[...,j,j] = np.cos(a)
    R[...,j,i] = np.sin(a)
    R[...,i,j] = -np.sin(a)
    return R


def frame(x,j):
    return (rotation(1,2,x[...,2]/8) @ rotation(2,3,angle(x[...,0],j))
            @ rotation(3,1,angle(x[...,1],j)))


def edge(x, r, j):
    H = frame(x,j)
    G = frame(x+2.**(-j)*np.eye(4)[r],j)
    return H @ G.swapaxes(-1,-2)


def cayley(R):
    return 2*np.linalg.solve(R+np.eye(4), R-np.eye(4))


class Grid:
    def __init__(self,j):
        self.j = j
        self.E = np.eye(4)[:,[1,2,3,0]].copy()
        self.E[:,3] *= -1
        self.E[1:,:3] = [[1.,.08,-.1],[.12,.98,.07],[.04,.15,1.02]]
    def e(self,p):
        return frame(p,self.j) @ self.E
    def K(self,p,r,a):
        return cayley(edge(p-2.**(-self.j-1)*np.eye(4)[r],r,self.j))
    def phi(self,p,a): return np.zeros(p.shape[:-1])
    def y(self,p,a): return np.zeros(p.shape[:-1]+(4,))


def compare():
    for j in (3,5,7):
        x = np.random.default_rng(123).integers(0,2**j,(10,4))*2.**(-j)
        g = Grid(j)
        assert np.allclose(g.e(x),Grid(j+1).e(x),atol=1e-14,rtol=0)
        for r in range(4):
            P = edge(x,r,j+1) @ edge(x+2.**(-j-1)*np.eye(4)[r],r,j+1)
            assert np.max(abs(P-edge(x,r,j)))<1e-13
        rows = site_rows(g,x,2.**(-j),np.diag([1.,-1.,-1.,-1.]),(0,15))
        assert max(np.max(abs(u)) for u in rows)<1e-9
    print('sample: both fields, all corners, old sites and edge products OK')


def tail(j):
    # Two-dimensional periodic section at x2=0. Axial coordinates
    # identify the norm of a skew matrix with Frobenius / sqrt(2).
    n = 2**j
    f = angle(np.arange(n)/n,j)
    d = np.roll(f,-1)-f
    t = -2*n*np.tan(d/2)
    L = np.stack([np.cos(f),np.sin(f)],axis=1)
    W = L[:,None,:]*t[None,:,None]
    curl = np.roll(W,-1,axis=0)-W
    rms = np.sqrt((curl**2).sum(2).mean())
    assert rms >= 1/(128*2)
    k = np.abs(np.exp(2j*np.pi*np.fft.fftfreq(n))-1)**2
    r2 = k[:,None]+k[None,:]
    F = np.fft.fft2(curl,axes=(0,1))/n**2
    mask = r2 >= (32/n)**2
    tail2 = ((abs(F)**2).sum(2)[mask]/r2[mask]).sum()
    assert tail2>1e-6
    print('n=%3d curl %.7f projected tail norm (R=32) %.7f'%(n,rms,np.sqrt(tail2)))


if __name__ == '__main__':
    exact()
    check_rigidity()
    check_cutoffs()
    compare()
    for j in range(5,10):
        tail(j)
