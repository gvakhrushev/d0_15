"""D4. Stationary 3D, one meter. Verify identities in the frozen C2 symbol."""
from hashlib import sha256
from itertools import product
from pathlib import Path
from fractions import Fraction as F
import subprocess
import sympy as sp

here = Path(__file__).resolve().parent
ref = 'e9cc504e104f3378d4c4b54fc6c1c9fc94476bc1'
name = '02_REGISTRY/research/sources/d0_theory_closure_2026-12-25/work/C2/c2_symbol.py'
digest = '85751b00662d3c6ad564d8adae5ceba098b8e18470c257f8773c368aaeebab56'
path = here.parent/'C2'/'c2_symbol.py'
src = path.read_bytes() if path.is_file() and sha256(path.read_bytes()).hexdigest() == digest else (
    subprocess.check_output(['git', 'show', ref+':'+name], cwd=here))
assert sha256(src).hexdigest()==digest
ns = {'__name__': 'c2_frozen'}
exec(compile(src, name, 'exec'), ns)
g=sp.Matrix(4,4,lambda i,j:sp.Symbol('g%d%d'%(min(i,j),max(i,j))))
s=sp.Matrix([*sp.symbols('s0:3'),0])
c=[*sp.symbols('C0:3'),1]
t=[*sp.symbols('t0:3'),0]
H=ns['compact'](g,s,c,t)
cols=[17+6*i+j for i in range(3) for j in (2,4,5)]+[44]
H10=H[cols,cols]
assert sp.expand(H10.det())==768*g[3,3]**10
print('time reading plus nine boosts: det',H10.det())
# A spatial rotation in the frame e_3 is an X with X g e_3=0.
for j in range(3):
    for a,b in ((0,1),(0,2),(1,2)):
        v=sp.zeros(45,1)
        u=sp.eye(4)[:,a]*g[3,3]-sp.eye(4)[:,3]*g[3,a]
        w=sp.eye(4)[:,b]*g[3,3]-sp.eye(4)[:,3]*g[3,b]
        X=u*w.T-w*u.T
        for k,(l,r) in enumerate(ns['pairs']):
            v[17+6*j+k]=X[l,r]
        assert all(sp.expand(x)==0 for x in H[cols,:]*v)
print('homogeneous subsystem: all nine independent rotation columns cancel')
x=sp.Matrix(sp.symbols('w0:28'))
X=[]
for i in range(4):
    X.append(sum((x[6*i+j]*B for j,B in enumerate(ns['skew'])),sp.zeros(4)))
z=x[24:,:]
U=sum((X[i][:,i] for i in range(4)),sp.zeros(4,1))
answer=H[:17,17:]*x
E=sp.Matrix(4,4,answer[:16])
P=answer[16]
assert sp.expand(E.trace()-P+4*s.dot(U))==0
den=sum(s[i]**2*(sum(c)-c[i]) for i in range(3))
assert sp.expand(s.dot(E*s)-s.dot(s)*P-den*s.dot(z))==0
eq=E[3,:]-2*s.T*X[3]+sp.Matrix([[0,0,0,2*s.dot(U)+s.dot(z)]])
assert all(sp.expand(a)==0 for a in eq)
print('trace, double contraction and row 3: 28 inputs, independent phases, exact')
B=X[3]
a=sp.Matrix([B[1,2],B[2,0],B[0,1]])
v=B[:3,3]
p=s[:3,:]
w=a+v
assert (p.cross(B[:3,:3]*p)-p*p.dot(a)+p.dot(p)*a).applyfunc(sp.expand).is_zero_matrix
got=p*(p.dot(w)-s.dot(B[:,3]))-p.cross(B[:3,:3]*p)
assert (got-p.dot(p)*a).applyfunc(sp.expand).is_zero_matrix
print('recover temporal skew matrix from its contraction and R+V: exact')
for signs in product((0,1),repeat=3):
    if not any(signs):
        continue
    for e in product((0,1),repeat=3):
        # child of a parity point
        k=tuple(a+2*b for a,b in zip(signs,e))
        assert any(i%2==1 for i in k)
for rotation in (1,-1):
    for v0 in ((1,2,3),(1,0,0)):
        q=sp.Matrix(v0)*rotation
        a0=q
        v0=sp.Matrix([2,-1,0])
        if q.dot(v0):
            v0=sp.Matrix([0,1,2])
        assert q.dot(v0)==0 and q.cross(a0).is_zero_matrix
        assert (a0+v0).dot(a0+v0)==a0.dot(a0)+v0.dot(v0)
print('7 nonzero parity points, 56 children; longitudinal / transverse controls')
# The level shift matters. Oscillating temporal rotations with sum zero
# have zero contraction on the coarse parity grid but not on the children.
missing=[sp.Matrix([1,0,0]),sp.Matrix([0,0,1])]
for a0 in missing:
    v0=-a0
    for child in product((-1,1),repeat=2):
        q=sp.Matrix([*child,0])
        assert q.dot(v0) or any(q.cross(a0))
print('parity control: R+V=0 on its own does not suffice')
# Near a first bad box of m grid steps, cover a fourfold enlarged box
# on a fixed child grid by boxes of floor(m/2) steps.
for k in range(5):
    for m in range(4,37):
        width=m//2
        N=(2**k*4*m+width-1)//width
        assert F(N**3*m*2**k,width) <= 3*13**3*2**(4*k)
print('D4 passive identities OK')
