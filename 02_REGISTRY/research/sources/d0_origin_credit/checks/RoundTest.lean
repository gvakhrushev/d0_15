import RoundEach
import StopReceipt

/-!
One common deadline selected from the old tape alone. No new
objective enters this test. The implication to arbitrarily late
distinctions uses the exact arithmetic statement SharpPrices.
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

theorem visible_now (fund : Funded y f) (i n : ℕ) :
    reveals fund i n ↔ (account fund).spent i () + joint (y (i+1)).1 n <
      (account fund).quote i (n+1) () := by
  have upd := bill_update fund i n
  dsimp only at upd
  rw [reveals_iff fund,askPrice]
  omega

theorem known_test (fund : Funded y f) (i : ℕ) :
    reveals fund i (announced fund i) ↔ (account fund).spent i () < saturation fund i := by
  rw [visible_now,announced,witness_all fund (Nat.find_spec (pick_once fund i))]
  omega

theorem test_is_complete (fund : Funded y f) (i : ℕ) :
    (∃ n, reveals fund i n) ↔ reveals fund i (announced fund i) := by
  refine ⟨?_,fun ok => ⟨_,ok⟩⟩
  rintro ⟨n,hit⟩
  rw [known_test]
  have yes := (visible_now fund i n).mp hit
  have top := saturated fund i n
  omega

variable (h : Scale p r k) (sharp : SharpPrices p r k) (fund : Funded y f)
include h sharp fund

theorem zero_due_exact (zero : carryDue p r k y f i = 0) (n : ℕ) :
    askPrice fund i n = joint (y i).1 n := by
  rcases Nat.eq_zero_or_pos n with rfl|pos
  · have le := plain_lower fund i 0
    rw [endPaid,Nat.add_zero,Nat.sub_self] at le
    rw [Nat.eq_zero_of_le_zero le,D0.Shared.joint,D0.Shared.empty]
  have a := all_quotes h sharp fund i pos
  have b := sharp.exactAt (y i).1 n pos
  rw [stock,zero] at a
  have left : (askPrice fund i n:ℝ) < (joint (y i).1 n:ℝ)+1 := by linarith [a.1,b.2]
  have right : (joint (y i).1 n:ℝ) < (askPrice fund i n:ℝ)+1 := by linarith [a.2,b.1]
  have smaller : askPrice fund i n < joint (y i).1 n+1 := by exact_mod_cast left
  have larger : joint (y i).1 n < askPrice fund i n+1 := by exact_mod_cast right
  omega

theorem finite_instead (i : ℕ) :
    lateDifference fund i ↔ reveals fund i (announced fund i) := by
  refine ⟨fun yes => (test_is_complete fund i).mp yes.exists,fun hit => ?_⟩
  have pos : 0 < carryDue p r k y f (i+1) := by
    apply lt_of_le_of_ne (due_nonneg _)
    intro eq
    have high := (reveals_iff fund i _).mp hit
    exact high.ne (zero_due_exact h sharp fund eq.symm _).symm
  exact (later_prices h fund pos).mono (fun n hi => (reveals_iff fund i n).mpr hi)

theorem sufficient_test (i : ℕ) :
    (account fund).spent i () < saturation fund i ↔
    ∀ᶠ n in atTop, endOptimal fund i 1 (oneAt fund i 1 n) := by
  rw [← one_test fund h,finite_instead h sharp fund,known_test]

#print axioms D0.Origin.Path.visible_now
#print axioms D0.Origin.Path.known_test
#print axioms D0.Origin.Path.test_is_complete
#print axioms D0.Origin.Path.zero_due_exact
#print axioms D0.Origin.Path.finite_instead
#print axioms D0.Origin.Path.sufficient_test
end D0.Origin.Path
