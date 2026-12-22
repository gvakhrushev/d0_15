import Mathlib.Tactic

/-! Root visibility and the two overlapping returns of the growing clock.
The first two lemmas use the real inner product on the environment. This
also covers complex amplitudes viewed as vectors in a real Hilbert space. -/

namespace D0.NeutralReturn
open Finset
open scoped RealInnerProductSpace

variable {ι E : Type*} [Fintype ι] [NormedAddCommGroup E] [InnerProductSpace ℝ E]

/-- Squared loss at the old root, including any record left in a memory. -/
theorem root_loss (w : ι → ℝ) (v : ι → E)
    (total : ∑ i, w i = 1) (units : ∀ i, ‖v i‖ = 1) :
    let m := ∑ i, w i • v i
    ∑ i, w i * ‖v i - m‖^2 = 1 - ‖m‖^2 := by
  intro m
  have ip : ∑ i, w i * ⟪v i, m⟫ = ‖m‖^2 := by
    calc
      _ = ⟪∑ i, w i • v i, m⟫ := by simp [sum_inner, real_inner_smul_left]
      _ = _ := real_inner_self_eq_norm_sq m
  calc
    _ = ∑ i, (w i * (1 + ‖m‖^2) - w i * ⟪v i, m⟫ * 2) := by
      apply sum_congr rfl
      intro i _
      rw [norm_sub_sq_real, units]
      ring
    _ = _ := by
      rw [sum_sub_distrib, ← sum_mul, ← sum_mul, total, ip]
      ring

theorem root_forces_common (w : ι → ℝ) (v : ι → E)
    (positive : ∀ i, 0 < w i) (total : ∑ i, w i = 1) (units : ∀ i, ‖v i‖ = 1)
    (passed : ‖∑ i, w i • v i‖^2 = 1) :
    ∀ i, v i = ∑ j, w j • v j := by
  have h := root_loss w v total units
  dsimp only at h
  rw [passed, sub_self] at h
  have z := (sum_eq_zero_iff_of_nonneg
    (fun i _ => mul_nonneg (positive i).le (sq_nonneg _))).mp h
  intro i
  have e := (mul_eq_zero.mp (z i (mem_univ i))).resolve_left (positive i).ne'
  exact sub_eq_zero.mp (norm_eq_zero.mp (sq_eq_zero_iff.mp e))

/-- Seeing only a fixed number of calls never identifies a common phase. -/
theorem fixed_calls (u a : ℂ) (hu : ‖u‖ = 1) (n : ℕ) :
    ‖u^n * a‖^2 = ‖a‖^2 := by simp [norm_pow, hu]

/-- The two possible elapsed times at the output at 2g. For g positive,
there is no contribution from three or more last columns. -/
theorem possible_returns (g m : ℕ) (hg : 0 < g) (hm : g < m)
    (cycles : List ℕ) (lo : ∀ t ∈ cycles, g ≤ t)
    (time : cycles.sum = 2*g) :
    (cycles = [m + g - (m - g)]) ∨ cycles = [g,g] := by
  have long : ∀ l : List ℕ, (∀ t ∈ l, g ≤ t) → l.length*g ≤ l.sum := by
    intro l h
    induction l with
    | nil => simp
    | cons a l ih =>
      simp only [List.forall_mem_cons] at h
      rw [List.length_cons, List.sum_cons, Nat.add_mul, one_mul]
      have := ih h.2
      omega
  have len : cycles.length ≤ 2 :=
    Nat.le_of_mul_le_mul_right ((long cycles lo).trans_eq time) hg
  match cycles with
  | [] => simp at time; omega
  | [x] => left; simp at time ⊢; omega
  | [x,y] =>
    right
    simp at lo time ⊢
    omega
  | _ :: _ :: _ :: _ => simp at len

/-- The projected one-crossing and two-crossing amplitudes are positive.
Their squared response detects the common phase, or a stored crossing count. -/
theorem overlap (p : ℝ) (b : ℕ) (x y : E) (hx : ‖x‖ = 1) (hy : ‖y‖ = 1) :
    (p^(2+b) + p^5)^2 - ‖p^(2+b) • x + p^5 • y‖^2 =
        p^(7+b) * ‖x-y‖^2 := by
  rw [norm_add_sq_real, norm_sub_sq_real, real_inner_smul_left, real_inner_smul_right,
    norm_smul, norm_smul, hx, hy, Real.norm_eq_abs, Real.norm_eq_abs, mul_one, mul_one,
    sq_abs, sq_abs]
  ring

/-- Joint probability, including the original B mass and the three old bits. -/
theorem joint_signal (p : ℝ) (b : ℕ) (x y : E)
    (hx : ‖x‖ = 1) (hy : ‖y‖ = 1) :
    p^2 * p^3 * ((p^(2+b) + p^5)^2 - ‖p^(2+b) • x + p^5 • y‖^2) =
      p^(12+b) * ‖x-y‖^2 := by
  rw [overlap p b x y hx hy]
  ring

theorem phase_identified (p : ℝ) (pos : 0 < p) (b : ℕ)
    (u : ℂ) (unit : ‖u‖ = 1)
    (passed : (p^(2+b) + p^5)^2 = ‖p^(2+b) • u + p^5 • (u^2)‖^2) :
    u = 1 := by
  have h := overlap p b u (u^2) unit (by simp [norm_pow, unit])
  rw [passed, sub_self] at h
  have eq := (mul_eq_zero.mp h.symm).resolve_left (by positivity)
  have fix := sub_eq_zero.mp (norm_eq_zero.mp (sq_eq_zero_iff.mp eq))
  have nz : u ≠ 0 := by intro e; simp [e] at unit
  apply mul_left_cancel₀ nz
  rw [mul_one, ← pow_two, ← fix]

#print axioms root_loss
#print axioms root_forces_common
#print axioms fixed_calls
#print axioms possible_returns
#print axioms overlap
#print axioms joint_signal
#print axioms phase_identified

end D0.NeutralReturn
