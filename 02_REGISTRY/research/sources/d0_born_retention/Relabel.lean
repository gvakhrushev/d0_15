import Example
import Mathlib.MeasureTheory.Measure.Count

/-! A test of freely changing the decoding table with the public prefix. The private bit is still random. -/
set_option autoImplicit false
noncomputable section
open Relation Finset Filter Topology MeasureTheory
namespace D0Audit.Splitter.Board.Retention

open scoped ENNReal
open D0.Foundation.VerifiabilityNecessity

def fair : Measure Bool := (2 : ℝ≥0∞)⁻¹ • Measure.count

instance probFair : IsProbabilityMeasure fair where
  measure_univ := by
    rw [fair,Measure.smul_apply,Measure.count_univ]
    norm_num [ENat.card_eq_coe_fintype_card,smul_eq_mul]
    exact ENNReal.inv_mul_cancel (by norm_num) (by finiteness)

def label (group coin : Bool) : Addr :=
  if group then (if coin then 3 else 2) else (if coin then 1 else 0)

theorem coin_label : ∀ g c, bit (label g c) = c := by decide

def halfPair (group : Bool) (i : Addr) : ℝ := if high i = group then 1/2 else 0

theorem half_law (g : Bool) (i : Addr) :
    halfPair g i = fair.real {c | label g c = i} := by
  by_cases eq : high i = g
  · have e : {c | label g c = i} = {bit i} := by
      ext c
      exact (show ∀ g i c, high i = g → (label g c = i ↔ c = bit i) by decide) g i c eq
    rw [e,halfPair,if_pos eq,measureReal_def,fair,Measure.smul_apply,Measure.count_singleton]
    norm_num [smul_eq_mul]
  have e : {c | label g c = i} = ∅ := by
    ext c
    exact (show ∀ g i c, high i ≠ g → (label g c = i ↔ False) by decide) g i c eq
  simp [e,halfPair,eq]

def coarse : ℕ → ℤ → ℤ
  | 0, a => a
  | n+1, a => coarse n ((a+1)/3)

theorem first_digit (u : ℝ) (n : ℕ) : coarse n (digit n u) = digit 0 u := by
  induction n with
  | zero => rfl
  | succ n ih =>
    obtain ⟨lo,hi⟩ := nested n u
    rw [coarse,show (digit (n+1) u + 1) / 3 = digit n u by omega,ih]

def groupAt (n : ℕ) (r : Input) := decide (coarse n (r 0).1 = 0)
def groupOf (z : Vector) := decide (digit 0 (z 0).re = 0)

theorem group_eq (z : Vector) (n : ℕ) : groupAt n (record n z) = groupOf z := by
  simp [groupAt,groupOf,record,first_digit]

variable {H : Type} (D : Device Addr H)

def coded : Device Addr H where
  amp := D.amp
  out h := halfPair (groupOf (D.amp h))
  unit := D.unit
  prob _ _ := by unfold halfPair; split <;> constructor <;> norm_num
  one h := by
    cases groupOf (D.amp h) <;> simp +decide [halfPair,Fin.sum_univ_four] <;> norm_num

def emit (n : ℕ) (r : Input) (a : Fin 2) :=
  some (label (groupAt n r) (decide (a = 1)))

def coinSlot (b : Bool) : Fin 2 := if b then 1 else 0

theorem sends (h : H) (n : ℕ) (b : Bool) :
    emit n (record n (D.amp h)) (coinSlot b) =
      some (label (groupOf (D.amp h)) b) := by
  cases b <;> simp [emit,coinSlot,group_eq]

def codedReader : (coded D).Protocol fair where
  size _ := 2
  draw _ := coinSlot
  decideAt := emit
  result h := label (groupOf (D.amp h))
  event _ _ := Set.to_countable _ |>.measurableSet
  law _ i := half_law _ i
  keep h n b _ ok := Option.some.inj ((sends D h n b).symm.trans ok)
  persists h n b _ ok := (sends D h (n+1) b).trans ((sends D h n b).symm.trans ok)
  measurable _ _ := Set.to_countable _ |>.measurableSet

theorem coded_finishes (h : H) : (codedReader D).Finishes h := by
  have all : (⋃ n, (codedReader D).stopped h n) = Set.univ := by
    apply Set.eq_univ_of_forall
    intro b
    exact Set.mem_iUnion.mpr ⟨0,Option.some_ne_none _⟩
  rw [Device.Protocol.Finishes,all,measure_univ]

variable {D} {t p : ℝ} (A : Bench D t p) {s : H}

def codedBench : Bench (coded D) t p :=
  ⟨A.ht,A.hp,A.root,A.square,A.after,A.programs,A.preparation⟩

theorem arbitrary (i : Addr) : Recover (codedReader D) (codedBench A) i := by
  intro h g _
  refine ⟨fun a => label (groupOf (D.amp h)) (bit a) = i,?_⟩
  filter_upwards with b
  change (label _ b = i) = (label _ (bit (label _ b)) = i)
  rw [coin_label]

def alternate (s : H) := A.block s 0 2 false

theorem groups (init : D.amp s = start) :
    groupOf (D.amp s) = false ∧ groupOf (D.amp (alternate A s)) = true := by
  have small : |t^2 - p^2| < 1/2 := by
    have root := A.root
    have pos := A.hp
    have a : p < 3/4 := by nlinarith
    have b : 1/4 < p := by nlinarith
    rw [abs_lt]
    constructor <;> nlinarith [A.square]
  rw [alternate, A.operation s (by decide : high 0 ≠ high 2) false (.inl rfl),init]
  constructor
  · simp [groupOf,start,digit]
  have val : (act 0 2 (turn (high 0) false t p) start 0).re = t^2 - p^2 := by
    simp +decide [act,put,turn,twice,mix,start,pow_two]
  rw [groupOf,val,decide_eq_true_eq]
  unfold digit
  rw [Int.floor_eq_iff]
  rw [abs_lt] at small
  norm_num
  constructor <;> linarith

include A in
theorem direct_code (init : D.amp s = start) (P : VerificationProtocol) (code : Bool → P.State) :
    Carries (coded D) P code 0 := by
  obtain ⟨startBit,nextBit⟩ := groups A init
  apply implement (D := coded D) (ε := 0) (read := high)
    (write := fun b => if b then alternate A s else s) _ P code
  intro b
  rw [zero_div]
  apply le_of_eq
  refine sum_eq_zero fun a _ => ?_
  cases b <;> simp [coded,halfPair,startBit,nextBit]

theorem changed (init : D.amp s = start) :
    ¬ (codedBench A).Quiet ∧ (coded D).out s 1 = 1/2 ∧ (coded D).out (alternate A s) 1 = 0 := by
  obtain ⟨a,b⟩ := groups A init
  have old : (coded D).out s 1 = 1/2 := by simp +decide [coded,halfPair,a]
  have new : (coded D).out (alternate A s) 1 = 0 := by simp +decide [coded,halfPair,b]
  refine ⟨fun q => ?_,old,new⟩
  have eq : (coded D).out (alternate A s) 1 = (coded D).out s 1 :=
    q s 0 2 (by decide) false (.inl rfl) 1 (by decide) (by decide)
  linarith

theorem alternative (P : VerificationProtocol) (code : Bool → P.State) :
    ∃ (t p : ℝ) (D : Device Addr Blocks) (A : Bench D t p) (R : D.Protocol fair),
      FromBlank D t p ∧ D.amp [] = start ∧ Carries D P code 0 ∧ (∀ h, R.Finishes h) ∧
      (∀ i, Recover R A i) ∧ ¬ A.Quiet ∧ ¬ (∀ h i, D.out h i = ‖D.amp h i‖ ^ 2) := by
  obtain ⟨t,p,M,B,blank,initial,_⟩ := inhabited P code
  have bad := (changed B initial).1
  exact ⟨t,p,coded M,codedBench B,codedReader M,blank,initial,direct_code B initial P code,
    coded_finishes M,arbitrary B,bad,fun yes => bad ((codedBench B).square_quiet yes)⟩

/-- Allow the table to depend even on the final public setting g. If the
same table also answers the identity experiment there, its orientation
is fixed on the actual law. A fixed change of names is a special case. -/
theorem common_table {Ω : Type} [MeasurableSpace Ω] {μ : Measure Ω}
    (R : D.Protocol μ) (i : Addr) :
    Same R A i ↔ ∃ test : H → Addr → Prop, ∀ h g, Follows A i h g →
      hit R h i =ᵐ[μ] {ω | test g (R.result g ω)} := by
  constructor
  · exact fun same => ⟨fun _ a => a = i,same⟩
  rintro ⟨test,ok⟩ h g seq
  exact (ok h g seq).trans (ok g g .refl).symm

end D0Audit.Splitter.Board.Retention
