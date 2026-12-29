"""C8. The exceptional passive polarization and old-site transfer in three variables."""
from itertools import product

import numpy as np
import sympy as sp

from birth import Trial
from check import BASE, ETA, SKEW, site_rows
from helicity import I, a, b, index, mu, cayley_value, full_test

A, B = a[:3], b[:3]
N = np.cross(A, B)
Q = 2*np.pi/3
eps, amp = 1/4, 1/8
d = np.array([0, 1, 1, 0])
W0 = np.outer(d, I[0])-np.outer(I[0], d)
W3 = -np.outer(d, I[3])+np.outer(I[3], d)
rot = BASE@np.stack([W0, 0*W0, 0*W0, W3])@BASE.T@ETA
square = np.trace(rot@rot, axis1=-1, axis2=-2)/2
bracket = (rot[0]@rot[3]-rot[3]@rot[0])@ETA


def weights(m):
    l = 1 << (m.bit_length()-1)
    t = m/l
    alpha = l**-2*(1-1.5*max(0., t-1.5))
    beta = m**-2.5+m**-2*max(0., 1-8*abs(t-1.25))
    return alpha, beta


def fractional(j, m, n):
    # Small integer n at very late levels. For full grids only j <= 12 is used.
    return np.ldexp(float(index(m)), -j)*n


def letter(j, x, y, entire=False):
    """Integer indices of xi,zeta. Evaluate the infinite tails exactly by aliasing."""
    prefix = np.zeros_like(y, dtype=float)
    r = np.zeros_like(x+y, dtype=float)
    bare = np.zeros_like(r)
    for m in range(4, j+1):
        alpha, beta = weights(m)
        na, nb = weights(m+1) if m < j else (0., 0.)
        p, q = 2*np.pi*fractional(j, m, x), 2*np.pi*fractional(j, m, y)
        f = np.cos(q)-1+.25*np.sin(q)
        H = 1+3*eps*(prefix+beta*f)
        assert H.min() > .5
        prefix += (beta-nb)*f
        term = amp*(alpha-na)*np.sin(p)
        r += term/H
        bare += term
    return H, r if not entire else bare/H


class Record(Trial):
    def __init__(self, j, coupled=True, entire=False):
        super().__init__(j)
        self.coupled, self.entire = coupled, entire

    def e(self, x):
        n = np.rint(np.ldexp(x, self.j))
        H, r = letter(self.j, n@a, n@b, self.entire)
        f = I+((H-1)/3)[..., None, None]*np.outer(b, b)
        return BASE@(f+r[..., None, None]*np.outer(I[3], a))

    def K(self, x, i, sector):
        if not self.coupled:
            return np.zeros(x.shape[:-1]+(4, 4))
        h = 2.**-self.j
        p = np.rint((x@a)/h)
        angle = mu*h*np.cos((2*np.pi*index(self.j)*h)*p)
        return cayley_value(angle, square[i])[..., None, None]*rot[i]


def residual(j, x, y, entire=False):
    first, second = np.zeros_like(x+y, float), np.zeros_like(x+y, float)
    for i, step in product(range(3), (-1, 1)):
        H, r = letter(j, x+step*A[i], y+step*B[i], entire)
        first += .5*step*N[i]*H*r
        second += .5*step*B[i]*r
    return (first[..., None]*B-second[..., None]*N)/3


def loops():
    tests = np.stack([ETA@BASE@np.array(W, float)@BASE.T@ETA for W in SKEW])
    for j in (4, 5, 8, 12):
        h = 2.**(-j)
        n = np.random.default_rng(997+j).integers(0, 1 << j, (10, 4))
        x = n*h
        old, fine = Record(j), Record(j+1)
        assert np.max(abs(old.e(x)-fine.e(x))) < 1.e-13

        def R(K):
            return np.linalg.inv(I-K/2)@(I+K/2)
        for i in range(4):
            w = I[i]*h/4
            u = R(old.K(x+2*w, i, 0))
            pair = R(fine.K(x+w, i, 0))@R(fine.K(x+3*w, i, 0))
            assert np.max(abs(pair-u)) < 2.e-14
        for entire in (True, False):
            ge, gk, gp, gy = site_rows(Record(j, False, entire), x, h, ETA, (0, 15))
            K = np.einsum('sxrab,kab->sxrk', gk*h*h, tests)/np.linalg.det(BASE)
            Z = residual(j, n@a, n@b, entire)
            target = np.zeros_like(K)
            target[:, :, 3, 0] = Z[:, 2]
            target[:, :, 3, 1] = -Z[:, 1]
            target[:, :, 3, 3] = Z[:, 0]
            assert np.max(abs(K-target)) < 2.e-13
            assert max(np.max(abs(Y)) for Y in (ge*h*h, gp*h*h, gy*h)) < 5.e-13
    print("Exact storage and linear readout of all passive components checked on four grids")
    base = sp.Matrix(BASE).applyfunc(lambda x: sp.Rational(float(x)))
    g = base.T*sp.Matrix(ETA).applyfunc(int)*base
    w0, w3 = [sp.Matrix(K).applyfunc(int) for K in (W0, W3)]
    C = w0*g*w3-w3*g*w0
    b0 = sp.Matrix(B)
    mean_u = -sp.S(1)/128
    adj = (1+3*mean_u)*sp.eye(3)-mean_u*b0*b0.T
    limit = -base.det()*(adj*C[:3, 3])[0]/256
    assert limit == sp.Rational(9875, 1048576)
    print("Exact full C6 limit for BASE:", limit)
    for j in (4, 5):
        de, dk, lr = full_test(j, family=Record, axis=0, phase=a, commutator=bracket)
        assert abs(de+dk-lr) < 3.e-8 and abs(lr-float(limit)) < 2.e-13
        print(f"j={j} all nodes, full C6 {de+dk:.9f}   quadratic {lr:.9f}")


def algebra():
    X, Y, Z, w, alpha, beta = sp.symbols('X Y Z w alpha beta')
    i = sp.I
    lam = (beta-i*alpha)/(beta+i*alpha)
    plus = -(1+lam)*w/(2*beta)
    minus = sp.cancel(plus/lam)
    assert sp.cancel(alpha*(lam+1)+beta*(lam-1)/i) == 0
    assert sp.cancel((lam-1)*w/(2*i)-alpha*plus) == 0
    yp = -2*X*minus/(Y-X)
    ym = 2*Z*plus/(Z-Y)
    measured = (beta-i*alpha)*yp/2+(beta+i*alpha)*ym/2+w
    H = (X*Z-Y**2)/((Y-X)*(Z-Y))
    assert sp.cancel(measured-w*H) == 0
    assert sp.cancel(measured.subs({X: 1, Y: 2, Z: 4})) == 0
    print("Exact common multiplier for all three branches: (X Z-Y^2)/((Y-X)(Z-Y))")

    b0 = sp.Matrix(B)
    for sign in (-1, 1):
        factors = []
        for idx, shift in ((2, 0), (-2, 0), (1, 0), (-2, 1), (1, 1)):
            q = sp.pi*sign*idx/3
            v = sp.pi*shift
            P = sp.Matrix([0, sp.sin(q), sp.sin(v-q)])
            R = sp.Matrix([1, -sp.cos(q), -sp.cos(v-q)])
            aa, bb = b0.dot(P)/3, b0.dot(R)/3
            assert sp.Matrix.hstack(P, R, b0).det() != 0
            t = sp.symbols('t', real=True)
            target = sp.Matrix([sp.sin(t), sp.sin(q-t), sp.sin(v-q-t)])
            assert (target-P*sp.cos(t)-R*sp.sin(t)).applyfunc(sp.trigsimp).is_zero_matrix
            if idx in (-2, 2) and shift == 0:
                assert aa == bb == 0
            else:
                factors.append(sp.expand_complex(lam.subs({alpha: aa, beta: bb})))
        assert factors[0] == 1 and factors[1] == factors[2].conjugate()
        M = sp.Matrix([[v**j for v in factors] for j in range(3)])
        assert (M.conjugate().T*M-3*sp.eye(3)).applyfunc(sp.simplify).is_zero_matrix
        assert M[:2, :].rank() == 2
    print("Both signs: 4 child bases invertible, three-step matrix M* M = 3 I")


def high_residual(j, digits=85):
    # Evaluate the two shifts in zeta analytically with an independent
    # implementation of the weights and exact integer phases.
    import mpmath as mp
    with mp.workdps(digits):
        def tails(m):
            g = 2**(int(m).bit_length()-1)
            t = mp.mpf(m)/g
            return ((1-mp.mpf('1.5')*max(0, t-mp.mpf('1.5')))/g**2,
                    1/(m**2*mp.sqrt(m))+max(0, 1-8*abs(t-mp.mpf('1.25')))/m**2)

        h = mp.mpf(2)**(-j)
        angles = {m: 2*mp.pi*h*((1-(-2)**m)//3) for m in range(4, j+1)}
        terms = {}
        for y in range(-4, 5):
            prefix = mp.mpf(0)
            for m in range(4, j+1):
                q = y*angles[m]
                f = mp.cos(q)-1+mp.sin(q)/4
                beta = tails(m)[1]
                terms[m, y] = 1+3*(prefix+beta*f)/4
                prefix += (beta-tails(m+1)[1])*f
        target = mp.mpf(0)
        for y in range(-3, 4):
            z1 = [mp.mpf(0)]*7
            z2 = [mp.mpf(0)]*7
            for m in range(4, j+1):
                w = tails(m)[0]-(tails(m+1)[0] if m < j else 0)
                if w == 0:
                    continue
                p = angles[m]
                c = mp.cos(p)
                f1 = -(1-c)*(terms[j, y+1]/terms[m, y+1]-terms[j, y-1]/terms[m, y-1])
                f2 = (1+2*c)*(1/terms[m, y+1]-1/terms[m, y-1])/2
                for x in range(-3, 4):
                    v = w*mp.sin(p*x)/24
                    z1[x+3] += v*f1
                    z2[x+3] += v*f2
            for v, w in zip(z1, z2):
                target = max(target, abs(v+2*w), abs(-v+w))
        return float(target*j**5*mp.sqrt(j))


def check_origin():
    l = np.arange(-3, 4, dtype=float)
    print("j    alpha*j^2  beta*j^2   min delta/Hscale    residual*j^5.5")
    for j in (64, 80, 112, 128, 160, 224, 256):
        H, r = letter(j, l[:, None], l[None, :])
        z = residual(j, l[:, None], l[None, :])
        alpha, beta = weights(j)
        first = np.min(abs(np.diff(H[0])))
        second = np.min(abs(H[0, 1:-1]**2-H[0, :-2]*H[0, 2:]))
        assert min(first, second) > .15*beta
        # A genuine time component remains even in the broad plateaux.
        assert np.max(abs(r)) > .5*amp*alpha
        value = np.max(abs(z))*j**5.5
        if value < 1.e-5:
            fine = high_residual(j)
            assert abs(fine-value) < 1.e-7 and 0 < fine < 1.e-7
            value = fine
        assert value < 2.
        print(f"{j:3d}  {alpha*j*j:10.6f} {beta*j*j:10.6f} {first/beta:16.6f} {value:18.6e}")

    for m in range(4, 4000):
        u, v = weights(m)
        ua, va = weights(m+1)
        assert abs(u-ua)*m**3 < 15 and abs(v-va)*m**3 < 25
        assert u >= m**-2-1.e-14 and v >= m**-2.5
        assert (u == ua or v == m**-2.5)
    print("Separated changes and the lower floor checked for 3996 levels")


def curl(field, step=1):
    v = np.zeros_like(field, dtype=complex)
    for d0, v0 in zip(((0, 1, 0), (1, -1, 0), (-1, -1, 1)), np.eye(3)):
        dr = np.roll(field, -np.array(d0)*step, (0, 1, 2))-np.roll(field, np.array(d0)*step, (0, 1, 2))
        v += np.cross(v0, dr)/2
    return v


def operator(r, H):
    # Array coordinates (xi, zeta, x_2), values in the original spatial basis.
    t = ((H-1)/3)[None, :, None, None]
    return curl(r)+B*((curl(t*r)@B)[..., None])


def partial(f, q, v):
    x, _, z = f.shape[:3]
    ex = np.exp(-1j*q*np.arange(x))
    ez = np.exp(-1j*v*np.arange(z))
    return np.einsum("ijkl,i,k->jl", f, ex, ez)/(x*z)


def levels():
    rng = np.random.default_rng(1007)
    m = 12
    H = 1+.1*np.cos(Q*np.arange(m))+.05*np.sin(Q*np.arange(m))
    r = rng.standard_normal((m, m, m, 3))
    f = operator(r, H)
    for sign in (-1, 1):
        k = Q*sign
        total = 0.
        for q, v in product((k/2, -k), (0, np.pi)):
            t = partial(r, q, v)
            total += t[::2]
            P = np.array([0, np.sin(q), np.sin(v-q)])
            R = np.array([1, -np.cos(q), -np.cos(v-q)])

            def measured(z):
                ahead, behind = np.roll(z, -1, axis=0), np.roll(z, 1, axis=0)
                return .5j*np.cross(P, ahead+behind)+.5*np.cross(R, ahead-behind)
            predicted = measured(t)+B*(measured(((H-1)/3)[:, None]*t)@B)[:, None]
            assert np.max(abs(predicted-partial(f, q, v))) < 3.e-15
        assert np.max(abs(total-partial(r[::2, ::2, ::2], k, 0))) < 4.e-15
    print("12^3 random data: true three-axis operator and old-site transfer, including both pi branches")

    def single(N0, sign):
        xi = np.arange(N0)
        Z = 1+.1*np.cos((2*np.pi/N0)*xi)+.05*np.sin((2*np.pi/N0)*xi)
        data = (np.cos(sign*Q*xi)[:, None, None, None]*A/Z[None, :, None, None])
        return data+np.zeros((1, 1, 3, 1)), Z
    prev = None
    for j in range(6):
        n = 3 << j
        mask, Z = single(n, (-1)**j)
        assert np.max(abs(operator(mask, Z))) < 2.e-13
        assert np.max(abs(mask[1]-mask[0])) > 1.
        if prev is not None:
            assert np.max(abs(mask[::2, ::2]-prev)) < 2.e-13
        prev = mask
    print("Hostile control: exact retained period-three mask with zero residual and no common modulus")


if __name__ == '__main__':
    algebra()
    levels()
    loops()
    check_origin()
