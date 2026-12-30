import Ports
import Direct

/-!
A single further service settles the remaining price on either channel.
The estimates are on the actual count recurrence and both clocks use
the same isolated roots as in Direct. No finite-horizon extrapolation.
-/
noncomputable section
namespace D0.Spot
open D0.Stationary D0.ScenePrice

variable {p r k : ℝ} (h : Scale p r k)
include h

theorem lower_entries : ∀ n, 0 < n → 1.05*r^n ≤ (entries n .a : ℝ) := by
  have rhs (i : ℕ) : r^i ≤ (21.84:ℝ)^i :=
    pow_le_pow_left₀ (by linarith [h.left]) h.right.le _
  have go : ∀ n, 2 ≤ n → 1.05*r^n ≤ (entries n .a : ℝ) := by
    apply three
    · have s := rhs 2
      norm_num [entries,D0.Fourteen.counts] at *
      linarith
    · have s := rhs 3
      norm_num [entries,D0.Fourteen.counts] at *
      linarith
    · have s := rhs 4
      norm_num [entries,D0.Fourteen.counts] at *
      linarith
    · intro i _ lo hi
      rw [step_three,pow_add,h.root]
      rw [pow_succ] at hi
      push_cast
      linarith
  intro n hn
  by_cases e : n=1
  · subst n
    norm_num [entries,D0.Fourteen.counts]
    linarith [h.right]
  exact go n (by omega)

theorem cheap_fib (m : ℕ) (hm : 6 ≤ m) :
    (Nat.fib (m+2) : ℝ) ≤ 1.175*p^m := by
  have eq : ∀ i : ℕ, p^(i+2) = p^(i+1)+p^i := by
    intro i
    rw [pow_add,h.golden,pow_succ]
    ring
  obtain ⟨j,rfl⟩ := Nat.exists_eq_add_of_le hm
  clear hm
  induction j using Nat.twoStepInduction with
  | zero =>
    have a := pow_le_pow_left₀ (by norm_num) h.lo.le 6
    norm_num
    linarith
  | one =>
    have a := pow_le_pow_left₀ (by norm_num) h.lo.le 7
    norm_num
    linarith
  | more j a b =>
    rw [show 6+(j+2)=6+j+2 by omega,eq,Nat.fib_add_two (n := 6+j+2)]
    rw [show 6+(j+1)=6+j+1 by omega,show 6+j+1+2=6+j+2+1 by omega] at b
    push_cast
    linarith! only [a,b]

/-- The single and paired computations use the same numerical implication.
m is the integer part of the clock, certified by the two power bounds. -/
theorem isolated {x r0 c : ℝ} {m a b t : ℕ}
    (hm : 6 ≤ m) (hc : 0 < c) (hr : 0 < r0)
    (low : p^m ≤ x) (short : a < m)
    (first : c*x ≤ (Nat.fib (a+3) : ℝ))
    (next : c*(x*r0) ≤ (Nat.fib (b+3) : ℝ))
    (small : 1.175*r0 < c*p^(t+1)) (big : 1.175*p^t < c*r0) :
    x*r0 < p^(m+t+1) ∧ m+t ≤ b := by
  have pp : 0 < p := by linarith [h.lo]
  have top (v w : ℕ) (bound : v < w) (six : 6 ≤ w) :
      (Nat.fib (v+3) : ℝ) ≤ 1.175*p^w := by
    have e : (Nat.fib (v+3) : ℝ) ≤ Nat.fib (w+2) := by
      exact_mod_cast Nat.fib_mono (show v+3 ≤ w+2 by omega)
    exact e.trans (cheap_fib h _ six)
  constructor
  · apply lt_of_mul_lt_mul_left _ hc.le
    calc
      c*(x*r0) = (c*x)*r0 := by ring
      _ ≤ 1.175*p^m*r0 := mul_le_mul_of_nonneg_right
        (first.trans (top a m short hm)) hr.le
      _ = p^m*(1.175*r0) := by ring
      _ < p^m*(c*p^(t+1)) := mul_lt_mul_of_pos_left small (pow_pos pp _)
      _ = c*p^(m+t+1) := by rw [Nat.add_assoc, pow_add]; ring
  · by_contra! fail
    have contradict : 1.175*p^(m+t) < c*(x*r0) := by
      calc
        _ = p^m*(1.175*p^t) := by rw [pow_add]; ring
        _ < p^m*(c*r0) := mul_lt_mul_of_pos_left big (pow_pos pp _)
        _ ≤ x*(c*r0) := mul_le_mul_of_nonneg_right low (mul_pos hc hr).le
        _ = _ := by ring
    exact contradict.not_ge (next.trans (top _ _ fail (by omega)))

/-- If a cheaper raw stop is possible, the next clock deadline is at most
six units later and that very next deadline is tight. -/
theorem single {n m : ℕ} (hn : 0 < n) (hm : 6 ≤ m)
    (lo : p^m ≤ r^n) (short : price .a n < m) :
    r^(n+1) < p^(m+6+1) ∧ m+6 ≤ price .a (n+1) := by
  have first : (entries n .a : ℝ) ≤ Nat.fib (price .a n+3) := by exact_mod_cast fits .a n
  have next : (entries (n+1) .a : ℝ) ≤ Nat.fib (price .a (n+1)+3) := by
    exact_mod_cast fits .a (n+1)
  have pos : 0 < r := by linarith [h.left]
  have l := (lower_entries h _ (Nat.succ_pos n)).trans next
  rw [pow_succ] at l ⊢
  apply isolated h hm (by norm_num : (0:ℝ)<1.05) pos lo short
    ((lower_entries h n hn).trans first) l
  · have a := pow_le_pow_left₀ (by norm_num) h.lo.le 7
    linarith [h.right]
  · have a := pow_le_pow_left₀ (by linarith [h.lo]) h.hi.le 6
    linarith [h.left]

theorem pair {n m : ℕ} (hn : 0 < n) (hm : 6 ≤ m)
    (lo : p^m ≤ (r^n)^2) (short : D0.Shared.joint .a n < m) :
    (r^(n+1))^2 < p^(m+12+1) ∧ m+12 ≤ D0.Shared.joint .a (n+1) := by
  have sq (i : ℕ) (hi : 0 < i) :
      1.05^2*(r^i)^2 ≤ (Nat.fib (D0.Shared.joint .a i+3) : ℝ) := by
    have q := lower_entries h i hi
    have a := pow_le_pow_left₀ (show (0:ℝ) ≤ 1.05*r^i by
      have : 0 < r := by linarith [h.left]
      positivity) q 2
    rw [mul_pow] at a
    apply a.trans
    rw [sq]
    exact_mod_cast D0.Shared.covers (.a,.a) i
  have pos : 0 < r := by linarith [h.left]
  have l := sq _ (Nat.succ_pos n)
  rw [pow_succ r n,mul_pow] at l ⊢
  apply isolated h hm (by norm_num : (0:ℝ)<1.05^2) (pow_pos pos _) lo short (sq n hn) l
  · have a := pow_le_pow_left₀ (by norm_num) h.lo.le 13
    have b := pow_le_pow_left₀ pos.le h.right.le 2
    linarith
  · have a := pow_le_pow_left₀ (by linarith [h.lo]) h.hi.le 12
    have b := pow_le_pow_left₀ (by norm_num) h.left.le 2
    linarith

#print axioms lower_entries
#print axioms cheap_fib
#print axioms isolated
#print axioms single
#print axioms pair
end D0.Spot
