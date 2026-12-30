import D0Layers

/- Tariff -/
namespace D0.Condensed.Exchange.Paid
open D0 D0.Foundation D0.CondensedAnchor Records TorusDecoder Function Reversible TwoSidedGoldenSFT Four Live Aligned Device Timing Sensor Port
open D0.Foundation.EmpiricalTheoryFactorization D0.Foundation.VerifiabilityNecessity
open D0.Foundation.VerificationCore D0.Foundation.TheoryTransfer
open scoped goldenRatio

section

/-- true consumes the active letter. false switches the two readable
streams. A public common balance is never replenished. -/
abbrev Program := List Bool
abbrev Receipt := ℕ × List Bool × List Bool

noncomputable def work (U : Act) (d : Charge) (price : ℕ) : Bool → ℕ × X → ℕ × X
  | _,(0,x) => (0,x)
  | true,(h+1,x) => (h+1-d x,U x)
  | false,(h+1,x) => (h+1-price,turn x)

noncomputable def device (U : Act) (d : Charge) (price : ℕ) : FutureExecution where
  State := ℕ × X
  Action := Bool
  Test := Unit
  Outcome := Answer
  step := work U d price
  observe p _ := observe (p.1,beta p.2)

def restore (h : ℕ) (v : List Bool) := cut h (finiteStream v)

def step (price : ℕ) : Bool → Receipt → Receipt
  | _,(0,_,_) => (0,[],[])
  | false,(h+1,s,t) => (h+1-price,t,restore (h+1-price-price) s)
  | true,(h+1,a::s,t) => (h+1-cost a,s,cut (h+1-cost a-price) (put a (finiteStream t)))
  | true,(_,[],_) => (0,[],[])

def book (price : ℕ) : FutureExecution where
  State := Receipt
  Action := Bool
  Test := Unit
  Outcome := Answer
  step := step price
  observe p _ := p.2.1.head?

noncomputable def store (price : ℕ) (p : ℕ × X) : Receipt :=
  (p.1,cut p.1 (beta p.2),cut (p.1-price) (tap p.2))

theorem truncate {h H : ℕ} (le : h ≤ H) (s : History) :
    restore h (cut H s) = cut h s := coarsen le (cut_prepend H s allA)

theorem repush {h H : ℕ} (le : h ≤ H) (s : History) (a : Bool) :
    cut h (put a (finiteStream (cut H s))) = cut h (put a s) := by
  cases h with
  | zero => simp
  | succ h =>
    rw [cut_put,cut_put]
    exact congrArg (List.cons _) (truncate (by omega : h+1-cost a ≤ H) s)

variable {U : Act}
theorem step_ok (a : Law U) (b : Forward U) (price : ℕ) (cmd : Bool) (p : ℕ × X) :
    step price cmd (store price p) = store price (work U refFee price cmd p) := by
  rcases p with ⟨_|h,x⟩
  · cases cmd <;> simp [step,store,work]
  cases cmd with
  | false =>
    simp only [work,store,step,first_turn,second_turn]
    rw [truncate (by omega : h+1-price-price ≤ h+1)]
  | true =>
    simp only [work,store,refFee,a _,b _,cut_succ h (beta x),step]
    rw [repush (by omega : h+1-cost (beta x 0)-price ≤ h+1-price)]

noncomputable def transform (a : Law U) (b : Forward U) (price : ℕ) :
    Interpretation (device U refFee price) (book price) where
  stateMap := store price
  actionWord u := [u]
  testMap := id
  outcomeMap := id
  outcome_injective := injective_id
  step_commutes u p := (step_ok a b price u p).symm
  observe_commutes := by
    rintro ⟨h,x⟩ _
    change (cut h (beta x)).head? = observe (h,beta x)
    cases h with
    | zero => simp [observe]
    | succ h => rw [cut_succ]; rfl

theorem compile (a : Law U) (b : Forward U) (price : ℕ) (w : Program) :
    (transform a b price).compile w = w := by
  induction w with
  | nil => rfl
  | cons u w ih =>
    change u :: (transform a b price).compile w = u :: w
    rw [ih]

def run (price : ℕ) (p : Receipt) (w : Program) : Answer :=
  (w.foldl (fun r c => step price c r) p).2.1.head?

noncomputable def reply (U : Act) (d : Charge) (price h : ℕ) (x : X) (w : Program) : Answer :=
  (device U d price).profile (h,x) w ()

theorem transfer (a : Law U) (b : Forward U) (price h : ℕ) (x : X) :
    run price (store price (h,x)) = reply U refFee price h x := by
  funext w
  have t := (transform a b price).profile_commutes (h,x) w ()
  rw [compile] at t
  exact t

end
end D0.Condensed.Exchange.Paid

/- Minimal -/
namespace D0.Condensed.Exchange.Paid
open D0 D0.Foundation D0.CondensedAnchor Records TorusDecoder Function Reversible TwoSidedGoldenSFT Four Live Aligned Device Timing Sensor Port
open D0.Foundation.EmpiricalTheoryFactorization D0.Foundation.VerifiabilityNecessity
open D0.Foundation.VerificationCore D0.Foundation.TheoryTransfer
open scoped goldenRatio

section

variable {U : Act} {d : Charge} {price h : ℕ} {x y : X}

def straight (w : Commands) : Program := w.map fun _ => true

theorem silent (U : Act) (d : Charge) (price : ℕ) (x : X) (w : Program) :
    reply U d price 0 x w = none := by
  induction w with
  | nil => rfl
  | cons b w ih => exact ih

theorem push_button (U : Act) (d : Charge) (price h : ℕ) (x : X) (w : Commands) :
    reply U d price h x (straight w) = ask U d h x w := by
  induction w generalizing h x with
  | nil => rfl
  | cons a w ih =>
    cases h with
    | zero => rw [silent,Live.empty]
    | succ h => exact ih _ _

theorem turned (U : Act) (d : Charge) (price h : ℕ) (x : X) (w : Commands) :
    reply U d price h x (false :: straight w) = ask U d (h-price) (turn x) w := by
  cases h with
  | zero => rw [silent,Nat.zero_sub,Live.empty]
  | succ h => exact push_button _ _ _ _ _ _

theorem first (a : Law U) (price h : ℕ) (x : X) (w : Commands) :
    reply U refFee price h x (straight w) = play (cut h (beta x)) w := by
  rw [push_button,all_calls a,unpack_block,full,join_raw]

theorem second (a : Law U) (price h : ℕ) (x : X) (w : Commands) :
    reply U refFee price h x (false :: straight w) = play (cut (h-price) (tap x)) w := by
  rw [turned,all_calls a,unpack_block,full,join_raw,first_turn]

/-- A separating program need switch at most once. -/
theorem necessary (a : Law U) (e : reply U refFee price h x = reply U refFee price h y) :
    cut h (beta x) = cut h (beta y) ∧ cut (h-price) (tap x) = cut (h-price) (tap y) := by
  constructor
  · apply play_injective
    funext w
    rw [← first a price,← first a price,e]
  · apply play_injective
    funext w
    rw [← second a price,← second a price,e]

theorem exact_pair (a : Law U) (b : Forward U) (price h : ℕ) (x y : X) :
    reply U refFee price h x = reply U refFee price h y ↔
      cut h (beta x) = cut h (beta y) ∧ cut (h-price) (tap x) = cut (h-price) (tap y) := by
  refine ⟨necessary a,?_⟩
  rintro ⟨p,q⟩
  rw [← transfer a b,← transfer a b]
  simp only [store,p,q]

theorem profile_same (a : Law U) (b : Forward U) (price h : ℕ) (x y : X) :
    (device U refFee price).profile (h,x) = (device U refFee price).profile (h,y) ↔
      store price (h,x) = store price (h,y) := by
  have eq : (device U refFee price).profile (h,x) = (device U refFee price).profile (h,y) ↔
      reply U refFee price h x = reply U refFee price h y := by
    constructor
    · intro e; exact funext (fun w => congrFun (congrFun e w) ())
    · intro e; funext w t; cases t; exact congrFun e w
  rw [eq,exact_pair a b]
  simp [store]

theorem independently (a : Law U) (b : Forward U) (price h : ℕ) (x y : X)
    (E : TheoryVerification (device U refFee price).futureEmpiricalTheory)
    (l : E.protocol.Line) (c : E.protocol.Catalogue) :
    E.protocol.compare l c (representedRecord E (h,x)) (representedRecord E (h,y)) =
      true ↔ store price (h,x) ≠ store price (h,y) := by
  rw [representedComparison_iff,ne_eq,ne_eq,profile_same a b]

theorem restricted (a : Law U) (b : Forward U) (price h : ℕ) (x y : X) :
    reply U refFee price h x ≠ reply U refFee price h y ↔
    ∃ w, reply U refFee price h x (straight w) ≠ reply U refFee price h y (straight w) ∨
      reply U refFee price h x (false :: straight w) ≠ reply U refFee price h y (false :: straight w) := by
  constructor
  · intro diff
    by_contra! same
    apply diff
    apply (exact_pair a b _ _ _ _).mpr
    constructor
    · apply play_injective
      funext w
      rw [← first a price,← first a price]
      exact (same w).1
    · apply play_injective
      funext w
      rw [← second a price,← second a price]
      exact (same w).2
  · rintro ⟨w,h⟩ eq
    simp [eq] at h

end
end D0.Condensed.Exchange.Paid

/- RankTwo -/
namespace D0.Condensed.Exchange.Paid
open D0 D0.Foundation D0.CondensedAnchor Records TorusDecoder Function Reversible TwoSidedGoldenSFT Four Live Aligned Device Timing Sensor Port
open D0.Foundation.EmpiricalTheoryFactorization D0.Foundation.VerifiabilityNecessity
open D0.Foundation.VerificationCore D0.Foundation.TheoryTransfer
open scoped goldenRatio

section

variable {U : Act} {d : Charge} {price h : ℕ} {x y : X}

/-- Lexicographic unranking of a stopped list. -/
def unrank : ℕ → ℕ → List Bool
  | 0,_ => []
  | j+1,i => if i < count j then true :: unrank j i
    else false :: unrank (j-1) (i-count j)
termination_by n _ => n

theorem unrank_ok (h : ℕ) (s : History) : unrank h (index h s) = cut h s := by
  induction h using Nat.strong_induction_on generalizing s with
  | h h ih =>
    cases h with
    | zero => rw [unrank,cut_zero]
    | succ j =>
      rw [unrank,index_succ,cut_succ]
      cases e : s 0
      · have later := ih (j-1) (by omega) (drop s)
        simp only [cost, Bool.false_eq_true,if_false,show j+1-2=j-1 by omega]
        rw [if_neg (by omega),Nat.add_sub_cancel_left,later]
      · have first := index_lt j (drop s)
        simp only [cost,if_true,Nat.add_sub_cancel,zero_add,if_pos first,ih j (by omega)]

abbrev Codes (price h : ℕ) := Fin (count h) × Fin (count (h-price))
def size (price h : ℕ) := count h * count (h-price)
def ids (price h : ℕ) (s t : History) : Codes price h :=
  (⟨index h s,index_lt _ _⟩,⟨index (h-price) t,index_lt _ _⟩)
def label (price h : ℕ) (s t : History) : Fin (size price h) :=
  finProdFinEquiv (ids price h s t)
def packet (price h : ℕ) (i : Fin (size price h)) : Receipt :=
  let v : Codes price h := finProdFinEquiv.symm i
  (h,unrank h v.1.val,unrank (h-price) v.2.val)

theorem unpacked (price h : ℕ) (x : X) :
    packet price h (label price h (beta x) (tap x)) = store price (h,x) := by
  simp [packet,label,ids,unrank_ok,store]

/-- One actual initial integer suffices, all processing after that
uses finite lists, natural numbers, and Boolean values. -/
def encode (price h v : ℕ) :=
  label price h (finiteStream (letters h v)) (finiteStream (extraBits h v))

theorem encoded (price h : ℕ) (x : X) :
    encode price h (lower x h).val = label price h (beta x) (tap x) := by
  have e := cut_prefixOf h (beta x)
  have u := coarsen (Nat.sub_le h price) (cut_prefixOf h (tap x))
  rw [encode,letters_ok,extra_ok,label,label]
  apply congrArg
  apply Prod.ext
  · exact Fin.ext (congrArg (rank h) e)
  · exact Fin.ext (congrArg (rank (h-price)) u)

def get (price h : ℕ) (i : Fin (size price h)) := run price (packet price h i)
theorem algorithm (a : Law U) (b : Forward U) (price h : ℕ) (x : X) :
    get price h (encode price h (lower x h).val) = reply U refFee price h x := by
  rw [get,encoded,unpacked,transfer a b]

end
end D0.Condensed.Exchange.Paid

/- Capacity -/
namespace D0.Condensed.Exchange.Paid
open D0 D0.Foundation D0.CondensedAnchor Records TorusDecoder Function Reversible TwoSidedGoldenSFT Four Live Aligned Device Timing Sensor Port
open D0.Foundation.EmpiricalTheoryFactorization D0.Foundation.VerifiabilityNecessity
open D0.Foundation.VerificationCore D0.Foundation.TheoryTransfer
open scoped goldenRatio

section

variable {U : Act} {d : Charge} {price h : ℕ} {x y : X}

noncomputable def names (price h : ℕ) (x : X) := label price h (beta x) (tap x)

theorem onto (price h : ℕ) : Surjective (names price h) := by
  intro i
  let z : Codes price h := finProdFinEquiv.symm i
  obtain ⟨s,e⟩ := index_onto h z.1 z.1.isLt
  obtain ⟨t,f⟩ := index_onto (h-price) z.2 z.2.isLt
  refine ⟨loadPair (⟨0,by decide⟩,s,t),?_⟩
  rw [names,label,load_beta,load_tap]
  have r : ids price h s t = z := Prod.ext (Fin.ext e) (Fin.ext f)
  rw [r]
  exact finProdFinEquiv.apply_symm_apply _

def Enough (U : Act) (d : Charge) (price h : ℕ) {T : Type} (tag : X → T) :=
  ∃ read : T → Program → Answer, ∀ x, read (tag x) = reply U d price h x

/-- Minimality includes encoders that use arbitrary hidden archive fields. -/
theorem factor_iff (a : Law U) (b : Forward U) (price h : ℕ) {T : Type} (tag : X → T) :
    Enough U refFee price h tag ↔ ∃ g, names price h = g ∘ tag := by
  constructor
  · rintro ⟨read,e⟩
    have one : Nonempty X := ⟨Layers.baseline⟩
    refine ⟨names price h ∘ invFun tag,?_⟩
    funext x
    have same : tag (invFun tag (tag x)) = tag x := invFun_eq ⟨x,rfl⟩
    have eq : reply U refFee price h x = reply U refFee price h (invFun tag (tag x)) := by
      rw [← e,← e,same]
    obtain ⟨i,j⟩ := necessary a eq
    simp only [comp_apply,names,label]
    apply congrArg
    exact Prod.ext (Fin.ext (congrArg (rank h) i)) (Fin.ext (congrArg (rank (h-price)) j))
  · rintro ⟨g,e⟩
    refine ⟨get price h ∘ g,fun x => ?_⟩
    have same : names price h x = g (tag x) := congrFun e x
    rw [comp_apply,← same,names,get,unpacked,transfer a b]

theorem memory_iff (a : Law U) (b : Forward U) (price h K : ℕ) :
    (∃ tag : X → Fin K, Enough U refFee price h tag) ↔ size price h ≤ K := by
  constructor
  · rintro ⟨tag,pass⟩
    obtain ⟨g,hg⟩ := (factor_iff a b _ _ _).mp pass
    have q := onto price h
    rw [hg] at q
    have onto_g : Surjective g := fun y => by
      obtain ⟨x,e⟩ := q y
      exact ⟨tag x,e⟩
    simpa using Fintype.card_le_of_surjective g onto_g
  · intro fit
    let emb := Fin.castLE fit
    have e : Injective emb := fun _ _ eq => Fin.ext (congrArg (fun i : Fin K => i.val) eq)
    have one : Nonempty (Fin (size price h)) := ⟨names price h Layers.baseline⟩
    exact ⟨emb ∘ names price h,(factor_iff a b _ _ _).mpr
      ⟨invFun emb,funext fun _ => (leftInverse_invFun e _).symm⟩⟩

theorem no_cheaper (a : Law U) (price h : ℕ) {T : Type} [Fintype T]
    (tag : X → T) (ok : Enough U refFee price h tag) : size price h ≤ Fintype.card T := by
  obtain ⟨read,e⟩ := ok
  choose x hx using onto price h
  have inj : Injective (tag ∘ x) := by
    intro i j t
    have same : reply U refFee price h (x i) = reply U refFee price h (x j) := by
      rw [← e,← e,show tag (x i) = tag (x j) from t]
    obtain ⟨f,g⟩ := necessary a same
    rw [← hx i,← hx j,names,names,label,label]
    apply congrArg
    exact Prod.ext (Fin.ext (congrArg (rank h) f)) (Fin.ext (congrArg (rank (h-price)) g))
  simpa using Fintype.card_le_of_injective _ inj

theorem stage_iff (a : Law U) (b : Forward U) (price h j : ℕ) :
    ReadsAt j (reply U refFee price (h+1)) ↔ stage (h+1) ≤ j := by
  constructor
  · intro access
    obtain ⟨read,e⟩ := access
    apply (visible_first_stage (visible_of_shift a (h+1)) j).mp
    refine ⟨fun v w => read v (straight w),fun x => ?_⟩
    funext w
    dsimp only
    rw [e,push_button]
    rfl
  · intro le
    apply ReadsAt.mono (n:=stage (h+1)) _ le
    exact ⟨fun v => get price (h+1) (encode price (h+1) v.val),algorithm a b _ _⟩

end
end D0.Condensed.Exchange.Paid

/- Controls -/
namespace D0.Condensed.Exchange.Paid
open D0 D0.Foundation D0.CondensedAnchor Records TorusDecoder Function Reversible TwoSidedGoldenSFT Four Live Aligned Device Timing Sensor Port
open D0.Foundation.EmpiricalTheoryFactorization D0.Foundation.VerifiabilityNecessity
open D0.Foundation.VerificationCore D0.Foundation.TheoryTransfer
open scoped goldenRatio

section

/-- Both operations and both natural charges may depend on the
entire initial archive. They do not read the public balance. -/
structure Rig where
  move : Bool → Act
  pay : Bool → Charge

noncomputable def actual (R : Rig) : FutureExecution where
  State := ℕ × X
  Action := Bool
  Test := Unit
  Outcome := Answer
  step b p := if p.1 = 0 then p else (p.1-R.pay b p.2,R.move b p.2)
  observe p _ := observe (p.1,beta p.2)

noncomputable def live (R : Rig) (h : ℕ) (x : X) (w : Program) : Answer :=
  (actual R).profile (h,x) w ()

noncomputable def model (price : ℕ) : Rig where
  move b := if b then drive else turn
  pay b := if b then refFee else fun _ => price

theorem zero (R : Rig) (x : X) (w : Program) : live R 0 x w = none := by
  induction w with
  | nil => rfl
  | cons b w ih => exact ih

theorem cons (R : Rig) (h : ℕ) (x : X) (c : Bool) (w : Program) :
    live R h x (c :: w) = live R (h-R.pay c x) (R.move c x) w := by
  cases h with
  | zero => rw [zero,Nat.zero_sub,zero]
  | succ h => rfl

theorem model_eq (price h : ℕ) (x : X) (w : Program) :
    live (model price) h x w = reply drive refFee price h x w := by
  induction w generalizing h x with
  | nil => rfl
  | cons c w ih =>
    cases h with
    | zero => rw [zero,silent]
    | succ h =>
      rw [cons,ih]
      cases c <;> rfl

theorem model_compute (price h : ℕ) (x : X) :
    live (model price) h x = get price h (encode price h (lower x h).val) := by
  rw [algorithm drive_first drive_second]
  exact funext (model_eq _ _ _)

theorem now_iff (R : Rig) (x : X) (b : Bool) (h : ℕ) :
    live R h x [b] = none ↔ h ≤ R.pay b x := by
  rw [cons]
  cases e : h-R.pay b x with
  | zero => exact iff_of_true rfl (by omega)
  | succ n =>
    change some (beta (R.move b x) 0) = none ↔ _
    simp; omega

def Pulse (R : Rig) (price H : ℕ) :=
  ∀ x b, let p := (model price).pay b x
    live R (min H p) x [b] = none ∧
    (p < H → live R (p+1) x [b] ≠ none)

def Bill (R : Rig) (price H : ℕ) :=
  ∀ x b, min H (R.pay b x) = min H ((model price).pay b x)

variable {R : Rig} {H price : ℕ}

theorem bill_iff : Pulse R price H ↔ Bill R price H := by
  simp only [Pulse,Bill,now_iff,ne_eq]
  constructor
  · intro p x b
    have := p x b
    omega
  · intro p x b
    have := p x b
    omega

theorem balance (bill : Bill R price H) (x : X) (b : Bool) {h : ℕ} (le : h ≤ H) :
    h - R.pay b x = h - (model price).pay b x := by
  have := bill x b
  omega

theorem quiet (bill : Bill R price H) (x : X) (h : ℕ) (le : h ≤ H)
    (w : Commands) (long : h ≤ w.length) : live R h x (straight w) = none := by
  induction w generalizing h x with
  | nil =>
    rw [show h=0 by simpa using long,zero]
  | cons u w ih =>
    rw [straight,List.map_cons,cons,balance bill _ _ le]
    change live R (h-cost (beta x 0)) _ (straight w) = _
    have := cost_bounds (beta x 0)
    simp only [List.length_cons] at long
    exact ih _ _ (by omega) (by omega)

end
end D0.Condensed.Exchange.Paid

/- Movie -/
namespace D0.Condensed.Exchange.Paid
open D0 D0.Foundation D0.CondensedAnchor Records TorusDecoder Function Reversible TwoSidedGoldenSFT Four Live Aligned Device Timing Sensor Port
open D0.Foundation.EmpiricalTheoryFactorization D0.Foundation.VerifiabilityNecessity
open D0.Foundation.VerificationCore D0.Foundation.TheoryTransfer
open scoped goldenRatio

section

variable {R : Rig} {H price h : ℕ}

/-- Initial answer followed by the answer after each button press.
A repeated preparation for each queried prefix suffices. -/
noncomputable def trace (R : Rig) (h : ℕ) (x : X) : Program → List Answer
  | [] => [live R h x []]
  | c::w => live R h x [] :: trace R (h-R.pay c x) (R.move c x) w

theorem no_time (R : Rig) (x : X) (w : Program) :
    trace R 0 x w = List.replicate (w.length+1) none := by
  induction w generalizing x with
  | nil => rfl
  | cons c w ih =>
    rw [trace,zero,Nat.zero_sub,ih,List.length_cons,← List.replicate_succ]

theorem correct_trace (R S : Rig) (h j : ℕ) (x y : X) (w : Program)
    (same : ∀ u, live R h x u = live S j y u) :
    trace R h x w = trace S j y w := by
  induction w generalizing h j x y with
  | nil => rw [trace,trace,same]
  | cons b w ih =>
    rw [trace,trace,same]
    apply congrArg (List.cons _)
    apply ih
    intro u
    have p := same (b::u)
    rw [cons,cons] at p
    exact p

theorem subtract (bill : Bill R price H) {x y : X} {n : ℕ}
    (pos : 0 < n) (e : live R n x [] = live (model price) n y []) (c : Bool)
    (le : h ≤ H) : h - R.pay c x = h - (model price).pay c y := by
  rw [balance bill _ _ le]
  have b : beta x 0 = beta y 0 := by
    cases n with
    | zero => omega
    | succ n => exact Option.some.inj e
  cases c <;> simp [model,refFee,b]

/-- A higher-budget trace establishes all of its smaller-budget
comparisons. The state after each button is independent of the balance. -/
theorem shrink (bill : Bill R price H) (w : Program) {x y : X} {n : ℕ}
    (le : h ≤ n) (cap : n ≤ H)
    (pass : trace R n x w = trace (model price) n y w) :
    trace R h x w = trace (model price) h y w := by
  induction w generalizing x y n h with
  | nil =>
    cases h with
    | zero => rfl
    | succ j =>
      cases n with
      | zero => omega
      | succ n => exact pass
  | cons c w ih =>
    by_cases z : h = 0
    · rw [z,no_time,no_time]
    rw [trace,trace,List.cons.injEq] at pass ⊢
    obtain ⟨e,g⟩ := pass
    have same := subtract bill (by omega : 0 < n) e c cap
    rw [same] at g
    rw [subtract bill (by omega : 0 < n) e c (le.trans cap)]
    refine ⟨?_,ih (Nat.sub_le_sub_right le _) ((Nat.sub_le _ _).trans cap) g⟩
    cases h <;> cases n <;> first | omega | exact e

theorem part (R S : Rig) (h j : ℕ) (x y : X) (w u : Program)
    (e : trace R h x (w++u) = trace S j y (w++u)) : live R h x w = live S j y w := by
  induction w generalizing h j x y with
  | nil =>
    cases u with
    | nil => exact (List.cons.inj e).1
    | cons b u => exact (List.cons.inj e).1
  | cons b w ih =>
    rw [cons,cons]
    apply ih
    exact (List.cons.inj e).2

end
end D0.Condensed.Exchange.Paid

/- Battery -/
namespace D0.Condensed.Exchange.Paid
open D0 D0.Foundation D0.CondensedAnchor Records TorusDecoder Function Reversible TwoSidedGoldenSFT Four Live Aligned Device Timing Sensor Port
open D0.Foundation.EmpiricalTheoryFactorization D0.Foundation.VerifiabilityNecessity
open D0.Foundation.VerificationCore D0.Foundation.TheoryTransfer
open scoped goldenRatio

section

variable {R : Rig} {H price h : ℕ}

def forms : List Program := [[],[false],[true,false],[false,false]]

def Suite (R : Rig) (price H : ℕ) :=
  Pulse R price H ∧
  ∀ x, ∀ p ∈ forms, trace R H x (p ++ List.replicate H true) =
    trace (model price) H x (p ++ List.replicate H true)

theorem padding (w : Commands) (le : w.length ≤ H) :
    ∃ u, List.replicate H true = straight w ++ u := by
  induction w generalizing H with
  | nil => exact ⟨List.replicate H true,rfl⟩
  | cons c w ih =>
    cases H with
    | zero => simp at le
    | succ H =>
      obtain ⟨u,e⟩ := ih (Nat.le_of_succ_le_succ le)
      exact ⟨u,by rw [List.replicate_succ,e]; rfl⟩

theorem used_up (bill : Bill R price H) (x : X) (p : Program) (w : Commands)
    (le : h ≤ H) (high : H ≤ w.length) : live R h x (p++straight w) = none := by
  induction p generalizing x h with
  | nil => exact quiet bill _ _ le _ (le.trans high)
  | cons c p ih =>
    rw [List.cons_append,cons]
    exact ih _ ((Nat.sub_le _ _).trans le)

theorem tested (pass : Suite R price H) (le : h ≤ H) (x : X)
    {p : Program} (mem : p ∈ forms) (w : Commands) :
    live R h x (p++straight w) = live (model price) h x (p++straight w) := by
  have bill := bill_iff.mp pass.1
  rcases le_total w.length H with low|high
  · obtain ⟨v,add⟩ := padding w low
    have e := shrink bill _ le le_rfl (pass.2 x p mem)
    rw [add,← List.append_assoc] at e
    exact part _ _ _ _ _ _ _ _ e
  · have paid : Bill (model price) price H := fun _ _ => rfl
    rw [used_up bill _ _ _ le high,used_up paid _ _ _ le high]

theorem front_test (pass : Suite R price H) (le : h ≤ H) (x : X) (w : Commands) :
    live R h x (straight w) = live (model price) h x (straight w) :=
  tested pass le x (p:=[]) (by simp [forms]) w
theorem other_test (pass : Suite R price H) (le : h ≤ H) (x : X) (w : Commands) :
    live R h x (false::straight w) = live (model price) h x (false::straight w) :=
  tested pass le x (p:=[false]) (by simp [forms]) w

theorem push_front (pass : Suite R price H) (le : h ≤ H) (x : X) (b : Bool) (w : Commands) :
    live R h x (b::straight w) = live (model price) h x (b::straight w) := by
  cases b
  · exact other_test pass le x w
  · exact front_test pass le x (()::w)
theorem push_other (pass : Suite R price H) (le : h ≤ H) (x : X) (b : Bool) (w : Commands) :
    live R h x (b::false::straight w) = live (model price) h x (b::false::straight w) :=
  tested pass le x (p:=[b,false]) (by cases b <;> simp [forms]) w

end
end D0.Condensed.Exchange.Paid

/- Certificate -/
namespace D0.Condensed.Exchange.Paid
open D0 D0.Foundation D0.CondensedAnchor Records TorusDecoder Function Reversible TwoSidedGoldenSFT Four Live Aligned Device Timing Sensor Port
open D0.Foundation.EmpiricalTheoryFactorization D0.Foundation.VerifiabilityNecessity
open D0.Foundation.VerificationCore D0.Foundation.TheoryTransfer
open scoped goldenRatio

section

variable {R : Rig} {H price h : ℕ}

theorem after_one (pass : Suite R price H) (le : h ≤ H) (x : X) (b : Bool) :
    let j := h - (model price).pay b x
    live (model price) j (R.move b x) = live (model price) j ((model price).move b x) := by
  let j := h - (model price).pay b x
  have cap : j ≤ H := (Nat.sub_le _ _).trans le
  have cross {w : Program} (e : live R h x (b::w) = live (model price) h x (b::w)) :
      live R j (R.move b x) w = live (model price) j ((model price).move b x) w := by
    rw [cons,cons,balance (bill_iff.mp pass.1) _ _ le] at e
    exact e
  have own (y : X) : live (model price) j y = reply drive refFee price j y :=
    funext fun _ => model_eq _ _ _ _
  change live _ j _ = live _ j _
  rw [own,own]
  by_contra diff
  obtain ⟨w,p|p⟩ := (restricted drive_first drive_second _ _ _ _).mp diff
  · rw [← model_eq,← model_eq,← front_test pass cap, cross (push_front pass le x b w)] at p
    exact p rfl
  · rw [← model_eq,← model_eq,← other_test pass cap, cross (push_other pass le x b w)] at p
    exact p rfl

def Correct (R : Rig) (price H : ℕ) :=
  ∀ h ≤ H, ∀ x, live R h x = live (model price) h x

/-- Arbitrary hidden states are allowed. Only four families of
trajectories at the top budget and immediate tariff tests are used. -/
theorem suite_iff : Suite R price H ↔ Correct R price H := by
  constructor
  · intro pass h le x
    funext w
    induction w generalizing x h with
    | nil => rfl
    | cons b w ih =>
      rw [cons,cons,balance (bill_iff.mp pass.1) _ _ le]
      rw [ih _ ((Nat.sub_le _ _).trans le),after_one pass le x b]
  · intro all
    constructor
    · intro x b
      dsimp only
      rw [all _ (min_le_left _ _) x,now_iff]
      refine ⟨min_le_right _ _,fun small => ?_⟩
      rw [all _ small x,ne_eq,now_iff]
      omega
    · intro x p _
      exact correct_trace _ _ _ _ _ _ _ (fun w => congrFun (all H le_rfl x) w)

theorem certified (pass : Suite R price H) (le : h ≤ H) (x : X) :
    get price h (encode price h (lower x h).val) = live R h x := by
  rw [suite_iff.mp pass _ le,model_compute]

theorem certified_size (pass : Suite R price H) (le : h ≤ H) (K : ℕ) :
    (∃ (tag : X → Fin K) (read : Fin K → Program → Answer), ∀ x, read (tag x) = live R h x) ↔
      Nat.fib (h+2) * Nat.fib (h-price+2) ≤ K := by
  have same (x : X) : live R h x = reply drive refFee price h x :=
    (suite_iff.mp pass _ le x).trans (funext (model_eq _ _ _))
  simp_rw [same]
  exact memory_iff drive_first drive_second _ _ _

theorem certified_kernel (pass : Suite R price H) (le : h ≤ H)
    (E : TheoryVerification (actual R).futureEmpiricalTheory)
    (l : E.protocol.Line) (c : E.protocol.Catalogue) (x y : X) :
    E.protocol.compare l c (representedRecord E (h,x)) (representedRecord E (h,y)) =
      true ↔ store price (h,x) ≠ store price (h,y) := by
  have same (u : X) : (actual R).profile (h,u) = (device drive refFee price).profile (h,u) := by
    funext w t
    cases t
    exact (congrFun (suite_iff.mp pass _ le u) w).trans (model_eq _ _ _ w)
  rw [representedComparison_iff,ne_eq,ne_eq,same,same]
  exact not_congr (profile_same drive_first drive_second price h x y)

theorem certified_stage (pass : Suite R price H) (le : h+1 ≤ H) (j : ℕ) :
    ReadsAt j (live R (h+1)) ↔ stage (h+1) ≤ j := by
  have same : live R (h+1) = reply drive refFee price (h+1) := funext fun x =>
    (suite_iff.mp pass _ le x).trans (funext (model_eq _ _ _))
  rw [same,stage_iff drive_first drive_second]

end
end D0.Condensed.Exchange.Paid

/- AllBudgets -/
namespace D0.Condensed.Exchange.Paid
open D0 D0.Foundation D0.CondensedAnchor Records TorusDecoder Function Reversible TwoSidedGoldenSFT Four Live Aligned Device Timing Sensor Port
open D0.Foundation.EmpiricalTheoryFactorization D0.Foundation.VerifiabilityNecessity
open D0.Foundation.VerificationCore D0.Foundation.TheoryTransfer
open scoped goldenRatio

section

variable {R : Rig} {H price h : ℕ}

def Implements (R : Rig) (price : ℕ) :=
  (∀ b, R.pay b = (model price).pay b) ∧ Law (R.move true) ∧ Forward (R.move true) ∧
  (∀ x, beta (R.move false x) = tap x) ∧ (∀ x, tap (R.move false x) = beta x)

theorem all_iff : (∀ H, Suite R price H) ↔ Implements R price := by
  have same (x y : X) (n : ℕ) :
      live (model price) n x = live (model price) n y ↔
      cut n (beta x) = cut n (beta y) ∧ cut (n-price) (tap x) = cut (n-price) (tap y) := by
    have e (t : X) : live (model price) n t = reply drive refFee price n t :=
      funext fun _ => model_eq _ _ _ _
    rw [e,e,exact_pair drive_first drive_second]
  constructor
  · intro pass
    have bills (x : X) (b : Bool) : R.pay b x = (model price).pay b x := by
      have h := (bill_iff.mp (pass (R.pay b x + (model price).pay b x)).1) x b
      omega
    have step_all (x : X) (b : Bool) : beta (R.move b x) = beta ((model price).move b x) ∧
        tap (R.move b x) = tap ((model price).move b x) := by
      have at_n (i : ℕ) := after_one (pass ((model price).pay b x + (2*(i+1)+price))) le_rfl x b
      constructor <;> funext i <;>
        have p := at_n i <;> dsimp only at p <;>
        rw [Nat.add_sub_cancel_left,same,Nat.add_sub_cancel] at p
      · exact agree_of_cut _ _ (by omega : 2*(i+1) ≤ 2*(i+1)+price) p.1 i (by omega)
      · exact agree_of_cut _ _ le_rfl p.2 i (by omega)
    refine ⟨fun b => funext fun x => bills x b,?_,?_,?_,?_⟩
    · intro x; exact (step_all x true).1.trans (drive_first x)
    · intro x; exact (step_all x true).2.trans (drive_second x)
    · intro x; exact (step_all x false).1.trans (first_turn x)
    · intro x; exact (step_all x false).2.trans (second_turn x)
  · rintro ⟨p,a,b,t,u⟩ H
    apply suite_iff.mpr
    intro h le x
    have e (n : ℕ) (c : Bool) (x : X) :
        live (model price) n (R.move c x) = live (model price) n ((model price).move c x) := by
      rw [same]
      cases c <;> simp [model,t,u,a _,b _,drive_first _,drive_second _]
    funext w
    clear le
    induction w generalizing h x with
    | nil => rfl
    | cons c w ih => rw [cons,cons,p,ih,e]

/-- The loss of full archive information now follows from command replies only.
There is no initial assumption on either operation, charge or internal state. -/
theorem irreversibility (test : ∀ H, Suite R price H) (s : ℕ) :
    (∃ f : Fin (Layers.limit s+1) → X,
      Injective (fun i => archiveStageProj (threshold (8+s)) (f i)) ∧
      (∀ i j, R.move true (f i) = R.move true (f j)) ∧
      ∀ i j h, live R h (f i) = live R h (f j)) ∧ ¬ Surjective (R.move true) := by
  obtain ⟨_,a,b,_,_⟩ := all_iff.mp test
  have back := (comparisons_iff a).mpr b
  obtain ⟨f,dist,_,obs,finish⟩ := Layers.loss_rate (Layers.from_returns a back.1 0).1 s
  refine ⟨⟨f,dist,finish,?_⟩,(Layers.alternatives a back.1).2.1⟩
  intro i j n
  have ok (x : X) : live R n x = reply drive refFee price n x :=
    (suite_iff.mp (test n) _ le_rfl x).trans (funext (model_eq _ _ _))
  rw [ok,ok,exact_pair drive_first drive_second,(obs i).1,(obs j).1,(obs i).2,(obs j).2]
  exact ⟨rfl,rfl⟩

end
end D0.Condensed.Exchange.Paid

/- FiniteAccess -/
namespace D0.Condensed.Exchange.Paid
open D0 D0.Foundation D0.CondensedAnchor Records TorusDecoder Function Reversible TwoSidedGoldenSFT Four Live Aligned Device Timing Sensor Port
open D0.Foundation.EmpiricalTheoryFactorization D0.Foundation.VerifiabilityNecessity
open D0.Foundation.VerificationCore D0.Foundation.TheoryTransfer
open scoped goldenRatio

section

variable {R : Rig} {H price h : ℕ}

def Meter (R : Rig) (price H : ℕ) (x : X) :=
  ∀ b, let p := (model price).pay b x
    live R (min H p) x [b] = none ∧ (p < H → live R (p+1) x [b] ≠ none)

def Checked (R : Rig) (price H : ℕ) (x : X) :=
  Meter R price H x ∧ ∀ p ∈ forms, trace R H x (p ++ List.replicate H true) =
    trace (model price) H x (p ++ List.replicate H true)

/-- The input and the two immediate outputs are compared on finite
fields, without assuming any law for the outputs or hidden states. -/
def Nearby (R : Rig) (price H : ℕ) (x y : X) :=
  store price (H,x) = store price (H,y) ∧
    ∀ c, min H (R.pay c x) = min H (R.pay c y) ∧
      store price (H-R.pay c y,R.move c x) = store price (H-R.pay c y,R.move c y)

theorem keep {x y : X} (e : store price (H,x) = store price (H,y)) (le : h ≤ H) :
    store price (h,x) = store price (h,y) := by
  simp only [store,Prod.mk.injEq] at e ⊢
  exact ⟨trivial,coarsen le e.2.1,coarsen (Nat.sub_le_sub_right le _) e.2.2⟩

theorem top {x y : X} (e : store price (H,x) = store price (H,y)) (pos : 0 < H) :
    beta x 0 = beta y 0 := by
  have t := keep e (show 1 ≤ H from pos)
  simp only [store,cut_succ,Prod.mk.injEq,List.cons.injEq] at t
  exact t.2.1.1

theorem measured_bill (x : X) :
    Meter R price H x ↔ ∀ c, min H (R.pay c x) = min H ((model price).pay c x) := by
  simp only [Meter,now_iff,ne_eq]
  constructor <;> intro all c <;> have := all c <;> omega

theorem paired {x y : X} (pair : Nearby R price H x y) (pass : Checked R price H y) :
    Meter R price H x := by
  apply (measured_bill _).mpr
  intro c
  by_cases pos : 0 < H
  · have same : (model price).pay c y = (model price).pay c x := by
      cases c <;> simp [model,refFee,top pair.1 pos]
    rw [(pair.2 c).1,(measured_bill _).mp pass.1,same]
  · omega

theorem canon {x y : X} (e : store price (H,x) = store price (H,y))
    (le : h ≤ H) (w : Program) :
    trace (model price) h x w = trace (model price) h y w := by
  apply correct_trace
  intro v
  rw [model_eq,model_eq,← transfer drive_first drive_second,← transfer drive_first drive_second,
    keep e le]

def Short (H : ℕ) (v : Program) :=
  ∃ p ∈ forms, ∃ n ≤ H, v = p ++ List.replicate n true

theorem suffix {c : Bool} {v : Program} (s : Short H (c::v)) : Short H v := by
  obtain ⟨p,hp,n,b,e⟩ := s
  simp only [forms,List.mem_cons,List.not_mem_nil,or_false] at hp
  rcases hp with rfl|rfl|rfl|rfl
  · cases n with
    | zero => contradiction
    | succ n =>
      rw [List.replicate_succ] at e
      exact ⟨[],by simp [forms],n,by omega,(List.cons.inj e).2⟩
  · exact ⟨[],by simp [forms],n,b,(List.cons.inj e).2⟩
  · exact ⟨[false],by simp [forms],n,b,(List.cons.inj e).2⟩
  · exact ⟨[false],by simp [forms],n,b,(List.cons.inj e).2⟩

theorem trace_cut (R S : Rig) (h j : ℕ) (x y : X) (w u : Program)
    (e : trace R h x (w++u) = trace S j y (w++u)) : trace R h x w = trace S j y w := by
  induction w generalizing h j x y with
  | nil => rw [trace,trace,part _ _ _ _ _ _ _ _ e]
  | cons c w ih =>
    rw [trace,trace,part _ _ _ _ _ _ [] ((c::w)++u) e]
    exact congrArg (List.cons _) (ih _ _ _ _ (List.cons.inj e).2)

theorem sampled (bill : Bill R price H) {x : X} (pass : Checked R price H x)
    (le : h ≤ H) {v : Program} (s : Short H v) :
    trace R h x v = trace (model price) h x v := by
  obtain ⟨p,hp,n,b,rfl⟩ := s
  have pad : ∃ u : Program, List.replicate H true = List.replicate n true ++ u := by
    simpa [straight] using padding (List.replicate n ()) (by simpa using b : (List.replicate n ()).length ≤ H)
  obtain ⟨u,g⟩ := pad
  have eq := shrink bill _ le le_rfl (pass.2 p hp)
  rw [g,← List.append_assoc] at eq
  exact trace_cut _ _ _ _ _ _ _ _ eq

end
end D0.Condensed.Exchange.Paid

/- LocalSuite -/
namespace D0.Condensed.Exchange.Paid
open D0 D0.Foundation D0.CondensedAnchor Records TorusDecoder Function Reversible TwoSidedGoldenSFT Four Live Aligned Device Timing Sensor Port
open D0.Foundation.EmpiricalTheoryFactorization D0.Foundation.VerifiabilityNecessity
open D0.Foundation.VerificationCore D0.Foundation.TheoryTransfer
open scoped goldenRatio

section

variable {R : Rig} {H price h : ℕ}

/-- Only one application of the physical operation must be local.
The hidden state on its output need not be modelled. -/
theorem extend (witness : ∀ x, ∃ y, Nearby R price H x y ∧ Checked R price H y) :
    Suite R price H := by
  have p : Pulse R price H := by
    intro x
    obtain ⟨y,near,pass⟩ := witness x
    exact paired near pass
  have all (v : Program) (s : Short H v) (h : ℕ) (le : h ≤ H) (x : X) :
      trace R h x v = trace (model price) h x v := by
    induction v generalizing h x with
    | nil => rfl
    | cons c v ih =>
      obtain ⟨y,near,pass⟩ := witness x
      have same := canon near.1 le (c::v)
      rw [same,← sampled (bill_iff.mp p) pass le s]
      obtain ⟨bill,b⟩ := near.2 c
      have spend : h-R.pay c x = h-R.pay c y := by omega
      have small := (Nat.sub_le h (R.pay c y)).trans le
      rw [trace,trace,spend,ih (suffix s) _ small,ih (suffix s) _ small,canon b (Nat.sub_le_sub_right le _)]
      cases h with
      | zero => rfl
      | succ h =>
        have e : live R (h+1) x [] = live R (h+1) y [] := congrArg some (top near.1 (by omega))
        rw [e]
  exact ⟨p,fun x u mem => all _ ⟨u,mem,H,le_rfl,rfl⟩ _ le_rfl x⟩

theorem finite_suite {I : Type} [Fintype I] (prepare : I → X)
    (cover : ∀ x, ∃ i, Nearby R price H x (prepare i)) :
    (∀ i, Checked R price H (prepare i)) ↔ Correct R price H := by
  rw [← suite_iff]
  constructor
  · intro yes
    apply extend
    intro x
    obtain ⟨i,p⟩ := cover x
    exact ⟨_,p,yes i⟩
  · exact fun t i => ⟨t.1 _,t.2 _⟩

abbrev Key (n : ℕ) := Sheet 0 × (Fin n → Bool) × (Fin n → Bool)

def setup (n : ℕ) (q : Key n) : Triple :=
  (q.1,finiteStream (List.ofFn q.2.1),finiteStream (List.ofFn q.2.2))

noncomputable def start (n : ℕ) (q : Key n) := loadPair (setup n q)

/-- The untrusted second command and its price can use either stream
and the old lower field. No behavioral law on either is imposed. -/
def Local (R : Rig) (H n : ℕ) :=
  ∀ x y, mark x = mark y → Agree n (beta x) (beta y) → Agree n (tap x) (tap y) →
    ∀ c, min H (R.pay c x) = min H (R.pay c y) ∧
      Agree (H-R.pay c y) (beta (R.move c x)) (beta (R.move c y)) ∧
      Agree (H-R.pay c y) (tap (R.move c x)) (tap (R.move c y))

theorem covered {n : ℕ} (big : H ≤ n) (loc : Local R H n) :
    ∀ x, ∃ q, Nearby R price H x (start n q) := by
  intro x
  let q : Key n := (mark x,fun i => beta x i.val,fun i => tap x i.val)
  have e : mark x = mark (start n q) := by simp [start,setup,q]
  have b : Agree n (beta x) (beta (start n q)) := by
    rw [start,load_beta]
    exact prefix_agree _ _
  have t : Agree n (tap x) (tap (start n q)) := by
    rw [start,load_tap]
    exact prefix_agree _ _
  refine ⟨q,?_,?_⟩
  · simp only [store,Prod.mk.injEq]
    exact ⟨trivial,coarsen big (cut_of_agree _ b),coarsen ((Nat.sub_le _ _).trans big) (cut_of_agree _ t)⟩
  · intro c
    obtain ⟨fee,b',t'⟩ := loc x _ e b t c
    simp only [store,Prod.mk.injEq]
    exact ⟨fee,trivial,cut_of_agree _ b',coarsen (Nat.sub_le _ _) (cut_of_agree _ t')⟩

theorem call_count (n : ℕ) : Fintype.card (Key n) = 256*4^n := by
  unfold Key
  simp only [Fintype.card_prod,Fintype.card_fun,Fintype.card_bool,Fintype.card_fin,
    ← mul_pow]
  rfl

theorem local_model (price H : ℕ) : Local (model price) H (max H 1) := by
  intro x y _ b t c
  cases c with
  | false =>
    simp only [model,Bool.false_eq_true,if_false,first_turn,second_turn]
    exact ⟨trivial,fun _ h => t _ (by omega),fun _ h => b _ (by omega)⟩
  | true =>
    simp only [model,if_true,refFee,drive_first _,drive_second _,b 0 (by omega)]
    have := cost_bounds (beta y 0)
    refine ⟨trivial,fun i e => b (i+1) (by omega),?_⟩
    intro i h
    cases i with
    | zero => rfl
    | succ i => exact t i (by omega)

end
end D0.Condensed.Exchange.Paid

/- Panel -/
namespace D0.Condensed.Exchange.Paid
open D0 D0.Foundation D0.CondensedAnchor Records TorusDecoder Function Reversible TwoSidedGoldenSFT Four Live Aligned Device Timing Sensor Port
open D0.Foundation.EmpiricalTheoryFactorization D0.Foundation.VerifiabilityNecessity
open D0.Foundation.VerificationCore D0.Foundation.TheoryTransfer
open scoped goldenRatio

section

variable {R : Rig} {H price h : ℕ}


def movie (price : ℕ) (r : Receipt) : Program → List Answer
  | [] => [r.2.1.head?]
  | c::w => r.2.1.head? :: movie price (step price c r) w

theorem movie_ok (price h : ℕ) (x : X) (w : Program) :
    movie price (store price (h,x)) w = trace (model price) h x w := by
  have head (h : ℕ) (x : X) : (store price (h,x)).2.1.head? = live (model price) h x [] := by
    rw [model_eq,← transfer drive_first drive_second]
    rfl
  induction w generalizing h x with
  | nil => rw [movie,trace,head]
  | cons c w ih =>
    rw [movie,trace,head,step_ok drive_first drive_second]
    apply congrArg (List.cons _)
    cases h with
    | zero =>
      change movie price (store price (0,x)) w = _
      rw [ih,Nat.zero_sub,no_time,no_time]
    | succ h => cases c <;> apply ih

structure Tape where
  low : Bool → Answer
  high : Bool → Answer
  films : List (List Answer)

def fee (price : ℕ) (s : History) (c : Bool) := if c then cost (s 0) else price

def onTape (price H : ℕ) (s t : History) (data : Tape) : Bool :=
  decide (∀ c : Bool, let p := fee price s c
    data.low c = none ∧ (p < H → data.high c ≠ none)) &&
  decide (data.films = forms.map (fun p =>
    movie price (packet price H (label price H s t)) (p ++ List.replicate H true)))

def Recorded (R : Rig) (price H : ℕ) (x : X) (d : Tape) :=
  (∀ c, let p := (model price).pay c x
    d.low c = live R (min H p) x [c] ∧
    (p < H → d.high c = live R (p+1) x [c])) ∧
  d.films = forms.map (fun p => trace R H x (p ++ List.replicate H true))

theorem fee_same (price : ℕ) (x : X) (c : Bool) :
    fee price (beta x) c = (model price).pay c x := by cases c <;> rfl

theorem onTape_iff {x : X} {d : Tape} (e : Recorded R price H x d) :
    onTape price H (beta x) (tap x) d = true ↔ Checked R price H x := by
  simp only [onTape,Bool.and_eq_true,decide_eq_true_eq,fee_same,e.2,unpacked,movie_ok,
    List.map_inj_left,Checked,Meter]
  apply and_congr_left
  intro _
  apply forall_congr'
  intro c
  obtain ⟨a,b⟩ := e.1 c
  rw [a]
  apply and_congr_right
  intro _
  exact forall_congr' fun p => by rw [b p]

def inspect (price H n : ℕ) (data : Key n → Tape) : Bool :=
  decide (∀ q, onTape price H (setup n q).2.1 (setup n q).2.2 (data q) = true)

theorem inspect_iff {n : ℕ} (big : H ≤ n) (loc : Local R H n)
    {data : Key n → Tape} (e : ∀ q, Recorded R price H (start n q) (data q)) :
    inspect price H n data = true ↔ Correct R price H := by
  rw [inspect,decide_eq_true_eq,← finite_suite _ (covered big loc)]
  apply forall_congr'
  intro q
  simpa only [start,load_beta,load_tap] using onTape_iff (e q)

theorem verified {n : ℕ} (big : H ≤ n) (loc : Local R H n)
    {data : Key n → Tape} (e : ∀ q, Recorded R price H (start n q) (data q))
    (check : inspect price H n data = true) (le : h ≤ H) (x : X) :
    get price h (encode price h (lower x h).val) = live R h x :=
  certified (suite_iff.mpr ((inspect_iff big loc e).mp check)) le x

end
end D0.Condensed.Exchange.Paid

/- Economy -/
namespace D0.Condensed.Exchange.Paid
open D0 D0.Foundation D0.CondensedAnchor Records TorusDecoder Function Reversible TwoSidedGoldenSFT Four Live Aligned Device Timing Sensor Port
open D0.Foundation.EmpiricalTheoryFactorization D0.Foundation.VerifiabilityNecessity
open D0.Foundation.VerificationCore D0.Foundation.TheoryTransfer
open scoped goldenRatio

section

variable {R : Rig} {H price h : ℕ}


/-- Repetitions of the same public record have the same clipped bills
and residual public records. No prescribed value for either one. -/
def Stable (R : Rig) (price H : ℕ) :=
  ∀ x y, store price (H,x) = store price (H,y) → Nearby R price H x y

theorem one_step (pass : Suite R price H) (x : X) (c : Bool) :
    store price (H-R.pay c x,R.move c x) = step price c (store price (H,x)) := by
  have e := after_one pass le_rfl x c
  dsimp only at e
  have same := necessary drive_first (U:=drive) (price:=price)
    (h:=H-(model price).pay c x) (x:=R.move c x) (y:=(model price).move c x)
    (funext fun w => by rw [← model_eq,← model_eq,e])
  rw [balance (bill_iff.mp pass.1) _ _ le_rfl,step_ok drive_first drive_second]
  have first : store price (H-(model price).pay c x,R.move c x) =
      store price (H-(model price).pay c x,(model price).move c x) := by
    simp only [store,same.1,same.2]
  rw [first]
  cases H with
  | zero => simp [work,store]
  | succ n => cases c <;> rfl

theorem stability (pass : Suite R price H) : Stable R price H := by
  intro x y e
  refine ⟨e,fun c => ?_⟩
  have eq := (one_step pass x c).trans ((congrArg (step price c) e).trans
    (one_step pass y c).symm)
  have t : H-R.pay c x = H-R.pay c y := congrArg Prod.fst eq
  rw [t] at eq
  exact ⟨by omega,eq⟩

def initial (price H : ℕ) (i : Fin (size price H)) : Triple :=
  let r := packet price H i
  (⟨0,by decide⟩,finiteStream r.2.1,finiteStream r.2.2)

noncomputable def prepare (price H : ℕ) (i : Fin (size price H)) :=
  loadPair (initial price H i)

theorem one_per_record (price H : ℕ) (x : X) :
    store price (H,x) = store price (H,prepare price H (names price H x)) := by
  simp only [prepare,load_beta,load_tap,initial,names,unpacked,store]
  exact Prod.ext rfl (Prod.ext (truncate le_rfl _).symm (truncate le_rfl _).symm)

/-- Lower bound for direct coverage. A protocol that also uses intermediate
states need not be a direct cover by initial preparations. -/
theorem coverage_cost {I : Type} [Fintype I] (p : I → X)
    (hit : ∀ x, ∃ i, store price (H,x) = store price (H,p i)) :
    size price H ≤ Fintype.card I := by
  have sur : Surjective (names price H ∘ p) := by
    intro j
    obtain ⟨x,rfl⟩ := onto price H j
    obtain ⟨i,e⟩ := hit x
    refine ⟨i,?_⟩
    simp only [store,Prod.mk.injEq] at e
    simp only [comp_apply,names,label]
    apply congrArg
    exact Prod.ext (Fin.ext (congrArg (rank H) e.2.1.symm))
      (Fin.ext (congrArg (rank (H-price)) e.2.2.symm))
  simpa using Fintype.card_le_of_surjective _ sur

theorem minimum_campaign :
    Correct R price H ↔ Stable R price H ∧
      ∀ i, Checked R price H (prepare price H i) := by
  refine ⟨fun h => ⟨stability (suite_iff.mpr h),fun i =>
    ⟨(suite_iff.mpr h).1 _,(suite_iff.mpr h).2 _⟩⟩,?_⟩
  rintro ⟨same,pass⟩
  apply (finite_suite (prepare price H) _).mp pass
  exact fun x => ⟨_,same _ _ (one_per_record price H x)⟩

def verify (price H : ℕ) (d : Fin (size price H) → Tape) :=
  decide (∀ i, onTape price H (initial price H i).2.1 (initial price H i).2.2 (d i) = true)

theorem verify_iff {d : Fin (size price H) → Tape}
    (real : ∀ i, Recorded R price H (prepare price H i) (d i)) :
    Correct R price H ↔ Stable R price H ∧ verify price H d = true := by
  rw [minimum_campaign,verify,decide_eq_true_eq]
  apply and_congr_right
  intro _
  apply forall_congr'
  intro i
  simpa only [prepare,load_beta,load_tap] using (onTape_iff (real i)).symm

end
end D0.Condensed.Exchange.Paid
