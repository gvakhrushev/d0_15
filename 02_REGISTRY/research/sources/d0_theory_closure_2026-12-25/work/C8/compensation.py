"""C8. The mixed passive row under all eight transfers and nested Fourier readings."""

from itertools import product

import numpy as np
import sympy as sp

from check import SKEW, encode, symbol


def unpack(v):
    return sum((a*B for a, B in zip(v, SKEW)), sp.zeros(4))


def node(g, half_tangents):
    G = g[3, 3]
    m = g[:, 3]/G
    A = G*m[:3, :]*m[:3, :].T-g[:3, :3]
    d = [(1-t*t)/(1+t*t) for t in half_tangents]
    R, V, x = sp.symbols("r:3"), sp.Matrix(sp.symbols("v:3")), sp.Symbol("x")
    basis = (*R, *V, x)
    w = encode(g, 0, R, V, x)
    rows = symbol(g, [*half_tangents, 0])*w
    W = [unpack(w[1+6*i:7+6*i, 0]) for i in range(4)]
    X = W[3]
    J = X[:3, :3]
    L = unpack(rows[35:41, 0]/2)
    D = sp.diag(*d, 1)
    assert rows[17:35, :].is_zero_matrix
    assert (L-2*g*X*g/G-x*(g*D-D*g)/2).expand().is_zero_matrix
    assert sp.expand(rows[44]-3*G*x/4+(D*X*g).trace()) == 0
    gamma = L[:3, 3]
    assert (gamma+2*A*V-G*x/2*(sp.eye(3)-D[:3, :3])*m[:3, 0]).expand().is_zero_matrix
    affine = [(W[i]*m)[:3, :] for i in range(3)]
    for i in range(3):
        assert (affine[i]-m[i]*V+J*A[:, i]/G-x*sp.eye(3)[:, i]/4).expand().is_zero_matrix
    return (d, gamma.jacobian(basis), sp.Matrix.vstack(*affine).jacobian(basis),
            sp.Matrix([rows[44]]).jacobian(basis))


def span(M, N):
    return M.to_DM().rank() == M.col_join(N).to_DM().rank()


def verify(A, m, G):
    m = sp.Matrix([*m, 1])
    g = sp.diag(-A, 0)+G*m*m.T
    q = [sp.Rational(1, n) for n in (2, 3, 4)]
    parent = node(g, [2*t/(1-t*t) for t in q])
    children = [node(g, [t if u else -1/t for u, t in zip(signs, q)])
                for signs in product((True, False), repeat=3)]
    # Nine independent copies of (R,V,x). Use only the stated projected transfers.
    roots = [parent]+children
    x = sp.eye(63)[6, :]
    P = sp.Matrix.hstack(sp.eye(7), *[-2*sp.eye(7) for _ in children])
    W = sp.Matrix.hstack(parent[2], *[
        -2*sp.diag(*[a for a in u[0] for _ in range(3)])*u[2] for u in children])
    y = sp.diag(*[c[3] for c in roots])[1:, :]
    T = sp.Matrix.vstack(P, W, y)
    gamma = sp.diag(*[c[1] for c in roots])
    result = 3*x
    for i in range(3):
        delta = gamma[i, :]-2*sum((c[0][i]*gamma[3+3*k+i, :]
                                   for k, c in enumerate(children)), sp.zeros(1, 63))
        denom = A[i, i]+G*m[i]**2
        result += (G*m[i]**2*(1-parent[0][i])*x/2-2*m[i]*delta)/denom
    assert span(T, result)
    assert span(T.col_join(gamma), sp.eye(63)[3:7, :])
    zero = m[:3, 0].is_zero_matrix
    assert span(T, x) == zero
    assert not span(sp.Matrix.vstack(P, W), result)
    assert not span(sp.Matrix.vstack(P, y, gamma), x)
    print("m", list(m[:3, 0]), "null diagonal", [i for i in range(3) if g[i, i] == 0],
          "identities, (904) and zero-input projection exact",
          "x free with arbitrary input", not zero)


def parameters():
    a, f, b, xi, y, z = sp.symbols("a f b xi y z")
    F = sp.Matrix([[a, 0, 0], [f, 1+f, 0], [b, 0, 1+b]])
    R = F.inv().subs({a: 1/xi, f: 1/y-1, b: 1/z-1}).applyfunc(sp.cancel)
    u = sp.Matrix([1, y-1, z-1])
    c = sp.symbols("c:6")
    B = sp.Matrix([[c[0], c[1], c[2]], [c[1], c[3], c[4]], [c[2], c[4], c[5]]])
    H = (R*B*R.T).expand()
    assert H.applyfunc(lambda v: v.coeff(xi, 2)) == (c[0]*u*u.T).expand()
    A = (F.T*B*F).expand()
    pairs = sp.Matrix([A[0, 1], A[0, 2], A[1, 2]])
    assert pairs.applyfunc(lambda v: v.coeff(f, 2)) == sp.Matrix([c[3], 0, 0])
    assert pairs.applyfunc(lambda v: v.coeff(b, 2)) == sp.Matrix([0, c[5], 0])
    assert sp.expand(A[1, 2]-(1+f)*(1+b)*c[4]) == 0
    print("coefficients of H and A, general constant basis exact")


def readings():
    for j in (3, 5, 6):
        n = 2**j
        for depth in range(5):
            N = n << depth
            x = np.arange(N)/N
            C = sum(2.**(-m/4)*(np.cos(2*np.pi*(2**m)*x)-1) for m in range(j+depth))
            plus, minus = [np.roll(C, a)-C for a in (-1, 1)]
            mixed = (np.outer(plus, plus)-np.outer(minus, minus))*np.sqrt(n)/2
            # In t,w variables the third Fourier index is fixed by the other two.
            window = np.fft.fft2(mixed)[n//4::n, n//4::n]/N**2
            assert window.shape == (1 << depth, 1 << depth)
            p = np.pi/(2 << depth)
            expected = 0.5j*(np.sin(2*p)-2*np.sin(p))
            assert abs(window[0, 0]-expected) < 1.e-12
            assert abs(expected) <= np.pi**3*8.**(-depth)/16
            window[0, 0] = 0
            assert np.max(abs(window)) < 1.e-12
    print("one nonzero branch at depths 0..4 on grids j=3,5,6")


def main():
    parameters()
    A = sp.Matrix([[4, 1, 2], [1, 9, -1], [2, -1, 16]])
    for m in ([0, 0, 0], [2, 0, 0], [2, -3, 4], [2, 1, 7]):
        verify(A, m, sp.Integer(1))
    print("dropping child y3 breaks (904), dropping active transfers allows x at zero input")
    readings()


if __name__ == "__main__":
    main()
