import TailEnvelope

/-!
In this three-zone application every source has two destinations
whose twice-credits differ by strictly less than a tick and are not equal.
A common shift of all positive penalties cannot hide in the normalization.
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

open D0.Bias.EdgeBill

theorem split_names (s : Zone) :
    ∃ e t : Orders 1 s, size (arriving 1 s e) < size (arriving 1 s t) := by
  cases s <;> refine ⟨Sum.inl (0,()),Sum.inr (0,()),?_⟩ <;> norm_num [arriving,size]

theorem tariff_spacing (h : Scale p r k) (small : size s < size u) :
    1/5 < 2*potential p r s u ∧ 2*potential p r s u < 4/5 := by
  have head (v : Zone) : 0 < r + size v := by cases v <;> unfold size <;> linarith [h.left]
  have pp : 0 < p := by linarith [h.lo]
  have hp : 1 < p := by linarith [h.lo]
  let x := (r+size u)/(r+size s)
  have id : 2*potential p r s u = Real.logb p (x^2) := by
    unfold potential x
    rw [Real.logb_div one_ne_zero (head s).ne',Real.logb_div one_ne_zero (head u).ne',
      Real.logb_pow,Real.logb_div (head u).ne' (head s).ne']
    push_cast
    ring
  have lo : 21/20 < x := by
    apply (lt_div_iff₀ (head s)).mpr
    cases s <;> cases u <;> unfold size at * <;> linarith [h.right]
  have hi : x < 6/5 := by
    apply (div_lt_iff₀ (head s)).mpr
    cases s <;> cases u <;> unfold size <;> linarith [h.left]
  have one : p < x^10 := by
    have test : (1.6181:ℝ) < (21/20)^10 := by norm_num
    exact (h.hi.trans test).trans_le (pow_le_pow_left₀ (by norm_num) lo.le _)
  have two : x^10 < p^4 := by
    have test : (6/5:ℝ)^10 < (1.618:ℝ)^4 := by norm_num
    exact (pow_le_pow_left₀ (by linarith : 0 ≤ x) hi.le _).trans_lt
      (test.trans_le (pow_le_pow_left₀ (by norm_num) h.lo.le _))
  have right : Real.logb p p = 1 := by
    simpa only [Real.rpow_one] using (Real.logb_rpow (x:=1) pp hp.ne')
  have lower := Real.logb_lt_logb hp pp one
  have upper := Real.logb_lt_logb hp (pp.trans one) two
  rw [id,Real.logb_pow]
  rw [right,Real.logb_pow] at lower
  rw [Real.logb_pow,Real.logb_pow,right] at upper
  push_cast at lower upper ⊢
  constructor <;> linarith

theorem less_than_tick (h : Scale p r k) (small : size s < size u) :
    0 < 2*potential p r s u ∧ 2*potential p r s u < 1 := by
  obtain ⟨low,high⟩ := tariff_spacing h small
  constructor <;> linarith

theorem tariff_gap (h : Scale p r k) (s : Zone) :
    ∃ e t : Orders 1 s,
      0 < 2*stepPrice p r k s t - 2*stepPrice p r k s e ∧
      2*stepPrice p r k s t - 2*stepPrice p r k s e < 1 := by
  obtain ⟨e,t,lt⟩ := split_names s
  refine ⟨e,t,?_⟩
  have small := less_than_tick h lt
  unfold stepPrice potential
  unfold potential at small
  constructor <;> linarith [small.1,small.2]

theorem no_common_shift (h : Scale p r k) (s : Zone) (v : ℝ) :
    ¬ ∀ e : Orders 1 s, ∃ a : ℕ, (a:ℝ) = 2*stepPrice p r k s e + v := by
  intro all
  obtain ⟨e,t,lo,hi⟩ := tariff_gap h s
  obtain ⟨a,x⟩ := all e
  obtain ⟨b,y⟩ := all t
  have above : (a:ℝ) < b := by linarith
  have below : (b:ℝ) < a+1 := by linarith
  have more : a < b := by exact_mod_cast above
  have less : b < a+1 := by exact_mod_cast below
  omega

#print axioms D0.Origin.Path.split_names
#print axioms D0.Origin.Path.tariff_spacing
#print axioms D0.Origin.Path.less_than_tick
#print axioms D0.Origin.Path.tariff_gap
#print axioms D0.Origin.Path.no_common_shift
end D0.Origin.Path
