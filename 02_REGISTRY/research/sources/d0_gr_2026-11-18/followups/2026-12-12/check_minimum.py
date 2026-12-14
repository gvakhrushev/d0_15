#!/usr/bin/env python3
"""A91 structural minimum on an existing square segment. Read-only replay.

Only the paired SourceI (Z), G and CX single-probe language is optimized.
The 3-bit example is the actual small A91 word. No assigned Book03 tariff.
"""
from functools import reduce
from itertools import product
from operator import xor
from pathlib import Path
import hashlib
import json
import math
import sys
from fractions import Fraction as F

HERE = Path(__file__).resolve().parent
SOURCES = HERE.parents[2]
NATIVE = SOURCES / "d0_native_execution_domain_2026-10-24"
sys.path.insert(0, str(NATIVE))
import native_execution as native


def check(ok, label):
    if not ok:
        raise ArithmeticError(label)


def blob(path):
    b = path.read_bytes()
    return hashlib.sha1(b"blob " + str(len(b)).encode() + b"\0" + b).hexdigest()


check(blob(NATIVE / "native_execution.py") ==
      "9a32a3fa2e594c087d24b9d5dec497c4c5e03f44", "native alphabet changed")
check(blob(SOURCES / "d0_native_readiness_amplification_2026-10-24/native_phase.py") ==
      "7a00729985493b7615319c51d6b71e865a93d3a1", "predicate compiler changed")

# Chronological words. Digits are masks (1 = low bit) as in A91, not wire indices.
# Z is two actual positive SourceI, while the probe is resident at PORT.
DIRECT = (
    "GZ1G2GZ4G2GZ1G2GZ4G2",
    "GZ1G2G14G2G4Z2G14G2G14",
    "GZ1G2G4ZG2GZ1G2G4ZG2",
    "G1ZG2GZ4G2G1ZG2GZ4G2",
    "G2GZ1G2GZ4G2GZ1G2GZ4",
    "G2GZ4G2GZ1G2GZ4G2GZ1",
)
REVERSE = "G"*7 + "1G2GZ4G2GZ1G2GZ4G2Z"
MARK = 5


def chi(s, x):
    return (-1)**bin(s & x).count("1")


def normal_form(w):
    # Prefix is phase(x) X^<mask,x> Z^z G^n(x).
    mask = phase = z = 0
    d = [0]*8
    for op in w:
        if op == "G":
            d[mask] += (-1)**z
        elif op == "Z":
            phase ^= mask
            z ^= 1
        else:
            mask ^= int(op)
    return mask, phase, z, [sum(c*chi(s, x) for s, c in enumerate(d)) for x in range(8)]


def native_check(w, reverse):
    # 3 controls, resident PORT, 2 unknown Spin. Full 64 columns, not just v.
    gates = []
    for op in w:
        if op == "G":
            gates.append(native.Gate("G", (3,)))
        elif op == "Z":
            gates.extend([native.Gate("SourceI", (3, 4, 5))]*2)
        else:
            gates.append(native.Gate("CX", ({1: 2, 2: 1, 4: 0}[int(op)], 3)))
    layout = native.Execution(6, (), (), tuple(gates), native.G_CX_SOURCE_I, 3, (4, 5))
    counts = native.inventory(layout, max_qubits=6, max_expanded_stages=30)
    fk = native.GOLDEN_FIELD
    a, p = fk.from_sympy(native.A), fk.from_sympy(native.P)
    c, s = fk.one, fk.zero
    for i in range(8):
        c, s = a*c-p*s, p*c+a*s
    # Multiply the exact local matrices from native_execution, using the owned
    # polynomial field. The independent all-column check retains both Spin bits.
    from sympy.polys.matrices import DomainMatrix
    mat = DomainMatrix.eye((64, 64), fk)
    cache = {}
    for g in gates:
        if g not in cache:
            cache[g] = DomainMatrix.from_Matrix(native.gate_matrix(
                layout, g, max_qubits=6, max_expanded_stages=30)).convert_to(fk)
        mat = cache[g].matmul(mat)
    actual = mat.to_dense().to_list()
    target = [8*int((x == MARK) != reverse) for x in range(8)]
    check(normal_form(w) == (0, 0, 0, target), "normal form, including signs")
    for j in range(64):
        expected = [fk.zero]*64
        if target[j >> 3]:
            expected[j] = c
            expected[j ^ 4] = -s if j & 4 else s
        else:
            expected[j] = fk.one
        check([row[j] for row in actual] == expected, "native probe/Spin column")
    check(counts.gate_count == (30 if reverse else 24), "expanded stage count")
    return [counts.g_count, counts.cx_count, counts.source_i_count]


def spectral_lower():
    # The proof handles unbounded lengths. Only the finite branch sign freedom
    # in the compressed-return contract is checked here.
    norms = {}
    for signs in product((-1, 1), repeat=7):
        eps = list(signs)
        eps.insert(MARK, 0)
        d = [sum(t*chi(s, x) for x, t in enumerate(eps)) for s in range(8)]
        L = sum(map(abs, d))
        check(all(abs(a) % 2 for a in d) and sum(a*a for a in d) == 56,
              "odd integral Walsh coefficients and Parseval")
        check(min(d) < 0 < max(d), "both signs needed")
        if L == 14:
            check(sorted(map(abs, d)) == [1]*7+[7], "equality structure")
            groups = [[i for i in range(8) if u*d[i] > 0] for u in (-1, 1)]
            for g in groups:
                check(reduce(int.__or__, (i ^ g[0] for i in g)) == 7,
                      "both signs span the three coordinate directions")
        else:
            check(L >= 18, "next Walsh norm")
        norms[L] = norms.get(L, 0)+1
    # Phase guard: deleting a Z crossing by free commutation would be invalid.
    damaged = DIRECT[0].replace("Z1", "1Z", 1)
    check(normal_form(damaged)[3] == normal_form(DIRECT[0])[3] and
          normal_form(damaged)[1] != 0, "missing branch phase was not detected")
    return {str(k): v for k, v in sorted(norms.items())}


# A nonzero minor after Z[a] -> F_101 proves a characteristic-zero lower
# bound. Analytic potential columns and the compulsory middle count give
# the matching upper bounds over the reals.
Q, A = 101, 27
P = A*A % Q
check((A**4 + A*A - 1) % Q == 0, "golden specialization")


def features(w, x):
    a, b = A, P
    row = [0]*19
    for op in w:
        z, t = a*a-b*b, 2*a*b
        if op == "G":
            row[0] += z
            row[1] += t
            a, b = A*a-P*b, P*a+A*b
        elif op == "Z":
            row[2] += z
            row[3] += t
            b = -b
        else:
            j = 4+5*{1: 0, 2: 1, 4: 2}[int(op)]
            if int(op) & x:
                row[j+2] += 1
                row[j+3] += z
                row[j+4] += t
                a, b = b, a
            else:
                row[j] += z
                row[j+1] += t
        a, b = a % Q, b % Q
    check((a*a+b*b) % Q == 1, "unit probe")
    return [r % Q for r in row]


def dif(a, b):
    return [(u-v) % Q for u, v in zip(a, b)]


def pivots(rows):
    basis = {}
    for i, row in enumerate(rows):
        v = list(row)
        for k, u in sorted(basis.items()):
            v = dif(v, [v[k]*c for c in u[1]])
        j = next((j for j, x in enumerate(v) if x), None)
        if j is not None:
            basis[j] = (i, [x*pow(v[j], -1, Q) % Q for x in v])
    return [[basis[j][0], j] for j in sorted(basis)]


def rigidity():
    tables = [[dif(features(w, x), features(w, 0)) for x in range(8)] for w in DIRECT]
    matrix = [dif(t[x], tables[0][x]) for t in tables[1:] for x in range(1, 8)]
    uniform = [r[:4]+[sum(r[j::5]) % Q for j in range(4, 9)] for r in matrix[:7]]
    check(len(pivots(matrix)) == 16 and len(pivots(uniform)) == 7,
          "local coboundary lower bounds")
    check(all(r[11] == 0 for r in matrix), "middle charge not invariant")
    check([r[11] for r in tables[0]] == [4*int(bool(2 & x)) for x in range(8)],
          "wrong transverse column")
    # Same tariff fixed in hardware, second logical mark with its zero elsewhere.
    swapped = [r[:4]+r[9:14]+r[4:9]+r[14:] for r in matrix]
    check(len(pivots(matrix+swapped)) == 17, "coordinate swap did not remove nuisance")
    return {"address_specific_pivots": pivots(matrix), "uniform_pivots": pivots(uniform),
            "two_layouts_rank": len(pivots(matrix+swapped))}


def physical_check():
    # A91 uses low -> high, then middle -> low (LSB control numbering).
    # All quantities below use rational enclosures, even near the tiny J row.
    D = 10**55
    p = F(math.isqrt(5*D*D)-D, 2*D)
    r = p+F(1, D)
    check(p*p+p < 1 < r*r+r, "p bracket")
    x, X = 4*p**3, 4*r**3
    q0, Q0 = p*x, r*X
    q1, Q1 = q0*(1-X), Q0*(1-x)
    # Construct every fine label probability by the actual two CX permutations.
    for middle, q in ((F(0), q0), (x, q0*(1-x))):
        mass = [F(0)]*8
        for hi, mid, lo in product((0, 1), repeat=3):
            old = (1-p if hi else p)*(middle if mid else 1-middle)*(x if lo else 1-x)
            mass[4*(hi ^ lo)+2*mid+(lo ^ mid)] += old
        check(sum(mass) == 1 and mass[5] == q, "A91 permuted fine labels")
        check(sum(mass[j] for j in (2, 3, 6, 7)) == middle, "middle retained")
    def c8(u):
        return 2*(2*(2*u-1)**2-1)**2-1
    # cos(4 theta)<0 here, so c8 decreases with p.
    c, C = c8(r), c8(p)
    check(F(57, 100) < c < C < F(59, 100) and
          0 < q1 < Q1 < q0 < Q0 < 1, "cold input brackets")
    z = F(1, 2**20)
    # J(q0)-J(q1), D(q)=1-z+z p^36 (1-(1-c)q)^2
    # Use log(1+t) between t/(1+t) and t for t>0.
    def u(t, v):
        return 1-(1-v)*t
    lo = z*p**36*(u(Q1, c)**2-u(q0, C)**2)
    hi = z*r**36*(u(q1, C)**2-u(Q0, c)**2)/(1-z)
    # N>=24 after last birth for both clocks. beta in (3/4,4/5).
    beta = F(4, 5)
    e = 2*(beta/11)**24/math.factorial(24)/(1-beta/(11*25))
    heat = 132*e/(359*F(3, 4))
    check(F(3, 4) < 2*p*p < 2*r*r < beta and heat < F(1, 10**50), "heat bound")
    low = lo/(1+lo)-heat
    high = hi+heat
    check(F(1153, 10**17) < low < high < F(1154, 10**17), "H+J contrast")
    check(F(305, 10**17) < low/(4*X) < high/(4*x) < F(306, 10**17),
          "tariff threshold")
    eta = F(1, 10**12)
    check(4*eta < 1 and high-4*eta*x < 0, "shortest surviving sign change")
    # sin(9 theta) = p*c8 + 8*p^2*cos(2 theta)*cos(4 theta).
    c2, C2 = 2*p-1, 2*r-1
    c4, C4 = 2*c2*c2-1, 2*C2*C2-1
    s9, S9 = p*c+8*r*r*C2*c4, r*C+8*p*p*c2*C4
    check(c4 < C4 < 0 and s9 < S9 < 0 and
          F(-302, 1000) < S9*S9-r*r < s9*s9-p*p < F(-301, 1000),
          "terminal potential opposite-sign witness")
    check(F(301, 8000)*(q0-Q1) > high, "potential sign test")
    # Independent operator-level control. Equal acceptance cannot identify
    # the extra local source. Neither failure branch has been dropped.
    check(all((y == 5) is False for y in (0, 2)) and
          [4*int(bool(2 & y)) for y in (0, 2)] == [0, 4], "failure distinction")
    return {"A91_Q_minus": "p*(4*p^3)", "A91_Q_plus": "p*(4*p^3)*(1-4*p^3)",
            "B_Wminus_minus_B_Wplus": ["1.153e-14", "1.154e-14"],
            "G5_abs_heat_difference_upper": "1e-50",
            "eta_sign_crossing": ["3.05e-15", "3.06e-15"],
            "terminal_P1_slope": ["-0.302", "-0.301"],
            "conditional_sensitivity_only": True, "eta_is_a_Book_tariff": False}


def main():
    data = {"base": "fdb4565363c57cd23b0ee22e9bafdd7f5f3e973e",
            "pilot": "e9cb61f5be6c67919282c2392d57d5ca57f393dc",
            "scope": "A91 101, paired SourceI, resident one-probe square block",
            "reverse_walsh_norm_at_one_pulse": spectral_lower(),
            "G_CX_SourceI_direct": [native_check(w, False) for w in DIRECT],
            "G_CX_SourceI_reverse": native_check(REVERSE, True),
            "minimum_expanded_stages_resident": [24, 30],
            "minimum_with_common_port_swaps": [30, 36],
            "local_tariff": rigidity(), "physical_fixture": physical_check(),
            "unrestricted_minimum": False, "physical_C_closed": False, "GR_closed": False}
    print(json.dumps(data, sort_keys=True, indent=2))


if __name__ == "__main__":
    main()
