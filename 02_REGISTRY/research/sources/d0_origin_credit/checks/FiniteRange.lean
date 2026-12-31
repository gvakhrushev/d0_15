import BlindLaw

/-!
There is slack at every bounded packet scale, even if every known
reader at each such scale is admitted. Spend at most one of the two
marker ticks per packet. Reuse the old Kraft bound at a moving offset.
-/
noncomputable section
namespace D0.Origin.Blind
open D0.ScenePrice D0.Bias D0.Stationary D0.Far
open D0.Foundation.EndogenousActionQuantum D0.Foundation.VerifiabilityNecessity
open D0.Origin.OneReader MeasureTheory Filter
open scoped Topology

variable {Ω R : Type} [MeasurableSpace Ω] [MeasurableSpace R] {μ : Measure Ω}
  [IsProbabilityMeasure μ] {ν : Measure R} {draw : R → List Bool} {p r k : ℝ}
  {P : VerificationProtocol} {z : Zone} {H : HistoryBook μ z} {d L : ℕ}

theorem slack (h : Scale p r k) (a : Shipping d L Ω) (e : a.Linked)
    (thin : a.Thin e μ r 2) (t : Dictionary d L) (known : ∀ s, Knows (t s))
    (slots : Ω → ℕ → ℝ) {C : ℝ}
    (time : ∀ y i, slots y i ≤ k*(d*steps L:ℕ)*(i+1:ℕ) + (C+(i+1:ℕ))) :
    ∀ᵐ y ∂μ, ∃ i, ¬ a.Replay t y i (slots y) := by
  have pos : 0 < p := by linarith [h.lo]
  have large : 1 < p := by linarith [h.lo]
  let K : ℝ := 2*p^C*Fintype.card Zone
  have lim := ((tendsto_pow_atTop_nhds_zero_of_lt_one
    (inv_nonneg.mpr pos.le) (inv_lt_one_of_one_lt₀ large)).mul_const p⁻¹).const_mul K
  rw [zero_mul,mul_zero] at lim
  rw [ae_iff,← measureReal_eq_zero_iff]
  apply le_antisymm _ measureReal_nonneg
  apply ge_of_tendsto lim
  apply Eventually.of_forall
  intro m
  have cut : {y | ¬ ∃ i, ¬ a.Replay t y i (slots y)} ⊆ {y | a.Replay t y m (slots y)} :=
    fun y bad => by_contra fun no => bad ⟨m,no⟩
  apply le_trans (measureReal_mono (μ:=μ) cut)
  apply le_trans (a.tail e t known slots h (by norm_num : (0:ℝ) ≤ 2) thin m (fun y => time y m))
  apply le_of_eq
  dsimp only [K]
  rw [Real.rpow_add pos,Real.rpow_natCast,← pow_mul, Nat.mul_comm 2, pow_mul, ← pow_succ,
      inv_pow]
  field_simp

/-- Price ceiling on the unaltered single physical ledger. No fresh
balance or repeated start allowance is used to pay a deadline. -/
def within (A : Ω → ℕ → ℝ) (k : ℝ) (N : ℕ) :=
  ∀ y (i : ℕ), A y (N*(i+2)) ≤ k*N*(i+2:ℕ)+4+(i+2:ℕ)

def slotsOf (A : Ω → ℕ → ℝ) (N : ℕ) (y : Ω) (i : ℕ) := A y (N*(i+2))-1

theorem all_trees (h : Scale p r k) (V : VerificationContract P) (q : Supports H r)
    (hd : 0 < d) (hi : 0 < L) (t : Dictionary d L) (known : ∀ s, Knows (t s))
    {A : Ω → ℕ → ℝ} (cap : within A k (d*steps L)) (support0 : support ν draw) :
    let a := (H.frame d).send L
    let slots := slotsOf A (d*steps L)
    samples a t μ ν draw ∧ (monitor a t slots).sound t slots μ ν draw P := by
  intro a slots
  refine ⟨supply a support0 known,monitor_ok a t slots ν draw V known ?_⟩
  apply slack (C:=k*(d*steps L:ℕ)+4) h a (route _ L) (q d L hd hi) t known slots
  intro y i
  have b := cap y i
  dsimp only [slots,slotsOf]
  push_cast at b ⊢
  linarith

theorem each_scale (h : Scale p r k) (V : VerificationContract P) (q : Supports H r)
    (hd : 0 < d) (hi : 0 < L) {D : ProspectiveDynamics} {x : Run D Ω}
    (cap : within (fun a => x.priceAt a 0) k (d*steps L))
    (support0 : support ν draw) : test x H P ν draw d L := by
  obtain ⟨t,full⟩ := table h hd hi z
  obtain ⟨ready,sound⟩ := all_trees h V q hd hi t (fun s w => ⟨_,(full s).2.1 w⟩) cap support0
  refine ⟨t,full,ready,_,_,sound,?_⟩
  have size : (5:ℝ) ≤ price Zone.a (d*steps L) := by
    exact_mod_cast five Zone.a (hi.trans_le (blocks hd hi))
  refine ae_of_all _ fun a i => ?_
  unfold slotsOf
  linarith

#print axioms D0.Origin.Blind.slack
#print axioms D0.Origin.Blind.all_trees
#print axioms D0.Origin.Blind.each_scale
end D0.Origin.Blind
