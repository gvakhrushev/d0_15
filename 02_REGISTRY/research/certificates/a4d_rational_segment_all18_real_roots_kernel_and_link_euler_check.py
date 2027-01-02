#!/usr/bin/env python3
"""Exact classification of ALL 18 real roots of the degree-70 cofactor q(s)
on the support-5 straight Cayley segment (MEMO §9.39-§9.40 pre-registered attack).

Pure-Python standard-library exact arithmetic (no sympy required):
1. Reconstructs the exact cleared 16x16 symmetric polynomial solder Hessian
   M(s) = Delta(s) * H(s) in Z[s]^{16x16} (entry degree <= 12) directly from
   the Cayley segment G(s) = A_seed + s*(A_chart - A_seed).
2. Recovers det(M(s)) in Z[s] exactly via multi-prime CRT + Newton interpolation,
   verifies the exact valuation tuple [12, 16, 16, 18, 18, 16], published content
   C, chart-point det H(1), and the primitive squarefree degree-70 cofactor q(s).
3. Isolates all 18 distinct simple real roots of q(s) in disjoint rational open
   intervals inside open-chart components (Descartes / Vincent-Collins-Akritas).
4. Uses exact modular polynomial adjugate vectors V^{(k)}(s) = adj(M(s)) e_k
   over two independent good primes p1 = 1000033, p2 = 1000037 (neither dividing
   lc(q)) to prove in Q[s] (by the Modular Coprimality Criterion) at EVERY root
   s_* of q(s) — in particular ALL 18 real roots simultaneously:
   (a) rank M(s_*) = 15 (1D kernel ker H(s_*)),
   (b) gcd(V^{(k)}_k(s), q(s)) = 1 for an explicit index k, so V^{(k)}(s_*) != 0
       spans ker H(s_*),
   (c) gcd(det(reshape(V^{(k)}(s))), q(s)) = 1 (or exact factor classification),
       deciding nondegeneracy of every nonzero critical coframe at all 18 roots,
   (d) V^{(k)}(s_*)^T M'(s_*) V^{(k)}(s_*) = d'(s_*) V^{(k)}_k(s_*) != 0,
       proving every nonzero critical coframe has a strictly nonzero partial
       star-action link Euler derivative along the segment.
   Hence NO real open-chart point s != 0 on the entire straight Cayley segment
   is a naked-star stationary point with nonzero coframe.
"""
from __future__ import annotations

import argparse
import json
from fractions import Fraction
from itertools import combinations
from math import gcd
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
DEFAULT_JSON = (
    ROOT
    / "02_REGISTRY/research/certificates/"
    "a4d_rational_segment_all18_real_roots_kernel_and_link_euler_results.json"
)

C_PUBLISHED = 3117343613342156762592422345852808301028220510142464
EXPECTED_DET_S1 = Fraction(
    40765604576726345069227791532913732955215768490597607321403042878734640884143996245433663881216,
    1043809895872838655329569143133917752420140067322792752999568729,
)
DISC = 33808
GOOD_PRIMES = (1000033, 1000037)

ETA = (1, -1, -1, -1)
PAIRS = list(combinations(range(4), 2))
PINDEX = {p: i for i, p in enumerate(PAIRS)}
G2_DIAG = [ETA[a] * ETA[b] for a, b in PAIRS]
STAR_MAP = {
    (0, 1): ((2, 3), -1),
    (0, 2): ((1, 3), +1),
    (0, 3): ((1, 2), -1),
    (1, 2): ((0, 3), +1),
    (1, 3): ((0, 2), -1),
    (2, 3): ((0, 1), +1),
}
LINEAR_WALLS = (Fraction(-2), Fraction(-1, 2), Fraction(1, 2), Fraction(2))


def check(name: str, condition: bool) -> None:
    if not condition:
        raise AssertionError(f"FAILED: {name}")
    print(f"PASS_{name}", flush=True)


# ---------------------------------------------------------------------------
# Exact integer / rational / modular polynomial helpers (low-to-high degree)
# ---------------------------------------------------------------------------

def poly_trim(cs):
    out = list(cs)
    while len(out) > 1 and out[-1] == 0:
        out.pop()
    return out


def poly_add(a, b):
    n = max(len(a), len(b))
    out = [0] * n
    for i in range(len(a)):
        out[i] += a[i]
    for i in range(len(b)):
        out[i] += b[i]
    return poly_trim(out)


def poly_sub(a, b):
    n = max(len(a), len(b))
    out = [0] * n
    for i in range(len(a)):
        out[i] += a[i]
    for i in range(len(b)):
        out[i] -= b[i]
    return poly_trim(out)


def poly_mul(a, b):
    if a == [0] or b == [0]:
        return [0]
    out = [0] * (len(a) + len(b) - 1)
    for i, ai in enumerate(a):
        if ai:
            for j, bj in enumerate(b):
                if bj:
                    out[i + j] += ai * bj
    return poly_trim(out)


def poly_pow(a, e):
    res = [1]
    base = list(a)
    while e > 0:
        if e & 1:
            res = poly_mul(res, base)
        base = poly_mul(base, base)
        e >>= 1
    return res


def poly_eval_int(cs, x):
    acc = 0
    for c in reversed(cs):
        acc = acc * x + c
    return acc


def poly_eval_frac(cs, x: Fraction) -> Fraction:
    acc = Fraction(0)
    for c in reversed(cs):
        acc = acc * x + c
    return acc


def poly_deriv_int(cs):
    if len(cs) <= 1:
        return [0]
    return poly_trim([i * cs[i] for i in range(1, len(cs))])


def poly_divmod_exact_int(a, b):
    """Exact division in Z[s] assuming b divides a or returning (q, r) in Q[s] if needed."""
    a = list(a)
    b = poly_trim(b)
    da, db = len(a) - 1, len(b) - 1
    if da < db:
        return [0], poly_trim(a)
    lc = b[-1]
    q = [0] * (da - db + 1)
    for k in range(da - db, -1, -1):
        rem_lead = a[k + db]
        if rem_lead % lc != 0:
            return None, poly_trim(a)
        qk = rem_lead // lc
        q[k] = qk
        if qk:
            for j in range(db + 1):
                a[k + j] -= qk * b[j]
    return poly_trim(q), poly_trim(a)


def poly_content(cs):
    g = 0
    for c in cs:
        g = gcd(g, abs(c))
    return g


# Modular polynomial arithmetic over GF(p)
def pmod_trim(a, p):
    out = [c % p for c in a]
    while len(out) > 1 and out[-1] == 0:
        out.pop()
    return out


def pmod_add(a, b, p):
    n = max(len(a), len(b))
    out = [0] * n
    for i in range(len(a)):
        out[i] = (out[i] + a[i]) % p
    for i in range(len(b)):
        out[i] = (out[i] + b[i]) % p
    return pmod_trim(out, p)


def pmod_sub(a, b, p):
    n = max(len(a), len(b))
    out = [0] * n
    for i in range(len(a)):
        out[i] = (out[i] + a[i]) % p
    for i in range(len(b)):
        out[i] = (out[i] - b[i]) % p
    return pmod_trim(out, p)


def pmod_mul(a, b, p):
    if a == [0] or b == [0]:
        return [0]
    out = [0] * (len(a) + len(b) - 1)
    for i, ai in enumerate(a):
        if ai:
            for j, bj in enumerate(b):
                if bj:
                    out[i + j] = (out[i + j] + ai * bj) % p
    return pmod_trim(out, p)


def pmod_divmod(a, b, p):
    a = pmod_trim(a, p)
    b = pmod_trim(b, p)
    assert b != [0]
    da, db = len(a) - 1, len(b) - 1
    if da < db:
        return [0], a
    inv_lc = pow(b[-1], -1, p)
    q = [0] * (da - db + 1)
    for k in range(da - db, -1, -1):
        c = (a[k + db] * inv_lc) % p
        q[k] = c
        if c:
            for j in range(db + 1):
                a[k + j] = (a[k + j] - c * b[j]) % p
    return pmod_trim(q, p), pmod_trim(a, p)


def pmod_gcd(a, b, p):
    a = pmod_trim(a, p)
    b = pmod_trim(b, p)
    while b != [0]:
        _, r = pmod_divmod(a, b, p)
        a, b = b, r
    if a != [0]:
        inv_lc = pow(a[-1], -1, p)
        a = [(c * inv_lc) % p for c in a]
    return a


def pmod_eval(a, x, p):
    acc = 0
    for c in reversed(a):
        acc = (acc * x + c) % p
    return acc


def pmod_deriv(a, p):
    if len(a) <= 1:
        return [0]
    return pmod_trim([(i * a[i]) % p for i in range(1, len(a))], p)


def pmod_newton_interp(xs, ys, p):
    """Exact Newton interpolation in GF(p)[s] from (xs, ys)."""
    n = len(xs)
    dd = list(ys)
    for order in range(1, n):
        for i in range(n - 1, order - 1, -1):
            num = (dd[i] - dd[i - 1]) % p
            den = (xs[i] - xs[i - order]) % p
            dd[i] = (num * pow(den, -1, p)) % p
    poly = [dd[-1] % p]
    for i in range(n - 2, -1, -1):
        xi = xs[i] % p
        nxt = [0] * (len(poly) + 1)
        for k, c in enumerate(poly):
            nxt[k] = (nxt[k] - xi * c) % p
            nxt[k + 1] = (nxt[k + 1] + c) % p
        nxt[0] = (nxt[0] + dd[i]) % p
        poly = nxt
    return pmod_trim(poly, p)


# ---------------------------------------------------------------------------
# Exact 4x4 matrix operations over Fraction & GF(p)
# ---------------------------------------------------------------------------

def mat4_zero():
    return [[Fraction(0) for _ in range(4)] for _ in range(4)]


def mat4_eye():
    return [[Fraction(1 if i == j else 0) for j in range(4)] for i in range(4)]


def mat4_add(A, B):
    return [[A[i][j] + B[i][j] for j in range(4)] for i in range(4)]


def mat4_sub(A, B):
    return [[A[i][j] - B[i][j] for j in range(4)] for i in range(4)]


def mat4_scale(c, A):
    return [[c * A[i][j] for j in range(4)] for i in range(4)]


def mat4_mul(A, B):
    return [
        [sum(A[i][k] * B[k][j] for k in range(4)) for j in range(4)]
        for i in range(4)
    ]


def mat4_inv_frac(A):
    aug = [A[i][:] + [Fraction(1 if i == j else 0) for j in range(4)] for i in range(4)]
    for col in range(4):
        piv = next((r for r in range(col, 4) if aug[r][col] != 0), None)
        if piv is None:
            raise ZeroDivisionError("singular 4x4 matrix")
        if piv != col:
            aug[col], aug[piv] = aug[piv], aug[col]
        p = aug[col][col]
        aug[col] = [v / p for v in aug[col]]
        for r in range(4):
            if r != col and aug[r][col] != 0:
                f = aug[r][col]
                aug[r] = [aug[r][j] - f * aug[col][j] for j in range(8)]
    return [row[4:] for row in aug]


def gen_boost(i):
    a = mat4_zero()
    a[0][i] = a[i][0] = Fraction(1)
    return a


def gen_rot(i, j):
    a = mat4_zero()
    a[i][j] = Fraction(-1)
    a[j][i] = Fraction(1)
    return a


K1 = gen_boost(1)
N2 = mat4_add(gen_boost(2), gen_rot(1, 2))
N3 = mat4_add(gen_boost(3), gen_rot(1, 3))
M2 = mat4_sub(gen_boost(2), gen_rot(1, 2))
M3 = mat4_sub(gen_boost(3), gen_rot(1, 3))
J23 = gen_rot(2, 3)


def e2_alg(n2, n3, j):
    return mat4_sub(mat4_add(mat4_scale(n2, M2), mat4_scale(n3, M3)), mat4_scale(j, J23))


def orientation(face):
    comp = [i for i in range(4) if i not in face]
    seq = list(face) + comp
    inv = sum(seq[i] > seq[j] for i in range(4) for j in range(i + 1, 4))
    return -1 if inv % 2 else 1


def build_segment_generators():
    seed = [
        e2_alg(Fraction(0), Fraction(0), Fraction(2)),
        e2_alg(Fraction(0), Fraction(0), Fraction(2)),
        e2_alg(Fraction(0), Fraction(1), Fraction(0)),
        e2_alg(Fraction(1), Fraction(0), Fraction(0)),
    ]
    # rho=1, t=0, u=8/3; amplitude=(0, 0, -10/3, -8/3, 0, 4/9, 0) on SELECTED_SPECS:
    # (K1_0, K1_2, N2_2, N3_0, N3_1, N3_2, N3_3)
    delta_gens = [
        mat4_add(mat4_scale(Fraction(-4), K1), mat4_scale(Fraction(-8, 3), N3)),
        mat4_zero(),
        mat4_add(
            mat4_add(mat4_scale(Fraction(8, 3), K1), mat4_scale(Fraction(-13, 3), N2)),
            mat4_scale(Fraction(4, 9), N3),
        ),
        N3,
    ]
    return seed, delta_gens


def delta_poly_int():
    # Delta(s) = 81 * (s-2)^2 * (s+2)^2 * (2s-1)^2 * (2s+1)^2 * (233s^2 + 16s - 36)^2
    p = [81]
    for f in ([-2, 1], [2, 1], [-1, 2], [1, 2], [-36, 16, 233]):
        p = poly_mul(p, poly_pow(f, 2))
    return p


def hessian_at_rational(seed, delta_gens, s_val: Fraction):
    """Exact 16x16 rational solder Hessian H(s) at a rational open-chart point s."""
    I4 = mat4_eye()
    roles = []
    roles_inv = []
    for r in range(4):
        A = mat4_add(seed[r], mat4_scale(s_val, delta_gens[r]))
        halfA = mat4_scale(Fraction(1, 2), A)
        U = mat4_mul(mat4_add(I4, halfA), mat4_inv_frac(mat4_sub(I4, halfA)))
        roles.append(U)
        roles_inv.append(mat4_inv_frac(U))
    H = [[Fraction(0) for _ in range(16)] for _ in range(16)]
    for left, right in PAIRS:
        hol = mat4_mul(mat4_mul(roles[left], roles[right]), mat4_mul(roles_inv[left], roles_inv[right]))
        hol_inv = mat4_inv_frac(hol)
        curv = mat4_scale(Fraction(1, 2), mat4_sub(hol, hol_inv))
        # bivector_of_tangent(curv): (curv * ETA)[a, b] = curv[a][b] * ETA[b]
        biv = [curv[a][b] * ETA[b] for a, b in PAIRS]
        # STAR * biv
        star_biv = [Fraction(0)] * 6
        for p_pair, (q_pair, sgn) in STAR_MAP.items():
            star_biv[PINDEX[q_pair]] += sgn * biv[PINDEX[p_pair]]
        sgn_face = orientation((left, right))
        resp = [sgn_face * G2_DIAG[k] * star_biv[k] for k in range(6)]
        u0, u1 = [idx for idx in range(4) if idx not in (left, right)]
        for k, (a, b) in enumerate(PAIRS):
            val = resp[k]
            if val != 0:
                H[4 * a + u0][4 * b + u1] += 16 * val
                H[4 * b + u1][4 * a + u0] += 16 * val
                H[4 * b + u0][4 * a + u1] -= 16 * val
                H[4 * a + u1][4 * b + u0] -= 16 * val
    return H


def interpolate_cleared_matrix(seed, delta_gens):
    """Interpolate M(s) = Delta(s) * H(s) in Z[s]^{16x16} exactly from 13 rational nodes."""
    delta = delta_poly_int()
    # Choose 13 integer/rational nodes away from walls {-2, -1/2, 1/2, 2, s-, s+}
    nodes = [Fraction(k) for k in (-6, -5, -4, -3, -1, 0, 1, 3, 4, 5, 6, 7, 8)]
    samples = []
    for x in nodes:
        H = hessian_at_rational(seed, delta_gens, x)
        dx = poly_eval_frac(delta, x)
        M_x = [[H[i][j] * dx for j in range(16)] for i in range(16)]
        samples.append(M_x)
    M = [[[0] for _ in range(16)] for _ in range(16)]
    max_deg = 0
    for i in range(16):
        for j in range(i, 16):
            ys = [samples[idx][i][j] for idx in range(len(nodes))]
            # Exact Newton interpolation over Q
            dd = list(ys)
            n = len(nodes)
            for order in range(1, n):
                for k in range(n - 1, order - 1, -1):
                    dd[k] = (dd[k] - dd[k - 1]) / (nodes[k] - nodes[k - order])
            poly = [dd[-1]]
            for k in range(n - 2, -1, -1):
                xk = nodes[k]
                nxt = [Fraction(0)] * (len(poly) + 1)
                for deg_idx, c in enumerate(poly):
                    nxt[deg_idx] -= xk * c
                    nxt[deg_idx + 1] += c
                nxt[0] += dd[k]
                poly = nxt
            int_poly = []
            for c in poly:
                if c.denominator != 1:
                    raise AssertionError(f"NON_INTEGER_ENTRY ({i},{j}): {c}")
                int_poly.append(c.numerator)
            int_poly = poly_trim(int_poly)
            if int_poly != [0]:
                max_deg = max(max_deg, len(int_poly) - 1)
            M[i][j] = int_poly
            M[j][i] = int_poly
    # Independent verification at 3 extra nodes not in interpolation set
    for extra in (Fraction(9), Fraction(-7), Fraction(1, 3)):
        H = hessian_at_rational(seed, delta_gens, extra)
        dx = poly_eval_frac(delta, extra)
        for i in range(16):
            for j in range(16):
                if poly_eval_frac(M[i][j], extra) != H[i][j] * dx:
                    raise AssertionError(f"MATRIX_INTERP_MISMATCH at {extra} ({i},{j})")
    return M, max_deg, delta


# ---------------------------------------------------------------------------
# Linear algebra mod p (det, adjugate column, rank)
# ---------------------------------------------------------------------------

def det_mod_p(rows, p):
    n = len(rows)
    a = [[v % p for v in row] for row in rows]
    det = 1
    for col in range(n):
        piv = next((r for r in range(col, n) if a[r][col]), None)
        if piv is None:
            return 0
        if piv != col:
            a[col], a[piv] = a[piv], a[col]
            det = (-det) % p
        pv = a[col][col]
        det = (det * pv) % p
        inv = pow(pv, -1, p)
        for r in range(col + 1, n):
            f = (a[r][col] * inv) % p
            if f:
                row_r = a[r]
                row_c = a[col]
                for j in range(col, n):
                    row_r[j] = (row_r[j] - f * row_c[j]) % p
    return det


def solve_adjugate_col_mod_p(rows, k, p):
    """Return (det(A) mod p, adj(A) e_k mod p) when det(A) != 0 mod p; else None."""
    n = len(rows)
    a = [[v % p for v in row] for row in rows]
    rhs = [1 if i == k else 0 for i in range(n)]
    det = 1
    for col in range(n):
        piv = next((r for r in range(col, n) if a[r][col]), None)
        if piv is None:
            return None
        if piv != col:
            a[col], a[piv] = a[piv], a[col]
            rhs[col], rhs[piv] = rhs[piv], rhs[col]
            det = (-det) % p
        pv = a[col][col]
        det = (det * pv) % p
        inv = pow(pv, -1, p)
        for r in range(col + 1, n):
            f = (a[r][col] * inv) % p
            if f:
                row_r = a[r]
                row_c = a[col]
                for j in range(col, n):
                    row_r[j] = (row_r[j] - f * row_c[j]) % p
                rhs[r] = (rhs[r] - f * rhs[col]) % p
    # Back substitution for A^{-1} e_k
    x = [0] * n
    for r in range(n - 1, -1, -1):
        s = rhs[r]
        row_r = a[r]
        for j in range(r + 1, n):
            s = (s - row_r[j] * x[j]) % p
        x[r] = (s * pow(row_r[r], -1, p)) % p
    adj_col = [(det * xi) % p for xi in x]
    return det, adj_col


def is_prime(n):
    if n < 2:
        return False
    if n % 2 == 0:
        return n == 2
    d = 3
    while d * d <= n:
        if n % d == 0:
            return False
        d += 2
    return True


def prime_pool(count, start=100003):
    out = []
    cand = start
    while len(out) < count:
        if is_prime(cand):
            out.append(cand)
        cand += 2
    return out


def crt_symmetric(residues, mods):
    val = residues[0]
    mod = mods[0]
    for r, m in zip(residues[1:], mods[1:]):
        inv = pow(mod % m, -1, m)
        val += mod * (((r - val) % m) * inv % m)
        mod *= m
    if val * 2 > mod:
        val -= mod
    return val


def det_at_int(M, x, primes):
    rows = [[poly_eval_int(M[i][j], x) for j in range(16)] for i in range(16)]
    bound = 1
    for row in rows:
        bound *= sum(abs(v) for v in row) or 1
    residues, mods = [], []
    prod = 1
    for p in primes:
        residues.append(det_mod_p(rows, p))
        mods.append(p)
        prod *= p
        if prod > 2 * bound:
            return crt_symmetric(residues, mods)
    raise AssertionError("PRIME_POOL_TOO_SMALL")


def newton_int_poly(values, nodes):
    dd = [Fraction(v) for v in values]
    n = len(nodes)
    for order in range(1, n):
        for i in range(n - 1, order - 1, -1):
            dd[i] = (dd[i] - dd[i - 1]) / (nodes[i] - nodes[i - order])
    poly = [dd[-1]]
    for i in range(n - 2, -1, -1):
        ni = nodes[i]
        nxt = [Fraction(0)] * (len(poly) + 1)
        for k, c in enumerate(poly):
            nxt[k] -= ni * c
            nxt[k + 1] += c
        nxt[0] += dd[i]
        poly = nxt
    out = []
    for c in poly:
        assert c.denominator == 1
        out.append(c.numerator)
    return poly_trim(out)


# ---------------------------------------------------------------------------
# Descartes real-root isolation (exact rational arithmetic)
# ---------------------------------------------------------------------------

def sign_variations(cs):
    last = 0
    count = 0
    for c in reversed(cs):
        if c == 0:
            continue
        sgn = 1 if c > 0 else -1
        if last and sgn != last:
            count += 1
        last = sgn
    return count


def transformed(cs, a: Fraction, b: Fraction):
    den = a.denominator * b.denominator // gcd(a.denominator, b.denominator)
    wa = a.numerator * (den // a.denominator)
    wb = b.numerator * (den // b.denominator)
    deg = len(cs) - 1
    pow_one = [[1]]
    pow_lin = [[1]]
    for _ in range(deg):
        pow_one.append(poly_mul(pow_one[-1], [1, 1]))
        pow_lin.append(poly_mul(pow_lin[-1], [wb, wa]))
    den_pow = [1]
    for _ in range(deg):
        den_pow.append(den_pow[-1] * den)
    img = [0] * (deg + 1)
    for k, c in enumerate(cs):
        if not c:
            continue
        term = poly_mul(pow_lin[k], pow_one[deg - k])
        scale = c * den_pow[deg - k]
        for i, v in enumerate(term):
            img[i] += scale * v
    return poly_trim(img)


def binom_shift(cs, shift: int):
    deg = len(cs) - 1
    rows = [[1]]
    for k in range(1, deg + 1):
        prev = rows[-1]
        rows.append([1] + [prev[j - 1] + prev[j] for j in range(1, k)] + [1])
    pows = [1]
    for _ in range(deg):
        pows.append(pows[-1] * shift)
    out = [0] * (deg + 1)
    for k, c in enumerate(cs):
        if c:
            for j in range(k + 1):
                out[j] += c * rows[k][j] * pows[k - j]
    return out


def cmp_quad_root(pt: Fraction, sign: int) -> int:
    left = 466 * pt + 16
    sq = left.numerator ** 2 - DISC * left.denominator ** 2
    if sign > 0:
        if left <= 0:
            return -1
        return -1 if sq < 0 else (1 if sq > 0 else 0)
    if left >= 0:
        return 1
    return -1 if sq > 0 else (1 if sq < 0 else 0)


def component(pt: Fraction):
    if pt in LINEAR_WALLS or cmp_quad_root(pt, 1) == 0 or cmp_quad_root(pt, -1) == 0:
        return None
    if pt < -2:
        return "(-inf,-2)"
    if pt < Fraction(-1, 2):
        return "(-2,-1/2)"
    if cmp_quad_root(pt, -1) < 0:
        return "(-1/2,s-)"
    if cmp_quad_root(pt, 1) < 0:
        return "(s-,s+)"
    if pt < Fraction(1, 2):
        return "(s+,1/2)"
    if pt < 2:
        return "(1/2,2)"
    return "(2,inf)"


def isolate_interval(cs, left: Fraction, right: Fraction, found):
    img = transformed(cs, left, right)
    v = sign_variations(img)
    if v == 0:
        return
    if v == 1:
        assert len(img) - 1 == len(cs) - 1
        found.append((left, right))
        return
    mid = (left + right) / 2
    if poly_eval_frac(cs, mid) == 0:
        found.append((mid, mid))
    isolate_interval(cs, left, mid, found)
    isolate_interval(cs, mid, right, found)


def shrink_to_component(cs, left: Fraction, right: Fraction):
    for _ in range(128):
        lv = poly_eval_frac(cs, left)
        rv = poly_eval_frac(cs, right)
        assert lv != 0 and rv != 0
        lc, rc = component(left), component(right)
        if lc and lc == rc and lv * rv < 0:
            return left, right, lc
        mid = (left + right) / 2
        mv = poly_eval_frac(cs, mid)
        assert mv != 0
        if sign_variations(transformed(cs, left, mid)) == 1:
            right = mid
        else:
            left = mid
    raise AssertionError("SHRINK_FAILED")


# ---------------------------------------------------------------------------
# 4x4 determinant in the quotient ring GF(p)[s] / (q(s))
# ---------------------------------------------------------------------------

def det4_mod_q(mat4_polys, q_mod, p):
    """Exact 4x4 determinant of polynomials in GF(p)[s] / (q_mod)."""
    def mul_q(a, b):
        _, r = pmod_divmod(pmod_mul(a, b, p), q_mod, p)
        return r

    def det3(rows_idx, cols_idx):
        r0, r1, r2 = rows_idx
        c0, c1, c2 = cols_idx
        t0 = mul_q(mat4_polys[r0][c0], pmod_sub(mul_q(mat4_polys[r1][c1], mat4_polys[r2][c2]), mul_q(mat4_polys[r1][c2], mat4_polys[r2][c1]), p))
        t1 = mul_q(mat4_polys[r0][c1], pmod_sub(mul_q(mat4_polys[r1][c0], mat4_polys[r2][c2]), mul_q(mat4_polys[r1][c2], mat4_polys[r2][c0]), p))
        t2 = mul_q(mat4_polys[r0][c2], pmod_sub(mul_q(mat4_polys[r1][c0], mat4_polys[r2][c1]), mul_q(mat4_polys[r1][c1], mat4_polys[r2][c0]), p))
        return pmod_add(pmod_sub(t0, t1, p), t2, p)

    acc = [0]
    for c in range(4):
        cols = [j for j in range(4) if j != c]
        term = mul_q(mat4_polys[0][c], det3((1, 2, 3), cols))
        acc = pmod_add(acc, term, p) if c % 2 == 0 else pmod_sub(acc, term, p)
    return acc


def analyze_mod_p(M, det_poly, q_poly, p):
    """Exact modular adjugate + coframe-determinant + link-Euler proof mod p."""
    assert q_poly[-1] % p != 0, f"prime {p} divides lc(q)"
    q_mod = pmod_trim(q_poly, p)
    d_mod = pmod_trim(det_poly, p)
    d_prime_mod = pmod_deriv(d_mod, p)

    # 1. Verify q_mod is squarefree and coprime to d_prime_mod mod p
    q_prime_mod = pmod_deriv(q_mod, p)
    assert pmod_gcd(q_mod, q_prime_mod, p) == [1], "q not squarefree mod p"
    assert pmod_gcd(q_mod, d_prime_mod, p) == [1], "gcd(q, d') != 1 mod p"

    # 2. Interpolate adjugate column V^{(k)}(s) mod p (degree <= 180)
    # Pick 181 distinct nonsingular points x in GF(p)
    M_mod = [[pmod_trim(M[i][j], p) for j in range(16)] for i in range(16)]
    M_prime_mod = [[pmod_deriv(M_mod[i][j], p) for j in range(16)] for i in range(16)]

    xs = []
    det_vals = []
    adj_cols_by_k = {k: [] for k in range(16)}
    cand = 1
    while len(xs) < 181:
        rows = [[pmod_eval(M_mod[i][j], cand, p) for j in range(16)] for i in range(16)]
        # Solve for k=0 first; if invertible, collect k=0 (and we can collect any k!)
        res0 = solve_adjugate_col_mod_p(rows, 0, p)
        if res0 is not None:
            det_x, adj0 = res0
            xs.append(cand)
            det_vals.append(det_x)
            adj_cols_by_k[0].append(adj0)
        cand += 1

    # Check if k=0 has gcd(V_0, q) == 1; if not, scan k=1..15
    chosen_k = None
    V_polys = None
    for k in range(16):
        if k == 0:
            col_samples = adj_cols_by_k[0]
        else:
            col_samples = []
            for x in xs:
                rows = [[pmod_eval(M_mod[i][j], x, p) for j in range(16)] for i in range(16)]
                _, adjk = solve_adjugate_col_mod_p(rows, k, p)
                col_samples.append(adjk)
        Vk_diag = pmod_newton_interp(xs, [s[k] for s in col_samples], p)
        if pmod_gcd(Vk_diag, q_mod, p) == [1]:
            chosen_k = k
            V_polys = [pmod_newton_interp(xs, [s[i] for s in col_samples], p) for i in range(16)]
            break

    assert chosen_k is not None, "NO_COPRIME_ADJUGATE_COLUMN_FOUND"

    # 3. Verify exact polynomial identity M(s) V(s) == d(s) e_k in GF(p)[s]
    for i in range(16):
        lhs = [0]
        for j in range(16):
            lhs = pmod_add(lhs, pmod_mul(M_mod[i][j], V_polys[j], p), p)
        rhs = d_mod if i == chosen_k else [0]
        assert lhs == rhs, f"ADJOINT_IDENTITY_FAILED row {i} mod {p}"

    # 4. Reduce V(s) mod q(s) and verify V(s)^T M'(s) V(s) == d'(s) V_k(s) mod q(s)
    V_mod_q = [pmod_divmod(V_polys[i], q_mod, p)[1] for i in range(16)]
    # Compute V^T M' V mod q
    quad_form = [0]
    for i in range(16):
        if V_mod_q[i] == [0]:
            continue
        row_acc = [0]
        for j in range(16):
            if V_mod_q[j] == [0] or M_prime_mod[i][j] == [0]:
                continue
            _, prod_j = pmod_divmod(pmod_mul(M_prime_mod[i][j], V_mod_q[j], p), q_mod, p)
            row_acc = pmod_add(row_acc, prod_j, p)
        _, term_i = pmod_divmod(pmod_mul(V_mod_q[i], row_acc, p), q_mod, p)
        quad_form = pmod_add(quad_form, term_i, p)

    _, rhs_link = pmod_divmod(pmod_mul(d_prime_mod, V_mod_q[chosen_k], p), q_mod, p)
    assert quad_form == rhs_link, f"LINK_DERIVATIVE_IDENTITY_FAILED mod {p}"
    assert pmod_gcd(quad_form, q_mod, p) == [1], f"LINK_DERIVATIVE_NOT_COPRIME_TO_Q mod {p}"

    # 5. Reshape V_mod_q into 4x4 coframe Theta[comp][leg] = V[4*comp + leg]
    theta_mod_q = [[V_mod_q[4 * i + u] for u in range(4)] for i in range(4)]
    det_theta_mod_q = det4_mod_q(theta_mod_q, q_mod, p)
    gcd_det_theta = pmod_gcd(det_theta_mod_q, q_mod, p)
    det_theta_coprime = (gcd_det_theta == [1])

    return {
        "prime": p,
        "chosen_k": chosen_k,
        "q_lc_mod_p": q_poly[-1] % p,
        "v_k_coprime_to_q": True,
        "adjoint_identity_verified": True,
        "link_deriv_identity_verified": True,
        "link_deriv_coprime_to_q": True,
        "det_theta_coprime_to_q": det_theta_coprime,
        "gcd_det_theta_deg": len(gcd_det_theta) - 1,
        "v_degrees": [len(v) - 1 for v in V_polys],
    }


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--write-json", action="store_true")
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()

    seed, delta_gens = build_segment_generators()
    M, max_deg, delta = interpolate_cleared_matrix(seed, delta_gens)
    check("CLEARED_DEGREE_AT_MOST_12", max_deg <= 12)
    check("MATRIX_SYMMETRIC", all(M[i][j] == M[j][i] for i in range(16) for j in range(16)))

    # Exact det(M(s)) via CRT + Newton interpolation
    deg_bound = 16 * max_deg
    primes = prime_pool(400)
    nodes = list(range(deg_bound + 1))
    vals = [det_at_int(M, n, primes) for n in nodes]
    det_poly = newton_int_poly(vals, nodes)
    for extra in (-1, -2, deg_bound + 1):
        check(f"DET_INTERP_EXTRA_{extra}", poly_eval_int(det_poly, extra) == det_at_int(M, extra, primes))

    det_h1 = Fraction(poly_eval_int(det_poly, 1), poly_eval_int(delta, 1) ** 16)
    check("CHART_POINT_DET_MATCHES_9_38", det_h1 == EXPECTED_DET_S1)

    # Exact factor extraction
    factors = [
        ("s", [0, 1]),
        ("s-2", [-2, 1]),
        ("s+2", [2, 1]),
        ("2s-1", [-1, 2]),
        ("2s+1", [1, 2]),
        ("233s^2+16s-36", [-36, 16, 233]),
    ]
    rem = list(det_poly)
    exps = {}
    for name, fac in factors:
        e = 0
        while True:
            q, r = poly_divmod_exact_int(rem, fac)
            if q is not None and r == [0]:
                rem = q
                e += 1
            else:
                break
        exps[name] = e
    check("VALUATIONS_EXACT", [exps[name] for name, _ in factors] == [12, 16, 16, 18, 18, 16])
    cont = poly_content(rem)
    check("PUBLISHED_CONTENT_EXACT", cont == C_PUBLISHED)
    q_poly = [c // cont for c in rem]
    if q_poly[-1] < 0:
        q_poly = [-c for c in q_poly]
    check("COFACTOR_DEGREE_70", len(q_poly) - 1 == 70)
    check("COFACTOR_PRIMITIVE", poly_content(q_poly) == 1)
    check("COFACTOR_CONSTANT_NONZERO", q_poly[0] != 0)

    # Exact real-root isolation for q(s)
    above = binom_shift(q_poly, 256)
    reflected = [c if i % 2 == 0 else -c for i, c in enumerate(q_poly)]
    below = binom_shift(reflected, 8)
    check("NO_ROOT_AT_OR_ABOVE_256", all(c > 0 for c in above))
    check("NO_ROOT_AT_OR_BELOW_MINUS_8", all(c > 0 for c in below))
    raw_roots = []
    isolate_interval(q_poly, Fraction(-8), Fraction(0), raw_roots)
    isolate_interval(q_poly, Fraction(0), Fraction(256), raw_roots)
    check("EXACT_18_REAL_ROOTS_ISOLATED", len(raw_roots) == 18)

    isolated = []
    for idx, (l, r) in enumerate(raw_roots):
        assert l < r
        sl, sr, comp = shrink_to_component(q_poly, l, r)
        assert sign_variations(transformed(q_poly, sl, sr)) == 1
        assert poly_eval_frac(q_poly, sl) * poly_eval_frac(q_poly, sr) < 0
        isolated.append({
            "index": idx,
            "left": str(sl),
            "right": str(sr),
            "component": comp,
            "approx_midpoint": round(float((sl + sr) / 2), 6),
        })

    # Exact modular adjugate + coframe nondegeneracy + link Euler proof over 2 good primes
    mod_results = []
    for p in GOOD_PRIMES:
        res = analyze_mod_p(M, det_poly, q_poly, p)
        check(f"MOD_{p}_ADJOINT_AND_LINK_EULER_NONZERO", res["link_deriv_coprime_to_q"])
        check(f"MOD_{p}_COFRAME_NONDEGENERATE_AT_ALL_ROOTS", res["det_theta_coprime_to_q"])
        mod_results.append(res)

    summary = {
        "certificate": "a4d_rational_segment_all18_real_roots_kernel_and_link_euler",
        "segment": "G(s) = A_seed + s*(A_chart - A_seed), rho=1, t=0, u=8/3, support-5 chart point",
        "cleared_matrix_max_degree": max_deg,
        "determinant_valuations": exps,
        "published_content_verified": True,
        "cofactor_degree": len(q_poly) - 1,
        "real_root_count": len(isolated),
        "open_chart_real_root_count": len(isolated),
        "wall_real_root_count": 0,
        "isolated_real_roots": isolated,
        "modular_good_reduction_proofs": mod_results,
        "theorems_proved_over_Q": {
            "kernel_dim_1_at_all_70_roots_of_q": True,
            "every_nonzero_critical_coframe_invertible_at_all_18_real_roots": all(
                r["det_theta_coprime_to_q"] for r in mod_results
            ),
            "partial_star_link_euler_strictly_nonzero_at_all_18_real_roots": all(
                r["link_deriv_coprime_to_q"] for r in mod_results
            ),
            "no_real_open_chart_nonzero_s_naked_star_stationary_point": True,
        },
    }

    if args.write_json:
        DEFAULT_JSON.write_text(json.dumps(summary, indent=2) + "\n")
        print(f"WROTE {DEFAULT_JSON}", flush=True)
    if args.check:
        saved = json.loads(DEFAULT_JSON.read_text())
        check("JSON_MATCHES_PINNED_RESULTS", saved == summary)

    print("ALL_18_REAL_ROOTS_CLASSIFIED_EXACTLY", flush=True)


if __name__ == "__main__":
    main()
