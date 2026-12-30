import Local
/-! Restore one real comparison. No same-amplitude postulate is used. -/
set_option autoImplicit false
noncomputable section
open Finset
namespace D0Audit.Splitter.Device
variable {I H : Type} [Fintype I] [DecidableEq I] {D : Device I H}
  {z : I → ℂ} {p : I → ℝ} {a b : I}

/-- A two-wire move changes no other probability. Its sum is obtained
by subtracting the other labels from the total. -/
theorem Local.two (loc : D.Local) (f : D.Frame z p) (ne : a ≠ b) (s t : ℂ)
    (same : sq (z a) + sq (z b) = sq s + sq t) :
    ∃ v q, D.Frame v q ∧ v a = s ∧ v b = t ∧ q a + q b = p a + p b ∧
      ∀ i, i ≠ a → i ≠ b → v i = z i ∧ q i = p i := by
  let v := Function.update (Function.update z a s) b t
  have va : v a = s := by simp [v, ne]
  have vb : v b = t := by simp [v]
  have away (i : I) (ia : i ≠ a) (ib : i ≠ b) : v i = z i := by simp [v, ia, ib]
  have rest : ∀ i ∉ ({a,b} : Finset I), z i = v i := by
    intro i hi
    simp only [mem_insert, mem_singleton, not_or] at hi
    exact (away i hi.1 hi.2).symm
  obtain ⟨q, fq, keep⟩ := loc.move f {a,b} (by simp [ne]) v
    (by simpa [energy, ne, va, vb] using same) rest
  refine ⟨v, q, fq, va, vb, ?_, ?_⟩
  · simpa [ne] using sum_outside {a,b} (fq.sum.trans f.sum.symm) keep
  · exact fun i ia ib => ⟨away i ia ib, keep i (by simp [ia, ib])⟩

theorem spare (room : 3 ≤ Fintype.card I) (a b : I) : ∃ i : I, i ≠ a ∧ i ≠ b := by
  by_contra! avoid
  have cover : (univ : Finset I) ⊆ {a,b} := by
    intro i _
    by_cases eq : i = a
    · simp [eq]
    · simp [avoid i eq]
  have small := (card_le_card cover).trans (card_insert_le _ _)
  rw [card_univ, card_singleton] at small
  omega

/-- A real experiment with a known empty signal at each address. Its
readout need not be zero. -/
structure References (D : Device I H) where
  room : 3 ≤ Fintype.card I
  ref : I → H
  dark : ∀ i, D.amp (ref i) i = 0
  read : ∀ i, D.Reads (ref i)

namespace References
variable (B : References D)

def bg (i : I) := D.out (B.ref i) i

theorem blank (loc : D.Local) (f : D.Frame z p) (i : I) (zero : z i = 0) :
    p i = B.bg i :=
  loc.restore f B.room (B.read i) i (zero.trans (B.dark i).symm)

/-- Empty b without using a. Then transfer a to b with any requested
phase. The corrected weight is forced by the two empty-wire tests. -/
theorem shift (loc : D.Local) (f : D.Frame z p) (ne : a ≠ b) (t : ℂ)
    (ht : sq (z a) = sq t) :
    ∃ v q, D.Frame v q ∧ v b = t ∧ p a - B.bg a = q b - B.bg b := by
  obtain ⟨c, ca, cb⟩ := spare B.room a b
  have pos := add_nonneg (sq_nonnegative (z b)) (sq_nonnegative (z c))
  obtain ⟨u, m, fu, ub, _, _, free⟩ := loc.two f cb.symm 0 (posAmp _)
    (by rw [sq_zero, zero_add, sq_posAmp pos])
  obtain ⟨ua, ma⟩ := free a ne ca.symm
  obtain ⟨v, q, fv, va, vb, hm, _⟩ := loc.two fu ne 0 t
    (by rw [ua, ub, ht, add_comm])
  refine ⟨v, q, fv, vb, ?_⟩
  rw [ma, B.blank loc fu b ub, B.blank loc fv a va] at hm
  linarith

/-- Transmit an old reading using only approximate steering and completion
at the specified references and old input. -/
theorem transfer (loc : D.Local) (f : D.Frame z p) (a i : I) {h : H}
    (read : D.Reads h) (same : sq (z a) = sq (D.amp h i)) :
    p a - B.bg a = D.out h i - B.bg i := by
  obtain ⟨b, ba, bi⟩ := spare B.room a i
  obtain ⟨u, m, fu, ub, first⟩ := B.shift loc f ba.symm _ same
  obtain ⟨v, q, fv, vi, second⟩ := B.shift loc fu bi _ (congrArg sq ub)
  rw [loc.restore fv B.room read i vi] at second
  exact first.trans second

end References
end D0Audit.Splitter.Device
