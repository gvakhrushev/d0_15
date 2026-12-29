import GRFinish

/- What the *type* of the conditional consumer does and does not enforce.
   This is a negative control. It must NOT be advertised as a physical realization.
   The scientific contract explicitly prohibits putting the desired equation into
   admission. Here this is done on purpose to test the formal boundary. -/
open Filter Topology D0.GRFinish
namespace D0Audit
noncomputable section

def accept : Reading := ⟨1, ∅, ∅, ∅⟩
def reject : Reading := ⟨1, {0}, ∅, ∅⟩

theorem accept_bound : accept.bound := by simp [Reading.bound, accept]
theorem reject_bound : ¬ reject.bound := by simp [Reading.bound, reject]

def meter (z : ℝ →L[ℝ] ℝ) : Stage where
  V := ℝ
  W := ℝ
  paid := z
  source := z
  gain := 1
  project := ContinuousLinearMap.id ℝ ℝ
  lift := ContinuousLinearMap.id ℝ ℝ

variable {A : Type} (P : A → Prop) [DecidablePred P]

def indicator (a : A) : ℝ →L[ℝ] ℝ :=
  if P a then 0 else ContinuousLinearMap.id ℝ ℝ

def synthetic : Family where
  Tape := A
  Field := A
  issued := P
  liftCandidate := fun _ => True
  tends := Eq
  curved := fun _ => True
  equation := fun x _ => P x
  extraCopies := fun _ _ => 0
  question := fun t _ _ _ _ => if P t then accept else reject
  stage := fun t _ => meter (indicator P t)

theorem test_iff (t : A) : (synthetic P).tests t Reading.bound ↔ P t := by
  constructor
  · intro h
    have e := h 0 0 0 false
    change Reading.bound (if P t then accept else reject) at e
    by_contra no
    rw [if_neg no] at e
    exact reject_bound e
  · intro h _ _ _ _
    change Reading.bound (if P t then accept else reject)
    rw [if_pos h]
    exact accept_bound

theorem solves_iff (x : A) : (synthetic P).solves x ↔ P x :=
  ⟨fun h => h 0, fun h _ => h⟩

theorem toy_admission : (synthetic P).Admission := by
  constructor
  · intro t h
    exact ((synthetic P).capacity t).mpr ((test_iff P t).mpr h)
  · intro t _ h
    exact (test_iff P t).mp (((synthetic P).capacity t).mp h)

theorem toy_work : (synthetic P).Work := by
  constructor
  · intro _ _
    exact zero_lt_one
  · intro _ _ _
    rfl
  · intro t
    have e : (meter (indicator P t)).normalized = (meter (indicator P t)).pull := by
      change (1:ℝ)⁻¹ • (indicator P t) = (indicator P t).comp (ContinuousLinearMap.id ℝ ℝ)
      rw [inv_one, one_smul]
      rfl
    unfold Family.small
    change Tendsto (fun _ : ℕ => (1 + ‖(meter (indicator P t)).lift‖) *
      ‖(meter (indicator P t)).normalized - (meter (indicator P t)).pull‖) atTop (𝓝 0)
    simpa only [e, sub_self, norm_zero, mul_zero] using
      (tendsto_const_nhds (x := (0:ℝ)) (f := (atTop : Filter ℕ)))

theorem toy_limits (yes : ∃ x, P x) (no : ∃ x, ¬ P x) : (synthetic P).Limits := by
  obtain ⟨a, ha⟩ := yes
  obtain ⟨b, hb⟩ := no
  constructor
  · exact ⟨a, trivial, (solves_iff P a).mpr ha⟩
  · exact ⟨b,b,rfl, fun h => hb ((solves_iff P b).mp h)⟩
  · intro t ht
    have p := (test_iff P t).mp ht
    unfold Family.small
    change Tendsto (fun _ : ℕ => (1 + ‖ContinuousLinearMap.id ℝ ℝ‖) *
      ‖(indicator P t).comp (ContinuousLinearMap.id ℝ ℝ)‖) atTop (𝓝 0)
    simp [indicator,p]
  · intro t x ht h
    change t = x at ht
    subst x
    apply (solves_iff P t).mpr
    by_contra hp
    change Tendsto (fun _ : ℕ => ‖indicator P t‖) atTop (𝓝 0) at h
    have zero : ‖indicator P t‖ = 0 := tendsto_nhds_unique tendsto_const_nhds h
    have bad := congrArg (fun f : ℝ →L[ℝ] ℝ => f 1) (norm_eq_zero.mp zero)
    simp [indicator, hp] at bad
  · intro x hx
    exact ⟨x, trivial, rfl, (test_iff P x).mpr ((solves_iff P x).mp hx)⟩

theorem arbitrary_decidable_predicate (yes : ∃ x, P x) (no : ∃ x, ¬ P x) :
    (synthetic P).Conclusion ∧ (∀ x : A, (synthetic P).solves x ↔ P x) :=
  ⟨(synthetic P).sameFamily (toy_limits P yes no) (toy_admission P) (toy_work P), solves_iff P⟩

#print axioms arbitrary_decidable_predicate
end
end D0Audit
