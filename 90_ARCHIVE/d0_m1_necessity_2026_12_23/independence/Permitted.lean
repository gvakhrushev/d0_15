import BorrowFinish

/-! A refusal is allowed. A positive certificate must have no false
source among any fillings of the old, fully occupied registers.
The hidden versions need not have equal probabilities. -/
namespace D0.Independent
open scoped Classical BigOperators
noncomputable section

structure Batch (W : Type) where
  R : Type
  [finite : Fintype R]
  S : Type
  initial : S
  prob : R → ℝ
  pos : ∀ r, 0 ≤ prob r
  unit : ∑ r, prob r = 1
  run : R → S → Equiv.Perm W
  clear : R → Prop
  fixed : ∀ r, clear r → ∀ s t x, run r s x = run r t x
  moves : ∀ r, ¬ clear r → ∀ s x, ∃ t, run r s x ≠ run r t x

attribute [instance] Batch.finite

namespace Batch
variable {W : Type} (A B : Batch W)

def chance := ∑ r, if A.clear r then A.prob r else 0

def certifies (x : W) (f : A.R → W → ℝ) :=
  (∀ r w, 0 ≤ f r w ∧ f r w ≤ 1) ∧
  ∀ r s z, z ≠ x → f r (A.run r s z) = 0

/-- At a failed public choice every possible outcome at x occurs
for a genuinely different old record. It may have a different version. -/
theorem other (r : A.R) (h : ¬ A.clear r) (s : A.S) (x : W) :
    ∃ (t : A.S) (z : W), z ≠ x ∧ A.run r t z = A.run r s x := by
  obtain ⟨t,q⟩ := A.moves r h s x
  let z := (A.run r t).symm (A.run r s x)
  have e : A.run r t z = A.run r s x := (A.run r t).apply_symm_apply _
  exact ⟨t,z,by intro k; rw [k] at e; exact q e.symm,e⟩

def rate (x : W) (f : A.R → W → ℝ) (s : A.R → A.S) :=
  ∑ r, A.prob r * f r (A.run r (s r) x)

theorem upper {x : W} {f : A.R → W → ℝ} (p : A.certifies x f) (s : A.R → A.S) :
    A.rate x f s ≤ A.chance := by
  apply Finset.sum_le_sum
  intro r _
  by_cases c : A.clear r
  · rw [if_pos c]
    exact mul_le_of_le_one_right (A.pos r) (p.1 r _).2
  obtain ⟨t,z,k,d⟩ := A.other r c (s r) x
  rw [if_neg c,← d,p.2 r t z k,mul_zero]

def check (x : W) (r : A.R) (w : W) : ℝ :=
  if A.clear r ∧ A.run r A.initial x = w then 1 else 0

theorem honest (x : W) : A.certifies x (A.check x) := by
  constructor
  · intro r w
    unfold check
    split <;> norm_num
  intro r s z e
  refine if_neg fun h => e ((A.run r s).injective ?_)
  exact h.2.symm.trans (A.fixed r h.1 _ _ _)

theorem attain (x : W) (s : A.R → A.S) : A.rate x (A.check x) s = A.chance := by
  refine Finset.sum_congr rfl fun r _ => ?_
  by_cases c : A.clear r
  · simp [check,c,A.fixed r c A.initial (s r) x]
  simp [check,c]

def join : Batch W where
  R := A.R × B.R
  S := A.S × B.S
  initial := (A.initial,B.initial)
  prob r := A.prob r.1 * B.prob r.2
  pos _ := mul_nonneg (A.pos _) (B.pos _)
  unit := by
    rw [Fintype.sum_prod_type]
    simp_rw [← Finset.mul_sum,B.unit,mul_one,A.unit]
  run r s := (A.run r.1 s.1).trans (B.run r.2 s.2)
  clear r := A.clear r.1 ∧ B.clear r.2
  fixed r h s t x := by
    simp only [Equiv.trans_apply,A.fixed r.1 h.1 s.1 t.1 x]
    exact B.fixed r.2 h.2 _ _ _
  moves r h s x := by
    by_cases a : A.clear r.1
    · obtain ⟨t,d⟩ := B.moves r.2 (fun p => h ⟨a,p⟩) s.2 (A.run r.1 s.1 x)
      exact ⟨(s.1,t),d⟩
    obtain ⟨t,d⟩ := A.moves r.1 a s.1 x
    exact ⟨(t,s.2),(B.run r.2 s.2).injective.ne d⟩

theorem multiply : (A.join B).chance = A.chance*B.chance := by
  change (∑ r : A.R × B.R, if (A.join B).clear r then (A.join B).prob r
      else 0) = A.chance * B.chance
  rw [Fintype.sum_prod_type]
  unfold chance
  rw [Finset.sum_mul]
  refine Finset.sum_congr rfl fun a _ => ?_
  rw [Finset.mul_sum]
  refine Finset.sum_congr rfl fun b _ => ?_
  by_cases h : A.clear a <;> by_cases k : B.clear b <;> simp [join,h,k]

/-- Access to all public choices permits changing the codebook
before entering the cut and after leaving it. -/
def change {V : Type} (i : A.R → V ≃ W) (o : A.R → W ≃ V) : Batch V where
  R := A.R
  S := A.S
  initial := A.initial
  prob := A.prob
  pos := A.pos
  unit := A.unit
  run r s := ((i r).trans (A.run r s)).trans (o r)
  clear := A.clear
  fixed r h s t x := congrArg (o r) (A.fixed r h s t _)
  moves r h s x := by
    obtain ⟨t,d⟩ := A.moves r h s (i r x)
    exact ⟨t,(o r).injective.ne d⟩

theorem unchanged {V : Type} (i : A.R → V ≃ W) (o : A.R → W ≃ V) :
    (A.change i o).chance = A.chance := rfl

end Batch
end
end D0.Independent
