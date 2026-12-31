import PathRare

/-!
The actual old order has a minimizing execution in every finite context.
One-sided finite evidence of an available discount forces optimality at
the original occurrence too. No assumption on the rival's future.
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


theorem exact_of_none (none : ¬ cheaper x v i d) :
    x.priceAt v i d = (x.quote i d v:ℝ) := by
  apply le_antisymm _ (x.covers v i d)
  by_contra! low
  exact none ⟨_,quoted x v i d,low⟩

theorem suffix_optimal (eq : x.priceAt v i d = (x.quote i d v:ℝ)) (j : ℕ) :
    x.HasRun v (i+j) (d-j) := by
  have paid := decreasing x v (i+d) (Nat.le_add_right i j)
  rw [balance,balance,Nat.add_sub_cancel_left,Nat.add_sub_add_left] at paid
  have tight : x.priceAt v (i+j) (d-j) = (x.quote (i+j) (d-j) v:ℝ) := by
    linarith [x.covers v (i+j) (d-j)]
  exact ⟨x.actual tight,rfl,rfl,rfl⟩

variable (h : Scale p r k) (V : VerificationContract P) (ready : supplies emit)
  (old : SingleBill.retest x) (rec : Record F) (live : tests x v P emit work F c)
include h V ready old rec live

theorem exact_price (know : readable x v F i d) :
    x.priceAt v i d = (x.quote i d v:ℝ) := by
  apply exact_of_none
  intro yes
  obtain ⟨q,j,t,_,target⟩ := know yes
  exact no_word h V ready old live rec (item F q j).2 t d target

/-- The actual chosen list, original complete initial state and original
goal, with a proof of the optimal field for every admissible alternative. -/
theorem optimal (know : readable x v F i d) : x.HasRun v i d :=
  ⟨x.actual (exact_price h V ready old rec live know),rfl,rfl,rfl⟩

/-- Even in the absence of a readable discount, a finite experiment
can be repeated arbitrarily late with exact optimality of the entire
chosen window and of every suffix sharing its terminal date. -/
theorem dense (a : Orders q z) (t d M : ℕ) :
    ∃ i ≥ M, item F q i = ⟨z,a⟩ ∧
      ∀ j ≤ d, x.HasRun v (t+i+j) (d-j) := by
  obtain ⟨w,back⟩ := D0.Bias.available M z z
  let b : Orders q (arriving (M+2) z w) := back.symm ▸ a
  have cast_back {s u : Zone} (e : s=u) (a : Orders q u) :
      (⟨s,e.symm ▸ a⟩ : Item q) = ⟨u,a⟩ := by subst s; rfl
  have no := no_word h V ready old live rec (appendTail q (M+2) z w b) (t+(M+2)) d
  push Not at no
  obtain ⟨l,hit,none⟩ := no
  rw [show t+(M+2)+l=t+(l+(M+2)) by omega] at none
  exact ⟨l+(M+2),by omega,(suffix rec _ _ _ _ _ _ hit).trans (cast_back back a),
    fun j _ => suffix_optimal (exact_of_none none) j⟩

#print axioms D0.Origin.Path.exact_of_none
#print axioms D0.Origin.Path.suffix_optimal
#print axioms D0.Origin.Path.exact_price
#print axioms D0.Origin.Path.optimal
#print axioms D0.Origin.Path.dense
end D0.Origin.Path
