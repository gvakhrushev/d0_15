import TailBoundary

/-!
The remaining arithmetic input is isolated here. ROUNDING_RU.md
proves it using an explicit published bound and a rational certificate.
The Lean results using SharpPrices are conditional on its two fields.
There is no condition on an execution, observer or choice of minimum.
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

structure SharpPrices (p r k : ℝ) : Prop where
  size : ∀ s : Zone, -2 < band p r s ∧ band p r s < -1
  exactAt : ∀ s : Zone, ∀ n : ℕ, 0 < n →
    (joint s n:ℝ)-1 < 2*k*n + band p r s ∧ 2*k*n + band p r s < (joint s n:ℝ)

def stock (p r k : ℝ) (y : ℕ → Vertex) (f : ℕ → ℕ) (i : ℕ) :=
  -band p r (y i).1 - carryDue p r k y f i

def increase (p r k : ℝ) (y : ℕ → Vertex) (f : ℕ → ℕ) (i d : ℕ) :=
  highMark p r k y f (i+d) - highMark p r k y f i

theorem increase_nonneg (i d : ℕ) : 0 ≤ increase p r k y f i d :=
  sub_nonneg.mpr (highMark_mono (Nat.le_add_right i d))

theorem stock_flow (h : Scale p r k) (fund : Funded y f) (i d : ℕ) :
    stock p r k y f (i+d) = stock p r k y f i + endPaid f i d - 2*k*d -
      increase p r k y f i d := by
  have delta := terminal_score (p:=p) (r:=r) (k:=k) fund i d
  have ang := D0.Far.normalized h (y i).1 (y (i+d)).1
  unfold lastLimit baseline carryDue at delta
  unfold stock band carryDue increase
  unfold potential at delta ang
  linarith

variable (h : Scale p r k) (sharp : SharpPrices p r k) (fund : Funded y f)
include h sharp fund

omit fund in
theorem row_sharp (le : t ≤ i) (pos : 0 < i-t+n) :
    (postedBill y f i t n:ℝ)-1 < 2*k*n + level p r k y f i t ∧
    2*k*n + level p r k y f i t < (postedBill y f i t n:ℝ) := by
  have both := sharp.exactAt (y t).1 (i-t+n) pos
  rw [Nat.cast_add] at both
  rw [row_level h le,postedBill,Nat.cast_add]
  constructor <;> linarith [both.1,both.2]

theorem all_quotes (i : ℕ) (pos : 0 < n) :
    (askPrice fund i n:ℝ)-1 < 2*k*n - stock p r k y f i ∧
    2*k*n - stock p r k y f i < (askPrice fund i n:ℝ) := by
  obtain ⟨j,le,eq⟩ := inherited_charge fund i n
  have left := (row_sharp (y:=y) (f:=f) h sharp le (show 0 < i-j+n by omega)).1
  obtain ⟨t,lt,win⟩ := highMark_hit (p:=p) (r:=r) (k:=k) (y:=y) (f:=f) i
  have right := (row_sharp (y:=y) (f:=f) h sharp lt (show 0 < i-t+n by omega)).2
  have upper : (postedBill y f i t n:ℝ) ≤ f i + (askPrice fund i n:ℝ) := by
    exact_mod_cast inherited_bound fund lt n
  have hit : (postedBill y f i j n:ℝ) = f i + (askPrice fund i n:ℝ) := by exact_mod_cast eq.symm
  have low := (highMark_top j).trans (highMark_mono (p:=p) (r:=r) (k:=k) (y:=y) (f:=f) le)
  unfold level at left right
  unfold stock carryDue height
  constructor <;> linarith

#print axioms D0.Origin.Path.increase_nonneg
#print axioms D0.Origin.Path.stock_flow
#print axioms D0.Origin.Path.row_sharp
#print axioms D0.Origin.Path.all_quotes
end D0.Origin.Path
