import StopCommon

/-!
A single public comparison suffices even when the alternative is
not announced yet. The horizon can be chosen from the old answers.
For a fixed successor zone its affirmative answer preserves every
future list that is still needed.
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
variable {y' : ℕ → Vertex}
variable (fund : Funded y f)
include fund

theorem choose_before (i : ℕ) :
    ∃ n, ∀ {y' g}, ∀ (a : Funded y' g),
      (∀ m, (account fund).quote i m () = (account a).quote i m ()) →
        (account a).quote i (n+1) () =
          reduced a i + (account a).quote (i+1) n () := by
  obtain ⟨n,yes⟩ := pick_once fund i
  refine ⟨n,fun {_ _} a same => read_debit a (fun u m => ?_)⟩
  rw [← same,← same]
  exact yes u m

theorem public_clock (i n : ℕ) (hit : exposes fund i n) :
    servesRights fund i 1 ↔ (account fund).quote i (n+1) () =
      (account fund).spent i () + (account fund).quote (i+1) n () := by
  rw [retained_iff,read_debit fund hit]
  have eq : (∀ j, i ≤ j → j < i+1 → (account fund).spent j () ≤ saturation fund j) ↔
      (account fund).spent i () ≤ saturation fund i := by
    exact ⟨fun yes => yes i le_rfl (by omega),fun a j le late => by rwa [show j=i by omega]⟩
  rw [eq]
  unfold reduced
  omega

theorem one_yes (a : Funded y' g) (same : ∀ m,
    (account fund).quote i m () = (account a).quote i m ())
    (name : (y (i+1)).1 = (y' (i+1)).1)
    (hit : exposes fund i n) :
    admits (account a) () (i+1) n ((account fund).quote (i+1) n ()) ↔
      ∀ m b, admits (account fund) () (i+1) m b → admits (account a) () (i+1) m b := by
  constructor
  · intro yes m b can
    have before := read_debit fund hit
    have quote := (account a).join i n ()
    rw [← same] at quote
    have hi := budget.mp yes
    have eq := (enough fund i).2.2 m
    have after := bill_update a i m
    dsimp only at after
    rw [← same,← name] at after
    rw [budget] at can ⊢
    omega
  exact fun ok => ok _ _ (budget.mpr le_rfl)

theorem one_answer_all (a : Funded y g) (same : ∀ m,
    (account fund).quote i m () = (account a).quote i m ())
    (hit : exposes fund i n) :
    (account fund).quote (i+1) n () = (account a).quote (i+1) n () ↔
    ∀ w, sameList ((account fund).here (i+1) ()) ((account a).here (i+1) ()) w := by
  rw [menu_at]
  refine ⟨fun eq m => ?_,fun eq => eq n⟩
  have back : exposes a i n := fun u k => by rw [← same,← same]; exact hit u k
  apply le_antisymm
  · apply budget.mp
    exact (one_yes a fund (fun j => (same j).symm) rfl back).mp
      (budget.mpr eq.le) _ _ (budget.mpr le_rfl)
  · apply budget.mp
    exact (one_yes fund a same rfl hit).mp (budget.mpr eq.ge) _ _ (budget.mpr le_rfl)

#print axioms D0.Origin.Path.choose_before
#print axioms D0.Origin.Path.public_clock
#print axioms D0.Origin.Path.one_yes
#print axioms D0.Origin.Path.one_answer_all
end D0.Origin.Path
