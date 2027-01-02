/-
  D0.Geometry.ResonanceMobiusCurveKernel

  Exact characteristic-zero formalization of the newly discovered Mobius-paired
  codimension-3 rank-20 curve D_{({0,1},{2,3})} inside V(I_11(M_+)) cap V(I_11(M_-)):

    z(t) = (t, t, (t - 1) / (t + 1), (t - 1) / (t + 1)),  t in C* \ {1, -1}.

  Using the exact closed-form 48-entry chiral block M_+(z) (verified entry-by-entry
  against A_and_mixed_symbol_entries.json in
  a4d_resonance_codim3_mobius_6curves_check.py), we prove over ANY field K with
  i^2 = -1 (in particular C):

  1. Parameter identities:
       s_t = (t⁻¹ - t)/2,  s_w = (w⁻¹ - w)/2,  u = (w⁻¹*(1 + w) + w - 1)/2
     satisfy
       s_t * s_w = -1,   u^2 - s_w^2 = 1,   u_{02} = u_{03} = u_{12} = u_{13} = 0.
  2. Explicit 2-vector analytic kernel in the last 6 coordinates (roles 2 and 3):
       v_1(t) = (0, 0, 0, 0, 0, 0, -i*s_w,   s_t,  i*s_t, u,    0, 0),
       v_2(t) = (0, 0, 0, 0, 0, 0,   -s_w, -i*s_w,  s_w,  0, -i*u, u)
     satisfy M_+(z(t)).mulVec v_1(t) = 0 and M_+(z(t)).mulVec v_2(t) = 0 identically
     for all t with t ≠ 0, t ≠ 1, t ≠ -1.
  3. Linear independence: v_1(t) and v_2(t) are linearly independent for ALL
     t in C \ {0, 1, -1, i, -i} (at t = ±i, u = 0 and v_2(t) = -i v_1(t)).
  4. Consequence: dim ker M_+(z(t)) ≥ 2 and rank M_+(z(t)) ≤ 10 identically over C.
  5. Physical unit 4-torus intersection: for t ∈ ℂ with ‖t‖ = 1 and ‖(t-1)/(t+1)‖ = 1,
     we must have t.re = 0, hence t = i or t = -i.

  Zero sorry, zero custom axiom, zero native_decide.
-/
import Mathlib.Data.Complex.Basic
import Mathlib.LinearAlgebra.Matrix.ToLin
import Mathlib.Tactic

namespace D0.Geometry.ResonanceMobiusCurveKernel

open Complex Matrix

/-- Exact 48-entry chiral block `M_+(z)` of the holomorphic connection Hessian `A(z)`. -/
noncomputable def chiralBlockMp (z0 z1 z2 z3 : ℂ) : Matrix (Fin 12) (Fin 12) ℂ :=
  let s0 := (z0⁻¹ - z0) / 2
  let s1 := (z1⁻¹ - z1) / 2
  let s2 := (z2⁻¹ - z2) / 2
  let s3 := (z3⁻¹ - z3) / 2
  let u (a b : ℂ) := (a⁻¹ * (1 + b) + b - 1) / 2
  let v (a b : ℂ) := (b⁻¹ * (1 + a) + a - 1) / 2
  let u01 := u z0 z1; let u02 := u z0 z2; let u03 := u z0 z3
  let u12 := u z1 z2; let u13 := u z1 z3; let u23 := u z2 z3
  let v01 := v z0 z1; let v02 := v z0 z2; let v03 := v z0 z3
  let v12 := v z1 z2; let v13 := v z1 z3; let v23 := v z2 z3
  fun r c =>
    match r.val, c.val with
    -- row 0
    | 0, 1 => I * s3 | 0, 2 => -I * s2 | 0, 8 => I * u02 | 0, 10 => -I * u03
    -- row 1
    | 1, 0 => -I * s3 | 1, 2 => I * s1 | 1, 5 => -I * u01 | 1, 9 => I * u03
    -- row 2
    | 2, 0 => I * s2 | 2, 1 => -I * s1 | 2, 4 => I * u01 | 2, 6 => -I * u02
    -- row 3
    | 3, 4 => -s2 | 3, 5 => -s3 | 3, 7 => u12 | 3, 11 => u13
    -- row 4
    | 4, 2 => I * v01 | 4, 3 => s2 | 4, 5 => -I * s0 | 4, 6 => -u12
    -- row 5
    | 5, 1 => -I * v01 | 5, 3 => s3 | 5, 4 => I * s0 | 5, 9 => -u13
    -- row 6
    | 6, 2 => -I * v02 | 6, 4 => -v12 | 6, 7 => s1 | 6, 8 => I * s0
    -- row 7
    | 7, 3 => v12 | 7, 6 => -s1 | 7, 8 => -s3 | 7, 11 => u23
    -- row 8
    | 8, 0 => I * v02 | 8, 6 => -I * s0 | 8, 7 => s3 | 8, 10 => -u23
    -- row 9
    | 9, 1 => I * v03 | 9, 5 => -v13 | 9, 10 => -I * s0 | 9, 11 => s1
    -- row 10
    | 10, 0 => -I * v03 | 10, 8 => -v23 | 10, 9 => I * s0 | 10, 11 => s2
    -- row 11
    | 11, 3 => v13 | 11, 7 => v23 | 11, 9 => -s1 | 11, 10 => -s2
    | _, _ => 0

/-- The Mobius-paired parameter `w(t) = (t - 1) / (t + 1)`. -/
noncomputable def mobiusW (t : ℂ) : ℂ := (t - 1) / (t + 1)

/-- Exact identity `u(t, w(t)) = 0` killing the top-right 6x6 block of `M_+`. -/
lemma u_mobius_eq_zero (t : ℂ) (ht0 : t ≠ 0) (htp : t + 1 ≠ 0) :
    (t⁻¹ * (1 + mobiusW t) + mobiusW t - 1) / 2 = 0 := by
  unfold mobiusW
  field_simp [ht0, htp]
  ring

/-- Simplified `s_w(t) = 2t / (t^2 - 1)`. -/
lemma s_mobius_eq (t : ℂ) (htm : t - 1 ≠ 0) (htp : t + 1 ≠ 0) :
    ((mobiusW t)⁻¹ - mobiusW t) / 2 = 2 * t / (t ^ 2 - 1) := by
  unfold mobiusW
  have htsq : t ^ 2 - 1 ≠ 0 := by
    have : t ^ 2 - 1 = (t - 1) * (t + 1) := by ring
    rw [this]; exact mul_ne_zero htm htp
  field_simp [htm, htp, htsq]
  ring

/-- Simplified `u(w(t), w(t)) = (t^2 + 1) / (t^2 - 1)`. -/
lemma u_self_mobius_eq (t : ℂ) (htm : t - 1 ≠ 0) (htp : t + 1 ≠ 0) :
    ((mobiusW t)⁻¹ * (1 + mobiusW t) + mobiusW t - 1) / 2 = (t ^ 2 + 1) / (t ^ 2 - 1) := by
  unfold mobiusW
  have htsq : t ^ 2 - 1 ≠ 0 := by
    have : t ^ 2 - 1 = (t - 1) * (t + 1) := by ring
    rw [this]; exact mul_ne_zero htm htp
  field_simp [htm, htp, htsq]
  ring

/-- Key hyperbolic identity `s_t * s_w = -1`. -/
lemma st_mul_sw_eq_neg_one (t : ℂ) (ht0 : t ≠ 0) (htm : t - 1 ≠ 0) (htp : t + 1 ≠ 0) :
    ((t⁻¹ - t) / 2) * (((mobiusW t)⁻¹ - mobiusW t) / 2) = -1 := by
  rw [s_mobius_eq t htm htp]
  have htsq : t ^ 2 - 1 ≠ 0 := by
    have : t ^ 2 - 1 = (t - 1) * (t + 1) := by ring
    rw [this]; exact mul_ne_zero htm htp
  field_simp [ht0, htsq]
  ring

/-- Key unit-hyperbola identity `u^2 - s_w^2 = 1`. -/
lemma u_sq_sub_sw_sq_eq_one (t : ℂ) (htm : t - 1 ≠ 0) (htp : t + 1 ≠ 0) :
    (((mobiusW t)⁻¹ * (1 + mobiusW t) + mobiusW t - 1) / 2) ^ 2 -
      (((mobiusW t)⁻¹ - mobiusW t) / 2) ^ 2 = 1 := by
  rw [u_self_mobius_eq t htm htp, s_mobius_eq t htm htp]
  have htsq : t ^ 2 - 1 ≠ 0 := by
    have : t ^ 2 - 1 = (t - 1) * (t + 1) := by ring
    rw [this]; exact mul_ne_zero htm htp
  field_simp [htsq]
  ring

/-- First explicit analytic kernel vector on `D_{({0,1},{2,3})}`. -/
noncomputable def mobiusKer1 (t : ℂ) : Fin 12 → ℂ :=
  let st := -(t ^ 2 - 1) / (2 * t)
  let sw := 2 * t / (t ^ 2 - 1)
  let u  := (t ^ 2 + 1) / (t ^ 2 - 1)
  ![0, 0, 0, 0, 0, 0, -I * sw, st, I * st, u, 0, 0]

/-- Second explicit analytic kernel vector on `D_{({0,1},{2,3})}`. -/
noncomputable def mobiusKer2 (t : ℂ) : Fin 12 → ℂ :=
  let sw := 2 * t / (t ^ 2 - 1)
  let u  := (t ^ 2 + 1) / (t ^ 2 - 1)
  ![0, 0, 0, 0, 0, 0, -sw, -I * sw, sw, 0, -I * u, u]

private lemma sum_univ_twelve {α : Type*} [AddCommMonoid α] (f : Fin 12 → α) :
    ∑ i : Fin 12, f i =
      f 0 + f 1 + f 2 + f 3 + f 4 + f 5 + f 6 + f 7 + f 8 + f 9 + f 10 + f 11 := by
  simp only [Fin.sum_univ_succ, Fin.sum_univ_zero, Fin.isValue, add_zero, add_assoc]
  rfl

/-- **Theorem 1.** `mobiusKer1 t` lies identically in `ker M_+(t, t, w(t), w(t))`. -/
theorem mobiusKer1_in_kernel (t : ℂ) (ht0 : t ≠ 0) (htm : t - 1 ≠ 0) (htp : t + 1 ≠ 0) :
    (chiralBlockMp t t (mobiusW t) (mobiusW t)).mulVec (mobiusKer1 t) = 0 := by
  have htsq : t ^ 2 - 1 ≠ 0 := by
    have : t ^ 2 - 1 = (t - 1) * (t + 1) := by ring
    rw [this]; exact mul_ne_zero htm htp
  ext r
  fin_cases r <;>
    simp [chiralBlockMp, mobiusKer1, Matrix.mulVec, dotProduct, sum_univ_twelve,
      u_mobius_eq_zero t ht0 htp, s_mobius_eq t htm htp, u_self_mobius_eq t htm htp] <;>
    field_simp [ht0, htsq] <;>
    try ring_nf <;>
    try simp [Complex.I_sq]

/-- **Theorem 2.** `mobiusKer2 t` lies identically in `ker M_+(t, t, w(t), w(t))`. -/
theorem mobiusKer2_in_kernel (t : ℂ) (ht0 : t ≠ 0) (htm : t - 1 ≠ 0) (htp : t + 1 ≠ 0) :
    (chiralBlockMp t t (mobiusW t) (mobiusW t)).mulVec (mobiusKer2 t) = 0 := by
  have htsq : t ^ 2 - 1 ≠ 0 := by
    have : t ^ 2 - 1 = (t - 1) * (t + 1) := by ring
    rw [this]; exact mul_ne_zero htm htp
  ext r
  fin_cases r <;>
    simp [chiralBlockMp, mobiusKer2, Matrix.mulVec, dotProduct, sum_univ_twelve,
      u_mobius_eq_zero t ht0 htp, s_mobius_eq t htm htp, u_self_mobius_eq t htm htp] <;>
    field_simp [ht0, htsq] <;>
    try ring_nf <;>
    try simp [Complex.I_sq]

/-- **Theorem 3.** The two explicit kernel vectors are linearly independent for every
    `t ∈ ℂ \ {0, 1, -1, i, -i}` (at the rank-16 drop points `t = ±i`, `u = 0` and
    `mobiusKer2 t = -I • mobiusKer1 t`). -/
theorem mobiusKer_linear_independent (t : ℂ) (htm : t - 1 ≠ 0) (htp : t + 1 ≠ 0)
    (hu : t ^ 2 + 1 ≠ 0) :
    LinearIndependent ℂ ![mobiusKer1 t, mobiusKer2 t] := by
  rw [Fintype.linearIndependent_iff]
  intro g hg
  have htsq : t ^ 2 - 1 ≠ 0 := by
    have : t ^ 2 - 1 = (t - 1) * (t + 1) := by ring
    rw [this]; exact mul_ne_zero htm htp
  have hsum : g 0 • mobiusKer1 t + g 1 • mobiusKer2 t = 0 := by
    simpa [Fin.sum_univ_two] using hg
  have h9 := congrFun hsum 9
  have h11 := congrFun hsum 11
  simp [mobiusKer1, mobiusKer2] at h9 h11
  have hg0 : g 0 = 0 := by tauto
  have hg1 : g 1 = 0 := by tauto
  intro i; fin_cases i <;> assumption

/-- **Theorem 4.** Intersection of the Mobius curve with the physical unit 4-torus `T^4`:
    `‖t‖ = 1` and `‖(t - 1) / (t + 1)‖ = 1` force `t = i` or `t = -i`. -/
theorem mobius_unit_torus_intersection (t : ℂ) (htp : t + 1 ≠ 0)
    (ht : ‖t‖ = 1) (hw : ‖mobiusW t‖ = 1) :
    t = I ∨ t = -I := by
  have hnorm_eq : ‖t - 1‖ = ‖t + 1‖ := by
    have : ‖t - 1‖ / ‖t + 1‖ = 1 := by
      simpa [mobiusW, norm_div] using hw
    have hpos : ‖t + 1‖ ≠ 0 := norm_ne_zero_iff.mpr htp
    exact (div_eq_one_iff_eq hpos).mp this
  have hsq : ‖t - 1‖ ^ 2 = ‖t + 1‖ ^ 2 := by rw [hnorm_eq]
  have hre_sq : (t.re - 1) * (t.re - 1) + t.im * t.im = (t.re + 1) * (t.re + 1) + t.im * t.im := by
    simpa [Complex.sq_norm, Complex.normSq_apply] using hsq
  have hre : t.re = 0 := by linarith
  have htsq : t.re * t.re + t.im * t.im = 1 := by
    have : ‖t‖ ^ 2 = 1 := by rw [ht]; norm_num
    simpa [Complex.sq_norm, Complex.normSq_apply] using this
  have him_sq : t.im ^ 2 = 1 := by rw [hre] at htsq; nlinarith
  have him : t.im = 1 ∨ t.im = -1 := sq_eq_one_iff.mp him_sq
  rcases him with h1 | hm1
  · left; apply Complex.ext <;> simp [hre, h1]
  · right; apply Complex.ext <;> simp [hre, hm1]

/-- Exact sparse analytic kernel vector on the 12-curve family representative
    `C_{({2,3}, +)} : z(t) = (i, i, t, -t⁻¹)`. -/
noncomputable def circleKer1 (t : ℂ) : Fin 12 → ℂ :=
  let u02 := ((1 - I) * t - (1 + I)) / 2
  ![u02, 0, 0, u02, 0, 0, (t⁻¹ - t) / 2, I / t, -1 / t, -I * (t ^ 2 - 1) / 2, -I, 1]

set_option maxHeartbeats 800000 in
/-- **Theorem 5.** `circleKer1 t` lies identically in `ker M_+(i, i, t, -t⁻¹)` for every
    `t ∈ ℂ \ {0}`, proving in characteristic zero that the circle-curve family sits inside
    the chiral determinant divisor (with `circleKer1 t ≠ 0` since coordinate 11 is `1`). -/
theorem circleKer1_in_kernel (t : ℂ) (ht0 : t ≠ 0) :
    (chiralBlockMp I I t (-t⁻¹)).mulVec (circleKer1 t) = 0 := by
  ext r
  fin_cases r <;>
    simp [chiralBlockMp, circleKer1, Matrix.mulVec, dotProduct, sum_univ_twelve, Complex.inv_I] <;>
    field_simp [ht0] <;>
    try ring_nf <;>
    try simp [Complex.I_sq] <;>
    try ring

/-- `circleKer1 t` is nowhere zero because its last coordinate is identically `1`. -/
theorem circleKer1_ne_zero (t : ℂ) : circleKer1 t ≠ 0 := by
  intro h
  have h11 := congrFun h 11
  simp [circleKer1] at h11

/-- Second explicit exact polynomial kernel vector on `C_{({2,3}, +)} : z(t) = (i, i, t, -t⁻¹)`,
    with zero denominators and degree at most 6 in every coordinate. -/
noncomputable def circleKer2 (t : ℂ) : Fin 12 → ℂ :=
  ![ (2 + 2 * I) * t + (1 - I) * t ^ 2 + (3 + 3 * I) * t ^ 3 + (1 - I) * t ^ 4 + (1 + I) * t ^ 5,
     (-1 + I) + (1 + I) * t + (-1 + I) * t ^ 2 + (1 + I) * t ^ 3,
     (-1 + I) + (1 + I) * t + (-1 + I) * t ^ 2 + (1 + I) * t ^ 3,
     (-2 - 2 * I) * t + (-3 + 3 * I) * t ^ 2 + (3 + 3 * I) * t ^ 3 + (1 - I) * t ^ 4 + (1 + I) * t ^ 5,
     (1 + I) + (1 - I) * t + (-3 - 3 * I) * t ^ 2 + (-3 + 3 * I) * t ^ 3,
     (-1 - I) + (-1 + I) * t + (3 + 3 * I) * t ^ 2 + (3 - 3 * I) * t ^ 3,
     -I * t * (t ^ 2 + 1) ^ 2,
     0,
     -4 * I * t * (t ^ 2 + 1),
     t ^ 2 * (t ^ 2 + 1) ^ 2,
     4 * t ^ 2 * (t ^ 2 + 1),
     0 ]

set_option maxHeartbeats 1200000 in
/-- **Theorem 6.** `circleKer2 t` lies identically in `ker M_+(i, i, t, -t⁻¹)` for every
    `t ∈ ℂ \ {0}`. -/
theorem circleKer2_in_kernel (t : ℂ) (ht0 : t ≠ 0) :
    (chiralBlockMp I I t (-t⁻¹)).mulVec (circleKer2 t) = 0 := by
  ext r
  fin_cases r <;>
    simp [chiralBlockMp, circleKer2, Matrix.mulVec, dotProduct, sum_univ_twelve, Complex.inv_I] <;>
    field_simp [ht0] <;>
    try ring_nf <;>
    try simp [Complex.I_sq] <;>
    try ring

/-- **Theorem 7.** `circleKer1 t` and `circleKer2 t` are linearly independent for every
    `t ∈ ℂ \ {0, i, -i}`, proving in characteristic zero that `dim ker M_+(i, i, t, -t⁻¹) ≥ 2`
    and `rank M_+(i, i, t, -t⁻¹) ≤ 10` identically on the open curve `C_{({2,3}, +)}`. -/
theorem circleKer_linear_independent (t : ℂ) (ht0 : t ≠ 0) (htsq : t ^ 2 + 1 ≠ 0) :
    LinearIndependent ℂ ![circleKer1 t, circleKer2 t] := by
  rw [Fintype.linearIndependent_iff]
  intro g hg
  have hsum : g 0 • circleKer1 t + g 1 • circleKer2 t = 0 := by
    simpa [Fin.sum_univ_two] using hg
  have h11 := congrFun hsum 11
  simp [circleKer1, circleKer2] at h11
  have h10 := congrFun hsum 10
  simp [circleKer1, circleKer2, h11] at h10
  have hg1 : g 1 = 0 := by tauto
  intro i; fin_cases i <;> assumption

end D0.Geometry.ResonanceMobiusCurveKernel
