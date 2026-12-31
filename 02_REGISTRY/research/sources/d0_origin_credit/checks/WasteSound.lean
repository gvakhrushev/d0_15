import WasteOptimal
import PathExample

/-!
On a history that supports all the specified long tests the canonical
reduction still supports them. It loses no attainable time of fresh
confirmation. Residual public service is held fixed at every cut.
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

variable (fund : Funded y f)
include fund

theorem cut_less (d i n : ℕ) :
    (account (cut_bill fund d)).priceAt () i n ≤ (account fund).priceAt () i n := by
  rw [exact_refund fund d]
  exact le_add_of_nonneg_right (Nat.cast_nonneg _)

theorem costs_least (d i : ℕ) (le : d ≤ i) (other : Funded y g)
    (same : menu (account fund) (account other)) :
    (account (cut_bill fund d)).spent i () ≤ (account other).spent i () := by
  rw [cut_paid,trim,if_neg le.not_gt]
  exact (price_of_menu fund i).2 (must_clip fund other same i)

theorem minimal_after (d : ℕ) :
    ∀ i ≥ d, ∀ n, servesRights (cut_bill fund d) i n := by
  apply (all_promises _ _).mpr
  intro i le
  have eq := (menu_readings _ _).mp (cut_menu fund d)
  have cap : saturation (cut_bill fund d) i = saturation fund i := by
    unfold saturation
    simp only [eq]
  rw [cap,cut_paid,trim,if_neg le.not_gt]
  exact min_le_right _ _

theorem still_paced (speed : pace (account fund) () k) (d : ℕ) :
    pace (account (cut_bill fund d)) () k := by
  intro ε pos
  obtain ⟨B,ok⟩ := speed ε pos
  exact ⟨B,fun n => (cut_less fund d 0 n).trans (ok n)⟩

omit fund in
theorem all_checks (rec : Record F) (fund : Funded (routeOf F) f)
    (V : VerificationContract P) (ready : supplies emit)
    (live : tests (account fund) () P emit work F c) (d : ℕ) :
    improves (account fund) (account (cut_bill fund d)) F (returned fund d) ∧
    ∀ cost, tests (account (cut_bill fund d)) () P emit cost F 1 := by
  obtain ⟨p,r,h⟩ := D0.Stationary.roots
  have yes : ∃ c, tests (account fund) () P emit work F c := ⟨_,live⟩
  have al := ((uniform_readers h V (retained fund) rec ready).mp yes).1
  obtain ⟨speed,light⟩ := (equivalent h V (retained fund) rec ready al).mp yes
  have all : acceptsAll (account (cut_bill fund d)) F :=
    fun {_} ok {_} _ _ => sound h ok rec light _ (still_paced fund speed d)
  refine ⟨⟨rfl,all,cut_menu fund d,fun {_} ok {_} {_} old _ => preserves ok old (cut_less fund d),
    cut_less fund d,exact_refund fund d,?_,?_⟩,fun cost => probes h al (all V emit cost).2.2.2⟩
  · intro i zero
    apply preserved fund (cut_bill fund d)
    intro j le
    have eq := whole_refund fund d j
    have low := refund_grows fund d le
    omega
  intro i same
  change [advance (routeOf F) f i] = [advance (routeOf F) (cumulative (trim fund d)) i]
  rw [advance,advance,← whole_refund fund d (i+1),← whole_refund fund d i,same,
    Nat.add_sub_add_right]

#print axioms D0.Origin.Path.cut_less
#print axioms D0.Origin.Path.costs_least
#print axioms D0.Origin.Path.minimal_after
#print axioms D0.Origin.Path.still_paced
#print axioms D0.Origin.Path.all_checks
end D0.Origin.Path
