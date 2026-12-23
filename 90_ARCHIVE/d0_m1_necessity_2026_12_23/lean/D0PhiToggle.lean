import D0PhiAssay

/-! Is the extra inquiry a change of notation on the old probe?
Conjugation keeps the complete response and the number of words, yet
changes which omissions the previous comparison fails to see. -/
namespace D0.PhiTest
open D0.M1Test

variable {I : Type} [DecidableEq I] (S : I → Bool) (j : I)

def flipBlock (x : I → Bool) (i : I) := x i ^^ S i
def bit (j : I) (i : I) := decide (i = j)
def relative (x : I → Bool) (i : I) :=
  if i = j then x i else x i ^^ (S i && x j)
def equalBefore (x y : I → Bool) := ∀ i, i ≠ j → x i = y i

theorem undo : Function.Involutive (relative S j) := by
  intro x
  funext i
  by_cases h : i = j
  · simp [relative,h]
  · simp [relative,h]

def relabel : Equiv.Perm (I → Bool) :=
  ⟨relative S j,relative S j,undo S j,undo S j⟩

theorem additive (x y : I → Bool) :
    relative S j (fun i => x i ^^ y i) =
      fun i => relative S j x i ^^ relative S j y i := by
  funext i
  by_cases h : i = j
  · simp [relative,h]
  · simp only [relative,if_neg h]
    cases S i <;> cases x j <;> cases y j <;> cases x i <;> cases y i <;> decide

/-- In particular a comparison at the end of the full pass recovers
the same z. No register holding the truth has to be supplied. -/
theorem continued (x y z : I → Bool) :
    relative S j (fun i => (z i ^^ x i) ^^ y i) =
      fun i => (relative S j z i ^^ relative S j x i) ^^ relative S j y i := by
  rw [additive,additive]

theorem toggled (hj : S j = true) (x : I → Bool) :
    relative S j (flipBlock S x) = flipBlock (bit j) (relative S j x) := by
  funext i
  by_cases h : i = j
  · simp [h,relative,hj,flipBlock,bit]
  · simp only [relative,if_neg h,flipBlock,bit,decide_eq_false h,hj]
    cases S i <;> cases x j <;> cases x i <;> decide

theorem relative_question (hj : S j = true) (x y : I → Bool) :
    equalBefore j (relative S j x) (relative S j y) ↔
      y = x ∨ y = flipBlock S x := by
  have z := toggled S j hj x
  constructor
  · intro ok
    by_cases same : y j = x j
    · left
      apply (undo S j).injective
      funext i
      by_cases h : i = j
      · simp [h,relative,same]
      · exact (ok i h).symm
    · right
      apply (undo S j).injective
      rw [z]
      funext i
      by_cases h : i = j
      · subst i
        simp only [relative,flipBlock,bit,decide_true]
        cases u : y j <;> cases v : x j <;> simp [u,v] at same ⊢
      · simpa [flipBlock,bit,h] using (ok i h).symm
  · rintro (rfl|rfl) i h
    · rfl
    · rw [z]
      simp [flipBlock,bit,h]

def atomic (x y : I → Bool) := ∃ i, equalBefore i x y

/-- One other changed order suffices. Even a renaming of the
omitted input cannot recover this as an old atomic comparison. -/
theorem changed_test (hj : S j = true) {v : I} (ne : v ≠ j)
    (hv : S v = true) (x : I → Bool) :
    equalBefore j (relative S j x) (relative S j (flipBlock S x)) ∧
    ¬atomic x (flipBlock S x) := by
  refine ⟨(relative_question S j hj _ _).mpr (Or.inr rfl),?_⟩
  rintro ⟨i,h⟩
  by_cases hi : j = i
  · have u := h v (by rwa [← hi])
    simp [flipBlock,hv] at u
  · have u := h j hi
    simp [flipBlock,hj] at u

/-- AB and BA realize the transfer without changing letter weight
or introducing new admissible short words. -/
theorem relabel_weight [Fintype I] (x : I → Bool) :
    (∏ i, letterWeight p (code (relative S j x i)).1 *
        letterWeight p (code (relative S j x i)).2) =
    ∏ i, letterWeight p (code (x i)).1 * letterWeight p (code (x i)).2 := by
  simp only [(fun b => (two_orders p b).2.1)]

theorem spare (l : Log) {j : ℕ} (h : 1 ≤ j) :
    2 * pairs l j ≤ (4^j)^6 := by
  have u : (2:ℕ)^(j+1) ≤ 2^(2*j) :=
    Nat.pow_le_pow_right (by decide) (by omega)
  have v : (2:ℕ)^(2*j) ≤ (4^j)^6 := by
    rw [← pow_mul,show (4:ℕ) = 2^2 by decide,← pow_mul]
    exact Nat.pow_le_pow_right (by decide) (by omega)
  exact (Nat.mul_le_mul_left _ (slow l j)).trans (by rw [mul_comm,← pow_succ]; exact u.trans v)

end D0.PhiTest
