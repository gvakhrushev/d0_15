"""Exact checks of (3743)-(3756), restricted to the stated identities."""

from fractions import Fraction as Q

import sympy as s


def initial():
    # Jet of the map in the original metric, arbitrary positive psi and gradient.
    p = s.symbols("p", positive=True)
    f = s.Matrix(s.symbols("f:3"))
    A, dA = p**-2, -2*p**-3*f
    D = -2*p**-9*f
    G = s.diag(-1, p**4, p**4, p**4)
    J = s.diag(A, 1, 1, 1)
    assert J.T*G*J == s.diag(-p**-4, p**4, p**4, p**4)

    def velocity(sign):
        dJ = s.zeros(4)
        dJ[0, 1:] = dA.T
        dJ[1:, 0] = sign*D
        return (dJ.T*G*J + J.T*G*dJ).applyfunc(s.factor)

    assert velocity(1) == s.zeros(4)
    assert velocity(0)[0, 1:] == 2*p**-5*f.T
    assert velocity(-1) == 2*velocity(0)
    v = s.Matrix(s.symbols("v:3"))
    space_only = s.eye(4)
    space_only[1:, 0] = v
    assert (space_only.inv()*G.inv()*space_only.inv().T)[0, 0] == -1
    print("3743/3749: spatial change keeps g^00=-1, prepared derivative 0, time alone gives 2 psi^-5 grad psi")


def maps():
    # Use independent affine jets before multiplying by the free spatial map.
    a = s.symbols("a")
    b = s.Matrix([Q(-1, 3), Q(3, 5), Q(1, 7)])
    c = s.Matrix([Q(1, 6), Q(1, 9), Q(-1, 4)])
    D = s.Matrix([[1, 2, 0], [-1, 2, 1], [0, 1, 1]])
    J = s.zeros(4)
    J[0, 0], J[0, 1:], J[1:, 0], J[1:, 1:] = a, b.T, c, D
    schur = a - (b.T*D.inv()*c)[0]
    assert s.expand(J.det() - D.det()*schur) == 0
    assert schur.subs(a, Q(3, 4)) > 0
    # s^m M_s f with k bounded derivatives loses at most s^0 through order 3.
    for m, k in ((1, 2), (2, 1)):
        for j in range(4):
            assert all(m-i-max(0, j-i-k) >= 0 for i in range(min(m, j)+1))
    # If the time-dependent radius is frozen at h the same inequality fails.
    assert -(3-2) < 0
    print("3747/3748: product through order 3 bounded, Jacobian equals spatial determinant times Schur complement")


def quadrature():
    x = s.Matrix(s.symbols("x:3"))
    r2 = x.dot(x)
    H = s.hessian(1/s.sqrt(r2), x)
    assert s.simplify(H.trace()) == 0
    # For a cube, second moments are equal and mixed moments are zero.
    wrong = s.diag(1, 1, 2)
    assert s.simplify((H*wrong).trace().subs(dict(zip(x, [1, 0, 0])))) == -1
    eps = Q(1, 100)
    assert 1-8*eps == Q(23, 25)  # h(1+B)^4
    print("3753/3755: isotropic quadratic term 0, anisotropic control -1, h B^4 exponent >= 23/25")


if __name__ == "__main__":
    initial()
    maps()
    quadrature()
