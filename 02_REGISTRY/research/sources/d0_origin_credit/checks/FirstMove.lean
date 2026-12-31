import Repeated
import WarmExample

/-!
A causal realization of the one exceptional tick. The source delivers
the old action record at each call. The switch consults only elapsed
charges and finite tree sizes. It cannot read a future infimum.
-/
noncomputable section
namespace D0.Origin.Switch
open D0.Stationary D0.ScenePrice D0.Far D0.Bias D0.Spot
open D0.Foundation.EndogenousActionQuantum D0.Foundation.VerifiabilityNecessity
open MeasureTheory Filter
open scoped Classical

variable {D : ProspectiveDynamics} {Ω : Type} (s : Run D Ω)

/-- The initial source and its cursor supply the issued records.
The only additional state is a single bit derived from paid operations. -/
structure Frame (Ω : Type) where
  source : Ω
  cursor : ℕ
  kept : Bool

def gross (x : Ω) (i : ℕ) := ∑ j ∈ Finset.range i, s.spent j x

def paid (q : Frame Ω) := gross s q.source q.cursor - q.kept.toNat

def room (x : Ω) (i : ℕ) := ∀ z : Zone, price z i < gross s x i

def on (q : Frame Ω) (choose : Bool) : Bool :=
  decide (((q.cursor = 0 ∧ choose = true) ∨ q.kept = true) ∧
    room s q.source (q.cursor+1) ∧ 0 < s.spent q.cursor q.source)

def next (q : Frame Ω) (choose : Bool) : Frame Ω :=
  ⟨q.source,q.cursor+1,on s q choose⟩

def machine : ProspectiveDynamics where
  State := Frame Ω
  Action := Bool × List D.Action
  step q a := next s q a.1
  allowed q a := a.2 = s.step q.cursor q.source
  price q a := ((paid s (next s q a.1) - paid s q:ℕ):ℝ)

def here (i : ℕ) (x : Ω) : Frame Ω := ⟨x,i,false⟩

def goal (q : Frame Ω) (n : ℕ) (e : Frame Ω) :=
  e.source = q.source ∧ e.cursor = q.cursor+n ∧
  s.goal (s.here q.cursor q.source) n (s.here e.cursor e.source)

theorem next_normal (x : Ω) (i : ℕ) : next s (here i x) false = here (i+1) x := by
  simp [next,on,here]

theorem grows (q : Frame Ω) (a : Bool) : paid s q ≤ paid s (next s q a) := by
  have eq : gross s q.source (q.cursor+1) = gross s q.source q.cursor +
      s.spent q.cursor q.source := Finset.sum_range_succ _ _
  simp only [paid,next,eq]
  by_cases f : on s q a = true
  · have pos := (of_decide_eq_true f).2.2
    rw [f]; simp only [Bool.toNat_true]; omega
  · rw [Bool.eq_false_iff.mpr f]; simp only [Bool.toNat_false]; omega

theorem receipt (q : Frame Ω) (w : List (machine s).Action) :
    (paid s q:ℝ) + (machine s).totalPrice q w =
      (paid s ((machine s).run q w):ℝ) := by
  induction w generalizing q with
  | nil => simp [ProspectiveDynamics.run,ProspectiveDynamics.totalPrice]
  | cons a w ih =>
    change (paid s q:ℝ) + (((paid s (next s q a.1)-paid s q:ℕ):ℝ) +
      (machine s).totalPrice (next s q a.1) w) =
      (paid s ((machine s).run (next s q a.1) w):ℝ)
    rw [Nat.cast_sub (grows s q a.1),← add_assoc,add_sub_cancel,ih]

theorem ticks (q : Frame Ω) (w : List (machine s).Action) :
    ∃ t : ℕ, (machine s).totalPrice q w = t := by
  induction w generalizing q with
  | nil => exact ⟨0,by simp [ProspectiveDynamics.totalPrice]⟩
  | cons a w ih =>
    obtain ⟨n,en⟩ := ih (next s q a.1)
    refine ⟨paid s (next s q a.1)-paid s q+n,?_⟩
    rw [Nat.cast_add,ProspectiveDynamics.totalPrice]
    exact congrArg (fun z : ℝ => ((paid s (next s q a.1)-paid s q:ℕ):ℝ) + z) en

/-- The paid policy declines the switch. Every old issued action
is retained verbatim, regardless of the choice of the switch. -/
def line : Run (machine s) Ω where
  goal := goal s
  here := here
  step i x := [(false,s.step i x)]
  live _ _ := ⟨rfl,trivial⟩
  endAt i x := next_normal s x i
  blank i x := ⟨rfl,rfl,s.blank i x⟩
  carry := by
    intro i x n q g
    refine ⟨g.1,?_,s.carry i x n _ g.2.2⟩
    change q.cursor = i+(n+1)
    rw [show q.cursor = i+1+n from g.2.1]
    omega
  clock i x w _ := ticks s (here i x) w

theorem step_price (i : ℕ) (x : Ω) : (line s).spent i x = s.spent i x := by
  have a := (line s).paid i x
  have b := receipt s (here i x) ((line s).step i x)
  change (paid s (here i x):ℝ) + (machine s).totalPrice ((line s).here i x)
      ((line s).step i x) = (paid s ((machine s).run ((line s).here i x)
        ((line s).step i x)):ℝ) at b
  rw [(line s).endAt,a] at b
  change (paid s (here i x):ℝ) + ((line s).spent i x:ℝ) =
    (paid s (here (i+1) x):ℝ) at b
  simpa [paid,here,gross,Finset.sum_range_succ] using b

theorem same_price (x : Ω) (i n : ℕ) : (line s).priceAt x i n = s.priceAt x i n := by
  simp only [Run.priceAt,(line s).sum,s.sum,step_price]

theorem same_evidence (x : Ω) (i d : ℕ) :
    (((line s).prefixAt i d x : List (Bool × List D.Action)).flatMap Prod.snd) =
      s.prefixAt i d x := by
  induction d generalizing i with
  | zero => rfl
  | succ d ih =>
    change List.flatMap Prod.snd ((false,s.step i x) ::
      ((line s).prefixAt (i+1) d x : List (Bool × List D.Action))) =
      s.step i x ++ s.prefixAt (i+1) d x
    rw [List.flatMap_cons,ih]

theorem full (x : Ω) (i n : ℕ) : (gross s x (i+n):ℝ) =
    gross s x i + s.priceAt x i n := by
  simp only [Run.priceAt,s.sum,gross,Finset.sum_range_add,Nat.cast_add]

theorem enough (test : s.Replay) (x : Ω) (i : ℕ) : 5 ≤ s.spent i x := by
  obtain ⟨z,a⟩ := s.billTest test i 1 x
  have b := (excludes (edge z (show 0 < 1 by decide)) a).trans (s.covers x i 1)
  rw [D0.Bias.first] at b
  exact (five z (by decide : 0 < 1)).trans (by exact_mod_cast b)

def valid (q : Frame Ω) :=
  q.kept = true → 0 < q.cursor ∧ room s q.source q.cursor

theorem after (q : Frame Ω) (good : valid s q) (w : List (machine s).Action) :
    valid s ((machine s).run q w) ∧
      (0 < q.cursor → q.kept = false → ((machine s).run q w : Frame Ω).kept = false) := by
  induction w generalizing q with
  | nil => exact ⟨good,fun _ none => none⟩
  | cons a w ih =>
    have ok : valid s (next s q a.1) := by
      intro yes
      change on s q a.1 = true at yes
      exact ⟨Nat.succ_pos _,(of_decide_eq_true yes).2.1⟩
    have step := ih (next s q a.1) ok
    refine ⟨step.1,fun later no => step.2 (Nat.succ_pos _) ?_⟩
    simp [next,on,no,later.ne']

theorem tested (test : s.Replay) : (line s).Replay := by
  intro i n x
  obtain ⟨z,pass⟩ := test i n x
  refine ⟨z,?_⟩
  intro w _ answer
  let q : Frame Ω := (machine s).run (here i x) w
  have same : q.source = x := answer.1
  have count : q.cursor = i+n := answer.2.1
  have e := receipt s (here i x) w
  change (paid s (here i x):ℝ) + (machine s).totalPrice (here i x) w = (paid s q:ℝ) at e
  have a := after s (here i x) (by simp [valid,here]) w
  change Receipt _ ((machine s).totalPrice (here i x) w)
  by_cases bit : q.kept = true
  · have base : i = 0 := by
      by_contra! pos
      exact Bool.false_ne_true ((a.2 (Nat.pos_of_ne_zero pos) rfl).symm.trans bit)
    have b : price z n < gross s x n := by
      have c := (a.1 bit).2 z
      change price z q.cursor < gross s q.source q.cursor at c
      simpa only [same,count,base,zero_add] using c
    have cap : price z n ≤ gross s x n - 1 := by omega
    apply D0.Calendar.written
    simp only [paid,here,same,count,bit,base,zero_add,Bool.toNat_true,Bool.toNat_false,
      Nat.sub_zero,show gross s x 0 = 0 by simp [gross],Nat.cast_zero] at e
    rw [base,here,e]; exact_mod_cast cap
  · simp only [paid,here,same,count,Bool.eq_false_iff.mpr bit,Bool.toNat_false,
      Nat.sub_zero] at e
    rw [full] at e
    rw [here,add_left_cancel e]
    exact pass _ (s.observed i n x).1
      (by rw [(s.observed i n x).2.1]; exact (s.observed i n x).2.2)

#print axioms D0.Origin.Switch.next_normal
#print axioms D0.Origin.Switch.grows
#print axioms D0.Origin.Switch.receipt
#print axioms D0.Origin.Switch.ticks
#print axioms D0.Origin.Switch.step_price
#print axioms D0.Origin.Switch.same_price
#print axioms D0.Origin.Switch.same_evidence
#print axioms D0.Origin.Switch.full
#print axioms D0.Origin.Switch.enough
#print axioms D0.Origin.Switch.after
#print axioms D0.Origin.Switch.tested
end D0.Origin.Switch
