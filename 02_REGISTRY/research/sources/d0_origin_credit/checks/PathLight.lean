import PathSeries
import PathFrequency

/-!
Count a bundle by its ordinary word, directly on one observed path.
A one-sided bound for each fixed word is enough for the converse.
No independence along an arithmetic progression is assumed.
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


def diffuse (F : ∀ d : ℕ, D0.Bias.Stream d ℕ) (r : ℝ) :=
  ∀ {q : ℕ} {z : Zone} (a : Orders q z),
    ∀ᶠ n : ℕ in atTop, (∑ i ∈ Finset.range n, occurs F z a i)*r^q ≤ 3*n

theorem diffuse_of_law (h : Scale p r k)
    (stats : ∀ {q z} (a : Orders q z),
      Tendsto (empirical F z a) atTop (𝓝 (D0.Bias.weight r q z a * share r z))) :
    diffuse F r := by
  intro q z a
  have small : share r z ≤ 1 := by
    rw [share,div_le_iff₀ (normal_pos h),one_mul,normMass]
    cases z <;> linarith [raw_pos h .a,raw_pos h .b,raw_pos h .c]
  have rp : 0 < r := by linarith [h.left]
  have bound : D0.Bias.weight r q z a * share r z * r^q < 3 := by
    apply lt_of_le_of_lt (mul_le_mul_of_nonneg_right
      (mul_le_of_le_one_right (weight_pos h q z a).le small) (pow_pos rp q).le)
    unfold D0.Bias.weight
    have ap := amp_pos h z
    field_simp
    linarith [amp_close h (arriving q z a) z]
  have late := ((stats a).mul_const (r^q)).eventually (gt_mem_nhds bound)
  filter_upwards [late,eventually_gt_atTop (0:ℕ)] with n hi hn
  unfold empirical at hi
  rw [div_mul_eq_mul_div] at hi
  exact ((div_lt_iff₀ (by positivity : 0 < (n:ℝ))).mp hi).le

theorem spread (h : Scale p r k) (V : VerificationContract P) (ready : supplies emit)
    (old : SingleBill.retest x) (rec : Record F) (live : tests x v P emit work F c) :
    diffuse F r := diffuse_of_law h (fun a => entire h V ready old rec live a)

def tallyIf (a : ℕ → Prop) (n : ℕ) :=
  ∑ i ∈ Finset.range n, if a i then (1:ℝ) else 0

theorem tally_pos (a : ℕ → Prop) (n : ℕ) : 0 ≤ tallyIf a n :=
  Finset.sum_nonneg fun i _ => by split <;> norm_num

theorem tally_le {a b : ℕ → Prop} (incl : ∀ i, a i → b i) (n : ℕ) :
    tallyIf a n ≤ tallyIf b n := by
  apply Finset.sum_le_sum
  intro i _
  by_cases yes : a i
  · rw [if_pos yes,if_pos (incl i yes)]
  rw [if_neg yes]
  split <;> norm_num

theorem frame_bound (h : Scale p r k) (rec : Record F) (jump : ∀ i, (F d).jump i = i+d)
    (light : diffuse F r) (m : ℕ) (b : Bundle d d m) :
    ∀ᶠ n : ℕ in atTop, tallyIf (fun i => frameAt (F d) m i = b) n *
      (r^(d*steps d))^m ≤ 6*n := by
  by_cases existsOne : ∃ i, frameAt (F d) m i = b
  · obtain ⟨j,hit⟩ := existsOne
    let Q := Calendar.width d*m
    let t := Calendar.width d*2
    let a := item F Q (j+t)
    have incl (i) (eq : frameAt (F d) m i = b) :
        item F Q (i+t) = ⟨a.1,a.2⟩ := same_frame rec jump (eq.trans hit.symm)
    have rp : 0 < r := by linarith [h.left]
    filter_upwards [(tendsto_add_atTop_nat t).eventually (light a.2),eventually_ge_atTop t]
      with n later high
    rw [← pow_mul]
    have upper : tallyIf (fun i => item F Q (i+t) = ⟨a.1,a.2⟩) n ≤
        ∑ i ∈ Finset.range (n+t), occurs F a.1 a.2 i := by
      rw [Nat.add_comm n,Finset.sum_range_add]
      refine le_add_of_nonneg_of_le (Finset.sum_nonneg (fun i _ => (possible _ _ _).1)) ?_
      apply le_of_eq
      refine Finset.sum_congr rfl fun i _ => ?_
      rw [Nat.add_comm t,occurs]
      dsimp only
      split <;> simp_all only
    have take := mul_le_mul_of_nonneg_right ((tally_le incl n).trans upper) (pow_pos rp Q).le
    have cap : (t:ℝ) ≤ n := by exact_mod_cast high
    refine take.trans (later.trans ?_)
    rw [Nat.cast_add]
    linarith
  push Not at existsOne
  exact Eventually.of_forall fun n => by simp [tallyIf,existsOne]

#print axioms D0.Origin.Path.diffuse_of_law
#print axioms D0.Origin.Path.spread
#print axioms D0.Origin.Path.tally_pos
#print axioms D0.Origin.Path.tally_le
#print axioms D0.Origin.Path.frame_bound
end D0.Origin.Path
