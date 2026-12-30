#!/usr/bin/env python3
"""Track 32. Finite radial, density and Kerr-Newman checks.

Research draft. The family mass, area and Penrose bound are inputs.
The scalar density alone gives no global mass theorem. The radial
polynomial and thermodynamic formulas do not establish a spacetime
solution, a causal horizon or cosmic censorship. Run Lean for proofs.
"""

from __future__ import annotations

if not __debug__:
    raise SystemExit("Assertions are required. Run without -O.")

from fractions import Fraction as F
import math
import re
import sys
from pathlib import Path

from vp_track23_einstein_maxwell_spectral_a4 import check_source, strip_comments
from vp_track28_condensed_liquid_propinquity import finite_real, pliquid_dist
from vp_track30_condensed_variational_gr_wave import slope

ROOT = Path(__file__).resolve().parent.parent
MOD_32A = ROOT / "03_FORMALIZATION/D0/Condensed/CondensedPositiveEnergyADM.lean"
MOD_32B = ROOT / "03_FORMALIZATION/D0/Condensed/CondensedKerrNewmanBH.lean"

REQUIRED_32A_THEOREMS = [
    "conformalFactor_hasDerivAt",
    "admMassFlux_eq",
    "admMassFlux_tendsto_mass",
    "admMassFlux_schwarzschild_exact",
    "schwarzschild_conformal_harmonic",
    "witten_energy_density_nonneg_iff",
    "witten_energy_density_zero_iff",
    "witten_energy_density_nonneg",
    "witten_rigidity_zero_iff",
    "isotropic_arealRadius_hasDerivAt",
    "isotropic_arealRadius_critical_iff",
    "area_bound_iff_sqrt_le_abs",
    "mass_area_uniform_floor_of_compact",
    "condensed_positive_energy_unique_descent",
    "pLiquid_limit_nonneg_of_frequent",
    "penrose_inequality_schwarzschild_equality",
    "condensed_positive_energy_uniform_mass_floor",
    "condensed_positive_energy_effectiveEpi_descent",
    "pLiquid_adm_energy_limit_nonneg",
    "negative_mass_breaks_positive_energy_and_horizon",
    "negative_scalar_curvature_breaks_witten_positivity",
]

REQUIRED_32B_THEOREMS = [
    "kn_delta_at_horizons",
    "kn_delta_root_iff",
    "kn_inner_zero_iff",
    "kn_area_identity",
    "kn_crMassSq_eq",
    "kn_mass_partials",
    "kn_superextremal_formula_collapse",
    "kn_smarr_spin_coefficient_iff",
    "kn_horizon_ordering",
    "kn_ergosphere_strictly_outside_horizon",
    "kn_smarr_formula",
    "kn_christodoulou_ruffini_mass",
    "kn_irreducible_mass_le_mass",
    "kn_first_law_partials",
    "kn_extremal_zero_temperature_and_smarr",
    "condensed_kn_uniform_subextremal_and_temp_floor",
    "condensed_kn_smarr_effectiveEpi_descent",
    "super_extremal_kn_naked_singularity",
    "wrong_smarr_spin_coeff_fails",
]


def check_lean_module(path: Path, required: list[str]) -> None:
    check_source(str(path), tuple(required))
    code = strip_comments(path.read_text(encoding="utf-8"))
    assert not re.search(r"\bnative_decide\b", code), path
    for symbol in required:
        assert re.search(rf"^\s*theorem\s+{re.escape(symbol)}\b", code, re.M), symbol
    if path.name == MOD_32A.name:
        family = "CondensedPositiveEnergyFamily"
        definitions = ("isotropicConformalFactor", "isotropicConformalDeriv", "admMassFlux",
                       "wittenEnergyDensity", "isotropicArealRadius")
    else:
        family = "CondensedKerrNewmanFamily"
        definitions = ("knDelta", "knDisc", "knRPlus", "knRMinus", "knRErgo", "knArea",
                       "knEntropy", "knTemp", "knOmegaH", "knPhiH", "knMirr", "crMassSq")
    assert re.search(rf"^\s*structure\s+{family}\b", code, re.M), family
    for symbol in definitions:
        assert re.search(rf"^\s*def\s+{symbol}\b", code, re.M), symbol


def radial_profile(M, c2, r):
    """Evaluate the quadratic in x=1/r and its radial derivatives exactly."""
    if not all(map(finite_real, (M, c2, r))) or not r:
        raise ValueError("finite parameters and nonzero radius required")
    M, c2, r = map(F, (M, c2, r))
    x = 1/r

    def psi(y):
        return 1 + M*y/2 + c2*y*y

    # Symmetric differences with unit increment are exact for quadratics.
    dx = (psi(x+1) - psi(x-1))/2
    dxx = psi(x+1) - 2*psi(x) + psi(x-1)
    dr = -x**2*dx
    drr = x**4*dxx + 2*x**3*dx
    assert dr == -M/(2*r**2) - 2*c2/r**3
    assert drr + 2*dr/r == 2*c2/r**4
    flux = -2*r**2*dr
    assert flux == M + 4*c2/r
    return psi(x), dr, flux


def check_density():
    def energy(grad_sq, curvature, norm_sq):
        return grad_sq + F(1, 4)*curvature*norm_sq

    assert 0.0 <= energy(0.4, 1.2, 2.0) == 1.0
    assert energy(0.0, 0.0, 1.5) == 0.0
    for grad in (F(0), F(2, 5)):
        for curvature in (F(0), F(6, 5)):
            for norm in (F(0), F(3, 2), F(2)):
                density = energy(grad, curvature, norm)
                assert density >= 0
                assert (density == 0) == (grad == 0 and (not norm or not curvature))
                if norm:
                    assert (density == 0) == (grad == curvature == 0)
    assert energy(0, 1, 0) == 0
    # Negative curvature permits all three signs depending on the gradient.
    for R in (F(-1, 10), F(-3)):
        assert energy(0, R, 1) < 0 == energy(-R/4, R, 1) < energy(-R/2, R, 1)
        for grad in (0, -R/4, -R/2):
            assert (energy(grad, R, 1) >= 0) == (-4*grad <= R)


def check_energy_family():
    # Write area in units of 16*pi. The area bound is a separate input.
    family = [(F(1), F(1), F(0)), (F(2), F(9, 4), F(1)), (F(3), F(4), F(0))]
    floor = min(area for _, area, _ in family)
    assert floor > 0
    for mass, area, curvature in family:
        assert mass >= 0 and area <= mass**2 and curvature >= 0
        assert 0 < math.sqrt(floor) <= math.sqrt(area) <= mass
    # For negative mass only the absolute-value conclusion survives.
    assert -1 < math.sqrt(floor) == abs(-1)
    # A nonnegative local density alone imposes no upper bound on an
    # independently assigned area.
    mass, area, curvature = F(1), F(2), F(1)
    assert curvature >= 0 and area > mass**2

    # Each coordinate is nonnegative at alternate indices. No common
    # index is required. Check distances on a finite prefix only.
    for p in (0.5, 1.0):
        prev = math.inf
        for k in range(12):
            x = (-1)**k*F(1, 4**k)
            pair = (x, -x)
            assert min(pair) < 0 < max(pair)
            dist = pliquid_dist(pair, (0, 0), p)
            assert dist == 2.0**(1 - 2*k*p) < prev
            prev = dist
    check_projection(family, (F(1), F(1), F(1)))


def check_projection(rows, mismatch):
    # A finite surjection with two preimages per target. A competing
    # triple on a single preimage obstructs equality on that fiber.
    def descend(values):
        result = {}
        for i, value in enumerate(values):
            target = i % len(rows)
            if target in result and result[target] != value:
                return None
            result[target] = value
        return result

    lifted = rows + rows
    assert descend(lifted) == dict(enumerate(rows))
    lifted[len(rows)] = mismatch
    assert descend(lifted) is None


def check_track32a_adm_positive_energy() -> None:
    # Finite radial flux samples and the prescribed remainder.
    for M, c2 in [(1.0, 0.0), (2.5, 0.75), (3.2, -1.4)]:
        prev_err = float("inf")
        for r in [10.0, 100.0, 1e4, 1e6]:
            psi_prime = -M / (2.0 * r * r) - 2.0 * c2 / (r ** 3)
            m_flux = -2.0 * r * r * psi_prime
            expected = M + 4.0 * c2 / r
            _, _, flux = radial_profile(M, c2, r)
            assert math.isclose(m_flux, flux, rel_tol=1e-13, abs_tol=1e-13)
            assert math.isclose(m_flux, expected, rel_tol=1e-13, abs_tol=1e-13)
            err = abs(m_flux - M)
            assert err <= prev_err + 1e-15
            prev_err = err
        assert prev_err < 1e-5

    # The prescribed radial profile has a strict minimum of the areal radius.
    for M in [0.5, 1.0, 3.7]:
        for r in [0.3, M / 2.0, 2.0, 10.0]:
            psi_p = -M / (2.0 * r * r)
            psi_pp = M / (r ** 3)
            lap_rad = psi_pp + (2.0 / r) * psi_p
            assert abs(lap_rad) < 1e-14
            psi, dr, flux = radial_profile(M, 0, r)
            assert flux == F(M)
            assert psi**2 + 2*F(r)*psi*dr == 1 - F(M)**2/(4*F(r)**2)

        r_H = M / 2.0
        areal = lambda rr: rr * (1.0 + M / (2.0 * rr)) ** 2
        assert abs(1.0 - M * M / (4.0 * r_H * r_H)) < 1e-15
        assert math.isclose(areal(r_H), 2.0 * M, rel_tol=1e-14)
        A_H = 4.0 * math.pi * areal(r_H) ** 2
        assert math.isclose(A_H, 16.0 * math.pi * M * M, rel_tol=1e-14)
        assert math.isclose(math.sqrt(A_H / (16.0 * math.pi)), M, rel_tol=1e-14)
        for factor in [0.25, 0.8, 1.25, 5.0]:
            assert areal(factor * r_H) > 2.0 * M
            r = F(factor)*F(r_H)
            psi, dr, _ = radial_profile(M, 0, r)
            assert r*psi**2 - 2*F(M) == (r - F(r_H))**2/r > 0
            assert (psi**2 + 2*r*psi*dr < 0) == (factor < 1)

    check_density()
    check_energy_family()

    # Negative mass and negative curvature witnesses.
    for M_neg in [-0.5, -2.0]:
        r0 = -M_neg / 2.0
        assert r0 > 0.0
        psi_r0 = 1.0 + M_neg / (2.0 * r0)
        assert abs(psi_r0) < 1e-15
        psi, _, flux = radial_profile(M_neg, 0, r0)
        assert psi == 0 and flux == M_neg < 0.0
        assert 1 - F(M_neg)**2/(4*F(r0)**2) == 0 and r0 == abs(M_neg)/2

    for R_neg in [-0.1, -3.0]:
        e_W = 0.0 + 0.25 * R_neg * 1.0
        assert e_W < 0.0


def kn_state(M: float, a: float, Q: float) -> dict[str, float]:
    if not all(map(finite_real, (M, a, Q))) or M <= 0:
        raise ValueError("positive mass and finite parameters required")
    # Decide the domain before rounding products or differences. The
    # returned fields remain numerical and must resolve the root ordering.
    mass, spin, charge = map(F, (M, a, Q))
    norm = spin**2 + charge**2
    delta = mass**2 - norm
    if delta < 0 or not finite_real(delta) or 0 < delta < sys.float_info.min:
        raise ValueError("negative or unrepresentable discriminant")
    disc = math.sqrt(delta)
    M = float(mass)
    r_plus = M + disc
    if not math.isfinite(r_plus) or r_plus == 0:
        raise ValueError("unrepresentable outer root")
    r_minus = float(norm/F(r_plus)) if delta else M
    if (norm and r_minus == 0) or (delta and not r_minus < M < r_plus):
        raise ValueError("unresolved root separation")
    # Require normal binary64 scales for the positive discriminant and
    # area factor. A subnormal square may be nonzero but too coarse to
    # preserve dimensionless ratios under a common change of scale.
    scale = F(r_plus)**2 + spin**2
    if not finite_real(scale) or scale < sys.float_info.min:
        raise ValueError("unrepresentable area scale")
    denom = float(scale)
    area = 4.0 * math.pi * denom
    S = math.pi * denom
    T_H = disc / (2.0 * math.pi * denom)
    Omega_H = float(spin / scale)
    Phi_H = float(charge * F(r_plus) / scale)
    M_irr = math.sqrt(S / (4.0 * math.pi))
    state = {
        "disc": disc,
        "r_plus": r_plus,
        "r_minus": r_minus,
        "denom": denom,
        "area": area,
        "S": S,
        "T_H": T_H,
        "Omega_H": Omega_H,
        "Phi_H": Phi_H,
        "M_irr": M_irr,
    }
    if M_irr <= 0 or not all(math.isfinite(v) and (v == 0 or abs(v) >= sys.float_info.min)
                            for v in state.values()):
        raise ValueError("unrepresentable thermodynamic quantity")
    if (T_H > 0) != (delta > 0) or bool(Omega_H) != bool(spin) or bool(Phi_H) != bool(charge):
        raise ValueError("lost nonzero quantity")
    return state


def cr_mass_sq(S: float, J: float, Q: float) -> float:
    if not all(map(finite_real, (S, J, Q))) or S <= 0 or float(S) == 0:
        raise ValueError("positive entropy and finite parameters required")
    # Keep the same binary value of pi but delay rounding. In particular
    # Q^4 may underflow before division by a very small positive entropy.
    S, J, Q, pi = map(F, (S, J, Q, math.pi))
    value = S/(4*pi) + Q*Q/2 + pi*Q**4/(4*S) + pi*J*J/S
    if not finite_real(value) or float(value) == 0:
        raise ValueError("unrepresentable mass")
    return float(value)


def check_kn_identities(M, a, Q, state):
    """Reduce the exact identities modulo s² = M² - a² - Q²."""
    M, a, Q = map(F, (M, a, Q))
    D = M*M - a*a - Q*Q
    J = M*a
    assert M > 0 and D >= 0

    def zero_at_roots(poly):
        # Each polynomial below is quadratic or lower. Recover its
        # coefficients at 0, 1 and -1 before evaluating s² exactly.
        constant = poly(F(0))
        linear = (poly(F(1)) - poly(F(-1)))/2
        square = poly(F(1)) - linear - constant
        assert linear == 0 and constant + square*D == 0

    # X = S/pi is affine in the root by the horizon equation.
    def X(s):
        return 2*M*(M+s) - Q**2

    zero_at_roots(lambda s: (M+s)**2 + a**2 - X(s))
    zero_at_roots(lambda s: (s-M)*X(s) + 2*a*J + Q**2*(M+s))
    zero_at_roots(lambda s: (X(s) + Q**2)**2 + 4*J**2 - 4*M**2*X(s))
    # Multiply the three derivative identities by their denominators.
    zero_at_roots(lambda s: X(s)**2 - Q**4 - 4*J**2 - 4*M*s*X(s))
    zero_at_roots(lambda s: Q*(X(s) + Q**2) - 2*M*Q*(M+s))

    # Compare every numerical field with the root reconstructed from D
    # and the affine formula for X. This also tests the area normalization.
    s = math.sqrt(D)
    x = float(X(F(s)))
    assert x > 0
    expected = {
        "disc": s, "r_plus": float(M) + s, "r_minus": float(M) - s,
        "denom": x, "area": 4*math.pi*x, "S": math.pi*x,
        "T_H": s/(2*math.pi*x), "Omega_H": float(a)/x,
        "Phi_H": float(Q)*(float(M) + s)/x, "M_irr": math.sqrt(x)/2,
    }
    for name, value in expected.items():
        assert math.isclose(state[name], value, rel_tol=1e-13, abs_tol=1e-14), name
    assert state["area"] == 4*state["S"]
    assert (state["r_minus"] == 0) == (a == Q == 0)
    assert math.isclose(cr_mass_sq(state["S"], float(J), float(Q)), float(M*M), rel_tol=1e-13)
    spin = state["Omega_H"]*float(J)
    heat = 2*state["T_H"]*state["S"]
    electric = state["Phi_H"]*float(Q)
    assert math.isclose(heat + 2*spin + electric, float(M), rel_tol=1e-13)
    assert math.isclose(float(M) - (heat + spin + electric), spin, abs_tol=1e-13)


def check_exact_partials():
    # Use X=S/pi so both the mass polynomial and pi*T are rational.
    def numerator(x, j, q):
        return (x + q*q)**2 + 4*j*j

    for M, a, Q, s in (
        (2, 0, 0, 2), (2, 0, F(6, 5), F(8, 5)), (5, 3, 0, 4),
        (3, 1, 2, 2), (3, -1, -2, 2), (5, 3, 4, 0),
    ):
        M, a, Q, s = map(F, (M, a, Q, s))
        assert s >= 0 and s*s + a*a + Q*Q == M*M
        r, J = M+s, M*a
        X = r*r + a*a
        num = numerator(X, J, Q)
        assert num/(4*X) == M*M
        dx = (X*slope(lambda t: numerator(X+t, J, Q)) - num)/(4*X**2)
        dj = slope(lambda t: numerator(X, J+t, Q))/(4*X)
        dq = slope(lambda t: numerator(X, J, Q+t))/(4*X)
        assert dx == 2*M*(s/(2*X))
        assert dj == 2*M*(a/X)
        assert dq == 2*M*(Q*r/X)
        assert (dx == 0) == (s == 0)
        assert 0 < X/4 <= M**2
        assert (X/4 == M**2) == (a == Q == 0)
        for b in (F(-1), F(0), F(1), F(2), F(5, 2)):
            assert ((s + b*a*J/X + Q**2*r/X) == M) == (b == 2 or a == 0)
        for radius in (M-s, M, M+s, M+s+1):
            residual = radius**2 - 2*M*radius + a**2 + Q**2
            assert (residual == 0) == (radius in (M-s, M+s))
        check_kn_identities(M, a, Q, kn_state(M, a, Q))


def check_rescaling():
    weights = {"r_plus": 1, "r_minus": 1, "disc": 1, "M_irr": 1, "S": 2,
               "area": 2, "denom": 2, "T_H": -1, "Omega_H": -1, "Phi_H": 0}
    for args in ((5, 3, 4), (2.5, 1.1, 0.9), (2, 0, 0)):
        ref = kn_state(*args)
        assert set(ref) == set(weights)
        for exponent in (-400, 400):
            scaled = kn_state(*(math.ldexp(x, exponent) for x in args))
            for field, power in weights.items():
                expected = math.ldexp(ref[field], exponent*power)
                assert math.isclose(scaled[field], expected, rel_tol=1e-14), field
        try:
            kn_state(*(math.ldexp(x, -538) for x in args))
        except ValueError:
            continue
        raise AssertionError(("subnormal squared scale", args))


def check_invalid_inputs():
    check_rescaling()
    # Decide the sign on the supplied inputs. Rounding either the products
    # or the adjacent large integers first can turn both signs into zero.
    n, tiny_spin = 2**55, 2.0**-27
    assert F(1) - F(tiny_spin)**2 - 1 == -F(1, 2**54)
    assert F(n + 1)**2 - F(float(n))**2 == 2*n + 1
    for args in ((1., tiny_spin, 1.), (float(n), n+1, 0.), (1., 2.0**-600, 0.)):
        try:
            kn_state(*args)
        except ValueError:
            continue
        raise AssertionError(("invalid or unresolved horizon", args))
    separated = kn_state(n+1, float(n), 0.)
    assert separated["disc"] == math.sqrt(2*n + 1)
    assert separated["r_minus"] < n+1 < separated["r_plus"]
    spinning = kn_state(1., tiny_spin, 0.)
    assert spinning["r_minus"] > 0
    assert math.isclose(spinning["r_minus"]*spinning["r_plus"], tiny_spin**2, rel_tol=1e-15)

    # Both examples with a=1 and Q nonzero are outside the real-root
    # domain even when a rounded Q² would be zero.
    for func, cases in (
        (kn_state, ((0, 0, 0), (-2, 0, 1), (1, 0.8, 0.8), (1, 1, 1e-200),
                    (1, 1, F(1, 2**600)), (1, math.inf, 0), (True, 0, 0), (math.nan, 0, 0))),
        (cr_mass_sq, ((0, 1, 0), (-1, 0, 1), (1, math.inf, 0), (1, 0, math.nan))),
        (radial_profile, ((1, 0, 0), (1, math.nan, 1))),
    ):
        for args in cases:
            try:
                func(*args)
            except ValueError:
                continue
            raise AssertionError((func.__name__, args))
    assert math.isclose(cr_mass_sq(1e-300, 0, 1e-100), math.pi*1e-100/4, rel_tol=1e-14)
    # A small but positive inner root is lost by subtracting rounded roots.
    tiny = kn_state(1, 0, 1e-10)
    assert tiny["r_minus"] > 0 and 1 - tiny["disc"] == 0
    assert math.isclose(tiny["r_plus"]*tiny["r_minus"], 1e-20, rel_tol=1e-15)


def check_track32b_kerr_newman() -> None:
    samples = [
        (2.0, 0.0, 0.0),    # Schwarzschild
        (2.0, 0.0, 1.2),    # Reissner-Nordstrom
        (2.0, 1.3, 0.0),    # Kerr
        (2.5, 1.1, 0.9),    # Generic Kerr-Newman
        (3.0, -1.5, -1.2),  # Negative spin & charge
    ]
    for M, a, Q in samples:
        st = kn_state(M, a, Q)
        check_kn_identities(M, a, Q, st)
        r_p, r_m = st["r_plus"], st["r_minus"]
        J = M * a

        # Horizon roots & ordering
        for r_h in (r_p, r_m):
            delta_h = r_h * r_h - 2.0 * M * r_h + a * a + Q * Q
            assert abs(delta_h) < 1e-13
        assert 0.0 <= r_m < M < r_p
        assert st["T_H"] > 0.0

        # Area identity
        assert math.isclose(r_p * r_p + a * a, 2.0 * M * r_p - Q * Q, rel_tol=1e-13)

        # Compare the assigned equatorial radius with the outer root.
        r_ergo = M + math.sqrt(M * M - Q * Q)
        if a != 0.0:
            assert r_ergo > r_p
        else:
            assert math.isclose(r_ergo, r_p, rel_tol=1e-14)

        # Smarr formula: 2 T_H S + 2 Omega_H J + Phi_H Q = M
        smarr = 2.0 * st["T_H"] * st["S"] + 2.0 * st["Omega_H"] * J + st["Phi_H"] * Q
        assert math.isclose(smarr, M, rel_tol=1e-13, abs_tol=1e-13)

        # Christodoulou-Ruffini mass formula and the irreducible mass bound.
        M_irr = st["M_irr"]
        cr_rhs = (M_irr + Q * Q / (4.0 * M_irr)) ** 2 + (J * J) / (4.0 * M_irr * M_irr)
        assert math.isclose(cr_rhs, M * M, rel_tol=1e-13)
        assert math.isclose(cr_mass_sq(st["S"], J, Q), M * M, rel_tol=1e-13)
        if a == 0.0 and Q == 0.0:
            assert math.isclose(M_irr, M, rel_tol=1e-14)
        else:
            assert M_irr < M

        # First Law partial derivatives (central finite difference vs exact 2 M {T_H, Omega_H, Phi_H})
        S = st["S"]
        eps = 1e-6
        dM2_dS = (cr_mass_sq(S + eps, J, Q) - cr_mass_sq(S - eps, J, Q)) / (2.0 * eps)
        dM2_dJ = (cr_mass_sq(S, J + eps, Q) - cr_mass_sq(S, J - eps, Q)) / (2.0 * eps)
        dM2_dQ = (cr_mass_sq(S, J, Q + eps) - cr_mass_sq(S, J, Q - eps)) / (2.0 * eps)
        assert math.isclose(dM2_dS, 2.0 * M * st["T_H"], rel_tol=1e-8, abs_tol=1e-9)
        assert math.isclose(dM2_dJ, 2.0 * M * st["Omega_H"], rel_tol=1e-8, abs_tol=1e-9)
        assert math.isclose(dM2_dQ, 2.0 * M * st["Phi_H"], rel_tol=1e-8, abs_tol=1e-9)
        # Differentiate the square root itself in three independent
        # coordinates, without substituting the mass identity first.
        for i, field in enumerate(("T_H", "Omega_H", "Phi_H")):
            left, right = [S, J, Q], [S, J, Q]
            left[i] -= eps
            right[i] += eps
            dm = (math.sqrt(cr_mass_sq(*right)) - math.sqrt(cr_mass_sq(*left)))/(2*eps)
            assert math.isclose(dm, st[field], rel_tol=1e-8, abs_tol=1e-9)

        # Dropping one spin contribution changes the sum only for a != 0.
        if a != 0.0:
            wrong_smarr = 2.0 * st["T_H"] * st["S"] + st["Omega_H"] * J + st["Phi_H"] * Q
            assert abs(wrong_smarr - M) > 1e-6

    # Extremal limit: a^2 + Q^2 = M^2
    M_ext, a_ext, Q_ext = 5.0, 3.0, 4.0
    st_ext = kn_state(M_ext, a_ext, Q_ext)
    check_kn_identities(M_ext, a_ext, Q_ext, st_ext)
    assert math.isclose(st_ext["r_plus"], M_ext, rel_tol=1e-14)
    assert math.isclose(st_ext["r_minus"], M_ext, rel_tol=1e-14)
    assert st_ext["T_H"] == 0.0
    assert st_ext["S"] > 0.0
    assert math.isclose(
        2.0 * st_ext["Omega_H"] * (M_ext * a_ext) + st_ext["Phi_H"] * Q_ext,
        M_ext,
        rel_tol=1e-14,
    )

    # Positive discriminant and temperature bounds on the 16-point family.
    family = [
        (2.0 + 0.1 * k, 0.5 + 0.05 * k, 0.4 + 0.03 * k)
        for k in range(16)
    ]
    delta_min = min(M * M - a * a - Q * Q for M, a, Q in family)
    T_min = min(kn_state(M, a, Q)["T_H"] for M, a, Q in family)
    assert delta_min > 0.0 and T_min > 0.0
    for mass, spin, charge in family:
        st = kn_state(mass, spin, charge)
        check_kn_identities(mass, spin, charge, st)
        # D >= 3 and X <= 4 M² <= 49 give a common lower bound on T.
        assert F(mass)**2 - F(spin)**2 - F(charge)**2 >= 3
        assert st["denom"] <= 4*mass**2 <= 49
        assert st["T_H"] >= math.sqrt(3)/(98*math.pi)
    m0, a0, q0 = family[0]
    check_projection(family, (m0, -a0, q0))
    # Both signs have the same radial polynomial, but opposite angular velocities.
    assert kn_state(m0, a0, q0)["Omega_H"] == -kn_state(m0, -a0, q0)["Omega_H"]

    # A strictly positive radial polynomial excludes a real root.
    M_sup, a_sup, Q_sup = 1.0, 0.8, 0.8  # 0.64 + 0.64 = 1.28 > 1
    for r in [-10.0, 0.0, 0.5, 1.0, 2.0, 10.0]:
        delta_r = r * r - 2.0 * M_sup * r + a_sup * a_sup + Q_sup * Q_sup
        assert delta_r > 0.0
        excess = F(a_sup)**2 + F(Q_sup)**2 - F(M_sup)**2
        assert excess > 0 and math.isclose(delta_r, (F(r)-F(M_sup))**2 + excess, rel_tol=1e-14)
    # Lean's total real square root returns zero for a negative argument.
    # The collapsed formulas give M twice although Delta(M) remains positive.
    formal_disc = math.sqrt(max(0.0, M_sup**2 - a_sup**2 - Q_sup**2))
    assert M_sup + formal_disc == M_sup - formal_disc and excess > 0


def main() -> int:
    check_lean_module(MOD_32A, REQUIRED_32A_THEOREMS)
    check_lean_module(MOD_32B, REQUIRED_32B_THEOREMS)
    check_track32a_adm_positive_energy()
    check_track32b_kerr_newman()
    check_exact_partials()
    check_invalid_inputs()
    print("PASS Track 32 finite conformal, density and Kerr-Newman checks.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
