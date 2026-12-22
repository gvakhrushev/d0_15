import D0GRExecution

/-!
Conditional consumer of §7 on one declared regular family. The three arguments of
`sameFamily` are proof obligations. In particular this file does not construct the
physical family, identify its measurements, or formalize the analytic GR limit.
A tape is a whole refining history. Its domain includes the off-shell probes.
-/
namespace D0.GRFinish

open Filter Topology D0GRExecution

structure Reading where
  size : ℕ
  left : Finset (Fin size)
  right : Finset (Fin size)
  last : Finset (Fin size)

def Reading.possible (q : Reading) := registersBefore q.left q.right q.last
def Reading.bound (q : Reading) :=
  q.left.card ≤ q.right.card + q.last.card ∧ q.right.card ≤ q.left.card + q.last.card

/-- Norms and independent directions can change with the refinement.
The physical space includes any extra independent apparatus variations. -/
structure Stage where
  V : Type
  W : Type
  [nv : NormedAddCommGroup V]
  [mv : NormedSpace ℝ V]
  [nw : NormedAddCommGroup W]
  [mw : NormedSpace ℝ W]
  paid : V →L[ℝ] ℝ
  source : W →L[ℝ] ℝ
  gain : ℝ
  project : V →L[ℝ] W
  lift : W →L[ℝ] V

attribute [instance] Stage.nv Stage.mv Stage.nw Stage.mw

noncomputable def Stage.normalized (s : Stage) := s.gain⁻¹ • s.paid
noncomputable def Stage.pull (s : Stage) := s.source.comp s.project

/-- One interval from disclosure to delivery on the stage whose normalized
variation is being estimated. The joint reading and contractivity are physical
inputs. The last field supplies the analytic estimate *after* calibration.
The first tariff can remain unknown. -/
structure PaidInterval (stage : Stage) (error : ℝ) where
  steps : ℕ
  names : ℕ
  mass : Fin (names + 1) → ℝ
  gross : Fin (steps + 1) → Fin (names + 1) → ℝ
  start : Fin (steps + 1) → Fin (names + 1) → ℝ
  finish : Fin (steps + 1) → Fin (names + 1) → ℝ
  power : Fin (steps + 1) → Fin (names + 1) → ℝ
  positive : ∀ i, 0 < mass i
  total : ∑ i, mass i = 1
  occupied : ∀ t i, 0 < gross t i
  code : ∀ t, ∑ i, gross t i ≤ 1
  lowerStart : ∀ t i, mass i ≤ start t i
  lowerFinish : ∀ t i, mass i ≤ finish t i
  price : ∀ t i, power t i = gross t i ^ 2 / (start t i * finish t i)
  delay : ℝ
  early : ℝ
  w : ℝ
  b : ℝ
  v : ℝ
  first : ℝ
  opened : ℝ
  again : ℝ
  delivered : ℝ
  posDelay : 0 < delay
  posEarly : 0 < early
  posFirst : 0 < first
  overlap : w / first = delay ∧ w / opened = delay ∧ b / opened = early ∧
    b / again = early ∧ v / again = delay ∧ v / delivered = delay
  normalized : ∀ i, mass i * (opened * ∏ t, power t i) / delivered = mass i
  x : ℝ
  y : ℝ
  s : ℝ
  p : ℝ
  d : ℝ
  contraction :
    (∀ t i, gross t i = mass i ∧ start t i = mass i ∧ finish t i = mass i) →
    ∀ a : ℝ, d + 2*a*(-p*x+s*y) + a^2 ≤ 1+a^2
  estimate :
    (∀ t i, gross t i = mass i ∧ start t i = mass i ∧ finish t i = mass i) →
    s*y = p*x → ‖stage.normalized - stage.pull‖ ≤ error

theorem PaidInterval.bound {stage : Stage} {error : ℝ} (c : PaidInterval stage error) :
    ‖stage.normalized - stage.pull‖ ≤ error := by
  obtain ⟨h₁,h₂,h₃,h₄,h₅,h₆⟩ := c.overlap
  obtain ⟨ho,_,_,hf⟩ := two_paid_calls c.posDelay c.posEarly h₁ h₂ h₃ h₄ h₅ h₆
  have paid := paid_interval c.mass c.gross c.start c.finish c.power c.positive c.total
    c.occupied c.code c.lowerStart c.lowerFinish c.price (ho ▸ c.posFirst : 0 < c.opened)
    (ho.symm.trans hf) c.normalized
  exact c.estimate paid (hidden_child c.x c.y c.s c.p c.d (c.contraction paid))

structure Family where
  Tape : Type
  Field : Type
  issued : Tape → Prop
  liftCandidate : Tape → Prop
  tends : Tape → Field → Prop
  curved : Field → Prop
  equation : Field → Fin 42 → Prop
  extraCopies : Tape → ℕ → ℕ
  question : ∀ t n, Fin (extraCopies t n + 1) → Fin 74 → Bool → Reading
  stage : Tape → ℕ → Stage

namespace Family
variable (F : Family)

def solves (x : F.Field) := ∀ i, F.equation x i

def tests (t : F.Tape) (p : Reading → Prop) :=
  ∀ n c i sign, p (F.question t n c i sign)

/-- Both signs, on every copy. Finite capacity is consumed in both directions. -/
theorem capacity (t : F.Tape) :
    F.tests t Reading.possible ↔ F.tests t Reading.bound := by
  have eq : Reading.possible = Reading.bound := by
    funext q
    apply propext
    constructor
    · intro real
      exact contact_bound q.left q.right q.last
        ((register_contact q.left q.right q.last).mp real)
    · exact (first_reading_iff q.left q.right q.last).mpr
  rw [eq]

/-- The residual cannot be hidden by a growing inverse. -/
def small (t : F.Tape) (u : ∀ n, (F.stage t n).V →L[ℝ] ℝ) :=
  Tendsto (fun n => (1 + ‖(F.stage t n).lift‖) * ‖u n‖) atTop (𝓝 0)

def stationary (t : F.Tape) := F.small t (fun n => (F.stage t n).normalized)

/-- Mathematical input from §7, including the reduction of the internal rows.
The converse supplies a candidate, without presuming that it can be issued. -/
structure Limits : Prop where
  inhabited : ∃ x, F.curved x ∧ F.solves x
  offShell : ∃ t x, F.tends t x ∧ ¬ F.solves x
  count : ∀ t, F.tests t Reading.bound → F.small t (fun n => (F.stage t n).pull)
  forward : ∀ t x, F.tends t x →
    Tendsto (fun n => ‖(F.stage t n).source‖) atTop (𝓝 0) → F.solves x
  backward : ∀ x, F.solves x →
    ∃ t, F.liftCandidate t ∧ F.tends t x ∧ F.tests t Reading.bound

/-- Admission in the chosen sector, including the actual return and the
converse allocation. No quantification over competing apparatus designs. -/
structure Admission : Prop where
  required : ∀ t, F.issued t → F.tests t Reading.possible
  allowed : ∀ t, F.liftCandidate t → F.tests t Reading.possible → F.issued t

/-- Full off-shell covectors, before dropping any independent direction. -/
structure Work : Prop where
  positive : ∀ t n, 0 < (F.stage t n).gain
  right : ∀ t n, Function.RightInverse (F.stage t n).lift (F.stage t n).project
  residual : ∀ t, F.small t (fun n => (F.stage t n).normalized - (F.stage t n).pull)

/-- Consequence of B. The estimate concerns the entire covector in the declared
norm. There is no assumption of exact equality at any finite stage. -/
theorem transfer (work : F.Work) (t : F.Tape) :
    F.stationary t ↔ F.small t (fun n => (F.stage t n).pull) := by
  have err := work.residual t
  constructor <;> intro h <;> unfold stationary small at * <;>
    refine squeeze_zero (fun n => by positivity) (fun n => ?_) (by simpa only [add_zero] using h.add err)
  · rw [← mul_add]
    exact mul_le_mul_of_nonneg_left (norm_le_norm_add_norm_sub _ _) (by positivity)
  · rw [← mul_add]
    exact mul_le_mul_of_nonneg_left (norm_le_norm_add_norm_sub' _ _) (by positivity)

theorem recoverSource (work : F.Work) (t : F.Tape) (h : F.stationary t) :
    Tendsto (fun n => ‖(F.stage t n).source‖) atTop (𝓝 0) := by
  refine squeeze_zero (fun _ => norm_nonneg _) (fun n => ?_) ((F.transfer work t).mp h)
  let s := F.stage t n
  have right : s.pull.comp s.lift = s.source :=
    ContinuousLinearMap.ext fun x => congrArg s.source (work.right t n x)
  calc
    ‖s.source‖ = ‖s.pull.comp s.lift‖ := congrArg norm right.symm
    _ ≤ ‖s.pull‖ * ‖s.lift‖ := s.pull.opNorm_comp_le s.lift
    _ ≤ (1 + ‖s.lift‖) * ‖s.pull‖ := by
      rw [mul_comm]
      exact mul_le_mul_of_nonneg_right (by simp) (norm_nonneg _)

/-- A fixed endpoint for the comparison route. `issued` must be justified
independently of `solves`. Independent review checks actual instantiation. -/
def Conclusion :=
  (∀ t n, 0 < (F.stage t n).gain) ∧
  (∀ t, F.issued t → F.stationary t) ∧
  (∃ t x, F.tends t x ∧ ¬ F.solves x ∧ ¬ F.stationary t) ∧
  (∃ t x, F.issued t ∧ F.tends t x ∧ F.curved x ∧ F.solves x) ∧
  ∀ x, F.solves x ↔ ∃ t, F.issued t ∧ F.tends t x ∧ F.stationary t

theorem sameFamily (limits : F.Limits) (admission : F.Admission) (work : F.Work) :
    F.Conclusion := by
  have paid (t : F.Tape) (h : F.issued t) : F.stationary t :=
    (F.transfer work t).mpr (limits.count t ((F.capacity t).mp (admission.required t h)))
  have lift (x : F.Field) (h : F.solves x) : ∃ t, F.issued t ∧ F.tends t x := by
    obtain ⟨t, candidate, tends, count⟩ := limits.backward x h
    exact ⟨t, admission.allowed t candidate ((F.capacity t).mpr count), tends⟩
  refine ⟨work.positive, paid, ?_, ?_, fun x => ⟨?_, ?_⟩⟩
  · obtain ⟨t, x, tends, fails⟩ := limits.offShell
    exact ⟨t, x, tends, fails, fun h => fails (limits.forward t x tends (F.recoverSource work t h))⟩
  · obtain ⟨x, curved, sol⟩ := limits.inhabited
    obtain ⟨t, issued, tends⟩ := lift x sol
    exact ⟨t, x, issued, tends, curved, sol⟩
  · intro sol
    obtain ⟨t, issued, tends⟩ := lift x sol
    exact ⟨t, issued, tends, paid t issued⟩
  · rintro ⟨t, _, tends, stat⟩
    exact limits.forward t x tends (F.recoverSource work t stat)

/-- The specific §7.7с.2 route to the same conclusion. Supplying a direct
`Work` proof to `sameFamily` remains sufficient on a different route. -/
theorem fromPaidCalls (limits : F.Limits) (admission : F.Admission)
    (positive : ∀ t n, 0 < (F.stage t n).gain)
    (right : ∀ t n, Function.RightInverse (F.stage t n).lift (F.stage t n).project)
    (error : F.Tape → ℕ → ℝ)
    (calls : ∀ t n, PaidInterval (F.stage t n) (error t n))
    (decay : ∀ t, Tendsto (fun n => (1 + ‖(F.stage t n).lift‖) * error t n) atTop (𝓝 0)) :
    F.Conclusion := by
  apply F.sameFamily limits admission
  refine ⟨positive, right, fun t => ?_⟩
  unfold small
  exact squeeze_zero (fun n => by positivity)
    (fun n => mul_le_mul_of_nonneg_left (calls t n).bound (by positivity)) (decay t)

end Family
end D0.GRFinish
