import GRFinish
import D0.GRClosure.GRFinishWiring

/- Cross-version compatibility test only.
GRFinish and D0GRExecution from 1cc7a6992. GRFinishWiring from 49a73abd4.
Use exactly the field data, actual gain, both signs, full question type and both limits.
The constructed family is not asserted to be the physical family of section 7. -/

set_option autoImplicit false

namespace Audit21
open D0.GRClosure Filter Topology
noncomputable section

def toReading (q : FiniteReading) : D0.GRFinish.Reading :=
  ⟨q.size, q.left, q.right, q.last⟩

theorem compatible (q : FiniteReading) : (toReading q).possible ↔ q.possible :=
  (D0GRExecution.first_reading_iff q.left q.right q.last).trans
    (finiteReading_possible_iff_bound q).symm

def toStage (s : Stage) : D0.GRFinish.Stage where
  V := s.V
  W := s.W
  paid := s.paid
  source := s.source
  gain := s.gain
  project := s.project
  lift := s.lift

abbrev Wired := wiredCompactCurved4DFamily

def target : D0.GRFinish.Family where
  Tape := Wired.Tape
  Field := Wired.Field
  issued := Wired.issued
  liftCandidate := Wired.liftCandidate
  tends := Wired.tends
  curved := Wired.curved
  equation := Wired.equation
  extraCopies := Wired.extraCopies
  question := fun t n c i b => toReading (Wired.question t n c i b)
  stage := fun t n => toStage (Wired.stage t n)

theorem limits : target.Limits :=
  ⟨wiredCompactCurved4D_limits.inhabited,
   wiredCompactCurved4D_limits.offShell,
   wiredCompactCurved4D_limits.count,
   wiredCompactCurved4D_limits.forward,
   wiredCompactCurved4D_limits.backward⟩

theorem work : target.Work :=
  ⟨wiredCompactCurved4D_work.positive,
   wiredCompactCurved4D_work.right,
   wiredCompactCurved4D_work.residual⟩

theorem adm : target.Admission := by
  constructor
  · intro t ht n c i b
    exact (compatible (Wired.question t n c i b)).mpr
      (wiredCompactCurved4D_admission.required t ht n c i b)
  · intro t hc h
    apply wiredCompactCurved4D_admission.allowed t hc
    intro n c i b
    exact (compatible (Wired.question t n c i b)).mp (h n c i b)

theorem original_consumer : target.Conclusion :=
  D0.GRFinish.Family.sameFamily target limits adm work

/-- No extra discriminatory power in the 74 indices or the signs in this instance. -/
theorem single_probe (t : VaryingCurvedTape42) (n : ℕ)
    (c : Fin 1) (i : Fin 74) (b : Bool) :
    (target.question t n c i b).possible ↔ ‖t.seq n‖ ≤ 1 / ((n : ℝ) + 1) :=
  (compatible (stageNormReading t n)).trans
    ((finiteReading_possible_iff_bound _).trans (stageNormReading_bound_iff t n))

theorem all_from_one (t : VaryingCurvedTape42) (i : Fin 74) (b : Bool) :
    target.tests t D0.GRFinish.Reading.possible ↔
      ∀ n, (target.question t n (0 : Fin 1) i b).possible := by
  refine ⟨fun h n => h n (0 : Fin 1) i b, ?_⟩
  intro h n c j d
  exact (single_probe t n c j d).mpr ((single_probe t n 0 i b).mp (h n))

abbrev Record := (ℕ → D0.GRFinish.Stage) ×
  (ℕ → Fin 1 → Fin 74 → Bool → D0.GRFinish.Reading)

def record (t : VaryingCurvedTape42) : Record :=
  ⟨target.stage t, target.question t⟩

def tape (p : ℕ → BrinkmannChart) (r : ℝ) : VaryingCurvedTape42 :=
  ⟨fun _ => 0, p, r⟩

theorem same_observations (p : ℕ → BrinkmannChart) (r s : ℝ) :
    record (tape p r) = record (tape p s) := rfl

theorem realized (p : ℕ → BrinkmannChart) (r : ℝ) :
    target.issued (tape p r) ∧ target.tends (tape p r) ((0 : Fin 42 → ℝ), r) ∧
    target.solves ((0 : Fin 42 → ℝ), r) ∧ target.stationary (tape p r) := by
  have h : target.issued (tape p r) := by
    intro n
    change ‖(0 : Fin 42 → ℝ)‖ ≤ 1 / ((n : ℝ) + 1)
    rw [norm_zero]
    positivity
  exact ⟨h, ⟨tendsto_const_nhds, rfl⟩, fun _ => rfl, original_consumer.2.1 _ h⟩

/-- Even complete Stage and Reading histories cannot recover the curvature flag.
    No assertion is made about an augmented record that explicitly includes curv. -/
theorem no_decoder :
    ¬ ∃ D : Record → Prop, ∀ (t : VaryingCurvedTape42) (x : CurvedField42),
      target.issued t → target.tends t x → target.solves x → target.stationary t →
        (D (record t) ↔ target.curved x) := by
  rintro ⟨D, spec⟩
  let p : ℕ → BrinkmannChart := fun _ => brinkmannChartZero
  have s (r : ℝ) : D (record (tape p r)) ↔ r ≠ 0 := by
    obtain ⟨issued, tends, solves, st⟩ := realized p r
    exact spec _ _ issued tends solves st
  have d := (s 1).mpr one_ne_zero
  rw [same_observations p 1 0] at d
  exact (s 0).mp d rfl

/-- The new gate really is stronger than the old limiting gate, even for
    stationary tapes converging to a curved solution. -/
def pulse : VaryingCurvedTape42 :=
  ⟨fun n => if n = 1 then (fun _ => 1) else 0, fun _ => brinkmannChartZero, 1⟩

theorem changed_gate :
    compactCurved4DFamily.issued pulse ∧ ¬ target.issued pulse ∧
    target.tends pulse ((0 : Fin 42 → ℝ), 1) ∧ target.stationary pulse := by
  have h : Tendsto pulse.seq atTop (𝓝 0) := by
    apply (tendsto_const_nhds (x := (0 : Fin 42 → ℝ))).congr'
    filter_upwards [eventually_gt_atTop (1 : ℕ)] with n hn
    simp [pulse, ne_of_gt hn]
  refine ⟨h, ?_, ⟨h, rfl⟩, compactCurved4D_realization.2.1 pulse h⟩
  intro issued
  have le : ‖pulse.seq 1‖ ≤ 1 / ((1 : ℝ) + 1) := by
    simpa using (show ‖pulse.seq 1‖ ≤ 1 / ((↑(1 : ℕ) : ℝ) + 1) from issued 1)
  have bad := (norm_le_pi_norm (pulse.seq 1) (0 : Fin 42)).trans le
  norm_num [pulse] at bad

#print axioms changed_gate
#print axioms original_consumer
#print axioms all_from_one
#print axioms no_decoder

end
end Audit21
