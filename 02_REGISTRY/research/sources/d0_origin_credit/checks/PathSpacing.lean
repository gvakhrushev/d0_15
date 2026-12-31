import PathGap

/-!
Choose a spacing whose shared order price is within 19/20 of the
linear law simultaneously for ALL initial zones. No selected state,
phase of the actual cash register or rival is used in this choice.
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

/-- To get a positive time from a group difference, use 12 times the
opposite difference in the negative case. -/
theorem period {β : ℝ} (irr : Irrational β) (L : ℕ) :
    ∃ n : ℕ, L < n ∧ ∃ m : ℤ, 9/10 < β*n+m ∧ β*n+m < 19/20 := by
  let p := L+1
  have hp : 0 < p := Nat.succ_pos _
  have step : Irrational ((p:ℝ)*β) := irr.natCast_mul hp.ne'
  obtain ⟨a,b,z,lo,hi⟩ := at_distance step (by norm_num : (922:ℝ)/1000 < 924/1000)
  rcases lt_trichotomy a b with less|same|more
  · refine ⟨p*(b-a),Nat.lt_of_lt_of_le (show L < p by omega)
      (Nat.le_mul_of_pos_right _ (by omega)),z,?_⟩
    rw [Nat.cast_mul,Nat.cast_sub less.le]
    constructor <;> linarith
  · subst b
    have pl : (0:ℝ) < z := by linarith
    have pu : (z:ℝ) < 1 := by linarith
    have l : 0 < z := by exact_mod_cast pl
    have u : z < 1 := by exact_mod_cast pu
    omega
  · refine ⟨p*(12*(a-b)),Nat.lt_of_lt_of_le (show L < p by omega)
      (Nat.le_mul_of_pos_right _ (by omega)),12*(1-z),?_⟩
    rw [Nat.cast_mul,Nat.cast_mul,Nat.cast_sub more.le]
    push_cast
    constructor <;> linarith

theorem fib_room (h : Scale p r k) :
    (200:ℝ)/81 < p ^ ((19:ℝ)/10) := by
  have pp : 0 < p := by linarith [h.lo]
  apply lt_of_pow_lt_pow_left₀ 10 (by positivity)
  rw [← Real.rpow_mul_natCast pp.le]
  norm_num
  apply lt_of_lt_of_le _ (pow_le_pow_left₀ (by norm_num : (0:ℝ) ≤ 1.618) h.lo.le 19)
  norm_num

theorem margin (h : Scale p r k) (hn : 0 < n) (t : D0.Shared.Cell) :
    2*k*n < (D0.Shared.fee t n:ℝ) + 19/10 := by
  have rp : 0 < r := by linarith [h.left]
  have pp : 1 < p := by linarith [h.lo]
  have pos : 0 < p := by linarith
  have large := mul_le_mul (counts_est h n t.1).1 (counts_est h n t.2).1
    (by positivity) (by positivity)
  have cap : (entries n t.1:ℝ)*entries n t.2 ≤ Nat.fib (D0.Shared.fee t n+3) := by
    exact_mod_cast D0.Shared.covers t n
  have low := D0.Shared.twelve hn t
  have ceiling := (fib_est h (D0.Shared.fee t n) (by omega)).2
  by_contra! bad
  have exp := Real.rpow_le_rpow_of_exponent_le pp.le bad
  rw [Real.rpow_add pos,mul_assoc (2:ℝ),mul_comm (2:ℝ),Real.rpow_mul pos.le,Real.rpow_two,
    Real.rpow_mul pos.le,h.rate,Real.rpow_natCast,Real.rpow_natCast] at exp
  have room := mul_lt_mul_of_pos_left (fib_room h) (pow_pos pos (D0.Shared.fee t n))
  linarith

theorem spaced_loops (h : Scale p r k) (d L : ℕ) (pos : 0 < d) :
    ∃ j : ℕ, L < j ∧ ∀ t : D0.Shared.Cell, 2*k*(d*j:ℕ)+1/20 < (D0.Shared.fee t (d*j):ℝ)+1 := by
  have irr : Irrational (2*k) := by
    simpa using (irrational h).natCast_mul (m:=2) (by decide)
  obtain ⟨j,big,m,lo,hi⟩ := period (irr.mul_natCast pos.ne') L
  refine ⟨j,big,fun t => ?_⟩
  let n := d*j
  have near := margin h (n:=n) (Nat.mul_pos pos (Nat.zero_lt_of_lt big)) t
  have eq : 2*k*n=2*k*d*j := by rw [show n=d*j by rfl,Nat.cast_mul,mul_assoc (2*k)]
  rw [← eq] at lo hi
  change 2*k*n+1/20 < (D0.Shared.fee t n:ℝ)+1
  have no : (-1:ℝ) < (D0.Shared.fee t n:ℝ)+m := by linarith
  have nat : (-1:ℤ) < (D0.Shared.fee t n:ℤ)+m := by exact_mod_cast no
  have ok : (0:ℝ) ≤ (D0.Shared.fee t n:ℝ)+m := by
    exact_mod_cast (show (0:ℤ) ≤ (D0.Shared.fee t n:ℤ)+m by omega)
  linarith

theorem spacing (h : Scale p r k) (L : ℕ) :
    ∃ n : ℕ, L < n ∧ ∀ t : D0.Shared.Cell, 2*k*n+1/20 < (D0.Shared.fee t n:ℝ)+1 := by
  simpa only [one_mul] using spaced_loops h 1 L (by decide)

#print axioms D0.Origin.Path.period
#print axioms D0.Origin.Path.fib_room
#print axioms D0.Origin.Path.margin
#print axioms D0.Origin.Path.spaced_loops
#print axioms D0.Origin.Path.spacing
end D0.Origin.Path
