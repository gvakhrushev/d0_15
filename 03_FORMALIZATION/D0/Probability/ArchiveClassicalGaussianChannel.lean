import D0.Detector.WeakCouplingClassicalization
import D0.Probability.EntropyCouplingKernel

/-!
Existence of a Gaussian coupling and a noise bound give two separate facts.
A pointwise detector representation through a chosen posterior requires the
readout to agree on every fibre, including at any chosen exceptional inputs.
Almost-everywhere uniqueness alone does not choose those values.
-/

namespace D0

variable {n : ℕ} {State : Type}

theorem archive_macro_channel_classical_gaussian
    (hD0 : HSTAdmissibleArchive n) (hHST : ExternalHSTTheorem n)
    (d : WeakCouplingReadout)
    (threshold : d.eta * d.rawNonclassicalityBound ≤ d.detectorNoise * Real.sqrt d.modeCount) :
    ExistsEntropySelectedArchiveKernel n ∧ WeakCouplingClassicalization d :=
  ⟨entropy_kernel_exists_if_HST hD0 hHST, nonclassical_signature_below_noise d threshold⟩

def FactorsThroughArchiveReadout (q : ArchivePosterior n) (input : State → ArchivePoint)
    (d : State → WeakCouplingReadout) : Prop :=
  ∃ read : (ArchiveAtom n → ℝ) → ℝ,
    QuantumSignatureBound ∘ d = read ∘ (q ∘ input)

theorem weak_coupling_readout_factors_through_archive_channel
    (q : ArchivePosterior n) (input : State → ArchivePoint) (d : State → WeakCouplingReadout) :
    FactorsThroughArchiveReadout q input d ↔
      ∀ ⦃s t⦄, q (input s) = q (input t) → QuantumSignatureBound (d s) = QuantumSignatureBound (d t) :=
  (Function.factorsThrough_iff (f := q ∘ input) (QuantumSignatureBound ∘ d)).symm

/-- Two signatures below a common noise level can differ for identical inputs. -/
theorem noise_bound_does_not_force_factorization (q : ArchivePosterior n) :
    ∃ d : Bool → WeakCouplingReadout, (∀ b, WeakCouplingClassicalization (d b)) ∧
      ¬FactorsThroughArchiveReadout q (fun _ => 0) d := by
  let d : Bool → WeakCouplingReadout := fun b =>
    ⟨1, if b then 1 else 0, 1, 4, by norm_num, by split <;> norm_num, by norm_num, by decide⟩
  refine ⟨d, ?_, ?_⟩
  · intro b
    cases b <;> norm_num [d, WeakCouplingClassicalization, QuantumSignatureBound,
      show Real.sqrt 4 = 2 by norm_num]
  · intro h
    have hc := (weak_coupling_readout_factors_through_archive_channel _ _ _).mp h
      (s := false) (t := true) rfl
    norm_num [d, QuantumSignatureBound, show Real.sqrt 4 = 2 by norm_num] at hc

end D0
