import Mathlib.Analysis.Calculus.Deriv.Basic
import Mathlib.Analysis.Calculus.Deriv.Add
import Mathlib.Analysis.Calculus.Deriv.Mul
import Mathlib.Analysis.Calculus.Deriv.Inv
import Mathlib.Analysis.Calculus.Deriv.Pow
import Mathlib.Analysis.SpecialFunctions.ExpDeriv
import Mathlib.Data.Fin.VecNotation
import Mathlib.Tactic

/-!
# Track 20A. Contracted Bianchi identity for spatially flat FLRW metrics

Research draft. Fix `g = diag(-1, a², a², a²)` and a positive, three times
differentiable scale factor. Homogeneity is built into `pd`. In this ansatz
the inverse metric, Christoffel symbols, Ricci tensor and Einstein tensor are
computed in the given coordinates, and all four divergence components vanish.

The time component for `Ric + c R g` is `(c + 1/2) R'`. It fixes `c` only
when `R'` is nonzero. The bounce at time 1 detects the coefficient. A de Sitter
example has strictly positive scalar curvature but detects no coefficient.
This calculation assumes the metric family. Its derivation from the physical
record and the general spacetime case are outside the result.
-/

namespace D0.GRClosure.CurvedLorentzianBianchi

open scoped BigOperators

/-- Three times differentiable positive scale factor `a : ℝ → ℝ` for a 4D spatially flat FLRW metric. -/
structure ScaleFactor where
  a : ℝ → ℝ
  pos : ∀ t, 0 < a t
  diff1 : Differentiable ℝ a
  diff2 : Differentiable ℝ (deriv a)
  diff3 : Differentiable ℝ (deriv (deriv a))

namespace ScaleFactor

variable (S : ScaleFactor)

/-- First time derivative `ȧ(t)`. -/
noncomputable abbrev da (t : ℝ) : ℝ := deriv S.a t

/-- Second time derivative `ä(t)`. -/
noncomputable abbrev dda (t : ℝ) : ℝ := deriv (deriv S.a) t

/-- Third time derivative `a'''(t)`. -/
noncomputable abbrev ddda (t : ℝ) : ℝ := deriv (deriv (deriv S.a)) t

lemma a_ne_zero (t : ℝ) : S.a t ≠ 0 := ne_of_gt (S.pos t)

/-- Coordinate partial derivative `∂_μ f(t)` for a spatially homogeneous function `f(t)`:
`∂_0 = deriv`, `∂_1 = ∂_2 = ∂_3 = 0`. -/
noncomputable def pd (μ : Fin 4) (f : ℝ → ℝ) (t : ℝ) : ℝ :=
  if μ = 0 then deriv f t else 0

/-- 4D Lorentzian FLRW metric `g_{μν}(t) = diag(-1, a(t)^2, a(t)^2, a(t)^2)`. -/
noncomputable def g (t : ℝ) (μ ν : Fin 4) : ℝ :=
  if μ = ν then (if μ = 0 then -1 else (S.a t) ^ 2) else 0

/-- Inverse 4D Lorentzian FLRW metric `g^{μν}(t) = diag(-1, a(t)^{-2}, a(t)^{-2}, a(t)^{-2})`. -/
noncomputable def gInv (t : ℝ) (μ ν : Fin 4) : ℝ :=
  if μ = ν then (if μ = 0 then -1 else ((S.a t) ^ 2)⁻¹) else 0

/-- Exact inverse identity `∑_λ g^{μλ} g_{λν} = δ^μ_ν`. -/
theorem gInv_mul_g (t : ℝ) (μ ν : Fin 4) :
    ∑ lam : Fin 4, S.gInv t μ lam * S.g t lam ν = if μ = ν then 1 else 0 := by
  have ha : S.a t ^ 2 ≠ 0 := pow_ne_zero 2 (S.a_ne_zero t)
  have hsum : ∑ lam : Fin 4, S.gInv t μ lam * S.g t lam ν = S.gInv t μ μ * S.g t μ ν := by
    rw [Finset.sum_eq_single μ]
    · intro b _ hb
      simp [gInv, hb.symm]
    · intro h; exact absurd (Finset.mem_univ μ) h
  rw [hsum]
  by_cases hμν : μ = ν
  · subst hμν
    by_cases h0 : μ = 0 <;> simp [g, gInv, h0, ha]
  · simp [g, hμν]

/-- Lorentzian signature determinant: `det g(t) = -a(t)^6 < 0`. -/
theorem metric_det_neg (t : ℝ) :
    S.g t 0 0 * S.g t 1 1 * S.g t 2 2 * S.g t 3 3 = -((S.a t) ^ 6) ∧
    S.g t 0 0 * S.g t 1 1 * S.g t 2 2 * S.g t 3 3 < 0 := by
  have hpos : 0 < S.a t := S.pos t
  constructor
  · simp [g]; ring
  · simp [g]
    have h6 : 0 < (S.a t) ^ 6 := pow_pos hpos 6
    linarith [show -(S.a t ^ 2 * S.a t ^ 2 * S.a t ^ 2) = -((S.a t) ^ 6) by ring]

/-- Derivative of `a(t)^2` is `2 a(t) ȧ(t)`. -/
lemma deriv_a_sq (t : ℝ) :
    deriv (fun s => (S.a s) ^ 2) t = 2 * S.a t * S.da t := by
  have h : HasDerivAt (fun s => (S.a s) ^ 2) (↑2 * S.a t ^ (2 - 1) * S.da t) t :=
    (S.diff1 t).hasDerivAt.pow 2
  rw [h.deriv]
  ring

/-- Partial derivative of a metric component `∂_μ g_{αβ}(t)`. -/
lemma pd_g (t : ℝ) (μ α β : Fin 4) :
    pd μ (fun s => S.g s α β) t =
      if μ = 0 ∧ α = β ∧ α ≠ 0 then 2 * S.a t * S.da t else 0 := by
  by_cases hμ : μ = 0
  · subst hμ
    by_cases hαβ : α = β
    · subst hαβ
      by_cases hα : α = 0
      · subst hα; simp [pd, g]
      · simp [pd, g, hα, S.deriv_a_sq t]
    · simp [pd, g, hαβ]
  · simp [pd, hμ]

/-- Exact Levi-Civita Christoffel symbols:
`Γ^ρ_{μν}(t) = (1/2) ∑_λ g^{ρλ}(t) (∂_μ g_{νλ} + ∂_ν g_{μλ} - ∂_λ g_{μν})`. -/
noncomputable def christoffel (t : ℝ) (ρ μ ν : Fin 4) : ℝ :=
  (1 / 2 : ℝ) * ∑ lam : Fin 4,
    S.gInv t ρ lam *
      (pd μ (fun s => S.g s ν lam) t +
       pd ν (fun s => S.g s μ lam) t -
       pd lam (fun s => S.g s μ ν) t)

/-- Closed-form Christoffel formula:
- `Γ^0_{ii} = a(t) ȧ(t)` for `i ∈ {1,2,3}`
- `Γ^i_{0i} = Γ^i_{i0} = ȧ(t) / a(t)` for `i ∈ {1,2,3}`
- all other components vanish. -/
theorem christoffel_closed (t : ℝ) (ρ μ ν : Fin 4) :
    S.christoffel t ρ μ ν =
      if ρ = 0 ∧ μ ≠ 0 ∧ μ = ν then S.a t * S.da t
      else if ρ ≠ 0 ∧ ((μ = 0 ∧ ν = ρ) ∨ (ν = 0 ∧ μ = ρ)) then S.da t / S.a t
      else 0 := by
  have ha : S.a t ≠ 0 := S.a_ne_zero t
  have hsum :
      ∑ lam : Fin 4, S.gInv t ρ lam *
        (pd μ (fun s => S.g s ν lam) t +
         pd ν (fun s => S.g s μ lam) t -
         pd lam (fun s => S.g s μ ν) t) =
      S.gInv t ρ ρ *
        (pd μ (fun s => S.g s ν ρ) t +
         pd ν (fun s => S.g s μ ρ) t -
         pd ρ (fun s => S.g s μ ν) t) := by
    rw [Finset.sum_eq_single ρ]
    · intro b _ hb; simp [gInv, hb.symm]
    · intro h; exact absurd (Finset.mem_univ ρ) h
  rw [christoffel, hsum, S.pd_g t μ ν ρ, S.pd_g t ν μ ρ, S.pd_g t ρ μ ν]
  by_cases hρ : ρ = 0
  · subst hρ
    by_cases hμ0 : μ = 0
    · subst hμ0; simp [gInv]
    · by_cases hμν : μ = ν
      · subst hμν; simp [gInv, hμ0]; ring
      · simp [gInv, hμ0, hμν]
  · by_cases hμ0 : μ = 0
    · subst hμ0
      by_cases hνρ : ν = ρ
      · subst hνρ; simp [gInv, hρ]; field_simp [ha]
      · simp [gInv, hρ, hνρ, Ne.symm hρ]
    · by_cases hν0 : ν = 0
      · subst hν0
        by_cases hμρ : μ = ρ
        · subst hμρ; simp [gInv, hρ]; field_simp [ha]
        · simp [gInv, hρ, hμρ, Ne.symm hρ]
      · simp [gInv, hρ, hμ0, hν0]

/-- Exact Riemann curvature tensor:
`R^ρ_{σμν} = ∂_μ Γ^ρ_{νσ} - ∂_ν Γ^ρ_{μσ} + ∑_λ (Γ^ρ_{μλ} Γ^λ_{νσ} - Γ^ρ_{νλ} Γ^λ_{μσ})`. -/
noncomputable def riemann (t : ℝ) (ρ σ μ ν : Fin 4) : ℝ :=
  pd μ (fun s => S.christoffel s ρ ν σ) t -
  pd ν (fun s => S.christoffel s ρ μ σ) t +
  ∑ lam : Fin 4,
    (S.christoffel t ρ μ lam * S.christoffel t lam ν σ -
     S.christoffel t ρ ν lam * S.christoffel t lam μ σ)

/-- Exact Ricci tensor `R_{σν}(t) = ∑_ρ R^ρ_{σρν}(t)`. -/
noncomputable def ricci (t : ℝ) (σ ν : Fin 4) : ℝ :=
  ∑ ρ : Fin 4, S.riemann t ρ σ ρ ν

/-- Derivative of `a(t) ȧ(t)` is `ȧ(t)^2 + a(t) ä(t)`. -/
lemma deriv_a_mul_da (t : ℝ) :
    deriv (fun s => S.a s * S.da s) t = (S.da t) ^ 2 + S.a t * S.dda t := by
  have h1 : HasDerivAt S.a (S.da t) t := (S.diff1 t).hasDerivAt
  have h2 : HasDerivAt S.da (S.dda t) t := (S.diff2 t).hasDerivAt
  have hm : HasDerivAt (fun s => S.a s * S.da s) (S.da t * S.da t + S.a t * S.dda t) t :=
    h1.mul h2
  rw [hm.deriv]
  ring

/-- Derivative of `ȧ(t) / a(t)` is `(a(t) ä(t) - ȧ(t)^2) / a(t)^2`. -/
lemma deriv_da_div_a (t : ℝ) :
    deriv (fun s => S.da s / S.a s) t = (S.a t * S.dda t - (S.da t) ^ 2) / (S.a t) ^ 2 := by
  have h1 : HasDerivAt S.da (S.dda t) t := (S.diff2 t).hasDerivAt
  have h2 : HasDerivAt S.a (S.da t) t := (S.diff1 t).hasDerivAt
  have hd : HasDerivAt (fun s => S.da s / S.a s)
      ((S.dda t * S.a t - S.da t * S.da t) / (S.a t) ^ 2) t :=
    h1.div h2 (S.a_ne_zero t)
  rw [hd.deriv]
  ring

/-- Partial derivative of a Christoffel symbol `∂_μ Γ^ρ_{αβ}(t)`. -/
lemma pd_christoffel (t : ℝ) (μ ρ α β : Fin 4) :
    pd μ (fun s => S.christoffel s ρ α β) t =
      if μ = 0 then
        if ρ = 0 ∧ α ≠ 0 ∧ α = β then (S.da t) ^ 2 + S.a t * S.dda t
        else if ρ ≠ 0 ∧ ((α = 0 ∧ β = ρ) ∨ (β = 0 ∧ α = ρ)) then
          (S.a t * S.dda t - (S.da t) ^ 2) / (S.a t) ^ 2
        else 0
      else 0 := by
  have hch : (fun s => S.christoffel s ρ α β) =
      (fun s => if ρ = 0 ∧ α ≠ 0 ∧ α = β then S.a s * S.da s
        else if ρ ≠ 0 ∧ ((α = 0 ∧ β = ρ) ∨ (β = 0 ∧ α = ρ)) then S.da s / S.a s
        else 0) := funext fun s => S.christoffel_closed s ρ α β
  rw [pd, hch]
  by_cases hμ : μ = 0
  · subst hμ
    simp only [ite_true]
    by_cases h1 : ρ = 0 ∧ α ≠ 0 ∧ α = β
    · simp only [if_pos h1, S.deriv_a_mul_da t]
    · by_cases h2 : ρ ≠ 0 ∧ ((α = 0 ∧ β = ρ) ∨ (β = 0 ∧ α = ρ))
      · simp only [if_neg h1, if_pos h2, S.deriv_da_div_a t]
      · simp only [if_neg h1, if_neg h2, deriv_const]
  · simp [hμ]

/-- Closed-form Ricci tensor from the Christoffel/Riemann definitions:
- `R_{00} = -3 ä / a`
- `R_{ii} = a ä + 2 ȧ^2` for `i ∈ {1,2,3}`
- `R_{σν} = 0` for `σ ≠ ν`. -/
theorem ricci_closed (t : ℝ) (σ ν : Fin 4) :
    S.ricci t σ ν =
      if σ = ν then
        (if σ = 0 then -3 * (S.dda t / S.a t)
         else S.a t * S.dda t + 2 * (S.da t) ^ 2)
      else 0 := by
  have ha : S.a t ≠ 0 := S.a_ne_zero t
  unfold ricci riemann
  simp only [S.pd_christoffel t, S.christoffel_closed t, Fin.sum_univ_four]
  fin_cases σ <;> fin_cases ν <;> simp <;> field_simp [ha] <;> ring

/-- Exact Ricci scalar `R(t) = ∑_{μ,ν} g^{μν}(t) R_{μν}(t)`. -/
noncomputable def ricciScalar (t : ℝ) : ℝ :=
  ∑ μ : Fin 4, ∑ ν : Fin 4, S.gInv t μ ν * S.ricci t μ ν

/-- Closed-form Ricci scalar: `R(t) = 6 (ä/a + ȧ^2/a^2)`. -/
theorem ricciScalar_closed (t : ℝ) :
    S.ricciScalar t = 6 * (S.dda t / S.a t + (S.da t) ^ 2 / (S.a t) ^ 2) := by
  have ha : S.a t ≠ 0 := S.a_ne_zero t
  simp [ricciScalar, gInv, ricci_closed, Fin.sum_univ_four]
  field_simp [ha]
  ring

/-- Exact Einstein tensor `G_{μν}(t) = R_{μν}(t) - (1/2) R(t) g_{μν}(t)`. -/
noncomputable def einstein (t : ℝ) (μ ν : Fin 4) : ℝ :=
  S.ricci t μ ν - (1 / 2 : ℝ) * S.ricciScalar t * S.g t μ ν

/-- Closed-form Einstein tensor:
- `G_{00} = 3 (ȧ/a)^2`
- `G_{ii} = -(2 a ä + ȧ^2)` for `i ∈ {1,2,3}`
- `G_{μν} = 0` for `μ ≠ ν`. -/
theorem einstein_closed (t : ℝ) (μ ν : Fin 4) :
    S.einstein t μ ν =
      if μ = ν then
        (if μ = 0 then 3 * (S.da t) ^ 2 / (S.a t) ^ 2
         else -(2 * S.a t * S.dda t + (S.da t) ^ 2))
      else 0 := by
  have ha : S.a t ≠ 0 := S.a_ne_zero t
  unfold einstein
  rw [S.ricci_closed t, S.ricciScalar_closed t]
  by_cases hμν : μ = ν
  · subst hμν
    by_cases h0 : μ = 0 <;> simp [g, h0] <;> field_simp [ha] <;> ring
  · simp [g, hμν]

/-- Exact covariant divergence of a symmetric `(0,2)`-tensor `T_{μν}(t)`:
`(∇^μ T)_ν(t) = ∑_{μ,λ} g^{μλ}(t) (∂_λ T_{μν}(t) - ∑_ρ Γ^ρ_{λμ}(t) T_{ρν}(t) - ∑_ρ Γ^ρ_{λν}(t) T_{μρ}(t))`. -/
noncomputable def covDiv (T : ℝ → Fin 4 → Fin 4 → ℝ) (t : ℝ) (ν : Fin 4) : ℝ :=
  ∑ μ : Fin 4, ∑ lam : Fin 4,
    S.gInv t μ lam *
      (pd lam (fun s => T s μ ν) t -
       ∑ ρ : Fin 4, S.christoffel t ρ lam μ * T t ρ ν -
       ∑ ρ : Fin 4, S.christoffel t ρ lam ν * T t μ ρ)

/-- Derivative of `G_{00}(t) = 3 ȧ(t)^2 / a(t)^2`. -/
lemma deriv_einstein_00 (t : ℝ) :
    deriv (fun s => 3 * (S.da s) ^ 2 / (S.a s) ^ 2) t =
      6 * S.da t * (S.a t * S.dda t - (S.da t) ^ 2) / (S.a t) ^ 3 := by
  have ha : S.a t ≠ 0 := S.a_ne_zero t
  have hnum : HasDerivAt (fun s => 3 * (S.da s) ^ 2) (3 * (2 * S.da t * S.dda t)) t := by
    have h := ((S.diff2 t).hasDerivAt.pow 2).const_mul 3
    convert h using 1
    ring
  have hden : HasDerivAt (fun s => (S.a s) ^ 2) (2 * S.a t * S.da t) t := by
    have h := (S.diff1 t).hasDerivAt.pow 2
    convert h using 1
    ring
  have hdiv : HasDerivAt (fun s => 3 * (S.da s) ^ 2 / (S.a s) ^ 2)
      ((3 * (2 * S.da t * S.dda t) * (S.a t) ^ 2 - 3 * (S.da t) ^ 2 * (2 * S.a t * S.da t)) / ((S.a t) ^ 2) ^ 2) t :=
    hnum.div hden (pow_ne_zero 2 ha)
  rw [hdiv.deriv]
  field_simp [ha]
  ring

/-- **EXACT DIFFERENTIAL CONTRACTED BIANCHI IDENTITY**:
For every three times differentiable positive scale factor `a(t)` and every index `ν : Fin 4`,
`∇^μ G_{μν}(t) = 0` identically. -/
theorem einstein_covDiv_zero (t : ℝ) (ν : Fin 4) :
    S.covDiv S.einstein t ν = 0 := by
  have ha : S.a t ≠ 0 := S.a_ne_zero t
  have he : ∀ μ ν, (fun s => S.einstein s μ ν) =
      (fun s => if μ = ν then
        (if μ = 0 then 3 * (S.da s) ^ 2 / (S.a s) ^ 2
         else -(2 * S.a s * S.dda s + (S.da s) ^ 2))
      else 0) := fun μ ν => funext fun s => S.einstein_closed s μ ν
  have hd00 := S.deriv_einstein_00 t
  unfold covDiv
  simp only [he, gInv, pd, S.christoffel_closed t, Fin.sum_univ_four]
  fin_cases ν
  · simp [S.einstein_closed t, hd00]; field_simp [ha]; ring
  · simp [S.einstein_closed t]
  · simp [S.einstein_closed t]
  · simp [S.einstein_closed t]

/-- Derivative of the Ricci scalar `R(t) = 6 (ä/a + ȧ^2/a^2)`. -/
lemma deriv_ricciScalar (t : ℝ) :
    deriv S.ricciScalar t =
      6 * (S.ddda t / S.a t + S.da t * S.dda t / (S.a t) ^ 2 -
           2 * (S.da t) ^ 3 / (S.a t) ^ 3) := by
  have ha : S.a t ≠ 0 := S.a_ne_zero t
  have hR : S.ricciScalar = fun s => 6 * (S.dda s / S.a s + (S.da s) ^ 2 / (S.a s) ^ 2) :=
    funext fun s => S.ricciScalar_closed s
  have h1 : HasDerivAt (fun s => S.dda s / S.a s)
      ((S.ddda t * S.a t - S.dda t * S.da t) / (S.a t) ^ 2) t :=
    (S.diff3 t).hasDerivAt.div (S.diff1 t).hasDerivAt ha
  have h2num : HasDerivAt (fun s => (S.da s) ^ 2) (2 * S.da t * S.dda t) t := by
    have h : HasDerivAt (fun s => S.da s ^ 2) (↑2 * S.da t ^ (2 - 1) * S.dda t) t :=
      (S.diff2 t).hasDerivAt.pow 2
    convert h using 1; ring
  have h2den : HasDerivAt (fun s => (S.a s) ^ 2) (2 * S.a t * S.da t) t := by
    have h : HasDerivAt (fun s => S.a s ^ 2) (↑2 * S.a t ^ (2 - 1) * S.da t) t :=
      (S.diff1 t).hasDerivAt.pow 2
    convert h using 1; ring
  have h2 : HasDerivAt (fun s => (S.da s) ^ 2 / (S.a s) ^ 2)
      ((2 * S.da t * S.dda t * (S.a t) ^ 2 - (S.da t) ^ 2 * (2 * S.a t * S.da t)) / ((S.a t) ^ 2) ^ 2) t :=
    h2num.div h2den (pow_ne_zero 2 ha)
  have hsum6 : HasDerivAt (fun s => 6 * (S.dda s / S.a s + (S.da s) ^ 2 / (S.a s) ^ 2))
      (6 * (((S.ddda t * S.a t - S.dda t * S.da t) / (S.a t) ^ 2) +
        ((2 * S.da t * S.dda t * (S.a t) ^ 2 - (S.da t) ^ 2 * (2 * S.a t * S.da t)) / ((S.a t) ^ 2) ^ 2))) t :=
    (h1.add h2).const_mul 6
  rw [hR, hsum6.deriv]
  field_simp [ha]
  ring

/-- Perturbed curvature tensor `T^(c)_{μν} = R_{μν} + c R g_{μν}`.
For `c = -1/2` this is the Einstein tensor `G_{μν}`. -/
noncomputable def perturbedTensor (c : ℝ) (t : ℝ) (μ ν : Fin 4) : ℝ :=
  S.ricci t μ ν + c * S.ricciScalar t * S.g t μ ν

/-- Exact formula for the time component `(∇^μ T)_0(t)` of the covariant divergence
for any symmetric `(0,2)`-tensor `T`:
`(∇^μ T)_0 = -∂_0 T_{00} - 3 (ȧ/a) T_{00} - (ȧ/a^3) (T_{11} + T_{22} + T_{33})`. -/
lemma covDiv_zero_eq (T : ℝ → Fin 4 → Fin 4 → ℝ) (t : ℝ) :
    S.covDiv T t 0 =
      -deriv (fun s => T s 0 0) t -
      3 * (S.da t / S.a t) * T t 0 0 -
      (S.da t / (S.a t) ^ 3) * (T t 1 1 + T t 2 2 + T t 3 3) := by
  have ha : S.a t ≠ 0 := S.a_ne_zero t
  unfold covDiv
  simp [gInv, pd, S.christoffel_closed t, Fin.sum_univ_four]
  field_simp [ha]
  ring

/-- **EXACT PERTURBED COVARIANT DIVERGENCE**:
`(∇^μ (R_{μν} + c R g_{μν}))_0 = (c + 1/2) R'(t)`.
In particular, covariant conservation uniquely forces `c = -1/2` whenever `R'(t) ≠ 0`. -/
theorem perturbedTensor_covDiv_zero_comp (c t : ℝ) :
    S.covDiv (S.perturbedTensor c) t 0 = (c + 1 / 2) * deriv S.ricciScalar t := by
  have ha : S.a t ≠ 0 := S.a_ne_zero t
  have hT00 : deriv (fun s => S.perturbedTensor c s 0 0) t =
      deriv (fun s => S.einstein s 0 0) t - (c + 1 / 2) * deriv S.ricciScalar t := by
    have hfun : (fun s => S.perturbedTensor c s 0 0) =
        (fun s => S.einstein s 0 0 - (c + 1 / 2) * S.ricciScalar s) := by
      funext s; simp [perturbedTensor, einstein, g]; ring
    have he00 : (fun s => S.einstein s 0 0) = fun s => 3 * (S.da s) ^ 2 / (S.a s) ^ 2 :=
      funext fun s => by simp [einstein_closed]
    have hdiffE : DifferentiableAt ℝ (fun s => S.einstein s 0 0) t := by
      rw [he00]
      exact (((S.diff2 t).pow 2).const_mul 3).div ((S.diff1 t).pow 2) (pow_ne_zero 2 ha)
    have hR : S.ricciScalar = fun s => 6 * (S.dda s / S.a s + (S.da s) ^ 2 / (S.a s) ^ 2) :=
      funext fun s => S.ricciScalar_closed s
    have hdiffR : DifferentiableAt ℝ S.ricciScalar t := by
      rw [hR]
      exact (((S.diff3 t).div (S.diff1 t) ha).add
        (((S.diff2 t).pow 2).div ((S.diff1 t).pow 2) (pow_ne_zero 2 ha))).const_mul 6
    have hdsub : HasDerivAt (fun s => S.einstein s 0 0 - (c + 1 / 2) * S.ricciScalar s)
        (deriv (fun s => S.einstein s 0 0) t - (c + 1 / 2) * deriv S.ricciScalar t) t :=
      hdiffE.hasDerivAt.sub (hdiffR.hasDerivAt.const_mul (c + 1 / 2))
    rw [hfun, hdsub.deriv]
  have hdivE : S.covDiv S.einstein t 0 = 0 := S.einstein_covDiv_zero t 0
  rw [S.covDiv_zero_eq (S.perturbedTensor c) t, hT00]
  rw [S.covDiv_zero_eq S.einstein t] at hdivE
  have h0 : S.perturbedTensor c t 0 0 = S.einstein t 0 0 - (c + 1 / 2) * S.ricciScalar t := by
    simp [perturbedTensor, einstein, g]; ring
  have h1 : S.perturbedTensor c t 1 1 = S.einstein t 1 1 + (c + 1 / 2) * S.ricciScalar t * (S.a t) ^ 2 := by
    simp [perturbedTensor, einstein, g]; ring
  have h2 : S.perturbedTensor c t 2 2 = S.einstein t 2 2 + (c + 1 / 2) * S.ricciScalar t * (S.a t) ^ 2 := by
    simp [perturbedTensor, einstein, g]; ring
  have h3 : S.perturbedTensor c t 3 3 = S.einstein t 3 3 + (c + 1 / 2) * S.ricciScalar t * (S.a t) ^ 2 := by
    simp [perturbedTensor, einstein, g]; ring
  rw [h0, h1, h2, h3]
  have hcancel :
      -(deriv (fun s => S.einstein s 0 0) t - (c + 1 / 2) * deriv S.ricciScalar t) -
      3 * (S.da t / S.a t) * (S.einstein t 0 0 - (c + 1 / 2) * S.ricciScalar t) -
      S.da t / S.a t ^ 3 *
        (S.einstein t 1 1 + (c + 1 / 2) * S.ricciScalar t * S.a t ^ 2 +
        (S.einstein t 2 2 + (c + 1 / 2) * S.ricciScalar t * S.a t ^ 2) +
        (S.einstein t 3 3 + (c + 1 / 2) * S.ricciScalar t * S.a t ^ 2)) -
      (-deriv (fun s => S.einstein s 0 0) t -
        3 * (S.da t / S.a t) * S.einstein t 0 0 -
        S.da t / S.a t ^ 3 * (S.einstein t 1 1 + S.einstein t 2 2 + S.einstein t 3 3)) =
      (c + 1 / 2) * deriv S.ricciScalar t := by
    field_simp [ha]
    ring
  linarith

/-- Exact boundary of the time-component test at a point. -/
theorem perturbed_time_zero_iff (c t : ℝ) :
    S.covDiv (S.perturbedTensor c) t 0 = 0 ↔
      c = -(1 / 2) ∨ deriv S.ricciScalar t = 0 := by
  rw [S.perturbedTensor_covDiv_zero_comp, mul_eq_zero, add_eq_zero_iff_eq_neg]

end ScaleFactor

/-! ### Non-Flat Curved de Sitter Witness (`a(t) = exp(H t)`, `H > 0`) -/

/-- de Sitter scale factor `a(t) = exp(H t)` for Hubble parameter `H > 0`. -/
noncomputable def deSitter (H : ℝ) : ScaleFactor where
  a := fun t => Real.exp (H * t)
  pos := fun t => Real.exp_pos (H * t)
  diff1 := (differentiable_id.const_mul H).exp
  diff2 := by
    have h : deriv (fun t => Real.exp (H * t)) = fun t => H * Real.exp (H * t) := by
      funext t
      have hd : HasDerivAt (fun s => Real.exp (H * s)) (Real.exp (H * t) * (H * 1)) t :=
        ((hasDerivAt_id t).const_mul H).exp
      rw [hd.deriv]; ring
    rw [h]
    exact ((differentiable_id.const_mul H).exp).const_mul H
  diff3 := by
    have h1 : deriv (fun t => Real.exp (H * t)) = fun t => H * Real.exp (H * t) := by
      funext t
      have hd : HasDerivAt (fun s => Real.exp (H * s)) (Real.exp (H * t) * (H * 1)) t :=
        ((hasDerivAt_id t).const_mul H).exp
      rw [hd.deriv]; ring
    have h2 : deriv (deriv (fun t => Real.exp (H * t))) = fun t => H ^ 2 * Real.exp (H * t) := by
      rw [h1]
      funext t
      have hd : HasDerivAt (fun s => H * Real.exp (H * s))
          (H * (Real.exp (H * t) * (H * 1))) t :=
        (((hasDerivAt_id t).const_mul H).exp).const_mul H
      rw [hd.deriv]; ring
    rw [h2]
    exact ((differentiable_id.const_mul H).exp).const_mul (H ^ 2)

lemma deSitter_da (H t : ℝ) : (deSitter H).da t = H * Real.exp (H * t) := by
  simp only [ScaleFactor.da, deSitter]
  have hd : HasDerivAt (fun s => Real.exp (H * s)) (Real.exp (H * t) * (H * 1)) t :=
    ((hasDerivAt_id t).const_mul H).exp
  rw [hd.deriv]; ring

lemma deSitter_dda (H t : ℝ) : (deSitter H).dda t = H ^ 2 * Real.exp (H * t) := by
  simp only [ScaleFactor.dda, deSitter]
  have h1 : deriv (fun s => Real.exp (H * s)) = fun s => H * Real.exp (H * s) := by
    funext s
    have hd : HasDerivAt (fun u => Real.exp (H * u)) (Real.exp (H * s) * (H * 1)) s :=
      ((hasDerivAt_id s).const_mul H).exp
    rw [hd.deriv]; ring
  rw [h1]
  have hd : HasDerivAt (fun s => H * Real.exp (H * s)) (H * (Real.exp (H * t) * (H * 1))) t :=
    (((hasDerivAt_id t).const_mul H).exp).const_mul H
  rw [hd.deriv]; ring

/-- **Non-flatness of 4D de Sitter spacetime**: `R(t) = 12 H^2 > 0` for `H > 0`. -/
theorem deSitter_ricciScalar (H : ℝ) (hH : 0 < H) (t : ℝ) :
    (deSitter H).ricciScalar t = 12 * H ^ 2 ∧ 0 < (deSitter H).ricciScalar t := by
  have hexp : Real.exp (H * t) ≠ 0 := ne_of_gt (Real.exp_pos (H * t))
  have hR : (deSitter H).ricciScalar t = 12 * H ^ 2 := by
    rw [ScaleFactor.ricciScalar_closed, deSitter_da, deSitter_dda]
    simp only [deSitter]
    field_simp [hexp]
    ring
  exact ⟨hR, by rw [hR]; positivity⟩

/-- **Exact Einstein field equation with cosmological constant `Λ = 3 H^2`**:
`G_{μν}(t) + (3 H^2) g_{μν}(t) = 0` on 4D de Sitter spacetime. -/
theorem deSitter_einstein_eq_lambda (H t : ℝ) (μ ν : Fin 4) :
    (deSitter H).einstein t μ ν + (3 * H ^ 2) * (deSitter H).g t μ ν = 0 := by
  have hexp : Real.exp (H * t) ≠ 0 := ne_of_gt (Real.exp_pos (H * t))
  rw [ScaleFactor.einstein_closed, deSitter_da, deSitter_dda]
  by_cases hμν : μ = ν
  · subst hμν
    by_cases h0 : μ = 0 <;> simp [ScaleFactor.g, deSitter, h0] <;> field_simp [hexp] <;> ring
  · simp [ScaleFactor.g, hμν]

/-- Positive scalar curvature alone cannot distinguish trace coefficients here. -/
theorem deSitter_perturbed_time_zero (H : ℝ) (hH : 0 < H) (c t : ℝ) :
    (deSitter H).covDiv ((deSitter H).perturbedTensor c) t 0 = 0 := by
  apply ((deSitter H).perturbed_time_zero_iff c t).mpr
  right
  have fixedScalar : (deSitter H).ricciScalar = fun _ => 12 * H ^ 2 :=
    funext fun u => (deSitter_ricciScalar H hH u).1
  rw [fixedScalar]
  simp

/-! ### Bounce with nonzero scalar derivative at time 1 -/

/-- Smooth bounce scale factor `a(t) = 1 + t^2` (`a(t) ≥ 1 > 0`), which has non-constant
scalar curvature `R'(1) ≠ 0`. -/
noncomputable def bounceFactor : ScaleFactor where
  a := fun t => 1 + t ^ 2
  pos := fun t => by positivity
  diff1 := (differentiable_const 1).add (differentiable_id.pow 2)
  diff2 := by
    have h : deriv (fun t : ℝ => 1 + t ^ 2) = fun t => 2 * t := by
      funext t
      have hd : HasDerivAt (fun s : ℝ => 1 + s ^ 2) (0 + (2 : ℕ) * t ^ (2 - 1)) t :=
        (hasDerivAt_const t (1 : ℝ)).add (hasDerivAt_pow 2 t)
      rw [hd.deriv]; ring
    rw [h]
    exact differentiable_id.const_mul 2
  diff3 := by
    have h1 : deriv (fun t : ℝ => 1 + t ^ 2) = fun t => 2 * t := by
      funext t
      have hd : HasDerivAt (fun s : ℝ => 1 + s ^ 2) (0 + (2 : ℕ) * t ^ (2 - 1)) t :=
        (hasDerivAt_const t (1 : ℝ)).add (hasDerivAt_pow 2 t)
      rw [hd.deriv]; ring
    have h2 : deriv (deriv (fun t : ℝ => 1 + t ^ 2)) = fun _ => (2 : ℝ) := by
      rw [h1]
      funext t
      have hd : HasDerivAt (fun s : ℝ => 2 * s) (2 * 1) t := (hasDerivAt_id t).const_mul 2
      rw [hd.deriv]; ring
    rw [h2]
    exact differentiable_const 2

/-- **SHARP NEGATIVE CONTROL**: On the smooth curved bounce metric `a(t) = 1 + t^2`,
at `t = 1`, `R'(1) = -6 ≠ 0`, so `∇^μ (R_{μν} + c R g_{μν}) = 0` holds if and only if
`c = -1/2`. Any other trace coefficient violates covariant conservation. -/
theorem bounce_uniquely_forces_einstein_coeff (c : ℝ) :
    bounceFactor.covDiv (bounceFactor.perturbedTensor c) 1 0 = 0 ↔ c = -(1 / 2) := by
  have hda : bounceFactor.da 1 = 2 := by
    simp only [ScaleFactor.da, bounceFactor]
    have hd : HasDerivAt (fun s : ℝ => 1 + s ^ 2) (0 + (2 : ℕ) * (1 : ℝ) ^ (2 - 1)) 1 :=
      (hasDerivAt_const (1 : ℝ) (1 : ℝ)).add (hasDerivAt_pow 2 (1 : ℝ))
    rw [hd.deriv]; norm_num
  have hdda : bounceFactor.dda 1 = 2 := by
    simp only [ScaleFactor.dda, bounceFactor]
    have h1 : deriv (fun s : ℝ => 1 + s ^ 2) = fun s => 2 * s := by
      funext s
      have hd : HasDerivAt (fun u : ℝ => 1 + u ^ 2) (0 + (2 : ℕ) * s ^ (2 - 1)) s :=
        (hasDerivAt_const s (1 : ℝ)).add (hasDerivAt_pow 2 s)
      rw [hd.deriv]; ring
    rw [h1]
    have hd : HasDerivAt (fun s : ℝ => 2 * s) (2 * 1) 1 := (hasDerivAt_id (1 : ℝ)).const_mul 2
    rw [hd.deriv]; norm_num
  have hddda : bounceFactor.ddda 1 = 0 := by
    simp only [ScaleFactor.ddda, bounceFactor]
    have h1 : deriv (fun s : ℝ => 1 + s ^ 2) = fun s => 2 * s := by
      funext s
      have hd : HasDerivAt (fun u : ℝ => 1 + u ^ 2) (0 + (2 : ℕ) * s ^ (2 - 1)) s :=
        (hasDerivAt_const s (1 : ℝ)).add (hasDerivAt_pow 2 s)
      rw [hd.deriv]; ring
    have h2 : deriv (deriv (fun s : ℝ => 1 + s ^ 2)) = fun _ => (2 : ℝ) := by
      rw [h1]
      funext s
      have hd : HasDerivAt (fun u : ℝ => 2 * u) (2 * 1) s := (hasDerivAt_id s).const_mul 2
      rw [hd.deriv]; ring
    rw [h2, deriv_const]
  have hdR : deriv bounceFactor.ricciScalar 1 = -6 := by
    rw [ScaleFactor.deriv_ricciScalar, hda, hdda, hddda]
    simp only [bounceFactor]
    norm_num
  rw [ScaleFactor.perturbedTensor_covDiv_zero_comp, hdR]
  constructor
  · intro h; linarith
  · intro h; rw [h]; ring

end D0.GRClosure.CurvedLorentzianBianchi
