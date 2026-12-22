import D0.Core.Delta
import D0.Claims.InvariantGenerationBridge

/-!
# D0-BARYON-ASYMMETRY-DELTA0-001

Fix the oriented cycle of three parts and an additive response. The total
detects the sum of the weights. It determines neither the individual
weights nor an observed baryon-to-photon ratio.
-/

namespace D0.Matter

open D0

abbrev Zone := Fin 3

def baryonInterfaces : Finset (Zone × Zone) := {(0, 1), (1, 2), (2, 0)}

theorem baryon_interface_count_three : baryonInterfaces.card = 3 := by decide

/-- Attach the weight at the origin of each edge. -/
noncomputable def seamSum (w : Zone → ℝ) : ℝ :=
  ∑ e ∈ baryonInterfaces, w e.1 * delta0

noncomputable def baryonCPCoordinate : ℝ := seamSum fun _ => 1

theorem seamSum_eq_three_delta0_iff (w : Zone → ℝ) :
    seamSum w = 3 * delta0 ↔ w 0 + w 1 + w 2 = 3 := by
  have hd : 0 < delta0 := by rw [delta_phi_cubed]; unfold phi; positivity
  have he : seamSum w = (w 0 + w 1 + w 2) * delta0 := by
    unfold seamSum baryonInterfaces
    rw [Finset.sum_insert (by decide), Finset.sum_insert (by decide), Finset.sum_singleton]
    dsimp
    ring
  rw [he, mul_left_inj' hd.ne']

theorem baryon_cp_eq_three_delta0 : baryonCPCoordinate = 3 * delta0 := by
  rw [baryonCPCoordinate, seamSum_eq_three_delta0_iff]
  norm_num

/-- Normalize the existing part sizes by their mean. No new labels are needed. -/
noncomputable def sizeWeight (i : Zone) : ℝ :=
  (D0.Claims.InvariantGenerationBridge.zoneSize i : ℝ) / 11

theorem unequal_weights_same_coordinate :
    sizeWeight 0 ≠ sizeWeight 2 ∧ seamSum sizeWeight = baryonCPCoordinate := by
  rw [baryon_cp_eq_three_delta0, seamSum_eq_three_delta0_iff]
  have hs : D0.Claims.InvariantGenerationBridge.zoneSize 2 = 13 := rfl
  simp only [sizeWeight, hs]
  norm_num [D0.Claims.InvariantGenerationBridge.zoneSize]

end D0.Matter
