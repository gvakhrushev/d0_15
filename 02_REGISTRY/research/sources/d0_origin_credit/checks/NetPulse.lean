import Dilution

/-!
Adverse clock with a nonzero processing cost. Keep cumulative slots
nonnegative and increasing. The same debit works for both schedules.
The passive time allowance is consumed once on each actual deadline.
-/
noncomputable section
namespace D0.Origin.Debit
open D0.ScenePrice D0.Meter D0.Stationary D0.Far D0.Bias D0.Origin.Competition
open D0.Foundation.VerifiabilityNecessity D0.Foundation.EndogenousActionQuantum
open MeasureTheory Filter

variable {Ω : Type} {p r k w : ℝ} {N B u : ℕ} (a : Pulse.Plan B Ω)

def net (x : Run device Ω) (N : ℕ) (w : ℝ) (y : Ω) (i : ℕ) :=
  x.priceAt y 0 (N*(i+2))-1-w*(i+1:ℕ)

theorem enough (h : Scale p r k) (N : ℕ) (pos : 0 < N) (u : ℕ) (limit : w ≤ N)
    (y : Ω) (i : ℕ) : 0 ≤ net (Pulse.line a h u) N w y i ∧
      net (Pulse.line a h u) N w y i + 1 ≤ net (Pulse.line a h u) N w y (i+1) := by
  let x := Pulse.line a h u
  have lo := paid_floor x h (Pulse.checked a h u) y 0 (N*(i+2))
  have more := paid_floor x h (Pulse.checked a h u) y (N*(i+2)) N
  have first : (1:ℝ) ≤ N := by exact_mod_cast pos
  have rate : 6*(N:ℝ) ≤ k*N := by nlinarith [(D0.Far.bounds h).1]
  unfold net
  rw [show N*(i+1+2)=N*(i+2)+N by ring,x.chain,zero_add]
  have old := mul_le_mul_of_nonneg_right limit (Nat.cast_nonneg (i+1) (α:=ℝ))
  have long := mul_le_mul_of_nonneg_right rate (Nat.cast_nonneg (i+2) (α:=ℝ))
  push_cast at long old lo ⊢
  constructor
  · linarith [mul_nonneg (Nat.cast_nonneg (α:=ℝ) N) (Nat.cast_nonneg (α:=ℝ) i)]
  · linarith

theorem sum (period : 3*(N:ℝ) ≤ B*(1+w:ℝ)) (lo : u ≤ 3) (y : Ω) (i : ℕ) :
    ((u*Pulse.hits a y (N*i):ℕ):ℝ) ≤ 3+(1+w)*i := by
  have early : (a.offset y:ℝ) < B := by exact_mod_cast a.early y
  have pos : 0 < (B:ℝ) := lt_of_le_of_lt (Nat.cast_nonneg _) early
  have floor : (((u*Pulse.hits a y (N*i)):ℕ):ℝ)*B ≤ 3*((a.offset y:ℝ)+N*i) := by
    exact_mod_cast (show u*Pulse.hits a y (N*i)*B ≤ 3*(a.offset y+N*i) from
      (Nat.mul_le_mul_right _ (Nat.mul_le_mul_right _ lo)).trans (by
        rw [mul_assoc]; exact Nat.mul_le_mul_left _ (Nat.div_mul_le_self _ _)))
  apply le_of_mul_le_mul_right _ pos
  linarith [mul_le_mul_of_nonneg_right period (Nat.cast_nonneg (α:=ℝ) i)]

theorem funded (h : Scale p r k) (period : 3*(N:ℝ) ≤ B*(1+w:ℝ)) (lo : u ≤ 3)
    (y : Ω) (i : ℕ) :
    net (Pulse.line a h u) N w y i ≤ k*N*(i+1:ℕ) + (k*N+4+w+(i+1:ℕ)) := by
  have pos := D0.Bias.strict h
  have time : 0 ≤ a.phase y+k*((N*(i+2):ℕ):ℝ) := by have := a.nonneg y; positivity
  have b := Nat.floor_le time
  have c := sum a period lo y (i+2)
  rw [net,Pulse.ledger,Pulse.total,Nat.cast_add]
  rw [Nat.cast_mul N] at b ⊢
  push_cast at b c ⊢
  linarith [a.small y]

#print axioms D0.Origin.Debit.enough
#print axioms D0.Origin.Debit.sum
#print axioms D0.Origin.Debit.funded
end D0.Origin.Debit
