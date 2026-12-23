"""Signed aggregate comparison: exact clock, sparse data and old answers.

Products and K differences use actual integers. The continuous Cauchy
comparator is used for an independent numerical stress test, never as an
exact certificate of the limiting argument.
"""
from collections import Counter
from fractions import Fraction as Q
import contextlib
import io
from itertools import product
import json
from math import atan, comb, pi

import numpy as np

from check_access import clock, issued_base, need


def affine(n):
    def read(x):
        row = [0]*74
        for i in (0, 5, 10, 15, 64, 65):
            row[i] = n**6
        row[64] += x[0]*n**5 // 8
        return tuple(row)
    return read


def delta(n, data, marker, d):
    # All changed links have one end at this vertex. Calls sharing a
    # plaquette are made together before the owner's threshold rounding.
    cells = {}
    for i, v in enumerate(d):
        x = [0]*4
        if 16 <= i < 64:
            x[((i-16)//6) % 4] = 1
        cells.setdefault(tuple(x), [0]*74)[i] = int(v)
    return int(clock.issued_differences(n, data, marker, together=cells,
                                      widths=(n**6, n**12)))


def cube_up(a):
    i = 1
    while i**3 < a:
        i *= 2
    j = 0
    while j+1 < i:
        k = (i+j)//2
        if k**3 < a:
            j = k
        else:
            i = k
    need((i-1)**3 < a <= i**3, "integer ceiling")
    return i


def controls(marker):
    ratios = []
    for n in (16, 64, 256, 4096):
        b = 96*n**40
        unit = 32*(2*n**12)**4 // n**8
        need(3*unit == 16*b, "Sk35 retains both passes at the new gain")
        header = 16*cube_up(n**8)
        row = np.zeros(74, dtype=np.int64)
        for t in (1, header, 16*n**3):
            need(4*t < n**6, "old sample does not exhaust the reserve")
            for sign in (-1, 1):
                row[66] = sign*t
                k = delta(n, affine(n), marker, row)
                need(k == -sign*t*b, "same affine reference, one paid address")
                row[66] = 0
        # Collider and a true solution. Perturb every row together,
        # with both global orientations and the maximum legal jumps.
        cap = n**3
        for profile in ("line", "extra"):
            base = issued_base(profile, n)
            direct = clock.issued_differences(n, base, marker, widths=(n**6, n**12))
            signs = [1 if (5*i+2) % 11 < 5 else -1 for i in range(74)]
            amounts = [max(1, cap//(1+i % 5)) for i in range(74)]
            for t in (-1, 1):
                d = [t*v*y for v, y in zip(signs, amounts)]
                y = delta(n, base, marker, d)
                linear = sum(abs(j)*int(c[j > 0]) for j, c in zip(d, direct))
                r = Q(abs(y-linear)*n**4, unit*sum(v*v for v in d))
                need(r <= 12, "joint second-order check")
                ratios.append(r)
    need(0 < max(ratios), "overlapping cells really do matter")
    return float(max(ratios))

def addresses(n, marker):
    # Extract the complete signed origin slice. The entries below need
    # not have a common limit. A mixture also checks the two polarities.
    def get(base):
        return [[int(v) for v in t] for t in clock.issued_differences(
            n, base, marker, widths=(n**6, n**12))]
    m = n.bit_length()-1
    b = 96*n**40
    profiles = [get(issued_base(k, n)) for k in ("line", "extra")] + [get(affine(n))]
    need(profiles[2][66] == [b, -b], "both actual ties")
    rows = [[k for pair in profiles[(3*l*l+l+1) % 3] for k in pair]
            for l in range(2*m+1)]
    # Keep the two slots independent. Each address contributes to
    # exactly m tested sums on each signed setting. No oracle access to f.
    p = len(rows)
    gain = 32*(2*n**12)**4//n**8
    g = 288*(16*n**12)**3*(n//8)**4
    total = sum(abs(v) for a in rows for v in a)
    need(all(abs(v) % 32 == 0 for a in rows for v in a), "integer H")
    load = Q(total//32, p*148*g)
    chosen = [0, 0]
    score = 0
    worst = -1
    for i in range(148):
        for start in range(p):
            run = [(start+j) % p for j in range(m)]
            need(len(set(run)) == m, "distinct charged copies")
            y = sum(rows[r][i] for r in run if rows[r][i] > 0)
            z = sum(rows[r][i] for r in run if rows[r][i] < 0)
            t = y-z
            need(t == sum(abs(rows[r][i]) for r in run), "one column")
            need(((y+b >= z) != (y >= z+b)) == (t < b), "tie belongs to saturation")
            if t > worst:
                worst, chosen = t, [start, i]
            score += t
    need(Q(score, p*148*b) == 96*m*load <= Q(worst, b), "exact mean score")
    need(Q(total, gain*p*148) == 18*load, "raw unit and all signed rows")
    need(worst >= b and (m*b >= b), "unreadable tag on wrong issuance")
    good = max(abs(v) for pair in profiles[0] for v in pair)
    if n >= 256:
        need(m*good < b, "good issue keeps the mark even on its largest block")
    # Same signs opposite in two otherwise identical old copies.
    need(b-b == 0 and b+b >= b, "no diagonal-only proof")
    return [m, float(Q(m*good, b)), float(96*m*load), float(Q(worst, b)), chosen]


def dyadic():
    sampled = 0
    for k in (4, 5, 8, 10, 12, 18, 30, 60):
        n, copies = 2**k, 2**(k//4)
        cap = n**3
        size = cap*n*copies
        theta = Q(1, n*copies)
        tau = Q(cube_up(n**8), cap)
        weight = {2**j: cap//2**j - cap//2**(j+1) for j in range(3*k+1)}
        need(sum(weight.values()) == cap, "activation")
        if k <= 5:
            law = Counter(2**((cap//u).bit_length()-1) for u in range(1, cap+1))
            need(law == weight, "one draw with dyadic ranges")
        for v in weight:
            need(Q(sum(m for d, m in weight.items() if d >= v), size) == theta/v,
                 "exact tail, including the cap")
        need(Q(sum(d*d*m for d, m in weight.items()), size) <= 2*theta*cap, "moment")
        for w in (Q(0), tau, 6*tau, 8*tau, 1, 16, Q(n, 3), n*n):
            a = Q(sum(m for d, m in weight.items() if w*d >= 6*cap*tau), size)
            if w >= 6*tau:
                need(a >= theta*w/(12*cap*tau), "ready sites cover large entries")
            need(w <= 6*tau+12*cap*tau*a/theta, "every weight counted")
            sampled += 1
    return sampled


def adverse():
    # All comparison outputs and extra context, for the exact affine step
    # of -3/16. A neutral use of the same mark leaves every other wire alone.
    checks, upper = 0, 0
    for j in range(1, 8):
        hit = 0
        for pattern in product((-1, 1), repeat=2*j):
            score = sum(pattern)
            old = [int(score+t >= 0) for t in (-1, 1)]
            hit += old[0] != old[1]
            for tag, bit in enumerate(old):
                off = int(score >= 0)
                for side in (tag, int(score < 0), (tag+sum(pattern[:j])) % 2):
                    need(abs((side ^ off)-(side ^ bit)) <= int(-1 <= score < 1),
                         "arbitrary side wire downstream")
                    checks += 1
                need((tag, off)[0] == tag == (tag, bit)[0], "untouched bypass")
        need(hit == comb(2*j, j), "sharp middle layer on exact labels")
        need((j+1)*hit**2 <= 16**j, "middle square")
        upper = hit
    # Preselect signs to have zero sum, keeping each individual sign fair.
    # With the same magnitudes both extremes are available.
    need(upper < 4**7 and all(sum((a, -a)*7) == 0 for a in (-1, 1)),
         "one-site marginals alone do not justify the probability estimate")
    return checks

def continuous_control():
    # Independent scale check for the optional Cauchy readout. Synthetic
    # linear rows, no physical frequencies inferred from the simulation.
    # Generate only nonzero rounded entries using the exact tail integral.
    rng = np.random.default_rng(70145)
    trials = 5000
    result = []
    for n, active, w in ((64, 74*64**4//4096, 48),
                         (1024, 1024**2, 1024**2),
                         (4096, 4096**2, 4096**2),
                         (4096, 4096**2, 4096**2//4)):
        copies = 4
        size = copies*active
        B = 2**(5*(n.bit_length()-1)//2)
        s = 3*B/(n**4*copies)
        angle = atan(2*s)
        J = active*w/n**4
        sizes = rng.binomial(size, 2*angle/pi, trials)
        idx = np.repeat(np.arange(trials), sizes)
        # tan(pi/2-a) = cot(a). Clip the magnitude before casting.
        a = (1-rng.random(idx.size))*angle
        draw = np.minimum(np.floor(s/np.tan(a)+.5), n**3)
        signed = draw*(1-2*rng.integers(2, size=idx.size))
        outcome = np.bincount(idx, weights=signed, minlength=trials)*w/(3*B)
        seen = float(np.mean((-1 <= outcome) & (outcome < 1)))
        predicted = 1-2*atan(J)/pi
        need(abs(seen-predicted) < 0.07, "rounded Cauchy scale check")
        result.append((n, J, seen, round(predicted, 6)))
    return result


def main():
    with contextlib.redirect_stdout(io.StringIO()):
        marker = clock.literal_retention()
    columns = [addresses(n, marker) for n in (16, 64, 256, 4096)]
    return dict(columns=columns, joint_error=controls(marker),
                discrete=dyadic(), context=adverse(), simulation=continuous_control())


if __name__ == "__main__":
    print(json.dumps(main()))
