"""C8. Curved two-variable wave and transmission across a transverse plane."""
from itertools import product

import numpy as np
import sympy as sp

from boost_wave import Data, I, ETA, b, d, a, c, T, g, J12, J13, J23, rough, primitive, rows
from check import EYE, PAIRS, symbol, wedge
from corner_drift import generation
from face_layers import S, spin


# Upper triangular change in the DIFFERENTIALS used to prepare E, at zero.
old = np.eye(3)
old[0, 2] = 2
inv = np.linalg.inv(old)
gram = inv.T@(np.outer(T, T)-g)[:3, :3]@inv
U, V, Z = np.hstack([np.linalg.cholesky(gram[::-1, ::-1])[::-1, ::-1].T,
                      np.zeros((3, 1))])


def born(xz, i):
    q0 = np.abs(np.rint(xz*2.**i).astype(np.int64))
    mask = q0[..., 0] | q0[..., 1]
    k = np.maximum(1, mask & -mask)
    return np.where(mask == 0, 0, np.maximum(0, i-np.rint(np.log2(k)).astype(np.int64)))


def u(s, age):
    out = np.zeros_like(s)
    for j in range(6, 100):
        low, high = generation(j), generation(j+1)
        if low > age.max():
            break
        which = (low <= age) & (age < high)
        q = (age[which]-low)*np.pi/(2*(high-low))
        f = s[which]*2*np.pi
        out[which] = (np.cos(q)*np.sin(2**(2*low//3)*f)
                      +np.sin(q)*np.sin(2**(2*high//3)*f))*np.sqrt(2)
    return out


class Curve(Data):
    def __init__(self, i, amp=1., constant=False):
        super().__init__(i)
        self.amp, self.constant = amp, constant

    def geom(self, x):
        w = rough(x[..., 0], self.i)
        z = x[..., 2]
        s = primitive(x[..., 0], self.i)+z*(2+z)
        ds = w[..., None]*I[0]+(2*(1+z))[..., None]*I[2]
        dU = U[0]*ds
        dV = V[0]*ds+V[1]*I[1]
        dZ = Z[0]*ds+Z[1]*I[1]+Z[2]*I[2]
        r = np.sqrt(2)*U[0]*s
        return s, ds, dU, dV, dZ, np.cos(r), np.sqrt(2)*np.sin(r)

    def profile(self, x, s):
        if self.constant:
            return self.amp*np.ones_like(s)
        return self.amp*u(s, born(x[..., [0, 2]], self.i))

    def e(self, x):
        s, ds, dU, dV, dZ, F, H = self.geom(x)
        return (b[:, None]*dU[..., None, :]+d[:, None]*(F[..., None]*dV)[..., None, :]
                +a[:, None]*(dZ+H[..., None]*dV)[..., None, :]+np.outer(c, T))

    def y(self, x, sector):
        s = self.geom(x)[0]
        return (-2*self.profile(x, s))[..., None]*a

    def K(self, x, r, sector):
        p = x-self.h*I[r]/2
        s, ds, dU, dV, dZ, F, H = self.geom(p)
        def at(dx):
            return (dx*I[r]).sum(axis=-1)[..., None, None]
        base = -at(dZ)*J12-at(F[..., None]*dV)*J13+at(dU)*J23
        extra = (self.profile(p, s)*F*V[1]*(r == 1))[..., None, None]*spin
        return self.h*(base+extra)


def record():
    print(" i    store/h^(4/3)     angle       y       background  same-amplitude y   quadratic")
    for i in (9, 12, 15):
        M, N = Curve(i), Curve(i+1)
        h = M.h
        x = np.zeros((41, 4))
        nums = np.arange(41)
        x[:, 0] = h*nums
        x[:, 2] = h*((nums*11) % 37)
        E = M.e(x)
        assert np.max(abs(E[0].T@ETA@E[0]-g)) < 1.e-11
        assert np.max(abs(E-N.e(x))) < 1.e-11
        assert np.max(abs(M.y(x, 0)-N.y(x, 0))) < 1.e-10
        invE = np.linalg.inv(E)
        W = invE@spin@ETA@invE.swapaxes(-1, -2)
        s, ds, dU, dV, dZ, F, H = M.geom(x)
        W *= (F*V[1])[..., None, None]
        assert np.max(abs(W@ds[..., None])) < 1.e-11
        assert np.max(abs(E@W[:, :, 1:2]-a[:, None])) < 1.e-11
        assert np.max(abs(W@(E.swapaxes(-1, -2)@ETA@E)[:, :, 3:])) < 1.e-11
        err = 0.
        for r in range(4):
            def turn(A, p):
                K = A.K(p+A.h*I[r]/2, r, 0)
                return np.linalg.solve(I-K/2, I+K/2)
            diff = turn(M, x)-turn(N, x)@turn(N, x+I[r]*N.h)
            err = max(err, abs(diff).max()/h**(4/3))
        at = rows(M, x)
        angle, y = [np.max(abs(at[k])) for k in (4, 6)]
        plain = rows(Curve(i, amp=0), x)
        const = rows(Curve(i, constant=True), x)
        # No displacement on a passive plaquette. The data still violate
        # the reading in the spatial direction a.
        assert np.max(abs(at[6]@E[0, :, 3])) < 1.e-10
        assert np.max(abs(at[6]@a)) > .01
        minus = rows(Curve(i, amp=-1., constant=True), x)
        quad = abs((const[3]+minus[3])/2-plain[3]-S).max()
        assert quad < h**(1/3)
        dc = abs(plain[3]+S).max()
        dy = abs(const[6]-plain[6]+np.linalg.det(E)[:, None]*(ETA@a)/4).max()
        print(f"{i:2}   {err:12.7f}  {angle:11.6f}  {y:9.6f}   {dc:11.8f}   {dy:13.9f}   {quad:10.7f}")
        assert err < 4 and min(angle, y) > .01 and dc < 2*h**(1/3) and dy < h**(1/3)


def symbolic_rows():
    # Start with the parent C2 matrix, use t=1 transverse to the plane 0,2.
    e = EYE
    a0, b0 = sp.symbols("a0 b0", nonzero=True)
    x, y, r = sp.symbols("x y r")
    gx = sp.Matrix(4, 4, lambda i, j: sp.Symbol("g%d%d" % tuple(sorted([i, j]))))
    u0, v, w, lam = gx[:, 3]
    A, B, C, D, E, F = sp.symbols("A B C D E F")
    H0, H1, H2 = sp.symbols("H0 H1 H2")
    free = sp.Matrix([H0, H1, H2])
    def zero(X):
        assert not any(sp.Matrix(X).applyfunc(sp.cancel)), X
    for axis in (False, True):
        B2 = 0 if axis else b0
        trig = {x: (1-a0**2)/(1+a0**2), y: (1-B2**2)/(1+B2**2),
                r: B2*(1+a0**2)/(a0*(1+B2**2))}
        h = e[:, 2]-r*e[:, 0]
        forms = [wedge(h, e[:, 1]), wedge(h, e[:, 3]), wedge(e[:, 1], e[:, 3])]
        W = [sp.zeros(4), sp.zeros(4), sp.zeros(4), sp.zeros(4)]
        for t, coeff in [(1, [A, B, C]), (3, [D, E if axis else -A, F])]:
            W[t] = sum((a*b for a, b in zip(coeff, forms)), sp.zeros(4))
        m = W[1][:, 1]+W[3][:, 3]
        inp = sp.Matrix([0]+[X[j, l] for X in W for j, l in PAIRS]).col_join(-2*m)
        op = symbol(gx, [a0, 0, B2, 0])
        vec = op*inp.subs(trig)
        zero(vec[:17, :])
        ids = [17+6*i+PAIRS.index((l, 3)) for i, l in product(range(3), repeat=2)]
        vv = sp.Matrix([1, 0, r])
        ang = sp.Matrix(3, 3, list(-vec[ids, :]/2))
        ang += (free.dot(vv)*sp.eye(3)-free*vv.T).subs(trig)
        read = vec[44]+free.dot(vv).subs(trig)
        if not axis:
            expr = [A*w-D*gx[1, 2]-H0, -A*u0+D*gx[0, 1]-H2,
                    2*A*v+B*lam-D*gx[1, 1],
                    (r*gx[0, 0]-gx[0, 2])*D+(2-x)*u0*F-H1,
                    (r*gx[0, 2]-gx[2, 2])*D+(2-y)*w*F-r*H1,
                    A*(w-r*u0)+D*(r*gx[0, 1]-gx[1, 2])-C*lam+v*F+H0+r*H2]
            h0, h2, bb, d0, d2, cc = expr
            check = sp.Matrix([[-r*h2, r*bb, r*h0],
                               [d0, cc, d2], [h2, -bb, -h0]])
            zero(ang-check.subs(trig))
            subs = {H0: w*A-gx[1, 2]*D, H2: -u0*A+gx[0, 1]*D}
            subs[C] = (2*(subs[H0]+r*subs[H2])+v*F)/lam
            eq = (2+y)*H0+r*(2+x)*H2
            zero([read.subs({k: sp.sympify(value).subs(trig)
                             for k, value in subs.items()})-eq.subs(subs).subs(trig)])
        else:
            data = {D: D, E: -gx[1, 2]*D/w, F: gx[2, 2]*D/w, H0: 0}
            L, U = u0*gx[2, 2]/w, gx[0, 1]-u0*gx[1, 2]/w
            beta = -u0*gx[1, 2]/w
            J = L-gx[0, 2]
            data[B] = (gx[1, 1]*D+v*(data[E]-A))/lam
            data[C] = (w*A-gx[1, 2]*D+v*data[F])/lam
            data[H1] = (J+L*(1-trig[x]))*D
            data[H2] = u0*(1-trig[x])*A+(U+beta*(1-trig[x]))*D
            actual = sp.Matrix(list(ang)+[read])
            zero(actual.subs(data))
            cols = [B, C, E, F, H0, H1, H2]
            # Rows 10,11,12,20,21,22 and passive reading.
            minor = actual[3:, :].jacobian(cols)
            det = sp.factor(minor.det(method="domain-ge"))
            assert abs(sp.cancel(det/(lam**2*w**2))) == 3
            proj = sp.Matrix(3, 3, lambda i, j: (W[j]*gx)[i, 3]-(W[3]*gx)[i, j])
            zero(proj.subs(r, 0).subs(data)+D*sp.Matrix([0, J, U])*e[:3, 0].T)
            scalar = (J*H2-U*H1).subs(data)
            zero([scalar-(1-trig[x])*(u0*J*A+(J*beta-U*L)*D)])
            print("C2 angular and passive reading, axial minor:", det)


def children():
    p, q = sp.symbols("p q", nonzero=True)
    signs = list(product((1, -1), repeat=2))
    xs = [p*i for i, j in signs]
    ys = [q*j for i, j in signs]
    rr = [x/y for x, y in zip(xs, ys)]
    z = sp.symbols("z0:4")
    B = [(2+y)*v/((2+x)*r) for x, y, r, v in zip(xs, ys, rr, z)]
    rows0 = [sum((x-1)*a for x, a in zip(xs, t)) for t in (z, B)]
    rows0 += [sum((r-1)*a for r, a in zip(rr, t)) for t in (z, B)]
    M = sp.Matrix(rows0).jacobian(z)
    det = sp.factor(M.det(method="domain-ge"))
    assert sp.factor(det-192*(p*p-q*q)/(4-p*p)**2) == 0
    assert M.subs({p: sp.Rational(2, 3), q: sp.Rational(2, 3)}).rank() == 3
    print("Four children with unequal parent cosines. Determinant:", det)
    x, r = sp.symbols("x R")
    f = x*(2-x)/(3-2*x*x)
    assert sp.cancel(f.diff(x)*(3-2*x*x)**2) == 4*x**2-6*x+6
    coeff = lambda x: (1+x)*(1+r*(1-x))/(2*x)
    assert sp.cancel(coeff(p)+coeff(-p)-1) == 0
    assert sp.cancel(p*(coeff(p)-coeff(-p))-1-r*(1-p*p)) == 0
    assert coeff(-sp.Rational(1, 2)).subs(r, 1) == -sp.Rational(5, 4)
    assert coeff(-sp.Rational(1, 2)).subs(r, -2) == 1
    assert coeff(sp.Rational(1, 2)).subs(r, -2) == 0
    # Close to R=-1, neither prescribed sign works up to pi on a fixed window.
    eps = sp.Symbol("eps", positive=True)
    assert not sp.cancel(coeff(-eps/(1-eps)).subs(r, -1+eps))
    assert not sp.cancel(coeff(eps/(1+eps)).subs(r, -1-eps))
    g0 = sp.Matrix(g).applyfunc(sp.Rational)
    vals = []
    for j, l in [(0, 2), (2, 0)]:
        L = g0[l, l]*g0[j, 3]/g0[l, 3]
        vals.append(sp.cancel(L/(2*L-g0[j, l])))
    assert vals == [sp.Rational(16, 39), sp.Rational(35, 71)]
    print("Axis at 2pi/3, minus child for R=1: -5/4. R=-2 gives (0,1).")
    print("Two axes in the rational background:", *vals)


if __name__ == "__main__":
    symbolic_rows()
    children()
    record()
