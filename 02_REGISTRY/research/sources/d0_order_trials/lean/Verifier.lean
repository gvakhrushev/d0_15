import OldQuestion

/-!
A single operational timing test gives a quantitative inequality.
No limiting frequencies, entropy code, Born output or law of the
recorded orders is part of this timing condition.
-/
noncomputable section
namespace D0.Bias
open D0.Foundation.VerifiabilityNecessity D0.ScenePrice D0.Stationary
open MeasureTheory Filter
open scoped Classical

variable {d L : ℕ} {p r k : ℝ} {Ω : Type} [MeasurableSpace Ω]
  {μ : Measure Ω} [IsProbabilityMeasure μ] {P : VerificationProtocol}

namespace Shipping

variable (a : Shipping d L Ω) {t : Dictionary d L} {f : Feature d}

/- Average actual nominal charge of this particular reader. This is a
conclusion about times and the actual (possibly correlated) output. -/
omit [IsProbabilityMeasure μ] in
theorem allowance (V : VerificationContract P) (z : Trial P μ a t)
    (ok : ∀ s, Reader r f L s (t s))
    (s : MeasurePreserving a.T μ μ) (int : Integrable (a.cost r f) μ)
    (q : Ω → ℝ) (iq : Integrable q μ)
    (given : ∀ᵐ y ∂μ, ∀ i : ℕ,
      ∑ j ∈ Finset.range (i+1), q (a.T^[j] y) ≤ z.slots y i) :
    (∫ y, q y ∂μ) ≤ ∫ y, a.cost r f y ∂μ := by
  let g := a.cost r f
  let v := fun y => g (a.T (a.T y))
  have i : Integrable v μ := ((s.iterate 2).integrable_comp int.1).mpr int
  let u := fun y => q y - v y
  have h : Integrable u μ := iq.sub i
  have bad : ∀ᵐ y ∂μ, ∃ l, ∑ j ∈ Finset.range l, u (a.T^[j] y) < 0 := by
    filter_upwards [a.conflict V z,given] with y issue paid
    obtain ⟨n,no⟩ := issue
    by_contra! never
    apply no
    apply a.load ok
    intro j
    have eq (l : ℕ) : u (a.T^[l] y) = q (a.T^[l] y) - a.cost r f (a.turn y l) := by
      unfold u v g turn
      simp only [← Function.iterate_succ_apply',← Function.iterate_succ_apply]
    have e := never (j+1)
    simp only [eq,Finset.sum_sub_distrib] at e
    exact (sub_nonneg.mp e).trans (paid j)
  have e := exposed s h bad
  change (∫ y, q y-v y ∂μ) ≤ 0 at e
  have eq : (∫ y, v y ∂μ) = ∫ y, a.cost r f y ∂μ := shift (s.iterate 2) int
  rw [integral_sub iq i,eq] at e
  exact sub_nonpos.mp e

theorem charged (V : VerificationContract P) (z : Trial P μ a t)
    (ok : ∀ s, Reader r f L s (t s))
    (s : MeasurePreserving a.T μ μ) (int : Integrable (a.cost r f) μ)
    (q : ℝ)
    (given : ∀ᵐ y ∂μ, ∀ i : ℕ, ((i+1:ℕ):ℝ)*q ≤ z.slots y i) :
    q ≤ ∫ y, a.cost r f y ∂μ := by
  have e := a.allowance V z ok s int (fun _ => q) (integrable_const _) (by
    simpa only [Finset.sum_const,Finset.card_range,nsmul_eq_mul] using given)
  rwa [integral_const,probReal_univ,one_smul] at e

def deviation (r : ℝ) (f : Feature d) (y : Ω) :=
  tally r f (steps L) (a.loc y) (a.issue y)

def baseline (k : ℝ) (d L : ℕ) := k*(d*steps L:ℕ)

omit [MeasurableSpace Ω] in
theorem two_prices (h : Scale p r k) (hd : 0 < d) (hi : 0 < L)
    (f : Feature d) (y : Ω) :
    (L:ℝ)*|a.deviation r f y| ≤
      (steps L:ℝ) * (baseline k d L + 9 - a.cost r f y) := by
  have e := length h hd hi (a.loc y)
  have low : (L:ℝ) ≤ ceiling d L (a.loc y) := Nat.cast_le.mpr e.1
  unfold baseline cost charge deviation
  split
  · rw [Nat.cast_add,Nat.cast_sub e.1,Nat.cast_ofNat]
    have b := mul_le_mul_of_nonneg_left (tally_max h f _ _ (a.issue y))
      (show 0 ≤ (L:ℝ) by positivity)
    apply le_trans b
    rw [mul_comm (L:ℝ)]
    apply mul_le_mul_of_nonneg_left _ (by positivity)
    linarith [e.2]
  · rename_i no
    rw [Nat.cast_add, Nat.cast_ofNat]
    have small : (L:ℝ)*|tally r f (steps L) (a.loc y) (a.issue y)| < steps L :=
      lt_of_not_ge (fun large => no (Finset.mem_filter.mpr ⟨Finset.mem_univ _,large⟩))
    apply le_trans small.le
    apply le_mul_of_one_le_right (by positivity)
    linarith [e.2]

/-- The whole observation need not be a sequence of independent packets.
No prospectively optimal action occurs among the premises. -/
theorem bias (h : Scale p r k) (hd : 0 < d) (hi : 0 < L)
    (V : VerificationContract P) (z : Trial P μ a t)
    (ok : ∀ s, Reader r f L s (t s))
    (s : MeasurePreserving a.T μ μ)
    (int : Integrable (a.cost r f) μ) (j : Integrable (a.deviation r f) μ)
    (given : ∀ᵐ y ∂μ, ∀ i : ℕ, ((i+1:ℕ):ℝ)*baseline k d L ≤ z.slots y i) :
    L*|∫ y, a.deviation r f y ∂μ| ≤ (steps L:ℝ)*9 := by
  have e := a.charged V z ok s int _ given
  have b := integral_mono (j.abs.const_mul L)
    (((integrable_const (baseline k d L + 9)).sub int).const_mul (steps L))
    (a.two_prices h hd hi f)
  simp only [Pi.sub_apply] at b
  rw [integral_const_mul, integral_const_mul, integral_sub (integrable_const _) int,
    integral_const,probReal_univ,one_smul] at b
  have w := norm_integral_le_integral_norm (μ:=μ) (a.deviation r f)
  simp only [Real.norm_eq_abs] at w
  apply le_trans (mul_le_mul_of_nonneg_left w (Nat.cast_nonneg L))
  apply le_trans b
  apply mul_le_mul_of_nonneg_left _ (by positivity)
  linarith

#print axioms allowance
#print axioms charged
#print axioms two_prices
#print axioms bias
end Shipping
end D0.Bias
