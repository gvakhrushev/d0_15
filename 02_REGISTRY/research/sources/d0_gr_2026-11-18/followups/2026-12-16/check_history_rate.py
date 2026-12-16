"""Positive KR5 histories for the LB46 output labels, before interference.

All comparisons are exact in Q(p), p^2 = 1-p, p > 0. The terminal test
includes p^(-3d). Common factors from the cylinder frame are separate.
Run with python3 -OB -W error check_history_rate.py.
"""

from collections import Counter
from fractions import Fraction
from itertools import product


def need(ok, note):
    if not ok:
        raise ArithmeticError(note)


class Golden:
    """a + b*p, with sign from 2a-b + b*sqrt(5)."""

    def __init__(self, a, b=0):
        self.a, self.b = Fraction(a), Fraction(b)

    def __add__(self, other):
        return Golden(self.a + other.a, self.b + other.b)

    def __sub__(self, other):
        return Golden(self.a - other.a, self.b - other.b)

    def __mul__(self, other):
        a, b, c, d = self.a, self.b, other.a, other.b
        return Golden(a*c + b*d, a*d + b*c - b*d)

    def __truediv__(self, other):
        a, b = other.a, other.b
        norm = a*a - a*b - b*b
        return self * Golden((a-b)/norm, -b/norm)

    def __pow__(self, n):
        if n < 0:
            return ONE/(self**(-n))
        result, factor = ONE, self
        while n:
            if n % 2:
                result = result*factor
            factor = factor*factor
            n //= 2
        return result

    def __eq__(self, other):
        return (self.a, self.b) == (other.a, other.b)

    def __lt__(self, other):
        difference = other-self
        x, y = 2*difference.a - difference.b, difference.b
        if x >= 0 and y >= 0:
            return x > 0 or y > 0
        if x <= 0 and y <= 0:
            return False
        if x > 0:
            return x*x > 5*y*y
        return x*x < 5*y*y

    def __repr__(self):
        return f"({self.a} + ({self.b})p)"


ZERO, ONE, TWO, P = Golden(0), Golden(1), Golden(2), Golden(0, 1)
V = TWO*P**3
W = ONE-V
BOUND = W**2/V*(ONE+P**10)/(ONE-P**10)
LABELS = ("0", "10", "11")


def label(r, t):
    return "0" if not r else ("11" if t else "10")


def brute(k, outside, constant, start):
    """Every flip of e, J_r, J_t, G_t and every unused flip, independently."""
    n = k+3+outside
    counts = Counter()
    for flips in product((0, 1), repeat=n):
        e, d, length = constant, start, 0
        for i, flip in enumerate(flips):
            if i < k:
                e ^= flip
            if not flip:
                d ^= 1
            length += 1 if flip else 2
        r = flips[k] ^ e
        t = flips[k+1] ^ r
        t ^= flips[k+2]
        t ^= r
        counts[label(r, t), d, length] += 1
    return weights(counts)


def weights(counts):
    raw = dict.fromkeys(LABELS, ZERO)
    paid = dict.fromkeys(LABELS, ZERO)
    for (end, d, length), count in counts.items():
        mass = Golden(count)*P**length
        raw[end] = raw[end]+mass
        paid[end] = paid[end]+mass*P**(-3*d)
    return raw, paid


def closed(k, outside, constant, start):
    """Conditional terminal parity after eliminating all unused flips."""
    prob = (ONE-Golden((-1)**constant)*(ONE-TWO*P)**(k+1))/TWO
    raw = {"0": ONE-prob, "10": prob*W, "11": prob*V}
    paid = dict.fromkeys(LABELS, ZERO)
    scale = (ONE+P**(-3))/TWO
    for r, t in product((0, 1), repeat=2):
        mass = (prob if r else ONE-prob)*(V if t else W)
        sign = Golden((-1)**(start+k+3+constant+r+t))
        correction = ONE-sign*P**(3*outside+1)
        end = label(r, t)
        paid[end] = paid[end]+mass*scale*correction
    return raw, paid


def check_rates():
    need(ZERO < P < ONE and P+P**2 == ONE, "golden arithmetic")
    need(ONE-TWO*P == ZERO-P**3 and (ONE-P**6)/TWO == V, "parity bias")
    need((P**(-3)-ONE)/(P**(-3)+ONE) == P, "terminal bias")
    need(ZERO < V < W < ONE and ZERO < BOUND < P, "strict uniform rate")
    need(BOUND == (Golden(75)-Golden(100)*P)/Golden(22), "simplified bound")
    cases = 0
    for k, outside, c, d in product(range(1, 5), range(3, 6), (0, 1), (0, 1)):
        key = (k, outside, c, d)
        raw, paid = brute(*key)
        need((raw, paid) == closed(*key), ("affine sums", key))
        need(sum(raw.values(), ZERO) == ONE, ("raw mass", key))
        for data in (raw, paid):
            need(all(ZERO < x for x in data.values()), ("missing label", key))
            ratio = data["10"]/data["0"]
            need(not BOUND < ratio, ("ratio", key))
            need(P < (data["10"]+data["11"])/data["0"], ("merged control", key))
        cases += 1
    # A constant zero e need not satisfy the history bound.
    bad = brute(0, 3, 0, 0)
    need(bad == closed(0, 3, 0, 0), "constant-e formula")
    for data in bad:
        need(P < data["10"]/data["0"], "missing active flip was not detected")
    print(cases, "affine fixtures; raw and terminal sums; strict bound", BOUND, "< p")
    print("constant e=0 and merging 10 with 11 both violate the threshold")


def local_codes(d, switch):
    # The leading 0 flips the bit. A direct 10 toggles d and needs a sign
    # choice only at d=0. A monomial is a single sign choice.
    if not switch:
        return (("0", 0, d), ("10", 0, d))
    direct = ("100", "1010") if d == 0 else ("10",)
    return (("00", 1, d), ("010", 1, d)) + tuple((s, 0, 1-d) for s in direct)


def literal_histories(start):
    # A small prefix illustration with J_w, one fresh influence J_e, J_r,
    # J_b, J_t, two copies, Z, G_w, two copies surrounding G_t, then
    # one further monomial only after 0. The state keeps only needed bits.
    states = Counter({(0, 0, 0, start, 0): 1})
    for command in ("w", "e", "r", "b", "t", "er", "eb", "Z", "w", "rt", "t", "rt"):
        nxt = Counter()
        for (e, r, t, d, size), count in states.items():
            for word, flip, out in local_codes(d, command in ("w", "e", "r", "b", "t")):
                ee = e ^ (flip if command == "e" else 0)
                rr = r ^ (flip if command == "r" else e if command == "er" else 0)
                tt = t ^ (flip if command == "t" else r if command == "rt" else 0)
                nxt[ee, rr, tt, out, size+len(word)] += count
        states = nxt
    counts = Counter()
    for (_, r, t, d, size), count in states.items():
        if r:
            counts[label(r, t), d, size] += count
        else:
            for word, _, out in local_codes(d, False):
                counts["0", out, size+len(word)] += count
    return counts


def check_cuts():
    for d, switch in product((0, 1), repeat=2):
        code = local_codes(d, switch)
        for i, (word, _, _) in enumerate(code):
            need(all(not alt.startswith(word) for j, (alt, _, _) in enumerate(code)
                     if i != j), "prefix collision")
        need(sum((P**len(word) for word, _, _ in code), ZERO) == ONE, "local Kraft sum")
    # Exact numbers of suffixes of cost n over 0 and 10 and of cost at most n.
    exact = [1, 1]
    for _ in range(2, 165):
        exact.append(exact[-1]+exact[-2])
    cumulative = [sum(exact[:n+1]) for n in range(len(exact))]
    for start in (0, 1):
        counts = literal_histories(start)
        target = weights(counts)
        need(target == brute(1, 3, 0, start), ("literal KR5 weights", start))
        for terminal, values in enumerate(target):
            for tails in (exact, cumulative):
                for n, digits in ((64, 7), (96, 14), (160, 26)):
                    for end in LABELS:
                        size = 0
                        for (name, d, length), count in counts.items():
                            if name != end:
                                continue
                            free = n-length+3*d*terminal
                            need(0 <= free < len(tails), "cut range")
                            size += count*tails[free]
                        error = Golden(Fraction(size, tails[n]))-values[end]
                        tol = Golden(Fraction(1, 10**digits))
                        need(ZERO-tol < error < tol, ("golden cut", n, start, terminal, end))
    print("literal prefix code; exact and cumulative Fibonacci cuts at 64, 96, 160")


def check_conditional_cut():
    """Bounds when the diagonal R2 cylinder marginal is fixed."""
    def rat(a, b=1000):
        return Golden(Fraction(a, b))

    def logistic(x):
        return x/(ONE+x)

    # Ratios H_j(alpha)/H_(j+1)(beta) with j >= 1.
    bounds = (ONE/(ONE-P**12), (ONE+P**26)/(P*(ONE-P**12)), P)
    limits = (rat(376), rat(495), rat(271))
    for u, limit in zip(bounds, limits):
        need(logistic(BOUND*u) < limit, ("conditional endpoint", u))
    need(P**2/(ONE+P**2) < rat(277), "mass of alpha=1")
    worst = limits[0]+rat(277)*(limits[1]+limits[2]-TWO*limits[0])
    need(worst == rat(379878, 1000000) and worst+rat(2) < P**2,
         "dual multiplier margin")
    # Fix the whole positive prefix ending immediately before J_r.
    # Retain two unused flips J_b and G_w after the cut. The positive
    # prefix distribution of e is independent of the old cylinders.
    def conditional_mass(r, u):
        return logistic(r/(ONE-r)*W*(ONE+P**7)/(ONE-P**7)*u)

    limits2 = (rat(376), rat(487), rat(275))
    for u, limit in zip(bounds, limits2):
        high, low = (conditional_mass(r, u) for r in (P, P**2))
        need(low < high and W*high+V*low < limit, ("fixed prefix", u))
    worst2 = limits2[0]+rat(277)*(limits2[1]+limits2[2]-TWO*limits2[0])
    need(worst2 == rat(378770, 1000000) and worst2 < worst, "uniform prefix margin")
    # Slope derivative for the logistic dual is at most 1/4.
    need(worst+rat(8)/Golden(4) < P**2, "slope lower bound")
    need(rat(1, 6) < P*W*(ONE-P**7)/(ONE+P**7)*P/(ONE+P**14),
         "uniform lower bound on conditional odds")
    need((ONE/P)*W*(ONE+P**7)/(ONE-P**7)*bounds[1] < TWO,
         "uniform upper bound on conditional odds")
    for j in (1, 2, 9):
        def cylinder(n):
            m = P**2*(ONE-P**(12*n))/(ONE+P**2)
            return (ONE-m, m)

        ma, mb = cylinder(j), cylinder(j+1)
        for m in (ma, mb):
            need(sum((m[i]*(P**i/m[i]) for i in (0, 1)), ZERO) == ONE+P,
                 "unequal common R2 factor")
        for i, k in product((0, 1), repeat=2):
            ratio = (P**i/ma[i])/(P**k/mb[k])
            need(not bounds[0 if i == k else 1 if i else 2] < ratio,
                 ("R2 bound", j, i, k))
    # Negative control, the fixed alpha=1 -> beta=0 input need not pass.
    bad = closed(1, 3, 1, 0)[1]
    need(P < bad["10"]*(P/cylinder(1)[1])*cylinder(2)[0]/bad["0"],
         "unconditional bound accidentally applied to one input")
    print("R2 marginal fixed: at unit multiplier the mean < 0.379878 < p^2-0.002")


def check_port_mark():
    # With the actual sign port among the retained classical coordinates,
    # derivative wrt Q <= log(x)+p^3 log(y) < log(.94).
    upper = Golden(Fraction(207, 1000))
    need(Golden(6)*P**7 < upper, "T3 margin")
    scale = (ONE+P**10)/(ONE-P**10)
    x = upper/(ONE-upper)*scale/P**2
    y = scale/(P*W)
    need(ONE < y and P**3 < ONE/Golden(4), "fourth power comparison")
    need(x**4*y < Golden(Fraction(94, 100))**4, "retained mark sign")
    # Reconstruct the two rows and verify their sum at both initial parities.
    for k, d, flip in product(range(1, 5), (0, 1), (0, 1)):
        joint = Counter()
        for bits in product((0, 1), repeat=k+6):
            e = (flip+sum(bits[:k])) % 2
            r = e ^ bits[k]
            t = bits[k+1] ^ bits[k+2]
            key = (e, label(r, t), (d+len(bits)-sum(bits)) % 2,
                   2*len(bits)-sum(bits))
            joint[key] += 1
        probs = {key: ZERO for key in product((0, 1), LABELS)}
        for (e, b, terminal, size), n in joint.items():
            probs[e, b] = probs[e, b]+Golden(n)*P**(size-3*terminal)
        paid = closed(k, 3, flip, d)[1]
        for b in LABELS:
            need(probs[0, b]+probs[1, b] == paid[b], ("mark marginal", k, b))
        for e in (0, 1):
            prior = (ONE-Golden((-1)**(flip+e))*(ONE-TWO*P)**k)/TWO
            u = P**(2-e)
            rate = probs[e, "10"]/probs[e, "0"]
            raw = (ONE-u)*W/u
            need(not rate < raw/scale and not raw*scale < rate, "conditional ratio")
            need(not prior < P**2, "port marginal")
    print("port refinement: both marginal identities and strict reversed slope")


if __name__ == "__main__":
    check_rates()
    check_cuts()
    check_conditional_cut()
    check_port_mark()
