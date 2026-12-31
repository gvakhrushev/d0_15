import PathCompletion

/-!
What the named record can and cannot verify. An actual surplus
requires an additional, distinguishable input beyond every finite
relative reading of the names. Such an input can be internal.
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

def spare (fund : Funded y f) (i : ℕ) :=
  ¬ lastTick y f i ((account fund).priceAt () i 1)

variable (h : Scale p r k) (V : VerificationContract P) (ready : supplies emit)
  (rec : Record F) (fund : Funded (routeOf F) f)
  (live : tests (account fund) () P emit work F c)
include h V ready rec live

theorem repetitions (j l q M : ℕ) :
    ∃ a ≥ M, item F q a = item F q j ∧ ¬ spare fund (l+a) := by
  obtain ⟨a,late,equal,go⟩ := dense h V ready (retained fund) rec live (item F q j).2 l 1 M
  have opt := go 0 (Nat.zero_le _)
  rw [Nat.add_zero,Nat.sub_zero] at opt
  exact ⟨a,late,equal,fun no => no ((binds fund _).mpr ((policy fund _ _).mp opt))⟩

theorem unreachable (i : ℕ) : ¬ certifies F i (spare fund) := by
  intro yes
  obtain ⟨q,target⟩ := cylinder rec yes
  obtain ⟨l,_,same,fail⟩ := repetitions h V ready rec fund live 0 i q 0
  exact fail (target l same)

/-- Only the positive result of removing work is to be certified.
The checker need not recognize an essential last tick. -/
theorem exact_future (i : ℕ) (verify : ∀ j ≥ i, spare fund j → certifies F j (spare fund)) :
    (∀ j, f j = dueAt (routeOf F) f i j) ∧
      ∀ j ≥ i, ∀ n, (account fund).HasRun () j n := by
  have all : ∀ j ≥ i, lastTick (routeOf F) f j ((account fund).priceAt () j 1) := by
    intro j le
    by_contra missing
    exact unreachable h V ready rec fund live j (verify j le missing)
  have yes := (needed_iff fund i).mp all
  exact ⟨(one_step fund i).mp ((whole fund i).mpr yes),yes⟩

theorem hidden (no : ¬ (∀ j ≥ i, ∀ n, (account fund).HasRun () j n)) :
    ∃ j ≥ i, spare fund j ∧ ¬ certifies F j (spare fund) ∧
      ∀ u l : ℕ, u+l=j → ∀ q M : ℕ,
        ∃ a ≥ M, item F q a = item F q l ∧ ¬ spare fund (u+a) := by
  rw [← needed_iff] at no
  push Not at no
  obtain ⟨j,le,yes⟩ := no
  exact ⟨j,le,yes,unreachable h V ready rec fund live j,
    fun u l _ q M => repetitions h V ready rec fund live l u q M⟩

#print axioms D0.Origin.Path.repetitions
#print axioms D0.Origin.Path.unreachable
#print axioms D0.Origin.Path.exact_future
#print axioms D0.Origin.Path.hidden
end D0.Origin.Path
