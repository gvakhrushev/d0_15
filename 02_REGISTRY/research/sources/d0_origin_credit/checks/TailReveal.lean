import TailExtra

/-!
The old debt is measured by a binary comparison between the actual
transition and the same transition with one extra unit. Prices are
not observations in the test. Only feasibility of named budgets is.
-/
noncomputable section
namespace D0.Origin.Path
open D0.ScenePrice D0.Stationary D0.Far D0.Bias D0.JointTest D0.Origin.Competition
open D0.Foundation.VerifiabilityNecessity D0.Foundation.EndogenousActionQuantum
open D0.Meter D0.Shared Filter Serial
open scoped Classical Topology

variable {p r k : ℝ} {i j n l d t M N c : ℕ} {s u : Zone}
  {y : ℕ → Vertex} {f : ℕ → ℕ} {F : ∀ d, D0.Bias.Stream d ℕ}
  {P : VerificationProtocol} {R : Type} {emit : R → List Bool} {work : Expenses ℕ}

def reveals (fund : Funded y f) (i n : ℕ) :=
  ∃ b, admits (account (extra_fund fund i)) () (i+1) n b ∧
    ¬ admits (account fund) () (i+1) n b

def lateDifference (fund : Funded y f) (i : ℕ) := ∃ᶠ n in atTop, reveals fund i n

variable (fund : Funded y f)
include fund

theorem extra_quote (i n : ℕ) :
    askPrice (extra_fund fund i) (i+1) n =
    max (askPrice fund (i+1) n - 1) (joint (y (i+1)).1 n) := by
  have one := bill_update fund i n
  have two := bill_update (extra_fund fund i) i n
  dsimp only at one two
  rw [extra_price fund,if_pos rfl,← quoted_equal fund (extra_fund fund i) i (extra_old f i) (n+1)] at two
  unfold askPrice
  omega

theorem reveals_iff (i n : ℕ) :
    reveals fund i n ↔ joint (y (i+1)).1 n < askPrice fund (i+1) n := by
  have eq := extra_quote fund i n
  unfold reveals
  simp only [budget]
  unfold askPrice at eq ⊢
  constructor
  · rintro ⟨b,yes,no⟩
    omega
  intro lt
  exact ⟨_,le_rfl,by omega⟩

theorem actual_iff_revealed (h : Scale p r k) (i : ℕ) :
    lateDifference fund i ↔ stableSpan p r k y f i 1 := by
  refine ⟨fun hit => ?_,fun ok =>
    (later_prices h fund (due_end h fund (by decide : 0 < 1) ok)).mono
      (fun n high => (reveals_iff fund i n).mpr high)⟩
  by_contra bad
  have new : height p r k y f (i+1) = highMark p r k y f (i+1) := by
    rw [highMark,max_eq_right]
    by_contra! low
    exact bad (max_eq_left low.le)
  obtain ⟨n,yes,eq⟩ := (hit.and_eventually (winner h fund (le_refl (i+1)) new)).exists
  rw [postedBill,Nat.sub_self,zero_add] at eq
  exact ((reveals_iff fund i n).mp yes).ne (Nat.add_left_cancel eq).symm

theorem one_test (h : Scale p r k) (i : ℕ) :
    lateDifference fund i ↔ ∀ᶠ n in atTop, endOptimal fund i 1 (oneAt fund i 1 n) := by
  rw [actual_iff_revealed fund h,all_late fund h i (by decide : 0 < 1)]
  refine ⟨Or.inr,fun yes => ?_⟩
  rcases yes with eq|ok
  · apply (prefix_limit h fund i 1).mpr
    intro l pos le
    rw [show l=1 by omega,eq]
    exact (initial_limit h fund i (by decide : 0 < 1)).1
  exact ok

#print axioms D0.Origin.Path.extra_quote
#print axioms D0.Origin.Path.reveals_iff
#print axioms D0.Origin.Path.actual_iff_revealed
#print axioms D0.Origin.Path.one_test
end D0.Origin.Path
