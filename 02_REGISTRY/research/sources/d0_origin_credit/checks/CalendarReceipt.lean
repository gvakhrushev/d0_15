import CalendarCarry

/-!
No probability space for the old input. Fix a preparation, a table and
an actual deadline sequence. A deterministic finite comparison is possible
exactly when one sum of shortest, individually verified prices is too large.
-/
noncomputable section
namespace D0.Origin.Calendar
open D0.ScenePrice D0.Stationary D0.Far D0.Bias D0.Origin.Competition
open D0.Foundation.VerifiabilityNecessity D0.Foundation.EndogenousActionQuantum
open MeasureTheory Filter
open D0.JointTest

variable {Ω : Type} {d : ℕ} {a : Shipping d d Ω} {t : Dictionary d d}
  {q : Blind.Port a} {S : Ω → ℕ → ℝ} {P : VerificationProtocol} {N : ℕ}

def clean (q : Blind.Port a) (t : Dictionary d d) (S : Ω → ℕ → ℝ)
    (N : ℕ) (P : VerificationProtocol) (y : Ω) :=
  ∃ l r : P.State, l ≠ r ∧
    (∃ n : ℕ, ∀ line cat, q.check n (q.direct y (n+1)) =
      some (P.compare line cat (P.record l) (P.record l))) ∧
    ∀ w, Blind.Written w → ∀ n s v b,
      Batch.run q (keep N (width d)) t (timed N (width d) S) y w (n+1) = some (s,v) →
      q.check n s = some b →
      ∀ line cat, P.compare line cat (P.record l) (P.record r) = b

def tick (N : ℕ) (a : Shipping d d Ω) (t : Dictionary d d) (ok : ∀ s, Knows (t s)) (y : Ω) (m : ℕ) :=
  ((∑ j ∈ Finset.range m, a.fees t ok y j:ℕ):ℝ) + (m:ℝ) - (Batch.saved (keep N (width d)) m:ℝ)

def excess (a : Shipping d d Ω) (t : Dictionary d d) (ok : ∀ s, Knows (t s))
    (S : Ω → ℕ → ℝ) (N : ℕ) (y : Ω) :=
  ∃ i, S y (frame N (width d) i) < tick N a t ok y (i+1)

theorem receipt (ok : ∀ s, Knows (t s)) (y : Ω) :
    excess a t ok S N y ↔ ∃ n, ¬ a.Replay t y n (Batch.added (keep N (width d)) (timed N (width d) S) y) := by
  constructor
  · rintro ⟨i,hit⟩
    refine ⟨i,fun yes => ?_⟩
    have row := (a.ledger t ok _ _ _).mp yes
    have b := row _ (List.mem_map_of_mem (f:=fun j =>
      (∑ l ∈ Finset.range (j+1), a.fees t ok y l, Batch.added (keep N (width d)) (timed N (width d) S) y j))
      (List.mem_range.mpr (show i < i+1 by omega)))
    dsimp [Batch.added,timed] at b
    unfold tick at hit
    linarith
  rintro ⟨n,none⟩
  by_contra! miss
  apply none
  apply (a.ledger t ok _ _ _).mpr
  intro row mem
  obtain ⟨i,_,rfl⟩ := List.mem_map.mp mem
  have low : tick N a t ok y (i+1) ≤ S y (frame N (width d) i) := le_of_not_gt fun e => miss ⟨_,e⟩
  dsimp [Batch.added,timed]
  unfold tick at low
  linarith

theorem finite (V : VerificationContract P) (ok : ∀ s, Knows (t s)) {y : Ω}
    (valid : clean q t S N P y) : excess a t ok S N y := by
  obtain ⟨l,r,diff,⟨m,yes⟩,no⟩ := valid
  obtain ⟨line,line',_⟩ := V.line_nontrivial.exists_pair_ne
  obtain ⟨cat⟩ := V.catalogue_nonempty
  apply (receipt ok y).mpr
  refine ⟨m,fun possible => ?_⟩
  have access : Batch.covers (scheme N (width d)) (timed N (width d) S y)
      (Batch.added (keep N (width d)) (timed N (width d) S) y) := fun _ => le_rfl
  obtain ⟨w,paid,run⟩ := Batch.compressed (q:=q) (m:=m) y (scheme N (width d)) access possible
  have same := run []
  rw [List.append_nil] at same
  have conflict := no w paid _ _ _ _ same (yes line cat) line' cat
  rw [V.correct,V.correct,decide_eq_true diff,decide_eq_false (by simp)] at conflict
  cases conflict

theorem sufficient (V : VerificationContract P) (ok : ∀ s, Knows (t s)) {y : Ω}
    (hit : excess a t ok S N y) :
    clean (Batch.count a (keep N (width d)) t (timed N (width d) S)) t S N P y := by
  obtain ⟨l,r,diff⟩ := V.state_nontrivial.exists_pair_ne
  obtain ⟨n,miss⟩ := (receipt ok y).mp hit
  refine ⟨l,r,diff,⟨n,fun line cat => ?_⟩,?_⟩
  · rw [V.correct,decide_eq_false (by simp)]
    exact Blind.stopped _ _ _ ok y n miss
  · intro w _ m s v b got check
    have good := (Batch.valid _ _ _ got).2.2
    have none : (Batch.count a (keep N (width d)) t (timed N (width d) S)).check m s = Option.none := if_pos good
    rw [none] at check
    contradiction

theorem precise (V : VerificationContract P) (ok : ∀ s, Knows (t s)) (y : Ω) :
    (∃ q : Blind.Port a, clean q t S N P y) ↔ excess a t ok S N y :=
  ⟨fun ⟨_,v⟩ => finite V ok v,fun e => ⟨_,sufficient V ok e⟩⟩

#print axioms D0.Origin.Calendar.receipt
#print axioms D0.Origin.Calendar.finite
#print axioms D0.Origin.Calendar.sufficient
#print axioms D0.Origin.Calendar.precise
end D0.Origin.Calendar
