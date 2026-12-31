import PathMargin

/-!
Neither the named path nor the mean work selects a bill. Every
independent choice between the two integer envelopes is physically
solvent. The dates with two choices have exact density 1/100.
-/
noncomputable section
namespace D0.Origin.Path
open D0.ScenePrice D0.Stationary D0.Far D0.Bias D0.JointTest D0.Origin.Competition
open D0.Foundation.VerifiabilityNecessity D0.Foundation.EndogenousActionQuantum
open Filter
open scoped Classical Topology

variable {Ω : Type} {D : ProspectiveDynamics} {x : Run D Ω} {v : Ω}
  {p r k : ℝ} {N w d i j n K L M c b : ℕ} {P : VerificationProtocol}
  {t u : Dictionary d d} {z z' : Zone}

open D0.Meter D0.Origin.SingleBill

variable {y : ℕ → Vertex} {f g : ℕ → ℕ}


def high (k : ℝ) (n : ℕ) := ⌊2*k*n⌋₊
def low (k : ℝ) (n : ℕ) := ⌊2*k*n-1/100⌋₊

theorem options (k : ℝ) (n : ℕ) : low k n ≤ high k n ∧ high k n ≤ low k n+1 := by
  refine ⟨Nat.floor_mono (by linarith : 2*k*n-1/100 ≤ 2*k*n),?_⟩
  by_cases nonneg : 0 ≤ 2*k*n
  · have a := Nat.floor_le nonneg
    have b := Nat.lt_floor_add_one (2*k*n-1/100)
    have closer : (high k n:ℝ) < low k n+2 := by unfold high low; linarith
    have : high k n < low k n+2 := by exact_mod_cast closer
    omega
  simp [high,Nat.floor_eq_zero.mpr (by linarith : 2*k*n < 1)]

def within_band (k : ℝ) (f : ℕ → ℕ) :=
  ∀ n, low k n ≤ f n ∧ f n ≤ high k n

theorem any_choice (h : Scale p r k) (edge : ∀ i, (y i).1 ≠ (y (i+1)).1)
    (choice : within_band k f) : Funded y f := by
  have kp : 0 < k := by linarith [(D0.Far.bounds h).1]
  refine ⟨edge,Nat.eq_zero_of_le_zero ((choice 0).2.trans (by simp [high])),?_⟩
  intro j i le
  rcases le.eq_or_lt with eq|lt
  · simp [eq]
  have room := room_left h (y i).1 (show 0 < j-i by omega)
  rw [Nat.cast_sub lt.le] at room
  have ceil : (f i:ℝ) ≤ 2*k*i := (Nat.cast_le.mpr (choice i).2).trans (Nat.floor_le (by positivity))
  change f i + D0.Shared.joint (y i).1 (j-i) ≤ _
  apply le_trans _ (choice j).1
  apply Nat.le_floor
  rw [Nat.cast_add]
  linarith

theorem both_bounds (h : Scale p r k) :
    Rounded (2*k) (-1) (high k) ∧ Rounded (2*k) (-1-1/100) (low k) := by
  have aux : ∀ᶠ n : ℕ in atTop, 1/100 ≤ 2*k*n := by
    filter_upwards [eventually_ge_atTop (1:ℕ)] with n hn
    have more : (1:ℝ) ≤ n := by exact_mod_cast hn
    nlinarith [(D0.Far.bounds h).1]
  constructor
  · intro ε pos
    filter_upwards [aux] with n ok
    unfold high
    constructor <;> linarith [Nat.floor_le (by linarith : 0 ≤ 2*k*n),Nat.lt_floor_add_one (2*k*n)]
  · intro ε pos
    filter_upwards [aux] with n ok
    unfold low
    constructor <;> linarith [Nat.floor_le (by linarith : 0 ≤ 2*k*n-1/100),
      Nat.lt_floor_add_one (2*k*n-1/100)]

def loose (k : ℝ) (n : ℕ) : ℝ := if low k n < high k n then 1 else 0

theorem fraction (h : Scale p r k) : Tendsto (mean (loose k)) atTop (𝓝 (1/100)) := by
  have irr : Irrational (2*k) := by
    simpa using (irrational h).natCast_mul (m:=2) (by decide)
  have eq : loose k = diff (high k) (low k) := by
    funext n
    have bound := options k n
    rw [loose,diff]
    split
    · rw [show high k n=low k n+1 by omega,Nat.cast_add,Nat.cast_one]
      ring
    · rw [show high k n=low k n by omega,sub_self]
  rw [eq]
  have limit := difference irr (both_bounds h).1 (both_bounds h).2
  norm_num at limit
  exact limit

#print axioms D0.Origin.Path.options
#print axioms D0.Origin.Path.any_choice
#print axioms D0.Origin.Path.both_bounds
#print axioms D0.Origin.Path.fraction
end D0.Origin.Path
