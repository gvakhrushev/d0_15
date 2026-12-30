"""Exact controls for §§36–40 of M1_LEDGER_RU.md.

This file uses the old golden coefficients. It never picks a physical
identification of the span with an amplitude. See §40 for the separate
replay of the two existing clock routines.
"""
from collections import Counter
from fractions import Fraction
from functools import lru_cache
from itertools import product

from check_jump_profile import Golden, ONE, R, S, TWO, ZERO, check, interval, mean

THIRD = Golden(Fraction(1, 3))
HALF = Golden(Fraction(1, 2))
P3 = R*S


@lru_cache(None)
def layer(k):
    return tuple("".join(row) for row in product("AB", repeat=k))


@lru_cache(None)
def mass(w):
    a, b = interval(w)
    return b-a


def sq(a):
    return a*a


def total(level, f):
    return sum((mass(w)*f(w) for w in layer(level)), ZERO)


def jump(f, w):
    return f(w)-mean(f(w+"A"), f(w+"B"))


def base_u(w):
    if not w:
        return ZERO
    if w.startswith(("A", "BA")):
        return -R
    return ONE if len(w) <= 2 else ZERO if len(w) == 3 else -ONE


def signed_base(v):
    # Each ternary digit 0,1 is the pair (+,-),(+,+), respectively.
    if len(v) % 2 == 0:
        return TWO*base_u(v[::2])*THIRD
    digit = jump(base_u, v[:-1:2])
    return (TWO*base_u(v[::2])+TWO*digit-ONE)*THIRD


def hidden(v):
    if len(v) < 4 or v[:3] not in ("AAB", "ABA"):
        return ZERO
    size = R*THIRD if v[:3] == "AAB" else -R*THIRD
    return size*(S if v[3] == "A" else -R)


def twins():
    plus = lambda v: signed_base(v)+hidden(v)
    minus = lambda v: signed_base(v)-hidden(v)
    check(plus("") == minus("") == ZERO, "the two global endpoints must be fixed")
    check(plus("AABA") != minus("AABA"), "identical spans")
    for j in range(10):
        check(total(j, hidden) == ZERO, "mean changed")
        check(Counter((mass(w), plus(w)) for w in layer(j)) ==
              Counter((mass(w), minus(w)) for w in layer(j)), "level distributions")
        for w in layer(j):
            check(-ONE <= plus(w) <= ONE and -ONE <= minus(w) <= ONE, "unit bounds")
            if j == 9:
                continue
            d = jump(plus, w)
            check(jump(hidden, w) == ZERO and d == jump(minus, w), "non-harmonic twin")
            check(d in (THIRD, -THIRD), "lost binary modulus")
            if w.startswith("BAB"):
                check(d == THIRD, "incomplete saturating subtree")
    for f in (plus, minus):
        check(f("BAB") == ONE and
              all(f("BAB"+v) == -ONE for v in layer(6)), "budget not attained")
    print("span twins: 511 equal jumps, fixed endpoints, same 10 laws, 6 levels force budget 1")


def receiver():
    """Early Z and the old late wrong/reject powers, without postselection."""
    height = 6

    def audit(f, gamma):
        q = total(height, f)
        z = total(height, lambda w: sq(f(w)))
        variance = total(height, lambda w: sq(f(w)-q))
        check(variance == z-sq(q), "non-centred power")
        wrong = P3*sq(q-gamma)
        refuse0 = S*variance
        refuse1 = R*variance
        # Projection through the old G, explicitly keeping both input columns.
        check(sq(R*gamma+S*q)+wrong+refuse0 == R*sq(gamma)+S*z, "input zero")
        check(sq(S*gamma+R*q)+wrong+refuse1 == S*sq(gamma)+R*z, "input one")
        return z, wrong, refuse0, refuse1

    check(audit(lambda _: ONE, ONE) == (ONE, ZERO, ZERO, ZERO), "nominal reading")
    common = audit(lambda _: HALF, HALF)
    check(common[0] < ONE and common[1:] == (ZERO, ZERO, ZERO), "early scale")
    changed = audit(lambda _: ONE, HALF)
    check(changed[0] == ONE and changed[1] > ZERO and changed[2] == ZERO, "late mean")
    left = audit(lambda w: HALF+hidden(w), HALF)
    right = audit(lambda w: HALF-hidden(w), HALF)
    check(left == right and left[1] == ZERO and left[2] > ZERO, "two failing readings")
    energy = ZERO
    for j in range(height):
        energy += P3*total(j, lambda w: sq(hidden(w+"A")-hidden(w+"B")))
        check(energy == total(j+1, lambda w: sq(hidden(w))), "conditional energy")
    check(left[2] == S*energy and left[3] == R*energy, "late detail")
    print("origin: both columns, common loss, relative gain, refusal and equal failing totals")



def stopped():
    """A centred two-letter mask with a non-constant harmonic kernel."""
    # h is 1 on AB,BA and 0 on AA,BB, constant after this first block.
    g = {"AA": ZERO, "AB": ONE, "BA": -ONE, "BB": ZERO}
    h0 = TWO*P3
    active = {(R, h0): ONE}
    bound = ONE
    for j in range(12):
        out = {}
        for (t, h), weight in active.items():
            # Keep stopped terms for verification of all three invariants.
            for a, value in g.items():
                t1 = t+min(t, ONE-t)*value
                h1 = h if j else sq(value)
                key = t1, h1
                out[key] = out.get(key, ZERO)+weight*mass(a)
        active = out
        bound *= ONE-P3
        check(all(ZERO <= t <= ONE for t, h in out), "bad stopped weight")
        check(sum(out.values(), ZERO) == ONE, "lost prefix mass")
        check(sum((m*t for (t, h), m in out.items()), ZERO) == R, "t drift")
        check(sum((m*h for (t, h), m in out.items()), ZERO) == h0, "h drift")
        check(sum((m*h*t for (t, h), m in out.items()), ZERO) == R*h0, "th drift")
        check(sum((m for (t, h), m in out.items() if ZERO < t < ONE),
                  ZERO) == bound, "stopping tail")
    # Outside the kernel, using h = g on first blocks, E(th) changes.
    check(total(2, lambda a: (R+S*g[a])*g[a]) == TWO*S*P3 > ZERO, "blind control")
    print("centred mask: exact stopping tail, t,h,th conserved for 12 blocks; hostile h detected")


def common_scale():
    def ray(w):
        if not w:
            return ONE
        if w[0] == "B":
            return -R if "A" in w else ONE
        length = len(w.split("B", 1)[0])
        if length < len(w):
            return -ONE if length % 2 else ZERO
        return ONE if length % 2 else R

    for w in ("", "AB", "BA", "AAB", "BBA"):
        check(jump(ray, w) == ZERO, "ray exterior")
    for c, target in (("A", 6), ("B", 10)):
        signs = []
        for j in range(6):
            q = jump(ray, c*j)
            check(q in (ZERO, ONE), "bad ray")
            signs.extend((ONE, TWO*q-ONE))
        check(sum(signs, ZERO) == Golden(target), "ray imbalance")
    check(Golden(3)+TWO*R < Golden(5), "unit obstruction")
    print("common affine rational register: 12 steps, imbalances 6 and 10, budget > 1")


def positive_receipt():
    """Contrasts of a nonnegative harmonic receipt on the paired tree."""
    values = {"": ZERO, "A": S, "B": -R,
              "AA": ZERO, "AB": ONE, "BA": -ONE, "BB": ZERO}

    def u(w):
        return values[w[3*(len(w)//3):]]

    def d(v):
        digit = jump(u, v[::2] if len(v) % 2 == 0 else v[:-1:2])
        check(digit in (ZERO, ONE, -ONE), "triple outside the alphabet")
        if len(v) % 2 == 0:
            return -THIRD if digit == -ONE else THIRD
        return THIRD if digit == ONE else -THIRD

    def x(v):
        value = TWO*u(v[::2])*THIRD
        return value if len(v) % 2 == 0 else value+d(v)

    def accumulated(v):
        return sum((d(v[:j]) for j in range(len(v))), ZERO)

    def compensated(v):
        return x(v)+accumulated(v)

    gain = Golden(Fraction(1, 8*6))

    def t(v):
        return HALF+gain*(compensated(v)-x(""))

    for j in range(7):
        for w in layer(j):
            check(-ONE <= x(w) <= ONE, "paired triple budget")
            check(HALF*HALF <= t(w) <= ONE-HALF*HALF, "receipt range")
            if j == 6:
                continue
            a, b = w+"A", w+"B"
            check(jump(x, w) == d(w) and jump(t, w) == ZERO, "compensation")
            check(t(a)-t(b) == gain*(x(a)-x(b)), "scaled contrast")
    blocks = Counter(accumulated(v) for v in layer(6))
    check(blocks == Counter({TWO*THIRD: 16, -TWO*THIRD: 16, ZERO: 32}), "block extremes")
    for n in (2, 4, 8):
        high = accumulated("AABAAA"*n)
        low = accumulated("BAAAAA"*n)
        check(high == Golden(2*n)*THIRD and low == -high, "lost block repeat")
        check(high-low > TWO, "unit corrections could erase the spread")
    print("positive receipt: 64 block paths, 63 harmonic updates, contrast gain 1/48, forced spreads at 12/24/48")


def paid_lift():
    twins()
    receiver()
    stopped()
    common_scale()
    positive_receipt()


if __name__ == "__main__":
    paid_lift()
