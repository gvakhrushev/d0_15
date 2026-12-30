"""Exact finite protocol, counterexamples and calibration. Standard library only."""
from dataclasses import dataclass
from fractions import Fraction
from itertools import product
from math import gcd
from pathlib import Path
import runpy

# Keep the same algebraic basis as the independent word controls, including -I.
algebra = runpy.run_path(str(Path(__file__).with_name("controls.py")))
O, I, P, T, EMPTY, UNIT = (algebra[k] for k in "O I P T EMPTY UNIT".split())
gate, phase, weights, total, require = (algebra[k] for k in "gate phase weights total require".split())


def scale(n):
    return 2 * 3**n


def digit(x, n):
    """Bisect 2·3ⁿ x at odd integers. This adapter is not part of the receiver."""
    m = scale(n)
    lo, hi = -(m // 2), m // 2
    while lo < hi:
        k = (lo + hi + 1) // 2
        sign = (m*x - (2*k-1)*I).sign()
        require(sign, "word on cell boundary")
        if sign < 0:
            hi = k - 1
        else:
            lo = k
    require((m*x - (2*lo-1)*I).sign() > 0 and ((2*lo+1)*I - m*x).sign() > 0, "bad cell")
    return lo


def record(z, n):
    return tuple(digit(x, n) for port in z for x in (port.re, port.im))


def parent(code):
    return tuple((k+1)//3 for k in code)


@dataclass(frozen=True)
class Stage:
    size: int
    lower: tuple
    upper: tuple
    counts: tuple

    @property
    def waiting(self):
        return self.size - sum(self.counts)


def bounds(code, n):
    if n < 0 or len(code) % 2 or len(code) < 6:
        raise ValueError("invalid width or precision")
    m = scale(n)
    if any(type(k) is not int or 2*abs(k) > m for k in code):
        raise ValueError("invalid digit")
    low = [max(2*abs(k)-1, 0)**2 for k in code]
    high = [(2*abs(k)+1)**2 for k in code]
    lower = tuple(lo + hi for lo, hi in zip(low[::2], low[1::2]))
    upper = tuple(lo + hi for lo, hi in zip(high[::2], high[1::2]))
    return m*m, lower, upper


def stage(code, n):
    size, lower, upper = bounds(code, n)
    room = sum(upper)
    if not sum(lower) < size < room:
        raise ValueError("empty open cell on the unit sphere")
    counts = tuple(max(l, size - room + u) for l, u in zip(lower, upper))
    require(sum(counts) <= size, "overbooking")
    return Stage(size, lower, upper, counts)


def new_assignments(now, before):
    if before is None:
        require(now.size == 4, "bad initial scale")
        return now.counts
    require(now.size == 9*before.size and len(now.counts) == len(before.counts), "bad scale")
    new = tuple(c-9*b for c, b in zip(now.counts, before.counts))
    require(min(new) >= 0 and sum(new) + now.waiting == 9*before.waiting, "retracted answer")
    return new


def choose(rank, counts):
    """Indices of tickets still waiting are compacted, preserving their order."""
    for i, count in enumerate(counts):
        if rank < count:
            return i, None
        rank -= count
    return None, rank


def reader(stages):
    """One run. Each item supplies only a finite code and a fresh uniform symbol.

    Four equiprobable symbols initially, nine per refinement. Return None
    if the stream supplied so far ends before settlement. Keep these runs.
    """
    old, old_code, rank = None, None, 0
    for n, (code, draw) in enumerate(stages):
        if type(draw) is not int or not 0 <= draw < (4 if n == 0 else 9):
            raise ValueError("draw out of range")
        if old_code is not None and parent(code) != old_code:
            raise ValueError("inconsistent refinement")
        now = stage(code, n)
        answer, rank = choose(9*rank + draw, new_assignments(now, old))
        if answer is not None:
            return answer
        require(0 <= rank < now.waiting, "unassigned rank")
        old, old_code = now, code
    return None


def extreme(cell, i):
    """Minimize coordinate i independently, starting at all lower bounds."""
    witness = list(cell.lower)
    left = cell.size - sum(witness)
    for j in list(range(i+1, len(witness))) + list(range(i)) + [i]:
        amount = min(left, cell.upper[j] - witness[j])
        witness[j] += amount
        left -= amount
    require(not left and sum(witness) == cell.size, "no joint witness")
    return witness[i]


def check_cells():
    for n, expected in ((0, (233, 0)), (1, (16576, 2568))):
        live = improved = draws = 0
        for code in product(range(-3**n, 3**n+1), repeat=6):
            size, l, u = bounds(code, n)
            if not sum(l) < size < sum(u):
                continue
            live += 1
            now = stage(code, n)
            before = stage(parent(code), n-1) if n else None
            fresh = new_assignments(now, before)
            require(now.counts == tuple(extreme(now, i) for i in range(3)), "not sharp")
            improved += sum(x > y for x, y in zip(now.counts, l))
            paid = [9*b for b in before.counts] if n else [0]*3
            waiting = 0
            for rank in range(9*before.waiting if n else 4):
                label, rem = choose(rank, fresh)
                if label is None:
                    require(rem == waiting, "collision")
                    waiting += 1
                else:
                    paid[label] += 1
            draws += size
            require(tuple(paid) == now.counts and waiting == now.waiting, "wrong law")
        require((live, improved) == expected, "cell count")
        print(f"level {n}: {live} open cells, {improved} improved labels, {draws} elementary draws")


def check_runs():
    s = (UNIT, EMPTY, EMPTY)
    v = gate(gate(s, 0, 1), 0, 2)
    w = gate(v, 0, 1)
    signals = (s, v, w, phase(w, 2), gate(phase(w, 0), 2, 0),
               algebra["dark"](10), algebra["probe"](), w+(EMPTY, EMPTY))
    for z in signals:
        prev, prev_code = None, None
        for n in range(13):
            c = record(z, n)
            cell = stage(c, n)
            new_assignments(cell, prev)
            if n:
                require(parent(c) == prev_code, "not nested")
            for x, count in zip(weights(z), cell.counts):
                require((cell.size*x-count*I).sign() >= 0, "premature claim")
            require(cell.waiting*3**n <= 4*len(z)*cell.size, "tail bound")
            prev, prev_code = cell, c
        a, b = record(z, 0), record(z, 1)
        out = [reader(((a, i), (b, j))) for i, j in product(range(4), range(9))]
        one = stage(b, 1)
        require(tuple(out.count(i) for i in range(len(z))) == one.counts, "run histogram")
        require(out.count(None) == one.waiting, "postselection")
    for width in (3, 4, 5, 9, 26):
        for n in range(12):
            a = (3**n,) + (0,)*(2*width-1)
            require(stage(a, n).waiting == min(4*3**n-1, 2*(width-1)), "start cost")
    require(Fraction(3, 4) + Fraction(1, 9)/(1-Fraction(1, 9)) == Fraction(7, 8), "mean")
    require(stage((0,)*6, 0).waiting == 4, "all-zero coarse message is valid")
    for bad in ((((1,)*6, 0),), (((1,0,0,0,0,0), 4),),
                (((1,0,0,0,0,0), 3), ((0,0,3,0,0,0), 0))):
        try:
            reader(bad)
        except ValueError:
            continue
        raise ValueError("invalid record accepted")
    print("verified 8 preparations, 13 levels, 5 widths and 3 rejected input changes")


def check_alternatives():
    s = UNIT, EMPTY, EMPTY
    one = gate(s, 0, 1)
    v = gate(one, 0, 2)
    a, b, c = weights(v)
    require(a == b == P.sq() and c == I - 2*b, "two stops")

    # Drop reproducibility at the start. Keep the weights of v for every
    # continuation of this specific prefix, even after the exact inverse.
    z = gate(v, 2, 1)
    require(z[2] == EMPTY and c.sign() > 0 and weights(z)[0] == a, "frozen law")
    require(gate(gate(v, 2, 0), 1, 0) == s and weights(v) != weights(s), "start conflict")

    # Drop reproducibility at v. Transfer half the smaller share, then
    # redistribute in proportion to power. Check the exact return with
    # a common positive denominator 2*(a'+c) for the c weight.
    w = gate(v, 0, 1)
    first, second, third = weights(w)
    require(third == c and first.sign() > 0 and (second-first).sign() > 0, "two outputs")
    require(3*first + (2*second-first) + 2*third == 2*I, "pair difference")
    back = gate(gate(gate(w, 0, 2), 2, 0), 1, 0)
    require(back == v, "not the old signal")
    c_new = (3*first+2*c)*c
    c_old = 2*(first+c)*c
    require(c_new-c_old == first*c and (c_new-c_old).sign() > 0, "tie conflict")

    # Only b is shared at v. Here all weights and errors are doubled.
    x = b
    d = 3*x-I
    k = 2*I-d

    def distance(u):
        ds = [u-j*x for j in range(4)]
        ds = [y if y.sign() >= 0 else -y for y in ds]
        best = ds[0]
        for y in ds[1:]:
            if (best-y).sign() > 0:
                best = y
        return best

    require(d == x.sq() and distance(I) == d and (k-I).sign() > 0, "lattice")
    require(distance(x) == O and distance(I-x) == distance(I-2*x) == d, "radii")
    tie = d+k*a-d, k*b, k*c+d
    require(total(tie) == 2*I and tie[0] == tie[1] != 2*b, "one question")
    require(phase(s, 2) == s and (d+k*a) != tie[0], "hidden empty turn")
    for state in (s, one, v, w, phase(w, 2), gate(phase(w, 1), 1, 2),
                  algebra["probe"](), algebra["dark"](10)):
        x1, x2, x3 = weights(state)
        radii = distance(x2+x3), distance(x2), distance(x3)
        centers = d+k*x1, k*x2, k*x3
        require(total(centers) == 2*I, "normalization")
        for r, u in zip(radii, centers):
            require((total(radii)-2*r).sign() >= 0 and (u-r).sign() >= 0, "transition")
    print("three exact counterexamples: no start, no mixed stop, only b at the mixed stop")


def check_calibration():
    # For a fixed pair of tolerances maximize total variation over all
    # distributions by checking the three vertices and all feasible offsets.
    unit = 24
    count = negative = 0
    maxima = [[-1]*(unit+1) for _ in range(unit+1)]
    for a, b, c in product(range(unit+1), repeat=3):
        gain = unit - a - b - c
        if min(a,b,c) + gain < 0:
            continue
        count += 1
        negative += int(gain < 0)
        tv = max(unit - (j + gain) for j in (a,b,c))
        eps = b+c
        delta = max(a-b, 0)
        maxima[eps][delta] = max(maxima[eps][delta], tv)
    for e, d in product(range(unit+1), repeat=2):
        best = max(maxima[i][j] for i in range(e+1) for j in range(d+1))
        require(best == min(unit, 2*e+d), "calibration bound")
    require((count, negative) == (4147, 1222), "offset census")
    print("sharp calibration: 625 tolerance pairs and 4147 backgrounds (1222 negative gains)")


def check_returns():
    """Uniform coverage of the required phase window, in both directions."""
    s = P.sq()
    f = [0, 1]
    power = P
    for ell in range(2, 35):
        f.append(f[-2]+f[-1])
        power = power*P
        n = f[ell]
        j = f[ell-2]
        require(n*s == j*I + ((-1)**ell)*power, "wrong Fibonacci remainder")
        require(gcd(n,j) == 1, "not a grid")
        if 4 <= ell <= 13:
            for sign in (-1, 1):
                require({(sign*k*j) % n for k in range(1,n+1)} == set(range(n)), "hole")
    require((n*I-1000*(I+2*n*power)).sign() > 0, "no uniform 1/1000 return")
    print("signed returns: 33 exact Fibonacci remainders, both grids and a uniform window")


if __name__ == "__main__":
    check_cells()
    check_runs()
    check_alternatives()
    check_calibration()
    check_returns()
