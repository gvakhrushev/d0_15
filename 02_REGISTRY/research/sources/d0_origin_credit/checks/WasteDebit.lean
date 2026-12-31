import WasteGlobal

/-!
The irreducible charge has a second definition entirely in terms of
affirmative, composable feasibility reports. It is a maximum. A single
finite comparison witnesses the price even though its length may vary.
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
def coversReports (x : Run D Ω) (v : Ω) (i b : ℕ) :=
  ∀ n c, admits x v (i+1) n c → admits x v i (n+1) (b+c)

theorem covers_all :
    coversReports x v i b ↔ ∀ n, x.quote i (n+1) v ≤ b+x.quote (i+1) n v := by
  refine ⟨fun yes n => budget.mp (yes n _ (budget.mpr le_rfl)),?_⟩
  intro le n c ok
  exact budget.mpr ((le n).trans (Nat.add_le_add_left (budget.mp ok) _))

variable (fund : Funded y f)
include fund

theorem price_witness (i : ℕ) :
    ∃ n, (account fund).quote i (n+1) () = reduced fund i + (account fund).quote (i+1) n () := by
  obtain ⟨n,eq⟩ := reaches fund i
  have updated := bill_update fund i n
  dsimp only at updated
  refine ⟨n,?_⟩
  unfold reduced
  omega

theorem report_price (i b : ℕ) :
    coversReports (account fund) () i b ↔ reduced fund i ≤ b := by
  rw [covers_all]
  constructor
  · intro yes
    obtain ⟨n,eq⟩ := price_witness fund i
    specialize yes n
    omega
  intro le n
  have renew := (enough fund i).2.2 n
  omega

theorem actual_minimum (i : ℕ) :
    IsGreatest (Set.range (fun n => (account fund).quote i (n+1) () -
        (account fund).quote (i+1) n ())) (reduced fund i) ∧
    IsLeast {b | coversReports (account fund) () i b} (reduced fund i) := by
  obtain ⟨n,eq⟩ := price_witness fund i
  refine ⟨⟨⟨n,by simp [eq]⟩,?_⟩,⟨(report_price fund _ _).mpr le_rfl,
    fun _ h => (report_price fund _ _).mp h⟩⟩
  rintro _ ⟨m,rfl⟩
  exact Nat.sub_le_iff_le_add.mpr
    (covers_all.mp ((report_price fund i _).mpr le_rfl) m)

theorem sufficient_ready (other : Funded y g) (i : ℕ)
    (before : ∀ n, (account fund).quote i n () = (account other).quote i n ())
    (positive : ∀ n b, admits (account fund) () (i+1) n b →
      admits (account other) () (i+1) n b) :
    reduced fund i ≤ (account other).spent i () := by
  apply (report_price fund i _).mp
  intro n c yes
  rw [budget,before]
  exact budget.mp (through_actual le_rfl (positive n c yes))

#print axioms D0.Origin.Path.covers_all
#print axioms D0.Origin.Path.price_witness
#print axioms D0.Origin.Path.report_price
#print axioms D0.Origin.Path.actual_minimum
#print axioms D0.Origin.Path.sufficient_ready
end D0.Origin.Path
