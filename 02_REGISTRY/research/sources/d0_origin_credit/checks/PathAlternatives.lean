import PathChoice
import PathConverse
import PathHardware

/-!
Two opposite selection outcomes on exactly the same material record.
The cheapest continuation and a definite violation pass every aligned
fixed-reader challenge. The comparison keeps the whole paid past.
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

/-- A single decoder and all readers, with no reference to the
minimizing property of the actual actions. -/
def verified (x : Run device Unit) (F : ∀ d : ℕ, D0.Bias.Stream d ℕ)
    (P : VerificationProtocol) (emit : R → List Bool) (work : Expenses ℕ) :=
  x.goal = SingleBill.goal ∧ SingleBill.retest x ∧
    (∀ i d, readActions d (x.here i ()) (x.prefixAt i d ()) = item F d i) ∧
    all_readers x () P emit work F

variable (h : Scale p r k) (V : VerificationContract P) (rec : Record F) (light : diffuse F r)
include h V rec light

theorem sound (fund : Funded (routeOf F) f) (speed : pace (account fund) () k) :
    verified (account fund) F P emit work :=
  ⟨rfl,retained fund,identify rec fund,admitted h V (retained fund) rec speed light⟩

theorem under (fund : Funded (routeOf F) f) (bound : ∀ i, f i ≤ high k i) :
    verified (account fund) F P emit work := by
  apply sound h V rec light
  intro ε pos
  refine ⟨0,fun n => ?_⟩
  rw [amount,Nat.zero_add,fund.zero,Nat.cast_zero,sub_zero,add_zero]
  have kp := D0.Bias.strict h
  have enough : (f n:ℝ) ≤ 2*k*n := (Nat.cast_le.mpr (bound n)).trans (Nat.floor_le (by positivity))
  exact enough.trans (le_add_of_nonneg_right (by positivity))

theorem band_passes (choose : within_band k f) :
    verified (account (any_choice h (legal rec) choose)) F P emit work :=
  under h V rec light _ (fun j => (choose j).2)

theorem opposite (emit : R → List Bool) (work : Expenses ℕ) (i : ℕ) :
    ∃ a b : Run device Unit, a.here i () = b.here i () ∧ a.goal = b.goal ∧
      verified a F P emit work ∧ verified b F P emit work ∧
      (∀ j ≥ i, ∀ n, a.HasRun () j n) ∧
      (∀ n, a.priceAt () i n ≤ b.priceAt () i n) ∧
      (∀ M, ∃ j ≥ M, ¬ b.HasRun () j 1) ∧
      ∃ c : Run device Unit, verified c F P emit work ∧ b.here i () = c.here i () ∧
        (∀ n, b.priceAt () i (n+1) = c.priceAt () i (n+1)+loose k (i+(n+1))) ∧
        Tendsto (mean (loose k)) atTop (𝓝 (1/100)) := by
  let base := any_choice h (legal rec) (top_choice k)
  let a := account (continues base i)
  let b := account base
  let c := account (any_choice h (legal rec) (cut_choice k i))
  have both := all_dates h (legal rec) i
  refine ⟨a,b,(preserved base (continues base i) (past _ _ _)).symm,rfl,
    under h V rec light (continues base i) (never_more base i),band_passes h V rec light (top_choice k),
    all_later base i,?_,violations h (legal rec),c,band_passes h V rec light (cut_choice k i),
    both.1,both.2.2,fraction h⟩
  intro n
  unfold a b
  rw [amount,amount,← past _ _ _ _ le_rfl]
  exact sub_le_sub (Nat.cast_le.mpr (never_more base i _)) le_rfl

#print axioms D0.Origin.Path.sound
#print axioms D0.Origin.Path.under
#print axioms D0.Origin.Path.band_passes
#print axioms D0.Origin.Path.opposite
end D0.Origin.Path
