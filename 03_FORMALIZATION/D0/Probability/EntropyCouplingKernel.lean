import D0.Probability.HSTExternalInterface

/-!
# Entropy at fixed masses and first moments

Two feasible posteriors integrate every atomwise affine score equally.
Apply the strict tangent inequality for x log x at a positive softmax.
The actual kernel is unique almost everywhere even though its logits admit
a common affine shift. No choice of gauge is needed for this conclusion.
-/

namespace D0
open MeasureTheory Filter
noncomputable section

variable {n : ℕ}

theorem archive_entropy_kernel_exists_if_HST
    (hD0 : HSTAdmissibleArchive n) (hHST : ExternalHSTTheorem n) :
    ExistsEntropySelectedArchiveKernel n := entropy_kernel_exists_if_HST hD0 hHST

def archiveEntropy {ι : Type} [Fintype ι] (p : ι → ℝ) : ℝ :=
  -∑ i, p i * Real.log (p i)

private theorem log_gap {x y : ℝ} (hx : 0 ≤ x) (hy : 0 < y) :
    0 ≤ y - x + x * (Real.log x - Real.log y) ∧
    (y - x + x * (Real.log x - Real.log y) = 0 → x = y) := by
  rcases hx.eq_or_lt with rfl | hpos
  · simp [hy.le, hy.ne', hy.ne]
  by_cases he : x = y
  · simp [he]
  have h := Real.log_lt_sub_one_of_pos (div_pos hy hpos)
    (mt (div_eq_one_iff_eq hpos.ne').mp (Ne.symm he))
  rw [Real.log_div hy.ne' hpos.ne'] at h
  have h' := mul_lt_mul_of_pos_left h hpos
  rw [mul_sub x (y / x), mul_div_cancel₀ _ hpos.ne', mul_one] at h'
  constructor
  · linarith
  · intro hzero
    exfalso
    linarith

private theorem entropy_tangent {ι : Type} [Fintype ι] (p q a : ι → ℝ) (z : ℝ)
    (hp : ∀ i, 0 ≤ p i) (hq : ∀ i, 0 < q i)
    (ps : ∑ i, p i = 1) (qs : ∑ i, q i = 1)
    (ha : ∀ i, Real.log (q i) = a i - z) :
    archiveEntropy p ≤ archiveEntropy q - ∑ i, a i * (p i - q i) ∧
    (archiveEntropy p = archiveEntropy q - ∑ i, a i * (p i - q i) → p = q) := by
  let gap := fun i => q i - p i + p i * (Real.log (p i) - Real.log (q i))
  have hnn : ∀ i ∈ Finset.univ, 0 ≤ gap i := fun i _ => (log_gap (hp i) (hq i)).1
  have he : ∑ i, gap i =
      archiveEntropy q - ∑ i, a i * (p i - q i) - archiveEntropy p := by
    have hsum : ∑ i, gap i = ∑ i, (q i * (1-z) - p i * (1-z) +
        p i * Real.log (p i) - q i * Real.log (q i) - a i * (p i - q i)) := by
      refine Finset.sum_congr rfl fun i _ => ?_
      dsimp [gap]
      rw [ha i]
      ring
    rw [hsum]
    simp only [archiveEntropy, Finset.sum_sub_distrib, Finset.sum_add_distrib,
      ← Finset.sum_mul, qs, ps]
    ring
  constructor
  · exact sub_nonneg.mp (he ▸ Finset.sum_nonneg hnn)
  · intro h
    have hz : ∑ i, gap i = 0 := by rw [he, ← h, sub_self]
    funext i
    exact (log_gap (hp i) (hq i)).2
      ((Finset.sum_eq_zero_iff_of_nonneg hnn).mp hz i (Finset.mem_univ i))

private def ZeroMean (f : ArchivePoint → ℝ) : Prop :=
  Integrable f archiveGaussian ∧ ∫ y, f y ∂archiveGaussian = 0

private theorem ZeroMean.sum {ι : Type} [Fintype ι] {f : ι → ArchivePoint → ℝ}
    (h : ∀ i, ZeroMean (f i)) : ZeroMean (fun y => ∑ i, f i y) := by
  have hi : ∀ i ∈ Finset.univ, Integrable (f i) archiveGaussian := fun i _ => (h i).1
  exact ⟨integrable_finsetSum _ hi, (integral_finsetSum _ hi).trans
    (Finset.sum_eq_zero fun i _ => (h i).2)⟩

private theorem affine_score_zero {p q : ArchivePosterior n}
    (hp : ArchiveMartingale p) (hq : ArchiveMartingale q)
    (u : ArchiveAtom n → ℝ) (v : ArchiveAtom n → ArchivePoint) :
    ZeroMean (fun y => ∑ i, (u i + ∑ k, v i k * y k) * (p y i - q y i)) := by
  apply ZeroMean.sum
  intro i
  have hu : ZeroMean (fun y => u i * (p y i - q y i)) := by
    refine ⟨((hp.mass_integrable i).sub (hq.mass_integrable i)).const_mul _, ?_⟩
    rw [integral_const_mul, integral_sub (hp.mass_integrable i) (hq.mass_integrable i),
        hp.mass, hq.mass, sub_self, mul_zero]
  have hv : ZeroMean (fun y => ∑ k, v i k * (y k * p y i - y k * q y i)) := by
    apply ZeroMean.sum
    intro k
    refine ⟨((hp.moment_integrable i k).sub (hq.moment_integrable i k)).const_mul _, ?_⟩
    rw [integral_const_mul, integral_sub (hp.moment_integrable i k) (hq.moment_integrable i k),
        hp.moment, hq.moment, sub_self, mul_zero]
  simp_rw [add_mul, Finset.sum_mul, mul_assoc, mul_sub ( _ : ℝ) (p _ i)]
  simp_rw [← mul_sub (u i)]
  exact ⟨hu.1.add hv.1, (integral_add hu.1 hv.1).trans (by rw [hu.2, hv.2, zero_add])⟩

/-- Equality in the entropy bound determines the posterior up to Gaussian null sets. -/
theorem archive_forgetting_channel_unique (Q : EntropySoftmaxKernelData n)
    {p : ArchivePosterior n} (hp : ArchiveMartingale p)
    (ip : Integrable (fun y => archiveEntropy (p y)) archiveGaussian)
    (iq : Integrable (fun y => archiveEntropy (Q.q y)) archiveGaussian) :
    (∫ y, archiveEntropy (p y) ∂archiveGaussian) ≤
      ∫ y, archiveEntropy (Q.q y) ∂archiveGaussian ∧
    ((∫ y, archiveEntropy (p y) ∂archiveGaussian) =
      ∫ y, archiveEntropy (Q.q y) ∂archiveGaussian → p =ᵐ[archiveGaussian] Q.q) := by
  obtain ⟨u, v, z, ha⟩ := Q.log_affine
  let a := fun (y : ArchivePoint) i => u i + ∑ k, v i k * y k
  let d := fun y => ∑ i, a y i * (p y i - Q.q y i)
  have hd : ZeroMean d := affine_score_zero hp Q.feasible u v
  have ht : ∀ᵐ y ∂archiveGaussian,
      archiveEntropy (p y) ≤ archiveEntropy (Q.q y) - d y ∧
      (archiveEntropy (p y) = archiveEntropy (Q.q y) - d y → p y = Q.q y) := by
    filter_upwards [hp.nonneg, Q.positive, hp.normalized, Q.feasible.normalized, ha]
      with y h1 h2 h3 h4 h5
    exact entropy_tangent _ _ (a y) (z y) h1 h2 h3 h4 h5
  have hle : (fun y => archiveEntropy (p y)) ≤ᵐ[archiveGaussian]
      (fun y => archiveEntropy (Q.q y) - d y) := ht.mono (fun _ h => h.1)
  have he : (∫ y, archiveEntropy (Q.q y) - d y ∂archiveGaussian) =
      ∫ y, archiveEntropy (Q.q y) ∂archiveGaussian := by
    rw [integral_sub iq hd.1, hd.2, sub_zero]
  refine ⟨(integral_mono_ae ip (iq.sub hd.1) hle).trans_eq he, fun h => ?_⟩
  filter_upwards [ht, (integral_eq_iff_of_ae_le ip (iq.sub hd.1) hle).mp
    (h.trans he.symm)] with y h1 h2
  exact h1.2 h2

end
end D0
