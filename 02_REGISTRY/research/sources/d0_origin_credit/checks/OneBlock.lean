import Binding
import Rare

/-!
Before asymptotic limits, even a one-sided budget test separates full
blocks. The name used to calculate the budget may itself be wrong.
-/
noncomputable section
namespace D0.Origin
open D0.ScenePrice D0.ScenePrice.Zone D0.Far D0.Bias
open scoped Classical
variable {d : ℕ} {s : Zone}

theorem size_range (n : ℕ) (s : Zone) : 20^n ≤ entries n s ∧ entries n s ≤ 24^n := by
  induction n generalizing s with
  | zero => cases s <;> decide
  | succ n ih =>
    have ha := ih a
    have hb := ih b
    have hc := ih c
    rw [pow_succ,pow_succ]
    cases s <;> simp only [next_a,next_b,next_c] <;> constructor <;> omega

theorem room_short (t x : Zone) (K n : ℕ) (big : 0 < 3*n+K) :
    2 * places x n < labels t K n := by
  by_cases zero : n = 0
  · subst n
    have small : places x 0 = 1 := by cases x <;> decide
    have large := twenty _ t big
    unfold labels
    omega
  have positive : 0 < n := Nat.pos_of_ne_zero zero
  calc
    2 * places x n ≤ 2 * (24^n)^2 :=
      Nat.mul_le_mul_left _ (Nat.pow_le_pow_left (size_range n x).2 _)
    _ ≤ 2^n * (24^n)^2 := by
      exact Nat.mul_le_mul_right _ (by simpa using Nat.pow_le_pow_right (by decide : 0 < 2) positive)
    _ = (2 * 24^2)^n := by rw [mul_pow,← pow_mul,← pow_mul, Nat.mul_comm n]
    _ < (20^3)^n := Nat.pow_lt_pow_left (by decide) positive.ne'
    _ ≤ 20^(3*n+K) := by
      rw [← pow_mul]
      exact Nat.pow_le_pow_right (by decide) (by omega)
    _ ≤ labels t K n := (size_range _ _).1

theorem comparable_all (m : ℕ) (x y : Zone) :
    5 * entries m x ≤ 6 * entries m y := by
  by_cases enough : 2 ≤ m
  · have h := D0.ScenePrice.comparable x y m enough
    omega
  · interval_cases m <;> cases x <;> cases y <;> decide

theorem spare {w : ℕ} (big : 3 ≤ w) : 3 * Nat.fib (w+1) ≤ 5 * Nat.fib w := by
  obtain ⟨i,hi⟩ : ∃ i, w = i+3 := ⟨w-3,by omega⟩
  rw [hi]
  have a : Nat.fib i ≤ Nat.fib (i+1) := Nat.fib_mono (Nat.le_succ i)
  have b := Nat.fib_add_two (n:=i)
  have c : Nat.fib (i+3) = Nat.fib (i+1) + Nat.fib (i+2) := Nat.fib_add_two
  have e : Nat.fib (i+3+1) = Nat.fib (i+2) + Nat.fib (i+3) := Nat.fib_add_two
  omega

theorem capacity_single (t x : Zone) (K n : ℕ) :
    3 * (Nat.fib (old t x K n + 1) * places x n) < 5 * labels t K n := by
  let w := old t x K n
  by_cases big : 0 < 3*n+K
  · have short := room_short t x K n big
    have large : 3 ≤ w := by
      by_contra! small
      have able : labels t K n ≤ Nat.fib (2+1)*places x n :=
        (subdivision t x K n 2).mp (show w ≤ 2 by omega)
      rw [show Nat.fib (2+1) = 2 by decide] at able
      omega
    have low : Nat.fib w * places x n < labels t K n := by
      by_contra! enough
      have e : w ≤ w-1 := (subdivision t x K n (w-1)).mpr
        (by rwa [Nat.sub_add_cancel (by omega)])
      omega
    have bound := Nat.mul_le_mul_right (places x n) (spare large)
    rw [mul_assoc,mul_assoc] at bound
    exact bound.trans_lt (Nat.mul_lt_mul_of_pos_left low (by decide))
  · have z : n = 0 := by omega
    have j : K = 0 := by omega
    subst n K
    have one : places x 0 = 1 := by cases x <;> decide
    have single : labels t 0 0 = 1 := by cases t <;> decide
    have free : old t x 0 0 = 0 := Nat.eq_zero_of_le_zero ((subdivision t x 0 0 0).mpr
      (by rw [single,one]; decide))
    rw [one,single,free]
    decide

/-- Satisfying the original late comparison at the advertised price
forces a unique possible old prefix. No assumption that the advertised
prefix is possible, no minimality of the actual reader, and no P10. -/
theorem one_block {A : Finset (Orders d s)} (ha : A.Nonempty)
    {x t : Zone} {K n : ℕ}
    (can : Addressable (Completions A K n) (Orders n x × Orders n x) (old t x K n)) :
    ∃ v, A = {v} := by
  have cap := (capacity A x K n _).mp ((old_test A x K n _).mp can)
  have strict := capacity_single t x K n
  have below : A.card * (5 * labels t K n) ≤ 6 * total A K n := by
    rw [total,Finset.mul_sum]
    have h := Finset.sum_le_sum (s:=A) (f:=fun _ => 5*labels t K n)
      (g:=fun v => 6*labels (arriving d s v) K n)
      (fun v _ => comparable_all (3*n+K) t (arriving d s v))
    simpa only [Finset.sum_const,smul_eq_mul] using h
  apply Finset.card_eq_one.mp
  have pos := Finset.card_pos.mpr ha
  by_contra ne
  have wider := Nat.mul_le_mul_right (5*labels t K n) (show 2 ≤ A.card by omega)
  omega

/-- An independently possible matching example suffices once the
original reader fits the single-block budget. There is no requirement
that every execution already have the right displayed name. -/
theorem matched {A : Finset (Orders d s)} {u : Orders d s} (exampleOK : u ∈ A)
    {x : Zone} {K n w : ℕ} (upper : w ≤ old (arriving d s u) x K n)
    (can : Addressable (Completions A K n) (Orders n x × Orders n x) w) :
    A = {u} ∧ w = old (arriving d s u) x K n := by
  have fit := (old_test A x K n w).mp can
  obtain ⟨v,rfl⟩ := one_block ⟨u,exampleOK⟩
    ((old_test _ _ _ _ _).mpr (fit.trans upper))
  have e := Finset.mem_singleton.mp exampleOK
  subst v
  rw [singleton] at fit
  exact ⟨rfl,le_antisymm upper fit⟩

end D0.Origin

#print axioms D0.Origin.size_range
#print axioms D0.Origin.room_short
#print axioms D0.Origin.comparable_all
#print axioms D0.Origin.spare
#print axioms D0.Origin.capacity_single
#print axioms D0.Origin.one_block
#print axioms D0.Origin.matched
