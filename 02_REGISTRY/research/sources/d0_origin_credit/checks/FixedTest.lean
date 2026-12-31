import PaidCycle
import FlatSix

/-!
Repeated within the same physical ledger. The two billing schedules
admit exactly the same future lists after every step. Both pass the
same comparison on the same old source at this one packet size.
-/
noncomputable section
namespace D0.Origin.Cycle
open D0.ScenePrice D0.Meter D0.Stationary D0.Origin.MeterLaw D0.Bias
open D0.Foundation.EndogenousActionQuantum D0.Foundation.VerifiabilityNecessity
open Zone MeasureTheory Filter

variable {p r k : ℝ} {q : Tape} {u : ℕ}

def repeatAt (u : ℕ) : ℕ → List Move
  | 0 => []
  | i+1 => repeatAt u i ++ round u

def point (u n : ℕ) := finish (fresh x) (repeatAt u n)

theorem advance (u n : ℕ) : point u (n+1) = node (point u n) u := by
  unfold point finish
  rw [repeatAt]
  exact device.run_append (fresh x) (repeatAt u n) (round u)

theorem paid (h : Scale p r k) (pay : 7 ≤ u) (n : ℕ) :
    device.executable (fresh x) (repeatAt u n) ∧ centre (point u n) ∧
    (point u n).now = n * (32+u) := by
  induction n with
  | zero => exact ⟨trivial,⟨initial x,rfl⟩,by rw [Nat.zero_mul]; rfl⟩
  | succ n ih =>
    rw [repeatAt,advance]
    exact ⟨(device.executable_append _ _ _).mpr ⟨ih.1,legal h ih.2.1 pay⟩,again h ih.2.1 pay,by
      simp only [node,post_now,ih.2.2,Nat.succ_mul]; omega⟩

theorem equivalent (h : Scale p r k) (n : ℕ) : Match (point 8 n) (point 7 n) n := by
  have depth (m : ℕ) : (point 8 m).depth = (point 7 m).depth := by
    induction m with
    | zero => rfl
    | succ n ih => rw [advance,advance]; simp only [node,post,ih]
  refine ⟨depth n,?_,?_,?_⟩
  · induction n with
    | zero => exact fun _ => rfl
    | succ n ih =>
      intro i; rw [advance,advance]; simp only [node,post,depth,ih]
  · rw [(paid h (show 7 ≤ 8 by decide) n).2.2,(paid h (show 7 ≤ 7 by decide) n).2.2]
    omega
  · intro j
    obtain ⟨_,one,cost⟩ := paid h (show 7 ≤ 8 by decide) n
    obtain ⟨_,two,low⟩ := paid h (show 7 ≤ 7 by decide) n
    rw [old _ one,old _ two,cost,low]
    omega

theorem all_cuts (h : Scale p r k) (n j : ℕ) :
    let high := finish (point 8 n) (firstFive.take j)
    let low := finish (point 7 n) (firstFive.take j)
    Match high low n ∧ ∀ l : List Move, (device.executable high l ↔ device.executable low l) ∧
      device.totalPrice high l = device.totalPrice low l := by
  have e := (all_lists (equivalent h n) (firstFive.take j)).2.2
  exact ⟨e,fun l => ⟨(all_lists e l).1,(all_lists e l).2.1⟩⟩

variable {Ω R : Type} [MeasurableSpace Ω] [MeasurableSpace R] {μ : Measure Ω}
  {P : VerificationProtocol} {ν : Measure R} {draw : R → List Bool}

def net (u : ℕ) (_ : Ω) (i : ℕ) := ((point u (i+2)).now:ℝ)-36

/-- Every packet stream works, including the successive actual names
y x y x y x from x. The same tree works for the two schedules. -/
theorem accepted (h : Scale p r k) (V : VerificationContract P)
    (a : Shipping 3 1 Ω) (support : Blind.support ν draw) :
    ∃ t, Blind.compact t ∧ Blind.samples a t μ ν draw ∧
      ∀ u ∈ ({7,8} : Finset ℕ), (Blind.monitor a t (net u)).sound t (net u) μ ν draw P := by
  obtain ⟨t,ok,yes⟩ := Blind.both (μ:=μ) V a ν draw
  refine ⟨t,ok,Blind.supply a support (fun s w => ⟨_,(ok s).2 w⟩),fun u mem => yes _ ?_⟩
  have lo : 7 ≤ u ∧ u ≤ 8 := by simp at mem; omega
  refine ae_of_all _ fun v => ?_
  unfold net
  rw [(paid h lo.1 _).2.2]
  have cap : (4+2)*(32+u) < 241 := by omega
  have bound : ((4+2:ℕ):ℝ)*((32+u:ℕ):ℝ) < 241 := by exact_mod_cast cap
  rw [Nat.cast_mul]
  linarith

#print axioms D0.Origin.Cycle.advance
#print axioms D0.Origin.Cycle.paid
#print axioms D0.Origin.Cycle.equivalent
#print axioms D0.Origin.Cycle.all_cuts
#print axioms D0.Origin.Cycle.accepted
end D0.Origin.Cycle
