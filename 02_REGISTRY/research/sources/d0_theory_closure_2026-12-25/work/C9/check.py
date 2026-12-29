"""C9. Exact identities and finite controls. Python 3 with SymPy."""
from fractions import Fraction as F
from itertools import product
import sympy as s

# Coordinates A_rt = w_r^{rt} grouped by t, divided by common factors.
g, c, Y, t = s.symbols("g c Y t", nonzero=True)
u = s.Matrix(s.symbols("u:3"))
b = g*c*Y*s.ones(3, 1)-t*u
H = g*(s.eye(3)-s.ones(3))
N = 3*g*c**2*Y**2/2-t*c*Y*sum(u)+t**2/g*(sum(u)**2/2-u.dot(u))
assert s.expand(-(b.T*H.inv()*b)[0]-N) == 0
print("Schur: 4 times stationary value = N")
for n in range(4):
    V = s.ones(n)/2-s.eye(n)
    assert V.det() == (-1)**n*(1-s.Rational(n, 2))
    print("m =", n+1, "det V =", V.det())

x, y, z, p, q = s.symbols("x y z p q")
C = [x, y, z]
B = [(1+a)*(4+sum(C)-a) for a in C]
# p0=1, p1=p, p2=0. Eliminate u0 by the border before differentiating.
U = [-p*B[1]/B[0], s.Integer(1), s.Integer(1)]
def term(i):
    a = C[i]
    rest = [U[j] for j in range(3) if j != i]
    return (6*a**2*(1+a)/(1-a)*U[i]**2-2*a*(1+a)*U[i]*sum(rest)
            +(1-a**2)*(sum(rest)**2/2-sum(r*r for r in rest)))
val = term(0)+p*term(1)
P = 8*x*(1-y)*(4+x+z)+(4+y+z)*(15*y**2-2*y-1)
assert val.subs(p, 0) == 0
assert s.cancel(val.diff(p).subs(p, 0)*2*(1-y)*(4+y+z)/(1+y)-P) == 0
assert s.expand(P.subs({y:x, z:x})-2*(2+x)*(7*x-1)*(x+1)) == 0
poly = s.Poly(8*P.subs({x:x/2,y:y/2,z:z/2}), x,y,z,domain=s.ZZ)
assert (poly-s.Poly((y+z)*y*y,x,y,z)).trunc(2).is_zero
print("m = 3: coefficient, mod 2 and equal cosines verified")

# Finite telescoping estimate for arbitrary orders of local increments.
for A in product([0, F(1,8), F(1,4)], repeat=7):
    w = [F(1)]
    for a in A:
        w.append(w[-1]/(1+4*a))
    for l in range(7):
        assert 4*sum(w[j+1]*A[j] for j in range(l,7)) == w[l]-w[7]
print("weight: 2187 paths x 7 starting levels")
# For locality and row masses alone: a correction of mass 1/j**2
# reads one sample for a block of 2**(j/4) parents.
for j in (16, 32, 64):
    correction = F(1, j*j)
    print("j", j, "extra row", correction, "extra column",
          correction * 2**(j//4))
