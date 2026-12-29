"""C8. Lost midpoint rows and dyadic preimages in TANGENTS, §§1–3."""
from itertools import product
from math import pi
import numpy as np
from check import BASE, ETA, site_rows


def lost_row():
    # One missing row on a single grid. Check the unaveraged equations
    # exactly with s=(0,1,0,0), C=(0,1/2,1,1), p=0 and real A_{02}=1.
    a = np.zeros((4, 4), dtype=int)
    a[0, 2] = 1
    s = np.eye(4, dtype=int)[1]
    u = a.trace()*s-a.T@s
    assert not np.any(u) and not np.any(a.T@s) and not np.any(a.diagonal())

    def wedge(v, w):
        return np.outer(v, w)-np.outer(w, v)

    raw = np.array([wedge(u, basis)-wedge(s, a[r])
                    for r, basis in enumerate(np.eye(4, dtype=int))])
    assert abs(raw[0]).max() == 1 and not np.any(raw[1:])
    assert not np.any(raw*np.array([0, 1, 1, 1])[:, None, None])

    class Mode:
        def e(self, p):
            return BASE@(np.eye(4)+factor*np.cos(p@k)[..., None, None]*a)

        def K(self, p, r, sector):
            return np.zeros(p.shape[:-1]+(4, 4))

        def phi(self, p, sector):
            return np.zeros(p.shape[:-1])

        def y(self, p, sector):
            return np.zeros(p.shape)

    def variation(k0):
        nonlocal k, factor
        k = np.asarray(k0)
        values = []
        for factor in (1.e-5, -1.e-5):
            nodes = np.eye(4)[[0, 1, 2, 3]]
            rows = site_rows(Mode(), nodes, 1., ETA, (0, 15))
            values.append(np.concatenate([v.ravel() for v in rows]))
        return np.max(abs(values[0]-values[1]))/2.e-5

    k, factor = None, None
    assert variation([pi, pi/2, 0, 0]) < 1.e-8
    assert variation([2*pi/3, pi/2, 0, 0]) > 1.e-3
    print("A02: raw bracket is nonzero, averaged rows vanish; detuned control is visible")


def preimages():
    def inside(k, n):
        return len({min(q, n-q) for q in k if q}) <= 1

    totals = [0]*3
    for n in range(3, 13):
        for k in product(range(n), repeat=3):
            nonzero = sum(q != 0 for q in k)
            if inside(k, n):
                continue
            assert nonzero in [2, 3]
            for m in (2, 4, 8):
                for signs in product(range(m), repeat=3):
                    child = tuple(q+n*s for q, s in zip(k, signs))
                    assert not inside(child, n*m)
                    assert all(2*x != m*n for x, r in zip(child, k) if r)
                    if m*n//2 in child:
                        assert nonzero == 2 and all(child)
                        totals[2] += 1
                    totals[nonzero-2] += 1
    assert all(totals)
    print("3..12 periods: fibres at 2,4,8, two/three active components and"
          " boundary cases excluded in step 1:", totals)


if __name__ == "__main__":
    lost_row()
    preimages()
