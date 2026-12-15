"""Two private masks on one A12 report. No P0, fitted reference, or sign oracle.

The exact claim uses the A17/A26 ideal READY and postprocessor law, with
retained independent RAW mask pairs. Only the two sign marginals use A27
and its product-source contract. The off-shell test transfers this law to
the existing two-cell chart. It does not execute the A25 native word,
establish admission of the altered bank, or transfer a full physical price.
"""
from collections import Counter
from fractions import Fraction
from itertools import product
import json

from mpmath import mp

from check_exchange_controls import pilot
from check_masked_full42 import (I, base, chart, eta, h, kappa, moments, need,
                                 p, ready, report, rho, tr)


def load(n, name):
    return json.loads((pilot / f"direct/round{n}/{name}.json").read_text(encoding="utf-8"))


def number(q):
    return mp.mpf(q.numerator)/q.denominator


def profile(plan):
    """The original sign wires are controls of the postprocessor only."""
    sign = plan["sign_wires_S1_S2_T1_to_T8"]
    need(len(set(sign)) == 10 and plan["postprocessor_map"][:11] ==
         sign+[plan["incoming_sigma_wire"]], "same A17 sign order and sigma")
    buffers = Counter((b["walk"], b["kind"]) for b in plan["source_buffers"])
    need(sum(buffers.values()) == 180+16+16, "one report arena")
    for i, walk in enumerate(plan["walks"]):
        label = walk["label"]
        need(walk["root"] == ("H_f" if i < 2 else "H_q")+"_before_inverse_PF",
             "two geometry and eight matter signs")
        need((buffers[label, "Choi"], buffers[label, "CAR_DATA"], buffers[label, "CAR_RIGHT"])
             == ((82, 0, 0) if i < 2 else (2, 2, 2)), "distinct source buffers")
    summary = load(12, "SELECTOR_COMPILATION")
    rates = summary["ready_probabilities"]
    m = summary["selector_fair_qubits_per_report"]
    t = summary["padded_interpreter_slots_per_ten_sign_report"]
    need((m, t, m+t+11) == (10248262, 1054, plan["READY_total_flags"])
         and rates["postprocessor"] == "1", "A26 readiness inputs")
    alpha = (1-(1-2*p**3)**28)**m
    for kind, count in (("internal_slot", t), ("top_slot", 10)):
        alpha *= (1-(1-number(Fraction(rates[kind])))**7)**count
    lo, hi = load(26, "FULL_READY_GAIN_CHECK")["alpha_interval"][1:-1].split(",")
    need(mp.mpf(lo) <= alpha <= mp.mpf(hi), "one A26 alpha")
    return alpha, summary["original_report_coefficients"]


def signed(mask, i):
    return 2*((mask >> i) & 1)-1


def flip(mask, a, b):
    # Six chronological CX on the existing sign wires. Neither control
    # is an extracted fair bit. Even inactive pairs execute all calls.
    for control, target in ((a, 0), (a, 1), (a, 2), (a, 3), (b, 1), (b, 3)):
        mask ^= control << target
    return mask


def keep(a, ap, b, bp, flag, out):
    return a ^ ((a ^ ap) & (b ^ bp) & flag & out)


def gray():
    # Exponent 512 on acceptance; 8 compensates for six control wires.
    target = [keep(*w) for w in product(range(2), repeat=6)]
    order = [j ^ (j >> 1) for j in range(64)]
    powers = [8*sum(t*(-1)**bin(g & j).count("1") for j, t in enumerate(target))
              for g in order]
    for j, t in enumerate(target):
        parity = angle = 0
        for g, nxt, n in zip(order, order[1:]+[0], powers):
            change = g ^ nxt
            need(change > 0 and change & (change-1) == 0, "one CX")
            angle += (-1)**parity*n
            parity ^= int(bool(change & j))
        need(parity == 0 and angle == 512*t, "literal operator on both port columns")
    need((sum(map(abs, powers)), len(order), 4*sum(n < 0 for n in powers))
         == (960, 64, 36), "forward G, CX, SourceI before routing and port conversion")
    need(Counter(powers) == {0: 47, -32: 8, 32: 7, 256: 1, -224: 1},
         "zero powers have no phase charge, every CX still runs")
    for a, ap, b, bp, flag in product(range(2), repeat=5):
        good = (a ^ ap) & (b ^ bp) & flag
        need(keep(a, ap, b, bp, flag, 0) == a and
             keep(a, ap, b, bp, flag, 1)-a == good*(1-2*a),
             "all inactive rows return A, including failed READY")


def palette(coeff):
    """Exact pairs denote D*(constant, p coefficient). D=2^94."""
    data = load(12, "TEN_SIGN_REPORT_PALETTE")
    D = int(data["common_D_integer"])
    need(D == 2**94 and data["golden_coins_n"] == 6, "A12 normalization")

    def decode(pair):
        z = [Fraction(i)*D for i in pair]
        need(all(t.denominator == 1 for t in z), "exact common denominator")
        return tuple(map(int, z))

    tables = {}
    for (sigma, mask), part in zip(data["palette_keys"], data["partitions"]):
        beta, reject = map(decode, part["weights"])
        need(tuple(u+v for u, v in zip(beta, reject)) == (D, 0), "all labels")
        # Reconstruct the actual Golden-prefix counts; p^6=5-8p.
        for count, expected in zip(part["counts_ready_then_abort"], (beta, reject, (0, 0))):
            u, v = map(int, count)
            need(min(u, v) >= 0 and (5*u-8*v, 13*v-8*u) == expected, "Golden counts")
        tables[sigma, mask] = beta
    need(len(tables) == 2048, "both A12 tables")
    # Every retained pair, not only 01 and 10. In the four participating
    # columns the baseline bit contributes twice. In the other twelve,
    # even a successful report has no effect. Repeat for a failed flag.
    weights = {}
    for flag in (0, 1):
        weights[flag] = Counter()
        baseline = 0
        for a, ap, b, bp in product(range(2), repeat=4):
            mass = p**(4+a+ap+b+bp)
            baseline += mass*keep(a, ap, b, bp, flag, 0)
            weights[flag][a, b] += keep(a, ap, b, bp, flag, 1)-keep(a, ap, b, bp, flag, 0)
        need(abs(baseline-p**2) < mp.mpf("1e-100"), "unconditional raw fallback")
        need(all(weights[flag][a, b] == flag*(1-2*a)
                 for a, b in product(range(2), repeat=2)), "only equal-weight columns survive")
    for sigma in (-1, 1):
        f, q = (decode(coeff[str(sigma)][k]) for k in ("1,0", "0,1"))
        for mask in range(1024):
            for k in (0, 1):
                total = sum(weights[1][a, b]*tables[sigma, flip(mask, a, b)][k]
                            for a, b in product(range(2), repeat=2))
                need(total == 4*(f[k]*signed(mask, 0)+q[k]*signed(mask, 2)),
                     "pointwise two-mask cancellation, no input independence")
    # A alone would preserve higher terms. The B mask is necessary.
    need(any(2*(tables[-1, m][0]-tables[-1, flip(m, 1, 0)][0]) !=
             sum((1-2*a)*tables[-1, flip(m, a, b)][0]
                 for a, b in product(range(2), repeat=2)) for m in range(1024)),
         "one-mask negative control")
    return {tuple(map(int, key.split(","))): (u+p*v)/D
            for key, pair in coeff["-1"].items() for u, v in [decode(pair)]}


def det_action(nodes, fcoef, qcoef):
    # Independent full exterior trace via the derivative of det(I+P).
    answer = 0
    for j in range(2):
        e, U, V = nodes[j]["e"], nodes[j]["U"], nodes[j+1]["U"]
        u = eta*(e.T**-1)
        f = 0
        for r, s in chart.PAIRS:
            face = U[r]*(V[s] if r == 0 else U[s])*(U[r]**-1)*(U[s]**-1)
            N = (u[:, r]*u[:, s].T-u[:, s]*u[:, r].T)*eta
            f -= mp.det(I+face)*tr((I+face)**-1*N*face)/(8*h*h)
        D = nodes[j]["v"]
        m = D*(e**-1)*eta*(e.T**-1)*D.T
        answer += h**4*(fcoef*f+qcoef*(m[0, 0]+m[1, 1]))
    return answer


def fields(alpha, coeff):
    # The ten independent A27 walks use ONE common set of input fields.
    # Their conditional high moments only serve to exercise all 27 terms.
    fcoef, qcoef = coeff[1, 0], coeff[0, 1]
    _, rx, ry = report(0, 0)
    need(abs(fcoef-rx/(64*ready)) < mp.mpf("1e-100") and
         abs(qcoef+ry/(64*ready)) < mp.mpf("1e-100"), "A27 orientation sigma=-1")
    need(fcoef > 0 > qcoef and len(coeff) == 27, "nonzero response")
    scale = mp.mpf(2)**-1525
    gain = 4*kappa*p**6*alpha*scale

    def branch(F, Q):
        avg = 0
        for a, b in product(range(2), repeat=2):
            mask = flip(0, a, b)
            def prefix(start, n):
                return (-1)**bin((mask >> start) & ((1 << n)-1)).count("1")
            beta = sum(c*F**i*Q**j*prefix(0, i)*prefix(2, j)
                       for (i, j), c in coeff.items())
            avg += (1-2*a)*beta
        return avg

    need(abs(branch(mp.mpf(".4"), mp.mpf("-.7"))-4*(fcoef*mp.mpf(".4")-
             qcoef*mp.mpf(".7"))) < mp.mpf("1e-100"), "finite off-center polarization")
    point = [mp.mpf(i % 7-3)/10000 for i in range(42)]
    step = mp.mpf("1e-30")
    largest = 0
    for i in range(42):
        trial = point.copy()
        trial[i] += 1j*step
        nodes = chart.fields(trial, h, base)
        full = 0
        for j in range(2):
            f, q, _ = moments(nodes, j)
            # Each live 01/10 mask combination has probability p^6.
            # The other rows and READY failures return raw A unchanged.
            full += h**4*rho*kappa*(p**2+p**6*alpha*branch(scale*f/rho, scale*q/rho))
        observed = mp.im(full)/step/gain
        target = mp.im(det_action(nodes, fcoef, qcoef))/step
        need(abs(target) > mp.mpf("1e-60"), "active off-shell row")
        largest = max(largest, abs(observed/target-1))
    need(largest < mp.mpf("1e-80"), "independent 16+24+2 field equations")
    print("gain", mp.nstr(gain, 10), "max relative derivative error", mp.nstr(largest, 6))


if __name__ == "__main__":
    gray()
    readiness, table = profile(load(17, "GLOBAL_REPORT_PLAN"))
    fields(readiness, palette(table))
    print("2048 exact A12 columns, one ideal report, two RAW pairs, 42 field rows. GR_closed=false")
