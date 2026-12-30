import Application

/-!
A bounded relation, not a function. Each of two physical transfers
translates whichever point is actually present. After wrapping, any
error in the price of a transfer builds up. Once the transfer is priced,
any error in an arbitrary input survives all the way to an old question.
-/
set_option autoImplicit false
noncomputable section
open Set
namespace D0Audit.Splitter

structure Shift (F : ℝ → ℝ → Prop) (x q : ℝ) : Prop where
  pos : 0 ≤ x
  up : ∀ {r y}, F r y → r + x ≤ 1 → F (r + x) (y + q)
  down : ∀ {r y}, F r y → x ≤ r → F (r - x) (y - q)

namespace Shift
variable {F : ℝ → ℝ → Prop} {x q u v C r y : ℝ}

theorem add (a : Shift F x q) (b : Shift F u v) : Shift F (x + u) (q + v) where
  pos := add_nonneg a.pos b.pos
  up := by
    intro r y h small
    rw [← add_assoc, ← add_assoc]
    exact b.up (a.up h (by linarith [b.pos])) (by linarith)
  down := by
    intro r y h big
    rw [← sub_sub, ← sub_sub]
    exact b.down (a.down h (by linarith [b.pos])) (by linarith)

variable (a : Shift F x q) (b : Shift F (1 - x) (C - q))
include a b

/-- Signed turns with integral bookkeeping. One of the two directions
fits the remaining interval. No choice of a target response is needed. -/
theorem turns (h : F r y) (n : ℤ) :
    ∃ m : ℤ, F (r + n*x + m) (y + n*q + m*C) := by
  induction n using Int.induction_on with
  | zero => exact ⟨0, by simpa⟩
  | succ n ih =>
    obtain ⟨m, hm⟩ := ih
    by_cases low : (r + (n:ℝ)*x + m) + x ≤ 1
    · refine ⟨m, ?_⟩
      push_cast
      convert a.up hm (by push_cast; exact low) using 1 <;> push_cast <;> ring
    · refine ⟨m - 1, ?_⟩
      push_cast
      convert b.down hm (by push_cast; linarith) using 1 <;> push_cast <;> ring
  | pred n ih =>
    obtain ⟨m, hm⟩ := ih
    by_cases high : x ≤ r + -(n:ℝ)*x + m
    · refine ⟨m, ?_⟩
      push_cast
      convert a.down hm (by push_cast; exact high) using 1 <;> push_cast <;> ring
    · refine ⟨m + 1, ?_⟩
      push_cast
      convert b.up hm (by push_cast; linarith) using 1 <;> push_cast <;> ring

theorem price (bounds : ∀ {s w}, F s w → s ∈ Icc (0:ℝ) 1 ∧ w ∈ Icc (0:ℝ) 1)
    (h : F r y) : q = C*x := by
  by_contra bad
  have pos := abs_pos.mpr (sub_ne_zero.mpr bad)
  obtain ⟨n, big⟩ := exists_nat_gt ((1 + |C| + |y - C*r|) / |q - C*x|)
  obtain ⟨m, hm⟩ := a.turns b h n
  push_cast at hm
  obtain ⟨⟨sr, sr'⟩, ⟨sw, sw'⟩⟩ := bounds hm
  apply (not_le.mpr ((div_lt_iff₀ pos).mp big))
  calc
    (n:ℝ)*|q - C*x| = |(y + n*q + m*C - C*(r + n*x + m)) - (y - C*r)| := by
      rw [← Nat.abs_cast (R := ℝ) n, ← abs_mul]
      congr 1
      rw [Nat.abs_cast]
      ring
    _ ≤ _ := abs_sub _ _
    _ ≤ 1 + |C| + |y - C*r| := by
      apply add_le_add_left
      refine (abs_sub _ _).trans ?_
      rw [abs_of_nonneg sw, abs_mul, abs_of_nonneg sr]
      exact add_le_add sw' (mul_le_of_le_one_right (abs_nonneg _) sr')

theorem interior (range : ∀ {s w}, F s w → s ∈ Icc (0:ℝ) 1)
    (h : F r y) (cost : q = C*x) (n m : ℤ) (inside : r + n*x + m ∈ Ioo (0:ℝ) 1) :
    F (r + n*x + m) (y + C*((r + n*x + m) - r)) := by
  obtain ⟨k, hk⟩ := a.turns b h n
  obtain ⟨lo, hi⟩ := range hk
  obtain ⟨l, u⟩ := inside
  have le : k < m + 1 := by exact_mod_cast (show (k:ℝ) < m + (1:ℝ) by linarith)
  have ge : m < k + 1 := by exact_mod_cast (show (m:ℝ) < k + (1:ℝ) by linarith)
  rw [show m = k by omega]
  rw [cost] at hk
  convert hk using 1
  ring

/-- It suffices to read the right endpoint. The second contradiction
does not require reading the arbitrary input or any intervening state. -/
theorem forced (bounds : ∀ {s w}, F s w → s ∈ Icc (0:ℝ) 1 ∧ w ∈ Icc (0:ℝ) 1)
    (closed : IsClosed {z : ℝ × ℝ | F z.1 z.2}) (irr : Irrational x)
    {Y : ℝ} (endpt : ∀ {w}, F 1 w → w = Y) (h : F r y) : y = Y - C + C*r := by
  have cost := a.price b bounds h
  have dense : Dense (AddSubgroup.closure {x, (1:ℝ)} : Set ℝ) :=
    dense_addSubgroupClosure_pair_iff.mpr (by simpa)
  have closed' : IsClosed {s : ℝ | F s (y + C*(s - r))} :=
    closed.preimage (f := fun s : ℝ => (s, y + C*(s - r))) (by fun_prop)
  have key : F 1 (y + C*(1-r)) := by
    apply (show closure {s : ℝ | F s (y + C*(s-r))} ⊆ {s : ℝ | F s (y + C*(s-r))}
      from closure_minimal (by exact Set.Subset.rfl) closed')
    apply Metric.mem_closure_iff.mpr
    intro ε pos
    obtain ⟨d, hd, lo, hi⟩ := dense.exists_between (show max (-r) (1-r-ε) < 1-r by
      exact max_lt (by linarith) (by linarith))
    obtain ⟨n,m,e⟩ := AddSubgroup.mem_closure_pair.mp hd
    rw [zsmul_eq_mul, zsmul_eq_mul, mul_one] at e
    obtain ⟨lo', lo''⟩ := max_lt_iff.mp lo
    refine ⟨r + n*x + m, a.interior b (fun hf => (bounds hf).1) h cost n m
      ⟨by linarith, by linarith⟩, ?_⟩
    rw [Real.dist_eq, abs_lt]
    constructor <;> linarith
  linarith [endpt key]

end Shift
end D0Audit.Splitter
