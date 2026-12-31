import CalendarChoice

/-!
Carry the actual cumulative timestamp across asynchronous packet boundaries.
The start amount is subtracted once, including at incomplete final groups.
-/
noncomputable section
namespace D0.Origin.Calendar
open D0.ScenePrice D0.Stationary D0.Far D0.Bias D0.Origin.Competition
open D0.Foundation.VerifiabilityNecessity D0.Foundation.EndogenousActionQuantum
open MeasureTheory Filter

variable {Ω R : Type} {D E : ProspectiveDynamics} {x : Run D Ω} {y : Run E Ω}
  {p r k : ℝ} {N K w d : ℕ} {C : ℕ → Prop} {W F : ℕ → ℕ}

def room (x : Run D Ω) (N w : ℕ) (y : Ω) (i : ℕ) :=
  x.priceAt y 0 (N*(i+2))-((price Zone.a N:ℝ)-2)-(w:ℝ)*(i+1:ℕ)

/-- The ith reply must pay for all i+1 processing operations already performed.
Both processing and raw signs are charged against the same physical deadline. -/
def timed (N K : ℕ) (S : Ω → ℕ → ℝ) (y : Ω) (i : ℕ) :=
  S y (frame N K i) - (i+1:ℕ)

def scheme (N K : ℕ) : Batch.Schedule := ⟨keep N K,id,fun _ => le_rfl,monotone_id⟩

theorem funded (h : Scale p r k) (ok : x.Replay) (pos : 0 < N)
    (le : w ≤ N) (y : Ω) (j : ℕ) :
    (N:ℝ)*(j+1:ℕ) ≤ room x N w y j ∧ room x N w y j + 1 ≤ room x N w y (j+1) := by
  have start := paid_floor x h ok y 0 (N*(j+2))
  have step := paid_floor x h ok y (N*(j+2)) N
  have cap := (strict_gap h Zone.a N pos).1
  have weak : (w:ℝ) ≤ N := by exact_mod_cast le
  have size : (1:ℝ) ≤ N := by exact_mod_cast pos
  have high : (w:ℝ)+N ≤ k*N := by nlinarith [(D0.Far.bounds h).1]
  have enough := mul_le_mul_of_nonneg_right high (Nat.cast_nonneg (α:=ℝ) j)
  unfold room
  rw [show N*(j+1+2)=N*(j+2)+N by ring,x.chain,zero_add]
  push_cast at start ⊢
  constructor <;> linarith [Nat.cast_nonneg (α:=ℝ) j,(D0.Far.bounds h).1,
    mul_le_mul_of_nonneg_right (show 6 ≤ k by linarith [(D0.Far.bounds h).1])
      (Nat.cast_nonneg (α:=ℝ) N)]

theorem after_charge (h : Scale p r k) (ok : x.Replay) (hd : 0 < d) (yes : fitsAt N w d)
    (y : Ω) (i : ℕ) : 0 ≤ timed N (width d) (room x N w) y i := by
  have lim := afford yes hd
  have info := funded h ok (N:=N) (by omega) lim.2.1 y (frame N (width d) i)
  have pos := width_pos hd
  have big := (Nat.le_mul_of_pos_left (i+1) pos).trans (dates i pos lim.1).1
  apply sub_nonneg.mpr
  exact le_trans (by exact_mod_cast big) info.1

theorem transfer (h : Scale p r k) (ok : x.Replay) (pos : 0 < K)
    (le : K < N) (a b : ℕ) (early : K*a ≤ N*b) (y : Ω) :
    x.priceAt y 0 (K*(a+1)) - ((price Zone.a K:ℝ)-2) + ((N*b-K*a:ℕ):ℝ) ≤
      x.priceAt y 0 (N*(b+1)) - ((price Zone.a N:ℝ)-2) + 2 := by
  let G := N*b-K*a
  let R := G + (N-K)
  have big : 0 < R := by unfold R; omega
  have sum : N*(b+1) = K*(a+1)+R := by
    dsimp [R,G]
    rw [Nat.mul_add,Nat.mul_add,Nat.mul_one,Nat.mul_one]; omega
  have first := Work.margin h Zone.a pos
  have last := (strict_gap h Zone.a N (pos.trans le)).1
  have extra : (G:ℝ) ≤ k*G := by nlinarith [(D0.Far.bounds h).1,Nat.cast_nonneg (α:=ℝ) G]
  have calcR : k*(R:ℝ) = k*G+k*N-k*K := by
    unfold R
    rw [Nat.cast_add,Nat.cast_sub le.le]
    ring
  have q : price Zone.a N + G < x.quote (K*(a+1)) R y + price Zone.a K + 3 := by
    have actual := Work.quoted_margin h ok (K*(a+1)) big y
    exact_mod_cast (show (price Zone.a N:ℝ)+G <
      x.quote (K*(a+1)) R y + (price Zone.a K:ℝ)+3 by linarith)
  have paid : (price Zone.a N:ℝ)+G ≤ x.quote (K*(a+1)) R y + (price Zone.a K:ℝ)+2 := by
    exact_mod_cast (show price Zone.a N + G ≤ x.quote (K*(a+1)) R y + price Zone.a K + 2 by omega)
  rw [sum,x.chain,zero_add]
  unfold G at paid
  linarith [x.covers y (K*(a+1)) R]

theorem earlier (h : Scale p r k) (ok : x.Replay) (hd : 0 < d)
    (yes : fitsAt N w d) (y : Ω) (i : ℕ) :
    Batch.nominal x (width d) y i ≤
      timed N (width d) (room x N w) y i + (Batch.saved (keep N (width d)) (i+1):ℝ) := by
  have pos := width_pos hd
  have le := (afford yes hd).1
  have strict : width d < N := by
    have few := Nat.le_mul_of_pos_left (width d) (show 0 < 3+w by omega)
    unfold fitsAt at yes
    omega
  let j := frame N (width d) i+1
  have ready : width d*(i+1) ≤ N*j := (dates i pos le).1
  have step := transfer h ok pos strict (i+1) j ready y
  have use : (w:ℝ)*j+(i+1:ℕ)+2 ≤ ((N*j-width d*(i+1):ℕ):ℝ)+(Batch.saved (keep N (width d)) (i+1):ℝ) := by
    exact_mod_cast cash yes pos i
  change x.priceAt y 0 (width d*((i+1)+1)) - ((price Zone.a (width d):ℝ)-2) ≤
    x.priceAt y 0 (N*(j+1)) - ((price Zone.a N:ℝ)-2) - (w:ℝ)*j - (i+1:ℕ) + _
  linarith

#print axioms D0.Origin.Calendar.funded
#print axioms D0.Origin.Calendar.after_charge
#print axioms D0.Origin.Calendar.transfer
#print axioms D0.Origin.Calendar.earlier
end D0.Origin.Calendar
