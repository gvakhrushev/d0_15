import PaidTime

/-!
The lower bound on every window gives an integrable potential. Test a
truncation strictly above its possible increment. Saturation and an exact
identity for every paid clock follow. No finite first moment is assumed.
-/
noncomputable section
namespace D0.Bias
open D0.Stationary D0.Far D0.Foundation.EndogenousActionQuantum
open D0.Foundation.VerifiabilityNecessity MeasureTheory Filter

variable {Ω : Type} {D : ProspectiveDynamics} {p r k : ℝ} {d : ℕ}
  {Y : Ω → Ω} {s : Run D Ω} {b : Stream d Ω} {f : Feature d}
  [MeasurableSpace Ω] {μ : Measure Ω} [IsProbabilityMeasure μ]
  {P : VerificationProtocol}

def due (s : Run D Ω) (k : ℝ) (Y : Ω → Ω) (y : Ω) :=
  k + carry s k (Y y) - carry s k y

theorem strict (h : Scale p r k) : 0 < k := by
  have e := (strict_gap h .a 1 (by decide)).1
  rw [Nat.cast_one,mul_one] at e
  linarith [Nat.cast_nonneg (α:=ℝ) (D0.ScenePrice.price .a 1)]

namespace Signal

theorem exact (h : Scale p r k) (v : Signal s Y μ) (V : VerificationContract P)
    (tests : Probes s μ P r k Y) :
    ∀ᵐ y ∂μ, starting s y = due s k Y y := by
  let g := fun y => min (starting s y) (k+3)
  have gm : Measurable g := v.obs.min measurable_const
  have gi : Integrable g μ := by
    apply Integrable.of_bound gm.aestronglyMeasurable (k+3)
    apply ae_of_all
    intro y
    have pos : 0 ≤ g y := le_min (Nat.cast_nonneg _) (by linarith [strict h])
    rw [Real.norm_eq_abs,abs_of_nonneg pos]
    exact min_le_right _ _
  have cap := v.limit h V tests gi (fun y => min_le_left _ _)
  have ci := v.integral_carry h
  have i : Integrable (fun y => carry s k (Y y)) μ := (v.stable.integrable_comp ci.1).mpr ci
  have a : Integrable (due s k Y) μ := ((integrable_const _).add i).sub ci
  have bill : (∫ y, due s k Y y ∂μ) = k := by
    unfold due
    have j : Integrable (fun y => k+carry s k (Y y)) μ := (integrable_const _).add i
    rw [integral_sub j ci,integral_add (integrable_const k) i,
      shift v.stable ci,integral_const,probReal_univ,one_smul,add_sub_cancel_right]
  have bound (y : Ω) : due s k Y y < k+3 := by
    unfold due; linarith [(v.band h y).1,(v.band h (Y y)).2]
  have le : due s k Y ≤ g := fun y => le_min (v.subtraction h y) (bound y).le
  have eq := (integral_eq_iff_of_ae_le a gi (ae_of_all _ le)).mp
    (le_antisymm (integral_mono a gi le) (bill.symm ▸ cap))
  filter_upwards [eq] with y e
  have lt : g y < k+3 := e ▸ bound y
  unfold g at e lt
  rw [min_eq_left ((min_lt_iff.mp lt).resolve_right (lt_irrefl _)).le] at e
  exact e.symm

theorem all (h : Scale p r k) (v : Signal s Y μ) (V : VerificationContract P)
    (tests : Probes s μ P r k Y) :
    ∀ᵐ y ∂μ, ∀ i n, s.priceAt y i n =
      k*n + carry s k (Y^[i+n] y) - carry s k (Y^[i] y) := by
  have eq : ∀ᵐ y ∂μ, ∀ i : ℕ, starting s (Y^[i] y) = due s k Y (Y^[i] y) :=
    ae_all_iff.mpr fun i => (v.stable.iterate i).quasiMeasurePreserving.ae
      (v.exact h V tests)
  filter_upwards [eq] with y e
  intro i n
  induction n with
  | zero => simp [v.prices]
  | succ n ih =>
    rw [s.chain y i n 1,first,v.sync,e,due,← Function.iterate_succ_apply' Y (i+n) y,
      ih,Nat.cast_succ,← Nat.add_assoc]
    ring

#print axioms exact
#print axioms all
end Signal
end D0.Bias
