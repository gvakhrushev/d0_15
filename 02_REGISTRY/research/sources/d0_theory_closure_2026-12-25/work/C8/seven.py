"""C8. Test all seven previously bounded components and the frozen scale."""
import numpy as np
import sympy as sp

from check import BASE, ETA, PAIRS, SKEW, site_rows
from resonance import Record, a, b, u, v, eps, profile, T


def gauge():
    g = sp.Matrix(BASE).applyfunc(sp.Rational).T*sp.diag(1, -1, -1, -1)
    g *= sp.Matrix(BASE).applyfunc(sp.Rational)
    M = sum(((j+1)*B for j, B in enumerate(SKEW)), sp.zeros(4))/10
    A = M*g
    z = sp.Symbol("z")
    e = sp.eye(4)
    w = sp.Matrix(v.tolist()).applyfunc(lambda x: sp.Rational(x).limit_denominator())
    a0 = sp.Matrix(a)
    u0 = (2*a0-sp.Matrix(b))/3
    assert A.T*g+g*A == sp.zeros(4)
    for r in (sp.Rational(1, 4), sp.Rational(-1, 8)):
        C = (e-A*r/2).inv()*(e+A*r/2)
        D = C*(e+(u0*z+w*r)*a0.T)
        assert C.T*g*C == g and C.det() == 1
        assert (C.inv()*D-e-(u0*z+w*r)*a0.T).applyfunc(sp.expand).is_zero_matrix
    H = A+w*a0.T
    E = H.T*g+g*H
    assert g.inv()*(E[:, 0]-E[0, 0]*a0/2) == w
    assert all(M[i, j] != 0 for i, j in PAIRS)
    print("Two exact Cayley rotations: six generators and v*a^t, projection verified")
    return np.array(A, float)


def tau(j, n):
    shape = n.shape
    n, inv = np.unique(n, return_inverse=True)
    y = np.zeros_like(n, dtype=float)
    for m in range(1, j):
        s = np.ldexp(n, m-j)
        y += np.abs(s-np.rint(s))*m**(-1.5)
    return y[inv].reshape(shape)


class MatrixProfile(Record):
    def __init__(self, j, A):
        super().__init__(j)
        self.A = A

    def data(self, n):
        l = n@a
        z = eps*tau(self.j, l)
        A = np.expm1(eps*profile(self.j, l, 1.))
        B = np.expm1(eps*profile(self.j, n@b, 1.))
        I = np.eye(4)
        X = z[..., None, None]*self.A/2
        C = np.linalg.solve(I-X, I+X)
        P = C@(I+np.outer(u, a)*A[..., None, None]+np.outer(v, a)*z[..., None, None])
        return C, P, B

    def e(self, x):
        C, P, B = self.data(self.argument(x))
        frame = P+np.outer(v, b)*B[..., None, None]
        return BASE@frame*np.exp(self.t(x)[..., None, None]*T)


class Aligned(MatrixProfile):
    def e(self, x):
        C, _, _ = self.data(self.argument(x))
        return BASE@np.linalg.solve(C, np.linalg.solve(BASE, super().e(x)))


def checks(A):
    I = np.eye(4)
    origin = I[0]*0
    u3 = 3*I[0]
    old = np.array([origin, u3, I[0]-2*I[2], -3*I[1]+I[2]])
    g = BASE.T@ETA@BASE
    print(" j   tau(3h)*j^1.5   raw/w   projected/w   aligned residual/t^2")
    for j in (16, 32, 64, 128, 256):
        record = MatrixProfile(j, A)
        h = 2.**(-j)
        w = 1./(j*(j+1))
        x = old*h
        assert np.max(abs(record.e(x)-MatrixProfile(j+1, A).e(x))) < 8.e-14
        C, P, B = record.data(old)
        assert np.max(abs(np.swapaxes(C, -1, -2)@g@C-g)) < 5.e-14
        ds = eps*tau(j, old@a)
        target = np.expm1(eps*profile(j, old@a, 1.))[:, None]*u+ds[:, None]*v
        pure = np.linalg.solve(C, P)-I
        assert np.max(abs(pure-target[:, :, None]*a)) < 1.e-13
        raw = np.max(abs(P[1]-P[0]))/w
        projected = np.max(abs((I-np.outer(v, b))@(pure[1]-pure[0])))/w
        expected = np.max(abs(u))*abs(np.expm1(eps*profile(j, np.array([3.]), 1.))[0])/w
        assert abs(projected-expected) < 8.e-10
        if j == 256:
            D3 = sum(np.cos(2*np.pi/2**i)-1 for i in range(1, 36))
            assert abs(projected+np.max(abs(u))*eps*D3) < .003
            assert raw > 9*projected
        assert .9 < ds[1]/eps*j**1.5 < 2.6
        aligned = Aligned(j, A)
        ge, gk, gp, gy = site_rows(aligned, x, h, ETA, (0, 15))
        assert np.all(np.isfinite(gy)) and np.all(np.isfinite(gk))
        assert np.all(ge == 0) and np.all(gp == 0)
        assert np.all(gk[0] == gk[1]) and np.all(gy[0] == gy[1])
        residual = max(np.max(abs(gy))*h, np.max(abs(gk))*h*h)*j*j
        assert 0 < residual < .1
        print(f"{j:3} {ds[1]/eps*j**1.5:11.4f} {raw:10.4f} {projected:11.4f} {residual:17.5f}")


if __name__ == "__main__":
    checks(gauge())
