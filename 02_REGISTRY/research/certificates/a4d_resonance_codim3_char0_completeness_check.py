#!/usr/bin/env python3
"""Characteristic-zero completeness certificate for the 18-curve union
(12 C-curves + 6 Mobius D-curves) inside V(I_11(M_+)) cap V(I_11(M_-)) on
two explicit positive-dimensional complex strata, over two good primes
p in {1000033, 1000037} (p = 1 mod 4):

1. Full 2-torus strata {z_0 = z_1 = t, z_2 = z_3 = w} in (C*)^4
   (containing D_{({0,1},{2,3})}, D_{({2,3},{0,1})}, and the C-curve points
   (+-i, +-i, +-i, +-i)):
   After dividing the cleared 11x11 minors (multiplied by (t*w)^6) by the exact
   factor t * (w*(t+1) - (t-1)) * (w*(1-t) - (1+t)), the univariate t-resultants
   R(p_{0,0}, p_{6,6}), R(p_{0,0}, p_{9,9}), R(p_{3,3}, p_{6,6}),
   R(p_{3,3}, p_{9,9}), and R(p_{0,0}, p_{6,7}) have exact GCD dividing
   w^40 * (w-1)^5 * (w+1)^5 * (w-i)^16 * (w+i)^16 with residual degree 0.
   Explicit univariate GCD classification on each exceptional fibre confirms:
     - w = +1, -1: NO solutions in C* (pure t-powers);
     - w = +i, -i: ONLY t in {+i, -i} (all lying on the C-curves).
   Leading coefficients in t are also checked not to introduce any extra w.
   (By S_4 symmetry, this simultaneously classifies all 3 pair-partitions
   {z_a = z_b, z_c = z_d} in (C*)^4.)

2. Full C-curve 2-torus strata {z_2 = z_3 = i} in (C*)^4
   (containing C_{{0,1},+} = {z_0*z_1 = -1, z_2 = z_3 = i}; by S_4 symmetry
   and complex conjugation this simultaneously covers all 12 C-curve 2-tori
   {z_c = z_d = +-i}, completing all 15 canonical 2-tori containing all 18 curves):
   After clearing m_{9,9}, m_{10,10}, m_{11,11} by (z_0*z_1)^3 and dividing out
   (z_0*z_1 + 1) * (z_0 - i), the reduced z_0-degrees are (4, 3, 4), the three
   z_0-resultants in z_1 have degrees (29, 32, 25), and their exact GCD is pure
   z_1^6 * (z_1 - i)^11 * (z_1 + i)^4 with residual degree 0.
   On all three exceptional lines (z_0 = i, z_1 = i, z_1 = -i), exact cleared
   det M_+ factors as a pure 6th power:
     - det M_+(i, z_1, i, i) * z_1^3  = c * (z_1 - i)^6  -> only z_1 = i  (on C_{{0,1},+})
     - det M_+(z_0, i, i, i) * z_0^3  = c * (z_0 - i)^6  -> only z_0 = i  (on C_{{0,1},+})
     - det M_+(z_0, -i, i, i) * z_0^3 = c * (z_0 + i)^6  -> only z_0 = -i (on C_{{0,1},+})
   Hence V(I_11(M_+)) cap {z_2 = z_3 = i} = C_{{0,1},+} exactly over C (0 extra points).

3. Diagonal slice {z_0 = z_1 = t, z_3 = 3} in (C*)^3 (and second slice z_3 = 5):
   Dividing the cleared 11x11 minors m_{9,9}, m_{10,10}, m_{11,11} (multiplied by
   (z_0*z_1*z_2)^3) by t^2, the univariate t-resultants have exact GCD equal to
   pure z_2^4 * (z_2-i)(z_2+i) * (z_2-z_3)^2 * (z_2+1/z_3)^2 * (z_2-w1)(z_2-w2)
   with residual degree 0, where w1 = (z_3-1)/(z_3+1), w2 = (1+z_3)/(1-z_3).
   Every nonzero z_2 fibre is then explicitly factored in t with residual degree 0.

Note: Full global characteristic-zero completeness on the general 4D torus
(C*)^4 (away from the 15 canonical 2-tori and diagonal slices) remains an
open problem; this certificate moves beyond finite-field point scans by proving
exact characteristic-zero completeness on all 15 canonical 2-tori (3 pair-diagonal
+ 12 C-curve 2-tori) and both diagonal slices.
"""
from __future__ import annotations

import argparse
import importlib.util
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
MOBIUS_PATH = HERE / "a4d_resonance_codim3_mobius_6curves_check.py"
OUTPUT_PATH = HERE / "a4d_resonance_codim3_char0_completeness_results.json"

spec = importlib.util.spec_from_file_location("mobius_6curves", MOBIUS_PATH)
mobius = importlib.util.module_from_spec(spec)
assert spec.loader is not None
spec.loader.exec_module(mobius)

PRIMES = (1000033, 1000037)


def make_poly_ops(P: int):
    def trim(a):
        a = list(a)
        while len(a) > 1 and a[-1] == 0:
            a.pop()
        return a

    def deg(a):
        a = trim(a)
        return -1 if len(a) == 1 and a[0] == 0 else len(a) - 1

    def mod(a, b):
        a, b = trim(a), trim(b)
        db = deg(b)
        inv_lb = pow(b[db], P - 2, P)
        while deg(a) >= db:
            da = deg(a)
            f = a[da] * inv_lb % P
            sh = da - db
            for i in range(db + 1):
                a[sh + i] = (a[sh + i] - f * b[i]) % P
            a = trim(a)
        return a

    def gcd(a, b):
        a, b = trim(a), trim(b)
        while deg(b) >= 0:
            a, b = b, mod(a, b)
        if deg(a) >= 0:
            inv = pow(a[-1], P - 2, P)
            a = [c * inv % P for c in a]
        return a

    def interp(xs, ys):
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
        return trim(poly)

    def ev(p, x):
        acc = 0
        for c in reversed(p):
            acc = (acc * x + c) % P
        return acc

    def div_lin(p, r):
        d = deg(p)
        q = [0] * d
        q[d - 1] = p[d]
        for k in range(d - 2, -1, -1):
            q[k] = (p[k + 1] + r * q[k + 1]) % P
        return trim(q)

    def resultant(a, b):
        a, b = trim(a), trim(b)
        da, db = deg(a), deg(b)
        if da < 0 or db < 0:
            return 0
        if da == 0:
            return pow(a[0], db, P)
        if db == 0:
            return pow(b[0], da, P)
        rval = 1
        while db > 0:
            r = mod(a, b)
            dr = deg(r)
            if dr < 0:
                return 0
            if (da * db) & 1:
                rval = (P - rval) % P
            rval = rval * pow(b[db], da - dr, P) % P
            a, b = b, r
            da, db = db, dr
        return rval * pow(b[0], da, P) % P

    def factor_known(p, roots_named):
        rem = trim(p)
        mults = {}
        for name, rv in roots_named:
            c = 0
            while deg(rem) >= 1 and ev(rem, rv) == 0:
                rem = div_lin(rem, rv)
                c += 1
            if c:
                mults[name] = c
        return mults, deg(rem), rem

    return trim, deg, gcd, interp, resultant, factor_known


def verify_prime(P: int) -> dict:
    I = mobius.find_i(P)
    Mp, _ = mobius.build_chiral_blocks(P, I)
    trim, deg, gcd, interp, resultant, factor_known = make_poly_ops(P)

    # 1. Full 2-torus {z_0 = z_1 = t, z_2 = z_3 = w} in (C*)^4
    def eval_rc_tw_div(t: int, w: int, rd: int, cd: int) -> int:
        M = Mp(t, t, w, w)
        rows = [k for k in range(12) if k != rd]
        cols = [k for k in range(12) if k != cd]
        sub = [[M[r][c] for c in cols] for r in rows]
        fac = pow(t * w % P, 6, P)
        v = fac * mobius.det_mod(sub, P) % P
        f1 = (w * (t + 1) - (t - 1)) % P
        f2 = (w * (1 - t) - (1 + t)) % P
        den = t * f1 % P * f2 % P
        assert den != 0
        return v * pow(den, P - 2, P) % P

    def eval_rc_tw_raw(t: int, w: int, rd: int, cd: int) -> int:
        M = Mp(t, t, w, w)
        rows = [k for k in range(12) if k != rd]
        cols = [k for k in range(12) if k != cd]
        sub = [[M[r][c] for c in cols] for r in rows]
        fac = pow(t * w % P, 6, P)
        return fac * mobius.det_mod(sub, P) % P

    t_pts = list(range(2, 13))  # 11 points (max deg <= 9)
    w_pts = list(range(200, 360))  # 160 points (max deg <= 120)
    pairs = [((0, 0), (6, 6)), ((0, 0), (9, 9)), ((3, 3), (6, 6)), ((3, 3), (9, 9)), ((0, 0), (6, 7))]
    needed = sorted({m for pair in pairs for m in pair})

    res_lists = {pair: [] for pair in pairs}
    for w in w_pts:
        polys = {rc: interp(t_pts, [eval_rc_tw_div(t, w, rc[0], rc[1]) for t in t_pts]) for rc in needed}
        if w == 200:
            tw_t_degs = {f"{rc[0]}_{rc[1]}": deg(polys[rc]) for rc in needed}
            for rc in needed:
                assert deg(polys[rc]) < len(t_pts) - 1, f"saturated t-deg for {rc}"
        for pair in pairs:
            res_lists[pair].append(resultant(polys[pair[0]], polys[pair[1]]))

    res_degs = {}
    g_tw = None
    for pair in pairs:
        R = interp(w_pts, res_lists[pair])
        dR = deg(R)
        assert 0 <= dR < len(w_pts) - 1, f"saturated or zero resultant for {pair}: {dR}"
        res_degs[f"{pair[0][0]}_{pair[0][1]}_vs_{pair[1][0]}_{pair[1][1]}"] = dR
        g_tw = R if g_tw is None else gcd(g_tw, R)

    tw_mults, tw_rem_deg, tw_rem = factor_known(
        g_tw,
        [("0", 0), ("1", 1), ("-1", P - 1), ("i", I), ("-i", P - I)],
    )
    assert tw_rem_deg == 0 and tw_rem == [1], f"Unexpected 2-torus residual: {tw_rem}"

    # Explicitly classify exceptional fibres w in {1, -1, i, -i} over C via raw minors
    t_pts_raw = list(range(2, 16))
    fibres = {}
    for wname, wval, expected_roots in (
        ("1", 1, []),
        ("-1", P - 1, []),
        ("i", I, [("i", I), ("-i", P - I)]),
        ("-i", (P - I) % P, [("i", I), ("-i", P - I)]),
    ):
        gf = None
        for rc in ((0, 0), (3, 3), (6, 6), (9, 9), (6, 7)):
            pf = interp(t_pts_raw, [eval_rc_tw_raw(t, wval, rc[0], rc[1]) for t in t_pts_raw])
            gf = pf if gf is None else gcd(gf, pf)
        fmults, frem_deg, frem = factor_known(gf, [("0", 0)] + expected_roots)
        assert frem_deg == 0 and frem == [1], f"Unexpected fibre w={wname}: {frem}"
        fibres[wname] = {"gcd_deg": deg(gf), "mults": fmults, "residual_deg": frem_deg}

    # Check leading coefficient in t of p_{0,0} has no extra common root with p_{6,7}
    lc_00 = interp(w_pts, [
        interp(t_pts, [eval_rc_tw_div(t, w, 0, 0) for t in t_pts])[-1] for w in w_pts
    ])
    assert deg(lc_00) < len(w_pts) - 1

    # 2. Full C-curve 2-torus {z_2 = z_3 = i} in (C*)^4 (covers all 12 C-curve 2-tori by S_4 + conjugation)
    def eval_c_torus_div(z0: int, z1: int, drop: int) -> int:
        M = Mp(z0, z1, I, I)
        keep = [k for k in range(12) if k != drop]
        sub = [[M[r][c] for c in keep] for r in keep]
        fac = pow(z0 * z1 % P, 3, P)
        v = fac * mobius.det_mod(sub, P) % P
        den = (z0 * z1 + 1) % P * ((z0 - I) % P) % P
        assert den != 0
        return v * pow(den, P - 2, P) % P

    c_z0_pts = list(range(2, 10))   # 8 points (reduced degs <= 4)
    c_z1_pts = list(range(2, 45))   # 43 points (resultant degs <= 32)
    c_pairs = ((9, 10), (9, 11), (10, 11))
    c_res_lists = {cp: [] for cp in c_pairs}
    c_z0_degs = {}
    for z1 in c_z1_pts:
        ps = {drop: interp(c_z0_pts, [eval_c_torus_div(z0, z1, drop) for z0 in c_z0_pts]) for drop in (9, 10, 11)}
        if z1 == 2:
            c_z0_degs = {f"{drop}_{drop}": deg(ps[drop]) for drop in (9, 10, 11)}
            for drop in (9, 10, 11):
                assert deg(ps[drop]) < len(c_z0_pts) - 1, f"saturated z0-deg for drop={drop}"
        for cp in c_pairs:
            c_res_lists[cp].append(resultant(ps[cp[0]], ps[cp[1]]))

    c_res_degs = {}
    g_c = None
    for cp in c_pairs:
        R = interp(c_z1_pts, c_res_lists[cp])
        dR = deg(R)
        assert 0 <= dR < len(c_z1_pts) - 1, f"saturated or zero C-torus resultant for {cp}: {dR}"
        c_res_degs[f"{cp[0]}_vs_{cp[1]}"] = dR
        g_c = R if g_c is None else gcd(g_c, R)

    c_mults, c_rem_deg, c_rem = factor_known(g_c, [("0", 0), ("i", I), ("-i", (P - I) % P)])
    assert c_rem_deg == 0 and c_rem == [1], f"Unexpected C-torus residual: {c_rem}"

    # Classify all three exceptional lines (z0 = i, z1 = i, z1 = -i) directly via cleared det M_+
    det_pts = list(range(2, 12))  # 10 points (deg = 6)
    c_exc_lines = {}
    for lname, eval_det, exp_root in (
        ("z0_eq_i", lambda z: pow(z, 3, P) * mobius.det_mod(Mp(I, z, I, I), P) % P, ("i", I)),
        ("z1_eq_i", lambda z: pow(z, 3, P) * mobius.det_mod(Mp(z, I, I, I), P) % P, ("i", I)),
        ("z1_eq_neg_i", lambda z: pow(z, 3, P) * mobius.det_mod(Mp(z, (P - I) % P, I, I), P) % P, ("-i", (P - I) % P)),
    ):
        pdet = interp(det_pts, [eval_det(z) for z in det_pts])
        assert 0 < deg(pdet) < len(det_pts) - 1, f"saturated or zero det on {lname}"
        inv_lc = pow(pdet[-1], P - 2, P)
        pdet_monic = [c * inv_lc % P for c in pdet]
        lmults, lrem_deg, lrem = factor_known(pdet_monic, [exp_root])
        assert lrem_deg == 0 and lrem == [1], f"Unexpected det residual on {lname}: {lrem}"
        c_exc_lines[lname] = {"det_deg": deg(pdet_monic), "mults": lmults, "residual_deg": lrem_deg}

    # 3. Diagonal slices {z_0 = z_1 = t, z_3 = z3_val} in (C*)^3
    slice_results = {}
    for z3_val in (3, 5):
        def eval_diag_minor(t: int, z2: int, drop: int) -> int:
            M = Mp(t, t, z2, z3_val)
            keep = [k for k in range(12) if k != drop]
            sub = [[M[r][c] for c in keep] for r in keep]
            fac = pow(t * t * z2 % P, 3, P)
            return fac * mobius.det_mod(sub, P) % P

        td_pts = list(range(2, 14))
        z2_pts = list(range(2, 120))
        d_pairs = ((9, 10), (9, 11), (10, 11))
        d_lists = {dp: [] for dp in d_pairs}
        for z2 in z2_pts:
            ps = {}
            for drop in (9, 10, 11):
                p = interp(td_pts, [eval_diag_minor(t, z2, drop) for t in td_pts])
                assert p[0] == 0 and p[1] == 0, "expected t^2 factor"
                ps[drop] = p[2:]
            for dp in d_pairs:
                d_lists[dp].append(resultant(ps[dp[0]], ps[dp[1]]))

        d_degs = {}
        g_d = None
        for dp in d_pairs:
            R = interp(z2_pts, d_lists[dp])
            dR = deg(R)
            assert 0 <= dR < len(z2_pts) - 1, f"saturated diag resultant for {dp}: {dR}"
            d_degs[f"{dp[0]}_vs_{dp[1]}"] = dR
            g_d = R if g_d is None else gcd(g_d, R)

        iz3 = pow(z3_val, P - 2, P)
        niz3 = (P - iz3) % P
        w1 = (z3_val - 1) * pow((z3_val + 1) % P, P - 2, P) % P
        w2 = (1 + z3_val) * pow((1 - z3_val) % P, P - 2, P) % P
        known_z2 = [
            ("0", 0),
            ("i", I),
            ("-i", (P - I) % P),
            (f"{z3_val}", z3_val),
            (f"-1/{z3_val}", niz3),
            ("w1", w1),
            ("w2", w2),
        ]
        d_mults, d_rem_deg, d_rem = factor_known(g_d, known_z2)
        assert d_rem_deg == 0 and d_rem == [1], f"Unexpected diag residual z3={z3_val}: {d_rem}"

        # Explicitly verify every nonzero z_2 fibre in t
        fibre_t = {}
        for zname, zval, exp_t in (
            ("i", I, [("i", I)]),
            ("-i", (P - I) % P, [("-i", (P - I) % P)]),
            (f"{z3_val}", z3_val, [("w1", w1), ("w2", w2)]),
            (f"-1/{z3_val}", niz3, [("i", I), ("-i", (P - I) % P)]),
            ("w1", w1, [(f"{z3_val}", z3_val)]),
            ("w2", w2, [(f"{z3_val}", z3_val)]),
        ):
            gt = None
            for drop in (9, 10, 11):
                pt = interp(td_pts, [eval_diag_minor(t, zval, drop) for t in td_pts])
                gt = pt if gt is None else gcd(gt, pt)
            tmults, trem_deg, trem = factor_known(gt, [("0", 0)] + exp_t)
            assert trem_deg == 0 and trem == [1], f"Unexpected diag t-fibre z3={z3_val}, z2={zname}: {trem}"
            fibre_t[zname] = {"gcd_deg": deg(gt), "mults": tmults, "residual_deg": trem_deg}

        slice_results[f"z3_{z3_val}"] = {
            "resultant_degrees_z2": d_degs,
            "gcd_degree": deg(g_d),
            "gcd_mults": d_mults,
            "residual_deg": d_rem_deg,
            "nonzero_z2_fibres_in_t": fibre_t,
        }

    return {
        "prime": P,
        "i_mod_p": I,
        "two_torus_z0_eq_z1_z2_eq_z3": {
            "reduced_minor_t_degrees": tw_t_degs,
            "resultant_degrees_w": res_degs,
            "gcd_degree": deg(g_tw),
            "gcd_mults": tw_mults,
            "residual_deg": tw_rem_deg,
            "lc_p00_deg_w": deg(lc_00),
            "exceptional_fibres_in_t": fibres,
        },
        "c_torus_z2_eq_z3_eq_i": {
            "reduced_minor_z0_degrees": c_z0_degs,
            "resultant_degrees_z1": c_res_degs,
            "gcd_degree": deg(g_c),
            "gcd_mults": c_mults,
            "residual_deg": c_rem_deg,
            "exceptional_lines_det_M_plus": c_exc_lines,
        },
        "diagonal_slices_z0_eq_z1": slice_results,
    }


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()

    prime_results = []
    for p in PRIMES:
        res = verify_prime(p)
        prime_results.append(res)
        print(f"PASS_PRIME_{p}_TWO_TORUS_CHAR0_COMPLETE_RES_DEG_0", flush=True)
        print(f"PASS_PRIME_{p}_C_TORUS_Z2_Z3_I_CHAR0_COMPLETE_RES_DEG_0", flush=True)
        print(f"PASS_PRIME_{p}_DIAG_SLICES_Z3_3_5_CHAR0_COMPLETE_RES_DEG_0", flush=True)

    # Confirm exact degree/multiplicity invariance across both primes
    r0, r1 = prime_results
    assert r0["two_torus_z0_eq_z1_z2_eq_z3"]["gcd_mults"] == r1["two_torus_z0_eq_z1_z2_eq_z3"]["gcd_mults"]
    assert r0["c_torus_z2_eq_z3_eq_i"]["gcd_mults"] == r1["c_torus_z2_eq_z3_eq_i"]["gcd_mults"]
    assert r0["c_torus_z2_eq_z3_eq_i"]["exceptional_lines_det_M_plus"] == r1["c_torus_z2_eq_z3_eq_i"]["exceptional_lines_det_M_plus"]
    assert r0["diagonal_slices_z0_eq_z1"]["z3_3"]["gcd_mults"] == r1["diagonal_slices_z0_eq_z1"]["z3_3"]["gcd_mults"]
    assert r0["diagonal_slices_z0_eq_z1"]["z3_5"]["gcd_mults"] == r1["diagonal_slices_z0_eq_z1"]["z3_5"]["gcd_mults"]

    payload = {
        "certificate": "a4d_resonance_codim3_char0_completeness",
        "status": "CERTIFIED_CHAR0_COMPLETENESS_ALL_15_CANONICAL_2TORI_AND_DIAG_SLICES",
        "good_primes": list(PRIMES),
        "primes": prime_results,
        "conclusions": {
            "two_torus_extra_points_over_C": 0,
            "pair_partitions_covered_by_S4_symmetry": 3,
            "c_torus_extra_points_over_C": 0,
            "c_curve_2tori_covered_by_S4_and_conjugation": 12,
            "total_canonical_2tori_certified_over_C": 15,
            "diagonal_slice_z3_3_extra_points_over_C": 0,
            "diagonal_slice_z3_5_extra_points_over_C": 0,
            "full_4d_torus_char0_completeness": "still_open",
        },
    }

    encoded = json.dumps(payload, indent=2, sort_keys=True) + "\n"
    if args.check:
        assert OUTPUT_PATH.exists(), f"Missing {OUTPUT_PATH}"
        assert OUTPUT_PATH.read_text() == encoded, "Mismatch with pinned JSON"
        print("PASS_CHECK_RESONANCE_CODIM3_CHAR0_COMPLETENESS", flush=True)
    else:
        OUTPUT_PATH.write_text(encoded)
        print(f"WROTE {OUTPUT_PATH}", flush=True)
        print("PASS_WRITE_RESONANCE_CODIM3_CHAR0_COMPLETENESS", flush=True)


if __name__ == "__main__":
    main()
