import D0.Spectral.AlphaPresentCoreMaximalityNoGo
import D0.Cosmology.CMBCanonicalSmoothingMaximalityNoGo
import D0.Cosmology.PhasonMagnitudeMaximalityNoGo
import D0.Matter.CKMOverlapUnderdeterminationNoGo
import D0.Matter.HiggsCondensationPresentCoreMaximalityNoGo
import D0.Geometry.ToralSeedMarkovMaximalityNoGo
import D0.Matter.LeptonFiniteGreenResolventOwner

/-! The seven checks of D0-FINAL-CORE-COMPLETION-001 retain their original
domains. The polynomial identities for two labelled shifts give no count
of toral partitions. The lepton example gives an invertible map of order
dividing twelve. No conjunct quantifies over all physical completions. -/

namespace D0.Verification.PresentCoreMaximality

theorem present_core_maximality_classified :
    (∀ a : ℕ, a ≤ 2 →
        Summable (fun N : ℕ => (D0.Spectral.AlphaPresentCoreMaximalityNoGo.rate a) ^ N))
        ∧ D0.Spectral.AlphaPresentCoreMaximalityNoGo.rate 3 = 1
        ∧ D0.Spectral.AlphaProfiniteSpectralTower.mu2 ≠ 0
      ∧ (D0.Cosmology.CMBNsSmoothingUndeterminedNoGo.tilt 1 12 10 8 2
            ≠ D0.Cosmology.CMBNsSmoothingUndeterminedNoGo.tilt 2 12 10 8 2)
      ∧ D0.Cosmology.PhasonMagnitudeMaximalityNoGo.w1 1
            ≠ D0.Cosmology.PhasonMagnitudeMaximalityNoGo.w2 1
      ∧ (D0.Matter.CKMOverlapUnderdeterminationNoGo.VmixA 0 1) ^ 2
            ≠ (D0.Matter.CKMOverlapUnderdeterminationNoGo.VmixB 0 1) ^ 2
      ∧ (¬ Commute D0.Matter.HiggsReturnQuotientAction.T
            D0.Matter.HiggsCondensationPresentCoreMaximalityNoGo.Qnc)
      ∧ (D0.Geometry.ToralSeedMarkovMaximalityNoGo.Mphi ^ 2
            = D0.Geometry.ToralSeedMarkovMaximalityNoGo.Mphi + 1
          ∧ D0.Geometry.ToralSeedMarkovMaximalityNoGo.A3 ^ 3
            = D0.Geometry.ToralSeedMarkovMaximalityNoGo.A3 ^ 2 + D0.Geometry.ToralSeedMarkovMaximalityNoGo.A3)
      ∧ (D0.Matter.LeptonFiniteGreenResolventOwner.Ueff ^ 12 = 1
          ∧ IsUnit D0.Matter.LeptonFiniteGreenResolventOwner.Ueff) := by
  refine ⟨?_, ?_, ?_, ?_, ?_, ?_, ?_, ?_, ?_⟩
  · exact D0.Spectral.AlphaPresentCoreMaximalityNoGo.alpha_present_core_maximality_nogo.1
  · exact D0.Spectral.AlphaPresentCoreMaximalityNoGo.alpha_present_core_maximality_nogo.2.1
  · exact D0.Spectral.AlphaPresentCoreMaximalityNoGo.alpha_present_core_maximality_nogo.2.2
  · exact D0.Cosmology.CMBCanonicalSmoothingMaximalityNoGo.cmb_canonical_smoothing_maximality_nogo.2
  · exact D0.Cosmology.PhasonMagnitudeMaximalityNoGo.maps_differ
  · exact D0.Matter.CKMOverlapUnderdeterminationNoGo.overlap_invariants_differ
  · exact D0.Matter.HiggsCondensationPresentCoreMaximalityNoGo.Qnc_not_commute
  · exact ⟨D0.Geometry.ToralSeedMarkovMaximalityNoGo.Mphi_golden,
          D0.Geometry.ToralSeedMarkovMaximalityNoGo.A3_golden⟩
  · exact ⟨D0.Matter.LeptonFiniteGreenResolventOwner.cover_order_twelve,
          D0.Matter.LeptonFiniteGreenResolventOwner.cover_invertible⟩

end D0.Verification.PresentCoreMaximality
