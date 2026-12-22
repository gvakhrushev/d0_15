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

/-- The chosen input at each actual address is either the first bit or the
whole delayed output. Both forms are measured on the same two sets of names. -/
def Reading.accepts (q : Reading) : Option (DelayedRecord (Fin q.size)) → Prop
  | none => q.possible
  | some d => d.possible q.left q.right q.last

theorem Reading.accepts_iff (q : Reading) (d : Option (DelayedRecord (Fin q.size))) :
    q.accepts d ↔ q.possible := by
  cases d with
  | none => exact Iff.rfl
  | some d => exact delayed_first_iff d q.left q.right q.last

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

/-- Two ways to compute a sum on the occupied inputs of a stage.
The data in each constructor may depend on the address. Only the two
orders of an individual receipt share an owner. The second calculation
charges the full input and subtracts the names that did not move. -/
inductive Charge : ℝ → ℝ → Prop where
  | pair {X : Type} [Fintype X] [DecidableEq X]
      (p : Equiv.Perm X) (hold : X → X → X) (fee : X → X → ℝ) (J K : ℝ)
      (ready : ∀ x, fee x x = 0)
      (same : ∀ a b, a ≠ b → hold a b = hold b a)
      (issued : ∀ a b, a ≠ b → hold a b = a ∨ hold a b = b)
      (cost : ∀ a b, a ≠ b → fee a b = if hold a b = a then K else J) :
      Charge ((∑ x, fee (p x) x) + ∑ y, fee (p.symm y) y)
        (((Finset.univ.filter (fun x => p x ≠ x)).card : ℝ) * (J + K))
  | word {ι X Y : Type} [Fintype ι] [DecidableEq ι]
      (i k : ι) (fee : (ι → Bool) → ℝ) (T : Finset Y) (second : Y → ι → Bool)
      (S : Finset X) (word : X → Bool → ι → Bool) (free : ∀ x b, word x b k = b) :
      Charge ((∑ y ∈ T, ∑ u : ι → Bool, fee (physical_first i k u (second y))) -
        ∑ x ∈ S, ∑ b : Bool, fee (physical_first i k (word x b) (word x b)))
        (T.card * (∑ u : ι → Bool, fee u) -
          (2 * (S.card : ℝ)) * ((fee (fun _ => false) +
            fee (fun j => if j = i then true else false)) / 2))

theorem Charge.eq {a b : ℝ} (c : Charge a b) : a = b := by
  cases c with
  | pair p hold fee J K ready same issued cost =>
    exact paired_active_charge p fee J K ready fun a b h =>
      one_paid_name h hold (same a b h) (issued a b h) fee J K
        (cost a b h) (cost b a h.symm)
  | @word ι X Y _ _ i k fee T second S word free =>
    have total (y : Y) : (∑ u : ι → Bool, fee (physical_first i k u (second y))) =
        ∑ u : ι → Bool, fee u := by
      let e : Equiv.Perm (ι → Bool) :=
        ⟨fun u => physical_first i k u (second y), fun u => physical_first i k u (second y),
          fun u => returned_first i k u (second y), fun u => returned_first i k u (second y)⟩
      exact Equiv.sum_comp e fee
    rw [fixed_charge i k fee S word free]
    simp_rw [total]
    simp

/-- Keep every common term, including the first payment. Each additional
charge multiplies the same physical direction on the two sides. Signed
directions allow both endpoints of a variation and apparatus reactions. -/
inductive Stage.Account (s : Stage) : (s.V →L[ℝ] ℝ) → (s.V →L[ℝ] ℝ) → Prop where
  | common (u : s.V →L[ℝ] ℝ) : s.Account u u
  | add {u v : s.V →L[ℝ] ℝ} {a b : ℝ} (prev : s.Account u v) (c : Charge a b)
      (direction : s.V →L[ℝ] ℝ) : s.Account (u + a • direction) (v + b • direction)

theorem Stage.Account.eq {s : Stage} {u v : s.V →L[ℝ] ℝ} (h : s.Account u v) : u = v := by
  induction h with
  | common => rfl
  | add _ c _ ih => rw [ih, c.eq]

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
    exact propext (first_reading_iff q.left q.right q.last)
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

/-- Use the actual receiver on each probe and a priced sum on each stage.
The analytic estimate is needed on the computed sum, with the original gain.
The right to make these readings in both directions is still physical input. -/
theorem fromReceipts (limits : F.Limits)
    (port : ∀ t n c i sign, Option (DelayedRecord (Fin (F.question t n c i sign).size)))
    (required : ∀ t, F.issued t →
      ∀ n c i sign, (F.question t n c i sign).accepts (port t n c i sign))
    (allowed : ∀ t, F.liftCandidate t →
      (∀ n c i sign, (F.question t n c i sign).accepts (port t n c i sign)) → F.issued t)
    (positive : ∀ t n, 0 < (F.stage t n).gain)
    (right : ∀ t n, Function.RightInverse (F.stage t n).lift (F.stage t n).project)
    (error : F.Tape → ℕ → ℝ)
    (sum : ∀ t n, (F.stage t n).V →L[ℝ] ℝ)
    (account : ∀ t n, (F.stage t n).Account (F.stage t n).paid (sum t n))
    (estimate : ∀ t n, ‖(F.stage t n).gain⁻¹ • sum t n - (F.stage t n).pull‖ ≤ error t n)
    (decay : ∀ t, Tendsto (fun n => (1 + ‖(F.stage t n).lift‖) * error t n) atTop (𝓝 0)) :
    F.Conclusion := by
  apply F.sameFamily limits
  · exact ⟨fun t ht n c i sign => ((F.question t n c i sign).accepts_iff _).mp
      (required t ht n c i sign), fun t ht h => allowed t ht fun n c i sign =>
        ((F.question t n c i sign).accepts_iff _).mpr (h n c i sign)⟩
  · refine ⟨positive, right, fun t => ?_⟩
    unfold small
    refine squeeze_zero (fun _ => by positivity) (fun n => ?_) (decay t)
    apply mul_le_mul_of_nonneg_left _ (by positivity)
    have h := estimate t n
    rw [← (account t n).eq] at h
    exact h

/-- The specific §7.7с.2 route to the same conclusion. Supplying a direct
`Work` proof to `sameFamily` remains sufficient on a different route. -/
theorem fromPaidCalls (limits : F.Limits) (admission : F.Admission)
    (positive : ∀ t n, 0 < (F.stage t n).gain)
    (right : ∀ t n, Function.RightInverse (F.stage t n).lift (F.stage t n).project)
    (error : F.Tape → ℕ → ℝ)
    (calls : ∀ t n, PaidInterval (F.stage t n) (error t n))
    (decay : ∀ t, Tendsto (fun n => (1 + ‖(F.stage t n).lift‖) * error t n) atTop (𝓝 0)) :
    F.Conclusion := by
exact F.fromReceipts limits (fun _ _ _ _ _ => none) admission.required admission.allowed
    positive right error (fun t n => (F.stage t n).paid)
    (fun _ _ => .common _) (fun t n => (calls t n).bound) decay

end Family
end D0.GRFinish
