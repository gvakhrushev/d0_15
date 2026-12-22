import D0.Geometry.ArchiveCanonicalZeroModeProjector

namespace D0.Geometry

noncomputable section

/-- Set the kernel eigenvalue to one, invert, then remove the kernel.
All identities below use the same counting-pairing projector. -/
def extendedDirac (n : ℕ) : ArchiveCochain n ≃ₗ[ℝ] ArchiveCochain n :=
  LinearEquiv.ofInjectiveEndo (hodgeCarDiracₗ n + zeroMode n) (by
    rw [← LinearMap.ker_eq_bot, LinearMap.ker_eq_bot']
    intro x h
    have he : zeroMode n * (hodgeCarDiracₗ n + zeroMode n) = zeroMode n := by
      rw [mul_add, zeroMode_dirac, zeroMode_idem, zero_add]
    have hp : zeroMode n x = 0 := by
      rw [← he, Module.End.mul_apply, h, map_zero]
    rw [LinearMap.add_apply, hp, add_zero] at h
    exact ((zeroMode_fix_iff n x).mpr h).symm.trans hp)

def hodgePlus (n : ℕ) : CochainEnd n :=
  (extendedDirac n).symm.toLinearMap - zeroMode n

private lemma inverse_pair (n : ℕ) :
    (hodgePlus n + zeroMode n) * (hodgeCarDiracₗ n + zeroMode n) = 1 ∧
    (hodgeCarDiracₗ n + zeroMode n) * (hodgePlus n + zeroMode n) = 1 := by
  rw [hodgePlus, sub_add_cancel]
  exact ⟨LinearMap.ext fun x => (extendedDirac n).symm_apply_apply x,
    LinearMap.ext fun x => (extendedDirac n).apply_symm_apply x⟩

theorem plus_zeroMode (n : ℕ) :
    hodgePlus n * zeroMode n = 0 ∧ zeroMode n * hodgePlus n = 0 := by
  have hr := congrArg (fun T : CochainEnd n => T * zeroMode n) (inverse_pair n).1
  have hl := congrArg (fun T : CochainEnd n => zeroMode n * T) (inverse_pair n).2
  dsimp only at hr hl
  rw [mul_assoc, add_mul _ _ (zeroMode n), dirac_zeroMode, zeroMode_idem, zero_add, add_mul, zeroMode_idem,
    one_mul] at hr
  rw [← mul_assoc, mul_add (zeroMode n), zeroMode_dirac, zeroMode_idem, zero_add, mul_add, zeroMode_idem,
    mul_one] at hl
  exact ⟨add_right_cancel (hr.trans (zero_add _).symm),
    add_right_cancel (hl.trans (zero_add _).symm)⟩

theorem plus_products (n : ℕ) :
    hodgePlus n * hodgeCarDiracₗ n = 1 - zeroMode n ∧
    hodgeCarDiracₗ n * hodgePlus n = 1 - zeroMode n := by
  obtain ⟨h, k⟩ := inverse_pair n
  simp only [add_mul, mul_add, dirac_zeroMode, zeroMode_dirac, (plus_zeroMode n).1,
    (plus_zeroMode n).2, zeroMode_idem, add_zero, zero_add] at h k
  exact ⟨eq_sub_iff_add_eq.mpr h, eq_sub_iff_add_eq.mpr k⟩

theorem plus_kernel (n : ℕ) :
    LinearMap.ker (hodgePlus n) = LinearMap.ker (hodgeCarDiracₗ n) := by
  ext x
  rw [LinearMap.mem_ker, LinearMap.mem_ker, ← zeroMode_fix_iff]
  constructor
  · intro h
    have e := LinearMap.congr_fun (plus_products n).2 x
    rw [Module.End.mul_apply, h, map_zero, LinearMap.sub_apply, Module.End.one_apply] at e
    exact (sub_eq_zero.mp e.symm).symm
  intro h
  rw [← h]
  exact LinearMap.congr_fun (plus_zeroMode n).1 x

theorem plus_symmetric (n : ℕ) (u v : ArchiveCochain n) :
    cochainPairing n (hodgePlus n u) v = cochainPairing n u (hodgePlus n v) := by
  have adj (x y : ArchiveCochain n) :
      cochainPairing n (extendedDirac n x) y = cochainPairing n x (extendedDirac n y) := by
    change cochainPairing n (hodgeCarDirac n x + zeroMode n x) y =
      cochainPairing n x (hodgeCarDirac n y + zeroMode n y)
    have h := hodgeCarDirac_self_adjoint n x y
    have k := zeroMode_symmetric n x y
    simp only [cochainPairing, Pi.add_apply, add_mul, mul_add,
      Finset.sum_add_distrib] at h k ⊢
    rw [h,k]
  have a := adj ((extendedDirac n).symm u) ((extendedDirac n).symm v)
  rw [LinearEquiv.apply_symm_apply, LinearEquiv.apply_symm_apply] at a
  have b := zeroMode_symmetric n u v
  simp only [cochainPairing, hodgePlus, LinearMap.sub_apply, LinearEquiv.coe_coe,
    Pi.sub_apply, sub_mul, mul_sub, Finset.sum_sub_distrib] at a b ⊢
  rw [a,b]

def pseudoinverseNullDim := canonicalZeroModeProjectorRank

theorem pseudoinverse_null_dim_eq_zero_mode_rank :
    pseudoinverseNullDim = canonicalZeroModeProjectorRank := rfl

theorem archive_dirac_pseudoinverse_owner (n : ℕ) :
    hodgePlus n * hodgeCarDiracₗ n = 1 - zeroMode n ∧
    hodgeCarDiracₗ n * hodgePlus n = 1 - zeroMode n ∧
    hodgePlus n * zeroMode n = 0 ∧
    Module.finrank ℝ (LinearMap.ker (hodgePlus n)) = 16 :=
  ⟨(plus_products n).1, (plus_products n).2, (plus_zeroMode n).1,
    by rw [plus_kernel, hodgeCarDirac_kernel_finrank]⟩

end

end D0.Geometry
