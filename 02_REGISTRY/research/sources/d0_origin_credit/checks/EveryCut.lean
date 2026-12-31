import TwoQuestions

/-!
No cheapening of any retained prefix without losing an old answer.
The test set is fixed once for all cuts. The alternative may perform
further moves. Its terminal tape, not its private algorithm, is read.
-/
noncomputable section
namespace D0.Origin.MeterLaw
open D0.ScenePrice D0.Meter D0.Foundation.EndogenousActionQuantum
open D0.Foundation.VerifiabilityNecessity D0.Stationary D0.Bias D0.Far
open MeasureTheory Filter

def bounded (w : List Move) := ∀ m ∈ w, m.2 ≤ 7

def keeps (start stop : ℕ) (a b : Tape) :=
  ∀ j, start < j → j ≤ stop → honors (record a j) (record b j)

/-- A pre-specified zone at every cut and any subset of the fixed two
positive obligations there. The remaining state is unrestricted. -/
def task (start d : ℕ) (S : ℕ → Entry) (r : Tape) :=
  start+d ≤ r.depth ∧ ∀ j, start < j → j ≤ start+d → honors (S j) (record r j)

theorem mono (r : Tape) (v : List Move) : r.now ≤ (finish r v).now := by
  induction v generalizing r with
  | nil => exact le_rfl
  | cons m w ih =>
    rw [D0.Meter.forward]
    exact le_trans (by rw [post_now]; omega) (ih _)

/-- Traverse two real action lists once, with a chosen invariant on
the two paid states. Obligations are read back from their terminal tapes. -/
theorem comparing (R : Entry → Entry → Prop) (I : Tape → Tape → Prop)
    (pay : ∀ q r, I q r → q.now ≤ r.now)
    (next : ∀ q r m l, I q r → permitted q m → permitted r l → m.2 ≤ 7 →
      R (entry (post q m)) (entry (post r l)) → I (post q m) (post r l))
    (q r : Tape) (w v : List Move) (aligned : q.depth = r.depth)
    (past : I q r) (go : device.executable q w) (alt : device.executable r v)
    (cap : bounded w) (complete : (finish q w).depth ≤ (finish r v).depth)
    (ok : ∀ j, q.depth < j → j ≤ (finish q w).depth →
       R (record (finish q w) j) (record (finish r v) j)) :
    (finish q w).now ≤ (finish r v).now := by
  induction w generalizing q r v with
  | nil => exact (pay q r past).trans (mono r v)
  | cons m w ih =>
    have later : ∀ (b : Tape) (l : List Move), b.depth ≤ (finish b l).depth := by
      intro b l
      induction l generalizing b with
      | nil => exact le_rfl
      | cons a l more => exact (Nat.le_succ _).trans (more (post b a))
    have len : q.depth+1 ≤ (finish q (m::w)).depth := later (post q m) w
    cases v with
    | nil =>
      rw [begin_here] at complete
      omega
    | cons l v =>
      have align : (post q m).depth = (post r l).depth := by simp [post,aligned]
      have e := ok (post q m).depth (Nat.lt_succ_self _) len
      rw [D0.Meter.forward,D0.Meter.forward,recovered (post_solvent (q:=q) (m:=m) go.1),
        align,recovered (post_solvent (q:=r) (m:=l) alt.1)] at e
      have a := next q r m l past go.1 alt.1
        (cap _ (List.mem_cons_self ..)) e
      exact ih _ _ v align a go.2 alt.2 (fun u hu => cap u (List.mem_cons_of_mem _ hu))
        complete (fun j hj last => ok j (lt_trans (Nat.lt_succ_self _) hj) last)

theorem compare (q r : Tape) (w v : List Move) (aligned : q.depth = r.depth)
    (past : ahead q r) (go : device.executable q w) (alt : device.executable r v)
    (cap : bounded w) (complete : (finish q w).depth ≤ (finish r v).depth)
    (ok : keeps q.depth (finish q w).depth (finish q w) (finish r v)) :
    (finish q w).now ≤ (finish r v).now := by
  exact comparing honors ahead (fun _ _ e => e.1)
    (fun _ _ _ _ => advances) q r w v aligned past go alt cap complete ok

/-- The cheaper rival can be refuted by one earlier, finite,
independently decidable comparison. -/
theorem refute {q : Tape} {w v : List Move}
    (go : device.executable q w) (alt : device.executable q v)
    (cap : bounded w) (complete : (finish q w).depth ≤ (finish q v).depth)
    (less : device.totalPrice q v < device.totalPrice q w) :
    ∃ j, q.depth < j ∧ j ≤ (finish q w).depth ∧
      ((finish q w).zone j ≠ (finish q v).zone j ∨
      ∃ b ∈ ({31,32} : Finset ℕ), Can (cut (finish q w) j) b ∧ ¬ Can (cut (finish q v) j) b) := by
  by_contra! none
  have ok : keeps q.depth (finish q w).depth (finish q w) (finish q v) := by
    intro j hj endAt
    obtain ⟨names,all⟩ := none j hj endAt
    exact ⟨names,all 31 (by decide),all 32 (by decide)⟩
  have a := compare q q w v rfl ⟨le_rfl,fun _ => le_rfl⟩ go alt cap complete ok
  have b : ((finish q w).now:ℝ) ≤ (finish q v).now := by exact_mod_cast a
  rw [D0.Meter.ledger,D0.Meter.ledger] at b
  exact less.not_ge (le_of_add_le_add_left b)

theorem optimal {q : Tape} {w : List Move} {d : ℕ} {S : ℕ → Entry}
    (go : device.executable q w) (cap : bounded w) (endAt : q.depth+d = (finish q w).depth)
    (observed : ∀ j, q.depth < j → j ≤ q.depth+d → S j = record (finish q w) j) :
    ∃ E : ProspectiveExecution device, E.initial = q ∧ E.goal = task q.depth d S ∧
      E.chosen = w := by
  refine ⟨⟨q,_,w,go,?_,?_⟩,rfl,rfl,rfl⟩
  · refine ⟨endAt.le,fun j hj last => ?_⟩
    rw [observed j hj last]
    exact ⟨rfl,id,id⟩
  intro v alt satisfied
  have done : task q.depth d S (finish q v) := satisfied
  have ok : keeps q.depth (finish q w).depth (finish q w) (finish q v) := by
    intro j hj last
    rw [← endAt] at last
    rw [← observed j hj last]
    exact done.2 j hj last
  have a := compare q q w v rfl ⟨le_rfl,fun _ => le_rfl⟩ go alt cap
    (endAt.ge.trans done.1) ok
  have b : ((finish q w).now:ℝ) ≤ (finish q v).now := by exact_mod_cast a
  rw [D0.Meter.ledger,D0.Meter.ledger] at b
  exact le_of_add_le_add_left b

variable {Ω : Type} {s : Run device Ω} {a : Ω}

theorem actual_prefix (test : s.Replay) (cap : ∀ i, s.spent i a ≤ 7)
    (i d : ℕ) :
    bounded (s.prefixAt i d a) ∧
      (s.here i a : Tape).depth+d = (s.here (i+d) a : Tape).depth := by
  induction d generalizing i with
  | zero => exact ⟨fun m h => False.elim (List.not_mem_nil h),rfl⟩
  | succ d ih =>
    obtain ⟨m,step,bill,_,arrived⟩ := single s a i test (cap i)
    obtain ⟨inside,len⟩ := ih (i+1)
    refine ⟨?_,?_⟩
    · rw [Run.prefixAt,step]
      intro l hl
      rcases List.mem_append.mp hl with first|tail
      · rw [List.mem_singleton.mp first,bill]; exact cap i
      · exact inside _ tail
    · rw [arrived] at len
      rw [show i+d.succ=i+1+d by omega,← len]
      change (s.here i a : Tape).depth+d.succ = (s.here i a : Tape).depth+1+d
      omega

variable [MeasurableSpace Ω] {μ : Measure Ω} [IsProbabilityMeasure μ]
  {p r k : ℝ} {Y : Ω → Ω} {P : VerificationProtocol}

/-- The state of the old meter alone is the terminal argument of the
original ProspectiveExecution. A is the observed preparation. S may
be fixed independently. The conclusion applies when the record agrees. -/
theorem all_cuts (h : Scale p r k) (V : VerificationContract P)
    (v : Signal s Y μ) (probes : Probes s μ P r k Y) :
    ∀ᵐ a ∂μ, ∀ i d : ℕ, ∀ S : ℕ → Entry,
      let q : Tape := s.here i a
      let u : Tape := s.here (i+d) a
      (∀ j, q.depth < j → j ≤ q.depth+d → S j = record u j) →
      ∃ E : ProspectiveExecution device, E.initial = q ∧ E.goal = task q.depth d S ∧
        E.chosen = s.prefixAt i d a := by
  filter_upwards [v.all h V probes] with a clock
  intro i d S q u confirmed
  obtain ⟨inside,last⟩ := actual_prefix v.tests (Work.seven h v clock) i d
  have endAt : finish q (s.prefixAt i d a) = u := (s.observed i d a).2.1
  exact optimal (s.observed i d a).1 inside (by rw [endAt]; exact last)
    (by rw [endAt]; exact confirmed)

#print axioms D0.Origin.MeterLaw.mono
#print axioms D0.Origin.MeterLaw.comparing
#print axioms D0.Origin.MeterLaw.compare
#print axioms D0.Origin.MeterLaw.refute
#print axioms D0.Origin.MeterLaw.optimal
#print axioms D0.Origin.MeterLaw.actual_prefix
#print axioms D0.Origin.MeterLaw.all_cuts
end D0.Origin.MeterLaw
