"""C10: checks for a strip, a boost, and the high frequency argument."""
from fractions import Fraction as F
from itertools import product
from pathlib import Path
import sys
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "B4-09"))
from rows import site_rows

I = np.eye(4)
eta = np.diag([1., -1, -1, -1])
J = np.zeros_like(I)
J[0, 1] = J[1, 0] = 1
s = 1/16
sigma = 0.05


def boost(a):
    a = np.asarray(a)[..., None, None]
    return I + np.sinh(a)*J + (np.cosh(a)-1)*(J@J)


def chi(x):
    v = np.clip(2*abs(x)-1, 0, 1)
    return 1-v**5*(126+v*(-420+v*(540+v*(-315+70*v))))


def b(x):
    return chi(8*x)


class Patch:
    # One scale of the construction, w=1, with arbitrary previous rapidity.
    def __init__(self, h, previous=0., remove=False):
        self.h, self.prev, self.remove = h, previous, remove

    def alpha(self, p):
        return self.prev + sigma*b((p[..., 0]-1/3)/s)*b((p[..., 1]-1/3)/s)

    def e(self, p):
        h = self.h
        A = boost(self.prev)
        a = (boost(sigma)-I)@A
        R = np.broadcast_to(A, p.shape+(4,)).copy()
        R[..., 2, 2] += p[..., 2]/32
        for r in (0, 1):
            x, v = p[..., r]-1/3, p[..., 1-r]-1/3
            beta = b(x/s)-b((x-2*s)/s)
            P = 2*h*sum(b((x-(2*j+1)*h)/s) for j in range(round(s/h)))
            R[..., :, r] += (beta*chi(v))[..., None]*a[:, r]
            R[..., :, 1-r] += (P*(chi(v+h)-chi(v-h))/(2*h))[..., None]*a[:, r]
        return boost(-self.alpha(p))@R

    def phi(self, p, a):
        return np.zeros(p.shape[:-1])

    def y(self, p, a):
        return np.zeros_like(p)

    def K(self, p, r, a):
        d = self.h*I[r]/2
        diff = self.alpha(p+d)-self.alpha(p-d)
        return (0 if self.remove else 2)*np.tanh(diff[..., None, None]/2)*J


def test_rows():
    # Include both the fast transition and the support of the slow derivative.
    errors = []
    for j in (6, 8, 10, 12):
        h = 2.**-j
        patch = Patch(h)
        xs = [[x, y, .125, 0] for x, y in product(
            (0, .09*s, .7*s, 2*s), (0, .09*s, .61, .78))]
        z = h*np.rint((np.array(xs)+[1/3, 1/3, 0, 0])/h)
        e, k, ph, y = site_rows(patch, z, h, eta, (0, 15))
        assert max(abs(e).max(), abs(k).max(), abs(ph).max()) < 1e-7
        err = abs(y).max()
        storage = abs(patch.e(z)-Patch(h/2).e(z)).max()/h
        assert np.isfinite(err+storage)
        errors.append((err, storage))
        print("h=2^-%d: e,K,Phi < 1e-7, y %.2e, storage/h %.2e" %
              (j, err, storage))
        a = Patch(h, previous=2)
        assert np.linalg.norm(a.e(z)-patch.e(z)) < 1e-10
        for r in range(3):
            d = I[r]*h/2
            def R(rec, x):
                k = rec.K(x, r, 0)
                return np.linalg.solve(I-k/2, I+k/2)
            half = Patch(h/2)
            assert abs(R(patch,z+d)-R(half,z+d/2)@R(half,z+1.5*d)).max() < 1e-12
    assert all(0 < v < u/10 for u,v in zip(errors[0], errors[-1]))
    bad = site_rows(Patch(h, remove=True), z, h, eta, (0, 15))
    assert max(abs(v).max() for v in bad) > 1e-2
    print("negative control with K=0 detected")


def test_algebra():
    # Central difference on arbitrary arrays, including support boundaries.
    for n in (1, 2, 4, 8, 16):
        f = lambda i: (i+3)**5 if abs(i) <= n else 0
        P = lambda i: sum(f(i-2*k-1) for k in range(n))
        for i in range(-4*n, 4*n+1):
            assert P(i+1)-P(i-1) == f(i)-f(i-2*n)
    print("central primitive: exact")
    # Every nonzero parent has s != 0 on its children, C_j=1/2
    # on grandchildren of a child with C_j=0 (angles in turns).
    for parent in product(range(4), repeat=3):
        if not any(parent):
            continue
        for bits in product(range(2), repeat=3):
            child = [(F(x,4)+i)/2 for x,i in zip(parent,bits)]
            assert any((2*t)%1 for t in child)
            for t in child:
                if t == F(1,2):
                    assert all((t+i)/2 in (F(1,4), F(3,4)) for i in (0,1))
    print("two refinements: 63 parents, 504 children")
    # sigma_n = log(1+1/(n+N)), boosts multiply exactly on a null ray.
    N = 64
    B = F(1)
    for n in range(1, 65537):
        B *= F(n+N+1,n+N)
        assert B == F(n+N+1,N+1)
        if n in (64,1024,65536):
            print("cores", n, "transport norm", B)


if __name__ == "__main__":
    test_algebra()
    test_rows()
