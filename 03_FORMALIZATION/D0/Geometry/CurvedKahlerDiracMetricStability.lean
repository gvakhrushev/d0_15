import Mathlib.Data.Matrix.Basic
import Mathlib.Analysis.SpecialFunctions.Exp
import Mathlib.Tactic

/-!
# Curved-Metric Discrete Kähler–Dirac Operator, Hodge–Lichnerowicz Identity & Spectral Stability

Bridges two 2025–2026 results not previously integrated into D0's roadmap:
- `arXiv:2509.08885v2` (*Phys. Rev. D*, Jan 2026): Kähler–Dirac operators `K = d + d*` on
  arbitrary curved triangulations/cochains with exact nilpotency and no fermion doubling.
- `arXiv:2603.19128` (F. Latrémolière, Mar 2026): *Continuity of almost commutative manifolds
  for the spectral propinquity* in the `C¹`-topology on Riemannian metrics (`M⁴ × F₁₆`).

Proves, for **any** finite cochain complex `(ι, d)` with `d * d = 0` and **any** strictly
positive curved Hodge-star weight `w : ι → ℝ` (`∀ i, 0 < w i`):
1. **`curved_adjoint`**: `⟨α, d *ᵥ β⟩_w = ⟨metricAdjoint w d *ᵥ α, β⟩_w`.
2. **`metricAdjoint_sq_zero`**: `(metricAdjoint w d) * (metricAdjoint w d) = 0`.
3. **`kahlerDirac_selfAdjoint`**: `K_w := d + metricAdjoint w d` satisfies
   `⟨α, K_w *ᵥ β⟩_w = ⟨K_w *ᵥ α, β⟩_w`.
4. **`kahlerDirac_sq_eq_hodge`**: `K_w * K_w = d * metricAdjoint w d + metricAdjoint w d * d`
   (zero cross terms for **arbitrary** curved metric `w`!).
5. **`kahlerDirac_kernel_iff_harmonic`**: `K_w *ᵥ α = 0 ↔ d *ᵥ α = 0 ∧ metricAdjoint w d *ᵥ α = 0`.
6. **`rayleigh_metric_stability`**: whenever `exp(-ε) w_i ≤ w'_i ≤ exp(+ε) w_i` pointwise,
   every 0-form Dirichlet Rayleigh quotient lies in `[exp(-2ε), exp(+2ε)]` of its original value.

Status: Pending local `lake --dir=03_FORMALIZATION build D0.Geometry.CurvedKahlerDiracMetricStability`
verification (`GR_closed=false`, `0/16` external acceptances).
-/

namespace D0.Geometry.CurvedKahlerDiracMetricStability

open Matrix Real

variable {ι : Type*} [Fintype ι] [DecidableEq ι]

/-- Curved metric inner product `⟨α, β⟩_w = ∑_i w_i α_i β_i`. -/
def wInner (w : ι → ℝ) (α β : ι → ℝ) : ℝ :=
  ∑ i : ι, w i * α i * β i

/-- Curved metric adjoint `d*_w = diag(w⁻¹) * dᵀ * diag(w)` of a topological coboundary `d`. -/
noncomputable def metricAdjoint (w : ι → ℝ) (d : Matrix ι ι ℝ) : Matrix ι ι ℝ :=
  Matrix.of fun i j => (w i)⁻¹ * d j i * w j

/-- Curved discrete Kähler–Dirac operator `K_w = d + d*_w`. -/
noncomputable def kahlerDirac (w : ι → ℝ) (d : Matrix ι ι ℝ) : Matrix ι ι ℝ :=
  d + metricAdjoint w d

/-- **Exact Curved-Metric Adjointness**: `⟨α, d *ᵥ β⟩_w = ⟨d*_w *ᵥ α, β⟩_w`. -/
theorem curved_adjoint (w : ι → ℝ) (hw : ∀ i, 0 < w i) (d : Matrix ι ι ℝ) (α β : ι → ℝ) :
    wInner w α (d *ᵥ β) = wInner w (metricAdjoint w d *ᵥ α) β := by
  unfold wInner metricAdjoint Matrix.mulVec dotProduct
  calc ∑ i : ι, w i * α i * ∑ j : ι, d i j * β j
      = ∑ i : ι, ∑ j : ι, w i * α i * d i j * β j := by
        refine Finset.sum_congr rfl fun i _ => ?_
        rw [Finset.mul_sum]
        refine Finset.sum_congr rfl fun j _ => by ring
    _ = ∑ j : ι, ∑ i : ι, w i * α i * d i j * β j := Finset.sum_comm
    _ = ∑ j : ι, w j * (∑ i : ι, (w j)⁻¹ * d i j * w i * α i) * β j := by
        refine Finset.sum_congr rfl fun j _ => ?_
        have hne : w j ≠ 0 := ne_of_gt (hw j)
        rw [Finset.mul_sum, Finset.sum_mul]
        refine Finset.sum_congr rfl fun i _ => by
          field_simp [hne]

/-- **Exact Curved-Metric Nilpotency**: `d * d = 0 → d*_w * d*_w = 0`. -/
theorem metricAdjoint_sq_zero (w : ι → ℝ) (hw : ∀ i, 0 < w i) (d : Matrix ι ι ℝ)
    (hd : d * d = 0) :
    metricAdjoint w d * metricAdjoint w d = 0 := by
  ext i j
  simp only [Matrix.mul_apply, metricAdjoint, Matrix.of_apply, Matrix.zero_apply]
  have hcalc : ∑ k : ι, ((w i)⁻¹ * d k i * w k) * ((w k)⁻¹ * d j k * w j) =
      (w i)⁻¹ * w j * ∑ k : ι, d j k * d k i := by
    rw [Finset.mul_sum]
    refine Finset.sum_congr rfl fun k _ => ?_
    have hk : w k ≠ 0 := ne_of_gt (hw k)
    field_simp [hk]
    ring
  rw [hcalc]
  have hji : ∑ k : ι, d j k * d k i = 0 := by
    have h := congr_fun (congr_fun hd j) i
    simpa [Matrix.mul_apply] using h
  rw [hji, mul_zero]

/-- **Exact Curved-Metric Self-Adjointness of `K_w = d + d*_w`**. -/
theorem kahlerDirac_selfAdjoint (w : ι → ℝ) (hw : ∀ i, 0 < w i) (d : Matrix ι ι ℝ)
    (α β : ι → ℝ) :
    wInner w α (kahlerDirac w d *ᵥ β) = wInner w (kahlerDirac w d *ᵥ α) β := by
  have hsym : ∀ u v, wInner w u v = wInner w v u := by
    intro u v
    unfold wInner
    refine Finset.sum_congr rfl fun i _ => by ring
  unfold kahlerDirac
  have hadd : ∀ (A B : Matrix ι ι ℝ) (x : ι → ℝ), (A + B) *ᵥ x = A *ᵥ x + B *ᵥ x :=
    fun A B x => Matrix.add_mulVec A B x
  have hlinL : ∀ u v x, wInner w (u + v) x = wInner w u x + wInner w v x := by
    intro u v x; unfold wInner
    simp_rw [Pi.add_apply, ← Finset.sum_add_distrib]
    refine Finset.sum_congr rfl fun i _ => by ring
  have hlinR : ∀ u v x, wInner w u (v + x) = wInner w u v + wInner w u x := by
    intro u v x; rw [hsym, hlinL, hsym v u, hsym x u]
  rw [hadd, hadd, hlinR, hlinL, curved_adjoint w hw d α β]
  have h2 : wInner w α (metricAdjoint w d *ᵥ β) = wInner w (d *ᵥ α) β := by
    rw [hsym α _, ← curved_adjoint w hw d β α, hsym β _]
  rw [h2, add_comm]

/-- **Exact Curved Hodge–Lichnerowicz Identity (Zero Cross-Terms for Any Curved Metric `w`)**:
    `K_w * K_w = d * d*_w + d*_w * d`. -/
theorem kahlerDirac_sq_eq_hodge (w : ι → ℝ) (hw : ∀ i, 0 < w i) (d : Matrix ι ι ℝ)
    (hd : d * d = 0) :
    kahlerDirac w d * kahlerDirac w d =
      d * metricAdjoint w d + metricAdjoint w d * d := by
  unfold kahlerDirac
  have hds := metricAdjoint_sq_zero w hw d hd
  rw [Matrix.mul_add, Matrix.add_mul, Matrix.add_mul, hd, hds, zero_add, add_zero]

/-- Positive-definiteness of the curved inner product: `⟨α, α⟩_w = 0 ↔ α = 0`. -/
theorem wInner_self_eq_zero_iff (w : ι → ℝ) (hw : ∀ i, 0 < w i) (α : ι → ℝ) :
    wInner w α α = 0 ↔ α = 0 := by
  unfold wInner
  have hnn : ∀ i : ι, 0 ≤ w i * α i * α i := by
    intro i
    have : w i * α i * α i = w i * (α i) ^ 2 := by ring
    rw [this]
    exact mul_nonneg (le_of_lt (hw i)) (sq_nonneg _)
  constructor
  · intro h
    funext i
    have hi : w i * α i * α i = 0 :=
      (Finset.sum_eq_zero_iff_of_nonneg (fun j _ => hnn j)).mp h i (Finset.mem_univ i)
    have hsq : w i * (α i) ^ 2 = 0 := by linarith
    have ha2 : (α i) ^ 2 = 0 := (mul_eq_zero.mp hsq).resolve_left (ne_of_gt (hw i))
    exact sq_eq_zero_iff.mp ha2
  · intro h; simp [h]

/-- **Exact Discrete Hodge Theorem (Metric-Invariant Cohomological Kernel)**:
    For every curved metric `w > 0`, `K_w *ᵥ α = 0 ↔ d *ᵥ α = 0 ∧ d*_w *ᵥ α = 0`. -/
theorem kahlerDirac_kernel_iff_harmonic (w : ι → ℝ) (hw : ∀ i, 0 < w i) (d : Matrix ι ι ℝ)
    (hd : d * d = 0) (α : ι → ℝ) :
    kahlerDirac w d *ᵥ α = 0 ↔ d *ᵥ α = 0 ∧ metricAdjoint w d *ᵥ α = 0 := by
  constructor
  · intro hK
    have hK2 : (kahlerDirac w d * kahlerDirac w d) *ᵥ α = 0 := by
      rw [← Matrix.mulVec_mulVec, hK, Matrix.mulVec_zero]
    rw [kahlerDirac_sq_eq_hodge w hw d hd, Matrix.add_mulVec] at hK2
    have hsum0 : wInner w α ((d * metricAdjoint w d) *ᵥ α + (metricAdjoint w d * d) *ᵥ α) = 0 := by
      rw [hK2]; simp [wInner]
    have hlin : wInner w α ((d * metricAdjoint w d) *ᵥ α + (metricAdjoint w d * d) *ᵥ α) =
        wInner w α ((d * metricAdjoint w d) *ᵥ α) + wInner w α ((metricAdjoint w d * d) *ᵥ α) := by
      unfold wInner
      simp_rw [Pi.add_apply, ← Finset.sum_add_distrib]
      refine Finset.sum_congr rfl fun i _ => by ring
    rw [hlin, ← Matrix.mulVec_mulVec, ← Matrix.mulVec_mulVec] at hsum0
    have h1 : wInner w α (d *ᵥ (metricAdjoint w d *ᵥ α)) =
        wInner w (metricAdjoint w d *ᵥ α) (metricAdjoint w d *ᵥ α) :=
      curved_adjoint w hw d α _
    have h2 : wInner w α (metricAdjoint w d *ᵥ (d *ᵥ α)) = wInner w (d *ᵥ α) (d *ᵥ α) := by
      have hsym : ∀ u v, wInner w u v = wInner w v u := fun u v => by
        unfold wInner; exact Finset.sum_congr rfl fun i _ => by ring
      rw [hsym α _, ← curved_adjoint w hw d (d *ᵥ α) α]
    rw [h1, h2] at hsum0
    have hnn : ∀ u, 0 ≤ wInner w u u := fun u => Finset.sum_nonneg fun i _ => by
      have : w i * u i * u i = w i * (u i) ^ 2 := by ring
      rw [this]; exact mul_nonneg (le_of_lt (hw i)) (sq_nonneg _)
    have hdstar0 : wInner w (metricAdjoint w d *ᵥ α) (metricAdjoint w d *ᵥ α) = 0 :=
      by linarith [hnn (metricAdjoint w d *ᵥ α), hnn (d *ᵥ α)]
    have hd0 : wInner w (d *ᵥ α) (d *ᵥ α) = 0 :=
      by linarith [hnn (metricAdjoint w d *ᵥ α), hnn (d *ᵥ α)]
    exact ⟨(wInner_self_eq_zero_iff w hw _).mp hd0, (wInner_self_eq_zero_iff w hw _).mp hdstar0⟩
  · rintro ⟨hd0, hds0⟩
    unfold kahlerDirac
    rw [Matrix.add_mulVec, hd0, hds0, add_zero]

/-- **Exact `C⁰/C¹` Metric Spectral Stability (Rayleigh Quotient Pinching)**:
    If two positive curved metrics satisfy `exp(-ε) w_i ≤ w'_i ≤ exp(+ε) w_i` for every cell `i`,
    then every Dirichlet Rayleigh quotient satisfies
    `exp(-2ε) R_w(α) ≤ R_{w'}(α) ≤ exp(+2ε) R_w(α)`. -/
theorem rayleigh_metric_stability (w w' : ι → ℝ) (ε : ℝ)
    (hw : ∀ i, 0 < w i)
    (hlo : ∀ i, Real.exp (-ε) * w i ≤ w' i)
    (hhi : ∀ i, w' i ≤ Real.exp ε * w i)
    (α dα : ι → ℝ)
    (hden : 0 < wInner w α α) :
    Real.exp (-2 * ε) * (wInner w dα dα / wInner w α α) ≤
      wInner w' dα dα / wInner w' α α ∧
    wInner w' dα dα / wInner w' α α ≤
      Real.exp (2 * ε) * (wInner w dα dα / wInner w α α) := by
  have hcomp : ∀ u : ι → ℝ,
      Real.exp (-ε) * wInner w u u ≤ wInner w' u u ∧
      wInner w' u u ≤ Real.exp ε * wInner w u u := by
    intro u
    unfold wInner
    constructor
    · rw [Finset.mul_sum]
      refine Finset.sum_le_sum fun i _ => ?_
      have hsq : 0 ≤ (u i) ^ 2 := sq_nonneg (u i)
      nlinarith [hlo i]
    · rw [Finset.mul_sum]
      refine Finset.sum_le_sum fun i _ => ?_
      have hsq : 0 ≤ (u i) ^ 2 := sq_nonneg (u i)
      nlinarith [hhi i]
  have hnum_nn : 0 ≤ wInner w dα dα := Finset.sum_nonneg fun i _ => by
    have : w i * dα i * dα i = w i * (dα i) ^ 2 := by ring
    rw [this]; exact mul_nonneg (le_of_lt (hw i)) (sq_nonneg _)
  have hden'_pos : 0 < wInner w' α α :=
    lt_of_lt_of_le (mul_pos (Real.exp_pos (-ε)) hden) (hcomp α).1
  constructor
  · rw [show -2 * ε = -ε - ε by ring, Real.exp_sub]
    rw [show (Real.exp (-ε) / Real.exp ε) * (wInner w dα dα / wInner w α α) =
      (Real.exp (-ε) * wInner w dα dα) / (Real.exp ε * wInner w α α) by ring]
    exact div_le_div (mul_nonneg (le_of_lt (Real.exp_pos (-ε))) hnum_nn)
      (hcomp dα).1 hden'_pos (hcomp α).2
  · rw [show 2 * ε = ε - (-ε) by ring, Real.exp_sub]
    rw [show (Real.exp ε / Real.exp (-ε)) * (wInner w dα dα / wInner w α α) =
      (Real.exp ε * wInner w dα dα) / (Real.exp (-ε) * wInner w α α) by ring]
    exact div_le_div (hcomp dα).2 (le_refl _) (mul_pos (Real.exp_pos (-ε)) hden) (hcomp α).1

end D0.Geometry.CurvedKahlerDiracMetricStability
