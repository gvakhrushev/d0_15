import StopZones

/-!
Pick one length before the next move is known. It works for all
three destinations and all affordable charges. The certificates used
in the selection concern only the past, never the actual next step.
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

def exposes (fund : Funded y f) (i n : ℕ) :=
  ∀ (u : Zone) (m : ℕ), (account fund).quote i (m+1) () + joint u n ≤
    (account fund).quote i (n+1) () + joint u m

def narrowZone (fund : Funded y f) (i : ℕ) (u : Zone) :=
  ∃ m, shiftOK y f u i ((account fund).quote i 1 ()+1) m

variable (fund : Funded y f)
include fund

theorem one_more (i : ℕ) (u : Zone) :
    narrowZone fund i u ↔
      ∀ n, (account fund).quote i (n+1) () ≤ (account fund).quote i 1 ()+1+joint u n :=
  (finite_test fund u i _).symm

theorem earliest_zone (i : ℕ) (s : Zone) (other : ∀ u, narrowZone fund i u ∨
      ∀ n, joint u n ≤ joint s n)
    (wide : ¬ narrowZone fund i s) :
    ∃ n, exposes fund i n := by
  obtain ⟨n,ok|hit⟩ := decision fund s i ((account fund).quote i 1 ()+1)
  · exact (wide ⟨_,ok⟩).elim
  refine ⟨n,fun u m => ?_⟩
  rcases other u with short|cheap
  · have before := (one_more fund i u).mp short m
    have compare := one_apart u s n
    omega
  have before := room_for_two fund i m u
  specialize cheap n
  omega

theorem pick_once (i : ℕ) : ∃ n, exposes fund i n := by
  by_cases a : narrowZone fund i .a
  · by_cases b : narrowZone fund i .b
    · by_cases c : narrowZone fund i .c
      · refine ⟨27,fun u m => ?_⟩
        have small := (one_more fund i u).mp (by cases u <;> assumption) m
        have low := (from_27 fund i).1
        rw [twenty_seven]
        norm_num only
        omega
      exact earliest_zone fund i .c (fun u => by
        cases u
        · exact Or.inl a
        · exact Or.inl b
        exact Or.inr (fun _ => le_rfl)) c
    exact earliest_zone fund i .b (fun u => by
      cases u
      · exact Or.inl a
      · exact Or.inr (fun _ => le_rfl)
      exact Or.inr (fun n => (tiers n).1)) b
  exact earliest_zone fund i .a (fun u => Or.inr fun n => by
    cases u
    · exact le_rfl
    · exact (tiers n).2
    exact (tiers n).1.trans (tiers n).2) a

theorem witness_all {n : ℕ} (ok : exposes fund i n) :
    (account fund).quote i (n+1) () =
      saturation fund i + joint (y (i+1)).1 n := by
  obtain ⟨m,eq⟩ := reaches fund i
  have hi := ok (y (i+1)).1 m
  have bound := saturated fund i n
  omega

theorem read_debit {n : ℕ} (ok : exposes fund i n) :
    (account fund).quote i (n+1) () =
      reduced fund i + (account fund).quote (i+1) n () := by
  have eq := witness_all fund ok
  have after := bill_update fund i n
  dsimp only at after
  unfold reduced
  omega

#print axioms D0.Origin.Path.one_more
#print axioms D0.Origin.Path.earliest_zone
#print axioms D0.Origin.Path.pick_once
#print axioms D0.Origin.Path.witness_all
#print axioms D0.Origin.Path.read_debit
end D0.Origin.Path
