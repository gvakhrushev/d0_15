import TailPower

/-!
An explicit sequence of three-column redistributions. The signal mismatch
is of order reciprocal height, while the true price mismatch grows linearly.
Every power and logarithm below is the one occurring in the clock.
-/
namespace D0.Independent.Toll
noncomputable section

def gap (k : ℕ) := J k - J 2 - (p^(2*k) - p^4) / num p 2

theorem above (k : ℕ) (h : p^(2*k) ≠ p^4) : 0 < gap k := by
  have hk := positive k
  have ht := positive 2
  have e : num p k / num p 2 ≠ 1 := by
    rw [Ne, div_eq_iff ht.ne',one_mul]
    unfold num
    exact fun q => h (by change scale - p^(2*k) = scale - p^4 at q; linarith)
  have r := Real.log_lt_sub_one_of_pos (div_pos hk ht) e
  rw [Real.log_div hk.ne' ht.ne'] at r
  have a : num p k / num p 2 - 1 = -((p^(2*k) - p^4) / num p 2) := by
    field_simp
    unfold num
    ring
  rw [a] at r
  rw [gap,amount,amount]
  linarith

def margin := min (gap 1) (gap 3)

theorem distinct : p^2-p^4 = p^3 ∧ p^4-p^6 = p^5 ∧ p^3-p^5 = p^4 := by
  refine ⟨?_,?_,?_⟩
  · linear_combination -p^2 * root
  · linear_combination -p^4 * root
  linear_combination -p^3 * root

theorem margin_pos : 0 < margin := by
  rw [margin,lt_min_iff]
  have t := pos
  refine ⟨above 1 ?_,above 3 ?_⟩
  · change p^2 ≠ p^4
    intro e
    linarith [pow_pos t 3,distinct.1]
  change p^6 ≠ p^4
  intro e
  have h := pow_pos t 5
  linarith [distinct.2.1]

def forward (a b : ℤ) := power a (-(a+b)) b
def price (a b : ℤ) := bill a (-(a+b)) b

theorem first (a b : ℤ) : forward a b = a*p^3 - b*p^5 := by
  unfold forward power
  push_cast
  linear_combination (a:ℝ)*distinct.1 - (b:ℝ)*distinct.2.1

theorem split (a b : ℤ) :
    price a b = forward a b / num p 2 + a*gap 1 + b*gap 3 := by
  unfold price forward bill power gap
  push_cast
  ring

theorem large {a b : ℤ} (ha : 0 ≤ a) (hb : 0 ≤ b) (h : 0 < forward a b) :
    margin * ((a:ℝ)+b) < price a b := by
  have s : (0:ℝ) ≤ a := by exact_mod_cast ha
  have t : (0:ℝ) ≤ b := by exact_mod_cast hb
  rw [split,margin]
  linarith only [div_pos h (positive 2),mul_le_mul_of_nonneg_left
    (min_le_left (gap 1) (gap 3)) s, mul_le_mul_of_nonneg_left
    (min_le_right (gap 1) (gap 3)) t]

def indices : ℕ → ℤ × ℤ
  | 0 => (1,1)
  | n+1 => let z := indices n; (z.2,3*z.2-z.1)

theorem grow (n : ℕ) : 0 < (indices n).1 ∧ (indices n).1 ≤ (indices n).2 ∧
    (n:ℤ)+1 ≤ (indices n).2 := by
  induction n with
  | zero => simp [indices]
  | succ n ih =>
    simp only [indices,Nat.cast_succ]
    omega

theorem unit (a b : ℤ) :
    forward b (3*b-a) = p^2*forward a b ∧
      forward (3*b-a) b * p^2 = forward b a := by
  have e : p^4-3*p^2+1=0 := by
    linear_combination (p^2-p-1)*root
  simp only [first,Int.cast_mul,Int.cast_ofNat,Int.cast_sub]
  constructor
  · linear_combination (b:ℝ)*p^3*e
  linear_combination -(b:ℝ)*p^3*e

theorem both (n : ℕ) :
    let a := (indices n).1
    let b := (indices n).2
    0 < forward a b ∧ forward a b * forward b a = p^8 := by
  induction n with
  | zero =>
    simp only [indices,first,Int.cast_one,one_mul,distinct.2.2]
    exact ⟨pow_pos pos _,by ring⟩
  | succ n ih =>
    simp only [indices]
    rw [(unit _ _).1]
    exact ⟨mul_pos (pow_pos pos _) ih.1, by
      rw [mul_comm (p^2),mul_assoc, mul_comm (p^2), (unit _ _).2]
      exact ih.2⟩

theorem sharp (n : ℕ) :
    let a := (indices n).1
    let b := (indices n).2
    (n:ℤ)+1 ≤ a+b ∧ 0 < forward a b ∧
    forward a b * (a+b:ℝ) ≤ 2*p^4 ∧
    margin*((a:ℝ)+b) < price a b := by
  obtain ⟨ha,hb,hc⟩ := grow n
  have h := (both n).1
  refine ⟨by omega,h,?_,large ha.le (by omega) h⟩
  let a := (indices n).1
  let b := (indices n).2
  have less : (a:ℝ) ≤ b := by exact_mod_cast hb
  have le : p^4*((a:ℝ)+b) ≤ 2*forward b a := by
    rw [first]
    have t := pos
    linarith only [mul_nonneg (sub_nonneg.mpr less) (pow_pos t 4).le,
      mul_nonneg (sub_nonneg.mpr less) (pow_pos t 5).le,
      congrArg ((b:ℝ)*·) distinct.2.2]
  have he : forward a b * forward b a = p^8 := (both n).2
  apply le_of_mul_le_mul_left _ (pow_pos pos 4)
  change p^4*(forward a b*((a:ℝ)+b)) ≤ _
  linarith only [mul_le_mul_of_nonneg_left le h.le,he]

end
end D0.Independent.Toll
