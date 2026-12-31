import CalendarReceipt

/-!
The deterministic input check consumes exactly the existing comparison.
The probability measure on current preparations is retained. No random
old tape, unknown proposal distribution or choice of a named rival is needed.
-/
noncomputable section
namespace D0.Origin.Calendar
open D0.ScenePrice D0.Stationary D0.Far D0.Bias D0.Origin.Competition
open D0.Foundation.VerifiabilityNecessity D0.Foundation.EndogenousActionQuantum
open MeasureTheory Filter

variable {Ω R : Type} {D E : ProspectiveDynamics} {x : Run D Ω} {y : Run E Ω}
  {p r k : ℝ} {N K w d : ℕ} {C : ℕ → Prop} {W F : ℕ → ℕ}
variable [MeasurableSpace Ω] [MeasurableSpace R] {μ : Measure Ω} {ν : Measure R}
  {draw : R → List Bool} {P : VerificationProtocol} {Y Z : Ω → Ω}
  {z : Zone} {H : HistoryBook μ z}

def audit (x : Run D Ω) (H : HistoryBook μ z) (P : VerificationProtocol) (N w d : ℕ) :=
  let a := (H.frame d).send d
  ∃ t, OneReader.fits_all d z d t ∧ ∃ (q : Blind.Port a) (S : Ω → ℕ → ℝ),
    (∀ᵐ y ∂μ, clean q t S N P y) ∧ ∀ᵐ y ∂μ, ∀ i, room x N w y i ≤ S y i

def series (x : Run D Ω) (H : HistoryBook μ z) (P : VerificationProtocol)
    (C : ℕ → Prop) (W F : ℕ → ℕ) :=
  ∀ N, C N →
    let d := level N (W N) F
    0 < d → audit x H P N (W N+F d) d

theorem table_test (V : VerificationContract P) (t : Dictionary d d)
    (ok : ∀ s, Knows (t s)) (S : Ω → ℕ → ℝ) (a : Shipping d d Ω) (N : ℕ) :
    (∃ q : Blind.Port a, ∀ᵐ y ∂μ, clean q t S N P y) ↔ ∀ᵐ y ∂μ, excess a t ok S N y := by
  constructor
  · rintro ⟨q,good⟩
    exact good.mono fun _ => finite V ok
  intro e
  exact ⟨_,e.mono fun _ => sufficient V ok⟩

/-- On the same tree and same actual times the two independent input
tests give the same existence statement. The monitor can be fixed. -/
theorem equivalence [IsProbabilityMeasure ν] (V : VerificationContract P) (ready : Blind.support ν draw)
    (t : Dictionary d d) (ok : ∀ s, Knows (t s)) (S : Ω → ℕ → ℝ) (a : Shipping d d Ω) (N : ℕ) :
    (∃ q : Blind.Port a, Batch.sound q (keep N (width d)) t (timed N (width d) S) μ ν draw P) ↔
      ∃ q : Blind.Port a, ∀ᵐ y ∂μ, clean q t S N P y := by
  rw [table_test V t ok S a N]
  constructor
  · rintro ⟨q,yes⟩
    have enough : ∀ᵐ y ∂μ, Batch.covers (scheme N (width d)) (timed N (width d) S y)
        (Batch.added (keep N (width d)) (timed N (width d) S) y) := ae_of_all _ fun _ _ => le_rfl
    exact (Batch.rejects V ready (scheme N (width d)) yes enough).mono fun y => (receipt ok y).mpr
  intro hit
  exact ⟨_,Batch.checker V ok (hit.mono fun y => (receipt ok y).mp)⟩

omit [MeasurableSpace Ω] in
theorem direct (V : VerificationContract P) {a : Shipping d d Ω} {t : Dictionary d d}
    (ok : ∀ s, Knows (t s)) {S : Ω → ℕ → ℝ} {q : Blind.Port a} {v : Ω}
    (yes : clean q t S N P v) {T : ℕ → ℝ}
    (access : ∀ i, T i ≤ timed N (width d) S v i + (Batch.saved (keep N (width d)) (i+1):ℝ)) :
    ∃ n, ¬ a.Replay t v n T := by
  obtain ⟨i,hit⟩ := finite V ok yes
  refine ⟨i,fun good => ?_⟩
  have low := (a.ledger t ok (fun _ => T) v i).mp good
  have row := low _ (List.mem_map_of_mem (f:=fun j =>
    (∑ l ∈ Finset.range (j+1), a.fees t ok v l, T j))
    (List.mem_range.mpr (show i < i+1 by omega)))
  dsimp at row
  specialize access i
  unfold timed at access
  unfold tick at hit
  linarith

theorem rights (h : Scale p r k) (V : VerificationContract P) (old : x.Replay)
    (hd : 0 < d) (fit : fitsAt N w d) (service : audit x H P N w d) :
    OneReader.trial x H P d d := by
  obtain ⟨t,full,q,S,sound,cut⟩ := service
  let a := (H.frame d).send d
  have ok (s) : Knows (t s) := fun u => ⟨_,(full s).2.1 u⟩
  have miss : ∀ᵐ v ∂μ, ∃ n, ¬ a.Replay t v n (Batch.nominal x (width d) v) := by
    filter_upwards [sound,cut] with v yes supply
    apply direct V ok yes
    exact fun i => (earlier h old hd fit v i).trans
      (add_le_add_left (sub_le_sub (supply _) le_rfl) _)
  obtain ⟨trial,eq⟩ := a.makes t ok _ V miss
  refine ⟨t,full,trial,?_⟩
  rw [eq]
  exact ae_of_all _ fun _ _ => by unfold Batch.nominal width; linarith

theorem tested (h : Scale p r k) (V : VerificationContract P)
    (old : x.Replay) (small : scales C W) (live : series x H P C W F) :
    OneReader.program x H P := by
  intro n
  obtain ⟨i,_,use,more⟩ := expands small F n
  have pos := Nat.lt_of_le_of_lt (Nat.zero_le _) more
  exact ⟨_,_,more,more,rights h V old pos (chosen i (W i) F pos) (live i use pos)⟩

variable [IsProbabilityMeasure μ]

def conclusion (x : Run D Ω) (H : HistoryBook μ z) (Y : Ω → Ω) (k : ℝ) :=
  Scope.efficient x μ Y ∧ H.Fair ∧ (∀ᵐ a ∂μ, Work.Clock x k Y a) ∧
    ∀ i d, (∫ a, rate x i d a ∂μ) = k*d ∧
      IsLeast (achievableMeans x μ Y i d) (∫ a, rate x i d a ∂μ)

theorem force (h : Scale p r k) (V : VerificationContract P)
    (one : Instrument x H Y) (small : scales C W) (live : series x H P C W F) :
    conclusion x H Y k := by
  have book := tested h V one.signal.tests small live
  have probes := OneReader.probes h one book
  exact ⟨fun _ _ _ => exhausted h V one.signal probes,OneReader.forced h V one book,
    one.signal.all h V probes,best h V one.signal probes⟩

theorem continuation (h : Scale p r k) (V : VerificationContract P)
    (one : Instrument x H Y) (small : scales C W) (live : series x H P C W F)
    (two : Instrument y H Z) {C' : ℕ → Prop} {W' F' : ℕ → ℕ}
    (scale : scales C' W') (other : series y H P C' W' F')
    (active : 0 < μ.real ((H.frame 0).atZone z)) :
    conclusion x H Y k ∧ conclusion y H Z k ∧
    (∀ᵐ a ∂μ, a ∈ (H.frame 0).atZone z → Sequence.history one two p r k a) ∧
    (∃ a, a ∈ (H.frame 0).atZone z ∧ Sequence.history one two p r k a) := by
  have first := force h V one small live
  have second := force h V two scale other
  exact ⟨first,second,Sequence.by_accounts h one two first.2.1 first.2.2.1 second.2.2.1 active⟩

#print axioms D0.Origin.Calendar.table_test
#print axioms D0.Origin.Calendar.equivalence
#print axioms D0.Origin.Calendar.direct
#print axioms D0.Origin.Calendar.rights
#print axioms D0.Origin.Calendar.tested
#print axioms D0.Origin.Calendar.force
#print axioms D0.Origin.Calendar.continuation
end D0.Origin.Calendar
