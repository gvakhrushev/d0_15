import D0.Foundation.ProspectiveExecution
import Mathlib.Analysis.Calculus.Deriv.Basic
import Mathlib.Tactic

/-! The integer reduction of the signed clock of #334. The link calculation
and its physical assumptions are spelled out in NECESSITY_RU.md. -/
noncomputable section
namespace D0.PhysicalNecessity
open D0.Foundation.VerifiabilityNecessity
open D0.Foundation.M1ClassAdmissibility
open Filter Topology

/-- Three permitted answers to the same old request, including the centre.
The full signed records still distinguish them even when a bill ties. -/
def receipts : VerificationProtocol where
  State := Fin 3
  Record := Fin 3
  Line := Bool
  Catalogue := Bool
  stateDecidableEq := inferInstance
  record := id
  compare := fun _ _ x y => decide (x ≠ y)

theorem receipts_correct : VerificationContract receipts where
  state_nontrivial := inferInstanceAs (Nontrivial (Fin 3))
  line_nontrivial := inferInstanceAs (Nontrivial Bool)
  catalogue_nonempty := inferInstanceAs (Nonempty Bool)
  correct := by intros; rfl

/-- Exact half-up cells, even when the increment is negative. -/
theorem half_up_grid (t k : ℤ) (ht : 0 < t) :
    (2 * (k*t) + t) / (2*t) = k := by
  rw [show 2*(k*t)+t = t + k*(2*t) by ring,
    Int.add_mul_ediv_right _ _ (by omega : 2*t ≠ 0),
    Int.ediv_eq_zero_of_lt (by omega) (by omega)]
  omega

/-- Twenty-four ordered loops. T=n^12, each corrected column changes by n^4/4.
The unchanged three signed columns and the two polarities give 16 T^3. -/
def count (n : ℝ) : ℝ := 16 * (n^12)^3 * (24 * (n^4 / 4))
def gain (n u copies : ℝ) : ℝ := 32*n^2*u*copies*(2*n^12)^4

theorem exact_count (n : ℝ) : count n = 96*n^40 := by unfold count; ring

theorem normalized (n u copies : ℝ) (n0 : 0 < n) (u0 : 0 < u) (c0 : 0 < copies) :
    u*copies*count n * n^6 * n^4 / gain n u copies = 3/16 := by
  rw [exact_count]
  unfold gain
  field_simp
  ring

/-- The same three old records, same heat and birth terms, both signs.
The arithmetic choice of centre has no catalogue input. -/
def bill (n u copies base : ℝ) (i : Fin 3) :=
  base + ((i.val : ℝ) - 1) * (u*copies*count n)

def reports (n u copies base : ℝ) : CatalogueSystem where
  Candidate := Fin 3
  Catalogue := Bool
  Output := Fin 3 × ℝ
  eval i _ := (i, bill n u copies base i)

theorem verified_nonzero (n u copies base : ℝ) (n0 : 0 < n)
    (u0 : 0 < u) (c0 : 0 < copies) :
    VerificationContract receipts ∧
    (∀ i, M1ClassAdmissible (reports n u copies base) i) ∧
    let B := bill n u copies base
    (B 2 - B 1) * n^6 * n^4 / gain n u copies = 3/16 ∧
    (B 1 - B 0) * n^6 * n^4 / gain n u copies = 3/16 := by
  refine ⟨receipts_correct, fun _ _ _ => rfl, ?_⟩
  have high : bill n u copies base 2 - bill n u copies base 1 =
      u*copies*count n := by norm_num [bill]
  have low : bill n u copies base 1 - bill n u copies base 0 =
      u*copies*count n := by norm_num [bill]
  dsimp only
  rw [high, low, and_self]
  exact normalized n u copies n0 u0 c0

/-- Any continuous physical variation of discrete receipts is locally
constant. This is not the comparison between two different receipts. -/
theorem discrete_tangent {I : Type} [TopologicalSpace I] [DiscreteTopology I]
    (q : ℝ → I) (f : I → ℝ) (cont : ContinuousAt q 0) :
    HasDerivAt (fun t => f (q t)) 0 0 := by
  have h : ∀ᶠ t in 𝓝 (0 : ℝ), q t ∈ ({q 0} : Set I) :=
    cont.eventually (isOpen_discrete _ |>.mem_nhds (Set.mem_singleton _))
  apply (hasDerivAt_const (0 : ℝ) (f (q 0))).congr_of_eventuallyEq
  filter_upwards [h] with t ht
  exact congrArg f (Set.mem_singleton_iff.mp ht)

/-- At the flat solution each of the two changes alone costs zero net.
Together they have both signs, at the same magnitudes. -/
theorem mixed (n u copies base : ℝ) (hn : 0 < n) (hu : 0 < u)
    (hc : 0 < copies) :
    let delta := u * copies * (16 * (n^12)^3 * (12 * (n^5 / 2)))
    base - delta < base ∧ base < base + delta ∧ delta = 96*u*copies*n^41 := by
  dsimp only
  have h : 0 < u * copies * (16 * (n^12)^3 * (12 * (n^5 / 2))) := by positivity
  exact ⟨sub_lt_self _ h, lt_add_of_pos_right _ h, by ring⟩

/-- Two opposite finite moves. A one-sided bound on every gain controls
the absolute linear response, even when the error can have either sign. -/
theorem two_moves (x plus minus eps saving : ℝ)
    (hp : |plus-x| ≤ eps) (hm : |minus+x| ≤ eps)
    (lp : -saving ≤ plus) (lm : -saving ≤ minus) :
    |x| ≤ saving+eps := by
  rw [abs_le] at hp hm ⊢
  constructor <;> linarith

/-- Opposite mixed directions, allowing a pure second variation of arbitrary
sign and independent rounding errors on the two pairs of comparisons. -/
theorem no_extremum (base A B C D cross pure err : ℝ)
    (dominates : |pure| + err < cross)
    (up : |(A + B - 2*base) - (cross + pure)| ≤ err)
    (down : |(C + D - 2*base) - (-cross + pure)| ≤ err) :
    (base < A ∨ base < B) ∧ (C < base ∨ D < base) := by
  rw [abs_le] at up down
  constructor
  · by_contra! h
    linarith [neg_le_abs pure]
  · by_contra! h
    linarith [le_abs_self pure]

/-- The L1 covector norm is recovered by a single oriented collection of
signed comparisons. The choice works also when a row vanishes. -/
theorem one_saving {I : Type*} [Fintype I] (v : I → ℝ) :
    ∃ u : I → ℝ, (∀ i, |u i| = 1) ∧
      (∑ i, v i * u i) = -(∑ i, |v i|) := by
  refine ⟨fun i => if 0 ≤ v i then -1 else 1, ?_, ?_⟩
  · intro i
    by_cases h : 0 ≤ v i <;> simp [h]
  · rw [← Finset.sum_neg_distrib]
    apply Finset.sum_congr rfl
    intro i _
    by_cases h : 0 ≤ v i
    · simp [h, abs_of_nonneg h]
    · simp [h, abs_of_neg (lt_of_not_ge h)]

#print axioms receipts_correct
#print axioms half_up_grid
#print axioms exact_count
#print axioms normalized
#print axioms verified_nonzero
#print axioms discrete_tangent
#print axioms mixed
#print axioms two_moves
#print axioms no_extremum
#print axioms one_saving

end D0.PhysicalNecessity
