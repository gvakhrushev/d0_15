"""C6. Independent forward variation versus all four corners in rows.py."""
from pathlib import Path
import sys
from itertools import permutations, product
import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"B4-09"))
from rows import site_rows

eta = np.diag([1.,-1.,-1.,-1.])
I = np.eye(4)
h = .31
n = 3
rng = np.random.default_rng(112)
N = n**3
X = np.array([(*x,0) for x in product(range(n),repeat=3)])
def ix(x):
    return (np.rint(x[..., :3]/h).astype(int)%n) @ np.array([n*n,n,1])
def rnd(*dims):
    return rng.normal(size=(N,*dims))
def T(a):
    return a.swapaxes(-1,-2)
def mv(a,b):
    return (a@b[...,None])[...,0]
def outer(a,b):
    return a[..., :,None]*b[...,None,:]
def lift(A,U):
    return (A@U@eta+U@eta@T(A)-np.trace(A,axis1=-2,axis2=-1)[...,None,None]*U@eta)@eta
E = I[:,[1,2,3,0]].copy()
E[:,0] *= -1
e = E+.055*rnd(4,4)
p = .21*rnd(2)
y = rnd(2,4)
k = .042*rnd(2,4,4,4)
k = (k-T(k))@eta
A = rnd(4,4)
dy = mv(A[:,None],y)-np.trace(A,axis1=1,axis2=2)[:,None,None]*y
dk = lift(A[:,None,None],k)
class Grid:
    def e(self,x): return e[ix(x)]
    def phi(self,x,a): return p[ix(x),a]
    def y(self,x,a): return y[ix(x),a]
    def K(self,x,r,a): return k[ix(x-h*I[r]/2),a,r]
ge,gk,gp,gy = site_rows(Grid(),h*X,h,eta,(0,1))
raw = (ge*(A@e)).sum()
ym = (gy*dy.swapaxes(0,1)).sum()
km = .5*((gk)*(eta@dk.swapaxes(0,1))).sum()
b = np.linalg.inv(e)
rot = mat = 0.
for a,(r,t),s,u in product(range(2),permutations(range(4),2),(-1,1),(-1,1)):
    B = (s*u*np.linalg.det(e))[:,None,None]*(outer(b[:,r],b[:,t])-outer(b[:,t],b[:,r]))
    P = I
    dP = np.zeros_like(e)
    x = X.copy()
    rem = np.zeros((N,4))
    for d,sign in [(r,s),(t,u),(r,-s),(t,-u)]:
        z = x+sign*I[d]
        j = ix(h*(x if sign>0 else z))
        L = np.linalg.inv(I-sign*k[j,a,d]/2)
        R = L@(I+sign*k[j,a,d]/2)
        dR = sign/2*L@dk[j,a,d]@(I+R)
        for v,U,V in [(x,P,dP),(z,P@R,dP@R+P@dR)]:
            m = ix(h*v)
            w = sign*h/2*np.exp(p[m,a]-p[:,a])
            rem += w[:,None]*mv(V+U@A[m]-A@U,e[m,:,d])
        P,dP = P@R,dP@R+P@dR
        x = z
    rot += (B*((dP-lift(A,P-I))@eta)).sum()
    mat += (B*outer(rem,y[:,a])).sum()
rot /= 32*h*h
mat /= 32*h*h
err = abs(raw+km+ym-rot-mat)
print('e K y | rotation matter',*(round(float(x),8) for x in (raw,km,ym,rot,mat)))
print('full identity error < 1e-10:',bool(err<1e-10))
assert err<1e-10

# Check the two adjoint averages at K=0 separately.
# D_t labels the beginning of the positive edge t.
biv = np.linalg.det(e)[:,None,None,None,None]*(
    b[:,:,None,:,None]*b[:,None,:,None,:]-b[:,:,None,None,:]*b[:,None,:,:,None])
def shift(f,r,s):
    return f[ix(h*(X+s*I[r]))]
def central(f,r):
    return (shift(f,r,1)-shift(f,r,-1))/(2*h)
def avg(f,r):
    return (f+shift(f,r,1))/2
psi = rnd(4)
ell = np.exp(p[:,0])
U = ell[:,None,None]*e
q = rnd(4,4,4)
q = (q-T(q))@eta
left = right = 0.
for r,t in permutations(range(4),2):
    B = biv[:,r,t]
    test = mv(B,psi)
    right -= (avg(central(test,r),t)*avg(U[:,:,t],t)).sum()/4
    left -= (avg(central(B,r),t)*(q[:,t]@eta)).sum()/4
k[:] = 0
_,_,_,gy = site_rows(Grid(),h*X,h,eta,(0,))
matter_err = abs((gy[0]*psi*ell[:,None]).sum()-right)
y[:] = 0
_,gk,_,_ = site_rows(Grid(),h*X,h,eta,(0,))
curl_err = abs(.5*h*(gk[0]*(eta@q)).sum()-left)
print("adjoint errors below 1e-10",bool(max(curl_err,matter_err)<1e-10))
assert max(matter_err,curl_err)<1e-10

# Signature check only, without rerunning the one-level search.
from chain_gain import reper
E = reper(8).copy()
E[0,1] -= .22966
eig = np.linalg.eigvalsh(np.linalg.inv(E.T@eta@E)[:3,:3])
assert eig[0] < 0 < eig[-1]
print('SPECIAL active signature', [round(float(x),5) for x in eig])
