"""Single marked column with a coherent 348-way correction of Бу14.

Run all 4096 address amplitudes and the flag outputs on the ideal controlled
rotations. Differentiate the marked block by complex steps. This tests the
amplitude and its order, not compilation accuracy or admission of the cuts.
"""
from math import comb
import numpy as np


p = (np.sqrt(5)-1)/2
G = np.array([[np.sqrt(p), -p], [p, np.sqrt(p)]])
B = np.linalg.matrix_power(G, 14)
c = B[0, 0]**2
m = 16
# Per edge: unit, three boosts, three rotations, eight pairs of half shifts.
edge = [1]*4+[-1]*3+[1, -1]*8
r = np.sort(np.tile(edge, 4))[::-1]
a = 1+r*(B[1, 0]/B[0, 0])**2
size = m*m+len(r)
bits = 12
mass = sum((comb(bits, j)//size)*size*p**(bits+j) for j in range(bits+1))
gain = c**len(r)*mass*m*m*c/size


def need(ok, why):
    if not ok:
        raise ValueError(why)


def spin(t):
    u, v = np.cos(t), np.sin(t)
    return np.stack((u, -v, v, u), axis=-1).reshape(t.shape+(2, 2))


def flags(s):
    # For the variable arms, copy the complement of the rotated bit to
    # two fresh targets. Only 00 and 11 occur. Undo all m rotations.
    w = np.linalg.matrix_power(spin(s), m)
    pair = w.swapaxes(-1, -2)*w[..., None, :, 0]
    pair = pair[..., ::-1]  # targets 00 for intermediate 1, 11 for 0
    tail = np.where((r == 1)[:, None], [1., 0.], (B@B)[:, 0])
    return (pair[..., None]*tail[:, None, None, :]).reshape(s.shape+(8,))


def address(s):
    # An invalid address sets a separate rejection flag before unpreparing.
    weights = np.array([i.bit_count() for i in range(2**bits)])
    index = np.full(len(weights), -1)
    for j in range(bits+1):
        slots = np.flatnonzero(weights == j)
        n = (len(slots)//size)*size
        index[slots[:n]] = np.arange(n) % size
    initial = np.ones(1)
    for _ in range(bits):
        initial = np.kron(initial, G[:, 0])
    need(abs(initial[index >= 0]@initial[index >= 0]-mass) < 3.e-14, "groups")
    base = np.kron(B[:, 0], B[:, 0])
    out = np.zeros((len(index), 9))
    out[index < 0, 8] = 1
    out[(index >= 0) & (index < m*m), :4] = base
    out[index >= m*m, :8] = flags(s)[index[index >= m*m]-m*m]
    need(np.max(abs((out*out).sum(axis=1)-1)) < 3.e-14, "arm norms")
    out *= initial[:, None]
    for j in range(bits):
        v = out.reshape(-1, 2, 9*2**j)
        out = (G.T@v).reshape(len(index), 9)
    need(abs((out*out).sum()-1) < 5.e-14, "returned norm")
    return out[0, 0]


def route(s):
    # Two equal selector bits on each scalar path, then all flags zero.
    return np.prod((B[0, 0]*np.cos(s))**2-r*(B[1, 0]*np.sin(s))**2, axis=-1)


def projected(s):
    arms = m*m*B[0, 0]**2+flags(s)[..., 0].sum(axis=-1)
    return route(s)*mass*arms/size


def test():
    need(size == 348 and sum(r == 1) == 48 and mass > .5, "address layout")
    print(f"groups {size}, mass {mass:.14g}, physical gain {gain:.14g}")
    previous = None
    for n in (128, 256, 512, 1024):
        s = np.cos(np.arange(len(r)))/n
        d = 1-a*np.sin(s)**2
        t = 1+a@np.sin(m*s)**2/m**2
        target = d.prod()*t
        grad = d.prod()*a*(np.sin(2*m*s)/m-t*np.sin(2*s)/d)
        actual = route(s)*address(s)
        need(abs(actual/gain-target) < 8.e-14, "unconditioned amplitude")
        eps = 1.e-18
        deriv = projected(s+1j*eps*np.eye(len(r))).imag/(eps*gain)
        need(np.max(abs(deriv-grad)) < 1.e-13, "all 92 derivatives")
        # Only the vector arm acquires this factor. The odd part of the
        # probability is linear in it, even with a nonzero reserve.
        ref, sig = .43, .35
        odd = sum(u*v*(u*ref+v*sig*actual)**2 for u in (-1, 1)
                  for v in (-1, 1))/(8*ref*sig)
        need(abs(odd-actual) < 2.e-15 and abs(odd-actual**2) > .1, "one copy")
        errors = np.array([1-actual/gain, np.max(abs(deriv))])
        need(0 < errors[0] < 1-d.prod(), "correction")
        if previous is not None:
            need(np.max(abs(previous/errors-[16, 8])) < .15, "orders four and three")
        previous = errors
        print(f"h=1/{n} defect {errors[0]:.8g} max slope {errors[1]:.8g}")
    print("PASS single-column attenuation")


if __name__ == "__main__":
    test()
