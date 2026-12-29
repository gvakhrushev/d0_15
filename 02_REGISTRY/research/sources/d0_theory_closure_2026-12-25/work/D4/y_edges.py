"""Check the oriented corners, axes and parity in NO_Y_RU. Exact integer arithmetic."""
from collections import defaultdict
from itertools import combinations, product
import sympy as sp

I = sp.eye(4)
eta = sp.diag(1, -1, -1, -1)
generators = []
for r, t in combinations(range(4), 2):
    generators.append((I[:,r]*I[:,t].T-I[:,t]*I[:,r].T)*eta)


def weights():
    # Matrix multiplying K_t in 2 * (oriented affine displacement).
    w = defaultdict(lambda: sp.zeros(2,1))
    for s,u,o in product((-1,1), repeat=3):
        sides = [(0,s),(1,u)][::o]
        path = sides+[(r,-v) for r,v in sides]
        a = [sp.eye(2)[:,r]*v for r,v in path]
        for k,(r,v) in enumerate(path):
            if r != 1:
                continue
            start = -sum(a[:k+(v<0)],sp.zeros(2,1))
            # The varied link affects half its own side and all following sides.
            col = v*(a[k]+2*sum(a[k+1:],sp.zeros(2,1)))
            w[tuple(start)] += o*s*u*col
    return {k: tuple(v) for k,v in sorted(w.items())}


def parity(E, signs):
    d = sp.diag(*signs)
    rows = []
    for L in generators:
        A = E.inv()*L*E*d
        rows.extend((A.trace()*I-A)[t,:] for t in range(4) if signs[t]==1)
    return sp.Matrix.vstack(*rows).rank() if rows else 0


def two_corners(E,i,j,ns):
    rows = []
    for n in ns:
        B = E*(I+n*I[:,i]*I[:,j].T)
        b = B.inv()
        v = 2*B[:,j]+B[:,i]
        for L in generators:
            a = L*v
            rows.append(((b[j,:]*a)[0]*b[i,:]-(b[i,:]*a)[0]*b[j,:])*E)
    return sp.Matrix.vstack(*rows)


def main():
    a = weights()
    print("offset -> twice the coefficient", a)
    assert a == {(s,h): (-4,-2*s*(2*h-1)) if s else (0,0)
                 for s in (-1,0,1) for h in (0,1)}
    d = sp.Matrix([[1,1,0,0],[1,-1,0,0],[0,0,1,0],[0,0,0,1]])
    for tag, E in (("I",I), ("null pair",d),
                   ("skew",sp.Matrix([[1,1,1,2],[1,-1,1,1],[0,1,1,0],[1,0,2,0]]))):
        assert E.det()
        ks = [parity(E,t) for t in ((1,1,1,1),(-1,1,1,1),(-1,-1,-1,-1))]
        assert ks == [4,4,0]
        ranks = []
        for i in range(4):
            rows = []
            for j in range(4):
                if j == i:
                    continue
                u = two_corners(E,i,j,(6,7))
                assert u.rank()==2
                assert all(u[:,k]==sp.zeros(u.rows,1) for k in range(4) if k not in (i,j))
                rows.append(u)
            ranks.append(sp.Matrix.vstack(*rows).rank())
        assert ranks==[4]*4
        print(tag,"parity 0,1,4 odd directions",ks,"inward rows",ranks)
    assert two_corners(I,0,1,(6,)).rank()==1
    print("one corner alone in orthogonal axes: rank 1")
    x = sp.symbols("x",nonzero=True)
    V = sp.Matrix([[1,n,x**n,n*x**n,x**-n,n*x**-n] for n in range(6)])
    print("determinant for six shears",sp.factor(V.det(method="domain-ge")))
    print("D4 checks of y rows OK")


if __name__=="__main__":
    main()
