"""Calibration by a hidden comparison. See D0_GR_BLIND_COMPARISON_RU.md.

Exact arithmetic on the selector, truth table, blind game and cuts.
High precision diagnostics on the existing two-cell 42-direction chart.
No emission of a complete large field word or proof of its physical admission.
"""
from collections import Counter
from fractions import Fraction as F
from itertools import product
from pathlib import Path
import sys

from mpmath import mp

here = Path(__file__).resolve().parent
sys.path.insert(0, str(here.parent / "2026-12-15"))
sys.path.insert(0, str(here.parents[2] / "d0_two_agent_pilot_2026-11-13/direct/round12"))
from check_single_sign_source import (base, chart, h, moments, rho, det_action,
                                      palette, load, need, report, ready)
from compile_source_selectors import P, K, ONE, ZERO, report_polynomial

X = list(product((-1, 1), repeat=2))
names = [u for u in product((0, 1), repeat=6) if sum(u) == 3]
mass = P**9


def real(k):
    def value(f):
        return mp.mpf(f.numerator) / f.denominator
    # Coefficients of the exact availability can exceed 10^700.
    # Preserve absolute accuracy when the conjugate is large.
    bits = max(abs(q.numerator).bit_length() for q in (k.a, k.b))
    with mp.extraprec(bits+20):
        ans = value(k.a)+value(k.b)*(mp.sqrt(5)-1)/2
    return +ans


def benchmark():
    data = load(12, "SELECTOR_COMPILATION")["original_report_coefficients"]
    palette(data)  # 2048 columns, counts and all signed mask combinations
    poly = report_polynomial(-1)
    for ij, q in poly.items():
        u, v = data["-1"][",".join(map(str, ij))]
        need(q == K(F(u), F(v)), "polynomial from original program")
    f, m = poly[1, 0], poly[0, 1]
    need(f.sign() > 0 and m.sign() < 0, "orientation")
    # Fairness is charged. Only a pair with two different outcomes is useful.
    alpha = (1-(1-2*P**3)**8)**94
    t = [P**2 + 4*P**6*alpha*(s*f+b*m) for s, b in X]
    need(all((a-K(F(1, 3))).sign() > 0 and (K(F(1, 2))-a).sign() > 0
             for a in t), "truth inside cube")
    # Independently sum the actual 16 raw mask branches, READY and fallback.
    for (s, b), target in zip(X, t):
        total = ZERO
        for bits in product((0, 1), repeat=4):
            i, j, k, l = bits
            signs = [s, 1, b]+[1]*7
            for a, indices in [(i, [0, 1, 2, 3]), (k, [1, 3])]:
                if a:
                    for pos in indices:
                        signs[pos] *= -1
            value = ZERO
            for (u, v), a in poly.items():
                for sig in signs[:u]+signs[2:2+v]:
                    a *= sig
                value += a
            total += P**(4+sum(bits))*(K(i)+(1-2*i)*(i ^ j)*(k ^ l)*alpha*value)
        need(total == target, "RAW readiness and signed Boolean law")
    print("2048 A12 columns, exact benchmark from RAW masks, acceptance",
          mp.nstr(real(alpha), 13))
    return t, f, m, alpha


def address(name):
    if name not in names[:17]:
        return "unused", None
    j = names.index(name)
    if not j:
        return "data", None
    return ("trial" if (j-1) % 4 < 2 else "standard"), (j-1)//4


def truth(label, a, b):
    if label == "data":
        return a
    if label == "trial":
        return int(a == b)
    if label == "standard":
        return int(a != b)
    return 0


def branch(label, x, y):
    return sum(truth(label, a, b)*(x if a else 1-x)*(y if b else 1-y)
               for a, b in product((0, 1), repeat=2))


def raw(pi, m, w, t):
    # The 64 labels are summed BEFORE taking the log. No conditioning on use.
    total = 0
    for name in product((0, 1), repeat=6):
        label, i = address(name)
        if label == "data":
            val = sum(a*branch("data", b, w[k]) for k, (a, b)
                      in enumerate(zip(pi, m)))
        elif i is not None:
            val = branch(label, (m if label == "trial" else t)[i], w[i])
        else:
            val = 0
        total += P**(6+sum(name))*val
    return total


def compact(pi, m, w, t):
    return mass*(8+sum(a*b+2*(2*y-1)*(b-u)
                       for a, b, y, u in zip(pi, m, w, t)))


def exact_game(t):
    need(sum(P**(6+sum(u)) for u in product((0, 1), repeat=6)) == ONE, "no loss")
    need(Counter(address(u)[0] for u in product((0, 1), repeat=6)) ==
         Counter(data=1, trial=8, standard=8, unused=47), "actual selector")
    corners = list(product((0, 1), repeat=4))
    pi = [F(1, 10), F(2, 10), F(3, 10), F(4, 10)]
    w = [F(1, 2)-a/4 for a in pi]
    center = raw(pi, t, w, t)
    for m in corners:
        need(raw(pi, m, w, t) == center, "flat even under a joint reader move")
        need(raw(pi, t, m, t) == center, "flat even under a joint audit move")
    # Coefficient identities on all pure reader and audit policies, all
    # point masses of the data. Tensor-affinity extends them to their cubes.
    for m, a in product(corners, repeat=2):
        for i in range(4):
            v = [int(j == i) for j in range(4)]
            need(raw(pi=v, m=m, w=a, t=t) == compact(v, m, a, t),
                 "logical law on every column")
    blind = [P**2]*4
    best = [int((b-u).sign() > 0) for b, u in zip(blind, t)]
    norm = sum((b-u).absolute() for b, u in zip(blind, t))
    need((raw(pi, blind, best, t)-center-mass*norm).sign() >= 0 and norm.sign() > 0,
         "blind reader has a strict witness")
    # Arbitrary nonstationary apparatus, data move, compensating w move.
    alt = [F(3, 8), F(1, 8), F(2, 8), F(2, 8)]
    a = [F(2, 5), F(1, 2), F(3, 5), F(2, 3)]
    b = [y-(v-u)/4 for y, u, v in zip(a, pi, alt)]
    signal = sum((v-u)*d for v, u, d in zip(alt, pi, t))
    need(signal.sign() != 0, "nonzero benchmark signal")
    for m in [blind, t, [F(1, 3), F(1, 6), P, F(3, 7)]]:
        need(raw(alt, m, b, t)-raw(pi, m, a, t) == mass*signal, "exact lifted difference")
    # Actual 8x8 Jacobian by independent scalar replacements. No normalization
    # by a fitted slope. Each nonzero entry equals 4*p^9.
    for i in range(8):
        for j in range(8):
            def at(x, y):
                v = [0]*8
                v[i] += x
                v[j] += y
                return compact(pi, v[:4], v[4:], t)
            pair = at(1, 1)-at(0, 1)-at(1, 0)+at(0, 0)
            need(pair == (4*mass if i ^ j == 4 else ZERO), "mixed block")
    # Failure if the production arm is visible, or if an independent
    # reference is silently dropped. Its true coefficient is pi_i.
    need(pi[0] != 0 and -2*(2*w[0]-1) == pi[0], "reference derivative")
    need(2*(2*w[0]-1) != 0, "leaked mode breaks cancellation")
    print("1024 pure data/reader/auditor columns, Hessian rank 8, blind reader rejected")
    return center


def hidden_tick(center, t):
    # Three time slices. In slice 1 the two orthogonal branch vectors
    # have squared norms 1-q and q. Work in unnormalized coordinates
    # so all Gram calculations stay in Q(p). The first following wire
    # permutation preserves both labels. The 0 input continues through
    # that step and its last test, then all its outputs leave the cut.
    def spectrum(q, count_finished):
        gram = [1-q, q]
        norm = lambda v: sum(s*b*b for s, b in zip(gram, v))
        need(norm([1, 1]) == ONE, "complete split")
        leakage = [norm([0, int(not count_finished)])]
        columns = [[1, 0]] + ([[0, 1]] if count_finished else [])
        for u in columns:
            leakage.append(norm([0, u[1]])/norm(u))
        # The image in the last step is isometric and fully terminal.
        leakage.append(norm([1, 0])/norm([1, 0]))
        return leakage
    qs = [center, mass*(8+t[0]), mass*(8+t[1])]
    need(qs[1] != qs[2], "two different operational probabilities")
    for q in qs:
        f = spectrum(q, False)
        changed = spectrum(q, True)
        need(f == [q, ZERO, ONE] and changed == [ZERO, ZERO, ONE, ONE],
             "same data, different active cut")
        need(sum(changed)-sum(f) == 1-q, "arrival probe separates the cuts")
    print("one extra active tick: determinant source erased, trace change 1-q")


def activity():
    # A fresh v tested with G^2 or G^-2 has two strictly different laws.
    c0, c1 = P**2, P**2*(3-4*P**2)**2
    need((c1-c0).sign() > 0 and (ONE-c1).sign() > 0, "late bit matters")
    # The positive frame for one parity pair in the port cycle of ZC12c.
    # sin(2*theta) factored out of second coordinates, square=1-hh^2.
    hh = P**3
    w0 = ONE/(2*(1-hh**2))
    w1 = (1-2*hh**2)/(1-hh**2)
    points = [(ONE, ZERO), (hh, ONE), (2*hh**2-1, 2*hh)]
    need(w0.sign() > 0 and w1.sign() > 0, "positive probes")
    for i, j in product((0, 1), repeat=2):
        g = sum(w*x[i]*x[j] for w, x in zip((w0, w1, w0), points))
        need(i+j != 1 or g == ZERO, "off-diagonal frame")
        if i == j:
            need(g*(1-hh**2)**i == ONE, "frame on all directions")
    # A trace check must see an extra leakage, including on hidden columns.
    extra = sum(w*x[1]**2 for w, x in zip((w0, w1, w0), points))*(1-hh**2)*P**2
    need(extra == P**2, "hidden mass")


def full_fields(t, f, m, alpha):
    # Separate diagnostic: common two-cell chart, actual ten-sign marginals,
    # exact selector constants. No finite operator approximations are hidden.
    mp.dps = 630
    _, rx, ry = report(0, 0)
    f, m, a, p, c = map(real, [f, m, alpha, P, mass])
    need(abs(64*f-rx/ready) < mp.mpf("1e-100") and
         abs(64*m+ry/ready) < mp.mpf("1e-100"), "transfer of the two signs")
    need(0 < a < 1 and f > 0 > m, "high precision scale")
    t = list(map(real, t))
    scale, z, r = mp.mpf(2)**-1525, mp.mpf(2)**-20, 4
    g = 4*p**6*a*f*scale
    def law(nodes):
        ans = [0]*4
        for j in range(2):
            u, v, _ = moments(nodes, j)
            for k, (s, b) in enumerate(X):
                ans[k] += h**4*rho*(1+s*scale*u/rho)*(1+b*scale*v/rho)/4
        return ans
    def observed(pi, reader, audit):
        val = sum(pi[i]*reader[i] for i in range(4))
        for i in range(4):
            val += 2*(branch("trial", reader[i], audit[i]) +
                      branch("standard", t[i], audit[i]))
        return c*val
    point = [mp.mpf(i % 7-3)/10000 for i in range(42)]
    pi = law(chart.fields(point, h, base))
    w = [mp.mpf(".5")-u/4 for u in pi]
    center = observed(pi, t, w)
    gain = r*z*c*g/(1-z*center)
    step = mp.mpf("1e-30")
    worst = 0
    real_worst = 0
    # A common, deliberately much larger nondispersive thermal offset.
    heat = mp.mpf(1000)
    dt = mp.mpf("1e-40")
    def full_price(trial):
        val = observed(law(chart.fields(trial, h, base)), t, w)
        return heat-r*(mp.log(1-z*val)+mp.log(1-z))
    for i in range(42):
        v = point.copy()
        v[i] += 1j*step
        nodes = chart.fields(v, h, base)
        q = observed(law(nodes), t, w)
        # Imaginary part via atan, preserving the tiny 2^-1525 signal.
        val = r*mp.atan(z*mp.im(q)/(1-z*mp.re(q)))/(step*gain)
        ref = mp.im(det_action(nodes, 1, m/f))/step
        need(abs(ref) > mp.mpf("1e-60"), "active geometric component")
        worst = max(worst, abs(val/ref-1))
        plus, minus = point.copy(), point.copy()
        plus[i] += dt
        minus[i] -= dt
        slope = (full_price(plus)-full_price(minus))/(2*dt*gain)
        real_worst = max(real_worst, abs(slope/ref-1))
    need(worst < mp.mpf("1e-77"), "all 42 paid rows")
    need(real_worst < mp.mpf("1e-54"), "real log differences on every field row")
    print("real log secants at 630 digits, max relative error", mp.nstr(real_worst, 6))
    print("off-shell 16+24+2, gain", mp.nstr(gain, 10), "max relative error",
          mp.nstr(worst, 6))


if __name__ == "__main__":
    truth_table, c10, c01, success = benchmark()
    central = exact_game(truth_table)
    activity()
    hidden_tick(central, truth_table)
    full_fields(truth_table, c10, c01, success)
    print("ideal assessment, central probability", mp.nstr(real(central), 14),
          "GR_closed=false")
