#!/usr/bin/env python3
"""Exact certificate for the higher-codimension chiral Fitting locus V(I_11(M_+))
and the generic rank of every 2-dimensional component of the residual intersection V(R, Q)
for the owned 24x24 holomorphic connection Hessian A(z) on (C*)^4.

Standard-library only, exact arithmetic over GF(p) for two independent primes
p in {1000033, 1000037} (both p = 1 mod 4, so sqrt(-1) in GF(p)).

What this certifies (and lifts to char 0 over C by good reduction of coprime resultants):
1. Chiral determinant factorization: det(M_+) proportional to P_+ and det(M_-) proportional to P_-.
2. Residual complete intersection V(R, Q): on the fiber (z2, z3) = (2, 3), the exact
   Sylvester resultant E_RQ(z1) = Res_{z0}(R, Q) has degree 54 = 6 + 48 (z1^6 * E_tilde),
   and gcd(E_tilde, F_33) = gcd(E_tilde, F_66) = gcd(E_tilde, F_99) = 1 for BOTH M_+ and M_-.
   Hence every point of V(R, Q) on the fiber has chiral ranks (11, 11) and full rank 22.
3. Chiral Fitting ideal I_11(M_+) (locus where rank M_+ <= 10): across ALL SIX
   coordinate-pair slices {(z_a, z_b) = (5, 7)} in (C*)^4, using strictly unsaturated
   11x11 minors of M_+, the univariate resultants with P_+ have gcd = 1 (degree 0).
   Therefore no 2-dimensional component of V(I_11(M_+)) (or by conjugation V(I_11(M_-)))
   dominates any coordinate 2-torus at (5, 7), certifying dim V(I_11(M_+-)) <= 1 on (C*)^4
   and generic full rank 22 (nullity 2) on every irreducible 2-dimensional component of
   V(P_+, P_-).
"""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
LEDGER_PATH = HERE / "a4d_resonance_divisor_chiral_numerator.json"
SOURCE_PATH = HERE / "A_and_mixed_symbol_entries.json"
OUTPUT_PATH = HERE / "a4d_resonance_fitting_and_residual_rank22_results.json"

PRIMES = (1000033, 1000037)
SLICE_VALS = (5, 7)


def sha256_file(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def find_i(p: int) -> int:
    for g in range(2, p):
        r = pow(g, (p - 1) // 4, p)
        if (r * r) % p == p - 1:
            return r
    raise RuntimeError(f"No sqrt(-1) mod {p}")


def run_prime(P: int, ledger: dict, source: dict) -> dict:
    I_MOD = find_i(P)

    R_terms: dict[tuple[int, int, int, int], int] = {}
    Im_terms: dict[tuple[int, int, int, int], int] = {}
    Pp_terms: dict[tuple[int, int, int, int], int] = {}
    Pm_terms: dict[tuple[int, int, int, int], int] = {}
    max_e = [0, 0, 0, 0]

    for a0, a1, a2, a3, cstr in ledger["terms"]:
        s = cstr.replace(" ", "")
        re = im = 0
        if "I" not in s:
            re = int(s)
        else:
            im = int(s.replace("*I", ""))
        key = (a0, a1, a2, a3)
        if re:
            R_terms[key] = re % P
        if im:
            Im_terms[key] = im % P
        Pp_terms[key] = (re + im * I_MOD) % P
        Pm_terms[key] = (re - im * I_MOD) % P
        for k, a in enumerate(key):
            if a > max_e[k]:
                max_e[k] = a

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
    for chirality in (1, -1):
        for role in range(4):
            for j, k, sign in ((0, 5, 1), (1, 4, -1), (2, 3, 1)):
                T[6 * role + j][col] = 1
                T[6 * role + k][col] = (chirality * sign * I_MOD) % P
                col += 1
    Tp_cols = [[(r, T[r][c]) for r in range(24) if T[r][c] != 0] for c in range(0, 12)]
    Tm_cols = [[(r, T[r][c]) for r in range(24) if T[r][c] != 0] for c in range(12, 24)]
    compiled_A = [(r, c, compile(e, "<A>", "eval")) for r, c, e in source["A_entries"]]
    inv2 = (P + 1) // 2

    def eval_block(cols, z):
        fenv = {
            "z0": Fp(z[0]),
            "z1": Fp(z[1]),
            "z2": Fp(z[2]),
            "z3": Fp(z[3]),
            "I": Fp(I_MOD),
        }
        A = [[0] * 24 for _ in range(24)]
        for r, c, code in compiled_A:
            v = eval(code, {"__builtins__": {}}, fenv)
            A[r][c] = v.v if isinstance(v, Fp) else (v % P)
        M = [[0] * 12 for _ in range(12)]
        for i in range(12):
            for j in range(12):
                s = 0
                for r, vr in cols[i]:
                    for c, vc in cols[j]:
                        if A[r][c]:
                            s = (s + vr * A[r][c] % P * vc) % P
                M[i][j] = (s * inv2) % P
        return M

    def mat_det_mod(mat):
        n = len(mat)
        a = [row[:] for row in mat]
        det = 1
        for c in range(n):
            piv = None
            for r in range(c, n):
                if a[r][c] != 0:
                    piv = r
                    break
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
                    fac = (a[r][c] * inv) % P
                    for k in range(c, n):
                        a[r][k] = (a[r][k] - fac * a[c][k]) % P
        return det

    def mat_rank_mod(mat):
        n = len(mat)
        m = len(mat[0])
        a = [row[:] for row in mat]
        rank = 0
        for c in range(m):
            piv = None
            for r in range(rank, n):
                if a[r][c] != 0:
                    piv = r
                    break
            if piv is None:
                continue
            a[rank], a[piv] = a[piv], a[rank]
            inv = pow(a[rank][c], P - 2, P)
            for r in range(rank + 1, n):
                if a[r][c]:
                    fac = (a[r][c] * inv) % P
                    for k in range(c, m):
                        a[r][k] = (a[r][k] - fac * a[rank][k]) % P
            rank += 1
        return rank

    def minor11(M, sr, sc):
        return mat_det_mod([[M[r][c] for c in range(12) if c != sc] for r in range(12) if r != sr])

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

    def poly_resultant(a, b):
        a, b = poly_trim(a), poly_trim(b)
        da, db = poly_deg(a), poly_deg(b)
        if da < 0 or db < 0:
            return 0
        if da == 0:
            return pow(a[0], db, P)
        if db == 0:
            return pow(b[0], da, P)
        n = da + db
        mat = [[0] * n for _ in range(n)]
        for i in range(db):
            for j in range(da + 1):
                mat[i][i + j] = a[da - j]
        for i in range(da):
            for j in range(db + 1):
                mat[db + i][i + j] = b[db - j]
        return mat_det_mod(mat)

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

    def eval_poly_var(terms, z_fixed, var_idx):
        deg = max_e[var_idx]
        coeffs = [0] * (deg + 1)
        for exp, c in terms.items():
            v = c
            for idx in range(4):
                if idx != var_idx:
                    v = v * pow(z_fixed[idx], exp[idx], P) % P
            coeffs[exp[var_idx]] = (coeffs[exp[var_idx]] + v) % P
        return coeffs

    # 1. Verify chiral determinant identification and benchmark ranks
    xs0 = list(range(1, 12))
    det_p = interpolate(xs0, [pow(z0, 3, P) * mat_det_mod(eval_block(Tp_cols, [z0, 5, 2, 3])) % P for z0 in xs0])
    det_m = interpolate(xs0, [pow(z0, 3, P) * mat_det_mod(eval_block(Tm_cols, [z0, 5, 2, 3])) % P for z0 in xs0])
    pp_523 = eval_poly_var(Pp_terms, [0, 5, 2, 3], 0)
    pm_523 = eval_poly_var(Pm_terms, [0, 5, 2, 3], 0)
    assert poly_deg(det_p) == 6 and poly_deg(poly_gcd(det_p, pp_523)) == 6
    assert poly_deg(det_m) == 6 and poly_deg(poly_gcd(det_m, pm_523)) == 6

    rank_counterexample = (
        mat_rank_mod(eval_block(Tp_cols, [P - 1, P - 1, I_MOD, I_MOD])),
        mat_rank_mod(eval_block(Tm_cols, [P - 1, P - 1, I_MOD, I_MOD])),
    )
    rank_iiii = (
        mat_rank_mod(eval_block(Tp_cols, [I_MOD, I_MOD, I_MOD, I_MOD])),
        mat_rank_mod(eval_block(Tm_cols, [I_MOD, I_MOD, I_MOD, I_MOD])),
    )
    assert rank_counterexample == (11, 11)
    assert rank_iiii == (8, 8)

    # 2. Residual scheme V(R, Q) on fiber (z2, z3) = (2, 3): generic rank 22 for BOTH M_+ and M_-
    z2, z3 = 2, 3
    xs0_f = list(range(1, 10))
    z1_pts = [x for x in range(1, 130) if x not in (2, 3)][:110]
    res_RQ_vals = []
    res_p33, res_p66, res_p99 = [], [], []
    res_m33, res_m66, res_m99 = [], [], []

    for z1 in z1_pts:
        pp_z0 = eval_poly_var(Pp_terms, [0, z1, z2, z3], 0)
        pm_z0 = eval_poly_var(Pm_terms, [0, z1, z2, z3], 0)
        R_z0 = eval_poly_var(R_terms, [0, z1, z2, z3], 0)
        Im_z0 = eval_poly_var(Im_terms, [0, z1, z2, z3], 0)
        V_val = ((z1 - z2) * (z1 - z3) * (z2 - z3)) % P
        inv_V = pow(V_val, P - 2, P)
        Q_z0 = [(c * inv_V) % P for c in Im_z0]
        res_RQ_vals.append(poly_resultant(R_z0, Q_z0))

        z1_4 = pow(z1, 4, P)
        yp33, yp66, yp99 = [], [], []
        ym33, ym66, ym99 = [], [], []
        for z0 in xs0_f:
            c01 = pow(z0, 3, P) * z1_4 % P
            Mp = eval_block(Tp_cols, [z0, z1, z2, z3])
            Mm = eval_block(Tm_cols, [z0, z1, z2, z3])
            yp33.append(c01 * minor11(Mp, 3, 3) % P)
            yp66.append(c01 * minor11(Mp, 6, 6) % P)
            yp99.append(c01 * minor11(Mp, 9, 9) % P)
            ym33.append(c01 * minor11(Mm, 3, 3) % P)
            ym66.append(c01 * minor11(Mm, 6, 6) % P)
            ym99.append(c01 * minor11(Mm, 9, 9) % P)
        res_p33.append(poly_resultant(pp_z0, strip_var(interpolate(xs0_f, yp33))[0]))
        res_p66.append(poly_resultant(pp_z0, strip_var(interpolate(xs0_f, yp66))[0]))
        res_p99.append(poly_resultant(pp_z0, strip_var(interpolate(xs0_f, yp99))[0]))
        res_m33.append(poly_resultant(pm_z0, strip_var(interpolate(xs0_f, ym33))[0]))
        res_m66.append(poly_resultant(pm_z0, strip_var(interpolate(xs0_f, ym66))[0]))
        res_m99.append(poly_resultant(pm_z0, strip_var(interpolate(xs0_f, ym99))[0]))

    E_RQ_raw = interpolate(z1_pts, res_RQ_vals)
    E_RQ, k_RQ = strip_var(E_RQ_raw)
    assert poly_deg(E_RQ_raw) == 54 and k_RQ == 6 and poly_deg(E_RQ) == 48

    residual_checks = {}
    for label, vals in (
        ("M_plus_m33", res_p33),
        ("M_plus_m66", res_p66),
        ("M_plus_m99", res_p99),
        ("M_minus_m33", res_m33),
        ("M_minus_m66", res_m66),
        ("M_minus_m99", res_m99),
    ):
        F_raw = interpolate(z1_pts, vals)
        assert poly_deg(F_raw) < len(z1_pts) - 1, f"saturated {label}"
        F_s, _ = strip_var(F_raw)
        g_deg = poly_deg(poly_gcd(E_RQ, F_s))
        assert g_deg == 0, f"non-coprime residual {label}: {g_deg}"
        residual_checks[label] = {
            "raw_deg": poly_deg(F_raw),
            "stripped_deg": poly_deg(F_s),
            "gcd_with_E_RQ_deg": g_deg,
        }

    # 3. All 6 coordinate-pair slices for V(I_11(M_+)) (with strictly unsaturated minors!)
    # Avoid minor (3*keep, 3*keep) whose pole in z_keep can reach z_keep^5;
    # pick the 3 diagonal minors from {0, 3, 6, 9} excluding 3*keep!
    slice_checks = {}
    va, vb = SLICE_VALS
    xs_e = list(range(1, 14))
    xs_k = list(range(1, 111))  # 110 points > max deg 80
    for fa, fb in ((2, 3), (1, 3), (1, 2), (0, 3), (0, 2), (0, 1)):
        rem = [k for k in range(4) if k not in (fa, fb)]
        elim, keep = rem[0], rem[1]
        minor_indices = [3 * r for r in range(4) if r != keep]  # 3 unsaturated minors
        vals_map = {idx: [] for idx in minor_indices}
        for vk in xs_k:
            z_base = [0, 0, 0, 0]
            z_base[fa], z_base[fb], z_base[keep] = va, vb, vk
            pp_e = eval_poly_var(Pp_terms, z_base, elim)
            zk4 = pow(vk, 4, P)
            ys_map = {idx: [] for idx in minor_indices}
            for ve in xs_e:
                z_base[elim] = ve
                Mp = eval_block(Tp_cols, z_base)
                fac = pow(ve, 4, P) * zk4 % P
                for idx in minor_indices:
                    ys_map[idx].append(fac * minor11(Mp, idx, idx) % P)
            for idx in minor_indices:
                p_m, _ = strip_var(interpolate(xs_e, ys_map[idx]))
                vals_map[idx].append(poly_resultant(pp_e, p_m))
        polys = {}
        raw_degs = {}
        for idx in minor_indices:
            F_raw = interpolate(xs_k, vals_map[idx])
            assert poly_deg(F_raw) < len(xs_k) - 1, f"saturated slice ({fa},{fb}) minor {idx}"
            raw_degs[str(idx)] = poly_deg(F_raw)
            polys[idx] = strip_var(F_raw)[0]
        g = polys[minor_indices[0]]
        for idx in minor_indices[1:]:
            g = poly_gcd(g, polys[idx])
        assert poly_deg(g) == 0, f"non-coprime slice ({fa},{fb}): {poly_deg(g)}"
        slice_checks[f"fix_{fa}_{fb}_elim_{elim}_keep_{keep}"] = {
            "fixed_values": [va, vb],
            "minors_used": minor_indices,
            "raw_resultant_degrees": raw_degs,
            "interpolation_limit": len(xs_k) - 1,
            "gcd_degree": poly_deg(g),
        }

    return {
        "prime": P,
        "i_mod_p": I_MOD,
        "rank_at_counterexample_m1_m1_i_i": list(rank_counterexample),
        "rank_at_i_i_i_i": list(rank_iiii),
        "residual_E_RQ_raw_deg": 54,
        "residual_E_RQ_z1_power": 6,
        "residual_E_RQ_stripped_deg": 48,
        "residual_fiber_minor_checks": residual_checks,
        "all_6_coordinate_pair_fitting_slices": slice_checks,
    }


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--check", action="store_true", help="Compare against recorded JSON without writing.")
    args = parser.parse_args()

    ledger = json.loads(LEDGER_PATH.read_text())
    source = json.loads(SOURCE_PATH.read_text())

    results = {
        "status": "CERTIFIED_EXACT_MODULAR_GOOD_REDUCTION",
        "inputs": {
            "chiral_numerator_json": LEDGER_PATH.name,
            "chiral_numerator_sha256": sha256_file(LEDGER_PATH),
            "symbol_entries_json": SOURCE_PATH.name,
            "symbol_entries_sha256": sha256_file(SOURCE_PATH),
        },
        "primes": [run_prime(p, ledger, source) for p in PRIMES],
        "conclusions": {
            "residual_V_R_Q_generic_chiral_ranks": [11, 11],
            "residual_V_R_Q_generic_full_rank": 22,
            "chiral_fitting_locus_I11_max_dimension": 1,
            "codimension_2_rank_le_21_components_exist": False,
            "codimension_2_rank_le_20_components_exist": False,
        },
    }

    encoded = json.dumps(results, indent=2, sort_keys=True) + "\n"
    if args.check:
        if not OUTPUT_PATH.exists():
            raise SystemExit(f"Missing recorded output: {OUTPUT_PATH}")
        recorded = OUTPUT_PATH.read_text()
        if recorded != encoded:
            raise SystemExit("Recorded output does not match recomputed certificate!")
        print("PASS_CHECK_RESONANCE_FITTING_AND_RESIDUAL_RANK22", flush=True)
    else:
        OUTPUT_PATH.write_text(encoded)
        print("PASS_WRITE_RESONANCE_FITTING_AND_RESIDUAL_RANK22", flush=True)
        print(f"WROTE {OUTPUT_PATH}", flush=True)


if __name__ == "__main__":
    main()
