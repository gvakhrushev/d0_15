import D0.Spectral.JointCommutant
import D0.Synthesis.SceneNormalizedQuotientDescent
import D0.Representation.TypedRepresentationFunctor
import D0.Representation.TypedRepresentationFunctorNoGo
import D0.UnifiedFiniteCore.Q8Terminal
import D0.Integration.V15.RawZone

/-!
# What the degree frame determines

The three degrees recover three intrinsic lines. Commutation with degree
alone allows three diagonal parameters. Adding the adjacency condition
leaves only scalar matrices on these lines. The paired Q₈ rank labels
and either grading signature still need a physical identification.
-/

namespace D0.Synthesis.IntrinsicDegreeFibreFrame

open Matrix

abbrev Vertex33 := Fin 33
abbrev Fibre3 := Fin 3

open D0.Synthesis.SceneNormalizedQuotientDescent

/-! ## Literal-scene provenance of the typed degree operator -/

/-- Restrict the literal 33-dimensional degree operator after lifting a vector which
is constant on each intrinsic degree fibre. -/
def intrinsicDegreeOp : Matrix Fibre3 Fibre3 ℚ :=
  representativeRestriction * fullDegree * D0.Claims.Cind31

/-- The restriction is the unique degree operator induced by the literal scene graph. -/
theorem intrinsicDegreeOp_eq_DWq :
    intrinsicDegreeOp = DWq := by
  unfold intrinsicDegreeOp
  calc
    representativeRestriction * fullDegree * D0.Claims.Cind31 =
        representativeRestriction *
          (fullDegree * D0.Claims.Cind31) := by
      rw [Matrix.mul_assoc]
    _ = representativeRestriction * (D0.Claims.Cind31 * DWq) := by
      rw [fullDegree_indicator_intertwining]
    _ = (representativeRestriction * D0.Claims.Cind31) * DWq := by
      rw [Matrix.mul_assoc]
    _ = DWq := by
      rw [representativeRestriction_indicator, Matrix.one_mul]

/-- **Closed provenance gap.**  The formerly hand-displayed typed degree operator is
exactly the operator induced by the literal `33 × 33` scene graph. -/
theorem intrinsicDegreeOp_eq_typedDegreeOp :
    intrinsicDegreeOp =
      D0.Representation.TypedRepresentationFunctor.degreeOp := by
  rw [intrinsicDegreeOp_eq_DWq]
  decide +kernel

/-- Any operator commuting with the graph-induced degree operator is diagonal in the
intrinsic degree-fibre frame. -/
theorem intrinsic_degree_commutant_diagonal
    (X : Matrix Fibre3 Fibre3 ℚ)
    (h : X * intrinsicDegreeOp = intrinsicDegreeOp * X) :
    ∀ i j, i ≠ j → X i j = 0 := by
  rw [intrinsicDegreeOp_eq_typedDegreeOp] at h
  exact
    D0.Representation.TypedRepresentationFunctor.degree_commutant_diagonal X h

/-- Requiring both compatibilities leaves a scalar visible operator.
Distinct eigenvalues in the polynomial family require relaxing the
degree-commutation condition. -/
theorem degree_and_adjacency_force_scalar (X : Matrix Fibre3 Fibre3 ℚ)
    (hd : X * intrinsicDegreeOp = intrinsicDegreeOp * X)
    (hq : X * D0.Spectral.JointCommutant.Q = D0.Spectral.JointCommutant.Q * X) :
    X = X 0 0 • (1 : Matrix Fibre3 Fibre3 ℚ) := by
  let Q := D0.Spectral.JointCommutant.Q
  have h := intrinsic_degree_commutant_diagonal X hd
  have diag : X = diagonal (fun i => X i i) := by
    ext i j
    by_cases hij : i = j <;> simp [hij, h]
  have column : ∀ i : Fin 3, i ≠ 0 → Q i 0 ≠ 0 := by
    unfold Q
    decide +kernel
  ext i j
  by_cases hij : i = j
  · subst j
    simp only [Matrix.smul_apply, Matrix.one_apply_eq, smul_eq_mul, mul_one]
    by_cases hi : i = 0
    · rw [hi]
    apply mul_right_cancel₀ (column i hi)
    rw [diag] at hq
    have e := congrArg (fun A : Matrix Fibre3 Fibre3 ℚ => A i 0) hq
    simpa only [Q, diagonal_mul, mul_diagonal, mul_comm] using e
  · simp [hij, h]

/-! ## Basis-free recovery of the three fibre lines -/

/-- Spectral projector onto the degree-24 fibre, as a polynomial in the intrinsic
degree operator. -/
def fibre24 : Matrix Fibre3 Fibre3 ℚ :=
  (1 / 8 : ℚ) •
    ((intrinsicDegreeOp - (22 : ℚ) • 1) *
      (intrinsicDegreeOp - (20 : ℚ) • 1))

/-- Spectral projector onto the degree-22 fibre. -/
def fibre22 : Matrix Fibre3 Fibre3 ℚ :=
  (-1 / 4 : ℚ) •
    ((intrinsicDegreeOp - (24 : ℚ) • 1) *
      (intrinsicDegreeOp - (20 : ℚ) • 1))

/-- Spectral projector onto the degree-20 fibre. -/
def fibre20 : Matrix Fibre3 Fibre3 ℚ :=
  (1 / 8 : ℚ) •
    ((intrinsicDegreeOp - (24 : ℚ) • 1) *
      (intrinsicDegreeOp - (22 : ℚ) • 1))

theorem fibre24_closed_form :
    fibre24 = !![1, 0, 0; 0, 0, 0; 0, 0, 0] := by
  rw [fibre24, intrinsicDegreeOp_eq_typedDegreeOp]
  decide +kernel

theorem fibre22_closed_form :
    fibre22 = !![0, 0, 0; 0, 1, 0; 0, 0, 0] := by
  rw [fibre22, intrinsicDegreeOp_eq_typedDegreeOp]
  decide +kernel

theorem fibre20_closed_form :
    fibre20 = !![0, 0, 0; 0, 0, 0; 0, 0, 1] := by
  rw [fibre20, intrinsicDegreeOp_eq_typedDegreeOp]
  decide +kernel

/-- The graph-derived Lagrange projectors are a complete orthogonal decomposition. -/
theorem intrinsic_fibre_projectors :
    fibre24 * fibre24 = fibre24 ∧
    fibre22 * fibre22 = fibre22 ∧
    fibre20 * fibre20 = fibre20 ∧
    fibre24 + fibre22 + fibre20 = (1 : Matrix Fibre3 Fibre3 ℚ) ∧
    fibre24 * fibre22 = 0 ∧
    fibre24 * fibre20 = 0 ∧
    fibre22 * fibre20 = 0 := by
  rw [fibre24_closed_form, fibre22_closed_form, fibre20_closed_form]
  decide +kernel

/-- The original operator is reconstructed from its intrinsic polynomial projectors. -/
theorem intrinsicDegreeOp_spectral_reconstruction :
    intrinsicDegreeOp =
      (24 : ℚ) • fibre24 + (22 : ℚ) • fibre22 + (20 : ℚ) • fibre20 := by
  rw [intrinsicDegreeOp_eq_typedDegreeOp, fibre24_closed_form,
    fibre22_closed_form, fibre20_closed_form]
  decide +kernel

/-! ## What the Q8 owner does and does not fix -/

/-- The downstream rank tags are not merely numerology: in their declared order they
are exactly the traces of the three literal `Q₈` Fourier idempotents. -/
theorem q8_terminal_ranks_own_typed_tags :
    D0.UnifiedFiniteCore.Q8Terminal.E0.trace =
        D0.Representation.TypedRepresentationFunctor.q8Ranks 0 ∧
    D0.UnifiedFiniteCore.Q8Terminal.E4.trace =
        D0.Representation.TypedRepresentationFunctor.q8Ranks 1 ∧
    D0.UnifiedFiniteCore.Q8Terminal.E3.trace =
        D0.Representation.TypedRepresentationFunctor.q8Ranks 2 := by
  simpa [D0.Representation.TypedRepresentationFunctor.q8Ranks] using
    D0.UnifiedFiniteCore.Q8Terminal.branch_orders

/-- Swap the first two intrinsic degree fibres. -/
def swap01 : Fibre3 → Fibre3
  | 0 => 1
  | 1 => 0
  | 2 => 2

/-- A second Q8-rank decoration of the same intrinsic three-line frame. -/
def swappedQ8Ranks : Fibre3 → ℕ :=
  fun z => D0.Representation.TypedRepresentationFunctor.q8Ranks (swap01 z)

/-- **Exact cross-owner obstruction.**  The Q8 rank multiset and the graph-derived
three-line frame do not by themselves choose a pairing: the original and swapped
decorations are distinct, and both still use the same three pairwise-distinct ranks.
The fixed correspondence in `Q8Terminal` is therefore additional typed input unless a
future cross-carrier map is supplied. -/
theorem q8_pairing_not_fixed_by_unpaired_frame :
    D0.Representation.TypedRepresentationFunctor.q8Ranks ≠ swappedQ8Ranks ∧
    (D0.Representation.TypedRepresentationFunctor.q8Ranks 0,
        D0.Representation.TypedRepresentationFunctor.q8Ranks 1,
        D0.Representation.TypedRepresentationFunctor.q8Ranks 2) = (1, 4, 3) ∧
    (swappedQ8Ranks 0, swappedQ8Ranks 1, swappedQ8Ranks 2) = (4, 1, 3) ∧
    swappedQ8Ranks 0 ≠ swappedQ8Ranks 1 ∧
    swappedQ8Ranks 0 ≠ swappedQ8Ranks 2 ∧
    swappedQ8Ranks 1 ≠ swappedQ8Ranks 2 := by
  decide +kernel

/-! ## The current involution fails degree compatibility -/

/-- The most direct grading candidate built from the canonical zone-current split. -/
def zoneCurrentGrading : Matrix Fibre3 Fibre3 ℚ :=
  D0.Integration.V15.RawZone.Pact - D0.Integration.V15.RawZone.P0

/-- It really is an involution. -/
theorem zoneCurrentGrading_involution :
    zoneCurrentGrading * zoneCurrentGrading =
      (1 : Matrix Fibre3 Fibre3 ℚ) := by
  decide +kernel

/-- Its rank-`2` active sector has sign `+1`. -/
theorem zoneCurrentGrading_on_active :
    zoneCurrentGrading * D0.Integration.V15.RawZone.Pact =
      D0.Integration.V15.RawZone.Pact := by
  decide +kernel

/-- Its rank-`1` neutral sector has sign `-1`, so algebraically it has the desired
`(2,1)` sign multiplicities. -/
theorem zoneCurrentGrading_on_neutral :
    zoneCurrentGrading * D0.Integration.V15.RawZone.P0 =
      -D0.Integration.V15.RawZone.P0 := by
  decide +kernel

/-- **Exact obstruction.**  Despite having the desired `(2,1)` split, the canonical
zone-current involution does not preserve the intrinsic degree-fibre frame. -/
theorem zoneCurrentGrading_not_degree_compatible :
    zoneCurrentGrading * intrinsicDegreeOp ≠
      intrinsicDegreeOp * zoneCurrentGrading := by
  rw [intrinsicDegreeOp_eq_typedDegreeOp]
  decide +kernel

/-! ## The residual signature survives the intrinsic frame -/

/-- The all-positive grading representative. -/
def grading30 : Matrix Fibre3 Fibre3 ℚ :=
  !![1, 0, 0; 0, 1, 0; 0, 0, 1]

/-- A `(2,1)` grading representative. -/
def grading21 : Matrix Fibre3 Fibre3 ℚ :=
  !![1, 0, 0; 0, 1, 0; 0, 0, -1]

/-- Both inequivalent signature representatives commute with everything recovered
from the literal degree operator. -/
theorem intrinsic_frame_is_signature_blind :
    grading30 ≠ grading21 ∧
    grading30 * intrinsicDegreeOp = intrinsicDegreeOp * grading30 ∧
    grading21 * intrinsicDegreeOp = intrinsicDegreeOp * grading21 ∧
    (∀ E ∈ ({fibre24, fibre22, fibre20} : Set (Matrix Fibre3 Fibre3 ℚ)),
      grading30 * E = E * grading30 ∧ grading21 * E = E * grading21) := by
  rw [intrinsicDegreeOp_eq_typedDegreeOp, fibre24_closed_form,
    fibre22_closed_form, fibre20_closed_form]
  constructor
  · decide +kernel
  constructor
  · decide +kernel
  constructor
  · decide +kernel
  intro E hE
  rcases hE with (rfl | rfl | rfl) <;> constructor <;> decide +kernel

/-- **Final boundary.**  The graph-derived degree frame is exact, while the old
two-completion no-go remains exact as well. -/
theorem intrinsic_frame_with_residual_signature :
    intrinsicDegreeOp =
        D0.Representation.TypedRepresentationFunctor.degreeOp ∧
    fibre24 + fibre22 + fibre20 = (1 : Matrix Fibre3 Fibre3 ℚ) ∧
    D0.Representation.TypedRepresentationFunctorNoGo.Phi1.nc = 12 ∧
    D0.Representation.TypedRepresentationFunctorNoGo.Phi2.nc = 8 ∧
    D0.Representation.TypedRepresentationFunctorNoGo.Phi1.nc ≠
      D0.Representation.TypedRepresentationFunctorNoGo.Phi2.nc ∧
    zoneCurrentGrading * intrinsicDegreeOp ≠
      intrinsicDegreeOp * zoneCurrentGrading :=
  ⟨intrinsicDegreeOp_eq_typedDegreeOp,
    intrinsic_fibre_projectors.2.2.2.1,
    D0.Representation.TypedRepresentationFunctorNoGo.typed_representation_functor_nogo.1,
    D0.Representation.TypedRepresentationFunctorNoGo.typed_representation_functor_nogo.2.1,
    D0.Representation.TypedRepresentationFunctorNoGo.typed_representation_functor_nogo.2.2,
    zoneCurrentGrading_not_degree_compatible⟩

end D0.Synthesis.IntrinsicDegreeFibreFrame
