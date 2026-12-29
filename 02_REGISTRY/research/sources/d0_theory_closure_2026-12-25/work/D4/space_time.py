"""D4. Four independent phases, the retained column, and the transverse estimate.
Run in the git checkout with the C2 source commit present and sympy installed.
"""
from hashlib import sha256
from itertools import product
from pathlib import Path
import subprocess
import sympy as sp

here = Path(__file__).resolve().parent
ref = 'e9cc504e104f3378d4c4b54fc6c1c9fc94476bc1'
name = '02_REGISTRY/research/sources/d0_theory_closure_2026-12-25/work/C2/c2_symbol.py'
digest = '85751b00662d3c6ad564d8adae5ceba098b8e18470c257f8773c368aaeebab56'
path = here.parent/'C2'/'c2_symbol.py'
if path.is_file() and sha256(path.read_bytes()).hexdigest() == digest:
    src = path.read_bytes()
else:
    src = subprocess.check_output(['git', 'show', ref+':'+name], cwd=here)
if sha256(src).hexdigest() != digest:
    raise ValueError("C2 source differs")
ns = {'__name__': 'c2_frozen'}
exec(compile(src, name, 'exec'), ns)
R = range(4)
u = sp.symbols('u0:4', nonzero=True)
g = sp.Matrix(4,4,lambda i,j: sp.Symbol('g%d%d' % (min(i,j),max(i,j))))
s = [(x**2 - x**-2)/(2*sp.I) for x in u]
c = [(x + x**-1)/2 for x in u]
C = [x*x for x in c]
t = sp.symbols('t0:4')
H = ns['compact'](g,s,C,t)
diag = sp.diag(*([1]*17 + [c[i] for i in R for _ in range(6)] + [1]*4))
Q = diag*H*diag
for i in R:
    for row in range(17+6*i,23+6*i):
        for col in range(41,45):
            w = sp.expand(Q[row,col])
            v = sp.cancel(w.coeff(t[i])/c[i])
            Q[row,col] = Q[col,row] = w.subs(t[i],0)+v*(u[i]-1/u[i])/(2*sp.I)
assert (ns['polarize'](g,u)-Q).applyfunc(sp.expand).is_zero_matrix
print('48 loops, four free half phases, free symmetric g, 45x45: exact')

# Rational row identities, including z=0 and the rank jump on lines.
v = sp.Matrix([1,2,4,8])
a = sp.Matrix(sp.symbols('a0:4'))
zeta = sp.Matrix(sp.symbols('b0:4'))
D = a.dot(v)*sp.eye(4)+a*v.T
assert sp.factor(D.det()) == 2*a.dot(v)**4
assert ((zeta*a.T+a*zeta.T)*v-D*zeta).applyfunc(sp.expand).is_zero_matrix
print('metric column det', sp.factor(D.det()))

# Independent minors and negative control at one parity point. W = c X.
def matrix_at(tan,metric):
    T = list(map(sp.Rational,tan))
    S = [2*x/(1+x*x) for x in T]
    CC = [1/(1+x*x) for x in T]
    M = ns['compact'](metric,S,CC,T)
    A = sp.Matrix(4,4,sp.symbols('A0:16'))
    vol = sp.trace(A)+sp.Symbol('p')
    E = (metric*A+A.T*metric)*v
    variables = [*A, sp.Symbol('p')]+list(sp.symbols('r0:28'))
    aug = sp.Matrix(E).jacobian(variables)
    J = sp.Matrix([vol]).jacobian(variables)
    # After the column the only freedom is rotation.  With J alone, three names remain.
    row = tuple(x.rank() for x in [M, M[16:,16:],M.col_join(aug),M.col_join(J)])
    line = len(set(x for x in CC if x!=1)) == 1
    assert row==(35 if line else 36,29,39,36), (tan,row)
    print('half-tangents',tan,'ranks H, H-, H+column, H+volume',row)


testg = sp.Matrix([[3,1,2,2],[1,3,0,3],[2,0,4,1],[2,3,1,2]])
for f in range(1,5):
    matrix_at([2]*f+[0]*(4-f),testg)
matrix_at([1,2,3,4],testg)
matrix_at([1,0,-2,1],testg)
par = Q.subs(dict(zip(u,[sp.I,1,1,1]))).subs(dict(zip(g,testg)))
assert par.rank()<35
print('parity control (pi,0,0,0) one-level rank',par.rank())

# A line restricted to each daughter either continues in that same direction
# up to a common reflection, or leaves the union. Test all signs at representative
# non-parity q. At parity, the reflected components are independent.
def on_line(k,mod):
    return len(set(min(q,mod-q) for q in k if q))==1
lines=[d for d in product((-1,0,1),repeat=4) if any(d) and next(x for x in d if x)==1]
assert len(lines)==40
for d in lines:
    assert sp.Matrix(d).dot(v)
    for q,n in [(2,9),(1,5),(1,3)]:
        fine=[tuple((q*d[i]+n*b[i])%(2*n) for i in R) for b in product((0,1),repeat=4)]
        assert sum(on_line(k,2*n) for k in fine)==2
print('40 lines, 16 children, three non-parity checks per line: exact')
# Roots of odd order remain distinct in characteristic two.
x=sp.Symbol('x')
for n in range(3,82,2):
    assert sp.gcd(sp.Poly(x**n-1,x,modulus=2),sp.Poly(x**(n-1),x,modulus=2)).is_one
print('odd-root reduction through 81 OK')

# A finite averaging filter of arbitrary cancellation order m.
for m,r in product([1,2,4,7],[2,5,11]):
    mean=sp.Poly(sum(x**i for i in range(r))/r,x)
    P=sp.Poly(1,x)-(sp.Poly(1,x)-mean)**m
    W,B=sp.div(sp.Poly(1,x)-P,sp.Poly((x-1)**m,x))
    assert B.is_zero
    size=lambda A:sum(abs(q) for q in A.all_coeffs())
    assert size(P)<=2**m-1 and size(P*(x-1))<=sp.Rational(2**(m+1),r)
    assert size(W)<=r**m
print('averages and powers of the difference: exact')
print('D4 space-time checks OK')
