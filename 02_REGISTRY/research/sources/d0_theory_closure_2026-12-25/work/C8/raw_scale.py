"""C8. Probe K versus probe omega in the very same angular letter."""
from itertools import product, permutations

import numpy as np
import sympy as sp

from gauge_peaks import I, ETA, E0, U, V, Flat, T, alpha, beta, boost, flow, site_rows
from cubic_faces import projected

eps, amplitude = 1/16, 1/8
corner = np.array([0, 0, 1])
Z = U@V-V@U


def tents(x, i, offset):
    t = np.zeros(x.shape[:-1])
    for j in range(2, i+1):
        y = ((x[..., :3]*2**j-offset+2) % 4)-2
        t += 2.**(-j/3)*np.prod(np.maximum(0., 1-abs(y)*2**(2*j+2)), axis=-1)
    return eps*t


class Shifted(Flat):
    def __init__(self, i, power, baseline=False, remove=False):
        super().__init__(i)
        self.power, self.baseline, self.remove = power, baseline, remove

    def turn(self, x):
        return boost(tents(x, self.i, alpha), U)@boost(tents(x, self.i, beta), V)

    def small(self, x):
        n = np.rint(x[..., :3]/self.h).astype(int)
        phase = (n % 4 == corner).all(axis=-1)
        return boost(amplitude*self.h**self.power*phase, V)

    def frame(self, x):
        if self.remove:
            return np.broadcast_to(I, x.shape[:-1]+(4, 4))
        return self.turn(x)@self.small(x)

    def e(self, x):
        s = eps*flow(x[..., 0], self.i, 2/5)
        e = E0+s[..., None, None]*np.outer(E0[:, 3], I[0])
        if self.remove:
            return ETA@T(self.small(x))@ETA@e
        if self.baseline:
            return self.frame(x)@e
        return self.turn(x)@e


def exact():
    e, u, v = (sp.Matrix(y).applyfunc(sp.Rational) for y in (E0, U, V))
    eta = sp.diag(1, -1, -1, -1)
    z = u*v-v*u
    c = v*z-z*v
    assert c == -u
    value = 2*e.det()*(e.inv()*c*eta*e.inv().T)[0, 1]
    assert value == sp.Rational(1, 4)
    assert value/(8*64) == sp.Rational(1, 2048)
    print("Before metric perturbation. Commutator, joint, K coefficients:",
          value, value/(8*64), -value/16)


def raw_link():
    print("         p   i     K*h^(2-p)/kappa      omega*h^(1-p)/kappa")
    for p in (4/3, 7/3):
        for i in (5, 8, 10):
            F = Shifted(i, p, remove=True)
            x = np.array([[-1., 0., 1., 0.]])*F.h
            ge, gK, gp, gy = site_rows(F, x, F.h, ETA, (0, 15))
            val = .5*(gK[0, 0, 1]*(ETA@Z)).sum()
            res = val*F.h**(2-p)/amplitude
            alt = (F.h*val)*F.h**(1-p)/amplitude
            print(f"{p:10.5f} {i:3} {res:21.10f} {alt:26.10f}")
            assert abs(res+1/64) < 1.e-4 and abs(res-alt) < 1.e-12


def joint(p, i):
    # Only marked origins have different frames from the record with zero rows.
    F, G = Shifted(i, p), Shifted(i, p, baseline=True)
    n, h = 1 << i, F.h
    grid = 4*np.indices((n//4,)*3).reshape(3, -1).T+corner
    x = np.column_stack((grid, np.zeros(len(grid))))*h
    e, e0 = F.e(x), G.e(x)
    b, b0 = np.linalg.inv(e), np.linalg.inv(e0)
    det, det0 = np.linalg.det(e), np.linalg.det(e0)
    total = 0.
    for (r, t), (s, u) in product(permutations(range(4), 2), product((-1, 1), repeat=2)):
        P, dP = I, 0.*e
        v = x.copy()
        for j, sign in ((r, s), (t, u), (r, -s), (t, -u)):
            w = v+h*sign*I[j]
            K = sign*F.K((v+w)/2, j, 0)
            L = np.linalg.inv(I-K/2)
            R = L@(I+K/2)
            dP = dP@R-2*P@L@K@L
            P = P@R
            v = w
        body = dP+2*(P-I)
        a = det*(projected(b, body, r, t)-projected(b, body, t, r))
        a0 = det0*(projected(b0, body, r, t)-projected(b0, body, t, r))
        total += s*u*(a-a0).mean()/(16*64*h**2)
    return total


def all_rows(p, i=3):
    # Independent verification of the joint identity, using the four choices
    # of the affected corner in the original adjoint derivative.
    F = Shifted(i, p)
    n, h = 1 << i, F.h
    grid = np.indices((n, n, n)).reshape(3, -1).T
    x = np.column_stack((grid, np.zeros(len(grid))))*h
    total = 0.
    for batch in np.array_split(x, 8):
        ge, gK, gp, gy = site_rows(F, batch, h, ETA, (0, 15))
        assert all(np.isfinite(q).all() for q in (ge, gK, gp, gy))
        dk = np.stack([-2*F.K(batch+h*I[r]/2, r, 0) for r in range(4)], axis=1)
        total += (ge*F.e(batch)).sum()+.5*(gK*(ETA@dk)).sum()
    return total/len(x)


if __name__ == "__main__":
    exact()
    raw_link()
    print("         p   i     exact joint/(kappa eps^2)     after h^(4/3-p)")
    for p in (4/3, 7/3):
        for i in (3, 4, 5):
            val = joint(p, i)/(amplitude*eps**2)
            scale = val*2**(i*(p-4/3))
            print(f"{p:10.5f} {i:3} {val:27.12f} {scale:22.12f}")
            # 1/2048 is a point value. For the whole period test the
            # sign and order of magnitude only, not equality to the point.
            assert 0.00035 < scale < 0.00065
            if i == 3:
                assert abs(all_rows(p)-val*amplitude*eps**2) < 1.e-13
    print("Independent adjoint check on 8^3 nodes for both powers. Absolute error below 1e-13.")
