import D0Rounding
import D0.Foundation.VerificationCore

/-!
A paid difference survives the complete future quotient. The old holder
still sees only its own letter at the first return. A registered trial can
then be repeated from the preparation. No backwards signalling is added.
-/
namespace D0.Response.History
open D0.GRFinish D0.Foundation.EmpiricalTheoryFactorization
open D0.Foundation.VerifiabilityNecessity D0.Foundation.VerificationCore
open D0.Foundation.M1ClassAdmissibility
open Filter Topology

abbrev States (X : FutureExecution) := EmpiricalState X.futureEmpiricalTheory

section FiniteReadout
variable (X : FutureExecution) [Fintype X.State]

def bound := Fintype.card X.State ^ 2

/-- Delete a loop in a shortest distinguishing experiment. The bound uses
raw states before any quotient, so computing it needs no comparison oracle. -/
theorem short (s t : X.State) (ne : X.profile s ≠ X.profile t) :
    ∃ (w : List X.Action) (r : X.Test), w.length < bound X ∧
      X.profile s w r ≠ X.profile t w r := by
  classical
  have exists' : ∃ n : ℕ, ∃ (w : List X.Action) (r : X.Test),
      w.length = n ∧ X.profile s w r ≠ X.profile t w r := by
    by_contra! h
    exact ne (funext fun w => funext fun q => h w.length w q rfl)
  obtain ⟨w,r,len,dist⟩ := Nat.find_spec exists'
  let point (x : X.State) (i : Fin (w.length+1)) :=
    X.run (w.take i) x
  let pair (i : Fin (w.length+1)) := (point s i,point t i)
  have cut (x : X.State) (i j : Fin (w.length+1)) (same : point x i = point x j) :
      X.profile x (w.take i ++ w.drop j) r = X.profile x w r := by
    change X.run (w.take i) x = X.run (w.take j) x at same
    rw [← X.profile_run,same,X.profile_run,List.take_append_drop]
  have no (i j : Fin (w.length+1)) (lt : i < j) (same : pair i = pair j) : False := by
    have diff : X.profile s (w.take i ++ w.drop j) r ≠ X.profile t (w.take i ++ w.drop j) r := by
      rw [cut s i j (congrArg Prod.fst same),cut t i j (congrArg Prod.snd same)]
      exact dist
    have le := Nat.find_min' exists' ⟨_,r,rfl,diff⟩
    rw [List.length_append,List.length_take,List.length_drop] at le
    omega
  have inj : Function.Injective pair := by
    intro i j eq
    exact le_antisymm (not_lt.mp (fun gt => no j i gt eq.symm)) (not_lt.mp (fun lt => no i j lt eq))
  have small := Fintype.card_le_of_injective pair inj
  rw [Fintype.card_fin,Fintype.card_prod] at small
  exact ⟨w,r,by simpa only [bound,pow_two] using Nat.lt_of_succ_le small,dist⟩

/-- These are legal questions generated solely by the available operations. -/
abbrev Queries := Σ i : Fin (bound X), (Fin i.val → X.Action) × X.Test
abbrev Record := Queries X → X.Outcome

def answers (z : States X) : Record X :=
  fun u => evaluate X.futureEmpiricalTheory z () (List.ofFn u.2.1,u.2.2)

theorem answers_injective : Function.Injective (answers X) := by
  intro u v
  refine Quotient.inductionOn₂ u v ?_
  intro s t eq
  apply (X.empiricalClass_eq_iff_profile s t).mpr
  by_contra ne
  obtain ⟨w,r,lt,dist⟩ := short X s t ne
  have match' := congrFun eq (⟨⟨w.length,lt⟩,w.get,r⟩ : Queries X)
  change X.profile s (List.ofFn w.get) r = X.profile t (List.ofFn w.get) r at match'
  rw [List.ofFn_get] at match'
  exact dist match'

variable [Fintype X.Action] [Fintype X.Test] [DecidableEq X.Outcome]

/-- Either line compares the same finite list in an arbitrary enumeration.
Reversing the order of the two records on a line is immaterial. -/
def monitor : VerificationProtocol where
  State := States X
  Record := Record X
  Line := Bool
  Catalogue := Equiv.Perm (Queries X)
  stateDecidableEq := (answers_injective X).decidableEq
  record := answers X
  compare l p a b := if l then decide (a ∘ p ≠ b ∘ p) else decide (b ∘ p ≠ a ∘ p)

def verify (s t : X.State) (ne : X.profile s ≠ X.profile t) :
    TheoryVerification X.futureEmpiricalTheory where
  protocol := monitor X
  represents := Equiv.refl _
  contract := by
    refine ⟨⟨empiricalClass _ s,empiricalClass _ t,
      fun eq => ne ((X.empiricalClass_eq_iff_profile s t).mp eq)⟩,
      ⟨false,true,Bool.false_ne_true⟩,⟨Equiv.refl _⟩,?_⟩
    intro l p a b
    change Equiv.Perm (Queries X) at p
    change States X at a b
    change Bool at l
    have inj : Function.Injective (fun z => answers X z ∘ p) := by
      intro y z eq
      apply answers_injective X
      funext i
      obtain ⟨j,rfl⟩ := p.surjective i
      exact congrFun eq j
    cases l <;> simp only [monitor, Bool.false_eq_true, if_false,if_true,decide_eq_decide,ne_eq]
    all_goals simp [inj.eq_iff,eq_comm]

end FiniteReadout


open D0GRExecution

def table (q : Reading) (v : Bool) := if v then q.right else q.left

/-- The two starts are the two submitted versions after the setting is
known, not two views at the old port. Each question may require its own
replay. No single test returning a total bill is assumed. -/
structure Receipts (X : FutureExecution) (q : Reading) where
  start : Bool → X.State
  word : Bool → Fin q.size → List X.Action
  test : Bool → Fin q.size → X.Test
  decode : Bool → Fin q.size → X.Outcome → Bool
  early : Bool → Fin q.size → Bool
  seed : Bool → Bool → Fin q.size → Names
  layout : Bool → Bool → Equiv.Perm (Fin q.size)
  actual : ∀ l v i, decode l i (X.profile (start v) (word l i) (test l i)) =
    report l (seed l v i) (both.act
      (delivered ((table q v).image (layout l v)) i (early l i)) (seed l v i))

variable {X : FutureExecution} {q : Reading} (u : Receipts X q)

def count (l : Bool) (x : X.State) :=
  (Finset.univ.filter fun i => u.decode l i
    (X.profile x (u.word l i) (u.test l i)) = u.early l i).card

theorem actual_count (l v : Bool) : count u l (u.start v) = (table q v).card := by
  unfold count
  simp_rw [u.actual]
  exact tally l (u.seed l v) (u.early l) (table q v) (u.layout l v)

theorem recover (l : Bool) (x y : X.State) (eq : X.profile x = X.profile y) :
    count u l x = count u l y := by simp only [count,eq]

/-- The sign and magnitude remain available in the minimal memory. -/
def fromClass (l : Bool) : States X → ℕ :=
  Quotient.lift (count u l) (fun x y eq =>
    recover u l x y ((X.empiricalClass_eq_iff_profile x y).mp (Quotient.sound eq)))

theorem charged (l : Bool) (rate : ℝ) :
    -rate * ((fromClass u l (empiricalClass _ (u.start true)) : ℝ) -
             fromClass u l (empiricalClass _ (u.start false))) =
    -rate * ((q.right.card : ℝ) - q.left.card) := by
  change -rate * ((count u l (u.start true) : ℝ) - count u l (u.start false)) = _
  rw [actual_count,actual_count]
  rfl

theorem split (diff : q.left.card ≠ q.right.card) :
    X.profile (u.start false) ≠ X.profile (u.start true) := by
  intro equal
  have eq := recover u false _ _ equal
  rw [actual_count,actual_count] at eq
  exact diff eq

theorem retained (diff : q.left.card ≠ q.right.card)
    (E : TheoryVerification X.futureEmpiricalTheory) :
    ¬ CatalogueOutsourced E.protocol ∧
    (∀ l, M1ClassAdmissible (verificationCatalogueSystem E.protocol) l) ∧
    representedRecord E (u.start false) ≠ representedRecord E (u.start true) ∧
    (∀ l c, E.protocol.compare l c (representedRecord E (u.start false))
      (representedRecord E (u.start true)) = true) ∧
    ∀ (Memory : Type) (encode : X.State → Memory)
      (decode : Memory → List X.Action → X.Test → X.Outcome),
      (∀ z, decode (encode z) = X.profile z) → encode (u.start false) ≠ encode (u.start true) := by
  have ne := split u diff
  have distinct := (representedRecord_eq_iff E _ _).not.mpr ne
  obtain ⟨_,m,clean⟩ := m1_regress_closure_via_verifiability E
  exact ⟨clean,m,distinct,fun l c => (representedComparison_iff E l c _ _).mpr ne,
    fun _ en de ok eq => distinct (sufficient_memory_preserves_record E en de ok eq)⟩

/-- A verified representation need not be assumed for any finite clock
with decidable readings and these rank probes. -/
def receiptsVerification [Fintype X.State] [Fintype X.Action] [Fintype X.Test]
    [DecidableEq X.Outcome] (diff : q.left.card ≠ q.right.card) :
    TheoryVerification X.futureEmpiricalTheory :=
  verify X _ _ (split u diff)

section Actual
variable {F : Family} {s : Mask} (P : Schedule F s) (t : F.Tape)

/-- A full direction is recovered from the minimal future classes of the
registered trials. Different ranks, copies and versions need not be
simultaneously readable on a single run. -/
theorem full_price (a : Window P t) (k : ℕ) (l : Bool)
    (Y : Fin (F.extraCopies t k + 1) → FutureExecution)
    (r : ∀ c, Receipts (Y c) (F.question t k c 5 true)) :
    (F.stage t k).paid (a.probe k) =
      ∑ c, -a.fee k c *
        ((fromClass (r c) l (empiricalClass _ ((r c).start true)) : ℝ) -
          fromClass (r c) l (empiricalClass _ ((r c).start false))) := by
  simp_rw [charged,neg_mul,Finset.sum_neg_distrib]
  exact a.price k

/-- On every positive-weight site the measured price strictly drops, the
old answer returns, and any verified representation of the whole history
retains the distinction. No equation for the gravitational field is used. -/
theorem affected (a : Window P t) (w : ∀ k, 0 < (F.stage t k).gain)
    (e : Example P t) (k : ℕ) (c : Fin (F.extraCopies t k+1))
    (pos : 0 < a.weight k c) :
    let v := F.question t k c 5 true
    (wired v s).returns ∧ v.left.card < v.right.card ∧
    -a.fee k c * ((v.right.card : ℝ) - v.left.card) < 0 ∧
    ∀ (Y : FutureExecution) (r : Receipts Y v),
      Y.profile (r.start false) ≠ Y.profile (r.start true) ∧
      ∀ (E : TheoryVerification Y.futureEmpiricalTheory),
        (∀ l, M1ClassAdmissible (verificationCatalogueSystem E.protocol) l) ∧
        ∀ l d, E.protocol.compare l d (representedRecord E (r.start false))
                                 (representedRecord E (r.start true)) = true := by
  dsimp only
  let v := F.question t k c 5 true
  let b := P.read t k c 5 true
  obtain ⟨z,r,hz,hr,h⟩ := a.wave k c pos
  have active : 0 < b.response := by
    change 0 < (P.read t k c 5 true).response
    rw [h]
    exact mul_pos (by linarith only [hz]) (by linarith only [hr])
  have d : 0 < (v.right.card : ℝ) - v.left.card :=
    (div_pos_iff_of_pos_right b.pos).mp active
  have inc : v.left.card < v.right.card := by exact_mod_cast sub_pos.mp d
  have cost : 0 < a.fee k c := by
    have m : 0 < a.fee k c * b.unit := (a.rate k c).symm ▸ mul_pos (w k) pos
    exact pos_of_mul_pos_left m b.pos.le
  refine ⟨example_issued P t e k c 5 true,inc,mul_neg_of_neg_of_pos (neg_neg_of_pos cost) d,
    fun Y u => ⟨split u inc.ne, fun E => ?_⟩⟩
  obtain ⟨_,admitted,_,answer,_⟩ := retained u inc.ne E
  exact ⟨admitted,answer⟩

/-- Positive total support makes the preceding result non-vacuous on
every sufficiently late issue, including the same price-probe lower bound. -/
theorem paid_history (a : Window P t) (w : ∀ k, 0 < (F.stage t k).gain)
    (e : Example P t) :
    (route F s).issued t ∧ ¬ (route F s).stationary t ∧
    ∀ᶠ k in atTop, a.mass/32 ≤ ‖(F.stage t k).normalized‖ ∧
      ∃ c, 0 < a.weight k c ∧ let v := F.question t k c 5 true
           (wired v s).returns ∧
           ∀ (Y : FutureExecution) (r : Receipts Y v) [Fintype Y.State]
             [Fintype Y.Action] [Fintype Y.Test] [DecidableEq Y.Outcome],
             ∃ E : TheoryVerification Y.futureEmpiricalTheory,
               (∀ l, M1ClassAdmissible (verificationCatalogueSystem E.protocol) l) ∧
               ∀ l d, E.protocol.compare l d (representedRecord E (r.start false))
                                            (representedRecord E (r.start true)) = true := by
  refine ⟨example_issued P t e,nonstationary P t a w,?_⟩
  filter_upwards [a.volume,measured_lower P t a w] with k vol low
  have live : ∃ c, 0 < a.weight k c := by
    by_contra! no
    exact not_lt_of_ge (Finset.sum_nonpos fun i _ => no i) (a.positive.trans_le vol)
  obtain ⟨c,pos⟩ := live
  obtain ⟨issued,inc,_,all⟩ := affected P t a w e k c pos
  refine ⟨low,c,pos,issued,?_⟩
  intro Y r _ _ _ _
  exact ⟨receiptsVerification r inc.ne,(all Y r).2 _⟩

end Actual

/-! Instantiate the rank readings, retaining the original actions, states
and tests of the rest of a launch. They are available only on registered
replays. The old-letter holder does not receive them. -/
section Replay
variable (Y : FutureExecution) (a : Reading)

/-- eligible is the internal setting at a registered repeat of the
submitted version. It is absent at the old port. The new test reads the
chosen mark, not the setting, history, price, count, or other holder. -/
def replay (eligible : Y.State → Option Bool)
    (p r : Equiv.Perm (Fin a.size)) (w : Fin a.size → Equiv.Perm Bool)
    (m : Bool) (h : Bool → Bool → Fin a.size → Names) : FutureExecution where
  State := Y.State
  Action := Y.Action
  Test := Y.Test ⊕ (Bool × Fin a.size)
  Outcome := Y.Outcome ⊕ Option Bool
  step := Y.step
  observe z q := match q with
    | .inl t => .inl (Y.observe z t)
    | .inr (l,i) => .inr ((eligible z).map fun v =>
        let layout := if v then r else p
        let b := delivered ((table a v).image layout) i (w i m)
        report l (h l v i) (both.act b (h l v i)))

variable (eligible : Y.State → Option Bool) (start : Bool → Y.State)
    (hit : ∀ v, eligible (start v) = some v)
    (p r : Equiv.Perm (Fin a.size)) (w : Fin a.size → Equiv.Perm Bool)
    (m : Bool) (h : Bool → Bool → Fin a.size → Names)

theorem keeps (x : Y.State) (v : List Y.Action) (j : Y.Test) :
    (replay Y a eligible p r w m h).profile x v (.inl j) = Sum.inl (Y.profile x v j) := rfl

theorem restricted (x : Y.State) (no : eligible x = Option.none) (l : Bool) (i : Fin a.size) :
    (replay Y a eligible p r w m h).observe x (.inr (l,i)) = Sum.inr Option.none := by
  simp only [replay,no,Option.map_none]

def reads : Receipts (replay Y a eligible p r w m h) a where
  start := start
  word _ _ := []
  test l i := .inr (l,i)
  decode _ _ := fun y => match y with
    | .inr (.some b) => b
    | _ => false
  early _ i := w i m
  seed := h
  layout _ v := if v then r else p
  actual := by
    intro l v i
    cases v <;> simp [FutureExecution.profile,FutureExecution.run,replay,hit]

include hit in
/-- Use exactly the two permutations for which the old answer returns.
No second allocation is needed for the comparison of future histories. -/
theorem same_launch [Fintype Y.State] [Fintype Y.Action] [Fintype Y.Test]
    [DecidableEq Y.Outcome] (s : Mask) (ok : (wired a s).returns)
    (different : a.left.card ≠ a.right.card) :
    ∃ (f g : Equiv.Perm (Fin a.size)) (z : Fin a.size → Equiv.Perm Bool),
      (∀ i j v, Old both (port a s i j) (delivered
        ((table a v).image (if v then g else f)) i (z i j))) ∧
      (∀ j b, let Z := replay Y a eligible f g z j b
              ∃ chk : Receipts Z a, chk.start = start ∧
                Z.profile (start false) ≠ Z.profile (start true) ∧
                ∃ E : TheoryVerification Z.futureEmpiricalTheory,
                  (∀ l, M1ClassAdmissible (verificationCatalogueSystem E.protocol) l) ∧
                  ∀ l d, E.protocol.compare l d (representedRecord E (start false))
                                               (representedRecord E (start true)) = true) := by
  obtain ⟨f,g,z,correct⟩ := ok
  refine ⟨f,g,z,?_,?_⟩
  · intro i j v
    cases v
    · exact (correct i j).1
    · exact (correct i j).2
  · intro j b
    let R := reads Y a eligible start hit f g z j b
    let Z := replay Y a eligible f g z j b
    let E := @receiptsVerification Z a R
      (inferInstance : Fintype Y.State) (inferInstance : Fintype Y.Action)
      (inferInstance : Fintype (Y.Test ⊕ (Bool × Fin a.size)))
      (inferInstance : DecidableEq (Y.Outcome ⊕ Option Bool)) different
    obtain ⟨_,m1,_,read,_⟩ := retained R different E
    exact ⟨R,rfl,split R different,E,m1,read⟩

end Replay
end D0.Response.History
