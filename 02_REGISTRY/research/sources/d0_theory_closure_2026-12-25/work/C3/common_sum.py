"""All pair forces in the spherical comparison. No Einstein evolution solver."""

from fractions import Fraction
from math import comb, fsum
import numpy as np
from numpy.polynomial.legendre import leggauss
from scipy.integrate import solve_ivp


def sample(n):
    z = np.arange(1-n, n)
    k = np.stack(np.meshgrid(z, z, z, indexing="ij"), axis=-1).reshape(-1, 3)
    k = k[(k*k).sum(axis=1) < n*n]
    p = k/n
    return k, p, (1-(k*k).sum(axis=1)/(n*n))**8/n**3


def exact(p, t):
    """Interior mass/r^3 by 10-point quadrature of a degree 18 polynomial."""
    y = (p*p).sum(axis=1)
    x, w = leggauss(10)
    x = (1+x)/2
    a = 2*np.pi*((1-y[:, None]*x*x)**8*(w*x*x)).sum(axis=1)
    phi = 1+a*y/2+np.pi*(1-y)**9/9
    rate = a*(phi-y*a/2)/phi**6
    u = t*np.sqrt(8*rate)
    v = u/2
    for _ in range(8):
        v -= (v+np.sin(v)-u)/(1+np.cos(v))
    start = p*phi[:, None]**2
    pos = start*np.cos(v[:, None]/2)**2
    vel = -start*(np.sqrt(2*rate)*np.tan(v/2))[:, None]
    return pos, vel, -start*(rate/np.cos(v/2)**4)[:, None]


def vector_norm(v):
    return np.sqrt((v*v).sum(axis=-1))


class Cloud:
    """Represent orbits of signed permutation matrices, sum all other nodes."""

    def __init__(self, n):
        k, self.x, self.alpha = sample(n)
        order = np.argsort(-np.abs(k), axis=1)
        key = np.take_along_axis(abs(k), order, axis=1)
        self.rep, self.group = np.unique(key, axis=0, return_inverse=True)
        self.group = self.group.ravel()
        self.perm = np.argsort(order, axis=1)
        self.sign = np.sign(k)
        lookup = {tuple(u): i for i, u in enumerate(k)}
        self.index = np.array([lookup[tuple(u)] for u in self.rep])
        self.p = self.x[self.index]
        assert np.array_equal(self.expand(self.p), self.x)
        self.sym = (self.rep[:, :, None] == self.rep[:, None, :]).astype(float)
        self.sym /= self.sym.sum(axis=2, keepdims=True)
        self.sym[self.rep == 0] = 0.0
        pot, force = self.field(self.p, self.alpha, potential=True)
        a = 1+pot/2
        self.start = self.p*(a*a)[:, None]
        self.end_mass = self.alpha*a[self.group]
        self.weight = self.alpha*(a+(self.p*force).sum(axis=1))[self.group]
        assert np.all(self.weight > 0)
        assert abs(fsum(self.weight)-fsum(self.alpha)) < 4.e-15

    def expand(self, q):
        return np.take_along_axis(q[self.group], self.perm, axis=1)*self.sign

    def field(self, q, weights, potential=False):
        y = self.expand(q)
        parts, pot = [], []
        block = max(1, 80000//len(y))
        for i in range(0, len(q), block):
            k = slice(i, i+block)
            d = y[None, :, :]-q[k, None, :]
            r2 = np.einsum("ijk,ijk->ij", d, d)
            r2[np.arange(len(q[k])), self.index[k]] = np.inf
            assert np.min(r2) > 0
            inv = 1/np.sqrt(r2)
            if potential:
                pot.append((inv*weights).sum(axis=1))
            parts.append(np.einsum("ij,ijk->ik", weights*inv*inv*inv, d))
        f = np.einsum("ijk,ik->ij", self.sym, np.concatenate(parts))
        return (np.concatenate(pot), f) if potential else f

    def direct_test(self):
        # No orbit compression for this independent control.
        for q in [self.start, exact(self.p, 0.5)[0]]:
            y = self.expand(q)
            fast = self.expand(self.field(q, self.weight))
            for j in range(len(y)):
                d = np.delete(y-y[j], j, axis=0)
                m = np.delete(self.weight, j)
                raw = ((m/vector_norm(d)**3)[:, None]*d).sum(axis=0)
                assert vector_norm(raw-fast[j]) < 1.e-12

    def run(self, ts, tol):
        def rhs(_, z):
            q, v = z.reshape(2, -1, 3)
            return np.stack((v, self.field(q, self.weight))).ravel()

        z0 = np.stack((self.start, np.zeros_like(self.start))).ravel()
        sol = solve_ivp(rhs, (0., ts[-1]), z0, t_eval=ts, method="DOP853",
                        rtol=tol, atol=tol/20)
        assert sol.success and len(sol.t) == len(ts)
        return sol.y.T.reshape(len(ts), 2, -1, 3)


def run():
    print("Spherical pair-force comparison only. sigma=(1-r^2)^8, 0<=t<=0.6.")
    print("n  sites   max-force-defect   max-X-error   max-V-error  exterior-error(w)  exterior-error(m)")
    ts = np.linspace(0, .6, 13)
    errors = []
    for n in (4, 6, 8, 10, 12):
        c = Cloud(n)
        if n == 4:
            c.direct_test()
        z = c.run(ts, 2.e-10)
        if n == 8:
            check = c.run(ts, 2.e-12)
            assert np.max(abs(z-check)) < 2.e-8
        ref = np.array([exact(c.p, t) for t in ts])
        defect = max(vector_norm(c.field(pos, c.weight)-acc).max()
                     for pos, _, acc in ref)
        dx, dv = vector_norm(z-ref[:, :2]).max(axis=(0, 2))
        # At a fixed exterior areal radius the spherical force is M/R^2.
        # This also probes the exterior multipoles of the sampled cloud.
        y = c.expand(ref[-1, 0])
        radius = 2.
        dr = radius*np.array([1., 0., 0.])-y
        radial = dr[:, 0]/vector_norm(dr)**3
        mass = 4*np.pi*float(sum(Fraction((-1)**j*comb(8, j), 3+2*j) for j in range(9)))
        good = abs(fsum(c.weight*radial)-mass/radius**2)
        wrong = abs(fsum(c.end_mass*radial)-mass/radius**2)
        errors.append((defect, dx, dv, good, wrong))
        print(f"{n:2d} {len(c.x):6d}   "+"   ".join(f"{a:.6e}" for a in errors[-1]))
    assert all(errors[-1][j] < .28*errors[0][j] for j in range(3))
    assert errors[-1][3] < .01*errors[-1][4] and errors[-1][4] > 1.e-3
    print("All direct forces checked on a small lattice and time integration rechecked at n=8.")


if __name__ == "__main__":
    run()
