import PathChunks
import PathExpense

/-!
A fixed dictionary pair is guaranteed to separate fresh from stale
inputs in sublinear delay. Both the cut and the bound are priced on
the original path. All finite overheads at this scale are allowed.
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


variable (h : Scale p r k) (old : SingleBill.retest x) (speed : pace x v k)
  (rec : Record F) (light : diffuse F r) (hd : 0 < d) (jump : ∀ i, (F d).jump i = i+d)
  (fit : Calendar.fitsAt N w d) (work : Expenses ℕ)
  (left : ∀ z, Knows (t z)) (right : ∀ z, Knows (u z))
include h old speed rec light hd jump fit left right

theorem separate_long (M : ℕ) :
    ∃ q : ℕ, 0 < q ∧ ∀ᶠ n : ℕ in atTop, ∀ i ≤ M*Calendar.width d*(q*n),
      shortage work ((F d).send d) (cuts x v) N w t u i (q*n) := by
  let K := Calendar.width d
  let T := threshold k d
  have kp : 0 < K := Calendar.width_pos hd
  have tp : 0 < T := by unfold T threshold; have := D0.Bias.strict h; positivity
  obtain ⟨m,mp,best⟩ := select_width h (T*((M:ℝ)+1)*K)
  let q := 2*m
  have qp : 0 < q := by unfold q; positivity
  obtain ⟨L,counts⟩ := eventually_atTop.mp (strings h rec jump light left right m mp)
  obtain ⟨H,bills⟩ := eventually_atTop.mp (available_cap h old speed hd fit work M)
  refine ⟨q,qp,?_⟩
  filter_upwards [eventually_ge_atTop L,eventually_ge_atTop H,eventually_gt_atTop (0:ℕ)] with n l a pn
  intro i early
  let S := (M+1)*K*(q*n)
  have whole : i+K*q*n ≤ S := by
    unfold S
    rw [Nat.succ_mul,Nat.add_mul,Nat.mul_assoc K]
    exact Nat.add_le_add_right early _
  have high : n ≤ q*n := Nat.le_mul_of_pos_left n qp
  have long : L ≤ S := (l.trans high).trans (Nat.le_mul_of_pos_left _ (by positivity))
  have few : T*tallyIf (cheap k (F d) t u q) S < (n:ℝ)/2 := by
    apply lt_of_le_of_lt (mul_le_mul_of_nonneg_left (counts S long) tp.le)
    have times := mul_lt_mul_of_pos_right best (Nat.cast_pos.mpr pn : 0 < (n:ℝ))
    change _*(fractionBound p m * (((M+1)*K*(q*n):ℕ):ℝ)) < _
    unfold q
    push_cast at times ⊢
    linarith
  have overpaid := from_counts h hd jump t u qp whole few
  have limit := bills _ (a.trans high) _ early
  have nz := Nat.mul_pos qp pn
  refine ⟨q*n-1,by omega,?_⟩
  rw [Nat.sub_add_cancel nz]
  exact limit.trans_lt overpaid

theorem early_enough (M : ℕ) (mp : 0 < M) :
    ∃ b : ℕ, ∃ L : ℕ → ℕ, ∀ i,
      M*Calendar.width d*L i ≤ b+i ∧
      shortage work ((F d).send d) (cuts x v) N w t u i (L i) := by
  obtain ⟨q,qp,yes⟩ := separate_long h old speed rec light hd jump fit work left right M
  obtain ⟨a,late⟩ := eventually_atTop.mp yes
  let H := M*Calendar.width d*q
  have pos : 0 < H := by unfold H; have := Calendar.width_pos hd; positivity
  let n i := (a+1)+i/H
  refine ⟨H*(a+1),fun i => q*n i,fun i => ⟨?_,late (n i) ((Nat.le_succ _).trans (Nat.le_add_right _ _)) i ?_⟩⟩
  · change _*(q*n i) ≤ _
    rw [← Nat.mul_assoc]
    exact (Nat.mul_add H (a+1) (i/H)).le.trans (Nat.add_le_add_left (Nat.mul_div_le i H) _)
  rw [← Nat.mul_assoc]
  apply (Nat.lt_mul_div_succ i pos).le.trans
  exact Nat.mul_le_mul_left H (by
    rw [Nat.add_comm (i/H)]
    exact Nat.add_le_add_right (Nat.le_add_left _ _) _)

#print axioms D0.Origin.Path.separate_long
#print axioms D0.Origin.Path.early_enough
end D0.Origin.Path
