"""C8. Equal-length directions: a passive K row can miss the meter response."""
from itertools import product

import numpy as np
import sympy as sp

from layers import directions
from residue_cell import Q, xyz, fit, loops

a, b, d = np.array([[1, 1, 0], [1, 0, 1], [-1, 1, 1]])
A, B = (2*a-b)/3, (2*b-a)/3
phi = lambda v: np.exp(1j*Q*(xyz@v))


def pairs():
    flags = set()
    for s, r, n in directions():
        if sum(map(abs, s)) != 2 or sum(map(abs, r)) != 2:
            continue
        s, r, n = map(sp.Matrix, (s, r, n))
        if s.dot(r) < 0:
            r, n = -r, -n
        g = (s+r).applyfunc(lambda x: (x+1) % 3-1)
        assert g.dot(s) == g.dot(r) == 0 and abs(g.dot(n)) == 3
        assert not n.dot((s-r).applyfunc(lambda x: (x+1) % 3-1))
        assert sp.Matrix.hstack(s, r, g).det() != 0
        flags.add((tuple(s), tuple(r)))
        for e in (s, r):
            # Vectors spanning the three even descendant sine columns.
            P = sp.Matrix.hstack(e, sp.Matrix([int(x != 0)*y for x, y in zip(e, g)]), g)
            assert abs(P.det()) == 2
            assert sorted(map(abs, 16*g+e)) == [15, 16, 17]
        for l in (0, 1, 2, 7, 13):
            M = 2**15
            key = lambda x: tuple(v % (3*M) for v in x)
            target = key(M*g+(M//16)*s)
            hits = []
            for sign, e, off in product((-1, 1), [s, -s, r, -r], range(1, 16)):
                t = sign*M*((-1)**l*2**l)*g+((-1)**off*(M >> off))*e
                if key(t) == target:
                    hits.append((sign, tuple(e), off))
            assert hits == [(1, tuple(s), 4)]
            # On the two coordinate projections not shared by s,r, each
            # ordinary term has a single dyadic magnitude or an entire tail.
            option = {0, 1, -1}
            option.update(sign*sp.Rational(1, 2**m)
                          for sign in (-1, 1) for m in range(1, 16))
            assert any(all((x-y) % 3 != 0 for y in option)
                       for x in (g+sp.Rational(1, 16)*s))
    assert len(flags) == 48
    print("48 oriented pairs with positive common sign; 15/16/17 frequencies, sine span and isolation")


def cubic():
    x, y, g = map(sp.Matrix, (a, b, d))
    p = (2*y-x)/3
    assert p.dot(y) == 1 and p.dot(g) == p.dot(x) == 0
    assert ((2*x-y)/3).cross(p) == -g/3
    q, r = sp.symbols('q r')
    frame = sp.eye(3)+q*(2*x-y)*x.T/3+r*p*y.T
    assert frame.det().expand() == ((1+q)*(1+r)).expand()
    assert (frame*p-(1+r)*p) == sp.zeros(3, 1)
    # Raw projected response from the distinct ordered terms of (1058).
    def weight(e, i):
        return 1-3*e[i]**2/4
    coeff = sp.zeros(3, 1)
    for i, j in product(range(3), repeat=2):
        coeff[j] += p[i]*(y[j]*(weight(x, j)*x[i]-weight(g, j)*g[i])
                            -y[i]*(weight(x, i)*x[j]-weight(g, i)*g[j]))
    assert coeff-x*(coeff.dot(x)/2) == g/4
    print("Passive K transverse coefficient zero; projected Y before scalar amplitudes = d/4 (exact)")


def direct():
    print("27-site scalar solve at the origin. Inner coefficient of d divided by t^5")
    print("    t          K(a)        Im Y(a)     Im Y(a), linear tuning")
    target = -np.sin(Q)/6
    for t in (.10, .06, .04, .02):
        F = (np.eye(3)+2*(phi(a).real-1)[:, None, None]*t**3*np.outer(A, a)
             +2*(phi(b).real-1)[:, None, None]*t*np.outer(B, b))
        alpha, p, H, Y = fit(F)
        h, y = loops(F, alpha, p)
        assert np.max(abs(h-H)) < 1.e-13 and np.max(abs(y-Y)) < 1.e-13
        coeff = lambda val: (np.conj(phi(a))@val)@d/(81*t**5)
        D0 = (1-2*t**3)*(1-2*t)
        scale = -t**4*phi(d).real/D0
        _, unfit_y = loops(F, np.exp(2*scale), np.exp(4*scale/3))
        print(f"{t:6.2f} {abs(coeff(H)):13.6f} {coeff(Y).imag:13.6f} {coeff(unfit_y).imag:19.6f}")
        assert abs(coeff(H)) < .00001
    assert abs(coeff(Y)-1j*target) < .02 and abs(coeff(unfit_y)-1j*target) < .02
    print(f"Limit        0        {target:13.6f} {target:19.6f}")


if __name__ == "__main__":
    pairs()
    cubic()
    direct()
