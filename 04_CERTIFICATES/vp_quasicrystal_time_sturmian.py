#!/usr/bin/env python3
"""D0-TIME-MODULAR-FLOW-001. Check a finite prefix and the conjugate modulus.

Count a as one in mechanical_word and b as one in the substitution.
The complementary bit 1-m_k has slope 2-phi. Exact integer floors
make the finite comparison independent of floating point arithmetic.
"""
from __future__ import annotations

import math
import sys

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

PHI = (1.0 + math.sqrt(5.0)) / 2.0
N = 4000


def floor_k_phi(k: int) -> int:
    """EXACT ⌊k·φ⌋ via the closed form (k + ⌊√(5k²)⌋) // 2  (lower Wythoff)."""
    return (k + math.isqrt(5 * k * k)) // 2


def mechanical_word(n: int) -> list[int]:
    """Common-letter indicator of slope φ⁻¹: m_k = ⌊(k+1)φ⌋ - ⌊kφ⌋ - 1 ∈ {0,1}, k≥1."""
    return [floor_k_phi(k + 1) - floor_k_phi(k) - 1 for k in range(1, n + 1)]


def fibonacci_substitution_word(n: int) -> list[int]:
    """Fixed point of σ: a→ab, b→a, with a=0, b=1, truncated to n letters."""
    s = "a"
    while len(s) < n:
        s = s.replace("a", "#").replace("b", "a").replace("#", "ab")
    return [0 if c == "a" else 1 for c in s[:n]]


def main() -> int:
    print("=== D0-TIME-MODULAR-FLOW-001  exact prefix and contraction ===")

    # ---- exact floor sanity (the load-bearing primitive) ---------------------------
    for k, want in [(1, 1), (2, 3), (3, 4), (4, 6), (5, 8), (10, 16)]:
        got = floor_k_phi(k)
        if got != want:
            raise AssertionError(f"exact floor ⌊{k}φ⌋ = {got} != {want}")
    print("PASS_EXACT_FLOOR_PRIMITIVE  ⌊kφ⌋ = (k+isqrt(5k²))//2 verified")

    # ---- the symbolic coincidence (slope φ⁻² cut word = Fibonacci substitution) -----
    mech = mechanical_word(N)
    sub = fibonacci_substitution_word(N)
    # canonical tile↔letter relabelling (long tile ↔ letter a): m_k = 1 - sub_k
    relabel = [1 - x for x in sub]
    if mech != relabel:
        first = next(i for i in range(N) if mech[i] != relabel[i])
        raise AssertionError(f"symbolic coincidence breaks at index {first}")
    if mech == sub:
        raise AssertionError("relabelling is trivial — coincidence is suspicious")
    print(f"PASS_SYMBOLIC_COINCIDENCE_TO_{N}  common-letter mechanical code agrees with the Fibonacci prefix")

    # ---- slope = φ⁻² (frequency of the RARE letter b = the slope of the cut word) ---
    # the common letter has density φ⁻¹; the rare letter (b in the substitution) has
    # density φ⁻² — that rare-letter frequency IS the cut-and-project slope.
    rare = sum(1 for x in sub if x == 1) / N    # density of b in the Fibonacci word
    target = 2.0 - PHI                          # = φ⁻² = 0.381966…
    if abs(rare - target) > 5e-3:               # finite-N sampling band around φ⁻²
        raise AssertionError(f"rare-letter density {rare:.5f} != φ⁻² {target:.5f}")
    if abs(target - PHI ** -2) > 1e-12:
        raise AssertionError("2 - φ != φ⁻²")
    common = sum(mech) / N                       # density of the common letter ≈ φ⁻¹
    if abs(common - PHI ** -1) > 5e-3:
        raise AssertionError(f"common-letter density {common:.5f} != φ⁻¹")
    print(f"PASS_SLOPE_IS_PHI_MINUS_2  rare freq {rare:.5f} ≈ φ⁻²={target:.5f}; "
          f"common ≈ φ⁻¹={common:.5f}")

    # ---- Pisot arrow: ψ = 1-φ = -1/φ, |ψ| = φ⁻¹ < 1 -------------------------------
    psi = 1.0 - PHI
    if abs(psi - (-1.0 / PHI)) > 1e-12:
        raise AssertionError("ψ != -1/φ")
    if not (abs(psi) < 1.0):
        raise AssertionError("|ψ| !< 1 — not Pisot")
    if abs(abs(psi) - PHI ** -1) > 1e-12:
        raise AssertionError("|ψ| != φ⁻¹")
    print(f"PASS_PISOT_ARROW  ψ = -1/φ, |ψ| = φ⁻¹ = {abs(psi):.6f} < 1 (contracting)")

    # ---- aperiodicity (irrational slope ⇒ no short period) -------------------------
    for p in range(1, 201):
        if all(mech[i] == mech[i + p] for i in range(N - p)):
            raise AssertionError(f"mechanical word has period {p} — would be periodic")
    print("PASS_APERIODIC_NO_PERIOD_LEQ_200  consistent with irrational slope φ⁻²")

    # ---- negative controls (must differ) -------------------------------------------
    # a RATIONAL slope (e.g. 2/5) would be periodic and NOT match the Fibonacci word
    rat = [( (k + 1) * 2 // 5) - (k * 2 // 5) for k in range(1, N + 1)]
    if rat == mech or rat == relabel or rat == sub:
        raise AssertionError("rational-slope control matched the φ⁻² word")
    print("FAIL_RATIONAL_SLOPE_2_5_DOES_NOT_MATCH")
    if floor_k_phi(7) != 11:                 # ⌊7φ⌋ = 11, not 7
        raise AssertionError("floor control failed")
    print("FAIL_FLOOR_NOT_IDENTITY")
    print("PASS_TIME_MODULAR_FLOW_NEGATIVE_CONTROLS")

    print("Finite prefix only. A contracting eigendirection can belong to an invertible map.")
    print("PASS_QUASICRYSTAL_TIME_STURMIAN")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
