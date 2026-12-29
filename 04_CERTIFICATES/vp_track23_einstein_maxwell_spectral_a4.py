#!/usr/bin/env python3
"""Track 23. Charged radial profiles and quadratic heat coefficients.

Research draft. Check rational examples, truncated series at positive times
and a quartic on a single ray. The source scan locates declarations.
The limit proofs and the physical interpretation require separate checks.
"""

from __future__ import annotations

if not __debug__:
    raise SystemExit("Track 23 needs assertions enabled. Run without -O.")

import math
import re
import sys
from decimal import Decimal as D, localcontext
from fractions import Fraction
from functools import lru_cache
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
GR = ROOT / "03_FORMALIZATION" / "D0" / "GRClosure"
sys.path.insert(0, str(ROOT / "03_FORMALIZATION" / "tools"))
from check_no_sorry_in_core import strip_comments


def check_source(name: str, declarations: tuple[str, ...]) -> None:
    code = strip_comments((GR / name).read_text(encoding="utf-8"))
    assert not re.search(r"\b(?:sorry|admit|axiom)\b", code), name
    for symbol in declarations:
        assert re.search(rf"^\s*(?:theorem|lemma)\s+{re.escape(symbol)}\b", code, re.M), symbol


def check_sources() -> None:
    check_source("EinsteinMaxwellCoupling.lean", (
        "rnA_Q_zero", "rnB_Q_zero", "maxwell_traceless_D4", "maxwell_radial_covDiv_zero",
        "reissner_nordstrom_einstein_maxwell", "reissner_nordstrom_scalarCurv_zero",
        "reissner_nordstrom_kretschmann_exact", "reissner_nordstrom_strictly_curved",
        "reissner_nordstrom_asymptotically_flat", "charged_rn_violates_vacuum",
        "reissner_nordstrom_unique_coupling",
    ))
    check_source("CurvedSpectralActionA4.lean", (
        "euler_maclaurin5_step", "euler_maclaurin5_finite_bound", "sum_cube_exp_bound5",
        "dirac_S4_seeley_dewitt_a4", "fiberHeatTrace_quad_tendsto_zero",
        "a4Product_decomposition", "product_S4_F16_seeley_dewitt_a4",
        "spectralAction_internal_density_eq", "higgs_potential_symmetry_breaking_dichotomy",
    ))


def check_track23a_einstein_maxwell() -> None:
    # Exact rational arithmetic on Reissner-Nordström (M, Q, r)
    cases = [
        (Fraction(3, 2), Fraction(1, 1), Fraction(5, 1)),
        (Fraction(0, 1), Fraction(2, 1), Fraction(3, 1)),  # massless charged
        (Fraction(2, 1), Fraction(0, 1), Fraction(6, 1)),  # Schwarzschild limit
        (Fraction(0), Fraction(0), Fraction(2)),
        (Fraction(1), Fraction(-1), Fraction(3)),
    ]
    for M, Q, r in cases:
        A = 1 - 2 * M / r + Q * Q / (r * r)
        assert r > 0 and A != 0
        B = 1 / A
        A1 = 2 * M / (r * r) - 2 * Q * Q / (r**3)
        A2 = -4 * M / (r**3) + 6 * Q * Q / (r**4)
        B1 = -A1 / (A * A)

        Gtt = (1 / (r * r)) * (1 / B - 1) - B1 / (r * B * B)
        Grr = (1 / (r * r)) * (1 / B - 1) + A1 / (r * A * B)
        Gthth = (1 / (2 * B)) * (
            A2 / A - (A1 * A1) / (2 * A * A) - (A1 * B1) / (2 * A * B)
            + A1 / (r * A) - B1 / (r * B)
        )
        Ttt = -(Q * Q) / (r**4)
        Trr = -(Q * Q) / (r**4)
        Tthth = (Q * Q) / (r**4)

        assert Gtt == Ttt, f"Gtt mismatch: {Gtt} != {Ttt}"
        assert Grr == Trr, f"Grr mismatch: {Grr} != {Trr}"
        assert Gthth == Tthth, f"Gthth mismatch: {Gthth} != {Tthth}"
        assert Ttt + Trr + 2 * Tthth == 0, "4D Maxwell trace must vanish"
        assert Gtt + Grr + 2 * Gthth == 0, "4D RN scalar curvature must vanish"

        # Kretschmann scalar
        K1 = -(1 / (2 * B)) * (A2 / A - (A1 * A1) / (2 * A * A) - (A1 * B1) / (2 * A * B))
        K2 = -A1 / (2 * r * A * B)
        K3 = B1 / (2 * r * B * B)
        K4 = (1 / (r * r)) * (1 - 1 / B)
        K = 4 * (K1 * K1 + 2 * K2 * K2 + 2 * K3 * K3 + K4 * K4)
        K_exact = (48 * M * M * r * r - 96 * M * Q * Q * r + 56 * Q**4) / (r**8)
        assert K == K_exact, f"Kretschmann mismatch: {K} != {K_exact}"
        assert K == (48 * (M*r - Q**2)**2 + 8 * Q**4) / r**8
        assert (K > 0) == bool(M or Q)

        # Differentiate -Q²/r⁴ and evaluate the radial combination.
        dTrr = 4 * Q**2 / r**5
        radial = dTrr + A1 / (2*A) * (Trr - Ttt) + 2 / r * (Trr - Tthth)
        assert radial == 0
        if Q:
            assert Gtt < 0 and Gtt != 2*Ttt
            assert dTrr != 0  # Dropping the angular term would fail.
            # Rescaling the source also rescales the fitted coupling.
            assert Gtt == Fraction(1, 2) * (2*Ttt)
        else:
            assert A == 1 - 2*M/r and B == 1 / (1 - 2*M/r)
            assert Gtt == 2*Ttt == 0  # The zero source cannot detect the multiplier.


@lru_cache(maxsize=8)
def sphere_series(s: D) -> D:
    """Truncate beyond s*n² = 90. Values are samples, not a tail proof."""
    assert s.is_finite() and s > 0
    cutoff = int((90 / s).sqrt()) + 1
    cubic = linear = D(0)
    for n in range(1, cutoff + 1):
        term = (-s*n*n).exp()
        cubic += n**3 * term
        linear += n * term
    assert cubic.is_finite() and linear.is_finite()
    assert abs(cubic - 1/(2*s*s) - D(1)/120) <= 80*s.sqrt()
    return (cubic - linear) * 4 / 3


def a4_sample(r: D, t: D, mu: tuple[D, ...]) -> D:
    """Quadratic remainder divided by pi², using one or sixteen modes."""
    assert t.is_finite() and r.is_finite() and min(t, r) > 0
    assert len(mu) in (1, 16) and all(m.is_finite() for m in mu)
    z = sphere_series(t / r**2) * sum((-t*m*m).exp() for m in mu)
    a0 = 32*r**4/3
    a2 = -32*r**2/3
    total0 = len(mu)*a0
    total2 = len(mu)*a2 - a0*sum(m*m for m in mu)
    result = (16*t*t*z - total0 - t*total2) / (t*t)
    assert result.is_finite()
    return result


def check_track23b_spectral_action_a4() -> None:
    # Subtracting the leading terms loses many digits. Use decimal arithmetic
    # before the subtraction and compare the original and smaller times.
    with localcontext() as context:
        context.prec = 40
        target = D(88)/45
        pi2 = D(str(math.pi))**2
        times = tuple(map(D, ("0.001", "0.0001", "0.0000001")))
        zero = (D(0),)
        for r in map(D, ("1", "2", "3.5", "5")):
            samples = [a4_sample(r, s*r*r, zero) for s in times]
            # Richardson cancellation at s=t/r² removes the linear term.
            extrapolated = 2*samples[0] - a4_sample(r, 2*times[0]*r*r, zero)
            assert abs(extrapolated - target)*pi2 < D("1e-5"), (r, extrapolated)
            errors = [abs(sample - target)*pi2 for sample in samples]
            # The original finite time fails the 1e-6 tolerance even at high precision.
            assert errors[0] > D("0.002") and errors[0] > errors[1] > errors[2]
            assert errors[2] < D("1e-6"), (r, errors)
            # At the same time on different spheres, s=t/r² actually varies.
            fixed = abs(a4_sample(r, times[1], zero) - target)*pi2
            if r == 1:
                assert fixed == errors[1]
            else:
                assert errors[2] < fixed < previous
            previous = fixed

        mu = tuple(D(j)/10 for j in range(1, 5)) + (D(0),)*12
        tr2, tr4 = sum(m*m for m in mu), sum(m**4 for m in mu)
        r = D("1.5")
        volume = 8*r**4/3  # divided by pi²
        expected = 16*target + 4*volume*tr2/r**2 + 2*volume*tr4
        # The product uses physical t, so both factors change together.
        samples = [a4_sample(r, t, mu) for t in times]
        extrapolated = 2*samples[0] - a4_sample(r, 2*times[0], mu)
        assert abs(extrapolated - expected)/expected < D("1e-6"), extrapolated
        errors = [abs(sample - expected)/expected for sample in samples]
        assert errors[0] > D("1e-5") and errors[0] > errors[1] > errors[2]
        assert errors[2] < D("1e-6"), errors
        # Dropping the fourth moment while keeping the second fails this check.
        assert abs(samples[-1] - (expected - 2*volume*tr4)) > volume*tr4


def check_quartic() -> None:
    # Radius 3/2, f₂=f₀=1, same parameters as the product. Work in x=phi².
    r = Fraction(3, 2)
    mu = tuple(Fraction(j, 10) for j in range(1, 5)) + (Fraction(0),)*12
    tr2, tr4 = sum(m*m for m in mu), sum(m**4 for m in mu)
    for scale in (Fraction(2), 1/r, 1/(2*r)):
        alpha = 4 * (scale**2 - 1/r**2) * tr2
        beta = 2 * tr4
        minimum_x = max(Fraction(0), alpha/(2*beta))
        minimum = -alpha*minimum_x + beta*minimum_x**2
        assert (minimum_x > 0) == (minimum < 0) == (scale > 1/r)
        assert (alpha == 0) == (scale == 1/r)
        for phi in (Fraction(-2), Fraction(-1, 2), Fraction(0), Fraction(1, 2), Fraction(2)):
            x = phi*phi
            value = -alpha*x + beta*x*x
            # Independently rescale the input list in the second and fourth moments.
            scaled2 = sum((phi*m)**2 for m in mu)
            scaled4 = sum((phi*m)**4 for m in mu)
            assert value == -4*scale**2*scaled2 + 4*scaled2/r**2 + 2*scaled4
            if alpha > 0:
                assert value - minimum == beta*(x - minimum_x)**2
            else:
                assert value >= 0 and (value == 0) == (phi == 0)
    # Without a nonzero entry the whole quartic vanishes, even at phi=1.
    zero = (Fraction(0),)*16
    assert -4*(4 - 1/r**2)*sum(m*m for m in zero) + 2*sum(m**4 for m in zero) == 0


def main() -> int:
    check_sources()
    check_track23a_einstein_maxwell()
    check_track23b_spectral_action_a4()
    check_quartic()
    print("PASS Track 23 finite checks and source declarations. "
          "Tested charged radial profiles, a product heat series and a scalar quartic.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
