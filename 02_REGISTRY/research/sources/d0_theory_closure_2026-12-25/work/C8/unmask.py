"""C8. Three levels in (1707). Sympy identities, actual decimation, and
a counterexample to applying the estimate to two independent inputs.
Run python3 -B unmask.py from this directory.
"""
from itertools import product

import numpy as np
import sympy as sp


def weights(a, b, x, y, div):
    d = a*a + b*b
    r = 2*(x*x + y*y)-1-div(4*a*b*x*y, d)
    p = -2*x*y*(x+y)+div(2*x*y*(a+b)*(a*x+b*y), d)
    return r, p


def exact():
    a, b, x, y, s = sp.symbols('a b X Y S')
    div = lambda m, d: m/d
    r, p = weights(a, b, x, y, div)
    l1, l2 = a+b, a*x+b*y
    l4 = a*(2*x**3-x)+b*(2*y**3-y)
    r0 = 2*(x*x+x*y+y*y)-1
    assert sp.expand(l4-r0*l2+2*x*y*(x+y)*l1) == 0
    assert sp.cancel(l4-r*l2-p*l1) == 0
    assert sp.expand((1-s**4)-(1-s**2)*(1+s**2)) == 0
    assert sp.expand((1-s**4)-(1-s)*(1+s**2)*(1+s)) == 0
    for i, j in product([-1, 1], repeat=2):
        flip = {a: a*i, x: x*i, b: b*j, y: y*j}
        assert sp.cancel(r.xreplace(flip)-r) == 0
        assert sp.expand(r0.xreplace(flip)-r0) == 2*x*y*(i*j-1)
    print("Exact three symbols, both axial factorizations and all four transverse shifts.")

    # Test (1704) with unrelated l1,l2,l3,k, plus a shear of the normal.
    scale, m, *l = sp.symbols('k m l_1:4')
    q, b, e2, e3 = sp.eye(4).columnspace()
    u = [sp.Matrix([0, i, j, t]) for i, j, t in [(4, 1, 0), (2, 3, 7), (-3, 1, 1)]]
    frame = sp.Matrix.hstack(m*q+3*b-e2+e3, *(scale*w+v*b for w, v in zip(u, l)))
    assert sp.factor(frame.det()) != 0
    for r in (1, 2):
        cols = u[:]
        cols[r-1] = b
        gamma = sp.Matrix.hstack(*cols, q).det()
        assert gamma != 0
        for v, f in [(b, scale**2), (u[2], -scale*l[2])]:
            a = frame.copy()
            a[:, r] = v
            assert sp.expand(-a.det()-m*gamma*f) == 0
    print("Exact two minors on both probes, including arbitrary longitudinal shear of the tangent columns.")


def shift(f, r, steps=1):
    return np.roll(f, -steps, axis=r)


def average(f, stride=1):
    return (f+shift(f, 0, stride))/2


def derivative(f, r, h, stride=1):
    return (shift(f, r, stride)-shift(f, r, -stride))/(2*h*stride)


def div(fields, h, stride=1):
    return sum(derivative(a, i, h, stride) for i, a in enumerate(fields, start=1))


def read(f, step):
    return f[::step, ::step, ::step]


def small(num, den):
    return np.divide(num, den, out=np.zeros_like(den), where=(den != 0))


def fourier(f, gamma, j, axis):
    # The first argument is on the middle or fine grid itself for j=2,1.
    x, y = np.meshgrid(*(2*np.pi*np.fft.fftfreq(n)/j for n in f.shape[1:]), indexing='ij')
    sx = np.where(np.abs(np.sin(x)) < 1.e-13, 0., np.sin(x))
    sy = np.where(np.abs(np.sin(y)) < 1.e-13, 0., np.sin(y))
    r, p = weights(gamma[0]*sx, gamma[1]*sy, np.cos(x), np.cos(y), small)
    assert np.max(abs(r)) <= 5.000001 and np.max(abs(p)) <= 8.000001
    z = np.fft.ifft2(np.fft.fft2(f)*[p, r][axis])
    assert np.max(abs(z.imag)) < 1.e-10
    return z.real


def action(f, entries, j, axis):
    # Coefficient at the input (1712). Entries form a partition.
    return sum(fourier(f*mask, gamma, j, axis) for mask, gamma in entries)



def replay():
    rng = np.random.default_rng(1707)
    f = rng.normal(size=(16, 20, 24))
    eps = 1/24
    for gamma in [(0, 0), (0, 2.5), (1., 0), (-1., 1.), (1., 1.),
                  (1., -.125), (-1.7, 3.79)]:
        def measured(step):
            return average(div([c*read(f, step) for c in gamma], step*eps))
        h = 4*eps
        lhs = div([c*read(f, 4) for c in gamma], h)
        v, w = measured(2), measured(1)
        r = fourier(v, gamma, 2, 1)
        p = fourier(w, gamma, 1, 0)
        p = p+shift(p, 0, 2)
        rhs = measured(4)+read(r-shift(r, 0), 2)+read(p-shift(p, 0), 4)
        assert np.max(abs(lhs-rhs)) < 1.e-10
    print("Actual three nested resolutions in (1711), seven directions with zeros and equal magnitudes.")

    i, j, k = np.indices(f.shape)
    cases = [((3*i+5*j+7*k) % 4 == l, gamma)
             for l, gamma in enumerate([(1., .4), (.8, .3), (.6, .5), (.9, .7)])]
    fields = [sum(gamma[r]*mask for mask, gamma in cases)*f for r in (0, 1)]
    lhs = div(fields, eps, 4)
    # (1714) precedes all commutations with shifts.
    rhs = sum(div([action(z, cases, 1, idx) for z in fields], eps, stride)
              for stride, idx in [(2, 1), (1, 0)])
    assert np.max(abs(lhs-rhs)) < 1.e-10
    # The output of R on the middle sublattice uses no odd input.
    mask = [(read(a, 2), g) for a, g in cases]
    assert np.max(abs(read(action(f, cases, 1, 1), 2)-action(read(f, 2), mask, 2, 1))) < 1.e-10
    broken = sum(mask*fourier(f, gamma, 1, 0) for mask, gamma in cases)
    assert np.max(abs(broken-action(f, cases, 1, 0))) > .1
    print("Input-side (1714) and the R sublattice agree. Reversing the coefficient order changes the result.")


def lift(u, v):
    # All integer arrays. The scale-free difference here is S-S^-1.
    assert np.all(u.sum(axis=2) == 0) and np.all(v.sum(axis=1) == 0)
    p = np.zeros(tuple(2*i for i in u.shape), dtype=np.int64)
    p[::2, ::2, 1::2] = np.cumsum(u, axis=2)
    p[::2, 1::2, ::2] = -np.cumsum(v, axis=1)
    a = shift(p, 2)-shift(p, 2, -1)
    b = shift(p, 1, -1)-shift(p, 1)
    assert np.array_equal(read(a, 2), u) and np.array_equal(read(b, 2), v)
    return a, b


def two_levels():
    # Take the rational part of 2*cos(pi*(3*i+j+3*k)/6).
    i, j, k = np.indices((4, 12, 4))
    table = np.array([2, 0, 1, 0, -1, 0, -2, 0, -1, 0, 1, 0])
    f = table[(3*i+j+3*k) % 12]
    for stride in (1, 2):
        y = read(f, stride)
        d = div((2*y, -y), stride/2)
        assert not np.any(average(d))
        assert np.max(abs(d)) == (0 if stride == 1 else 3)
    print("Only two levels with direction (2,-1): unaveraged 3, 0 and averaged 0, 0.")


def two_inputs():
    i, j, k = np.indices((4, 4, 4))
    sn = np.array([0, 1, 0, -1])
    x = (-1)**i*sn[j]*sn[k]
    pair = (x, np.zeros_like(x))
    for level in range(3):
        d = div(pair, 2.**-level)
        assert not np.any(average(d))
        assert np.max(abs(d)) == (1 if level == 0 else 0)
        if level != 2:
            pair = lift(*pair)
    print("Two independent inputs with exact storage: unaveraged 1, 0, 0 and averaged 0, 0, 0.")


if __name__ == '__main__':
    exact()
    replay()
    two_levels()
    two_inputs()
