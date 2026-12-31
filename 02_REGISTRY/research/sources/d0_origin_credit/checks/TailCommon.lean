import TailQuote

/-!
One common absolute deadline certifies every intermediate price.
The order passed across a cut is always the old two-slot order, with
the unused work retained. A common budget is never charged twice.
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

/-- All the forecast totals refer to the same absolute end i+d+n. -/
def closesTogether (fund : Funded y f) (i d n : ℕ) :=
  ∀ j ≤ d, closedBill fund (i+j) (d-j) n = closedBill fund i d n

variable (fund : Funded y f)
include fund

theorem forward_closed (i d n : ℕ) :
    closedBill fund i d n ≤ closedBill fund (i+d) 0 n := by
  obtain ⟨t,le,hit⟩ := inherited_charge fund i (d+n)
  rw [closedBill,askPrice,hit,closedBill,zero_add,askPrice]
  rw [show i-t+(d+n) = i+d-t+n by omega]
  exact inherited_bound fund (show t ≤ i+d by omega) n

theorem common_close_at (i d n : ℕ) :
    closesTogether fund i d n ↔ closedBill fund (i+d) 0 n = closedBill fund i d n := by
  constructor
  · intro yes
    simpa only [Nat.sub_self] using yes d le_rfl
  intro eq j le
  have lo := forward_closed fund i j (d-j+n)
  have hi := forward_closed fund (i+j) (d-j) n
  rw [show i+j+(d-j) = i+d by omega,eq] at hi
  rw [closedBill,show j+(d-j+n) = d+n by omega,closedBill,zero_add] at lo
  exact le_antisymm hi lo

theorem read_costs {i d n : ℕ} (hit : closesTogether fund i d n)
    {j l : ℕ} (within : j+l ≤ d) :
    askPrice fund (i+j) (d-j+n) =
      endPaid f (i+j) l + askPrice fund (i+j+l) (d-(j+l)+n) := by
  have eq := (hit j (by omega)).trans (hit (j+l) within).symm
  rw [closedBill,closedBill,← Nat.add_assoc i j l] at eq
  have above := funded_mono fund (Nat.le_add_right (i+j) l)
  unfold endPaid
  omega

theorem together_iff (h : Scale p r k) (i d : ℕ) :
    (∀ᶠ n in atTop, closesTogether fund i d n) ↔ stableSpan p r k y f i d := by
  simp_rw [common_close_at fund]
  exact law_at_cut h fund i d

theorem common_payment (i : ℕ) {d n : ℕ} (hit : closesTogether fund i d n)
    {j l : ℕ} (within : j+l ≤ d) (pos : 0 < l) :
    endOptimal fund (i+j) l (oneAt fund (i+j) l (d-(j+l)+n)) := by
  apply (single_criterion fund _ _ pos).mpr
  right
  have eq := read_costs fund hit within
  have above := funded_mono fund (Nat.le_add_right (i+j) l)
  rw [closedBill,zero_add,closedBill,show l+(d-(j+l)+n) = d-j+n by omega,eq,endPaid]
  omega

#print axioms D0.Origin.Path.forward_closed
#print axioms D0.Origin.Path.common_close_at
#print axioms D0.Origin.Path.read_costs
#print axioms D0.Origin.Path.together_iff
#print axioms D0.Origin.Path.common_payment
end D0.Origin.Path
