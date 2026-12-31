import RoundPlain

/-!
Protect only the positive attainability questions at the final cut.
For a proposed bill, preserving every sufficiently late answer is
as strong as preserving all horizons. The proof first rules out a
cheaper competitor without needing the exact rounding input.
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

variable {b : ℕ}

def coversLate (fund : Funded y f) (i d b : ℕ) :=
  ∀ᶠ n in atTop, askPrice fund i (d+n) ≤ b + askPrice fund (i+d) n

theorem late_lower_bound (h : Scale p r k) (fund : Funded y f) (ok : coversLate fund i d b) :
    (endPaid f i d:ℝ)-b ≤ increase p r k y f i d := by
  by_contra! less
  let v := (endPaid f i d:ℝ)-b
  have low : ∀ᶠ n in atTop, v ≤ diff (closedBill fund (i+d) 0) (closedBill fund i d) n := by
    filter_upwards [ok] with n le
    have cur : (askPrice fund i (d+n):ℝ) ≤ b + (askPrice fund (i+d) n:ℝ) := by exact_mod_cast le
    rw [diff,closedBill,closedBill,Nat.zero_add,Nat.cast_add,Nat.cast_add]
    unfold v endPaid
    rw [Nat.cast_sub (funded_mono fund (Nat.le_add_right i d))]
    linarith
  obtain ⟨n,bad,pos⟩ := ((below (f:=fun _ => v) low (full_change h fund i d) less).and
    (eventually_gt_atTop 0)).exists
  rw [mean,D0.Far.ledger,Finset.sum_const,Finset.card_range,nsmul_eq_mul,
    div_lt_iff₀ (by positivity : (0:ℝ) < n),mul_comm] at bad
  exact lt_irrefl _ bad

theorem fits_after (h : Scale p r k) (sharp : SharpPrices p r k) (fund : Funded y f)
    (pos : 0 < d) (low : (endPaid f i d:ℝ)-b ≤ increase p r k y f i d) :
    fitsEnd fund i d (terminalOffers fund i d) b := by
  have plain : askPrice fund i d ≤ b := by
    have gap := (plain_room h sharp fund i pos).2
    have stockPos := (stock_bounds h sharp fund (i+d)).1
    have lt : (askPrice fund i d:ℝ) < b+1 := by linarith
    have cut : askPrice fund i d < b+1 := by exact_mod_cast lt
    omega
  refine ⟨plain,?_⟩
  intro n c yes
  change askPrice fund (i+d) n ≤ c at yes
  rcases Nat.eq_zero_or_pos n with rfl|nz
  · exact le_trans plain (Nat.le_add_right b _)
  have left := (all_quotes h sharp fund i (show 0 < d+n by omega)).1
  have right := (all_quotes h sharp fund (i+d) nz).2
  have flow := stock_flow h fund i d
  rw [Nat.cast_add] at left
  have lt : (askPrice fund i (d+n):ℝ) < b+(askPrice fund (i+d) n:ℝ)+1 := by linarith
  have hit : askPrice fund i (d+n) < b + askPrice fund (i+d) n + 1 := by exact_mod_cast lt
  omega

theorem late_iff_all (h : Scale p r k) (sharp : SharpPrices p r k) (fund : Funded y f)
    (pos : 0 < d) (b : ℕ) :
    fitsEnd fund i d (terminalOffers fund i d) b ↔ coversLate fund i d b := by
  refine ⟨fun ok => Eventually.of_forall (fun n => ok.2 n _ le_rfl),?_⟩
  exact fun yes => fits_after h sharp fund pos (late_lower_bound h fund yes)

#print axioms D0.Origin.Path.late_lower_bound
#print axioms D0.Origin.Path.fits_after
#print axioms D0.Origin.Path.late_iff_all
end D0.Origin.Path
