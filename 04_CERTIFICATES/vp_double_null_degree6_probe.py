#!/usr/bin/env python3
"""Exact F_p probe (p = 1000003) of the degree-6 crossed-null double-null jet
starting from degree5_exact_witness.json.

Certifies that:
1. All 40 original six-plaquette Euler rows vanish identically at all 15 retained
   orders through degree 5 ((0,0) ... (3,2), (2,3)) at the generic point (2,3) mod p.
2. The exact leading nonzero degree-6 obstruction profile on the degree-5 cubic-rescue
   branch is:
     (4,2): conn 12/24, solder 5/16
     (3,3): conn 24/24, solder 16/16
     (2,4): conn 12/24, solder 5/16
"""
import itertools
import json
from fractions import Fraction
from pathlib import Path

P = 1000003


def inv(x):
    return pow(x % P, P - 2, P)


def frac_p(f):
    return (f.numerator % P) * inv(f.denominator) % P


F1_2 = inv(2)
F1_4 = inv(4)
F1_8 = inv(8)
ETA = [0, 1, 0, 0, 1, 0, 0, 0, 0, 0, P - 1, 0, 0, 0, 0, P - 1]


def mzero():
    return [0] * 16


def meye():
    m = [0] * 16
    m[0] = m[5] = m[10] = m[15] = 1
    return m


def madd(A, B):
    return [(a + b) % P for a, b in zip(A, B)]


def msub(A, B):
    return [(a - b) % P for a, b in zip(A, B)]


def mneg(A):
    return [(-a) % P for a in A]


def mscale(A, c):
    c %= P
    if c == 0:
        return [0] * 16
    if c == 1:
        return list(A)
    return [(a * c) % P for a in A]


def mmul(A, B):
    out = [0] * 16
    for i in range(4):
        i4 = i * 4
        a0, a1, a2, a3 = A[i4], A[i4 + 1], A[i4 + 2], A[i4 + 3]
        for j in range(4):
            out[i4 + j] = (a0 * B[j] + a1 * B[4 + j] + a2 * B[8 + j] + a3 * B[12 + j]) % P
    return out


def mlinv(M):
    Mt = [M[j * 4 + i] for i in range(4) for j in range(4)]
    return mmul(ETA, mmul(Mt, ETA))


def Emat(i, j):
    m = [0] * 16
    m[i * 4 + j] = 1
    return m


N2 = madd(Emat(1, 2), Emat(2, 0))
N3 = madd(Emat(1, 3), Emat(3, 0))
M2 = madd(Emat(0, 2), Emat(2, 1))
M3 = madd(Emat(0, 3), Emat(3, 1))
Boost = msub(Emat(1, 1), Emat(0, 0))
Rot = msub(Emat(2, 3), Emat(3, 2))
PAIRS = list(itertools.combinations(range(4), 2))
G_GEN = [mmul(msub(Emat(i, j), Emat(j, i)), ETA) for i, j in PAIRS]


def levi(a, b, c, d):
    arr = [a, b, c, d]
    return 1 if sum(arr[i] > arr[j] for i in range(4) for j in range(i + 1, 4)) % 2 == 0 else P - 1


SCALAR_PAIR = [
    (a, b, *[k for k in range(4) if k not in (a, b)], levi(a, b, *[k for k in range(4) if k not in (a, b)]))
    for a, b in PAIRS
]
PLAQ = SCALAR_PAIR
CORR_11 = [mscale(Rot, F1_8), mscale(mneg(Rot), F1_8), mscale(msub(M3, N3), F1_8), mscale(msub(N2, M2), F1_8)]

LOW_ORDERS = (
    (0, 0), (1, 0), (0, 1), (2, 0), (0, 2), (1, 1),
    (2, 1), (1, 2), (3, 0), (0, 3),
    (2, 2), (3, 1), (1, 3),
    (3, 2), (2, 3),
)
DEG6_ORDERS = ((4, 2), (3, 3), (2, 4))
RETAINED = LOW_ORDERS + DEG6_ORDERS
RSET = set(RETAINED)


def monomials(deg):
    return tuple((i, d - i) for d in range(deg + 1) for i in range(d, -1, -1))


def load_witness():
    wpath = (
        Path(__file__).resolve().parent.parent
        / "02_REGISTRY"
        / "gr_assembly"
        / "sources"
        / "d0_double_null_degree5_cubic_rescue_2027-01-01"
        / "degree5_exact_witness.json"
    )
    data = json.loads(wpath.read_text(encoding="utf-8"))
    corr_link = [{} for _ in range(4)]
    corr_frame = {}
    for key, entry in data.items():
        pa, pb = (int(x) for x in key.split(","))
        order = (pa, pb)
        deg = entry["degree"]
        mons = monomials(deg)
        m = len(mons)
        nz = {int(k): frac_p(Fraction(v[0], v[1])) for k, v in entry["nonzero"].items()}
        for axis in range(4):
            mp = [{} for _ in range(16)]
            for gi in range(6):
                G = G_GEN[gi]
                nzg = [(ei, G[ei]) for ei in range(16) if G[ei] != 0]
                base = (axis * 6 + gi) * m
                for mi, mon in enumerate(mons):
                    c = nz.get(base + mi, 0)
                    if c:
                        for ei, gv in nzg:
                            mp[ei][mon] = (mp[ei].get(mon, 0) + c * gv) % P
            corr_link[axis][order] = mp
        fp = [{} for _ in range(16)]
        for ei in range(16):
            base = (24 + ei) * m
            for mi, mon in enumerate(mons):
                c = nz.get(base + mi, 0)
                if c:
                    fp[ei][mon] = c
        corr_frame[order] = fp
    return corr_link, corr_frame


def eval_mp(mp, x, y):
    out = [0] * 16
    nz = False
    for i, d in enumerate(mp):
        if d:
            acc = 0
            for (ix, iy), c in d.items():
                acc = (acc + c * pow(x, ix, P) * pow(y, iy, P)) % P
            if acc:
                out[i] = acc
                nz = True
    return out if nz else None


def jadd(A, B):
    out = dict(A)
    for k, v in B.items():
        out[k] = madd(out[k], v) if k in out else v
    return out


def jmul(A, B):
    out = {}
    for (p1, q1), m1 in A.items():
        for (p2, q2), m2 in B.items():
            k = (p1 + p2, q1 + q2)
            if k not in RSET:
                continue
            pr = mmul(m1, m2)
            out[k] = madd(out[k], pr) if k in out else pr
    return out


def jexp6(W):
    I = meye()
    out = {(0, 0): I}
    term = {(0, 0): I}
    for n in range(1, 7):
        term = jmul(term, W)
        if not term:
            break
        in_ = inv(n)
        term = {k: mscale(v, in_) for k, v in term.items()}
        out = jadd(out, term)
    return out


def sjmul(A, B):
    out = {}
    for (p1, q1), v1 in A.items():
        if not v1:
            continue
        for (p2, q2), v2 in B.items():
            if not v2:
                continue
            k = (p1 + p2, q1 + q2)
            if k not in RSET:
                continue
            out[k] = (out.get(k, 0) + v1 * v2) % P
    return out


def eval_point(xi, yi, corr_link, corr_frame):
    lc, fc = {}, {}

    def gframe(sx, sy):
        key = (sx, sy)
        if key not in fc:
            x, y = sx % P, sy % P
            out = {(0, 0): meye()}
            if x:
                m = mzero()
                m[4] = (x * F1_2) % P
                out[(1, 0)] = m
            if y:
                m = mzero()
                m[1] = (y * F1_2) % P
                out[(0, 1)] = m
            for o, mp in corr_frame.items():
                m = eval_mp(mp, x, y)
                if m:
                    out[o] = madd(out[o], m) if o in out else m
            fc[key] = out
        return fc[key]

    def glink(sx, sy, axis, back):
        key = (sx, sy, axis, back)
        if key not in lc:
            x, y = sx % P, sy % P
            qv = (x * y * F1_4) % P
            invO = {(0, 0): 1}
            if qv:
                invO[(1, 1)] = qv
                invO[(2, 2)] = (qv * qv) % P
                invO[(3, 3)] = (qv * qv * qv) % P
            wb = [{}, {}, {}, {}]
            a0 = sjmul({(1, 0): F1_2}, invO)
            c0 = sjmul({(1, 1): (-y * F1_8) % P}, invO)
            d0 = sjmul({(1, 1): (y * F1_8) % P}, invO)
            b1 = sjmul({(0, 1): F1_2}, invO)
            c1 = sjmul({(1, 1): (-x * F1_8) % P}, invO)
            d1 = c1

            def asm(j, sj, M):
                for k, v in sj.items():
                    if v:
                        sm = mscale(M, v)
                        j[k] = madd(j[k], sm) if k in j else sm

            asm(wb[0], a0, N2)
            asm(wb[0], c0, M2)
            asm(wb[0], c1, M3)
            asm(wb[1], c0, N2)
            asm(wb[1], c1, N3)
            asm(wb[1], b1, M3)
            asm(wb[2], d0, Boost)
            asm(wb[3], d1, Boost)
            if axis == 0:
                W = dict(wb[0])
                if x:
                    hx = (x * F1_2) % P
                    for (pa, pb), m in wb[1].items():
                        k = (pa + 1, pb)
                        if k in RSET:
                            sm = mscale(m, hx)
                            W[k] = madd(W[k], sm) if k in W else sm
            elif axis == 1:
                W = dict(wb[1])
                if y:
                    jy = (y * F1_2) % P
                    for (pa, pb), m in wb[0].items():
                        k = (pa, pb + 1)
                        if k in RSET:
                            sm = mscale(m, jy)
                            W[k] = madd(W[k], sm) if k in W else sm
            else:
                W = dict(wb[axis])
            W[(1, 1)] = madd(W[(1, 1)], CORR_11[axis]) if (1, 1) in W else list(CORR_11[axis])
            for o, mp in corr_link[axis].items():
                m = eval_mp(mp, x, y)
                if m:
                    W[o] = madd(W[o], m) if o in W else m
            U = jexp6(W)
            lc[key] = {k: mlinv(v) for k, v in U.items()} if back else U
        return lc[key]

    def shift4(z, ax, k=1):
        l = list(z)
        l[ax] += k
        return tuple(l)

    def plaq(base, r, t, target=None, tax=None, X=None):
        ed = ((base, r, False), (shift4(base, r), t, False), (shift4(base, t), r, True), (base, t, True))
        Pm = {(0, 0): meye()}
        dPm = {}
        for st, ax, bk in ed:
            U = glink(st[2], st[3], ax, bk)
            if X is not None and st == target and ax == tax:
                dU = {k: mmul(m, mneg(X)) for k, m in U.items()} if bk else {k: mmul(X, m) for k, m in U.items()}
                dPm = jadd(jmul(dPm, U), jmul(Pm, dU))
            elif dPm:
                dPm = jmul(dPm, U)
            Pm = jmul(Pm, U)
        return Pm, dPm

    def spair(ej, u, v, Rj):
        RR = {k: mmul(m, ETA) for k, m in Rj.items()}
        eu = [{k: m[a * 4 + u] for k, m in ej.items() if m[a * 4 + u]} for a in range(4)]
        ev = [{k: m[a * 4 + v] for k, m in ej.items() if m[a * 4 + v]} for a in range(4)]
        out = {}
        for a, b, c, d, sgn in SCALAR_PAIR:
            t1 = sjmul(eu[a], ev[b])
            t2 = sjmul(eu[b], ev[a])
            val = dict(t1)
            for k, vv in t2.items():
                val[k] = (val.get(k, 0) - vv) % P
            rrcd = {k: m[c * 4 + d] for k, m in RR.items() if m[c * 4 + d]}
            if not val or not rrcd:
                continue
            for k, vv in sjmul(val, rrcd).items():
                out[k] = (out.get(k, 0) + sgn * vv) % P
        return out

    z0 = (0, 0, xi, yi)
    rows = []
    for axis in range(4):
        for X in G_GEN:
            val = {}
            for r, t, u, v, sgn in PLAQ:
                if axis not in (r, t):
                    continue
                oth = t if axis == r else r
                for base in (z0, shift4(z0, oth, -1)):
                    Pm, dPm = plaq(base, r, t, z0, axis, X)
                    Pi = {k: mlinv(m) for k, m in Pm.items()}
                    dR = {k: mscale(m, F1_2) for k, m in jadd(dPm, jmul(jmul(Pi, dPm), Pi)).items()}
                    for k, vv in spair(gframe(base[2], base[3]), u, v, dR).items():
                        val[k] = (val.get(k, 0) + sgn * vv) % P
            rows.append(val)
    solder = [{} for _ in range(16)]
    e0 = gframe(xi, yi)
    for r, t, u, v, sgn in PLAQ:
        Pm, _ = plaq(z0, r, t)
        Pi = {k: mlinv(m) for k, m in Pm.items()}
        R = {k: mscale(m, F1_2) for k, m in jadd(Pm, {k2: mneg(m2) for k2, m2 in Pi.items()}).items()}
        for a in range(4):
            eu_r, ev_r = {}, {}
            for k, m in e0.items():
                mc, mv = list(m), list(m)
                for ri in range(4):
                    mc[ri * 4 + u] = 1 if (k == (0, 0) and ri == a) else 0
                    mv[ri * 4 + v] = 1 if (k == (0, 0) and ri == a) else 0
                eu_r[k] = mc
                ev_r[k] = mv
            for k, vv in spair(eu_r, u, v, R).items():
                solder[4 * a + u][k] = (solder[4 * a + u].get(k, 0) + sgn * vv) % P
            for k, vv in spair(ev_r, u, v, R).items():
                solder[4 * a + v][k] = (solder[4 * a + v].get(k, 0) + sgn * vv) % P
    return rows + solder


def main():
    corr_link, corr_frame = load_witness()
    res = eval_point(2, 3, corr_link, corr_frame)
    for o in LOW_ORDERS:
        assert all(res[i].get(o, 0) == 0 for i in range(40)), f"nonzero residual at {o}"
    profile = {}
    for o in DEG6_ORDERS:
        cnz = sum(1 for i in range(24) if res[i].get(o, 0) != 0)
        snz = sum(1 for i in range(24, 40) if res[i].get(o, 0) != 0)
        profile[o] = (cnz, snz)
    assert profile == {(4, 2): (12, 5), (3, 3): (24, 16), (2, 4): (12, 5)}, profile
    print(
        "PASS_DOUBLE_NULL_DEGREE6_PROBE "
        "low_orders_zero=15/15 (4,2)=12/24,5/16 (3,3)=24/24,16/16 (2,4)=12/24,5/16"
    )


if __name__ == "__main__":
    main()
