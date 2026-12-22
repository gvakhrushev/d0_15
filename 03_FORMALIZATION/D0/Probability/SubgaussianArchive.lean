import D0.Probability.FiniteArchiveMeasure
import Mathlib.Analysis.Convex.SpecificFunctions.Basic
import Mathlib.Analysis.SpecialFunctions.Trigonometric.Series

open scoped BigOperators

namespace D0

def archiveMean (mu : FiniteArchiveMeasure) (k : Fin 4) : Rat :=
  Finset.univ.sum (fun i : Fin mu.atomCount => mu.weight i * mu.point i k)

def CenteredFiniteArchiveMeasure (mu : FiniteArchiveMeasure) : Prop :=
  forall k : Fin 4, archiveMean mu k = 0

abbrev ArchivePoint := Fin 4 → ℝ

def archiveDot (v : ArchivePoint) (x : ArchiveVector) : ℝ :=
  ∑ k, v k * x k

/-- Every linear functional constant on the positive mass atoms is zero. -/
def NotHyperplaneSupported (μ : FiniteArchiveMeasure) : Prop :=
  ∀ (v : ArchivePoint) (b : ℝ),
    (∀ i, 0 < μ.weight i → archiveDot v (μ.point i) = b) → v = 0

theorem d0ArchiveMeasure_centered :
    CenteredFiniteArchiveMeasure d0ArchiveMeasure := by
  intro k
  change
    Finset.univ.sum
      (fun i : Fin 8 => archiveCrossWeight i * archiveCrossVector i k) = 0
  fin_cases k <;>
    simp [Fin.sum_univ_succ, archiveCrossWeight, archiveCrossVector] <;>
    norm_num

theorem archiveStageMeasure_centered (n : Nat) :
    CenteredFiniteArchiveMeasure (archiveStageMeasure n) := by
  exact d0ArchiveMeasure_centered

theorem d0ArchiveMeasure_not_hyperplane_supported :
    NotHyperplaneSupported d0ArchiveMeasure := by
  intro v b h
  change ∀ i, 0 < archiveCrossWeight i → archiveDot v (archiveCrossVector i) = b at h
  have hv (i : Fin 8) := h i (by norm_num [archiveCrossWeight])
  funext k
  have hp := hv ⟨2*k.val, by omega⟩
  have hm := hv ⟨2*k.val+1, by omega⟩
  fin_cases k <;>
    norm_num [archiveDot, archiveCrossVector, Fin.sum_univ_succ] at hp hm ⊢ <;>
    linarith! only [hp, hm]

theorem archiveStageMeasure_not_hyperplane_supported (n : Nat) :
    NotHyperplaneSupported (archiveStageMeasure n) :=
  d0ArchiveMeasure_not_hyperplane_supported

def ArchiveBoundedByDelta (μ : FiniteArchiveMeasure) (v : ArchivePoint) (δ : ℝ) : Prop :=
  ∀ i, |archiveDot v (μ.point i)| ≤ δ

/-- The MGF bound is per projection. No independence across stages is assumed. -/
def Subgaussian (μ : FiniteArchiveMeasure) : Prop :=
  ∀ (v : ArchivePoint) (δ : ℝ), 0 < δ → ArchiveBoundedByDelta μ v δ → ∀ t : ℝ,
    ∑ i, (μ.weight i : ℝ) * Real.exp (t * archiveDot v (μ.point i)) ≤
      Real.exp ((t * δ)^2 / 2)

theorem archive_projection_centered {μ : FiniteArchiveMeasure}
    (hc : CenteredFiniteArchiveMeasure μ) (v : ArchivePoint) :
    ∑ i, (μ.weight i : ℝ) * archiveDot v (μ.point i) = 0 := by
  simp only [archiveDot, Finset.mul_sum]
  rw [Finset.sum_comm]
  apply Finset.sum_eq_zero
  intro k _
  simp_rw [mul_left_comm (↑(μ.weight _) : ℝ) (v k), ← Finset.mul_sum]
  have hk := hc k
  unfold archiveMean at hk
  have h : ∑ i, (μ.weight i : ℝ) * μ.point i k = 0 := by exact_mod_cast hk
  rw [h, mul_zero]

private theorem exp_chord (x t δ : ℝ) (hd : 0 < δ) (hx : |x| ≤ δ) :
    Real.exp (t*x) ≤ Real.cosh (t*δ) +
      (Real.exp (t*δ) - Real.exp (-(t*δ))) / (2*δ) * x := by
  obtain ⟨hl, hu⟩ := abs_le.mp hx
  have h := convexOn_exp.2 (Set.mem_univ (t*δ)) (Set.mem_univ (-(t*δ)))
    (show 0 ≤ (δ+x)/(2*δ) by exact div_nonneg (by linarith) (by positivity))
    (show 0 ≤ (δ-x)/(2*δ) by exact div_nonneg (by linarith) (by positivity))
    (by field_simp; ring)
  simp only [smul_eq_mul] at h
  rw [show (δ+x)/(2*δ)*(t*δ) + (δ-x)/(2*δ)* (-(t*δ)) = t*x by field_simp; ring] at h
  apply h.trans_eq
  rw [Real.cosh_eq]
  field_simp
  ring

theorem finite_archive_subgaussian {μ : FiniteArchiveMeasure}
    (hc : CenteredFiniteArchiveMeasure μ) : Subgaussian μ := by
  intro v δ hd hbound t
  let c := (Real.exp (t*δ) - Real.exp (-(t*δ))) / (2*δ)
  have ht : ∑ i, (μ.weight i : ℝ) = 1 := by exact_mod_cast μ.total_one
  calc
    _ ≤ ∑ i, (μ.weight i : ℝ) * (Real.cosh (t*δ) + c * archiveDot v (μ.point i)) :=
      Finset.sum_le_sum fun i _ => mul_le_mul_of_nonneg_left
        (exp_chord _ _ _ hd (hbound i)) (by exact_mod_cast μ.nonneg i)
    _ = Real.cosh (t*δ) := by
      simp only [mul_add, Finset.sum_add_distrib, ← Finset.sum_mul, ht, one_mul]
      simp_rw [mul_left_comm (↑(μ.weight _) : ℝ) c, ← Finset.mul_sum,
        archive_projection_centered hc, mul_zero, add_zero]
    _ ≤ _ := Real.cosh_le_exp_half_sq _

/-- The fixed eight-atom law is the same at every stage. -/
structure ArchiveSubgaussianHSTAdmissibility (n : Nat) : Prop where
  centered : CenteredFiniteArchiveMeasure (archiveStageMeasure n)
  subgaussianMGF : Subgaussian (archiveStageMeasure n)
  notHyperplaneSupported : NotHyperplaneSupported (archiveStageMeasure n)

abbrev ArchiveSubgaussianHSTAdmissible := ArchiveSubgaussianHSTAdmissibility

theorem archive_subgaussian_admissibility_from_cert (n : Nat) :
    ArchiveSubgaussianHSTAdmissible n :=
  ⟨archiveStageMeasure_centered n, finite_archive_subgaussian (archiveStageMeasure_centered n),
   archiveStageMeasure_not_hyperplane_supported n⟩

structure ArchiveMeasureTowerWitness (n : Nat) where
  measure : FiniteArchiveMeasure
  atomCount_eq : measure.atomCount = archiveFibers n
  centered : CenteredFiniteArchiveMeasure measure

def archiveMeasureFromTower (n : Nat) (w : ArchiveMeasureTowerWitness n) : FiniteArchiveMeasure :=
  w.measure

theorem archive_measure_support_matches_fibers (n : Nat) (w : ArchiveMeasureTowerWitness n) :
  supportCard (archiveMeasureFromTower n w) = archiveFibers n :=
  w.atomCount_eq

theorem archive_measure_centered_from_active_archive_split (n : Nat) (w : ArchiveMeasureTowerWitness n) :
  CenteredFiniteArchiveMeasure (archiveMeasureFromTower n w) :=
  w.centered

theorem archive_measure_subgaussian_from_bounded
    {n : Nat} (w : ArchiveMeasureTowerWitness n) :
    Subgaussian (archiveMeasureFromTower n w) :=
  finite_archive_subgaussian w.centered

end D0
