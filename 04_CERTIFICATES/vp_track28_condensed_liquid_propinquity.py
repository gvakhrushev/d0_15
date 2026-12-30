#!/usr/bin/env python3
"""Track 28. Finite sequence and decadic bridge checks, research draft.

The source scan locates Lean declarations. Finite prefixes cannot certify
completeness or a unique infinite fixed point. The bridge examples concern
the assigned D0 distances and bounds, with no identification with an
independent quantum propinquity or construction of a profinite family.
"""

from decimal import Context, Decimal, DecimalException
from fractions import Fraction as F
import math
from pathlib import Path
import sys

if not __debug__:
    raise SystemExit("Track 28 needs assertions enabled. Run without -O.")

from golden_arithmetic import add, positive, powphi, scale
from vp_track23_einstein_maxwell_spectral_a4 import check_source

CONDENSED = Path(__file__).resolve().parents[1] / "03_FORMALIZATION" / "D0" / "Condensed"
GOLDEN_INV = (math.sqrt(5.0) - 1.0) / 2.0
DELTA0 = (math.sqrt(5.0) - 2.0) / 2.0


def check_sources() -> None:
    # Absolute paths select this track's Condensed modules in the shared scanner.
    check_source(str(CONDENSED / "CondensedLiquidCompleteness.lean"), (
        "pLiquid_summable", "pLiquid_record_iff_summable", "pLiquidQuasinorm_nonneg",
        "pLiquidQuasinorm_le_bound", "pLiquid_term_le_quasinorm", "pLiquidQuasinorm_eq_zero_iff",
        "pLiquidQuasinorm_add_le", "pLiquidQuasinorm_smul", "pLiquidDist_summable",
        "pLiquidDist_eq_quasinorm_sub", "pLiquidDist_nonneg", "pLiquidDist_self", "pLiquidDist_symm",
        "pLiquidDist_eq_zero_iff", "pLiquidDist_not_separating", "pLiquidDist_triangle",
        "pLiquid_coord_le_dist", "pLiquid_sum_range_le_dist", "pLiquid_cauchy_converges",
        "pLiquid_limit_unique", "goldenTransferOp_dist_eq", "goldenInvReal_rpow_lt_one",
        "goldenTransferOp_unique_fixed_point", "pLiquid_zero_exponent_empty",
        "p_gt_one_breaks_subadditivity", "harmonic_not_pLiquid_of_le_one", "harmonic_not_pLiquid",
    ))
    check_source(str(CONDENSED / "CondensedQuantumPropinquity.lean"), (
        "stageStateSpace_nonempty_iff", "stateEval_dirac", "torus4Point_dist_le_two",
        "stateEval_sub_point_le", "stage_state_average_bound", "stage_state_monge_kantorovich_bound",
        "stage_weights_match", "rieffelLeibnizAndKernel_proved", "looseScale_constant_kernel",
        "curvedStagePropinquity_nonneg", "curvedStagePropinquity_self",
        "curvedStagePropinquity_eq_sum_lengths", "curvedStagePropinquity_symm",
        "curvedStagePropinquity_triangle", "latremoliereBridgeMetric_zero",
        "curvedStagePropinquity_pos_of_ne", "curvedStagePropinquity_le_cMax_inv",
        "latremoliereBridgeMetric_proved", "d0CurvedPropinquityTarget_rieffel",
        "d0CurvedPropinquityTarget_bridgeMetric", "d0CurvedPropinquityTarget_same_stage_pos",
        "d0CurvedPropinquityTarget_match", "condensed_family_uniform_propinquity",
        "condensed_family_uniform_weight_match", "condensed_family_uniform_golden_step",
        "unbounded_profinite_distortion_breaks_uniform_propinquity",
        "uniform_stage_cauchy_iff_bounded",
    ))


def finite_real(x) -> bool:
    try:
        return type(x) in (int, float, F) and math.isfinite(x)
    except OverflowError:
        return False


def absolute_gap(x, y):
    """Do not round a rational coordinate to its floating neighbour before subtraction."""
    if not finite_real(x) or not finite_real(y):
        raise ValueError("expected finite real coordinates")
    if type(x) is float and type(y) is float:
        gap = abs(x - y)
    else:
        gap = abs(F(x) - F(y))
    if not finite_real(gap):
        raise ValueError("difference overflow")
    return gap


def _powered_gap(x, y, p: float) -> float:
    gap = absolute_gap(x, y)
    if not gap:
        return 0.0
    if isinstance(gap, F) and float(gap) < sys.float_info.min:
        # The gap can round to zero even though its square root is representable.
        ctx = Context(prec=60)
        try:
            base = ctx.divide(Decimal(gap.numerator), Decimal(gap.denominator))
            term = float(ctx.power(base, Decimal.from_float(p)))
        except DecimalException as exc:
            raise ValueError("power outside decimal range") from exc
    else:
        term = float(gap) ** p
    if not math.isfinite(term) or term <= 0:
        raise ValueError("positive distance term outside floating range")
    return term


def pliquid_dist(u, v, p) -> float:
    """Approximate the sum on equal prefixes. Reject lost positive terms."""
    u, v = tuple(u), tuple(v)
    if len(u) != len(v):
        raise ValueError("unequal prefix lengths")
    try:
        if not finite_real(p) or not 0 < p <= 1 or float(p) == 0:
            raise ValueError("expected 0 < p <= 1")
        exponent = float(p)
        d = math.fsum(_powered_gap(x, y, exponent) for x, y in zip(u, v))
    except OverflowError as exc:
        raise ValueError("distance overflow") from exc
    if not math.isfinite(d):
        raise ValueError("nonfinite distance")
    return d


def check_bad_inputs() -> None:
    large = 2**53
    tiny = F(1, 10**400)
    assert pliquid_dist([large + 1], [float(large)], 1) == 1
    assert pliquid_dist([float(large)], [large + 1], F(1, 2)) == 1
    assert pliquid_dist([F(1, 10)], [0.1], 1) == float(F(0.1) - F(1, 10))
    assert pliquid_dist([tiny], [0], 0.5) == 1e-200
    assert pliquid_dist([tiny, F(0.1)], [tiny, 0.1], 1) == 0
    for u, v, p in (
        ([tiny], [0], 1), ([1, tiny], [0, 0], 1), ([1], [0], tiny),
        ([10**400], [0], 1),
        ([0], [0, 1], 1), ([0, 1], [0], 1), ([0], [1], 0), ([0], [1], -1),
        ([0], [1], 1.01), ([0], [1], math.nan), ([0], [1], math.inf),
        ([0], [1], True), ([math.nan], [1], 1), ([1], [-math.inf], 1),
        ([0], ["0"], 1), ([1e308], [-1e308], 1), ([1e308]*2, [0]*2, 1),
    ):
        try:
            pliquid_dist(u, v, p)
        except ValueError:
            continue
        raise AssertionError((u, v, p))


def check_track28a_pliquid_completeness() -> None:
    n_cut = 400
    u = [GOLDEN_INV ** n for n in range(n_cut)]
    v = [((-1) ** n) * (0.5 ** n) for n in range(n_cut)]
    w = [0.3 ** n for n in range(n_cut)]
    c = [0.5 ** n for n in range(n_cut)]

    def transfer(seq):
        return [c[0]] + [c[n] + GOLDEN_INV * seq[n - 1] for n in range(1, n_cut)]

    for p in (0.25, 0.5, 0.75, 1.0):
        duv = pliquid_dist(u, v, p)
        dvw = pliquid_dist(v, w, p)
        duw = pliquid_dist(u, w, p)
        assert pliquid_dist(u, u, p) == 0.0 < min(duv, dvw, duw)
        assert duw <= duv + dvw + 1e-12, f"Triangle inequality failed for p={p}"
        assert abs(duv - pliquid_dist(v, u, p)) < 1e-14
        assert pliquid_dist([0, -16], [1, 0], p) == 1 + 2 ** int(4*p)

        q = GOLDEN_INV ** p
        assert 0.0 < q < 1.0
        cur = [0.0] * n_cut
        # The final coordinate shifts outside the prefix. The infinite
        # equality in goldenTransferOp_dist_eq cannot be assumed here.
        last = cur[:-1] + [1.0]
        assert q * pliquid_dist(cur, last, p) > 0
        assert pliquid_dist(transfer(cur), transfer(last), p) == 0

        # On the prefix, T^(k+1)(0) - T^k(0) is r^k times c shifted by k.
        # The finite geometric sum accounts for every discarded coordinate.
        def step_distance(k):
            a = 0.5 ** p
            return q ** k * (1 - a ** (n_cut - k)) / (1 - a)

        prev_step = None
        for step in range(250):
            nxt = transfer(cur)
            d_step = pliquid_dist(cur, nxt, p)
            assert math.isclose(d_step, step_distance(step), rel_tol=1e-12)
            if prev_step is not None and step < 120 and prev_step > 1e-10:
                ratio = d_step / prev_step
                assert abs(ratio - q) < 1e-9, f"Contraction ratio mismatch: {ratio} vs {q}"
            prev_step = d_step
            cur = nxt
        residual = pliquid_dist(cur, transfer(cur), p)
        assert math.isclose(residual, step_distance(250), rel_tol=1e-12)
        assert residual < 1e-9, f"Fixed-point residual too large for p={p}: {residual}"

    for p_bad in (1.01, 1.5, 2.0):
        assert 2.0 ** p_bad > 1.0 ** p_bad + 1.0 ** p_bad

    # Dyadic harmonic lower bounds at selected cutoffs.
    for p in (0.5, 1.0):
        for m in (4, 8, 12):
            s = math.fsum((1.0 / (n + 1)) ** p for n in range(2 ** m))
            assert s >= 1.0 + m / 2.0 - 1e-12


def check_track28b_quantum_propinquity() -> None:
    c_max = 1.75

    def prop(m, n):
        if m == n:
            return 0.0
        return c_max * math.pi / 10 ** m + c_max * math.pi / 10 ** n

    def normalized(m, n):
        # Off-diagonal sum of reaches after division by pi, with zero heights.
        return F(0) if m == n else F(7, 4) * F(10 ** n + 10 ** m, 10 ** (m + n))

    for m in range(6):
        assert prop(m, m) == 0.0
        for n in range(6):
            d = normalized(m, n)
            assert 0 <= d == normalized(n, m)
            assert (d == 0) == (m == n)
            assert d <= F(7, 4) * (F(1, 10 ** m) + F(1, 10 ** n))
            assert 0 <= prop(m, n) == prop(n, m)
            assert math.isclose(prop(m, n), float(d) * math.pi, rel_tol=1e-15)
            for p in range(6):
                assert normalized(m, p) <= d + normalized(n, p)
                assert prop(m, p) <= prop(m, n) + prop(n, p) + 1e-15

    # delta0 = phi^(-3)/2. Compare both sides divided by pi in Q(phi).
    assert 0.1 < DELTA0 < 1.0
    assert scale(F(1, 2), powphi(-3)) == (F(-3, 2), 1)
    for k in range(12):
        lhs = prop(k, k + 1)
        rhs = (2.0 * c_max * math.pi) * (DELTA0 ** k)
        assert lhs <= rhs + 1e-15, f"Golden step failed at k={k}: {lhs} > {rhs}"
        bound = scale(F(7, 2 * 2**k), powphi(-3*k))
        assert positive(add(bound, (-normalized(k, k + 1), 0)))

    # A common envelope is an explicit input to both family estimates.
    c_uniform = 2.5
    samples = [1.0 + 1.5 * (i / 10.0) for i in range(11)]
    assert all(0 < c_t <= c_uniform for c_t in samples)
    eps = 1e-4
    N = 0
    while 2.0 * c_uniform * math.pi * (0.1 ** N) >= eps:
        N += 1
    assert N == 6
    for c_t in samples:
        for m in range(N, N + 3):
            for n in range(N, N + 3):
                d_mn = 0.0 if m == n else c_t * math.pi * (10.0 ** (-m) + 10.0 ** (-n))
                assert 0 <= d_mn <= 2 * c_uniform * math.pi / 10**N < eps
        for k in range(12):
            step = c_t * math.pi * (10.0 ** (-k) + 10.0 ** (-k-1))
            assert step <= 2.0 * c_uniform * math.pi * DELTA0**k + 1e-15

    # The Lean negative conclusion concerns a single bridge at fixed L.
    # Test the threshold arithmetic only. No finite list is unbounded.
    for eps_target in (0.0, 5.0):
        for L in (1, 100, 10**N):
            c_blowup = (eps_target + 1.0) * L / math.pi
            assert c_blowup * (math.pi / L) > eps_target


def check_weight_transfer() -> None:
    """Rational toy grids on a line. One map must work for both observables."""
    # Two atoms coincide after the transfer. Accumulate their masses.
    source = {F(1, 8): F(1, 5), F(3, 8): F(1, 5), F(5, 8): F(1, 2), F(7, 8): F(1, 10)}
    target = dict.fromkeys((F(0), F(1, 2), F(1)), F(0))
    assert sum(source.values()) == 1
    radius = F(1, 8)
    for x, mass in source.items():
        y = min(target, key=lambda t: abs(t - x))
        assert abs(x - y) <= radius
        target[y] += mass
    assert target == {0: F(1, 5), F(1, 2): F(7, 10), 1: F(1, 10)}

    def average(weights, read):
        return sum(mass * read(x) for x, mass in weights.items())

    # Both functions are 1-Lipschitz. Distance to the grid saturates the bound.
    def to_grid(x):
        return min(abs(x - t) for t in target)

    assert abs(average(source, to_grid) - average(target, to_grid)) == radius
    assert abs(average(source, lambda x: x) - average(target, lambda x: x)) <= radius
    # Unit mass at zero is a valid probability, but fails the identity test.
    assert abs(average(source, lambda x: x) - average({0: F(1)}, lambda x: x)) > radius


def main() -> int:
    check_sources()
    check_bad_inputs()
    check_weight_transfer()
    check_track28a_pliquid_completeness()
    check_track28b_quantum_propinquity()
    print("PASS Track 28 finite checks of sequence prefixes, shifted iterates and decadic bridge bounds.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
