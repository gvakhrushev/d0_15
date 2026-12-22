import D0.Delta
import D0.Spectral.DarkArchiveStructure
import Mathlib.Algebra.Order.Round
import Mathlib.Analysis.SpecialFunctions.Log.Basic

/-!
# D0-ICECUBE-001. Two conditions on a proposed phason interpretation

Book 04 asks which linear probes miss the adjacency kernel. The answer is an
exact condition on the probe. Assigning a physical charge operator is extra.
Book 08 uses a proposed attenuation function of two proxies. Its range can
be checked without assuming a detector response or a propagation mechanism.
-/

namespace D0.Matter

open D0.Spectral.DarkArchiveStructure
noncomputable section

abbrev SceneProfile := Fin 33 → ℚ

def inArchive (v : SceneProfile) : Prop :=
  ∀ i, ∑ j, adj i j * v j = 0

def probeReading (c v : SceneProfile) : ℚ := ∑ i, c i * v i

def siteDifference (i j : Fin 33) : SceneProfile :=
  fun k => (if i = k then 1 else 0) - (if j = k then 1 else 0)

theorem reading_difference (c : SceneProfile) (i j : Fin 33) :
    probeReading c (siteDifference i j) = c i - c j := by
  simp [probeReading, siteDifference, mul_sub, Finset.sum_sub_distrib]

theorem difference_in_archive (i j : Fin 33) (h : zone i = zone j) :
    inArchive (siteDifference i j) := by
  intro u
  change probeReading (adj u) (siteDifference i j) = 0
  rw [reading_difference]
  simp [adj, h]

/-- A linear probe annihilates all archive modes exactly when each part
has a single coefficient. The converse uses one two-site test at a time. -/
theorem archive_invisible_iff (c : SceneProfile) :
    (∀ v, inArchive v → probeReading c v = 0) ↔
    ∀ i j, zone i = zone j → c i = c j := by
  constructor
  · intro h i j hij
    have zero := h _ (difference_in_archive i j hij)
    rwa [reading_difference, sub_eq_zero] at zero
  · intro fixed v hv
    have balance := (kernel_iff_balanced v).mp hv
    unfold probeReading
    rw [← Finset.sum_fiberwise Finset.univ zone]
    apply Finset.sum_eq_zero
    intro z _
    by_cases existsSite : ∃ i, zone i = z
    · obtain ⟨i, hi⟩ := existsSite
      calc
        _ = c i * zoneSum v z := by
          rw [zoneSum, Finset.mul_sum]
          exact Finset.sum_congr rfl fun j hj => by
            rw [fixed j i ((Finset.mem_filter.mp hj).2.trans hi.symm)]
        _ = 0 := by rw [balance, mul_zero]
    · apply Finset.sum_eq_zero
      intro i hi
      exact (existsSite ⟨i, (Finset.mem_filter.mp hi).2⟩).elim

/-- Without the uniformity condition a single-site reading can be nonzero. -/
theorem site_probe_sees_archive :
    ∃ v : SceneProfile, inArchive v ∧
      probeReading (fun i => if i = 0 then 1 else 0) v = 1 := by
  refine ⟨siteDifference 0 1, difference_in_archive _ _ (by decide), ?_⟩
  rw [reading_difference]
  norm_num

/-- The separate birefringence proposal plays no role in the damping law. -/
def delta0OverFourPhasonBirefringenceSeed : ℝ := delta0 / 4

theorem birefringence_seed_value :
    delta0OverFourPhasonBirefringenceSeed = 1 / (8 * phi^3) := by
  rw [delta0OverFourPhasonBirefringenceSeed, delta_phi_form]
  ring_nf

/-- The chosen periodic gap factor. Only the distance to an integer matters. -/
def phasonGapFactor (x : ℝ) : ℝ :=
  let u := x / phi^2
  1 / (1 + 100 * |u - round u|)

theorem phason_gap_bounds (x : ℝ) : 1/51 ≤ phasonGapFactor x ∧ phasonGapFactor x ≤ 1 := by
  let u := x / phi^2
  have h : 0 < 1 + 100 * |u - round u| := by positivity
  change 1/51 ≤ 1 / (1 + 100 * |u - round u|) ∧ 1 / (1 + 100 * |u - round u|) ≤ 1
  constructor
  · apply (le_div_iff₀ h).mpr
    linarith [abs_sub_round u]
  · apply (div_le_iff₀ h).mpr
    linarith [abs_nonneg (u - round u)]

def phasonRate (x z : ℝ) : ℝ := delta0^2 * Real.log (1 + z) * phasonGapFactor x

def phasonDamping (x z : ℝ) : ℝ := Real.exp (-phasonRate x z)

theorem damping_bounds (x z : ℝ) (hz : 0 ≤ z) :
    0 < phasonDamping x z ∧ phasonDamping x z ≤ 1 := by
  have rate : 0 ≤ phasonRate x z :=
    mul_nonneg (mul_nonneg (sq_nonneg _) (Real.log_nonneg (by linarith)))
      (le_trans (by norm_num) (phason_gap_bounds x).1)
  exact ⟨Real.exp_pos _, Real.exp_le_one_iff.mpr (neg_nonpos.mpr rate)⟩

theorem damping_at_zero (x : ℝ) : phasonDamping x 0 = 1 := by
  simp [phasonDamping, phasonRate]

theorem damping_strict (x z : ℝ) (hz : 0 < z) : phasonDamping x z < 1 := by
  have hd : 0 < delta0 := by rw [delta_phi_cubed]; unfold phi; positivity
  have gap : 0 < phasonGapFactor x := lt_of_lt_of_le (by norm_num) (phason_gap_bounds x).1
  have rate : 0 < phasonRate x z :=
    mul_pos (mul_pos (sq_pos_of_pos hd) (Real.log_pos (by linarith))) gap
  exact Real.exp_lt_one_iff.mpr (neg_neg_of_pos rate)

end
end D0.Matter
