import Imbalance

/-!
Use the minimum of reusable mean work, then the same recorded sample
on every prefix. No comparison rate between the two growing scales.
-/
noncomputable section
namespace D0.Origin.OneReader
open D0.ScenePrice D0.Bias D0.Stationary D0.Far
open D0.Foundation.EndogenousActionQuantum D0.Foundation.VerifiabilityNecessity
open MeasureTheory Filter
open scoped Classical Topology

variable {p r k : ℝ} {d j L : ℕ} {z : Zone} {u v : Orders (width d j) z}
  {Ω : Type} [MeasurableSpace Ω] {μ : Measure Ω} [IsProbabilityMeasure μ]
  {H : HistoryBook μ z} {P : VerificationProtocol}
  {D : ProspectiveDynamics} {x : Run D Ω} {Y : Ω → Ω}

/-- Tested at one scale before any exact clock is known. -/
theorem joint_price (h : Scale p r k) (V : VerificationContract P) (sig : Signal x Y μ)
    (time : (H.frame d).jump = Y^[d]) (inside : j < d) (hi : 0 < L) (yes : trial x H P d L)
    (eq : arriving (width d j) z u = arriving (width d j) z v) :
    Integrable (starting x) μ ∧ k ≤ (∫ y, starting x y ∂μ) ∧
    (d*steps L:ℕ)*((∫ y, starting x y ∂μ) - k) +
      (L:ℝ)*|H.value (width d j) u - H.value (width d j) v| ≤ 79/10+2*((j:ℝ)+1) := by
  obtain ⟨cost,low,spent⟩ := allowance h V sig time (by omega) hi yes
  exact ⟨cost,low,by linarith [cost_of_imbalance h H inside hi eq]⟩

/-- What a better proposed continuation and a biased pair of names
would consume together. Even the lengths of the competing blocks may vary. -/
theorem against (h : Scale p r k) (V : VerificationContract P) (sig : Signal x Y μ)
    (time : (H.frame d).jump = Y^[d]) (inside : j < d) (hi : 0 < L) (yes : trial x H P d L)
    (eq : arriving (width d j) z u = arriving (width d j) z v)
    {i : ℕ} {T : Ω → Ω} {size : Ω → ℕ} {b : Ω → ℝ}
    (stable : MeasurePreserving T μ μ) (volume : Integrable (fun y => (size y:ℝ)) μ)
    (price : Integrable b μ) (live : ∀ᵐ y ∂μ, Competition.repeats x i T size b y) :
    let m := ∫ y, (size y:ℝ) ∂μ
    (d*steps L:ℕ)*(m*(∫ y, starting x y ∂μ) - ∫ y, b y ∂μ) +
      m*L*|H.value (width d j) u - H.value (width d j) v| ≤ m*(79/10+2*((j:ℝ)+1)) := by
  have lo := Competition.no_mean_saving h sig.tests stable volume price live
  have bound := (joint_price h V sig time inside hi yes eq).2.2
  have nn : 0 ≤ ∫ y, (size y:ℝ) ∂μ := integral_nonneg (fun _ => Nat.cast_nonneg _)
  dsimp only
  linarith only [mul_le_mul_of_nonneg_left bound nn,
    mul_le_mul_of_nonneg_left lo (Nat.cast_nonneg (d*steps L) (α:=ℝ))]

theorem tested (h : Scale p r k) (V : VerificationContract P) (first : Instrument x H Y)
    (inside : j < d) (hi : 0 < L) (yes : trial x H P d L)
    (eq : arriving (width d j) z u = arriving (width d j) z v) :
    (L:ℝ)*|H.value (width d j) u - H.value (width d j) v| ≤ 79/10+2*((j:ℝ)+1) := by
  obtain ⟨_,low,both⟩ := joint_price h V first.signal (first.time d) inside hi yes eq
  exact (le_add_of_nonneg_left (mul_nonneg (Nat.cast_nonneg _) (sub_nonneg.mpr low))).trans both

/-- Fix any pair of equal-endpoint prefixes, then choose a trial from
the prearranged cofinal schedule. There is one tree at its full depth,
independent of which discrepancy was asserted. -/
theorem forced (h : Scale p r k) (V : VerificationContract P)
    (first : Instrument x H Y) (done : program x H P) : H.Fair := by
  intro n u v eq
  by_contra diff
  let a := |H.value (n+2) u - H.value (n+2) v|
  have pos : 0 < a := abs_pos.mpr (sub_ne_zero.mpr diff)
  obtain ⟨m,large⟩ := exists_nat_gt ((79/10+2*((↑(n+2:ℕ):ℝ)+1))/a)
  obtain ⟨D,L,long,big,yes⟩ := done (m+(n+2))
  have inside : n+2 < D := by omega
  have pre : width D (n+2) = n+2 := if_neg (by omega)
  have pair (i : ℕ) (hi : width D (n+2) = i) (a b : Orders i z)
      (endAt : arriving i z a = arriving i z b) :
      (L:ℝ)*|H.value i a - H.value i b| ≤ 79/10+2*((↑(n+2:ℕ):ℝ)+1) := by
    subst i
    exact tested h V first inside (by omega) yes endAt
  have above := (div_lt_iff₀ pos).mp (large.trans (Nat.cast_lt.mpr (show m < L by omega)))
  exact above.not_ge (pair (n+2) pre u v eq)

theorem full_history (h : Scale p r k) (V : VerificationContract P)
    (first : Instrument x H Y) (done : program x H P) (d : ℕ) (w : Orders d z) :
    H.value d w = weight r d z w * μ.real ((H.frame d).atZone z) :=
  H.from_swaps h (forced h V first done) _ _

#print axioms D0.Origin.OneReader.joint_price
#print axioms D0.Origin.OneReader.against
#print axioms D0.Origin.OneReader.tested
#print axioms D0.Origin.OneReader.forced
#print axioms D0.Origin.OneReader.full_history
end D0.Origin.OneReader
