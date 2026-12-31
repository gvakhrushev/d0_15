import Unused
import Refund

/-!
Transfer every old test and the two budget tables to the actual
wasteful policy. This is a relative counterexample from any instance
of the measured experiment. It does not postulate its physical existence.
-/
noncomputable section
namespace D0.Origin.Switch
open D0.Stationary D0.ScenePrice D0.Far D0.Bias D0.Origin.Work
open D0.Foundation.EndogenousActionQuantum D0.Foundation.VerifiabilityNecessity
open D0.Origin.SameRun
open MeasureTheory Filter
open scoped Classical

variable {D E : ProspectiveDynamics} {Ω : Type} [MeasurableSpace Ω]
  {s : Run D Ω} {t : Run E Ω} {μ : Measure Ω} {p r k : ℝ}
  {Y Z : Ω → Ω} {P : VerificationProtocol} {z : Zone} {H : HistoryBook μ z}

theorem transferred (v : Signal s Y μ) : Signal (line s) Y μ where
  tests := tested s v.tests
  stable := v.stable
  obs := by
    have e : starting (line s) = starting s := by
      funext x; rw [starting,starting,step_price]
    rw [e]; exact v.obs
  sync := by
    intro i y
    simp only [starting,step_price]
    exact v.sync i y

def observer (a : Instrument s H Y) : Instrument (line s) H Y where
  signal := transferred a.signal
  time := a.time
  identify d q w := a.identify d (s.here 0 q.source) (w.flatMap Prod.snd)
  issued := by
    intro d y
    rw [same_evidence]
    exact a.issued d y

theorem sparse (old : LocalMoves.Sparse s H P) : LocalMoves.Sparse (line s) H P := by
  apply old.mono
  intro n layer u v ne move
  obtain ⟨L,big,T,ready,q,slots⟩ := layer u v ne move
  refine ⟨L,big,T,ready,q,?_⟩
  filter_upwards [slots] with x enough
  intro i
  rw [same_price]
  exact enough i

theorem trials (old : Trials s H P) : Trials (line s) H P := by
  rcases old with pair|table
  · exact .inl (sparse pair)
  right
  intro n
  obtain ⟨d,L,big,large,T,ready,q,slots⟩ := table n
  refine ⟨d,L,big,large,T,ready,q,?_⟩
  filter_upwards [slots] with x enough
  intro i
  rw [same_price]
  exact enough i

theorem probe (old : Probes s μ P r k Y) : Probes (line s) μ P r k Y := by
  intro m
  obtain ⟨d,L,hd,hl,size,a,f,visible,time,T,ready,q,slots⟩ := old m
  refine ⟨d,L,hd,hl,size,a,f,visible,time,T,ready,q,?_⟩
  filter_upwards [slots] with x enough
  intro i
  rw [same_price]
  exact enough i

omit [MeasurableSpace Ω] in
theorem prices (s : Run D Ω) (x : Ω) (i : ℕ) : raw (line s) x i = raw s x i := by
  funext d n
  simp only [raw,same_price]

theorem records (a : Instrument s H Y) (d : ℕ) (u : Orders d z) :
    read (observer a) d u = read a d u := by
  rw [SameRun.actual,SameRun.actual]

theorem tables (a : Instrument s H Y) (b : Instrument t H Z) {d : ℕ}
    (u : Orders d z) (K n : ℕ) :
    SameRun.full (observer a) u K n = SameRun.full a u K n ∧
    cut (observer a) (observer b) u K n = cut a b u K n := by
  have f : (prior (observer a) : Whole d z K n → Set Ω) = prior a := by
    funext q
    exact records a _ _
  have g : (together (observer a) (observer b) u : Whole d z K n → Set Ω) =
      together a b u := by
    funext q
    unfold together
    rw [f,records]
  simp only [SameRun.full,cut,f,g,and_self]

theorem same_info (a : Instrument s H Y) (b : Instrument t H Z) {d : ℕ}
    (u : Orders d z) (T : ℕ) (i : ℕ → ℕ) :
    Quoted (observer a) (observer b) u T i ↔ Quoted a b u T i := by
  simp only [Quoted,(tables a b u _ _).1,(tables a b u _ _).2]

variable [IsProbabilityMeasure μ]

/-- The upper bound is attained at one specific jump for the first
line, with positive probability, under precisely its old trial inputs. -/
theorem sharp (h : Scale p r k) (V : VerificationContract P)
    (a : Instrument s H Y) (tests : Trials s H P) :
    ∃ A : Set Ω, MeasurableSet A ∧ 0 < μ A ∧
      (∀ y ∈ A, Loss (line s) y 0 ∧ ¬ (line s).HasRun y 0 1) ∧
      (∀ᵐ y ∂μ, y ∈ A → gap (line s) y 0 1 = 1) := by
  have pr := Trials.probes h a tests
  have v := (observer a).signal
  refine ⟨{y | carry s k y < 1/10},measurableSet_lt a.signal.probe measurable_const,
    positive h V a.signal pr,?_,?_⟩
  · intro y near
    have available := sufficient h a.signal (x:=y) near
    exact ⟨missed a.signal.tests available,not_optimal a.signal.tests available⟩
  · filter_upwards [v.all h V (probe pr)] with y clock
    intro near
    have available := sufficient h a.signal (x:=y) near
    have pay := first_tick a.signal.tests available
    have move : (machine s).executable (here 0 y) (takeOne s y) := ⟨rfl,trivial⟩
    have stay : Preserves (line s) y 0 1 ((machine s).run (here 0 y) (takeOne s y)) := by
      rw [adopt a.signal.tests available]
      apply Eventually.of_forall
      rintro n b ⟨w,ok,g,cost⟩
      obtain ⟨go,done,amount⟩ := all_orders a.signal.tests available n w ok g
      exact ⟨w,go,done,amount.le.trans cost⟩
    have le := Work.saving h v clock (i:=0) (d:=1) (w:=takeOne s y) move stay
    change (line s).priceAt y 0 1 ≤ (machine s).totalPrice (here 0 y) (takeOne s y) +
      (gap (line s) y 0 1:ℝ) at le
    have lo : 1 ≤ (gap (line s) y 0 1:ℝ) := by linarith only [pay,le]
    exact ((one h v clock 0 1).2).antisymm (by exact_mod_cast lo)

#print axioms D0.Origin.Switch.transferred
#print axioms D0.Origin.Switch.sparse
#print axioms D0.Origin.Switch.trials
#print axioms D0.Origin.Switch.probe
#print axioms D0.Origin.Switch.prices
#print axioms D0.Origin.Switch.records
#print axioms D0.Origin.Switch.tables
#print axioms D0.Origin.Switch.same_info
#print axioms D0.Origin.Switch.sharp
end D0.Origin.Switch
