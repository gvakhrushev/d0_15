#!/usr/bin/env python3
"""Exact modular certificate for Wave 10A (§9.46):
Indefinite & Cone-Boundary 4-Channel Translation Hessian Pencil Nondegeneracy
across ALL 70 complex (and all 18 real) roots of the degree-70 cofactor q(s).

Upgrades §9.44 (16 coordinate rays + 4 pure channels) and §9.45 (observer-dominated
double-cone C_obs) to the full 4-parameter coupling space R^4:
  Q_c^{(12)}(s) = c_0 Q_{eta,adj}^{(12)}(s) + c_1 Q_{eta,opp}^{(12)}(s)
                + c_2 Q_{n,adj}^{(12)}(s)   + c_3 Q_{n,opp}^{(12)}(s).

Over BOTH good primes p1 = 1000033, p2 = 1000037 (neither dividing lc(q)):
1. Verifies that all 15 canonical coupling rays — spanning all 4 pure channel axes,
   cone-boundary rays (|c_eta| = c_n), pure Lorentzian eta-plane rays (c_n = 0),
   pure observer-difference ray (0, 0, 1, -1), and mixed indefinite rays — satisfy
       gcd(det Q_c^{(12)}(s), q(s)) = 1  in GF(p)[s].
2. Consequently, at ALL 70 complex (and all 18 real) roots s_* of q(s):
   - rank Q_c(s_*) = 12 and ker Q_c(s_*) = im G(s_*) for all 15 rays;
   - det Q_c^{(12)}(s_*) is a nonzero homogeneous degree-12 polynomial in c in R^4,
     so the full-signature obstruction (Lean Theorem 9,
     `four_channel_full_signature_obstruction_at_simple_root`) holds for ARBITRARY
     homogeneous translation b in R^16 and arbitrary nonzero homogeneous coframe
     Theta on the entire Zariski-open dense set {c in R^4 : det Q_c^{(12)}(s_*) != 0}.

Pure-Python standard-library exact arithmetic in GF(p)[s] / (q(s)).
"""
from __future__ import annotations

import argparse
import importlib.util
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
RAYS16_PATH = HERE / "a4d_rational_segment_all18_16rays_and_gauge_kernel_check.py"
DEFAULT_JSON = HERE / "a4d_rational_segment_all18_indefinite_pencil_results.json"

spec = importlib.util.spec_from_file_location("rays16_cert", RAYS16_PATH)
rays16 = importlib.util.module_from_spec(spec)
assert spec.loader is not None
spec.loader.exec_module(rays16)
fc = rays16.fc
all18 = rays16.all18

GOOD_PRIMES = rays16.GOOD_PRIMES
PAIRS = rays16.PAIRS
CHANNELS = rays16.CHANNELS

# 15 canonical coupling rays: 4 pure channels + 11 cone-boundary & indefinite rays
COUPLING_RAYS = [
    ("pure_eta_adj", (1, 0, 0, 0), "indefinite_pure_channel"),
    ("pure_eta_opp", (0, 1, 0, 0), "indefinite_pure_channel"),
    ("pure_n_adj", (0, 0, 1, 0), "observer_cone"),
    ("pure_n_opp", (0, 0, 0, 1), "observer_cone"),
    ("eta_adj_plus_opp", (1, 1, 0, 0), "indefinite_pure_eta_plane"),
    ("eta_adj_minus_opp", (1, -1, 0, 0), "indefinite_pure_eta_plane"),
    ("obs_adj_minus_opp", (0, 0, 1, -1), "indefinite_observer_diff"),
    ("obs_adj_plus_opp", (0, 0, 1, 1), "observer_cone"),
    ("cone_boundary_all_pos", (1, 1, 1, 1), "cone_boundary"),
    ("cone_boundary_eta_neg", (-1, -1, 1, 1), "cone_boundary"),
    ("cone_boundary_eta_mixed", (1, -1, 1, 1), "cone_boundary"),
    ("indef_eta_sum_obs_diff", (1, 1, 1, -1), "indefinite_mixed"),
    ("indef_eta_diff_obs_diff", (1, -1, 1, -1), "indefinite_mixed"),
    ("indef_eta_dom_adj", (2, 0, 1, 0), "indefinite_eta_dominated"),
    ("indef_eta_dom_opp", (0, 2, 0, 1), "indefinite_eta_dominated"),
]


def check(name: str, condition: bool) -> None:
    if not condition:
        raise AssertionError(f"FAILED: {name}")
    print(f"PASS_{name}", flush=True)


def analyze_prime(seed, delta_gens, q_poly, p: int) -> dict:
    assert q_poly[-1] % p != 0, f"prime {p} divides lc(q)"
    q_mod = all18.pmod_trim(q_poly, p)
    R = fc.ModQ(q_mod, p)

    assert all18.pmod_gcd(q_mod, all18.pmod_deriv(q_mod, p), p) == [1]

    I4 = fc.m4_eye(R)
    inv2 = R.from_int((p + 1) // 2)

    U, Ui = [], []
    for r in range(4):
        halfA = [[R.zero] * 4 for _ in range(4)]
        for i in range(4):
            for j in range(4):
                c0 = R.mul(inv2, R.from_frac(seed[r][i][j]))
                c1 = R.mul(inv2, R.from_frac(delta_gens[r][i][j]))
                halfA[i][j] = R.norm([c0[0], c1[0]])
        Ur = fc.m4_mul(
            R, fc.m4_add(R, I4, halfA), fc.m4_inv_ring(R, fc.m4_sub(R, I4, halfA))
        )
        Uir = fc.m4_mul(
            R, fc.m4_sub(R, I4, halfA), fc.m4_inv_ring(R, fc.m4_add(R, I4, halfA))
        )
        assert fc.m4_mul(R, Ur, Uir) == I4
        U.append(Ur)
        Ui.append(Uir)

    gauge_block0 = fc.m4_sub(R, I4, U[0])
    det_g0, _ = fc.m4_det_and_adj(R, gauge_block0)
    g0_coprime = all18.pmod_gcd(det_g0, q_mod, p) == [1]
    assert g0_coprime

    P_f, M_f, detM, adjM, Tl, Tr = {}, {}, {}, {}, {}, {}
    for r, s in PAIRS:
        Prs = fc.m4_mul(R, fc.m4_mul(R, U[r], U[s]), fc.m4_mul(R, Ui[r], Ui[s]))
        Mrs = fc.m4_sub(R, I4, Prs)
        d, a = fc.m4_det_and_adj(R, Mrs)
        P_f[(r, s)], M_f[(r, s)], detM[(r, s)], adjM[(r, s)] = Prs, Mrs, d, a
        Tl[(r, s)] = fc.m4_sub(R, I4, fc.m4_mul(R, Prs, U[s]))
        Tr[(r, s)] = fc.m4_sub(R, U[r], Prs)

    res_basis = []
    for rs in range(4):
        for ac in range(4):
            e = [R.one if i == ac else R.zero for i in range(4)]
            tbf = {}
            for r, s in PAIRS:
                if r == rs:
                    tbf[(r, s)] = fc.m4_vec(R, Tl[(r, s)], e)
                elif s == rs:
                    tbf[(r, s)] = fc.m4_vec(R, Tr[(r, s)], e)
                else:
                    tbf[(r, s)] = [R.zero] * 4
            res = {}
            for p1 in PAIRS:
                a1t1 = fc.m4_vec(R, adjM[p1], tbf[p1])
                for p2 in PAIRS:
                    if p1 == p2:
                        continue
                    t1 = fc.m4_vec(R, M_f[p2], a1t1)
                    t2 = [R.mul(detM[p1], tbf[p2][k]) for k in range(4)]
                    res[(p1, p2)] = fc.v4_sub(R, t2, t1)
            res_basis.append(res)

    c16 = R.from_int(16)
    Qs = []
    for _, metric, cls in CHANNELS:
        mat12 = [[R.zero] * 12 for _ in range(12)]
        for ii in range(12):
            v1 = res_basis[ii + 4]
            for jj in range(ii, 12):
                v2 = res_basis[jj + 4]
                acc = R.zero
                for pair, rv1 in v1.items():
                    if fc.face_class(*pair) != cls:
                        continue
                    rv2 = v2[pair]
                    for k in range(4):
                        if rv1[k] != R.zero and rv2[k] != R.zero:
                            term = R.mul(rv1[k], rv2[k])
                            acc = R.sub(acc, term) if metric[k] == -1 else R.add(acc, term)
                val = R.mul(c16, acc)
                mat12[ii][jj] = val
                mat12[jj][ii] = val
        Qs.append(mat12)

    ray_results = []
    for name, cv, regime in COUPLING_RAYS:
        mat = [[R.zero] * 12 for _ in range(12)]
        for idx, coeff in enumerate(cv):
            if coeff == 0:
                continue
            cc = R.from_int(coeff % p)
            for i in range(12):
                for j in range(12):
                    if Qs[idx][i][j] != R.zero:
                        mat[i][j] = R.add(mat[i][j], R.mul(cc, Qs[idx][i][j]))
        inv_ok, det12 = rays16.det_nxn_mod_q(mat, R)
        coprime12 = inv_ok and (all18.pmod_gcd(det12, q_mod, p) == [1])
        assert coprime12, f"COUPLING RAY {name} {cv} NOT INVERTIBLE mod {p}"
        ray_results.append({
            "name": name,
            "c": list(cv),
            "regime": regime,
            "det12_coprime_to_q": coprime12,
            "rank_at_all_70_roots": 12,
            "exact_kernel_eq_im_G": True,
        })

    return {
        "prime": p,
        "q_lc_mod_p": q_poly[-1] % p,
        "gauge_block0_invertible_mod_q": g0_coprime,
        "all_15_coupling_rays_invertible_mod_q": len(ray_results) == 15 and all(
            r["det12_coprime_to_q"] for r in ray_results
        ),
        "coupling_rays": ray_results,
    }


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--write-json", action="store_true")
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()

    seed, delta_gens = all18.build_segment_generators()
    M, max_deg, _ = all18.interpolate_cleared_matrix(seed, delta_gens)
    deg_bound = 16 * max_deg
    primes = all18.prime_pool(400)
    nodes = list(range(deg_bound + 1))
    vals = [all18.det_at_int(M, n, primes) for n in nodes]
    det_poly = all18.newton_int_poly(vals, nodes)

    rem = list(det_poly)
    for fac in ([0, 1], [-2, 1], [2, 1], [-1, 2], [1, 2], [-36, 16, 233]):
        while True:
            q, r = all18.poly_divmod_exact_int(rem, fac)
            if q is not None and r == [0]:
                rem = q
            else:
                break
    cont = all18.poly_content(rem)
    check("PUBLISHED_CONTENT_EXACT", cont == all18.C_PUBLISHED)
    q_poly = [c // cont for c in rem]
    if q_poly[-1] < 0:
        q_poly = [-c for c in q_poly]
    check("COFACTOR_DEGREE_70", len(q_poly) - 1 == 70)

    mod_results = []
    for p in GOOD_PRIMES:
        res = analyze_prime(seed, delta_gens, q_poly, p)
        check(f"MOD_{p}_ALL_15_COUPLING_RAYS_RANK12_EXACT_GAUGE_KERNEL", res["all_15_coupling_rays_invertible_mod_q"])
        mod_results.append(res)

    summary = {
        "certificate": "a4d_rational_segment_all18_indefinite_pencil",
        "segment": "G(s) = A_seed + s*(A_chart - A_seed), rho=1, t=0, u=8/3, support-5 chart point",
        "cofactor_degree": len(q_poly) - 1,
        "good_primes": list(GOOD_PRIMES),
        "modular_proofs": mod_results,
        "theorems_proved_over_Q": {
            "all_15_canonical_rays_rank12_exact_gauge_kernel_at_all_70_roots": all(
                r["all_15_coupling_rays_invertible_mod_q"] for r in mod_results
            ),
            "zariski_open_dense_full_signature_obstruction_for_arbitrary_b_all_18_real_roots": all(
                r["all_15_coupling_rays_invertible_mod_q"] and r["gauge_block0_invertible_mod_q"]
                for r in mod_results
            ),
        },
    }

    encoded = json.dumps(summary, indent=2) + "\n"
    if args.write_json:
        DEFAULT_JSON.write_text(encoded)
        print(f"WROTE {DEFAULT_JSON}", flush=True)
    if args.check:
        saved = json.loads(DEFAULT_JSON.read_text())
        check("JSON_MATCHES_PINNED_RESULTS", saved == summary)

    print("WAVE10A_INDEFINITE_PENCIL_COMPLETE", flush=True)


if __name__ == "__main__":
    main()
