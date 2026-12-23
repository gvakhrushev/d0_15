import FirstMoment

/-! Read the first *and* the remaining paid stretch of exactly the same
waiting excursion. Taking a product of the two readings would discard
all the class information. -/
namespace D0.Independent.Toll
noncomputable section

theorem short_powers : p^8*other^2 = p^6 ∧ p^8*other^4 = p^4 ∧ p^8*other^6 = p^2 := by
  have h : p*other = -1 := by rw [other]; linarith only [root]
  constructor
  · calc
      _ = p^6 * (p*other)^2 := by ring
      _ = _ := by rw [h]; ring
  constructor
  · calc
      _ = p^4 * (p*other)^4 := by ring
      _ = _ := by rw [h]; ring
  · calc
      _ = p^2 * (p*other)^6 := by ring
      _ = _ := by rw [h]; ring

theorem tail_power (i j k : ℤ) : power k j i = p^8 * reversed i j k := by
  obtain ⟨a,b,c⟩ := short_powers
  unfold power reversed
  linear_combination -(i:ℝ)*a - (j:ℝ)*b - (k:ℝ)*c

theorem two_readings {i j k : ℤ} (size : i+j+k = 0) :
    bill i j k = 0 ↔ |power i j k| * |power k j i| < p^8 := by
  rw [← same_zero size,tail_power i j k,← abs_mul,← mul_assoc,mul_comm _ (p^8),mul_assoc,integral]
  let n := U i j k ^ 2 - U i j k * V i j k - V i j k ^ 2
  have hp : 0 < p^8 := pow_pos pos _
  rw [abs_mul,abs_of_pos hp]
  constructor
  · intro e
    obtain ⟨rfl,rfl,rfl⟩ := recover_power size e
    simpa [U,V] using hp
  intro read
  by_contra ne
  have nz : reversed i j k ≠ 0 := by
    intro e
    obtain ⟨rfl,rfl,rfl⟩ := recover_dual size e
    simp [power] at ne
  have d := mul_ne_zero ne nz
  rw [integral] at d
  have hn : n ≠ 0 := by exact_mod_cast d
  have ha : 0 < |n| := abs_pos.mpr hn
  have top : (1:ℤ) ≤ |n| := by omega
  have t : (1:ℝ) ≤ |(n:ℝ)| := by exact_mod_cast top
  exact (le_mul_of_one_le_right hp.le t).not_gt read

/-- In an excursion with m stages after entry, the remaining exponent
is 2*m - f. Its square in power has exponent 4*m - 2*f. -/
theorem remainder (n a : ℕ) (h : a ≤ 8) :
    p^(4*n + 8 - a) / p^(4*n) = p^(8-a) := by
  rw [show 4*n+8-a=4*n+(8-a) by omega,pow_add]
  exact mul_div_cancel_left₀ _ (pow_ne_zero _ pos.ne')

def evenFee := (J 1+J 3)/2-J 2
def oddFee := (J 1-J 3)/2
def evenScale := evenFee/p^4
def oddScale := oddFee/((1+2*p)*p^4)

theorem plus (i j k : ℤ) :
    power i j k + power k j i = p^4*(2*(i+j+k:ℝ)+i+k) := by
  obtain ⟨a,b,c⟩ := powers p root
  unfold power
  rw [c,b,a]
  ring

theorem minus (i j k : ℤ) :
    power i j k - power k j i = ((1+2*p)*p^4)*((i:ℝ)-k) := by
  obtain ⟨a,b,c⟩ := powers p root
  unfold power
  rw [c,b,a]
  linear_combination 6*((i:ℝ)-k)*root

theorem interpolate (i j k : ℤ) :
    bill i j k =
    (J 2 - 2*evenFee)*(i+j+k:ℝ) +
    evenScale * (power i j k + power k j i) +
    oddScale * (power i j k - power k j i) := by
  rw [plus,minus,evenScale,oddScale]
  have hp := pos
  have hn : (1+2*p)*p^4 ≠ 0 := by positivity
  rw [← mul_assoc (evenFee/p^4),div_mul_cancel₀ _ (pow_ne_zero _ pos.ne'),
      ← mul_assoc (oddFee/((1+2*p)*p^4)),div_mul_cancel₀ _ hn]
  unfold bill evenFee oddFee
  ring

theorem error {i j k : ℤ} (size : i+j+k=0) :
    |bill i j k| ≤ (|evenScale|+|oddScale|) * (|power i j k|+|power k j i|) := by
  have h : (i+j+k:ℝ) = 0 := by exact_mod_cast size
  rw [interpolate,h,mul_zero,zero_add,add_mul]
  refine (abs_add_le _ _).trans (add_le_add ?_ ?_) <;> rw [abs_mul]
  · exact mul_le_mul_of_nonneg_left (abs_add_le _ _) (abs_nonneg _)
  exact mul_le_mul_of_nonneg_left (abs_sub _ _) (abs_nonneg _)

end
end D0.Independent.Toll
