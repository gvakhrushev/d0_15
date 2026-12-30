#!/usr/bin/env python3
"""Track 22. Finite tests of radial formulas and a product heat series.

Research draft. The component formulas and both spectral factors are inputs.
The source checks locate declarations. Compile the proofs separately.
"""

from __future__ import annotations

if not __debug__:
    raise SystemExit("Track 22 needs assertions enabled. Run without -O.")

import math
import re
import sys
from itertools import product
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
GR = ROOT / "03_FORMALIZATION" / "D0" / "GRClosure"
INH_LEAN = GR / "InhomogeneousLorentzianBianchi.lean"
CSA_LEAN = GR / "CurvedSpectralAction.lean"

sys.path.insert(0, str(ROOT / "03_FORMALIZATION" / "tools"))
from check_no_sorry_in_core import strip_comments


def check_source(path: Path, names: tuple[str, ...]) -> None:
    code = strip_comments(path.read_text(encoding="utf-8"))
    assert not re.search(r"\b(?:sorry|admit|axiom)\b", code), path
    for name in names:
        assert re.search(rf"^\s*(?:theorem|lemma)\s+{re.escape(name)}\b", code, re.M), (path, name)


def check_lean_modules() -> None:
    check_source(INH_LEAN, (
        "inhomogeneous_radial_bianchi_zero",
        "schwarzschild_vacuum_einstein_zero",
        "schwarzschild_kretschmann_exact",
        "schwarzschild_nonzero_mass_curved",
        "minkowski_kretschmann_zero",
        "schwarzschild_asymptotically_flat",
        "unique_einstein_coeff_from_inhomogeneous",
    ))
    check_source(CSA_LEAN, (
        "hasDerivAt_fiberHeatTrace_zero",
        "dirac_S4_seeley_dewitt_a0",
        "product_S4_F16_seeley_dewitt_a2",
        "spectralAction_decomposition",
        "flat_limit_higgs_vs_gravity_separation",
    ))


def finite(*values: float) -> None:
    assert all(map(math.isfinite, values)), values


def radial_test(x: float, c: float, constant_scalar: bool) -> tuple[float, float, float]:
    """Evaluate the input Ricci formulas with A=1 for two choices of B."""
    finite(x, c)
    assert x > 0.0
    if constant_scalar:
        assert x < 2.0
        b = 1.0 / (1.0 - x*x/4.0)
        bp = x*b*b/2.0
    else:
        b, bp = 1.0 + x*x, 2.0*x
    rr = bp / (x*b*b)
    angular = (1.0 - 1.0/b) / (x*x) + rr/2.0
    scalar = rr + 2.0*angular
    gr, ga = rr + c*scalar, angular + c*scalar
    finite(gr, ga, scalar)
    return gr, ga, scalar


def check_trace_coefficient() -> None:
    # Differentiate the modified radial component, independently of the predicted residual.
    for constant_scalar, h in product((False, True), (1e-6, 1e-5)):
        for c in (-1.0, -0.5, -0.25, 0.0, 0.5):
            gr, ga, scalar = radial_test(1.0, c, constant_scalar)
            plus = radial_test(1.0 + h, c, constant_scalar)
            minus = radial_test(1.0 - h, c, constant_scalar)
            ds = (plus[2] - minus[2]) / (2.0*h)
            # A'=0 and r=1. The angular term remains in the radial divergence.
            div = (plus[0] - minus[0]) / (2.0*h) + 2.0*(gr - ga)
            finite(ds, div)
            assert abs(div - (c + 0.5)*ds) < 1e-9
            if constant_scalar:
                # Positive scalar curvature alone cannot determine c.
                assert abs(scalar - 1.5) < 1e-13 and abs(ds) < 1e-9
                assert abs(div) < 1e-9
            else:
                assert abs(ds + 3.0) < 1e-9
                assert (abs(div) < 1e-9) == (c == -0.5)
                if c != -0.5:
                    assert abs(div) > 0.5


def check_inhomogeneous_lorentzian_gr() -> None:
    # Evaluate the Schwarzschild profiles outside the horizon, including zero mass.
    for M in (0.0, 0.5, 1.0, 2.3):
        for r in (6.0, 10.0, 50.0):
            assert r > 2.0*M
            A = 1.0 - 2.0 * M / r
            B = 1.0 / A
            A1 = 2.0 * M / (r ** 2)
            A2 = -4.0 * M / (r ** 3)
            B1 = -A1 / (A ** 2)
            G_tt = (1.0 / r ** 2) * (1.0 / B - 1.0) - B1 / (r * B ** 2)
            G_rr = (1.0 / r ** 2) * (1.0 / B - 1.0) + A1 / (r * A * B)
            G_thth = (1.0 / (2.0 * B)) * (
                A2 / A - (A1 ** 2) / (2.0 * A ** 2) - (A1 * B1) / (2.0 * A * B)
                + A1 / (r * A) - B1 / (r * B)
            )
            finite(G_tt, G_rr, G_thth)
            assert abs(G_tt) < 1e-13
            assert abs(G_rr) < 1e-13
            assert abs(G_thth) < 1e-13

            K1 = -(1.0 / (2.0 * B)) * (A2 / A - (A1 ** 2) / (2.0 * A ** 2) - (A1 * B1) / (2.0 * A * B))
            K2 = -A1 / (2.0 * r * A * B)
            K3 = B1 / (2.0 * r * B ** 2)
            K4 = (1.0 / r ** 2) * (1.0 - 1.0 / B)
            K = 4.0 * (K1 ** 2 + 2.0 * K2 ** 2 + 2.0 * K3 ** 2 + K4 ** 2)
            expected_K = 48.0 * (M ** 2) / (r ** 6)
            finite(K, expected_K)
            if M == 0.0:
                assert K == 0.0
            else:
                assert abs(K - expected_K) < 1e-12 * expected_K
                assert K > 0.0

    # Sample the radial identity away from the vacuum profiles.
    # Profile: A(r) = 1 + 0.3 * r^2, B(r) = 1 + 0.5 * r^2
    for r in (0.7, 1.5, 3.2):
        A = 1.0 + 0.3 * r ** 2
        A1 = 0.6 * r
        A2 = 0.6
        B = 1.0 + 0.5 * r ** 2
        B1 = 1.0 * r

        def G_rr_fn(x: float) -> float:
            ax = 1.0 + 0.3 * x ** 2
            ax1 = 0.6 * x
            bx = 1.0 + 0.5 * x ** 2
            return (1.0 / x ** 2) * (1.0 / bx - 1.0) + ax1 / (x * ax * bx)

        G_tt = (1.0 / r ** 2) * (1.0 / B - 1.0) - B1 / (r * B ** 2)
        G_rr = G_rr_fn(r)
        G_thth = (1.0 / (2.0 * B)) * (
            A2 / A - (A1 ** 2) / (2.0 * A ** 2) - (A1 * B1) / (2.0 * A * B)
            + A1 / (r * A) - B1 / (r * B)
        )
        h = 1e-6
        dG_rr = (G_rr_fn(r + h) - G_rr_fn(r - h)) / (2.0 * h)
        cov_div = dG_rr + (A1 / (2.0 * A)) * (G_rr - G_tt) + (2.0 / r) * (G_rr - G_thth)
        finite(G_tt, G_rr, G_thth, dG_rr, cov_div)
        assert abs(G_rr) > 1e-4
        assert abs(cov_div) < 1e-9

    check_trace_coefficient()


def fiber_heat(mu: tuple[float, ...], t: float) -> float:
    finite(t, *mu)
    assert len(mu) == 16 and t >= 0.0
    result = math.fsum(math.exp(-t*m*m) for m in mu)
    finite(result)
    return result


def product_sample(r: float, mu: tuple[float, ...], t: float, cutoff: int) -> float:
    """Scaled product with a finite truncation of the sphere series."""
    finite(r, t)
    assert r > 0.0 and t > 0.0 and cutoff > 0
    s = t / r**2
    sphere = (4.0/3.0) * math.fsum(
        (n**3 - n) * math.exp(-s*n*n) for n in range(1, cutoff + 1)
    )
    result = (4.0 * math.pi * t)**2 * sphere * fiber_heat(mu, t)
    finite(result)
    return result


def check_curved_spectral_action() -> None:
    # Two lists with equal sums of squares and different finite heat sums.
    left = (3.0, 4.0) + (0.0,) * 14
    right = (5.0,) + (0.0,) * 15
    assert sum(m*m for m in left) == sum(m*m for m in right) == 25.0
    assert abs(fiber_heat(left, 0.1) - fiber_heat(right, 0.1)) > 0.1

    r = 1.5
    vol = (8.0 * math.pi**2 / 3.0) * r**4
    R_s4 = 12.0 / r**2
    a0_s4 = 4.0 * vol
    a2_s4 = -R_s4 * vol / 3.0
    a0_tot = 16.0 * a0_s4
    for mu in ((0.0,) * 16, tuple(0.2 * (j + 1) for j in range(16))):
        tr_df2 = math.fsum(m*m for m in mu)
        assert (tr_df2 > 0) == any(mu)
        assert fiber_heat(mu, 0.0) == 16.0
        a2_tot = 16.0 * a2_s4 - a0_s4 * tr_df2
        finite(tr_df2, a0_tot, a2_tot)
        for t in (1e-4, 5e-5):
            sample = product_sample(r, mu, t, 1999)
            est_a2 = (sample - a0_tot) / t
            longer = product_sample(r, mu, t, 3998)
            short = product_sample(r, mu, t, 20)
            finite(est_a2)
            assert abs(est_a2 - a2_tot) < 1e-3 * abs(a2_tot)
            assert abs(longer - sample) < 1e-10 * t * abs(a2_tot)
            # At the same t a small fixed truncation loses even the leading term.
            assert short < 0.01 * a0_tot
            if any(mu):
                assert abs(est_a2 - 16.0*a2_s4) > 0.1 * abs(a2_tot)

        # Expand the prescribed two-term polynomial.
        Lam, f4, f2 = 2.5, 1.2, 0.8
        act = f4 * Lam**4 * a0_tot + f2 * Lam**2 * a2_tot
        decomp = (
            (64.0 * f4 * Lam**4) * vol
            - ((16.0 / 3.0) * f2 * Lam**2) * R_s4 * vol
            - (4.0 * f2 * Lam**2 * tr_df2) * vol
        )
        finite(act, decomp)
        assert abs(act - decomp) < 1e-9 * abs(act)

        # Vary the radius while holding the finite parameters fixed.
        for radius in (1.0, 10.0, 1e5):
            volume = (8.0 * math.pi**2 / 3.0) * radius**4
            a2 = -(32.0 * math.pi**2 / 3.0) * radius**2
            density = (16.0*a2 - 4.0*volume*tr_df2) / volume
            finite(volume, a2, density)
            assert abs(density + 64.0/radius**2 + 4.0*tr_df2) < 1e-12
        assert abs(density + 4.0*tr_df2) < 1e-7
        assert (density < -1e-7) == any(mu)


def main() -> int:
    check_lean_modules()
    check_inhomogeneous_lorentzian_gr()
    check_curved_spectral_action()
    print("PASS Track 22 finite tests and source declarations. "
          "Checked radial formulas and a prescribed product heat series.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
