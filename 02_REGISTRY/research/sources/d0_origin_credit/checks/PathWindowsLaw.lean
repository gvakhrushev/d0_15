import PathMissing

/-!
No withdrawal of the specified attainable frozen comparisons.
Only a single fixed finite family of packet readers is used. The
window has a genuine initial boundary, kept separate below.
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
variable {B : Stream 1 ℕ} {j₀ : Fin 502} {l₀ : Fin 457}

variable (h : Scale p r k) (board : Board N w work) (V : VerificationContract P)
  (ready : supplies emit) (rec : Record F) (fund : Funded (routeOf F) f)
  (live : tests (account fund) () P emit work F c)
include h board V ready rec fund live

theorem missed_at_end (j : ℕ) (spare : ¬ (account fund).HasRun () (j+(N*2-1)) 1) :
    loses (account fund) F P emit work N w j := by
  have light : diffuse F r := fun a => spread h V ready (retained fund) rec live a
  apply (failure_iff board V ready h rec light fund j).mpr
  intro chosen
  have large := board.least
  have aligned : (account fund).HasRun () j (N*2-1+1) := by
    rw [show N*2-1+1=N*2 by omega]
    exact chosen
  exact spare (D0.Bias.LateCuts.suffix aligned)

theorem selection (i : ℕ)
    (kept : ∀ j ≥ i, ¬ loses (account fund) F P emit work N w j) :
    let start := i+(N*2-1)
    (∀ j, f j = dueAt (routeOf F) f start j) ∧
      ∀ j ≥ start, ∀ n, (account fund).HasRun () j n := by
  intro start
  have steps : ∀ j ≥ start, (account fund).HasRun () j 1 := by
    intro j le
    obtain ⟨m,rfl⟩ := Nat.exists_eq_add_of_le le
    rw [show start+m=i+m+(N*2-1) by unfold start; omega]
    by_contra no
    exact kept _ (Nat.le_add_right i m) (missed_at_end h board V ready rec fund live _ no)
  exact ⟨(one_step fund start).mp steps,(whole fund start).mp steps⟩

theorem all_windows (i : ℕ) :
    ((∀ j ≥ i, ¬ loses (account fund) F P emit work N w j) ∧
      ∀ j ≥ i, j < i+(N*2-1) → lastTick (routeOf F) f j ((account fund).priceAt () j 1)) ↔
      ∀ j ≥ i, ∀ n, (account fund).HasRun () j n := by
  constructor
  · rintro ⟨kept,early⟩
    apply (whole fund i).mp
    intro j le
    rcases lt_or_ge j (i+(N*2-1)) with before|late
    · exact (policy fund j 1).mpr ((binds fund j).mp (early j le before))
    exact (selection h board V ready rec fund live i kept).2 j late 1
  intro opt
  have light : diffuse F r := fun a => spread h V ready (retained fund) rec live a
  exact ⟨fun j le bad => (failure_iff board V ready h rec light fund _).mp bad (opt j le _),
    fun j le _ => (needed_iff fund i).mpr opt j le⟩

theorem selected_from_start :
    ((∀ i, ¬ loses (account fund) F P emit work N w i) ∧
      ∀ j < N*2-1, lastTick (routeOf F) f j ((account fund).priceAt () j 1)) ↔
      ∀ n, f n = D0.Shared.joint (routeOf F 0).1 n := by
  have res := all_windows h board V ready rec fund live 0
  rw [← whole,one_step] at res
  simpa only [Nat.zero_le,zero_add,forall_true_left,root_rule fund] using res

#print axioms D0.Origin.Path.missed_at_end
#print axioms D0.Origin.Path.selection
#print axioms D0.Origin.Path.all_windows
#print axioms D0.Origin.Path.selected_from_start
end D0.Origin.Path
