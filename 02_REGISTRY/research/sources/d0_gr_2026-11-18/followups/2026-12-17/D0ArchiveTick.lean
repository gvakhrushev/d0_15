import Mathlib.Analysis.Matrix.Order
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.Ring
import Mathlib.Tactic.LinearCombination

namespace D0ArchiveTick

open Matrix

section
variable {ι κ : Type*} [Fintype ι] [DecidableEq ι] [Fintype κ]

theorem archive_obstruction (G : Matrix ι κ ℝ) (B : Matrix ι ι ℝ)
    (h : B * Bᴴ + G * Gᴴ = 1) :
    (Gᴴ * B) * (Gᴴ * B)ᴴ = Gᴴ * G - (Gᴴ * G) * (Gᴴ * G) := by
  have hb : B * Bᴴ = 1 - G * Gᴴ := eq_sub_of_add_eq h
  rw [conjTranspose_mul, conjTranspose_conjTranspose]
  simp only [Matrix.mul_assoc]
  rw [← Matrix.mul_assoc B, hb, Matrix.sub_mul, Matrix.one_mul, Matrix.mul_sub]
  simp only [Matrix.mul_assoc]

theorem fixed_exits (G : Matrix ι κ ℝ) (B : Matrix ι ι ℝ) (M : Matrix κ ι ℝ)
    (t : ℝ) (ht : t ≠ 1) (h : B * Bᴴ + G * Gᴴ = 1)
    (old : M + Gᴴ * B = 0) (new : M + t • (Gᴴ * B) = 0) :
    (Gᴴ * G) * (Gᴴ * G) = Gᴴ * G := by
  have h₁ : (t - 1) • (Gᴴ * B) = 0 := by
    rw [sub_smul, one_smul]
    exact sub_eq_zero.mpr (add_left_cancel (new.trans old.symm))
  have h₂ : Gᴴ * B = 0 :=
    (smul_eq_zero.mp h₁).resolve_left (sub_ne_zero.mpr ht)
  have h₃ := archive_obstruction G B h
  rw [h₂, Matrix.zero_mul] at h₃
  exact (sub_eq_zero.mp h₃.symm).symm

theorem causal (B V : Matrix ι ι ℝ) (p : ℝ)
    (inj : ∀ X : Matrix ι ι ℝ, B * X = 0 → X = 0)
    (tick : B * V = p • B) : V = p • (1 : Matrix ι ι ℝ) := by
  apply sub_eq_zero.mp
  apply inj
  rw [Matrix.mul_sub, tick, Matrix.mul_smul, Matrix.mul_one, sub_self]

theorem immediate (B V N : Matrix ι ι ℝ) (p : ℝ)
    (ker : ∀ X, B * X = 0 → N * X = X)
    (tick : B * V = p • B) (exit : N * V = N) :
    V = N + p • (1 - N) := by
  have h : B * (V - p • (1 : Matrix ι ι ℝ)) = 0 := by
    rw [Matrix.mul_sub, tick, Matrix.mul_smul, Matrix.mul_one, sub_self]
  have he := ker _ h
  rw [Matrix.mul_sub, Matrix.mul_smul, Matrix.mul_one, exit] at he
  rw [smul_sub]
  calc
    V = (V - p • (1 : Matrix ι ι ℝ)) + p • (1 : Matrix ι ι ℝ) := by abel
    _ = _ := by rw [← he]; abel

omit [DecidableEq ι] in
theorem nested_projector (R S : Matrix ι ι ℝ)
    (hr : R * R = R) (hs : S * S = S)
    (h : S * R = R) (h' : R * S = R) :
    (S - R) * (S - R) = S - R := by
  rw [Matrix.mul_sub, Matrix.sub_mul, Matrix.sub_mul, hr, hs, h, h', sub_self, sub_zero]

theorem exposure (S X : Matrix ι ι ℝ) (s : ℝ)
    (hs : (S - s • (1 : Matrix ι ι ℝ)).PosSemidef) :
    s * trace (Xᴴ * X) ≤ trace (S * (Xᴴ * X)) := by
  have he := (hs.mul_mul_conjTranspose_same X).trace_nonneg
  rw [trace_mul_cycle, Matrix.mul_sub, Matrix.mul_smul, Matrix.mul_one,
      Matrix.trace_sub, Matrix.trace_smul, smul_eq_mul] at he
  rw [trace_mul_comm S]
  exact sub_nonneg.mp he

theorem moment_step (U Z : Matrix ι ι ℝ) (X Y : Matrix ι κ ℝ)
    (unit : Uᴴ * U = 1) :
    trace ((U * X)ᴴ * (U * (Y + Z * X))) =
      trace (Xᴴ * Y) + trace (Z * (X * Xᴴ)) := by
  rw [conjTranspose_mul, Matrix.mul_assoc, ← Matrix.mul_assoc Uᴴ,
      unit, Matrix.one_mul, Matrix.mul_add, Matrix.trace_add, ← Matrix.mul_assoc,
      trace_mul_cycle Xᴴ Z X, ← Matrix.mul_assoc, trace_mul_comm (X * Xᴴ), Matrix.mul_assoc Z]

theorem moment_sum (U Z : Matrix ι ι ℝ) (X Y : ℕ → Matrix ι κ ℝ)
    (unit : Uᴴ * U = 1) (hx : ∀ n, X (n+1) = U * X n)
    (init : Y 0 = 0) (hy : ∀ n, Y (n+1) = U * (Y n + Z * X n)) (n : ℕ) :
    trace ((X n)ᴴ * Y n) =
      trace (Z * (∑ i ∈ Finset.range n, X i * (X i)ᴴ)) := by
  induction n with
  | zero => simp [init]
  | succ n ih =>
    rw [hx, hy, moment_step U Z _ _ unit, ih, Finset.sum_range_succ, Matrix.mul_add,
        Matrix.trace_add]

theorem terminal_selects (S Y : Matrix ι ι ℝ) (c s a b : ℝ)
    (hs : (S - s • (1 : Matrix ι ι ℝ)).PosSemidef)
    (hp : 0 < s) (hc : 0 < c)
    (mass : a - b = c * trace (S * (Yᴴ * Y)))
    (measured : a ≤ b) : Y = 0 := by
  have h := exposure S Y s hs
  have h₁ : s * trace (Yᴴ * Y) ≤ 0 :=
    le_trans h (nonpos_of_mul_nonpos_right (mass ▸ sub_nonpos.mpr measured) hc)
  exact Matrix.trace_conjTranspose_mul_self_eq_zero_iff.mp
    (le_antisymm (nonpos_of_mul_nonpos_right h₁ hp)
      (Matrix.posSemidef_conjTranspose_mul_self Y).trace_nonneg)

end

section
variable {p a t u v l r f g b : ℝ}

theorem norm_step (h : a^2 + p^2 = 1) :
    (p*u - a*v)^2 + (a*u + p*v)^2 = u^2+v^2 := by
  linear_combination (u^2+v^2) * h

theorem dual_zero (h : p + p^2 = 1) (ha : a^2 = p) :
    p + a * (a*p) = 1 := by
  linear_combination h + p * ha

theorem dual_step (h : p + p^2 = 1) (ha : a^2 = p) (n : ℝ) :
    p * (p^2 * n) + a * (a*p*(1+n*p^2)) = p^2*(n+1) := by
  linear_combination n*p^2 * h + p*(1+n*p^2) * ha

theorem three_masses (w c x y : ℝ) :
    w*(c*(x+y)^2 + (1-c*x^2) + (1-c*y^2)) = w*(2+2*c*x*y) := by
  ring

theorem volume_ratio (p : ℝ) (hp : p + p^2 = 1) (f : ℝ) :
    1 - (1-p)*(1-f) = p*(1+p*f) := by
  linear_combination -f * hp

theorem kernel_trace (s k : ℝ) :
    (1-a^2)*s + (a^2-p^2)*(s+k) =
      (1-p^2)*s + (a^2-p^2)*k := by ring

theorem tail_factor (h : 0 < l) (h₀ : 0 ≤ r) (h₁ : r ≤ l)
    (hb : 16*b*l ≤ r) : 4*b*l ≤ (1-2*b)*(2/7)*r := by
  have h₂ : b ≤ 1/16 := by
    apply le_of_mul_le_mul_right _ h
    linarith
  linarith [mul_le_mul_of_nonneg_right h₂ h₀]

theorem small_rotation (hl : 0 ≤ l) (hu : 0 ≤ u) (hb : 0 ≤ b)
    (hg : 4/5 ≤ g)
    (lead : l*u ≤ v)
    (tail : -(2/7)*l*u*b ≤ t - g*v*b) :
    l*u*b/2 ≤ t := by
  have hh := mul_le_mul_of_nonneg_right
    (mul_le_mul hg lead (mul_nonneg hl hu) (by linarith)) hb
  linarith [mul_nonneg (mul_nonneg hl hu) hb]

theorem true_angle (h : 0 < l) (hu : 0 < u)
    (n : ℕ) (gap : l*(n:ℝ)*u/2 ≤ t) (obs : t < l*u/2) :
    n = 0 := by
  by_contra hn
  have h1 : (1 : ℝ) ≤ n := by exact_mod_cast Nat.one_le_iff_ne_zero.mpr hn
  linarith [mul_le_mul_of_nonneg_right (mul_le_mul_of_nonneg_left h1 h.le) hu.le]

theorem paid_word (m n x y heat z₁ k : ℝ) (hk : k = 0)
    (h : f = heat + m*(n*(x+k*z₁)+y*z₁)) :
    f = heat + m*(n*x+y*z₁) := by rw [h, hk]; ring

end
end D0ArchiveTick
