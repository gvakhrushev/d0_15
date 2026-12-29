"""C8. Dense sites of unbounded first moment of a discrete transverse derivative."""
from itertools import product

import numpy as np

from check import ETA, site_rows
from turns import Model, formula


def order(m):
    return (m+2)//3


def bump(y, j, m):
    unit = 2**(j-m)
    period = unit * (2**order(m))
    v = (y-unit) % period
    return np.maximum(0., 1-np.minimum(v, period-v)*2.**(3*m-j))


def pulse(x, y, j):
    val = 0.
    for m in range(2, j+1):
        period = 2**(j+1-m)
        val += np.cos((2*np.pi/period)*(x % period))*bump(y, j, m)/m**2
    return val


def probes():
    for j in range(3, 14):
        n = 2**j
        # Sum exactly over y. A row of zeros in y needs no x evaluations.
        height = np.stack([bump(np.arange(n), j, m) for m in range(2, j+1)])
        for m, a in enumerate(height, 2):
            occ = np.count_nonzero(a)
            assert occ/n <= 2.**(-order(m))*(1+2.**(j-3*m))*2**(m-j)*2
        assert height[-1].sum() == n//(2**order(j))
        active, = np.where(height.max(0) > 0)
        x = np.arange(n)[:, None]
        first = 0.
        quarter = 0.
        for start in range(0, len(active), 64):
            y = active[start:start+64][None, :]
            f = pulse(x, y, j)
            assert np.max(abs(pulse(2*x, 2*y, j+1)-f)) < 1e-15
            val = np.roll(f, -1, axis=0)-f
            nyquist = (val*(-1)**x).mean(0)
            assert np.max(abs(nyquist+2*bump(y, j, j)/j**2)) < 2e-13
            first += np.sum(abs(n*val))/n**2
            quarter += np.sum(abs(n*val)**.25)/n**2
        lower = 2*n*2.**(-order(j))/j**2
        upper = sum((np.pi*2**m/m**2)**.25*np.mean(h**.25)
                    for m, h in enumerate(height, 2))
        assert first >= lower-2e-13 and quarter <= upper+1e-13
        if j in (4, 7, 10, 13):
            print(f"j={j}: active new lines {int(height[-1].sum())}/{n}, "
                  f"first {first:.6f} >= {lower:.6f}, "
                  f"quarter {quarter:.6f} <= {upper:.6f}")


class Changed(Model):
    def raw_e(self, x):
        a = super().raw_e(x)
        t = np.rint(x[..., :2]/self.h).astype(int)
        p = pulse(t[..., 0], t[..., 1], self.j)
        a[..., 1] += p[..., None]*(self.frame@np.array([0., 0., 1., 0.]))/16
        return a


def row_check():
    for j in (3, 4, 9):
        f = Changed(j)
        g = Changed(j+1)
        n = 2**j
        xyz = product(range(n), repeat=3) if j <= 4 else product(range(2), (1, 9, 45), (0, 17))
        x = f.h*np.array([(*u, 0) for u in xyz])
        assert np.max(abs(f.e(x)-g.e(x))) < 1e-14
        assert np.max(abs(f.e(x)-Model(j).e(x))) >= 1/(17*j**2)
        z = []
        for i in range(0, len(x), 80):
            ge = site_rows(f, x[i:i+80], f.h, ETA, (0, 15))[0]
            z.append(ge[..., 0])
        row = (np.concatenate(z)*f.e(x)[..., 0]).sum(-1)
        assert np.max(abs(row-formula(x, j))) < 2e-9
        print(f"j={j}: full row unchanged on {len(x)} sites", end="")
        if j <= 4:
            print(f", mean {row.mean():.8e}")
        else:
            print()


if __name__ == "__main__":
    probes()
    row_check()
