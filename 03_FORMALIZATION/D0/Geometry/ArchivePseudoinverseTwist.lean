import D0.Geometry.ArchiveDiracPseudoinverse
import D0.Geometry.PseudoinverseTwistAlgebra
import D0.Geometry.ArchiveFockIntrinsicCommutant

/-! A corrected multiplier for the finite Hodge operator in §06.spectral.
The target keeps the forward and backward differences of the observable
at each site and evaluates the input cochain at that same site.
The twisted identity alone gives no multiplicative representation. -/

namespace D0.Geometry

noncomputable section

namespace HodgeTwist

variable {n : ℕ}

def multiplier (f : ArchiveRolePhaseGroup n → ℝ) : CochainEnd n where
  toFun u p := f p.1 * u p
  map_add' u v := by funext p; simp [mul_add]
  map_smul' a u := by funext p; simp [mul_left_comm]

private def step (r : Role) (s : ArchiveFockState) (x : ArchiveRolePhaseGroup n) :=
  if s r then roleTranslatePlus n r x else roleTranslateMinus n r x

private def sign (r : Role) (s : ArchiveFockState) :=
  if s r then jwPhase s r else jwPhase (flipRole r s) r

private lemma dirac_row (u : ArchiveCochain n) (x : ArchiveRolePhaseGroup n)
    (s : ArchiveFockState) :
    hodgeCarDiracₗ n u (x,s) =
      ∑ r, sign r s * forwardDifferenceScale n *
        (u (step r s x, flipRole r s) - u (x, flipRole r s)) := by
  change hodgeCarDirac n u (x,s) = _
  simp only [hodgeCarDirac, dForward, hodgeCodifferential, Pi.add_apply,
    forwardCreateDirection, backwardAnnihilateDirection_eq, ← Finset.sum_add_distrib]
  refine Finset.sum_congr rfl fun r _ => ?_
  rw [← Finset.sum_neg_distrib, ← Finset.sum_add_distrib, Finset.sum_eq_single (flipRole r s)]
  · have eq (t : Role) (h : t ≠ r) : flipRole r s t = s t := by simp [flipRole, h]
    have bit : flipRole r s r = !s r := by simp [flipRole]
    cases hs : s r
    · have a : carAnnihilate r s (flipRole r s) = jwPhase (flipRole r s) r :=
        if_pos ⟨by simp [bit, hs], hs, fun t h => (eq t h).symm⟩
      rw [a]
      simp [sign, step, backwardDifference, carCreate, carAnnihilate, hs]
      ring
    · have a : carCreate r s (flipRole r s) = jwPhase s r :=
        if_pos ⟨hs, by simp [bit, hs], eq⟩
      rw [a]
      simp [sign, step, forwardDifference, carAnnihilate, hs]
      ring
  · intro t _ h
    have c : carCreate r s t = 0 := by
      apply if_neg
      rintro ⟨b,e,he⟩
      apply h
      funext i
      by_cases hi : i = r
      · simp [hi, flipRole, b, e]
      simp [flipRole, hi, he i hi]
    have a : carAnnihilate r s t = 0 := by
      apply if_neg
      rintro ⟨b,e,he⟩
      apply h
      funext i
      by_cases hi : i = r
      · simp [hi, flipRole, b, e]
      simp [flipRole, hi, he i hi]
    rw [a,c,zero_mul,zero_mul,neg_zero,zero_add]
  simp

private def coefficient (f : ArchiveRolePhaseGroup n → ℝ) (x : ArchiveRolePhaseGroup n)
    (s : ArchiveFockState) (r : Role) :=
  sign r s * (forwardDifferenceScale n * (f (step r s x) - f x))

def gradient (f : ArchiveRolePhaseGroup n → ℝ) : CochainEnd n where
  toFun u p := ∑ r, coefficient f p.1 p.2 r * u (p.1, flipRole r p.2)
  map_add' u v := by funext p; simp [mul_add, Finset.sum_add_distrib]
  map_smul' a u := by funext p; simp [Finset.mul_sum, mul_left_comm]

def residual (f : ArchiveRolePhaseGroup n → ℝ) : CochainEnd n :=
  hodgeCarDiracₗ n * multiplier f - multiplier f * hodgeCarDiracₗ n - gradient f

def corrected (f : ArchiveRolePhaseGroup n → ℝ) : CochainEnd n :=
  multiplier f + residual f * hodgePlus n

theorem residual_apply (f : ArchiveRolePhaseGroup n → ℝ) (u : ArchiveCochain n)
    (x : ArchiveRolePhaseGroup n) (s : ArchiveFockState) :
    residual f u (x,s) = ∑ r, coefficient f x s r *
      (u (step r s x, flipRole r s) - u (x, flipRole r s)) := by
  change hodgeCarDiracₗ n (multiplier f u) (x,s) - f x * hodgeCarDiracₗ n u (x,s)
    - (∑ r, coefficient f x s r * u (x,flipRole r s)) = _
  rw [dirac_row, dirac_row, Finset.mul_sum, ← Finset.sum_sub_distrib, ← Finset.sum_sub_distrib]
  refine Finset.sum_congr rfl fun r _ => ?_
  simp only [coefficient, multiplier, LinearMap.coe_mk, AddHom.coe_mk]
  ring

theorem residual_annihilates (f : ArchiveRolePhaseGroup n → ℝ) :
    residual f * zeroMode n = 0 := by
  apply LinearMap.ext
  intro u
  funext ⟨x,s⟩
  rw [Module.End.mul_apply, residual_apply]
  simp [zeroMode_apply]

end HodgeTwist

open HodgeTwist

theorem archive_pseudoinverse_twist_owner (n : ℕ) (f : ArchiveRolePhaseGroup n → ℝ) :
    hodgeCarDiracₗ n * multiplier f - corrected f * hodgeCarDiracₗ n = gradient f :=
  pseudoinverse_twist_exact_identity _ _ _ _ _ _ _ (plus_products n).1
    (residual_annihilates f) rfl rfl


namespace HodgeTwist

variable {n : ℕ} {K : ℝ} {f : ArchiveRolePhaseGroup n → ℝ}

private lemma coefficient_bound (hf : ∀ r x, |forwardDifference n r f x| ≤ K)
    (x : ArchiveRolePhaseGroup n) (s : ArchiveFockState) :
    ∑ r, (coefficient f x s r) ^ 2 ≤ 4 * K ^ 2 := by
  have hp (t : ArchiveFockState) (r : Role) : |jwPhase t r| = 1 := by
    unfold jwPhase
    split <;> simp
  have hb (r : Role) : |coefficient f x s r| ≤ K := by
    unfold coefficient sign step
    rw [abs_mul]
    split <;> rw [hp, one_mul]
    · exact hf r x
    · have h := hf r (roleTranslateMinus n r x)
      rw [forwardDifference, roleTranslatePlus_apply, roleTranslateMinus_apply, sub_add_cancel,
        abs_mul, abs_sub_comm] at h
      rwa [roleTranslateMinus_apply, abs_mul]
  calc
    _ ≤ ∑ _r : Role, K ^ 2 := Finset.sum_le_sum fun r _ => by
      simpa only [sq_abs] using pow_le_pow_left₀ (abs_nonneg _) (hb r) 2
    _ = _ := by simp

private def increment (u : ArchiveCochain n) (s : ArchiveFockState) (r : Role)
    (x : ArchiveRolePhaseGroup n) :=
  u (step r s x, flipRole r s) - u (x, flipRole r s)

private lemma reverse_sum (u : ArchiveCochain n) (s : ArchiveFockState) (r : Role) :
    ∑ x, increment u s r x ^ 2 =
    ∑ x, (u (roleTranslatePlus n r x, flipRole r s) - u (x, flipRole r s)) ^ 2 := by
  unfold increment step
  cases hs : s r
  · simp only [Bool.false_eq_true, if_false, roleTranslateMinus_apply, roleTranslatePlus_apply]
    rw [← sum_translate n (roleStep n r) (fun x =>
      (u (x - roleStep n r, flipRole r s) - u (x, flipRole r s)) ^ 2)]
    refine Finset.sum_congr rfl fun x _ => ?_
    rw [add_sub_cancel_right, sub_sq_comm]
  · simp

private lemma energy (u : ArchiveCochain n) :
    forwardDifferenceScale n ^ 2 * (∑ x, ∑ s, ∑ r, increment u s r x ^ 2) =
      cochainPairing n (hodgeCarDiracₗ n u) (hodgeCarDiracₗ n u) := by
  change _ = cochainPairing n (hodgeCarDirac n u) (hodgeCarDirac n u)
  rw [hodgeCarDirac_self_adjoint, cochainPairing, Finset.sum_comm, Finset.mul_sum]
  conv_rhs => rw [Finset.sum_comm]
  simp only [hodgeCarDirac_sq_fibre, scalarDifferenceLaplacian_energy n (fun x => u (x, _))]
  conv_rhs => rw [Finset.sum_comm]
  simp_rw [Finset.sum_comm (s := (Finset.univ : Finset (ArchiveRolePhaseGroup n)))
    (t := (Finset.univ : Finset Role)), reverse_sum, Finset.mul_sum]
  rw [Finset.sum_comm]
  refine Finset.sum_congr rfl fun r _ => ?_
  let e : Equiv.Perm ArchiveFockState := ⟨flipRole r, flipRole r, flipRole_idem r, flipRole_idem r⟩
  exact Equiv.sum_comp e (fun s => ∑ x,
    forwardDifferenceScale n ^ 2 * (u (roleTranslatePlus n r x,s) - u (x,s)) ^ 2)

private lemma residual_energy (hf : ∀ r x, |forwardDifference n r f x| ≤ K)
    (u : ArchiveCochain n) :
    forwardDifferenceScale n ^ 2 * cochainPairing n (residual f u) (residual f u) ≤
      4 * K ^ 2 * cochainPairing n (hodgeCarDiracₗ n u) (hodgeCarDiracₗ n u) := by
  rw [← energy, mul_left_comm (4 * K ^ 2)]
  apply mul_le_mul_of_nonneg_left _ (sq_nonneg _)
  unfold cochainPairing
  rw [Finset.mul_sum]
  refine Finset.sum_le_sum fun x _ => ?_
  rw [Finset.mul_sum]
  refine Finset.sum_le_sum fun s _ => ?_
  rw [← sq, residual_apply]
  exact (Finset.sum_mul_sq_le_sq_mul_sq Finset.univ (coefficient f x s)
      (fun r => increment u s r x)).trans
    (mul_le_mul_of_nonneg_right (coefficient_bound hf x s)
      (Finset.sum_nonneg fun _ _ => sq_nonneg _))

private lemma normSq_nonneg (u : ArchiveCochain n) : 0 ≤ cochainPairing n u u :=
  Finset.sum_nonneg fun _ _ => Finset.sum_nonneg fun _ _ => mul_self_nonneg _

private lemma complement_contracts (u : ArchiveCochain n) :
    cochainPairing n (u - zeroMode n u) (u - zeroMode n u) ≤ cochainPairing n u u := by
  have h := zeroMode_symmetric n u (zeroMode n u)
  have hp := LinearMap.congr_fun (zeroMode_idem n) u
  rw [Module.End.mul_apply] at hp
  rw [hp] at h
  have h' := cochainPairing_symm n u (zeroMode n u)
  have hn := normSq_nonneg (zeroMode n u)
  simp only [cochainPairing, Pi.sub_apply, sub_mul, mul_sub, Finset.sum_sub_distrib] at *
  linarith

end HodgeTwist

/-- Squared counting norm. The per-edge Lipschitz constant K is scaled by L. -/
theorem archive_twist_displacement_bound_owner (n : ℕ) (f : ArchiveRolePhaseGroup n → ℝ)
    (K : ℝ) (hf : ∀ r x, |forwardDifference n r f x| ≤ K) (u : ArchiveCochain n) :
    cochainPairing n ((corrected f - multiplier f) u) ((corrected f - multiplier f) u) ≤
      (2 * K / forwardDifferenceScale n) ^ 2 * cochainPairing n u u := by
  rw [corrected, add_sub_cancel_left, Module.End.mul_apply, div_pow, div_mul_eq_mul_div]
  have h : 0 < forwardDifferenceScale n := by unfold forwardDifferenceScale archiveFibers; positivity
  rw [le_div_iff₀ (pow_pos h 2), mul_comm _ (forwardDifferenceScale n ^ 2),
    mul_pow, show (2:ℝ)^2 = 4 by norm_num]
  refine (residual_energy hf (hodgePlus n u)).trans ?_
  have hp := LinearMap.congr_fun (plus_products n).2 u
  rw [Module.End.mul_apply, LinearMap.sub_apply, Module.End.one_apply] at hp
  rw [hp]
  exact mul_le_mul_of_nonneg_left (complement_contracts u) (by positivity)

open Filter Topology in
theorem archive_twist_factor_tendsto (K : ℝ) :
    Tendsto (fun n => 2 * K / forwardDifferenceScale n) atTop (𝓝 0) := by
  apply tendsto_const_nhds.div_atTop
  exact tendsto_natCast_atTop_atTop.comp (tendsto_atTop_mono
    (fun n => show n ≤ archiveFibers n by unfold archiveFibers; omega) tendsto_id)

namespace HodgeTwist

/-- Lipschitz seminorm on nearest neighbours at mesh 1/L. -/
def edgeLip {n : ℕ} (f : ArchiveRolePhaseGroup n → ℝ) :=
  Finset.univ.sup' (by exact Finset.univ_nonempty)
    (fun p : Role × ArchiveRolePhaseGroup n => |forwardDifference n p.1 f p.2|)

theorem edgeLip_bound {n : ℕ} (f : ArchiveRolePhaseGroup n → ℝ) (r : Role)
    (x : ArchiveRolePhaseGroup n) : |forwardDifference n r f x| ≤ edgeLip f :=
  Finset.le_sup' (fun p => |forwardDifference n p.1 f p.2|)
    (Finset.mem_univ (r,x))

/-- Supremum on the counting unit ball. The inherited Pi norm would use a maximum. -/
def countingOpNorm {n : ℕ} (A : CochainEnd n) : ℝ :=
  sSup {t | ∃ u, cochainPairing n u u ≤ 1 ∧ t = Real.sqrt (cochainPairing n (A u) (A u))}

theorem displacement_le {n : ℕ} (f : ArchiveRolePhaseGroup n → ℝ) (K : ℝ)
    (hf : edgeLip f ≤ K) :
    countingOpNorm (corrected f - multiplier f) ≤ 2 * K / forwardDifferenceScale n := by
  have hk : 0 ≤ K := (abs_nonneg _).trans ((edgeLip_bound f (0,0) 0).trans hf)
  have hs : 0 < forwardDifferenceScale n := by unfold forwardDifferenceScale archiveFibers; positivity
  apply csSup_le
  · exact ⟨_, 0, by simp [cochainPairing], rfl⟩
  rintro t ⟨u, hu, rfl⟩
  apply Real.sqrt_le_iff.mpr
  refine ⟨by positivity, ?_⟩
  exact (archive_twist_displacement_bound_owner n f K
    (fun r x => (edgeLip_bound f r x).trans hf) u).trans
    (mul_le_of_le_one_right (sq_nonneg _) hu)

open Filter Topology in
theorem uniform_displacement_tendsto (f : ∀ n, ArchiveRolePhaseGroup n → ℝ)
    (K : ℝ) (hf : ∀ n, edgeLip (f n) ≤ K) :
    Tendsto (fun n => countingOpNorm (corrected (f n) - multiplier (f n))) atTop (𝓝 0) := by
  apply tendsto_of_tendsto_of_tendsto_of_le_of_le tendsto_const_nhds
    (archive_twist_factor_tendsto K) _ (fun n => displacement_le (f n) K (hf n))
  intro n
  apply Real.sSup_nonneg
  rintro t ⟨_, _, rfl⟩
  exact Real.sqrt_nonneg _

end HodgeTwist
/-- Earlier 2d coefficient. The row estimate above gives √d. -/
def twistDisplacementCoeff : ℕ := 8

theorem twist_displacement_coeff_eq_two_d :
    twistDisplacementCoeff = 2 * Fintype.card Role := by
  rw [card_role]
  rfl

/-- Asymptotic twist displacement bound factor: (2 * d) / L = 8 / (n + 2). -/
def twistDisplacementBoundFactor (n : ℕ) : ℝ :=
  (twistDisplacementCoeff : ℝ) / (archiveFibers n : ℝ)

theorem twist_displacement_bound_factor_pos (n : ℕ) :
    0 < twistDisplacementBoundFactor n := by
  unfold twistDisplacementBoundFactor twistDisplacementCoeff archiveFibers
  positivity

theorem twist_displacement_bound_factor_decreases (n : ℕ) :
    twistDisplacementBoundFactor (n + 1) < twistDisplacementBoundFactor n := by
  unfold twistDisplacementBoundFactor twistDisplacementCoeff archiveFibers
  exact div_lt_div_of_pos_left (by norm_num) (by positivity) (by norm_cast; omega)

theorem archive_displacement_legacy_bound {n : ℕ} (f : ArchiveRolePhaseGroup n → ℝ) :
    countingOpNorm (corrected f - multiplier f) ≤ twistDisplacementBoundFactor n * edgeLip f := by
  have h : 0 ≤ edgeLip f := (abs_nonneg _).trans (edgeLip_bound f (0,0) 0)
  refine (displacement_le f _ le_rfl).trans ?_
  unfold twistDisplacementBoundFactor twistDisplacementCoeff forwardDifferenceScale archiveFibers
  rw [div_mul_eq_mul_div]
  norm_num
  gcongr
  norm_num

end

end D0.Geometry
