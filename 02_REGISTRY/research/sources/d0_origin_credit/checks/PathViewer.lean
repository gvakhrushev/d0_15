import PathTranscript
import PathBill

/-!
Verify the actual charge and a competing offer separately. The readers
can use different states, anchors and numbers of queries. Neither is
given optimality, a distribution, a common candidate or a common future.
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


def certifies (F : ∀ d : ℕ, D0.Bias.Stream d ℕ) (i : ℕ) (test : ℕ → Prop) :=
  ∃ (t j : ℕ) (S : Type) (run : S → Question S) (a : S), t+j=i ∧
    Accepts F j run a ∧ ∀ l, Accepts F l run a → test (t+l)

theorem cylinder (rec : Record F) {test : ℕ → Prop} (proof : certifies F i test) :
    ∃ q, ∀ j, item F q j = item F q 0 → test (i+j) := by
  obtain ⟨t,l,S,run,a,rfl,yes,reliable⟩ := proof
  obtain ⟨q,bound⟩ := stable rec yes
  refine ⟨q+l,fun j hit => ?_⟩
  rw [show t+l+j=t+(j+l) by omega]
  apply reliable
  apply bound
  simpa using query rec (q:=q) (b:=l) le_rfl hit

def available (x : Run D Ω) (v : Ω) (d : ℕ) (a : ℝ) (i : ℕ) :=
  ∃ b ≤ a, makes x v i d b

variable (h : Scale p r k) (V : VerificationContract P) (ready : supplies emit)
  (old : SingleBill.retest x) (rec : Record F) (live : tests x v P emit work F c)
include h V ready old rec live

theorem impossible (a : ℝ)
    (used : certifies F i (fun j => a < x.priceAt v j d))
    (can : certifies F i (available x v d a)) : False := by
  obtain ⟨q,pay⟩ := cylinder rec used
  obtain ⟨s,take⟩ := cylinder rec can
  apply no_word h V ready old live rec (item F (max q s) 0).2 i d
  intro j hit
  obtain ⟨b,low,ok⟩ := take j (shrink rec (le_max_right _ _) hit)
  exact ⟨b,ok,low.trans_lt (pay j (shrink rec (le_max_left _ _) hit))⟩

theorem from_facts
    (used : ∀ a : ℝ, a < x.priceAt v i d → certifies F i (fun j => a < x.priceAt v j d))
    (can : ∀ a : ℝ, available x v d a i → certifies F i (available x v d a)) :
    x.HasRun v i d := by
  have no : ¬ cheaper x v i d := by
    rintro ⟨a,ok,low⟩
    exact impossible h V ready old rec live a (used a low) (can a ⟨a,le_rfl,ok⟩)
  exact ⟨x.actual (exact_of_none no),rfl,rfl,rfl⟩

theorem from_transcript (evidence : attested x v F i d) : x.HasRun v i d :=
  optimal h V ready old rec live (readable_discount rec evidence)

#print axioms D0.Origin.Path.cylinder
#print axioms D0.Origin.Path.impossible
#print axioms D0.Origin.Path.from_facts
#print axioms D0.Origin.Path.from_transcript
end D0.Origin.Path
