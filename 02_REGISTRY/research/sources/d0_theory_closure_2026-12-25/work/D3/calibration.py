"""D3. Real dimension, the invariant tensors and the extra zero. Exact arithmetic."""
from itertools import combinations, product
from fractions import Fraction as F
import sympy as s

D = range(4)
pairs = list(combinations(D, 2))
H = s.eye(4)
eta = s.diag(1,-1,-1,-1)
E = H[:,0], H[:,1], H[:,2], H[:,3]
unit = [E[i]*E[j].T-E[j]*E[i].T for i,j in pairs]


def star(a):
    return s.Matrix(4,4,lambda i,j:sum(s.LeviCivita(i,j,k,l)*eta[k,k]*eta[l,l]*a[k,l]
                                           for k,l in pairs))


def ranks():
    # R = q^t T(A) u. Vary A -> J^-t A J^-1, q,u -> J q,J u.
    def coords(a):
        return s.Matrix([a[k,l] for k,l in pairs])
    def vec(a):
        return a.reshape(16,1)
    equations = []
    out = []
    for i in [3,4,5,0,1,2]:
        L = eta*unit[i]
        P = s.Matrix.hstack(*(coords(-L.T*a-a*L) for a in unit))
        Q = s.kronecker_product(L.T,H)+s.kronecker_product(H,L.T)
        equations.append(s.kronecker_product(s.eye(6),Q)+s.kronecker_product(P.T,s.eye(16)))
        if len(equations) in (3,6):
            out.append(s.Matrix.vstack(*equations).rank())
    system = s.Matrix.vstack(*equations)
    both = s.Matrix.hstack(s.Matrix.vstack(*(vec(a) for a in unit)),
                           s.Matrix.vstack(*(vec(star(a)) for a in unit)))
    assert system*both==s.zeros(system.rows,2)
    assert both.rank()==2
    assert out==[90,94]
    print("rotation and Lorentz invariant dimensions", [96-r for r in out])
    return both


def main():
    allowed = []
    for d in range(4,31):
        for m in range(42):
            if (m+1)%d==0 and F(2)**(3-m)>F(2,3):
                allowed.append((d,m))
    assert allowed==[(4,3)]
    print("dimension, polynomial degree under check",allowed)
    both = ranks()
    for i,(k,l) in enumerate(pairs):
        assert star(star(unit[i])) == -unit[i]
    i = pairs.index((0,1))
    old = i*16+0*4+1
    other = i*16+2*4+3
    assert both[old,:] == s.Matrix([[1,0]])
    assert both[other,:] == s.Matrix([[0,-1]])
    print("two calibrations (usual, additional)",list(both[old,:]),list(both[other,:]))
    U = H[:,[1,2,0,3]]
    q,u=E[0]+E[1],E[3]
    a=unit[pairs.index((1,2))]-unit[pairs.index((0,2))]
    assert a.rank()==2
    def signals(w,x,y):
        return int((x.T*w*y)[0]),int((x.T*star(w)*y)[0])
    before = signals(a,q,u)
    after = signals(U*a*U.T,U*q,U*u)
    print("single active permutation, two channels",before,after)
    assert before==(0,0) and after==(0,-2)
    for d in (4,9):
        for n in (64,256):
            gain = F(2)**(4-d)
            old = (F(8,9),F(4,3))
            changed = tuple(a*gain for a in old)
            print(d,n, "original ratios", *old, "changed", *changed)
            assert (max(changed)>1)==(d==4)
    # Dimension and trace signature for three names via the tetrahedral rotations.
    tri = s.eye(3)
    P = tri[:,[1,2,0]]
    group=[P**k*s.diag(a,b,a*b) for k,a,b in product(range(3),(-1,1),(-1,1))]
    columns=s.Matrix.hstack(*(g.reshape(9,1) for g in group))
    assert columns.rank()==9 and all(x*y in group for x in group for y in group)
    B = s.Matrix(9,9,lambda i,j:int((i%3)*3+i//3==j))
    assert B.eigenvals()=={1:6,-1:3}
    print("three names: group, rank, inertia",len(group),9,6,3)
    print("tilted Ric_uu",*[F(n*n,1+n*n) for n in (0,1,2)])
    print("D3 algebraic controls OK")


if __name__=="__main__":
    main()
