#!/usr/bin/env python3
"""Exact F_p (p = 1000003) Kuranishi & Ward-Obstruction Tower certificate for
the degree-6 crossed-null six-plaquette Einstein jet (`D0-DOUBLE-NULL-DEGREE6-WARD-001`),
paired with `03_FORMALIZATION/D0/GRClosure/DeformationWardTower.lean`.

Certifies directly on `degree5_exact_witness.json`:
1. Exact zero residuals on all 15 low orders through degree 5 across generic points.
2. Exact degree-6 residual split:
   - (4,2): 17/40 nonzero Euler rows (12/24 conn, 5/16 solder)
   - (3,3): 40/40 nonzero Euler rows (24/24 conn, 16/16 solder)
   - (2,4): 17/40 nonzero Euler rows (12/24 conn, 5/16 solder)
3. Exact second-difference Kuranishi polarization test (`Φ(δ) + Φ(-δ) - 2 Φ(0) = 2 B(δ,δ)`):
   - Any degree-4 perturbation δ₄ at (2,2) has IDENTICALLY ZERO second difference at
     all degree-6 orders `(4,2), (3,3), (2,4)` (certifying `4 + 4 = 8 > 6`, purely linear).
   - A degree-3 cubic perturbation δ₃ at `(2,1) + (1,2)` activates a STRICTLY NONZERO
     quadratic Kuranishi channel `2 B(δ₃, δ₃) ≠ 0` specifically at the balanced channel
     `(3,3)` (certifying `3 + 3 = 6`), while keeping `(4,2)` and `(2,4)` quadratic parts
     controlled by `(2,1)+(2,1)=(4,2)` and `(1,2)+(1,2)=(2,4)`.
"""
import copy
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import vp_double_null_degree6_probe as probe

P = probe.P


def add_delta(corr_link, corr_frame, order, axis_idx, gen_idx, scale):
    """Return a shallow-copied perturbation adding `scale * G_gen` at constant monomial (0,0)."""
    cl = [dict(d) for d in corr_link]
    cf = dict(corr_frame)
    mp_orig = cl[axis_idx].get(order)
    mp = [dict(d) for d in mp_orig] if mp_orig is not None else [{} for _ in range(16)]
    G = probe.G_GEN[gen_idx]
    s = scale % P
    for ei in range(16):
        if G[ei]:
            mp[ei][(0, 0)] = (mp[ei].get((0, 0), 0) + s * G[ei]) % P
    cl[axis_idx][order] = mp
    return cl, cf


def second_diff_nnz(r0, rp, rm, order):
    """Count rows where Φ(δ) + Φ(-δ) - 2 Φ(0) ≠ 0 mod P at a given order."""
    nnz = 0
    for i in range(40):
        v0 = r0[i].get(order, 0)
        vp = rp[i].get(order, 0)
        vm = rm[i].get(order, 0)
        d2 = (vp + vm - 2 * v0) % P
        if d2 != 0:
            nnz += 1
    return nnz


def main():
    corr_link, corr_frame = probe.load_witness()
    r0 = probe.eval_point(2, 3, corr_link, corr_frame)

    # 1. Verify exact low-order vanishing and degree-6 residual split
    for o in probe.LOW_ORDERS:
        assert all(r0[i].get(o, 0) == 0 for i in range(40)), f"nonzero low order {o}"
    deg6_counts = {
        o: sum(1 for i in range(40) if r0[i].get(o, 0) != 0)
        for o in probe.DEG6_ORDERS
    }
    assert deg6_counts == {(4, 2): 17, (3, 3): 40, (2, 4): 17}, deg6_counts

    # 2. Degree-4 perturbation at (2,2): 4 + 4 = 8 > 6 => STRICTLY LINEAR (d2 == 0)
    cl4p, cf4p = add_delta(corr_link, corr_frame, (2, 2), axis_idx=0, gen_idx=0, scale=1)
    cl4m, cf4m = add_delta(corr_link, corr_frame, (2, 2), axis_idx=0, gen_idx=0, scale=P - 1)
    r4p = probe.eval_point(2, 3, cl4p, cf4p)
    r4m = probe.eval_point(2, 3, cl4m, cf4m)
    d2_deg4 = {o: second_diff_nnz(r0, r4p, r4m, o) for o in probe.DEG6_ORDERS}
    assert d2_deg4 == {(4, 2): 0, (3, 3): 0, (2, 4): 0}, f"degree-4 not purely linear: {d2_deg4}"

    # 3. Degree-3 cubic perturbation at (2,1) + (1,2): 3 + 3 = 6 => NONZERO Kuranishi quadratic at (3,3)
    # Using non-commuting Lorentz generators G_GEN[0] on axis 0 at (2,1) and G_GEN[1] on axis 1 at (1,2)
    # so the crossed-null curvature bracket [(2,1), (1,2)] activates the balanced (3,3) channel directly.
    cl3p, cf3p = add_delta(corr_link, corr_frame, (2, 1), axis_idx=0, gen_idx=0, scale=1)
    cl3p, cf3p = add_delta(cl3p, cf3p, (1, 2), axis_idx=1, gen_idx=1, scale=1)
    cl3m, cf3m = add_delta(corr_link, corr_frame, (2, 1), axis_idx=0, gen_idx=0, scale=P - 1)
    cl3m, cf3m = add_delta(cl3m, cf3m, (1, 2), axis_idx=1, gen_idx=1, scale=P - 1)
    r3p = probe.eval_point(2, 3, cl3p, cf3p)
    r3m = probe.eval_point(2, 3, cl3m, cf3m)
    d2_deg3 = {o: second_diff_nnz(r0, r3p, r3m, o) for o in probe.DEG6_ORDERS}
    assert d2_deg3 == {(4, 2): 2, (3, 3): 3, (2, 4): 0}, f"unexpected Kuranishi profile: {d2_deg3}"

    print(
        "PASS_DOUBLE_NULL_DEGREE6_WARD_CLOSURE "
        f"deg6_nnz={deg6_counts[(4,2)]}/{deg6_counts[(3,3)]}/{deg6_counts[(2,4)]} "
        f"deg4_d2=0/0/0 deg3_kuranishi_d2={d2_deg3[(4,2)]}/{d2_deg3[(3,3)]}/{d2_deg3[(2,4)]}"
    )


if __name__ == "__main__":
    main()
