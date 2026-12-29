"""Exact checks of (794), (801), (803), (808)–(810) and (818)."""

from fractions import Fraction as Q
from itertools import permutations, product

import sympy as s

I = range(4)
X = range(1, 4)
eta = s.diag(-1, 1, 1, 1)
Id = s.eye(4)
eps = s.LeviCivita
perms = {i:list(permutations(j for j in I if i != j)) for i in I}


def projected(k, H, axis):
    # Minkowski coordinates. The canonical tetrad differs from a symmetric
    # linear tetrad by an infinitesimal Lorentz rotation killed by (799).
    m = eta*k
    P = Id-k*axis.T
    assert P*k == s.zeros(4,1)
    A = {}
    for b,c in product(I, repeat=2):
        t = (m[c]*(eta*H)[b,:].T-m[b]*(eta*H)[c,:].T)/2
        A[b,c] = P*t
    return A


def sparling(A):
    # Directly form the two quadratic 3-forms by expanding (128).
    # Return 16 pi E. No use of the Ricci sign or a TT energy formula.
    res = s.zeros(4,4)
    for mu, a in product(I,repeat=2):
        for b,c,d in perms[a]:
            for u,v,w in perms[mu]:
                factor = eta[a,a]*eps(a,b,c,d)*eps(mu,u,v,w)
                e1 = sum(A[b,f][u]*eta[f,f]*A[f,c][v] for f in I) if w == d else 0
                e2 = A[b,c][u]*A[d,w][v]*eta[w,w]
                res[mu,a] += factor*(e1-e2)
    return res.applyfunc(s.expand)


def symbols():
    u, v, q = s.symbols("u v q")
    k0 = s.Matrix([1,1,0,0])
    screen = s.zeros(4,4)
    screen[2,2], screen[3,3] = u, -u
    screen[2,3] = screen[3,2] = v
    boost = s.Matrix([[s.Rational(5,3),0,s.Rational(-4,3),0],
                      [0,1,0,0],[s.Rational(-4,3),0,s.Rational(5,3),0],[0,0,0,1]])
    assert boost.T*eta*boost == eta
    p = s.Matrix([3,-2,1,5])
    count = 0
    for Y in (Id, boost):
        k = Y.T*k0
        H = Y.T*screen*Y+q*(k*p.T+p*k.T)
        assert (k.T*eta*k)[0] == 0
        for spatial in (True, False):
            axis = k.copy()
            if spatial:
                axis[0] = 0
            axis = axis/axis.dot(k)
            A = projected(k,H,axis)
            assert all(s.expand(A[i,j][l]).coeff(q) == 0 for i,j,l in product(I,repeat=3))
            E = sparling(A)
            expected = (u*u+v*v)*(eta*k)*(eta*k).T
            assert (E-expected).applyfunc(s.expand) == s.zeros(4,4)
            count += 16
    print("803:", count, "TT energy entries exact including sign, boost and gauge")
    basis = s.Matrix(4,4,lambda i,j:s.Symbol(f"h{min(i,j)}{max(i,j)}"))
    for k in (k0, s.Matrix([2,-3,4,5]), s.Matrix([1,0,0,0])):
        v = k/k.dot(k)
        A = projected(k, basis, v)
        operator = s.Matrix([x for col in A.values() for x in col])
        assert operator.jacobian(sorted(basis.free_symbols,key=str)).rank() == 6
    print("801: projected connection rank 6 in null, spacelike and temporal tests")


def moments():
    # Start with all 48 components independent. Test the rank gained first
    # by the centre and then by the rotation measurements of (806).
    m = {(j,k,l):s.Symbol(f"m{j}{k}{l}") for j,k,l in product(X,I,I)}
    for W in ([1,0,0,0],[1,2,-3,5]):
        eq = [m[j,k,l]-m[j,l,k] for j,k,l in product(X,I,I)]
        eq += [m[j,k,l]+m[k,j,l]-W[j]*m[k,0,l]-W[k]*m[j,0,l]
               for j,k,l in product(X,X,I)]
        ranks = []
        for extra in ([],[m[j,0,0] for j in X],
                      [m[j,0,k]-m[k,0,j] for j,k in product(X,X)]):
            eq.extend(extra)
            ranks.append(s.Matrix(eq).jacobian(list(m.values())).rank())
        assert ranks == [42,45,48]
    print("808-810: ranks without centres, with centres, then with spin", *ranks)


def shells():
    # The iteration can reach equality, including its direction at the inner end.
    for C in (Q(1,5),Q(1),Q(5,2),Q(100)):
        for n in (1,2,5,12):
            I = [Q(1)]
            for _ in range(n):
                I.insert(0, sum(I)/C)
            assert I[0] == (1+1/C)**n * I[n]/(1+C)
            assert all(sum(I[j+1:]) == C*I[j] for j in range(n))
            assert I[-1] == (C/(1+C))**n*sum(I)
    # Mean-value factor for harmonic spatial modes r^l on concentric balls.
    for R,l in product((9,32,256),range(6)):
        assert Q(4,R)**(3+2*l) <= Q(64,R**3)
    print("794-795: 16 exact saturated chains, 818: 18 harmonic radial ratios")


if __name__ == "__main__":
    symbols()
    moments()
    shells()
