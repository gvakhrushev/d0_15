import PathKraft

/-!
For a block of 2m pairs below the chosen charge, one of the two
dictionaries is affordable at half the cap. It may be a different
dictionary at each observed start.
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

open Serial
variable {R : Type} {emit : R → List Bool} {A : Stream d ℕ} {work : Expenses ℕ}

variable {F : ∀ d : ℕ, D0.Bias.Stream d ℕ} {s : Zone} {g q : ℕ}


def threshold (k : ℝ) (d : ℕ) := 2*k*Calendar.width d+3

def cheap (k : ℝ) (A : Stream d ℕ) (t u : Dictionary d d) (q i : ℕ) :=
  (sumAt (A.send d) t u i q:ℝ) ≤ threshold k d*q

def fractionBound (p : ℝ) (m : ℕ) := 12*(Fintype.card Zone:ℝ)*(p⁻¹)^m

theorem strings (h : Scale p r k) (rec : Record F) (jump : ∀ i, (F d).jump i = i+d)
    (light : diffuse F r) (left : ∀ z, Knows (t z)) (right : ∀ z, Knows (u z)) (m : ℕ)
    (pos : 0 < m) :
    ∀ᶠ n : ℕ in atTop, tallyIf (cheap k (F d) t u (2*m)) n ≤ fractionBound p m*n := by
  let q := 2*m-1
  have eq : q+1 = 2*m := by unfold q; omega
  let B := threshold k d*((2*m:ℕ):ℝ)
  let price := B/2
  have cap : price ≤ k*(d*steps d:ℕ)*(q+1:ℕ)+((3*m:ℕ):ℝ) := by
    rw [eq]
    unfold price B threshold Calendar.width
    push_cast
    exact le_of_eq (by ring)
  have cover (i) (yes : cheap k (F d) t u (2*m) i) :
      replayUnder (F d) t q price i ∨ replayUnder (F d) u q price i := by
    apply Serial.either (a:=(F d).send d) left right i q (price:=B)
    rw [eq]
    exact yes
  filter_upwards [small_area h rec jump light left q cap,small_area h rec jump light right q cap]
    with n a b
  refine (join_events cover n).trans ((add_le_add a b).trans ?_)
  have pp : 0 < p := by linarith [h.lo]
  rw [eq,Real.rpow_natCast]
  unfold fractionBound
  have cancel : p^(3*m)*((p⁻¹)^2)^(2*m)=(p⁻¹)^m := by
    rw [← pow_mul,show 2*(2*m)=3*m+m by omega,pow_add,inv_pow p (3*m)]
    rw [← mul_assoc,mul_inv_cancel₀ (pow_pos pp _).ne',one_mul]
  apply le_of_eq
  rw [← cancel]
  ring

theorem select_width (h : Scale p r k) (C : ℝ) :
    ∃ m : ℕ, 0 < m ∧ C*(2*m:ℕ)*fractionBound p m < 1/2 := by
  have pp : 1 < p := by linarith [h.lo]
  have lim := (tendsto_self_mul_const_pow_of_lt_one
    (inv_nonneg.mpr (by linarith : 0 ≤ p)) (inv_lt_one_of_one_lt₀ pp)).const_mul
      (24*C*Fintype.card Zone)
  rw [mul_zero] at lim
  obtain ⟨m,small,more⟩ := ((lim.eventually (gt_mem_nhds (by norm_num : (0:ℝ)<1/2))).and
    (eventually_gt_atTop (0:ℕ))).exists
  refine ⟨m,more,?_⟩
  unfold fractionBound
  push_cast
  linarith

#print axioms D0.Origin.Path.strings
#print axioms D0.Origin.Path.select_width
end D0.Origin.Path
