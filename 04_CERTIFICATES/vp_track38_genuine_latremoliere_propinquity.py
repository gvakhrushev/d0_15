#!/usr/bin/env python3
"""Track 38. Finite checks for periodic grids and the D0 tunnel class.

The two-dimensional samples complement four-dimensional grid tests.
The source scan locates Lean declarations. The examples do not identify
the tunnel infimum with an external quantum metric or a physical distance.
"""

from __future__ import annotations

if not __debug__:
    raise SystemExit("Track 38 needs assertions enabled. Run without -O.")

import itertools
import math
import re
from fractions import Fraction
from pathlib import Path

from golden_arithmetic import add, positive, powphi, scale, value
from vp_track23_einstein_maxwell_spectral_a4 import check_source, strip_comments

ROOT = Path(__file__).resolve().parent.parent
LEAN_38 = (
    ROOT
    / "03_FORMALIZATION"
    / "D0"
    / "Condensed"
    / "GenuineLatremolierePropinquity.lean"
)


def _exact(x) -> Fraction:
    if type(x) in (int, Fraction) or (type(x) is float and math.isfinite(x)):
        return Fraction(x)
    raise ValueError("expected a finite number")


def _coord(u) -> Fraction:
    u = _exact(u)
    if not 0 <= u < 1:
        raise ValueError("coordinate outside [0, 1)")
    return u


def circle_dist(u: Fraction, v: Fraction) -> Fraction:
    d = abs(_coord(u) - _coord(v))
    return min(d, 1 - d)


def torus_dist(x: tuple[Fraction, ...], y: tuple[Fraction, ...]) -> Fraction:
    if not isinstance(x, tuple) or not isinstance(y, tuple) or not x or len(x) != len(y):
        raise ValueError("expected equal positive dimensions")
    return max(circle_dist(a, b) for a, b in zip(x, y))


def grid_sites(N: int, dim: int = 2) -> list[tuple[Fraction, ...]]:
    if any(type(k) is not int or k < 1 for k in (N, dim)):
        raise ValueError("expected positive integer grid size and dimension")
    coords = [Fraction(k, N) for k in range(N)]
    return list(itertools.product(coords, repeat=dim))


def _check_grid(sites) -> None:
    # Count distinct sites and check each coordinate is a multiple of 1/n.
    if not sites or any(not isinstance(x, tuple) or not x for x in sites):
        raise ValueError("expected a nonempty grid")
    dim = len(next(iter(sites)))
    n = len({_coord(x[0]) for x in sites})
    if len(set(sites)) != len(sites) or len(sites) != n**dim:
        raise ValueError("duplicate or missing sites")
    for x in sites:
        if len(x) != dim or any(n % _coord(u).denominator for u in x):
            raise ValueError("inconsistent grid")


def _stage(f):
    if not isinstance(f, dict):
        raise ValueError("expected site values")
    _check_grid(f)
    return {x: _exact(v) for x, v in f.items()}


def stage_sup_norm(f: dict[tuple[Fraction, ...], Fraction]) -> Fraction:
    return max(abs(v) for v in _stage(f).values())


def stage_lip_norm(f: dict[tuple[Fraction, ...], Fraction]) -> Fraction:
    f = _stage(f)
    slopes = (abs(f[x] - f[y]) / torus_dist(x, y) for x, y in itertools.combinations(f, 2))
    return max(slopes, default=Fraction(0))


def mcshane_right(
    f: dict[tuple[Fraction, ...], Fraction], target_sites: list[tuple[Fraction, ...]]
) -> dict[tuple[Fraction, ...], Fraction]:
    _check_grid(target_sites)
    f = _stage(f)
    L = stage_lip_norm(f)
    return {
        y: min(f[x] + L * torus_dist(x, y) for x in f)
        for y in target_sites
    }


def explicit_tunnel_lip(
    f: dict[tuple[Fraction, ...], Fraction],
    g: dict[tuple[Fraction, ...], Fraction],
    eps: Fraction,
) -> Fraction:
    eps = _exact(eps)
    if eps <= 0:
        raise ValueError("expected positive epsilon")
    f, g = _stage(f), _stage(g)
    Lf = stage_lip_norm(f)
    Lg = stage_lip_norm(g)
    cross = max(
        abs(f[x] - g[y]) / (torus_dist(x, y) + eps)
        for x in f
        for y in g
    )
    return max(Lf, Lg, cross)


def check_lean_source() -> None:
    assert LEAN_38.is_file(), f"Missing Lean file: {LEAN_38}"
    text = strip_comments(LEAN_38.read_text(encoding="utf-8"))
    assert not re.search(r"\bnative_decide\b", text)
    check_source(str(LEAN_38), (
        "circleDist_nonneg", "circleDist_le_half", "circleDist_self", "circleDist_symm",
        "circleDist_eq_zero_iff", "circleDist_triangle", "gridCoord_nonneg", "gridCoord_lt_one",
        "exists_gridCoord_close", "circleDist_le_torusDist", "torusDist_le_iff",
        "torusDist_nonneg", "torusDist_le_half", "torusDist_self", "torusDist_symm",
        "torusDist_triangle", "torusDist_eq_zero_iff", "embedGrid_bounds", "embedGrid_bounds_le",
        "embedGrid_injective", "exists_gridSite_close", "grid_spacing",
        "abs_le_stageSupNorm", "stageSupNorm_nonneg", "gridSlope_nonneg", "stageLipNorm_nonneg",
        "abs_sub_le_stageLipNorm", "stageLipNorm_le_of_bound", "stageLipNorm_eq_zero_iff_const",
        "stageLipNorm_add_le", "stageLipNorm_smul", "stageLipNorm_leibniz",
        "statePair_sub_le_half", "mkDist_bddAbove", "mkDist_nonempty", "mkDist_le_half",
        "mkDist_nonneg", "mkDist_self", "mkDist_symm", "mkDist_triangle",
        "mkDist_separates_states", "mkDist_le_half_l1", "mkDist_eq_zero_iff",
        "latremolierePropinquity_nonneg", "latremolierePropinquity_le_of_tunnel",
        "mcShaneRight_lip_le", "mcShaneRight_cross_le", "mcShaneLeft_lip_le",
        "mcShaneLeft_cross_le", "fixed_readout_error", "different_grids_lower_bound",
        "explicit_product_laws", "seminorm_comparison_bounds", "seminorm_comparison_zero_iff",
        "grid_comparison_zero_iff", "torus_latremoliere_propinquity_le_inv_min",
        "torus_tower_10_golden_step", "genuineToricPropinquityTarget_closed",
    ))
    for kind, names in (
        ("abbrev", ("GridSite", "StageAlg")),
        ("structure", ("ScalarState", "TunnelState", "AdmissibleLatremoliereTunnel", "ProductLaws")),
        ("def", ("circleDist", "gridCoord", "torusDist", "embedGrid", "stageSupNorm",
                 "gridSlope", "stageLipNorm", "statePair", "mkDist", "tunnelPair",
                 "pullbackLeft", "pullbackRight", "latremolierePropinquity", "crossSlope",
                 "explicitTunnelLip", "mcShaneRight", "mcShaneLeft", "tunnelOfCover",
                 "constructToricTunnel", "pointMass", "seminormComparison", "genuineToricPropinquityTarget")),
    ):
        for name in names:
            assert re.search(rf"^{kind}\s+{name}\b", text, re.M), name


def _check_lift(f, lifted, target, L):
    # No epsilon here. Each target value must also attain an upper cone.
    assert lifted.keys() == set(target)
    for y, value in lifted.items():
        assert all(abs(value - f[x]) <= L * torus_dist(x, y) for x in f)
        assert any(value == f[x] + L * torus_dist(x, y) for x in f)


def check_rieffel_leibniz_and_mcshane_tunnel() -> None:
    # Exact rational verification on periodic 2-torus stages N=3 and M=4
    sites_N = grid_sites(3, dim=2)
    sites_M = grid_sites(4, dim=2)

    assert (len(sites_N), len(sites_M)) == (9, 16)

    # Metric axioms & diameter <= 1/2
    for x in sites_N:
        assert torus_dist(x, x) == 0
        for y in sites_N:
            dxy = torus_dist(x, y)
            assert 0 <= dxy <= Fraction(1, 2)
            assert dxy == (0 if x == y else Fraction(1, 3))
            assert dxy == torus_dist(y, x)
            for z in sites_N:
                assert torus_dist(x, z) <= dxy + torus_dist(y, z)

    # Grid density: every M-site is within 1/(2N) of an N-site
    to_N = max(min(torus_dist(x, y) for x in sites_N) for y in sites_M)
    to_M = max(min(torus_dist(x, y) for y in sites_M) for x in sites_N)
    assert to_N == Fraction(1, 6)
    assert to_M == Fraction(1, 12) <= Fraction(1, 8)

    # Exact scalar kernel
    const_f = {x: Fraction(7, 5) for x in sites_N}
    assert stage_lip_norm(const_f) == 0

    # Nonconstant observables: exact Leibniz inequality & subadditivity
    f = {x: x[0] * Fraction(3, 2) - x[1] for x in sites_N}
    g = {x: x[0] + x[1] * Fraction(2, 3) + Fraction(1, 4) for x in sites_N}
    fg = {x: f[x] * g[x] for x in sites_N}
    f_plus_g = {x: f[x] + g[x] for x in sites_N}

    Lf = stage_lip_norm(f)
    Lg = stage_lip_norm(g)
    assert Lf == 5 and Lg == Fraction(10, 3)
    assert stage_sup_norm(f) == 1 and stage_sup_norm(g) == Fraction(49, 36)
    assert stage_lip_norm(f_plus_g) == Fraction(17, 3)
    assert stage_lip_norm(fg) == Fraction(149, 36)
    for a in (0, Fraction(-2, 3), 5):
        assert stage_lip_norm({x: a * f[x] for x in f}) == abs(a) * Lf
    assert stage_lip_norm(f_plus_g) <= Lf + Lg
    assert stage_lip_norm(fg) <= stage_sup_norm(f) * Lg + Lf * stage_sup_norm(g)

    # Exact Monge-Kantorovich state separation witness
    x0 = sites_N[0]
    x1 = sites_N[1]
    bump = {x: (Fraction(1, 3) if x == x0 else Fraction(0)) for x in sites_N}
    assert stage_lip_norm(bump) == 1
    mu = {x: (Fraction(1) if x == x0 else Fraction(0)) for x in sites_N}
    nu = {x: (Fraction(1) if x == x1 else Fraction(0)) for x in sites_N}
    _check_state(mu)
    _check_state(nu)
    pair_diff = abs(_pair(mu, bump) - _pair(nu, bump))
    assert pair_diff == abs(mu[x0] - nu[x0]) / 3 == Fraction(1, 3)
    assert Fraction(0) < pair_diff <= Fraction(1, 2)

    # Exact McShane-Whitney quotient Lip-norm lifting: L_D(f, g_f) == L_N(f)
    eps = Fraction(1, 100)
    gf = mcshane_right(f, sites_M)
    _check_lift(f, gf, sites_M, Lf)
    assert stage_lip_norm(gf) == Lf
    assert explicit_tunnel_lip(f, gf, eps) == Lf

    # Symmetric lifting from M to N
    h_M = {y: y[0] - Fraction(1, 2) * y[1] for y in sites_M}
    Lh = stage_lip_norm(h_M)
    fh = mcshane_right(h_M, sites_N)
    _check_lift(h_M, fh, sites_N, Lh)
    assert Lh == Fraction(9, 2)
    assert stage_lip_norm(fh) == Fraction(27, 8) < Lh
    assert explicit_tunnel_lip(fh, h_M, eps) == Lh
    assert explicit_tunnel_lip(h_M, fh, eps) == Lh

    # The lifts alone cannot detect omission of the cross slope.
    zeros = dict.fromkeys(sites_N, 0)
    ones = dict.fromkeys(sites_M, 1)
    assert explicit_tunnel_lip(zeros, ones, eps) == 100
    assert explicit_tunnel_lip(ones, zeros, 2 * eps) == 50
    assert explicit_tunnel_lip(f, f, eps) == Lf

    product = explicit_tunnel_lip(
        {x: f[x] * fh[x] for x in sites_N}, {y: gf[y] * h_M[y] for y in sites_M}, eps
    )
    assert product <= (max(stage_sup_norm(f), stage_sup_norm(gf)) * Lh
                       + Lf * max(stage_sup_norm(fh), stage_sup_norm(h_M)))


def _pair(weights, f):
    assert weights.keys() == f.keys()
    return sum(weights[x] * f[x] for x in weights)


def _check_state(*parts):
    weights = [w for part in parts for w in _stage(part).values()]
    if min(weights) < 0 or sum(weights) != 1:
        raise ValueError("expected nonnegative weights of total mass one")


def _project(local, remote):
    # Choose a nearest site before seeing the observable. Keep all colliding masses.
    projected = local.copy()
    for y, w in remote.items():
        x = min(local, key=lambda x: torus_dist(x, y))
        projected[x] += w
    _check_state(projected)
    return projected


def check_four_torus() -> None:
    small, sites = grid_sites(1, 4), grid_sites(2, 4)
    z, = small
    half, eps = Fraction(1, 2), Fraction(1, 100)
    assert z == (0,) * 4 and len(sites) == 16
    for x, y in itertools.product(sites, repeat=2):
        assert torus_dist(x, y) == (0 if x == y else half)
    for j in range(4):
        edge = tuple(Fraction(7, 8) if i == j else 0 for i in range(4))
        assert torus_dist(z, edge) == Fraction(1, 8)

    left = {z: Fraction(1, 3)}
    right = {x: Fraction(1, 6) if x == z else Fraction(1, 30) for x in sites}
    _check_state(left, right)
    mu, nu = _project(left, right), _project(right, left)
    assert mu == {z: 1}
    assert nu == {x: half if x == z else Fraction(1, 30) for x in sites}

    # Both reach bounds use the same tunnel state. The cross inequality is tight.
    f = {z: 0}
    g = {y: eps + (0 if y == z else half) for y in sites}
    assert explicit_tunnel_lip(f, g, eps) == 1
    mixed = _pair(left, f) + _pair(right, g)
    assert abs(mixed - _pair(mu, f)) == half / 2 + 2 * eps / 3 <= half + eps
    assert abs(mixed - _pair(nu, g)) == eps / 3 <= eps

    # On this equidistant grid the positive part attains the oscillation bound.
    uniform = dict.fromkeys(sites, Fraction(1, 16))
    _check_state(uniform)
    test = {x: half if nu[x] > uniform[x] else 0 for x in sites}
    assert stage_lip_norm(test) == 1
    gap = abs(_pair(nu, test) - _pair(uniform, test))
    l1 = sum(abs(nu[x] - uniform[x]) for x in sites)
    assert gap == Fraction(7, 32) == l1 / 4
    assert max(abs(nu[x] - uniform[x]) for x in sites) / 2 <= gap <= l1 / 2


def check_fixed_readout_error() -> None:
    # Three fixed states have a vanishing second difference, unlike the sign test.
    source, target = grid_sites(3, 4), grid_sites(2, 4)
    assert (len(source), len(target)) == (81, 16)
    z, u = target[:2]
    rows = {x: {y: 1 - x[3] if y == z else x[3] if y == u else 0 for y in target}
            for x in source}
    for row in rows.values():
        _check_state(row)
    a, b, c = source[:3]
    assert [rows[x][u] for x in (a, b, c)] == [0, Fraction(1, 3), Fraction(2, 3)]
    assert all(rows[a][y] - 2 * rows[b][y] + rows[c][y] == 0 for y in target)
    r = Fraction(1, 6)
    f = {x: -r if x == b else r for x in source}
    assert stage_lip_norm(f) == 1
    assert (f[a] - 2 * f[b] + f[c]) / 4 == r
    assert stage_sup_norm(f) == r  # Zero reconstruction attains this error.
    # If states can depend on f, selecting one of two point masses fits this test exactly.
    g = {y: r if y == z else -r for y in target}
    assert all(g[z if f[x] > 0 else u] == f[x] for x in source)
    assert max(abs(_pair(rows[x], g) - f[x]) for x in source) > r


def check_product_laws() -> None:
    # Scalar shifts of a pair give the same Lipschitz seminorm. A Leibniz
    # bound and quotient lifts alone do not guarantee this invariance.
    a_grid, b_grid = grid_sites(3, 4), grid_sites(2, 4)
    origin = a_grid[0]
    assert origin == b_grid[0]
    eps = Fraction(1, 10)

    def constant_cost(a, b):
        cost = explicit_tunnel_lip(dict.fromkeys(a_grid, a), dict.fromkeys(b_grid, b), eps)
        assert cost == abs(a - b) / eps
        penalty = (abs(a - b) + abs(abs(a) - abs(b)) / 2) / eps
        return cost, max(cost, penalty)

    first, common, shifted = [constant_cost(Fraction(a), Fraction(b))
                              for a, b in ((1, -1), (1, 1), (2, 0))]
    assert (first, common, shifted) == ((20, 20), (0, 0), (20, 30))
    assert first[0] + common[0] == shifted[0]
    assert first[1] + common[1] < shifted[1]

    # In dimension four the product sup distance separates by coordinate.
    # Here the two directional covering radii coincide with the rank bound.
    for source, target in ((a_grid, b_grid), (b_grid, a_grid)):
        assert max(min(torus_dist(x, y) for y in target) for x in source) == Fraction(1, 6)


def check_bad_inputs() -> None:
    z = (0, 0)
    f = {z: 0}
    big = 2**53
    assert explicit_tunnel_lip({z: big + 1}, {z: float(big)}, 1) == 1
    for fn, args in (
        (grid_sites, (0,)), (grid_sites, (-1,)), (grid_sites, (True,)), (grid_sites, (2, 0)),
        (circle_dist, (0, 1)), (circle_dist, (-1, 0)), (circle_dist, (0, math.nan)),
        (torus_dist, ((), ())), (torus_dist, (z, (0, 0, 1))),
        (stage_lip_norm, ({(0, Fraction(1, 2)): 1},)),
        (stage_lip_norm, ({},)), (stage_lip_norm, ({z: math.nan},)),
        (stage_sup_norm, ({z: math.inf},)), (stage_lip_norm, ({z: 0, (Fraction(1, 2), 0): 1},)),
        (mcshane_right, (f, [])), (mcshane_right, (f, [z, z])), (mcshane_right, (f, [(0,)])),
        (explicit_tunnel_lip, (f, f, True)),
        (explicit_tunnel_lip, (f, f, -1)), (explicit_tunnel_lip, (f, f, 0)),
        (explicit_tunnel_lip, (f, f, math.nan)), (explicit_tunnel_lip, (f, f, math.inf)),
        (_check_state, (f,)), (_check_state, ({z: -1}, {z: 2})),
    ):
        try:
            fn(*args)
        except ValueError:
            continue
        raise AssertionError((fn.__name__, args))


def check_golden_step_envelope() -> None:
    phi = (1.0 + math.sqrt(5.0)) / 2.0
    delta0 = 1.0 / (2.0 * phi**3)
    assert delta0 > 0.1
    delta = scale(Fraction(1, 2), powphi(-3))
    assert delta == (Fraction(-3, 2), 1)
    assert positive(add(delta, (Fraction(-1, 10), 0)))
    for k in range(9):
        propinquity_bound = 1.0 / (2.0 * (10**k))
        assert propinquity_bound <= delta0**k
        bound = Fraction(1, 2 * 10**k)
        step = scale(Fraction(1, 2**k), powphi(-3 * k))
        assert math.isclose(delta0**k, value(step), rel_tol=1e-14)
        assert propinquity_bound == float(bound)
        assert positive(add(step, (-bound, 0)))


def main() -> None:
    check_lean_source()
    check_rieffel_leibniz_and_mcshane_tunnel()
    check_four_torus()
    check_fixed_readout_error()
    check_product_laws()
    check_bad_inputs()
    check_golden_step_envelope()
    print(
        "PASS vp_track38_genuine_latremoliere_propinquity: "
        "finite 2D and 4D grid tests, D0 tunnel lifts, state bounds, "
        "fixed readout example and golden steps k=0..8."
    )


if __name__ == "__main__":
    main()
