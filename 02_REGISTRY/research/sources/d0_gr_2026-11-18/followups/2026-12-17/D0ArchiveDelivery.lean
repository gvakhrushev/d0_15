import Mathlib.Algebra.Module.Submodule.Range
import Mathlib.Analysis.Normed.Group.Basic

/-!
Delivery to a fixed archive. P need only preserve the indicated subspaces.
Disjointness of the delivery inputs and archive suffices for the final step.
No isometry assumption is made outside the range of P.
-/

namespace D0ArchiveDelivery

variable {𝕜 E : Type*} [Ring 𝕜] [NormedAddCommGroup E] [Module 𝕜 E]

def Q (P : E →ₗ[𝕜] E) : E →ₗ[𝕜] E := LinearMap.id - P

variable {P U : E →ₗ[𝕜] E} {H T : Submodule 𝕜 E}

/-- The complementary component of a fixed archive vector would itself
be a fixed point of the compressed transfer. -/
theorem archive_retained (hP : ∀ x, P (P x) = P x)
    (hH : ∀ x ∈ H, U x = x) (hpH : ∀ x ∈ H, P x ∈ H)
    (hQ : ∀ y ∈ LinearMap.range (Q P), Q P (U (Q P y)) = y → y = 0) :
    H ≤ LinearMap.range P := by
  intro x hx
  have hxQ : Q P x ∈ H := H.sub_mem hx (hpH x hx)
  have hQQ : Q P (Q P x) = Q P x := by
    change (x - P x) - P (x - P x) = x - P x
    rw [map_sub, hP x, sub_self, sub_zero]
  have hz : Q P x = 0 := by
    apply hQ (Q P x) ⟨x, rfl⟩
    rw [hQQ, hH _ hxQ, hQQ]
  change x - P x = 0 at hz
  exact ⟨x, (sub_eq_zero.mp hz).symm⟩

/-- A retained input with output in the archive is already that output. -/
theorem retained_preimage (hH : ∀ x ∈ H, U x = x)
    (hinc : H ≤ LinearMap.range P)
    (hiso : ∀ x ∈ LinearMap.range P, ‖U x‖ = ‖x‖)
    {x : E} (hx : x ∈ LinearMap.range P) (hu : U x ∈ H) :
    x ∈ H := by
  have hn := hiso (x - U x) ((LinearMap.range P).sub_mem hx (hinc hu))
  rw [map_sub, hH _ hu, sub_self, norm_zero] at hn
  have he : x = U x := sub_eq_zero.mp (norm_eq_zero.mp hn.symm)
  rw [he]
  exact hu

/-- All disjoint input directions delivered to the archive are excluded
from the retained cut if that cut preserves the delivery subspace. -/
theorem delivery_excluded (hP : ∀ x, P (P x) = P x)
    (hH : ∀ x ∈ H, U x = x) (hpH : ∀ x ∈ H, P x ∈ H)
    (hQ : ∀ y ∈ LinearMap.range (Q P), Q P (U (Q P y)) = y → y = 0)
    (hiso : ∀ x ∈ LinearMap.range P, ‖U x‖ = ‖x‖)
    (hpT : ∀ x ∈ T, P x ∈ T) (hTH : Disjoint T H) (huT : ∀ x ∈ T, U x ∈ H) :
    T ≤ LinearMap.range (Q P) := by
  have hinc := archive_retained hP hH hpH hQ
  intro x hx
  have ht := hpT x hx
  have hh := retained_preimage hH hinc hiso (x := P x) ⟨x, rfl⟩ (huT _ ht)
  have hz := Submodule.disjoint_def.mp hTH (P x) ht hh
  refine ⟨x, ?_⟩
  change x - P x = x
  rw [hz, sub_zero]

end D0ArchiveDelivery
