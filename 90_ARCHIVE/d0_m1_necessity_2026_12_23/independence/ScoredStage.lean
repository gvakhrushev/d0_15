import Carried
import Ledger

/-! The endpoints of a signed change can fail the intermediate
check and still be charged. The terminal question on the same
word tests the tariff there. The selected central run has exactly
one of these bills. -/
namespace D0.Independent.Echo.Born
open D0.GRFinish Finset Filter Topology
noncomputable section

variable {I : Type} {q : I → Reading}

structure Session (q : I → Reading) where
  b : Issue q
  card : Borrow b
  paid : Carried card
  order : ∀ i, Order (q i)

namespace Session
variable (e : Session q)
def passes := e.paid.accepts e.order

theorem correct (ok : e.passes) : ∀ j, (q j).possible :=
  fun j => (order_iff _).mp ⟨e.order j,((e.paid.holds _).mp ok).2 j⟩

theorem lift (endPaid : e.paid.pays)
    (frozen : ∀ j, (q j).possible → (e.order j).good)
    (fits : ∀ j, (q j).possible) : e.passes :=
  (e.paid.holds _).mpr ⟨e.paid.expenses.mp endPaid,fun j => frozen j (fits j)⟩

end Session

variable {F : Family}

/-- Only a frequency on an actual calibrated reference event.
The reference rate is calculated on the input law including all
failure histories. There is no equality of prices in the input. -/
structure Receipt (d : Bill) where
  test : Stop d
  room : test.initial < 1
  repeated : test.passes test.initial

namespace Receipt
variable {d : Bill} (r : Receipt d)

include r in
theorem charge : d.calibrated :=
  ((r.test.exact r.test.initial r.room le_rfl).mp r.repeated).1

include r in
theorem observed : Readings d := by
  have h := d.calibrated_readings r.charge
  exact .literal (fun t x => (r.charge.2 t x).1.le) h.1.le h.2.ge

end Receipt

structure Tested (F : Family) (t : F.Tape) (n : ℕ) where
  account : Account (F.stage t n)
  receipts : ∀ i j, Receipt (account.bill i j)
  trial : Session (Execution.ask F t n)
  common : ∃ i j, trial.paid.bill = account.bill i j
  index : account.I ≃ Execution.Idx F t n
  row : ∀ i, Probe (account.side i * account.K i / account.U)
  matched : ∀ i, (row i).q = Execution.ask F t n (index i)

namespace Tested
variable {t : F.Tape} {n : ℕ} (a : Tested F t n)

def price : Price (F.stage t n) :=
  ⟨a.account,fun i j => (a.receipts i j).observed⟩

theorem charged : a.trial.paid.pays := by
  obtain ⟨i,j,same⟩ := a.common
  apply a.trial.paid.expenses.mpr
  rw [same]
  exact (a.receipts i j).charge

def allowance := ∑ i, a.price.weight * (a.row i).τ * ‖a.account.coordinate i‖

theorem bound (fit : ∀ i, (Execution.ask F t n i).possible) :
    ‖(F.stage t n).normalized‖ ≤ a.price.response.tail + a.allowance := by
  rw [a.price.response.expand]
  refine (norm_add_le _ _).trans (add_le_add le_rfl ((norm_sum_le _ _).trans ?_))
  apply sum_le_sum
  intro i _
  have h : (a.row i).q.possible := (a.matched i).symm ▸ fit (a.index i)
  have w := a.price.response.strict i
  rw [norm_smul,Real.norm_eq_abs,abs_mul,abs_neg,abs_of_pos w]
  exact mul_le_mul_of_nonneg_right
    (mul_le_mul_of_nonneg_left ((a.row i).exact.mp h) w.le) (norm_nonneg _)

end Tested
end
end D0.Independent.Echo.Born
