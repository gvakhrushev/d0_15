import PathLight
import SerialTail

/-!
Apply the tagged Kraft bound to frequencies, not to a random path.
For any one fixed pair of dictionaries, a long cheap block has
exponentially small upper frequency among ALL starting positions.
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


theorem partition {B : Type} [Fintype B] (E : ℕ → Prop) (a : ℕ → B) (n : ℕ) :
    tallyIf E n = ∑ w : B, tallyIf (fun i => E i ∧ a i = w) n := by
  unfold tallyIf
  rw [Finset.sum_comm]
  refine Finset.sum_congr rfl fun i _ => ?_
  by_cases hit : E i <;> simp [hit]

theorem join_events {E A B : ℕ → Prop} (cover : ∀ i, E i → A i ∨ B i) (n : ℕ) :
    tallyIf E n ≤ tallyIf A n + tallyIf B n := by
  unfold tallyIf
  rw [← Finset.sum_add_distrib]
  refine Finset.sum_le_sum fun i _ => ?_
  by_cases hit : E i
  · rcases cover i hit with yes|yes
    · rw [if_pos yes,if_pos hit]; split <;> norm_num
    · rw [if_pos yes,if_pos hit]; split <;> norm_num
  rw [if_neg hit]
  split <;> split <;> norm_num

def replayUnder (A : Stream d ℕ) (t : Dictionary d d) (m : ℕ) (bill : ℝ) (i : ℕ) :=
  (A.send d).Replay t i m (fun _ => bill)

theorem small_area (h : Scale p r k) (rec : Record F) (jump : ∀ i, (F d).jump i = i+d)
    (light : diffuse F r) (ok : ∀ z, Knows (t z)) (m : ℕ) {bill C : ℝ}
    (cap : bill ≤ k*(d*steps d:ℕ)*(m+1:ℕ)+C) :
    ∀ᶠ n : ℕ in atTop, tallyIf (replayUnder (F d) t m bill) n ≤
      6*n*p^C * (Fintype.card Zone * ((p⁻¹)^2)^(m+1)) := by
  let a := (F d).send d
  let E := replayUnder (F d) t m bill
  let link := route (F d) d
  let idAt := frameAt (F d) (m+1)
  have rp : 0 < r := by linarith [h.left]
  have pp : 0 < p := by linarith [h.lo]
  have measured := eventually_all.mpr (frame_bound h rec jump light (m+1))
  filter_upwards [measured] with n upper
  rw [partition E idAt]
  have single (w : Bundle d d (m+1)) :
      tallyIf (fun i => E i ∧ idAt i=w) n ≤
        (6*n*p^C)*(p⁻¹)^(D0.Bias.total t ok (m+1) w.1 w.2) := by
    by_cases seen : ∃ j, E j ∧ idAt j = w
    · obtain ⟨j,yes,eq⟩ := seen
      apply cost_area h (tally_pos _ _)
      · exact (mul_le_mul_of_nonneg_right (tally_le (fun i yes => yes.2) n)
          (by positivity : 0 ≤ (r^(d*steps d))^(m+1))).trans (upper w)
      rw [← eq]
      exact (a.last_cost t ok link m j (fun _ => bill) yes).trans cap
    have empty : ∀ i, ¬ (E i ∧ idAt i = w) := not_exists.mp seen
    simp only [tallyIf,if_neg (empty _),Finset.sum_const_zero]
    positivity
  refine (Finset.sum_le_sum (fun w _ => single w)).trans ?_
  rw [← Finset.mul_sum,Fintype.sum_sigma]
  apply mul_le_mul_of_nonneg_left _ (by positivity)
  have gold : p⁻¹+(p⁻¹)^2=1 := by field_simp; linarith [h.golden]
  simpa only [Finset.sum_const,Finset.card_univ,nsmul_eq_mul] using
    Finset.sum_le_sum (s:=Finset.univ) (fun s _ => few t ok (inv_pos.mpr pp) gold (m+1) s)

#print axioms D0.Origin.Path.partition
#print axioms D0.Origin.Path.join_events
#print axioms D0.Origin.Path.small_area
end D0.Origin.Path
