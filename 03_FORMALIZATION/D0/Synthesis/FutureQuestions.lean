import D0.Foundation.FutureExecution
import D0.Foundation.CascadeFloorOrderMemory
import D0.Phi
import Mathlib.Data.Tree.Basic
import D0.VNext2.SceneTripleUnique
import D0.Representation.OrientationZoneDescentNoGo

/-!
# Which exact extensions can occur after an arbitrary word?

Use the actual moves in D0-GAP-E-PORT-EXHAUSTION-001. Extend the sender's
test to every future word on the same preparation. A question here
is total. It consists of this word and a final Boolean test. Count the
minimum number of messages of the original one-way exact task.

A visible label can have arbitrarily many preparations. We require equal
labels to agree on every complete answer. Their successors may differ.
For n labels, a menu costing n-1 messages exists precisely if merging one
pair gives a relation stable under all moves. Single moves suffice. The
converse uses only equality with the other labels. No bound on the number
of moves, tests or hidden states is needed. With four labels, checking
three moves tests the premise and two recover the observable classes.

The application uses the quotient of the typed Q8 product. It does not
infer physical access to the product, blindness of complete answers to
history, or minimal hardware from an algebraic presentation. A fixed public
work reading and a complete prefix tree impose different constraints.
The last results compare their costs for one terminal question.
-/

namespace D0.Synthesis.FutureQuestions

open D0.Foundation.EmpiricalTheoryFactorization D0.VNext2.SceneTripleUnique
open Finset

variable {H X A Q : Type}

/-- The only off-diagonal equivalence is this unordered pair. -/
def SamePair (x y u v : X) : Prop :=
  u = v ∨ (u = x ∧ v = y) ∨ (u = y ∧ v = x)

/-- Check also pairs of different preparations of the same visible label. -/
def StableMerge (view : H → X) (step : A → H → H) (x y : X) : Prop :=
  x ≠ y ∧ ∀ a u v, SamePair x y (view u) (view v) →
    SamePair x y (view (step a u)) (view (step a v))

def Blind (view : H → X) {Y : Type} (f : H → Y) : Prop :=
  ∀ u v, view u = view v → f u = f v

private theorem one_collision [Fintype X] {Y : Type} (f : X → Y) :
    Nat.card (Set.range f) + 1 = Fintype.card X ↔
      ∃ x y, x ≠ y ∧ ∀ u v, f u = f v ↔ SamePair x y u v := by
  classical
  have erase (x y : X) (hxy : x ≠ y) (he : f x = f y) :
      Nat.card (Set.range f) + 1 = Fintype.card X ↔
        Set.InjOn f (↑(univ.erase y) : Set X) := by
    have hr : Set.range f = (↑((univ.erase y).image f) : Set Y) := by
      ext z
      simp only [Set.mem_range, mem_coe, mem_image, mem_erase, mem_univ, and_true]
      constructor
      · rintro ⟨u,rfl⟩
        by_cases h : u = y
        · exact ⟨x,hxy,h.symm ▸ he⟩
        exact ⟨u,h,rfl⟩
      · rintro ⟨u,_,rfl⟩
        exact ⟨u,rfl⟩
    rw [hr, Finset.coe_sort_coe, Nat.card_eq_fintype_card, Fintype.card_coe, ← card_image_iff,
      card_erase_of_mem (mem_univ y), card_univ]
    have hp : 0 < Fintype.card X := Fintype.card_pos_iff.mpr ⟨x⟩
    omega
  constructor
  · intro h
    have hn : ¬ Function.Injective f := by
      intro hi
      rw [Nat.card_range_of_injective hi, Nat.card_eq_fintype_card] at h
      omega
    unfold Function.Injective at hn
    push Not at hn
    obtain ⟨x,y,he,hxy⟩ := hn
    have hi := (erase x y hxy he).mp h
    have eq {u v : X} (hu : u ≠ y) (hv : v ≠ y) (e : f u = f v) : u = v :=
      hi (by simpa using hu) (by simpa using hv) e
    refine ⟨x,y,hxy,fun u v => ⟨?_,?_⟩⟩
    · intro e
      by_cases hu : u = y
      · subst u
        by_cases hv : v = y
        · exact .inl hv.symm
        exact .inr (.inr ⟨rfl,eq hv hxy (e.symm.trans he.symm)⟩)
      by_cases hv : v = y
      · subst v
        exact .inr (.inl ⟨eq hu hxy (e.trans he.symm),rfl⟩)
      exact .inl (eq hu hv e)
    · rintro (rfl | ⟨rfl,rfl⟩ | ⟨rfl,rfl⟩)
      · rfl
      · exact he
      · exact he.symm
  · rintro ⟨x,y,hxy,kernel⟩
    apply (erase x y hxy ((kernel x y).mpr (.inr (.inl ⟨rfl,rfl⟩)))).mpr
    intro u hu v hv h
    have eu : u ≠ y := (mem_erase.mp hu).1
    have ev : v ≠ y := (mem_erase.mp hv).1
    rcases (kernel u v).mp h with e | ⟨_,e⟩ | ⟨e,_⟩
    · exact e
    · exact (ev e).elim
    · exact (eu e).elim

/-- The test carrier at the cut is fixed before the word is chosen. -/
def machine (step : A → X → X) (read : X → Q → Bool) : FutureExecution where
  State := X
  Action := A
  Test := Q
  Outcome := Bool
  step := step
  observe := read

def ask (step : A → X → X) (read : X → Q → Bool)
    (x : X) (q : List A × Q) : Bool :=
  (machine step read).profile x q.1 q.2

private theorem ask_step (step : A → X → X) (read : X → Q → Bool)
    {x y : X} (h : ask step read x = ask step read y) (a : A) :
    ask step read (step a x) = ask step read (step a y) := by
  have he : (machine step read).profile x = (machine step read).profile y :=
    funext fun w => funext fun t => congrFun h (w,t)
  exact funext fun q => congrFun (congrFun
    ((machine step read).profile_step_congr he a) q.1) q.2

/-- Select one preparation of each label for the proof only. -/
private theorem cost_on_section [Fintype X] {view : H → X} {s : X → H}
    (section_ok : Function.RightInverse s view) {f : H → Q → Bool} (hf : Blind view f) :
    IsLeast {k | LateQuestion f k} (Nat.card (Set.range (f ∘ s))) := by
  have h := after_minimum (f ∘ s)
  constructor
  · obtain ⟨encode,out,ok⟩ := h.1
    refine ⟨encode ∘ view,out,fun u q => ?_⟩
    exact (ok (view u) q).trans (congrFun (hf _ u (section_ok _)) q)
  · rintro k ⟨encode,out,ok⟩
    exact h.2 ⟨encode ∘ s,out,fun x => ok (s x)⟩

theorem merge_of_minimum [Fintype X] {view : H → X} (onto : Function.Surjective view)
    {step : A → H → H} {read : H → Q → Bool} (blind : Blind view (ask step read))
    {n : ℕ} (h : IsLeast {k | LateQuestion (ask step read) k} n)
    (hsize : n + 1 = Fintype.card X) : ∃ x y, StableMerge view step x y := by
  obtain ⟨s,hs⟩ := onto.hasRightInverse
  rw [h.unique (cost_on_section hs blind)] at hsize
  obtain ⟨x,y,ne,hp⟩ := (one_collision _).mp hsize
  have ker (u v : H) : ask step read u = ask step read v ↔ SamePair x y (view u) (view v) := by
    rw [← blind _ u (hs _), ← blind _ v (hs _)]
    exact hp _ _
  exact ⟨x,y,ne,fun a u v h => (ker _ _).mp (ask_step step read ((ker u v).mpr h) a)⟩

/-- Only equality with points outside the collapsed pair is requested. -/
noncomputable def outside (x y : X) (u : X) (q : {z : X // z ≠ x ∧ z ≠ y}) : Bool := by
  classical
  exact decide (u = q.val)

private theorem outside_iff (x y u v : X) :
    outside x y u = outside x y v ↔ SamePair x y u v := by
  classical
  constructor
  · intro h
    have both {a b : X} (e : outside x y a = outside x y b) (ne : a ≠ b) :
        a = x ∨ a = y := by
      by_contra! hn
      have hs := congrFun e ⟨a,hn⟩
      simp [outside,Ne.symm ne] at hs
    by_cases hne : u = v
    · exact .inl hne
    have hu := both h hne
    have hv := both h.symm (Ne.symm hne)
    unfold SamePair
    grind
  · rintro (rfl | ⟨rfl,rfl⟩ | ⟨rfl,rfl⟩)
    · rfl
    · funext q
      simp [outside,q.2.1.symm,q.2.2.symm]
    · funext q
      simp [outside,q.2.1.symm,q.2.2.symm]

/-- The witness needs only the tests "is the current label z?" for z
outside the pair. Stability protects them for all subsequent words. -/
theorem minimum_of_merge [Fintype X] {view : H → X} (onto : Function.Surjective view)
    {step : A → H → H} {x y : X} (h : StableMerge view step x y) :
    let f := ask step (outside x y ∘ view)
    Blind view f ∧ IsLeast {k | LateQuestion f k} (Fintype.card X - 1) := by
  let read := outside x y ∘ view
  let f := ask step read
  have ker (u v : H) : f u = f v ↔ SamePair x y (view u) (view v) := by
    constructor
    · intro e
      exact (outside_iff _ _ _ _).mp (funext fun q => congrFun e ([],q))
    · intro he
      have eq := (machine step read).largest_observation_stable_relation
        (fun i j => SamePair x y (view i) (view j))
        (fun _ _ hk => congrFun ((outside_iff _ _ _ _).mpr hk)) h.2 he
      exact funext fun q => congrFun (congrFun eq q.1) q.2
  have blind : Blind view f := fun u v e => (ker u v).mpr (.inl e)
  refine ⟨blind,?_⟩
  obtain ⟨s,hs⟩ := onto.hasRightInverse
  have hcard : Nat.card (Set.range (f ∘ s)) + 1 = Fintype.card X := by
    apply (one_collision _).mpr
    refine ⟨x,y,h.1,fun u v => ?_⟩
    exact (ker (s u) (s v)).trans (by rw [hs u,hs v])
  rw [← hcard, Nat.add_sub_cancel]
  exact cost_on_section hs blind

/-- Exact local criterion, quantified over every menu of Boolean tests. -/
theorem missing_one_iff [Fintype X] {view : H → X} (onto : Function.Surjective view)
    (step : A → H → H) (n : ℕ) (hsize : n + 1 = Fintype.card X) :
    (∃ (T : Type) (read : H → T → Bool), Blind view (ask step read) ∧
      IsLeast {k | LateQuestion (ask step read) k} n) ↔
    ∃ x y, StableMerge view step x y := by
  constructor
  · rintro ⟨T,read,blind,h⟩
    exact merge_of_minimum onto blind h hsize
  · rintro ⟨x,y,h⟩
    have p := minimum_of_merge onto h
    rw [← hsize, Nat.add_sub_cancel] at p
    exact ⟨_,_,p⟩

/-- Only the number of moves is truncated, never the set of final questions. -/
def short (step : A → X → X) (read : X → Q → Bool) (n : ℕ)
    (u : X) (q : {p : List A × Q // p.1.length ≤ n}) : Bool :=
  ask step read u q.1

private theorem refines [Fintype X] {Y Z : Type} (f : X → Y) (g : X → Z)
    (down : ∀ x y, g x = g y → f x = f y)
    (strict : ¬∀ x y, f x = f y → g x = g y) :
    Nat.card (Set.range f) < Nat.card (Set.range g) := by
  classical
  let sub (v : Set.range g) : Set.range f := ⟨f v.2.choose, _, rfl⟩
  have sub_apply (x : X) : sub ⟨g x,x,rfl⟩ = ⟨f x,x,rfl⟩ :=
    Subtype.ext (down _ _ (show g (Set.mem_range_self x (f := g)).choose = g x from
      (Set.mem_range_self x (f := g)).choose_spec))
  rw [Nat.card_eq_fintype_card, Nat.card_eq_fintype_card]
  refine Fintype.card_lt_of_surjective_not_injective sub ?_ ?_
  · rintro ⟨_,x,rfl⟩
    exact ⟨_,sub_apply x⟩
  · exact fun inj => strict fun x y e => congrArg Subtype.val
      (inj ((sub_apply x).trans ((Subtype.ext e).trans (sub_apply y).symm)))

private theorem grow [Fintype X] (step : A → X → X) (read : X → Q → Bool)
    {u v : X} {n : ℕ} (h : short step read n u = short step read n v)
    (ne : ask step read u ≠ ask step read v) :
    Nat.card (Set.range (short step read n)) < Nat.card (Set.range (short step read (n+1))) := by
  refine refines _ _ (fun _ _ e => funext fun q => congrFun e ⟨q.1,q.2.trans (Nat.le_succ n)⟩) ?_
  intro same
  apply ne
  clear ne
  funext ⟨w,t⟩
  induction w generalizing u v with
  | nil => exact congrFun h ⟨([],t), Nat.zero_le _⟩
  | cons a w ih =>
    apply ih (u := step a u) (v := step a v)
    funext ⟨⟨b,t'⟩,hb⟩
    exact congrFun (same u v h) ⟨(a :: b,t'), Nat.succ_le_succ hb⟩

/-- A nonconstant menu starts with two or more rows. Every proper
refinement adds at least one. This also covers infinite action alphabets. -/
theorem depth_suffices [Fintype X] (step : A → X → X) (read : X → Q → Bool)
    (n : ℕ) (hsize : Fintype.card X ≤ n + 2) (u v : X) :
    short step read n u = short step read n v ↔ ask step read u = ask step read v := by
  classical
  refine ⟨fun h => ?_, fun e => funext fun q => congrFun e q.1⟩
  by_contra ne
  have lb (k : ℕ) (hk : k ≤ n+1) : k + 2 ≤ Nat.card (Set.range (short step read k)) := by
    induction k with
    | zero =>
      obtain ⟨⟨w,t⟩,hn⟩ := Function.ne_iff.mp ne
      let f := short step read 0
      let x := (machine step read).run w u
      let y := (machine step read).run w v
      have gt : 1 < Nat.card (Set.range f) := by
        rw [Nat.card_eq_fintype_card, Fintype.one_lt_card_iff]
        refine ⟨⟨f x,x,rfl⟩,⟨f y,y,rfl⟩, fun e => hn ?_⟩
        exact congrFun (congrArg Subtype.val e) ⟨([],t),le_rfl⟩
      exact gt
    | succ k ih =>
      have pre := ih (by omega)
      have row : short step read k u = short step read k v :=
        funext fun q => congrFun h ⟨q.1,q.2.trans (by omega)⟩
      exact (Nat.succ_le_succ pre).trans (grow step read row ne)
  have low := lb (n+1) le_rfl
  rw [Nat.card_eq_fintype_card] at low
  have high := Fintype.card_range_le (short step read (n+1))
  omega

/-- Choose one preparation per label. If every test through n+1 moves
ignores the choice, move n already decides equality of complete answers. -/
theorem visible_depth [Fintype X] {view : H → X} (onto : Function.Surjective view)
    {step : A → H → H} {read : H → Q → Bool} (n : ℕ) (hsize : Fintype.card X ≤ n + 2)
    (blind : Blind view (short step read (n+1))) (u v : H) :
    short step read n u = short step read n v ↔ ask step read u = ask step read v := by
  refine ⟨fun h => ?_, fun e => funext fun q => congrFun e q.1⟩
  obtain ⟨s,hs⟩ := onto.hasRightInverse
  let act (a : A) (x : X) := view (step a (s x))
  have sim (x : H) (w : List A) (t : Q) (hw : w.length ≤ n+1) :
      ask act (read ∘ s) (view x) (w,t) = ask step read x (w,t) := by
    induction w generalizing x with
    | nil => exact congrFun (blind _ x (hs _)) ⟨([],t),hw⟩
    | cons a w ih =>
      have hb : w.length ≤ n+1 := by simpa using (Nat.le_of_succ_le_succ hw).trans (Nat.le_succ n)
      exact (ih (step a (s (view x))) hb).trans
        (congrFun (blind _ x (hs _)) ⟨(a::w,t),hw⟩)
  let R (x y : H) := short step read n x = short step read n y
  have stable (a : A) (x y : H) (h : R x y) : R (step a x) (step a y) := by
    have e := (depth_suffices act (read ∘ s) n hsize (view x) (view y)).mp (by
      funext ⟨⟨b,t⟩,hb⟩
      exact (sim x b t (hb.trans (Nat.le_succ n))).trans
        ((congrFun h ⟨(b,t),hb⟩).trans (sim y b t (hb.trans (Nat.le_succ n))).symm))
    funext ⟨⟨w,t⟩,hw⟩
    exact (sim x (a::w) t (Nat.succ_le_succ hw)).symm.trans
      ((congrFun e (a::w,t)).trans (sim y (a::w) t (Nat.succ_le_succ hw)))
  have full := (machine step read).largest_observation_stable_relation R
    (fun _ _ e t => congrFun e ⟨([],t),Nat.zero_le n⟩) stable (show R u v from h)
  exact funext fun q => congrFun (congrFun full q.1) q.2

/-- The no-leakage check works even for infinitely many hidden states. -/
theorem blind_iff_short [Fintype X] {view : H → X} (onto : Function.Surjective view)
    (step : A → H → H) (read : H → Q → Bool) (n : ℕ) (hsize : Fintype.card X ≤ n + 2) :
    Blind view (ask step read) ↔ Blind view (short step read (n+1)) := by
  refine ⟨fun b x y h => funext fun q => congrFun (b x y h) q.1, ?_⟩
  intro blind x y h
  apply (visible_depth onto n hsize blind x y).mp
  exact funext fun q => congrFun (blind x y h) ⟨q.1,q.2.trans (Nat.le_succ n)⟩

open D0.Core.WitnessForcing
open D0.Foundation.DetectionCapabilityBoundary
open D0.Foundation.CurrentDataFactorization
open D0.Synthesis.ConcretePhysicalDetectorRepresentation

/-- Code the two current bits. Neither history nor the other argument
is a hidden source of information for the test. -/
def roleOf (c : Bool × Bool) : Role :=
  (if c.1 then 1 else 0, if c.2 then 1 else 0)

def onCurrent (f : Role → Bool) : Comparison :=
  fun x _ => f (roleOf (currentData x))

theorem current_test (f : Role → Bool) :
    concretePhysicalRepresentation.admissible (onCurrent f) ∧
    ∀ r : Role, ∃ x : Observation, ∀ y, onCurrent f x y = f r := by
  constructor
  · apply (factorsBoth_iff_historyInvariant _).mp
    intro x x' _ _ hx _
    exact congrArg (fun c => f (roleOf c)) hx
  · intro r
    refine ⟨⟨r.1 == 1, r.2 == 1, false⟩, fun _ => congrArg f ?_⟩
    revert r
    decide

/-- On four current labels, if no merge is stable every nonconstant
task costs two or four, including menus that do not separate all states. -/
theorem two_or_four {view : H → Role} (onto : Function.Surjective view)
    {step : A → H → H} {read : H → Q → Bool} (blind : Blind view (ask step read))
    (moves : ¬∃ x y, StableMerge view step x y)
    (active : ∃ x y q, read x q ≠ read y q) {n : ℕ}
    (late : IsLeast {k | LateQuestion (ask step read) k} n) :
    IsLeast {k | KnownQuestion (ask step read) k} 2 ∧ (n = 2 ∨ n = 4) := by
  classical
  obtain ⟨x,y,q,ne⟩ := active
  have early := before_minimum (ask step read) ⟨x,y,([],q),ne⟩
  refine ⟨early,?_⟩
  have lo : 2 ≤ n := by
    obtain ⟨encode,out,h⟩ := late.1
    exact early.2 ⟨fun u _ => encode u,out,h⟩
  have hi : n ≤ 4 := by
    obtain ⟨s,hs⟩ := onto.hasRightInverse
    rw [late.unique (cost_on_section hs blind), Nat.card_eq_fintype_card]
    exact (Fintype.card_range_le _).trans (le_of_eq card_role)
  have hne : n ≠ 3 := fun he => moves (merge_of_minimum onto blind late (by rw [he,card_role]))
  omega
open D0.Representation.Omega8Q8TypedBridge

/-- Multiply on the left by a lift of C or D in the typed product.
Only the role projection will be visible to the test. -/
def signedStep (i : Bool) (x : Omega8) : Omega8 :=
  let u := if i then D else C
  (u + x.1, x.2 ^^ (q8Cocycle u x.1 == 1))

theorem product_role (i : Bool) (x : Omega8) :
    D0.Claims.Q8.mul (omegaToDedekind ((if i then D else C),false)) (omegaToDedekind x) =
      omegaToDedekind (signedStep i x) := by
  rw [D0.Representation.PointedShell.cocycle_product]
  simp [signedStep]

def shift (i : Bool) (r : Role) : Role := (if i then D else C) + r

/-- A sufficient pair of operations. Their signs, and the effects
of all other operations on hidden states, need not be specified. -/
def HasShifts (view : H → Role) (step : A → H → H) : Prop :=
  ∀ i, ∃ a, ∀ u, view (step a u) = shift i (view u)

theorem two_shifts {view : H → Role} (onto : Function.Surjective view)
    {step : A → H → H} (moves : HasShifts view step) :
    ¬∃ x y, StableMerge view step x y := by
  rintro ⟨x,y,h⟩
  have hop (i : Bool) : SamePair x y (shift i x) (shift i y) := by
    obtain ⟨a,ha⟩ := moves i
    obtain ⟨u,rfl⟩ := onto x
    obtain ⟨v,rfl⟩ := onto y
    rw [← ha, ← ha]
    exact h.2 a u v (.inr (.inl ⟨rfl,rfl⟩))
  have check : ∀ u v : Role, u ≠ v →
      ¬(SamePair u v (shift false u) (shift false v) ∧
        SamePair u v (shift true u) (shift true v)) := by
    unfold SamePair
    decide
  exact check x y h.1 ⟨hop false,hop true⟩

private theorem allRoles : Function.Surjective (Prod.fst : Omega8 → Role) :=
  fun x => ⟨(x,false),rfl⟩

private theorem bothMoves : HasShifts Prod.fst signedStep :=
  fun i => ⟨i,fun _ => rfl⟩


/-- Reading the role only at the end already gives blindness for all
words of these two shifts. -/
theorem sign_blind {read : Omega8 → Q → Bool} (h : Blind Prod.fst read) :
    Blind Prod.fst (ask signedStep read) := by
  intro u v e
  have eq := (machine signedStep read).largest_observation_stable_relation
    (fun i j : Omega8 => i.1 = j.1)
    (fun x y hr => congrFun (h x y hr))
    (fun i _ _ hr => congrArg (shift i) hr) e
  exact funext fun q => congrFun (congrFun eq q.1) q.2

open D0.Foundation

private noncomputable def signedLabels : QuaternionGroup 2 ≃ Omega8 :=
  (Equiv.ofBijective quaternionIndex quaternion_table.1).trans
    (Equiv.ofBijective omegaToDedekind omegaToDedekind_bijective).symm

private theorem label_index (x : QuaternionGroup 2) :
    omegaToDedekind (signedLabels x) = quaternionIndex x :=
  (Equiv.ofBijective omegaToDedekind omegaToDedekind_bijective).apply_symm_apply _

/-- Two short letters give the central sign. The chronological order
C then D gives left multiplication by DC. -/
private def spelling (u : Omega8) : List Bool :=
  (if u.1.2 = 1 then [false] else []) ++
  (if u.1.1 = 1 then [true] else []) ++
  (if u.2 then [true,true] else [])

private theorem translated (read : Omega8 → Q → Bool) (u x : QuaternionGroup 2) :
    (machine signedStep read).run (spelling (signedLabels u)) (signedLabels x) =
      signedLabels (u*x) := by
  have words : ∀ a b : Omega8,
      omegaToDedekind ((spelling a).foldl (fun v i => signedStep i v) b) =
        D0.Claims.Q8.mul (omegaToDedekind a) (omegaToDedekind b) := by
    decide +kernel
  apply omegaToDedekind_bijective.1
  exact (words _ _).trans (by rw [label_index,label_index,label_index,quaternion_table.2])

def changeSign (x : Omega8) : Omega8 := (x.1,!x.2)

private theorem central (x : QuaternionGroup 2) :
    signedLabels (x * .a 2) = changeSign (signedLabels x) := by
  have flip : ∀ u : Omega8, omegaToDedekind (changeSign u) =
      D0.Claims.Q8.mul (omegaToDedekind u) 1 := by decide
  apply omegaToDedekind_bijective.1
  rw [flip,label_index,label_index,quaternion_table.2]
  rfl

/-- Detecting the sign once forces every signed state to be retained.
If no test detects it, the role projection already suffices. -/
theorem eight_iff (read : Omega8 → Q → Bool) :
    IsLeast {k | LateQuestion (ask signedStep read) k} 8 ↔
      ∃ x q, read (changeSign x) q ≠ read x q := by
  classical
  constructor
  · intro h
    by_contra! hn
    have hb : Blind (Prod.fst : Omega8 → Role) read := by
      rintro ⟨x,a⟩ ⟨y,b⟩ e
      change x = y at e
      subst y
      cases a <;> cases b
      · rfl
      · exact funext fun q => (hn (x,false) q).symm
      · exact funext fun q => hn (x,false) q
      · rfl
    obtain ⟨s,hs⟩ := allRoles.hasRightInverse
    have hc := h.unique (cost_on_section hs (sign_blind hb))
    rw [Nat.card_eq_fintype_card] at hc
    have small := (Fintype.card_range_le (ask signedStep read ∘ s)).trans (le_of_eq card_role)
    omega
  · rintro ⟨x,q,hq⟩
    obtain ⟨u,rfl⟩ := signedLabels.surjective x
    have ub : Nat.card (QuaternionGroup 2) ≤ 8 := by
      rw [Nat.card_eq_fintype_card, QuaternionGroup.card]
    have sense : SignRecovery (QuaternionGroup.a (2 : ZMod (2*2)) : QuaternionGroup 2) :=
      (sign_recovery_quaternion ub control_quaternion_orderEncoded (by decide) (by decide)).mpr
        ⟨MulEquiv.refl _⟩
    have inj := sense (fun z => read (signedLabels z) q) ⟨u,by dsimp only; rw [central]; exact hq⟩
    have full : Function.Injective (ask signedStep read) := by
      intro i j h
      obtain ⟨a,rfl⟩ := signedLabels.surjective i
      obtain ⟨b,rfl⟩ := signedLabels.surjective j
      apply congrArg signedLabels
      apply inj
      funext g
      have he := congrFun h (spelling (signedLabels g),q)
      change read ((machine signedStep read).run _ _) q =
        read ((machine signedStep read).run _ _) q at he
      rw [translated,translated] at he
      exact he
    have k := after_minimum (ask signedStep read)
    rw [Nat.card_range_of_injective full,Nat.card_eq_fintype_card,card_omega8] at k
    exact k

/-- The same yes/no question at each time. -/
def both (x : Omega8) (_ : Unit) : Bool := decide (x.1 = B)

private theorem both_visible : Blind Prod.fst (ask signedStep both) :=
  sign_blind fun _ _ h => funext fun _ => congrArg (fun r : Role => decide (r = B)) h

/-- Empty word and the two individual shifts suffice to read the role.
The sign is never read. -/
theorem one_test_minima :
    IsLeast {k | KnownQuestion (ask signedStep both) k} 2 ∧
    IsLeast {k | LateQuestion (ask signedStep both) k} 4 := by
  refine ⟨before_minimum _ ⟨(D0.A,false),(B,false),([],()),by decide⟩,?_⟩
  let s : Role → Omega8 := fun r => (r,false)
  have right : Function.RightInverse s Prod.fst := fun _ => rfl
  have h := cost_on_section right both_visible
  have inj : Function.Injective (ask signedStep both ∘ s) := by
    intro u v e
    have check : ∀ x y : Role, both (s x) () = both (s y) () →
        both (signedStep true (s x)) () = both (signedStep true (s y)) () →
        both (signedStep false (s x)) () = both (signedStep false (s y)) () → x = y := by
      unfold s
      decide
    exact check u v (congrFun e ([],())) (congrFun e ([true],())) (congrFun e ([false],()))
  rw [Nat.card_range_of_injective inj,Nat.card_eq_fintype_card,card_role] at h
  exact h

/-- This supplies both exact sizes and excludes every other nonconstant
one for the same moves and any final tests whose complete answers ignore sign.
Use of the sizes as physical extensions remains a separate hypothesis. -/
theorem role_extensions (m : ℕ) (ha : HasInvariantAddress m) :
    (∀ (T : Type) (read : Omega8 → T → Bool),
      Blind Prod.fst (ask signedStep read) →
      (∃ x y q, read x q ≠ read y q) →
      ∀ n, IsLeast {k | LateQuestion (ask signedStep read) k} n → n = 2 ∨ n = 4) ∧
    (∀ r s, IsLeast {k | KnownQuestion (ask signedStep both) k} r →
      IsLeast {k | LateQuestion (ask signedStep both) k} s →
      let b := Fintype.card Omega8 + m
      (b,b+r,b+s) = (9,11,13)) := by
  refine ⟨fun _ _ hb he _ hl =>
    (two_or_four allRoles hb (two_shifts allRoles bothMoves) he hl).2,?_⟩
  intro r s hr hs
  rw [card_omega8, (invariant_address_iff m).mp ha,
    hr.unique one_test_minima.1, hs.unique one_test_minima.2]

/-- The issuer need not be deterministic, injective or frugal. Count
different answers on reachable messages. -/
def outputs {M Y : Type} (issued : H → M → Prop) (decode : M → Y) : Set Y :=
  {y | ∃ x m, issued x m ∧ decode m = y}

theorem outputs_eq_range {M Y : Type} (f : H → Y)
    (issued : H → M → Prop) (decode : M → Y)
    (total : ∀ x, ∃ m, issued x m)
    (correct : ∀ x m, issued x m → decode m = f x) :
    outputs issued decode = Set.range f := by
  ext y
  constructor
  · rintro ⟨x,m,h,rfl⟩
    exact ⟨x,(correct x m h).symm⟩
  · rintro ⟨x,rfl⟩
    obtain ⟨m,h⟩ := total x
    exact ⟨x,m,h,correct x m h⟩

/-- Fix one public early request, here the empty word. On the late cut
retain answers to every word. No optimality of either implementation
appears. Additional physical tests might refine these two sets. -/
theorem observed_extensions (m : ℕ) (ha : HasInvariantAddress m) {R S : Type}
    (early : Omega8 → R → Prop) (later : Omega8 → S → Prop)
    (bit : R → Bool) (row : S → List Bool × Unit → Bool)
    (te : ∀ x, ∃ r, early x r) (tl : ∀ x, ∃ s, later x s)
    (ce : ∀ x r, early x r → bit r = both x ())
    (cl : ∀ x s, later x s → ∀ q, row s q = ask signedStep both x q) :
    let b := Fintype.card Omega8 + m
    (b,b+Nat.card (outputs early bit),b+Nat.card (outputs later row)) = (9,11,13) := by
  have e : outputs early bit = Set.univ := by
    rw [outputs_eq_range (fun x => both x ()) early bit te ce]
    apply Set.eq_univ_of_forall
    rintro (_|_)
    · exact ⟨(D0.A,false),rfl⟩
    · exact ⟨(B,false),rfl⟩
  have l := outputs_eq_range (ask signedStep both) later row tl
    (fun x s h => funext (cl x s h))
  have hl := (after_minimum (ask signedStep both)).unique one_test_minima.2
  rw [card_omega8,(invariant_address_iff m).mp ha,e,l,hl]
  simp

/-- A family of tests, each recognizing one possible label. Distinct
addressed labels need distinct rows. All others share the zero row. -/
theorem singleton_menu [Finite X] [DecidableEq X] {view : H → X} (onto : Function.Surjective view)
    (addr : Q → X) (f : H → Q → Bool)
    (answers : ∀ x q, f x q = decide (view x = addr q)) :
    IsLeast {n | LateQuestion f n}
      (min (Nat.card X) ((Set.range addr).ncard + 1)) := by
  classical
  letI := Fintype.ofFinite X
  obtain ⟨s,hs⟩ := onto.hasRightInverse
  have hc := cost_on_section hs (f := f) (fun x y h => funext fun q => by rw [answers,answers,h])
  let r := f ∘ s
  let t := Set.range addr
  have e (x : X) (q : Q) : r x q = decide (x = addr q) := by
    change f (s x) q = _
    simp only [answers,hs x]
  have inj : Set.InjOn r t := by
    rintro _ ⟨q,rfl⟩ y _ hy
    have h := congrFun hy q
    rw [e,e] at h
    simpa [eq_comm] using h
  suffices eq : (Set.range r).ncard = min (Nat.card X) (t.ncard + 1) by
    rw [← eq]
    exact hc
  by_cases all : t = Set.univ
  · rw [← Set.image_univ,← all,inj.ncard_image,all,Set.ncard_univ]
    omega
  let z : Q → Bool := fun _ => false
  have zero (x : X) (hx : x ∉ t) : r x = z := by
    funext q
    have h : x ≠ addr q := fun hh => hx ⟨q,hh.symm⟩
    simp [e,h,z]
  obtain ⟨x,hx⟩ := not_forall.mp (fun he : ∀ x, x ∈ t => all (Set.eq_univ_of_forall he))
  have notin : z ∉ r '' t := by
    rintro ⟨_,⟨q,rfl⟩,h⟩
    have hk := congrFun h q
    simp [e,z] at hk
  have hr : Set.range r = insert z (r '' t) := by
    ext y
    constructor
    · rintro ⟨u,rfl⟩
      by_cases hu : u ∈ t
      · exact .inr ⟨u,hu,rfl⟩
      · exact .inl (zero u hu)
    · rintro (rfl | ⟨u,_,rfl⟩)
      · exact ⟨x,zero _ hx⟩
      · exact ⟨u,rfl⟩
  have lt := Set.ncard_lt_ncard (show t ⊂ Set.univ from ⟨Set.subset_univ _,fun h => hx (h (Set.mem_univ _))⟩)
  rw [Set.ncard_univ] at lt
  rw [hr,Set.ncard_insert_of_notMem notin (t.toFinite.image r),inj.ncard_image]
  omega

/-- Pull the final test back through the actual word of moves. -/
def target : List Bool → Role
  | [] => B
  | a :: w => shift a (target w)

def menu (word : Q → List Bool) (x : Omega8) (q : Q) : Bool :=
  ask signedStep both x (word q,())

private theorem pull (w : List Bool) (x : Omega8) :
    ask signedStep both x (w,()) = decide (x.1 = target w) := by
  induction w generalizing x with
  | nil => rfl
  | cons a w ih =>
    have flip : ∀ i : Bool, ∀ u v : Role, shift i u = v ↔ u = shift i v := by decide
    change ask signedStep both (signedStep a x) (w,()) = _
    rw [ih]
    apply decide_eq_decide.mpr
    exact flip a x.1 (target w)

theorem menu_minimum (word : Q → List Bool) :
    IsLeast {k | LateQuestion (menu word) k}
      (min 4 ((Set.range (target ∘ word)).ncard + 1)) := by
  have h := singleton_menu allRoles (target ∘ word) (menu word) (fun x q => by
    simpa only [menu,Function.comp_apply] using pull (word q) x)
  rw [Nat.card_eq_fintype_card,card_role] at h
  exact h

/-- Count commands only. Their order is retained in the question. -/
def counts : List Bool → ℕ × ℕ
  | [] => (0,0)
  | true :: w => ((counts w).1+1,(counts w).2)
  | false :: w => ((counts w).1,(counts w).2+1)

private theorem make_counts (u : ℕ × ℕ) : ∃ w, counts w = u := by
  rcases u with ⟨i,j⟩
  induction i with
  | zero =>
    induction j with
    | zero => exact ⟨[],rfl⟩
    | succ j ih =>
      obtain ⟨w,hw⟩ := ih
      exact ⟨false :: w, by simp [counts,hw]⟩
  | succ i ih =>
    obtain ⟨w,hw⟩ := ih
    exact ⟨true :: w, by simp [counts,hw]⟩

def key (u : ℕ × ℕ) : Role := ((u.1 : ZMod 2),(u.2 : ZMod 2))

theorem target_counts (w : List Bool) : target w = B + key (counts w) := by
  induction w with
  | nil => rfl
  | cons i w ih =>
    have left (m n : ℕ) : (D + (B + key (m,n))) = B + key (m+1,n) := by
      have h : key (m+1,n) = D + key (m,n) := by
        change ((↑(m+1) : ZMod 2),(n : ZMod 2)) = (1+(m : ZMod 2),0+(n : ZMod 2))
        simp [add_comm]
      rw [h,add_left_comm]
    have right (m n : ℕ) : (C + (B + key (m,n))) = B + key (m,n+1) := by
      have h : key (m,n+1) = C + key (m,n) := by
        change ((m : ZMod 2),(↑(n+1) : ZMod 2)) = (0+(m : ZMod 2),1+(n : ZMod 2))
        simp [add_comm]
      rw [h,add_left_comm]
    cases i
    · rw [target,ih]; exact right _ _
    · rw [target,ih]; exact left _ _

def charge (a b : ℝ) (u : ℕ × ℕ) : ℝ := u.1*a + u.2*b

/-- Three distinct parity vectors would give a nonzero determinant
modulo two, although the three count vectors are on a line. -/
private theorem collinear {a b t : ℝ} (ha : 0 < a) {u v z : ℕ × ℕ}
    (hu : charge a b u = t) (hv : charge a b v = t) (hz : charge a b z = t) :
    key u = key v ∨ key u = key z ∨ key v = key z := by
  have h : ((u.1:ℝ)-z.1) * ((v.2:ℝ)-z.2) - ((u.2:ℝ)-z.2) * ((v.1:ℝ)-z.1) = 0 := by
    apply mul_left_cancel₀ ha.ne'
    unfold charge at hu hv hz
    linear_combination ((v.2:ℝ)-z.2) * hu - ((u.2:ℝ)-z.2) * hv + ((u.2:ℝ)-v.2) * hz
  have hi : ((u.1:ℤ)-z.1) * ((v.2:ℤ)-z.2) - ((u.2:ℤ)-z.2) * ((v.1:ℤ)-z.1) = 0 := by
    exact_mod_cast h
  have hc := congrArg (fun n : ℤ => (n : ZMod 2)) hi
  dsimp only at hc
  push_cast at hc
  have parity : ∀ x y w : ZMod 2 × ZMod 2,
      (x.1-w.1)*(y.2-w.2) - (x.2-w.2)*(y.1-w.1) = 0 → x = y ∨ x = w ∨ y = w := by
    decide
  exact parity ((u.1:ZMod 2),u.2) ((v.1:ZMod 2),v.2) ((z.1:ZMod 2),z.2) hc

/-- If distinct count vectors have the same parity, their midpoint
is an integral alternative with strictly smaller distance. -/
private theorem other_key {a b t : ℝ} {u v : ℕ × ℕ}
    (hu : charge a b u = t) (hv : charge a b v = t) (ne : u ≠ v) :
    ∃ z, charge a b z = t ∧ key u ≠ key z := by
  by_cases h : key u = key v
  · let z := ((u.1+v.1)/2,(u.2+v.2)/2)
    have p1 : u.1 % 2 = v.1 % 2 := by
      simpa [key,ZMod.val_natCast] using congrArg (fun k : ZMod 2 × ZMod 2 => k.1.val) h
    have p2 : u.2 % 2 = v.2 % 2 := by
      simpa [key,ZMod.val_natCast] using congrArg (fun k : ZMod 2 × ZMod 2 => k.2.val) h
    have l : 2*z.1 = u.1+v.1 := by dsimp [z]; omega
    have r : 2*z.2 = u.2+v.2 := by dsimp [z]; omega
    have hz : charge a b z = t := by
      have l' : 2*(z.1:ℝ) = u.1+v.1 := by exact_mod_cast l
      have r' : 2*(z.2:ℝ) = u.2+v.2 := by exact_mod_cast r
      unfold charge at *
      linear_combination a/2 * l' + b/2 * r' + hu/2 + hv/2
    have nd : u.1 ≠ v.1 ∨ u.2 ≠ v.2 := by
      by_contra! h
      exact ne (Prod.ext h.1 h.2)
    have nz : u ≠ z := by
      intro h
      have h₁ := congrArg Prod.fst h
      have h₂ := congrArg Prod.snd h
      omega
    exact other_key hu hz nz
  exact ⟨v,hv,h⟩
termination_by (u.1 - v.1) + (v.1 - u.1) + (u.2 - v.2) + (v.2 - u.2)
decreasing_by omega

/-- A reading of the exact work differs from an upper bound on it. -/
def paid (a b t : ℝ) (w : {w : List Bool // charge a b (counts w) = t}) := w.val

private theorem addressed {a b t : ℝ} {u : ℕ × ℕ} (hu : charge a b u = t) :
    B + key u ∈ Set.range (target ∘ paid a b t) := by
  obtain ⟨w,rfl⟩ := make_counts u
  exact ⟨⟨w,hu⟩,target_counts w⟩

open scoped Classical in
/-- For a nonempty exact reading, a unique pair of command counts
costs two messages. At least two different pairs cost exactly three. -/
theorem exact_work {a b t : ℝ} (ha : 0 < a) {u : ℕ × ℕ} (hu : charge a b u = t) :
    IsLeast {k | LateQuestion (menu (paid a b t)) k}
      (if ∃ v, charge a b v = t ∧ u ≠ v then 3 else 2) := by
  have p := menu_minimum (paid a b t)
  split_ifs with h
  · obtain ⟨v,hv,ne⟩ := h
    obtain ⟨z,hz,diff⟩ := other_key hu hv ne
    have hset : Set.range (target ∘ paid a b t) = {B + key u, B + key z} := by
      ext r
      constructor
      · rintro ⟨⟨w,hw⟩,rfl⟩
        change target w ∈ _
        rw [target_counts]
        rcases collinear ha hu hz hw with eq | eq | eq
        · exact (diff eq).elim
        · exact .inl (congrArg (B+·) eq.symm)
        · exact .inr (congrArg (B+·) eq.symm)
      · rintro (rfl|rfl)
        · exact addressed hu
        · exact addressed hz
    have d : B + key u ≠ B + key z := fun h => diff (add_left_cancel h)
    rw [hset, Set.ncard_pair d] at p
    exact p
  · have hset : Set.range (target ∘ paid a b t) = {B + key u} := by
      ext r
      constructor
      · rintro ⟨⟨w,hw⟩,rfl⟩
        have e : u = counts w := Classical.byContradiction fun he => h ⟨_,hw,he⟩
        exact (target_counts w).trans (congrArg (fun c => B + key c) e.symm)
      · rintro rfl
        exact addressed hu
    rw [hset,Set.ncard_singleton] at p
    exact p

/-- Unit costs give three at every fixed positive length. The distinct
costs of one and two give three at every fixed work reading from two. -/
theorem exact_clocks (n : ℕ) :
    IsLeast {k | LateQuestion (menu (paid 1 1 (n+1))) k} 3 ∧
    IsLeast {k | LateQuestion (menu (paid 1 2 (n+2))) k} 3 := by
  have u : charge 1 1 (n+1,0) = n+1 := by simp [charge]
  have v : charge 1 2 (n+2,0) = n+2 := by simp [charge]
  have e := exact_work (by norm_num) u
  have f := exact_work (by norm_num) v
  rw [if_pos ⟨(n,1), by simp [charge], by simp⟩] at e
  rw [if_pos ⟨(n,1), by simp [charge], by simp⟩] at f
  exact ⟨e,f⟩

/-! A different restriction: the word is drawn at the leaves of a finite
complete prefix tree, independently of the preparation. The writer commits
first. Every leaf is possible. Charge only the letters making the request.
Here true is the short letter (cost one) and false the long one (cost two). -/

def leaves : Tree Unit → Finset (List Bool)
  | .nil => {[]}
  | .node _ l r => (leaves l).image (true :: ·) ∪ (leaves r).image (false :: ·)

def byTree (t : Tree Unit) := menu (fun q : ↥(leaves t) => q.val)

def need (t : Tree Unit) := min 4 (((leaves t).image target).card + 1)

theorem tree_minimum (t : Tree Unit) : IsLeast {k | LateQuestion (byTree t) k} (need t) := by
  have he : Set.range (target ∘ (fun q : ↥(leaves t) => q.val)) =
      (↑((leaves t).image target) : Set Role) := by
    ext x
    simp [Set.mem_range]
  have p := menu_minimum (fun q : ↥(leaves t) => q.val)
  rw [he,Set.ncard_coe_finset] at p
  exact p

def lastCharge : Tree Unit → ℕ
  | .nil => 0
  | .node _ l r => max (1 + lastCharge l) (2 + lastCharge r)

noncomputable def mu : ℝ := p + 2*p^2

noncomputable def meanWork : Tree Unit → ℝ
  | .nil => 0
  | .node _ l r => mu + p * meanWork l + p^2 * meanWork r

def once : Tree Unit := .node () .nil .nil
def fast : Tree Unit := .node () once .nil
def cheap : Tree Unit := .node () .nil once

private theorem nonneg (t : Tree Unit) : 0 ≤ meanWork t := by
  have hp := p_positive
  induction t with
  | nil => exact le_rfl
  | node _ _ _ hl hr =>
    rw [meanWork]
    unfold mu
    positivity

private theorem extra {l r : Tree Unit} {u : Unit}
    (h : need (.node u l r) = 4) : l ≠ .nil ∨ r ≠ .nil := by
  by_contra! e
  rw [e.1,e.2] at h
  cases u
  exact absurd h (by decide)

private theorem split_cost {t : Tree Unit} (h : t ≠ .nil) :
    2 ≤ lastCharge t ∧ mu ≤ meanWork t := by
  cases t with
  | nil => exact (h rfl).elim
  | node _ l r =>
    have hp := p_positive
    constructor
    · rw [lastCharge]; omega
    · rw [meanWork]
      exact (le_add_of_nonneg_right (mul_nonneg hp.le (nonneg l))).trans
        (le_add_of_nonneg_right (mul_nonneg (sq_nonneg _) (nonneg r)))

/-- Both lower bounds refer to the same observable question. A deadline
of three forces a split on the more probable letter. -/
theorem price_of_four (t : Tree Unit)
    (h : IsLeast {k | LateQuestion (byTree t) k} 4) :
    3 ≤ lastCharge t ∧ mu * (1+p^2) ≤ meanWork t ∧
    (lastCharge t ≤ 3 → mu * (1+p) ≤ meanWork t) := by
  have n := (tree_minimum t).unique h
  have hp := p_positive
  have hm : 0 < mu := by unfold mu; positivity
  have pr : p^2 ≤ p := by nlinarith [p_unit_closure]
  cases t with
  | nil => exact absurd n (by decide)
  | node u l r =>
    rw [lastCharge,meanWork]
    rcases extra n with hl | hr
    · obtain ⟨bl,el⟩ := split_cost hl
      have h1 := mul_le_mul_of_nonneg_left el hp.le
      have h2 := mul_nonneg (sq_nonneg p) (nonneg r)
      have h3 := mul_le_mul_of_nonneg_right pr hm.le
      exact ⟨by omega,by linarith,fun _ => by linarith⟩
    · obtain ⟨br,er⟩ := split_cost hr
      have h1 := mul_le_mul_of_nonneg_left er (sq_nonneg p)
      have h2 := mul_nonneg hp.le (nonneg l)
      exact ⟨by omega,by linarith,by omega⟩

theorem attained :
    IsLeast {k | LateQuestion (byTree fast) k} 4 ∧ lastCharge fast = 3 ∧
    meanWork fast = mu * (1+p) ∧
    IsLeast {k | LateQuestion (byTree cheap) k} 4 ∧ lastCharge cheap = 4 ∧
    meanWork cheap = mu * (1+p^2) := by
  refine ⟨?_,by decide,?_,?_,by decide,?_⟩
  · exact (show need fast = 4 by decide) ▸ tree_minimum fast
  · simp [fast,once,meanWork]; ring
  · exact (show need cheap = 4 by decide) ▸ tree_minimum cheap
  · simp [cheap,once,meanWork]; ring

end D0.Synthesis.FutureQuestions
