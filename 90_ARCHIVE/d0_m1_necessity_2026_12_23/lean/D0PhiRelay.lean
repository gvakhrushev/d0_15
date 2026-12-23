import D0PhiOpen

/-! One common relay for the two versions, chosen solely from the
resolution of the stage. Even the field and the two versions are unnecessary
inputs to this permutation. Each tag stays on its own column. -/
namespace D0.PhiTest
open D0.GRFinish D0GRExecution D0.Physical D0.Resolution

theorem end_room (k : ℕ) : middle k + copies k ≤ slots k := by
  unfold slots perRow
  omega

def relocate (k : ℕ) (x : Fin (slots k)) : Fin (slots k) :=
  if h : copies k ≤ x.val ∧ x.val < 2 * copies k then
    ⟨middle k + (x.val - copies k),by have := end_room k; omega⟩
  else if h : middle k ≤ x.val ∧ x.val < middle k + copies k then
    ⟨copies k + (x.val - middle k),by
      have := wide_room k
      have := end_room k
      omega⟩
  else x

theorem twice (k : ℕ) : Function.Involutive (relocate k) := by
  intro x
  apply Fin.ext
  have := wide_room k
  rw [relocate.eq_def k x]
  split
  · simp only [relocate]
    split_ifs <;> simp only at * <;> omega
  · split <;> simp only [relocate] <;> split_ifs <;> simp only at * <;> omega

def relay (k : ℕ) := (twice k).toPerm (relocate k)

theorem extra_multiple (k : ℕ) : middle k % copies k = 0 := by
  rw [middle,perRow,← Nat.mul_assoc,Nat.mul_mod_left]

theorem same_tag (k : ℕ) (i : Fin (slots k)) :
    (relay k i).val % copies k = i.val % copies k := by
  change (relocate k i).val % copies k = _
  unfold relocate
  split
  · next h =>
    change (middle k + (i.val - copies k)) % copies k = _
    rw [Nat.add_mod,extra_multiple,zero_add,Nat.mod_mod]
    conv => rhs; rw [← Nat.add_sub_of_le h.1, Nat.add_mod, Nat.mod_self,zero_add,Nat.mod_mod]
  · split
    · next h =>
      change (copies k + (i.val - middle k)) % copies k = _
      rw [Nat.add_mod,Nat.mod_self,zero_add,Nat.mod_mod]
      conv => rhs; rw [← Nat.add_sub_of_le h.1,Nat.add_mod,extra_multiple,zero_add,Nat.mod_mod]
    · rfl

theorem early_eq (k : ℕ) (i : Fin (slots k)) (hi : i.val < middle k) (f : Bool) :
    relocate k i ∈ Finset.Iio (place k f) ↔ i.val < copies k := by
  rw [Finset.mem_Iio]
  change (relocate k i).val < (1 + f.toNat)*copies k ↔ _
  have := wide_room k
  unfold relocate
  cases f <;> simp only [Bool.toNat_false,Bool.toNat_true] <;>
    split_ifs <;> simp only at * <;> omega

theorem assigned (k : ℕ) (X : Finset (Fin (slots k))) (i : Fin (slots k)) :
    i ∈ X.image (relay k) ↔ relocate k i ∈ X := by
  constructor
  · intro y
    obtain ⟨z,h,rfl⟩ := Finset.mem_image.mp y
    exact (twice k z).symm ▸ h
  · intro h
    exact Finset.mem_image.mpr ⟨_,h,twice k i⟩

def twists (k : ℕ) (l : Bool) (i : Fin (slots k)) : Equiv.Perm Bool :=
  if relocate k i ∈ Finset.Iio (place k l) then Equiv.refl _
  else ⟨Bool.not,Bool.not,by decide,by decide⟩

def fixedPlan (k : ℕ) (l r z : Bool) : Plan (sheet k l r z) :=
  (relay k,relay k,twists k l)

theorem fixed_correct (k : ℕ) (l r z : Bool) :
    safe (sheet k l r z) (fixedPlan k l r z) ↔ l = r ∨ z = true := by
  constructor
  · intro h
    exact (before_iff k l r z).mp ((access _).mp ((early_iff_old _ _ _).mpr
      ⟨relay k,relay k,twists k l,h⟩))
  · intro ok i hi m
    change Fin (slots k) at i
    change i ∉ (if z then Finset.Ici (base k) else ∅) at hi
    have eq : relocate k i ∈ Finset.Iio (place k l) ↔
        relocate k i ∈ Finset.Iio (place k r) := by
      rcases ok with e|e
      · rw [e]
      rw [if_pos e] at hi
      have h : i.val < middle k := lt_of_not_ge (fun z => hi (Finset.mem_Ici.mpr z))
      exact (early_eq k i h l).trans (early_eq k i h r).symm
    change returnsLetter m (delivered ((Finset.Iio (place k l)).image (relay k)) i
      (twists k l i m)) ∧ returnsLetter m (delivered ((Finset.Iio (place k r)).image (relay k)) i
      (twists k l i m))
    simp only [returnsLetter_iff,delivered,assigned,twists]
    by_cases y : relocate k i ∈ Finset.Iio (place k l)
    · simp [y,eq.mp y]
    · simp [y,mt eq.mpr y]

/-- The very same involution works on both channels. It restores every
name but the stronger intermediate test fails on every stage. -/
theorem same_relay (k : ℕ) :
    let r := sheet k false true true
    let w := fixedPlan k false true true
    exchanges r w ∧ w.1 = w.2.1 ∧ safe r w ∧ ¬ holds r (localBlock k) w ∧
      (copies k : ℝ) - 1 ≤ |flux r (localBlock k) w| := by
  have ok := (fixed_correct k false true true).mpr (Or.inr rfl)
  exact ⟨⟨twice k,twice k⟩,rfl,ok,(original_not_protected k).2 _ ok⟩

end D0.PhiTest
