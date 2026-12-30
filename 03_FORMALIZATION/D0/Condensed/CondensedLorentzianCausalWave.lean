import Mathlib.Analysis.Calculus.Deriv.Basic
import Mathlib.Analysis.Calculus.Deriv.Add
import Mathlib.Analysis.Calculus.Deriv.Mul
import Mathlib.Analysis.Calculus.Deriv.Comp
import Mathlib.Analysis.Calculus.MeanValue
import Mathlib.Analysis.SpecialFunctions.Trigonometric.Deriv
import Mathlib.Analysis.SpecialFunctions.Trigonometric.DerivHyp
import D0.Condensed.CondensedLorentzianDescent
import D0.Condensed.CondensedLiquidCompleteness

/-!
# Track 30B. A transverse matrix template and scalar waves in one space dimension

Research draft. The two matrix amplitudes are chosen inputs. A fixed
Minkowski vector tests transversality independently of the scalar speed
`c`. The three matrix identities alone admit additional matrices.

The scalar analysis verifies a differential equation for the d'Alembert
ansatz, a dependence interval for its initial data and a local energy
identity under given first-order derivative relations. The two-mode flux
bound adds two scalar energies. There is no construction of a gravitational
stress tensor or proof of hyperbolicity for the Einstein equations.

A compact family contributes a common speed bound. Separately two Cauchy
sequences in the real ℓᵖ model give limit amplitudes at each index. Convergence
of spacetime derivatives, realization from D0 data and identification of
physical polarizations remain open here.
-/

namespace D0.Condensed

open CategoryTheory Filter Topology Matrix D0.GRClosure

noncomputable section

/-! ## A two-parameter transverse, traceless matrix -/

/-- The transverse block has diagonal entries `hp, -hp` and off-diagonal
entry `hx`. Time and longitudinal rows and columns are zero by choice. -/
def ttGravitationalWave (hp hx : ℝ) : Matrix (Fin 4) (Fin 4) ℝ :=
  Matrix.of fun i j =>
    match i.val, j.val with
    | 1, 1 => hp
    | 1, 2 => hx
    | 2, 1 => hx
    | 2, 2 => -hp
    | _, _ => 0

/-- Test vector `(1, 0, 0, 1)` in the fixed Minkowski convention. -/
def nullWaveVectorZ : Fin 4 → ℝ
  | ⟨0, _⟩ => 1
  | ⟨1, _⟩ => 0
  | ⟨2, _⟩ => 0
  | ⟨3, _⟩ => 1

/-- `k = (1, 0, 0, 1)` is null under `minkowski4`: `∑ μ, k_μ (η k)_μ = 0`. -/
theorem nullWaveVectorZ_is_null :
    ∑ i : Fin 4, nullWaveVectorZ i * (minkowski4.mulVec nullWaveVectorZ i) = 0 := by
  simp [Fin.sum_univ_four, nullWaveVectorZ, minkowski4, minkowskiDiag, Matrix.mulVec, dotProduct]

/-- Symmetry for every pair of amplitudes. -/
theorem ttGravitationalWave_isSymm (hp hx : ℝ) :
    (ttGravitationalWave hp hx).IsSymm := by
  ext i j
  fin_cases i <;> fin_cases j <;> simp [ttGravitationalWave]

/-- The Minkowski trace vanishes. -/
theorem ttGravitationalWave_traceless (hp hx : ℝ) :
    (minkowski4 * ttGravitationalWave hp hx).trace = 0 := by
  simp [Matrix.trace, Matrix.diag, Matrix.mul_apply, Fin.sum_univ_four,
    minkowski4, minkowskiDiag, ttGravitationalWave]

/-- The matrix annihilates `η k` for the chosen vector `k`. -/
theorem ttGravitationalWave_transverse (hp hx : ℝ) :
    (ttGravitationalWave hp hx).mulVec (minkowski4.mulVec nullWaveVectorZ) = 0 := by
  ext i
  fin_cases i <;>
    simp [Matrix.mulVec, dotProduct, Fin.sum_univ_four,
      ttGravitationalWave, minkowski4, minkowskiDiag, nullWaveVectorZ]

/-- The two input amplitudes can be read back from entries of the matrix. -/
theorem ttGravitationalWave_eq_iff (p x q y : ℝ) :
    ttGravitationalWave p x = ttGravitationalWave q y ↔ p = q ∧ x = y := by
  constructor
  · intro h
    exact ⟨congrArg (fun A => A 1 1) h, congrArg (fun A => A 1 2) h⟩
  · rintro ⟨rfl, rfl⟩
    rfl

/-- The outer product `k kᵀ` passes the same three algebraic tests but has
nonzero time entry. The tests alone do not classify physical polarizations. -/
theorem tt_constraints_admit_other_matrices :
    ∃ H : Matrix (Fin 4) (Fin 4) ℝ, H.IsSymm ∧ (minkowski4 * H).trace = 0 ∧
      H.mulVec (minkowski4.mulVec nullWaveVectorZ) = 0 ∧
      ∀ p x, H ≠ ttGravitationalWave p x := by
  let H := Matrix.of fun i j => nullWaveVectorZ i * nullWaveVectorZ j
  refine ⟨H, ?_, ?_, ?_, ?_⟩
  · ext i j
    exact mul_comm _ _
  · simp [H, Matrix.trace, Matrix.diag, Matrix.mul_apply, Fin.sum_univ_four,
      minkowski4, minkowskiDiag, nullWaveVectorZ]
  · ext i
    simp [H, Matrix.mulVec, dotProduct, Fin.sum_univ_four,
      minkowski4, minkowskiDiag, nullWaveVectorZ]
  · intro p x heq
    have h := congrArg (fun A => A 0 0) heq
    simp [H, ttGravitationalWave, nullWaveVectorZ] at h

/-! ## Scalar energy and flux -/

/-- Local 1+1D wave energy density `E_c(u_t, u_z) = (1/2) (u_t² + c² u_z²)`. -/
def waveEnergyDensity (c ut uz : ℝ) : ℝ :=
  (1 / 2 : ℝ) * (ut ^ 2 + c ^ 2 * uz ^ 2)

/-- Local 1+1D wave energy flux `S_c(u_t, u_z) = -c² u_t u_z`. -/
def waveEnergyFlux (c ut uz : ℝ) : ℝ :=
  -(c ^ 2 * ut * uz)

/-- Sum of the two prescribed scalar energies. -/
def gwEnergyDensity (c hpt hpz hxt hxz : ℝ) : ℝ :=
  waveEnergyDensity c hpt hpz + waveEnergyDensity c hxt hxz

/-- Sum of the corresponding scalar fluxes. -/
def gwEnergyFlux (c hpt hpz hxt hxz : ℝ) : ℝ :=
  waveEnergyFlux c hpt hpz + waveEnergyFlux c hxt hxz

/-- Local balance `∂ₜ E + ∂_z S = 0` at one point. The two fields `ut, uz`,
their partial derivatives, the shared mixed derivative and `utt = c² uzz`
are hypotheses. The proof does not reconstruct a scalar potential. -/
theorem wave_local_energy_conservation
    (c t z : ℝ) (ut uz : ℝ → ℝ → ℝ)
    (utt uzz utz : ℝ)
    (hut_t : HasDerivAt (fun τ => ut τ z) utt t)
    (huz_t : HasDerivAt (fun τ => uz τ z) utz t)
    (hut_z : HasDerivAt (fun ξ => ut t ξ) utz z)
    (huz_z : HasDerivAt (fun ξ => uz t ξ) uzz z)
    (hwave : utt = c ^ 2 * uzz) :
    deriv (fun τ => waveEnergyDensity c (ut τ z) (uz τ z)) t +
      deriv (fun ξ => waveEnergyFlux c (ut t ξ) (uz t ξ)) z = 0 := by
  have hEt : HasDerivAt (fun τ => waveEnergyDensity c (ut τ z) (uz τ z))
      (ut t z * utt + c ^ 2 * uz t z * utz) t := by
    unfold waveEnergyDensity
    have h1 : HasDerivAt (fun τ => (ut τ z) ^ 2) (2 * ut t z * utt) t := by
      simpa [pow_two, mul_assoc, mul_comm, mul_left_comm] using hut_t.pow 2
    have h2 : HasDerivAt (fun τ => c ^ 2 * (uz τ z) ^ 2)
        (c ^ 2 * (2 * uz t z * utz)) t := by
      have hsq : HasDerivAt (fun τ => (uz τ z) ^ 2) (2 * uz t z * utz) t := by
        simpa [pow_two, mul_assoc, mul_comm, mul_left_comm] using huz_t.pow 2
      exact hsq.const_mul (c ^ 2)
    have hsum := (h1.add h2).const_mul (1 / 2 : ℝ)
    convert hsum using 1
    ring
  have hSz : HasDerivAt (fun ξ => waveEnergyFlux c (ut t ξ) (uz t ξ))
      (-(c ^ 2 * (utz * uz t z + ut t z * uzz))) z := by
    unfold waveEnergyFlux
    have hmul : HasDerivAt (fun ξ => ut t ξ * uz t ξ)
        (utz * uz t z + ut t z * uzz) z := hut_z.mul huz_z
    have hcm := (hmul.const_mul (c ^ 2)).neg
    have hfun : (fun ξ => -(c ^ 2 * ut t ξ * uz t ξ)) = -fun y => c ^ 2 * (ut t y * uz t y) := by
      funext ξ
      simp only [Pi.neg_apply]
      ring
    rw [hfun]
    exact hcm
  rw [hEt.deriv, hSz.deriv, hwave]
  ring

/-- Scalar flux bound for every nonnegative speed. -/
theorem wave_dominant_energy_condition (c ut uz : ℝ) (hc : 0 ≤ c) :
    |waveEnergyFlux c ut uz| ≤ c * waveEnergyDensity c ut uz := by
  unfold waveEnergyFlux waveEnergyDensity
  rw [abs_le]
  constructor
  · have hsq : 0 ≤ (ut - c * uz) ^ 2 := sq_nonneg _
    have hmul : 0 ≤ c * (ut - c * uz) ^ 2 := mul_nonneg hc hsq
    nlinarith
  · have hsq : 0 ≤ (ut + c * uz) ^ 2 := sq_nonneg _
    have hmul : 0 ≤ c * (ut + c * uz) ^ 2 := mul_nonneg hc hsq
    nlinarith

/-- The triangle inequality extends the scalar bound to the sum of two modes. -/
theorem gw_tt_dominant_energy_condition (c hpt hpz hxt hxz : ℝ) (hc : 0 ≤ c) :
    |gwEnergyFlux c hpt hpz hxt hxz| ≤ c * gwEnergyDensity c hpt hpz hxt hxz := by
  unfold gwEnergyFlux gwEnergyDensity
  have h1 := wave_dominant_energy_condition c hpt hpz hc
  have h2 := wave_dominant_energy_condition c hxt hxz hc
  calc
    |waveEnergyFlux c hpt hpz + waveEnergyFlux c hxt hxz|
        ≤ |waveEnergyFlux c hpt hpz| + |waveEnergyFlux c hxt hxz| := abs_add_le _ _
    _ ≤ c * waveEnergyDensity c hpt hpz + c * waveEnergyDensity c hxt hxz := add_le_add h1 h2
    _ = c * (waveEnergyDensity c hpt hpz + waveEnergyDensity c hxt hxz) := by ring

/-- Characteristic roots of the scalar symbol. They coalesce if `c ξ = 0`. -/
theorem wave_characteristic_roots (c ξ τ : ℝ) :
    (τ ^ 2 - c ^ 2 * ξ ^ 2 = 0 ↔ τ = c * ξ ∨ τ = -(c * ξ)) ∧
    (c * ξ ≠ -(c * ξ) ↔ c ≠ 0 ∧ ξ ≠ 0) := by
  constructor
  · rw [← mul_pow, sub_eq_zero, sq_eq_sq_iff_eq_or_eq_neg]
  · rw [← mul_ne_zero_iff]
    constructor
    · intro h hz
      exact h (by rw [hz, neg_zero])
    · intro h heq
      exact h (by linarith)

/-- At positive speed, equality holds for either characteristic relation,
including the zero pair. At zero speed both sides vanish for all pairs. -/
theorem wave_null_flux_saturation_iff (c ut uz : ℝ) (hc : 0 < c) :
    |waveEnergyFlux c ut uz| = c * waveEnergyDensity c ut uz ↔
      ut = c * uz ∨ ut = -(c * uz) := by
  unfold waveEnergyFlux waveEnergyDensity
  constructor
  · intro heq
    have hsq_eq : (-(c ^ 2 * ut * uz)) ^ 2 = (c * ((1 / 2 : ℝ) * (ut ^ 2 + c ^ 2 * uz ^ 2))) ^ 2 := by
      have h1 : |-(c ^ 2 * ut * uz)| ^ 2 = (c * ((1 / 2 : ℝ) * (ut ^ 2 + c ^ 2 * uz ^ 2))) ^ 2 :=
        congrArg (· ^ 2) heq
      rw [sq_abs] at h1
      exact h1
    have hfac : c ^ 2 * (ut ^ 2 - c ^ 2 * uz ^ 2) ^ 2 = 0 := by
      linarith only [hsq_eq]
    apply (wave_characteristic_roots c uz ut).1.mp
    exact sq_eq_zero_iff.mp ((mul_eq_zero.mp hfac).resolve_left (sq_pos_of_pos hc).ne')
  · rintro (rfl | rfl)
    · have hnonneg : 0 ≤ c ^ 3 * uz ^ 2 := mul_nonneg (pow_nonneg (le_of_lt hc) 3) (sq_nonneg uz)
      have h1 : -(c ^ 2 * (c * uz) * uz) = -(c ^ 3 * uz ^ 2) := by ring
      rw [h1, abs_neg, abs_of_nonneg hnonneg]
      ring
    · have hnonneg : 0 ≤ c ^ 3 * uz ^ 2 := mul_nonneg (pow_nonneg (le_of_lt hc) 3) (sq_nonneg uz)
      have h1 : -(c ^ 2 * -(c * uz) * uz) = c ^ 3 * uz ^ 2 := by ring
      rw [h1, abs_of_nonneg hnonneg]
      ring

/-! ## Scalar d'Alembert solutions and their initial data -/

/-- Superposition of two prescribed profiles with constant speed parameter `c`. -/
def dalembertWave (c : ℝ) (f g : ℝ → ℝ) (t z : ℝ) : ℝ :=
  f (z - c * t) + g (z + c * t)

private theorem dalembert_time_deriv (c t z : ℝ) (f g : ℝ → ℝ) (df dg : ℝ)
    (hf : HasDerivAt f df (z - c * t)) (hg : HasDerivAt g dg (z + c * t)) :
    deriv (fun s => dalembertWave c f g s z) t = -c * df + c * dg := by
  have hm : HasDerivAt (fun s => c * s) c t := by
    simpa using (hasDerivAt_id t).const_mul c
  have hd := (hf.comp t (hm.const_sub z)).add (hg.comp t (hm.const_add z))
  simpa [dalembertWave, mul_comm, mul_left_comm, mul_assoc] using hd.deriv

/-- Twice differentiable profiles give the stated scalar equation even
when the speed is zero. No converse representation theorem is assumed. -/
theorem dalembert_solves_waveEq
    (c t z : ℝ) (f f' f'' g g' g'' : ℝ → ℝ)
    (hf : ∀ x, HasDerivAt f (f' x) x)
    (hf' : ∀ x, HasDerivAt f' (f'' x) x)
    (hg : ∀ x, HasDerivAt g (g' x) x)
    (hg' : ∀ x, HasDerivAt g' (g'' x) x) :
    deriv (fun τ => deriv (fun s => dalembertWave c f g s z) τ) t =
      c ^ 2 * deriv (fun ξ => deriv (fun y => dalembertWave c f g t y) ξ) z := by
  have hut : ∀ τ, deriv (fun s => dalembertWave c f g s z) τ =
      -c * f' (z - c * τ) + c * g' (z + c * τ) := by
    intro τ
    exact dalembert_time_deriv c τ z f g _ _ (hf _) (hg _)
  have huz : ∀ ξ, deriv (fun y => dalembertWave c f g t y) ξ =
      f' (ξ - c * t) + g' (ξ + c * t) := by
    intro ξ
    have h1 : HasDerivAt (fun y => y - c * t) 1 ξ := by
      simpa using (hasDerivAt_id ξ).sub_const (c * t)
    have h2 : HasDerivAt (fun y => y + c * t) 1 ξ := by
      simpa using (hasDerivAt_id ξ).add_const (c * t)
    have hd := ((hf (ξ - c * t)).comp ξ h1).add ((hg (ξ + c * t)).comp ξ h2)
    simpa [dalembertWave] using hd.deriv
  have hutt : deriv (fun τ => deriv (fun s => dalembertWave c f g s z) τ) t =
      c ^ 2 * f'' (z - c * t) + c ^ 2 * g'' (z + c * t) := by
    simp_rw [hut]
    have h1 : HasDerivAt (fun τ => z - c * τ) (-c) t := by
      have hm : HasDerivAt (fun τ => c * τ) c t := by
        simpa using (hasDerivAt_id t).const_mul c
      simpa using hm.const_sub z
    have h2 : HasDerivAt (fun τ => z + c * τ) c t := by
      have hm : HasDerivAt (fun τ => c * τ) c t := by
        simpa using (hasDerivAt_id t).const_mul c
      simpa using hm.const_add z
    have hd1 := ((hf' (z - c * t)).comp t h1).const_mul (-c)
    have hd2 := ((hg' (z + c * t)).comp t h2).const_mul c
    have hd := hd1.add hd2
    convert hd.deriv using 1
    ring
  have huzz : deriv (fun ξ => deriv (fun y => dalembertWave c f g t y) ξ) z =
      f'' (z - c * t) + g'' (z + c * t) := by
    simp_rw [huz]
    have h1 : HasDerivAt (fun ξ => ξ - c * t) 1 z := by
      simpa using (hasDerivAt_id z).sub_const (c * t)
    have h2 : HasDerivAt (fun ξ => ξ + c * t) 1 z := by
      simpa using (hasDerivAt_id z).add_const (c * t)
    have hd := ((hf' (z - c * t)).comp z h1).add ((hg' (z + c * t)).comp z h2)
    simpa using hd.deriv
  rw [hutt, huzz]
  ring

/-- Zero initial displacement and velocity on an interval force zero at
any point whose two characteristic feet lie there. The profiles only need
derivatives on that interval. No speed sign is needed for this implication. -/
theorem dalembert_zero_of_feet (c a b t z : ℝ) (f g : ℝ → ℝ)
    (hf : ∀ x ∈ Set.Icc a b, DifferentiableAt ℝ f x)
    (hg : ∀ x ∈ Set.Icc a b, DifferentiableAt ℝ g x)
    (h0 : ∀ x ∈ Set.Icc a b, dalembertWave c f g 0 x = 0)
    (h1 : ∀ x ∈ Set.Icc a b, deriv (fun τ => dalembertWave c f g τ x) 0 = 0)
    (hm : z - c * t ∈ Set.Icc a b) (hp : z + c * t ∈ Set.Icc a b) :
    dalembertWave c f g t z = 0 := by
  have hs (x : ℝ) (hx : x ∈ Set.Icc a b) : f x + g x = 0 := by
    simpa [dalembertWave] using h0 x hx
  by_cases hc : c = 0
  · simpa [dalembertWave, hc] using hs _ hm
  let D := fun x => f x - g x
  have hdiff : ∀ x ∈ Set.Icc a b, DifferentiableAt ℝ D x :=
    fun x hx => (hf x hx).sub (hg x hx)
  have hbound : ∀ x ∈ Set.Icc a b, ‖deriv D x‖ ≤ 0 := by
    intro x hx
    have hu := dalembert_time_deriv c 0 x f g (deriv f x) (deriv g x)
      (by simpa using (hf x hx).hasDerivAt) (by simpa using (hg x hx).hasDerivAt)
    rw [h1 x hx] at hu
    have hz : c * (deriv f x - deriv g x) = 0 := by linarith
    have hd : HasDerivAt D (deriv f x - deriv g x) x :=
      (hf x hx).hasDerivAt.sub (hg x hx).hasDerivAt
    rw [hd.deriv, (mul_eq_zero.mp hz).resolve_left hc, norm_zero]
  have hD : D (z - c * t) = D (z + c * t) := by
    simpa only [zero_mul, norm_le_zero_iff, sub_eq_zero] using
      Convex.norm_image_sub_le_of_norm_deriv_le hdiff hbound (convex_Icc a b) hp hm
  unfold D at hD
  unfold dalembertWave
  linarith [hs _ hm, hs _ hp]

/-- A common upper speed `C` bounds both feet even inside the wider cone
`|z - z₀| ≤ C (T - t)`, provided the initial interval also uses `C`. -/
private theorem wave_feet_mem {c C T z₀ t z : ℝ} (hc : 0 ≤ c) (hC : c ≤ C)
    (ht : 0 ≤ t) (hcone : |z - z₀| ≤ C * (T - t)) :
    z - c * t ∈ Set.Icc (z₀ - C * T) (z₀ + C * T) ∧
    z + c * t ∈ Set.Icc (z₀ - C * T) (z₀ + C * T) := by
  obtain ⟨hlo, hhi⟩ := abs_le.mp hcone
  have ha := mul_nonneg hc ht
  have hb := mul_le_mul_of_nonneg_right hC ht
  constructor <;> constructor <;> linarith

/-- Vanishing throughout the backward cone for this two-profile ansatz. -/
theorem dalembert_causal_domain_of_dependence
    (c T z₀ : ℝ) (hc : 0 < c) (hT : 0 ≤ T)
    (f g : ℝ → ℝ) (hf : Differentiable ℝ f) (hg : Differentiable ℝ g)
    (hinit0 : ∀ x ∈ Set.Icc (z₀ - c * T) (z₀ + c * T), dalembertWave c f g 0 x = 0)
    (hinit1 : ∀ x ∈ Set.Icc (z₀ - c * T) (z₀ + c * T),
      deriv (fun τ => dalembertWave c f g τ x) 0 = 0) :
    ∀ (t z : ℝ), 0 ≤ t → t ≤ T → |z - z₀| ≤ c * (T - t) →
      dalembertWave c f g t z = 0 := by
  -- The original named assumption `hT` also follows from `0 ≤ t ≤ T`.
  let _ := hT
  intro t z ht _ hcone
  have hfeet := wave_feet_mem hc.le le_rfl ht hcone
  exact dalembert_zero_of_feet c _ _ t z f g (fun x _ => hf x) (fun x _ => hg x)
    hinit0 hinit1 hfeet.1 hfeet.2

/-! ## Families of speeds and a separate sequence limit -/

/-- A continuous positive speed on a light profinite parameter space. -/
structure CondensedCausalWaveFamily (T : LightProfinite.{0}) where
  speed : C(T, ℝ)
  speed_pos : ∀ t : T, 0 < speed t

/-- Compactness supplies speed bounds. For a point in the cone of an
individual speed, both feet lie in the common initial interval. -/
theorem condensed_wave_uniform_causal_cone
    (T : LightProfinite.{0}) [Nonempty T] (W : CondensedCausalWaveFamily T) :
    ∃ cMin cMax : ℝ, 0 < cMin ∧ cMin ≤ cMax ∧
      (∀ t : T, cMin ≤ W.speed t ∧ W.speed t ≤ cMax) ∧
      (∀ (t : T) (T_end z₀ τ z : ℝ),
        0 ≤ τ → τ ≤ T_end → |z - z₀| ≤ W.speed t * (T_end - τ) →
        z - W.speed t * τ ∈ Set.Icc (z₀ - cMax * T_end) (z₀ + cMax * T_end) ∧
        z + W.speed t * τ ∈ Set.Icc (z₀ - cMax * T_end) (z₀ + cMax * T_end)) := by
  obtain ⟨tMin, _, htMin⟩ :=
    isCompact_univ.exists_isMinOn Set.univ_nonempty W.speed.continuous.continuousOn
  obtain ⟨tMax, _, htMax⟩ :=
    isCompact_univ.exists_isMaxOn Set.univ_nonempty W.speed.continuous.continuousOn
  let cMin : ℝ := W.speed tMin
  let cMax : ℝ := W.speed tMax
  have hcMin_pos : 0 < cMin := W.speed_pos tMin
  have hbounds : ∀ t : T, cMin ≤ W.speed t ∧ W.speed t ≤ cMax :=
    fun t => ⟨htMin (Set.mem_univ t), htMax (Set.mem_univ t)⟩
  have hle : cMin ≤ cMax := (hbounds tMin).2
  refine ⟨cMin, cMax, hcMin_pos, hle, hbounds, ?_⟩
  intro t T_end z₀ τ z hτ0 hτT hcone
  apply wave_feet_mem (W.speed_pos t).le (hbounds t).2 hτ0
  exact hcone.trans (mul_le_mul_of_nonneg_right (hbounds t).2 (sub_nonneg.mpr hτT))

/-- If both data vanish for every member on a common initial interval,
the explicit solutions vanish in the cone for the common upper speed.
Only a nonnegative speed and its upper bound enter the argument. -/
theorem wave_uniform_zero_of_speed_bound {I : Type*} (speed : I → ℝ) (C T z₀ : ℝ)
    (hspeed : ∀ i, 0 ≤ speed i ∧ speed i ≤ C) (f g : I → ℝ → ℝ)
    (hf : ∀ i, Differentiable ℝ (f i)) (hg : ∀ i, Differentiable ℝ (g i))
    (h0 : ∀ i, ∀ x ∈ Set.Icc (z₀ - C * T) (z₀ + C * T), dalembertWave (speed i) (f i) (g i) 0 x = 0)
    (h1 : ∀ i, ∀ x ∈ Set.Icc (z₀ - C * T) (z₀ + C * T),
      deriv (fun τ => dalembertWave (speed i) (f i) (g i) τ x) 0 = 0)
    (i : I) (t z : ℝ) (ht : 0 ≤ t) (hcone : |z - z₀| ≤ C * (T - t)) :
    dalembertWave (speed i) (f i) (g i) t z = 0 := by
  have hfeet := wave_feet_mem (hspeed i).1 (hspeed i).2 ht hcone
  exact dalembert_zero_of_feet _ _ _ _ _ _ _ (fun x _ => hf i x) (fun x _ => hg i x)
    (h0 i) (h1 i) hfeet.1 hfeet.2

/-- Two ℓᵖ Cauchy sequences have limit records. Their sequence fields are
unique by `pLiquid_limit_unique`, whereas their stored bounds can differ.
The three matrix identities hold for any pair of amplitudes at each index.
No time or space derivatives occur in this statement. -/
theorem pLiquid_tt_wave_limit_preserves_gauge
    (p : ℝ) (hp : 0 < p) (hp1 : p ≤ 1)
    (hplus hcross : ℕ → PLiquidSeq p)
    (hcauchy_p : IsPLiquidCauchy hplus)
    (hcauchy_x : IsPLiquidCauchy hcross) :
    ∃ (hpLim hxLim : PLiquidSeq p),
      (∀ ε : ℝ, 0 < ε → ∃ N : ℕ, ∀ m ≥ N, pLiquidDist (hplus m) hpLim < ε) ∧
      (∀ ε : ℝ, 0 < ε → ∃ N : ℕ, ∀ m ≥ N, pLiquidDist (hcross m) hxLim < ε) ∧
      ∀ n : ℕ,
        let H := ttGravitationalWave (hpLim.seq n) (hxLim.seq n)
        H.IsSymm ∧ (minkowski4 * H).trace = 0 ∧
        H.mulVec (minkowski4.mulVec nullWaveVectorZ) = 0 := by
  obtain ⟨hpLim, hLimP⟩ := pLiquid_cauchy_converges hp hp1 hplus hcauchy_p
  obtain ⟨hxLim, hLimX⟩ := pLiquid_cauchy_converges hp hp1 hcross hcauchy_x
  refine ⟨hpLim, hxLim, hLimP, hLimX, fun n => ?_⟩
  exact ⟨ttGravitationalWave_isSymm _ _,
    ttGravitationalWave_traceless _ _,
    ttGravitationalWave_transverse _ _⟩

/-! ## Scope of the comparison examples -/

private theorem harmonic_mode_time_deriv (k t z : ℝ) :
    deriv (fun s => Real.sinh (k * s) * Real.sin (k * z)) t =
      k * Real.cosh (k * t) * Real.sin (k * z) := by
  have h : HasDerivAt (fun s => k * s) k t := by
    simpa using (hasDerivAt_id t).const_mul k
  simpa [mul_comm, mul_left_comm, mul_assoc] using
    (((Real.hasDerivAt_sinh (k * t)).comp t h).mul_const (Real.sin (k * z))).deriv

private theorem harmonic_mode_peak (k : ℝ) (hk : 0 < k) :
    Real.sin (k * (Real.pi / (2 * k))) = 1 := by
  rw [show k * (Real.pi / (2 * k)) = Real.pi / 2 by field_simp, Real.sin_pi_div_two]

/-- The harmonic example has nonzero initial velocity at the selected point.
It cannot contradict a dependence statement requiring both data to vanish. -/
theorem euclidean_mode_initial_velocity (k : ℝ) (hk : 0 < k) :
    deriv (fun s => Real.sinh (k * s) * Real.sin (k * (Real.pi / (2 * k)))) 0 = k := by
  rw [harmonic_mode_time_deriv, harmonic_mode_peak k hk]
  simp

/-- A harmonic mode has zero initial displacement and unbounded values
at a fixed spatial point as positive time varies. One such example proves
neither failure of uniqueness for full initial data nor ill-posedness. -/
theorem euclidean_laplace_breaks_causality (k : ℝ) (hk : 0 < k) :
    let u : ℝ → ℝ → ℝ := fun t z => Real.sinh (k * t) * Real.sin (k * z)
    (∀ z : ℝ, u 0 z = 0) ∧
    (∀ t z : ℝ,
      deriv (fun τ => deriv (fun s => u s z) τ) t +
        deriv (fun ξ => deriv (fun y => u t y) ξ) z = 0) ∧
    (∀ M : ℝ, ∃ t : ℝ, 0 < t ∧ M < u t (Real.pi / (2 * k))) := by
  intro u
  refine ⟨fun z => by simp [u], ?_, ?_⟩
  · intro t z
    have hut : ∀ τ, deriv (fun s => u s z) τ = k * Real.cosh (k * τ) * Real.sin (k * z) := by
      exact fun τ => harmonic_mode_time_deriv k τ z
    have hutt : deriv (fun τ => deriv (fun s => u s z) τ) t =
        k ^ 2 * Real.sinh (k * t) * Real.sin (k * z) := by
      simp_rw [hut]
      have h : HasDerivAt (fun τ => k * τ) k t := by
        simpa using (hasDerivAt_id t).const_mul k
      have hd := (((Real.hasDerivAt_cosh (k * t)).comp t h).const_mul k).mul_const (Real.sin (k * z))
      convert hd.deriv using 1
      ring
    have huz : ∀ ξ, deriv (fun y => u t y) ξ = k * Real.sinh (k * t) * Real.cos (k * ξ) := by
      intro ξ
      have h1 : HasDerivAt (fun y => k * y) k ξ := by
        simpa using (hasDerivAt_id ξ).const_mul k
      have h2 := ((Real.hasDerivAt_sin (k * ξ)).comp ξ h1).const_mul (Real.sinh (k * t))
      simpa [u, mul_comm, mul_left_comm, mul_assoc] using h2.deriv
    have huzz : deriv (fun ξ => deriv (fun y => u t y) ξ) z =
        -(k ^ 2 * Real.sinh (k * t) * Real.sin (k * z)) := by
      simp_rw [huz]
      have h1 : HasDerivAt (fun ξ => k * ξ) k z := by
        simpa using (hasDerivAt_id z).const_mul k
      have h2 := ((Real.hasDerivAt_cos (k * z)).comp z h1).const_mul (k * Real.sinh (k * t))
      convert h2.deriv using 1
      ring
    rw [hutt, huzz]
    ring
  · intro M
    let x := max M 0 + 1
    have hx : 0 < x := by unfold x; linarith [le_max_right M (0 : ℝ)]
    have hM : M < x := by unfold x; linarith [le_max_left M (0 : ℝ)]
    refine ⟨x / k, div_pos hx hk, ?_⟩
    change M < Real.sinh (k * (x / k)) * Real.sin (k * (Real.pi / (2 * k)))
    rw [harmonic_mode_peak k hk, mul_one, mul_div_cancel₀ _ hk.ne']
    exact hM.trans_le (Real.self_le_sinh_iff.mpr hx.le)

/-- For a nonzero travelling mode at speed `v` the energy and flux are
both evaluated with `v`. Their ratio exceeds any smaller positive test
speed `c`. This compares two parameters without changing the `c`-wave law. -/
theorem superluminal_signal_violates_causal_flux_bound
    (c v uz : ℝ) (hc : 0 < c) (hvc : c < v) (huz : uz ≠ 0) :
    let ut : ℝ := -(v * uz)
    c * waveEnergyDensity v ut uz < |waveEnergyFlux v ut uz| := by
  intro ut
  have hv : 0 < v := lt_trans hc hvc
  have hsat : |waveEnergyFlux v ut uz| = v * waveEnergyDensity v ut uz :=
    (wave_null_flux_saturation_iff v ut uz hv).mpr (Or.inr rfl)
  rw [hsat]
  have hE_pos : 0 < waveEnergyDensity v ut uz := by
    unfold waveEnergyDensity
    have huz2 : 0 < uz ^ 2 := sq_pos_of_ne_zero huz
    have hv2 : 0 < v ^ 2 := sq_pos_of_pos hv
    nlinarith [sq_nonneg ut]
  exact mul_lt_mul_of_pos_right hvc hE_pos

end

end D0.Condensed
