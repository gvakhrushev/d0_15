import GRFinish

/-!
One idle handover in the cyclic list, then one physical exchange on
each pair of the stationary holder. All words, including errors, are
retained. On the fixed lists a valid first word is now always the same.
-/
namespace D0.Independent.Fold
noncomputable section

abbrev Pair := Bool × Bool
abbrev Word (D : Type) := D → Pair
abbrev Tape (D L : Type) := Word D × Word D × L

def exchange (key x : Pair) : Pair := if key = (true,false) then x.swap else x

theorem involution (key x : Pair) : exchange key (exchange key x) = x := by
  unfold exchange
  split <;> simp

theorem length (key x : Pair) :
    (exchange key x).1.toNat + (exchange key x).2.toNat = x.1.toNat + x.2.toNat := by
  unfold exchange
  split <;> simp [Nat.add_comm]

variable {D L : Type}

def valid (x : Word D) := ∀ i, (x i).1 ≠ (x i).2
def blank (D : Type) : Word D := fun _ => (false,true)
def diagonal (x : Word D) : Word D := fun i => exchange (x i) (x i)

theorem constant (x : Word D) (h : valid x) : diagonal x = blank D := by
  funext i
  have p := h i
  unfold diagonal blank
  cases e : x i with
  | mk a b => cases a <;> cases b <;> simp_all [exchange]

def change (b : Tape D L) : Tape D L :=
  (fun i => exchange (b.2.1 i) (b.1 i), b.2)

theorem restore (b : Tape D L) : change (change b) = b := by
  simp [change, involution]

def encode (D L : Type) : Equiv.Perm (Tape D L) :=
  ⟨change,change,restore,restore⟩

def visible (b : Tape D L) := (encode D L b).1

def idle (p : Equiv.Perm (Tape D L)) := ∀ b, (p b).2.1 = b.1

theorem reading (p : Equiv.Perm (Tape D L)) (wire : idle p)
    (b : Tape D L) (h : p b = b) : visible b = diagonal b.1 := by
  have old := wire b
  rw [h] at old
  change (fun i => exchange (b.2.1 i) (b.1 i)) = _
  rw [old]
  rfl

theorem both (p : Equiv.Perm (Tape D L)) (b : Tape D L) :
    p.symm b = b ↔ p b = b := by
  rw [Equiv.symm_apply_eq]
  exact eq_comm

/-- The physical joint report is the graph of the installed relabelling.
The address in the second holder is unchanged for the whole traversal. -/
theorem compare (p : Equiv.Perm (Tape D L)) (a b : Tape D L) :
    encode D L (p a) = encode D L b ↔ p a = b :=
  (encode D L).injective.eq_iff

variable [Fintype D] [Fintype L]
open scoped Classical

def fixed (p : Equiv.Perm (Tape D L)) := Finset.univ.filter fun b => p b = b
def invalid (D : Type) [Fintype D] := Finset.univ.filter fun x : Word D => ¬valid x

/-- One fixed list per ill-formatted start. Only its first word, not
the rest of that list, must be independent of the submitted setting. -/
def errors (p : Equiv.Perm (Tape D L)) :=
  ∀ x, ¬valid x → ∃! b, p b = b ∧ b.1 = x

theorem fixed_sum (p : Equiv.Perm (Tape D L)) (wire : idle p) (bad : errors p)
    (j : Word D → ℝ) :
    (∑ b ∈ fixed p, j (visible b)) =
    (fixed p).card * j (blank D) + ∑ x ∈ invalid D, (j (diagonal x) - j (blank D)) := by
  let f := fun b : Tape D L => j (visible b) - j (blank D)
  have h : ∑ b ∈ fixed p, f b = ∑ b ∈ (fixed p).filter (fun b => ¬valid b.1), f b := by
    symm
    refine Finset.sum_subset (Finset.filter_subset _ _) ?_
    intro b hf hh
    have hv : valid b.1 := by simpa [hf] using hh
    simp only [f,reading p wire b (Finset.mem_filter.mp hf).2,constant _ hv,sub_self]
  have s : ∑ b ∈ (fixed p).filter (fun b => ¬valid b.1), f b =
      ∑ x ∈ invalid D, (j (diagonal x) - j (blank D)) := by
    refine Finset.sum_bij (fun b _ => b.1) ?_ ?_ ?_ ?_
    · intro b hb
      exact Finset.mem_filter.mpr ⟨Finset.mem_univ _,(Finset.mem_filter.mp hb).2⟩
    · intro a ha b hb eq
      have m := (Finset.mem_filter.mp ha)
      exact (bad _ m.2).unique ⟨(Finset.mem_filter.mp m.1).2,rfl⟩
        ⟨(Finset.mem_filter.mp (Finset.mem_filter.mp hb).1).2,eq.symm⟩
    · intro x hx
      have he := (Finset.mem_filter.mp hx).2
      obtain ⟨b,⟨hp,hb⟩,_⟩ := bad x he
      exact ⟨b,by simp [fixed,hp,hb,he],hb⟩
    · intro b hb
      simp only [f,reading p wire b
        (Finset.mem_filter.mp (Finset.mem_filter.mp hb).1).2]
  rw [← s,← h]
  simp only [f,Finset.sum_sub_distrib,Finset.sum_const,nsmul_eq_mul]
  ring

end
end D0.Independent.Fold
