import D0.Foundation.VerificationCore
import D0.Foundation.EndogenousActionQuantum

/- The logical boundary of a paid distinction. Outcomes can be recorded values
   or, in a different protocol, readout laws. No collection of amplitudes,
   physical observability of invoices, or physical price is postulated. -/
namespace D0.PaidExistence
open D0.Foundation.EmpiricalTheoryFactorization
open D0.Foundation.VerificationCore
open D0.Foundation.VerifiabilityNecessity
open D0.Foundation.EndogenousActionQuantum

variable {F : FutureExecution}

/-- A change of the abstract verified state costs a positive amount exactly
    when some legal finite continuation distinguishes the two states.
    The forward direction only uses zero price for the identity. -/
theorem paid_iff_future_witness (E : TheoryVerification F.futureEmpiricalTheory)
    (A : ActionProtocol E.protocol) (x y : F.State) :
    0 < A.action (representedState E x) (representedState E y) ↔
      ∃ (w : List F.Action) (q : F.Test), F.profile x w q ≠ F.profile y w q := by
  constructor
  · intro h
    by_contra hn
    have hp : F.profile x = F.profile y := by
      funext w q
      by_contra hne
      exact hn ⟨w, q, hne⟩
    rw [(representedState_eq_iff E x y).mpr hp, A.action_refl] at h
    exact (lt_irrefl _ h)
  · rintro ⟨w, q, h⟩
    have hne : representedState E x ≠ representedState E y := by
      intro heq
      exact h (congrFun (congrFun ((representedState_eq_iff E x y).mp heq) w) q)
    exact lt_of_lt_of_le zero_lt_one (A.action_nontrivial _ _ hne)

/-- At a fixed tariff, the price of a single verified transition factors
    through BOTH endpoint profiles. This does not sum the work of a path. -/
theorem fixed_bill_same_observations (E : TheoryVerification F.futureEmpiricalTheory)
    (A : ActionProtocol E.protocol) {x x' y y' : F.State}
    (hx : F.profile x = F.profile x') (hy : F.profile y = F.profile y') :
    A.action (representedState E x) (representedState E y) =
    A.action (representedState E x') (representedState E y') := by
  rw [(representedState_eq_iff E x x').mpr hx, (representedState_eq_iff E y y').mpr hy]

/-- An internal readout of a retained event has a finite distinguishing test
    whenever its value changes. No uniform bound on the test length is used. -/
theorem receipt_has_witness (E : TheoryVerification F.futureEmpiricalTheory)
    {Y : Type} (read : E.protocol.Record → Y) {x y : F.State}
    (different : read (representedRecord E x) ≠ read (representedRecord E y)) :
    ∃ (w : List F.Action) (q : F.Test), F.profile x w q ≠ F.profile y w q := by
  by_contra no
  apply different
  apply congrArg read
  apply (representedRecord_eq_iff E x y).mpr
  funext w q
  by_contra h
  exact no ⟨w, q, h⟩

/-- The observation required on the physical side is a common reference and
    a moved outlet. Neither readout has to return the price itself. -/
theorem same_stage_strength (E : TheoryVerification F.futureEmpiricalTheory)
    (reference moved : E.protocol.Record → ℝ) (strength : F.State → ℝ)
    (positive : ∀ s, 0 < reference (representedRecord E s))
    (same_channel : ∀ s, moved (representedRecord E s) =
                       reference (representedRecord E s) * strength s)
    {x y : F.State} (same : F.profile x = F.profile y) :
    strength x = strength y := by
  have hr := (representedRecord_eq_iff E x y).mpr same
  apply mul_left_cancel₀ (ne_of_gt (positive x))
  calc
    _ = moved (representedRecord E x) := (same_channel x).symm
    _ = reference (representedRecord E x) * strength y := by
      rw [hr, same_channel]

/-- A positive assignment on a raw bit can differ while every allowed future
    test gives the same answer. The assignment is no retained physical fact. -/
def rawBill (F : FutureExecution) (s : F.uncoupledCenter.State) : Nat :=
  if (show F.State × Bool from s).2 then 2 else 1

theorem unverified_label (F : FutureExecution) (x : F.State) :
    0 < rawBill F (x,false) ∧ 0 < rawBill F (x,true) ∧
    rawBill F (x,false) ≠ rawBill F (x,true) ∧
    F.uncoupledCenter.profile (x,false) = F.uncoupledCenter.profile (x,true) :=
  ⟨Nat.zero_lt_succ 0, Nat.zero_lt_succ 1, (by decide : (1 : Nat) ≠ 2),
     F.uncoupledCenter_profile_independent x false true⟩

/- A stage test at two actual vertex degrees. Normalize each addressed input
   before averaging. The weighting can be arbitrary but must be common. -/
noncomputable def movedPart (A g : ℝ) : ℝ := g / (A + g)

noncomputable def discrepancy (A g : ℝ) : ℝ :=
  (A+1)^2 / A * (movedPart A g - movedPart A 1)

theorem gap_identity (A B g : ℝ) (ha : 0 < A) (hb : 0 < B) (hg : 0 ≤ g) :
    discrepancy A g - discrepancy B g =
    (A-B)*(g-1)^2/((A+g)*(B+g)) := by
  unfold discrepancy movedPart
  have ha' : 0 < A + g := by positivity
  have hb' : 0 < B + g := by positivity
  field_simp
  ring

theorem two_degrees {ι : Type} [Fintype ι] (A B : ℝ) (hb : 0 < B) (hab : B < A)
    (w g : ι → ℝ) (hw : ∀ i, 0 < w i) (hg : ∀ i, 0 ≤ g i)
    (ha0 : ∑ i, w i * (movedPart A (g i) - movedPart A 1) = 0)
    (hb0 : ∑ i, w i * (movedPart B (g i) - movedPart B 1) = 0) :
    ∀ i, g i = 1 := by
  have ha := lt_trans hb hab
  have hgap : ∑ i, w i * ((A - B) * (g i - 1)^2 / ((A+g i)*(B+g i))) = 0 := by
    calc
      _ = ∑ i, w i * (discrepancy A (g i) - discrepancy B (g i)) := by
        apply Finset.sum_congr rfl
        intro i _
        rw [gap_identity A B (g i) ha hb (hg i)]
      _ = (A+1)^2 / A * (∑ i, w i * (movedPart A (g i) - movedPart A 1)) -
          (B+1)^2 / B * (∑ i, w i * (movedPart B (g i) - movedPart B 1)) := by
        rw [Finset.mul_sum, Finset.mul_sum, ← Finset.sum_sub_distrib]
        apply Finset.sum_congr rfl
        intro i _
        unfold discrepancy
        ring
      _ = 0 := by rw [ha0, hb0, mul_zero, mul_zero, sub_zero]
  have hn : ∀ i ∈ Finset.univ, 0 ≤ w i * ((A - B) * (g i - 1)^2 / ((A+g i)*(B+g i))) := by
    intro i _
    have h := hw i
    have h' := hg i
    have h'' := sub_pos.mpr hab
    positivity
  intro i
  have hz := (Finset.sum_eq_zero_iff_of_nonneg hn).mp hgap i (Finset.mem_univ i)
  by_contra h
  have hi := hw i
  have hgi := hg i
  have hpos := sub_pos.mpr hab
  have h2 : 0 < (g i - 1)^2 := sq_pos_of_ne_zero (sub_ne_zero.mpr h)
  exact (ne_of_gt (show 0 < w i * ((A - B) * (g i - 1)^2 / ((A+g i)*(B+g i))) by positivity)) hz

#print axioms paid_iff_future_witness
#print axioms fixed_bill_same_observations
#print axioms gap_identity
#print axioms two_degrees
#print axioms receipt_has_witness
#print axioms same_stage_strength
#print axioms unverified_label
end D0.PaidExistence
