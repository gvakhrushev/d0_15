import D0.Geometry.ArchiveHodgeCARDiracKernel

/-!
# A variable site factor in the forward differential

We use the existing cubical cochain, oriented shifts and four CAR matrices.
The degree-two coefficient on a scalar point probe detects any nonconstant
positive weight. The factor L² comes from the two scaled forward differences.
This obstruction concerns left multiplication by √w only.
-/

namespace D0.Geometry

open D0

noncomputable section

/-- Site multiplication *after* taking the full exterior derivative. -/
def naiveWeightedD (N : ℕ) (w : ArchiveRolePhaseGroup N → ℝ)
    (ψ : ArchiveCochain N) : ArchiveCochain N :=
  fun p => Real.sqrt (w p.1) * dForward N ψ p

namespace WeightedExterior

variable {N : ℕ}

/-- The CAR row with a fixed outgoing label has at most one incoming label. -/
private theorem direction (r : Role) (ψ : ArchiveCochain N)
    (x : ArchiveRolePhaseGroup N) (S : ArchiveFockState) :
    forwardCreateDirection N r ψ (x, S) =
      if S r = true then jwPhase S r *
        forwardDifference N r (fun y => ψ (y, Function.update S r false)) x
      else 0 := by
  classical
  unfold forwardCreateDirection
  by_cases h : S r = true
  · rw [Finset.sum_eq_single (Function.update S r false)]
    · have hc : carCreate r S (Function.update S r false) = jwPhase S r := by
        exact if_pos ⟨h, Function.update_self .., fun _ ht => Function.update_of_ne ht _ _⟩
      rw [hc, if_pos h]
    · intro T _ hT
      have hc : carCreate r S T = 0 := by
        unfold carCreate carAnnihilate
        apply if_neg
        rintro ⟨_, h0, hrest⟩
        apply hT
        funext t
        by_cases ht : t = r
        · simp [ht, h0]
        · exact (hrest t ht).trans (Function.update_of_ne ht _ _).symm
      rw [hc, zero_mul]
    · simp
  · simp [carCreate, carAnnihilate, h]

/-- Occupation of the two distinguished roles. -/
def pair (a b : Role) : ArchiveFockState :=
  fun r => decide (r = a ∨ r = b)

private theorem signs : ∀ a b : Role, a ≠ b →
    fockDegree (pair a b) = 2 ∧ jwSignInt (pair a b) a ≠ 0 ∧
    jwSignInt (pair a b) b = -jwSignInt (pair a b) a := by
  decide

private theorem singleton (ψ : ArchiveCochain N) (x : ArchiveRolePhaseGroup N)
    (a : Role) :
    dForward N ψ (x, fockSingletonState a) =
      forwardDifference N a (fun y => ψ (y, fockVacuumState)) x := by
  have h0 : Function.update (fockSingletonState a) a false = fockVacuumState := by
    funext r
    by_cases h : r = a <;> simp [fockSingletonState, fockVacuumState, h]
  have h1 : ∀ r : Role, jwSignInt (fockSingletonState r) r = 1 := by decide
  unfold dForward
  rw [Finset.sum_eq_single a]
  · rw [direction, h0, jwPhase_eq_intCast, h1]
    simp [fockSingletonState]
  · intro r _ h
    simp [direction, fockSingletonState, h]
  · simp

private theorem two_roles (ψ : ArchiveCochain N) (x : ArchiveRolePhaseGroup N)
    {a b : Role} (hab : a ≠ b) :
    dForward N ψ (x, pair a b) = (jwSignInt (pair a b) a : ℝ) *
      (forwardDifference N a (fun y => ψ (y, fockSingletonState b)) x -
       forwardDifference N b (fun y => ψ (y, fockSingletonState a)) x) := by
  classical
  have ha : Function.update (pair a b) a false = fockSingletonState b := by
    funext r
    by_cases h : r = a <;> simp [pair, fockSingletonState, h, hab]
  have hb : Function.update (pair a b) b false = fockSingletonState a := by
    funext r
    by_cases h : r = b <;> simp [pair, fockSingletonState, h, Ne.symm hab]
  unfold dForward
  rw [← Finset.sum_subset (Finset.subset_univ ({a, b} : Finset Role))]
  · rw [Finset.sum_pair hab, direction, direction, ha, hb,
        jwPhase_eq_intCast, jwPhase_eq_intCast, (signs a b hab).2.2]
    rw [if_pos (show pair a b a = true by simp [pair]),
        if_pos (show pair a b b = true by simp [pair]), Int.cast_neg, neg_mul, mul_sub,
        sub_eq_add_neg]
  · intro r _ hr
    simp only [Finset.mem_insert, Finset.mem_singleton] at hr
    simp [direction, pair, hr]

/-- Evaluate the entire square on the unit scalar at the first neighbour. -/
theorem probe (w : ArchiveRolePhaseGroup N → ℝ) (x : ArchiveRolePhaseGroup N)
    {a b : Role} (hab : a ≠ b) :
    let ψ := scalarCochain N (fun y => if y = roleTranslatePlus N a x then 1 else 0)
    naiveWeightedD N w (naiveWeightedD N w ψ) (x, pair a b) =
      (jwSignInt (pair a b) a : ℝ) * forwardDifferenceScale N ^ 2 *
        Real.sqrt (w x) * (Real.sqrt (w x) - Real.sqrt (w (roleTranslatePlus N a x))) := by
  haveI : Fact (1 < archiveFibers N) := ⟨by unfold archiveFibers; omega⟩
  have h0 : x ≠ roleTranslatePlus N a x := by
    intro h
    simpa [roleTranslatePlus_apply, roleStep] using congrFun h a
  have h1 : roleTranslatePlus N b x ≠ roleTranslatePlus N a x := by
    intro h
    simpa [roleTranslatePlus_apply, roleStep, hab] using congrFun h a
  have h2 : roleTranslatePlus N b (roleTranslatePlus N a x) ≠ roleTranslatePlus N a x := by
    intro h
    simpa [roleTranslatePlus_apply, roleStep] using congrFun h b
  have h3 : roleTranslatePlus N a (roleTranslatePlus N b x) ≠ roleTranslatePlus N a x := by
    intro h
    simpa [roleTranslatePlus_apply, roleStep, Ne.symm hab] using congrFun h b
  dsimp only
  rw [naiveWeightedD, two_roles _ _ hab]
  simp only [naiveWeightedD, singleton, scalarCochain, vacuumFockState,
    forwardDifference_apply, if_true, if_neg h0, if_neg h1, if_neg h2, if_neg h3]
  ring

end WeightedExterior

open WeightedExterior in
/-- D0-ARCHIVE-NAIVE-WEIGHTED-CAR-DEGREE-LEAKAGE-NOGO-001.

At every archive level an everywhere positive nonconstant site weight makes
the square of √w d nonzero from degree zero to degree two. -/
theorem archive_naive_weighted_degree_leakage_nogo_owner
    (N : ℕ) (w : ArchiveRolePhaseGroup N → ℝ)
    (hw : ∀ x, 0 < w x) (hne : ¬ ∀ x y, w x = w y) :
    ∃ (ψ : ArchiveCochain N) (x : ArchiveRolePhaseGroup N) (S : ArchiveFockState),
      HomogeneousCochain N 0 ψ ∧ fockDegree S = 2 ∧
      naiveWeightedD N w (naiveWeightedD N w ψ) (x, S) ≠ 0 := by
  have h := mt (phaseInvariant_iff_constant N w).mp hne
  push Not at h
  obtain ⟨a, x, ha⟩ := h
  obtain ⟨b, hb⟩ := exists_ne a
  obtain ⟨hdeg, hsign, _⟩ := signs a b (Ne.symm hb)
  let ψ := scalarCochain N (fun y => if y = roleTranslatePlus N a x then 1 else 0)
  refine ⟨ψ, x, pair a b, ?_, hdeg, ?_⟩
  · intro y S hS
    apply if_neg
    rintro rfl
    exact hS (by decide)
  · have hL : forwardDifferenceScale N ≠ 0 := by
      unfold forwardDifferenceScale archiveFibers
      positivity
    have hs : (jwSignInt (pair a b) a : ℝ) ≠ 0 := by exact_mod_cast hsign
    have hd : Real.sqrt (w x) ≠ Real.sqrt (w (roleTranslatePlus N a x)) :=
      mt (Real.sqrt_inj (hw _).le (hw _).le).mp (Ne.symm ha)
    rw [show naiveWeightedD N w (naiveWeightedD N w ψ) (x, pair a b) = _ from
      probe w x (Ne.symm hb)]
    exact mul_ne_zero (mul_ne_zero (mul_ne_zero hs (pow_ne_zero _ hL))
      (Real.sqrt_pos.mpr (hw _)).ne') (sub_ne_zero.mpr hd)

end
end D0.Geometry
