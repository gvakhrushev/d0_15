import WasteLimit
import PathBill

/-!
Transport to the Book 03 increment. The two integer release tables
are unchanged at every finite deadline. The two net prices differ by
the actual removed work on that window, divided by its length.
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

open D0.Bias.EdgeBill
variable {D' : ProspectiveDynamics} {x' : Run D' Unit}

theorem same_release (first : Reading x v F) (second : Reading x' () F)
    (a : Orders d z) (T : ℕ) (C : ℕ → ℕ) :
    returns first a T C ↔ returns second a T C := by
  have one (n : ℕ) : (prior first : Whole d z (T-d) n → ℕ → Prop) = prior second := by
    funext word start
    simp only [prior,readout,first.issued,second.issued]
  have two (n : ℕ) : (together first a : Whole d z (T-d) n → ℕ → Prop) = together second a := by
    funext word start
    simp only [together,prior,readout,first.issued,second.issued]
  simp only [returns,full,cut,one,two]

variable (fund : Funded (routeOf F) f)

theorem gross_change (fund : Funded y f) (b d m n : ℕ) (s t u : Zone) :
    let T := d+1+m
    SingleBill.gross (account fund) () s t u T d n =
      SingleBill.gross (account (cut_bill fund b)) () s t u T d n +
      ((returned fund b (d+1+n)-returned fund b (d+1):ℕ):ℝ)/(n:ℝ) := by
  have first := SingleBill.window (account fund) () s t u d m n
  have second := SingleBill.window (account (cut_bill fund b)) () s t u d m n
  dsimp only at first second ⊢
  rw [exact_refund fund b,add_div] at first
  linarith only [first,second]

variable (h : Scale p r k) (V : VerificationContract P) (ready : supplies emit)
  (rec : Record F) (live : tests (account fund) () P emit work F c)
include h V ready rec fund live

theorem law_after_return (b : ℕ) (a : Orders d z) (e : Orders 1 (arriving d z a)) (m : ℕ) :
    let T := d+1+m
    let t := arriving d z a
    let u := arriving 1 t e
    let J := stepPrice p r k t e
    let next := D0.Bias.attach d z a e
    let less := cut_bill fund b
    Tendsto (fun n => empirical F z next n / empirical F z a n) atTop (𝓝 (p ^ (-J))) ∧
    ∃ i j, returns (named rec fund) a T i ∧ returns (named rec fund) next T j ∧
      returns (named rec less) a T i ∧ returns (named rec less) next T j ∧
      (∀ n,
        (SingleBill.gross (account fund) () z t u T d n - SameRun.increment i j n) -
        (SingleBill.gross (account less) () z t u T d n - SameRun.increment i j n) =
          ((returned fund b (d+1+n) - returned fund b (d+1):ℕ):ℝ)/(n:ℝ)) ∧
      Tendsto (SingleBill.gross (account less) () z t u T d) atTop (𝓝 (2*J)) ∧
      Tendsto (SameRun.increment i j) atTop (𝓝 J) ∧
      Tendsto (fun n => SingleBill.gross (account less) () z t u T d n -
        SameRun.increment i j n) atTop (𝓝 J) := by
  have seen := (all_checks rec fund V ready live b).2 work
  obtain ⟨freq,i,j,one,two,rest⟩ := law_and_cost h V ready (retained (cut_bill fund b))
    rec seen (named rec _) a e m
  refine ⟨freq,i,j,(same_release _ _ _ _ _).mpr one,(same_release _ _ _ _ _).mpr two,
    one,two,fun n => ?_,rest⟩
  rw [gross_change fund b d m n]
  ring

#print axioms D0.Origin.Path.same_release
#print axioms D0.Origin.Path.gross_change
#print axioms D0.Origin.Path.law_after_return
end D0.Origin.Path
