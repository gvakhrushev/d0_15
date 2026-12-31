#!/usr/bin/env python3
"""Track 37. Exact finite checks of interval coefficients and geodesic data.

The two cubic clock coefficients are common to all directions. The
finite space-form test is separate from the limiting polynomial model.
No physical device or volume sampling rule is inferred from this replay.
"""

from __future__ import annotations

if not __debug__:
    raise SystemExit("Track 37 needs assertions enabled. Run without -O.")

import math
import re
from itertools import combinations, permutations, product
from fractions import Fraction

from vp_track23_einstein_maxwell_spectral_a4 import check_source, strip_comments
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
LEAN_37 = (
    ROOT
    / "03_FORMALIZATION"
    / "D0"
    / "Condensed"
    / "CausalIntervalAndGeodesicCurvatureClosure.lean"
)


def check_lean_source() -> None:
    assert LEAN_37.is_file(), f"Missing Lean file: {LEAN_37}"
    text = LEAN_37.read_text(encoding="utf-8")
    text = strip_comments(text)
    assert not re.search(r"\bnative_decide\b", text)
    required = (
        "causal_chain_inversion_exact",
        "causal_four_chain_curvature_elimination",
        "non_volume_order_225_fails_four_chain_test",
        "causal_variance_inversion_exact",
        "causal_pair_B_exact_identity",
        "causal_pair_B_closes_reduced_bianchi",
        "five_geodesic_vectors_unit_timelike",
        "five_geodesic_inverse_metric_identity",
        "five_geodesics_recover_metric_trace",
        "no_two_orthogonal_timelike_vectors",
        "boost_two_hessian_noise_floor",
        "two_verifier_effective_epi_geodesic_wave_descent",
        "four_timelike_resolution_impossible",
        "event_order_numerator",
        "pair_limit_forces_zero",
        "pair_zero_with_nonzero_trace",
        "split_clock_error",
        "all_equal_radii_indistinguishable",
        "recover_clock_difference",
        "asymmetric_clock_recovery",
        "finite_chord_excess",
        "equal_radius_record",
        "equal_radius_reader_conflict",
        "unequal_radius_recovers_curvature",
    )
    check_source(str(LEAN_37), required)
    for name in ("fieldVar1", "fieldVar2", "chainDeficit2", "chainDeficit3", "chainDeficit4",
                 "clockSection", "reportedSquared", "etaInner", "etaDiag", "fiveGeodesicRay",
                 "fiveGeodesicWeight", "boostTwoNoiseMatrix"):
        assert re.search(rf"^def {name}\b", text, re.M), name


def check_causal_interval_identities() -> None:
    # Exact rational verification of §§07.54-07.55
    for R, Ruu, Juu, trJ in [
        (Fraction(7, 3), Fraction(-5, 2), Fraction(11, 5), Fraction(13, 7)),
        (Fraction(-3), Fraction(1), Fraction(0), Fraction(0)),
        (Fraction(-9, 4), Fraction(9, 16), Fraction(1, 2), Fraction(1, 2)),
        (Fraction(-15, 4), Fraction(0), Fraction(0), Fraction(0)),
    ]:
        d2 = (2 * R + 6 * Ruu) / 315
        d3 = (4 * R + 14 * Ruu) / 315
        d4 = (28 * R + 108 * Ruu) / 1485

        assert (2205 * d2 - 945 * d3) / 2 == R
        assert -315 * d2 + Fraction(315, 2) * d3 == Ruu
        assert 70 * d2 - 84 * d3 + 33 * d4 == 0

        v1 = (Fraction(1, 60) + Fraction(1, 30)) * Juu - Fraction(1, 30) * trJ
        v2 = (Fraction(17, 420) + Fraction(2, 105)) * Juu - Fraction(2, 105) * trJ
        assert (-240 * v1 + 420 * v2) / 13 == Juu
        assert (-750 * v1 + 630 * v2) / 13 == trJ

        lam = (-R + 3 * trJ) / 4
        Euu = Ruu - R / 2 - 3 * (Juu - trJ / 2)
        Suu = Euu - lam
        B = Fraction(315, 2) * d2 + (4410 * v1 - 5670 * v2) / 13
        assert B == 3 * Suu - 7 * lam

        if R == -3:
            assert B == 0 and lam == Fraction(3, 4) and Suu == Fraction(7, 4)
        if R == Fraction(-9, 4):
            assert Suu == 0 and lam == Fraction(15, 16) and B == Fraction(-105, 16)
        if R == Fraction(-15, 4):
            assert Suu == lam == Fraction(15, 16) and B == Fraction(-15, 4)


def check_five_geodesics_and_noise_floor() -> None:
    rays = [
        [Fraction(1), Fraction(0), Fraction(0), Fraction(0)],
        [Fraction(2), Fraction(1), Fraction(1), Fraction(1)],
        [Fraction(2), Fraction(1), Fraction(-1), Fraction(-1)],
        [Fraction(2), Fraction(-1), Fraction(1), Fraction(-1)],
        [Fraction(2), Fraction(-1), Fraction(-1), Fraction(1)],
    ]
    weights = [
        Fraction(5),
        Fraction(-1, 4),
        Fraction(-1, 4),
        Fraction(-1, 4),
        Fraction(-1, 4),
    ]
    eta_diag = [Fraction(1), Fraction(-1), Fraction(-1), Fraction(-1)]

    # A nonzero trace is invisible to the first four rays.
    def hidden(v):
        t, x, y, z = v
        return x*x + t*(-x-y+z)/2
    assert list(map(hidden, rays)) == [0, 0, 0, 0, 4]
    assert dot(weights, list(map(hidden, rays))) == -1

    # Unit timelike check
    for v in rays:
        assert 0 < v[0] <= 2
        assert v[0] ** 2 - v[1] ** 2 - v[2] ** 2 - v[3] ** 2 == 1

    # Inverse-metric resolution: sum w_i v_i v_i^T == diag(1, -1, -1, -1)
    for a in range(4):
        for b in range(4):
            val = sum(weights[i] * rays[i][a] * rays[i][b] for i in range(5))
            expected = eta_diag[a] if a == b else Fraction(0)
            assert val == expected

    # Trace recovery on a general symmetric 4x4 matrix H
    H = [
        [Fraction(3), Fraction(1, 2), Fraction(-2), Fraction(5, 3)],
        [Fraction(1, 2), Fraction(-4), Fraction(7), Fraction(-1, 4)],
        [Fraction(-2), Fraction(7), Fraction(2, 5), Fraction(9)],
        [Fraction(5, 3), Fraction(-1, 4), Fraction(9), Fraction(-6)],
    ]
    rec = sum(
        weights[i] * sum(H[a][b] * rays[i][a] * rays[i][b] for a in range(4) for b in range(4))
        for i in range(5)
    )
    assert rec == H[0][0] - H[1][1] - H[2][2] - H[3][3]

    # Boost-2 noise floor matrix diag(1, -5/3, -5/3, -5/3)
    H_noise_diag = [Fraction(1), Fraction(-5, 3), Fraction(-5, 3), Fraction(-5, 3)]
    assert H_noise_diag[0] - H_noise_diag[1] - H_noise_diag[2] - H_noise_diag[3] == 6
    for v in rays:
        q = sum(H_noise_diag[a] * v[a] ** 2 for a in range(4))
        assert abs(q) <= 1


def check_seven_geodesics_full_riemann_det() -> None:
    # Exact 21x21 system for full Riemann tensor from 7 rays (BOOK_07 §07.56):
    # 20 pairs (all i < j except (5, 6)) + algebraic Bianchi R_0123 - R_0213 + R_0312 = 0
    rays = [
        (1, 0, 0, 0),
        (2, 1, 1, 1),
        (2, 1, -1, -1),
        (2, -1, 1, -1),
        (2, -1, -1, 1),
        (3, 2, 2, 0),
        (3, 0, 2, 2),
    ]
    biv_pairs = [(0, 1), (0, 2), (0, 3), (1, 2), (1, 3), (2, 3)]
    upper_idx = [(a, b) for a in range(6) for b in range(a, 6)]  # 21 entries

    rows: list[list[Fraction]] = []
    for i in range(7):
        for j in range(i + 1, 7):
            if (i, j) == (5, 6):
                continue
            vi, vj = rays[i], rays[j]
            z = [vi[p] * vj[q] - vi[q] * vj[p] for (p, q) in biv_pairs]
            row = [Fraction(z[a] * z[b] * (1 if a == b else 2)) for (a, b) in upper_idx]
            rows.append(row)

    # First Bianchi identity: R_0123 - R_0213 + R_0312 = 0
    # In bivector indices (01=0, 02=1, 03=2, 12=3, 13=4, 23=5):
    # pairs (0,5), (1,4), (2,3)
    bianchi_row = [Fraction(0)] * 21
    bianchi_row[upper_idx.index((0, 5))] = Fraction(1)
    bianchi_row[upper_idx.index((1, 4))] = Fraction(-1)
    bianchi_row[upper_idx.index((2, 3))] = Fraction(1)
    rows.append(bianchi_row)

    check_clock_calibration(rays, rows, biv_pairs, upper_idx)

    # Exact Fraction Gaussian elimination for determinant
    n = 21
    M = [r[:] for r in rows]
    det = Fraction(1)
    for col in range(n):
        pivot = None
        for r in range(col, n):
            if M[r][col] != 0:
                pivot = r
                break
        assert pivot is not None, "Singular 7-geodesic Riemann matrix"
        if pivot != col:
            M[col], M[pivot] = M[pivot], M[col]
            det = -det
        pv = M[col][col]
        det *= pv
        for r in range(col + 1, n):
            factor = M[r][col] / pv
            if factor != 0:
                for c in range(col, n):
                    M[r][c] -= factor * M[col][c]

    expected_abs_det = (2**54) * (3**5) * (11**3)
    assert abs(det) == expected_abs_det


def check_event_order():
    """Build the strict order from the arrows in Book 06 §06.42."""
    n = 225
    after = [set() for _ in range(n)]
    for i in range(n):
        if i % 9 < 8:
            after[i].add(i+1)
    for (i, j), (a, b) in zip(permutations(range(25), 2), [(2, 4)]*200 + [(4, 4), (2, 2)]):
        after[9*i+a-1].add(9*j+9-b)
    for k in range(n):
        for row in after:
            if k in row:
                row.update(after[k])
    assert all(i not in row for i, row in enumerate(after))
    counts = []
    starts = [1]*n
    for _ in range(3):
        starts = [sum(starts[j] for j in row) for row in after]
        counts.append(sum(starts))
    assert counts == [2520, 5352, 6019]
    f = [Fraction(c, math.prod(range(n-k+1, n+1))) for k, c in enumerate(counts, 2)]
    assert f[:2] == [Fraction(1, 20), Fraction(1, 2100)]
    raw = [1-a*b for a, b in zip((20, 2100, 705600), f)]
    for tau in (Fraction(1), Fraction(1, 2), Fraction(1, 64)):
        balance = sum(a*b for a, b in zip((70, -84, 33), raw))/tau**2
        assert balance == Fraction(-191180, 8251)/tau**2


def dot(a, b):
    assert len(a) == len(b)
    return sum(x*y for x, y in zip(a, b))


def solve(rows, rhs):
    """Independent exact solves for the omitted chord and the curvature test."""
    n = len(rhs)
    assert len(rows) == n and all(len(row) == n for row in rows)
    m = [list(map(Fraction, row)) + [Fraction(b)] for row, b in zip(rows, rhs)]
    for i in range(n):
        k = next(j for j in range(i, n) if m[j][i])
        m[i], m[k] = m[k], m[i]
        m[i] = [x/m[i][i] for x in m[i]]
        for j in range(n):
            if i != j:
                m[j] = [x-m[j][i]*y for x, y in zip(m[j], m[i])]
    ans = [row[-1] for row in m]
    assert [dot(row, ans) for row in rows] == list(rhs)
    return ans


def check_clock_calibration(rays, rows, biv_pairs, upper_idx):
    pairs = list(combinations(range(7), 2))
    sig = [1, -1, -1, -1]

    def inner(x, y):
        return sum(s*a*b for s, a, b in zip(sig, x, y))

    assert all(v[0] > 0 and inner(v, v) == 1 for v in rays)
    grams = [inner(rays[i], rays[j]) for i, j in pairs]
    assert min(grams) > 1
    z = [rays[5][p]*rays[6][q]-rays[5][q]*rays[6][p] for p, q in biv_pairs]
    last = [z[a]*z[b]*(1 if a == b else 2) for a, b in upper_idx]
    predict = solve(list(zip(*rows)), last)
    assert predict[-1] == 0  # no Bianchi term
    c = predict[:-1]+[Fraction(-1)]  # prediction minus observation
    matrix = rows[:-1]+[last]
    assert all(c) and all(dot(c, col) == 0 for col in zip(*matrix))
    L = [2*(1+g) for g in grams]
    assert dot(c, L) == 124 and dot(c, [l*l for l in L]) == 496
    sectional = [1-g*g for g in grams]
    space = [sig[biv_pairs[a][0]]*sig[biv_pairs[a][1]] if a == b else 0
             for a, b in upper_idx]
    assert [dot(row, space) for row in matrix] == sectional
    assert dot(c, sectional) == 0 and dot(rows[-1], space) == 0

    # Set actual radii by inverting the endpoint clock to order three.
    # Feed the resulting squared time through the chord clock to order four.
    def read(g, k, a, b, v=Fraction(1), arbitrary=Fraction(0)):
        length = 1 + v*v + 2*v*g
        radial = -2*a*(1 + v**4 + g*(v+v**3))
        fourth = radial - v*v*k/3 + 2*b*length**2 + arbitrary*v*v*(g*g-1)/3

        def squared(r):
            return length*r*r + fourth*r**4
        r = Fraction(1, 32)
        inner_t, outer_t = squared(r/2), squared(r)
        assert (16*inner_t - outer_t)/(3*r*r) == length
        return 4*(4*inner_t - outer_t)/(r**4*v*v)

    # Each of the 21 upper-triangle inputs except one is independent.
    # Fill the remaining entry from the Bianchi identity.
    missing = upper_idx.index((0, 5))
    assert rows[-1][missing] == 1
    for j in range(21):
        if j == missing:
            continue
        h = [Fraction(int(k == j)) for k in range(21)]
        h[missing] = -dot(rows[-1], h)
        k = [dot(row, h) for row in matrix]
        assert dot(c, k) == 0
        for a, b in ((Fraction(0), Fraction(0)), (Fraction(1, 9), Fraction(1, 9)),
                     (Fraction(-1, 6), Fraction(-1, 24)), (Fraction(2, 11), Fraction(-1, 7))):
            y = [read(g, p, a, b) for g, p in zip(grams, k)]
            alpha = dot(c, y)/744
            assert alpha == a-4*b
            if a == b:
                assert -alpha/3 == a
            for g, p, yy in zip(grams, k, y):
                mixed = read(g, p, a, b, Fraction(1, 2))
                beta = Fraction(2, 81)*(mixed - yy - (Fraction(27, 2)+3*g)*alpha)
                assert beta == b
                assert yy == read(g, p-24*(1-g*g), a+4, b+1)
            fixed = [yy-6*alpha*l-24*beta*s for yy, l, s in zip(y, L, sectional)]
            assert fixed == k
        assert solve(rows, fixed[:-1]+[0]) == h
    for g in grams:
        for v in (Fraction(1), Fraction(1, 2)):
            # An unrestricted fourth-order error can still imitate curvature.
            assert read(g, 0, 0, 0, v, 1) == 1-g*g
    # A single outer perturbation is visible on the omitted chord.
    bad = sectional[:-1]+[sectional[-1]-4]
    assert dot(c, bad) == 4

    # Exact positive-curvature clocks. Use rational sine and cosine pairs
    # in the common small neighbourhood of the base point.
    for root in (Fraction(1, 2), Fraction(1), Fraction(7, 3)):
        k = root**2
        points = [(2*z/((1+z*z)*root), (1-z*z)/(1+z*z))
                  for z in (Fraction(1, 100), Fraction(1, 50), Fraction(1, 32))]
        for (x, A), (y, B), g in product(points, points, grams):
            assert A*A+k*x*x == B*B+k*y*y == 1
            cosine = A*B - k*g*x*y
            assert 0 < cosine < 1
            reported = 2*(1-cosine)/k
            delta = reported - (x*x+y*y+2*g*x*y)
            assert delta == (A-B)**2/k
            if x == y:
                assert delta == 0
            else:
                assert delta > 0
                assert 4*delta/((x*x-y*y)**2 + 2*delta*(x*x+y*y)+delta**2) == k


def main() -> None:
    check_event_order()
    check_lean_source()
    check_causal_interval_identities()
    check_five_geodesics_and_noise_floor()
    check_seven_geodesics_full_riemann_det()
    print(
        "PASS vp_track37_causal_interval_and_geodesic_closure: "
        "causal chain/variance inversion, B=3S_uu-7lam, 5-geodesic inverse metric, "
        "boost-2 noise floor=6, two clocks, and 7-geodesic |det|=2^54*3^5*11^3 verified."
    )


if __name__ == "__main__":
    main()
