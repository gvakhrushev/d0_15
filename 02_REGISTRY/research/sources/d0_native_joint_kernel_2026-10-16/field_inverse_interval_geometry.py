"""Outward full16 geometry for an arbitrary nonzero L=8 field-only mode.

The fixed decimal square matrix B is supplied by field_inverse_choice.py.
The proof data here are interval enclosures of the complete moving native
quotient chart over the pinned (d,o) root rectangle.  No spectrum is chosen
or inferred in this module.
"""
from __future__ import annotations

import hashlib
import importlib.util
import json
import math
from pathlib import Path

import mpmath as mp
import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[4]
L = 8


def require(condition, label):
    if not bool(condition):
        raise ArithmeticError("field_inverse_interval_geometry:" + label)


def load(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def roots_iv():
    iv = mp.iv
    s2 = iv.sqrt(2)
    return [iv.mpc(1, 0), iv.mpc(s2/2, s2/2), iv.mpc(0, 1),
            iv.mpc(-s2/2, s2/2), iv.mpc(-1, 0),
            iv.mpc(-s2/2, -s2/2), iv.mpc(0, -1),
            iv.mpc(s2/2, -s2/2)]


def roots_mp():
    s2 = mp.sqrt(2)
    return [mp.mpc(1), mp.mpc(1/s2, 1/s2), mp.j,
            mp.mpc(-1/s2, 1/s2), mp.mpc(-1),
            mp.mpc(-1/s2, -1/s2), -mp.j,
            mp.mpc(1/s2, -1/s2)]


def cross(x, y, zero):
    return [x[1]*y[2]-x[2]*y[1],
            x[2]*y[0]-x[0]*y[2],
            x[0]*y[1]-x[1]*y[0]]


def chart_columns(q, a, b, constructor, phases):
    """Exact native mean-slice columns in the owned order, over scalars."""
    zero = constructor(0)
    one = constructor(1)
    eta = [1, -1, -1, -1]
    F = [[(a-b if r == c else zero)+b for c in range(4)]
         for r in range(4)]
    legs = [[F[r][c]*eta[c] for c in range(4)] for r in range(4)]
    kappa = [one-phases[q[r] % L] for r in range(4)]
    active = [r for r in range(4) if q[r] % L != 0]
    inactive = [r for r in range(4) if q[r] % L == 0]
    columns = []

    def empty():
        return ([[zero for _ in range(4)] for _ in range(4)],
                [[zero for _ in range(3)] for _ in range(4)])

    for r in active[:-1]:
        last = active[-1]
        for j in range(3):
            av, omega = empty()
            er = [one if c == j else zero for c in range(3)]
            el = [-one if c == j else zero for c in range(3)]
            av[r][1:] = cross(er, legs[r][1:], zero)
            av[last][1:] = cross(el, legs[last][1:], zero)
            omega[r] = [kappa[r]*x for x in er]
            omega[last] = [kappa[last]*x for x in el]
            columns.append((av, omega))
    for r in inactive:
        for j in range(4):
            av, omega = empty()
            av[r][j] = one
            columns.append((av, omega))
        av, omega = empty()
        omega[r] = list(legs[r][1:])
        columns.append((av, omega))
    require(len(columns) == 17-2*len(active), "complete_native_mean_slice_dimension")
    return legs, columns


def bounds(q, B, repo=None):
    """Return center matrices and whole-box outward geometry bounds."""
    q = tuple(int(x) % L for x in q)
    require(len(q) == 4 and any(q), "nonzero_four_component_q")
    n = len(B)
    require(n == len(B[0]) and n == 17-2*sum(x != 0 for x in q),
            "square_fixed_preconditioner_matches_mean_slice")
    mp.iv.dps = 80
    repo = ROOT if repo is None else Path(repo).resolve()
    geometry = load(HERE/"full_symbol_interval_geometry.py", "field_inverse_shared_geometry")
    chart = load(HERE/"native_chart_check.py", "field_inverse_owned_chart")
    operator = load(HERE/"ordered_operator_check.py", "field_inverse_owned_operator")
    chart.owned_definitions(repo)
    creators, exterior_order = operator.owned_car(repo)
    patterns = geometry._patterns(creators, operator)
    receipt = json.loads((repo/chart.RECEIPT).read_bytes())
    root = receipt["interval"]
    center = root["root_center"]
    radius = mp.iv.mpf(root["root_radius"])
    d = mp.iv.mpf(center[0])+mp.iv.mpf([-1, 1])*radius
    o = mp.iv.mpf(center[1])+mp.iv.mpf([-1, 1])*radius
    a_iv = (mp.iv.sqrt(d+3*o)+3*mp.iv.sqrt(d-o))/4
    b_iv = (mp.iv.sqrt(d+3*o)-mp.iv.sqrt(d-o))/4
    require(b_iv.a > 0 and (a_iv-b_iv).a > 0, "regular_root_rectangle")
    with mp.workdps(100):
        d0, o0 = map(mp.mpf, center)
        a0 = (mp.sqrt(d0+3*o0)+3*mp.sqrt(d0-o0))/4
        b0 = (mp.sqrt(d0+3*o0)-mp.sqrt(d0-o0))/4

    legs_iv, columns_iv = chart_columns(q, a_iv, b_iv, mp.iv.mpc, roots_iv())
    legs_0, columns_0 = chart_columns(q, a0, b0, mp.mpc, roots_mp())
    combined_iv = geometry._combine(columns_iv, B, mp.iv.mpc, mp.iv.mpc(0))
    combined_0 = geometry._combine(columns_0, B, mp.mpc, mp.mpc(0))
    ri, r0 = roots_iv(), roots_mp()
    barq_iv = [ri[(-q[r]) % L] for r in range(4)]
    barq_0 = [r0[(-q[r]) % L] for r in range(4)]
    arrays_iv = geometry._coefficients(legs_iv, combined_iv, barq_iv,
                                       patterns, mp.iv.mpc(0))
    arrays_0 = geometry._coefficients(legs_0, combined_0, barq_0,
                                      patterns, mp.mpc(0))
    plus, minus, constant = (
        geometry._numeric(arrays_0[i], (n, 4, 16, 16) if i < 2 else (n, 16, 16))
        for i in range(3))
    cu, iu = (geometry._numeric(arrays_0[i], (4, 16, 16)) for i in (3, 4))
    require(all(np.isfinite(x).all() for x in (plus, minus, constant, cu, iu)),
            "finite_center_full16_coefficients")

    eJ, jcoef, jnorm = [], [], []
    for i in range(n):
        err = mp.iv.mpf(0)
        for family, center_array in ((0, plus), (1, minus)):
            for r in range(4):
                err += geometry._HS_error(arrays_iv[family][i][r], center_array[i, r])
        err += geometry._HS_error(arrays_iv[2][i], constant[i])
        norm = mp.iv.mpf(0)
        for matrix in [*plus[i], *minus[i], constant[i]]:
            norm += geometry._numeric_HS_upper(matrix)
        eJ.append(float(mp.iv.mpf(8)*err.b))
        jcoef.append(float(norm.b))
        jnorm.append(float((8*norm).b))

    numeric_legs = np.array([[float(x) for x in row] for row in legs_0])
    leg_errors = [geometry._HS_error(legs_iv[r], numeric_legs[r]) for r in range(4)]
    delta_D_op = (2*8*sum(leg_errors, mp.iv.mpf(0))).b
    dcoef = mp.iv.mpf(0)
    for matrix in [*cu, *iu]:
        dcoef += geometry._numeric_HS_upper(matrix)
    delta_D_F = (4*delta_D_op).b

    roots_float = np.array([complex(z) for z in r0])
    phase_errors = []
    for approximate, exact in zip(roots_float, ri):
        dr = mp.iv.mpf(float(approximate.real))-exact.real
        di = mp.iv.mpf(float(approximate.imag))-exact.imag
        phase_errors.append(mp.iv.sqrt(dr*dr+di*di).b)
    phase_error = max(phase_errors)
    return {"q": q, "plus": plus, "minus": minus, "constant": constant,
            "cu": cu, "iu": iu, "legs_center": numeric_legs,
            "eJ_geom": eJ, "J_coefficient_norm_sum": jcoef,
            "J_mode_norm_upper": jnorm,
            "D_coefficient_norm_sum_unscaled": float(dcoef),
            "delta_D_op": float(delta_D_op), "delta_D_F": float(delta_D_F),
            "roots_float": roots_float, "phase_error": float(phase_error),
            "metadata": {"root_center": center, "root_radius": root["root_radius"],
                         "interval_digits": mp.iv.dps, "dimension": n,
                         "all16_full_fock_matrices": True,
                         "actual_exterior_order": list(exterior_order),
                         "chart_columns_move_on_entire_box": True,
                         "only_owned_spatial_representations_quotiented": True}}
