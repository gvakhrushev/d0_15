"""C8. A stored shift that cancels the selected angular row on both scales."""
from math import ceil, isqrt, pi, sqrt

import numpy as np
import sympy as sp

from dual_plane import (I, R, ETA, P, B0, K0, coeff, Data, eps, rough, z, T,
                        rows, observed)


A, U, J, _ = coeff(B0, K0)
F = P@B0
lam = A[2, 2]
gain = lam**2/(2*np.linalg.det(A))
W = np.einsum("abc,ct->tab", eps, U)
spin = np.concatenate([np.zeros((1, 4, 4)), gain*(F@W@F.T@ETA)])
S = -gain**2*(2*ETA@F@J@F.T-np.trace(A@J)*I)
assert abs(np.trace(S)-2*gain**2*lam*np.linalg.det(U)) < 1.e-11
first = 6


def freq(j):
    return isqrt((1 << j)-1)+1


def prepare(x, i):
    x0, x1 = x[..., 0], x[..., 1]
    f, shift = 0.*x0, 0.*x0
    for j in range(first, i+1):
        radius = 2.**(-3*j/2-3)
        dist = abs(((2.**j*x0) % 2)-1)*2.**(-j)
        v = np.maximum(1-dist/radius, 0.)
        h = 2*np.pi*freq(j)
        shift += v*np.sin(h*x1)/h
        f += v*np.cos(h*x1)
    return sqrt(2)*shift, sqrt(2)*f


class Stored(Data):
    def __init__(self, i, amp=None):
        super().__init__(i)
        self.amp = amp

    def e(self, x):
        base = np.stack([z, P[:, 0], P[:, 1], P[:, 2]], axis=1)@R
        shift, _ = prepare(x, self.i)
        return (base+(rough(x[..., 0], self.i)-1)[..., None, None]*np.outer(z, I[0])
                +shift[..., None, None]*np.outer(base[:, 3], I[2]))

    def K(self, x, r, sector):
        p = x-self.h*I[r]/2
        shift, f = prepare(p, self.i)
        amp = f if self.amp is None else self.amp+0.*f
        return self.h*amp[..., None, None]*(spin[r]+((r == 2)*shift)[..., None, None]*spin[3])


def proj02(E, ang):
    g = T(E)@ETA@E
    tau = g[..., 3]/g[:, 3:4, 3]
    b = E[:, :, 0]-tau[:, :1]*E[:, :, 3]
    c = E[:, :, 2]-tau[:, 2:3]*E[:, :, 3]
    D = b[:, :, None]*c[:, None, :]
    test = ETA@(D-T(D))@ETA
    return np.einsum("nt,antij,nij->an", tau, ang, test)/(2*np.linalg.det(E))


def delta(M, x, j):
    off = M.h*I[j]
    return (prepare(x+off, M.i)[0]-prepare(x-off, M.i)[0])/(2*M.h)


def sample():
    print(f"trace of the extra density = {np.trace(S):.8f}")
    print(" i   store/h^1.5     h_frame       y         R12         R02      R02-free   quadratic")
    for i in [8, 11, 14]:
        M, N = Stored(i), Stored(i+1)
        h = M.h
        # Include newborns and previous cohorts. At i=14 add both slopes of j=6.
        x = np.zeros((41, 4))
        x[:, 0] = h*np.arange(41)
        x[:, 1] = h*((8*np.arange(41)) % 53)
        if i == 14:
            slopes = np.zeros((9, 4))
            slopes[:, 0] = h*(256+np.arange(-4, 5))
            slopes[:, 1] = 1/32
            x = np.vstack((x, slopes))
        E = M.e(x)
        assert abs(E-N.e(x)).max() < 1.e-11
        assert np.array_equal(prepare(x, i), prepare(x, i+1))
        err = 0.
        for r in range(4):
            def turn(A, p):
                G = A.K(p+A.h*I[r]/2, r, 0)
                return np.linalg.solve(I-G/2, I+G/2)
            diff = turn(M, x)-turn(N, x)@turn(N, x+I[r]*N.h)
            err = max(err, abs(diff).max()/h**1.5)
        at = rows(M, x)
        assert np.array_equal(at[4][0], at[4][1])
        r12 = observed(E, at[4])
        r02 = proj02(E, at[4])
        y, frame = abs(at[6]).max(), h*abs(at[0]).max()
        # Subtract a free shift only. Test the linear coefficient and complete even variation.
        plain, pos, neg = [rows(Stored(i, a), x) for a in [0., 1., -1.]]
        assert abs(observed(E, plain[4])-delta(M, x, 1)/2).max() < 1.e-9
        assert abs(proj02(E, plain[4])-delta(M, x, 0)/2).max() < 1.e-9
        L = abs((observed(E, pos[4])-observed(E, neg[4]))/2+.5).max()
        quad = abs((pos[3]+neg[3])/2-plain[3]-S).max()
        diff = abs(r02-delta(M, x, 0)/2).max()
        print(f"{i:2} {err:11.7f} {frame:11.7f} {y:10.7f} {abs(r12).max():11.7f}"
              f" {abs(r02).max():11.5f} {diff:11.7f} {quad:11.7f}")
        assert np.isfinite(err+frame+y+abs(r12).max()+abs(r02).max()+quad+L)
        assert L < 5*h*h and err < 10. and frame < 16*h**.5*sqrt(i)
        assert abs(r12).max() < 2*h**.5 and y < 6*h**.5
        assert quad < 90*h**1.5 and diff < .5 and abs(r02).max() > 1.
        print("  constant spin coefficient error", f"{L:.3e}")


def level_integrals(i):
    # Integer grid units t centred at each peak. The two tails do not meet.
    # The normalized sine and cosine in x1 have exact mean square one.
    first_unresolved = ceil((2*i-6)/3)
    assert 2*freq(i) < 2**i
    scale = 2.**(-i)
    square, residual, square0 = 0., 0., 0.
    for j in range(first, i+1):
        r = 2.**(i-3*j/2-3)
        m = max(0, ceil(r)-1)
        mass = 1+2*m*(1-(m+1)/r+((m+1)/r)*((2*m+1)/r)/6)
        density = 2.**(j-1-i)
        square += density*mass
        residual += 2.**(j-1)*2*2.**(-3*j/2-3)/3
        if j == i:
            continue
        if j >= first_unresolved:
            diff2 = 2.
        else:
            assert m >= 1
            # Positive offsets 1,...,m-1 and the last two offsets m,m+1.
            diff2 = 2*((m-1)*4/r**2+(1-(m-1)/r)**2+(1-m/r)**2)
        square0 += density*diff2/(4*scale**2*(2*pi*freq(j))**2)
    tail = 2.**(-(i+1)/2-3)/(3*(1.-2.**(-.5)))
    return square-residual-tail, square0


def scales():
    print(" i  extra mean square      (48*pi^2*h/i)*||D0 shift||^2")
    for i in [10, 13, 16, 24, 64, 256, 258, 512]:
        var, power = level_integrals(i)
        r = 48*pi**2*2.**(-i)*power/i
        print(f"{i:3}  {var:16.10f}   {r:18.10f}")
        if i >= 256:
            # Test also the bounded correction to the linear growth.
            d = 2*i-3*ceil((2*i-6)/3)
            constant = float(d)
            for l in range(1, 41):
                radius = 2.**((d+3*l)/2-3)
                trunc = ceil(radius)-1
                constant += 3*(4*(trunc-1)+(radius-trunc+1)**2
                               +(radius-trunc)**2)/radius**2
            assert abs(var-1.) < 1.e-10 and abs((r-1.)*i-constant) < 1.e-9
            print("     correction to the linear growth", f"{constant:.9f}")
        if i <= 16:
            n = 1 << i
            x = np.zeros((n, 4))
            x[:, 0] = np.arange(n)/n
            # Use sin/cos orthogonality but read x0 directly at every node.
            L, Q = 0., 0.
            for j in range(first, i+1):
                v = np.maximum(0., 1-abs((2.**j*x[:, 0]) % 2-1)*2.**(j/2+3))
                L += ((np.roll(v, 1)-np.roll(v, -1))**2).mean()*n*n/(16*pi*pi*freq(j)**2)
                Q += (v*v).mean()
            assert abs(L-power) < 1.e-8
            assert abs(Q-2.**(-first/2-3)/(3*(1.-2.**(-.5)))-var) < 1.e-11


def symbols():
    x, m, u, b, c = sp.symbols("x m u b c")
    fp, fm = sp.symbols("fp fm")
    # n = -u*(1-cos k)*m, stored by addition like m.
    sol = sp.solve([fp+fm-m, (1-x)*fp+(1+x)*fm-(2-2*x*x)*m], [fp, fm])
    assert sp.cancel(sol[fm]-m*(1-x)*(1+2*x)/(2*x)) == 0
    assert sp.cancel(sol[fp]-m*(1+x)*(2*x-1)/(2*x)) == 0
    print("Two angular branches at r=1/2:",
          [sol[j].subs({x: sp.Rational(1, 2), m: 1}) for j in [fp, fm]])
    # Stored shift. The projection of B^{r3} contains precisely -sigma B^{r2}.
    sig = sp.Symbol("sigma")
    eye = sp.eye(4)
    T0 = eye+sig*eye[:, 3]*eye[:, 2].T
    def biv(r, t):
        return eye[:, r]*eye[:, t].T-eye[:, t]*eye[:, r].T
    for r in range(3):
        assert T0.inv().T*biv(r, 3)*T0.inv() == biv(r, 3)-sig*biv(r, 2)
        for t in range(3):
            assert T0.inv().T*biv(r, t)*T0.inv() == biv(r, t)
    C = T0[1:, 1:]
    G = sp.Matrix(3, 3, lambda i, j: sp.Symbol("A%d%d" % tuple(sorted([i, j]))))
    v = sp.Matrix(sp.symbols("p1 p2")+(1,))
    def skew(M, v1):
        return (M-v1*M[2, :]-M[:, 2]*v1.T)/M[2, 2]
    assert (skew(C.T*G*C, C.T*v)-C.T*skew(G, v)*C).applyfunc(sp.expand).is_zero_matrix
    assert sp.cancel((C.T*G*C).det()-G.det()) == 0
    print("Cofactors, transformed U and preserved transverse determinant are exact.")
    # Identity at three signed components of a central difference.
    g = sp.Matrix(sp.symbols("g:3"))
    z1 = sp.Matrix([u, b, c])
    assert sp.expand(z1.dot(z1.cross(g))) == 0


if __name__ == "__main__":
    symbols()
    sample()
    scales()
