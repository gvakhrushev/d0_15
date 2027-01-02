#!/usr/bin/env python3
"""Exact certificate for the 6 newly discovered Mobius-paired codimension-3
rank-20 curves D_{({a,b},{c,d})} inside V(I_11(M_+)) cap V(I_11(M_-)) on (C*)^4.

Together with the 12 unit-torus curves C_{{a,b}, eps} certified in
a4d_resonance_codim3_curve_family_check.py, this gives 18 explicitly certified
irreducible 1D curves in V(I_11(M_+)) cap V(I_11(M_-)):

  - 12 C-curves (intersecting T^4 in 12 real circles):
      C_{{a,b}, eps} = { z in (C*)^4 : z_a * z_b = -1, z_c = z_d = eps * i },
      eps in {+1, -1}, {a,b} cup {c,d} = {0,1,2,3}.

  - 6 D-curves (defined over Q, bridging (i,i,i,i) and (-i,-i,-i,-i)):
      D_{({a,b},{c,d})} = { z in (C*)^4 : z_a = z_b = t, z_c = z_d = (t-1)/(t+1) },
      t in C* \\ {1, -1}, ({a,b}, {c,d}) ranging over all 6 ordered partitions
      of {0,1,2,3} into two pairs.
      On the physical unit 4-torus T^4, |t| = 1 and |t-1| = |t+1| forces
      Re(t) = 0, so D_{({a,b},{c,d})} cap T^4 = {(i,i,i,i), (-i,-i,-i,-i)}.

Notice swapping {a,b} and {c,d} maps t -> (t-1)/(t+1) and (t-1)/(t+1) -> t
via the inverse Mobius map t' = (1+t)/(1-t), so the 6 unordered pairs with
w = (t-1)/(t+1) are 6 distinct curves (and w = (1+t)/(1-t) parametrizes the
swapped pair).

Over two independent good primes p in {1000033, 1000037} (p = 1 mod 4), this
certificate verifies:
1. Closed-form 48-entry chiral block M_+(z), M_-(z) matches
   A_and_mixed_symbol_entries.json identically at multiple test points.
2. On all 6 D-curves, clearing the denominator t*(t^2-1) yields entry numerator
   degree <= 4, so every 11x11 minor has cleared degree <= 44. Evaluating at
   46 distinct t in F_p* \\ {1, -1} certifies identical vanishing of ALL 11x11
   minors of both M_+ and M_-, with generic chiral ranks (10, 10) (full rank 20,
   nullity 4).
3. Exact sub-stratification on D_{({0,1},{2,3})}: the gcd of 13 nonzero
   principal 10x10 minors cleared by (t*(t^2-1))^10 (degrees <= 32, interpolated
   on 40 points) is pure t^8 * (t-1)^6 * (t+1)^6 * (t-i)^2 * (t+i)^2 (residual
   degree 0). Thus (i,i,i,i) and (-i,-i,-i,-i) (chiral ranks (8,8), full rank 16,
   nullity 8) are the UNIQUE points in (C*)^4 on D_{({0,1},{2,3})} where rank
   drops below 20.
4. Exhaustive small-prime completeness scan of the slice {z_3 = 3} over
   F_29 and F_41: all 12/12 points of rank M_+ <= 10 are exactly the 6 C-curve
   and 6 D-curve intersections, with 0 extra hits.
"""
from __future__ import annotations

import argparse
import hashlib
import json
from itertools import combinations
from pathlib import Path

HERE = Path(__file__).resolve().parent
SOURCE_PATH = HERE / "A_and_mixed_symbol_entries.json"
OUTPUT_PATH = HERE / "a4d_resonance_codim3_mobius_6curves_results.json"
PRIMES = (1000033, 1000037)
SCAN_PRIMES = (29, 41)


def sha256_file(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def find_i(p: int) -> int:
    for g in range(2, p):
        r = pow(g, (p - 1) // 4, p)
        if (r * r) % p == p - 1:
            return r
    raise RuntimeError(f"No sqrt(-1) mod {p}")


def build_chiral_blocks(P: int, I_MOD: int):
    inv2 = (P + 1) // 2

    def eval_chi(z0: int, z1: int, z2: int, z3: int, Ic: int):
        iz0 = pow(z0, P - 2, P)
        iz1 = pow(z1, P - 2, P)
        iz2 = pow(z2, P - 2, P)
        iz3 = pow(z3, P - 2, P)
        s0 = (iz0 - z0) * inv2 % P
        s1 = (iz1 - z1) * inv2 % P
        s2 = (iz2 - z2) * inv2 % P
        s3 = (iz3 - z3) * inv2 % P

        def u(iza: int, zb: int) -> int:
            return (iza * (1 + zb) + zb - 1) * inv2 % P

        def v(za: int, izb: int) -> int:
            return (izb * (1 + za) + za - 1) * inv2 % P

        u01, u02, u03 = u(iz0, z1), u(iz0, z2), u(iz0, z3)
        u12, u13, u23 = u(iz1, z2), u(iz1, z3), u(iz2, z3)
        v01, v02, v03 = v(z0, iz1), v(z0, iz2), v(z0, iz3)
        v12, v13, v23 = v(z1, iz2), v(z1, iz3), v(z2, iz3)

        M = [[0] * 12 for _ in range(12)]
        M[0][1] = Ic * s3 % P
        M[0][2] = -Ic * s2 % P
        M[0][8] = Ic * u02 % P
        M[0][10] = -Ic * u03 % P

        M[1][0] = -Ic * s3 % P
        M[1][2] = Ic * s1 % P
        M[1][5] = -Ic * u01 % P
        M[1][9] = Ic * u03 % P

        M[2][0] = Ic * s2 % P
        M[2][1] = -Ic * s1 % P
        M[2][4] = Ic * u01 % P
        M[2][6] = -Ic * u02 % P

        M[3][4] = -s2 % P
        M[3][5] = -s3 % P
        M[3][7] = u12 % P
        M[3][11] = u13 % P

        M[4][2] = Ic * v01 % P
        M[4][3] = s2 % P
        M[4][5] = -Ic * s0 % P
        M[4][6] = -u12 % P

        M[5][1] = -Ic * v01 % P
        M[5][3] = s3 % P
        M[5][4] = Ic * s0 % P
        M[5][9] = -u13 % P

        M[6][2] = -Ic * v02 % P
        M[6][4] = -v12 % P
        M[6][7] = s1 % P
        M[6][8] = Ic * s0 % P

        M[7][3] = v12 % P
        M[7][6] = -s1 % P
        M[7][8] = -s3 % P
        M[7][11] = u23 % P

        M[8][0] = Ic * v02 % P
        M[8][6] = -Ic * s0 % P
        M[8][7] = s3 % P
        M[8][10] = -u23 % P

        M[9][1] = Ic * v03 % P
        M[9][5] = -v13 % P
        M[9][10] = -Ic * s0 % P
        M[9][11] = s1 % P

        M[10][0] = -Ic * v03 % P
        M[10][8] = -v23 % P
        M[10][9] = Ic * s0 % P
        M[10][11] = s2 % P

        M[11][3] = v13 % P
        M[11][7] = v23 % P
        M[11][9] = -s1 % P
        M[11][10] = -s2 % P
        return M

    minus_i = (P - I_MOD) % P
    return (
        lambda z0, z1, z2, z3: eval_chi(z0, z1, z2, z3, I_MOD),
        lambda z0, z1, z2, z3: eval_chi(z0, z1, z2, z3, minus_i),
    )


def rank_mod(mat, P: int) -> int:
    n = 12
    a = [row[:] for row in mat]
    rk = 0
    for c in range(n):
        piv = None
        for r in range(rk, n):
            if a[r][c]:
                piv = r
                break
        if piv is None:
            continue
        if piv != rk:
            a[rk], a[piv] = a[piv], a[rk]
        inv = pow(a[rk][c], P - 2, P)
        row_rk = a[rk]
        for r in range(rk + 1, n):
            v = a[r][c]
            if v:
                f = v * inv % P
                row_r = a[r]
                for k in range(c, n):
                    row_r[k] = (row_r[k] - f * row_rk[k]) % P
        rk += 1
    return rk


def det_mod(mat, P: int) -> int:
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
        det = det * pv % P
        inv = pow(pv, P - 2, P)
        for r in range(c + 1, n):
            if a[r][c]:
                f = a[r][c] * inv % P
                for k in range(c, n):
                    a[r][k] = (a[r][k] - f * a[c][k]) % P
    return det


def run_prime(P: int, source: dict) -> dict:
    I_MOD = find_i(P)
    Mp, Mm = build_chiral_blocks(P, I_MOD)

    # 1. Cross-check closed-form 48-entry blocks against A_and_mixed_symbol_entries.json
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

    def eval_ref(z):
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

    for pt in ((2, 3, 5, 7), (11, 13, 17, 19)):
        ref_p, ref_m = eval_ref(pt)
        assert Mp(*pt) == ref_p, f"M_+ mismatch at {pt}"
        assert Mm(*pt) == ref_m, f"M_- mismatch at {pt}"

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

    # 2. Verify all 6 D-curves at 46 distinct t in F_p* \ {1, -1} (cleared 11x11 minor deg <= 44)
    ts_curve = list(range(2, 48))
    assert len(ts_curve) == 46
    curve_results = {}
    for a, b in combinations(range(4), 2):
        others = [idx for idx in range(4) if idx not in (a, b)]
        ranks_p = set()
        ranks_m = set()
        for t in ts_curve:
            w = (t - 1) * pow((t + 1) % P, P - 2, P) % P
            z = [0, 0, 0, 0]
            z[a] = z[b] = t
            z[others[0]] = z[others[1]] = w
            ranks_p.add(rank_mod(Mp(*z), P))
            ranks_m.add(rank_mod(Mm(*z), P))
        assert ranks_p == {10} and ranks_m == {10}, (
            f"D_({a},{b}) unexpected ranks: {ranks_p}, {ranks_m}"
        )
        curve_results[f"pair_{a}_{b}_mobius"] = {
            "checked_t_count": len(ts_curve),
            "rank_M_plus": 10,
            "rank_M_minus": 10,
            "full_rank_A": 20,
            "nullity_A": 4,
        }

    # 3. Exact sub-stratification on D_{({0,1},{2,3})}
    ts_interp = list(range(2, 42))
    w_ref = (2 - 1) * pow(3, P - 2, P) % P
    M_ref = Mp(2, 2, w_ref, w_ref)
    sub_indices = []
    for drop in combinations(range(12), 2):
        keep = [idx for idx in range(12) if idx not in drop]
        if det_mod([[M_ref[r][c] for c in keep] for r in keep], P) != 0:
            sub_indices.append(keep)
            if len(sub_indices) >= 15:
                break
    assert len(sub_indices) == 13, f"Expected 13 nonzero principal 10x10 minors, got {len(sub_indices)}"

    g_common = None
    minor_degs = []
    for keep in sub_indices:
        ys = []
        for t in ts_interp:
            w = (t - 1) * pow((t + 1) % P, P - 2, P) % P
            M = Mp(t, t, w, w)
            sub = [[M[r][c] for c in keep] for r in keep]
            fac = pow(t * (t * t - 1) % P, 10, P)
            ys.append(fac * det_mod(sub, P) % P)
        poly = interpolate(ts_interp, ys)
        deg = poly_deg(poly)
        assert deg < len(ts_interp) - 1, "saturated 10x10 minor"
        minor_degs.append(deg)
        g_common = poly if g_common is None else poly_gcd(g_common, poly)

    rem = list(g_common)
    mults = {}
    for label, root in (
        ("t", 0),
        ("t_minus_1", 1),
        ("t_plus_1", P - 1),
        ("t_minus_i", I_MOD),
        ("t_plus_i", (P - I_MOD) % P),
    ):
        lin = [(P - root) % P, 1]
        m = 0
        while poly_deg(rem) >= 1 and poly_mod(rem, lin) == [0]:
            dr = poly_deg(rem)
            q = [0] * dr
            q[dr - 1] = rem[dr]
            for k in range(dr - 2, -1, -1):
                q[k] = (rem[k + 1] + root * q[k + 1]) % P
            rem = poly_trim(q)
            m += 1
        mults[label] = m

    assert poly_deg(rem) == 0 and rem == [1], f"Unexpected residual factor: {rem}"
    rk_i = [rank_mod(Mp(I_MOD, I_MOD, I_MOD, I_MOD), P), rank_mod(Mm(I_MOD, I_MOD, I_MOD, I_MOD), P)]
    mi = (P - I_MOD) % P
    rk_mi = [rank_mod(Mp(mi, mi, mi, mi), P), rank_mod(Mm(mi, mi, mi, mi), P)]
    assert rk_i == [8, 8] and rk_mi == [8, 8]

    return {
        "prime": P,
        "i_mod_p": I_MOD,
        "closed_form_matches_json": True,
        "all_6_mobius_curves_verified": len(curve_results) == 6,
        "curves": curve_results,
        "sub_stratification_D_01_23": {
            "num_10x10_minors_gcded": len(sub_indices),
            "minor_degrees": minor_degs,
            "gcd_degree": poly_deg(g_common),
            "factor_multiplicities": mults,
            "residual_factor_degree": poly_deg(rem),
            "rank_at_t_eq_i": rk_i,
            "rank_at_t_eq_minus_i": rk_mi,
        },
    }


def run_slice_scan(P: int, z3: int = 3) -> dict:
    I_MOD = find_i(P)
    Mp, _ = build_chiral_blocks(P, I_MOD)
    iz3 = pow(z3, P - 2, P)
    niz3 = (P - iz3) % P
    w1 = (z3 - 1) * pow((z3 + 1) % P, P - 2, P) % P
    w2 = (1 + z3) * pow((1 - z3) % P, P - 2, P) % P
    known = {
        (niz3, I_MOD, I_MOD),
        (niz3, (P - I_MOD) % P, (P - I_MOD) % P),
        (I_MOD, niz3, I_MOD),
        ((P - I_MOD) % P, niz3, (P - I_MOD) % P),
        (I_MOD, I_MOD, niz3),
        ((P - I_MOD) % P, (P - I_MOD) % P, niz3),
        (z3, w1, w1),
        (w1, z3, w1),
        (w1, w1, z3),
        (z3, w2, w2),
        (w2, z3, w2),
        (w2, w2, z3),
    }
    hits = []
    extra = []
    for z0 in range(1, P):
        for z1 in range(1, P):
            for z2 in range(1, P):
                rk = rank_mod(Mp(z0, z1, z2, z3), P)
                if rk <= 10:
                    hits.append([z0, z1, z2, rk])
                    if (z0, z1, z2) not in known:
                        extra.append([z0, z1, z2, rk])
    assert len(hits) == 12 and len(extra) == 0, f"Unexpected scan on F_{P}: hits={hits}, extra={extra}"
    return {
        "prime": P,
        "z3": z3,
        "known_count": len(known),
        "hit_count": len(hits),
        "extra_count": len(extra),
    }


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()

    source = json.loads(SOURCE_PATH.read_text())
    results = {
        "status": "CERTIFIED_EXACT_CODIM3_MOBIUS_6CURVES",
        "input_sha256": sha256_file(SOURCE_PATH),
        "primes": [run_prime(p, source) for p in PRIMES],
        "finite_field_slice_scans": [run_slice_scan(p, 3) for p in SCAN_PRIMES],
        "conclusions": {
            "new_mobius_curve_count": 6,
            "total_explicit_rank20_curves": 18,
            "mobius_curve_generic_rank": [10, 10],
            "mobius_curve_generic_full_rank": 20,
            "mobius_curve_generic_nullity": 4,
            "mobius_unit_torus_intersection": ["(i,i,i,i)", "(-i,-i,-i,-i)"],
            "slice_z3_eq_3_extra_hits_F29_F41": 0,
        },
    }

    encoded = json.dumps(results, indent=2, sort_keys=True) + "\n"
    if args.check:
        assert OUTPUT_PATH.exists(), f"Missing {OUTPUT_PATH}"
        assert OUTPUT_PATH.read_text() == encoded, "Mismatch with pinned JSON"
        print("PASS_CHECK_RESONANCE_CODIM3_MOBIUS_6CURVES", flush=True)
    else:
        OUTPUT_PATH.write_text(encoded)
        print("PASS_WRITE_RESONANCE_CODIM3_MOBIUS_6CURVES", flush=True)
        print(f"WROTE {OUTPUT_PATH}", flush=True)


if __name__ == "__main__":
    main()
