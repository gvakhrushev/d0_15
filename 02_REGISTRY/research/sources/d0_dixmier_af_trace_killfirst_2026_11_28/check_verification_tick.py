"""Finite, adversarial controls for VERIFICATION_TICK_RU.md.

Conservation, support and thresholds use Q(phi), probabilities use complex
amplitudes. The optional --compare uses the interval code from #675.
"""
import argparse
import cmath
from fractions import Fraction as F
from itertools import product
import math
from pathlib import Path
import sys

if not __debug__:
    raise SystemExit("Run without -O or PYTHONOPTIMIZE.")

sys.path.insert(0, str(Path(__file__).resolve().parents[4] / "04_CERTIFICATES"))
from check_exchange_spectrum import model_bounds
from golden_arithmetic import add, mul, positive, powphi, scale, value

ZERO, ONE = (0, 0), (1, 0)
P, PHI = powphi(-1), powphi(1)
TOL = 2e-11


def sub(a, b):
    return add(a, scale(-1, b))


def near(x, y):
    assert abs(x-y) < TOL, (x, y)


def write_record(b, u, bit):
    rest = sub(b, u)
    if positive(scale(-1, rest)):
        return b, None
    return rest, (bit, u)


def checks_on_marks():
    for u, v in ((P, PHI), (PHI, P)):
        assert mul(u, v) == ONE
        for left, right in product(range(2), repeat=2):
            stock = scale(2, PHI)
            for line in (0, 1):
                # Both lines read the original signs, never each other's output.
                balance, mark = write_record(stock, u, int(left != right))
                assert mark[0] == (left != right)
                assert add(balance, mark[1]) == stock
                assert add(balance, v) != stock
            assert write_record(ZERO, u, left) == (ZERO, None)
        # Spectral projections (I+P)/2, (I-P)/2 for the autonomous swap.
        for j in range(33):
            phase = cmath.exp(-1j*math.pi*j/32)
            a, b = (1+phase)/2, (1-phase)/2
            near(abs(a)**2 + abs(b)**2, 1)
            near(abs(b)**2, math.sin(math.pi*j/64)**2)
            near(abs(a-b)**2/2, 0.5)
            assert (abs(b)**2 > 1-TOL) == (j == 32)
    print("Independent marks, rejected writes, swap and erroneous debit checked")


def battery(i, j):
    return add(scale(2, PHI), add(scale(i, P), scale(j, PHI)))


def read_probe(length, axis, u, wave, angle, w):
    """Rotate matching energy pairs, then actually write the final bit."""
    amplitudes = {(q, i, j): wave[q]/length
                  for q, i, j in product(range(2), range(length), range(length))}
    out = dict(amplitudes)
    c, s = math.cos(angle), math.sin(angle)
    for i, j in product(range(length), repeat=2):
        a, b = i+(axis == 0), j+(axis == 1)
        if max(a, b) >= length:
            continue
        low, high = (0, a, b), (1, i, j)
        assert battery(a, b) == add(battery(i, j), u)
        x, y = amplitudes[low], amplitudes[high]
        out[low] = c*x + s*w*y
        out[high] = c*y - s*w.conjugate()*x
    probs = [0., 0.]
    visited = set()
    for (q, i, j), amp in out.items():
        b = battery(i, j)
        after, mark = write_record(b, u, q)
        assert mark is not None and add(after, mark[1]) == b
        key = q, after, mark
        assert key not in visited
        visited.add(key)
        probs[mark[0]] += abs(amp)**2
    near(sum(probs), 1)
    return probs


def phase_check():
    results = {}
    for axis, u in enumerate((P, PHI)):
        z = cmath.exp(-2j*math.pi*value(u))
        w = (1-z).conjugate()/abs(1-z)
        visibility = abs(1-z)/2
        for length, k in product((1, 2, 3, 5, 9), range(9)):
            angle = k*math.pi/16

            def trial(a, b):
                n = math.hypot(abs(a), abs(b))
                return read_probe(length, axis, u, (a/n, b/n), angle, w)

            f0, f1 = trial(1, 0)[1], trial(0, 1)[0]
            adv = trial(1, 1)[0]-trial(1, z)[0]
            f = (f0+f1)/2
            near(f0, f1)
            near(f, (1-1/length)*math.sin(angle)**2)
            near(adv, visibility*(1-1/length)*math.sin(2*angle))
            assert adv <= 2*visibility*math.sqrt(max(0, f*(1-f))) + TOL
            assert adv <= visibility*math.cos(math.pi/(length+1))+TOL
            # Dephasing the probe removes every advantage.
            near(trial(1, 1)[0]+trial(1, -1)[0],
                 trial(1, z)[0]+trial(1, -z)[0])
            if axis == 0:
                results[length, k] = (f, adv)
            else:
                near(f, results[length, k][0])
                near(adv, results[length, k][1])
    print("Same receiver and stable output, two gaps,", len(results), "tests per law")


def asymmetric_control():
    """Different edge rotations and nonuniform populations for (60)-(61)."""
    count = 0
    for length, step in product(range(2, 13), range(1, 8)):
        probe = cmath.exp(-2j*math.pi*step/9)
        ref = [complex(k+1, (step*k) % 5) for k in range(length)]
        norm = math.sqrt(sum(abs(x)**2 for x in ref))
        ref = [x/norm for x in ref]

        def output(a, b):
            p0 = abs(a*ref[0])**2
            p1 = abs(b*ref[-1])**2
            for k in range(length-1):
                angle = math.pi*((step+2*k) % 11)/20
                c, s = math.cos(angle), math.sin(angle)
                y, z = a*ref[k+1], b*ref[k]
                p0 += abs(c*y+1j*s*z)**2
                p1 += abs(1j*s*y+c*z)**2
            near(p0+p1, abs(a)**2+abs(b)**2)
            return p0, p1

        f0, f1 = output(1, 0)[1], output(0, 1)[0]
        f = (f0+f1)/2
        adv = abs(output(1, 1)[0]-output(1, probe)[0])/2
        visibility = abs(1-probe)/2
        overlap = sum(abs(x*y) for x, y in zip(ref, ref[1:]))
        bound = math.sqrt(f0*(1-f1))+math.sqrt(f1*(1-f0))
        assert adv <= visibility*min(bound, overlap)+TOL
        assert bound <= 2*math.sqrt(f*(1-f))+TOL
        assert overlap <= math.cos(math.pi/(length+1))+TOL
        if abs(f0-f1) > TOL and adv > TOL:
            count += 1
    assert count > 0
    print("Asymmetric controls with nonzero contrast:", count)


def cyclic_check():
    # Fourier clock |j> and uniform reference on L levels spaced by 1/M.
    # In each total-energy block t the effects are the restricted Fourier
    # projectors. Probabilities below are summed *after* squaring per block.
    for m in range(2, 10):
        length = 3*m
        groups = {}
        for q, k in product(range(m), range(length)):
            groups.setdefault(q+k, []).append(q)
        probs = []
        for a in range(m):
            prob = sum(abs(sum(cmath.exp(2j*math.pi*a*q/m) for q in group))**2
                       for group in groups.values())/(m*m*length)
            probs.append(prob)
        near(sum(probs), 1)
        assert probs[0] > .5
        for r in range(1, m):
            harmonic = sum(z*cmath.exp(2j*math.pi*r*a/m)
                           for a, z in enumerate(probs))
            assert harmonic.real >= 2*probs[0]-1-TOL
        # Off-resonance control. Exact G supports cannot match any
        # non-integer clock harmonic, hence the same compression is uniform.
        support = [battery(i, j) for i, j in product(range(4), repeat=2)]
        totals = [add(e, (F(q, m), 0)) for e in support for q in range(m)]
        assert len(set(totals)) == len(totals)
        for r, e, other in product(range(1, m), support, support):
            nu = sub(e, other)
            assert nu[1] or (nu[0]-F(r, m)) % 1 != 0
        # The identity behind (65), including a near-resonant denominator.
        for r, delta in product(range(1, m), (1e-4, value(P), 0.25)):
            nu = r/m+delta
            z = cmath.exp(2j*math.pi*(nu-r/m))
            total = sum(z**k for k in range(m))
            near(total*(1-z), 1-cmath.exp(2j*math.pi*m*nu))
    print("Cyclic clocks M=2..9, resonant and nonresonant supports checked")


def threshold(cost, pair):
    # Actual first admitting stock on the integer grid, no division by price.
    n, stock = 0, ZERO
    while positive(sub(cost, stock)):
        stock = add(stock, pair)
        n += 1
    return n


def refusal_check():
    observed = {}
    for u, v in ((P, PHI), (PHI, P)):
        pair = scale(2, v)
        unit_ratio = scale(F(1, 2), mul(u, u))
        assert mul(pair, unit_ratio) == u
        for n in (1, 2, 3, 7, 20):
            answers = set()
            for j in range(65):
                service = scale(F(j, 32), pair)
                start = threshold(add(scale(n, u), service), pair)
                rest = threshold(service, pair)
                answers.add((start, rest))
                diff = sub(scale(start-rest, ONE), scale(n, unit_ratio))
                assert positive(sub(ONE, diff)) and positive(add(ONE, diff))
            observed[u, n] = answers
    assert (2, 1) in observed[P, 1] & observed[PHI, 1]
    assert {t-r for t, r in observed[P, 2]} == {0, 1}
    assert {t-r for t, r in observed[PHI, 2]} == {2, 3}
    for start in (0, 1):
        for n in range(1, 40):
            h = (F(1, 2), F(0))
            debit = sum(1+(start+j) % 2 for j in range(n))
            assert debit == F(3*n, 2)+h[(start+n) % 2]-h[start]
    print("One-write ambiguity, two-write separation and phase endpoints checked")


def exchange_check(interval):
    # Reuse the exact outward bounds of #675. No calibration in model_bounds.
    lo, hi = model_bounds()
    if interval is None:
        return
    center, std, width = interval
    if not (std > 0 and width > 0 and center > std*width):
        raise ValueError("Need a positive interval.")
    lower = (center-width*std)**2/hi
    upper = (center+width*std)**2/lo
    for divisor in (1, 2):
        left, right = divisor*lower, divisor*upper
        print("Step Delta /", divisor, "outward bounds, in thousandths:",
              math.floor(1000*left), math.ceil(1000*right))
        if math.ceil(left) > math.floor(right):
            print("No integer resonance in the supplied interval.")
        else:
            print("Interval does not exclude every integer resonance.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--compare", type=F, nargs=3,
                        metavar=("INVERSE_ALPHA", "STD", "WIDTH"))
    args = parser.parse_args()
    checks_on_marks()
    phase_check()
    asymmetric_control()
    cyclic_check()
    refusal_check()
    exchange_check(args.compare)
