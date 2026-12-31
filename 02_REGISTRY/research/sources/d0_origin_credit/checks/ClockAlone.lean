import LongLeaves

/-!
At a debit of L per packet, vanishing per physical step, a permitted
reader can fail every old trace at the first answer, for *any* word
statistics. Clock optimality and selection of the next name differ.
-/
noncomputable section
namespace D0.Origin.Debit
open D0.ScenePrice D0.Bias D0.Stationary D0.Far
open D0.Foundation.VerifiabilityNecessity D0.Foundation.EndogenousActionQuantum
open MeasureTheory Filter

variable {Ω R : Type} [MeasurableSpace Ω] [MeasurableSpace R] {μ : Measure Ω}
  {ν : Measure R} {draw : R → List Bool}
  {z : Zone} {H : HistoryBook μ z} {P : VerificationProtocol} {D : ProspectiveDynamics}
  {x : Run D Ω} {Y : Ω → Ω} {p r k : ℝ} {d L B : ℕ}

def balance (x : Run D Ω) (N L : ℕ) (y : Ω) (i : ℕ) :=
  x.priceAt y 0 (N*(i+2)) - ((price Zone.a N:ℝ)-2) - L*(i+1:ℕ)

theorem arbitrary (h : Scale p r k) (V : VerificationContract P)
    (high : ∀ y n, x.priceAt y 0 n ≤ k*n + 16/11) (ready : Blind.support ν draw)
    (H : HistoryBook μ z) (hd : 0 < d) (hi : 0 < L) : test x H P ν draw d L L := by
  obtain ⟨t,full,long⟩ := padded h hd hi z
  let a := (H.frame d).send L
  let N := d*steps L
  let slots := balance x N L
  have knows (s) : Knows (t s) := fun v => ⟨_,(full s).2.1 v⟩
  have miss (y : Ω) : ¬ a.Replay t y 0 (slots y) := by
    intro possible
    have used := (a.ledger t knows slots y 0).mp possible
    have first : (a.fees t knows y 0:ℝ) ≤ slots y 0 := by
      have e := used _ (List.mem_map.mpr ⟨0,List.mem_range.mpr (by decide),rfl⟩)
      simpa using e
    have lower : k*(N:ℝ)+5 < a.fees t knows y 0 + (L:ℝ) :=
      marker h hd hi _ _ (knows _) (long _) _
    have cap := high y (N*2)
    rw [Nat.cast_mul N 2,Nat.cast_ofNat] at cap
    have more : k*N < price Zone.a N + (16:ℝ)/11 :=
      Work.margin h _ (hi.trans_le (blocks hd hi))
    dsimp only [slots,balance] at first
    norm_num only [zero_add,Nat.cast_one,mul_one] at first
    linarith
  refine ⟨t,full,Blind.supply a ready knows,slots,Blind.monitor a t slots,
    Blind.monitor_ok a t slots ν draw V knows (ae_of_all _ fun y => ⟨0,miss y⟩),?_⟩
  exact ae_of_all _ fun y i => by unfold slots balance N; apply le_of_eq; ring

def allSizes (_ _ : ℕ) := True
def oneDiscount (_ L : ℕ) := (L:ℝ)

theorem diluted : dilutes allSizes oneDiscount := by
  intro m
  refine ⟨m+1,1,by omega,by decide,trivial,?_⟩
  norm_num [oneDiscount,steps]

theorem unreadable : ¬ resolves allSizes oneDiscount := by
  intro low
  obtain ⟨_,L,_,_,_,a⟩ := low 1
  unfold oneDiscount at a
  norm_num at a

variable [IsProbabilityMeasure ν] [IsProbabilityMeasure μ]

theorem same_meter (h : Scale p r k) (V : VerificationContract P) (a : Pulse.Plan B Ω)
    (ready : Blind.support ν draw) (one : Instrument (Pulse.line a h 0) H Y) :
    passes (Pulse.line a h 0) H P ν draw allSizes oneDiscount ∧
    Scope.efficient (Pulse.line a h 0) μ Y := by
  have cap (y : Ω) (n : ℕ) : (Pulse.line a h 0).priceAt y 0 n ≤ k*n+16/11 := by
    have pos := D0.Bias.strict h
    have le := Nat.floor_le (show 0 ≤ a.phase y + k*n by have := a.nonneg y; positivity)
    rw [Pulse.ledger,Pulse.total,zero_mul,add_zero]
    linarith [a.small y]
  have live : passes (Pulse.line a h 0) H P ν draw allSizes oneDiscount :=
    fun _ _ hd hl _ => arbitrary h V cap ready H hd hl
  exact ⟨live,(optimal h V one (fun _ _ => Nat.cast_nonneg _) diluted live).2.1⟩

#print axioms D0.Origin.Debit.arbitrary
#print axioms D0.Origin.Debit.diluted
#print axioms D0.Origin.Debit.unreadable
#print axioms D0.Origin.Debit.same_meter
end D0.Origin.Debit
