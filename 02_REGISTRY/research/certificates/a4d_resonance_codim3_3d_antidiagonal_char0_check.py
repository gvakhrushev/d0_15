#!/usr/bin/env python3
"""Exact char-0 1D completeness certificate for V(I_11(M_+)) on all six 3D
coordinate-anti-diagonal hypersurfaces H^-_{a,b} = {z_a z_b = -1} in (C*)^4.

By S_4 role-permutation symmetry of M_+(z_0, z_1, z_2, z_3), all six 3D
anti-diagonal hypersurfaces {z_a z_b = -1} are isomorphic to
    H^-_{0,1} = {(t, -t^{-1}, z_2, z_3) in (C*)^4}.

On H^-_{0,1}, we prove over Q(i) (and hence over C) that EVERY 1-dimensional
irreducible component of V(I_11(M_+)) cap H^-_{0,1} belongs to the known 6-curve
Mobius family C_{{a,b}, +-}, specifically the 4 curves lying in H^-_{0,1}:
  - C_{{0,1}, +}: {(t, -t^{-1}, i, i)}
  - C_{{0,1}, -}: {(t, -t^{-1}, -i, -i)}
  - C_{{2,3}, +}: {(i, i, z_2, -z_2^{-1})}   (here t = i, -t^{-1} = i, z_2 z_3 = -1)
  - C_{{2,3}, -}: {(-i, -i, z_2, -z_2^{-1})} (here t = -i, -t^{-1} = -i, z_2 z_3 = -1)

Proof architecture (rigorous char-0 via good-reduction primes p = 1000033, 1000037):
  Part 1 (Non-constant z_3 curves):
    Fix z_3 = 3 in Q*. Restrict the three 11x11 diagonal minors m_{k,k} (k = 9, 10, 11)
    of M_+(t, -t^{-1}, z_2, z_3) cleared by t^6 (z_2 z_3)^3 and stripped of minimal
    t-powers (min_td = 2, 1, 1) to obtain polynomials P_k(t, z_2; z_3) in Z[i][t, z_2, z_3].
    (a) Verify the exact (t, z_2)-Newton degree profiles of P_9, P_10, P_11 across 8
        distinct z_3 values in F_p, establishing the exact tropical Sylvester upper bound
        deg_{z_2}(Res_t(P_9, P_10)) <= 105 over Q(i)(z_3).
    (b) At z_3 = 3, certify that Res_t(P_9, P_10) attains the EXACT tropical bound
        deg_{z_2} = 105 (so lc_{z_2}(Res_t(P_9, P_10))(3) != 0 and no degree drop occurs
        in good reduction), and compute
            G(z_2) = gcd(Res_t(P_9, P_10), Res_t(P_9, P_11), Res_t(P_10, P_11))
        which has degree 7 and factors completely with residual degree 0 as
            z_2^3 * (z_2 - i) * (z_2 + i) * (z_2 + 1/3)^2.
    (c) For each nonzero root z_2 in {-1/3, i, -i}, compute gcd_t(P_9, P_10, P_11):
        - z_2 = -1/3: gcd_t factors completely as t * (t - i) * (t + i) (rem_deg = 0),
          corresponding exclusively to C_{{2,3}, +} and C_{{2,3}, -}.
        - z_2 = +i: gcd_t factors completely as t * (t - i) (rem_deg = 0), giving
          (i, i, i, 3), which has rank M_+ = 12 at z_3 = 3 (not in V(I_11(M_+))).
        - z_2 = -i: gcd_t factors completely as t * (t + i) (rem_deg = 0), giving
          (-i, -i, -i, 3), which has rank M_+ = 12 at z_3 = 3 (not in V(I_11(M_+))).
    (d) Check that no constant-z_2 vertical component exists at z_3 = 3 (the leading
        t-coefficients of P_9, P_10, P_11 are coprime in z_2).
    Hence EVERY 1D component of V(I_11(M_+)) cap H^-_{0,1} with non-constant z_3 is
    either C_{{2,3}, +} or C_{{2,3}, -}.

  Part 2 (Constant-z_3 curves):
    (a) Non-constant z_2, constant z_3 = c: if a 1D curve has z_3 = c and non-constant z_2,
        its intersection with z_2 = 3 (generic) would force det M_+(t, -t^{-1}, 3, c) = 0
        for some t; more strongly, since z_2 and z_3 are symmetric on H^-_{0,1}, by
        swapping z_2 <-> z_3 any curve with non-constant z_2 is already covered by Part 1!
        We ALSO directly certify constant-(z_2, z_3) curves (t varying freely):
        expanding D(t; z_2, z_3) = t^6 (z_2 z_3)^3 det M_+(t, -t^{-1}, z_2, z_3) = sum_{j=0}^{12} c_j(z_2, z_3) t^j,
        we compute
            G_exc(z_3) = gcd(Res_{z_2}(c_0, c_6), Res_{z_2}(c_0, c_5), Res_{z_2}(c_1, c_6))
        and certify that G_exc(z_3) has degree 26 and factors completely with rem_deg = 0 as
            z_3^{18} * (z_3 - i)^4 * (z_3 + i)^4.
    (b) On the ONLY two nonzero exceptional fibres z_3 = +i and z_3 = -i, the gcd in z_2
        of all t-coefficients c_0..c_12 factors completely with rem_deg = 0 as
        (z_2 - i)^2 (at z_3 = i) and (z_2 + i)^2 (at z_3 = -i), yielding EXCLUSIVELY
        C_{{0,1}, +} and C_{{0,1}, -}.
"""

from __future__ import annotations

import argparse
import json
import sys
import time
from pathlib import Path

CERT_DIR = Path(__file__).resolve().parent
sys.path.insert(0, str(CERT_DIR))

from a4d_resonance_codim3_char0_completeness_check import make_poly_ops
from a4d_resonance_codim3_mobius_6curves_check import build_chiral_blocks
from a4d_resonance_codim3_3d_diagonal_char0_check import tropical_sylvester_bound

PRIMES = [
    (1000033, 649529),
    (1000037, 320900),
]

MIN_TD = {9: 2, 10: 1, 11: 1}
T_SPAN = {9: 8, 10: 10, 11: 10}
EXPECTED_Z2_PROFILES = {
    9: [5, 6, 6, 6, 6, 6, 6, 6, 5],
    10: [4, 5, 5, 6, 6, 6, 6, 6, 6, 5, 5],
    11: [5, 5, 6, 6, 6, 6, 6, 6, 5, 5, 4],
}


def det_mod(M: list[list[int]], p: int) -> int:
    n = len(M)
    A = [row[:] for row in M]
    det = 1
    for col in range(n):
        piv = None
        for r in range(col, n):
            if A[r][col] % p != 0:
                piv = r
                break
        if piv is None:
            return 0
        if piv != col:
            A[col], A[piv] = A[piv], A[col]
            det = (-det) % p
        pv = A[col][col] % p
        det = (det * pv) % p
        inv = pow(pv, p - 2, p)
        for r in range(col + 1, n):
            if A[r][col] % p != 0:
                fac = (A[r][col] * inv) % p
                for c in range(col, n):
                    A[r][c] = (A[r][c] - fac * A[col][c]) % p
    return det


def rank_mod(M: list[list[int]], p: int) -> int:
    n = len(M)
    m = len(M[0])
    A = [row[:] for row in M]
    r = 0
    for col in range(m):
        piv = None
        for i in range(r, n):
            if A[i][col] % p != 0:
                piv = i
                break
        if piv is None:
            continue
        A[r], A[piv] = A[piv], A[r]
        inv = pow(A[r][col], p - 2, p)
        for c in range(col, m):
            A[r][c] = (A[r][c] * inv) % p
        for i in range(n):
            if i != r and A[i][col] % p != 0:
                fac = A[i][col]
                for c in range(col, m):
                    A[i][c] = (A[i][c] - fac * A[r][c]) % p
        r += 1
    return r


def minor_diag_mod(M: list[list[int]], k: int, p: int) -> int:
    sub = [[M[r][c] for c in range(12) if c != k] for r in range(12) if r != k]
    return det_mod(sub, p)


def run_prime(p: int, i_mod: int) -> dict:
    t0 = time.time()
    assert (i_mod * i_mod) % p == (p - 1) % p
    trim, deg, gcd, interp, resultant, factor_known = make_poly_ops(p)
    eval_mp, _ = build_chiral_blocks(p, i_mod)

    def eval_Pk_t(k: int, z2: int, z3: int) -> list[int]:
        # t^6 * (z2*z3)^3 * m_{k,k}(t, -1/t, z2, z3) has deg <= 12; strip t^{MIN_TD[k]}
        xs = list(range(2, 16))
        ys = []
        c3 = pow((z2 * z3) % p, 3, p)
        for t in xs:
            inv_t = pow(t, p - 2, p)
            M = eval_mp(t, (-inv_t) % p, z2, z3)
            val = minor_diag_mod(M, k, p)
            ys.append((val * pow(t, 6, p) % p * c3) % p)
        poly = interp(xs, ys)
        mt = MIN_TD[k]
        assert all(poly[j] == 0 for j in range(mt)), f"nonzero below min_td for k={k}"
        return trim(poly[mt:])

    def eval_det_t(z2: int, z3: int) -> list[int]:
        xs = list(range(2, 16))
        ys = []
        c3 = pow((z2 * z3) % p, 3, p)
        for t in xs:
            inv_t = pow(t, p - 2, p)
            M = eval_mp(t, (-inv_t) % p, z2, z3)
            d = det_mod(M, p)
            ys.append((d * pow(t, 6, p) % p * c3) % p)
        return interp(xs, ys)

    # 1. Verify exact (t, z2)-Newton profiles across 8 distinct z3 values
    z3_probe = [3, 5, 7, 11, 13, 17, 19, 23]
    z2_profile_nodes = [2, 3, 5, 7, 11, 13, 17, 19]
    profiles_match = True
    for z3 in z3_probe:
        for k in (9, 10, 11):
            t_polys = [eval_Pk_t(k, z2, z3) for z2 in z2_profile_nodes]
            span = T_SPAN[k]
            prof = []
            for d in range(span + 1):
                ys = [tp[d] if d < len(tp) else 0 for tp in t_polys]
                prof.append(deg(interp(z2_profile_nodes, ys)))
            if prof != EXPECTED_Z2_PROFILES[k]:
                profiles_match = False
    assert profiles_match, "Newton degree profile mismatch"

    trop_9_10 = tropical_sylvester_bound(EXPECTED_Z2_PROFILES[9], EXPECTED_Z2_PROFILES[10])
    trop_9_11 = tropical_sylvester_bound(EXPECTED_Z2_PROFILES[9], EXPECTED_Z2_PROFILES[11])
    trop_10_11 = tropical_sylvester_bound(EXPECTED_Z2_PROFILES[10], EXPECTED_Z2_PROFILES[11])
    assert (trop_9_10, trop_9_11, trop_10_11) == (105, 105, 114)

    # 2. At z3 = 3, interpolate Res_t(P_a, P_b) in z2 on safe nodes
    z3_fixed = 3
    # Verify leading t-coefficients of P9, P10, P11 are coprime in z2 at z3 = 3
    lc_polys = {}
    for k in (9, 10, 11):
        ys = []
        for z2 in z2_profile_nodes:
            tp = eval_Pk_t(k, z2, z3_fixed)
            ys.append(tp[T_SPAN[k]] if len(tp) > T_SPAN[k] else 0)
        lc_polys[k] = interp(z2_profile_nodes, ys)
    lc_gcd = gcd(gcd(lc_polys[9], lc_polys[10]), lc_polys[11])
    lc_mults, lc_rem_deg, _ = factor_known(lc_gcd, [("0", 0)])
    assert lc_rem_deg == 0 and lc_mults == {"0": 1}, f"Leading t-coefficients share nonzero z2 root: {lc_mults}, rem={lc_rem_deg}"

    # Collect 116 safe z2 nodes where leading t-coeffs of P9, P10, P11 are nonzero
    safe_z2 = []
    r9_10_vals, r9_11_vals, r10_11_vals = [], [], []
    cand = 2
    while len(safe_z2) < 116:
        if cand in (i_mod, (p - i_mod) % p, (p - pow(z3_fixed, p - 2, p)) % p):
            cand += 1
            continue
        p9 = eval_Pk_t(9, cand, z3_fixed)
        p10 = eval_Pk_t(10, cand, z3_fixed)
        p11 = eval_Pk_t(11, cand, z3_fixed)
        if deg(p9) == T_SPAN[9] and deg(p10) == T_SPAN[10] and deg(p11) == T_SPAN[11]:
            safe_z2.append(cand)
            r9_10_vals.append(resultant(p9, p10))
            r9_11_vals.append(resultant(p9, p11))
            r10_11_vals.append(resultant(p10, p11))
        cand += 1

    R9_10 = interp(safe_z2, r9_10_vals)
    R9_11 = interp(safe_z2, r9_11_vals)
    R10_11 = interp(safe_z2, r10_11_vals)
    deg_9_10, deg_9_11, deg_10_11 = deg(R9_10), deg(R9_11), deg(R10_11)
    assert deg_9_10 == trop_9_10 == 105, f"Expected exact tropical bound 105, got {deg_9_10}"

    G_z2 = gcd(gcd(R9_10, R9_11), R10_11)
    neg_inv_3 = (-pow(z3_fixed, p - 2, p)) % p
    known_z2 = [
        ("0", 0),
        ("i", i_mod),
        ("-i", (p - i_mod) % p),
        ("-1/3", neg_inv_3),
    ]
    z2_mults, z2_rem_deg, _ = factor_known(G_z2, known_z2)
    assert z2_rem_deg == 0, f"Unexpected z2 roots: rem_deg={z2_rem_deg}"
    assert z2_mults == {"0": 3, "i": 1, "-i": 1, "-1/3": 2}

    # 3. Inspect t-fibres at each nonzero root z2 in {-1/3, i, -i}
    t_fibres = {}
    known_t = [("0", 0), ("i", i_mod), ("-i", (p - i_mod) % p)]
    for name, z2_val in [("-1/3", neg_inv_3), ("i", i_mod), ("-i", (p - i_mod) % p)]:
        g_t = gcd(
            gcd(eval_Pk_t(9, z2_val, z3_fixed), eval_Pk_t(10, z2_val, z3_fixed)),
            eval_Pk_t(11, z2_val, z3_fixed),
        )
        t_mults, t_rem_deg, _ = factor_known(g_t, known_t)
        assert t_rem_deg == 0
        # Also verify rank of M_+ at each nonzero t-root
        ranks = {}
        for t_name, t_val in [("i", i_mod), ("-i", (p - i_mod) % p)]:
            if t_mults.get(t_name, 0) > 0:
                inv_t = pow(t_val, p - 2, p)
                M = eval_mp(t_val, (-inv_t) % p, z2_val, z3_fixed)
                ranks[t_name] = rank_mod(M, p)
        t_fibres[name] = {
            "gcd_deg": deg(g_t),
            "mults": t_mults,
            "rem_deg": t_rem_deg,
            "ranks_at_nonzero_t_roots": ranks,
        }

    # Check exact ranks: z2 = -1/3 gives rank 10 (C_{{2,3},+-}), while z2 = +-i gives rank 12 (spurious minor root)
    assert t_fibres["-1/3"]["ranks_at_nonzero_t_roots"] == {"i": 10, "-i": 10}
    assert t_fibres["i"]["ranks_at_nonzero_t_roots"] == {"i": 12}
    assert t_fibres["-i"]["ranks_at_nonzero_t_roots"] == {"-i": 12}

    # 4. Part 2: Constant-(z2, z3) curves (t varying freely) via Res_{z2}(c_0, c_6), (c_0, c_5), (c_1, c_6)
    z3_nodes = [2 + k for k in range(55)]
    z2_nodes = [2, 3, 5, 7, 11, 13, 17]
    r06_vals, r05_vals, r16_vals = [], [], []
    for z3 in z3_nodes:
        polys = [eval_det_t(z2, z3) for z2 in z2_nodes]
        c0 = interp(z2_nodes, [po[0] if len(po) > 0 else 0 for po in polys])
        c1 = interp(z2_nodes, [po[1] if len(po) > 1 else 0 for po in polys])
        c5 = interp(z2_nodes, [po[5] if len(po) > 5 else 0 for po in polys])
        c6 = interp(z2_nodes, [po[6] if len(po) > 6 else 0 for po in polys])
        r06_vals.append(resultant(c0, c6))
        r05_vals.append(resultant(c0, c5))
        r16_vals.append(resultant(c1, c6))

    R06 = interp(z3_nodes, r06_vals)
    R05 = interp(z3_nodes, r05_vals)
    R16 = interp(z3_nodes, r16_vals)
    G_exc = gcd(gcd(R06, R05), R16)
    known_z3 = [("0", 0), ("1", 1), ("-1", p - 1), ("i", i_mod), ("-i", (p - i_mod) % p)]
    exc_mults, exc_rem_deg, _ = factor_known(G_exc, known_z3)
    assert exc_rem_deg == 0
    assert exc_mults == {"0": 18, "i": 4, "-i": 4}

    # Check exact z2-fibres at the ONLY two nonzero exceptional z3 values: z3 = +i and z3 = -i
    exc_z2_fibres = {}
    for name, z3_val in [("i", i_mod), ("-i", (p - i_mod) % p)]:
        polys = [eval_det_t(z2, z3_val) for z2 in z2_nodes]
        g_all = None
        for j in range(13):
            cj = interp(z2_nodes, [po[j] if len(po) > j else 0 for po in polys])
            g_all = cj if g_all is None else gcd(g_all, cj)
        mults_f, rem_f, _ = factor_known(g_all, known_z3)
        assert rem_f == 0
        # Verify rank 10 at generic t = 5
        inv5 = pow(5, p - 2, p)
        rk = rank_mod(eval_mp(5, (-inv5) % p, z3_val, z3_val), p)
        assert rk == 10
        exc_z2_fibres[name] = {
            "gcd_deg": deg(g_all),
            "mults": mults_f,
            "rem_deg": rem_f,
            "generic_rank_at_t5": rk,
        }
    assert exc_z2_fibres["i"]["mults"] == {"i": 2}
    assert exc_z2_fibres["-i"]["mults"] == {"-i": 2}

    return {
        "prime": p,
        "i_mod_p": i_mod,
        "newton_profiles_verified_8_z3": profiles_match,
        "tropical_bounds": {"9_10": trop_9_10, "9_11": trop_9_11, "10_11": trop_10_11},
        "z3_eq_3_resultant_degrees": {"9_10": deg_9_10, "9_11": deg_9_11, "10_11": deg_10_11},
        "exact_tropical_bound_attained_9_10": deg_9_10 == trop_9_10,
        "lc_t_nonzero_roots_empty": lc_rem_deg == 0 and lc_mults == {"0": 1},
        "z3_eq_3_gcd_deg": deg(G_z2),
        "z3_eq_3_gcd_mults": z2_mults,
        "z3_eq_3_gcd_rem_deg": z2_rem_deg,
        "z3_eq_3_t_fibres": t_fibres,
        "constant_z2_z3_resultant_degrees": {"0_6": deg(R06), "0_5": deg(R05), "1_6": deg(R16)},
        "constant_z2_z3_gcd_deg": deg(G_exc),
        "constant_z2_z3_gcd_mults": exc_mults,
        "constant_z2_z3_gcd_rem_deg": exc_rem_deg,
        "exceptional_z3_fibres": exc_z2_fibres,
        "elapsed_sec": round(time.time() - t0, 2),
    }


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--write-json", action="store_true")
    ap.add_argument("--check", action="store_true")
    args = ap.parse_args()

    out_path = CERT_DIR / "a4d_resonance_codim3_3d_antidiagonal_char0_results.json"
    results = {
        "certificate": "a4d_resonance_codim3_3d_antidiagonal_char0",
        "theorem": (
            "Over C (char 0), on all six 3D coordinate-anti-diagonal hypersurfaces "
            "H^-_{a,b} = {z_a z_b = -1} in (C*)^4 (by S_4 symmetry from H^-_{0,1}), "
            "every 1D irreducible component of V(I_11(M_+)) cap H^-_{a,b} belongs to "
            "the 6-curve Mobius family C_{{c,d},+-} (specifically the 4 curves "
            "C_{{a,b},+-} and C_{{e,f},+-} lying in H^-_{a,b})."
        ),
        "primes": [run_prime(p, im) for p, im in PRIMES],
        "verdict": "PASS_CHECK_RESONANCE_CODIM3_3D_ANTIDIAGONAL_CHAR0",
    }

    if args.write_json:
        out_path.write_text(json.dumps(results, indent=2) + "\n", encoding="utf-8")
        print(f"Wrote {out_path}")
    if args.check:
        assert out_path.exists(), f"Missing {out_path}"
        saved = json.loads(out_path.read_text(encoding="utf-8"))
        for key in ("certificate", "theorem", "verdict"):
            assert saved[key] == results[key], f"Mismatch on {key}"
        assert len(saved["primes"]) == len(results["primes"])
        for sp, rp in zip(saved["primes"], results["primes"]):
            for k in rp:
                if k != "elapsed_sec":
                    assert sp[k] == rp[k], f"Mismatch on prime {rp['prime']} field {k}"
        print(results["verdict"])
    else:
        print(results["verdict"])
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
