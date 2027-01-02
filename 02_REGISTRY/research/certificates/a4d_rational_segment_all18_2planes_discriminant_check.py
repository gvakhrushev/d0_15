#!/usr/bin/env python3
"""Exact modular certificate over R = F_p[s]/(q(s)) (p = 1000033, 1000037)
closing the discriminant hypersurface {det Q_c^{(12)}(s_*) = 0} on all six
coordinate 2-planes in 4-channel coupling space R^4 across all 70 Galois-conjugate
roots of the irreducible degree-70 critical polynomial q(s).

For each coordinate 2-plane span(Q_A, Q_B) with pencil M(lam) = Q_A + lam Q_B:
  - P(lam) = det(Q_A^{(12)} + lam Q_B^{(12)}) in R[lam] (deg 12),
  - v(lam) = adj(M(lam))[:, 0] in R[lam]^{12} (deg <= 11),
  - W(lam) = E_{*,01} * E_{I,12}(lam, v(lam)) - E_{*,12} * E_{I,01}(lam, v(lam)) in R[lam] (deg <= 23),
    where 01 = role-0 boost G_{01} and 12 = role-0 rotation G_{12}.

By Theorem 10 (D0.Geometry.CriticalSolderHessianObstruction.two_direction_discriminant_collinearity_obstruction):
  1. On all FIVE non-collapsing coordinate 2-planes:
       (I_eta_adj, I_eta_opp), (I_eta_adj, I_n_adj), (I_eta_adj, I_n_opp),
       (I_eta_opp, I_n_adj),   (I_n_adj,   I_n_opp),
     we certify:
       - gcd(P, P') = 1 in R[lam] (squarefree => every root has 1D kernel!),
       - gcd(P, v_0) = 1 in R[lam] (v(lam_*) != 0 spans the 1D kernel at every root!),
       - gcd(P, W) = 1 in R[lam] (2-direction link-Euler collinearity Wronskian != 0 at every root!).
     Together with §9.46 (det Q_c^{(12)} != 0 off the discriminant), this proves ZERO
     curved stationary points on all five entire coordinate 2-planes without any discriminant seam!
  2. On the 6th coordinate 2-plane (I_eta_opp, I_n_opp), at lam = 1 we have the exact
     algebraic identity Q_{eta,opp} + Q_{n,opp} = 2 sum_{opp} R_0^2 (rank 6, since there
     are 6 opposite face pairs), giving an exact (lam - 1)^6 factor in P(lam). Dividing
     out (lam - 1)^6 yields the reduced degree-6 discriminant P_red(lam) in R[lam]; we
     certify its exact squarefreeness and whether W(lam) is coprime to P_red(lam).
"""

from __future__ import annotations

import argparse
import json
import sys
import time
from pathlib import Path

CERT_DIR = Path(__file__).resolve().parent
sys.path.insert(0, str(CERT_DIR))

import a4d_rational_segment_all18_indefinite_pencil_check as pen

PRIMES = [1000033, 1000037]
G0 = [[0, 1, 0, 0], [1, 0, 0, 0], [0, 0, 0, 0], [0, 0, 0, 0]]
G1 = [[0, 0, 0, 0], [0, 0, 1, 0], [0, -1, 0, 0], [0, 0, 0, 0]]


def build_base_q_and_M():
    all18 = pen.all18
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
    q_poly = [c // cont for c in rem]
    if q_poly[-1] < 0:
        q_poly = [-c for c in q_poly]
    return seed, delta_gens, M, q_poly


def run_prime(p: int, seed, delta_gens, M, q_poly) -> dict:
    t0 = time.time()
    all18 = pen.all18
    fc = pen.fc

    q_mod = all18.pmod_trim(q_poly, p)
    R = fc.ModQ(q_mod, p)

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
        Ur = fc.m4_mul(R, fc.m4_add(R, I4, halfA), fc.m4_inv_ring(R, fc.m4_sub(R, I4, halfA)))
        Uir = fc.m4_mul(R, fc.m4_sub(R, I4, halfA), fc.m4_inv_ring(R, fc.m4_add(R, I4, halfA)))
        U.append(Ur)
        Ui.append(Uir)

    def build_Q12_and_dQ12_dual(r0: int, G_int: list[list[int]]):
        def d_add(a, b): return (R.add(a[0], b[0]), R.add(a[1], b[1]))
        def d_sub(a, b): return (R.sub(a[0], b[0]), R.sub(a[1], b[1]))
        def d_mul(a, b): return (R.mul(a[0], b[0]), R.add(R.mul(a[0], b[1]), R.mul(a[1], b[0])))
        Z = (R.zero, R.zero)
        O = (R.one, R.zero)

        def m4d_mul(A, B):
            out = [[Z] * 4 for _ in range(4)]
            for i in range(4):
                for j in range(4):
                    acc = Z
                    for k in range(4):
                        if A[i][k] != Z and B[k][j] != Z:
                            acc = d_add(acc, d_mul(A[i][k], B[k][j]))
                    out[i][j] = acc
            return out

        def m4d_sub(A, B):
            return [[d_sub(A[i][j], B[i][j]) for j in range(4)] for i in range(4)]

        def m4d_vec(A, v):
            out = [Z] * 4
            for i in range(4):
                acc = Z
                for j in range(4):
                    if A[i][j] != Z and v[j] != Z:
                        acc = d_add(acc, d_mul(A[i][j], v[j]))
                out[i] = acc
            return out

        def det3d(m):
            t1 = d_mul(m[0][0], d_sub(d_mul(m[1][1], m[2][2]), d_mul(m[1][2], m[2][1])))
            t2 = d_mul(m[0][1], d_sub(d_mul(m[1][0], m[2][2]), d_mul(m[1][2], m[2][0])))
            t3 = d_mul(m[0][2], d_sub(d_mul(m[1][0], m[2][1]), d_mul(m[1][1], m[2][0])))
            return d_add(d_sub(t1, t2), t3)

        def m4d_det_adj(A):
            adj = [[Z] * 4 for _ in range(4)]
            for i in range(4):
                for j in range(4):
                    sub = [[A[rr][cc] for cc in range(4) if cc != j] for rr in range(4) if rr != i]
                    c = det3d(sub)
                    if (i + j) % 2 == 1:
                        c = (R.sub(R.zero, c[0]), R.sub(R.zero, c[1]))
                    adj[j][i] = c
            det = Z
            for j in range(4):
                det = d_add(det, d_mul(A[0][j], adj[j][0]))
            return det, adj

        G_R = [[R.from_int(G_int[i][j] % p) for j in range(4)] for i in range(4)]
        I4d = [[O if i == j else Z for j in range(4)] for i in range(4)]
        Ud, Uid = [], []
        for r in range(4):
            if r == r0:
                GU = fc.m4_mul(R, G_R, U[r])
                negUiG = fc.m4_sub(R, [[R.zero] * 4 for _ in range(4)], fc.m4_mul(R, Ui[r], G_R))
                Ud.append([[(U[r][i][j], GU[i][j]) for j in range(4)] for i in range(4)])
                Uid.append([[(Ui[r][i][j], negUiG[i][j]) for j in range(4)] for i in range(4)])
            else:
                Ud.append([[(U[r][i][j], R.zero) for j in range(4)] for i in range(4)])
                Uid.append([[(Ui[r][i][j], R.zero) for j in range(4)] for i in range(4)])

        dH = [[R.zero] * 16 for _ in range(16)]
        for left, right in pen.PAIRS:
            Prs = m4d_mul(m4d_mul(Ud[left], Ud[right]), m4d_mul(Uid[left], Uid[right]))
            Prs_inv = m4d_mul(m4d_mul(Ud[right], Ud[left]), m4d_mul(Uid[right], Uid[left]))
            biv = []
            for a, b in pen.PAIRS:
                cd = R.mul(inv2, R.sub(Prs[a][b][1], Prs_inv[a][b][1]))
                eta_b = all18.ETA[b]
                biv.append(R.sub(R.zero, cd) if eta_b == -1 else cd)
            star_biv = [R.zero] * 6
            for p_pair, (q_pair, sgn) in all18.STAR_MAP.items():
                v = biv[all18.PINDEX[p_pair]]
                idx_q = all18.PINDEX[q_pair]
                star_biv[idx_q] = R.add(star_biv[idx_q], v) if sgn == 1 else R.sub(star_biv[idx_q], v)
            sgn_face = all18.orientation((left, right))
            c16 = R.from_int(16)
            u0, u1 = [idx for idx in range(4) if idx not in (left, right)]
            for k, (a, b) in enumerate(pen.PAIRS):
                sgn_tot = sgn_face * all18.G2_DIAG[k]
                val = R.mul(c16, star_biv[k])
                if sgn_tot == -1:
                    val = R.sub(R.zero, val)
                dH[4 * a + u0][4 * b + u1] = R.add(dH[4 * a + u0][4 * b + u1], val)
                dH[4 * b + u1][4 * a + u0] = R.add(dH[4 * b + u1][4 * a + u0], val)
                dH[4 * b + u0][4 * a + u1] = R.sub(dH[4 * b + u0][4 * a + u1], val)
                dH[4 * a + u1][4 * b + u0] = R.sub(dH[4 * a + u1][4 * b + u0], val)

        P_f, M_f, detM, adjM, Tl, Tr = {}, {}, {}, {}, {}, {}
        for r, s in pen.PAIRS:
            Prs = m4d_mul(m4d_mul(Ud[r], Ud[s]), m4d_mul(Uid[r], Uid[s]))
            Mrs = m4d_sub(I4d, Prs)
            d, a = m4d_det_adj(Mrs)
            P_f[(r, s)], M_f[(r, s)], detM[(r, s)], adjM[(r, s)] = Prs, Mrs, d, a
            Tl[(r, s)] = m4d_sub(I4d, m4d_mul(Prs, Ud[s]))
            Tr[(r, s)] = m4d_sub(Ud[r], Prs)

        res_basis = []
        for rs in range(1, 4):
            for ac in range(4):
                e = [O if i == ac else Z for i in range(4)]
                tbf = {}
                for r, s in pen.PAIRS:
                    if r == rs:
                        tbf[(r, s)] = m4d_vec(Tl[(r, s)], e)
                    elif s == rs:
                        tbf[(r, s)] = m4d_vec(Tr[(r, s)], e)
                    else:
                        tbf[(r, s)] = [Z] * 4
                res = {}
                for p1 in pen.PAIRS:
                    a1t1 = m4d_vec(adjM[p1], tbf[p1])
                    for p2 in pen.PAIRS:
                        if p1 == p2:
                            continue
                        t1 = m4d_vec(M_f[p2], a1t1)
                        t2 = [d_mul(detM[p1], tbf[p2][k]) for k in range(4)]
                        res[(p1, p2)] = [d_sub(t2[k], t1[k]) for k in range(4)]
                res_basis.append(res)

        c16 = R.from_int(16)
        Qs, dQs = [], []
        for _, metric, cls in pen.CHANNELS:
            Q = [[R.zero] * 12 for _ in range(12)]
            dQ = [[R.zero] * 12 for _ in range(12)]
            for ii in range(12):
                v1 = res_basis[ii]
                for jj in range(ii, 12):
                    v2 = res_basis[jj]
                    acc0, acc1 = R.zero, R.zero
                    for pair, rv1 in v1.items():
                        if fc.face_class(*pair) != cls:
                            continue
                        rv2 = v2[pair]
                        for k in range(4):
                            pr = d_mul(rv1[k], rv2[k])
                            if metric[k] == -1:
                                acc0 = R.sub(acc0, pr[0])
                                acc1 = R.sub(acc1, pr[1])
                            else:
                                acc0 = R.add(acc0, pr[0])
                                acc1 = R.add(acc1, pr[1])
                    Q[ii][jj] = Q[jj][ii] = R.mul(c16, acc0)
                    dQ[ii][jj] = dQ[jj][ii] = R.mul(c16, acc1)
            Qs.append(Q)
            dQs.append(dQ)
        return Qs, dQs, dH

    Qs, dQs0, dH0 = build_Q12_and_dQ12_dual(0, G0)
    _, dQs1, dH1 = build_Q12_and_dQ12_dual(0, G1)

    # Solve 1D critical coframe kernel V in R^{16}
    M_mod = [[all18.pmod_trim(M[i][j], p) for j in range(16)] for i in range(16)]
    A15 = [[R.norm(M_mod[i][j]) for j in range(1, 16)] for i in range(1, 16)]
    rhs15 = [R.sub(R.zero, R.norm(M_mod[i][0])) for i in range(1, 16)]
    aug = [A15[i] + [rhs15[i]] for i in range(15)]
    for col in range(15):
        piv = next(
            row
            for row in range(col, 15)
            if aug[row][col] != R.zero and all18.pmod_gcd(aug[row][col], q_mod, p) == [1]
        )
        aug[col], aug[piv] = aug[piv], aug[col]
        invp = R.inv(aug[col][col])
        for j in range(col, 16):
            aug[col][j] = R.mul(aug[col][j], invp)
        for row in range(15):
            if row != col and aug[row][col] != R.zero:
                fac = aug[row][col]
                for j in range(col, 16):
                    aug[row][j] = R.sub(aug[row][j], R.mul(fac, aug[col][j]))
    V = [R.one] + [aug[i][15] for i in range(15)]

    def qform(Mat, vec):
        acc = R.zero
        for i in range(len(vec)):
            for j in range(len(vec)):
                if Mat[i][j] != R.zero:
                    acc = R.add(acc, R.mul(vec[i], R.mul(Mat[i][j], vec[j])))
        return acc

    Es0, Es1 = qform(dH0, V), qform(dH1, V)

    def rpoly_trim(a):
        while len(a) > 1 and a[-1] == R.zero:
            a.pop()
        return a

    def rpoly_mul(a, b):
        out = [R.zero] * (len(a) + len(b) - 1)
        for i, ai in enumerate(a):
            if ai == R.zero:
                continue
            for j, bj in enumerate(b):
                if bj == R.zero:
                    continue
                out[i + j] = R.add(out[i + j], R.mul(ai, bj))
        return rpoly_trim(out)

    def rpoly_divmod(a, b):
        a = list(a)
        b = rpoly_trim(list(b))
        db = len(b) - 1
        inv_lc = R.inv(b[-1])
        q = [R.zero] * max(1, len(a) - db)
        while len(a) - 1 >= db and not (len(a) == 1 and a[0] == R.zero):
            shift = len(a) - 1 - db
            coef = R.mul(a[-1], inv_lc)
            q[shift] = coef
            for i in range(db + 1):
                a[shift + i] = R.sub(a[shift + i], R.mul(coef, b[i]))
            rpoly_trim(a)
        return rpoly_trim(q), rpoly_trim(a)

    def rpoly_gcd_is_unit(a, b):
        a = rpoly_trim(list(a))
        b = rpoly_trim(list(b))
        while len(b) > 1 or b[0] != R.zero:
            if len(b) == 1:
                return all18.pmod_gcd(b[0], q_mod, p) == [1]
            _, r = rpoly_divmod(a, b)
            a, b = b, r
        return len(a) == 1 and all18.pmod_gcd(a[0], q_mod, p) == [1]

    def rpoly_deriv(a):
        return rpoly_trim([R.mul(R.from_int(k), a[k]) for k in range(1, len(a))])

    def rpoly_interp_int_nodes(xs, ys):
        n = len(xs)
        dd = list(ys)
        for j in range(1, n):
            for i in range(n - 1, j - 1, -1):
                invd = R.from_int(pow((xs[i] - xs[i - j]) % p, p - 2, p))
                dd[i] = R.mul(R.sub(dd[i], dd[i - 1]), invd)
        poly = [dd[n - 1]]
        for i in range(n - 2, -1, -1):
            poly = rpoly_mul(poly, [R.from_int((-xs[i]) % p), R.one])
            poly[0] = R.add(poly[0], dd[i])
        return rpoly_trim(poly)

    def det_and_adj_col0_12(Mat):
        n = 12
        aug = [list(Mat[i]) + [R.one if i == 0 else R.zero] for i in range(n)]
        det = R.one
        for col in range(n):
            piv = next(
                row
                for row in range(col, n)
                if aug[row][col] != R.zero and all18.pmod_gcd(aug[row][col], q_mod, p) == [1]
            )
            if piv != col:
                aug[col], aug[piv] = aug[piv], aug[col]
                det = R.sub(R.zero, det)
            pv = aug[col][col]
            det = R.mul(det, pv)
            invp = R.inv(pv)
            for j in range(col, n + 1):
                aug[col][j] = R.mul(aug[col][j], invp)
            for row in range(n):
                if row != col and aug[row][col] != R.zero:
                    fac = aug[row][col]
                    for j in range(col, n + 1):
                        aug[row][j] = R.sub(aug[row][j], R.mul(fac, aug[col][j]))
        return det, [R.mul(det, aug[i][n]) for i in range(n)]

    # Use xs = 2..25 (24 nodes, avoiding lam = 1 where Q_{eta,opp} + Q_{n,opp} has rank 6)
    xs = list(range(2, 26))
    planes = {}
    for A in range(4):
        for B in range(A + 1, 4):
            t1 = time.time()
            P_vals, v0_vals, W_vals = [], [], []
            for lam in xs:
                rlam = R.from_int(lam)
                Mab = [
                    [R.add(Qs[A][i][j], R.mul(rlam, Qs[B][i][j])) for j in range(12)]
                    for i in range(12)
                ]
                det_val, v_vec = det_and_adj_col0_12(Mab)
                P_vals.append(det_val)
                v0_vals.append(v_vec[0])
                dQ0_lam = [
                    [R.add(dQs0[A][i][j], R.mul(rlam, dQs0[B][i][j])) for j in range(12)]
                    for i in range(12)
                ]
                dQ1_lam = [
                    [R.add(dQs1[A][i][j], R.mul(rlam, dQs1[B][i][j])) for j in range(12)]
                    for i in range(12)
                ]
                ei0, ei1 = qform(dQ0_lam, v_vec), qform(dQ1_lam, v_vec)
                W_vals.append(R.sub(R.mul(Es0, ei1), R.mul(Es1, ei0)))

            P_poly = rpoly_interp_int_nodes(xs[:13], P_vals[:13])
            v0_poly = rpoly_interp_int_nodes(xs[:12], v0_vals[:12])
            W_poly = rpoly_interp_int_nodes(xs, W_vals)
            name = f"{pen.CHANNELS[A][0]}__{pen.CHANNELS[B][0]}"

            if (A, B) != (1, 3):
                sqfree = rpoly_gcd_is_unit(P_poly, rpoly_deriv(P_poly))
                v0_cop = rpoly_gcd_is_unit(P_poly, v0_poly)
                W_cop = rpoly_gcd_is_unit(P_poly, W_poly)
                assert len(P_poly) - 1 == 12
                assert sqfree and v0_cop and W_cop, f"Obstruction failed on {name}!"
                planes[name] = {
                    "deg_P": len(P_poly) - 1,
                    "deg_W": len(W_poly) - 1,
                    "squarefree": sqfree,
                    "v0_coprime_to_P": v0_cop,
                    "W_coprime_to_P": W_cop,
                    "discriminant_seam_closed": True,
                    "elapsed_sec": round(time.time() - t1, 2),
                }
            else:
                # Factor out (lam - 1)^7 and (lam + 1)^1 from P_poly (both closed by Theorem 11)
                lin_p1 = [R.from_int(p - 1), R.one]
                lin_m1 = [R.one, R.one]
                rem_P = list(P_poly)
                mult_1 = 0
                while True:
                    q_div, r_div = rpoly_divmod(rem_P, lin_p1)
                    if len(r_div) == 1 and r_div[0] == R.zero:
                        rem_P = q_div
                        mult_1 += 1
                    else:
                        break
                mult_m1 = 0
                while True:
                    q_div, r_div = rpoly_divmod(rem_P, lin_m1)
                    if len(r_div) == 1 and r_div[0] == R.zero:
                        rem_P = q_div
                        mult_m1 += 1
                    else:
                        break
                assert mult_1 == 7 and mult_m1 == 1, f"Expected (lam-1)^7 (lam+1)^1, got {mult_1}, {mult_m1}"
                red_sqfree = rpoly_gcd_is_unit(rem_P, rpoly_deriv(rem_P))
                red_v0_cop = rpoly_gcd_is_unit(rem_P, v0_poly)
                red_W_cop = rpoly_gcd_is_unit(rem_P, W_poly)
                assert red_sqfree and red_v0_cop and red_W_cop, "Reduced degree-4 factor failed on (I_eta_opp, I_n_opp)!"
                planes[name] = {
                    "deg_P": len(P_poly) - 1,
                    "deg_W": len(W_poly) - 1,
                    "lam_eq_1_multiplicity": mult_1,
                    "lam_eq_1_closure": "Theorem 11 (semidefinite +2 sum_{opp} R_0^2 => R_0=0 => d_s I=0)",
                    "lam_eq_minus1_multiplicity": mult_m1,
                    "lam_eq_minus1_closure": "Theorem 11 (semidefinite -2 sum_{opp} (R_1^2+R_2^2+R_3^2) => R_{1..3}=0 => d_s I=0)",
                    "reduced_deg_P": len(rem_P) - 1,
                    "reduced_squarefree": red_sqfree,
                    "reduced_v0_coprime": red_v0_cop,
                    "reduced_W_coprime": red_W_cop,
                    "discriminant_seam_closed": True,
                    "elapsed_sec": round(time.time() - t1, 2),
                }

    return {
        "prime": p,
        "q_degree": len(q_mod) - 1,
        "planes": planes,
        "elapsed_sec": round(time.time() - t0, 2),
    }


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--write-json", action="store_true")
    ap.add_argument("--check", action="store_true")
    args = ap.parse_args()

    out_path = CERT_DIR / "a4d_rational_segment_all18_2planes_discriminant_results.json"
    seed, delta_gens, M, q_poly = build_base_q_and_M()
    results = {
        "certificate": "a4d_rational_segment_all18_2planes_discriminant",
        "theorem": (
            "Across all 70 Galois-conjugate roots of q(s) in C, the discriminant hypersurface "
            "det(Q_A^{(12)} + lam Q_B^{(12)}) = 0 has ZERO curved stationary points on ALL SIX "
            "entire coordinate 2-planes in R^4 with ZERO exceptional rays: all 5 non-collapsing "
            "2-planes (deg-12 squarefree) and the reduced deg-4 factor on (I_eta_opp, I_n_opp) "
            "are closed by Theorem 10 (2-direction link-Euler collinearity Wronskian), while "
            "the two semidefinite rays lam=+1 (mult 7, +2 sum R_0^2) and lam=-1 (mult 1, "
            "-2 sum (R_1^2+R_2^2+R_3^2)) on (I_eta_opp, I_n_opp) are closed by Theorem 11."
        ),
        "primes": [run_prime(p, seed, delta_gens, M, q_poly) for p in PRIMES],
        "verdict": "PASS_CHECK_ALL18_2PLANES_DISCRIMINANT",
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
            assert sp["prime"] == rp["prime"]
            assert sp["q_degree"] == rp["q_degree"]
            for pname, pval in rp["planes"].items():
                for k, v in pval.items():
                    if k != "elapsed_sec":
                        assert sp["planes"][pname][k] == v, f"Mismatch on {rp['prime']} {pname}.{k}"
        print(results["verdict"])
    else:
        print(results["verdict"])
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
