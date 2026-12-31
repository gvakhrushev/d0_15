import MarkBlock

/-!
The memory need only signal proven savings. A word can be
arbitrarily long, chosen after the event, and different each time.
There is no requirement to report the exact price or the rival list.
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

def identifies (F : ∀ d : ℕ, D0.Bias.Stream d ℕ) (σ : ℕ → S)
    (event : ℕ → Prop) :=
  ∀ j, event j → indicates F σ j event

def canSave (x : Run D Ω) (v : Ω) (l : ℕ) (j : ℕ) := cheaper x v j l

theorem move_test (rec : Record F) (same : causal F σ) {event : ℕ → Prop}
    (yes : indicates F σ (i+a) event) :
    indicates F σ i (fun j => event (j+a)) := by
  obtain ⟨q,hit⟩ := yes
  exact ⟨q+a,fun j mem word =>
    hit _ (same mem (shrink rec (by omega) word)) (query rec le_rfl word)⟩

variable (h : Scale p r k) (V : VerificationContract P) (ready : supplies emit)
  (rec : Record F) (fund : Funded y f) (live : tests (account fund) () P emit work F c)
  (same : causal F σ) (somewhere : finiteAt F σ)
include h V ready rec fund live same somewhere

theorem no_later_certificate (often : returnsTo F σ i) (le : i ≤ j) (l : ℕ) :
    ¬ indicates F σ j (canSave (account fund) () l) := by
  obtain ⟨a,rfl⟩ := Nat.exists_eq_add_of_le le
  exact fun yes => no_mark h V ready rec fund live same somewhere often a l (move_test rec same yes)

theorem from_return (often : returnsTo F σ i)
    (observed : ∀ j ≥ i, canSave (account fund) () 1 j →
      indicates F σ j (canSave (account fund) () 1)) :
    (∀ j, f j = dueAt y f i j) ∧
    ∀ j ≥ i, ∀ n, (account fund).HasRun () j n := by
  have good : ∀ j ≥ i, (account fund).HasRun () j 1 := by
    intro j le
    have yes := exact_of_none
      (fun bad => no_later_certificate h V ready rec fund live same somewhere often le 1
        (observed j le bad))
    exact ⟨(account fund).actual yes,rfl,rfl,rfl⟩
  exact ⟨(one_step fund i).mp good,(whole fund i).mp good⟩

theorem from_marker (observed : identifies F σ (canSave (account fund) () 1)) :
    ∃ i, (∀ j, f j = dueAt y f i j) ∧
      ∀ j ≥ i, ∀ n, (account fund).HasRun () j n := by
  obtain ⟨i,q,ok⟩ := find_anchor h V ready (retained fund) rec live somewhere
  exact ⟨i,from_return h V ready rec fund live same somewhere (back_home (home rec ok))
    (fun j _ => observed j)⟩

theorem from_initial (again : returnsTo F σ 0)
    (observed : identifies F σ (canSave (account fund) () 1)) :
    (∀ j, f j = D0.Shared.joint (y 0).1 j) ∧
    ∀ j n, (account fund).HasRun () j n := by
  have go := from_return h V ready rec fund live same somewhere again (fun j _ => observed j)
  exact ⟨fun j => (go.1 j).trans (root_rule fund j),fun j => go.2 j (Nat.zero_le j)⟩

omit somewhere in
theorem unlimited (observed : identifies F σ (canSave (account fund) () 1))
    (fail : ∀ M, ∃ j ≥ M, ∃ n, ¬ (account fund).HasRun () j n)
    (q i M : ℕ) (C : Finset S) : ∃ j ≥ M, item F q j = item F q i ∧ σ j ∉ C := by
  by_contra! low
  have limitedStates : finiteAt F σ := ⟨q,i,M,C,low⟩
  obtain ⟨b,_,later⟩ := from_marker h V ready rec fund live same limitedStates observed
  obtain ⟨j,big,n,no⟩ := fail b
  exact no (later j big n)

#print axioms D0.Origin.Path.move_test
#print axioms D0.Origin.Path.no_later_certificate
#print axioms D0.Origin.Path.from_return
#print axioms D0.Origin.Path.from_marker
#print axioms D0.Origin.Path.from_initial
#print axioms D0.Origin.Path.unlimited
end D0.Origin.Path
