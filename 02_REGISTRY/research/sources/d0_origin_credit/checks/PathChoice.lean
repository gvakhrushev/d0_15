import PathBand
import PathViewer

/-!
A positive density of single-date discounts, with an actual alternative
preserving the old past and offering an entire continuation, versus the
exact one-step test that suffices to close all horizons.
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


def cheaperAfter (k : ℝ) (i j : ℕ) := if j ≤ i then high k j else low k j

theorem top_choice (k : ℝ) : within_band k (high k) :=
  fun n => ⟨(options k n).1,le_rfl⟩

theorem cut_choice (k : ℝ) (i : ℕ) : within_band k (cheaperAfter k i) := by
  intro j
  rw [cheaperAfter]
  split
  · exact top_choice k j
  · exact ⟨le_rfl,(options k j).1⟩

variable (h : Scale p r k) (edge : ∀ i, (y i).1 ≠ (y (i+1)).1)
include h edge

theorem all_dates (i : ℕ) :
    let a := account (any_choice h edge (top_choice k))
    let b := account (any_choice h edge (cut_choice k i))
    a.here i () = b.here i () ∧ a.goal = b.goal ∧
    ∀ n, a.priceAt () i (n+1) = b.priceAt () i (n+1) + loose k (i+(n+1)) := by
  refine ⟨preserved _ _ (fun j le => (if_pos le).symm),rfl,?_⟩
  intro n
  rw [amount,amount,cheaperAfter,if_neg (by omega),cheaperAfter,if_pos le_rfl,loose]
  have room := options k (i+(n+1))
  split
  · rw [show high k (i+(n+1))=low k (i+(n+1))+1 by omega,Nat.cast_add,Nat.cast_one]
    ring
  · rw [show high k (i+(n+1))=low k (i+(n+1)) by omega,add_zero]

theorem discount (i : ℕ) (openDate : low k (i+1) < high k (i+1)) :
    cheaper (account (any_choice h edge (top_choice k))) () i 1 := by
  have yes := (all_dates h edge i).2.2 0
  rw [Nat.zero_add,loose,if_pos openDate] at yes
  refine ⟨_,switch _ (any_choice h edge (cut_choice k i)) (fun j le => (if_pos le).symm) 1,?_⟩
  rw [yes,amount]
  linarith

omit edge in
theorem late_date (M : ℕ) : ∃ i ≥ M, low k (i+1) < high k (i+1) := by
  by_contra! no
  have small := (tendsto_const_div_atTop_nhds_zero_nat (M:ℝ)).eventually
    (gt_mem_nhds (by norm_num : (0:ℝ) < 1/200))
  have many := (fraction h).eventually (lt_mem_nhds (by norm_num : (1:ℝ)/200 < 1/100))
  obtain ⟨n,less,more,long⟩ := (small.and (many.and (eventually_ge_atTop M))).exists
  have bound : D0.Far.ledger (loose k) n ≤ M := by
    obtain ⟨l,rfl⟩ := Nat.exists_eq_add_of_le long
    have tail (j) : loose k (M+j+1) = 0 := if_neg (not_lt.mpr (no _ (by omega)))
    rw [D0.Far.ledger,Finset.sum_range_add]
    simp only [tail,Finset.sum_const_zero,add_zero]
    refine le_trans (Finset.sum_le_sum (fun j _ => show loose k (j+1) ≤ 1 by
      unfold loose; split <;> norm_num)) ?_
    simp
  exact more.not_ge ((div_le_div_of_nonneg_right bound (Nat.cast_nonneg _)).trans less.le)

theorem violations (M : ℕ) :
    ∃ i ≥ M, ¬ (account (any_choice h edge (top_choice k))).HasRun () i 1 := by
  obtain ⟨i,le,openDate⟩ := late_date h M
  refine ⟨i,le,fun chosen => ?_⟩
  obtain ⟨a,ok,lt⟩ := discount h edge i openDate
  exact lt.not_ge ((correct_price chosen).le.trans (least ok))

#print axioms D0.Origin.Path.top_choice
#print axioms D0.Origin.Path.cut_choice
#print axioms D0.Origin.Path.all_dates
#print axioms D0.Origin.Path.discount
#print axioms D0.Origin.Path.late_date
#print axioms D0.Origin.Path.violations
end D0.Origin.Path
