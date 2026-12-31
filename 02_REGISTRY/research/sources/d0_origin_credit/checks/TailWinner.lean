import TailSeparation

/-!
A unique previous cut supplies the exact integer price for all
sufficiently late deadlines. The threshold date may depend on the past.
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

def postedBill (y : ℕ → Vertex) (f : ℕ → ℕ) (i t n : ℕ) :=
  f t + joint (y t).1 (i-t+n)

def level (p r k : ℝ) (y : ℕ → Vertex) (f : ℕ → ℕ) (i j : ℕ) :=
  band p r (y i).1 + height p r k y f j + twiceInfo p r k y i

theorem row_level (h : Scale p r k) (le : j ≤ i) :
    level p r k y f i j = band p r (y j).1 + 2*k*(i-j:ℕ) + f j := by
  rw [level,height,Nat.cast_sub le,band,band,twiceInfo,twiceInfo]
  have a := D0.Far.normalized h (y j).1 (y i).1
  unfold potential at *
  linarith

theorem paid_band (h : Scale p r k) (le : j ≤ i) :
    Rounded (2*k) (level p r k y f i j) (postedBill y f i j) := by
  intro ε pos
  filter_upwards [shifted_band h (y j).1 (i-j) ε pos] with n pos
  rw [row_level h le,postedBill,Nat.cast_add]
  constructor <;> linarith [pos.1,pos.2]

theorem earlier_cheaper (h : Scale p r k) (le : j ≤ i) (lt : t ≤ i)
    (less : height p r k y f j < height p r k y f t) :
    ∀ᶠ n in atTop, postedBill y f i j n ≤ postedBill y f i t n := by
  have sep : level p r k y f i j - level p r k y f i t <
      2*k*(0:ℕ)-2*k*(0:ℕ)+(0:ℤ) := by
    unfold level
    push_cast
    linarith
  filter_upwards [ordered (paid_band h le) (paid_band h lt) (a:=0) (b:=0) (m:=0) sep] with n ok
  simp only [Nat.add_zero,Int.cast_zero,sub_nonpos] at ok
  exact_mod_cast ok

theorem winner (h : Scale p r k) (fund : Funded y f) (le : t ≤ i)
    (best : height p r k y f t = highMark p r k y f i) :
    ∀ᶠ n in atTop, f i + (account fund).quote i n () = postedBill y f i t n := by
  have each : ∀ j : Fin (i+1), ∀ᶠ n in atTop, postedBill y f i j n ≤ postedBill y f i t n := by
    intro j
    have short : j.val ≤ i := Nat.le_of_lt_succ j.isLt
    by_cases same : j.val = t
    · exact Eventually.of_forall (fun _ => by rw [same])
    exact earlier_cheaper h short le (only_one_high h fund best short same)
  filter_upwards [eventually_all.mpr each] with n all
  obtain ⟨j,lj,hit⟩ := inherited_charge fund i n
  exact le_antisymm (hit.le.trans (all ⟨j,Nat.lt_succ_of_le lj⟩)) (inherited_bound fund le n)

theorem quote_band (h : Scale p r k) (fund : Funded y f) (i : ℕ) :
    Rounded (2*k) (band p r (y i).1 + carryDue p r k y f i)
      (fun n => (account fund).quote i n ()) := by
  obtain ⟨t,le,hit⟩ := highMark_hit (p:=p) (r:=r) (k:=k) (y:=y) (f:=f) i
  intro ε pos
  filter_upwards [winner h fund le hit,paid_band (y:=y) (f:=f) h le ε pos] with n bill lo
  dsimp only [level] at lo
  rw [hit,← bill,Nat.cast_add] at lo
  unfold carryDue height
  constructor <;> linarith [lo.1,lo.2]

#print axioms D0.Origin.Path.row_level
#print axioms D0.Origin.Path.paid_band
#print axioms D0.Origin.Path.earlier_cheaper
#print axioms D0.Origin.Path.winner
#print axioms D0.Origin.Path.quote_band
end D0.Origin.Path
