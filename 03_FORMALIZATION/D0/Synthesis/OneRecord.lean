import D0.Synthesis.FutureQuestions

/-!
# Identifying two operations from one uninterrupted record

The reference is the actual signed table from Book 01 §01.25.
The device under test may have any number of states. Its steps are
arbitrary total functions, with one Boolean reading on each state.
The bound concerns short questions at a common cut of the record.
-/

namespace D0.Synthesis.OneRecord

open D0.Synthesis.FutureQuestions
open D0.Representation.Omega8Q8TypedBridge

variable {H : Type}

abbrev Word := List Bool

/-- Commands occur from left to right, true first in each pair. -/
def run (step : Bool → H → H) (h : H) (w : Word) : H :=
  w.foldl (fun s i => step i s) h

/-- The actual initial reading, then one reading after every command.
Taking a longer prefix simply repeats the last observed bit. -/
def record (step : Bool → H → H) (out : H → Bool) (h : H) (w : Word) : ℕ → Bool :=
  fun n => out (run step h (w.take n))

def ref (c : Bool) (x : Fin 8) : Fin 8 :=
  D0.Claims.Q8.mul (if c then 2 else 4) x

theorem typed_step (c : Bool) (x : Omega8) :
    ref c (omegaToDedekind x) = omegaToDedekind (signedStep c x) := by
  cases c
  · exact product_role false x
  · exact product_role true x

def p : Word := [true,false]
def probe (d : Fin 3) : Word := List.flatten (List.replicate (d.val + 1) p)

def trial (d : Fin 3) : Word :=
  let r := probe d
  let laps := p ++ p ++ p ++ p ++ r
  let three := (true :: r) ++ (true :: r) ++ (true :: r)
  laps ++ [true] ++ laps ++ three ++ p ++ three

/-- The two encodings can be unrelated. Each predicts a short trace
and another such trace after the specified single command. -/
def Capacity (step : Bool → H → H) (out : H → Bool) (r : Word) : Prop :=
  ∀ c, ∃ encode : H → Fin 8, ∀ u v, encode u = encode v →
    record step out u r = record step out v r ∧
    record step out (step c u) r = record step out (step c v) r

def Distinguishes (f : Fin 8 → Bool) (d : Fin 3) : Prop :=
  Function.Injective (fun x => record ref f x (probe d))

theorem run_append (step : Bool → H → H) (h : H) (u v : Word) :
    run step h (u ++ v) = run step (run step h u) v :=
  List.foldl_append

/-- A window inside a matching record is itself a matching record.
No restart at the start of that window is needed. -/
private theorem window {step : Bool → H → H} {out : H → Bool} {h : H}
    {f : Fin 8 → Bool} {w : Word} (same : record step out h w = record ref f 0 w)
    {u r v : Word} (at_pos : w = u ++ (r ++ v)) :
    record step out (run step h u) r = record ref f (run ref 0 u) r := by
  subst w
  funext i
  have e := congrFun same (u.length + min i r.length)
  unfold record at *
  have cut : (r ++ v).take (min i r.length) = r.take i := by
    rw [List.take_append_of_le_length (min_le_right _ _)]
    by_cases lt : i ≤ r.length
    · rw [min_eq_left lt]
    · rw [min_eq_right (by omega), List.take_of_length_le (by omega : r.length ≤ i),
        List.take_length]
  rwa [List.take_length_add_append, cut, run_append, run_append] at e

/-- The two runs of four pairs cover all names. The second run starts
after the first block, its probe, and the single intervening command. -/
private def pairSites (d : Fin 3) : List ℕ :=
  let j := 9 + (probe d).length
  [0,2,4,6,j,j+2,j+4,j+6]

/-- Positions at which a probe ends just before a single a. -/
private def singleSites (d : Fin 3) : List ℕ :=
  let m := 1 + (probe d).length
  let j := 16 + m
  [8,j,j+m,j+2*m,j+3*m+2,j+4*m+2,j+5*m+2]

private def hit (w g r : Word) (x : Fin 8) (i : ℕ) : Prop :=
  w = w.take i ++ ((g ++ r) ++ w.drop (i + g.length + r.length)) ∧ run ref 0 (w.take i) = x

private def bridge (w r : Word) (x : Fin 8) (i : ℕ) : Prop :=
  w = w.take i ++ ((r ++ (true :: r)) ++ w.drop (i + r.length + 1 + r.length)) ∧
  run ref 0 (w.take i ++ r) = x

set_option maxRecDepth 8000 in
set_option maxHeartbeats 800000 in
private theorem coverage :
    ∀ d : Fin 3, ∀ x : Fin 8,
    (∃ i ∈ pairSites d, hit (trial d) p (probe d) x i) ∧
    (x ≠ 5 → ∃ i ∈ singleSites d, bridge (trial d) (probe d) x i) := by
  unfold hit bridge
  decide +kernel

private theorem first_probe (d : Fin 3) : ∃ v, trial d = probe d ++ v := by
  refine ⟨(trial d).drop (probe d).length, ?_⟩
  revert d
  decide +kernel

private theorem spins (d : Fin 3) : p ++ probe d = probe d ++ p := by
  revert d
  decide

/-- The ledger accounts for moves. It does not bill a new preparation
or a physical reading. -/
theorem trial_work :
    ∀ d, (trial d).length = 41 + 16*d.val ∧
      (trial d).length + (trial d).count false = 58 + 24*d.val := by
  decide +kernel

variable {step : Bool → H → H} {out : H → Bool} {h : H}
  {f : Fin 8 → Bool} {d : Fin 3}

/-- When the eight short names occur, no extra bit of hidden state
can change a successor name under the two short-question bounds. -/
private theorem saturation (distinct : Distinguishes f d)
    (cap : Capacity step out (probe d))
    (present : ∀ x, ∃ u, record step out u (probe d) = record ref f x (probe d)) :
    ∃ (label : H → Fin 8) (next : Bool → Fin 8 → Fin 8),
      Function.Surjective label ∧
      (∀ u x, label u = x ↔ record step out u (probe d) = record ref f x (probe d)) ∧
      (∀ c u, label (step c u) = next c (label u)) := by
  classical
  choose rep hr using present
  let name (u : H) := record step out u (probe d)
  have covers (c : Bool) (u : H) :
      ∃ x, name u = name (rep x) ∧ name (step c u) = name (step c (rep x)) := by
    obtain ⟨e,he⟩ := cap c
    have onto : Function.Surjective (e ∘ rep) := by
      apply Finite.injective_iff_surjective.mp
      intro x y eq
      exact distinct ((hr x).symm.trans ((he _ _ eq).1.trans (hr y)))
    obtain ⟨x,hx⟩ := onto (e u)
    exact ⟨x,he _ _ hx.symm⟩
  choose label agree using covers true
  have identify (u : H) (x : Fin 8) :
      label u = x ↔ name u = record ref f x (probe d) := by
    have e := (agree u).1.trans (hr (label u))
    constructor
    · rintro rfl
      exact e
    · intro a
      exact distinct (e.symm.trans a)
  refine ⟨label,fun c x => label (step c (rep x)),
    fun x => ⟨rep x,(identify _ x).mpr (hr x)⟩,identify,?_⟩
  intro c u
  obtain ⟨x,a,b⟩ := covers c u
  rw [(identify u x).mpr (a.trans (hr x))]
  exact (identify _ _).mpr (b.trans ((identify _ _).mp rfl))

/-- Two maps between finite sets of the same size are bijective
if their composite is injective. Seven entries then fix the eighth. -/
private theorem recover_maps {next : Bool → Fin 8 → Fin 8}
    (pairs : ∀ x, run next x p = run ref x p)
    (singles : ∀ x, x ≠ 5 → next true x = ref true x) : next = ref := by
  have perm : ∀ x y, run ref x p = run ref y p → x = y := by decide
  have inj : Function.Injective (next true) := by
    intro x y h
    apply perm
    rw [← pairs, ← pairs]
    exact congrArg (next false) h
  have onto := Finite.injective_iff_surjective.mp inj
  have all_x : next true = ref true := by
    funext z
    by_cases h : z = 5
    · subst z
      obtain ⟨x,hx⟩ := onto (ref true 5)
      have e : x = 5 := by
        by_contra ne
        rw [singles x ne] at hx
        exact ne (perm _ _ (congrArg (ref false) hx))
      exact e ▸ hx
    exact singles z h
  funext c
  cases c
  · funext y
    obtain ⟨x,rfl⟩ := onto y
    exact (pairs x).trans (congrArg (ref false) (congrFun all_x x).symm)
  exact all_x

private theorem transport {next : Bool → Fin 8 → Fin 8} {label : H → Fin 8}
    (move : ∀ c s, label (step c s) = next c (label s))
    (v : Word) (s : H) : label (run step s v) = run next (label s) v := by
  induction v generalizing s with
  | nil => rfl
  | cons c v ih =>
    change label (run step (step c s) v) = run next (next c (label s)) v
    rw [ih,move]

private theorem over_probe {next : Bool → Fin 8 → Fin 8}
    (pairs : ∀ x, run next x p = run ref x p)
    (d : Fin 3) (x : Fin 8) : run next x (probe d) = run ref x (probe d) := by
  have iterate (n : ℕ) (u : Fin 8) :
      run next u (List.replicate n p).flatten = run ref u (List.replicate n p).flatten := by
    induction n generalizing u with
    | zero => rfl
    | succ n ih => rw [List.replicate_succ, List.flatten_cons, run_append, run_append, pairs, ih]
  exact iterate _ _

/-- Labels are equivalent exactly when every permitted word gives
the same reply. The recovered operations are left translations by i,j. -/
def Realizes (step : Bool → H → H) (out : H → Bool) (h : H)
    (f : Fin 8 → Bool) : Prop :=
  ∃ label : H → Fin 8, Function.Surjective label ∧ label h = 0 ∧
    (∀ u, out u = f (label u)) ∧ (∀ c u, label (step c u) = ref c (label u)) ∧
    (∀ u v, label u = label v ↔ ∀ w, out (run step u w) = out (run step v w))

/-- No reset, algebra of the unknown steps, bound on underlying hardware
or choice of signs on the four roles is used. -/
theorem one_record (distinct : Distinguishes f d) :
    Capacity step out (probe d) ∧ record step out h (trial d) = record ref f 0 (trial d)
    ↔ Realizes step out h f := by
  constructor
  · rintro ⟨cap,same⟩
    have sites (x : Fin 8) :
        ∃ u v, trial d = u ++ ((p ++ probe d) ++ v) ∧ run ref 0 u = x := by
      obtain ⟨i,_,eq,at_x⟩ := (coverage d x).1
      exact ⟨_,_,eq,at_x⟩
    have present (x : Fin 8) :
        ∃ u, record step out u (probe d) = record ref f x (probe d) := by
      obtain ⟨u,v,w,rfl⟩ := sites x
      rw [spins, List.append_assoc (probe d)] at w
      exact ⟨run step h u,window same w⟩
    obtain ⟨label,next,onto,identify,move⟩ := saturation distinct cap present
    have mark {u v : Word} (pos : trial d = u ++ (probe d ++ v)) :
        label (run step h u) = run ref 0 u :=
      (identify _ _).mpr (window same pos)
    have pairs (x : Fin 8) : run next x p = run ref x p := by
      obtain ⟨u,v,w,rfl⟩ := sites x
      have e := w
      rw [spins, List.append_assoc (probe d)] at e
      rw [List.append_assoc p, ← List.append_assoc u] at w
      have both := mark w
      rwa [run_append, run_append, transport move, mark e] at both
    have singles (x : Fin 8) (hx : x ≠ 5) : next true x = ref true x := by
      obtain ⟨i,_,w,at_x⟩ := (coverage d x).2 hx
      have e := w
      rw [List.append_assoc (probe d)] at e
      have first := mark e
      have before : label (run step h ((trial d).take i ++ probe d)) = x := by
        rw [run_append, transport move, first, over_probe pairs, ← run_append, at_x]
      rw [List.append_assoc (probe d), ← List.append_assoc ((trial d).take i),
        ← List.singleton_append, List.append_assoc [true], ← List.append_assoc _ [true]] at w
      have after := mark w
      rw [run_append, run_append (h := 0) (v := [true])] at after
      change label (step true (run step h ((trial d).take i ++ probe d))) =
        ref true (run ref 0 ((trial d).take i ++ probe d)) at after
      rwa [move,before,at_x] at after
    obtain rfl := recover_maps pairs singles
    obtain ⟨v,vp⟩ := first_probe d
    have start : label h = 0 := mark (u:=[]) (v:=v) vp
    have reads (u : H) : out u = f (label u) := congrFun ((identify u _).mp rfl) 0
    refine ⟨label,onto,start,reads,move,fun u v => ⟨?_,?_⟩⟩
    · intro e w
      rw [reads, reads (run step v w), transport move, transport move, e]
    · intro e
      apply distinct
      dsimp only
      rw [← (identify u _).mp rfl, ← (identify v _).mp rfl]
      exact funext (fun n => e ((probe d).take n))
  · rintro ⟨label,_,start,reads,move,_⟩
    have view (u : H) (w : Word) : record step out u w = record ref f (label u) w := by
      funext i
      simp only [record, reads, transport move]
    refine ⟨fun c => ⟨label,fun u v eq => ?_⟩, by rw [view, start]⟩
    simp only [view,move,eq,and_self]


open D0.Foundation

def calibrationOrder : Fin 8 → Fin 8 := ![0,2,7,4,1,3,6,5]

private def column (x i : Fin 8) := D0.Claims.Q8.mul (calibrationOrder i) x

/-- All eight translations appear in the initial eight readings. -/
theorem calibration (d : Fin 3) (i : Fin 8) : run ref 0 ((trial d).take i) = calibrationOrder i := by
  revert d i
  decide +kernel

private theorem order_onto : Function.Surjective calibrationOrder :=
  Finite.surjective_of_injective (show ∀ u v, calibrationOrder u = calibrationOrder v → u = v by decide)

/-- No alternative calibration fits the same record, even if the
instrument arrives without its table of readings. -/
theorem calibration_unique {g : Fin 8 → Bool}
    (a : record step out h (trial d) = record ref f 0 (trial d))
    (b : record step out h (trial d) = record ref g 0 (trial d)) : f = g := by
  funext x
  obtain ⟨i,rfl⟩ := order_onto x
  rw [← calibration d i]
  exact congrFun (a.symm.trans b) i

private theorem movement (x : Fin 8) (i : Fin 7) :
    run ref x ((probe 2).take i) = column x i.castSucc := by
  revert x i
  decide +kernel

private theorem permutes (x : Fin 8) : Function.Bijective (column x) := by
  have eq : ∀ a i j, column a i = column a j → i = j := by decide +kernel
  exact ⟨eq x,Finite.surjective_of_injective (eq x)⟩

private theorem total (f : Fin 8 → Bool) (x : Fin 8) :
    ∑ i, (f (column x i)).toNat = ∑ i, (f i).toNat :=
  Equiv.sum_comp (Equiv.ofBijective _ (permutes x)) (fun u => (f u).toNat)

/-- The seventh shift is unobserved in the short probe. Its reading
is forced by the other seven, including the empty shift. -/
private theorem all_columns {x y : Fin 8}
    (e : record ref f x (probe 2) = record ref f y (probe 2)) :
    ∀ i, f (D0.Claims.Q8.mul i x) = f (D0.Claims.Q8.mul i y) := by
  have seven (i : Fin 7) : f (column x i.castSucc) = f (column y i.castSucc) := by
    rw [← movement, ← movement]
    exact congrFun e i
  have sum_eq := (total f x).trans (total f y).symm
  simp only [Fin.sum_univ_castSucc (n:=7)] at sum_eq
  simp only [seven] at sum_eq
  have eighth : f (column x (Fin.last 7)) = f (column y (Fin.last 7)) := by
    have e' := Nat.add_left_cancel sum_eq
    revert e'
    generalize f (column x (Fin.last 7)) = a
    generalize f (column y (Fin.last 7)) = b
    cases a <;> cases b <;> decide
  intro i
  obtain ⟨j,rfl⟩ := order_onto i
  exact Fin.lastCases (motive := fun j => f (column x j) = f (column y j)) eighth seven j

def SeesSign (f : Fin 8 → Bool) : Prop :=
  ∃ x, f (D0.Claims.Q8.mul x 1) ≠ f x

/-- A single bit difference on any of the four signed pairs is exactly
the criterion for all eight names to differ at depth six. -/
theorem seven_iff : Distinguishes f 2 ↔ SeesSign f := by
  constructor
  · intro inj
    by_contra! h
    unfold SeesSign at h
    push Not at h
    have eq : record ref f 0 (probe 2) = record ref f 1 (probe 2) := by
      funext n
      let i : Fin 7 := ⟨min n 6, by omega⟩
      have sub : (probe 2).take n = (probe 2).take i := by
        have l : (probe 2).length = 6 := by decide
        by_cases hn : n ≤ 6
        · simp [i, min_eq_left hn]
        · rw [List.take_of_length_le (by omega : (probe 2).length ≤ n)]
          exact (List.take_of_length_le (by dsimp [i]; omega)).symm
      have right (x : Fin 8) : D0.Claims.Q8.mul x 0 = x := by revert x; decide
      unfold record
      rw [sub,movement,movement,column,column,right,h]
    exact (by decide : (0 : Fin 8) ≠ 1) (inj eq)
  · rintro ⟨v,hv⟩ x y h
    have ub : Nat.card (QuaternionGroup 2) ≤ 8 := by
      rw [Nat.card_eq_fintype_card,QuaternionGroup.card]
    have see : SignRecovery (.a 2 : QuaternionGroup 2) :=
      (sign_recovery_quaternion ub control_quaternion_orderEncoded (by decide) (by decide)).mpr
        ⟨MulEquiv.refl _⟩
    obtain ⟨u,rfl⟩ := quaternion_table.1.surjective v
    have inject := see (f ∘ quaternionIndex) ⟨u,by
      rw [Function.comp_apply,quaternion_table.2]
      exact hv⟩
    obtain ⟨a,rfl⟩ := quaternion_table.1.surjective x
    obtain ⟨b,rfl⟩ := quaternion_table.1.surjective y
    apply congrArg quaternionIndex
    apply inject
    funext t
    simp only [Function.comp_apply,quaternion_table.2]
    exact all_columns h _

theorem identify_signed (sees : SeesSign f) :
    Capacity step out (probe 2) ∧ record step out h (trial 2) = record ref f 0 (trial 2)
    ↔ Realizes step out h f :=
  one_record (seven_iff.mpr sees)

end D0.Synthesis.OneRecord
