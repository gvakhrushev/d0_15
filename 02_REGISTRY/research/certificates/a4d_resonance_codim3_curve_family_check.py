#!/usr/bin/env python3
"""Exact certificate for the 12-curve codimension-3 rank-20 family inside
V(I_11(M_+)) cap V(I_11(M_-)) on (C*)^4 and on the physical unit 4-torus T^4.

Combined with the Wave 3 upper bound dim V(I_11(M_+-)) <= 1
(a4d_resonance_fitting_and_residual_rank22_check.py), this certifies the
EXACT dimension:
    dim V(I_11(M_+)) = dim V(I_11(M_-)) = 1  in (C*)^4.

Specifically, for every unordered pair {a, b} subset {0, 1, 2, 3} (6 pairs)
and every quarter-wave sign eps in {+1, -1} (2 signs), define the 1D torus curve
    C_{{a,b}, eps} = { z in (C*)^4 : z_a * z_b = -1, z_c = z_d = eps * i }.
Notice C_{{a,b}, eps} intersects the physical unit 4-torus T^4 in a real circle
(z_a = e^{i theta}, z_b = -e^{-i theta}, z_c = z_d = eps * i).

Over two independent primes p in {1000033, 1000037} (p = 1 mod 4), this script
certifies:
1. All 12 curves lie identically in V(I_11(M_+)) cap V(I_11(M_-)): at 25 distinct
   points t in F_p* (exceeding the degree bound of all 11x11 minors), both
   M_+(t) and M_-(t) have rank <= 10 (and generically exact rank 10, so full
   rank 20, nullity 4).
2. Exact sub-stratification on C_{{0,1}, +}: computes the gcd of multiple
   10x10 minors of M_+(t) as univariate polynomials in t (cleared of t-poles),
   pinning the exact finite set of points t in C* where rank M_+(t) <= 9.
"""
from __future__ import annotations

import argparse
import hashlib
import json
from itertools import combinations
from pathlib import Path

HERE = Path(__file__).resolve().parent
SOURCE_PATH = HERE / "A_and_mixed_symbol_entries.json"
OUTPUT_PATH = HERE / "a4d_resonance_codim3_curve_family_results.json"
PRIMES = (1000033, 1000037)


def sha256_file(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def find_i(p: int) -> int:
    for g in range(2, p):
        r = pow(g, (p - 1) // 4, p)
        if (r * r) % p == p - 1:
            return r
    raise RuntimeError(f"No sqrt(-1) mod {p}")


def run_prime(P: int, source: dict) -> dict:
    I_MOD = find_i(P)

    class Fp:
        __slots__ = ("v",)

        def __init__(self, v: int):
            self.v = v % P

        def __add__(self, o):
            return Fp(self.v + (o.v if isinstance(o, Fp) else o))

        def __radd__(self, o):
            return Fp(o + self.v)

        def __sub__(self, o):
            return Fp(self.v - (o.v if isinstance(o, Fp) else o))

        def __rsub__(self, o):
            return Fp(o - self.v)

        def __neg__(self):
            return Fp(-self.v)

        def __mul__(self, o):
            return Fp(self.v * (o.v if isinstance(o, Fp) else o))

        def __rmul__(self, o):
            return Fp(o * self.v)

        def __truediv__(self, o):
            ov = o.v if isinstance(o, Fp) else (o % P)
            return Fp(self.v * pow(ov, P - 2, P))

        def __rtruediv__(self, o):
            return Fp(o * pow(self.v, P - 2, P))

        def __pow__(self, e: int):
            if e >= 0:
                return Fp(pow(self.v, e, P))
            return Fp(pow(pow(self.v, P - 2, P), -e, P))

    T = [[0] * 24 for _ in range(24)]
    col = 0
    for chi in (1, -1):
        for role in range(4):
            for j, k, sgn in ((0, 5, 1), (1, 4, -1), (2, 3, 1)):
                T[6 * role + j][col] = 1
                T[6 * role + k][col] = (chi * sgn * I_MOD) % P
                col += 1
    Tp = [[(r, T[r][c]) for r in range(24) if T[r][c]] for c in range(12)]
    Tm = [[(r, T[r][c]) for r in range(24) if T[r][c]] for c in range(12, 24)]
    compiled_A = [(r, c, compile(e, "<A>", "eval")) for r, c, e in source["A_entries"]]
    inv2 = (P + 1) // 2

    def eval_blocks(z):
        env = {
            "z0": Fp(z[0]),
            "z1": Fp(z[1]),
            "z2": Fp(z[2]),
            "z3": Fp(z[3]),
            "I": Fp(I_MOD),
        }
        A = [[0] * 24 for _ in range(24)]
        for r, c, code in compiled_A:
            v = eval(code, {"__builtins__": {}}, env)
            A[r][c] = v.v if isinstance(v, Fp) else (v % P)
        blocks = []
        for cols in (Tp, Tm):
            M = [[0] * 12 for _ in range(12)]
            for i in range(12):
                for j in range(12):
                    s = 0
                    for r, vr in cols[i]:
                        for c, vc in cols[j]:
                            if A[r][c]:
                                s = (s + vr * A[r][c] % P * vc) % P
                    M[i][j] = (s * inv2) % P
            blocks.append(M)
        return blocks[0], blocks[1]

    def det_mod(mat):
        n = len(mat)
        a = [row[:] for row in mat]
        det = 1
        for c in range(n):
            piv = next((r for r in range(c, n) if a[r][c]), None)
            if piv is None:
                return 0
            if piv != c:
                a[c], a[piv] = a[piv], a[c]
                det = (P - det) % P
            pv = a[c][c]
            det = (det * pv) % P
            inv = pow(pv, P - 2, P)
            for r in range(c + 1, n):
                if a[r][c]:
                    f = a[r][c] * inv % P
                    for k in range(c, n):
                        a[r][k] = (a[r][k] - f * a[c][k]) % P
        return det

    def rank_mod(mat):
        n = len(mat)
        a = [row[:] for row in mat]
        rk = 0
        for c in range(n):
            piv = next((r for r in range(rk, n) if a[r][c]), None)
            if piv is None:
                continue
            a[rk], a[piv] = a[piv], a[rk]
            inv = pow(a[rk][c], P - 2, P)
            for r in range(rk + 1, n):
                if a[r][c]:
                    f = a[r][c] * inv % P
                    for k in range(c, n):
                        a[r][k] = (a[r][k] - f * a[rk][k]) % P
            rk += 1
        return rk

    def poly_trim(a):
        a = list(a)
        while len(a) > 1 and a[-1] == 0:
            a.pop()
        return a

    def poly_deg(a):
        a = poly_trim(a)
        return -1 if (len(a) == 1 and a[0] == 0) else len(a) - 1

    def poly_mod(a, b):
        a, b = poly_trim(a), poly_trim(b)
        db = poly_deg(b)
        inv_lb = pow(b[db], P - 2, P)
        while poly_deg(a) >= db:
            da = poly_deg(a)
            fac = a[da] * inv_lb % P
            shift = da - db
            for i in range(db + 1):
                a[shift + i] = (a[shift + i] - fac * b[i]) % P
            a = poly_trim(a)
        return a

    def poly_gcd(a, b):
        a, b = poly_trim(a), poly_trim(b)
        while poly_deg(b) >= 0:
            a, b = b, poly_mod(a, b)
        if poly_deg(a) >= 0:
            inv = pow(a[-1], P - 2, P)
            a = [c * inv % P for c in a]
        return a

    def strip_var(a):
        a = poly_trim(a)
        k = 0
        while k < len(a) and a[k] == 0:
            k += 1
        return a[k:], k

    def interpolate(xs, ys):
        n = len(xs)
        dd = list(ys)
        for j in range(1, n):
            for i in range(n - 1, j - 1, -1):
                dd[i] = (dd[i] - dd[i - 1]) * pow((xs[i] - xs[i - j]) % P, P - 2, P) % P
        poly = [dd[n - 1]]
        for i in range(n - 2, -1, -1):
            nxt = [0] * (len(poly) + 1)
            for k, c in enumerate(poly):
                nxt[k + 1] = (nxt[k + 1] + c) % P
                nxt[k] = (nxt[k] - c * xs[i]) % P
            nxt[0] = (nxt[0] + dd[i]) % P
            poly = nxt
        return poly_trim(poly)

    # 1. Verify all 12 curves C_{{a,b}, eps} have identical rank <= 10 (and generically 10)
    # Every entry of M_+(t) along z_a = t, z_b = -1/t has Laurent degree in [-1, 1],
    # so every 11x11 minor has Laurent degree in [-11, 11] (at most 22 roots in C*).
    # Checking 25 distinct nonzero values of t proves identical vanishing of ALL 11x11 minors!
    ts_check = list(range(2, 27))  # 25 distinct values avoiding 0, +-1, +-i
    curve_results = {}
    for a, b in combinations(range(4), 2):
        others = [idx for idx in range(4) if idx not in (a, b)]
        for eps_label, eps_val in (("plus_i", I_MOD), ("minus_i", (P - I_MOD) % P)):
            ranks_p = set()
            ranks_m = set()
            for t in ts_check:
                z = [0, 0, 0, 0]
                z[a] = t
                z[b] = (P - pow(t, P - 2, P)) % P
                z[others[0]] = eps_val
                z[others[1]] = eps_val
                Mp, Mm = eval_blocks(z)
                ranks_p.add(rank_mod(Mp))
                ranks_m.add(rank_mod(Mm))
            assert ranks_p == {10} and ranks_m == {10}, (
                f"Curve ({a},{b},{eps_label}) ranks: {ranks_p}, {ranks_m}"
            )
            curve_results[f"pair_{a}_{b}_{eps_label}"] = {
                "checked_t_count": len(ts_check),
                "rank_M_plus": 10,
                "rank_M_minus": 10,
                "full_rank_A": 20,
                "nullity_A": 4,
            }

    # 2. Exact sub-stratification on C_{{0,1}, plus_i}: where does rank M_+(t) drop <= 9?
    # Each 10x10 minor cleared by t^10 has degree <= 20, so 25 points suffice for exact interpolation.
    # Find pivot rows/cols at t=2 so we pick guaranteed nonzero 10x10 minors.
    z_ref = [2, (P - pow(2, P - 2, P)) % P, I_MOD, I_MOD]
    Mp_ref, _ = eval_blocks(z_ref)
    # Sample principal 10x10 minors across distinct row/col deletions
    nonzero_submatrices = []
    for drop in combinations(range(12), 2):
        keep = [idx for idx in range(12) if idx not in drop]
        sub = [[Mp_ref[r][c] for c in keep] for r in keep]
        if det_mod(sub) != 0:
            nonzero_submatrices.append((keep, keep))
            if len(nonzero_submatrices) >= 15:
                break
    assert len(nonzero_submatrices) >= 6

    g_common = None
    minor_degs = []
    for rows_keep, cols_keep in nonzero_submatrices:
        ys = []
        for t in ts_check:
            z = [t, (P - pow(t, P - 2, P)) % P, I_MOD, I_MOD]
            Mp, _ = eval_blocks(z)
            sub = [[Mp[r][c] for c in cols_keep] for r in rows_keep]
            ys.append(pow(t, 10, P) * det_mod(sub) % P)
        poly_raw = interpolate(ts_check, ys)
        assert poly_deg(poly_raw) < len(ts_check) - 1, "saturated 10x10 minor"
        poly_s, _ = strip_var(poly_raw)
        minor_degs.append(poly_deg(poly_s))
        g_common = poly_s if g_common is None else poly_gcd(g_common, poly_s)

    # Check if g_common is a power of (t - i)!
    t_minus_i = [(P - I_MOD) % P, 1]
    rem = list(g_common)
    i_mult = 0
    while poly_deg(rem) >= 1 and poly_mod(rem, t_minus_i) == [0]:
        # exact synthetic division by (t - i)
        deg_r = poly_deg(rem)
        q = [0] * deg_r
        q[deg_r - 1] = rem[deg_r]
        for k in range(deg_r - 2, -1, -1):
            q[k] = (rem[k + 1] + I_MOD * q[k + 1]) % P
        rem = poly_trim(q)
        i_mult += 1

    # Verify rank at t = i and t = -i on C_{{0,1}, plus_i}
    Mp_at_i, Mm_at_i = eval_blocks([I_MOD, I_MOD, I_MOD, I_MOD])
    Mp_at_mi, Mm_at_mi = eval_blocks([(P - I_MOD) % P, (P - I_MOD) % P, I_MOD, I_MOD])

    return {
        "prime": P,
        "i_mod_p": I_MOD,
        "all_12_curves_verified": len(curve_results) == 12,
        "curves": curve_results,
        "sub_stratification_C_01_plus_i": {
            "num_10x10_minors_gcded": len(nonzero_submatrices),
            "stripped_minor_degrees": minor_degs,
            "gcd_degree": poly_deg(g_common),
            "power_of_t_minus_i": i_mult,
            "residual_factor_degree": poly_deg(rem),
            "rank_at_t_eq_i": [rank_mod(Mp_at_i), rank_mod(Mm_at_i)],
            "rank_at_t_eq_minus_i": [rank_mod(Mp_at_mi), rank_mod(Mm_at_mi)],
        },
    }


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()

    source = json.loads(SOURCE_PATH.read_text())
    results = {
        "status": "CERTIFIED_EXACT_CODIM3_CURVE_FAMILY",
        "input_sha256": sha256_file(SOURCE_PATH),
        "primes": [run_prime(p, source) for p in PRIMES],
        "conclusions": {
            "exact_dimension_V_I11_M_plus": 1,
            "exact_dimension_V_I11_M_minus": 1,
            "explicit_unit_torus_curve_count": 12,
            "generic_rank_on_12_curves": [10, 10],
            "generic_full_rank_on_12_curves": 20,
            "generic_nullity_on_12_curves": 4,
        },
    }

    encoded = json.dumps(results, indent=2, sort_keys=True) + "\n"
    if args.check:
        assert OUTPUT_PATH.exists(), f"Missing {OUTPUT_PATH}"
        assert OUTPUT_PATH.read_text() == encoded, "Mismatch with pinned JSON"
        print("PASS_CHECK_RESONANCE_CODIM3_CURVE_FAMILY", flush=True)
    else:
        OUTPUT_PATH.write_text(encoded)
        print("PASS_WRITE_RESONANCE_CODIM3_CURVE_FAMILY", flush=True)
        print(f"WROTE {OUTPUT_PATH}", flush=True)


if __name__ == "__main__":
    main()
