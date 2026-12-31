import PulseMatch
import FiniteRange

/-!
The actual clock of each execution funds the independent old input.
All fixed readers of any bounded packet size can be supplied, while
the same retained meter still admits an indefinitely repeating saving.
-/
noncomputable section
namespace D0.Origin.Pulse
open D0.ScenePrice D0.Meter D0.Stationary D0.Far D0.Origin.MeterLaw
open D0.Foundation.VerifiabilityNecessity D0.Foundation.EndogenousActionQuantum
open MeasureTheory Filter

variable {Ω R : Type} {p r k : ℝ} {B N u : ℕ} (a : Plan B Ω)

theorem checked (h : Scale p r k) (u : ℕ) : (line a h u).Replay := by
  intro i n x
  let q := state a k u x i
  let z := q.zone q.depth
  refine ⟨z,fun w ok endAt => ?_⟩
  have paid : solventAt q := by
    intro t le
    change t ≤ i at le
    simpa only [q,state,D0.Stationary.tape,Tape.zone,min_eq_left le,min_self]
      using solvent a h u x i t le
  have cost : (price z n:ℝ) ≤ device.totalPrice q w :=
    (Nat.cast_le.mpr (MeterLaw.floor q n)).trans (D0.Meter.lower paid ok endAt)
  obtain ⟨tree,cap,all⟩ := full_tree (price z n+2) (fun i (b : Fin (entries n z)) => i = b.val)
  refine ⟨tree,?_,?_⟩
  · intro y
    exact ⟨_,all y.val (lt_of_lt_of_le y.isLt (fits z n)),
      fun v => ⟨fun eq => Fin.ext eq,fun eq => by rw [eq]⟩⟩
  · have bound : (tree.work:ℝ) ≤ price z n + (2:ℝ) := by exact_mod_cast cap
    exact bound.trans (add_le_add_left cost 2)

theorem count (period : 3*N ≤ B) (lo : u ≤ 3) (x : Ω) (i : ℕ) :
    u * hits a x (N*i) ≤ 3+i := by
  have early := a.early x
  have positive : 0 < B := Nat.lt_of_le_of_lt (Nat.zero_le _) early
  apply le_of_mul_le_mul_right _ positive
  calc
    u * hits a x (N*i) * B ≤ 3 * hits a x (N*i) * B :=
      Nat.mul_le_mul_right _ (Nat.mul_le_mul_right _ lo)
    _ ≤ 3 * (a.offset x + N*i) := by
      rw [mul_assoc]
      exact Nat.mul_le_mul_left _ (Nat.div_mul_le_self _ _)
    _ ≤ (3+i) * B := by
      rw [mul_add,← mul_assoc,add_mul,mul_comm i]
      exact Nat.add_le_add (Nat.mul_le_mul_left 3 early.le) (Nat.mul_le_mul_right i period)

theorem within (h : Scale p r k) (period : 3*N ≤ B) (lo : u ≤ 3) :
    Blind.within (fun x => (line a h u).priceAt x 0) k N := by
  intro x i
  have positive := D0.Bias.strict h
  have time : 0 ≤ a.phase x+k*((N*(i+2):ℕ):ℝ) := by have := a.nonneg x; positivity
  have b := Nat.floor_le time
  have c : ((u*hits a x (N*(i+2)):ℕ):ℝ) ≤ ((3+(i+2):ℕ):ℝ) := by
    exact_mod_cast count a period lo x (i+2)
  dsimp only
  rw [ledger,total,Nat.cast_add]
  rw [Nat.cast_mul N] at b ⊢
  rw [Nat.cast_add 3,Nat.cast_ofNat] at c
  linarith [a.small x]

open D0.Bias
variable [MeasurableSpace Ω] [MeasurableSpace R] {μ : Measure Ω} [IsProbabilityMeasure μ]
  {P : VerificationProtocol} {ν : Measure R} {draw : R → List Bool} {z : Zone}
  {H : HistoryBook μ z} {d L : ℕ}

theorem every_reader (h : Scale p r k) (V : VerificationContract P) (q : Supports H r)
    (hd : 0 < d) (hi : 0 < L) (t : Dictionary d L) (known : ∀ s, Knows (t s))
    (period : 3*(d*steps L) ≤ B) (support : Blind.support ν draw) (lo : u ≤ 3) :
    let b := (H.frame d).send L
    let slots := Blind.slotsOf (fun x => (line a h u).priceAt x 0) (d*steps L)
    Blind.samples b t μ ν draw ∧ (Blind.monitor b t slots).sound t slots μ ν draw P :=
  Blind.all_trees h V q hd hi t known (within a h period lo) support

theorem bounded (h : Scale p r k) (V : VerificationContract P) (q : Supports H r)
    (hd : 0 < d) (hi : 0 < L) (period : 3*(d*steps L) ≤ B)
    (support : Blind.support ν draw) (lo : u ≤ 3) : Blind.test (line a h u) H P ν draw d L :=
  Blind.each_scale h V q hd hi (within a h period lo) support

#print axioms D0.Origin.Pulse.checked
#print axioms D0.Origin.Pulse.count
#print axioms D0.Origin.Pulse.within
#print axioms D0.Origin.Pulse.every_reader
#print axioms D0.Origin.Pulse.bounded
end D0.Origin.Pulse
