import D0.Matter.ChargedLeptonTransferCertificate

/- Negative control for one interpretation of Book 04 §04.8.
   The reference data are deliberately wider than the measurement uncertainty.
   They are external inequalities, not D0 axioms. The actual coefficient table
   and the exponent row are imported from the unmodified project. -/

namespace D0Audit.Lepton
open D0.Matter

noncomputable def predictedMu (A : ℝ) :=
  (concreteChargedLeptonTransferTable.muonRatio : ℝ) *
    A ^ (concreteChargedLeptonTransferTable.muonExponent : ℝ)

noncomputable def predictedTau (A : ℝ) :=
  (concreteChargedLeptonTransferTable.tauRatio : ℝ) *
    A ^ (concreteChargedLeptonTransferTable.tauExponent : ℝ)

theorem no_common_scale (A : ℝ) (hA : 0 ≤ A) :
    ¬ (predictedMu A ≤ 230 ∧ 3100 ≤ predictedTau A) := by
  rintro ⟨hm, ht⟩
  obtain ⟨_, pm, pt⟩ := charged_lepton_transfer_exponents_closed
  unfold predictedMu at hm
  unfold predictedTau at ht
  rw [charged_lepton_transfer_muon_ratio_closed, pm] at hm
  rw [charged_lepton_transfer_tau_ratio_closed, pt] at ht
  norm_num at hm ht
  have hu : A ^ ((1 : ℝ) / 4) ≤ 60 := by linarith only [hm]
  have hl : 300 ≤ A ^ ((1 : ℝ) / 3) := by linarith only [ht]
  have u := pow_le_pow_left₀ (Real.rpow_nonneg hA _) hu 4
  have l := pow_le_pow_left₀ (by norm_num : (0:ℝ) ≤ 300) hl 3
  rw [← Real.rpow_mul_natCast hA] at u
  rw [← Real.rpow_mul_natCast hA] at l
  norm_num at u l
  linarith only [u,l]

theorem incompatible_with_box (mu tau : ℝ) (m : mu ≤ 230) (t : 3100 ≤ tau) :
    ¬ ∃ A : ℝ, 0 ≤ A ∧ predictedMu A = mu ∧ predictedTau A = tau := by
  rintro ⟨A, pos, rfl, rfl⟩
  exact no_common_scale A pos ⟨m,t⟩

#print axioms no_common_scale
#print axioms incompatible_with_box
end D0Audit.Lepton
