"""ZV. Blind response, two KR5 copies, and early/late sharp cuts.

The gate and positive mass calculations use Z[sqrt(p)] and Z[p].
Logarithms and the numerical illustration of a bad terminal price use Decimal.
"""
from functools import lru_cache
from itertools import product
from pathlib import Path
import sys

from check_local_work import B as birth, S, compile_word, f, swap, one as amp_one
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "2026-12-16"))
import check_dark_frame as old
from check_dark_frame import (D, E, P, R, Z, close, credit, dec, label, logphi,
                              need, one, p, tau, zero)

C, F = 32, 64


def routed(z):
    return [('CX', g[1:]) for g in swap(E, z)] + [
        ('S', E), ('S', E)] + [('CX', g[1:]) for g in swap(E, z)]


tail = [('born', C), ('born', F)] + routed(C) + routed(F) + [
    ('G', C), ('G', F), ('CX', (R, C)), ('CX', (R, F))]
word = old.word + tail
N = len(word)
base = sum(1 + (op in ('born', 'G')) for op, _ in word)
w = (one-tau)*(one-tau)
den = one-w


def native():
    # r occupies the live port in this independent 8-column check.
    gates = [birth, birth]
    for wire in (8, 16):
        route = swap(4, wire)
        gates += route + [S, S] + route
    gates += [('G', 8), ('G', 16), ('C', 4, 8), ('C', 4, 16)]
    op = f.serial(compile_word(gates, 8))
    need(op == f.plain([{i if i < 4 else i+24: amp_one} for i in range(8)], 32),
         "two copied bits, untouched Spin")
    need(len(gates) == len(tail) == 22, "paid commands")
    for s in range(2):
        before = old.run((0, s), old.word)
        after = old.run((0, s), word)
        expected = {(x | (C+F if x & R else 0), t): a for (x, t), a in before.items()}
        need(after == expected, "on the old five-wire example")
    # Omitting the central sign leaves Gv with both outputs occupied.
    need(len(old.run((0, 0), [('born', C), ('G', C)])) == 2, "wrong sign caught")


def exact_bounds():
    # All constants are rational enclosures in the distinguished embedding.
    need(Z(618) < Z(1000)*p < Z(619), "golden interval")
    need(Z(381) < Z(1000)*P[2], "one-copy lower success")
    need(Z(10**6)*(one+P[2]) < Z(1176**2), "cap")
    need(381*708 + 619*1176 < 10**6, "one-copy deficit")
    need(Z(100)*w < Z(28) and one-tau == P[2]+P[4], "agreement")
    need(Z(100)*(one-w*p) < Z(115)*den, "upper terminal bound")
    need(Z(100)*(one+P[2]*P[12]) < Z(73)*(one+P[2]), "initial alpha=0 cap")
    need(73*115**2 < 100**3, "no initial reserve")
    # Recursion of the isolated bit, tested through 32 choices.
    good, err = one, zero
    for _ in range(32):
        good, err = P[2]*good+p*err, p*good+P[2]*err
        need(good+err == one and not good < P[2], "isolated bit cannot suffice")


def edges(i):
    j, x, d = i
    if j > N or (j == N and x & R):
        return []
    op, bit = word[j] if j < N else old.last
    if op in ('born', 'G'):
        return ([(n, (j+1, x, 1-d)) for n in ((2,) if d else (3, 4))]
                + [(n, (j+1, x ^ bit, d)) for n in (2, 3)])
    y = old.cx(x, bit) if op == 'CX' else x
    return [(n, (j+1, y, d)) for n in (1, 2)]


def errors(x):
    return (int(bool(x & R) != bool(x & C)), int(bool(x & R) != bool(x & F)))


# Coordinates in the formal basis (1, sqrt(1-q), sqrt(q)) multiplied by 1-w.
unit = (den, zero, zero)


@lru_cache(None)
def h(i):
    out = edges(i)
    if not out:
        b = label(i[1])
        if b >= 2:
            return unit
        bad = any(errors(i[1]))
        coeff = [one if bad else zero, zero, zero]
        coeff[1+b] = zero-w if bad else den
        return tuple(coeff)
    need(sum((P[n] for n, _ in out), zero) == one, "KR5 mass")
    return tuple(sum((P[n]*h(t)[k] for n, t in out), zero) for k in range(3))


def paths():
    for x, d in product(range(C), range(2)):
        need(h((old.N, x, d)) == unit, "each incoming column independent of q")
    layer = {(0, 0, 0): 0}
    leaves = {}
    witness_tags = set()
    for j in range(N+2):
        after = {}
        for i, length in layer.items():
            _, x, d = i
            if j <= old.N:
                need(h(i) == unit, "whole old prefix unchanged")
            if j == old.N and label(x) == 1:
                witness_tags.add(d)
            if j == N or (j < N and word[j][0] == 'born'):
                width = sum(op == 'born' for op, _ in word[:j])
                need(d == (width + bin(x).count("1")) % 2, "address parity")
            if not edges(i):
                need(length-3*d >= base-2+int(not x & R), "lower bound")
                key = label(x), errors(x), d
                leaves[key] = min(length, leaves.get(key, length))
            for n, t in edges(i):
                after[t] = min(after.get(t, length+n), length+n)
        layer = after
    need(witness_tags == {0, 1}, "both old 10 tags")
    need(len(leaves) == 32, "all errors and both old 11 classes retained")
    need(leaves[1, (0, 0), 1] == base+1, "10 attains LB52")
    return leaves


def cylinder(q):
    # Counts of leaves at the common cost cut K or K+1, in Z[p].
    # Each command in the old program contributes at most one factor 3
    # to the operator norm under the complex embedding.
    n = sum(op in ('G', 'born') for op, _ in old.word)
    k = 3*n+3
    need(Z(9) < (one+p)*(one+p)*(one+p)*(one+p)*(one+p), "conjugate growth")
    def counts(t):
        target = t
        for _ in range(k):
            t *= one+p
        need(t.a > 0 and t.b > 0, "positive counts")
        factor = one
        for _ in range(k):
            factor *= p
        need(factor*t == target, "exact probability")
        return t
    yes, no = counts(q), counts(one-q)
    fib = (1, 0)
    for _ in range(k):
        fib = (sum(fib), fib[0])
    need(yes+no == counts(one) == Z(*fib), "partition of the reference")
    norm = q.a*q.a - q.a*q.b - q.b*q.b
    need(abs(norm) > 1, "no exact independent conditional sampler")
    print("Reference K", k, "10 counts", (yes.a, yes.b), "norm", norm)


def same_schedule():
    # Two real LB46 prefix words. Change two signs in each bank.
    # I uses two CX, Z uses two SourceI. All toggles are on the live port.
    noop = [('CX', (E, old.W))]*2
    def matched(flip):
        mark = old.ZE if flip else noop
        a = mark + old.A[:2] + mark + old.A[2:]
        body = old.word[len(old.prefix):]
        off = next(i for i in range(len(body)) if body[i:i+len(old.BACK)] == old.BACK)
        back = old.ZE + a + old.ZE
        return old.prefix[:2] + a + body[:off] + back + body[off+len(old.BACK):] + tail

    def execute(gates):
        prob = zero
        for (x, spin), (a, b) in old.run((0, 0), gates).items():
            need(spin == 0 and not any(errors(x)) and label(x) < 2, "valid ledger")
            if label(x) == 1:
                prob += a*a+p*b*b
        # Independently recompute the minimum for all positive branches.
        rows = {(0, 0): 0}
        for op, mask in gates:
            out = {}
            for (x, d), length in rows.items():
                if op in ('born', 'G'):
                    steps = ((x, 1-d, 3-d), (x ^ mask, d, 2))
                else:
                    steps = ((old.cx(x, mask) if op == "CX" else x, d, 1),)
                for y, t, k in steps:
                    out[y, t] = min(length+k, out.get((y, t), length+k))
            rows = out
        best = min(l - 3*d for (x, d), l in rows.items()
                   if label(x) == 1 and not any(errors(x)))
        need(best == base+8-2 and min(l-3*d for (_, d), l in rows.items()) == best,
             "same paid lower bound attained on 10")
        return prob

    left, right = matched(False), matched(True)
    need(len(left) == len(right) == N+8, "common clock")
    lo, hi = execute(left), execute(right)
    need(lo == old.coherent() and hi == P[2]+P[5] and lo < hi, "actual q pair")
    d = hi-lo
    tariffs = (hi, lo, lo-P[6]*d, lo+d*d*d)
    need(P[2] < tariffs[2] < lo == tariffs[1] < tariffs[3] < hi and
         Z(2)*hi < one, "exact paid reversal, flat, and cubic")
    for t in tariffs:
        need(P[2] < t and Z(2)*t < one, "all rates stay in the collar")
    print("KI11 actual pair", len(left), "commands up to readout")
    print("q endpoints", dec(lo), dec(hi))
    print("right ledger shares", *(dec(t) for t in tariffs))
    return lo, hi


def hostile():
    # Three exact tariffs with one center, tested through their ledger shares.
    center = (dec(P[2]) + D("0.5"))/2
    for step in (D("0.01"), D("0.00001")):
        slopes = []
        for sign in (-1, 0, 1):
            values = []
            for t in (-step, step):
                q, r = center+t, center+sign*t
                x, y = (1-r).sqrt(), r.sqrt()
                a, b = (1-q).sqrt(), q.sqrt()
                close(x*x+y*y, D(1))
                loss = 1 - x*a - y*b
                close(2*loss, (x-a)**2+(y-b)**2)
                if sign != 1:
                    need(0 < loss < 4*step*step, "first order blind spot")
                    need(max(q-r, r-q) >= step, "conditional share violation")
                else:
                    close(loss, D(0))
                values.append(y.ln()/logphi)
            slopes.append((values[1]-values[0])/(2*step))
        need(slopes[0] < 0 == slopes[1] < slopes[2], "reversal and false zero")
        close(slopes[0], -slopes[2])


def numeric(q, leaves):
    vec = D(1), (1-q).sqrt(), q.sqrt()
    shift = {}
    for i in range(2):
        x = vec[i+1]
        bad = (1-dec(w)*x)/(1-dec(w))
        need(1 < bad < D("1.15"), "small compensation")
        shift[i] = -2*x.ln()/logphi
        close(dec(w)*x + (1-dec(w))*bad, D(1))
    close(sum(x*x for x in vec[1:]), D(1))
    need((1-q)**2 + q*q < 1, "Hilbert contraction fails")
    prices = []
    for (b, err, d), length in leaves.items():
        x = vec[b+1] if b < 2 else D(1)
        if any(err):
            x = (1-dec(w)*x)/(1-dec(w))
        j = N + int(b == 0)
        for alpha in (0, 1):
            info = credit(j, d, alpha)
            need(info-2*x.ln()/logphi > 0, "nonnegative credit with c=0")
            prices.append((length-info+x.ln()/logphi, b, err, d, alpha))
    price, b, err, d, alpha = min(prices)
    need((b, err, d, alpha) == (1, (0, 0), 1, 1), "verified winner")
    close(price, base+1-credit(N, 1, 1)+q.ln()/(2*logphi))
    z = D(2)**-20
    # Determinants of the two active leakage operators per Spin coordinate.
    late, early = (1-z*q)*(1-z), (1-z)**2
    need(early < late, "early cut loses all q dependence")
    # Split the compensation on the two
    # equally likely single errors. Check the row, not physical admissibility.
    x = vec[2]
    h0 = (1-dec(w)*x)/(1-dec(w))
    cheap = x/2
    other = 2*h0-cheap
    close((cheap+other)/2, h0)
    need((h0-cheap)/cheap > 1/x-1, "dark winner responds to restoration")
    return price, late, early


if __name__ == "__main__":
    native()
    exact_bounds()
    table = paths()
    lo, hi = same_schedule()
    cylinder(lo)
    hostile()
    q0, q1 = dec(lo), dec(hi)
    m0, l0, e0 = numeric(q0, table)
    m1, l1, e1 = numeric(q1, table)
    numeric(D("0.5"), table)
    close(m1-m0, (q1/q0).ln()/(2*logphi))
    need(m1 > m0 and l1 < l0 and e0 == e1, "two distinct cut responses")
    print("ZV: 22 paid steps, 64 old columns, 32 terminal classes.")
    print("Path price gap", m1-m0, "late determinant gap", l1-l0, "early", e1-e0)
