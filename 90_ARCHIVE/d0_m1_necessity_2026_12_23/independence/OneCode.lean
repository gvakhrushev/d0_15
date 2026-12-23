import CodedBill

/-!
A second, short implementation tests the actual net loss for invariance
under each elementary relabelling. It needs no time average. Requiring
only the same open answers in these comparisons would not suffice.
-/
namespace D0.Independent.CommonCode
open D0.Independent.Fold
noncomputable section
open scoped Classical
variable {I D R : Type} [DecidableEq I]

def sameCheck (d : Equiv.Perm (Word I) → ℝ) : Prop :=
  ∀ g ∈ wires I, (∀ k r, d (g * plain k r) = d g) ∧
    (∀ k r, d (g * row k r) = d g)

theorem local_to_global (d : Equiv.Perm (Word I) → ℝ) (hold : sameCheck d) :
    ∀ t ∈ wires I, d t = d 1 := by
  have h : ∀ u ∈ wires I, ∀ g ∈ wires I, d (g*u) = d g := by
    intro u hu
    induction hu using Subgroup.closure_induction with
    | mem a ha =>
      intro g hg
      rcases ha with ⟨k,r,rfl⟩|⟨k,r,rfl⟩
      · exact (hold g hg).1 k r
      · exact (hold g hg).2 k r
    | one => simp
    | mul a b ha _ ia ib =>
      intro g hg
      rw [← mul_assoc,ib _ ((wires I).mul_mem hg ha),ia _ hg]
    | inv a ha ia =>
      intro g hg
      have q := ia (g*a⁻¹) ((wires I).mul_mem hg ((wires I).inv_mem ha))
      simpa using q.symm
  intro t ht
  simpa using h t ht 1 (wires I).one_mem

variable [Fintype I] [Fintype R]

def once (p : Equiv.Perm (Word I)) (dir : R → Bool) (j : R → Fee I)
    (g : Equiv.Perm (Word I)) :=
  ∑ r, ∑ b, if g (edge p (dir r) b) = g b then (0:ℝ) else j r (g (edge p (dir r) b)) (g b)

def difference (p q : Equiv.Perm (Word I)) (dir : R → Bool) (j : R → Fee I)
    (g : Equiv.Perm (Word I)) := once q dir j g - once p dir j g

theorem aggregate (p : Equiv.Perm (Word I)) (dir : R → Bool) (j : R → Fee I) :
    ∑ g : wires I, once p dir j g.val = ∑ r, interior (edge p (dir r)) (j r) := by
  unfold once interior
  rw [Finset.sum_comm]

theorem identity (c : Setup I D) [Fintype D] {p q : Equiv.Perm (Word I)}
    (h : c.Circuit p) (k : c.Circuit q) (dir : R → Bool) (j : R → Fee I) :
    (∑ g : wires I, difference p q dir j g.val) =
      -total j * ((Setup.fixed q).card - ((Setup.fixed p).card:ℝ)) := by
  simp only [difference,Finset.sum_sub_distrib,aggregate]
  have v := measured c h k (fun _ : Empty => true) dir (fun _ => fun _ _ => 0) j
  simpa [bill] using v

theorem iff_test (c : Setup I D) [Fintype D] {p q : Equiv.Perm (Word I)}
    (h : c.Circuit p) (k : c.Circuit q) (dir : R → Bool) (j : R → Fee I) :
    sameCheck (difference p q dir j) ↔ ∀ g ∈ wires I, difference p q dir j g =
      -total j * ((Setup.fixed q).card - ((Setup.fixed p).card:ℝ)) / Fintype.card (wires I) := by
  constructor
  · intro check g hg
    rw [← identity c h k dir j,local_to_global _ check g hg]
    have sums : ∀ t : wires I, difference p q dir j t.val = difference p q dir j 1 :=
      fun t => local_to_global _ check t.val t.property
    rw [eq_div_iff (by positivity)]
    simp only [sums,Finset.sum_const,Finset.card_univ,nsmul_eq_mul,mul_comm]
  intro atAll g hg
  constructor
  · intro k r
    rw [atAll _ ((wires I).mul_mem hg (singles k r)),atAll g hg]
  intro k r
  rw [atAll _ ((wires I).mul_mem hg (rows k r)),atAll g hg]

end
end D0.Independent.CommonCode
