import D0.Edge.RamificationFromUeEffCompanion
import Mathlib.Tactic

/-!
# D0-LEPTON-GREEN-PUISEUX-OPERATOR-001 — assigned exponents

For the companion equation `xⁿ = λ` the local degree at zero is `n`.
An inverse branch has exponent `1/n`. The constant component and the
assignment of the two blocks to generations are inputs. The theorem
checks the rational exponents and the cyclic matrix identities.

For the finite resolvent see `D0.Matter.LeptonFiniteGreenResolventOwner`
and `04_CERTIFICATES/vp_lepton_green_puiseux_operator.py`. The physical
assignment, mass coefficients and matching in Book 04 §04.8 remain open.
-/

namespace D0.Matter

open D0.Edge Matrix

/-- Shell-torus companion cover: C4 (4-cycle terminal capacity) × R3 (3-cycle scene rank). -/
structure ShellTorus where
  c4 : Nat
  r3 : Nat
  h_c4 : c4 = 4
  h_r3 : r3 = 3

/-- The lepton shell-torus cover. -/
def shellTorus : ShellTorus := ⟨4, 3, rfl, rfl⟩

/-- Assigned constant component. -/
def p_e : ℚ := 0
/-- Exponent on the assigned fourth-root branch. -/
def p_mu : ℚ := 1 / 4
/-- Exponent on the assigned third-root branch. -/
def p_tau : ℚ := 1 / 3

/-- **The exponent row is the reciprocal of the companion cycle lengths** (electron unramified):
`p_μ = 1/c4 = 1/4`, `p_τ = 1/r3 = 1/3`, `p_e = 0`. -/
theorem puiseux_row_from_cycle_lengths :
    p_e = 0 ∧ p_mu = 1 / (shellTorus.c4 : ℚ) ∧ p_tau = 1 / (shellTorus.r3 : ℚ) := by
  unfold shellTorus p_e p_mu p_tau
  norm_num

/-- The exact exponent row `(0, 1/4, 1/3)`. -/
theorem puiseux_exponent_row : p_e = 0 ∧ p_mu = 1 / 4 ∧ p_tau = 1 / 3 := ⟨rfl, rfl, rfl⟩

/-- Combine the assigned row with the two companion identities. -/
theorem lepton_green_puiseux_operator_scaffold :
    (shellTorus.c4 = 4 ∧ shellTorus.r3 = 3)
      ∧ (p_e = 0 ∧ p_mu = 1 / (shellTorus.c4 : ℚ) ∧ p_tau = 1 / (shellTorus.r3 : ℚ))
      ∧ (∀ lam : ℚ, (companionC4 lam) ^ 4 = lam • (1 : Matrix (Fin 4) (Fin 4) ℚ))
      ∧ (∀ lam : ℚ, (companionR3 lam) ^ 3 = lam • (1 : Matrix (Fin 3) (Fin 3) ℚ))
      ∧ (companionC4 0) ^ 4 = 0 ∧ (companionR3 0) ^ 3 = 0 :=
  ⟨⟨rfl, rfl⟩, puiseux_row_from_cycle_lengths, companionC4_cyclic, companionR3_cyclic,
   companionC4_nilpotent_at_zero, companionR3_nilpotent_at_zero⟩

end D0.Matter
