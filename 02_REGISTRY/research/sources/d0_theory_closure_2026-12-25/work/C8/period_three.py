"""C8. A drifting period-three wave and two independent readings of the transverse curl."""
from itertools import product
from math import pi

import numpy as np
import sympy as sp

from check import EYE, PAIRS, symbol, wedge
from dual_plane import Data, ETA, I, R, P, T, z, rows, zero
from mixed_curl import flow

E0 = np.stack([z, *P.T], axis=1)@R
N = P[:, 2]
xi = N@ETA@E0
spin = (np.outer(z, N)-np.outer(N, z))@ETA
eps = 1/64


def profile(t, i):
    w = 1+eps*flow(t, i, 1/3)
    sig = eps*flow(t, i, 2/3)
    a = np.zeros_like(t)
    da = np.zeros_like(t)+1/i
    for j in range(1, i):
        angle = 2*pi*((t*(1 << j)) % 1)
        a += np.sin(angle)/(2*pi*(1 << j)*j*(j+1))
        da += np.cos(angle)/(j*(j+1))
    return w, sig, eps*a, eps*da


def packets(s, birth):
    u = np.zeros_like(s)
    for j in range(6, 100):
        lo, hi = ((4**k+3**k-1)//3**k for k in [j, j+1])
        if lo > birth.max():
            break
        a = (birth-lo)*pi/(2*(hi-lo))
        tone = lambda q: np.sin(2*pi*((s*(1 << (2*q//3))) % 1))
        u = np.where((birth >= lo) & (birth < hi),
                     np.cos(a)*tone(lo)+np.sin(a)*tone(hi), u)
    return np.sqrt(2)*u


class Triple(Data):
    def __init__(self, i, amp=None):
        super().__init__(i)
        self.amp = amp

    def e(self, x):
        w, sig, a, _ = profile(x[..., 0], self.i)
        return (E0+(w-1)[..., None, None]*np.outer(z, R[0])
                +sig[..., None, None]*np.outer(P[:, 0], I[0])
                +a[..., None, None]*np.outer(N, xi))

    def pulse(self, x):
        if self.amp is not None:
            return np.zeros(x.shape[:-1])+self.amp
        n = np.abs(np.rint(x[..., 0]/self.h)).astype(np.int64)
        age = np.rint(np.log2(np.maximum(1, n & -n))).astype(np.int64)
        birth = np.where(n == 0, 0, np.maximum(self.i-age, 0))
        sign = np.where(n % 3 == 0, 1., -.5)
        return np.sqrt(2)*sign*packets(x[..., 1]+x[..., 2], birth)

    def y(self, x, sector):
        E = self.e(x)
        g = T(E)@ETA@E
        M = E[..., :, 1]-E[..., :, 3]*(g[..., 1, 3]/g[..., 3, 3])[..., None]
        return (-2*self.pulse(x))[..., None]*M

    def K(self, mid, r, sector):
        x = mid-self.h*I[r]/2
        w, _, _, da = profile(x[..., 0], self.i)
        E = self.e(x)
        g = T(E)@ETA@E
        v, u = (g[..., j, 3]/g[..., 3, 3] for j in (1, 2))
        f = -1.5
        a = (f-1)*I[r, 2]
        b = -v*a
        c = v*f*I[r, 1]+u*(2*f-1)*I[r, 2]+f*I[r, 3]
        def biv(i, j):
            return E[..., :, i:i+1]@T(E[..., :, j:j+1])-E[..., :, j:j+1]@T(E[..., :, i:i+1])
        Q = a[..., None, None]*biv(2, 1)+b[..., None, None]*biv(2, 3)+c[..., None, None]*biv(1, 3)
        return self.h*((da*xi[r]/(R[0, 0]*w))[..., None, None]*spin+self.pulse(x)[..., None, None]*(Q@ETA))


def differences(E, ang):
    def read(t, j, k):
        V = E[:, :, j:j+1]@T(E[:, :, k:k+1])
        return np.einsum("nij,nij->n", ang[0, :, t], ETA@(V-T(V))@ETA)/(2*np.linalg.det(E))
    return read(2, 1, 2)-read(3, 1, 3), -read(1, 1, 2)-read(3, 2, 3)


def trial():
    print(" i   storage   angular error   reading error  trace error   min trace")
    for i in [10, 14, 18]:
        F, H = Triple(i), Triple(i+1)
        h = F.h
        x = np.zeros((23, 4))
        x[:, 0] = h*np.arange(-11, 12)
        x[:, 1] = h*((np.arange(23)*7) % 17)
        x[:, 2] = h*((np.arange(23)*11) % 19)
        E = F.e(x)
        g = T(E)@ETA@E
        S = g[:, 1:3, 1]-g[:, 1:3, 3]*(g[:, 3, 1]/g[:, 3, 3])[:, None]
        assert abs(E-H.e(x)).max()+abs(F.y(x, 0)-H.y(x, 0)).max() < 1.e-12
        storage = 0.
        for r in range(4):
            def turn(M, y):
                K = M.K(y+M.h*I[r]/2, r, 0)
                return np.linalg.solve(I-K/2, I+K/2)
            storage = max(storage, abs(turn(F, x)-turn(H, x)@turn(H, x+H.h*I[r])).max()/h**(1+1/9))
        moving = rows(F, x)
        probe = np.stack(differences(E, moving[4]), axis=1)
        err = abs(probe-2*S*F.pulse(x)[:, None]).max()
        reading = np.einsum("nij,ni->nj", E, moving[6][0])/(np.linalg.det(E)[:, None])
        err_y = abs(reading[:, 1:3]+S*F.pulse(x)[:, None]/4).max()
        # Polarize the full trace on identical frames. The boost at the base is retained.
        def trace(a):
            return np.trace(rows(Triple(i, a), x)[3], axis1=1, axis2=2)
        target = -19*S[:, 0]/2
        err_t = abs((trace(1.)+trace(-1.))/2-trace(0.)-target).max()
        print(f"{i:2} {storage:10.5f} {err:14.6g} {err_y:15.6g} {err_t:12.5g} {target.min():11.5f}")

        assert np.isfinite([storage, err, err_y, err_t]).all()
        assert storage < 2 and err < .3*h**(1/9) and err_y < .6*h**(1/9)
        assert err_t < .0001 and target.min() > 9.49


def algebra():
    # Read all relevant C2 blocks without substituting a numerical metric.
    g = sp.Matrix(4, 4, lambda j, k: sp.Symbol("g%d%d" % tuple(sorted([j, k]))))
    u, v, w, lam = g[:, 3]
    t = sp.Symbol("t")
    x = (1-t*t)/(1+t*t)
    M, L, f, o = sp.symbols("M L f o")
    S = g[1:3, 1:3]-g[1:3, 3]*g[3, 1:3]/lam
    a, p = L-o, f-M
    W = [sp.zeros(4)]
    basis = [wedge(EYE[:, j], EYE[:, k]) for j, k in [(2, 1), (2, 3), (1, 3)]]
    for co in [(a, v*(o-a)/lam, (w*a+v*f)/lam),
               (p, (w*o-v*p)/lam, w*(f+p)/lam), (0, o, f)]:
        W.append(sum((d*B for d, B in zip(co, basis)), sp.zeros(4)))
    m = sum((W[j][:, j] for j in range(4)), sp.zeros(4, 1))
    vec = [0]+[B[j, k] for B in W for j, k in PAIRS]
    res = symbol(g, [t, 0, 0, 0])*sp.Matrix(vec).col_join(-2*m)
    zero(res[:17, :])
    angular = res[17:41, :].reshape(4, 6)/2
    pair = sp.Matrix([angular[2, 3]-angular[3, 4], -angular[1, 3]-angular[3, 5]])
    B = sp.Matrix([f, o])
    zero(pair-S*(m[1:3, 0]-2*B))
    zero(angular[1:3, 2]+u*((1-x)*m[1:3, 0]+B))
    zero(res[42:44, 0]+S*m[1:3, 0])
    zero([res[44]])
    J = sum((W[r]*g*W[k]-W[k]*g*W[r])[r, k] for r, k in PAIRS)
    trace = (-2*J+2*m.dot(res[41:, 0])).subs({M: 1, L: 0, o: 0})
    zero([trace+2*(f*f-f+1)*S[0, 0]])
    # Free terms for every first jet of a frame.
    D = [sp.Matrix(4, 4, sp.symbols("d%d_0:16" % j)) for j in range(3)]+[sp.zeros(4)]
    U = sp.Matrix([D[j].trace()-sum(D[r][r, j] for r in range(4)) for j in range(4)])
    F = lambda r, j: -U[j]+D[j][r, r]-D[r][r, j]
    for j, k in [(1, 2), (2, 1)]:
        zero([F(k, j)-F(3, j)-D[j][k, k]+D[k][k, j]+D[j][3, 3]])
    print("Exact C2 pair: S (m-2B). Full trace ratio at f=-3/2:",
          sp.cancel(trace.subs(f, -sp.Rational(3, 2))/S[0, 0]))
    r = sp.Symbol("r", positive=True)
    b = lambda a: (1+a)*(5-2*a)/(6*a)
    zero([b(r)+b(-r)-1, r*(b(r)-b(-r))*(sp.Rational(3, 2))-r*r-
          (sp.Rational(3, 2)-(2*r*r-1))])
    print("Forced factors on both children at 2pi/3:", b(sp.S.Half), b(-sp.S.Half))


def branches():
    # A path is cut on the first nonzero scalar M*delta. Other children use storage.
    def depth(K):
        if 2 not in K:
            return 0
        # 0 = zero angle, 2 = pi, 1 = neither, all descendants of 1 or 2 are of type 1.
        return 1+max(depth(q) for q in product(*[(0, 2) if j == 0 else (1,) for j in K]))
    counts = [depth(K) for K in product(range(3), repeat=3) if any(K)]
    assert max(counts) == 3
    print("Scalar recovery. Nodes by required depth:", [counts.count(j) for j in range(4)])
    # Illustration only. The proof uses the two returning paths on an interval.
    print(" steps  minus only    plus then minus    combined squared")
    for j in (1, 3, 8, 20):
        p = [1., 1.]
        for k in [0, 1]:
            q = 2*pi/3
            for u in range(j):
                q = q/2 if k and u == 0 else pi-q/2
                r = np.cos(q)
                p[k] *= (1+r)*(5-2*r)/(6*r)
        value = p[0]**2+p[1]**2
        assert value > 1.05
        print(f"{j:6} {p[0]:11.6f} {p[1]:18.6f} {value:19.6f}")


class LongTurn(Data):
    """A flat record, with a rotating frame and no power estimate on the axial difference."""

    @staticmethod
    def transform(a):
        boost = (np.outer(P[:, 1], N)-np.outer(N, P[:, 1]))@ETA
        return I+np.sinh(a)[..., None, None]*boost+(np.cosh(a)-1)[..., None, None]*(boost@boost)

    def e(self, x):
        w, sig, a, _ = profile(x[..., 0], self.i)
        return self.transform(a)@(E0+(w-1)[..., None, None]*np.outer(z, R[0])
                                  +sig[..., None, None]*np.outer(P[:, 0], I[0]))

    def K(self, mid, r, sector):
        s = mid[..., 0]
        dh = self.h*I[r, 0]/2
        a = profile(s-dh, self.i)[2]-profile(s+dh, self.i)[2]
        boost = (np.outer(P[:, 1], N)-np.outer(N, P[:, 1]))@ETA
        return (2*np.tanh(a/2))[..., None, None]*boost


def longitudinal():
    g = sp.Matrix(4, 4, lambda j, k: sp.Symbol("g%d%d" % tuple(sorted([j, k]))))
    t = sp.Symbol("t", nonzero=True)
    ax = sp.symbols("n0:6")
    W = sum((a*wedge(EYE[:, j], EYE[:, k]) for a, (j, k) in zip(ax, PAIRS)), sp.zeros(4))
    res = symbol(g, [t, 0, 0, 0])*sp.Matrix([0, *ax]+[0]*22)
    zero(res[:17, :])
    A = res[17:41, :].reshape(4, 6)/2
    h = (W*g)[:3, 3]
    zero(-A[:3, [2, 4, 5]]-h[0]*sp.eye(3)+h*EYE[:3, 0].T)
    zero([res[44]-h[0], A[2, 3]-A[3, 4], -A[1, 3]-A[3, 5]])
    D = wedge(*[EYE[:, j]-g[j, 3]/g[3, 3]*EYE[:, 3] for j in (1, 2)])
    zero(g[3, :]*A*sp.Matrix([D[i, j] for i, j in PAIRS]))
    s = sp.Symbol("s", nonzero=True)
    zero([(1+s**-2)*(1+s)/4-(s+1/s)*(1+1/s)/4])
    print("Free axial link. Both angular differences and normalized 12 sum are unchanged.")
    print(" i    flat max   axial coefficient, scaled")
    for i in [8, 11, 14]:
        F = LongTurn(i)
        m = 1 << i
        x = np.arange(m)[:, None]*F.h*I[0]
        r = rows(F, x[:18])
        err = max(abs(y).max() for y in r)
        # e_3 and e_0 are the third spatial and the time coordinates in the internal basis.
        K = F.K(x+F.h*I[0]/2, 0, 0)[:, 3, 0]/F.h
        amp = abs(np.fft.fft(np.roll(K, -1)-K)[m//4])/m
        val = amp*pi*(i-2)*(i-1)/(2*eps)
        print(f"{i:2}  {err:10.4g}       {val:18.12f}")
        assert err < 1.e-6 and abs(val-1.) < 1.e-7


if __name__ == "__main__":
    algebra()
    branches()
    trial()
    longitudinal()
