import D0.GRClosure.CurvedLorentzianBianchi

/-!
# Track 24A. A perfect fluid in the spatially flat FLRW family

Research draft. Fix the positive scale factor on ℝ from
`CurvedLorentzianBianchi`, the diagonal comoving fluid tensor and the
normalization `G + Λg = T`. At each time this tensor equation is equivalent
to two scalar Friedmann equations. They determine the acceleration and the
Ricci scalar at that time. When `Λ = 0` and `ρ > 0`, acceleration is positive
exactly for `p/ρ < -1/3`. The time component of the contracted Bianchi identity
gives the continuity equation when the tensor equation holds at every time.

The last three theorems check prescribed scalar expressions at positive times.
They do not construct a global `ScaleFactor` for a power law. A derivation of
the metric, the source or its normalization from D0 records remains open.
-/

namespace D0.GRClosure.EinsteinFriedmannCosmology

open scoped BigOperators
open D0.GRClosure.CurvedLorentzianBianchi

/-- Hubble parameter `H(t) = ȧ(t) / a(t)` for a `ScaleFactor`. -/
noncomputable def hubble (S : ScaleFactor) (t : ℝ) : ℝ := S.da t / S.a t

/-- The derivative for the given positive scale factor satisfies `Ḣ = ä/a - H²`. -/
lemma deriv_hubble (S : ScaleFactor) (t : ℝ) :
    deriv (hubble S) t = S.dda t / S.a t - (hubble S t) ^ 2 := by
  have ha : S.a t ≠ 0 := S.a_ne_zero t
  unfold hubble
  rw [S.deriv_da_div_a t]
  field_simp [ha]

/-- Comoving stress tensor with diagonal `(ρ, p a², p a², p a²)` in the chosen coordinates. -/
noncomputable def fluidT (S : ScaleFactor) (ρ p : ℝ → ℝ) (t : ℝ) (μ ν : Fin 4) : ℝ :=
  if μ = ν then
    (if μ = 0 then ρ t else p t * (S.a t) ^ 2)
  else 0

/-- The inverse metric contraction of the fluid tensor is `-ρ + 3p`. -/
noncomputable def fluidTrace (ρ p : ℝ → ℝ) (t : ℝ) : ℝ :=
  -ρ t + 3 * p t

lemma fluidT_trace_eq (S : ScaleFactor) (ρ p : ℝ → ℝ) (t : ℝ) :
    ∑ μ : Fin 4, ∑ ν : Fin 4, S.gInv t μ ν * fluidT S ρ p t μ ν = fluidTrace ρ p t := by
  have ha : S.a t ≠ 0 := S.a_ne_zero t
  simp [ScaleFactor.gInv, fluidT, fluidTrace, Fin.sum_univ_four]
  field_simp [ha]
  ring

/-- All components of `G(t) + Λ g(t) = T(t)` at a single time in the prescribed family. -/
def SatisfiesFriedmannAt (S : ScaleFactor) (ρ p : ℝ → ℝ) (lam t : ℝ) : Prop :=
  ∀ μ ν : Fin 4, S.einstein t μ ν + lam * S.g t μ ν = fluidT S ρ p t μ ν

/-- The time and spatial equations suffice for all components by homogeneity
and the common spatial diagonal of the chosen metric and stress tensor. -/
theorem satisfiesFriedmann_iff (S : ScaleFactor) (ρ p : ℝ → ℝ) (lam t : ℝ) :
    SatisfiesFriedmannAt S ρ p lam t ↔
      3 * (hubble S t) ^ 2 = ρ t + lam ∧
      -(2 * (S.dda t / S.a t) + (hubble S t) ^ 2) = p t - lam := by
  have ha : S.a t ≠ 0 := S.a_ne_zero t
  constructor
  · intro h
    have h0 := h 0 0
    have h1 := h 1 1
    rw [S.einstein_closed t 0 0] at h0
    rw [S.einstein_closed t 1 1] at h1
    have h10 : (1 : Fin 4) ≠ 0 := by decide
    simp only [ScaleFactor.g, fluidT, h10, ↓reduceIte] at h0 h1
    constructor
    · unfold hubble; field_simp [ha] at h0 ⊢; linarith
    · unfold hubble; field_simp [ha] at h1 ⊢; linarith
  · rintro ⟨h1, h2⟩ μ ν
    rw [S.einstein_closed t μ ν]
    by_cases hμν : μ = ν
    · subst hμν
      by_cases h0 : μ = 0
      · subst h0
        simp only [ScaleFactor.g, fluidT, ite_true]
        unfold hubble at h1; field_simp [ha] at h1 ⊢; linarith
      · simp only [ScaleFactor.g, fluidT, h0, ite_true, ite_false]
        unfold hubble at h2; field_simp [ha] at h2 ⊢; linarith
    · simp [ScaleFactor.g, fluidT, hμν]

/-- The index `0` selects the time component of the divergence. The formula
uses Lean's total derivative and can be nonzero for arbitrary `ρ` and `p`. -/
theorem fluidT_covDiv_zero (S : ScaleFactor) (ρ p : ℝ → ℝ) (t : ℝ) :
    S.covDiv (fluidT S ρ p) t 0 = -(deriv ρ t + 3 * hubble S t * (ρ t + p t)) := by
  have ha : S.a t ≠ 0 := S.a_ne_zero t
  rw [S.covDiv_zero_eq (fluidT S ρ p) t]
  have hf00 : (fun s => fluidT S ρ p s 0 0) = ρ := by
    funext s; simp [fluidT]
  rw [hf00]
  have h10 : (1 : Fin 4) ≠ 0 := by decide
  have h20 : (2 : Fin 4) ≠ 0 := by decide
  have h30 : (3 : Fin 4) ≠ 0 := by decide
  simp only [fluidT, hubble, h10, h20, h30, ↓reduceIte]
  field_simp [ha]
  ring

/-- The time component of the contracted Bianchi identity implies continuity
when the tensor equation holds for all times and `Λ` is constant. There is no separate
regularity premise on `ρ`. Its values are fixed by the time component of the equation. -/
theorem friedmann_continuity_from_bianchi (S : ScaleFactor) (ρ p : ℝ → ℝ) (lam : ℝ)
    (hF : ∀ t, SatisfiesFriedmannAt S ρ p lam t) :
    ∀ t, deriv ρ t + 3 * hubble S t * (ρ t + p t) = 0 := by
  intro t
  have hfun : fluidT S ρ p = fun s μ ν => S.einstein s μ ν + lam * S.g s μ ν := by
    funext s μ ν; exact (hF s μ ν).symm
  have hcov_eq : S.covDiv (fluidT S ρ p) t 0 = S.covDiv S.einstein t 0 := by
    rw [S.covDiv_zero_eq (fluidT S ρ p) t, S.covDiv_zero_eq S.einstein t]
    have hg00 : (fun s => S.einstein s 0 0 + lam * S.g s 0 0) =
        (fun s => S.einstein s 0 0 - lam) := by
      funext s; simp [ScaleFactor.g]; ring
    have h00_eq : (fun s => fluidT S ρ p s 0 0) = (fun s => S.einstein s 0 0 - lam) := by
      rw [hfun]; exact hg00
    have hd00 : deriv (fun s => fluidT S ρ p s 0 0) t =
        deriv (fun s => S.einstein s 0 0) t := by
      rw [h00_eq, deriv_sub_const]
    have hf0 : fluidT S ρ p t 0 0 = S.einstein t 0 0 - lam := by
      rw [hfun]; simp [ScaleFactor.g]; ring
    have hf1 : fluidT S ρ p t 1 1 = S.einstein t 1 1 + lam * (S.a t) ^ 2 := by
      rw [hfun]; simp [ScaleFactor.g]
    have hf2 : fluidT S ρ p t 2 2 = S.einstein t 2 2 + lam * (S.a t) ^ 2 := by
      rw [hfun]; simp [ScaleFactor.g]
    have hf3 : fluidT S ρ p t 3 3 = S.einstein t 3 3 + lam * (S.a t) ^ 2 := by
      rw [hfun]; simp [ScaleFactor.g]
    rw [hd00, hf0, hf1, hf2, hf3]
    have ha : S.a t ≠ 0 := S.a_ne_zero t
    field_simp [ha]
    ring
  have hbianchi : S.covDiv S.einstein t 0 = 0 := S.einstein_covDiv_zero t 0
  rw [fluidT_covDiv_zero S ρ p t] at hcov_eq
  linarith

/-- The two equations imply `ä/a = -(ρ + 3p)/6 + Λ/3` at the specified time. -/
theorem friedmann_acceleration_eq (S : ScaleFactor) (ρ p : ℝ → ℝ) (lam t : ℝ)
    (hF : SatisfiesFriedmannAt S ρ p lam t) :
    S.dda t / S.a t = -(1 / 6 : ℝ) * (ρ t + 3 * p t) + lam / 3 := by
  obtain ⟨h1, h2⟩ := (satisfiesFriedmann_iff S ρ p lam t).mp hF
  linarith

/-- At a solution the trace relation gives `R = 4Λ + ρ - 3p`. -/
theorem friedmann_ricciScalar_eq_trace (S : ScaleFactor) (ρ p : ℝ → ℝ) (lam t : ℝ)
    (hF : SatisfiesFriedmannAt S ρ p lam t) :
    S.ricciScalar t = 4 * lam - fluidTrace ρ p t := by
  obtain ⟨h1, h2⟩ := (satisfiesFriedmann_iff S ρ p lam t).mp hF
  rw [S.ricciScalar_closed t]
  unfold fluidTrace hubble at *
  rw [div_pow] at h1 h2
  linarith

/-- For `Λ = 0` and `ρ(t) > 0`, positive acceleration is equivalent to
`p(t)/ρ(t) < -1/3`. The strict inequality excludes the case of zero acceleration. -/
theorem acceleration_iff_eos_lt_neg_third (S : ScaleFactor) (ρ p : ℝ → ℝ) (t : ℝ)
    (hF : SatisfiesFriedmannAt S ρ p 0 t) (hρ : 0 < ρ t) :
    0 < S.dda t ↔ p t / ρ t < -(1 / 3 : ℝ) := by
  have hacc := friedmann_acceleration_eq S ρ p 0 t hF
  have ha : 0 < S.a t := S.pos t
  have hmul : S.dda t = S.a t * (-(1 / 6 : ℝ) * (ρ t + 3 * p t)) := by
    have hane : S.a t ≠ 0 := ne_of_gt ha
    field_simp [hane] at hacc
    linarith
  rw [hmul, mul_pos_iff_of_pos_left ha, div_lt_iff₀ hρ]
  constructor <;> intro h <;> linarith

/-! ## Pressureless matter and the density constraint -/

/-- Positive density and zero pressure imply strict deceleration at a solution with `Λ = 0`. -/
theorem dust_cannot_accelerate (S : ScaleFactor) (ρ : ℝ → ℝ) (t : ℝ)
    (hF : SatisfiesFriedmannAt S ρ (fun _ => 0) 0 t) (hρ : 0 < ρ t) :
    S.dda t < 0 := by
  have hacc := friedmann_acceleration_eq S ρ (fun _ => 0) 0 t hF
  have ha : 0 < S.a t := S.pos t
  have hane : S.a t ≠ 0 := ne_of_gt ha
  have hneg : S.dda t / S.a t < 0 := by linarith
  exact (div_neg_iff.mp hneg).resolve_left (fun h => by linarith) |>.1

/-- The time component alone fixes `ρ(t) = 3 H(t)² - Λ` for the given metric and `Λ`. -/
theorem flat_friedmann_unique_density (S : ScaleFactor) (ρ p : ℝ → ℝ) (lam t : ℝ) :
    S.einstein t 0 0 + lam * S.g t 0 0 = fluidT S ρ p t 0 0 ↔
      ρ t = 3 * (hubble S t) ^ 2 - lam := by
  have ha : S.a t ≠ 0 := S.a_ne_zero t
  rw [S.einstein_closed t 0 0]
  simp only [ScaleFactor.g, fluidT, ite_true]
  unfold hubble
  field_simp [ha]
  constructor <;> intro h <;> linarith

/-! ## Scalar power-law identities for positive time and zero cosmological constant -/

/-- For prescribed `H = α/t` and `ä/a = α(α-1)/t²`, check the two scalar
equations, the pressure ratio, the acceleration formula and the threshold `α > 1`. -/
theorem powerLaw_friedmann_exact (α t : ℝ) (hα : 0 < α) (ht : 0 < t) :
    let H := α / t
    let ddaOverA := α * (α - 1) / t ^ 2
    let ρ := 3 * α ^ 2 / t ^ 2
    let p := α * (2 - 3 * α) / t ^ 2
    let w := 2 / (3 * α) - 1
    3 * H ^ 2 = ρ ∧
    -(2 * ddaOverA + H ^ 2) = p ∧
    p = w * ρ ∧
    ddaOverA = -(1 / 6 : ℝ) * (ρ + 3 * p) ∧
    (0 < ddaOverA ↔ 1 < α) := by
  have htne : t ≠ 0 := ne_of_gt ht
  have hαne : α ≠ 0 := ne_of_gt hα
  dsimp only
  refine ⟨?_, ?_, ?_, ?_, ?_⟩
  · field_simp [htne]
  · field_simp [htne]; ring
  · field_simp [htne, hαne]
  · field_simp [htne]; ring
  · have ht2 : 0 < t ^ 2 := sq_pos_of_pos ht
    rw [div_pos_iff_of_pos_right ht2, mul_pos_iff_of_pos_left hα]
    constructor <;> intro h <;> linarith

/-- At `α = 1/2`, `p/ρ = 1/3` and both the trace and the scalar curvature
expressions vanish. These scalar identities alone do not establish conformal invariance. -/
theorem radiation_era_conformal_flat (t : ℝ) (ht : 0 < t) :
    let α : ℝ := 1 / 2
    let H := α / t
    let ddaOverA := α * (α - 1) / t ^ 2
    let ρ := 3 * α ^ 2 / t ^ 2
    let p := α * (2 - 3 * α) / t ^ 2
    p / ρ = 1 / 3 ∧
    (-ρ + 3 * p = 0) ∧
    (6 * (ddaOverA + H ^ 2) = 0) := by
  have htne : t ≠ 0 := ne_of_gt ht
  dsimp only
  refine ⟨?_, ?_, ?_⟩ <;> field_simp [htne] <;> norm_num

/-- At `α = 2/3`, the prescribed pressure vanishes, the curvature expression
equals the density and the acceleration ratio is negative. -/
theorem matter_era_exact (t : ℝ) (ht : 0 < t) :
    let α : ℝ := 2 / 3
    let H := α / t
    let ddaOverA := α * (α - 1) / t ^ 2
    let ρ := 3 * α ^ 2 / t ^ 2
    let p := α * (2 - 3 * α) / t ^ 2
    p = 0 ∧
    6 * (ddaOverA + H ^ 2) = ρ ∧
    ddaOverA < 0 := by
  have htne : t ≠ 0 := ne_of_gt ht
  dsimp only
  refine ⟨?_, ?_, ?_⟩
  · field_simp [htne]; norm_num
  · field_simp [htne]; norm_num
  · have hval : (2 / 3 : ℝ) * (2 / 3 - 1) / t ^ 2 = -(2 / 9 : ℝ) / t ^ 2 := by ring
    rw [hval]
    exact div_neg_of_neg_of_pos (by norm_num) (sq_pos_of_pos ht)

end D0.GRClosure.EinsteinFriedmannCosmology
