#!/usr/bin/env python3
"""Exact pointwise check of the 74 -> 42 auxiliary reduction using SymPy.

At a point in a nondegenerate tetrad use a local orthonormal frame. Subtract
the Levi-Civita connection and discard its covariant divergence only in the
compactly supported variation. This script checks the remaining polynomial.
"""
from itertools import combinations
from sympy import Matrix, diag, eye, zeros, symbols, expand, hessian, Rational as Q


def verify(ok, name):
    if not ok:
        raise ArithmeticError(name)


axes = range(4)
eta = diag(1, -1, -1, -1)
I = eye(4)
vectors = symbols('a0:24')
v = Matrix(symbols('v0:4'))
w = Matrix(symbols('w0:4'))
A = []
for r in axes:
    a = zeros(4)
    for j, (s, t) in enumerate(combinations(axes, 2)):
        a[s,t], a[t,s] = vectors[6*r+j], -vectors[6*r+j]
    A.append(eta*a)
C = [I[:,r]*v.T-eta*v*I[:,r].T*eta for r in axes]


def curvature(B):
    return sum((B[r]*B[t]-B[t]*B[r])[r,t]*eta[t,t] for r in axes for t in axes)


def product(x, y):
    return (x.T*eta*y)[0]


torsion = [sum(((A[r]+w[r]*I)[:,t]-(A[t]+w[t]*I)[:,r])[r] for r in axes)
           for t in axes]
y = -4*eta*v
K = curvature(A)
left = K + (Matrix(torsion).T*y)[0]
right = curvature([A[i]+C[i] for i in axes]) + 6*product(v+w,v+w) - 6*product(w,w)
verify(expand(left-right)==0, 'curvature and affine translation')
print('Polynomial identity in A,v,w: zero residual')

hq = hessian(K, vectors)
verify(hq.rank()==24, 'connection kernel')
# 1/4 times K(Omega+X)+K(Omega-X) = 1/2 K(Omega)+1/2 K(X).
# Each of the two completed vector squares contributes 3/2.
block = diag(hq/2, 3*eta, 3*eta)
verify(block.rank()==32, 'auxiliary kernel')
print('Hessian ranks: connection', hq.rank(), 'internal block', block.rank(),
      'common connection', (hq/2).rank(), 'remaining', 74-block.rank())

# Independent coordinate calculation for the two waves. These coordinates
# are (u,v,x,y), unrelated to the v,w internal covectors used above.
from sympy import diff, simplify
u, l, x, z = q = symbols('u l x z')
a, b = Q(1,4), Q(-1,5)
rates = [r/(1+r*u) for r in (a,b)]
power = sum(r*r for r in rates)
for label, f, J in [('harmonic',4*x*z,0), ('defect',4*x*z+x*x/4,Q(1,2)),
                    ('matter',4*x*z+Q(3,4)*power*(x*x+z*z), 3*power)]:
    g = Matrix([[2*f,1,0,0],[1,0,0,0],[0,0,-1,0],[0,0,0,-1]])
    inv = g.inv()
    christ = [[[sum(inv[d,s]*(diff(g[s,j],q[i])+diff(g[s,i],q[j])-diff(g[i,j],q[s]))/2
                    for s in axes) for j in axes] for i in axes] for d in axes]
    Ric = Matrix(4,4,lambda i,j: simplify(sum(
            diff(christ[k][i][j], q[k])-diff(christ[k][i][k],q[j])
            +sum(christ[k][k][t]*christ[t][i][j]-christ[k][j][t]*christ[t][i][k]
                 for t in axes) for k in axes)))
    G = Ric - (inv*Ric).trace()*g/2
    verify((G-diag(J,0,0,0)).applyfunc(simplify)==zeros(4), label)
    if label == 'matter':
        for r in rates:
            grad = Matrix([r,0,0,0])
            flux = inv*grad
            verify(g.det()==-1 and sum(diff(flux[j],q[j]) for j in axes)==0, 'wave')
    print(label, 'G_uu at u=0 =', simplify(G[0,0].subs(u,0)), 'other entries = 0')
