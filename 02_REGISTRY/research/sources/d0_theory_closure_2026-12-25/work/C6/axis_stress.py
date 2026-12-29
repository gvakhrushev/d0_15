"""C6. Quadratic terms of the lifted dilation on the C2 limiting axis."""
from subprocess import check_output
import sympy as S

ref = 'e9cc504e104f3378d4c4b54fc6c1c9fc94476bc1'
path = '02_REGISTRY/research/sources/d0_theory_closure_2026-12-25/work/C2/c2_symbol.py'
ns = {}
exec(check_output(['git','show',ref+':'+path]),ns)
a,b = S.symbols('a b')
v = S.Matrix([0,a,b,0])
g = S.Matrix(4,4,lambda i,j:S.Symbol('g%d%d'%(min(i,j),max(i,j))))
links = []
for r in range(4):
    e = S.eye(4)[:,r]
    U = (e*v.T-v*e.T)/4 if r else S.zeros(4)
    links.extend(U[i,j] for i,j in ns['pairs'])
# Unit root for k0/2=pi/3. X0=0, other X=W.
H = ns['polarize'](g,[(1+S.sqrt(3)*S.I)/2,1,1,1])
K = S.Matrix([0]*17+links+[0]*4)
Y = S.Matrix([0]*41+list(v))
rot = S.simplify((K.T*H*K)[0])
matter = S.simplify((2*K.T*H*Y)[0])
d = (v.T*g*v)[0]
assert S.expand(4*rot+d)==0
assert S.expand(matter-d)==0
assert S.expand(-2*(rot+matter)+3*d/2)==0
print('Hessian in units v^T g v: KK = -1/4, 2Ky = 1, lifted dilation = -3/2')
# g has the physical active signature, v=(0,g02,-g01,0).
G = S.Matrix([[-5,1,1,0],[1,-2,0,0],[1,0,-3,0],[0,0,0,1]])
assert (-G[:3,:3]).is_positive_definite
w = S.Matrix([0,1,-1,0])
assert list(G*w)==[0,-2,3,0]
print('spatial sample: v^T g v =', (w.T*G*w)[0])
