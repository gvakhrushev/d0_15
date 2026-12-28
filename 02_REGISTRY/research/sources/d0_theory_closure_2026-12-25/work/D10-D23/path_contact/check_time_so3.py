"""Д18. Временные SO(3) в одной замороженной рамке, без округления."""
from itertools import product

import sympy as sp


def eq(a, b):
    if isinstance(a, sp.MatrixBase):
        assert (a-b).applyfunc(sp.expand).is_zero_matrix
    else:
        assert sp.expand(a-b) == 0


def cross(v):
    x, y, z = v
    return sp.Matrix([[0, -z, y], [z, 0, -x], [-y, x, 0]])


def turn(v):
    X = cross(v)
    return (I-X).inv()*(I+X)


def F(u, v):
    return 2*I + u*v.T + v*u.T + 2*(u+v)


I = sp.eye(3)
U = sp.Matrix(3, 3, sp.symbols("u:9"))
V = sp.Matrix(3, 3, sp.symbols("v:9"))
a, b = sp.symbols("a b", positive=True)
E = sp.diag(a, b, b, b)


def word(i, s, d, reverse):
    # Time and space. Each signed corner uses the actual four half-sums.
    # The inverse is represented by the transpose on the spatial block.
    X = sp.diag(1, U)
    Y = sp.diag(1, V)
    steps = [(0, s, X), (i+1, d, sp.eye(4)),
             (0, -s, Y.T), (i+1, -d, sp.eye(4))]
    if reverse:
        steps = [(j, -k, R.T) for j, k, R in reversed(steps)]
    P = sp.eye(4)
    shift = sp.zeros(4, 1)
    for j, k, R in steps:
        shift += k * P * (E[:, j] + R * E[:, j]) / 2
        P = P * R
    return E.inv()*shift


for i, s, d in product(range(3), (1, -1), (1, -1)):
    diff = word(i, s, d, False) - word(i, s, d, True)
    Y = 1-U[i, i]-V[i, i]+(U*V.T)[i, i]
    eq(diff[0], 0)
    eq(-s*d*diff[i+1]/a, s*Y/a)
    eq(F(U, V)[i, i]-2*Y, 4*(U[i, i]+V[i, i]))
print("y0: 24 mixed words, two orders and all signs; three spatial rows zero")

eq(F(U, V)-(4*I+2*(U+V)-(U-V)*(U-V).T),
   U*U.T + V*V.T - 2*I)
A, B, C, D = [turn(v) for v in ((1, 3, -1), (2, 0, -1),
                                (-1, 2, 3), (5, -2, 4))]
assert A*B != B*A
eq(A*B*C*D-I, A*(B-A.T) + A*B*C*(D-C.T))
eq(A+A.T-2*I, -(A-I)*(A-I).T)
assert 67**2*sp.Rational(3, 2) < 83**2 < 100**2
print("SO(3): edge identity, four-child product, 67 sqrt(3/2) < 83")

p, q, r, t = sp.symbols("p q r t", real=True)
for n in (sp.Matrix([0, 0, 1]), sp.Matrix([1, 2, 2])/3):
    H = n*n.T
    L = I-H
    J = cross(n)
    u = H + p*L + q*J
    v = H + r*L + t*J
    eq(F(u, v), 8*H+2*(1+p*r+q*t+p+r)*L + 2*(q+t)*J)
    for i in range(3):
        eq(1-u[i, i]-v[i, i]+(u*v.T)[i, i],
           (1-n[i]**2)*(1-p-r+p*r+q*t))
print("shared axis: projected F and y0 on coordinate and oblique axes")

z, v, w, c = sp.symbols("z v w c", nonzero=True)
eq((v-w+z*(1/v-1/w))*v*w, (v-w)*(v*w-z))
eq((v-w+c**2*(1/v-1/w))/c,
   (v-w)/c+c*(1/v-1/w))
eq((v*w-z).subs(z, -v), v*(w+1))
eq((v*w-z).subs(z, -w), w*(v+1))
eq((v-w+z*(1/v-1/w)).subs({z: -sp.I, v: sp.I, w: -1}), 0)
print("two values: distinct neighbours require a half-turn; pole control passes")
