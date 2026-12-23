import Projected

/-! Count two ordered pairs of uncancelled marks. The signed
difference is linear, the common denominator controls large readings.
The label law is measured on all current cells including copies. -/
namespace D0.Independent
open scoped BigOperators
noncomputable section

namespace Signs
variable {J : Type} [Fintype J] [Nonempty J] (z : J → ℝ)

def energy := 𝔼 i, (z i)^2
def plus (i : J) := (1+z i)^2
def minus (i : J) := (1-z i)^2
def norm := 𝔼 i, (plus z i + minus z i)
def contrast (w : J → ℝ) := (𝔼 i, w i * (plus z i - minus z i)) / norm z

theorem mass : norm z = 2*(1+energy z) := by
  have eq (i) : plus z i + minus z i = 2 * (1 + (z i)^2) := by unfold plus minus; ring
  simp_rw [norm,eq,← Finset.mul_expect,Finset.expect_add_distrib,Fintype.expect_const,energy]

theorem positive : 0 ≤ energy z :=
  Finset.le_expect Finset.univ_nonempty fun _ _ => sq_nonneg _

theorem linear (w : J → ℝ) : contrast z w = 2 * (𝔼 i, w i * z i) / (1+energy z) := by
  have eq (i) : w i * (plus z i - minus z i) = 4 * (w i * z i) := by
    unfold plus minus
    ring
  simp_rw [contrast,eq,← Finset.mul_expect,mass]
  rw [div_eq_mul_inv,div_eq_mul_inv,mul_inv_rev]
  ring

theorem bound (w : J → ℝ) (h : ∀ i, |w i| ≤ 1) :
    |contrast z w| ≤ 1 ∧ (contrast z w)^2 * energy z ≤ 4 := by
  let a := 𝔼 i, w i * z i
  have var : a^2 ≤ energy z := by
    have u (i) : 2*a*(w i * z i) - a^2 ≤ (z i)^2 := by
      have j := (mul_self_le_mul_self (abs_nonneg _) (h i))
      rw [← sq, sq_abs] at j
      have d : (w i*z i)^2 ≤ (z i)^2 := by
        rw [mul_pow]
        exact mul_le_of_le_one_left (sq_nonneg _) (by simpa using j)
      linarith only [sq_nonneg (w i*z i-a),d]
    have v := Finset.expect_le_expect (s := Finset.univ) fun i _ => u i
    rw [Finset.expect_sub_distrib,← Finset.mul_expect,Fintype.expect_const] at v
    change 2*a*a - a^2 ≤ energy z at v
    linarith
  have e := positive z
  have p : 0 < 1+energy z := by positivity
  rw [linear]
  change |2*a/(1 + energy z)| ≤ 1 ∧ (2*a/(1 + energy z))^2 * energy z ≤ 4
  constructor
  · rw [abs_div,abs_of_pos p,div_le_iff₀ p,one_mul]
    exact abs_le.mpr ⟨by linarith [sq_nonneg (1+a)],by linarith [sq_nonneg (1-a)]⟩
  rw [div_pow,div_mul_eq_mul_div,div_le_iff₀ (by positivity : 0 < (1+energy z)^2)]
  linarith only [e,mul_le_mul_of_nonneg_right var e,show (0:ℝ) ≤ 1 from zero_le_one]

end Signs

/-- All tests of the joint two-sign measurement satisfy the two upper
bounds. A fixed positive scale, itself an occupied reading, supplies a
concrete choice if only existence is requested. -/
structure Meter where
  energy : ℕ → ℝ
  pos : ∀ n, 0 ≤ energy n
  mark : ℕ → ℝ
  bounded : ∀ n, |mark n| ≤ 1
  limits : ∀ n, (mark n)^2 * energy n ≤ 4

def Signs.meter {J : ℕ → Type} [∀ n, Fintype (J n)] [∀ n, Nonempty (J n)]
    (z : ∀ n, J n → ℝ) (w : ∀ n, J n → ℝ) (h : ∀ n i, |w n i| ≤ 1) : Meter where
  energy n := Signs.energy (z n)
  pos n := Signs.positive (z n)
  mark n := Signs.contrast (z n) (w n)
  bounded n := (Signs.bound _ _ (h n)).1
  limits n := (Signs.bound _ _ (h n)).2

end
end D0.Independent
