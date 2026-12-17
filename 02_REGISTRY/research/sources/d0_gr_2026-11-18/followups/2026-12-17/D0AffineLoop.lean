import Mathlib.Data.Real.Basic
import Mathlib.LinearAlgebra.BilinearForm.Basic
import Mathlib.Tactic.LinearCombination
import Mathlib.Tactic.Ring

namespace D0AffineLoop

variable {V : Type*} [AddCommGroup V] [Module ℝ V]
variable (H : V →ₗ[ℝ] V →ₗ[ℝ] ℝ)

noncomputable def Q (x : V) : ℝ := H x x / 2

theorem affine (sym : ∀ x y, H x y = H y x) (B l C : V) :
    Q H B + H l (B-C) = Q H (B+l) - Q H (l+C) + Q H C := by
  simp only [Q, map_add, map_sub, LinearMap.add_apply]
  rw [sym B l, sym C l]
  ring

theorem split (x y : V) :
    (Q H x + Q H y) / 2 =
      Q H ((1/2 : ℝ) • (x+y)) + Q H ((1/2 : ℝ) • (x-y)) := by
  simp only [Q, map_add, map_sub, map_smul, LinearMap.add_apply,
    LinearMap.sub_apply, LinearMap.smul_apply, smul_eq_mul]
  ring

theorem two_rulers (sym : ∀ x y, H x y = H y x) (B₀ l₀ C₀ B₁₅ l₁₅ C₁₅ : V) :
    (Q H B₀ + H l₀ (B₀-C₀) + (Q H B₁₅ + H l₁₅ (B₁₅-C₁₅))) / 2 =
      Q H ((1/2 : ℝ) • ((B₀+l₀)+(B₁₅+l₁₅))) +
      Q H ((1/2 : ℝ) • ((B₀+l₀)-(B₁₅+l₁₅))) -
      (Q H (l₀+C₀) + Q H (l₁₅+C₁₅)) / 2 + (Q H C₀ + Q H C₁₅) / 2 := by
  rw [affine H sym, affine H sym, ← split]
  ring

theorem stationary (nd : ∀ x, (∀ y, H x y = 0) → x = 0) (X Y : V) :
    (∀ u v, H X u - H Y v = 0) ↔ X = 0 ∧ Y = 0 := by
  constructor
  · intro rows
    exact ⟨nd X (fun u => by simpa using rows u 0),
      nd Y (fun v => by simpa using rows 0 v)⟩
  · rintro ⟨rfl, rfl⟩ u v
    simp

theorem raw_probes (nd : ∀ x, (∀ y, H x y = 0) → x = 0) (B l C : V)
    (rows : ∀ dB dl, H (B+l) (dB+dl) - H (l+C) dl = 0) :
    B = C ∧ l = -C := by
  obtain ⟨hx, hy⟩ := (stationary H nd (B+l) (l+C)).mp
    (fun u v => by simpa using rows (u-v) v)
  have hl := eq_neg_of_add_eq_zero_left hy
  rw [hl, ← sub_eq_add_neg] at hx
  exact ⟨sub_eq_zero.mp hx, hl⟩

noncomputable def D (z q : ℝ) : ℝ := 1-z+z^2*q*(1-q)

theorem determinant_step (z q δ : ℝ) :
    D z (q+δ) - D z q = z^2*(1-2*q-δ)*δ := by
  unfold D
  ring

theorem golden_gap (p : ℝ) (hp : p+p^2 = 1) (pos : 0 < p) :
    2*(p^2+p^4)-1 = p^6 ∧ 0 < p^6 := by
  refine ⟨?_, pow_pos pos 6⟩
  linear_combination (-p^4+p^3+p+1)*hp

end D0AffineLoop
