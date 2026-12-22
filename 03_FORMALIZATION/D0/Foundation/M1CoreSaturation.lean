import D0.Spectral.AlphaPresentCoreMaximalityNoGo
import D0.Matter.HiggsCondensationPresentCoreMaximalityNoGo
import D0.Representation.FinitePathRepresentation

/-!
# D0-P-M1-SATURATION-001

The four statements concern degree multiplicities, summability, one commutant
dimension and the centralizer of a return matrix. Each has its own domain.
The last proof compares two entries of a product. No search over matrices
is required.
-/

namespace D0.Foundation.M1CoreSaturation

open D0.Spectral.AlphaProfiniteSpectralTower
open D0.Spectral.AlphaPresentCoreMaximalityNoGo
open D0.Matter.HiggsCondensationPresentCoreMaximalityNoGo
open D0.Representation.FinitePathRepresentation
open D0

/-- Dimension of the commutant of a three-entry diagonal matrix. -/
def commPairs (d : Fin 3 → ℕ) : ℕ :=
  ((Finset.univ : Finset (Fin 3 × Fin 3)).filter fun p => d p.1 = d p.2).card

/-- Number of permutations preserving the given degree list. -/
def swapOrder (d : Fin 3 → ℕ) : ℕ :=
  ((Finset.univ : Finset (Equiv.Perm (Fin 3))).filter fun σ => ∀ i, d (σ i) = d i).card

def m1Frame : Fin 3 → ℕ := ![24, 22, 20]

def equalFrame : Fin 3 → ℕ := ![22, 22, 22]

theorem m1Frame_commPairs : commPairs m1Frame = 3 := by decide
theorem m1Frame_swapOrder : swapOrder m1Frame = 1 := by decide
theorem equalFrame_commPairs : commPairs equalFrame = 9 := by decide
theorem equalFrame_swapOrder : swapOrder equalFrame = 6 := by decide

theorem commPairs_ge_three (d : Fin 3 → ℕ) : 3 ≤ commPairs d := by
  classical
  have hsub : (Finset.univ.image fun i : Fin 3 => ((i, i) : Fin 3 × Fin 3)) ⊆
      ((Finset.univ : Finset (Fin 3 × Fin 3)).filter fun p => d p.1 = d p.2) := by
    intro p hp
    simp only [Finset.mem_image] at hp
    obtain ⟨i, -, rfl⟩ := hp
    simp
  have hcard : (Finset.univ.image fun i : Fin 3 => ((i, i) : Fin 3 × Fin 3)).card = 3 := by decide
  calc (3 : ℕ) = _ := hcard.symm
    _ ≤ _ := Finset.card_le_card hsub

theorem swapOrder_ge_one (d : Fin 3 → ℕ) : 1 ≤ swapOrder d := by
  classical
  have hmem : (1 : Equiv.Perm (Fin 3)) ∈
      ((Finset.univ : Finset (Equiv.Perm (Fin 3))).filter fun σ => ∀ i, d (σ i) = d i) := by
    simp
  exact Finset.card_pos.mpr ⟨_, hmem⟩

theorem colour_rigidity_extremality :
    (commPairs m1Frame = 3 ∧ swapOrder m1Frame = 1) ∧
    (∀ d : Fin 3 → ℕ, 3 ≤ commPairs d ∧ 1 ≤ swapOrder d) ∧
    (commPairs equalFrame = 9 ∧ swapOrder equalFrame = 6) :=
  ⟨⟨m1Frame_commPairs, m1Frame_swapOrder⟩,
   fun d => ⟨commPairs_ge_three d, swapOrder_ge_one d⟩,
   ⟨equalFrame_commPairs, equalFrame_swapOrder⟩⟩

/-- The uniqueness statement below is restricted to these three frames. -/
def m1ZoneFamily : List (Fin 3 → ℕ) := [![22, 22, 22], ![24, 24, 20], ![24, 22, 20]]

theorem m1Frame_unique_joint_min :
    ∀ d ∈ m1ZoneFamily, (commPairs d = 3 ∧ swapOrder d = 1) ↔ d = m1Frame := by
  decide

theorem rate_ge_one_of_three_le (a : ℕ) (ha : 3 ≤ a) : 1 ≤ rate a := by
  have hφ : (1 : ℝ) ≤ phi := le_of_lt one_lt_phi
  have hmono : phi ^ 3 ≤ phi ^ a := pow_le_pow_right₀ hφ ha
  have hr : (0 : ℝ) < r := tower_weight_ratio_pos
  have h : rate 3 ≤ rate a := by
    unfold rate
    exact mul_le_mul_of_nonneg_right hmono (le_of_lt hr)
  calc (1 : ℝ) = rate 3 := rate_three_eq_one.symm
    _ ≤ rate a := h

/-- The geometric weight has ratio below one exactly for exponents up to two. -/
theorem subcritical_iff (a : ℕ) : rate a < 1 ↔ a ≤ 2 := by
  constructor
  · intro h
    by_contra hgt
    have := rate_ge_one_of_three_le a (by omega)
    linarith
  · exact rate_lt_one a

theorem alpha_subcritical_extremality :
    (∀ a : ℕ, rate a < 1 ↔ a ≤ 2) ∧ rate 3 = 1 :=
  ⟨subcritical_iff, rate_three_eq_one⟩

/-- Dimension and multiplicity identity for the specified representation. -/
theorem r1_maximal_commutant :
    commutantDim = 12 ∧ commutantDim = generationMult ^ 2 + 1 + 1 + 1 :=
  ⟨commutant_dim_eq, by decide⟩

/-- The first row of TQ = QT determines the second row of Q. The converse is tPoly_commutes. -/
theorem commute_T_core_characterization :
    ∀ Q : Matrix (Fin 2) (Fin 2) (ZMod 44),
      Commute Matter.HiggsReturnQuotientAction.T Q →
      Q = (Q 0 0) • (1 : Matrix (Fin 2) (Fin 2) (ZMod 44)) +
          (Q 0 1) • Matter.HiggsReturnQuotientAction.T := by
  intro Q h
  have h00 := congrArg (fun M => M (0 : Fin 2) 0) h.eq
  have h01 := congrArg (fun M => M (0 : Fin 2) 1) h.eq
  simp [Matrix.mul_apply, Fin.sum_univ_two, Matter.HiggsReturnQuotientAction.T] at h00 h01
  ext i j
  fin_cases i <;> fin_cases j <;>
    simp [Matrix.one_apply, Matter.HiggsReturnQuotientAction.T, h00, h01]

/-- The centralizer is the polynomial algebra. Qnc witnesses the restriction. -/
theorem higgs_maximal_abelian :
    (∀ a b : ZMod 44, Commute Matter.HiggsReturnQuotientAction.T
      (a • (1 : Matrix (Fin 2) (Fin 2) (ZMod 44)) + b • Matter.HiggsReturnQuotientAction.T)) ∧
    (∀ Q : Matrix (Fin 2) (Fin 2) (ZMod 44),
      Commute Matter.HiggsReturnQuotientAction.T Q →
      ∃ a b : ZMod 44, Q = a • (1 : Matrix (Fin 2) (Fin 2) (ZMod 44)) +
        b • Matter.HiggsReturnQuotientAction.T) ∧
    ¬ Commute Matter.HiggsReturnQuotientAction.T Qnc :=
  ⟨tPoly_commutes, fun Q h => ⟨Q 0 0, Q 0 1, commute_T_core_characterization Q h⟩, Qnc_not_commute⟩

/-- The independent finite statements retain their original hypotheses. -/
theorem m1_core_saturation :
    ((commPairs m1Frame = 3 ∧ swapOrder m1Frame = 1) ∧
      (∀ d : Fin 3 → ℕ, 3 ≤ commPairs d ∧ 1 ≤ swapOrder d) ∧
      (commPairs equalFrame = 9 ∧ swapOrder equalFrame = 6)) ∧
    (∀ d ∈ m1ZoneFamily, (commPairs d = 3 ∧ swapOrder d = 1) ↔ d = m1Frame) ∧
    ((∀ a : ℕ, rate a < 1 ↔ a ≤ 2) ∧ rate 3 = 1) ∧
    (commutantDim = 12 ∧ commutantDim = generationMult ^ 2 + 1 + 1 + 1) ∧
    ((∀ a b : ZMod 44, Commute Matter.HiggsReturnQuotientAction.T
        (a • (1 : Matrix (Fin 2) (Fin 2) (ZMod 44)) + b • Matter.HiggsReturnQuotientAction.T)) ∧
      (∀ Q : Matrix (Fin 2) (Fin 2) (ZMod 44),
        Commute Matter.HiggsReturnQuotientAction.T Q →
        ∃ a b : ZMod 44, Q = a • (1 : Matrix (Fin 2) (Fin 2) (ZMod 44)) +
          b • Matter.HiggsReturnQuotientAction.T) ∧
      ¬ Commute Matter.HiggsReturnQuotientAction.T Qnc) :=
  ⟨colour_rigidity_extremality, m1Frame_unique_joint_min, alpha_subcritical_extremality,
   r1_maximal_commutant, higgs_maximal_abelian⟩

end D0.Foundation.M1CoreSaturation
