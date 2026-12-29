"""Reproducible algebra for the multi-annulus argument (829)–(838)."""
from itertools import combinations, product
from fractions import Fraction

import sympy as s


def generators():
    I, Z = s.eye(2), s.zeros(2)
    pauli = (s.Matrix([[0,1],[1,0]]),s.Matrix([[0,-s.I],[s.I,0]]),s.diag(1,-1))
    c = [s.diag(1,1,-1,-1)]+[Z.row_join(p).col_join((-p).row_join(Z)) for p in pauli]
    for i,j in product(range(4), repeat=2):
        assert c[i]*c[j]+c[j]*c[i] == ((2 if i == 0 else -2)*int(i==j))*s.eye(4)
        assert c[i].H == (1 if i == 0 else -1)*c[i]
    # Recover the *real* rotation and boost coefficients from all columns.
    gamma = [c[i]*c[j]/2 for i,j in combinations(range(4),2)]
    gram = s.Matrix(6,6,lambda i,j:s.re(s.trace(gamma[i].H*gamma[j])))
    assert gram == s.eye(6)
    v = s.symbols("v:6", real=True)
    m = sum((a*b for a,b in zip(v,gamma)),s.zeros(4))
    assert [s.expand_complex(s.re(s.trace(A.H*m))) for A in gamma] == list(v)
    # Sum of the displacement terms in the ADM expression for a basis.
    assert [s.trace(C*c[0]) for C in c] == [4,0,0,0]
    print("831,834: Clifford relations exact, real Gram I6, ADM traces 4 0 0 0")


def kelvin():
    x = s.Matrix(s.symbols("x:3", real=True))
    d = x.dot(x)
    radius = s.symbols("a", positive=True)
    F = radius**2*x/d
    J = F.jacobian(x)
    assert (J.T*J-radius**4*s.eye(3)/d**2).applyfunc(s.cancel) == s.zeros(3)
    assert s.cancel(J.det()+radius**6/d**3) == 0
    # Integrate over the original outside point x. Interior value = U(x).
    assert s.cancel(-J.det()/(radius**4/d**2)-radius**2/d) == 0
    print("833: Kelvin reflection in dimension 3, gradient-square weight a^2/|x|^2")


def frame():
    q = s.symbols("q", positive=True)
    a, b = (q+1/q)/2, (q-1/q)/2
    B = s.Matrix([[a,b,0,0],[b,a,0,0],[0,0,1,0],[0,0,0,1]])
    eta = s.diag(-1,1,1,1)
    assert (B.T*eta*B-eta).applyfunc(s.cancel) == s.zeros(4)
    x = s.Matrix(s.symbols("p:4"))
    V = s.Matrix(4,4,s.symbols("e:16"))
    assert (V*eta*B.T*eta*B*x-V*x).applyfunc(s.cancel) == s.zeros(4,1)
    print("837: arbitrary finite boost cancels before estimating components")


def budget():
    # Smallness of a single selected entry. The first j never chosen before h.
    for n in (1, 3, 11, 31):
        C = [2**(j*j) for j in range(1,n+1)]
        h = Fraction(1, max(C)*n*n)
        errors = [Fraction(1,n)+h*h*c*c for c in C]
        assert min(errors) <= Fraction(1,n)+Fraction(1,n**4)
        assert sum(errors) <= 1+Fraction(1,n**3)
        # A diagonal evaluation h=1/C[n-1] need not make the last error small.
        assert (Fraction(1,C[-1])*C[-1])**2 == 1
    print("829: finite budget check, non-uniform diagonal countercheck exact")


if __name__ == "__main__":
    generators()
    kelvin()
    frame()
    budget()
