import D0M1Independence

/-! Pressure tests of the negated implications. They address two objections.
Do the three bits require an external catalogue? Can an alternative normalization
repair the example in which the measured price is wrong? -/
namespace D0.M1Test
open D0.GRFinish D0.Foundation D0.Foundation.M1ClassAdmissibility
open D0.Foundation.VerifiabilityNecessity Filter Topology

/-- Compare a previously retained pair by two independent preparations
of the same one-letter protocol. The requested answer is computed. -/
def trial (x : Pair) : Trial :=
  ([sample ordinary (false,x.1)], [sample ordinary (false,x.2)])

def prior (cat : Bool) (x : Pair) := replay cat (trial x)

theorem prior_eq (c : Bool) (x : Pair) : prior c x = (x.1 != x.2) := by
  rcases x with ⟨b,d⟩
  cases c <;> cases b <;> cases d <;> decide

/-- One fixed preparation rule. The three positions are fed by three actual
previous comparisons. No field equation or free tariff is read. -/
abbrev Past := Pair × Pair × Pair
def produced (c : Bool) (p : Past) : Setup :=
  ⟨prior c p.1, prior c p.2.1, prior c p.2.2⟩

theorem produced_M1 (c d : Bool) (p : Past) : produced c p = produced d p := by
  simp [produced,prior_eq]

theorem internal (a : Setup) : ∃ p : Past, ∀ c, produced c p = a := by
  refine ⟨((false,a.shared),(false,a.reread),(false,a.defer)),?_⟩
  intro c
  simp [produced,prior_eq]

theorem catalogue_does_not_select (a : Setup) :
    ¬ M1Forced (fun b : Setup => M1ClassAdmissible instrument b) a := by
  intro h
  have e := (h.unique ordinary (instrument_M1 _)).trans (h.unique wide (instrument_M1 _)).symm
  exact absurd e (by decide)

/-- Even access to both presentations and to their actual, positive prices
produces a zero signed price off shell. No gain or coordinate convention can
turn a zero covector into a nonzero source with a right inverse. -/
theorem paid_zero (n : ℕ) : (station extra (false,true) n).paid = 0 := by
  have a : amount extra (false,true) = 0 := by
    norm_num [amount, contrast, ticks, flag, extra]
  change measured extra (false,true) n = 0
  simp [measured,a,(component_zero 0).mpr rfl]

theorem any_calibration_fails (F : Family) (t : F.Tape)
    (p : ∀ n, (F.stage t n).paid = 0)
    (s : ¬ Tendsto (fun n => ‖(F.stage t n).source‖) atTop (𝓝 0)) :
    ¬ F.Work := by
  intro w
  apply s
  apply F.recoverSource w t
  unfold Family.stationary Family.small Stage.normalized
  simp only [p,smul_zero,norm_zero,mul_zero]
  exact tendsto_const_nhds

theorem measured_failure :
    (∀ n, ((family extra).stage (false,true) n).paid = 0) ∧
    (¬ Tendsto (fun n => ‖((family extra).stage (false,true) n).source‖) atTop (𝓝 0)) ∧
    (family extra).issued (true,true) ∧ ¬ (family extra).stationary (true,true) := by
  refine ⟨paid_zero,?_,?_,?_⟩
  · intro h
    have sol := forward extra (false,true) (false,true) rfl h
    exact absurd ((solves_iff _ _).mp sol) (by decide)
  · change deliver extra (true,true) = true
    decide
  · rw [stationary_iff]
    norm_num [amount,contrast,ticks,flag,extra]

theorem blocked :
    (family busy).tests (true,true) Reading.possible ∧
    ¬ (∃ i, writable busy (true,true) i) ∧ ¬ (family busy).issued (true,true) := by
  rw [possible_iff, ← free_iff]
  change contact busy (true,true) 0 true = true ∧ ¬ free busy (true,true) = true ∧
    ¬ deliver busy (true,true) = true
  decide

theorem confirmed_error :
    (family wide).issued (false,true) ∧ (family wide).tests (false,true) Reading.possible ∧
      ¬ (family wide).solves (false,true) ∧ ¬ (family wide).stationary (false,true) := by
  have h : (family wide).issued (false,true) := by
    change deliver wide (false,true) = true
    decide
  refine ⟨h,required wide _ h,?_,?_⟩
  · rw [solves_iff]; decide
  · rw [stationary_iff,amount_eq wide rfl,defect_zero]; decide

/-- The same device and the same policy, with inputs obtained entirely by its
past checks. The good history and each failure have independent preparation. -/
theorem generated_counterexamples :
    (∃ p : Past, ∀ c, (family (produced c p)).Conclusion) ∧
    (∃ p : Past, ∀ c, let F := family (produced c p); ¬ F.Admission ∧ F.Work ∧ F.Limits ∧ ¬ F.Conclusion) ∧
    (∃ p : Past, ∀ c, let F := family (produced c p); F.Admission ∧ ¬ F.Work ∧ F.Limits ∧ ¬ F.Conclusion) ∧
    (∃ p : Past, ∀ c, let F := family (produced c p); F.Admission ∧ F.Work ∧ ¬ F.Limits ∧ ¬ F.Conclusion) := by
  obtain ⟨o,ho⟩ := internal ordinary
  obtain ⟨b,hb⟩ := internal busy
  obtain ⟨x,hx⟩ := internal extra
  obtain ⟨w,hw⟩ := internal wide
  refine ⟨⟨o,fun c => ?_⟩, ⟨b,fun c => ?_⟩, ⟨x,fun c => ?_⟩, ⟨w,fun c => ?_⟩⟩
  · rw [ho]; exact positive_control
  · rw [hb]; exact without_admission
  · rw [hx]; exact without_work
  · rw [hw]; exact without_limits

/-- The measured request really supplies the Family reading, acceptance,
source and gain. No data from the other observation line appear. -/
def readBack (z : Receipt) : Reading :=
  ⟨2,places z.lhs,places z.rhs,lastSlot z.late⟩

theorem same_run (a : Setup) (x : Pair) (n : ℕ) (c : Fin (n+1)) (i : Fin 74) (s : Bool)
    (h : History) :
    let r := (⟨a,x,n,c,i,s⟩ : Request)
    let z := observe r
    apparatus.observe (apparatus.run [r] h) () = z :: receipt h ∧
    (family a).question x n c i s = readBack z ∧
    ((family a).issued x ↔ z.accept = true) ∧
    ((family a).tests x Reading.possible ↔ contact z.request.setup z.request.inputs 0 true = true) ∧
    ((family a).stage x n).source = component (defect z.request.inputs) ∧
    ((family a).stage x n).gain = (z.request.level : ℝ) + 1 ∧
    meter.action h (r :: h) = (z.length : ℝ) :=
  ⟨rfl,rfl,Iff.rfl,possible_iff _ _,rfl,rfl,meter_exact _ _⟩

/-- The prior letter is decoded without knowing which of the two possible
submissions occurred. The delayed archive is not available here. -/
theorem early_decoder (a : Setup) (x : Pair) (i : Fin 74) (s : Bool)
    (ok : contact a x i s = true) (u : Fin 2)
    (hu : u ∉ lastSlot (terminal a x i)) (m : Bool) :
    let dec := D0GRExecution.delivered (places (flag x i s)) u
    dec (D0GRExecution.delivered (places (flag x i s)) u m) = m ∧
    dec (D0GRExecution.delivered (places (flag x i (!s))) u m) = m := by
  have eq : u ∈ places (flag x i s) ↔ u ∈ places (flag x i (!s)) := by
    simp only [contact,Bool.or_eq_true,beq_iff_eq] at ok
    rcases ok with e | e
    · rw [e]
    · rw [e] at hu
      have h : u = 0 := by
        simp [lastSlot] at hu
        omega
      rw [h]
      cases (flag x i s) <;> cases (flag x i (!s)) <;> decide
  dsimp only [D0GRExecution.delivered]
  by_cases p : u ∈ places (flag x i s)
  · simp [p,eq.mp p]
  · simp [p,mt eq.mpr p]

/-- One fixed experiment. This triple omits all apparatus labels and even
the input word. Its entries are a delivery, ticks and an occupied late slot. -/
abbrev Signal := Bool × ℕ × Bool

def signal (a : Setup) : Signal :=
  let z := observe (sample a (true,true))
  (z.accept,z.length,z.late)

def decode (v : Signal) : Setup :=
  ⟨!v.1, v.2.1 == 3, v.2.2⟩

theorem decoded (a : Setup) : decode (signal a) = a := by
  rcases a with ⟨u,v,w⟩
  cases u <;> cases v <;> cases w <;> decide

theorem read_three (a : Setup) :
    ((family a).Admission ↔ (signal a).1 = true) ∧
    ((family a).Work ↔ (signal a).2.1 = 2) ∧
    ((family a).Limits ↔ (signal a).2.2 = false) := by
  rw [admission_iff,price_iff,limits_iff]
  rcases a with ⟨u,v,w⟩
  cases u <;> cases v <;> cases w <;> decide

theorem read_endpoint (a : Setup) :
    (family a).Conclusion ↔ signal a = (true,2,false) := by
  obtain ⟨a₁,a₂,a₃⟩ := read_three a
  rw [endpoint_iff,a₁,a₂,a₃]
  simp [Prod.ext_iff]

/-- The single chosen observation supports every Boolean question about
the preparation. This is a statement of verifiability, not of its answer. -/
theorem one_public_strategy (P : Setup → Bool) :
    ∃ plan : Unit, ∃ f : Signal → Bool, ∀ a, f ((fun _ : Unit => signal a) plan) = P a := by
  apply (D0.Foundation.VerificationCore.one_strategy_iff
    (fun a (_ : Unit) => signal a) P).mpr
  refine ⟨(),fun a b h => ?_⟩
  change signal a = signal b at h
  have eq := congrArg decode h
  rw [decoded,decoded] at eq
  exact congrArg P eq

/-- A single public signal is enough, but omitting any one coordinate
identifies a pass with a failure. No assertion about all encodings. -/
theorem drop_one :
    (signal busy).2 = (signal ordinary).2 ∧
    ((signal extra).1,(signal extra).2.2) = ((signal ordinary).1,(signal ordinary).2.2) ∧
    ((signal wide).1,(signal wide).2.1) = ((signal ordinary).1,(signal ordinary).2.1) ∧
    (family ordinary).Conclusion ∧
    ¬ (family busy).Conclusion ∧ ¬ (family extra).Conclusion ∧ ¬ (family wide).Conclusion :=
  ⟨by decide,by decide,by decide,positive_control,without_admission.2.2.2,
    without_work.2.2.2,without_limits.2.2.2⟩

end D0.M1Test
