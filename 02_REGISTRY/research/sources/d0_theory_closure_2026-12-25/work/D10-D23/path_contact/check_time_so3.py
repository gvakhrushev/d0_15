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

H = sp.Matrix(4, 4, sp.symbols("h:16"))
L = sp.diag(1, -U)
dL = -H*L-L*H.T
for i in range(3):
    eq(dL[0, i+1]-dL[i+1, 0], (H[0, 1:]*(U-U.T))[i])
eq(F(U,V)+U*V.T-V*U.T, 2*(I+U+U*V.T+V))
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
    m = sp.Matrix(sp.symbols("m:3"))
    l = L*m
    k = J.T*m
    eq(l.dot(k), 0)
    eq((8*I-F(u, v)).T*m, 2*((3-p*r-q*t-p-r)*l-(q+t)*k))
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


# Noncommuting neighbours with vanishing spatial boost column.
p = sp.Matrix(sp.symbols("p:3"))
q = sp.Matrix(sp.symbols("q:3"))
eq((I-cross(p)*cross(q)).det(), (1+p.dot(q))**2)
# Projective Cayley relation with the denominators cleared.
u = (1-p.dot(p))*I + 2*p*p.T + 2*cross(p)
v = (1-q.dot(q))*I + 2*q*q.T + 2*cross(q)
eq((I-cross(p))*(u*(1+q.dot(q))+v*(1+p.dot(p)))*(I-cross(q)),
   2*(1+p.dot(p))*(1+q.dot(q))*(I-cross(p)*cross(q)))
for a, b in [((1, 2, -1), (1, -2, -2)),
             ((2, -1, 1), (2, 3, -2)),
             ((1, 1, 1), (1, -1, -1))]:
    A, B = turn(a), turn(b)
    assert A*B != B*A
    assert list(F(A, B)[:, 0]) == [0, 0, 0]
    assert list(F(A.T, B.T)[:, 0]) == [0, 0, 0]

a, d, b, e = sp.symbols("a d b e")
face = (1+a*a+b*e)*(1+d*d+b*e)-(1+b*b+a*d)*(1+e*e+a*d)
eq(face, (2+a*a+d*d)*(1+b*e)-(2+b*b+e*e)*(1+a*d))
A, x, y, v1, v2 = sp.symbols("A x y v w")
def edge(j):
    return (x+j)*(y+j)-(A*(2+x+y+2*j)-1)**2
eq(edge(v1)-edge(v2),
   (v1-v2)*((1-4*A*A)*(x+y+v1+v2)-4*A*(2*A-1)))
print("zero F: exact Cayley determinant, noncommuting neighbours, face and shift identities")


# Static boost difference. No comparison of signs or angles has yet been made.
spatial_u = u*(1+q.dot(q))
spatial_v = v*(1+p.dot(p))
h = cross(p)*q
diff = (u*v.T + v*u.T - u.T*v - v.T*u
        + 2*(spatial_u-spatial_u.T+spatial_v-spatial_v.T))
eq(diff, 8*((1+q.dot(q))*cross(p)+(1+p.dot(p))*cross(q)
            -(p-q)*h.T-h*(p-q).T))
for i in range(3):
    a = cross(p+q)*I[:, i]
    eq(a.dot(h), (p.dot(p)+p.dot(q))*q[i]-(q.dot(q)+p.dot(q))*p[i])
    eq(a.dot(p-q), 2*h[i])
print("shared time profile: skew difference and both contractions exact")


# Two repeated layers, unequal lengths, transverse sign obstruction.
P, Q, c = p.dot(p), q.dot(q), p.dot(q)
X = (1+Q)*p+(1+P)*q
for i in range(3):
    E = cross(X)*I[:, i]-(p[i]-q[i])*h-(p-q)*h[i]
    eq(diff[:, i], 8*E)
    eq(E.dot(p-q), 2*(1+c)*h[i])
    eq(E.dot(h), (X.dot(p)*q[i]-X.dot(q)*p[i]
                  -(p[i]-q[i])*(P*Q-c*c)))
eq(X.dot(p)-(P*Q-1), (1+P)*(1+c))
eq(X.dot(q)-(P*Q-1), (1+Q)*(1+c))
a, b, u, v, r, s = sp.symbols("a b u v r s", real=True)
E = diff[2, 0].subs(dict(zip(list(p)+list(q), [a, u, 0, b, v, 0])))
edge_form = (1+v*v+2*b*b-a*b)*u+(1+u*u+2*a*a-a*b)*v
eq(E, -8*edge_form)
eq(edge_form.subs({a: r*u, b: s*v}),
   u+v+u*v*(u*(1+2*r*r-r*s)+v*(1+2*s*s-r*s)))
eq(1+2*r*r-r*s, 1-s*s/8+2*(r-s/4)**2)
assert 3*3*4**2 == 144 > 128 == 2*4**3
assert (1+sp.sqrt(2))**2 < 8
print("two layers: unequal angles, transverse components, 144 > 128")


# A change at x with a neighbour on which no other change is incident.
n = sp.Matrix([1, 2, 2])/3
A = turn(n)
C = A.T
D = A-C
for i in range(3):
    r = I[:, i]
    B = (2*r*r.T-I)*(2*n*n.T-I)
    assert (I+B).det() != 0
    eq((B*D.T+D)*r, sp.zeros(3, 1))
    eq((F(A, B)-F(C, B))*r, D*(I+B.T)*r)
    eq((F(A, B)-F(C, B))*r, sp.zeros(3, 1))
    eq((I+B.T)*r, 2*n[i]*n)
    assert (F(A, B.T)-F(C, B.T))*r != sp.zeros(3, 1)
for a in product((-1, 1), repeat=9):
    w = [z for k in range(8) for z in (a[k], -a[k+1])]
    b = [sum(w[j:j+4]) for j in range(0, 16, 4)]
    assert b == [a[k]-a[k+2] for k in range(0, 8, 2)]
    nz = [s for s in b if s]
    assert all(s == -t for s, t in zip(nz, nz[1:]))
print("two-step changes: three finite neighbours and 512 binary strings exact")
