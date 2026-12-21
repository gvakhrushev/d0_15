import D0.Geometry.ArchiveHodgeCARDiracKernel

/-! The counting-pairing projector of the oriented Hodge difference.
The hopping operator has no constant zero mode at side two (§06.spectral). -/

namespace D0.Geometry

noncomputable section

abbrev CochainEnd (n : ℕ) := Module.End ℝ (ArchiveCochain n)

def canonicalZeroModeProjectorRank := Fintype.card ArchiveFockState

theorem canonical_zero_mode_projector_rank_eq_fock_dim :
    canonicalZeroModeProjectorRank = Fintype.card ArchiveFockState := rfl

def spatialAverageWeight (n : ℕ) : ℝ := 1 / (archiveModes n : ℝ)

theorem spatial_average_weight_pos (n : ℕ) : 0 < spatialAverageWeight n := by
  unfold spatialAverageWeight archiveModes archiveFibers
  positivity

/-- Average sites independently on each Fock label. -/
def zeroMode (n : ℕ) : CochainEnd n where
  toFun u p := spatialAverageWeight n * ∑ x, u (x,p.2)
  map_add' u v := by funext p; simp [Finset.sum_add_distrib, mul_add]
  map_smul' c u := by funext p; simp [← Finset.mul_sum, mul_left_comm]

theorem zeroMode_apply (n : ℕ) (u : ArchiveCochain n) (p : ArchiveCochainBasis n) :
    zeroMode n u p = spatialAverageWeight n * ∑ x, u (x,p.2) := rfl

theorem zeroMode_section (n : ℕ) (v : ArchiveFockState → ℝ) :
    zeroMode n (hodgeKernelSection n v) = hodgeKernelSection n v := by
  have pos : (0:ℝ) < archiveModes n := by unfold archiveModes archiveFibers; positivity
  funext p
  simp only [zeroMode_apply, hodgeKernelSection, Finset.sum_const, Finset.card_univ,
    card_archive_role_phase_group, nsmul_eq_mul, spatialAverageWeight]
  field_simp

theorem zeroMode_symmetric (n : ℕ) (u v : ArchiveCochain n) :
    cochainPairing n (zeroMode n u) v = cochainPairing n u (zeroMode n v) := by
  unfold cochainPairing
  rw [Finset.sum_comm, Finset.sum_comm (s := Finset.univ) (t := Finset.univ)
    (f := fun x s => u (x, s) * zeroMode n v (x,s))]
  refine Finset.sum_congr rfl fun s _ => ?_
  simp only [zeroMode_apply, ← Finset.mul_sum, ← Finset.sum_mul]
  ring

theorem zeroMode_fix_iff (n : ℕ) (u : ArchiveCochain n) :
    zeroMode n u = u ↔ hodgeCarDiracₗ n u = 0 := by
  change _ ↔ hodgeCarDirac n u = 0
  rw [hodgeCarDirac_eq_zero_iff_section]
  constructor
  · intro h
    rw [← h]
    rfl
  intro h
  rw [h, zeroMode_section]

theorem zeroMode_idem (n : ℕ) : zeroMode n * zeroMode n = zeroMode n := by
  apply LinearMap.ext
  intro u
  exact zeroMode_section n (fun s => zeroMode n u (0,s))

theorem dirac_zeroMode (n : ℕ) : hodgeCarDiracₗ n * zeroMode n = 0 := by
  apply LinearMap.ext
  intro u
  exact (zeroMode_fix_iff n _).mp (LinearMap.congr_fun (zeroMode_idem n) u)

theorem zeroMode_dirac (n : ℕ) : zeroMode n * hodgeCarDiracₗ n = 0 := by
  apply LinearMap.ext
  intro u
  apply (cochainPairing_self_eq_zero_iff n _).mp
  change cochainPairing n (zeroMode n (hodgeCarDirac n u)) (zeroMode n (hodgeCarDirac n u)) = 0
  rw [zeroMode_symmetric, hodgeCarDirac_self_adjoint]
  have h (w : ArchiveCochain n) : hodgeCarDirac n (zeroMode n w) = 0 :=
    LinearMap.congr_fun (dirac_zeroMode n) w
  rw [h, cochainPairing_zero_right]

theorem zeroMode_range (n : ℕ) :
    LinearMap.range (zeroMode n) = LinearMap.ker (hodgeCarDiracₗ n) := by
  ext u
  rw [LinearMap.mem_ker, ← zeroMode_fix_iff]
  exact ⟨by rintro ⟨v,rfl⟩; exact LinearMap.congr_fun (zeroMode_idem n) v,
    fun h => ⟨u,h⟩⟩

theorem archive_canonical_zero_mode_projector_owner (n : ℕ) :
    zeroMode n * zeroMode n = zeroMode n ∧
    hodgeCarDiracₗ n * zeroMode n = 0 ∧ zeroMode n * hodgeCarDiracₗ n = 0 ∧
    Module.finrank ℝ (LinearMap.range (zeroMode n)) = 16 := by
  refine ⟨zeroMode_idem n, dirac_zeroMode n, zeroMode_dirac n, ?_⟩
  rw [zeroMode_range, hodgeCarDirac_kernel_finrank]

end

end D0.Geometry
