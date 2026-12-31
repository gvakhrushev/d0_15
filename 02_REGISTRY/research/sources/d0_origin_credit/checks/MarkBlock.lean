import MarkReplay
import PathSpacing

/-!
One positive certificate can be made to repeat. Its actual cost
need not be readable and the witnesses can vary. We only use the
upper bound for the old bill, not a minimizing physical execution.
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

def indicates (F : ∀ d : ℕ, D0.Bias.Stream d ℕ) (σ : ℕ → S) (i : ℕ) (event : ℕ → Prop) :=
  ∃ q, ∀ j, σ j = σ i → item F q j = item F q i → event j

theorem return_after (often : returnsTo F σ i) (L : ℕ) :
    ∃ d > L, σ (i+d) = σ i ∧ (item F 0 (i+d)).1 = (item F 0 i).1 := by
  obtain ⟨j,late,mem,zone⟩ := often (i+L+1)
  obtain ⟨d,rfl⟩ := Nat.exists_eq_add_of_le (show i ≤ j by omega)
  exact ⟨d,by omega,mem,zone⟩

theorem quiet_max (h : Scale p r k) (fund : Funded y f)
    (ok : quiet (account fund) () i d) (np : 0 < n) (le : n ≤ d) :
    (account fund).priceAt () i n < 2*k*n+29/10 := by
  have gap := ok n le
  rw [balance,Nat.add_sub_cancel_left] at gap
  linarith [(quote_window h fund i n np).2]

variable (h : Scale p r k) (V : VerificationContract P) (ready : supplies emit)
  (rec : Record F) (fund : Funded y f) (live : tests (account fund) () P emit work F c)
  (same : causal F σ) (somewhere : finiteAt F σ) (often : returnsTo F σ i)
include h V ready rec fund live same somewhere often

theorem no_mark (a l : ℕ) :
    ¬ indicates F σ i (fun j => cheaper (account fund) () (j+a) l) := by
  rintro ⟨q,yes⟩
  obtain ⟨d,big,mem,zone⟩ := return_after often (q+a+l)
  obtain ⟨m,mp,good⟩ := spaced_loops h d 0 (by omega)
  obtain ⟨b,_,small,copiesAt⟩ :=
    revisit h V ready (retained fund) rec live same somewhere often mem zone (m*60+1) 0
  have size : d ≤ d*m := Nat.le_mul_of_pos_right _ mp
  have cheap (j : ℕ) (lt : j < 60) :
      cheaper (account fund) () (b+a+d*m*(j+1)) l := by
    have le : m*(j+1) < m*60+1 :=
      Nat.lt_succ_of_le (Nat.mul_le_mul_left _ lt)
    obtain ⟨control,names⟩ := copiesAt _ le
    rw [show b+a+d*m*(j+1) = b+d*(m*(j+1))+a by ring]
    exact yes _ control (shrink rec (by omega) names)
  have paid := sixty (retained fund) (b+a) (show l ≤ d*m by omega) good cheap
  have span : a+l+(d*m*60) ≤ d*(m*60+1) := by
    rw [Nat.mul_succ d (m*60),← Nat.mul_assoc]
    omega
  have high := quiet_max h fund (inside_quiet small span) (by omega) le_rfl
  rw [← Nat.add_assoc] at high
  linarith

#print axioms D0.Origin.Path.return_after
#print axioms D0.Origin.Path.quiet_max
#print axioms D0.Origin.Path.no_mark
end D0.Origin.Path
