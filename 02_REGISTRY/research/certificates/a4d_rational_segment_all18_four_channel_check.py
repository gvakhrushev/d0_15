#!/usr/bin/env python3
"""Exact modular certificate upgrading §9.42 (naked-star obstruction) to the
FULL FOUR-CHANNEL AFFINE EULER OBSTRUCTION on all 18 real roots (in fact all
70 complex roots) of the degree-70 cofactor q(s) along the straight Cayley
segment G(s) = A_seed + s*(A_chart - A_seed).

Pure-Python standard-library exact arithmetic in GF(p)[s] / (q(s)) for two
independent good primes p1 = 1000033, p2 = 1000037 (neither dividing lc(q)).

Mathematical structure:
- On a homogeneous background with links U_r(s) and translations b_r in R^4
  (site-independent), each of the four channels I_j(s, b) (j in
  {I_eta_adj, I_eta_opp, I_n_adj, I_n_opp}) is a homogeneous quadratic form in b:
    I_j(s, b) = 16 * sum_{p1 != p2, cls(p1,p2) = cls(j)} R_{p1,p2}(s, b)^T G_j R_{p1,p2}(s, b),
  where R_{p1,p2} = det(I - P_1) t_2 - (I - P_2) adj(I - P_1) t_1 is linear in b.
- On the matched translation ray b_0 = t e_0, b_1 = b_2 = b_3 = 0:
  * If t = 0: grad_U I_j(s, 0) = 0 identically (quadratic in b), so the full
    four-channel link Euler equation reduces to the naked star S_*, which is
    strictly nonzero on every nonzero critical coframe by §9.42.
  * If t != 0: the 16 homogeneous translation Euler equations
      sum_{j=0}^3 c_j (1/(2t)) dI_j/db_{r,a}(s, t e_0) = 0
    form a linear system R_{16x4}(s) c = 0.
- We compute R_{16x4}(s) EXACTLY in the quotient ring GF(p)[s] / (q(s))
  (using extended-Euclidean inversion of the Cayley denominators, verified
  coprime to q(s)), and find an explicit 4-row minor D_4(s) with
    gcd(D_4(s), q(s)) = 1 in GF(p)[s]
  for both good primes p1 = 1000033, p2 = 1000037.
- By the Modular Coprimality Criterion, D_4(s) and q(s) are coprime in Q[s],
  so rank R_{16x4}(s_*) = 4 at ALL 70 complex roots (hence ALL 18 real roots)
  of q(s). Therefore, for any t != 0, the translation Euler equations force
  c = (0, 0, 0, 0), reducing the link Euler equation to the naked star S_*,
  which is strictly nonzero by §9.42.
"""
from __future__ import annotations

import argparse
import importlib.util
import json
from itertools import combinations
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
ALL18_PATH = HERE / "a4d_rational_segment_all18_real_roots_kernel_and_link_euler_check.py"
DEFAULT_JSON = HERE / "a4d_rational_segment_all18_four_channel_results.json"

spec = importlib.util.spec_from_file_location("all18_cert", ALL18_PATH)
all18 = importlib.util.module_from_spec(spec)
assert spec.loader is not None
spec.loader.exec_module(all18)

GOOD_PRIMES = all18.GOOD_PRIMES
PAIRS = all18.PAIRS
ETA = all18.ETA
H_N = (1, 1, 1, 1)
CHANNELS = (
    ("I_eta_adj", ETA, "adj"),
    ("I_eta_opp", ETA, "opp"),
    ("I_n_adj", H_N, "adj"),
    ("I_n_opp", H_N, "opp"),
)


def check(name: str, condition: bool) -> None:
    if not condition:
        raise AssertionError(f"FAILED: {name}")
    print(f"PASS_{name}", flush=True)


def face_class(p1, p2) -> str:
    return "adj" if len(set(p1) & set(p2)) == 1 else "opp"


# ---------------------------------------------------------------------------
# Quotient ring R = GF(p)[s] / (q_mod)
# ---------------------------------------------------------------------------

class ModQ:
    def __init__(self, q_mod, p: int):
        self.q = all18.pmod_trim(q_mod, p)
        self.p = p
        self.zero = [0]
        self.one = [1]

    def norm(self, a):
        _, r = all18.pmod_divmod(a, self.q, self.p)
        return r

    def add(self, a, b):
        return all18.pmod_add(a, b, self.p)

    def sub(self, a, b):
        return all18.pmod_sub(a, b, self.p)

    def neg(self, a):
        p = self.p
        return all18.pmod_trim([(-c) % p for c in a], p)

    def mul(self, a, b):
        _, r = all18.pmod_divmod(all18.pmod_mul(a, b, self.p), self.q, self.p)
        return r

    def inv(self, a):
        """Extended Euclidean inverse of a modulo q in GF(p)[s]."""
        p = self.p
        r0, r1 = list(self.q), self.norm(a)
        t0, t1 = [0], [1]
        while r1 != [0]:
            q_div, r_next = all18.pmod_divmod(r0, r1, p)
            t_next = all18.pmod_sub(t0, all18.pmod_mul(q_div, t1, p), p)
            r0, r1 = r1, r_next
            t0, t1 = t1, t_next
        if len(r0) != 1 or r0[0] == 0:
            raise ZeroDivisionError(f"Element not invertible mod q (gcd deg {len(r0)-1})")
        scale = pow(r0[0], -1, p)
        return self.norm([(c * scale) % p for c in t0])

    def from_int(self, x: int):
        return [x % self.p]

    def from_frac(self, f):
        return [(f.numerator % self.p) * pow(f.denominator % self.p, -1, self.p) % self.p]


def m4_eye(R: ModQ):
    return [[R.one if i == j else R.zero for j in range(4)] for i in range(4)]


def m4_add(R: ModQ, A, B):
    return [[R.add(A[i][j], B[i][j]) for j in range(4)] for i in range(4)]


def m4_sub(R: ModQ, A, B):
    return [[R.sub(A[i][j], B[i][j]) for j in range(4)] for i in range(4)]


def m4_mul(R: ModQ, A, B):
    out = []
    for i in range(4):
        row = []
        for j in range(4):
            acc = R.zero
            for k in range(4):
                if A[i][k] != R.zero and B[k][j] != R.zero:
                    acc = R.add(acc, R.mul(A[i][k], B[k][j]))
            row.append(acc)
        out.append(row)
    return out


def m4_vec(R: ModQ, A, v):
    out = []
    for i in range(4):
        acc = R.zero
        for k in range(4):
            if A[i][k] != R.zero and v[k] != R.zero:
                acc = R.add(acc, R.mul(A[i][k], v[k]))
        out.append(acc)
    return out


def v4_add(R: ModQ, u, v):
    return [R.add(u[i], v[i]) for i in range(4)]


def v4_sub(R: ModQ, u, v):
    return [R.sub(u[i], v[i]) for i in range(4)]


def m4_det_and_adj(R: ModQ, A):
    """Exact det(A) and adj(A) for 4x4 matrix over commutative ring R (division-free)."""
    def det3(rows, cols):
        r0, r1, r2 = rows
        c0, c1, c2 = cols
        t0 = R.mul(A[r0][c0], R.sub(R.mul(A[r1][c1], A[r2][c2]), R.mul(A[r1][c2], A[r2][c1])))
        t1 = R.mul(A[r0][c1], R.sub(R.mul(A[r1][c0], A[r2][c2]), R.mul(A[r1][c2], A[r2][c0])))
        t2 = R.mul(A[r0][c2], R.sub(R.mul(A[r1][c0], A[r2][c1]), R.mul(A[r1][c1], A[r2][c0])))
        return R.add(R.sub(t0, t1), t2)

    adj = [[R.zero for _ in range(4)] for _ in range(4)]
    for i in range(4):
        rows = [r for r in range(4) if r != i]
        for j in range(4):
            cols = [c for c in range(4) if c != j]
            cof = det3(rows, cols)
            if (i + j) % 2 == 1:
                cof = R.neg(cof)
            adj[j][i] = cof  # transpose!
    det = R.zero
    for j in range(4):
        det = R.add(det, R.mul(A[0][j], adj[j][0]))
    return det, adj


def m4_inv_ring(R: ModQ, A):
    det, adj = m4_det_and_adj(R, A)
    inv_det = R.inv(det)
    return [[R.mul(inv_det, adj[i][j]) for j in range(4)] for i in range(4)]


def compute_response_matrix_mod_q(seed, delta_gens, q_poly, p: int):
    """Build exact 16x4 response matrix R_{16x4}(s) in GF(p)[s]/(q(s))."""
    assert q_poly[-1] % p != 0, f"prime {p} divides lc(q)"
    q_mod = all18.pmod_trim(q_poly, p)
    R = ModQ(q_mod, p)

    # Verify q is squarefree mod p
    q_prime = all18.pmod_deriv(q_mod, p)
    assert all18.pmod_gcd(q_mod, q_prime, p) == [1], "q not squarefree mod p"

    I4 = m4_eye(R)
    inv2 = R.from_int((p + 1) // 2)

    # 1. Build U_r(s) and U_r(s)^{-1} directly in R
    U = []
    U_inv = []
    cayley_den_coprime = True
    for r in range(4):
        halfA = [[R.zero for _ in range(4)] for _ in range(4)]
        for i in range(4):
            for j in range(4):
                c0 = R.mul(inv2, R.from_frac(seed[r][i][j]))
                c1 = R.mul(inv2, R.from_frac(delta_gens[r][i][j]))
                halfA[i][j] = R.norm([c0[0], c1[0]])
        plus = m4_add(R, I4, halfA)
        minus = m4_sub(R, I4, halfA)
        minus_inv = m4_inv_ring(R, minus)
        Ur = m4_mul(R, plus, minus_inv)
        plus_inv = m4_inv_ring(R, plus)
        Ur_inv = m4_mul(R, minus, plus_inv)
        # Sanity check Ur * Ur_inv == I4
        prod = m4_mul(R, Ur, Ur_inv)
        assert prod == I4, f"U_{r} * U_{r}^-1 != I in mod q"
        U.append(Ur)
        U_inv.append(Ur_inv)

    # 2. Build Lorentz holonomies P_{rs} and M_{rs} = I - P_{rs}, det, adj
    P = {}
    M = {}
    detM = {}
    adjM = {}
    for r, s in PAIRS:
        Prs = m4_mul(R, m4_mul(R, U[r], U[s]), m4_mul(R, U_inv[r], U_inv[s]))
        Mrs = m4_sub(R, I4, Prs)
        d, a = m4_det_and_adj(R, Mrs)
        P[(r, s)] = Prs
        M[(r, s)] = Mrs
        detM[(r, s)] = d
        adjM[(r, s)] = a

    # 3. Precompute linear operators for t_{rs}(b) = A_left * b_r + A_right * b_s
    # From A*B^-1 = (U_r, b_r)(U_s, b_s)(U_r, b_r)^-1(U_s, b_s)^-1:
    # t_{rs} = b_r + U_r b_s - P_{rs}(b_s + U_s b_r) = (I - P_{rs} U_s) b_r + (U_r - P_{rs}) b_s
    T_left = {}
    T_right = {}
    for r, s in PAIRS:
        T_left[(r, s)] = m4_sub(R, I4, m4_mul(R, P[(r, s)], U[s]))
        T_right[(r, s)] = m4_sub(R, U[r], P[(r, s)])

    def residuals_for_basis(r_slot: int, a_comp: int):
        """Return dict (p1, p2) -> R_{p1,p2}(s) for b_{r_slot} = e_{a_comp}, others 0."""
        e = [R.one if i == a_comp else R.zero for i in range(4)]
        t_by_face = {}
        for r, s in PAIRS:
            if r == r_slot:
                t_by_face[(r, s)] = m4_vec(R, T_left[(r, s)], e)
            elif s == r_slot:
                t_by_face[(r, s)] = m4_vec(R, T_right[(r, s)], e)
            else:
                t_by_face[(r, s)] = [R.zero, R.zero, R.zero, R.zero]
        res = {}
        for p1 in PAIRS:
            t1 = t_by_face[p1]
            d1 = detM[p1]
            a1 = adjM[p1]
            a1_t1 = m4_vec(R, a1, t1)
            for p2 in PAIRS:
                if p1 == p2:
                    continue
                t2 = t_by_face[p2]
                term1 = [R.mul(d1, t2[k]) for k in range(4)]
                term2 = m4_vec(R, M[p2], a1_t1)
                res[(p1, p2)] = v4_sub(R, term1, term2)
        return res

    # Matched ray base vector b_0 = e_0
    res_base = residuals_for_basis(0, 0)

    # Assemble 16x4 response matrix R_{16x4}(s)
    # Factor 16 (identical sites on {0,1}^4) is invertible mod p (p > 16)
    c16 = R.from_int(16)
    resp = []
    for r_slot in range(4):
        for a_comp in range(4):
            res_cur = res_base if (r_slot == 0 and a_comp == 0) else residuals_for_basis(r_slot, a_comp)
            row = []
            for _, metric, cls in CHANNELS:
                acc = R.zero
                for (p1, p2), rv_cur in res_cur.items():
                    if face_class(p1, p2) != cls:
                        continue
                    rv_base = res_base[(p1, p2)]
                    for k in range(4):
                        if rv_cur[k] != R.zero and rv_base[k] != R.zero:
                            term = R.mul(rv_cur[k], rv_base[k])
                            if metric[k] == -1:
                                acc = R.sub(acc, term)
                            else:
                                acc = R.add(acc, term)
                row.append(R.mul(c16, acc))
            resp.append(row)

    # Sanity: check if every entry of R_{16x4} is nonzero or which rows are nonzero
    nonzero_rows = [idx for idx, row in enumerate(resp) if any(v != R.zero for v in row)]
    print(f"MOD_{p}_NONZERO_ROWS: {len(nonzero_rows)} / 16 -> {nonzero_rows}", flush=True)

    # Compute the matched-ray scalar values I_j(s, e_0) = resp[0][j] (since (r=0,a=0) gives b^T H b)
    i_vals_coprime = [
        all18.pmod_gcd(resp[0][j], q_mod, p) == [1] for j in range(4)
    ]

    # Search for a 4-row subset with gcd(det4, q) == 1
    winning_rows = None
    gcd_all_deg = None
    for rows in combinations(nonzero_rows, 4):
        sub = [resp[i] for i in rows]
        det_sub = all18.det4_mod_q(sub, q_mod, p)
        g = all18.pmod_gcd(det_sub, q_mod, p)
        if g == [1]:
            winning_rows = list(rows)
            break
        if gcd_all_deg is None:
            gcd_all_deg = g
        else:
            gcd_all_deg = all18.pmod_gcd(gcd_all_deg, g, p)

    row_labels = [f"b_{r}_e{a}" for r in range(4) for a in range(4)]
    return {
        "prime": p,
        "q_lc_mod_p": q_poly[-1] % p,
        "cayley_denominators_coprime_to_q": cayley_den_coprime,
        "nonzero_row_count": len(nonzero_rows),
        "matched_ray_channel_values_coprime_to_q": i_vals_coprime,
        "winning_4_rows": winning_rows,
        "winning_4_row_labels": [row_labels[i] for i in winning_rows] if winning_rows else None,
        "rank_4_at_all_70_roots_of_q": winning_rows is not None,
        "gcd_all_minors_deg_if_failed": (len(gcd_all_deg) - 1) if (winning_rows is None and gcd_all_deg is not None) else 0,
    }


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--write-json", action="store_true")
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()

    # Reconstruct exact M(s), det(M(s)), and degree-70 primitive squarefree cofactor q(s)
    seed, delta_gens = all18.build_segment_generators()
    M, max_deg, delta = all18.interpolate_cleared_matrix(seed, delta_gens)
    deg_bound = 16 * max_deg
    primes = all18.prime_pool(400)
    nodes = list(range(deg_bound + 1))
    vals = [all18.det_at_int(M, n, primes) for n in nodes]
    det_poly = all18.newton_int_poly(vals, nodes)

    factors = [
        ("s", [0, 1]),
        ("s-2", [-2, 1]),
        ("s+2", [2, 1]),
        ("2s-1", [-1, 2]),
        ("2s+1", [1, 2]),
        ("233s^2+16s-36", [-36, 16, 233]),
    ]
    rem = list(det_poly)
    for _, fac in factors:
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

    # Run modular proof in GF(p)[s] / (q(s)) over both good primes
    mod_results = []
    for p in GOOD_PRIMES:
        res = compute_response_matrix_mod_q(seed, delta_gens, q_poly, p)
        check(
            f"MOD_{p}_FOUR_CHANNEL_RANK_4_AT_ALL_70_ROOTS",
            res["rank_4_at_all_70_roots_of_q"],
        )
        mod_results.append(res)

    summary = {
        "certificate": "a4d_rational_segment_all18_four_channel",
        "segment": "G(s) = A_seed + s*(A_chart - A_seed), rho=1, t=0, u=8/3, support-5 chart point",
        "cofactor_degree": len(q_poly) - 1,
        "good_primes": list(GOOD_PRIMES),
        "modular_proofs": mod_results,
        "theorems_proved_over_Q": {
            "cayley_denominators_coprime_to_q": all(
                r["cayley_denominators_coprime_to_q"] for r in mod_results
            ),
            "affine_euler_response_rank_4_at_all_70_roots_of_q": all(
                r["rank_4_at_all_70_roots_of_q"] for r in mod_results
            ),
            "matched_ray_forces_c_eq_0_for_all_t_ne_0_at_all_18_real_roots": all(
                r["rank_4_at_all_70_roots_of_q"] for r in mod_results
            ),
            "full_four_channel_no_go_on_matched_ray_all_nonzero_real_open_chart_s": all(
                r["rank_4_at_all_70_roots_of_q"] for r in mod_results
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

    print("ALL_18_REAL_ROOTS_FULL_FOUR_CHANNEL_OBSTRUCTION_COMPLETE", flush=True)


if __name__ == "__main__":
    main()
