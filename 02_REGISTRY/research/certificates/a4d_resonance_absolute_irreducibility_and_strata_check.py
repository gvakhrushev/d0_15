#!/usr/bin/env python3
"""Exact pure-Python certificate for A4D holomorphic resonance divisor geometry:

1. Absolute irreducibility of P_+ and conjugate(P_+) over C (closing the
   Q(i) -> C geometric component gap in A4D_RESONANCE_DIVISOR_STRATIFICATION.md):
   Given irreducibility of P_+ over K = Q(i) (certified in
   a4d_resonance_divisor_slice_check.py), any smooth K-rational zero p* in K^4
   (P_+(p*) = 0 and grad P_+(p*) != 0) forces absolute irreducibility over C
   by Galois transitivity on geometric factors in characteristic 0.
   Exact witness on the physical unit torus: p* = (1, i, 1, -i).

2. Transverse codimension-2 intersection V(P_+, P_-) on the physical unit torus:
   At p* = (1, i, 1, -i), both P_+(p*) = 0 and P_-(p*) = 0, with orthogonal
   gradients grad P_+(p*) = (-65536, -65536, -65536, -65536) and
   grad P_-(p*) = (+65536, -65536, +65536, -65536), and exact rank A(p*) = 22
   (nullity 2). In contrast, the #314 counterexample (-1, -1, i, i) is a
   singular point of V(P_+) (grad P_+ = 0).

3. Exact function-field Q(i)(t) certification of higher-codimension rank strata:
   - All 12 codimension-3 rational curves C_{a,b;eps} = {z_a = z_b = eps*i, z_c*z_d = -1}
     have generic function-field rank 20 (nullity 4) over Q(i)(t); special
     parameter values may have lower rank.
   - All 12 codimension-3 diagonal-pair curves D_{a,b;eps} = {z_a = z_b = eps*i, z_c = z_d}
     have generic function-field rank 22 on six lightlike pairs and rank 24 on
     six spatial pairs; the former includes #314 at t = -1.
   - The six curves of each fixed sign meet at the corresponding same-sign
     point (i, i, i, i) or (-i, -i, -i, -i), both exact rank 16.
     Opposite signs intersect instead at points with two i and two -i.
   - Exhaustive exact Q(i) classification of all 256 points in {1, -1, i, -i}^4:
     200 rank-24, 24 rank-22, 30 rank-20 (100% on the 12 curves C_{a,b;eps}),
     and 2 rank-16 points.

Zero external dependencies (Python standard library only).
"""
from __future__ import annotations

import argparse
import json
from collections import Counter
from fractions import Fraction
from hashlib import sha256
from itertools import combinations
from pathlib import Path


class QI:
    """Exact Gaussian rational Q(i)."""

    __slots__ = ("re", "im")

    def __init__(self, re: Fraction | int, im: Fraction | int = 0):
        self.re = re if isinstance(re, Fraction) else Fraction(re)
        self.im = im if isinstance(im, Fraction) else Fraction(im)

    def __add__(self, o):
        if not isinstance(o, QI):
            o = QI(o)
        return QI(self.re + o.re, self.im + o.im)

    def __radd__(self, o):
        return self.__add__(o)

    def __sub__(self, o):
        if not isinstance(o, QI):
            o = QI(o)
        return QI(self.re - o.re, self.im - o.im)

    def __rsub__(self, o):
        return QI(o).__sub__(self)

    def __neg__(self):
        return QI(-self.re, -self.im)

    def __mul__(self, o):
        if not isinstance(o, QI):
            o = QI(o)
        return QI(
            self.re * o.re - self.im * o.im,
            self.re * o.im + self.im * o.re,
        )

    def __rmul__(self, o):
        return self.__mul__(o)

    def __truediv__(self, o):
        if not isinstance(o, QI):
            o = QI(o)
        n = o.re * o.re + o.im * o.im
        if n == 0:
            raise ZeroDivisionError("division by zero in Q(i)")
        return QI(
            (self.re * o.re + self.im * o.im) / n,
            (self.im * o.re - self.re * o.im) / n,
        )

    def __rtruediv__(self, o):
        return QI(o).__truediv__(self)

    def __pow__(self, k: int):
        if k < 0:
            return QI(1) / (self ** (-k))
        r, b = QI(1), self
        while k > 0:
            if k & 1:
                r = r * b
            b = b * b
            k >>= 1
        return r

    def is_zero(self) -> bool:
        return self.re == 0 and self.im == 0

    def conj(self) -> QI:
        return QI(self.re, -self.im)

    def __eq__(self, o):
        if not isinstance(o, QI):
            o = QI(o)
        return self.re == o.re and self.im == o.im

    def __repr__(self) -> str:
        if self.im == 0:
            return str(self.re)
        if self.re == 0:
            return f"{self.im}*i"
        sign = "+" if self.im > 0 else ""
        return f"({self.re}{sign}{self.im}*i)"


ZERO = QI(0)
ONE = QI(1)
M1 = QI(-1)
IMAG = QI(0, 1)
MIMAG = QI(0, -1)


class PolyQI:
    """Exact univariate polynomial in Q(i)[t], trimmed trailing zeros."""

    __slots__ = ("c",)

    def __init__(self, coeffs: list[QI]):
        c = list(coeffs)
        while c and c[-1].is_zero():
            c.pop()
        self.c = c

    def is_zero(self) -> bool:
        return len(self.c) == 0

    def deg(self) -> int:
        return len(self.c) - 1

    def lc(self) -> QI:
        return self.c[-1] if self.c else ZERO

    def __add__(self, o: PolyQI) -> PolyQI:
        n = max(len(self.c), len(o.c))
        return PolyQI([
            (self.c[k] if k < len(self.c) else ZERO)
            + (o.c[k] if k < len(o.c) else ZERO)
            for k in range(n)
        ])

    def __sub__(self, o: PolyQI) -> PolyQI:
        n = max(len(self.c), len(o.c))
        return PolyQI([
            (self.c[k] if k < len(self.c) else ZERO)
            - (o.c[k] if k < len(o.c) else ZERO)
            for k in range(n)
        ])

    def __neg__(self) -> PolyQI:
        return PolyQI([-x for x in self.c])

    def __mul__(self, o: PolyQI) -> PolyQI:
        if self.is_zero() or o.is_zero():
            return PolyQI([])
        out = [ZERO] * (len(self.c) + len(o.c) - 1)
        for i, a in enumerate(self.c):
            if a.is_zero():
                continue
            for j, b in enumerate(o.c):
                if not b.is_zero():
                    out[i + j] = out[i + j] + a * b
        return PolyQI(out)

    def scale(self, s: QI) -> PolyQI:
        if s.is_zero():
            return PolyQI([])
        return PolyQI([x * s for x in self.c])


def poly_divmod(a: PolyQI, b: PolyQI) -> tuple[PolyQI, PolyQI]:
    if b.is_zero():
        raise ZeroDivisionError("poly division by zero")
    r = list(a.c)
    db = b.deg()
    lcb = b.lc()
    if len(r) - 1 < db:
        return PolyQI([]), a
    q = [ZERO] * (len(r) - db)
    for k in range(len(r) - db - 1, -1, -1):
        coeff = r[k + db] / lcb
        q[k] = coeff
        if not coeff.is_zero():
            for j in range(db + 1):
                r[k + j] = r[k + j] - coeff * b.c[j]
    return PolyQI(q), PolyQI(r)


def poly_gcd(a: PolyQI, b: PolyQI) -> PolyQI:
    while not b.is_zero():
        _, r = poly_divmod(a, b)
        a, b = b, r
    if a.is_zero():
        return a
    return a.scale(ONE / a.lc())


class RatFuncQI:
    """Exact rational function in Q(i)(t) reduced by monic GCD."""

    __slots__ = ("num", "den")

    def __init__(self, num: PolyQI, den: PolyQI | None = None):
        if den is None:
            den = PolyQI([ONE])
        if den.is_zero():
            raise ZeroDivisionError("zero denominator in Q(i)(t)")
        if num.is_zero():
            self.num = PolyQI([])
            self.den = PolyQI([ONE])
        else:
            g = poly_gcd(num, den)
            if g.deg() > 0:
                num, _ = poly_divmod(num, g)
                den, _ = poly_divmod(den, g)
            inv_lc = ONE / den.lc()
            self.num = num.scale(inv_lc)
            self.den = den.scale(inv_lc)

    @staticmethod
    def const(x: QI | int) -> RatFuncQI:
        q = x if isinstance(x, QI) else QI(x)
        return RatFuncQI(PolyQI([q]))

    def is_zero(self) -> bool:
        return self.num.is_zero()

    def __add__(self, o):
        if not isinstance(o, RatFuncQI):
            o = RatFuncQI.const(o)
        return RatFuncQI(self.num * o.den + o.num * self.den, self.den * o.den)

    def __radd__(self, o):
        return self.__add__(o)

    def __sub__(self, o):
        if not isinstance(o, RatFuncQI):
            o = RatFuncQI.const(o)
        return RatFuncQI(self.num * o.den - o.num * self.den, self.den * o.den)

    def __rsub__(self, o):
        return RatFuncQI.const(o).__sub__(self)

    def __neg__(self):
        return RatFuncQI(-self.num, self.den)

    def __mul__(self, o):
        if not isinstance(o, RatFuncQI):
            o = RatFuncQI.const(o)
        return RatFuncQI(self.num * o.num, self.den * o.den)

    def __rmul__(self, o):
        return self.__mul__(o)

    def __truediv__(self, o):
        if not isinstance(o, RatFuncQI):
            o = RatFuncQI.const(o)
        return RatFuncQI(self.num * o.den, self.den * o.num)

    def __rtruediv__(self, o):
        return RatFuncQI.const(o).__truediv__(self)

    def __pow__(self, k: int):
        if k < 0:
            return RatFuncQI.const(1) / (self ** (-k))
        r, b = RatFuncQI.const(1), self
        while k > 0:
            if k & 1:
                r = r * b
            b = b * b
            k >>= 1
        return r


def parse_qi(s: str) -> QI:
    s = s.replace(" ", "").replace("-", "+-")
    re_val, im_val = Fraction(0), Fraction(0)
    for p in (x for x in s.split("+") if x):
        if "I" in p:
            c = p.replace("*I", "").replace("I", "")
            im_val += Fraction("1" if c in ("", "+") else ("-1" if c == "-" else c))
        else:
            re_val += Fraction(p)
    return QI(re_val, im_val)


def eval_poly_and_grad(terms, pt: tuple[QI, QI, QI, QI]):
    val = ZERO
    grad = [ZERO, ZERO, ZERO, ZERO]
    pows = [[pt[j] ** k for k in range(20)] for j in range(4)]
    for e0, e1, e2, e3, c in terms:
        exps = (e0, e1, e2, e3)
        m = c * pows[0][e0] * pows[1][e1] * pows[2][e2] * pows[3][e3]
        val = val + m
        for j in range(4):
            if exps[j] > 0:
                dm = c * QI(exps[j])
                for r in range(4):
                    dm = dm * pows[r][exps[r] - (1 if r == j else 0)]
                grad[j] = grad[j] + dm
    return val, grad


def exact_rank_field(mat, zero_fn, one_val) -> int:
    n, m = len(mat), len(mat[0])
    M = [row[:] for row in mat]
    rk = 0
    for c in range(m):
        piv = None
        for i in range(rk, n):
            if not zero_fn(M[i][c]):
                piv = i
                break
        if piv is None:
            continue
        M[rk], M[piv] = M[piv], M[rk]
        invp = one_val / M[rk][c]
        row_rk = M[rk]
        for j in range(c, m):
            row_rk[j] = row_rk[j] * invp
        for i in range(rk + 1, n):
            f = M[i][c]
            if not zero_fn(f):
                row_i = M[i]
                for j in range(c, m):
                    row_i[j] = row_i[j] - f * row_rk[j]
        rk += 1
    return rk


def check(label: str, cond: bool) -> None:
    if not cond:
        raise AssertionError(label)
    print("PASS_" + label, flush=True)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="compare the recorded JSON without writing it")
    args = parser.parse_args()
    here = Path(__file__).resolve().parent
    pins = {
        "a4d_resonance_divisor_slice_check.py": "b61e611e00e36244c8412d52c8deda0d07e863ac9aea0757bc3ce3dabcd39c8f",
        "a4d_resonance_divisor_chiral_numerator.json": "f4e97cfb2458d47bc3d3605687eb2297742d25ff88bb8f9e360552f6202e5f35",
        "A_and_mixed_symbol_entries.json": "2ea7e71d2ab0aafb447daf075e5d304eed8fe24eb89be8a40c6cb3457d87c516",
    }
    for name, expected in pins.items():
        check("PIN_" + name, sha256((here / name).read_bytes()).hexdigest() == expected)
    chiral_data = json.loads((here / "a4d_resonance_divisor_chiral_numerator.json").read_text())
    a_data = json.loads((here / "A_and_mixed_symbol_entries.json").read_text())
    entries = a_data["A_entries"]

    terms_plus = [(e0, e1, e2, e3, parse_qi(c)) for e0, e1, e2, e3, c in chiral_data["terms"]]
    terms_minus = [(e0, e1, e2, e3, c.conj()) for e0, e1, e2, e3, c in terms_plus]

    # 1. Absolute irreducibility over C via smooth Q(i)-rational witness p* = (1, i, 1, -i).
    p_star = (ONE, IMAG, ONE, MIMAG)
    vp, gp = eval_poly_and_grad(terms_plus, p_star)
    vm, gm = eval_poly_and_grad(terms_minus, p_star)
    check("WITNESS_P_STAR_ZERO_OF_P_PLUS", vp == ZERO)
    check("WITNESS_P_STAR_SMOOTH_ON_P_PLUS",
          gp == [QI(-65536), QI(-65536), QI(-65536), QI(-65536)])
    check("WITNESS_P_STAR_ZERO_OF_P_MINUS", vm == ZERO)
    check("WITNESS_P_STAR_SMOOTH_ON_P_MINUS",
          gm == [QI(65536), QI(-65536), QI(65536), QI(-65536)])
    dot_gp_gm = sum((gp[k] * gm[k] for k in range(4)), ZERO)
    check("WITNESS_P_STAR_TRANSVERSE_ORTHOGONAL_INTERSECTION", dot_gp_gm == ZERO)

    # Contrast: #314 counterexample (-1, -1, i, i) is a singular point of V(P_+).
    v314, g314 = eval_poly_and_grad(terms_plus, (M1, M1, IMAG, IMAG))
    check("COUNTEREXAMPLE_314_IS_SINGULAR_ON_P_PLUS",
          v314 == ZERO and all(x == ZERO for x in g314))

    def build_A_qi(zvals):
        env = {f"z{k}": zvals[k] for k in range(4)}
        mat = [[ZERO for _ in range(24)] for _ in range(24)]
        for r, c, expr in entries:
            val = eval(expr, {"__builtins__": {}}, env)
            mat[r][c] = val if isinstance(val, QI) else QI(val)
        return mat

    rk_p_star = exact_rank_field(build_A_qi(p_star), lambda x: x.is_zero(), ONE)
    check("WITNESS_P_STAR_EXACT_RANK_22", rk_p_star == 22)

    # 2. Exact Q(i)(t) function-field certification of all 12 rank-20 curves C_{a,b;eps}
    #    and all 12 rank-22 diagonal-pair curves D_{a,b;eps}.
    T = RatFuncQI(PolyQI([ZERO, ONE]))
    NEG_TINV = RatFuncQI.const(M1) / T
    RF_ONE = RatFuncQI.const(ONE)
    RF_ZERO = RatFuncQI.const(ZERO)

    def build_A_rf(zvals):
        env = {f"z{k}": zvals[k] for k in range(4)}
        mat = [[RF_ZERO for _ in range(24)] for _ in range(24)]
        for r, c, expr in entries:
            val = eval(expr, {"__builtins__": {}}, env)
            mat[r][c] = val if isinstance(val, RatFuncQI) else RatFuncQI.const(val)
        return mat

    c_curve_ranks = {}
    d_curve_ranks = {}
    for pair in combinations(range(4), 2):
        rest = [j for j in range(4) if j not in pair]
        for eps_name, eps_val in (("+i", IMAG), ("-i", MIMAG)):
            z_c = [None] * 4
            z_c[pair[0]] = RatFuncQI.const(eps_val)
            z_c[pair[1]] = RatFuncQI.const(eps_val)
            z_c[rest[0]] = T
            z_c[rest[1]] = NEG_TINV
            rk_c = exact_rank_field(build_A_rf(z_c), lambda x: x.is_zero(), RF_ONE)
            c_curve_ranks[f"C_{pair[0]}{pair[1]}_{eps_name}"] = rk_c

            z_d = [None] * 4
            z_d[pair[0]] = RatFuncQI.const(eps_val)
            z_d[pair[1]] = RatFuncQI.const(eps_val)
            z_d[rest[0]] = T
            z_d[rest[1]] = T
            rk_d = exact_rank_field(build_A_rf(z_d), lambda x: x.is_zero(), RF_ONE)
            d_curve_ranks[f"D_{pair[0]}{pair[1]}_{eps_name}"] = rk_d

    check("ALL_12_CURVES_C_EXACT_FUNCTION_FIELD_RANK_20",
          len(c_curve_ranks) == 12 and all(v == 20 for v in c_curve_ranks.values()))
    lightcone_d = {k: v for k, v in d_curve_ranks.items() if not k.startswith("D_0")}
    spacelike_d = {k: v for k, v in d_curve_ranks.items() if k.startswith("D_0")}
    check("LORENTZIAN_6_LIGHTCONE_CURVES_D_EXACT_FUNCTION_FIELD_RANK_22",
          len(lightcone_d) == 6 and all(v == 22 for v in lightcone_d.values()))
    check("LORENTZIAN_6_SPACELIKE_CURVES_D_EXACT_FUNCTION_FIELD_RANK_24",
          len(spacelike_d) == 6 and all(v == 24 for v in spacelike_d.values()))

    def c_memberships(pt):
        return [(a, b, sign) for a, b in combinations(range(4), 2)
                for sign, imag in ((1, IMAG), (-1, MIMAG))
                for c, d in [tuple(k for k in range(4) if k not in (a, b))]
                if pt[a] == pt[b] == imag and pt[c] * pt[d] == M1]

    check("SIX_SAME_SIGN_CURVES_MEET_AT_PLUS_IIII",
          len(c_memberships((IMAG, IMAG, IMAG, IMAG))) == 6 and
          all(sign == 1 for _, _, sign in c_memberships((IMAG, IMAG, IMAG, IMAG))))
    check("SIX_SAME_SIGN_CURVES_MEET_AT_MINUS_IIII",
          len(c_memberships((MIMAG, MIMAG, MIMAG, MIMAG))) == 6 and
          all(sign == -1 for _, _, sign in c_memberships((MIMAG, MIMAG, MIMAG, MIMAG))))
    check("OPPOSITE_SIGNS_MEET_AT_MIXED_POINT",
          c_memberships((IMAG, IMAG, MIMAG, MIMAG)) == [(0, 1, 1), (2, 3, -1)])

    # 3. Exhaustive exact Q(i) classification of all 256 points in {1, -1, i, -i}^4.
    roots = [(ONE, "1"), (M1, "-1"), (IMAG, "i"), (MIMAG, "-i")]
    dist = Counter()
    r16_pts = []
    r20_all_on_C = True
    for z0, s0 in roots:
        for z1, s1 in roots:
            for z2, s2 in roots:
                for z3, s3 in roots:
                    pt = (z0, z1, z2, z3)
                    rk = exact_rank_field(build_A_qi(pt), lambda x: x.is_zero(), ONE)
                    dist[rk] += 1
                    if rk == 16:
                        r16_pts.append((s0, s1, s2, s3))
                    if rk == 20:
                        on_C = any(
                            pt[a] == pt[b] and pt[a] in (IMAG, MIMAG)
                            and pt[c] * pt[d] == M1
                            for a, b in combinations(range(4), 2)
                            for c, d in [tuple(j for j in range(4) if j not in (a, b))]
                        )
                        if not on_C:
                            r20_all_on_C = False

    check("EXHAUSTIVE_256_FOURTH_ROOTS_EXACT_DISTRIBUTION",
          dict(dist) == {24: 200, 22: 24, 20: 30, 16: 2})
    check("EXACT_RANK_16_POINTS_ONLY_PLUS_MINUS_IIII",
          r16_pts == [("i", "i", "i", "i"), ("-i", "-i", "-i", "-i")])
    check("ALL_30_RANK_20_FOURTH_ROOT_POINTS_ON_12_CURVES_C", r20_all_on_C)

    result = {
        "absolute_irreducibility_over_C": {
            "status": "PROVED_EXACT",
            "witness_point": ["1", "i", "1", "-i"],
            "P_plus_value": str(vp),
            "grad_P_plus": [str(x) for x in gp],
            "P_minus_value": str(vm),
            "grad_P_minus": [str(x) for x in gm],
            "gradients_orthogonal": dot_gp_gm == ZERO,
            "exact_rank_A_at_witness": rk_p_star,
            "conclusion": "P_plus and conjugate(P_plus) are absolutely irreducible over C; V(P_+) and V(P_-) intersect transversely at (1, i, 1, -i).",
        },
        "counterexample_314_singular_on_P_plus": True,
        "codimension_3_rank_20_curves_Q_i_t": c_curve_ranks,
        "codimension_3_diagonal_pair_curves_Q_i_t": d_curve_ranks,
        "codimension_4_rank_16_points": [list(p) for p in r16_pts],
        "fourth_roots_256_exact_rank_distribution": {str(k): v for k, v in sorted(dist.items())},
    }
    out_path = here / "a4d_resonance_absolute_irreducibility_and_strata_results.json"
    output = json.dumps(result, indent=2, ensure_ascii=False) + "\n"
    if args.check:
        check("RECORDED_JSON_MATCHES", out_path.is_file() and out_path.read_text() == output)
    else:
        out_path.write_text(output)
    print("SCOPE geometric divisor and declared curve controls; complete higher-rank stratification remains open", flush=True)
    print("TERMINAL A4D_RESONANCE_ABSOLUTE_IRREDUCIBILITY_AND_STRATA_CERTIFIED", flush=True)
    print("RESULT_JSON", out_path, flush=True)


if __name__ == "__main__":
    main()
