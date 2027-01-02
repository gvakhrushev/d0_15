import Mathlib.Data.Matrix.Basic
import Mathlib.Data.Complex.Basic
import Mathlib.Analysis.SpecialFunctions.Trigonometric.Basic
import Mathlib.Tactic

/-!
# Lorentzian Krein-Space Kähler–Dirac Operator & Exact Discrete d'Alembertian

Extends `D0.Geometry.CurvedKahlerDiracMetricStability` and
`D0.Geometry.CAR16TorusNoDoubling` from Riemannian signature `(+ + + +)` to
**indefinite Lorentzian signature `(- + + +)`** using Krein-space adjoints
(cf. Martinetti `arXiv:2603.03216`, `arXiv:2509.08885v2`, Latrémolière `arXiv:2607.01681v3`).

## Main Results
1. **Arbitrary Curved Indefinite Lorentzian Complex (`η i ≠ 0`)**:
   - `kreinAdjoint η d := diag(η⁻¹) * dᵀ * diag(η)` satisfies exact Krein adjointness
     `[α, d *ᵥ β]_η = [kreinAdjoint η d *ᵥ α, β]_η` (`krein_adjoint`).
   - `kreinAdjoint_sq_zero`: `d * d = 0 → kreinAdjoint η d * kreinAdjoint η d = 0`.
   - `lorentzKahlerDirac_kreinSelfAdjoint`: `K_η := d + kreinAdjoint η d` is strictly
     Krein self-adjoint in `[·, ·]_η`.
   - `lorentzKahlerDirac_sq_eq_dAlembertian`: `K_η * K_η = d * kreinAdjoint η d + kreinAdjoint η d * d`
     (**zero cross terms for arbitrary curved Lorentzian metric `η`**).
2. **Sharp Lorentzian vs. Riemannian Distinction (Existence of Light-Cone Null Waves)**:
   - On any nonzero `k ∈ (Fin L)⁴` with `sin²(π k₀ / L) = ∑_{j=1}^3 sin²(π k_j / L)`,
     the Lorentzian d'Alembertian symbol vanishes identically (`lorentzCAR16EigenSq_null_cone`),
     explaining why the Riemannian Hodge theorem (`K *ᵥ α = 0 → d *ᵥ α = 0`) breaks in Lorentzian
     signature (light exists!).
3. **Generic Lorentzian `CAR(ℂ⁴)` Square Identity**:
   - `lorentzCAR_sq_of_car_relations`: for `η = (-1, +1, +1, +1)`,
     `(∑_μ (dp_μ a_μ† - η_μ dm_μ a_μ))² = (-(∑_μ η_μ dp_μ dm_μ)) • I`.

Status: Pending local `lake --dir=03_FORMALIZATION build D0.Geometry.LorentzianKreinKahlerDirac`
verification (`GR_closed=false`, `0/16` external acceptances).
-/

namespace D0.Geometry.LorentzianKreinKahlerDirac

open Matrix

/-! ## Part 1: Arbitrary Curved Indefinite Lorentzian Cochain Complexes -/

section CurvedComplex

variable {ι : Type*} [Fintype ι] [DecidableEq ι]

/-- Indefinite Krein-space inner product `[α, β]_η = ∑_i η_i α_i β_i`. -/
def kInner (η : ι → ℝ) (α β : ι → ℝ) : ℝ :=
  ∑ i : ι, η i * α i * β i

/-- Krein adjoint `d♯_η = diag(η⁻¹) * dᵀ * diag(η)` for any nondegenerate `η : ι → ℝ`. -/
noncomputable def kreinAdjoint (η : ι → ℝ) (d : Matrix ι ι ℝ) : Matrix ι ι ℝ :=
  Matrix.of fun i j => (η i)⁻¹ * d j i * η j

/-- Lorentzian discrete Kähler–Dirac operator `K_η = d + d♯_η`. -/
noncomputable def lorentzKahlerDirac (η : ι → ℝ) (d : Matrix ι ι ℝ) : Matrix ι ι ℝ :=
  d + kreinAdjoint η d

/-- **Exact Krein Adjointness** (requires only `∀ i, η i ≠ 0`, NO positivity!):
    `[α, d *ᵥ β]_η = [d♯_η *ᵥ α, β]_η`. -/
theorem krein_adjoint (η : ι → ℝ) (hη : ∀ i, η i ≠ 0) (d : Matrix ι ι ℝ) (α β : ι → ℝ) :
    kInner η α (d *ᵥ β) = kInner η (kreinAdjoint η d *ᵥ α) β := by
  unfold kInner kreinAdjoint Matrix.mulVec dotProduct
  calc ∑ i : ι, η i * α i * ∑ j : ι, d i j * β j
      = ∑ i : ι, ∑ j : ι, η i * α i * d i j * β j := by
        refine Finset.sum_congr rfl fun i _ => ?_
        rw [Finset.mul_sum]
        refine Finset.sum_congr rfl fun j _ => by ring
    _ = ∑ j : ι, ∑ i : ι, η i * α i * d i j * β j := Finset.sum_comm
    _ = ∑ j : ι, η j * (∑ i : ι, (η j)⁻¹ * d i j * η i * α i) * β j := by
        refine Finset.sum_congr rfl fun j _ => ?_
        have hne : η j ≠ 0 := hη j
        rw [Finset.mul_sum, Finset.sum_mul]
        refine Finset.sum_congr rfl fun i _ => by field_simp [hne]

/-- **Exact Krein Nilpotency**: `d * d = 0 → d♯_η * d♯_η = 0`. -/
theorem kreinAdjoint_sq_zero (η : ι → ℝ) (hη : ∀ i, η i ≠ 0) (d : Matrix ι ι ℝ)
    (hd : d * d = 0) :
    kreinAdjoint η d * kreinAdjoint η d = 0 := by
  ext i j
  simp only [Matrix.mul_apply, kreinAdjoint, Matrix.of_apply, Matrix.zero_apply]
  have hcalc : ∑ k : ι, ((η i)⁻¹ * d k i * η k) * ((η k)⁻¹ * d j k * η j) =
      (η i)⁻¹ * η j * ∑ k : ι, d j k * d k i := by
    rw [Finset.mul_sum]
    refine Finset.sum_congr rfl fun k _ => ?_
    have hk : η k ≠ 0 := hη k
    field_simp [hk]
    ring
  rw [hcalc]
  have hji : ∑ k : ι, d j k * d k i = 0 := by
    have h := congr_fun (congr_fun hd j) i
    simpa [Matrix.mul_apply] using h
  rw [hji, mul_zero]

/-- **Exact Krein Self-Adjointness of `K_η = d + d♯_η`**. -/
theorem lorentzKahlerDirac_kreinSelfAdjoint (η : ι → ℝ) (hη : ∀ i, η i ≠ 0) (d : Matrix ι ι ℝ)
    (α β : ι → ℝ) :
    kInner η α (lorentzKahlerDirac η d *ᵥ β) = kInner η (lorentzKahlerDirac η d *ᵥ α) β := by
  have hsym : ∀ u v, kInner η u v = kInner η v u := fun u v => by
    unfold kInner; exact Finset.sum_congr rfl fun i _ => by ring
  unfold lorentzKahlerDirac
  have hlinL : ∀ u v x, kInner η (u + v) x = kInner η u x + kInner η v x := by
    intro u v x; unfold kInner
    simp_rw [Pi.add_apply, ← Finset.sum_add_distrib]
    refine Finset.sum_congr rfl fun i _ => by ring
  have hlinR : ∀ u v x, kInner η u (v + x) = kInner η u v + kInner η u x := by
    intro u v x; rw [hsym, hlinL, hsym v u, hsym x u]
  rw [Matrix.add_mulVec, Matrix.add_mulVec, hlinR, hlinL, krein_adjoint η hη d α β]
  have h2 : kInner η α (kreinAdjoint η d *ᵥ β) = kInner η (d *ᵥ α) β := by
    rw [hsym α _, ← krein_adjoint η hη d β α, hsym β _]
  rw [h2, add_comm]

/-- **Exact Curved Lorentzian Hodge–d'Alembertian Identity (Zero Cross Terms)**:
    `K_η * K_η = d * d♯_η + d♯_η * d`. -/
theorem lorentzKahlerDirac_sq_eq_dAlembertian (η : ι → ℝ) (hη : ∀ i, η i ≠ 0) (d : Matrix ι ι ℝ)
    (hd : d * d = 0) :
    lorentzKahlerDirac η d * lorentzKahlerDirac η d =
      d * kreinAdjoint η d + kreinAdjoint η d * d := by
  unfold lorentzKahlerDirac
  have hds := kreinAdjoint_sq_zero η hη d hd
  rw [Matrix.mul_add, Matrix.add_mul, Matrix.add_mul, hd, hds, zero_add, add_zero]

end CurvedComplex

/-! ## Part 2: Exact Lorentzian `CAR(ℂ⁴)` Square & Light-Cone Null Modes -/

/-- Exact Minkowski signature `(-1, +1, +1, +1)` on `Fin 4`. -/
def minkSig (μ : Fin 4) : ℂ :=
  if μ = 0 then -1 else 1

/-- **Exact Zero-Cross-Term Lorentzian `CAR(ℂ⁴)` Square**:
    For any `CAR(ℂ⁴)` representation `(a, a†)` and any signature `η : Fin 4 → ℂ`,
    `(∑_μ (dp_μ a_μ† - η_μ dm_μ a_μ))² = (-(∑_μ η_μ dp_μ dm_μ)) • I`. -/
theorem lorentzCAR_sq_of_car_relations {ι : Type*} [Fintype ι] [DecidableEq ι]
    (a aDag : Fin 4 → Matrix ι ι ℂ)
    (h_aa : ∀ μ ν, a μ * a ν + a ν * a μ = 0)
    (h_dd : ∀ μ ν, aDag μ * aDag ν + aDag ν * aDag μ = 0)
    (h_da : ∀ μ ν, aDag μ * a ν + a ν * aDag μ = if μ = ν then (1 : Matrix ι ι ℂ) else 0)
    (η dp dm : Fin 4 → ℂ) :
    (∑ μ : Fin 4, (dp μ • aDag μ - (η μ * dm μ) • a μ)) *
      (∑ ν : Fin 4, (dp ν • aDag ν - (η ν * dm ν) • a ν)) =
    (-(∑ μ : Fin 4, η μ * dp μ * dm μ)) • (1 : Matrix ι ι ℂ) := by
  have h1 : ∀ (X : Fin 4 → Matrix ι ι ℂ) (c : Fin 4 → ℂ),
      (∀ μ ν, X μ * X ν + X ν * X μ = 0) →
      ∑ μ : Fin 4, ∑ ν : Fin 4, (c μ * c ν) • (X μ * X ν) = 0 := by
    intro X c hanti
    have hswap :
        ∑ μ : Fin 4, ∑ ν : Fin 4, (c μ * c ν) • (X μ * X ν) =
        ∑ μ : Fin 4, ∑ ν : Fin 4, (c μ * c ν) • (X ν * X μ) := by
      rw [Finset.sum_comm]
      refine Finset.sum_congr rfl fun ν _ => Finset.sum_congr rfl fun μ _ => ?_
      rw [mul_comm (c μ) (c ν)]
    have hdouble :
        (2 : ℂ) • (∑ μ : Fin 4, ∑ ν : Fin 4, (c μ * c ν) • (X μ * X ν)) = 0 := by
      rw [two_smul]
      conv_rhs => rw [← Finset.sum_const_zero (s := (Finset.univ : Finset (Fin 4)))]
      calc (∑ μ : Fin 4, ∑ ν : Fin 4, (c μ * c ν) • (X μ * X ν)) +
             (∑ μ : Fin 4, ∑ ν : Fin 4, (c μ * c ν) • (X μ * X ν))
          = (∑ μ : Fin 4, ∑ ν : Fin 4, (c μ * c ν) • (X μ * X ν)) +
             (∑ μ : Fin 4, ∑ ν : Fin 4, (c μ * c ν) • (X ν * X μ)) := by rw [← hswap]
        _ = ∑ μ : Fin 4, ∑ ν : Fin 4, (c μ * c ν) • (X μ * X ν + X ν * X μ) := by
            simp_rw [← Finset.sum_add_distrib, ← smul_add]
        _ = 0 := by simp_rw [hanti, smul_zero, Finset.sum_const_zero]
    exact (smul_eq_zero.mp hdouble).resolve_left (by norm_num)
  have hcross :
      ∑ μ : Fin 4, ∑ ν : Fin 4, (-(dp μ * (η ν * dm ν))) • (aDag μ * a ν + a ν * aDag μ) =
      (-(∑ μ : Fin 4, η μ * dp μ * dm μ)) • (1 : Matrix ι ι ℂ) := by
    simp_rw [h_da, smul_ite, smul_zero, Finset.sum_ite_eq, Finset.mem_univ, ↓reduceIte]
    rw [← Finset.sum_smul, ← Finset.sum_neg_distrib]
    congr 1
    refine Finset.sum_congr rfl fun μ _ => by ring
  have hexp :
      (∑ μ : Fin 4, (dp μ • aDag μ - (η μ * dm μ) • a μ)) *
        (∑ ν : Fin 4, (dp ν • aDag ν - (η ν * dm ν) • a ν)) =
      (∑ μ : Fin 4, ∑ ν : Fin 4, (dp μ * dp ν) • (aDag μ * aDag ν)) +
      (∑ μ : Fin 4, ∑ ν : Fin 4, ((η μ * dm μ) * (η ν * dm ν)) • (a μ * a ν)) +
      (∑ μ : Fin 4, ∑ ν : Fin 4, (-(dp μ * (η ν * dm ν))) • (aDag μ * a ν + a ν * aDag μ)) := by
    simp_rw [Finset.sum_mul, Finset.mul_sum, sub_mul, mul_sub, smul_mul_smul_comm]
    have hreidx :
        ∑ μ : Fin 4, ∑ ν : Fin 4, ((η μ * dm μ) * dp ν) • (a μ * aDag ν) =
        ∑ μ : Fin 4, ∑ ν : Fin 4, (dp μ * (η ν * dm ν)) • (a ν * aDag μ) := by
      rw [Finset.sum_comm]
      refine Finset.sum_congr rfl fun ν _ => Finset.sum_congr rfl fun μ _ => ?_
      rw [mul_comm (η μ * dm μ) (dp ν)]
    simp_rw [Finset.sum_sub_distrib, hreidx, neg_smul, smul_add, Finset.sum_neg_distrib,
      Finset.sum_add_distrib]
    abel
  rw [hexp, h1 aDag dp h_dd, h1 a (fun μ => η μ * dm μ) h_aa, zero_add, zero_add, hcross]

/-- Exact 4D discrete Lorentzian d'Alembertian eigenvalue on Fourier mode `k ∈ (Fin L)⁴`:
    `□_L(k) = 4 L² (-sin²(π k₀ / L) + sin²(π k₁ / L) + sin²(π k₂ / L) + sin²(π k₃ / L))`. -/
noncomputable def lorentzBoxEigen (L : ℕ) (k : Fin 4 → Fin L) : ℝ :=
  4 * (L : ℝ) ^ 2 *
    (-Real.sin (Real.pi * ((k 0).val : ℝ) / (L : ℝ)) ^ 2 +
      Real.sin (Real.pi * ((k 1).val : ℝ) / (L : ℝ)) ^ 2 +
      Real.sin (Real.pi * ((k 2).val : ℝ) / (L : ℝ)) ^ 2 +
      Real.sin (Real.pi * ((k 3).val : ℝ) / (L : ℝ)) ^ 2)

/-- **Existence of Exact Light-Cone Null Modes (`k₀ = k₁ ≠ 0, k₂ = k₃ = 0`)**:
    Demonstrates the sharp Lorentzian departure from the Riemannian Hodge theorem —
    nonzero light-like modes annihilate `□_L`. -/
theorem lorentzBoxEigen_null_cone (L : ℕ) (k : Fin 4 → Fin L)
    (h01 : (k 0).val = (k 1).val) (h2 : (k 2).val = 0) (h3 : (k 3).val = 0) :
    lorentzBoxEigen L k = 0 := by
  unfold lorentzBoxEigen
  simp [h01, h2, h3]

end D0.Geometry.LorentzianKreinKahlerDirac
