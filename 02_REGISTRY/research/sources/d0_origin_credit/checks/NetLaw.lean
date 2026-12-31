import CostBoundary

/-!
The amount charged to a packet has different denominators in the
clock and name estimates. Recover all three parts of the old integer
account, and the actually observed history, with the processing debit.
-/
noncomputable section
namespace D0.Origin.Debit
open D0.ScenePrice D0.Stationary D0.Far D0.Bias D0.Origin.Competition
open D0.Foundation.VerifiabilityNecessity D0.Foundation.EndogenousActionQuantum
open D0.Origin.OneReader MeasureTheory Filter

variable {Ω R : Type} [MeasurableSpace Ω] [MeasurableSpace R] {μ : Measure Ω}
  {ν : Measure R} {draw : R → List Bool}
  {z : Zone} {H : HistoryBook μ z} {P : VerificationProtocol} {D E : ProspectiveDynamics}
  {x : Run D Ω} {y : Run E Ω} {Y Z : Ω → Ω} {p r k w : ℝ}
  {C : ℕ → ℕ → Prop} {W : ℕ → ℕ → ℝ}

def resolves (C : ℕ → ℕ → Prop) (W : ℕ → ℕ → ℝ) :=
  ∀ m : ℕ, ∃ d L, m < d ∧ 0 < L ∧ C d L ∧ (m:ℝ)*(1+W d L) < L

theorem clock_scale (enough : resolves C W) : dilutes C W := by
  intro m
  obtain ⟨d,L,big,pos,mem,small⟩ := enough m
  exact ⟨d,L,by omega,pos,mem,small.trans_le
    (Nat.cast_le.mpr (blocks (by omega : 0 < d) pos))⟩

variable [IsProbabilityMeasure ν] [IsProbabilityMeasure μ]

theorem joint_cost (h : Scale p r k) (V : VerificationContract P) (one : Instrument x H Y)
    {d L j : ℕ} (inside : j < d) (hi : 0 < L) (ok : test x H P ν draw d L w)
    {u v : Orders (width d j) z} (eq : arriving (width d j) z u = arriving (width d j) z v) :
    (d*steps L:ℕ)*((∫ y, starting x y ∂μ)-k) +
      (L:ℝ)*|H.value (width d j) u - H.value (width d j) v| ≤ 79/10 + w + 2*((j:ℝ)+1) := by
  linarith [(loss h V one (by omega) hi ok).2.2,cost_of_imbalance h H inside hi eq]

theorem fair (h : Scale p r k) (V : VerificationContract P) (one : Instrument x H Y)
    (nn : ∀ d L, 0 ≤ W d L) (small : resolves C W) (live : passes x H P ν draw C W) :
    H.Fair := by
  have eqRate := (equality h V one nn (clock_scale small) live).2
  intro n u v eq
  by_contra differ
  let A := |H.value (n+2) u-H.value (n+2) v|
  let F := 79/10+2*((↑(n+2:ℕ):ℝ)+1)
  have pos : 0 < A := abs_pos.mpr (sub_ne_zero.mpr differ)
  have large : 1 ≤ F := by unfold F; linarith [Nat.cast_nonneg (α:=ℝ) (n+2)]
  obtain ⟨j,above⟩ := exists_nat_gt (F/A)
  let m := j+(n+2)
  obtain ⟨d,L,hi,hl,mem,fee⟩ := small m
  have inside : n+2 < d := by unfold m at hi; omega
  have shape : width d (n+2) = n+2 := if_neg (by omega)
  have pair (i : ℕ) (e : width d (n+2) = i) (s t : Orders i z)
      (last : arriving i z s = arriving i z t) :
      (L:ℝ)*|H.value i s - H.value i t| ≤ F+W d L := by
    subst i
    have total := joint_cost h V one inside hl (live _ _ (by omega) hl mem) last
    rw [eqRate,sub_self,mul_zero,zero_add] at total
    unfold F
    linarith
  have tooMuch : F < (m:ℝ)*A := (div_lt_iff₀ pos).mp (above.trans_le
    (Nat.cast_le.mpr (show j ≤ m by unfold m; omega)))
  have tax := nn d L
  have larger := mul_lt_mul_of_pos_right tooMuch (show 0 < 1+W d L by linarith)
  have limit := mul_lt_mul_of_pos_right fee pos
  have high : (L:ℝ)*A ≤ F+W d L := pair _ shape u v eq
  linarith [mul_le_mul_of_nonneg_right large tax]

/-- Two net budgets, one record. A second rate test is enough because
the word itself is read by both instruments. -/
theorem continuation (h : Scale p r k) (V : VerificationContract P)
    (one : Instrument x H Y) (nn : ∀ d L, 0 ≤ W d L) (small : resolves C W)
    (live : passes x H P ν draw C W) (two : Instrument y H Z)
    {C' : ℕ → ℕ → Prop} {W' : ℕ → ℕ → ℝ} (nn' : ∀ d L, 0 ≤ W' d L)
    (scale : dilutes C' W') (other : passes y H P ν draw C' W')
    (active : 0 < μ.real ((H.frame 0).atZone z)) :
    Scope.efficient x μ Y ∧ Scope.efficient y μ Z ∧
    (∀ᵐ a ∂μ, a ∈ (H.frame 0).atZone z → Sequence.history one two p r k a) ∧
    (∃ a, a ∈ (H.frame 0).atZone z ∧ Sequence.history one two p r k a) := by
  have a := optimal h V one nn (clock_scale small) live
  have b := optimal h V two nn' scale other
  exact ⟨a.2.1,b.2.1,Sequence.by_accounts h one two (fair h V one nn small live)
    a.1 b.1 active⟩

#print axioms D0.Origin.Debit.clock_scale
#print axioms D0.Origin.Debit.joint_cost
#print axioms D0.Origin.Debit.fair
#print axioms D0.Origin.Debit.continuation
end D0.Origin.Debit
