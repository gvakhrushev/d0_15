import Mathlib.LinearAlgebra.Dimension.Finite
import Mathlib.LinearAlgebra.Matrix.Determinant.Basic
import Mathlib.Data.Real.Basic
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.Positivity
import Mathlib.Tactic.LinearCombination

/-!
An unread cut. At a prefix, x and y are two branches. Readers are pulled
back from the same final output. Their exact actions (not the dimensions
of branch supports) are inputs. No physical right to the queries is assumed.
-/
open Module
namespace D0UnreadCut

section
variable {K V I : Type*} [Field K] [AddCommGroup V] [Module K V]
  [Fintype I] [DecidableEq I]

def Reads (M : I → V →ₗ[K] V) (x : I → V) : Prop :=
  ∀ i j, M i (x j) = if i = j then x j else 0

def Mark (B : V →ₗ[K] V) (a : I → K) (x : I → V) : Prop :=
  B (∑ j, a j • x j) = (∑ j, a j • x j) ∧
  ∀ i, B (x i - a i • ∑ j, a j • x j) = 0

theorem mark_entry (M : I → V →ₗ[K] V) (B : V →ₗ[K] V) (a : I → K)
    (x : I → V) (names : Reads M x) (mark : Mark B a x) (i j : I) :
    M j (B (x i)) = (a i * a j) • x j := by
  have z := mark.2 i
  rw [map_sub, map_smul, mark.1, sub_eq_zero] at z
  rw [z, map_smul, map_sum, mul_smul]
  simp [names j, map_smul]

theorem full_support (M : I → V →ₗ[K] V) (B : V →ₗ[K] V) (a : I → K)
    (ha : ∀ i, a i ≠ 0) (x : I → V) (names : Reads M x) (mark : Mark B a x)
    (hx : ∃ j, x j ≠ 0) (i : I) : x i ≠ 0 := by
  obtain ⟨j, hj⟩ := hx
  intro h
  have e := mark_entry M B a x names mark i j
  rw [h, map_zero, map_zero] at e
  exact (smul_ne_zero (mul_ne_zero (ha i) (ha j)) hj) e.symm

theorem names_independent (M : I → V →ₗ[K] V) (x : I → V)
    (names : Reads M x) (live : ∀ i, x i ≠ 0) : LinearIndependent K x := by
  rw [Fintype.linearIndependent_iff]
  intro f h i
  have eq := congrArg (M i) h
  rw [map_sum, map_zero] at eq
  have e : f i • x i = 0 := by simpa [map_smul, names i] using eq
  exact (smul_eq_zero.mp e).resolve_right (live i)

theorem two_branches [Module.Finite K V]
    (P B : V →ₗ[K] V) (M : I → V →ₗ[K] V) (a : I → K)
    (ha : ∀ i, a i ≠ 0) (x y : I → V)
    (nx : Reads M x) (ny : Reads M y) (tx : Mark B a x) (ty : Mark B a y)
    (px : ∀ i, P (x i) = x i) (py : ∀ i, P (y i) = 0)
    (hx : ∃ i, x i ≠ 0) (hy : ∃ i, y i ≠ 0) :
    2 * Fintype.card I ≤ finrank K V := by
  let f : Bool × I → V := fun t => if t.1 then x t.2 else y t.2
  let N : Bool × I → V →ₗ[K] V := fun t =>
    if t.1 then (M t.2).comp P else (M t.2).comp (LinearMap.id - P)
  have both : Reads N f := by
    rintro ⟨b,i⟩ ⟨c,j⟩
    cases b <;> cases c <;> simp [f, N, px, py, nx i, ny i]
  have nz : ∀ t, f t ≠ 0 := by
    rintro ⟨b,i⟩
    cases b
    · exact full_support M B a ha y ny ty hy i
    · exact full_support M B a ha x nx tx hx i
  simpa using (names_independent N f both nz).fintype_card_le_finrank

theorem silent_side [Module.Finite K V]
    (P B : V →ₗ[K] V) (M : I → V →ₗ[K] V) (a : I → K)
    (ha : ∀ i, a i ≠ 0) {J : Type*} (z : J → I → V)
    (names : ∀ j, Reads M (z j)) (mark : ∀ j, Mark B a (z j))
    (binary : ∀ j, (∀ i, P (z j i) = z j i) ∨ (∀ i, P (z j i) = 0))
    (small : finrank K V < 2 * Fintype.card I) :
    (∀ j i, P (z j i) = 0) ∨ (∀ j i, P (z j i) = z j i) := by
  by_cases h : ∀ j i, P (z j i) = 0
  · exact Or.inl h
  right
  obtain ⟨j, hj⟩ := not_forall.mp h
  have pz := (binary j).resolve_right hj
  obtain ⟨i, hi⟩ := not_forall.mp hj
  rw [pz] at hi
  intro l k
  rcases binary l with hp | hp
  · exact hp k
  by_cases zero : z l k = 0
  · rw [zero, map_zero]
  exact False.elim ((not_le_of_gt small) (two_branches P B M a ha
    (z j) (z l) (names j) (names l) (mark j) (mark l) pz hp ⟨i, hi⟩ ⟨k, zero⟩))

end


/-- On a nontrivial split even the smaller probability is positive. -/
theorem two_sides (q t h l : ℝ) (hh : 0 ≤ h) (hl : 0 ≤ l)
    (left : t ≤ q) (right : t ≤ 1-q) :
    t*(h+l) ≤ min ((1-q)*h+q*l) (q*h+(1-q)*l) := by
  apply le_min
  · rw [mul_add]
    exact add_le_add (mul_le_mul_of_nonneg_right right hh)
      (mul_le_mul_of_nonneg_right left hl)
  · rw [mul_add]
    exact add_le_add (mul_le_mul_of_nonneg_right left hh)
      (mul_le_mul_of_nonneg_right right hl)

/-- Combining all work planes and the first occupation of the complement. -/
theorem hidden_gap (q w g : ℝ) (hq : 0 < q)
    (work : q*w ≤ g) (first : 1-w ≤ g) :
    q/(1+q) ≤ g := by
  apply (div_le_iff₀ (by positivity : 0 < 1+q)).2
  nlinarith [mul_le_mul_of_nonneg_left first hq.le]

theorem selected {T : Type*} (X : T → Prop) (q w g : ℝ) (hq : 0 < q)
    (work : q*w ≤ g) (first : (∃ t, X t) → 1-w ≤ g)
    (pass : g < q/(1+q)) : ∀ t, ¬ X t := by
  intro t ht
  exact (not_le_of_gt pass) (hidden_gap q w g hq work (first ⟨t,ht⟩))

theorem limit_width (k d a m e : ℝ) (hk : 0 < k) (hd : k ≤ d)
    (cap : d < 2*k) (hi : a ≤ 1)
    (hm : m ≤ d/k)
    (served : 1-e ≤ a+max (m-1) 0*(1-a)) :
    1-a ≤ k*e/(2*k-d) := by
  have l : max (m-1) 0 ≤ d/k-1 := by
    apply max_le
    · linarith
    · have u := (le_div_iff₀ hk).2 (by simpa using hd : 1*k ≤ d)
      linarith
  have u := mul_le_mul_of_nonneg_right l (sub_nonneg.mpr hi)
  have v : 1-e ≤ a+(d/k-1)*(1-a) := by linarith
  have w := mul_le_mul_of_nonneg_right v hk.le
  rw [add_mul, mul_assoc (d/k-1), mul_comm (1-a) k, ← mul_assoc, sub_mul (d/k) 1 k, div_mul_cancel₀ d hk.ne'] at w
  apply (le_div_iff₀ (by linarith : 0 < 2*k-d)).2
  nlinarith

theorem anchored_error (p a x y : ℝ) (hp : p ≤ a)
    (hy : 0 ≤ y) : p*(x+y) ≤ p*x+a*y := by
  rw [mul_add]
  exact add_le_add le_rfl (mul_le_mul_of_nonneg_right hp hy)

theorem rounding (x : ℝ) (lo : 0 ≤ x) (hi : x ≤ 1) :
    (x - (if x ≤ 1/2 then 0 else 1))^2 ≤ x-x^2 := by
  split
  · nlinarith
  · nlinarith

theorem adjacent_loss (A B X : ℝ) (a : 0 ≤ A)
    (h : X ≤ B) : A+2*B+X ≤ 3*(A+B) := by
  linarith

/-- The full controlled recording respects the current cut. The next
    operator C may be arbitrary. The compression has the same determinant. -/
theorem paid_copy {N : Type*} [Fintype N] [DecidableEq N]
    (P C U V : Matrix N N ℝ) (z : ℝ) (left : V*U = 1)
    (carry : P*V = V*P) (back : U*P = P*U) :
    (1-z • (P*(V*C*U)*P)).det = (1-z • (P*C*P)).det := by
  have eq : 1-z • (P*(V*C*U)*P) = V*(1-z • (P*C*P))*U := by
    rw [Matrix.mul_sub, Matrix.mul_one, Matrix.sub_mul, left, Matrix.mul_smul,
      Matrix.smul_mul]
    have inner : P*(V*C*U)*P = V*(P*C*P)*U := by
      rw [← Matrix.mul_assoc P, ← Matrix.mul_assoc P, carry,
        Matrix.mul_assoc _ U P, back]
      simp only [Matrix.mul_assoc]
    rw [inner]
  rw [eq, Matrix.det_mul, Matrix.det_mul, mul_comm _ (Matrix.det U),
    ← mul_assoc, mul_comm (Matrix.det U), ← Matrix.det_mul, left, Matrix.det_one, one_mul]

end D0UnreadCut
