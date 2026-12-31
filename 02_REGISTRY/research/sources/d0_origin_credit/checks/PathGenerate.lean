import PathSee
import PathConverse

/-!
Nonvacuity of the empirical hypothesis. An explicit growing word
on the same graph meets it from every starting zone. Only the
finite counting weights of the graph enter this construction.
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

open D0.Origin.Sequence
variable {q : ℕ} {plans : ℕ → Plan s} {a : ∀ n : ℕ, Orders n s}

variable (s : Zone) (h : Scale p r k)
include h

theorem seen_cap (b : Orders q z) {ε : ℝ} (pos : 0 < ε) :
    ∀ᶠ n : ℕ in atTop, seen s z b n (build (roster s) h n) ≤
      (D0.Bias.weight r q z b+ε)*n := by
  induction q generalizing ε with
  | zero =>
    have same : D0.Bias.weight r 0 z b = 1 := by
      rw [D0.Bias.weight,arriving,pow_zero,one_mul,div_self (amp_pos h z).ne']
    apply Eventually.of_forall
    intro n
    rw [same,add_mul,one_mul]
    exact (zero_cap _ _ _ _).trans (le_add_of_nonneg_right (by positivity))
  | succ q ih =>
    obtain ⟨x,e,rfl⟩ := SameRun.detach _ _ b
    let w := D0.Bias.weight r 1 (arriving q z x) e
    have wp : 0 < w := weight_pos h 1 _ _
    have coef : w*(ε/(2*w)) = ε/2 := by field_simp
    filter_upwards [ih x (show 0 < ε/(2*w) by positivity),
      suffix_counts s h x e (half_pos pos)] with n earlier step
    rw [ratio_step h x e]
    refine step.trans ?_
    change w * _ + _ ≤ (w * _ + ε)*_
    apply le_trans (add_le_add_left (mul_le_mul_of_nonneg_left earlier wp.le) _)
    linarith only [congrArg (fun x : ℝ => x*n) coef]

def made (s : Zone) (h : Scale p r k) := written (built (roster s) h)

theorem generated :
    Record (made s h) ∧ (∀ d i, (made s h d).jump i = i+d) ∧
    aligned (made s h) ∧ diffuse (made s h) r := by
  refine ⟨coherent _,read_all _,fun m => ⟨m+1,by omega,read_all _ _⟩,?_⟩
  intro q z b
  have rp : 0 < r := by linarith [h.left]
  have bound : D0.Bias.weight r q z b * r^q ≤ 2 := by
    have az := amp_pos h z
    unfold D0.Bias.weight
    field_simp
    linarith [amp_close h (arriving q z b) z]
  have plus : (1/(2*r^q))*r^q = (1/2:ℝ) := by field_simp
  obtain ⟨m,early⟩ := eventually_atTop.1
    (seen_cap s h b (show 0 < 1/(2*r^q) by positivity))
  filter_upwards [eventually_ge_atTop m,eventually_ge_atTop (5*q)] with n large room
  rw [made,written_count]
  have nle : 5*(q:ℝ) ≤ n := by exact_mod_cast room
  refine (mul_le_mul_of_nonneg_right (early (n+q) (by omega)) (pow_pos rp q).le).trans ?_
  rw [Nat.cast_add,mul_right_comm,add_mul,plus]
  linarith only [nle,mul_le_mul_of_nonneg_right bound
    (show 0 ≤ (n:ℝ)+q by positivity)]

#print axioms D0.Origin.Path.seen_cap
#print axioms D0.Origin.Path.generated
end D0.Origin.Path
