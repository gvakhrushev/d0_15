"""Replay §7.7с.6 and check which questions its two prices distinguish."""
from itertools import product
import math
from pathlib import Path
import sys

import numpy as np
import sympy as sp

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "02_REGISTRY/research/sources/d0_gr_2026-11-18"
                       / "followups/2026-12-18"))
import check_gr_execution as gr  # noqa: E402


def require(value, message):
    if not value:
        raise AssertionError(message)


def exact(value):
    require(sp.expand(value) == 0, f"nonzero: {sp.expand(value)}")


def old_bit():
    pairs = list(product(range(2), repeat=2))
    # All diagonal-preserving deliveries, one visible bit, all decoders.
    for u, v in pairs:
        r = dict(zip(pairs, (0, u, v, 1)))
        for ask in pairs:
            possible = any(all(read[r[a, c]] == ask[a] for a, c in pairs)
                           for read in pairs)
            require(possible == (ask[0] == ask[1] or (u, v) == (0, 1)),
                    "exact use of the former letter")
    # Independent apparatuses can both return the required inequality.
    # Neither receiver can decode a from that one bit alone.
    def compare(a, c):
        return int(a != c), c
    for a, c in pairs:
        require(compare(*compare(a, c)) == (a, c), "return")
        for b, d in pairs:
            require((compare(a, c)[0], compare(b, d)[0]) == (a ^ c, b ^ d),
                    "independently variable inputs")
    require(compare(0, 0)[0] == compare(1, 1)[0], "old letter is not visible")
    print("first use: every nonconstant question forces the old letter at this cut")


p = (sp.sqrt(5) - 1) / 2
z = sp.Rational(1, 2**20)


def starts():
    # §7.7с.6 exchange of lengths 3 and 4, extra payment on the next BB.
    mu = (p, p**3, p**4)
    amplitude = (p, 1 + p, 1)
    exact(sum(mu) - 1)
    q = sum(m*f for m, f in zip(mu, amplitude))
    Z = sum(m*f*f for m, f in zip(mu, amplitude))
    exact(q - (1-p**5))
    exact(Z - 1)
    require(sp.expand(q - 1).is_negative, "old detector must see the mismatch")
    # Uniform attenuation passes the late test but violates the first receipt.
    require(sp.simplify(p/(p+p**2*p**2) - p).is_positive, "early test")
    # A real branch record destroys the phase in the reduced state.
    exact(p+p**2-1)
    require(all(x.is_positive for x in (p, p**2)), "common support")
    print("starts: Z=1, q=1-p^5; late-only common attenuation fails early")


def returned(tail):
    # One joint input (x,x) per word. The left list is advanced, the
    # right one retained. Read the actual return bit before using any bill.
    return [int((tail[c], a, b) == (a, b, c))
            for a, b, c in product(range(4), repeat=3)]


def signed_answers(a, b):
    # Re-pair already read lists. No change to the physical wiring.
    def comparisons(right):
        return (sum(x and not y for x, y in zip(a, right)),
                sum(y and not x for x, y in zip(a, right)))
    direct = comparisons(b)
    other = comparisons(b[2:] + b[:2])
    require(direct == (2, 0) and other == (4, 2), "unsigned count changes")
    signed = direct[0] - direct[1]
    require(signed == other[0]-other[1], "signed count survives")
    print("direct / re-paired (10, 01):", direct, other, "signed:", signed)
    return signed

def action():
    # Interpolation is linear in the spectral price. Check the first
    # mismatch exactly, avoiding subtraction of almost equal floats.
    t, jp, j1 = sp.symbols("t jp j1")
    def polynomial(x, y):
        return sp.cancel(((x-p**2*y)*t + (p*y-x)*t**2)/(p-p**2))
    g = polynomial(jp, j1)
    for point, value in ((0, 0), (p, jp), (1, j1)):
        exact(sp.simplify(g.subs(t, point) - value))
    for n in (1, 2, 3):
        gap = sp.simplify((t**n-polynomial(p**n, 1)).subs(t, p**2))
        exact(gap - (p**6 if n == 3 else 0))
    require(float(z) == gr.z and abs(float(p) - gr.p) < 1e-15, "Book III scale")
    print("standalone gate: strict lower bound z^3 p^6 / 3 =", float(z**3*p**6/3))

    # The actual two complete clocks, with the original early and late
    # controls, both paid passes, all 33 copies and no change to their code.
    unit = np.arange(4)
    jmid, jwork = -math.log1p(-gr.z*gr.p), -math.log1p(-gr.z)
    prices = []
    tails = (unit, np.array([0, 2, 1, 3]))
    signed = signed_answers(*(returned(tail) for tail in tails))
    per_match = 2 * 33 * (6 - 4)
    for turn, tail in enumerate(tails):
        clock = gr.complete_birth([unit, unit, tail], turn, mode="port")
        actual = gr.whole_receipt(clock, turn)
        n, m = int(clock["ones"]), int(clock["middle"])
        tr, tr2 = n + m*p, n + m*p**2
        combined = sp.expand(g).coeff(t, 1)*tr + sp.expand(g).coeff(t, 2)*tr2
        exact(sp.simplify(combined - n*j1 - m*jp))
        moment = float(33*combined.subs({jp: jmid, j1: jwork}))
        require(abs(actual - moment) < 1e-11, "complete feedback at each sign")
        prices.append((n, m, float(actual)))
    (n0, m0, j0), (n1, m1, j2) = prices
    require(m0 == m1 and 33*(n1-n0) == 264, "actual count with two passes")
    require(abs((j2-j0)/(per_match*jwork) - signed) < 1e-9, "response from old bits")
    print("both clocks (unit, birth p, feedback):", prices, "gain 264*j(1)")


if __name__ == "__main__":
    old_bit()
    starts()
    action()
