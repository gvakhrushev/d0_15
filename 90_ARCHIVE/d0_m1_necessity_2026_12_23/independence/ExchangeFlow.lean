import DetailFlow

/-! One ordinary, unmarked, positive old preparation suffices at the
new release. Arbitrary correlations between the two lists and the
entire old address are allowed. -/
namespace D0.Independent.Paths
noncomputable section
open Finset
variable {X I : Type}

namespace Tree
variable (t : Tree X) (u v : X → ℝ)

def all : Tree X → (X → Prop) → Prop
  | leaf x, p => p x
  | node _ l r, p => all l p ∧ all r p

theorem atLeast (z : ℝ) : 0 ≤ t.distance v z := by
  induction t generalizing z with
  | leaf x => exact sq_nonneg _
  | node _ _ _ a b => exact add_nonneg (a _) (b _)

theorem test (z : ℝ) (b : t.fromRoot u z) :
    t.distance v z = 0 ↔ t.all (fun x => v x = u x) := by
  induction t generalizing z with
  | leaf x => rw [distance,all,sq_eq_zero_iff,sub_eq_zero]; rw [show u x = z from b]
  | node c l r a d =>
    rw [distance,all,← a _ b.1,← d _ b.2]
    exact add_eq_zero_iff_of_nonneg (l.atLeast v _) (r.atLeast v _)

theorem read (b : t.fromRoot u 1) (h : ∀ x, 0 ≤ v x) (m : t.total v = 1) :
    t.loss v = 0 ↔ t.all (fun x => v x = u x) := by
  obtain ⟨d,e,f⟩ := t.valid
  obtain ⟨a,c⟩ := t.weights v h m e f
  rw [← t.test u v 1 b]
  constructor
  · intro eq
    exact le_antisymm (nonpos_of_mul_nonpos_right (a.trans_eq eq) (by positivity)) (t.atLeast v _)
  exact fun eq => le_antisymm (c.trans_eq eq) (t.nonneg v)

end Tree

structure Release (I X : Type) where
  t : I → Tree X
  entry : I → X → ℝ
  swap : I → Equiv.Perm X
  born : ∀ i, (t i).fromRoot (entry i) 1
  paid : ∀ i x, 0 ≤ entry i x
  full : ∀ i, (t i).total (entry i ∘ swap i) = 1
  listed : ∀ i (f : X → Prop), (t i).all f → ∀ x, f x

namespace Release
variable [Fintype I] (r : Release I X)

def signal (m : I → ℝ) := ∑ i, m i * (r.t i).loss (r.entry i ∘ r.swap i)

theorem one (m : I → ℝ) (pos : ∀ i, 0 < m i) :
    r.signal m = 0 ↔ ∀ i, r.entry i ∘ r.swap i = r.entry i := by
  have q (i : I) : 0 ≤ m i * (r.t i).loss (r.entry i ∘ r.swap i) :=
    mul_nonneg (pos i).le ((r.t i).nonneg _)
  rw [signal,sum_eq_zero_iff_of_nonneg (fun i _ => q i)]
  have b (i : I) : (r.t i).loss (r.entry i ∘ r.swap i) = 0 ↔
      (r.t i).all (fun x => (r.entry i ∘ r.swap i) x = r.entry i x) :=
    (r.t i).read _ _ (r.born i) (fun _ => r.paid i _) (r.full i)
  constructor
  · intro u i
    exact funext (r.listed i _ ((b i).mp ((mul_eq_zero.mp
      (u i (mem_univ _))).resolve_left (pos i).ne')))
  intro u i _
  rw [u i]
  have d (t : Tree X) : t.all (fun x => r.entry i x = r.entry i x) := by
    induction t with
    | leaf _ => exact rfl
    | node _ _ _ a c => exact ⟨a,c⟩
  have w := (b i).mpr (by rw [u i]; exact d _)
  rw [u i] at w
  rw [w,mul_zero]

end Release
end
end D0.Independent.Paths
