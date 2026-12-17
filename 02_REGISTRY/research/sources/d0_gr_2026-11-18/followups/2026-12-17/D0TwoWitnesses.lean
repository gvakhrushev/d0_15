import D0.Foundation.VerifiabilityNecessity
import Mathlib.Data.Real.Basic
import Mathlib.LinearAlgebra.Matrix.SchurComplement
import Mathlib.Algebra.Order.BigOperators.Group.Finset
import Mathlib.Algebra.BigOperators.Ring.Finset
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.Ring

/-! Recheckable bits and the moment that is independent of the verification contract. -/
namespace D0TwoWitnesses

open D0.Foundation.VerifiabilityNecessity

def bitProtocol : VerificationProtocol where
  State := Bool
  Record := Bool
  Line := Bool
  Catalogue := Unit
  stateDecidableEq := inferInstance
  record := id
  compare := fun _ _ x y => decide (x ≠ y)

theorem correctBit : VerificationContract bitProtocol where
  state_nontrivial := inferInstanceAs (Nontrivial Bool)
  line_nontrivial := inferInstanceAs (Nontrivial Bool)
  catalogue_nonempty := inferInstanceAs (Nonempty Unit)
  correct := by intros; rfl

def pairProtocol : VerificationProtocol where
  State := Bool × Bool
  Record := Bool × Bool
  Line := Bool
  Catalogue := Unit
  stateDecidableEq := inferInstance
  record := id
  compare := fun _ _ x y => decide (x ≠ y)

theorem correctPair : VerificationContract pairProtocol where
  state_nontrivial := inferInstanceAs (Nontrivial (Bool × Bool))
  line_nontrivial := inferInstanceAs (Nontrivial Bool)
  catalogue_nonempty := inferInstanceAs (Nonempty Unit)
  correct := by intros; rfl

theorem independent_records : Function.Injective pairProtocol.record :=
  record_injective correctPair

theorem both_coordinates {α : Type} (rec : Bool × Bool → α)
    (a b : α → Bool) (ha : ∀ t, a (rec t) = t.1) (hb : ∀ t, b (rec t) = t.2) :
    Function.Injective rec := by
  intro x y he
  apply Prod.ext
  · rw [← ha x, ← ha y, he]
  · rw [← hb x, ← hb y, he]

theorem verdict_loses_records :
    ¬ Function.Injective (fun t : Bool × Bool => t.1 != t.2) := by
  intro h
  have bad := h (a₁ := (true, true)) (a₂ := (false, false)) rfl
  cases bad

theorem local_disagreement (g p x y d u v : ℝ) :
    g*(1+p*u*x)+g*(1+p*v*y)-2*g^2*(1+p*u*x+p*v*y+p^2*u*v*d)
    = 2*g*(1-g)+g*p*(1-2*g)*(u*x+v*y)-2*g^2*p^2*u*v*d := by ring

theorem swap_mixture (a b c d t : ℝ) :
    t*(a+b-2*a*b)+(1-t)*(c+d-2*c*d) -
      ((t*a+(1-t)*c)+(t*b+(1-t)*d)-2*(t*a+(1-t)*c)*(t*b+(1-t)*d))
    = -2*t*(1-t)*(a-c)*(b-d) := by ring

theorem list_error (q11 q12 q21 q22 pred e : ℝ)
    (lo₁ : -e ≤ q11+q22-pred) (hi₁ : q11+q22-pred ≤ e)
    (lo₂ : -e ≤ q12+q21-pred) (hi₂ : q12+q21-pred ≤ e) :
    |q11+q22-q12-q21| ≤ 2*e := by
  rw [abs_le]
  constructor <;> linarith

theorem no_pair_index {ι κ : Type} (q : ι → κ → ℝ) (i₀ : ι) (j₀ : κ) :
    (∀ i i' j j', q i j + q i' j' = q i j' + q i' j) ↔
      (∀ i j, q i j = q i j₀ + q i₀ j - q i₀ j₀) := by
  constructor
  · intro h i j
    linarith [h i i₀ j j₀]
  · intro h i i' j j'
    linarith [h i j, h i' j', h i j', h i' j]

theorem one_probe (B m p x y : ℝ) (hb : B ≠ 0) (hp : p ≠ 0)
    (hx : x ≠ 0) (hy : y ≠ 0) :
    -B*m*p^3*x*y = 0 ↔ m = 0 := by
  simp [mul_eq_zero, hb, hp, hx, hy]

/-- Classify all four cells of the active sign law. -/
theorem signed_law (a b c d m : ℝ) (norm : a+b+c+d = 1)
    (left : a+b-c-d = m) (right : a-b+c-d = m)
    (replaceable : a-b-c+d = 0) (hd : 0 ≤ d) :
    a = (1+2*m)/4 ∧ b = 1/4 ∧ c = 1/4 ∧ d = (1-2*m)/4 ∧ m ≤ 1/2 := by
  constructor
  · linarith
  constructor
  · linarith
  constructor
  · linarith
  constructor <;> linarith

def moments (a b c d : ℤ) := (a+b-c-d, a-b+c-d, a-b-c+d)

theorem indistinguishable_marginals :
    moments 4 2 2 0 = (4,4,0) ∧ moments 5 1 1 1 = (4,4,4) := by decide

theorem paired_price (z Q k t : ℝ) :
    (1-z*(Q+k*t))*(1-z*(Q-k*t)) = (1-z*Q)^2-(z*k*t)^2 := by ring

theorem independence_on_mixtures {α : Type} (a b : α → ℝ)
    (h : ∀ x y, (a x-a y)*(b x-b y) = 0) :
    (∀ x y, a x = a y) ∨ (∀ x y, b x = b y) := by
  classical
  by_cases eq : ∀ x y, a x = a y
  · exact Or.inl eq
  right
  push Not at eq
  obtain ⟨x, y, hxy⟩ := eq
  have sep : ∀ i j, a i ≠ a j → b i = b j := by
    intro i j hi
    exact sub_eq_zero.mp ((mul_eq_zero.mp (h i j)).resolve_left (sub_ne_zero.mpr hi))
  have same (u : α) : b u = b x := by
    by_cases hux : a u = a x
    · exact (sep u y (by rwa [hux])).trans (sep x y hxy).symm
    exact sep u x hux
  intro i j
  exact (same i).trans (same j).symm

/-- A single returned address with positive weights. The missing probability
    is the weighted sum of squared distances to the mean work column. -/
theorem one_return {ι κ : Type} [Fintype ι] [Fintype κ]
    (w : ι → ℝ) (x : ι → κ → ℝ) (y : κ → ℝ)
    (hw : ∀ i, 0 < w i) (hs : ∑ i, w i = 1)
    (hx : ∀ i, ∑ k, (x i k)^2 = 1)
    (hm : ∀ k, ∑ i, w i * x i k = y k)
    (hy : ∑ k, (y k)^2 = 1) : ∀ i, x i = y := by
  have hd : ∑ i, w i * ∑ k, (x i k * y k) = 1 := by
    simp_rw [Finset.mul_sum, ← mul_assoc]
    rw [Finset.sum_comm]
    simp_rw [← Finset.sum_mul, hm, ← sq]
    exact hy
  have hzero : ∑ i, w i * ∑ k, (x i k - y k)^2 = 0 := by
    have row (i : ι) : w i * ∑ k, (x i k - y k)^2 =
        2 * w i - 2 * (w i * ∑ k, x i k * y k) := by
      simp_rw [show ∀ k, (x i k - y k)^2 =
        (x i k)^2 + (y k)^2 - 2 * (x i k * y k) from fun k => by ring]
      rw [Finset.sum_sub_distrib, Finset.sum_add_distrib, ← Finset.mul_sum, hx, hy]
      ring
    simp_rw [row, Finset.sum_sub_distrib, ← Finset.mul_sum, hs, hd]
    ring
  intro i
  have at_i := (Finset.sum_eq_zero_iff_of_nonneg (fun a _ =>
    mul_nonneg (hw a).le (Finset.sum_nonneg (fun k _ => sq_nonneg (x a k - y k))))).mp
    hzero i (Finset.mem_univ _)
  have hz := (mul_eq_zero.mp at_i).resolve_left (hw i).ne'
  funext k
  have at_k := (Finset.sum_eq_zero_iff_of_nonneg (fun j _ =>
    sq_nonneg (x i j - y j))).mp hz k (Finset.mem_univ _)
  exact sub_eq_zero.mp (sq_eq_zero_iff.mp at_k)

/-- Span S n of continuing histories up to n. The free orbit is contained
    even though the recorded experiment stops and never reinjects a branch.
    'next' handles the sum of continuing outcomes, 'stop' the root outcomes. -/
theorem stopped_orbit {E : Type} [Add E] (U next stop : E → E)
    (S : ℕ → Set E) (H : Set E) (T : ℕ)
    (root : ∀ n, H ⊆ S n)
    (add : ∀ n x y, x ∈ S n → y ∈ S n → x+y ∈ S n)
    (split : ∀ x, U x = next x + stop x)
    (keep : ∀ n, n < T → ∀ x ∈ S n, next x ∈ S (n+1))
    (halt : ∀ n, n < T → ∀ x ∈ S n, stop x ∈ H) :
    ∀ n, n ≤ T → ∀ x ∈ H, U^[n] x ∈ S n := by
  intro n
  induction n with
  | zero => exact fun _ _ hx => root 0 hx
  | succ n ih =>
    intro h x hx
    have old := ih (Nat.le_of_succ_le h) x hx
    rw [Function.iterate_succ_apply', split]
    exact add _ _ _ (keep n h _ old) (root _ (halt n h _ old))

/-- Determinant factorization in (19). Set X = sqrt(z) A* sqrt(D)
    and Y = X*. The two dimensions need not agree. -/
theorem rectangular_price {ι κ : Type} [Fintype ι] [Fintype κ]
    [DecidableEq ι] [DecidableEq κ]
    (R S : Matrix ι ι ℝ) (X : Matrix ι κ ℝ) (Y : Matrix κ ι ℝ)
    (inv : R * S = 1) :
    (R - X * Y).det = R.det * (1 - Y * (S * X)).det := by
  have fact : R - X * Y = R * (1 - S * X * Y) := by
    rw [Matrix.mul_sub, Matrix.mul_one, ← Matrix.mul_assoc,
        ← Matrix.mul_assoc, inv, Matrix.one_mul]
  rw [fact, Matrix.det_mul, Matrix.det_one_sub_mul_comm]

theorem scalar_product_gap (z a b : ℝ) :
    (1-z*(1-a*b)) - (1-z*(1-a))*(1-z*(1-b))
      = z*(1-z)*(1-a)*(1-b) := by ring

/-- Attainment forces each of the three defects to vanish separately. -/
theorem attained (price floor cut returns variance : ℝ)
    (bound : floor + cut + returns + variance ≤ price) (test : price ≤ floor)
    (hc : 0 ≤ cut) (hr : 0 ≤ returns) (hv : 0 ≤ variance) :
    price = floor ∧ cut = 0 ∧ returns = 0 ∧ variance = 0 := by
  constructor
  · linarith
  constructor
  · linarith
  constructor <;> linarith

end D0TwoWitnesses
