import OneCode

/-! Socket labels may be fixed to the hardware. The cycles of two
settings need not be the same permutation in those coordinates.
Run an additional physical common socket permutation on both records. -/
namespace D0.Independent.CommonCode
open D0.Independent.Fold
noncomputable section
open scoped Classical
variable {I D R : Type}

def placed (u p : Equiv.Perm (Word I)) := u.symm.trans (p.trans u)

theorem conjugate (u p : Equiv.Perm (Word I)) (b : Word I) :
    placed u p (u b) = u (p b) := by simp [placed]

theorem inverse (u p : Equiv.Perm (Word I)) (b : Word I) :
    (placed u p).symm (u b) = u (p.symm b) := by simp [placed]

variable [Fintype I] [DecidableEq I]

theorem number (u p : Equiv.Perm (Word I)) :
    (Setup.fixed (placed u p)).card = (Setup.fixed p).card := by
  symm
  refine Finset.card_bij (fun b _ => u b) ?_ ?_ ?_
  · intro b hb
    simpa [Setup.fixed,conjugate] using hb
  · exact fun _ _ _ _ h => u.injective h
  intro b hb
  obtain ⟨x,rfl⟩ := u.surjective b
  exact ⟨x,by simpa [Setup.fixed,conjugate] using hb,rfl⟩

variable [Fintype R]

theorem on_wire (p u g : Equiv.Perm (Word I)) (dir : R → Bool) (j : R → Fee I) :
    once p dir j (g*u) = once (placed u p) dir j g := by
  unfold once
  refine Finset.sum_congr rfl fun r _ => Fintype.sum_equiv u _ _ ?_
  intro b
  cases dir r <;> simp [edge,conjugate,inverse]

def coupled (p : Equiv.Perm (Word I)) (H : Subgroup (Equiv.Perm (Word I)))
    (dir : R → Bool) (j : R → Fee I) :=
  ∑ u : H, ∑ g : wires I, once p dir j (g.val*u.val)

/-- Pair two *schedules*. H can be generated just by the rewirings
of the compared blocks. v aligns the second cycle with the first. -/
theorem matched [Fintype D] (p q : Equiv.Perm (Word I))
    (H : Subgroup (Equiv.Perm (Word I))) (v : H) (dir : R → Bool) (j : R → Fee I)
    (align : ∀ u : H, ∃ c : Setup I D,
      c.Circuit (placed u.val p) ∧ c.Circuit (placed (u*v).val q)) :
    coupled q H dir j - coupled p H dir j =
      Fintype.card H * (-total j * ((Setup.fixed q).card - ((Setup.fixed p).card:ℝ))) := by
  have r : coupled q H dir j =
      ∑ u : H, ∑ g : wires I, once q dir j (g.val*(u*v).val) := by
    symm
    exact Fintype.sum_equiv (Equiv.mulRight v) _ _ fun _ => rfl
  rw [r,coupled,← Finset.sum_sub_distrib]
  have a (u : H) :
      (∑ g : wires I, once q dir j (g.val*(u*v).val)) -
      (∑ g : wires I, once p dir j (g.val*u.val)) =
      -total j * ((Setup.fixed q).card - ((Setup.fixed p).card:ℝ)) := by
    obtain ⟨c,f,b⟩ := align u
    have e := identity c f b dir j
    rw [number,number] at e
    rw [← e,← Finset.sum_sub_distrib]
    refine Finset.sum_congr rfl fun g _ => ?_
    rw [on_wire q (u*v).val g.val,on_wire p u.val g.val]
    rfl
  simp only [a,Finset.sum_const,Finset.card_univ,nsmul_eq_mul]

end
end D0.Independent.CommonCode
