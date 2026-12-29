"""C5. Exact checks against the pinned 48-loop polarization in C2."""
from subprocess import check_output
from itertools import product
import sympy as S

ref = 'e9cc504e104f3378d4c4b54fc6c1c9fc94476bc1'
path = '02_REGISTRY/research/sources/d0_theory_closure_2026-12-25/work/C2/c2_symbol.py'
ns = {}
exec(check_output(['git','show',ref+':'+path]),ns)
compact, pairs = ns['compact'], ns['pairs']
g = S.Matrix(4,4,lambda i,j:S.Symbol('g%d%d'%(min(i,j),max(i,j))))
U = S.symbols('u:4')
s = [(x**2-x**-2)/(2*S.I) for x in U]
c = [(x+1/x)/2 for x in U]
D = S.diag(*([1]*17+[x for x in c for _ in range(6)]+[1]*4))
t = S.symbols('t:4')
H = D*compact(g,s,[x*x for x in c],t)*D
for r in range(4):
    for j in range(17+6*r,23+6*r):
        for i in range(41,45):
            H[i,j] = H[j,i] = S.cancel(H[i,j].subs(t[r],s[r]/(2*c[r]**2)))
assert (ns['polarize'](g,U)-H).applyfunc(S.expand).is_zero_matrix
print('48 loops, 4 free phases, 2025 entries OK')
a,b = S.symbols('a b')
v = S.Matrix([0,g[0,2]*a+g[0,3]*b,-g[0,1]*a,-g[0,1]*b])
L = g*v
q = S.sqrt(3)/2
B = S.zeros(4)
W = [0]*6
for j in range(1,4):
    B[0,j] = L[j]/(4*q)
    for i in range(1,4):
        B[i,j] = -v[i]*g[0,j]/q
    e = S.eye(4)[:,j]
    w = (e*v.T-v*e.T)/4
    W.extend(w[i,l] for i,l in pairs)
M = compact(g,[q,0,0,0],[S.Rational(1,4),1,1,1],[2*q,0,0,0])
R = M*S.Matrix([*B,0,*W,*v])
for j in range(1,4):
    R[41+j] -= 3*L[j]/4
assert R.applyfunc(S.expand).is_zero_matrix and S.expand(B.trace())==0
print('45 axis rows OK, generic symmetric metric')
# Generic names
s = S.symbols('s:4')
c = S.symbols('c:4')
d = S.symbols('d:4')
A = S.Matrix(4,4,lambda i,j:d[i]*s[j]/s[i])
M = compact(g,s,c,[0]*4)
Y = M*S.Matrix([*A,-sum(d)]+[0]*28)
for i in range(4):
    Y[41+i] -= s[i]*sum((sum(c)-c[j])*d[j] for j in range(4))
assert Y.applyfunc(S.expand).is_zero_matrix
signs=[(1,1,1,-1),(1,1,-1,1),(1,-1,1,1),(1,-1,-1,-1)]
assert S.Matrix(signs).det()!=0
print('name identity OK, lateral sign determinant', S.Matrix(signs).det())
# Physical TT
x = S.symbols('x')
G = S.diag(1+x,-1,-1,-1)
N = compact(G,[q,q,0,0],[S.Rational(1,4)]*2+[1,1],[2*q,2*q,0,0])
V = S.zeros(45,1)
V[11]=V[14]=1/q
V[31]=V[36]=-1
V[33]=V[38]=1
assert (N.subs(x,0)*V).is_zero_matrix
assert (V.T*N.diff(x)*V)[0]==4
print('TT: Mv=0, v^T M_g00 v=4')
