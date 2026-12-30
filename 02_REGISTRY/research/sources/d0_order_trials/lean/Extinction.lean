import Bundles

/-!
Sufficiency on an actual sequence of groups. With the same endpoints,
all old explanations, even those selected after the observations,
survive with exponentially decaying probability. No independence of
orders, timestamps and the tested old words is needed.
-/
noncomputable section
namespace D0.Bias
open D0.ScenePrice D0.Stationary MeasureTheory Filter
open scoped Topology Classical

variable {Ω : Type} [MeasurableSpace Ω] {μ : Measure Ω} [IsProbabilityMeasure μ]
  {p r k C : ℝ} {d L : ℕ}

scoped instance zones : Fintype Zone :=
  ⟨{.a,.b,.c}, by intro x; cases x <;> simp⟩

abbrev Bundle (d L n : ℕ) := (s : Zone) × Series d L n s

theorem cost_area (h : Scale p r k) {n N bill : ℕ}
    {m K : ℝ} (pos : 0 ≤ m) (small : m*(r^N)^n ≤ K)
    (clock : (bill:ℝ) ≤ k*N*n+C) :
    m ≤ (K*p^C)*(p⁻¹)^bill := by
  have a : 1 < p := by linarith [h.lo]
  have b : 0 < p := by linarith
  have u := Real.rpow_le_rpow_of_exponent_le a.le clock
  rw [Real.rpow_natCast,Real.rpow_add b,Real.rpow_mul b.le,
    Real.rpow_mul b.le,h.rate,Real.rpow_natCast,Real.rpow_natCast] at u
  rw [inv_pow,← div_eq_mul_inv,le_div_iff₀ (pow_pos b _)]
  exact (mul_le_mul_of_nonneg_left u pos).trans (by
    rw [← mul_assoc]
    exact mul_le_mul_of_nonneg_right small (Real.rpow_nonneg b.le _))

namespace Shipping

variable (a : Shipping d L Ω) (e : a.Linked) (t : Dictionary d L)
  (ok : ∀ s, Knows (t s)) (slots : Ω → ℕ → ℝ)

def data (n : ℕ) (y : Ω) : Bundle d L n :=
  ⟨a.loc (a.T (a.T y)),a.trace e n (a.T (a.T y))⟩

/-- A bound on complete cylinders of actual orders, after the opening
groups. For the path law above, the endpoint ratio is at most two. -/
def Thin (μ : Measure Ω) (r K : ℝ) :=
  ∀ n (w : Bundle d L n), μ.real {y | a.data e n y = w} * (r^(d*steps L))^n ≤ K

include ok
theorem tail {K : ℝ} (h : Scale p r k) (pos : 0 ≤ K)
    (prob : a.Thin e μ r K) (m : ℕ)
    (upper : ∀ y, slots y m ≤ k*(d*steps L:ℕ)*(m+1:ℕ)+C) :
    μ.real {y | a.Replay t y m (slots y)} ≤
      K*p^C * (Fintype.card Zone * ((p⁻¹)^2)^(m+1)) := by
  let S := {y | a.Replay t y m (slots y)}
  let part := fun w : Bundle d L (m+1) => {y | y ∈ S ∧ a.data e (m+1) y = w}
  have cover : S ⊆ ⋃ w, part w := fun y hy => Set.mem_iUnion.mpr ⟨_,hy,rfl⟩
  have b : 0 < p := by linarith [h.lo]
  have single (w : Bundle d L (m+1)) :
      μ.real (part w) ≤ (K*p^C)*(p⁻¹)^(total t ok (m+1) w.1 w.2) := by
    rcases Set.eq_empty_or_nonempty (part w) with empty|⟨y,hit,found⟩
    · rw [empty, measureReal_empty]; positivity
    have incl : part w ⊆ {y | a.data e (m+1) y = w} := fun y h => h.2
    apply le_trans (measureReal_mono (μ:=μ) incl)
    apply cost_area h measureReal_nonneg (prob _ _)
    rw [← found]
    exact (a.last_cost t ok e m y _ hit).trans (upper y)
  have sum := (measureReal_iUnion_fintype_le (μ:=μ) part).trans
    (Finset.sum_le_sum fun w _ => single w)
  apply le_trans ((measureReal_mono (μ:=μ) cover).trans sum)
  rw [← Finset.mul_sum,Fintype.sum_sigma]
  apply mul_le_mul_of_nonneg_left _ (by positivity)
  have gold : p⁻¹ + (p⁻¹)^2 = 1 := by field_simp; linarith [h.golden]
  simpa only [Finset.sum_const,Finset.card_univ,nsmul_eq_mul] using
    Finset.sum_le_sum (s:=Finset.univ) (fun s _ => few t ok (inv_pos.mpr b) gold (m+1) s)

theorem ends {K : ℝ} (h : Scale p r k) (pos : 0 ≤ K)
    (prob : a.Thin e μ r K)
    (upper : ∀ y m, slots y m ≤ k*(d*steps L:ℕ)*(m+1:ℕ)+C) :
    ∀ᵐ y ∂μ, ∃ m, ¬ a.Replay t y m (slots y) := by
  let z := (p⁻¹)^2
  have a1 : 1 < p := by linarith [h.lo]
  have a0 : 0 < p := by linarith
  have small : z < 1 := pow_lt_one₀ (inv_pos.mpr a0).le (inv_lt_one_of_one_lt₀ a1)
    (by decide)
  have lim := ((tendsto_pow_atTop_nhds_zero_of_lt_one (show 0 ≤ z from sq_nonneg _) small
    ).mul_const z).const_mul (Fintype.card Zone:ℝ)
  have endlim := lim.const_mul (K*p^C)
  rw [zero_mul,mul_zero,mul_zero] at endlim
  rw [ae_iff, ← measureReal_eq_zero_iff]
  apply le_antisymm _ measureReal_nonneg
  apply ge_of_tendsto endlim
  apply Eventually.of_forall
  intro m
  have cut : {y | ¬ ∃ i, ¬ a.Replay t y i (slots y)} ⊆ {y | a.Replay t y m (slots y)} :=
    fun y bad => by_contra fun no => bad ⟨m,no⟩
  apply le_trans (measureReal_mono (μ:=μ) cut)
  simpa only [pow_succ z m] using a.tail e t ok slots h pos prob m (fun y => upper y m)

#print axioms tail
#print axioms ends
end Shipping
#print axioms cost_area
end D0.Bias
