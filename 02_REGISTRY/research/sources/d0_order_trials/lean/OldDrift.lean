import RareReader
import Mathlib.MeasureTheory.Integral.DominatedConvergence
import Mathlib.Dynamics.Ergodic.MeasurePreserving

/-! If every infinite replay is eventually exposed, positive sustained
savings by the constructed reader would contradict this on positive mass.
The clock and the sequence of states need not be independent. -/
noncomputable section
namespace D0.Bias
open D0.PaidPreparation MeasureTheory Filter
open scoped Topology

variable {Ω : Type} [MeasurableSpace Ω] {μ : Measure Ω} {T : Ω → Ω} {x : Ω → ℝ}

theorem shift (s : MeasurePreserving T μ μ) (f : Integrable x μ) :
    (∫ y, x (T y) ∂μ) = ∫ y, x y ∂μ := by
  have h : AEStronglyMeasurable x (μ.map T) := by rw [s.map_eq]; exact f.1
  rw [← integral_map s.measurable.aemeasurable h, s.map_eq]

def debt (T : Ω → Ω) (x : Ω → ℝ) (n : ℕ) (y : Ω) :=
  shortage n (fun i => x (T^[i] y))

omit [MeasurableSpace Ω] in
theorem nonnegative (T : Ω → Ω) (x : Ω → ℝ) (n : ℕ) (y : Ω) :
    0 ≤ debt T x n y := by
  cases n with
  | zero => exact le_rfl
  | succ n => exact le_max_left _ _

omit [MeasurableSpace Ω] in
theorem longer (T : Ω → Ω) (x : Ω → ℝ) (n : ℕ) (y : Ω) :
    debt T x n y ≤ debt T x (n+1) y := by
  unfold debt
  apply (shortage_iff _ _ _).mpr
  intro m hm
  exact (shortage_iff _ _ _).mp le_rfl m (by omega)

omit [MeasurableSpace Ω] in
theorem rec_step (T : Ω → Ω) (x : Ω → ℝ) (n : ℕ) (y : Ω) :
    debt T x (n+1) y = max 0 (debt T x n (T y) - x y) := by
  simp only [debt,shortage,Function.iterate_succ_apply,Function.iterate_zero_apply]

theorem int_debt (s : MeasurePreserving T μ μ) (f : Integrable x μ) (n : ℕ) :
    Integrable (debt T x n) μ := by
  induction n with
  | zero => exact integrable_zero _ _ _
  | succ n ih =>
    rw [show debt T x (n+1) = fun y => max 0 (debt T x n (T y) - x y) from
      funext (rec_step T x n)]
    exact (integrable_zero _ _ _).sup (((s.integrable_comp ih.1).mpr ih).sub f)

theorem exposed (s : MeasurePreserving T μ μ) (f : Integrable x μ)
    (stopped : ∀ᵐ y ∂μ, ∃ l : ℕ, ∑ i ∈ Finset.range l, x (T^[i] y) < 0) :
    (∫ y, x y ∂μ) ≤ 0 := by
  let gain (n : ℕ) (y : Ω) := max (x y - debt T x n (T y)) 0
  have int (n : ℕ) : Integrable (gain n) μ :=
    (f.sub ((s.integrable_comp (int_debt s f n).1).mpr (int_debt s f n))).pos_part
  have bound (n : ℕ) : ∀ᵐ y ∂μ, ‖gain n y‖ ≤ ‖x y‖ := by
    apply ae_of_all
    intro y
    unfold gain
    rw [Real.norm_eq_abs,Real.norm_eq_abs,abs_of_nonneg (le_max_right _ _)]
    exact max_le ((sub_le_self _ (nonnegative T x n _)).trans (le_abs_self _))
      (abs_nonneg _)
  have vanishes : ∀ᵐ y ∂μ, Tendsto (fun n => gain n y) atTop (𝓝 (0:ℝ)) := by
    filter_upwards [stopped] with y hy
    obtain ⟨l,h⟩ := hy
    apply tendsto_const_nhds.congr'
    filter_upwards [eventually_ge_atTop l] with n hn
    have e := (shortage_iff (n+1) (fun i => x (T^[i] y))
      (debt T x (n+1) y)).mp le_rfl l (by omega)
    have pos : 0 < debt T x (n+1) y := by linarith
    rw [rec_step,lt_max_iff] at pos
    change 0 = max (x y - debt T x n (T y)) 0
    exact (max_eq_right (by rcases pos with z|z <;> linarith)).symm
  have lim := tendsto_integral_of_dominated_convergence (fun y => ‖x y‖)
    (fun n => (int n).1) f.norm bound vanishes
  rw [integral_zero] at lim
  apply ge_of_tendsto lim
  apply Eventually.of_forall
  intro n
  have j := int_debt s f n
  have comp := (s.integrable_comp j.1).mpr j
  have h : ∀ y, x y - debt T x n (T y) + debt T x n y ≤ gain n y := by
    intro y
    have e := longer T x n y
    rw [rec_step] at e
    unfold gain
    by_cases u : 0 ≤ debt T x n (T y) - x y
    · rw [max_eq_right u] at e
      exact le_trans (by linarith : _ ≤ (0:ℝ)) (le_max_right _ _)
    · rw [max_eq_left (le_of_not_ge u)] at e
      exact le_trans (add_le_of_nonpos_right e) (le_max_left _ _)
  have b := integral_mono ((f.sub comp).add j) (int n) h
  rw [integral_add' (f.sub comp) j, integral_sub' f comp] at b
  simp only [Function.comp_apply,shift s j,sub_add_cancel] at b
  exact b

#print axioms shift
#print axioms exposed
end D0.Bias
