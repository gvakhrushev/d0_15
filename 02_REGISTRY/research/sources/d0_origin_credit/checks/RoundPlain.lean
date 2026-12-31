import RoundAll

/-!
Only one scalar of the full tape is needed to compute all its
continuation thresholds. The terminal stock and the rise of the
running maximum give the exact unrestricted saving.
-/
noncomputable section
namespace D0.Origin.Path
open D0.ScenePrice D0.Stationary D0.Far D0.Bias D0.JointTest D0.Origin.Competition
open D0.Foundation.VerifiabilityNecessity D0.Foundation.EndogenousActionQuantum
open D0.Meter D0.Shared Filter Serial
open scoped Classical Topology

variable {p r k : ℝ} {i j n l d t M N c : ℕ} {s u : Zone}
  {y : ℕ → Vertex} {f : ℕ → ℕ} {F : ∀ d, D0.Bias.Stream d ℕ}
  {P : VerificationProtocol} {R : Type} {emit : R → List Bool} {work : Expenses ℕ}

theorem plain_lower (fund : Funded y f) (i d : ℕ) :
    askPrice fund i d ≤ endPaid f i d := by
  obtain ⟨t,le,hit⟩ := inherited_charge fund i d
  have ok : f t + joint (y t).1 (i+d-t) ≤ f (i+d) := fund.old _ _ (by omega)
  rw [show i+d-t = i-t+d by omega] at ok
  unfold askPrice endPaid
  omega

variable (h : Scale p r k) (sharp : SharpPrices p r k) (fund : Funded y f)
include h sharp fund

theorem stock_bounds (i : ℕ) :
    0 < stock p r k y f i ∧ stock p r k y f i ≤ -band p r (y i).1 ∧
    -band p r (y i).1 < 2 := by
  have cap := sharp.size (y i).1
  refine ⟨?_,sub_le_self _ (due_nonneg i),by linarith [cap.1]⟩
  obtain ⟨t,le,win⟩ := highMark_hit (p:=p) (r:=r) (k:=k) (y:=y) (f:=f) i
  rcases le.eq_or_lt with rfl|lt
  · rw [stock,carryDue,← win,sub_self,sub_zero]
    linarith [cap.2]
  have high := (row_sharp (y:=y) (f:=f) h sharp le (show 0 < i-t+0 by omega)).2
  have low : (postedBill y f i t 0:ℝ) ≤ f i := by
    rw [postedBill,Nat.add_zero]
    exact_mod_cast (show f t + joint (y t).1 (i-t) ≤ f i from fund.old _ _ le)
  rw [Nat.cast_zero,level,win] at high
  unfold stock carryDue height
  linarith

theorem plain_room (i : ℕ) (pos : 0 < d) :
    (endPaid f i d:ℝ)-askPrice fund i d < increase p r k y f i d + stock p r k y f (i+d) ∧
    increase p r k y f i d + stock p r k y f (i+d) <
      (endPaid f i d:ℝ)-askPrice fund i d+1 := by
  have cut := all_quotes h sharp fund i pos
  have flow := stock_flow h fund i d
  constructor <;> linarith [cut.1,cut.2]

theorem plain_saving (i : ℕ) (pos : 0 < d) :
    endPaid f i d - askPrice fund i d = ⌊increase p r k y f i d + stock p r k y f (i+d)⌋₊ := by
  have room := plain_room h sharp fund i pos
  symm
  apply (Nat.floor_eq_iff (add_nonneg (increase_nonneg i d) (stock_bounds h sharp fund (i+d)).1.le)).mpr
  rw [Nat.cast_sub (plain_lower fund i d)]
  exact ⟨room.1.le,room.2⟩

#print axioms D0.Origin.Path.plain_lower
#print axioms D0.Origin.Path.stock_bounds
#print axioms D0.Origin.Path.plain_room
#print axioms D0.Origin.Path.plain_saving
end D0.Origin.Path
