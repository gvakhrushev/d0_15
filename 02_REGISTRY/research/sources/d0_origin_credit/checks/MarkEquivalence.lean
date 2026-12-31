import MarkPrice

/-!
The initialization caveat is sharp. A bounded counter can mark
every finite exceptional prefix. At the first recurrent start the
same proof reaches the initial cut itself.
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

def monitor (F : ∀ d : ℕ, D0.Bias.Stream d ℕ) (event : ℕ → Prop) :=
  ∃ m : ℕ, ∃ σ : ℕ → Fin m, causal F σ ∧ identifies F σ event

def cap (M j : ℕ) : Fin (M+1) := ⟨min j M,by omega⟩

theorem ignores_late (F : ∀ d : ℕ, D0.Bias.Stream d ℕ) (M : ℕ)
    (event : ℕ → Prop) (done : ∀ j ≥ M, ¬ event j) : monitor F event := by
  refine ⟨M+1,cap M,?_,?_⟩
  · intro i j d eq _
    have same : min i M = min j M := congrArg Fin.val eq
    apply Fin.ext
    change min (i+d) M = min (j+d) M
    omega
  intro j yes
  have small : j < M := lt_of_not_ge fun le => done j le yes
  refine ⟨0,fun t eq _ => ?_⟩
  have same : min t M = min j M := congrArg Fin.val eq
  exact (show j=t by omega) ▸ yes

theorem true_history (x : Run D Ω) (v : Ω) (F : ∀ d : ℕ, D0.Bias.Stream d ℕ) :
    causal F id ∧ pricesKnown x v F id ∧ (∀ e, identifies F id e) := by
  refine ⟨fun {_ _ _} eq _ => congrArg (fun t => t+_) eq,
    fun {i j d} eq _ => by rw [show i = j from eq],fun e j yes => ?_⟩
  exact ⟨0,fun t (eq : t=j) _ => eq.symm ▸ yes⟩

variable (h : Scale p r k) (V : VerificationContract P) (ready : supplies emit)
  (rec : Record F) (fund : Funded y f) (live : tests (account fund) () P emit work F c)
include h V ready rec fund live

theorem finite_monitor :
    monitor F (canSave (account fund) () 1) ↔
      ∃ i, ∀ j ≥ i, ∀ n, (account fund).HasRun () j n := by
  constructor
  · rintro ⟨m,σ,same,observed⟩
    obtain ⟨i,_,selected⟩ := from_marker h V ready rec fund live same (limited F σ) observed
    exact ⟨i,selected⟩
  rintro ⟨i,all⟩
  refine ignores_late F i _ (fun j le => ?_)
  rintro ⟨a,works,cheap⟩
  exact cheap.not_ge ((correct_price (all j le 1)).le.trans (least works))

theorem stable_monitor :
    (∃ m : ℕ, ∃ σ : ℕ → Fin m, causal F σ ∧ returnsTo F σ 0 ∧
      identifies F σ (canSave (account fund) () 1)) ↔
      ∀ j, f j = D0.Shared.joint (y 0).1 j := by
  constructor
  · rintro ⟨m,σ,same,often,observed⟩
    exact (from_initial h V ready rec fund live same (limited F σ) often observed).1
  intro full
  have opt := (one_step fund 0).mpr (fun j => (full j).trans (root_rule fund j).symm)
  refine ⟨1,fun _ => 0,fun _ _ => rfl,fun M => ?_,?_⟩
  · obtain ⟨j,late,eq⟩ := again h V ready (retained fund) rec live (item F 0 0).2 M
    exact ⟨j,late,rfl,congrArg Sigma.fst eq⟩
  rintro j ⟨a,works,cheap⟩
  exact False.elim (cheap.not_ge ((correct_price (opt j (Nat.zero_le j))).le.trans (least works)))

#print axioms D0.Origin.Path.ignores_late
#print axioms D0.Origin.Path.true_history
#print axioms D0.Origin.Path.finite_monitor
#print axioms D0.Origin.Path.stable_monitor
end D0.Origin.Path
