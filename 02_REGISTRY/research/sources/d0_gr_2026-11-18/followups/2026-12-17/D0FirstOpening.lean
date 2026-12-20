import Mathlib.Analysis.Matrix.Order
import Mathlib.Analysis.InnerProductSpace.Adjoint
import Mathlib.Analysis.InnerProductSpace.PiL2
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.LinearCombination
import Mathlib.Tactic.Positivity
import Mathlib.Tactic.Ring

/-! Leakage on an orthogonal family of actual input receipts. No specific
monodromy, preferred basis of the archive, or ability to load that basis. -/

namespace D0FirstOpening
open Module Matrix

theorem remove_early (a e u v w : ℝ) (ha : e^2 < a)
    (energy : a * (u^2 + v^2) ≤ (e * u + w)^2) :
    (a - e^2) * v^2 ≤ w^2 := by
  have hp : 0 < a := lt_of_le_of_lt (sq_nonneg e) ha
  apply le_of_mul_le_mul_left _ hp
  linear_combination (a - e^2) * energy + sq_nonneg ((a - e^2)*u-e*w)

section
variable {E S Y Z : Type*}
  [NormedAddCommGroup E] [InnerProductSpace ℝ E] [FiniteDimensional ℝ E]
  [NormedAddCommGroup S] [InnerProductSpace ℝ S] [FiniteDimensional ℝ S]
  [AddCommGroup Y] [Module ℝ Y] [FiniteDimensional ℝ Y]
  [NormedAddCommGroup Z] [InnerProductSpace ℝ Z] [FiniteDimensional ℝ Z]

omit [FiniteDimensional ℝ E] [FiniteDimensional ℝ S] [FiniteDimensional ℝ Y]
  [FiniteDimensional ℝ Z] in
theorem terminal_bound (A : E × S →ₗ[ℝ] Y) (C : E →ₗ[ℝ] Z) (B : S →ₗ[ℝ] Z)
    (a e : ℝ) (ha : e^2 < a) (early : ∀ x, ‖C x‖ ≤ e * ‖x‖)
    (gap : ∀ x y, A (x,y) = 0 → a * (‖x‖^2 + ‖y‖^2) ≤ ‖C x + B y‖^2)
    (x : E) (y : S) (h : A (x,y) = 0) :
    (a - e^2) * ‖y‖^2 ≤ ‖B y‖^2 := by
  have t := (norm_add_le (C x) (B y)).trans (add_le_add_left (early x) _)
  exact remove_early _ _ _ _ _ ha ((gap x y h).trans (pow_le_pow_left₀ (norm_nonneg _) t 2))

omit [FiniteDimensional ℝ Z] in
theorem large_subspace (A : E × S →ₗ[ℝ] Y) (C : E →ₗ[ℝ] Z) (B : S →ₗ[ℝ] Z)
    (a e : ℝ) (ha : e^2 < a) (early : ∀ x, ‖C x‖ ≤ e * ‖x‖)
    (gap : ∀ x y, A (x,y) = 0 → a * (‖x‖^2 + ‖y‖^2) ≤ ‖C x + B y‖^2) :
    ∃ R : Submodule ℝ S, finrank ℝ (E × S) ≤ finrank ℝ Y + finrank ℝ R ∧
      ∀ y ∈ R, (a - e^2) * ‖y‖^2 ≤ ‖B y‖^2 := by
  let D := (LinearMap.snd ℝ E S).comp A.ker.subtype
  have inj : Function.Injective D := by
    refine (injective_iff_map_eq_zero D).mpr ?_
    rintro ⟨⟨x,y⟩,hx⟩ hy
    change y = 0 at hy
    subst y
    have b := gap x 0 hx
    rw [norm_zero, map_zero, add_zero, zero_pow (by decide : 2 ≠ 0), add_zero] at b
    have z := b.trans (pow_le_pow_left₀ (norm_nonneg _) (early x) 2)
    rw [mul_pow] at z
    have xx : x = 0 := by
      by_contra hn
      exact (not_le_of_gt (mul_lt_mul_of_pos_right ha (pow_pos (norm_pos_iff.mpr hn) 2))) z
    apply Subtype.ext
    exact Prod.ext xx rfl
  refine ⟨D.range, ?_, ?_⟩
  · rw [LinearMap.finrank_range_of_inj inj, ← A.finrank_range_add_finrank_ker]
    exact Nat.add_le_add_right (Submodule.finrank_le _) _
  · rintro _ ⟨⟨⟨x,y⟩,h⟩,rfl⟩
    exact terminal_bound A C B a e ha early gap x y h

theorem mass_le {ι κ : Type*} [Fintype ι] [Fintype κ] (B : S →ₗ[ℝ] Z)
    (b : OrthonormalBasis ι ℝ S) (x : κ → S) (hx : Orthonormal ℝ x) :
    ∑ i, ‖B (x i)‖^2 ≤ ∑ i, ‖B (b i)‖^2 := by
  let c := stdOrthonormalBasis ℝ Z
  simp_rw [← c.sum_sq_norm_inner_left, ← B.adjoint_inner_right]
  rw [Finset.sum_comm, Finset.sum_comm (s := (Finset.univ : Finset ι))]
  refine Finset.sum_le_sum fun j _ => ?_
  rw [b.sum_sq_norm_inner_right]
  exact hx.sum_inner_products_le _

theorem terminal_mass {ι : Type*} [Fintype ι] (b : OrthonormalBasis ι ℝ S)
    (A : E × S →ₗ[ℝ] Y) (C : E →ₗ[ℝ] Z) (B : S →ₗ[ℝ] Z)
    (a e : ℝ) (ha : e^2 < a) (early : ∀ x, ‖C x‖ ≤ e * ‖x‖)
    (gap : ∀ x y, A (x,y) = 0 → a * (‖x‖^2 + ‖y‖^2) ≤ ‖C x + B y‖^2)
    (h : ℕ) (width : finrank ℝ Y + h ≤ finrank ℝ (E × S)) :
    h * (a - e^2) ≤ ∑ i, ‖B (b i)‖^2 := by
  obtain ⟨R, dim, ht⟩ := large_subspace A C B a e ha early gap
  let r := stdOrthonormalBasis ℝ R
  have dr : (h : ℝ) ≤ finrank ℝ R := by
    exact_mod_cast Nat.le_of_add_le_add_left (width.trans dim)
  have ortho := R.subtypeₗᵢ.orthonormal_comp_iff.mpr r.orthonormal
  refine le_trans (mul_le_mul_of_nonneg_right dr (sub_nonneg.mpr ha.le)) ?_
  refine le_trans ?_ (mass_le B b _ ortho)
  have hl := Finset.sum_le_sum (s := Finset.univ)
    (fun i _ => ht (r i : S) (r i).property)
  have unit : ∀ i, ‖(r i : S)‖ = 1 := fun i => r.orthonormal.1 i
  simpa [Function.comp, unit, mul_sub] using hl

end

/-- The two high-weight receipts are restricted together. -/
theorem weighted_three (g l total pair a b : ℝ)
    (h : g = b*total+(a-b)*pair)
    (lo : 0 ≤ b) (order : b ≤ a)
    (two : 2*l ≤ total) (one : l ≤ pair) :
    (a+b)*l ≤ g := by
  rw [h]
  linear_combination b*two + (a-b)*one

theorem score_bound (coin early late score threshold : ℝ)
    (pos : 0 < coin) (prob : coin ≤ 1) (valid : 0 ≤ early) (mono : early ≤ late)
    (reading : score = early+coin*(late-early))
    (pass : score < coin*threshold) :
    early < coin*threshold ∧ late < threshold := by
  constructor
  · nlinarith
  · apply lt_of_mul_lt_mul_left _ pos.le
    nlinarith

section
variable {ι τ : Type*} [Fintype ι] [Fintype τ] [DecidableEq ι]

theorem closed_loop_gap (B T : Matrix ι ι ℝ) (D : Matrix ι τ ℝ)
    (unit : B*Bᴴ+D*Dᴴ = 1) :
    1-(B*T)*(B*T)ᴴ = D*Dᴴ + B*(1-T*Tᴴ)*Bᴴ := by
  have u := eq_sub_of_add_eq' unit
  rw [u, conjTranspose_mul, Matrix.mul_sub, Matrix.mul_one, Matrix.sub_mul]
  simp only [Matrix.mul_assoc]
  abel

theorem lag_sum (L : Matrix ι ι ℝ) (n : ℕ) :
    (∑ i ∈ Finset.range n, L^i*(1-L*Lᴴ)*(L^i)ᴴ) = 1-L^n*(L^n)ᴴ := by
  induction n with
  | zero => simp
  | succ n ih =>
    rw [Finset.sum_range_succ, ih, pow_succ, conjTranspose_mul,
      Matrix.mul_sub, Matrix.mul_one, Matrix.sub_mul]
    simp only [Matrix.mul_assoc]
    abel

theorem feedback_gram (B T : Matrix ι ι ℝ) (D : Matrix ι τ ℝ)
    (unit : B*Bᴴ + D*Dᴴ = 1) (n : ℕ) :
    let L := B*T
    (∑ i ∈ Finset.range n, (L^i*D)*(L^i*D)ᴴ) +
      (∑ i ∈ Finset.range n, (L^i*B)*(1-T*Tᴴ)*(L^i*B)ᴴ) =
         1-L^n*(L^n)ᴴ := by
  dsimp only
  rw [← lag_sum, ← Finset.sum_add_distrib, closed_loop_gap B T D unit]
  refine Finset.sum_congr rfl fun i _ => ?_
  simp only [conjTranspose_mul, Matrix.mul_add, Matrix.add_mul, Matrix.mul_assoc]

theorem feedback_le (B T : Matrix ι ι ℝ) (D : Matrix ι τ ℝ)
    (unit : B*Bᴴ + D*Dᴴ = 1) (quiet : (1-T*Tᴴ).PosSemidef) (n : ℕ) :
    let L := B*T
    (1 - (∑ i ∈ Finset.range n, (L^i*D)*(L^i*D)ᴴ)).PosSemidef := by
  dsimp only
  have h := feedback_gram B T D unit n
  dsimp only at h
  rw [show 1 - (∑ i ∈ Finset.range n, ((B*T)^i*D)*((B*T)^i*D)ᴴ) =
    ((B*T)^n)*((B*T)^n)ᴴ +
    (∑ i ∈ Finset.range n, ((B*T)^i*B)*(1-T*Tᴴ)*((B*T)^i*B)ᴴ) by
      have aux : ∀ a b c d : Matrix ι ι ℝ, a + b = d - c → d - a = c + b := by
        intro x y z w eq
        rw [← eq_sub_iff_add_eq.mp eq]
        abel
      exact aux _ _ _ _ h]
  refine (posSemidef_self_mul_conjTranspose _).add ?_
  apply posSemidef_sum
  exact fun i _ => quiet.mul_mul_conjTranspose_same _

end

theorem short_score (d b u : ℝ) (hd : 0 ≤ d)
    (gram : b^2 ≤ 12*(162/100)*d)
    (extra : (69/50)*(1-6*d-b) ≤ u) :
    851/1000 ≤ u + 27*d := by
  linear_combination extra + (9/10)*gram + (9/10)*sq_nonneg (b-23/30) + (153/125)*hd

theorem seven_laps (t D G f d b u : ℝ)
    (coin : 0 < t) (rare : 28*t ≤ 1) (hd : 0 ≤ d)
    (early : 236/1000*d ≤ D) (total : 236/1000*u ≤ G)
    (read : f = D+t*(G-D)) (noise : b^2 ≤ 12*(162/100)*d)
    (extra : (69/50)*(1-6*d-b) ≤ u) : t/5 < f := by
  have s := short_score d b u hd noise extra
  have q : 0 ≤ D := by linarith
  have z : 1/5 < G+27*D := by linarith
  rw [read]
  nlinarith [mul_lt_mul_of_pos_left z coin, mul_le_mul_of_nonneg_right rare q]

theorem mean_budget (k r w err u v z : ℝ)
    (hu : u^2 ≤ k-r) (hv : v^2 ≤ w)
    (ap : 0 < z)
    (quiet : err ≤ (u+v)^2) :
    err ≤ k-r+z+w+(k-r)*w/z := by
  have hw := (sq_nonneg v).trans hv
  have cross : 2*u*v ≤ z+(k-r)*w/z := by
    apply sub_le_iff_le_add'.mp
    apply (le_div_iff₀ ap).mpr
    have t := mul_le_mul hu hv (sq_nonneg v) ((sq_nonneg u).trans hu)
    linear_combination t + sq_nonneg (u*v-z)
  linarith

section
variable {ι τ : Type*} [Fintype ι] [Fintype τ] [DecidableEq ι]

/-- Every lag of the finite Gram correction, including cross terms. -/
theorem gram_lag (R : Matrix ι ι ℝ) (C : Matrix τ ι ℝ)
    (step : Cᴴ*C = 1-Rᴴ*R) (i l : ℕ) :
    (R^i)ᴴ*R^(i+l) +
      ∑ k ∈ Finset.range i, (C*R^k)ᴴ*(C*R^(k+l)) = R^l := by
  induction i with
  | zero => simp
  | succ i ih =>
    have t : (C*R^i)ᴴ*(C*R^(i+l)) =
        (R^i)ᴴ*R^(i+l) - (R^(i+1))ᴴ*R^(i+1+l) := by
      rw [conjTranspose_mul, ← Matrix.mul_assoc, Matrix.mul_assoc (R^i)ᴴ, step,
        Matrix.mul_sub, Matrix.mul_one, Matrix.sub_mul, pow_succ' R i,
        conjTranspose_mul, Nat.succ_add, pow_succ' R (i+l)]
      simp only [Matrix.mul_assoc]
    rw [Finset.sum_range_succ, t, ← ih]
    abel

end

section
variable {ι κ τ : Type*} [Fintype ι] [Fintype κ] [Fintype τ]
  [DecidableEq ι] [DecidableEq κ]

/-- U is the partial isometry of the visits V, under a positive Gram bound. -/
theorem trace_surplus (V U : Matrix ι κ ℝ) (C : Matrix τ ι ℝ)
    (a : ℝ) (ha : 0 ≤ a) (unit : Uᴴ*U = 1)
    (visit : (V*Vᴴ - a • (U*Uᴴ)).PosSemidef)
    (quiet : (1-Cᴴ*C).PosSemidef) :
    a*(trace (Cᴴ*C) - (trace (1 : Matrix ι ι ℝ) - trace (1 : Matrix κ κ ℝ))) ≤
    trace (C*(V*Vᴴ)*Cᴴ) := by
  let Q := 1 - U*Uᴴ
  have sq : Qᴴ*Q = Q := by
    unfold Q
    rw [conjTranspose_sub, conjTranspose_one, conjTranspose_mul,
        conjTranspose_conjTranspose, Matrix.sub_mul, Matrix.one_mul, Matrix.mul_sub,
        Matrix.mul_one, Matrix.mul_assoc U, ← Matrix.mul_assoc Uᴴ, unit,
        Matrix.one_mul, sub_self, sub_zero]
  have tq : trace Q = trace (1 : Matrix ι ι ℝ) - trace (1 : Matrix κ κ ℝ) := by
    unfold Q
    rw [trace_sub, trace_mul_comm U, unit]
  have h := (quiet.mul_mul_conjTranspose_same Q).trace_nonneg
  rw [trace_mul_cycle, sq, trace_mul_comm Q, Matrix.sub_mul, Matrix.one_mul, trace_sub, tq] at h
  unfold Q at h
  rw [Matrix.mul_sub, Matrix.mul_one, trace_sub] at h
  have t := (visit.mul_mul_conjTranspose_same C).trace_nonneg
  rw [Matrix.mul_sub, Matrix.mul_smul, Matrix.sub_mul, Matrix.smul_mul,
    trace_sub, trace_smul, smul_eq_mul, trace_mul_cycle C (U*Uᴴ) Cᴴ] at t
  linarith [mul_le_mul_of_nonneg_left h ha]

end

end D0FirstOpening
