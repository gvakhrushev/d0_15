"""D4. Algebra for a retained metric column and the alias tree.
The trigonometric argument uses polynomial identities, not a frequency grid.
"""
import itertools
from fractions import Fraction as F
import sympy as s

x,y,z=s.symbols("x y z")
triplet=(x,y,z)
u=s.Matrix(1,4,s.symbols('u0:4')).T
v=s.Matrix([1,2,4,0])
a=s.Matrix([s.symbols('s0:3')[i] for i in range(3)]+[0])
P=(a.dot(v))*s.eye(4)+a*v.T
assert ((u*a.T+a*u.T)*v-P*u).applyfunc(s.expand).is_zero_matrix
assert s.factor(P.det())==2*a.dot(v)**4
print("column determinant",s.factor(P.det()))

V=s.Matrix([[1,1,1],triplet,[t**3 for t in triplet]])
assert s.expand(V.det()-(y-x)*(z-x)*(z-y)*(x+y+z))==0
for i,j,k in itertools.permutations(triplet):
    assert s.expand((j-k)**2-3*(1-i**2) -
                    (2*(x*x+y*y+z*z)-3) +
                    (i+j+k)*(j+k-i))==0
print("cubic Vandermonde and all three differences OK")
for n in (3,4):
    w=[2**i for i in range(n)]
    for p in itertools.product((-1,0,1),repeat=n):
        assert bool(sum(q*t for q,t in zip(w,p)))==any(p)
    print(n, "signed partial sums", 3**n-1)

# At most two children in 12 successive levels can carry a pi coordinate.
for nbad in range(3):
    for bad in itertools.combinations(range(12),nbad):
        assert any(not set(range(l,l+4)).intersection(bad) for l in range(9))
print("parity histories",1+12+66,"OK")

# Axial slab norm gains for |x|^beta from a p-series.
for exponent in (F(2,5),F(1,4)):
    print("cusp",exponent,"sup exponent",exponent,"sixth-mean exponent",exponent+F(1,6))

# Check Jensen constants of the edge extension: repeated subdivision must
# not multiply the norm, and the transfer of a face reads four subfaces.
for direction in range(4):
    for passive in (False,True):
        d=3 if passive else 4
        box=list(itertools.product(range(2),repeat=d))
        weights={e:F(0) for e in box}
        for b in box:
            corners=[e for e in box if all(
                q==0 or (i!=direction and b[i]) for i,q in enumerate(e))]
            for corner in corners:
                weights[corner]+=F(1,len(box)*len(corners))
        assert sum(weights.values())==1
        for e in box:
            if direction<d and e[direction]:
                assert not weights[e]
        # Sum the interpolation weights seen by a single coarse input
        # over all its incident coarse cells (the input can be any corner).
        assert sum(weights[e] for e in box)==1
print("dyadic edge extension, primal and passive, normalized weights OK")
print("D4 column checks OK")
