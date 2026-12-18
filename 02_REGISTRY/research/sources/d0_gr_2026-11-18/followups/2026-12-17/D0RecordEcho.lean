import Mathlib.Analysis.Matrix.PosDef
import Mathlib.Data.Real.StarOrdered
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.Positivity
import Mathlib.Tactic.Ring

/-!
A closed binary record.  Projector rigidity, the angular estimate,
occupation at a measured return, and the actual charge for the tape.
-/

open Matrix
namespace D0RecordEcho

section Rigid
variable {ι : Type*} [Fintype ι] [DecidableEq ι]

omit [DecidableEq ι] in
theorem hit_zero (H Q : Matrix ι ι ℝ) (hs : Hᴴ = H) (sq : Q * Q = Q)
    (qs : Qᴴ = Q) (h : H * Q * H = 0) : Q * H = 0 := by
  apply trace_conjTranspose_mul_self_eq_zero_iff.mp
  rw [conjTranspose_mul, hs, qs, Matrix.mul_assoc,
    ← Matrix.mul_assoc Q Q, sq, ← Matrix.mul_assoc, h, trace_zero]

theorem same_cut (H D : Matrix ι ι ℝ) (hs : Hᴴ = H)
    (sq : D * D = D) (ds : Dᴴ = D)
    (yes : H * (1-D) * H = 0)
    (no : (1-H) * D * (1-H) = 0) : D = H := by
  have p : (1-D)*(1-D) = 1-D := by
    rw [Matrix.sub_mul, Matrix.one_mul, Matrix.mul_sub D, Matrix.mul_one,
      sq, sub_self, sub_zero]
  have x := hit_zero H (1-D) hs p (by rw [conjTranspose_sub, conjTranspose_one, ds]) yes
  have y := hit_zero (1-H) D (by rw [conjTranspose_sub, conjTranspose_one, hs]) sq ds no
  rw [Matrix.mul_sub, Matrix.mul_one, sub_eq_zero] at y
  rw [Matrix.sub_mul, Matrix.one_mul, sub_eq_zero] at x
  exact y.trans x.symm

omit [DecidableEq ι] in
/-- All other outcomes may be forgotten after testing the zero. -/
theorem sum_cell {α β : Type*} [Fintype α] [Fintype β]
    (A : α → Matrix ι ι ℝ) (B : β → Matrix ι ι ℝ) (Q H : Matrix ι ι ℝ)
    (a : ∑ i, A i = H) (b : ∑ j, B j = H)
    (w : ∀ i j, A i * Q * B j = 0) : H * Q * H = 0 := by
  calc
    _ = (∑ i, A i) * Q * (∑ j, B j) := by rw [a,b]
    _ = 0 := by simp only [Finset.sum_mul, Finset.mul_sum, w, Finset.sum_const_zero]

omit [DecidableEq ι] in
/-- Every central split leaves at least half of the same-side mass. -/
theorem return_floor (X Y : Matrix ι ι ℝ) :
    trace ((X+Y)ᴴ*(X+Y)) ≤ 2*(trace (Xᴴ*X)+trace (Yᴴ*Y)) := by
  have h : 0 ≤ trace ((X-Y)ᴴ*(X-Y)) := (posSemidef_conjTranspose_mul_self (X-Y)).trace_nonneg
  simp only [conjTranspose_sub, conjTranspose_add, Matrix.add_mul, Matrix.mul_add,
      Matrix.sub_mul, Matrix.mul_sub, trace_add, trace_sub] at h ⊢
  linarith

/-- Direct sum of terminal alternatives with the erased bit in the first row. -/
theorem erased_bit (A B D : Matrix ι ι ℝ)
    (h : ∀ x y : Matrix ι ι ℝ, A*x-B*y = D*x) : A = D ∧ B = 0 := by
  constructor
  · simpa using h 1 0
  · simpa using h 0 1

omit [DecidableEq ι] in
theorem branch_norm (K : Matrix ι ι ℝ) (c s : ℝ) (unit : c^2+s^2 = 1) :
    (c • K)ᴴ * (c • K) + (s • K)ᴴ * (s • K) = Kᴴ*K := by
  simp only [conjTranspose_smul, star_trivial, Matrix.smul_mul, Matrix.mul_smul,
    smul_smul, ← add_smul, ← sq, unit, one_smul]

omit [Fintype ι] [DecidableEq ι] in
theorem forgotten_tag_false (K : Matrix ι ι ℝ) (s : ℝ) (hs : s ≠ 0)
    (h : s • K = 0) : K = 0 := (smul_eq_zero.mp h).resolve_left hs

end Rigid

/-- Triangular bound for the off-diagonal terms of the ordered product. -/
theorem product_remainder (n s V t cross : ℝ)
    (hV : 0 ≤ V) (hs : 0 < s) (hn : s*n ≤ 1/2)
    (ht : 5*s/6 ≤ t) (hc : cross ≤ n*V/2) :
    s*V/2 ≤ t*V - s^2*cross := by
  have h := mul_le_mul_of_nonneg_left hn (mul_nonneg hs.le hV)
  nlinarith [mul_le_mul_of_nonneg_right ht hV,
    mul_le_mul_of_nonneg_left hc (sq_nonneg s), mul_nonneg hs.le hV]

theorem phase_forces_zero (s V y : ℝ) (hs : 0 < s) (hV : 0 ≤ V)
    (test : s*V/2 ≤ y) (clean : y = 0) : V = 0 := by
  by_contra! h
  have := mul_pos hs (lt_of_le_of_ne hV (Ne.symm h))
  linarith

theorem classical_gap (s B R weighted : ℝ)
    (returns : R ≤ 2*weighted) (read : s^2*weighted/4 ≤ B)
    (tiny : 8*B < s^2) (rank : R = 0 ∨ 1 ≤ R) : R = 0 := by
  rcases rank with e | e
  · exact e
  · nlinarith [mul_le_mul_of_nonneg_left (show 1 ≤ 2*weighted by linarith)
        (sq_nonneg s)]

theorem dirty_bit (initial answer : Bool) : xor initial (xor initial answer) = answer := by
  cases initial <;> cases answer <;> rfl

section Return

variable {V : Type*} [AddCommGroup V]

theorem occupation (T : V →+ V) (full entrance : V) (h : T full = full - entrance)
    (n : ℕ) : ∑ i ∈ Finset.range n, T^[i] entrance = full - T^[n] full := by
  induction n with
  | zero => simp
  | succ n ih =>
    rw [Finset.sum_range_succ']
    simp only [Function.iterate_succ_apply', Function.iterate_zero_apply]
    rw [← map_sum, ih, map_sub, h]
    abel

end Return

theorem charged (d r j x heat : ℝ) :
    heat + r*j + 2*(4*(32*d/4)+32*d/2)*j + 32*x =
      heat + (r+96*d)*j + 32*x := by ring

theorem coherent_limit (s B R d q : ℝ)
    (signal : s^2*R^2 ≤ 8*d*q*B) (h : s ≠ 0) (no : B = 0) : R = 0 := by
  rw [no, mul_zero] at signal
  exact (sq_eq_zero_iff.mp ((mul_eq_zero.mp
    (le_antisymm signal (mul_nonneg (sq_nonneg s) (sq_nonneg R)))).resolve_left (pow_ne_zero 2 h)))

end D0RecordEcho
