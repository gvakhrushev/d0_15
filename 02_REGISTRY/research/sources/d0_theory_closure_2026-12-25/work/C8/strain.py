"""C8. Exact checks of the old rectangles and the two corner profiles."""
from itertools import product

import numpy as np
import sympy as sp


def shift(X, i, amount=1):
    return np.roll(X, -amount, axis=i)


def mixed(X):
    T = shift(X, 0)-X
    return shift(T, 1)-T


def central(W, span):
    return np.stack([(shift(W, i)-shift(W, i, -1))*span//2 for i in range(2)], -1)


def refine(W, rng, level):
    n = len(W)
    B = np.empty((2*n, 2*n, 4), dtype=np.int64)
    B[::2, ::2] = rng.integers(-10, 11, W.shape)*2**(8-level)
    B[1::2, 1::2] = rng.integers(-10, 11, W.shape)*2**(8-level)
    for i in range(2):
        shape = (1, n, 4) if i == 0 else (n, 1, 4)
        mid = (W+shift(W, i))//2+rng.integers(-10, 11, shape)*2**(8-level)
        B[1-i::2, i::2] = mid
    return B


def rectangles():
    rng = np.random.default_rng(925)
    W = rng.integers(-10, 11, (5, 5, 4))*512
    target = mixed(shift(W, 0)+shift(W, 0, -1)-shift(W, 1)-shift(W, 1, -1))
    for level in range(6):
        span = 2**level
        old = central(W, span)
        W = refine(W, rng, level)
        A = central(W, span*2)
        assert np.array_equal(A[::2, ::2], old)
        S = A[..., :2, :]+A[..., :2, :].swapaxes(-1, -2)
        for sign in (-1, 1):
            # Reflected coordinate when sign=+1.
            e = np.array([1, sign], dtype=np.int64)
            probes = np.einsum('i,...ij,j->...', e, S, e)
            def corners(X):
                return shift(shift(X, 0), 1, -sign)-shift(shift(X, 0, -1), 1, sign)
            B = mixed(corners(probes)[::2*span, ::2*span])
            P = mixed(corners(A@e)[::2*span, ::2*span])
            assert np.array_equal(P, target) and np.any(P)
            assert np.array_equal(B, 2*target[..., :2]@e) and np.any(B)
    print("Six dyadic refinements: symmetric probes retain both old rectangles")


def kink(x):
    # The other two coordinates play no role in this one corner.
    X, Y = x
    return np.array([np.sign(X)*abs(Y), abs(X)*np.sign(Y)])


def clipped(n, s):
    m = 2**s
    X, Y = n
    return np.array([max(-m, min(m, X))*abs(Y), abs(X)*max(-m, min(m, Y))])


def transition():
    shifts = [np.array([1, 0]), np.array([0, 1])]

    def curl(f, X):
        q = [f(X+e)-f(X-e) for e in shifts]
        return int(q[0][1]-q[1][0])

    for s in range(7):
        m = 2**s
        for n in product(range(-3, 4), repeat=2):
            assert np.array_equal(clipped(m*np.array(n), s), m*m*kink(n))
            assert curl(kink, np.array(n)) == 0
        gap = max(abs(curl(lambda r: clipped(r, s), np.array(n)))
                  for n in product(range(-m-2, m+3), repeat=2))
        assert gap == 2*(m-1)
    print("Original stencil closes at every refinement, clipped continuation fails at 1/2")


def undo_rotation():
    # Check the gauge-free reconstruction from the metric and cancellation
    # of the six skew components, also in the presence of a passive row.
    v = sp.Matrix([sp.Rational(3, 5), sp.Rational(-12, 13), sp.Rational(5, 13), 0])
    z = sp.Matrix(sp.symbols("z0:4"))
    T = sp.Matrix(4, 4, lambda i, j: 13*i-7*j+i*j*j)
    B = z*v.T
    R = B+T-T.T
    S = R+R.T
    m = v.dot(v)
    U = (S*v/m-v*(v.T*S*v)[0]/(2*m*m))*v.T
    assert (U-B).applyfunc(sp.expand).is_zero_matrix
    for i, j in ((0, 1), (0, 2), (1, 2)):
        a = sp.zeros(4, 1)
        a[i], a[j] = 1, 2
        Q = z*a.T+a*z.T
        assert sp.Matrix(list(Q)).jacobian(z).rank() == 4
    print("Exact reconstruction, all three pairs detect each of four components")


if __name__ == "__main__":
    rectangles()
    transition()
    undo_rotation()
