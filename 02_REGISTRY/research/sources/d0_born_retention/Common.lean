import Shuffle

/-! A single shared draw can transmit the entire comparison when no individual label carries a bit. -/
set_option autoImplicit false
noncomputable section
open Relation Finset Filter Topology MeasureTheory
namespace D0Audit.Splitter.Board.Retention

open D0.Foundation.VerifiabilityNecessity

variable {H : Type} {t p : ℝ} (D : Device Addr H) {i j : Addr}

def flat : Device Addr H where
  amp := D.amp
  out _ _ := 1/4
  unit := D.unit
  one _ := by norm_num [Fin.sum_univ_four]
  prob _ _ := by constructor <;> norm_num

def announce (i j : Addr) : ℕ → Input → Addr → Option Addr
  | 0, _, _ => none
  | n+1, r, x => some (exchange i j (flagAt n r i) (flagAt n r j) x)

def tossed (i j : Addr) (h : H) :=
  exchange i j (flag (D.amp h) i) (flag (D.amp h) j)

theorem reports (i j : Addr) (h : H) (n : ℕ) (x : Addr) :
    announce i j (n+1) (record (n+1) (D.amp h)) x = some (tossed D i j h x) := by
  simp [announce,flag_correct,tossed]

def flatReader (ij : i ≠ j) : (flat D).Protocol lot where
  size _ := 4
  draw _ x := x
  decideAt := announce i j
  result := tossed D i j
  event _ _ := Set.to_countable _ |>.measurableSet
  law _ a := equiprobable ij _ _ a
  keep h n x k ok := by
    cases n with
    | zero => cases ok
    | succ n => exact Option.some.inj ((reports D i j h n x).symm.trans ok)
  persists h n x k ok := by
    cases n with
    | zero => cases ok
    | succ n => exact (reports D i j h (n+1) x).trans ((reports D i j h n x).symm.trans ok)
  measurable _ _ := Set.to_countable _ |>.measurableSet

theorem stops (ij : i ≠ j) (h : H) : (flatReader D ij).Finishes h := by
  have all : (⋃ n, (flatReader D ij).stopped h n) = Set.univ := by
    apply Set.eq_univ_of_forall
    intro x
    exact Set.mem_iUnion.mpr ⟨1,Option.some_ne_none _⟩
  rw [Device.Protocol.Finishes,all,measure_univ]

variable {D} (A : Bench D t p) {s : H}

def flatBench : Bench (flat D) t p :=
  ⟨A.ht,A.hp,A.root,A.square,A.after,A.programs,A.preparation⟩

theorem flat_retains (ij : i ≠ j) :
    Same (flatReader D ij) (flatBench A) i ∧ Same (flatReader D ij) (flatBench A) j := by
  constructor
  · intro h g seq
    have e : D.amp g i = D.amp h i := fixed (flatBench A) seq
    have a : flag (D.amp g) i = flag (D.amp h) i := by simp [flag,e]
    filter_upwards with x
    apply propext
    change tossed D i j h x = i ↔ tossed D i j g x = i
    unfold tossed
    rw [a]
    exact marked_left i j ij _ _ _ _
  intro h g seq
  have e : D.amp g j = D.amp h j := fixed (flatBench A) seq
  have a : flag (D.amp g) j = flag (D.amp h) j := by simp [flag,e]
  filter_upwards with x
  apply propext
  change tossed D i j h x = j ↔ tossed D i j g x = j
  unfold tossed
  rw [a]
  exact marked_right i j ij _ _ _ _

theorem flat_pairs (s : H) : Pairs (flatBench A) s := by
  intro i j ij
  refine ⟨Addr,inferInstance,lot,probLot,flatReader D ij,stops D ij _,stops D ij _,?_⟩
  intro a ha
  simp only [mem_insert,mem_singleton] at ha
  rcases ha with rfl | rfl
  · exact (flat_retains A ij).1
  exact (flat_retains A ij).2

def send (s : H) (b : Bool) := if b then A.mixed s else s

theorem masked (init : D.amp s = start) (ij : i ≠ j) (b : Bool) (x : Addr) :
    high ((flatReader D ij).result (send A s b) x) = xor (high x) b := by
  have q : (flatBench A).Quiet := fun _ _ _ _ _ _ _ _ _ => rfl
  let B : BoardControl (flat D) t p := ⟨flatBench A,q⟩
  have m : D.amp (A.mixed s) = ![(p:ℂ),-(p:ℂ)^2,p*t,p*t] := B.signal init
  change high (tossed D i j _ x) = _
  cases b
  · rw [send,if_neg (by decide),tossed,init,at_blank,at_blank,exchange_bit i j ij]
  rw [send,if_pos rfl,tossed,m,at_mixture A.ht A.hp A.root A.square,
    at_mixture A.ht A.hp A.root A.square,exchange_bit i j ij]

/-- Even different protected pairs on the two sides need no negotiation.
The readout and the preparations are identical for every pair, line and catalogue. -/
theorem common_success {P : VerificationProtocol} (V : VerificationContract P)
    (code : Bool → P.State) (diff : code false ≠ code true) (init : D.amp s = start)
    {k m : Addr} (ij : i ≠ j) (km : k ≠ m) (l : P.Line) (c : P.Catalogue)
    (a b : Bool) (x : Addr) :
    P.compare l c (P.record (code (high ((flatReader D ij).result (send A s a) x))))
      (P.record (code (high ((flatReader D km).result (send A s b) x)))) =
      P.compare l c (P.record (code a)) (P.record (code b)) := by
  rw [masked A init ij,masked A init km,V.correct,V.correct]
  cases high x <;> cases a <;> cases b <;> simp [diff,diff.symm]

theorem common_failure {P : VerificationProtocol} (V : VerificationContract P)
    {code : Bool → P.State} (diff : code false ≠ code true) (init : D.amp s = start) :
    Pairs (flatBench A) s ∧ (flat D).out s 0 ≠ ‖(flat D).amp s 0‖^2 ∧
      ¬ CanKeep (flat D) P code ∧ ∀ ε < (1:ℝ)/2, ¬ Robust (flat D) P code ε := by
  have fail : (flat D).out s 0 ≠ ‖(flat D).amp s 0‖^2 := by
    norm_num [flat,init,start]
  refine ⟨flat_pairs A s,fail,fun ok =>
    fail ((square_iff_pairs (flatBench A) V diff init).mpr ⟨flat_pairs A s,ok⟩ _ _),?_⟩
  intro ε lo ok
  obtain ⟨h,g,f,b⟩ := four_robust V diff ok
  have bound := half_or_overlap b
  norm_num [shared,flat,Fin.sum_univ_four] at bound
  linarith

end D0Audit.Splitter.Board.Retention
