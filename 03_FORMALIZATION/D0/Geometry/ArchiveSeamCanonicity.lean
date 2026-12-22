import D0.Foundation.ObservableCompletionCanonicity
import D0.Geometry.ArchiveActionFunctional

/-! The unscaled simple cycle in §§07.28–29. At level zero the two neighbours
coincide, so a vertex has degree one. All formulas use the same lift as the
action in D0.Geometry.ArchiveActionFunctional. -/

namespace D0.Geometry.ArchiveSeamCanonicity

noncomputable section

/-! ## Rows of the commutator -/

private def prev {N : ℕ} (i : Fin N) : Fin N :=
  ⟨if i.val = 0 then N-1 else i.val-1, by split <;> omega⟩

private def nextPt {N : ℕ} (i : Fin N) : Fin N :=
  ⟨if i.val+1 = N then 0 else i.val+1, by split <;> omega⟩

private lemma modOnce {N a : ℕ} (ha : a < 2*N) :
    a % N = if a < N then a else a-N := by
  split
  · exact Nat.mod_eq_of_lt ‹_›
  · rw [Nat.mod_eq_sub_mod (by omega), Nat.mod_eq_of_lt (by omega)]

private lemma neighbours (n : ℕ) (i j : archivePhaseIndex (n+1)) :
    archiveAdjacent (n+1) i j ↔ prev i = j ∨ nextPt i = j := by
  unfold archiveAdjacent cyclicDistance
  simp only [prev, nextPt, Fin.ext_iff, archiveFibers] at *
  rw [modOnce (by omega), modOnce (by omega)]
  split_ifs <;> omega

private lemma distinct (n : ℕ) (i : archivePhaseIndex (n+1)) :
    prev i ≠ nextPt i := by
  simp only [prev, nextPt, Ne, Fin.ext_iff, archiveFibers] at *
  split_ifs <;> omega

def δ {I : Type} [DecidableEq I] (i j : I) : ℝ := if i = j then 1 else 0

private lemma step (n : ℕ) (i k : archivePhaseIndex (n+1)) :
    (if archiveAdjacent (n+1) i k then (1:ℝ) else 0) = δ (prev i) k + δ (nextPt i) k := by
  simp only [neighbours, δ]
  have h := distinct n i
  split_ifs <;> first | norm_num; done | contradiction | grind

private lemma degree_two (n : ℕ) (i : archivePhaseIndex (n+1)) :
    archiveDegree (n+1) i = 2 := by
  simp [archiveDegree, step, Finset.sum_add_distrib, δ]
  norm_num

private lemma lapRow (n : ℕ) (i j : archivePhaseIndex (n+1)) :
    archiveCanonicalLaplacian (n+1) i j = 2*δ i j - δ (prev i) j - δ (nextPt i) j := by
  unfold archiveCanonicalLaplacian
  rw [degree_two, sub_sub, ← step n i]
  by_cases h : i = j
  · subst j
    simp [archiveAdjacent_irreflexive (n+1) i, δ]
  simp [h, δ]
  split <;> norm_num

private lemma liftVal (n : ℕ) (i : archivePhaseIndex (n+1)) :
    (archiveRGPhaseProjection n i).val = if i.val < n+2 then i.val else 0 := by
  dsimp [archiveRGPhaseProjection, archiveFibers] at *
  rw [modOnce (by omega)]
  split <;> omega

private lemma liftLeft {I J : Type} [DecidableEq I] [DecidableEq J] [Fintype I]
    (p : I → J) (i : I) (j : J) :
    (∑ k, δ i k * δ (p k) j) = δ (p i) j := by
  simp only [δ, ite_mul, one_mul, zero_mul, Finset.sum_ite_eq, Finset.mem_univ, if_true]

private lemma coarseRow (n : ℕ) (i : archivePhaseIndex (n+1)) (j : archivePhaseIndex n) :
    seamLiftedCoarseTransport n i j =
      archiveCanonicalLaplacian n (archiveRGPhaseProjection n i) j := by
  simp [seamLiftedCoarseTransport, rectangularMatrixMul, archiveLiftOperator]

private lemma commRow (n : ℕ) (i : archivePhaseIndex (n+2)) (j : archivePhaseIndex (n+1)) :
    let p := archiveRGPhaseProjection (n+1)
    seamCommutator (n+1) i j =
      (δ (prev (p i)) j - δ (p (prev i)) j) +
      (δ (nextPt (p i)) j - δ (p (nextPt i)) j) := by
  let p := archiveRGPhaseProjection (n+1)
  have fine : seamFineTransport (n+1) i j =
      2*δ (p i) j - δ (p (prev i)) j - δ (p (nextPt i)) j := by
    change (∑ k, archiveCanonicalLaplacian (n+2) i k * δ (p k) j) = _
    simp only [lapRow (n+1), sub_mul, mul_assoc, Finset.sum_sub_distrib, ← Finset.mul_sum,
      liftLeft]
  dsimp only [seamCommutator, Matrix.sub_apply]
  rw [fine, coarseRow, lapRow n]
  unfold p
  ring

local instance (n : ℕ) : NeZero (archiveFibers n) := ⟨by unfold archiveFibers; omega⟩

abbrev lastV (n : ℕ) : archivePhaseIndex n := Fin.last (n+1)

private lemma leftEdge (n : ℕ) (i : archivePhaseIndex (n+2)) (j : archivePhaseIndex (n+1)) :
    let p := archiveRGPhaseProjection (n+1)
    δ (prev (p i)) j - δ (p (prev i)) j =
      if i = 0 then δ (lastV (n+1)) j - δ 0 j else 0 := by
  let p := archiveRGPhaseProjection (n+1)
  dsimp only
  split
  next h =>
    subst i
    have h1 : prev (p 0) = lastV (n+1) := by
      simp [p, prev, lastV, Fin.ext_iff, liftVal, archiveFibers]
    have h2 : p (prev 0) = 0 := by
      simp [p, liftVal, prev, archiveFibers, Fin.ext_iff]
    rw [h1]
    exact congrArg (fun k => _ - δ k j) h2
  next h =>
    have heq : prev (p i) = p (prev i) := by
      simp only [p, Fin.ext_iff, Fin.val_zero, liftVal, prev, archiveFibers] at *
      split_ifs <;> omega
    rw [heq, sub_self]

private lemma rightEdge (n : ℕ) (i : archivePhaseIndex (n+2)) (j : archivePhaseIndex (n+1)) :
    let p := archiveRGPhaseProjection (n+1)
    δ (nextPt (p i)) j - δ (p (nextPt i)) j =
      if i = lastV (n+2) then δ 1 j - δ 0 j else 0 := by
  let p := archiveRGPhaseProjection (n+1)
  dsimp only
  split
  next h =>
    subst i
    have h1 : nextPt (p (lastV (n+2))) = 1 := by
      simp [p, nextPt, lastV, Fin.ext_iff, liftVal, archiveFibers]
    have h2 : p (nextPt (lastV (n+2))) = 0 := by
      simp [p, liftVal, nextPt, lastV, archiveFibers, Fin.ext_iff]
    rw [h1]
    exact congrArg (fun k => _ - δ k j) h2
  next h =>
    have heq : nextPt (p i) = p (nextPt i) := by
      simp only [p, Fin.ext_iff, Fin.val_last, lastV, liftVal, nextPt, archiveFibers] at *
      split_ifs <;> omega
    rw [heq, sub_self]

theorem seam_rows (n : ℕ) (i : archivePhaseIndex (n+2)) (j : archivePhaseIndex (n+1)) :
    seamCommutator (n+1) i j =
      (if i = 0 then δ (lastV (n+1)) j - δ 0 j else 0) +
      (if i = lastV (n+2) then δ 1 j - δ 0 j else 0) := by
  rw [commRow, leftEdge, rightEdge]

/-! ## Invariants, including the two-vertex base -/

/-- Frobenius pairing on the rectangular transport space. -/
def pair {I J : Type} [Fintype I] [Fintype J] (M N : Matrix I J ℝ) : ℝ :=
  ∑ i, ∑ j, M i j * N i j

private lemma sum0 (f : archivePhaseIndex 0 → ℝ) :
    (∑ i, f i) = f 0 + f 1 := Fin.sum_univ_two f

private lemma sum1 (f : archivePhaseIndex (0+1) → ℝ) :
    (∑ i, f i) = f 0 + f 1 + f 2 := Fin.sum_univ_three f

private lemma gramZero :
    seamCurvatureDensity 0 = 2 ∧ pair (seamCommutator 0) (archiveLiftOperator 0) = 1 := by
  have c (i : archivePhaseIndex 1) (j : archivePhaseIndex 0) :
      seamCommutator 0 i j = seamFineTransport 0 i j - seamLiftedCoarseTransport 0 i j := rfl
  simp only [seamCurvatureDensity, pair, c, seamFineTransport, seamLiftedCoarseTransport,
    rectangularMatrixMul, archiveCanonicalLaplacian, archiveLiftOperator,
    archiveRGPhaseProjection, archiveDegree, archiveAdjacent, cyclicDistance, sum0, sum1]
  norm_num [archivePhaseIndex, archiveFibers, Fin.ext_iff]

private lemma rowPair (n : ℕ) (M : Matrix (archivePhaseIndex (n+2)) (archivePhaseIndex (n+1)) ℝ) :
    pair (seamCommutator (n+1)) M =
      (M 0 (lastV (n+1)) - M 0 0) + (M (lastV (n+2)) 1 - M (lastV (n+2)) 0) := by
  unfold pair
  rw [Finset.sum_comm]
  simp only [seam_rows, add_mul, ite_mul, zero_mul, Finset.sum_add_distrib,
    Finset.sum_ite_eq', Finset.mem_univ, if_true, sub_mul, Finset.sum_sub_distrib, δ,
    Finset.sum_ite_eq, one_mul]

theorem seam_density (n : ℕ) : seamCurvatureDensity n = if n = 0 then 2 else 4 := by
  cases n with
  | zero => exact gramZero.1
  | succ n =>
    unfold seamCurvatureDensity
    simp only [sq]
    rw [← pair, rowPair]
    have hn (k : ℕ) : lastV k ≠ 0 := by
      intro h
      have h' := congrArg Fin.val h
      simp [lastV] at h'
    norm_num [seam_rows, δ, hn, Ne.symm (hn _), archiveFibers, show n+1+2 ≠ 1 by omega]

theorem seam_cross (n : ℕ) :
    pair (seamCommutator n) (archiveLiftOperator n) = if n = 0 then 1 else -2 := by
  cases n with
  | zero => exact gramZero.2
  | succ n =>
    rw [rowPair]
    norm_num [archiveLiftOperator, liftVal, lastV, archiveFibers, Fin.ext_iff]

theorem lift_density (n : ℕ) :
    pair (archiveLiftOperator n) (archiveLiftOperator n) = (n:ℝ)+3 := by
  have h : Fintype.card (archivePhaseIndex (n+1)) = n+3 := Fintype.card_fin _
  simp [pair, archiveLiftOperator, h]

theorem action_prefix (m : ℕ) : archiveCurvatureAction (m+1) = 2 + 4 * (m : ℝ) := by
  unfold archiveCurvatureAction
  induction m with
  | zero => simp [seam_density]
  | succ m ih =>
    rw [Finset.sum_range_succ, ih, seam_density, if_neg (Nat.succ_ne_zero m)]
    push_cast
    ring

/-- The support moves to the middle row at the two-vertex base. -/
theorem seam_support_iff (n : ℕ) : ArchiveSeamSupport n ↔ n ≠ 0 := by
  cases n with
  | zero =>
    have h : seamCommutator 0 1 1 ≠ 0 := by
      change seamFineTransport 0 1 1 - seamLiftedCoarseTransport 0 1 1 ≠ 0
      simp only [seamFineTransport, seamLiftedCoarseTransport, rectangularMatrixMul,
        archiveCanonicalLaplacian, archiveLiftOperator, archiveRGPhaseProjection,
        archiveDegree, archiveAdjacent, cyclicDistance, sum0, sum1]
      norm_num [archivePhaseIndex, archiveFibers, Fin.ext_iff]
    exact ⟨fun hs => (show ¬ archiveRefinementSeam 0 1 1 by unfold archiveRefinementSeam; decide) (hs 1 1 h) |>.elim,
      fun hn => (hn rfl).elim⟩
  | succ n =>
    refine ⟨fun _ => Nat.succ_ne_zero _, fun _ i j hij => ?_⟩
    by_cases h : i = 0
    · subst i
      exact Or.inl rfl
    by_cases h' : i = lastV (n+2)
    · subst i
      exact Or.inr rfl
    exact (hij (by rw [seam_rows, if_neg h, if_neg h', add_zero])).elim

/-! ## Energy and intertwining -/

open scoped Matrix

private lemma applied (n : ℕ) (f : archivePhaseIndex n → ℝ) :
    (archiveLiftOperator n) *ᵥ f = f ∘ archiveRGPhaseProjection n := by
  ext i
  simp [Matrix.mulVec, dotProduct, archiveLiftOperator]

theorem no_intertwining (n : ℕ) :
    ¬ ExactProjectiveCompatibility n (archiveRGPhaseProjection n) := by
  intro h
  have zero : OperatorTransportFlat n := by
    change archiveCanonicalLaplacian (n+1) * archiveLiftOperator n -
      archiveLiftOperator n * archiveCanonicalLaplacian n = 0
    apply sub_eq_zero.mpr
    apply Matrix.ext_of_mulVec_single
    intro i
    simp only [← Matrix.mulVec_mulVec, applied]
    exact h _
  have h0 := (seamCurvatureDensity_zero_iff_flat n).mpr zero
  rw [seam_density] at h0
  split at h0 <;> norm_num at h0

private lemma fineRow (n : ℕ) (i : archivePhaseIndex (n+1)) (j : archivePhaseIndex n) :
    seamFineTransport n i j = seamCommutator n i j +
      archiveCanonicalLaplacian n (archiveRGPhaseProjection n i) j := by
  rw [← coarseRow]
  exact (sub_add_cancel _ _).symm

private lemma cast_phase (n : ℕ) (k : archivePhaseIndex n) :
    archiveRGPhaseProjection n (Fin.castSucc k) = k :=
  Fin.ext (Nat.mod_eq_of_lt k.isLt)

private lemma last_phase (n : ℕ) :
    archiveRGPhaseProjection n (lastV (n+1)) = 0 :=
  Fin.ext (Nat.mod_self (archiveFibers n))

private lemma compressRow (n : ℕ) (M : Matrix (archivePhaseIndex (n+1)) (archivePhaseIndex n) ℝ)
    (i j : archivePhaseIndex n) :
    ((archiveLiftOperator n)ᵀ * M) i j =
      M (Fin.castSucc i) j + if 0 = i then M (lastV (n+1)) j else 0 := by
  change (∑ k : Fin (archiveFibers n + 1),
    archiveLiftOperator n k i * M k j) = _
  rw [Fin.sum_univ_castSucc]
  change (∑ k : archivePhaseIndex n,
      (if archiveRGPhaseProjection n (Fin.castSucc k) = i then (1:ℝ) else 0) *
        M (Fin.castSucc k) j) +
      (if archiveRGPhaseProjection n (lastV (n+1)) = i then (1:ℝ) else 0) *
        M (lastV (n+1)) j = _
  simp only [cast_phase, last_phase, ite_mul, one_mul, zero_mul, Finset.sum_ite_eq', Finset.mem_univ,
    if_true]

theorem gram_diag (n : ℕ) (i : archivePhaseIndex n) :
    ((archiveLiftOperator n)ᵀ * archiveLiftOperator n) i i =
      1 + if (0 : archivePhaseIndex n) = i then (1:ℝ) else 0 := by
  rw [compressRow]
  simp [archiveLiftOperator, cast_phase, last_phase]

theorem phase_diag (n : ℕ) (i : archivePhaseIndex n) :
    archiveCanonicalLaplacian n i i = if n = 0 then 1 else 2 := by
  simp only [archiveCanonicalLaplacian, if_true]
  cases n with
  | zero =>
    change Fin 2 at i
    fin_cases i <;> simp only [archiveDegree, sum0] <;>
      norm_num [archiveAdjacent, cyclicDistance, Fin.ext_iff, archiveFibers, archivePhaseIndex]
  | succ n => exact degree_two n i

theorem pullback_matrix (n : ℕ) :
    (archiveLiftOperator n)ᵀ * (archiveCanonicalLaplacian (n+1) * archiveLiftOperator n) =
      (if n = 0 then (2:ℝ) else 1) • archiveCanonicalLaplacian n := by
  ext i j
  change ((archiveLiftOperator n)ᵀ * seamFineTransport n) i j = _
  rw [compressRow, Matrix.smul_apply, smul_eq_mul]
  cases n with
  | zero =>
    change Fin 2 at i j
    fin_cases i <;> fin_cases j <;>
      simp only [seamFineTransport, rectangularMatrixMul, archiveCanonicalLaplacian,
        archiveLiftOperator, archiveRGPhaseProjection, archiveDegree, archiveAdjacent,
        cyclicDistance, sum0, sum1] <;>
      norm_num [Fin.ext_iff, archiveFibers, archivePhaseIndex, lastV] <;>
      first | rfl | split_ifs <;> first | norm_num; done | rfl | contradiction
  | succ n =>
    simp only [fineRow, seam_rows, cast_phase, last_phase, Nat.succ_ne_zero, if_false]
    have hl : lastV (n+2) ≠ 0 := by
      intro h
      have h' := congrArg Fin.val h
      simp [lastV] at h'
    have he : Fin.castSucc i ≠ lastV (n+2) := Fin.castSucc_ne_last i
    have h0 : (Fin.castSucc i : archivePhaseIndex (n+2)) = 0 ↔ i = 0 := by
      rw [Fin.ext_iff, Fin.ext_iff]
      rfl
    simp only [hl, if_true, if_false, zero_add]
    split
    next h =>
      have hi := h0.mp h
      subst i
      have hp : prev (0 : archivePhaseIndex (n+1)) = lastV (n+1) := rfl
      have hn : nextPt (0 : archivePhaseIndex (n+1)) = 1 := by
        simp [nextPt, Fin.ext_iff, archiveFibers]
      simp only [if_true, lapRow, hp, hn]
      split
      · next hh => exact (he hh).elim
      ring
    next h =>
      have hi := mt h0.mpr h
      split
      · next hh => exact (he hh).elim
      simp [Ne.symm hi]

theorem exact_energy (n : ℕ) :
    ExactEnergyCompatibility n (archiveRGPhaseProjection n) (if n = 0 then 2 else 1) := by
  have form (m : ℕ) (x : archivePhaseIndex m → ℝ) :
      x ⬝ᵥ archiveCanonicalLaplacian m *ᵥ x = (1/2:ℝ) * archiveDirichletEnergy m x := by
    rw [← matrixQuadraticForm_eq_dirichlet]
    simp only [matrixQuadraticForm, Matrix.mulVec, dotProduct, Finset.mul_sum, mul_assoc]
  intro f
  unfold pullbackEnergy
  have h : (f ∘ archiveRGPhaseProjection n) ⬝ᵥ archiveCanonicalLaplacian (n+1) *ᵥ
      (f ∘ archiveRGPhaseProjection n) =
      (if n = 0 then (2:ℝ) else 1) * (f ⬝ᵥ archiveCanonicalLaplacian n *ᵥ f) := by
    rw [← applied, Matrix.mulVec_mulVec, ← Matrix.vecMul_transpose, ← Matrix.dotProduct_mulVec,
      Matrix.mulVec_mulVec, pullback_matrix, Matrix.smul_mulVec,
      dotProduct_smul, smul_eq_mul]
  rw [form, form] at h
  linarith

end

end D0.Geometry.ArchiveSeamCanonicity


/-! §07.29. A placement changes the labels of the two cycles independently.
Reindexing a matrix preserves its squared norm. It does not establish that
every projection or every choice of edge multiplicity belongs to this orbit. -/

namespace D0.Geometry

open D0.Foundation D0.Foundation.ObservableCompletionCanonicity
open D0.Geometry.ArchiveSeamCanonicity

abbrev SeamMatrix (n : ℕ) := Matrix (archivePhaseIndex (n+1)) (archivePhaseIndex n) ℝ

def AdmissibleSeamPlacement (n : ℕ) (M : SeamMatrix n) : Prop :=
  ∃ (r : Equiv.Perm (archivePhaseIndex (n+1))) (c : Equiv.Perm (archivePhaseIndex n)),
    ∀ i j, M i j = seamCommutator n (r i) (c j)

noncomputable def seamHSNormReadout (n : ℕ) (M : SeamMatrix n) := pair M M

theorem seam_hs_norm_constant (n : ℕ) (M : SeamMatrix n) (h : AdmissibleSeamPlacement n M) :
    seamHSNormReadout n M = seamCurvatureDensity n := by
  obtain ⟨r, c, hm⟩ := h
  simp only [seamHSNormReadout, pair, hm, seamCurvatureDensity, ← sq]
  refine Eq.trans ?_ (Equiv.sum_comp r (fun i => ∑ j, (seamCommutator n i j)^2))
  apply Finset.sum_congr rfl
  intro i _
  exact Equiv.sum_comp c (fun j => (seamCommutator n (r i) j)^2)

theorem archive_seam_canonicity_owner (n : ℕ) :
    M1Forced (CompletionForcesReadout (AdmissibleSeamPlacement n) (seamHSNormReadout n))
      (if n = 0 then (2:ℝ) else 4) := by
  have h : AdmissibleSeamPlacement n (seamCommutator n) :=
    ⟨Equiv.refl _, Equiv.refl _, fun _ _ => rfl⟩
  rw [← seam_density, ← seam_hs_norm_constant n _ h]
  apply constant_readout_m1_forced _ _ _ h
  intro M hm
  rw [seam_hs_norm_constant n _ hm, seam_hs_norm_constant n _ h]

end D0.Geometry
