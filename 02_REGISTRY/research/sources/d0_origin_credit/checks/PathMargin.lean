import PathPolicy

/-!
The joint ticket leaves at least one hundredth below the irrational
line at every positive length. This is a uniform estimate for all
orders, including the three different initial zones.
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


theorem hundredth (h : Scale p r k) : p ^ ((1:ℝ)/100) < (2011:ℝ)/2000 := by
  have pp : 0 < p := by linarith [h.lo]
  apply lt_of_pow_lt_pow_left₀ 100 (by norm_num)
  rw [← Real.rpow_mul_natCast pp.le]
  norm_num
  linarith [h.hi]

theorem room_left (h : Scale p r k) (z : Zone) (pos : 0 < n) :
    (D0.Shared.joint z n:ℝ)+1/100 < 2*k*n := by
  by_cases small : n=1
  · subst n
    have low : D0.Shared.joint z 1 ≤ 12 := D0.Shared.short (by decide) (by decide) (z,z)
    have low' : (D0.Shared.joint z 1:ℝ) ≤ 12 := by exact_mod_cast low
    push_cast
    linarith [(D0.Far.bounds h).1]
  have coeff := D0.Shared.upper_count h z n (by omega)
  have rp : 0 < r := by linarith [h.left]
  have sq := pow_le_pow_left₀ (by positivity) coeff 2
  let a := D0.Shared.joint z n
  have gap : (Nat.fib (a+2):ℝ) < (entries n z:ℝ)*(entries n z:ℝ) := by
    exact_mod_cast D0.Shared.shortage pos (z,z)
  have cost := (fib_est h a (le_trans (by decide : 5 ≤ 12)
    (D0.Shared.twelve pos (z,z)))).1
  have p1 : 1 < p := by linarith [h.lo]
  have pp : 0 < p := by linarith
  by_contra! high
  have upper := Real.rpow_le_rpow_of_exponent_le p1.le high
  rw [mul_assoc (2:ℝ),mul_comm (2:ℝ),Real.rpow_mul pp.le,Real.rpow_two,Real.rpow_mul pp.le,
    h.rate,Real.rpow_natCast,Real.rpow_add pp,Real.rpow_natCast] at upper
  change (r ^ n)^2 ≤ p^a * _ at upper
  have extra := mul_lt_mul_of_pos_left (hundredth h) (pow_pos pp a)
  linarith [sq_nonneg (r^n)]

#print axioms D0.Origin.Path.hundredth
#print axioms D0.Origin.Path.room_left
end D0.Origin.Path
