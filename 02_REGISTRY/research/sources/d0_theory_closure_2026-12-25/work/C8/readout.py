"""C8. Full-frame aliasing at each dyadic read and tests on a variable lapse."""
from itertools import product

import numpy as np
import sympy as sp

from angle import E, U, Grid, coefficient, rot
from free_angle import Perturbed
from check import ETA, G, site_rows
from mixer import eliminated


ALPHA, BETA = 5/3, 1/3
AMP, NU = 1/64, 1/64


def log_wave(x, n):
    v = np.zeros_like(x, dtype=float)
    for m in range(n-1):
        v += np.sin(2*np.pi*(x % 2**(n-m))/2**(n-m))/(1+m)**2
    return v/32


def series(x, j, s, multiple):
    v = np.zeros_like(x, dtype=float)
    for m in range(j):
        k = 2**(j-m)
        v += (np.cos(2*np.pi*((multiple*x) % k)/k)-1)*2**(-s*m)
    return v


class Readout(Grid):
    def sites(self, p):
        return np.rint(p[..., :3]/self.h).astype(np.int64)

    def angle(self, p):
        u = self.sites(p)
        return (AMP*series(u.sum(-1), self.j, ALPHA, 1)
                +log_wave(u[..., 0], self.j)+log_wave(u[..., 1], self.j))

    def e(self, p):
        v = self.sites(p)
        out = np.broadcast_to(E, p.shape[:-1]+E.shape).copy()
        out[..., :, 0] = rot(self.angle(p))@E[:, 0]
        out[..., 0, 3] += NU*series(v.sum(-1), self.j, BETA, 3)
        for i in range(3):
            out[..., 0, i] += log_wave(v[..., i]+v[..., (i+1) % 3], self.j)
        return self.frame@out


def check_lattice():
    for j in (3, 4, 7, 10):
        g = Readout(j, boosted=True)
        h = g.h
        xyz = (list(product(range(2**j), repeat=3)) if j <= 4 else
               [(0, 0, 0), (1, -1, 12), (3, 7, 2), (-11, 18, 19)])
        x = h*np.array([(*q, 0) for q in xyz])
        assert np.max(abs(g.e(x)-Readout(j+1, boosted=True).e(x))) < 4e-15
        lam = 1+NU*series(np.sum(g.sites(x), -1), j, BETA, 3)
        coord = np.sum(g.sites(x), -1)
        exact = np.zeros(len(coord))
        for s, t in product((-1, 1), repeat=2):
            def f(k):
                return AMP*series(coord+k, j, ALPHA, 1)
            exact += s*t*np.sin(f(s+t)-f(s)-f(t)+f(0))
        exact *= -coefficient()*lam/(8*h*h)
        parts = []
        for i in range(0, len(x), 96):
            ge = site_rows(g, x[i:i+96], h, ETA, (0, 15))[0]
            parts.append(ge@(np.eye(4)[2]))
        raw = np.concatenate(parts)@g.frame[:, 3]
        assert np.allclose(raw, exact, rtol=2e-10, atol=2e-9)
        if j <= 4:
            print(f"j={j} full frame, both sectors at {len(raw)} sites: {raw.mean():.11f}")
        else:
            print(f"j={j} sampled full frame, origin {raw[0]:.7f}")


def check_average():
    target = 4*coefficient()*AMP*NU
    assert abs(target-1/512) < 1e-17
    for j in range(2, 16):
        n = 2**j
        witnesses = [(m, l, sign) for m in range(j-1) for l in range(j)
                     for sign in (-1, 1) if (2**m+sign*3*2**l) % n == 0]
        assert witnesses == [(j-2, j-2, 1)]
        u = np.arange(n)
        f = AMP*series(u, j, ALPHA, 1)
        lam = 1+NU*series(u, j, BETA, 3)
        d = np.roll(f, -2)-2*np.roll(f, -1)+f
        linear = -n*n*coefficient()*lam*(d+2*np.roll(d, 1)+np.roll(d, 2))/8
        assert abs(linear.mean()-target) < 2e-11
        p = np.sin(d)
        actual = -n*n*coefficient()*lam*(p+2*np.roll(p, 1)+np.roll(p, 2))/8
        # |sin(d)-d| <= |d|^3/6. Include the final subtraction roundoff.
        bound = n*n*abs(coefficient())*abs(lam).max()*np.max(abs(d))**3/12
        assert np.max(abs(actual-linear)) <= bound+1e-12
        # h^(-5/3) d is controlled by the sum of second-difference multipliers.
        lim = AMP*sum(4*np.pi**2*2**(-k*(2-ALPHA)) for k in range(1, j+1))
        assert n**ALPHA*abs(d).max() <= lim
        if j in [4, 8, 12, 15]:
            print(f"j={j} folded mode {witnesses[0]}, mean linear {linear.mean():.10f}, "
                  f"mean actual {actual.mean():.10f}")
    print("nonzero average 1/512, no common integer frequency on the continuum")


def principal():
    # Test the transverse quadratic form in logical coordinates of the frame.
    eye = sp.eye(4)
    q = sp.Matrix([*sp.symbols("z0:3"), 0])
    spatial = q[:3, :]
    for g in (G, sp.diag(-1, -2, -4, 1)):
        g33 = g[3, 3]
        tilt = g[:3, 3]/g33
        S = g[:3, :3]-g33*tilt*tilt.T
        P = S.inv()
        sigma = (spatial.T*P*spatial)[0]
        J = sigma*P-P*spatial*spatial.T*P
        H = eliminated(g, q)
        shear = g.inv()*eye[:, 1]*eye[:, 0].T
        tests = []
        for i, j in product(range(2), range(3)):
            col = eye[:, j]-tilt[j]*eye[:, 3]
            tests.append((col*eye[:, i].T).reshape(16, 1))
        # The last three have time components measured relative to the lapse.
        time = [(eye[:, 3]*eye[:, i].T).reshape(16, 1) for i in range(3)]
        phi = (eye[:, 3]*eye[:, 3].T).reshape(16, 1)
        lift = sp.Matrix.hstack(*time)
        unit = phi+lift*tilt
        X = sp.Matrix.hstack(*tests, *time)
        B = sp.Matrix.hstack(shear.reshape(16, 1), unit, *time)
        R = (X.T*H[:16, :16]*B).applyfunc(sp.expand)
        assert R[:6, 2:].is_zero_matrix and R[6:, :2].is_zero_matrix
        assert (R[6:, 2:]-g33*J).applyfunc(sp.expand).is_zero_matrix
        assert R[:, 0].subs(q[2], 0).is_zero_matrix
        assert (X.T*H[:16, :16]*phi-R[:, 1]+R[:, 2:]*tilt).applyfunc(sp.expand).is_zero_matrix
        Q = sp.Matrix.hstack((R[:6, 0]/q[2]).applyfunc(sp.expand), R[:6, 1])
        for row, (i, j) in enumerate(product(range(2), range(3))):
            K = eye[:3, i]*S[j, :]+S[:, j]*eye[:3, i].T
            assert (Q[row, 1]+(J*K).trace()).expand() == 0
        hits = 0
        for v in product((-1, 0, 1), repeat=3):
            if v <= (0, 0, 0):
                continue
            sub = dict(zip(q[:3], v))
            assert Q.xreplace(sub).rank() == 2 and J.xreplace(sub).rank() == 2
            hits += 1
        print(f"shift squared {tilt.dot(tilt)}: exact mixed blocks, "
              f"rank two plus two on {hits} probes")


def nine_probes():
    n = 4
    pts = np.array([(*p, 0) for p in product(range(n), repeat=3)], dtype=float)
    rng = np.random.default_rng(737)
    q = rng.normal(size=(n,)*3)/5
    sigma = np.stack([(np.roll(q, -1, i)-np.roll(q, 1, i))/2
                      for i in range(3)], axis=-1)
    def cir(i, j):
        a = sigma[..., j]
        return (np.roll(a, -1, i)-np.roll(a, 1, i))/2
    assert max(abs(cir(i, j)-cir(j, i)).max() for i, j in product(range(3), repeat=2)) < 1e-15
    def edge_curl(i, j):
        a = sigma[..., j]
        v = (a+np.roll(a, -1, j))/2
        return np.roll(v, -1, i)-v
    assert abs(edge_curl(0, 1)-edge_curl(1, 0)).max() > .1
    # In (754) the edge coefficient must be kept at its shifted site.
    psi = rng.normal(size=q.shape)
    rij = psi/7+sigma[..., 1]
    df = lambda z: (np.roll(z, -1, 0)-np.roll(z, 1, 0))/2
    flux = sum(s*np.roll(rij, -s, 0)*(np.roll(psi, -s, 0)-psi)/2 for s in (-1, 1))
    assert abs(df(rij*psi)-psi*df(rij)-flux).max() < 1e-15
    assert abs(flux-rij*df(psi)).max() > .1
    print("variable test: shifted flux exact, centered coefficient rejected")
    shift = rng.normal(size=sigma.shape)
    lapse = rng.normal(size=q.shape)
    tests = []
    for t in [0., 2**-10, 2**-11, 2**-12]:
        grid = Perturbed(n, t)
        grid.frame[..., 0, :3] += sigma+t*shift
        grid.frame[..., 0, 3] += t*lapse
        ge, gk, gp, gy = site_rows(grid, pts, 1., ETA, (0, 15))
        if not t:
            assert max(abs(a).max() for a in (ge, gk, gp, gy)) < 3e-14
            continue
        f = grid.frame[..., 0].reshape(-1, 4)@U.T
        p = ge[:, :, 0]
        vals = [(f*p).sum(1).mean(), ((f@U.T)*p).sum(1).mean(), p[:, 3].mean()]
        vals.extend(ge[:, 1:, 1].mean(0))
        vals.extend(ge[:, 0, :3].mean(0))
        tests.append(np.array(vals))
    a, b, c = tests
    assert np.linalg.norm(c) > 1e-12
    for v, u in [(a, b), (b, c)]:
        assert np.linalg.norm(v-4*u) < .08*np.linalg.norm(v)
    print("centered gradient with nonzero edge circulation, nine mean rows")
    print("norm ratios", *(f"{np.linalg.norm(v)/np.linalg.norm(u):.4f}"
                           for v, u in [(a, b), (b, c)]))


if __name__ == "__main__":
    check_average()
    principal()
    nine_probes()
    check_lattice()
