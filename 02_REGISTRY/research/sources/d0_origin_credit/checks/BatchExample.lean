import Batches

/-!
A concrete nonnegative cumulative old service exactly at the advertised
processing limit. The grouping factor is chosen before the first order.
-/
noncomputable section
namespace D0.Origin.Batch
open D0.ScenePrice D0.Stationary D0.Far D0.Bias D0.Origin.Blind
open D0.Foundation.VerifiabilityNecessity D0.Foundation.EndogenousActionQuantum
open MeasureTheory Filter

variable {Ω R : Type} {D : ProspectiveDynamics} {x : Run D Ω} {p r k : ℝ} {d L m N : ℕ}

def room (x : Run D Ω) (N m : ℕ) (y : Ω) (j : ℕ) :=
  x.priceAt y 0 (N*(m*(j+1)+1)) - ((price Zone.a N:ℝ)-2) - 2*((m-1:ℕ):ℝ)*(j+1:ℕ)

theorem money (h : Scale p r k) (ok : x.Replay) (pos : 0 < m) (size : 0 < N)
    (y : Ω) (j : ℕ) :
    0 ≤ room x N m y j ∧ room x N m y j + 1 ≤ room x N m y (j+1) := by
  have more := paid_floor x h ok y (N*(m*(j+1)+1)) (N*m)
  have first := paid_floor x h ok y 0 (N*(m*(j+1)+1))
  have rise : (1:ℝ) ≤ m := by exact_mod_cast pos
  have step : (1:ℝ) ≤ N := by exact_mod_cast size
  have high : 6 ≤ k*N := by nlinarith [(D0.Far.bounds h).1]
  have low := mul_le_mul_of_nonneg_right high (Nat.cast_nonneg (α:=ℝ) m)
  have total := mul_le_mul_of_nonneg_right low (Nat.cast_nonneg (α:=ℝ) (j+1))
  unfold room
  rw [show N*(m*(j+1+1)+1)=N*(m*(j+1)+1)+N*m by ring,x.chain,zero_add,Nat.cast_sub pos]
  push_cast at first more total ⊢
  have pre := (strict_gap h Zone.a N size).1
  constructor
  · linarith [mul_nonneg (Nat.cast_nonneg (α:=ℝ) m) (Nat.cast_nonneg (α:=ℝ) j),
      Nat.cast_nonneg (α:=ℝ) j]
  · linarith

variable [MeasurableSpace Ω] [MeasurableSpace R] {μ : Measure Ω} [IsProbabilityMeasure μ]
  {ν : Measure R} {draw : R → List Bool} {P : VerificationProtocol} {z : Zone}
  {H : HistoryBook μ z}

theorem implemented (h : Scale p r k) (V : VerificationContract P)
    (upper : ∀ y n, x.priceAt y 0 n ≤ k*n+2) (thin : Supports H r)
    (pos : 0 < m) (hd : 0 < d) (hi : 0 < L) :
    grouped x H P ν draw d L m (2*((m-1:ℕ):ℝ)) := by
  obtain ⟨t,full,valid⟩ := example_test (ν:=ν) (draw:=draw) h V upper thin
    (batch m pos) (delay pos) hd hi
  have eq : (fun y i => nominal x (d*steps L) y ((batch m pos).due i) -
      (saved (batch m pos).keep ((batch m pos).due i+1):ℝ)) =
      fun y i => room x (d*steps L) m y (i/m) := by
    funext y i
    dsimp only [nominal,room]
    rw [show (batch m pos).due i+2=m*(i/m+1)+1 by rw [← length pos i],length pos i]
    simp only [batch,erased pos,Nat.cast_mul,Nat.cast_ofNat]
  rw [eq] at valid
  refine ⟨t,full,_,room x (d*steps L) m,valid,ae_of_all _ fun y i => ?_⟩
  unfold room
  apply le_of_eq
  ring

#print axioms D0.Origin.Batch.money
#print axioms D0.Origin.Batch.implemented
end D0.Origin.Batch
