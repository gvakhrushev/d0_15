import SerialTrial

/-!
A converse for every pair of fixed known dictionaries, with no relation
between their prices. At a given length at least one total is affordable
at half the joint amount. Which side that is may vary with the history.
-/
noncomputable section
namespace D0.Origin.Serial
open D0.ScenePrice D0.Bias D0.Stationary D0.Far D0.JointTest D0.Origin.Competition
open D0.Foundation.VerifiabilityNecessity D0.Foundation.EndogenousActionQuantum
open MeasureTheory Filter
open scoped Classical

variable {Ω : Type} {D : ProspectiveDynamics} {x : Run D Ω}
  {p r k : ℝ} {N w d j : ℕ} {C : ℕ → Prop} {W F : ℕ → ℕ} {P : VerificationProtocol}
  {z : Zone} {a : Shipping d d Ω} {t u : Dictionary d d}
variable {work : Expenses Ω}

open scoped Topology

theorem replay_low (left : ∀ s, Knows (t s)) (v : Ω) (m : ℕ) {price : ℝ}
    (paid : ((∑ i ∈ Finset.range (m+1), notice a t v i:ℕ):ℝ) ≤ price) :
    a.Replay t v m (fun _ => price) := by
  apply (a.ledger t left (fun _ _ => price) v m).mpr
  intro entry mem
  obtain ⟨i,le,rfl⟩ := List.mem_map.mp mem
  have early := List.mem_range.mp le
  apply le_trans _ paid
  apply Nat.cast_le.mpr
  have eq : a.fees t left v = notice a t v := by
    funext j
    unfold notice
    rw [Blind.actual (left _)]
    rfl
  rw [eq]
  exact Finset.sum_le_sum_of_subset (Finset.range_mono early)

theorem either (left : ∀ s, Knows (t s)) (right : ∀ s, Knows (u s)) (v : Ω) (m : ℕ)
    {price : ℝ} (paid : (sumAt a t u v (m+1):ℝ) ≤ price) :
    a.Replay t v m (fun _ => price/2) ∨ a.Replay u v m (fun _ => price/2) := by
  rw [sumAt,Finset.sum_add_distrib,Nat.cast_add] at paid
  by_cases ok : ((∑ i ∈ Finset.range (m+1), notice a t v i:ℕ):ℝ) ≤ price/2
  · exact Or.inl (replay_low left v m ok)
  · exact Or.inr (replay_low right v m (by linarith))

variable [MeasurableSpace Ω] {μ : Measure Ω} [IsProbabilityMeasure μ]

theorem rare (h : Scale p r k) (link : a.Linked) (thin : a.Thin link μ r 2)
    (left : ∀ s, Knows (t s)) (right : ∀ s, Knows (u s)) {b : ℝ}
    (cap : ∀ v m, available work x N w d v m / 2 ≤ k*(d*steps d:ℕ)*(m+1:ℕ) + (b+(m+1:ℕ))) :
    ∀ᵐ v ∂μ, missed work a x N w t u v := by
  have pos : 0 < p := by linarith [h.lo]
  have large : 1 < p := by linarith [h.lo]
  let K : ℝ := 2*p^b*Fintype.card Zone
  have lim := ((tendsto_pow_atTop_nhds_zero_of_lt_one
    (inv_nonneg.mpr pos.le) (inv_lt_one_of_one_lt₀ large)).mul_const p⁻¹).const_mul K
  rw [zero_mul,mul_zero] at lim
  have twice := lim.add lim
  rw [zero_add] at twice
  rw [ae_iff,← measureReal_eq_zero_iff]
  apply le_antisymm _ measureReal_nonneg
  apply ge_of_tendsto twice
  apply Eventually.of_forall
  intro m
  let S (f : Dictionary d d) := {v | a.Replay f v m (fun _ => available work x N w d v m / 2)}
  have cover : {v | ¬ missed work a x N w t u v} ⊆ S t ∪ S u := by
    intro v deny
    exact either left right v m (le_of_not_gt fun hit => deny ⟨m,hit⟩)
  have fee (f : Dictionary d d) (ok : ∀ s, Knows (f s)) :
      μ.real (S f) ≤ K * ((p⁻¹)^m * p⁻¹) := by
    apply le_trans (a.tail link f ok (fun v _ => available work x N w d v m / 2)
      h (by norm_num : (0:ℝ) ≤ 2) thin m (fun v => cap v m))
    apply le_of_eq
    dsimp only [K]
    rw [Real.rpow_add pos,Real.rpow_natCast,← pow_mul,Nat.mul_comm 2,
      pow_mul,← pow_succ,inv_pow]
    field_simp
  exact (measureReal_mono (μ:=μ) cover).trans ((measureReal_union_le _ _).trans
    (add_le_add (fee t left) (fee u right)))

#print axioms D0.Origin.Serial.replay_low
#print axioms D0.Origin.Serial.either
#print axioms D0.Origin.Serial.rare
end D0.Origin.Serial
