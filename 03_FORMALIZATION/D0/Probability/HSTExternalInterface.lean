import D0.Probability.SubgaussianArchive
import Mathlib.MeasureTheory.Constructions.Pi
import Mathlib.Probability.Distributions.Gaussian.Real

/-!
# Fixed archive law and a Gaussian reference

The stage measure here is always the same eight-point cross. The physical
projection from a refining record is a separate question. For the exact
convex order argument see Book 06 §06.26. For the external implication see
Hua, Song and Tudose, arXiv:2605.10908v2, Proposition 3.3. We absorb the atom
weights into the posterior, so its coordinates sum to one.
-/

namespace D0

open MeasureTheory
noncomputable section

abbrev ArchiveAtom (n : ℕ) := Fin (archiveStageMeasure n).atomCount
abbrev ArchivePosterior (n : ℕ) := ArchivePoint → ArchiveAtom n → ℝ

def archiveGaussian : Measure ArchivePoint :=
  Measure.pi fun _ => ProbabilityTheory.gaussianReal 0 1

def archiveAtomPoint (n : ℕ) (i : ArchiveAtom n) : ArchivePoint :=
  fun k => (archiveStageMeasure n).point i k

/-- Domination by a *contracted* standard Gaussian for every integrable convex test. -/
def ArchiveConvexDomination (n : ℕ) : Prop :=
  ∃ c : ℝ, 0 < c ∧ c < 1 ∧ ∀ f : ArchivePoint → ℝ, ConvexOn ℝ Set.univ f →
    Integrable (fun y => f (c • y)) archiveGaussian →
    ∑ i : ArchiveAtom n, ((archiveStageMeasure n).weight i : ℝ) * f (archiveAtomPoint n i)
      ≤ ∫ y, f (c • y) ∂archiveGaussian

structure HSTAdmissibleArchive (n : ℕ) : Prop where
  centered : CenteredFiniteArchiveMeasure (archiveStageMeasure n)
  convexDominationSlack : ArchiveConvexDomination n

theorem hst_admissible_from_certificates (n : ℕ) (hDom : ArchiveConvexDomination n) :
    HSTAdmissibleArchive n :=
  ⟨archiveStageMeasure_centered n, hDom⟩

/-- Posterior probabilities qᵢ(y) = P(X = xᵢ | Y = y), with E[Y | X] = X. -/
structure ArchiveMartingale {n : ℕ} (q : ArchivePosterior n) : Prop where
  nonneg : ∀ᵐ y ∂archiveGaussian, ∀ i, 0 ≤ q y i
  normalized : ∀ᵐ y ∂archiveGaussian, ∑ i, q y i = 1
  mass_integrable : ∀ i, Integrable (fun y => q y i) archiveGaussian
  moment_integrable : ∀ i k, Integrable (fun y => y k * q y i) archiveGaussian
  mass : ∀ i, ∫ y, q y i ∂archiveGaussian = ((archiveStageMeasure n).weight i : ℝ)
  moment : ∀ i k, ∫ y, y k * q y i ∂archiveGaussian =
    ((archiveStageMeasure n).weight i : ℝ) * archiveAtomPoint n i k

structure EntropySoftmaxKernelData (n : ℕ) where
  q : ArchivePosterior n
  feasible : ArchiveMartingale q
  positive : ∀ᵐ y ∂archiveGaussian, ∀ i, 0 < q y i
  log_affine : ∃ (u : ArchiveAtom n → ℝ) (v : ArchiveAtom n → ArchivePoint)
    (z : ArchivePoint → ℝ), ∀ᵐ y ∂archiveGaussian,
      ∀ i, Real.log (q y i) = u i + ∑ k, v i k * y k - z y

def ExistsEntropySelectedArchiveKernel (n : ℕ) : Prop :=
  Nonempty (EntropySoftmaxKernelData n)

def hstExternalSource : String :=
  "Hua, Song and Tudose, arXiv:2605.10908v2, Proposition 3.3"

/-- External input, not an axiom. Its application still requires the actual domination. -/
def ExternalHSTTheorem (n : ℕ) : Prop :=
  HSTAdmissibleArchive n → ExistsEntropySelectedArchiveKernel n

theorem entropy_kernel_exists_if_HST {n : ℕ}
    (hD0 : HSTAdmissibleArchive n) (hHST : ExternalHSTTheorem n) :
    ExistsEntropySelectedArchiveKernel n := hHST hD0

end
end D0
