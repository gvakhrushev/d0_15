import SharedAccount
import SceneRate

/-!
Use the same aggregate work on two old-input ports. No tick can be
read twice. The opportunities may be tested separately, with only
one two-tick preparation per interrogation.
-/
noncomputable section
namespace D0.Shared
open D0.ScenePrice
open D0.Stationary

abbrev joint (s : Zone) := fee (s,s)
def left (s : Zone) (n : ℕ) := joint s n / 2
def right (s : Zone) (n : ℕ) := joint s n - left s n

theorem allocation (s : Zone) (n : ℕ) : left s n + right s n = joint s n := by
  unfold right left
  omega

theorem funds_two (s u : Zone) (i j : ℕ) (root : i = 0 → u = s) :
    joint s i + 2 * price u j ≤ joint s (i+j) := by
  have h : 2 * price u j ≤ fee (u,u) j := by
    simpa only [two_mul] using separate_le (u,u) j
  by_cases begin : i = 0
  · subst i
    simpa [root rfl,joint] using h
  · exact (Nat.add_le_add_left h _).trans (join (Nat.pos_of_ne_zero begin) _ _)

theorem port_windows (s : Zone) (z : ℕ → Zone) (hz : z 0 = s) (d : ℕ) :
    Solvent (left s) z d ∧ Solvent (right s) z d := by
  have h : ∀ t ≤ d, joint s t + 2*price (z t) (d-t) ≤ joint s d := by
    intro t ht
    have g := funds_two s (z t) t (d-t) (by intro e; rw [e,hz])
    rw [Nat.add_sub_of_le ht] at g
    exact g
  constructor <;> intro t ht <;> have h' := h t ht
  · unfold left
    omega
  · unfold right left
    omega

variable {p r k : ℝ} (h : Scale p r k)
include h

theorem upper_count (s : Zone) : ∀ n, 2 ≤ n → 40*(entries n s : ℝ) ≤ 43*r^n := by
  apply three
  · have rr := pow_le_pow_left₀ (by norm_num) h.left.le 2
    cases s <;> norm_num [entries,D0.Fourteen.counts] <;> linarith
  · rw [h.root]
    cases s <;> norm_num [entries,D0.Fourteen.counts] <;> linarith [h.left]
  · have rr := pow_le_pow_left₀ (by norm_num) h.left.le 4
    cases s <;> norm_num [entries,D0.Fourteen.counts] <;> linarith
  · intro n _ a b
    rw [step_three, pow_add r n 3,h.root]
    rw [pow_succ] at b
    push_cast
    linarith

theorem joint_rate {n : ℕ} (hn : 0 < n) (s : Zone) :
    (joint s n : ℝ) < 2 * (k*n) := by
  by_cases small : n = 1
  · subst n
    have hk := (strict_gap h .a 1 (by omega)).1
    rw [first.1] at hk
    push_cast at hk ⊢
    have low : joint s 1 ≤ 12 := short (by decide) (by decide) (s,s)
    have low' : (joint s 1 : ℝ) ≤ 12 := by exact_mod_cast low
    linarith
  have coeff := upper_count h s n (by omega)
  have pos : 0 < r := by linarith [h.left]
  have sq := pow_le_pow_left₀ (by positivity) coeff 2
  let a := fee (s,s) n
  have gap : (Nat.fib (a+2) : ℝ) < (entries n s : ℝ)*(entries n s : ℝ) := by
    exact_mod_cast shortage hn (s,s)
  have p5 : 5 ≤ a := by
    have hh : 12 ≤ a := twelve hn _
    omega
  have cost := (fib_est h a p5).1
  have p1 : 1 < p := by linarith [h.lo]
  have pp : 0 < p := by linarith
  by_contra! cheap
  have dispute := Real.rpow_le_rpow_of_exponent_le p1.le cheap
  rw [mul_comm (2:ℝ),Real.rpow_mul pp.le,Real.rpow_two,Real.rpow_mul pp.le,
    h.rate,Real.rpow_natCast,Real.rpow_natCast] at dispute
  change (r ^ n)^2 ≤ p^a at dispute
  have nonneg := sq_nonneg (r^n)
  linarith

/-- Any allocation satisfying the old single-side tests. No 1/2
split assumption. Real ports still need the actual reading permissions. -/
theorem independent {n l u : ℕ} {s : Zone} (hn : 0 < n)
    (once : l + u ≤ joint s n) (firstStop : price s n ≤ l)
    (secondStop : price s n ≤ u) :
    |(l:ℝ)-k*n| < 2 ∧ |(u:ℝ)-k*n| < 2 := by
  have curr := joint_rate h hn s
  have lo := (strict_gap h s n hn).2
  have x : (l:ℝ)+u ≤ joint s n := by exact_mod_cast once
  have y : (price s n : ℝ) ≤ l := by exact_mod_cast firstStop
  have z : (price s n : ℝ) ≤ u := by exact_mod_cast secondStop
  rw [abs_lt,abs_lt]
  constructor <;> constructor <;> linarith

#print axioms allocation
#print axioms port_windows
#print axioms upper_count
#print axioms joint_rate
#print axioms independent
end D0.Shared
