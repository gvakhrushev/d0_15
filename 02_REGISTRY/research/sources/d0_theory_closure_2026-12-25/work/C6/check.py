"""C6. Internal response and exact refinement checks."""
import sympy as S
from subprocess import check_output
ref = 'e9cc504e104f3378d4c4b54fc6c1c9fc94476bc1'
path = '02_REGISTRY/research/sources/d0_theory_closure_2026-12-25/work/C2/c2_symbol.py'
ns = {}
exec(check_output(['git','show',ref+':'+path]),ns)
s = S.Matrix(S.symbols('s:4'))
g = S.diag(*S.symbols('g:4', nonzero=True))
H = ns['compact'](g,s,[1]*4,[0]*4)
B = H[17:,17:]
assert S.factor(B.det()) == 81*2**24*g.det()**7
U = -B.inv()*H[17:,16]
assert (U[-4:,:]-4*g.inv()*s).applyfunc(S.cancel).is_zero_matrix
print('internal 28x28 determinant OK, z_minus = 4 inv(g) s p_minus')
# Linearized boundary of 2x2 cells, including a passive direction
x,y = S.symbols('x y')
a,b = S.symbols('a b')
fine = (x-1)*b-(y-1)*a
coarse = (x*x-1)*(1+y)*b-(y*y-1)*(1+x)*a
assert S.expand(coarse-(1+x)*(1+y)*fine)==0
assert S.expand(coarse.subs(y,1)-2*(1+x)*fine.subs(y,1))==0
print('four plaquettes including passive plane OK')
# Continuous fields can have a nonzero quadratic commutator.
# On 2^j sites all coarser cosine frequencies are orthogonal.
# Use cosines, with the Nyquist mode counted separately.
for j in (6,10,14,18):
    # Mean |Delta f|^2 / h, f=sum 2^(-m/2)cos(2^m 2pi x)
    import math
    value = 8 + sum(2**r*(1-math.cos(2*math.pi/2**r)) for r in range(2,j+1))
    assert 8 <= value < 18
    print('j',j,'mean square increment / h',round(value,6))
