import D0.Foundation.FutureExecution
import D0.Foundation.PopperianBootstrap

open D0.Foundation
open D0.Foundation.VerifiabilityNecessity
open D0.Foundation.PopperianBootstrap
open D0.Foundation.M1ClassAdmissibility

namespace JointIssue

/-- The actual comparison concerns the same registered state as the
eventual complete comparison. Neither the early label nor the early
access to individual bits is prescribed. -/
theorem same_fact (P : VerificationProtocol) (V : VerificationContract P)
    {X : Type} (old : X → P.State)
    (separates : ∀ a b, a ≠ b → ∃ i c,
      P.compare i c (P.record (old a)) (P.record (old b)) = true) :
    ∀ i c a b, P.compare i c (P.record (old a)) (P.record (old b)) = false ↔ a = b := by
  intro i c a b
  constructor
  · intro h
    by_contra he
    obtain ⟨j,d,w⟩ := separates a b he
    rw [verification_lines_agree V i j c d] at h
    exact Bool.noConfusion (w.symm.trans h)
  · rintro rfl
    simp [V.correct]

/-- A physical gate acting on issued names has a deterministic representative
on the early record precisely when it cannot tell two merged names apart.
This is tested before specifying any field equations. -/
theorem early_law {X Y : Type} (read : X → Y) (g : X → X)
    (onto : Function.Surjective read) :
    (∃ f : Y → Y, ∀ x, read (g x) = f (read x)) ↔
    (∀ x y, read x = read y → read (g x) = read (g y)) := by
  constructor
  · rintro ⟨f,h⟩ x y r
    rw [h,h,r]
  · intro h
    choose u hu using onto
    exact ⟨fun y => read (g (u y)), fun x => h _ _ (hu _).symm⟩

/-- Two readouts of a single occupied address. A complete later record
is available under either early rule. -/
abbrev Old := Bool × Fin 14
abbrev Early := Bool × Fin 5
abbrev Subject := Early ⊕ Old

def take (i : Bool) (x : Subject × Subject) := if i then x.1 else x.2

def protocol : VerificationProtocol where
  State := Subject
  Record := Subject × Subject
  Line := Bool
  Catalogue := Bool
  record x := (x,x)
  compare i _ x y := decide (take i x ≠ take i y)

theorem honest : VerificationContract protocol where
  state_nontrivial := by
    change Nontrivial Subject
    exact ⟨⟨.inr (false,0),.inr (true,0),by decide⟩⟩
  line_nontrivial := inferInstanceAs (Nontrivial Bool)
  catalogue_nonempty := inferInstanceAs (Nonempty Bool)
  correct := by
    intro i c x y
    change Bool at i
    cases i <;> rfl

def className (alternative : Bool) (i : Fin 14) : Fin 5 :=
  if alternative then
    if i.val < 2 then 0 else if i.val < 4 then 1 else if i.val < 6 then 2
    else if i.val < 10 then 3 else 4
  else
    if i.val < 1 then 0 else if i.val < 4 then 1 else if i.val < 7 then 2
    else if i.val < 10 then 3 else 4

def issue (w : Bool) (x : Old) : Subject :=
  .inl (x.1, className (w && x.1) x.2)

def terminal (x : Old) : Subject := .inr x

def both (w : Bool) (x : Old) := (issue w x,terminal x)

theorem complete (w : Bool) : Function.Injective (both w) := by
  intro a b h
  exact Sum.inr.inj (congrArg Prod.snd h)

def amount (w : Bool) (n : ℕ) : ℕ :=
  ∑ j : Fin 5, (∑ i : Fin 14, if className w i = j then 1 else 0)^n

def current (w : Bool) := (amount false 4,amount w 4)

def evidence : CatalogueSystem where
  Candidate := Bool × Bool
  Catalogue := Bool
  Output := (Old → Old → Bool × Bool) × ℕ × ℕ
  eval a c :=
    let q := verificationLineOutcome protocol a.2 c
    (fun x y => (q (issue a.1 x) (issue a.1 y),q (terminal x) (terminal y)),current a.1)

theorem independent (a : evidence.Candidate) : M1ClassAdmissible evidence a := by
  intro c d
  rfl

theorem later_same (w w' : Bool) (line line' c d : Bool) (x y : Old) :
    ((evidence.eval (w,line) c).1 x y).2 =
      ((evidence.eval (w',line') d).1 x y).2 :=
  verification_lines_agree honest line line' c d (terminal x) (terminal y)

set_option maxRecDepth 12000 in
theorem two_moments :
    amount false 2 = 44 ∧ amount true 2 = 44 ∧
    current false = (500,500) ∧ current true = (500,560) := by
  decide +kernel

/-- The local old receipts are the same 14 out of 3432 in either rule.
The other 3418 singletons contribute the same integer. -/
def allowed (z : ℕ × ℕ) : Prop :=
  ∃ w : Bool, (∀ i : Bool, M1ClassAdmissible evidence (w,i)) ∧
    Function.Injective (both w) ∧
    (∀ i j c d : Bool, ∀ x y : Old, ((evidence.eval (w,i) c).1 x y).2 =
      ((evidence.eval (false,j) d).1 x y).2) ∧
    amount w 2 = 44 ∧ current w = z

theorem no_forced_coefficient :
    KillingTest protocol ∧ (¬ ∃ z, M1Forced allowed z) := by
  obtain ⟨u,v,a,b⟩ := two_moments
  refine ⟨contract_toKillingTest honest,
    non_singleton_class_not_M1Forced allowed (x := (500,500)) (y := (500,560)) ?_ ?_ ?_⟩
  · exact ⟨false,fun i => independent (false,i),complete false,later_same false false,u,a⟩
  · exact ⟨true,fun i => independent (true,i),complete true,later_same true false,v,b⟩
  · decide

end JointIssue

#print axioms JointIssue.same_fact
#print axioms JointIssue.early_law
#print axioms JointIssue.honest
#print axioms JointIssue.complete
#print axioms JointIssue.independent
#print axioms JointIssue.later_same
#print axioms JointIssue.two_moments
#print axioms JointIssue.no_forced_coefficient


namespace OccupiedClock

/-- Separate just the first r bit. Y includes all r_i XOR r_1, every
s_i, and the other labels. No state is omitted from the count. -/
abbrev X (Y : Type) := Y × Bool

variable {Y : Type} [DecidableEq Y]

def protocol (Y : Type) [DecidableEq Y] : VerificationProtocol where
  State := X Y
  Record := X Y × X Y
  Line := Bool
  Catalogue := Bool
  record x := (x,x)
  compare i _ x y := decide ((if i then x.1 else x.2) ≠ (if i then y.1 else y.2))

theorem exactProtocol [Nonempty Y] : VerificationContract (protocol Y) where
  state_nontrivial := by
    change Nontrivial (Y × Bool)
    infer_instance
  line_nontrivial := inferInstanceAs (Nontrivial Bool)
  catalogue_nonempty := inferInstanceAs (Nonempty Bool)
  correct := by
    intro i c x y
    change Bool at i
    cases i <;> rfl

def key (h : Y → Bool) (x : X Y) : X Y :=
  (x.1, if h x.1 then false else x.2)

def readout (h : Y → Bool) : CatalogueSystem where
  Candidate := Bool
  Catalogue := Bool
  Output := X Y → X Y → Bool × Bool
  eval line c x y :=
    let q := verificationLineOutcome (protocol Y) line c
    (q (key h x) (key h y),q x y)

theorem independent (h : Y → Bool) (line : Bool) :
    M1ClassAdmissible (readout h) line := fun _ _ => rfl

theorem trueOutput (h : Y → Bool) (i c : Bool) (x y : X Y) :
    (readout h).eval i c x y = (decide (key h x ≠ key h y),decide (x ≠ y)) := by
  cases i <;> rfl

/-- This single condition covers all proper substitutions and any tested
old trajectory. On a constant r word the surviving r bit cannot change. -/
def safe (h : Y → Bool) (test : X Y → X Y → Prop) :=
  ∀ x y, test x y → x.1 = y.1 → h x.1 = true → x.2 = y.2

omit [DecidableEq Y] in
theorem same_test (h : Y → Bool) (test : X Y → X Y → Prop)
    (old : safe h test) {x y : X Y} (hx : test x y) :
    key h x = key h y ↔ x = y := by
  refine ⟨fun e => ?_,congrArg (key h)⟩
  have eq := congrArg Prod.fst e
  change x.1 = y.1 at eq
  refine Prod.ext eq ?_
  by_cases a : h x.1 = true
  · exact old x y hx eq a
  · have c := congrArg Prod.snd e
    simpa [key,← eq,a] using c

variable [Fintype Y]

def row (h : Y → Bool) (g : X Y → X Y) (x : X Y) : ℕ :=
  ∑ y, if key h x = key h y ∧ key h (g x) = key h y then 1 else 0

def count (h : Y → Bool) (g : X Y → X Y) := ∑ x, row h g x

theorem full_count (h : Y → Bool) (g : X Y → X Y) (x : X Y)
    (agreement : key h (g x) = key h x ↔ g x = x) :
    row h g x = if g x = x then (if h x.1 then 2 else 1) else 0 := by
  unfold row
  by_cases hx : g x = x
  · rw [if_pos hx, hx,Fintype.sum_prod_type]
    rcases x with ⟨a,b⟩
    rw [Finset.sum_eq_single_of_mem a (Finset.mem_univ _)]
    · cases e : h a <;> cases b <;> simp [key,e]
    · intro y _ hy
      simp [key,Ne.symm hy]
  · rw [if_neg hx]
    refine Finset.sum_eq_zero (fun y _ => if_neg (fun he => ?_))
    exact hx (agreement.mp (he.2.trans he.1.symm))

theorem same_first (h k : Y → Bool) (swap : Y ≃ Y)
    (pair : ∀ y, h y = k (swap y)) :
    count h id = count k id := by
  apply Fintype.sum_equiv (Equiv.prodCongr swap (Equiv.refl Bool))
  intro x
  rw [full_count h id x (by simp),full_count k id _ (by simp)]
  simp [pair]

def fixed (g : X Y → X Y) (tag : Y → Bool) (side : Bool) : ℕ :=
  ∑ x, if g x = x ∧ tag x.1 = side then 1 else 0

/-- Actual joint count in (75), with the two ruler contributions split
before variation. Equal visible trajectories are sufficient. -/
theorem gain (h tag : Y → Bool) (g : X Y → X Y) (k : ℕ)
    (agreement : ∀ x, key h (g x) = key h x ↔ g x = x)
    (atReturn : ∀ x, g x = x →
      (if h x.1 then 2 else 1 : ℕ) = if tag x.1 then k else 2) :
    count h g = 2*fixed g tag false + k*fixed g tag true := by
  unfold count fixed
  rw [Finset.mul_sum,Finset.mul_sum,← Finset.sum_add_distrib]
  refine Finset.sum_congr rfl fun x _ => ?_
  rw [full_count h g x (agreement x)]
  by_cases hx : g x = x
  · rw [if_pos hx,atReturn _ hx]
    cases e : tag x.1 <;> simp [hx]
  · simp [hx]

/-- A ratio on two actual sign changes. Only the complete first count,
admitted probes and final old data are held fixed. No desired equation
or law of motion occurs in this admissibility predicate. -/
def allowed (test : X Y → X Y → Prop) (cost0 : ℕ) (g : Fin 3 → X Y → X Y)
    (ratio : ℚ) : Prop :=
  ∃ h : Y → Bool, (∀ i : Bool, M1ClassAdmissible (readout h) i) ∧
    (∀ x y, test x y → (key h x = key h y ↔ x = y)) ∧
    (∀ i c : Bool, ∀ x y : X Y, ((readout h).eval i c x y).2 = decide (x ≠ y)) ∧
    count h id = cost0 ∧
    ((count h (g 1) : ℚ) - count h (g 0) ≠ 0) ∧
    (count h (g 2) : ℚ) - count h (g 0) =
      ratio * ((count h (g 1) : ℚ) - count h (g 0))

theorem two_changes (test : X Y → X Y → Prop)
    (g : Fin 3 → X Y → X Y) (tag h : Y → Bool) (k : ℕ)
    (protect : safe h test) (checked : ∀ i x, test (g i x) x)
    (fix : ∀ i x, g i x = x → (if h x.1 then 2 else 1 : ℕ) = if tag x.1 then k else 2)
    (xonly : fixed (g 1) tag true = fixed (g 0) tag true)
    (yonly : fixed (g 2) tag false = fixed (g 0) tag false)
    (dx : (fixed (g 1) tag false : ℚ) - fixed (g 0) tag false ≠ 0) :
    allowed test (count h id) g
      ((k : ℚ) * ((fixed (g 2) tag true : ℚ) - fixed (g 0) tag true) /
       (2 * ((fixed (g 1) tag false : ℚ) - fixed (g 0) tag false))) := by
  have e (i : Fin 3) := gain h tag (g i) k
    (fun x => same_test h test protect (checked i x)) (fix i)
  refine ⟨h,independent h,fun _ _ ht => same_test h test protect ht,
     fun i c x y => by rw [trueOutput],rfl,?_,?_⟩
  · rw [e 1,e 0,xonly]
    push_cast
    intro he
    exact dx (by linarith only [he])
  · rw [e 1,e 0,e 2,xonly,yonly]
    push_cast
    field_simp
    ring

/-- Even the relative response is not fixed. The premise about the
two distinct probes concerns literal returns before any hidden rule. -/
theorem not_forced_ratio [Nonempty Y] (test : X Y → X Y → Prop)
    (g : Fin 3 → X Y → X Y) (tag h k : Y → Bool) (swap : Y ≃ Y)
    (pair : ∀ y, h y = k (swap y))
    (left : safe h test) (right : safe k test)
    (checked : ∀ i x, test (g i x) x)
    (all : ∀ i x, g i x = x → h x.1 = true)
    (chosen : ∀ i x, g i x = x → k x.1 = !(tag x.1))
    (xonly : fixed (g 1) tag true = fixed (g 0) tag true)
    (yonly : fixed (g 2) tag false = fixed (g 0) tag false)
    (dx : (fixed (g 1) tag false : ℚ) - fixed (g 0) tag false ≠ 0)
    (dy : (fixed (g 2) tag true : ℚ) - fixed (g 0) tag true ≠ 0) :
    KillingTest (protocol Y) ∧
      (¬ ∃ r, M1Forced (allowed test (count h id) g) r) := by
  have a := two_changes test g tag h 2 left checked
    (fun i x hx => by simp [all i x hx]) xonly yonly dx
  have b := two_changes test g tag k 1 right checked
    (fun i x hx => by rw [chosen i x hx]; cases tag x.1 <;> rfl) xonly yonly dx
  rw [← same_first h k swap pair] at b
  refine ⟨contract_toKillingTest exactProtocol,
      non_singleton_class_not_M1Forced _ a b ?_⟩
  push_cast
  intro z
  field_simp at z
  linarith
end OccupiedClock

#print axioms OccupiedClock.exactProtocol
#print axioms OccupiedClock.independent
#print axioms OccupiedClock.trueOutput
#print axioms OccupiedClock.same_test
#print axioms OccupiedClock.full_count
#print axioms OccupiedClock.same_first
#print axioms OccupiedClock.gain

#print axioms OccupiedClock.two_changes
#print axioms OccupiedClock.not_forced_ratio

namespace ActualUse

open OccupiedClock

/-- The witness receives the truthful verdict on the unmodified names,
including when the negative reply also has an immediate outlet. -/
def route {Y : Type} [DecidableEq Y] (on : Y → Bool) (x y : X Y) : Bool :=
  decide (x = y) || (on x.1 && decide (x.1 = y.1))

def twoColumns {Y : Type} [DecidableEq Y] (on : Y → Bool) : CatalogueSystem where
  Candidate := Bool
  Catalogue := Bool
  Output := X Y → X Y → Bool × Bool
  eval i c x y := (verificationLineOutcome (protocol Y) i c x y,route on x y)

theorem independent_use {Y : Type} [DecidableEq Y] (on : Y → Bool) (i : Bool) :
    M1ClassAdmissible (twoColumns on) i := by
  intro _ _
  rfl

theorem unaltered {Y : Type} [DecidableEq Y] (on : Y → Bool) (i c : Bool) (x y : X Y) :
    (twoColumns on).eval i c x y = (decide (x ≠ y),route on x y) := by
  cases i <;> rfl

def restore {Y : Type} (x : X Y) (r : Bool) : X Y :=
  (x.1, if r then !x.2 else x.2)

theorem decodable {Y : Type} [DecidableEq Y] (on : Y → Bool) (i c : Bool) (x y : X Y)
    (use : ((twoColumns on).eval i c x y).2 = true) :
    restore x ((twoColumns on).eval i c x y).1 = y := by
  rw [unaltered] at use ⊢
  have same : x.1 = y.1 := by
    simp only [route,Bool.or_eq_true,decide_eq_true_eq,Bool.and_eq_true] at use
    exact use.elim (fun e => congrArg Prod.fst e) And.right
  obtain ⟨a,b⟩ := x
  obtain ⟨u,v⟩ := y
  change a = u at same
  subst u
  cases b <;> cases v <;> simp [restore]

/-- A holder given even the true comparison and its whole prior name
does not in general know whether that result is usable immediately. -/
theorem no_early_inference :
    KillingTest (protocol Bool) ∧
    (∀ i, M1ClassAdmissible (twoColumns Bool.not) i) ∧
    ¬ ∃ f : X Bool → Bool → Bool, ∀ x y,
      f x ((twoColumns Bool.not).eval true false x y).1 =
        ((twoColumns Bool.not).eval true false x y).2 := by
  refine ⟨contract_toKillingTest exactProtocol,independent_use _,?_⟩
  rintro ⟨f,h⟩
  have a : f (false,false) true = true :=
    h (false,false) (false,true)
  have b : f (false,false) true = false :=
    h (false,false) (true,false)
  exact Bool.noConfusion (a.symm.trans b)

/-- The local use law agrees with the pair count in the consumed
occupied-clock argument. The meaning of the reported bit is different. -/
theorem counted {Y : Type} [DecidableEq Y] (on : Y → Bool) (x y : X Y) :
    route on x y = true ↔ key on x = key on y := by
  obtain ⟨a,b⟩ := x
  obtain ⟨u,v⟩ := y
  by_cases e : a = u
  · subst u
    cases t : on a <;> simp [route,key,t]
  · simp [route,key,e]

end ActualUse

#print axioms ActualUse.independent_use
#print axioms ActualUse.unaltered
#print axioms ActualUse.decodable
#print axioms ActualUse.no_early_inference
#print axioms ActualUse.counted

namespace FuturePort

open D0.Foundation.EmpiricalTheoryFactorization

/-- Only a consequence of the previously allowed future tests. No new
observable is placed among the hypotheses. -/
def Reads {X : Type} (F : FutureExecution) (old : F.State → X) : Prop :=
  ∀ s t, F.profile s = F.profile t → old s = old t

theorem reads_from_return {X : Type} (F : FutureExecution)
    (old : F.State → X) (w : List F.Action)
    (decode : (F.Test → F.Outcome) → X)
    (returns : ∀ s, decode (F.profile s w) = old s) :
    Reads F old := by
  intro s t h
  exact (returns s).symm.trans ((congrArg decode (congrFun h w)).trans (returns t))

/-- Every predicate on this actual old address, including the use now
of a correct negative, descends uniquely to the coarsest future memory.
No claim about the cost of realizing such an outlet is built in. -/
theorem on_minimal_memory {X Y : Type} (F : FutureExecution)
    (old : F.State → X) (reads : Reads F old) (use : X → Y) :
    ∃! q : F.FutureClass → Y, ∀ s, q (Quotient.mk F.futureSetoid s) = use (old s) := by
  refine ⟨Quotient.lift (fun s => use (old s))
    (fun s t h => congrArg use (reads s t h)),fun _ => rfl,?_⟩
  intro q h
  funext z
  exact Quotient.inductionOn z (fun s => h s)

/-- Extend tests by observing timing, without changing one operation. -/
def timed (F : FutureExecution) (u : F.State → Bool) : FutureExecution where
  State := F.State
  Action := F.Action
  Test := Option F.Test
  Outcome := Sum F.Outcome Bool
  step := F.step
  observe s q := match q with
    | none => .inr (u s)
    | some t => .inl (F.observe s t)

/-- Necessary AND sufficient criterion for the old memory to stay
minimal after the access status becomes observable at every future. -/
theorem same_memory (F : FutureExecution) (u : F.State → Bool) :
    (∀ s t, (timed F u).profile s = (timed F u).profile t ↔
      F.profile s = F.profile t) ↔ Reads F u := by
  constructor
  · intro h s t hst
    have q := (h s t).mpr hst
    exact Sum.inr.inj (congrFun (congrFun q []) none)
  · intro rd s t
    constructor
    · intro h
      funext w q
      exact Sum.inl.inj (congrFun (congrFun h w) (some q))
    · intro h
      apply (timed F u).largest_observation_stable_relation
        (fun a b => F.profile a = F.profile b) _ _ h
      · intro x y e q
        cases q with
        | none => exact congrArg Sum.inr (rd x y e)
        | some v => exact congrArg Sum.inl (congrFun (congrFun e []) v)
      · intro a x y e
        exact F.profile_step_congr e a

theorem every_use {X : Type} (F : FutureExecution) (old : F.State → X)
    (reads : Reads F old) (use : X → Bool) (s t : F.State) :
    (timed F (fun p => use (old p))).profile s =
      (timed F (fun p => use (old p))).profile t ↔
    F.profile s = F.profile t :=
  (same_memory _ _).mpr (fun x y h => congrArg use (reads x y h)) s t

/-- The new outcome varies across physical connections, even though the
memory quotient for either connection is exactly the original quotient. -/
theorem actual_use {Y : Type} [DecidableEq Y] (F : FutureExecution)
    (old : F.State → OccupiedClock.X Y × OccupiedClock.X Y) (reads : Reads F old)
    (on : Y → Bool) (s t : F.State) :
    let u := fun p => ActualUse.route on (old p).1 (old p).2
    (timed F u).profile s = (timed F u).profile t ↔ F.profile s = F.profile t :=
  every_use F old reads (fun z => ActualUse.route on z.1 z.2) s t

end FuturePort

#print axioms FuturePort.reads_from_return
#print axioms FuturePort.on_minimal_memory
#print axioms FuturePort.same_memory
#print axioms FuturePort.every_use
#print axioms FuturePort.actual_use
