import Visits

/-!
All overlaps count. At depth d we can tell from the issued word
whether the last l named edges and their starting zone match a
specified context. The next question is chosen before edge d+1.
-/
noncomputable section
namespace D0.Origin.Sequence
open D0.ScenePrice D0.Bias D0.Stationary
open scoped Classical

variable {s z : Zone} {l d : ℕ}

def mark (z : Zone) (e : Orders 1 z) : Item 1 := ⟨z,e⟩

def matchesEnd (s z : Zone) : (l : ℕ) → Orders l z → (d : ℕ) → Orders d s → Prop
  | 0, _, d,u => arriving d s u = z
  | _+1, _, 0,_ => False
  | l+1,w,d+1,u =>
      let a := stripLast l z w
      let b := stripLast d s u
      matchesEnd s z l a.1 d b.1 ∧
        mark (arriving d s b.1) b.2 = mark (arriving l z a.1) a.2

def inspect (s z : Zone) (w : Orders l z) (e : Orders 1 (arriving l z w)) : Plan s where
  choose := matchesEnd s z l w
  ask := fun d u f => mark (arriving d s u) f = mark (arriving l z w) e

theorem last_step (w : Orders l z) (e : Orders 1 (arriving l z w))
    (u : Orders d s) (f : Orders 1 (arriving d s u)) :
    matchesEnd s z (l+1) (attach l z w e) (d+1) (attach d s u f) ↔
    (inspect s z w e).choose d u ∧ (inspect s z w e).ask d u f := by
  rw [matchesEnd,peel,peel]
  rfl

theorem location (w : Orders l z) (u : Orders d s) (yes : matchesEnd s z l w d u) :
    arriving d s u = arriving l z w := by
  cases l with
  | zero => exact yes
  | succ l =>
    cases d with
    | zero => exact False.elim yes
    | succ d =>
      rw [← restore l z w,← restore d s u,last_step] at yes
      rw [← restore l z w,← restore d s u,complete,complete]
      exact congrArg (fun i : Item 1 => arriving 1 i.1 i.2) yes.2

theorem singleton (r : ℝ) (x y : Zone) (e : Orders 1 y) (eq : x = y) :
    (∑ f, weight r 1 x f * (if mark x f = mark y e then (1:ℝ) else 0)) = weight r 1 y e := by
  subst x
  have id (f : Orders 1 y) : mark y f = mark y e ↔ f = e :=
    ⟨fun a => eq_of_heq (Sigma.mk.inj a).2,congrArg _⟩
  simp only [id,mul_ite,mul_one,mul_zero,Finset.sum_ite_eq',Finset.mem_univ,if_true]

def seen (s z : Zone) (w : Orders l z) : Process s :=
  readSum (fun d u _ => if matchesEnd s z l w d u then 1 else 0)

theorem factorization (r : ℝ) (s : Zone) (w : Orders l z) (e : Orders 1 (arriving l z w)) :
    ∀ (d : ℕ) (u : Orders d s), (inspect s z w e).forecast r d u =
      weight r 1 (arriving l z w) e * seen s z w d u := by
  apply chain
  · simp [Plan.forecast,seen,readSum]
  intro d u f ih
  unfold Plan.forecast seen at *
  rw [push,push]
  change _ + (if matchesEnd s z l w d u then _ else _) = _
  by_cases yes : matchesEnd s z l w d u
  · rw [if_pos yes,if_pos yes]
    have same : (inspect s z w e).expect r d u = weight r 1 (arriving l z w) e := by
      refine Eq.trans ?_ (singleton r _ _ e (location w u yes))
      unfold Plan.expect
      refine Finset.sum_congr rfl (fun i _ => ?_)
      simp [Plan.out,inspect]
    rw [same,ih]
    ring
  · rw [if_neg yes,if_neg yes,add_zero,add_zero,ih]

theorem adjacent_counts (s : Zone) (w : Orders l z) (e : Orders 1 (arriving l z w)) :
    ∀ (d : ℕ) (u : Orders d s), (inspect s z w e).actual d u =
      seen s z (attach l z w e) d u +
        (if matchesEnd s z (l+1) (attach l z w e) d u then (1:ℝ) else 0) := by
  apply chain
  · simp [Plan.actual,seen,readSum,matchesEnd]
  intro d u f ih
  unfold Plan.actual seen at *
  rw [push,push,ih,last_step]
  unfold Plan.out
  split_ifs <;> first | rfl | tauto

#print axioms D0.Origin.Sequence.last_step
#print axioms D0.Origin.Sequence.location
#print axioms D0.Origin.Sequence.singleton
#print axioms D0.Origin.Sequence.factorization
#print axioms D0.Origin.Sequence.adjacent_counts
end D0.Origin.Sequence
