"""Checks for arbitrary spatial polarizations and the temporal averaging step."""

from fractions import Fraction
import sympy as sp


def constraints():
    # xi is dx^1. Keep every free entry in both tensors, including gauge terms.
    a, b, c, d, e, u, v, w = sp.symbols("a b c d e u v w", real=True)
    xi = sp.Matrix([1, 0, 0])
    A = sp.Matrix([[a, b, c], [b, d, e], [c, e, -d]])
    L = sp.Matrix([[u, 0, 0], [0, v, w], [0, w, -v]])
    assert xi.dot(A*xi) == A.trace()
    assert L*xi == L.trace()*xi

    def defects(A, L):
        # Expand the derivative-of-Christoffel terms first and integrate
        # by parts on sqrt(g)*g^{-1}, independently of the Gamma-Gamma form.
        indices = range(3)
        dg = [A*x for x in xi]
        dh = [x.trace()*sp.eye(3)/2-x for x in dg]
        gam = [sp.Matrix(3, 3, lambda k, j:
               (dg[i][k, j]+dg[j][k, i]-dg[k][i, j])/2) for i in indices]
        raw = sum(gam[k].trace()*gam[i][k, i] for i in indices for k in indices)
        raw -= sum((gam[i]*gam[i]).trace() for i in indices)
        raw -= sum(dh[k][i, j]*gam[i][k, j] for i in indices
                   for j in indices for k in indices)
        raw += sum(dh[j][i, j]*gam[i].trace() for i in indices for j in indices)
        # Check the divergence of a mixed tensor with the trace removed.
        T = L-sp.eye(3)*L.trace()
        momentum = sp.Matrix([-sum(gam[j][k, i]*T[j, k]
                             for j in indices for k in indices) for i in indices])
        return sp.expand(raw), sp.expand(L.trace()**2-(L*L).trace()), momentum.expand()

    scalar, second, momentum = defects(A, L)
    assert scalar == -(d*d+e*e)/2 and second == -2*(v*v+w*w)
    assert momentum == -(d*v+e*w)*xi
    for eps in (1, -1):
        assert sp.expand(scalar+second+2*eps*xi.dot(momentum)
                         +((d+2*eps*v)**2+(e+2*eps*w)**2)/2) == 0

    # Dropping a principal constraint would allow either wrong sign.
    wrong = sp.diag(0, 1, 1)
    pos_r, _, _ = defects(wrong, sp.zeros(3))
    _, pos_k, _ = defects(sp.zeros(3), wrong)
    assert pos_r == sp.Rational(1, 2) and pos_k == 2
    print("Spatial constraints: all 8 free amplitudes, both null squares.")
    print(f"Without the principal constraints the signs can reverse: {pos_r}, {pos_k}.")


def averaging():
    # A first moment may have large derivative while its primitive is small.
    t, eps = sp.symbols("t eps", positive=True)
    q = eps*sp.sin(t/eps)
    # P^0=1, P^1=0, W^1=-cos(t/eps).
    center = -q
    assert sp.diff(center, t) == -sp.diff(q, t)
    assert sp.simplify(sp.integrate(sp.diff(center, t)**2,
                                   (t, 0, 2*sp.pi*eps))/(2*sp.pi*eps)) == sp.Rational(1, 2)
    # b=h^p. Budget exponents of b^3/(tau h^3) and tau b^2/h^3.
    p = Fraction(5, 4)
    assert 3*p-3-p/2 == p/2+2*p-3 == Fraction(1, 8)
    assert 5*Fraction(6, 5)-6 == 0
    print("b=h^(5/4), tau=sqrt(b): both bounds h^(1/8). Label speed alone can have mean square 1/2.")


if __name__ == "__main__":
    constraints()
    averaging()
