import Recheck

/-!
Birth coordinates, newest letter first, false = A and true = B.
Column w at delay d carries the prefix preceding the last B.
Only labels shorter than the full word occur. The earlier issue is
a separate block and acquires the product of all fresh amplitudes.
-/
namespace D0.Independent.Recheck.Birth
noncomputable section

def v (p : ℝ) (x : Bool) := if x then p else Real.sqrt p
def k (p : ℝ) (x : Bool) := if x then Real.sqrt p else -p

def amplitude (p : ℝ) : List Bool → ℝ
  | [] => 1
  | a :: w => v p a * amplitude p w

theorem append (p : ℝ) (x y : List Bool) :
    amplitude p (x ++ y) = amplitude p x * amplitude p y := by
  induction x with
  | nil => simp [amplitude]
  | cons a x ih => simp [amplitude,ih,mul_assoc]

/-- The contribution of each birth to Q R, followed by d more Q's.
There is one coordinate for each retained prefix of a waiting B. -/
def column (p : ℝ) (d : ℕ) (i : List Bool) : List Bool → ℝ
  | [] => 0
  | b :: w => v p b * column p d i w +
    if i = List.replicate d true ++ w then p^d * Real.sqrt p * k p b else 0

theorem step (p : ℝ) (d : ℕ) (i w : List Bool) :
    column p (d+1) (true::i) w = p * column p d i w := by
  induction w with
  | nil => simp [column]
  | cons a w ih =>
    simp only [column,List.replicate_succ,List.cons_append,List.cons.injEq,true_and,ih,pow_succ]
    split <;> ring

theorem absent (p : ℝ) (d : ℕ) (i w : List Bool) (n : d+w.length ≤ i.length) :
    column p d i w = 0 := by
  induction w with
  | nil => simp [column]
  | cons a w ih =>
    have z : i ≠ List.replicate d true ++ w := by
      intro e
      simp [e] at n
    rw [column,if_neg z,ih (by simp at n; omega)]
    ring

/-- The last d details have already met the full delivery.
Only earlier coordinates can survive. -/
theorem earlier (p : ℝ) (d : ℕ) (i s w : List Bool)
    (cut : i.length < d + w.length) :
    column p d i (s ++ w) = amplitude p s * column p d i w := by
  induction s with
  | nil => simp [amplitude]
  | cons a s ih =>
    have z : i ≠ List.replicate d true ++ (s ++ w) := by
      intro e
      simp [e] at cut
    rw [List.cons_append,column,if_neg z,ih,amplitude]
    ring

def suffix (m s : Bool) := [m,!m,s,!s]

theorem mass {p : ℝ} (h : 0 ≤ p) (m s : Bool) :
    amplitude p (suffix m s) = p^3 := by
  have key := Real.sq_sqrt h
  cases m <;> cases s <;> simp [suffix,amplitude,v] <;>
    linear_combination p^2 * key

theorem firstPart {p : ℝ} (h : 0 ≤ p) (m s : Bool) (i w : List Bool)
    (cut : i.length < (suffix m s ++ w).length) :
    column p 4 i (suffix m s ++ w) = p^3 * column p 4 i w := by
  rw [earlier p 4 i _ w (by simp [suffix] at cut; omega), mass h]

theorem last {p : ℝ} (h : 0 ≤ p) (m s a : Bool) (w : List Bool) :
    column p 4 (List.replicate 4 true ++ w) (suffix m s ++ a::w) =
      p^3 * (p^4 * Real.sqrt p * k p a) := by
  rw [firstPart h _ _ _ _ (by simp [suffix]),column,
    if_pos rfl,absent _ _ _ _ (by simp; omega)]
  ring

theorem power {p : ℝ} (h : 0 ≤ p) (hi : p ≤ 1) (m s a : Bool) (w : List Bool) :
    p^17 ≤ (column p 4 (List.replicate 4 true ++ w) (suffix m s ++ a::w))^2 := by
  rw [last h]
  have e : p^2 ≤ (k p a)^2 := by
    cases a
    · simp [k]
    · simp only [k,if_true,Real.sq_sqrt h]; exact pow_le_of_le_one h hi (by decide)
  simp only [mul_pow,Real.sq_sqrt h]
  convert mul_le_mul_of_nonneg_left e (show 0 ≤ p^6 * (p^8*p) by positivity) using 1 <;> ring

end
end D0.Independent.Recheck.Birth
