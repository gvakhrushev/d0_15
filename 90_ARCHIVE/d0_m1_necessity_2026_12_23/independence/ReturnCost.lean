import Orbit

/-!
Only a *fixed* list with a consistent cyclic format can disappear
from a paid edge. The wrong initial formats still occur once each,
even if their full fixed representatives move to different wires.
-/
namespace D0.Independent.CommonCode
open D0.Independent.Fold
noncomputable section
open scoped Classical
variable {I D : Type} [Fintype I] [Fintype D] [DecidableEq I]

structure Setup (I D : Type) where
  first : Word I → Word D
  slot : I → D
  shift : Equiv.Perm I
  connected : ∀ b : Word I, (∀ i, tag (b i) = tag (b (shift i))) →
    shape b = fun i => shape (first b) (slot i)

namespace Setup
variable (c : Setup I D)

structure Circuit (p : Equiv.Perm (Word I)) : Prop where
  unchanged : ∀ b i, tag (p b i) = tag (b (c.shift i))
  errors : ∀ x, ¬valid x → ∃! b, p b = b ∧ c.first b = x

def fixed (p : Equiv.Perm (Word I)) := Finset.univ.filter fun b => p b = b

omit [Fintype I] [Fintype D] [DecidableEq I] in
theorem stored {p : Equiv.Perm (Word I)} (h : c.Circuit p) (b : Word I)
    (e : p b = b) : shape b = fun i => shape (c.first b) (c.slot i) := by
  exact c.connected b fun i => (congrArg (fun x : Word I => tag (x i)) e).symm.trans
    (h.unchanged b i)

omit [Fintype I] [Fintype D] [DecidableEq I] in
theorem backward {p q : Equiv.Perm (Word I)} (h : c.Circuit p) (k : c.Circuit q)
    (b : Word I) : shape (p.symm b) = shape (q.symm b) := by
  funext i
  have u := h.unchanged (p.symm b) (c.shift.symm i)
  have v := k.unchanged (q.symm b) (c.shift.symm i)
  simp only [Equiv.apply_symm_apply] at u v
  exact u.symm.trans v

theorem formats {p : Equiv.Perm (Word I)} (h : c.Circuit p) (j : Fee I) :
    ∑ b ∈ fixed p, rate j (shape b) =
    (fixed p).card * rate j (complete I) +
      ∑ x ∈ invalid D, (rate j (fun i => shape x (c.slot i)) - rate j (complete I)) := by
  let f := fun b => rate j (shape b) - rate j (complete I)
  have r : (∑ b ∈ fixed p, f b) =
      ∑ b ∈ (fixed p).filter (fun b => ¬valid (c.first b)), f b := by
    symm
    refine Finset.sum_subset (Finset.filter_subset _ _) ?_
    intro b hb nh
    have good : valid (c.first b) := by simpa [hb] using nh
    have e : shape b = complete I := by
      rw [c.stored h b (Finset.mem_filter.mp hb).2]
      funext i
      simp [shape,tag,complete,good (c.slot i)]
    simp [f,e]
  have s : (∑ b ∈ (fixed p).filter (fun b => ¬valid (c.first b)), f b) =
      ∑ x ∈ invalid D, (rate j (fun i => shape x (c.slot i)) - rate j (complete I)) := by
    refine Finset.sum_bij (fun b _ => c.first b) ?_ ?_ ?_ ?_
    · intro b hb
      exact Finset.mem_filter.mpr ⟨Finset.mem_univ _,(Finset.mem_filter.mp hb).2⟩
    · intro a ha b hb eq
      have u := Finset.mem_filter.mp ha
      exact (h.errors _ u.2).unique ⟨(Finset.mem_filter.mp u.1).2,rfl⟩
        ⟨(Finset.mem_filter.mp (Finset.mem_filter.mp hb).1).2,eq.symm⟩
    · intro x hx
      have he := (Finset.mem_filter.mp hx).2
      obtain ⟨b,⟨hp,hb⟩,_⟩ := h.errors x he
      exact ⟨b,by simp [fixed,hp,hb,he],hb⟩
    · intro b hb
      unfold f
      rw [c.stored h b (Finset.mem_filter.mp (Finset.mem_filter.mp hb).1).2]
  rw [← s,← r]
  simp only [f,Finset.sum_sub_distrib,Finset.sum_const,nsmul_eq_mul]
  ring
theorem baseline (p q : Equiv.Perm (Word I)) (w : ∀ b, shape (p b) = shape (q b))
    (j : Fee I) : interior p j + ∑ b ∈ fixed p, rate j (shape b) =
    interior q j + ∑ b ∈ fixed q, rate j (shape b) := by
  simp only [price,fixed,Finset.sum_filter,← Finset.sum_add_distrib]
  exact Finset.sum_congr rfl fun b _ => compare j (w b)

theorem front {p q : Equiv.Perm (Word I)} (h : c.Circuit p) (k : c.Circuit q)
    (j : Fee I) : interior q j - interior p j =
    -(rate j (complete I)) * ((fixed q).card - ((fixed p).card : ℝ)) := by
  have E := baseline p q (fun b =>
    funext fun i => (h.unchanged b i).trans (k.unchanged b i).symm) j
  rw [c.formats h,c.formats k] at E
  linarith only [E]

theorem back {p q : Equiv.Perm (Word I)} (h : c.Circuit p) (k : c.Circuit q)
    (j : Fee I) : interior q.symm j - interior p.symm j =
    -(rate j (complete I)) * ((fixed q).card - ((fixed p).card : ℝ)) := by
  have eq : ∀ r : Equiv.Perm (Word I), fixed r.symm = fixed r := by
    intro r
    ext b
    simp only [fixed,Finset.mem_filter,Finset.mem_univ,true_and,Equiv.symm_apply_eq]
    exact eq_comm
  have E := baseline _ _ (c.backward h k) j
  rw [eq p,eq q,c.formats h,c.formats k] at E
  linarith only [E]

end Setup
end
end D0.Independent.CommonCode
