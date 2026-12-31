import PathCoverage
import PathOneTick

/-!
A word can be realized with all the balances on an arbitrarily
large finite window within one tick. Neither the positions of the
word nor those of the quiet windows are assumed independent.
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

open D0.Meter
variable {y : ℕ → Vertex} {f g : ℕ → ℕ}
open D0.Foundation.M1ClassAdmissibility
variable {b₀ a₀ : Run device Unit} {H U : ℕ → ℕ}
variable {S : Type} {σ : ℕ → S} {a l t₀ : ℕ}

def quiet (x : Run D Ω) (v : Ω) (i n : ℕ) :=
  ∀ m ≤ n, balance x v (i+m) i ≤ 1

theorem inside_quiet (ok : quiet x v i n) (fit : j+l ≤ n) :
    quiet x v (i+j) l := by
  intro m le
  rw [Nat.add_assoc]
  exact (decreasing x v _ (Nat.le_add_right i j)).trans (ok _ (by omega))

theorem smaller_quiet (ok : quiet x v i n) (le : l ≤ n) : quiet x v i l :=
  fun _ fit => ok _ (fit.trans le)

variable (h : Scale p r k) (V : VerificationContract P) (ready : supplies emit)
  (old : SingleBill.retest x) (rec : Record F) (live : tests x v P emit work F c)
include h V ready old rec live

theorem smooth_copy (word : Item q) (d : ℕ) :
    ∃ i, item F q i = word ∧ quiet x v i d := by
  obtain ⟨s,u⟩ := word
  by_contra missing
  obtain ⟨α,pos,many⟩ := frequent_word h V ready old live rec u
  have few := (failures h old V ready live d).eventually (gt_mem_nhds pos)
  obtain ⟨n,enough,small,late⟩ := (many.and (few.and (eventually_gt_atTop (0:ℕ)))).exists
  apply ((div_lt_iff₀ (Nat.cast_pos.mpr late : 0 < (n:ℝ))).mp small).not_ge
  apply le_trans enough
  unfold tallyIf
  refine Finset.sum_le_sum fun i _ => ?_
  unfold occurs
  split
  · rename_i hit
    have bad : ¬ quiet x v i d := fun ok => missing ⟨i,hit,ok⟩
    unfold quiet at bad
    push Not at bad
    rw [if_pos bad]
  split <;> norm_num

theorem later_copy (word : Item q) (M d : ℕ) :
    ∃ i ≥ M, item F q i = word ∧ quiet x v i d := by
  obtain ⟨s,u⟩ := word
  obtain ⟨a,back⟩ := D0.Bias.available M s s
  let b : Orders q (arriving (M+2) s a) := back.symm ▸ u
  obtain ⟨i,hit,good⟩ := smooth_copy h V ready old rec live
    (q:=q+(M+2)) ⟨s,appendTail q (M+2) s a b⟩ (M+2+d)
  have eq : (⟨arriving (M+2) s a,b⟩ : Item q) = ⟨s,u⟩ := recast back.symm u
  exact ⟨i+(M+2),by omega,(suffix rec i _ _ _ _ _ hit).trans eq,inside_quiet good le_rfl⟩

#print axioms D0.Origin.Path.inside_quiet
#print axioms D0.Origin.Path.smaller_quiet
#print axioms D0.Origin.Path.smooth_copy
#print axioms D0.Origin.Path.later_copy
end D0.Origin.Path
