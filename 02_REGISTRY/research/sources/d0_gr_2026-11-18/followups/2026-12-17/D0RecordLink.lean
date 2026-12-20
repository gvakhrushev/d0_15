import Mathlib.Analysis.Matrix.Order
import Mathlib.Tactic.Ring
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.NoncommRing
import Mathlib.Tactic.LinearCombination

namespace D0RecordLink

open Matrix

section
variable {R : Type*} [Ring R]

theorem compare (U X Y : R) (hy : Y * Y = Y) :
    (2*Y-1) * U * (2*X-1) - U = -2*(2*Y-1)*(Y*U-U*X) := by
  have h : (2*Y-1) * (2*Y-1) = 1 := by
    calc
      _ = 4*(Y*Y)-4*Y+1 := by noncomm_ring
      _ = 1 := by rw [hy]; noncomm_ring
  calc
    _ = (2*Y-1)*U*(2*X-1)-((2*Y-1)*(2*Y-1))*U := by rw [h, one_mul]
    _ = _ := by noncomm_ring

theorem tested_edge [IsAddTorsionFree R] (U X Y : R) (hy : Y * Y = Y) :
    (2*Y-1) * U * (2*X-1) = U ↔ Y*U = U*X := by
  constructor
  · intro eq
    have h : 2*(Y*U-U*X) = 0 := by
      have hs : (2*Y-1) * (2*Y-1) = 1 := by
        calc
          _ = 4*(Y*Y)-4*Y+1 := by noncomm_ring
          _ = 1 := by rw [hy]; noncomm_ring
      calc
        _ = (2*Y-1)*U-(2*Y-1)*((2*Y-1)*U*(2*X-1)) := by
          rw [← mul_assoc, ← mul_assoc, hs]; noncomm_ring
        _ = 0 := by rw [eq, sub_self]
    rw [two_mul, ← two_nsmul] at h
    exact sub_eq_zero.mp ((smul_eq_zero.mp h).resolve_left (by norm_num))
  · intro eq
    exact sub_eq_zero.mp (by rw [compare U X Y hy, eq, sub_self, mul_zero])

theorem transport (U V X Y : R) (inv : U*V = 1)
    (h : Y*U = U*X) : Y = U*X*V := by
  rw [← h, mul_assoc, inv, mul_one]

end

section
variable {ι κ : Type*} [Fintype ι] [DecidableEq ι] [Fintype κ]

theorem involutive_sign (P : Matrix ι ι ℝ) (h : P*P = P) (hs : Pᴴ = P) :
    (2*P-1)ᴴ * (2*P-1) = 1 := by
  simp only [conjTranspose_sub, conjTranspose_mul, conjTranspose_one, hs,
    show (2 : Matrix ι ι ℝ)ᴴ = 2 by norm_num]
  calc
    _ = 4*(P*P)-4*P+1 := by noncomm_ring
    _ = 1 := by rw [h]; noncomm_ring

omit [Fintype κ] in
theorem mismatch_gram (S : Matrix ι ι ℝ) (X : Matrix ι κ ℝ) (c : ℝ)
    (hs : Sᴴ*S = 1) :
    (c • (S*X))ᴴ * (c • (S*X)) = c^2 • (Xᴴ*X) := by
  rw [conjTranspose_smul, star_trivial, conjTranspose_mul, Matrix.smul_mul,
      Matrix.mul_smul, Matrix.mul_assoc, ← Matrix.mul_assoc Sᴴ, hs, Matrix.one_mul,
      smul_smul, pow_two]

theorem entire_exposure (X S : Matrix ι ι ℝ) (s : ℝ)
    (hs : (S - s • (1 : Matrix ι ι ℝ)).PosSemidef) :
    s*trace (Xᴴ*X) ≤ trace (X*S*Xᴴ) := by
  have h := (hs.mul_mul_conjTranspose_same X).trace_nonneg
  rw [Matrix.mul_sub, Matrix.mul_smul, Matrix.mul_one, Matrix.sub_mul,
      Matrix.smul_mul, trace_sub, trace_smul, smul_eq_mul, trace_mul_comm X Xᴴ] at h
  exact sub_nonneg.mp h

theorem all_questions (X S : Matrix ι ι ℝ) (s b c : ℝ)
    (hs : (S - s • (1 : Matrix ι ι ℝ)).PosSemidef)
    (hp : 0 < s) (hc : 0 < c) (hz : b = 0)
    (control : c*trace (X*S*Xᴴ) ≤ b) : X = 0 := by
  rw [hz] at control
  have h := le_trans (entire_exposure X S s hs)
      (nonpos_of_mul_nonpos_right control hc)
  apply Matrix.trace_conjTranspose_mul_self_eq_zero_iff.mp
  exact le_antisymm (nonpos_of_mul_nonpos_right h hp)
    (posSemidef_conjTranspose_mul_self X).trace_nonneg

omit [DecidableEq ι] in
theorem old_exposure (F : Matrix ι ι ℝ) (X : ℕ → Matrix ι κ ℝ)
    (n : ℕ) :
    ∑ i ∈ Finset.range n, trace ((F * X i) * (F * X i)ᴴ) =
      trace (F * (∑ i ∈ Finset.range n, X i * (X i)ᴴ) * Fᴴ) := by
  rw [Matrix.mul_sum, Matrix.sum_mul, Matrix.trace_sum]
  refine Finset.sum_congr rfl (fun i _ => ?_)
  rw [conjTranspose_mul]
  simp only [Matrix.mul_assoc]

theorem one_final_answer (F : Matrix ι ι ℝ) (X : ℕ → Matrix ι κ ℝ)
    (n : ℕ) (s c : ℝ) (hp : 0 < s)
    (hs : ((∑ i ∈ Finset.range n, X i * (X i)ᴴ) -
      s • (1 : Matrix ι ι ℝ)).PosSemidef)
    (a : ℕ → ℝ) (h : ℕ → ℝ) (hc : 0 < c)
    (preserve : h n = h 0)
    (edge : ∀ i < n, a i = h i - h (i+1))
    (control : c * (∑ i ∈ Finset.range n, trace ((F * X i) * (F * X i)ᴴ)) ≤
       ∑ i ∈ Finset.range n, a i) : F = 0 := by
  rw [old_exposure] at control
  refine all_questions _ _ _ _ _ hs hp hc ?_ control
  have hn : ∑ i ∈ Finset.range n, a i = -(∑ i ∈ Finset.range n, (h (i+1)-h i)) := by
    rw [← Finset.sum_neg_distrib]
    refine Finset.sum_congr rfl fun i hi => ?_
    rw [edge i (Finset.mem_range.mp hi), neg_sub]
  rw [hn, Finset.sum_range_sub, preserve, sub_self, neg_zero]

theorem amplitude_reaction (D T S W V : Matrix ι ι ℝ)
    (invol : Vᴴ * V = 1) (right : S * Wᴴ = 1) :
    trace ((V*D)*S*(V*T*W)ᴴ) = trace (D*Tᴴ) := by
  rw [conjTranspose_mul, conjTranspose_mul]
  simp only [Matrix.mul_assoc]
  rw [← Matrix.mul_assoc S, right, Matrix.one_mul,
      ← Matrix.mul_assoc D, ← Matrix.mul_assoc, trace_mul_cycle,
      invol, Matrix.one_mul]

omit [DecidableEq ι] in
theorem old_field (A W S : Matrix ι ι ℝ)
    (h : W*S = S*W) :
    trace (W * (A*S - S*A)) = 0 := by
  rw [Matrix.mul_sub, trace_sub, ← Matrix.mul_assoc, ← Matrix.mul_assoc W S,
      h, trace_mul_cycle, sub_self]

end

section
variable {R : Type*} [AddCommGroup R]

theorem inward_transport (X : ℕ → R) (n : ℕ) :
    ∑ i ∈ Finset.range n, (X (i+1)-X i) = X n-X 0 := by
  induction n with
  | zero => simp
  | succ n ih =>
    rw [Finset.sum_range_succ, ih]
    abel

theorem anchor (X : ℕ → R) (n : ℕ)
    (steps : ∀ i < n, X (i+1)-X i = 0) : X n = X 0 := by
  apply sub_eq_zero.mp
  rw [← inward_transport X n]
  exact Finset.sum_eq_zero (fun i hi => steps i (Finset.mem_range.mp hi))

theorem left_right_reactions (N : R →+ ℝ) (X Y : ℕ → R)
    (l m : ℕ) (h : X 0 = Y 0) :
    (∑ i ∈ Finset.range l, N (X (i+1)-X i)) +
      (∑ i ∈ Finset.range m, N (Y (i+1)-Y i)) =
       N (X l) + N (Y m) - 2*N (X 0) := by
  rw [← map_sum, ← map_sum, inward_transport, inward_transport, h, map_sub, map_sub]
  ring

end

section
variable {a b p H z M n r u v f g x y : ℝ}

theorem first_bad (p : ℝ) (a : ℝ) (hp : p+p^2=1) (ha : a^2=p) :
    (p-p^2)^2 + (2*a*p)^2 = 1 := by
  linear_combination (1+p+p^2)*hp + 4*p^2*ha

theorem success_shift (p c d u : ℝ) (hp : p+p^2=1) (h : d = u-2*c) :
    p*u+p^2*d = u - 2*p^2*c := by
  linear_combination u*hp + p^2*h

theorem two_errors (g : ℝ) (h : g^2 + b = 1) :
    b*(1+g^2) = 1-g^4 := by
  linear_combination (1+g^2)*h

theorem stopped_mass (a h : ℕ → ℝ) (n : ℕ) (ini : h 0 = 1)
    (step : ∀ i < n, a i = h i - h (i+1)) :
    ∑ i ∈ Finset.range n, a i = 1 - h n := by
  calc
    _ = -(∑ i ∈ Finset.range n, (h (i+1) - h i)) := by
      rw [← Finset.sum_neg_distrib]
      exact Finset.sum_congr rfl (fun i hi => by rw [step i (Finset.mem_range.mp hi)]; ring)
    _ = _ := by rw [inward_transport, ini]; ring

theorem first_visible (h : r*x ≤ b*y) (hr : 0 < r) (hx : 0 ≤ x)
    (hy : y = 0) : x = 0 := by
  rw [hy, mul_zero] at h
  exact le_antisymm (nonpos_of_mul_nonpos_right h hr) hx

theorem root_rank (k : ℕ) (h : (k:ℝ) ≤ b) (hb : b < 1) : k = 0 := by
  by_contra hn
  have h1 : (1 : ℝ) ≤ k := by exact_mod_cast Nat.one_le_iff_ne_zero.mpr hn
  linarith

theorem two_contacts (f₁ f₂ a b c : ℝ)
    (h₁ : f₁ = a) (h₂ : f₂ = a + (b-r)*z) :
    M*(n*(f₁ + f₂ + r*z) + c) = M*(2*n*a+(n*b*z+c)) := by
  rw [h₁, h₂]
  ring

theorem full_source (dA du dv lambda1 lambda2 : ℝ)
    (h : f = H + 2*M*n*dA + g*(du+dv))
    (hl : lambda1 = -g) (hr : lambda2 = -g) :
    f + lambda1*du + lambda2*dv = H + 2*M*n*dA := by
  rw [h, hl, hr]
  ring

end
end D0RecordLink
