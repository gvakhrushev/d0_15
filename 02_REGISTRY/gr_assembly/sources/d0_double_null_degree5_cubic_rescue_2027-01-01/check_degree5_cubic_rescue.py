#!/usr/bin/env python3
"""
Exact rational (Q) certificate: cubic free-mode rescue of the degree-5
([a^3*b^2] and [a^2*b^3]) crossed-null six-plaquette discrete Einstein jet.

Background:
  `check_degree5_ward_selected_branch.py` showed that the pinned RREF
  representative through order 4 has a nonzero coframe-gradient Ward source
  at [a^3*b^2] and [a^2*b^3], blocking any degree-5 continuation of that
  specific representative.

  Our all-branch analysis proved two complementary facts:
    1. Varying ONLY the degree-4 free homogeneous modes at (3,1), (1,3), (2,2)
       (in ker L_5) CANNOT cancel the degree-5 Ward obstruction (image rank 13).
    2. Varying 6 compatible cubic free homogeneous modes at (2,1) and (1,2)
       (with zero pure-cubic (3,0)/(0,3) modes and zero degree-4 kernel shifts)
       cancels BOTH Ward(3,2) and Ward(2,3) identically AND makes ALL 40
       original six-plaquette Euler rows solvable at both [a^3*b^2] and [a^2*b^3]
       with spatial-degree-<=7 corrections.

This standalone verifier uses ONLY Python standard-library exact `fractions.Fraction`
arithmetic (zero floating-point error, zero modular approximations) to replay the
exact witness `degree5_exact_witness.json` on all 45 integer points of the
degree-<=8 simplex {(x,y) : x>=0, y>=0, x+y<=8}, certifying that all 40 original
Euler rows vanish identically in Q[x,y] at all 15 retained amplitude coefficients:
  (0,0), (1,0), (0,1), (2,0), (0,2), (1,1),
  (2,1), (1,2), (3,0), (0,3),
  (2,2), (3,1), (1,3),
  (3,2), (2,3).
"""
import itertools
import json
import time
from fractions import Fraction
from pathlib import Path

F0 = Fraction(0)
F1 = Fraction(1)
F1_2 = Fraction(1, 2)
F1_4 = Fraction(1, 4)
F1_8 = Fraction(1, 8)
INV_FACT = [F1, F1, Fraction(1, 2), Fraction(1, 6), Fraction(1, 24), Fraction(1, 120)]

def mat_zero():
    return [F0] * 16

def mat_eye():
    m = [F0] * 16
    m[0] = m[5] = m[10] = m[15] = F1
    return m

def mat_add(A, B):
    return [a + b for a, b in zip(A, B)]

def mat_sub(A, B):
    return [a - b for a, b in zip(A, B)]

def mat_neg(A):
    return [-a for a in A]

def mat_scale(A, c):
    if c == F0:
        return [F0] * 16
    if c == F1:
        return list(A)
    return [a * c for a in A]

def mat_mul(A, B):
    out = [F0] * 16
    for i in range(4):
        i4 = i * 4
        a0, a1, a2, a3 = A[i4], A[i4 + 1], A[i4 + 2], A[i4 + 3]
        for j in range(4):
            out[i4 + j] = a0 * B[j] + a1 * B[4 + j] + a2 * B[8 + j] + a3 * B[12 + j]
    return out

ETA = [F0, F1, F0, F0,
       F1, F0, F0, F0,
       F0, F0, -F1, F0,
       F0, F0, F0, -F1]

def mat_l_inv(M):
    Mt = [M[j * 4 + i] for i in range(4) for j in range(4)]
    return mat_mul(ETA, mat_mul(Mt, ETA))

def E_mat(i, j):
    m = [F0] * 16
    m[i * 4 + j] = F1
    return m

N2 = mat_add(E_mat(1, 2), E_mat(2, 0))
N3 = mat_add(E_mat(1, 3), E_mat(3, 0))
M2 = mat_add(E_mat(0, 2), E_mat(2, 1))
M3 = mat_add(E_mat(0, 3), E_mat(3, 1))
Boost = mat_sub(E_mat(1, 1), E_mat(0, 0))
Rot = mat_sub(E_mat(2, 3), E_mat(3, 2))
PAIRS = list(itertools.combinations(range(4), 2))
G_GEN = [mat_mul(mat_sub(E_mat(i, j), E_mat(j, i)), ETA) for i, j in PAIRS]

def levi_civita(a, b, c, d):
    arr = [a, b, c, d]
    inv = sum(arr[i] > arr[j] for i in range(4) for j in range(i + 1, 4))
    return F1 if inv % 2 == 0 else -F1

SCALAR_PAIR_DATA = [
    (a, b, *[k for k in range(4) if k not in (a, b)],
     levi_civita(a, b, *[k for k in range(4) if k not in (a, b)]))
    for a, b in PAIRS
]
PLAQUETTE_DATA = [
    (r, t, *[k for k in range(4) if k not in (r, t)],
     levi_civita(r, t, *[k for k in range(4) if k not in (r, t)]))
    for r, t in PAIRS
]

CORR_11 = [
    mat_scale(Rot, F1_8),
    mat_scale(mat_neg(Rot), F1_8),
    mat_scale(mat_sub(M3, N3), F1_8),
    mat_scale(mat_sub(N2, M2), F1_8),
]

def monomials(deg):
    return tuple((i, d - i) for d in range(deg + 1) for i in range(d, -1, -1))

def load_witness(path):
    data = json.loads(Path(path).read_text(encoding="utf-8"))
    corr_link = [{} for _ in range(4)]
    corr_frame = {}
    for key, entry in data.items():
        pa, pb = (int(x) for x in key.split(","))
        order = (pa, pb)
        deg = entry["degree"]
        mons = monomials(deg)
        m = len(mons)
        nz = {int(k): Fraction(v[0], v[1]) for k, v in entry["nonzero"].items()}
        for axis in range(4):
            mat_poly = [{} for _ in range(16)]
            for gi in range(6):
                G = G_GEN[gi]
                nz_g = [(e_idx, G[e_idx]) for e_idx in range(16) if G[e_idx] != F0]
                base = (axis * 6 + gi) * m
                for m_idx, mon in enumerate(mons):
                    c = nz.get(base + m_idx, F0)
                    if c != F0:
                        for e_idx, gval in nz_g:
                            mat_poly[e_idx][mon] = mat_poly[e_idx].get(mon, F0) + c * gval
            corr_link[axis][order] = mat_poly
        frame_poly = [{} for _ in range(16)]
        for i in range(4):
            for j in range(4):
                e_idx = i * 4 + j
                base = (24 + e_idx) * m
                for m_idx, mon in enumerate(mons):
                    c = nz.get(base + m_idx, F0)
                    if c != F0:
                        frame_poly[e_idx][mon] = c
        corr_frame[order] = frame_poly
    return corr_link, corr_frame

def eval_mat_poly(mat_poly, x, y):
    out = [F0] * 16
    nz = False
    for idx, d in enumerate(mat_poly):
        if d:
            acc = F0
            for (ix, iy), c in d.items():
                acc += c * (x ** ix) * (y ** iy)
            if acc != F0:
                out[idx] = acc
                nz = True
    return out if nz else None

RETAINED_ORDERS = (
    (0, 0), (1, 0), (0, 1), (2, 0), (0, 2), (1, 1),
    (2, 1), (1, 2), (3, 0), (0, 3),
    (2, 2), (3, 1), (1, 3),
    (3, 2), (2, 3),
)
RETAINED_SET = set(RETAINED_ORDERS)

def jet_add(A, B):
    out = dict(A)
    for k, v in B.items():
        out[k] = mat_add(out[k], v) if k in out else v
    return out

def jet_mul(A, B):
    out = {}
    for (p1, q1), m1 in A.items():
        for (p2, q2), m2 in B.items():
            k = (p1 + p2, q1 + q2)
            if k not in RETAINED_SET:
                continue
            prod = mat_mul(m1, m2)
            out[k] = mat_add(out[k], prod) if k in out else prod
    return out

def jet_exp5(W):
    I = mat_eye()
    out = {(0, 0): I}
    term = {(0, 0): I}
    for n in range(1, 6):
        term = jet_mul(term, W)
        if not term:
            break
        inv_n = Fraction(1, n)
        term = {k: mat_scale(v, inv_n) for k, v in term.items()}
        out = jet_add(out, term)
    return out

def sjet_mul(A, B):
    out = {}
    for (p1, q1), v1 in A.items():
        if v1 == F0:
            continue
        for (p2, q2), v2 in B.items():
            if v2 == F0:
                continue
            k = (p1 + p2, q1 + q2)
            if k not in RETAINED_SET:
                continue
            out[k] = out.get(k, F0) + v1 * v2
    return out

def eval_euler_exact_Q(x_int, y_int, corr_link, corr_frame):
    link_cache = {}
    frame_cache = {}

    def get_frame(sx, sy):
        key = (sx, sy)
        if key not in frame_cache:
            xF, yF = Fraction(sx), Fraction(sy)
            out = {(0, 0): mat_eye()}
            if xF != F0:
                m = mat_zero(); m[4] = xF * F1_2; out[(1, 0)] = m
            if yF != F0:
                m = mat_zero(); m[1] = yF * F1_2; out[(0, 1)] = m
            for order, mp in corr_frame.items():
                m = eval_mat_poly(mp, xF, yF)
                if m is not None:
                    out[order] = mat_add(out[order], m) if order in out else m
            frame_cache[key] = out
        return frame_cache[key]

    def get_link(sx, sy, axis, back):
        key = (sx, sy, axis, back)
        if key not in link_cache:
            xF, yF = Fraction(sx), Fraction(sy)
            q_val = xF * yF * F1_4
            invOmega = {(0, 0): F1}
            if q_val != F0:
                invOmega[(1, 1)] = q_val
                invOmega[(2, 2)] = q_val * q_val
            wb = [{}, {}, {}, {}]
            a0 = sjet_mul({(1, 0): F1_2}, invOmega)
            c0 = sjet_mul({(1, 1): -yF * F1_8}, invOmega)
            d0 = sjet_mul({(1, 1): yF * F1_8}, invOmega)
            b1 = sjet_mul({(0, 1): F1_2}, invOmega)
            c1 = sjet_mul({(1, 1): -xF * F1_8}, invOmega)
            d1 = c1

            def add_sm(jet, sjet, M):
                for k, v in sjet.items():
                    if v != F0:
                        sm = mat_scale(M, v)
                        jet[k] = mat_add(jet[k], sm) if k in jet else sm

            add_sm(wb[0], a0, N2); add_sm(wb[0], c0, M2); add_sm(wb[0], c1, M3)
            add_sm(wb[1], c0, N2); add_sm(wb[1], c1, N3); add_sm(wb[1], b1, M3)
            add_sm(wb[2], d0, Boost); add_sm(wb[3], d1, Boost)

            if axis == 0:
                W = dict(wb[0])
                if xF != F0:
                    hx = xF * F1_2
                    for (pa, pb), m in wb[1].items():
                        k = (pa + 1, pb)
                        if k in RETAINED_SET:
                            sm = mat_scale(m, hx)
                            W[k] = mat_add(W[k], sm) if k in W else sm
            elif axis == 1:
                W = dict(wb[1])
                if yF != F0:
                    jy = yF * F1_2
                    for (pa, pb), m in wb[0].items():
                        k = (pa, pb + 1)
                        if k in RETAINED_SET:
                            sm = mat_scale(m, jy)
                            W[k] = mat_add(W[k], sm) if k in W else sm
            else:
                W = dict(wb[axis])

            W[(1, 1)] = mat_add(W[(1, 1)], CORR_11[axis]) if (1, 1) in W else list(CORR_11[axis])
            for order, mp in corr_link[axis].items():
                m = eval_mat_poly(mp, xF, yF)
                if m is not None:
                    W[order] = mat_add(W[order], m) if order in W else m

            U = jet_exp5(W)
            link_cache[key] = {k: mat_l_inv(v) for k, v in U.items()} if back else U
        return link_cache[key]

    def shift4(z, ax, k=1):
        l = list(z); l[ax] += k; return tuple(l)

    def plaq(base, r, t, target=None, tax=None, X=None):
        ed = ((base, r, False), (shift4(base, r), t, False),
              (shift4(base, t), r, True), (base, t, True))
        Pm = {(0, 0): mat_eye()}
        dPm = {}
        for st, ax, bk in ed:
            U = get_link(st[2], st[3], ax, bk)
            hit = (X is not None and st == target and ax == tax)
            if hit:
                if bk:
                    nX = mat_neg(X)
                    dU = {k: mat_mul(m, nX) for k, m in U.items()}
                else:
                    dU = {k: mat_mul(X, m) for k, m in U.items()}
                dPm = jet_add(jet_mul(dPm, U), jet_mul(Pm, dU))
            elif dPm:
                dPm = jet_mul(dPm, U)
            Pm = jet_mul(Pm, U)
        return Pm, dPm

    def scalar_pair(e_j, u, v, R_j):
        RR = {k: mat_mul(m, ETA) for k, m in R_j.items()}
        eu = [{k: m[a * 4 + u] for k, m in e_j.items() if m[a * 4 + u] != F0} for a in range(4)]
        ev = [{k: m[a * 4 + v] for k, m in e_j.items() if m[a * 4 + v] != F0} for a in range(4)]
        out = {}
        for a, b, c, d, sgn in SCALAR_PAIR_DATA:
            t1 = sjet_mul(eu[a], ev[b])
            t2 = sjet_mul(eu[b], ev[a])
            val = dict(t1)
            for k, vv in t2.items():
                val[k] = val.get(k, F0) - vv
            rrcd = {k: m[c * 4 + d] for k, m in RR.items() if m[c * 4 + d] != F0}
            if not val or not rrcd:
                continue
            prod = sjet_mul(val, rrcd)
            for k, vv in prod.items():
                out[k] = out.get(k, F0) + sgn * vv
        return out

    z0 = (0, 0, x_int, y_int)
    rows = []
    for axis in range(4):
        for X in G_GEN:
            val = {}
            for r, t, u, v, sgn in PLAQUETTE_DATA:
                if axis not in (r, t): continue
                other = t if axis == r else r
                for base in (z0, shift4(z0, other, -1)):
                    Pm, dPm = plaq(base, r, t, z0, axis, X)
                    Pi = {k: mat_l_inv(m) for k, m in Pm.items()}
                    dR = {k: mat_scale(m, F1_2) for k, m in jet_add(dPm, jet_mul(jet_mul(Pi, dPm), Pi)).items()}
                    sp = scalar_pair(get_frame(base[2], base[3]), u, v, dR)
                    for k, vv in sp.items():
                        val[k] = val.get(k, F0) + sgn * vv
            rows.append(val)

    solder = [{} for _ in range(16)]
    e0 = get_frame(x_int, y_int)
    for r, t, u, v, sgn in PLAQUETTE_DATA:
        Pm, _ = plaq(z0, r, t)
        Pi = {k: mat_l_inv(m) for k, m in Pm.items()}
        R = {k: mat_scale(m, F1_2) for k, m in jet_add(Pm, {k2: mat_neg(m2) for k2, m2 in Pi.items()}).items()}
        for a in range(4):
            eu_rep = {}
            for k, m in e0.items():
                mc = list(m)
                for ri in range(4):
                    mc[ri * 4 + u] = F1 if (k == (0, 0) and ri == a) else F0
                eu_rep[k] = mc
            for k, vv in scalar_pair(eu_rep, u, v, R).items():
                solder[4 * a + u][k] = solder[4 * a + u].get(k, F0) + sgn * vv
            ev_rep = {}
            for k, m in e0.items():
                mc = list(m)
                for ri in range(4):
                    mc[ri * 4 + v] = F1 if (k == (0, 0) and ri == a) else F0
                ev_rep[k] = mc
            for k, vv in scalar_pair(ev_rep, u, v, R).items():
                solder[4 * a + v][k] = solder[4 * a + v].get(k, F0) + sgn * vv
    return rows + solder

def main():
    t0 = time.time()
    wpath = Path(__file__).resolve().parent / "degree5_exact_witness.json"
    corr_link, corr_frame = load_witness(wpath)
    # 36 points suffice for exact degree-<=7 polynomial identity; we check 45 points (degree <= 8)
    pts = [(i, d - i) for d in range(9) for i in range(d, -1, -1)]
    assert len(pts) == 45
    for idx, (gx, gy) in enumerate(pts):
        all_rows = eval_euler_exact_Q(gx, gy, corr_link, corr_frame)
        assert len(all_rows) == 40
        for r_i, row in enumerate(all_rows):
            for order in RETAINED_ORDERS:
                val = row.get(order, F0)
                assert val == F0, f"NONZERO at point ({gx},{gy}), row {r_i}, order {order}: {val}"
    dt = time.time() - t0
    report = {
        "status": "EXACT_Q_DEGREE5_CUBIC_RESCUE_PASS",
        "retained_orders_count": len(RETAINED_ORDERS),
        "retained_orders": [list(o) for o in RETAINED_ORDERS],
        "euler_rows_checked_per_point": 40,
        "exact_Q_points_verified": len(pts),
        "polynomial_degree_certified": 8,
        "elapsed_seconds": round(dt, 2),
    }
    print(json.dumps(report, indent=2, sort_keys=True))
    print("PASS: ALL 40 original six-plaquette Euler rows vanish IDENTICALLY over Q[x,y] at all 15 retained orders through [a^3*b^2] and [a^2*b^3]!")

if __name__ == "__main__":
    main()
