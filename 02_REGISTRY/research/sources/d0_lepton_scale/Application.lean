import LeptonScale

/-! Apply the archived obstruction to the actual Book 04 table. -/
namespace D0Audit.Lepton.Application
open D0.Matter
noncomputable section

def cm : ℝ := concreteChargedLeptonTransferTable.muonRatio
def ct : ℝ := concreteChargedLeptonTransferTable.tauRatio

theorem coefficients : 0 < cm ∧ 0 < ct := by
  norm_num [cm, ct, charged_lepton_transfer_muon_ratio_closed,
    charged_lepton_transfer_tau_ratio_closed]

/-- The ratio field includes the bridge factor exactly once. -/
def value (T : ChargedLeptonMassTransfer) (A : ℝ) (g : ChargedLeptonBranch) : ℝ :=
  (T.massRatio g : ℝ) * A ^ (T.exponent g : ℝ)

theorem row (T : ChargedLeptonMassTransfer) (A : ℝ) :
    value T A .electron = 1 ∧ value T A .muon = predictedMu A ∧
      value T A .tau = predictedTau A := by
  obtain ⟨r, p⟩ := charged_lepton_mass_transfer_forced T
  unfold value
  rw [r, p]
  refine ⟨?_, rfl, rfl⟩
  change (concreteChargedLeptonTransferTable.electronRatio : ℝ) *
    A ^ (concreteChargedLeptonTransferTable.electronExponent : ℝ) = 1
  rw [charged_lepton_transfer_electron_ratio_closed,
    charged_lepton_transfer_exponents_closed.1]
  simp

theorem no_direct_reading (T : ChargedLeptonMassTransfer) {m t : ℝ}
    (hm : m ≤ 230) (ht : 3100 ≤ t) :
    ¬ ∃ A : ℝ, 0 ≤ A ∧ value T A .muon = m ∧ value T A .tau = t := by
  rintro ⟨A, ha, mu, tau⟩
  obtain ⟨_, u, v⟩ := row T A
  exact incompatible_with_box m t hm ht ⟨A, ha, u.symm.trans mu, v.symm.trans tau⟩

/-- Both denominators are the same measured electron. No independence is needed. -/
theorem same_electron (T : ChargedLeptonMassTransfer) {e m t : ℝ}
    (he : 0 < e) (hm : m ≤ 230 * e) (ht : 3100 * e ≤ t) :
    ¬ ∃ A : ℝ, 0 ≤ A ∧ m = e * value T A .muon ∧ t = e * value T A .tau := by
  rintro ⟨A, ha, mu, tau⟩
  apply no_direct_reading T ((div_le_iff₀ he).mpr hm) ((le_div_iff₀ he).mpr ht)
  exact ⟨A, ha, ((div_eq_iff he.ne').mpr (mu.trans (mul_comm _ _))).symm,
    ((div_eq_iff he.ne').mpr (tau.trans (mul_comm _ _))).symm⟩

/-- Externally supplied SI mass intervals, in units of 10⁻³¹ kg. -/
theorem external_box (T : ChargedLeptonMassTransfer) {e m t : ℝ}
    (he : e ∈ Set.Icc (9.1093837111 : ℝ) 9.1093837167)
    (hm : m ∈ Set.Icc (1883.531585 : ℝ) 1883.531669)
    (ht : t ∈ Set.Icc (31673.3 : ℝ) 31677.5) :
    ¬ ∃ A : ℝ, 0 ≤ A ∧ m = e * value T A .muon ∧ t = e * value T A .tau := by
  exact same_electron T (by linarith only [he.1]) (by linarith only [hm.2, he.1])
    (by linarith only [ht.1, he.2])

theorem powers (A : ℝ) :
    predictedMu A = cm * A ^ ((↑(4 : ℕ) : ℝ)⁻¹) ∧
    predictedTau A = ct * A ^ ((↑(3 : ℕ) : ℝ)⁻¹) := by
  obtain ⟨_, p, q⟩ := charged_lepton_transfer_exponents_closed
  unfold predictedMu predictedTau cm ct
  rw [p, q]
  norm_num

def scaleMu (m : ℝ) := (m / cm) ^ 4
def scaleTau (t : ℝ) := (t / ct) ^ 3

theorem recover {A : ℝ} (ha : 0 ≤ A) :
    scaleMu (predictedMu A) = A ∧ scaleTau (predictedTau A) = A := by
  unfold scaleMu scaleTau
  rw [(powers A).1, (powers A).2, mul_div_cancel_left₀ _ coefficients.1.ne',
    mul_div_cancel_left₀ _ coefficients.2.ne']
  exact ⟨Real.rpow_inv_natCast_pow ha (by decide), Real.rpow_inv_natCast_pow ha (by decide)⟩

/-- A positive control for changing exactly the equality of the two scales. -/
theorem split_scales {m t : ℝ} (hm : 0 < m) (ht : 0 < t) :
    0 < scaleMu m ∧ 0 < scaleTau t ∧
    predictedMu (scaleMu m) = m ∧ predictedTau (scaleTau t) = t := by
  have u := div_pos hm coefficients.1
  have v := div_pos ht coefficients.2
  refine ⟨pow_pos u _, pow_pos v _, ?_, ?_⟩
  · rw [(powers _).1, scaleMu, Real.pow_rpow_inv_natCast u.le (by decide)]
    exact mul_div_cancel₀ _ coefficients.1.ne'
  · rw [(powers _).2, scaleTau, Real.pow_rpow_inv_natCast v.le (by decide)]
    exact mul_div_cancel₀ _ coefficients.2.ne'

theorem exact_criterion {m t : ℝ} (hm : 0 < m) (ht : 0 < t) :
    (∃ A : ℝ, 0 ≤ A ∧ predictedMu A = m ∧ predictedTau A = t) ↔
      scaleMu m = scaleTau t := by
  constructor
  · rintro ⟨A, ha, rfl, rfl⟩
    exact (recover ha).1.trans (recover ha).2.symm
  · intro h
    obtain ⟨pos, _, mu, tau⟩ := split_scales hm ht
    exact ⟨scaleMu m, pos.le, mu, by rw [h, tau]⟩

theorem disjoint_bounds {m t : ℝ} (hm : 0 < m) (hm' : m ≤ 230) (ht : 3100 ≤ t) :
    scaleMu m ≤ 60^4 ∧ (60 : ℝ)^4 < 300^3 ∧ 300^3 ≤ scaleTau t := by
  have u : m / cm ≤ 60 := by
    apply (div_le_iff₀ coefficients.1).mpr
    apply hm'.trans
    norm_num [cm, charged_lepton_transfer_muon_ratio_closed]
  have v : 300 ≤ t / ct := by
    apply (le_div_iff₀ coefficients.2).mpr
    apply le_trans _ ht
    norm_num [ct, charged_lepton_transfer_tau_ratio_closed]
  exact ⟨pow_le_pow_left₀ (div_pos hm coefficients.1).le u 4, by norm_num,
    pow_le_pow_left₀ (by norm_num : (0:ℝ) ≤ 300) v 3⟩

end
end D0Audit.Lepton.Application
