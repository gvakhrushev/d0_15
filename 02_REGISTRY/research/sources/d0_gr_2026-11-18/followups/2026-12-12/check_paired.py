#!/usr/bin/env python3
"""Paired physical A91 comparison, no assumption of a Book03 subtraction.
Read-only. Rational interval bounds, exact native macro and permutation checks.
"""
from collections import Counter
from fractions import Fraction as F
from itertools import product
from math import factorial, isqrt
import json

import check_minimum as prior

check, native = prior.check, prior.native
check(prior.blob(prior.HERE / "check_minimum.py") ==
      "7b78a76a007a95cc7ded6f2c3b9e64283b011cd8", "minimum replay changed")
N = 36
BASE = "31eca1e2ed8bc5247bc52f3898330babf31e19b9"
PILOT = "e9cb61f5be6c67919282c2392d57d5ca57f393dc"
# MSB to LSB controls: raw high, raw middle, x, y, t.
TARGET = 0b10111
K = 5
PULSES = 2


def marker():
    # Chronological G/CX/paired SourceI. Each walk starts and ends at mask 0.
    seq = []
    for mask in range(1 << K):
        path = [1 << j for j in range(K) if mask & (1 << j)]
        neg = prior.chi(mask, TARGET) < 0
        z = ["Z"] if neg else []
        seq += path + z + ["G"] * PULSES + z + path[::-1]
    return seq


def native_marker(seq):
    # Check the physical SourceI pair and gate conventions on the exact field.
    from sympy.polys.matrices import DomainMatrix as DM
    fk = native.GOLDEN_FIELD
    a, p = fk.from_sympy(native.A), fk.from_sympy(native.P)
    src = native.Gate("SourceI", (1, 2, 3))
    g = native.Gate("G", (1,))
    cx = native.Gate("CX", (0, 1))
    layout = native.Execution(4, (), (), (src, src, g, cx), native.G_CX_SOURCE_I, 1, (2, 3))

    def matrix(gate):
        return DM.from_Matrix(native.gate_matrix(
            layout, gate, max_qubits=4, max_expanded_stages=4)).convert_to(fk)

    zmat = matrix(src).matmul(matrix(src)).to_dense().to_list()
    gmat = matrix(g).to_dense().to_list()
    cmat = matrix(cx).to_dense().to_list()
    for j in range(16):
        for i in range(16):
            check(zmat[i][j] == ((-1 if j & 4 else 1)*fk.one if i == j else fk.zero),
                  "SourceI pair on arbitrary Spin")
            check(gmat[i][j] == (a if i == j else (-p if j & 4 else p)
                                  if i == j ^ 4 else fk.zero), "native G")
            check(cmat[i][j] == (fk.one if i == (j ^ (4 if j & 8 else 0))
                                  else fk.zero), "native CX")
    # Full real action, phases retained. Spin factors out at each Z boundary.
    c, s = fk.one, fk.zero
    for _ in range((1 << K)*PULSES):
        c, s = a*c-p*s, p*c+a*s
    for control, bit in product(range(1 << K), range(2)):
        u, v = (fk.zero, fk.one) if bit else (fk.one, fk.zero)
        for op in seq:
            if op == "G":
                u, v = a*u-p*v, p*u+a*v
            elif op == "Z":
                v = -v
            elif control & op:
                u, v = v, u
        target = ((-s, c) if bit else (c, s)) if control == TARGET else (
            (fk.zero, fk.one) if bit else (fk.one, fk.zero))
        check((u, v) == target, "exact five-control column")
    cnt = Counter(seq)
    count = [cnt["G"], sum(cnt[1 << j] for j in range(K)), 2*cnt["Z"], 6]
    check(count == [64, 160, 64, 6], "resident and external routing")
    return count


def permutation(word, d, x, t):
    events = []
    for gate in word:
        if gate == "P":
            events.append((gate, d, x))
            x ^= d
        else:
            events.append((gate, x, t))
            t ^= x
    return (x, t), events


def tv(a, b):
    return sum(abs(a[u]-b[u]) for u in set(a) | set(b)) / 2


def check_switch():
    # Exact for the biased law at three rational nodes. All entries before
    # taking absolute values are polynomials of degree at most two.
    for delta in (F(0), F(1, 5), F(1)):
        w = [(1+delta)/2, (1-delta)/2]
        for d in (0, 1):
            histories = []
            for active, word in enumerate(("PPQQ", "PQPQ")):
                tables = [Counter() for _ in range(8)]
                marg = [Counter() for _ in range(7)]
                for x, y in product(range(2), repeat=2):
                    t = x ^ y
                    state, out = permutation(word, d, x, t)
                    check(state == (x, t ^ (active*d)), "switch truth table")
                    old, ret = permutation(word[::-1], d, *state)
                    check(old == (x, t), "inverse truth table")
                    weight = w[x]*w[y]
                    stages = out + ret
                    for i, stage in enumerate(sorted(stages, key=lambda a: a[0])):
                        tables[i][stage] += weight
                    bits = (state[0], y, state[1])
                    for j in range(1, 8):
                        marg[j-1][tuple(b for i, b in enumerate(bits) if j & (1 << i))] += weight
                    for g in range(4):
                        marked = (8*g+4*bits[0]+2*y+bits[2] == TARGET)
                        check(marked == bool(active and d and x and y and g == 2),
                              "every accepted and failed guard")
                histories.append((tables, marg))
            dif = [tv(a, b) for a, b in zip(histories[0][0], histories[1][0])]
            check(dif == [0]*4+[delta*d]*4, "every P/Q visit including reverse")
            dif = [tv(a, b) for a, b in zip(histories[0][1], histories[1][1])]
            check(dif[:3] == [0]*3 and dif[3:] == [d*delta**2, d*delta, d*delta, d],
                  "one-, two- and three-share witnesses")
    return {"guard_columns": 64, "P_TV": "0", "Q_TV_given_d": "delta*d",
            "share_TV_given_d1_X_Y_XY_T_XT_YT_XYT": ["0", "0", "0", "delta^2", "delta", "delta", "1"]}


# Outward-rounded intervals on an integer grid. No transcendental evaluations.
SCALE = 10**80


class I:
    def __init__(self, lo, hi=None):
        self.lo = F(int(F(lo)*SCALE // 1), SCALE)
        self.hi = F(-int(-F(lo if hi is None else hi)*SCALE // 1), SCALE)
        check(self.lo <= self.hi, "interval order")

    def __add__(self, other):
        b = interval(other)
        return I(self.lo+b.lo, self.hi+b.hi)

    __radd__ = __add__

    def __neg__(self):
        return I(-self.hi, -self.lo)

    def __sub__(self, other):
        return self + (-interval(other))

    def __rsub__(self, other):
        return -self + other

    def __mul__(self, other):
        b = interval(other)
        ends = [u*v for u in (self.lo, self.hi) for v in (b.lo, b.hi)]
        return I(min(ends), max(ends))

    __rmul__ = __mul__

    def __truediv__(self, other):
        b = interval(other)
        check(b.lo > 0, "positive divisor")
        return self*I(1/b.hi, 1/b.lo)

    def __pow__(self, n):
        out = I(1)
        for _ in range(n):
            out = out*self
        return out

    def sqrt(self):
        return I(F(isqrt(int(self.lo*SCALE**2)), SCALE),
                 F(isqrt(int(self.hi*SCALE**2))+1, SCALE))


def interval(x):
    return x if isinstance(x, I) else I(x)


def bounds(label, value, low, high):
    check(F(low) < value.lo <= value.hi < F(high), label)
    return [low, high]


def physical(seq, counts):
    a0 = (I(5).sqrt()-1)/2
    p, a = a0, a0.sqrt()
    z = F(1, 2**20)
    delta = p**(3*N)
    w = [(1+delta)/2, (1-delta)/2]
    v = [a, p]
    c, s = I(1), I(0)
    for _ in range((1 << K)*PULSES):
        c, s = a*c-p*s, p*c+a*s
    u0 = a*w[0]+p*w[1]
    u1 = (a*c+p*s)*w[0]+(p*c-a*s)*w[1]
    b = sum(w[x]*w[y]*v[x]*v[y]*v[x ^ y] for x, y in product(range(2), repeat=2))
    A, B = b*u0, w[1]**2*p*p*a*(u0-u1)
    check(0 < B.lo < B.hi < A.lo < A.hi < 1 and 0 < u1.lo < u1.hi < u0.lo,
          "uniform positive gain")
    # Independently sum every physical retained branch, including the inverse
    # permutation. No squaring before the passive amplitude sum.
    for yraw, active in product(range(8), range(2)):
        arm = ("PPQQ", "PQPQ")[active]
        total = I(0)
        for x, y, j in product(range(2), repeat=3):
            (xx, tt), _ = permutation(arm, yraw & 1, x, x ^ y)
            hit = (8*(yraw >> 1)+4*xx+2*y+tt == TARGET)
            (xr, tr), _ = permutation(arm[::-1], yraw & 1, xx, tt)
            probe = ((a*c+p*s, p*c-a*s) if hit else (a, p))[j]
            total += w[x]*w[y]*w[j]*v[xr]*v[y]*v[tr]*probe
        want = A-B*int(active and yraw == 5)
        check(max(total.lo, want.lo) <= min(total.hi, want.hi) and
              (total-want).hi-(total-want).lo < F(1, 10**60), "all branch contractions")
    # Three native input positions + A79, q-=p*x, q+=p*x*(1-x).
    x = 4*p**3
    qm, qp = p*x, p*x*(1-x)
    k2 = p**36
    def det(q):
        return 1-z+z*k2*(A-B*q)**2
    # log(1+t) between t/(1+t) and t.
    t = z*k2*((A-B*qp)**2-(A-B*qm)**2)/det(qm)
    gain_min = 2*z*k2*B*(A-B)
    # P visits agree. The two Q on each pass cost delta. The full
    # marker including the real swaps pays delta per stage + delta^2 on T.
    cost = (sum(counts)+4)*delta+seq.count(1)*delta**2
    h = F(4, 5)
    heat = F(132, 359)*F(4, 3)*2*(h/11)**64/factorial(64)/(1-h/(11*65))
    check(heat < F(1, 10**100), "G5 bound")
    low = (t/(1+t)).lo-2*cost.hi-2*heat
    high = t.hi+2*cost.hi+2*heat
    check(low > 0, "paired signal including G5 and unit-width local work")
    # Evidence that the threshold in this literal schedule is non-vacuous.
    check(2*cost.hi*10000 < low, "relative error")
    # Hostile single additional joint tariff directly before the marker.
    joint = w[1]**2*(qm-qp)
    check(joint.lo > F(1, 10) and high < joint.lo, "joint local limitation")
    return {"seeds_per_parity": N, "delta": bounds("delta", delta, "2.68e-23", "2.69e-23"),
            "A": bounds("A", A, "0.2434", "0.2435"),
            "B": bounds("B", B, "0.0346", "0.0347"),
            "min_gain_lower_bound": bounds("gain", gain_min, "4.13e-16", "4.14e-16"),
            "per_pair_unit_width_work_bound": bounds("work", cost, "8.00e-21", "8.02e-21"),
            "per_pair_abs_heat_upper": "1e-100",
            "difference_of_paired_J_plus_H_plus_local_work":
                bounds("comparison", I(low, high), "2.5390e-16", "2.5394e-16"),
            "joint_five_control_tariff_difference": bounds("joint", joint, "0.137", "0.139"),
            "extra_births": 3*N+4, "extra_square_stages": 4*11+3*N+2+8+sum(counts)}


def absolute():
    # Four sharp raw positions and a real reversible preparation. The switch
    # now belongs to W. Check the full dephasing channel on all matrix units.
    def perm(word, j):
        x, y, t, d = (j >> 2) & 1, (j >> 1) & 1, j & 1, j >> 3
        (x, t), _ = permutation(word, d, x, t)
        return 8*d+4*x+2*y+t

    for word in ("PPQQ", "PQPQ"):
        for i, j in product(range(16), repeat=2):
            u, v = perm(word, i), perm(word, j)
            check((i == j) == (u == v), "all four records required")
            check((perm(word[::-1], u), perm(word[::-1], v)) == (i, j), "inverse")
    check(perm("PQPQ", 0) % 8 != perm("PQPQ", 8) % 8 and
          perm("PPQQ", 0) % 8 == perm("PPQQ", 8) % 8, "missing D hostile test")
    check(prior.native_check(prior.DIRECT[0], False) == [8, 8, 8], "native 101")
    for e in (F(0), F(1, 7), F(1, 3), F(1)):
        w = [(1+e)/2, (1-e)/2]
        masses = []
        for word in ("PPQQ", "PQPQ"):
            m = Counter()
            for x, y, d in product((0, 1), repeat=3):
                h = 8*d+4*x+2*y+(x ^ y)
                m[perm(word, h)] += w[x]*w[y]*w[d]
            masses.append(m)
        check(sorted(masses[0].values()) == sorted(masses[1].values()), "spectrum")
        check([m[5]+m[13] for m in masses] == [w[1]*w[0], w[1]*w[0]**2],
              "actual absolute 101 probabilities")
        for bit in (1, 2, 4, 8):
            m0, m1 = [sum(wt for j, wt in m.items() if j & bit) for m in masses]
            check(abs(m0-m1) == (w[1]*e**2 if bit == 1 else 0), "raw marginals")
    n = 40
    p = (I(5).sqrt()-1)/2
    a = p.sqrt()
    e = p**(3*n)
    w0, w1 = (1+e)/2, (1-e)/2
    c, s = I(1), I(0)
    for _ in range(8):
        c, s = a*c-p*s, p*c+a*s
    u0 = a*w0+p*w1
    u1 = (a*c+p*s)*w0+(p*c-a*s)*w1
    q0, q1 = w1*w0, w1*w0**2
    z = F(1, 2**20)
    a0, a1 = u0-(u0-u1)*q0, u0-(u0-u1)*q1
    t = z*p**48*(a1**2-a0**2)/(1-z+z*p**48*a0**2)
    # 26 A79 stages on T (safe overestimate), two T controls, real PORT.
    cost = 34*e+28*e**2
    beta = F(4, 5)
    heat = F(132, 359)*F(4, 3)*2*(beta/11)**30/factorial(30)/(1-beta/(11*31))
    check(heat < F(1, 10**60), "absolute G5 heat")
    low = (t/(1+t)).lo-cost.hi-heat
    high = t.hi+cost.hi+heat
    check((cost.hi+heat)*10**6 < low, "one part per million")
    # 5 sharp zeros X,Y,T,D,probe. T preparation plus two parity keys
    # and D bank form W. Inverse of each 11-stage reset can use one G.
    return {"seeds_per_parity": n, "raw_dephasing_matrix_units": 256,
            "changed_if_D_omitted": True, "Q0": "w1*w0", "Q1": "w1*w0^2",
            "absolute_contrast_H_J_work_0_minus_1":
                bounds("absolute comparison", I(low, high), "3.32086e-18", "3.32089e-18"),
            "work_upper": bounds("absolute work", cost, "2.83e-24", "2.84e-24"),
            "heat_upper": "1e-60", "work_and_heat_relative_upper": "1e-6",
            "unit_width_local_work_only": True, "is_A90_geometry": False}


def main():
    seq = marker()
    counts = native_marker(seq)
    out = {"base": BASE, "pilot": PILOT, "switch": check_switch(),
           "marker_G_CX_SourceI_external_CX": counts,
           "fixture": physical(seq, counts), "absolute_fixture": absolute(), "absolute_Book03_action_selected": False,
           "paired_subtraction_compulsory": False, "GR_closed": False}
    print(json.dumps(out, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
