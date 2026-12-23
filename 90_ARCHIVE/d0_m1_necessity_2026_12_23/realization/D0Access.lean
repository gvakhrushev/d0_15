import D0History

/-!
Which substitutions can arrive at the *same* second exchange?
A trial describes an available experiment, not a Cartesian completion
of the local observations. Both observation maps stop before that exchange.
-/
namespace D0.Response.Access
open D0GRExecution D0.GRFinish

structure Setup where
  Trial : Type
  L : Type
  R : Type
  left : Trial → L
  right : Trial → R
  first : Trial
  second : Trial

namespace Setup
variable (g : Setup)

def Edge (x y : g.Trial) := g.left x = g.left y ∨ g.right x = g.right y
def FromFirst (y : g.Trial) := Relation.ReflTransGen g.Edge g.first y
def Linked := g.FromFirst g.second

/-- No independence of outcomes is imposed. Each actuator sees its own
input. The return must remain correct on all offered trials. -/
def Can (m a b : Bool) :=
  ∃ (f : g.L → Bool) (r : g.R → Bool),
    f (g.left g.first) = a ∧ f (g.left g.second) = b ∧
    ∀ z, Together (comparison m) (f (g.left z)) (r (g.right z))

theorem constant (f : g.L → Bool) (r : g.R → Bool)
    (agree : ∀ z, f (g.left z) = r (g.right z))
    {z : g.Trial} (reach : g.FromFirst z) : f (g.left g.first) = f (g.left z) := by
  induction reach with
  | refl => rfl
  | @tail x y _ edge ih =>
    refine ih.trans ?_
    rcases edge with e|e
    · exact congrArg f e
    · rw [agree x,agree y,e]

/-- The test is independent of the chosen maps. If the trials are not
linked, each line can recover membership in the same component locally.
The construction uses finite reachability when the trial set is finite. -/
theorem can_iff (m a b : Bool) : g.Can m a b ↔ (g.Linked → a = b) := by
  classical
  constructor
  · rintro ⟨f,r,e₀,e₁,old⟩ path
    exact e₀.symm.trans ((g.constant f r (fun z => (diagonal _ _ _).mp (old z)) path).trans e₁)
  · intro same
    let bit := fun z : g.Trial => if g.FromFirst z then a else b
    let f := fun l : g.L => if ∃ z, g.FromFirst z ∧ g.left z = l then a else b
    let r := fun t : g.R => if ∃ z, g.FromFirst z ∧ g.right z = t then a else b
    have left (z : g.Trial) : f (g.left z) = bit z := by
      have eq : (∃ w, g.FromFirst w ∧ g.left w = g.left z) ↔ g.FromFirst z :=
        ⟨fun ⟨_,p,h⟩ => p.tail (Or.inl h), fun p => ⟨z,p,rfl⟩⟩
      simp only [f,bit,eq]
    have right (z : g.Trial) : r (g.right z) = bit z := by
      have eq : (∃ w, g.FromFirst w ∧ g.right w = g.right z) ↔ g.FromFirst z :=
        ⟨fun ⟨_,p,h⟩ => p.tail (Or.inr h), fun p => ⟨z,p,rfl⟩⟩
      simp only [r,bit,eq]
    refine ⟨f,r,?_,?_,fun z => (diagonal m _ _).mpr ((left z).trans (right z).symm)⟩
    · exact (left _).trans (if_pos Relation.ReflTransGen.refl)
    · rw [left]
      exact (show bit g.second = b from by unfold bit; split <;> [exact same ‹_›; rfl])

theorem one_mix (z : g.Trial) (a : g.left g.first = g.left z)
    (b : g.right z = g.right g.second) : g.Linked :=
  (Relation.ReflTransGen.single (show g.Edge g.first z from Or.inl a)).tail (Or.inr b)

/-- Even with no direct mixed input, some intermediate trial must
disagree if the two initial readouts differ and the graph is connected. -/
theorem forced (link : g.Linked) (f : g.L → Bool) (r : g.R → Bool)
    (diff : f (g.left g.first) ≠ f (g.left g.second)) :
    ∃ z, f (g.left z) ≠ r (g.right z) := by
  by_contra! h
  exact diff (g.constant f r h link)

end Setup

/-- Arbitrary separate local choices with a shared registered submission.
The local filters below may even be given the whole submission. -/
def shared : Setup where
  Trial := Bool × Bits × Bits
  L := Bool × Bits
  R := Bool × Bits
  left x := (x.1,x.2.1)
  right x := (x.1,x.2.2)
  first := (false,(false,false),(false,false))
  second := (true,(false,false),(false,false))

theorem freely (v : Bool) (a b : Bits) :
    ∃ z : shared.Trial, shared.left z = (v,a) ∧ shared.right z = (v,b) :=
  ⟨(v,a,b),rfl,rfl⟩

theorem distinct_components : ¬ shared.Linked := by
  intro path
  exact Bool.false_ne_true (shared.constant Prod.fst Prod.fst (fun _ => rfl) path)

theorem no_mixed (z : shared.Trial) : (shared.left z).1 = (shared.right z).1 := rfl

/-- One register may change earlier than the other. A late test can see an
intermediate state without having a way to stop the outstanding operation. -/
def half (b : Bool) (x : Names) : Names := (hit b x.1,x.2)
def complete (b : Bool) (x : Names) : Names := (x.1,hit b x.2)

theorem staged (b : Bool) (x : Names) :
    (half b x).1 ≠ x.1 ∧ (half b x).2 = x.2 ∧ complete b (half b x) = both.act b x :=
  ⟨original.visible b x.1,rfl,rfl⟩

/-- Prefixes available to the final W must have no outstanding half.
Even if *any* number and order of joint commands can be paid for,
the following invariant survives. Reverse commands are covered as well. -/
def run (w : List Bool) (x : Names) := w.foldl (fun r b => both.act b r) x

theorem unchanged (w : List Bool) (x : Names) (m : Bool) :
    comparison m (run w x) = comparison m x := by
  induction w generalizing x with
  | nil => rfl
  | cons b w ih => exact (ih (both.act b x)).trans (common m b x)

/-- From the SAME initial data, equality of either final register forces
equality of the other. The two programs may be of different lengths. -/
theorem locked (x : Names) (w v : List Bool) :
    (run w x).1 = (run v x).1 ↔ (run w x).2 = (run v x).2 := by
  have binary : ∀ p q : Names, (∀ m, comparison m p = comparison m q) →
      (p.1 = q.1 ↔ p.2 = q.2) := by decide
  exact binary _ _ fun m => (unchanged w x m).trans (unchanged v x m).symm

/-- A formula for the entire reachable set on a fixed preparation. -/
theorem orbit (x y : Names) :
    (∃ w, run w x = y) ↔ ∀ m, comparison m y = comparison m x := by
  constructor
  · rintro ⟨w,rfl⟩
    exact unchanged w x
  · intro same
    let word : List Bool := (if x.1.1 = y.1.1 then [] else [true]) ++
                            (if x.1.2 = y.1.2 then [] else [false])
    refine ⟨word,?_⟩
    unfold word
    revert x y
    decide

theorem impossible (w : List Bool) (x : Names) (u v : Bool) (diff : u ≠ v) :
    run w x ≠ (hit u x.1,hit v x.2) := by
  intro eq
  have p := unchanged w x false
  rw [eq] at p
  revert p
  clear eq
  cases u <;> cases v <;> simp_all only [ne_eq, not_true_eq_false]
  all_goals revert x; decide


open D0.Foundation.EmpiricalTheoryFactorization D0.Foundation.VerifiabilityNecessity
open D0.Foundation.VerificationCore D0.Foundation.M1ClassAdmissibility

/-- A single joint trial. The only input to each writer is the submitted
command and its own register. Both observers can choose their probes on
this same trial. A probe compares with a freely prepared local reference.
The reference can be undone using only the local data. -/
def add (x y : Bits) : Bits := (x.1 ^^ y.1, x.2 ^^ y.2)
def write (x : Names) (d : Bits) : Names := (add x.1 d,add x.2 d)
def query (x ref : Names) : Names := (add x.1 ref.1,add x.2 ref.2)
def zero : Bits := (false,false)

def panel (x : Names) : FutureExecution where
  State := Bits
  Action := Bool
  Test := Names
  Outcome := Names
  step := hit
  observe d ref := query (write x d) ref

theorem independent (x r t : Names) (l : Bool) (d : Bits) (same : side l r = side l t) :
    side l ((panel x).observe d r) = side l ((panel x).observe d t) := by
  cases l <;> simp [panel,side,query] at * <;> simp [same]

theorem recover_local (x r : Names) (l : Bool) (d : Bits) :
    add (add (side l ((panel x).observe d r)) (side l r)) (side l x) = d := by
  have inv (a b c : Bits) : add (add (add a b) c) c = add a b := by revert a b c; decide
  have inv₂ (a b : Bits) : add (add a b) a = b := by revert a b; decide
  cases l <;> simp [panel,query,side,write,inv,inv₂]

theorem action (x : Names) (b : Bool) (d : Bits) :
    write x (hit b d) = both.act b (write x d) := by
  revert x b d
  decide

theorem all_words (x : Names) (w : List Bool) (d : Bits) :
    write x ((panel x).run w d) = run w (write x d) := by
  induction w generalizing d with
  | nil => rfl
  | cons b w ih =>
    exact (ih (hit b d)).trans (congrArg (run w) (action x b d))

theorem seen (x : Names) (d e : Bits) (ne : d ≠ e) :
    (panel x).profile d ≠ (panel x).profile e := by
  intro eq
  have h : (panel x).observe d x = (panel x).observe e x :=
    congrFun (congrFun eq []) x
  have a := recover_local x x false d
  rw [h,recover_local] at a
  exact ne a.symm

/-- This is a construction, not an assumed TheoryVerification. -/
def verified (x : Names) : TheoryVerification (panel x).futureEmpiricalTheory :=
  @History.verify (panel x) (inferInstance : Fintype Bits)
    (inferInstance : Fintype Bool) (inferInstance : Fintype Names)
    (inferInstance : DecidableEq Names) zero (true,true) (seen x _ _ (by decide))

/-- Every finite future experiment, including the joint read, can be
recomputed from one line. The other probe need not be available at read time. -/
theorem sufficient (x r : Names) (l : Bool) (d : Bits) (w : List Bool) (j : Names) :
    (panel x).profile (add (add (side l ((panel x).observe d r)) (side l r)) (side l x)) w j =
    (panel x).profile d w j := by rw [recover_local]

/-- Two distinguishable submissions are both delivered, both are detected
by each line, and no sequence of operations on this apparatus can supply a
mixed command at the same deadline. No physical field assumptions. -/
theorem counter (x : Names) :
    let E := verified x
    VerificationContract E.protocol ∧
    (∀ l, M1ClassAdmissible (verificationCatalogueSystem E.protocol) l) ∧
    (∀ l c, E.protocol.compare l c
        (representedRecord E (hit false zero)) (representedRecord E (hit true zero)) = true) ∧
    (∀ b, write x ((panel x).run [b] zero) = both.act b x) ∧
    (∀ b m, Old both (comparison m) b) ∧
    (∀ w v, (run w x).1 = (run v x).1 ↔ (run w x).2 = (run v x).2) ∧
    (∀ (w : List Bool) (a b : Bool), a ≠ b →
        write x ((panel x).run w zero) ≠ (hit a x.1,hit b x.2)) := by
  have start : write x zero = x := by simp [write,zero,add]
  refine ⟨(verified x).contract,m1_as_verifiability_necessity (verified x).contract,?_,?_,
    fun b m => (old_iff _ _ _).mpr (common m b),locked x,?_⟩
  · exact fun l c => (representedComparison_iff (verified x) l c _ _).mpr (seen x _ _ (by decide))
  · intro b
    rw [all_words, start]
    rfl
  · intro w a b diff
    rw [all_words, start]
    exact impossible w x a b diff

end D0.Response.Access
