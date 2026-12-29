import Mathlib.Data.Set.Lattice
import Mathlib.Data.Real.Basic
import Mathlib.Algebra.Group.Action.Defs
import Mathlib.Tactic.Linarith

/-!
# Gluing of scalar data on a cover

Research draft. Transitions are constant group elements satisfying the stated identities.
An invariant scalar computed on compatible sections has a well-defined
global value. The cover is set theoretic. No smoothness is assumed.
-/

namespace D0.GRClosure

/-- An atlas covering `M` equipped with a group cocycle `g α β : G`
(e.g. `G = SO(1,3) × SU(2)`). -/
structure GaugeAtlas (M I G : Type*) [Group G] where
  chart : I → Set M
  cover : ∀ x : M, ∃ α : I, x ∈ chart α
  g : I → I → G
  cocycle_diag : ∀ α, g α α = 1
  cocycle_trans : ∀ α β γ, g α β * g β γ = g α γ

namespace GaugeAtlas

variable {M I G : Type*} [Group G] (A : GaugeAtlas M I G)

theorem cocycle_inv (α β : I) : A.g β α = (A.g α β)⁻¹ := by
  have h : A.g α β * A.g β α = 1 := (A.cocycle_trans α β α).trans (A.cocycle_diag α)
  exact eq_inv_of_mul_eq_one_right h

/-- A Čech-0 family of local sections valued in a `G`-set `X`, compatible on overlaps. -/
structure LocalSections (X : Type*) [MulAction G X] where
  sec : I → M → X
  compat : ∀ α β x, x ∈ A.chart α → x ∈ A.chart β →
    A.g α β • sec β x = sec α x

/-- An invariant scalar on compatible chart data glues with the same upper bound. -/
theorem cech0_global_residual_bound
    {X : Type*} [MulAction G X]
    (S : A.LocalSections X)
    (res : X → ℝ)
    (hInv : ∀ (u : G) (v : X), res (u • v) = res v)
    (ε : ℝ)
    (hLocal : ∀ α x, x ∈ A.chart α → res (S.sec α x) ≤ ε) :
    ∃ globalRes : M → ℝ,
      (∀ α x, x ∈ A.chart α → globalRes x = res (S.sec α x)) ∧
      (∀ x : M, globalRes x ≤ ε) := by
  classical
  let pick (x : M) : I := Classical.choose (A.cover x)
  have hpick (x : M) : x ∈ A.chart (pick x) := Classical.choose_spec (A.cover x)
  refine ⟨fun x => res (S.sec (pick x) x), ?_, ?_⟩
  · intro α x hx
    dsimp only
    have hcomp := S.compat (pick x) α x (hpick x) hx
    rw [← hcomp, hInv]
  · intro x
    exact hLocal (pick x) x (hpick x)

/-- Exact gluing uniqueness in the trivialized (gauge-invariant) scalar case:
if local functions `f α : M → Y` agree on overlaps `U α ∩ U β`, there is a unique
global function `F : M → Y` restricting to `f α` on each chart `U α`. -/
theorem cech0_scalar_gluing_unique
    {Y : Type*} (f : I → M → Y)
    (hOverlap : ∀ α β x, x ∈ A.chart α → x ∈ A.chart β → f α x = f β x) :
    ∃! F : M → Y, ∀ α x, x ∈ A.chart α → F x = f α x := by
  classical
  let pick (x : M) : I := Classical.choose (A.cover x)
  have hpick (x : M) : x ∈ A.chart (pick x) := Classical.choose_spec (A.cover x)
  refine ⟨fun x => f (pick x) x, ?_, ?_⟩
  · intro α x hx
    exact hOverlap (pick x) α x (hpick x) hx
  · intro F hF
    funext x
    exact hF (pick x) x (hpick x)

end GaugeAtlas

end D0.GRClosure
