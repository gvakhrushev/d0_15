import WasteFreedom

/-!
One generated named history, two line labels and an archive of the
actual moves. Both inequivalent notions of required service and both
unbounded savings are realized without an existence or optimality axiom.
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

open D0.Shared

def testedOn (x : Run device Unit) (F : ∀ d, D0.Bias.Stream d ℕ) :=
  acceptsAll x F ∧ ∀ cost, tests x () archive spell cost F 1

structure Separation (F : ∀ d, D0.Bias.Stream d ℕ)
    (fund : Funded (routeOf F) f) (d : ℕ) : Prop where
  same : (account fund).here d () = (account (cut_bill fund d)).here d () ∧
    (account fund).here d () = (account (continues fund d)).here d ()
  cut : testedOn (account (cut_bill fund d)) F
  old : testedOn (account (continues fund d)) F
  keep : improves (account fund) (account (cut_bill fund d)) F (returned fund d)
  promises : ∀ j ≥ d, ∀ n, servesRights (cut_bill fund d) j n
  plain : ∀ j ≥ d, ∀ n, (account (continues fund d)).HasRun () j n
  gaps : ∀ B : ℕ, ∃ L, ∀ n ≥ L,
    (account (continues fund d)).priceAt () d n + B <
      (account (cut_bill fund d)).priceAt () d n ∧
    (account (cut_bill fund d)).priceAt () d n + B < (account fund).priceAt () d n ∧
    ¬ servesRights fund d n ∧ ¬ (account (cut_bill fund d)).HasRun () d n
  lost : ∀ M, ∃ i ≥ M, admits (account fund) () (i+1) 27 345 ∧
    admits (account (cut_bill fund d)) () (i+1) 27 345 ∧
    ¬ admits (account (continues fund d)) () (i+1) 27 345 ∧ ¬ servesRights fund i 1

theorem three_histories :
    VerificationContract archive ∧
    (∀ l, M1ClassAdmissible (verificationCatalogueSystem archive) l) ∧ Serial.supplies spell ∧
    ∃ F : ∀ d, D0.Bias.Stream d ℕ, Record F ∧ aligned F ∧
    ∃ s, ∃ base : Funded (routeOf F) (joint s),
      testedOn (account (internal_bill base 4)) F ∧
      testedOn (account (internal_bill base 3)) F ∧
      menu (account (internal_bill base 4)) (account (internal_bill base 3)) ∧
      testedOn (account (internal_bill base 1)) F ∧
      (∀ d n, servesRights (internal_bill base 1) d n) ∧
      ∀ d, Separation F (internal_bill base 4) d := by
  obtain ⟨p,r,h⟩ := D0.Stationary.roots
  obtain ⟨rec,_,al,light⟩ := generated .a h
  let F := made .a h
  let s := (routeOf F 0).1
  let base : Funded (routeOf F) (joint s) := main_account (legal rec) rfl
  let b := internal_bill base 4
  have good {f} (a : Funded (routeOf F) f) (speed : pace (account a) () (Real.logb p r)) :
      testedOn (account a) F := by
    have all : acceptsAll (account a) F := fun {_} V {_} _ _ => sound h V rec light a speed
    exact ⟨all,fun cost => probes h al (all checks spell cost).2.2.2⟩
  have ok := extends_all Serial.internal.1
  have actual (K : ℕ) := good _ (internal_speed base h K)
  refine ⟨checks,independent_lines,ok,F,rec,al,s,base,actual 4,actual 3,same_service base,
    actual 1,minimum_with_rights base,fun d => ?_⟩
  have keep := (all_checks rec b checks ok ((actual 4).2 (Expenses.flat ℕ 0)) d).1
  refine ⟨⟨at_start b d,(identical_past b d).1 d le_rfl⟩,good _ (still_paced b
    (internal_speed base h 4) d),good _ (recovers b h d),keep,minimal_after b d,
    all_later b d,far_apart base d,?_⟩
  intro M
  obtain ⟨i,le,extra⟩ := again_after s (d+M)
  exact ⟨i,by omega,lost_right base d i (by omega) extra⟩

#print axioms D0.Origin.Path.three_histories
end D0.Origin.Path
