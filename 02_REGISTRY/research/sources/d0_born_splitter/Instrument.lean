import Transfer

/-! Apply the three-wire criterion at fixed, finite width. -/
set_option autoImplicit false
noncomputable section
open Finset
namespace D0Audit.Splitter.Device
variable {I H : Type} [Fintype I] [DecidableEq I] {D : Device I H}

/-- One initial port, a second reachable basis stop, and a spare wire.
No initial numerical response is specified. -/
structure Inputs (D : Device I H) where
  a : I
  b : I
  c : I
  ab : a ≠ b
  bc : b ≠ c
  ac : a ≠ c
  left : H
  right : H
  init : ∀ i, D.amp left i = if i = a then 1 else 0
  routed : ∀ i, D.amp right i = if i = b then 1 else 0
  leftRead : D.Reads left
  rightRead : D.Reads right

namespace Inputs
variable (T : Inputs D)

def refs : References D where
  room := by
    have c := card_le_card (subset_univ ({T.a,T.b,T.c} : Finset I))
    simpa [T.ab, T.ac, T.bc] using c
  ref := fun i => if i = T.a then T.right else T.left
  dark := by
    intro i
    by_cases eq : i = T.a
    · simp [eq, T.routed, T.ab]
    · simp [eq, T.init]
  read := by
    intro i
    split
    · exact T.rightRead
    · exact T.leftRead

theorem background (j : I) :
    T.refs.bg j = if j = T.a then D.out T.right j else D.out T.left j := by
  by_cases h : j = T.a <;> simp [References.bg, refs, h]

/-- Record the first wire and the spare. Keep the remaining power in b.
The hidden components are still part of a whole record. -/
def trace (r x s y : ℝ) : Prop :=
  ∃ z p, D.Frame z p ∧ sq (z T.a) = r ∧ sq (z T.c) = x ∧
    sq (z T.b) = 1 - r - x ∧ p T.a - T.refs.bg T.a = s ∧ p T.c - T.refs.bg T.c = y

def rig (loc : D.Local) : Rig where
  can := T.trace
  start := by
    refine ⟨_, _, D.actual T.right, ?_, ?_, ?_, ?_, ?_⟩
    · simp [T.routed, T.ab]
    · simp [T.routed, T.bc.symm]
    · simp [T.routed]
    · simp [T.background]
    · rw [T.refs.blank loc (D.actual T.right) T.c (by simp [T.routed, T.bc.symm]), sub_self]
  bounded := by
    rintro r x s y ⟨z, p, f, _, _, _, hs, _⟩
    obtain ⟨lo, hi⟩ := f.bound T.a
    obtain ⟨l, u⟩ := D.prob (T.refs.ref T.a) T.a
    rw [← hs, References.bg, abs_le]
    constructor <;> linarith
  empty := by
    rintro r s y ⟨z, p, f, _, hc, _, _, hy⟩
    rw [← hy, T.refs.blank loc f T.c (eq_zero_of_sq hc), sub_self]
  reserve := by
    rintro r x s y t ⟨z, p, f, ha, hc, hb, hs, _⟩ ht fit
    have pos : 0 ≤ 1 - r - t := by linarith
    obtain ⟨v, q, w, vb, vc, _, keep⟩ := loc.two f T.bc (posAmp (1-r-t)) (posAmp t)
      (by rw [sq_posAmp ht, sq_posAmp pos, hb, hc]; ring)
    obtain ⟨va, qa⟩ := keep T.a T.ab T.ac
    refine ⟨_, v, q, w, va ▸ ?_, ?_, ?_, ?_, rfl⟩
    · exact ha
    · rw [vc, sq_posAmp ht]
    · rw [vb, sq_posAmp pos]
    · rw [qa, hs]
  pair := by
    rintro r x s y t ⟨z, p, f, ha, hc, hb, hs, hy⟩ ht fit
    have pos := sub_nonneg.mpr fit
    obtain ⟨v, q, w, va, vc, sum, keep⟩ := loc.two f T.ac (posAmp (r+x-t)) (posAmp t)
      (by rw [sq_posAmp ht, sq_posAmp pos, ha, hc]; ring)
    refine ⟨_, _, ⟨v, q, w, ?_, ?_, ?_, rfl, rfl⟩, ?_⟩
    · rw [va, sq_posAmp pos]
    · rw [vc, sq_posAmp ht]
    · rw [(keep T.b T.ab.symm T.bc).1, hb]; ring
    · linarith

/-- At a single other reachable input no hypothesis about reading at
all other stops is needed. -/
theorem affine (loc : D.Local) {u : H} (read : D.Reads u) (i : I) :
    D.out u i = T.refs.bg i + (D.out T.left T.a - D.out T.right T.a) * sq (D.amp u i) := by
  have mass : ∑ j, (D.out u j - T.refs.bg j) = D.out T.left T.a - D.out T.right T.a := by
    have bg : ∑ j, T.refs.bg j =
        ∑ j, D.out T.left j + (D.out T.right T.a - D.out T.left T.a) := by
      have key (j : I) : T.refs.bg j = D.out T.left j +
          (if j = T.a then D.out T.right T.a - D.out T.left T.a else 0) := by
        by_cases h : j = T.a <;> simp [T.background, h]
      simp_rw [key]
      rw [sum_add_distrib]
      simp
    rw [sum_sub_distrib, bg, D.one, D.one]
    ring
  have tested (j : I) : (T.rig loc).test (sq (D.amp u j)) (D.out u j - T.refs.bg j) := by
    rintro r s y ⟨z, p, f, _, hc, _, _, hy⟩
    exact hy.symm.trans (T.refs.transfer loc f T.c j read hc)
  have got := (T.rig loc).forced (fun j => sq_nonnegative (D.amp u j))
    (D.unit u) mass tested i
  linarith

theorem calibrated (loc : D.Local) {u : H} (read : D.Reads u)
    (init_ok : D.out T.left T.a = 1) (dark : D.out T.right T.a = 0) (i : I) :
    D.out u i = sq (D.amp u i) := by
  have off (j : I) (ne : j ≠ T.a) : D.out T.left j = 0 := by
    have small := sum_le_sum_of_subset_of_nonneg (subset_univ ({j,T.a} : Finset I))
      (f := D.out T.left) (fun k _ _ => (D.prob _ k).1)
    rw [D.one, sum_pair ne, init_ok] at small
    linarith [(D.prob T.left j).1]
  have zero : T.refs.bg i = 0 := by
    rw [T.background]
    split
    · next h => exact h ▸ dark
    · next h => exact off i h
  rw [T.affine loc read, zero, init_ok, dark]
  ring

/-- Instead of assuming a zero count at the second basis stop, a single
one-sided comparison at a tie suffices. -/
theorem one_tie (loc : D.Local) {u v : H} (read : D.Reads u) (rv : D.Reads v)
    (init_ok : D.out T.left T.a = 1) (tie : D.amp v T.a = D.amp v T.b)
    (order : D.out v T.a ≤ D.out v T.b) (i : I) :
    D.out u i = sq (D.amp u i) := by
  have small := sum_le_sum_of_subset_of_nonneg (subset_univ ({T.a,T.b} : Finset I))
    (f := D.out T.left) (fun k _ _ => (D.prob _ k).1)
  rw [D.one, sum_pair T.ab, init_ok] at small
  rw [T.affine loc rv T.a, T.affine loc rv T.b, T.background, T.background, tie] at order
  simp [T.ab.symm] at order
  exact T.calibrated loc read init_ok (by linarith [(D.prob T.right T.a).1]) i

end Inputs
end D0Audit.Splitter.Device
