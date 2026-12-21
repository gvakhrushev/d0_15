import D0.Claims.Signature31Split
import D0.Cosmology.CLightconePercolationOwner
import D0.Matter.NeutrinoPhasonWaves

/-!
# Book 08. What survives the first observation?

The counts refer to the rational adjacency matrix. A same-zone difference
is invisible to adjacency but has positive graph energy. Any subsequent
deterministic processing of adjacency alone inherits this loss. Physical
maps for light, heat and gravity require separate arguments.
-/

namespace D0.Cosmology.DarkArchiveTransfer

open D0.Claims D0.Matter D0.Spectral.DarkArchiveStructure Matrix
noncomputable section

def activeRank := Adj31.rank
def archiveNullity := Module.finrank ℚ (LinearMap.ker Adj31.mulVecLin)

theorem archive_transport_split_eq_three_thirty :
    activeRank = 3 ∧ archiveNullity = 30 := by
  have h : Adj31.rank + archiveNullity = 33 := by
    simpa [Matrix.rank, archiveNullity] using Adj31.mulVecLin.finrank_range_add_finrank_ker
  rw [adj31_rank_eq_three] at h
  exact ⟨adj31_rank_eq_three, by omega⟩

def gammaRatio : ℚ := (archiveNullity : ℚ) / activeRank
def visibleShare : ℚ := (activeRank : ℚ) / (activeRank + archiveNullity : ℚ)
def darkShare : ℚ := (archiveNullity : ℚ) / (activeRank + archiveNullity : ℚ)

theorem dark_ratio_transfer_owner :
    gammaRatio = 10 ∧ visibleShare = 1 / 11 ∧ darkShare = 10 / 11 ∧
    visibleShare + darkShare = 1 := by
  obtain ⟨hr, hk⟩ := archive_transport_split_eq_three_thirty
  norm_num [gammaRatio, visibleShare, darkShare, hr, hk]

def weightedShare (a b : ℚ) :=
  activeRank * a / (activeRank * a + archiveNullity * b)

theorem weighted_share (a b : ℚ) (ha : 0 < a) (hb : 0 < b) :
    (weightedShare a b ≤ visibleShare ↔ a ≤ b) ∧
    (weightedShare a b = visibleShare ↔ a = b) := by
  obtain ⟨hr, hk⟩ := archive_transport_split_eq_three_thirty
  rw [weightedShare, dark_ratio_transfer_owner.2.1, hr, hk]
  push_cast
  rw [div_le_div_iff₀ (by positivity) (by norm_num),
    div_eq_div_iff (by positivity) (by norm_num)]
  constructor <;> constructor <;> intro <;> linarith

/-- The two graph files number the parts identically. -/
private theorem adj_common (i j : Fin 33) :
    Adj i j = Adj31 i j ∧ Adj31 i j = adj i j := by
  have h : lbl i = lbl j ↔ zone31 i = zone31 j := by
    rw [← Fin.val_inj]
    have eq_val (k : Fin 33) : (zone31 k).val = lbl k := by
      unfold zone31 lbl
      split_ifs <;> rfl
    rw [eq_val, eq_val]
  have hn : zone31 i ≠ zone31 j → i ≠ j := fun ne eq => ne (congrArg _ eq)
  change _ ∧ _ = if zone31 j = zone31 i then (0 : ℚ) else 1
  simp only [Adj, Adj31, of_apply, ne_eq, h, eq_comm (a := zone31 j) (b := zone31 i)]
  by_cases hz : zone31 i = zone31 j
  · simp [hz]
  · simp [hz, hn hz]

theorem in_archive_iff (v : SceneProfile) :
    inArchive v ↔ Adj31 *ᵥ v = 0 := by
  rw [funext_iff]
  simp only [inArchive, mulVec, dotProduct, fun i j => (adj_common i j).2, Pi.zero_apply]

private theorem positive_degree (i : Fin 33) : 0 < deg i := by
  have edge : ∃ j, lbl i ≠ lbl j := by
    by_cases h : lbl i = 0
    · exact ⟨9, by rw [h]; decide⟩
    · exact ⟨0, h⟩
  obtain ⟨j, hj⟩ := edge
  refine Finset.sum_pos' (fun k _ => ?_) ⟨j, Finset.mem_univ j, ?_⟩
  · unfold Adj
    split <;> norm_num
  · have hij : i ≠ j := fun e => hj (congrArg lbl e)
    simp [Adj, hij, hj]

def graphEnergy (v : SceneProfile) : ℚ := v ⬝ᵥ (Lap *ᵥ v)

theorem archive_energy_positive (v : SceneProfile) (h : inArchive v) (nv : v ≠ 0) :
    0 < graphEnergy v := by
  have lap (i : Fin 33) : (Lap *ᵥ v) i = deg i * v i := by
    have entry (j : Fin 33) : Lap i j = (if i = j then deg i else 0) - adj i j := by
      by_cases e : i = j
      · subst j
        simp [Lap, adj]
      · simp [Lap, e, (adj_common i j).1, (adj_common i j).2]
    simp only [mulVec, dotProduct, entry, sub_mul, Finset.sum_sub_distrib, h i, sub_zero]
    simp
  obtain ⟨i, hi⟩ := Function.ne_iff.mp nv
  change v i ≠ 0 at hi
  simp only [graphEnergy, dotProduct, lap, mul_left_comm (v _) (deg _)]
  exact Finset.sum_pos'
    (fun j _ => mul_nonneg (positive_degree j).le (mul_self_nonneg _))
    ⟨i, Finset.mem_univ i, mul_pos (positive_degree i) (mul_self_pos.mpr hi)⟩

theorem archive_invisible_positive_energy (c v : SceneProfile)
    (hc : ∀ i j, zone i = zone j → c i = c j) (h : inArchive v) (nv : v ≠ 0) :
    probeReading c v = 0 ∧ 0 < graphEnergy v :=
  ⟨(archive_invisible_iff c).mpr hc v h, archive_energy_positive v h nv⟩

/-- Any chain fed only by adjacency gives the same answer on zero and
a same-zone difference. No such chain recovers the energy. -/
theorem adjacency_loses_energy :
    ¬ ∃ f : SceneProfile → ℚ, ∀ v, f (Adj31 *ᵥ v) = graphEnergy v := by
  rintro ⟨f, hf⟩
  obtain ⟨v, h, one⟩ := site_probe_sees_archive
  have nv : v ≠ 0 := by
    intro he
    simp [he, probeReading] at one
  have e := archive_energy_positive v h nv
  rw [← hf, (in_archive_iff v).mp h, ← mulVec_zero Adj31, hf] at e
  simp [graphEnergy] at e

variable {W : Type} [AddCommGroup W] [Module ℚ W]

/-- With linear side readings, even a nonlinear decoder for this one
scalar exists exactly when the joint observation determines the state. -/
theorem archive_energy_recoverable_iff (B : SceneProfile →ₗ[ℚ] W) :
    (∃ f : SceneProfile × W → ℚ, ∀ v, f (Adj31 *ᵥ v, B v) = graphEnergy v) ↔
    ∀ v, inArchive v → B v = 0 → v = 0 := by
  constructor
  · rintro ⟨f, hf⟩ v h hb
    by_contra nv
    have e := archive_energy_positive v h nv
    have hz := hf 0
    rw [mulVec_zero, map_zero] at hz
    rw [← hf, (in_archive_iff v).mp h, hb, hz] at e
    simp [graphEnergy] at e
  · intro sep
    let C := Adj31.mulVecLin.prod B
    have hi : Function.Injective C := by
      apply LinearMap.ker_eq_bot.mp
      refine LinearMap.ker_eq_bot'.mpr fun v hv => ?_
      exact sep v ((in_archive_iff v).mpr (congrArg Prod.fst hv)) (congrArg Prod.snd hv)
    exact ⟨graphEnergy ∘ Function.invFun C,
      fun v => congrArg graphEnergy (Function.leftInverse_invFun hi v)⟩

theorem archive_energy_lower_bound [FiniteDimensional ℚ W] (B : SceneProfile →ₗ[ℚ] W)
    (h : ∃ f : SceneProfile × W → ℚ, ∀ v, f (Adj31 *ᵥ v, B v) = graphEnergy v) :
    30 ≤ Module.finrank ℚ W := by
  let K := LinearMap.ker Adj31.mulVecLin
  have hi : Function.Injective (B.comp K.subtype) := by
    apply LinearMap.ker_eq_bot.mp
    refine LinearMap.ker_eq_bot'.mpr fun v hv => Subtype.ext ?_
    exact (archive_energy_recoverable_iff B).mp h v ((in_archive_iff _).mpr v.property) hv
  rw [← archive_transport_split_eq_three_thirty.2]
  exact LinearMap.finrank_le_finrank_of_injective hi

theorem archive_energy_attainable :
    ∃ (B : SceneProfile →ₗ[ℚ] (Fin 30 → ℚ)) (f : SceneProfile × (Fin 30 → ℚ) → ℚ),
      ∀ v, f (Adj31 *ᵥ v, B v) = graphEnergy v := by
  let K := LinearMap.ker Adj31.mulVecLin
  let E := (Module.finBasisOfFinrankEq ℚ K archive_transport_split_eq_three_thirty.2).equivFun
  obtain ⟨U, hU⟩ := K.exists_isCompl
  refine ⟨E.toLinearMap.comp (K.projectionOnto U hU), (archive_energy_recoverable_iff _).mpr ?_⟩
  intro v hv hb
  let w : K := ⟨v, (in_archive_iff v).mp hv⟩
  change E (K.projectionOnto U hU w) = 0 at hb
  rw [Submodule.projectionOnto_apply_left, map_eq_zero_iff E E.injective] at hb
  exact congrArg Subtype.val hb

end
end D0.Cosmology.DarkArchiveTransfer
