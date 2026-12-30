import Mathlib.Tactic
import Mathlib.NumberTheory.Real.GoldenRatio
import Mathlib.Topology.Instances.AddCircle.DenseSubgroup

/-! An irrational rotation from the actual splitter. Work at twice the
angle to use just the two real embeddings of the quadratic field. -/
set_option autoImplicit false
noncomputable section
open Real
namespace D0Audit.Splitter

private def wave (x : ℝ) : ℕ → ℝ
  | 0 => 1
  | 1 => x
  | n + 2 => 2 * x * wave x (n+1) - wave x n

private theorem wave_cos (r : ℝ) (n : ℕ) : wave (cos r) n = cos (n * r) := by
  induction n using Nat.twoStepInduction with
  | zero => simp [wave]
  | one => simp [wave]
  | more n h₀ h₁ =>
    rw [wave, h₀, h₁]
    have a := two_mul_cos_mul_cos (((n + 1 : ℕ) : ℝ) * r) r
    rw [show ((n + 1 : ℕ) : ℝ) * r - r = n * r by push_cast; ring,
        show ((n + 1 : ℕ) : ℝ) * r + r = ((n + 2 : ℕ) : ℝ) * r by push_cast; ring] at a
    linarith

private theorem wave_big {x : ℝ} (hx : x < -1) (n : ℕ) :
    1 ≤ |wave x n| ∧ |wave x n| < |wave x (n+1)| := by
  induction n with
  | zero =>
    simp only [wave, abs_one, abs_of_neg (show x < 0 by linarith)]
    exact ⟨le_rfl, by linarith⟩
  | succ n ih =>
    have pos : 0 < |wave x (n+1)| := by linarith [ih.1, ih.2]
    have gx : 1 < |x| := by rw [abs_of_neg (by linarith : x < 0)]; linarith
    refine ⟨ih.1.trans ih.2.le, ?_⟩
    conv_rhs => arg 1; rw [wave]
    have h := abs_sub_abs_le_abs_sub (2*x*wave x (n+1)) (wave x n)
    rw [abs_mul, abs_mul, abs_of_pos (by norm_num : (0:ℝ)<2)] at h
    nlinarith [ih.2, mul_lt_mul_of_pos_right gx pos]

private theorem common_coeff (n : ℕ) : ∃ a b : ℤ,
    ∀ x : ℝ, x^2+4*x=1 → wave x n = a + b*x := by
  induction n using Nat.twoStepInduction with
  | zero => exact ⟨1,0,fun x _ => by simp [wave]⟩
  | one => exact ⟨0,1,fun x _ => by simp [wave]⟩
  | more n h₀ h₁ =>
    obtain ⟨a,b,f⟩ := h₀
    obtain ⟨c,d,g⟩ := h₁
    refine ⟨2*d-a, 2*c-8*d-b, ?_⟩
    intro x rel
    rw [wave, g x rel, f x rel]
    push_cast
    linear_combination 2*(d:ℝ)*rel

/-- A periodic angle would make the same cosine polynomial equal to 1
at an argument below -1. -/
theorem irrational_angle {θ p : ℝ} (hp : 0 < p) (root : p + p^2 = 1)
    (square : cos θ ^ 2 = p) : Irrational (θ / (2*π)) := by
  have hp' : p = goldenRatio - 1 := by
    have h : (p - (goldenRatio - 1)) * (p + goldenRatio) = 0 := by
      nlinarith [goldenRatio_sq]
    exact sub_eq_zero.mp ((mul_eq_zero.mp h).resolve_right (add_pos hp goldenRatio_pos).ne')
  have base : cos (2*θ) = 2*goldenRatio - 3 := by rw [cos_two_mul, square, hp']; ring
  rintro ⟨q, rat⟩
  let n := q.den
  have pos : 0 < n := q.den_pos
  have turn : (n : ℝ) * (2*θ) = ((2*q.num : ℤ) : ℝ) * (2*π) := by
    have eps := (eq_div_iff (by positivity : (2:ℝ)*π ≠ 0)).mp rat
    rw [Rat.cast_def] at eps
    have ne : (q.den : ℝ) ≠ 0 := by exact_mod_cast q.den_ne_zero
    dsimp [n]
    rw [← eps]
    push_cast
    field_simp
  have periodic : wave (cos (2*θ)) n = 1 := by
    rw [wave_cos, turn, cos_int_mul_two_pi]
  obtain ⟨a,b,formula⟩ := common_coeff n
  rw [base, formula _ (by nlinarith [goldenRatio_sq])] at periodic
  have vanish : b = 0 := by
    by_contra hb
    apply goldenRatio_irrational
    refine ⟨((1-a:ℚ) / b + 3) / 2, ?_⟩
    push_cast
    have ne : (b : ℝ) ≠ 0 := by exact_mod_cast hb
    field_simp
    unfold goldenRatio at periodic
    linarith
  have bad : wave (2*goldenConj-3) n = 1 := by
    rw [formula _ (by nlinarith [goldenConj_sq])]
    simpa [vanish] using periodic
  obtain ⟨k, hk⟩ := Nat.exists_eq_succ_of_ne_zero pos.ne'
  have big := wave_big (show 2*goldenConj-3 < -1 by linarith [goldenConj_neg]) k
  rw [hk] at bad
  rw [bad, abs_one] at big
  exact (not_le.mpr big.2) big.1

theorem golden_dense {t p : ℝ} (ht : 0 < t) (hp : 0 < p)
    (root : p + p^2 = 1) (square : t^2 = p) :
    ∃ θ, cos θ = t ∧ sin θ = p ∧
      Dense (AddSubgroup.closure {θ, 2*π} : Set ℝ) := by
  have co : cos (arccos t) = t := cos_arccos (by linarith) (by nlinarith)
  refine ⟨arccos t, co, ?_, dense_addSubgroupClosure_pair_iff.mpr
    (irrational_angle hp root (by rw [co, square]))⟩
  rw [sin_arccos, square, show 1-p=p^2 by linarith, sqrt_sq hp.le]

end D0Audit.Splitter
