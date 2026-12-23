import NewLight

/-! One nonzero continuation of a signed old input. Its coefficients and
phases may be unknown. No action using a false history as the origin of
this preparation is allowed. The old and new delay rows have disjoint
physical dates. -/
namespace D0.Independent.Paths
open Finset
noncomputable section

variable {I X E : Type} [NormedAddCommGroup E] [NormedSpace ℝ E]

namespace Tree
variable (f : X → E) (t : Tree X)

def wait : Tree X → ℝ
  | leaf _ => 0
  | node c l r => wait l + wait r + c.a^2 * ‖c.a • top f r - c.b • top f l‖^2

theorem positive_wait : 0 ≤ t.wait f := by
  induction t with
  | leaf x => exact le_rfl
  | node _ _ _ l r => rw [wait]; positivity

theorem same_zero : t.wait f = 0 ↔ t.light f = 0 := by
  induction t with
  | leaf _ => exact Iff.rfl
  | node c l r a b =>
    have test (t : Tree X) := t.positive_wait f
    have see (t : Tree X) := t.positive_light f
    rw [wait,light,
      add_eq_zero_iff_of_nonneg (add_nonneg (test l) (test r)) (by positivity),
      add_eq_zero_iff_of_nonneg (add_nonneg (see l) (see r)) (by positivity),
      add_eq_zero_iff_of_nonneg (test l) (test r),add_eq_zero_iff_of_nonneg (see l) (see r),a,b]
    simp [c.left.ne',c.right.ne']

end Tree

/-- The terminal permutation includes both passes and the actual g. -/
structure Dated (I X : Type) where
  step : Equiv.Perm (I × X)
  tree : I → Tree X
  weight : I → X → ℝ
  birth : ∀ i, (tree i).fromRoot (weight i) 1
  live : ∀ i x, weight i x ≠ 0
  listed : ∀ i (p : X → Prop), (tree i).all p → ∀ x, p x

namespace Dated
variable (r : Dated I X)

def stable (i : I) := ∀ x, (r.step (i,x)).1 = i

def origin (i : I) (f : I → X → E) :=
  ∀ j y, f j y ≠ 0 → (r.step.symm (j,y)).1 = i

def old (i : I) (f : I → X → E) :=
  r.origin i f ∧ (∃ j y, f j y ≠ 0) ∧ ∀ j, (r.tree j).wait (f j) = 0

theorem entire {j : I} {f : X → E} (null : (r.tree j).wait f = 0)
    (some : ∃ y, f y ≠ 0) : ∀ y, f y ≠ 0 := by
  let u := (r.tree j).top f
  have eq := r.listed j _ ((r.tree j).zero_light f (r.birth j)
    (((r.tree j).same_zero f).mp null) (one_smul ℝ u).symm)
  obtain ⟨x,h⟩ := some
  have nz : u ≠ 0 := by
    intro k
    exact h ((eq x).trans (by rw [k,smul_zero]))
  exact fun y => (eq y).symm ▸ smul_ne_zero (r.live j y) nz

variable [Finite X]

/-- A whole output group at one old name uses up every available
completion of its source name. A single known transition identifies it. -/
theorem holds {i : I} {f : I → X → E} (idle : ∃ x, (r.step (i,x)).1 = i)
    (q : r.old i f) : r.stable i := by
  obtain ⟨tag,⟨j,y,yes⟩,off⟩ := q
  have eq (x : X) := tag j x (r.entire (off j) ⟨y,yes⟩ x)
  let δ (x : X) := (r.step.symm (j,x)).2
  have step (x) : r.step (i,δ x) = (j,x) := by
    have same : (i,δ x) = r.step.symm (j,x) := Prod.ext (eq x).symm rfl
    rw [same,Equiv.apply_symm_apply]
  have inj : Function.Injective δ := by
    intro x w e
    have link := step x
    rw [e,step] at link
    exact (congrArg Prod.snd link).symm
  have label (x) : (r.step (i,x)).1 = j := by
    obtain ⟨w,rfl⟩ := Finite.surjective_of_injective inj x
    exact congrArg Prod.fst (step w)
  obtain ⟨z,h⟩ := idle
  exact fun x => (label x).trans ((label z).symm.trans h)

theorem back {i : I} (ok : r.stable i) (x : X) : (r.step.symm (i,x)).1 = i := by
  let δ (y : X) := (r.step (i,y)).2
  have link (y) : (i,δ y) = r.step (i,y) := Prod.ext (ok y).symm rfl
  have inj : Function.Injective δ := by
    intro y z eq
    exact congrArg Prod.snd (r.step.injective
      ((link y).symm.trans ((congrArg (fun t => (i,t)) eq).trans (link z))))
  obtain ⟨y,rfl⟩ := Finite.surjective_of_injective inj x
  rw [link,Equiv.symm_apply_apply]

theorem possible (i : I) (idle : ∃ x, (r.step (i,x)).1 = i) :
    (∃ f : I → X → ℝ, r.old i f) ↔ r.stable i := by
  classical
  refine ⟨fun ⟨_,h⟩ => r.holds idle h, fun ok => ?_⟩
  let f (j : I) (x : X) := if j = i then r.weight j x else 0
  obtain ⟨z,_⟩ := idle
  refine ⟨f,?_,⟨i,z,by simpa [f] using r.live i z⟩,?_⟩
  · intro j y nz
    by_cases e : j = i
    · exact e ▸ r.back ok y
    simp [f,e] at nz
  intro j
  apply ((r.tree j).same_zero _).mpr
  apply ((r.tree j).unlit _ (if j = i then (1 : ℝ) else 0) (r.birth j)
    ((r.tree j).every _ ?_)).1
  intro x
  split_ifs with h <;> simp [f,h]

end Dated
end
end D0.Independent.Paths
