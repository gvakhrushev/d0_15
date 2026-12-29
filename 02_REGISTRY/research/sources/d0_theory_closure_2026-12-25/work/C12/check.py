"""Independent checks for C12. No enumeration of generic waves."""
from fractions import Fraction as Q
from itertools import product
from pathlib import Path
import sys
import numpy as np
import sympy as sp

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "B4-09"))
from rows import site_rows

z = sp.Symbol("z")
V = sp.Matrix([[u**n * n**j for u in (1/z, 1, z) for j in (0, 1)]
               for n in range(1, 7)])
det = sp.factor(V.det(method="domain-ge"))
print("six coefficients:", det)
assert sp.simplify(det**2-(z-1)**24*(z+1)**8/z**16) == 0
for d in range(1,5):
    count = 0
    for q in product(range(2), repeat=d):
        if any(q):
            for shift in product(range(2), repeat=d):
                # Units pi/2
                assert any((x+2*y)%2 for x,y in zip(q,shift))
                count += 1
    print("d",d,"nonzero parity preimages",count)

def bump(t):
    u = 16*abs(t)-1
    assert 0 < u < 1
    return 1-u**5*(126+u*(-420+u*(540+u*(-315+70*u))))

def diff(offset):
    val = lambda i: bump((Q(-12)+offset+i)/128)
    return val(2)-val(-2)-2*(val(1)-val(-1))

a = diff(Q(1,3))
assert a == diff(Q(-1,3)) and a != 0
print("last strip, both residues:",a)

# Direct K row on the exact local patch of the complete construction.
# w=1 in local units. All earlier strips of this group contribute constants.
class Local:
    def __init__(self, shear, m, sign):
        self.m = m
        self.A = np.eye(4)
        self.A[0,1] = shear
        self.shift = -12+sign/3
        self.h = 2.**(-m-10)
        u = np.log1p(1/65)
        self.a = np.array([np.cosh(u)-1,np.sinh(u),0,0])/m

    def e(self,p):
        x = p@self.A.T
        u = np.clip(abs(x[...,0]/self.h+self.shift)/8-1,0,1)
        f = 1-u**5*(126+u*(-420+u*(540+u*(-315+70*u))))
        E = np.broadcast_to(np.eye(4), p.shape+(4,)).copy()
        E[..., :,0] += (self.m-1+f)[...,None]*self.a
        E[..., 2,2] += x[...,2]/32
        return E@self.A

    def K(self,p,r,a):
        return np.zeros(p.shape+(4,))

    def phi(self,p,a):
        return 0*p[...,0]

    def y(self,p,a):
        return p*0

for m in (4,8,12):
    ratios = []
    for sign in (-1,1):
        for shear in (0,2):
            rec = Local(shear,m,sign)
            k = site_rows(rec,np.zeros((1,4)),rec.h,np.diag([1.,-1,-1,-1]))[1]
            size = abs(k[0,0,3]).max()*rec.h**2
            if not shear:
                assert size < 1e-12
            else:
                ratios.append(size/abs(rec.a[1]))
    assert min(ratios)>1e-4 and abs(ratios[0]-ratios[1])<1e-9
    print("m",m,"K3 in step units / boost component: %.7f"%ratios[0])

# Right vs left action in the K-y block of a transformed basis.
A = sp.eye(4)
A[0,1] = 2
Y = sp.Matrix([1,0,0,0])
assert A.T*Y != Y
print("internal y under shear:", list(Y), "literal yA:",list(A.T*Y))
