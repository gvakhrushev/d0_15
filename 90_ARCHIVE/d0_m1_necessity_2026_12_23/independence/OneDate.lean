import BorrowedPair
import AtTheCut

/-! Keep just the probability of a single earlier outcome for the
less probable old input. Its coefficient is the larger of the two in
the detail row. All other outgoing amplitudes may be unknown. -/
namespace D0.Independent
open Finset D0.GRFinish Paths
noncomputable section

namespace Joint
variable {X E : Type} [Fintype X] [NormedAddCommGroup E] [InnerProductSpace ℝ E]

theorem capacity (w : X → ℝ) (f : X → E) (pay : total f ≤ 1) :
    ‖coherent w f‖^2 ≤ ∑ x, w x ^ 2 := by
  have c := sum_mul_sq_le_sq_mul_sq univ (fun x => |w x|) (fun x => ‖f x‖)
  simp only [sq_abs] at c
  have a := norm_sum_le univ (fun x => w x • f x)
  simp only [norm_smul,Real.norm_eq_abs] at a
  exact (pow_le_pow_left₀ (norm_nonneg _) a 2).trans (c.trans
    (mul_le_of_le_one_right (sum_nonneg fun _ _ => sq_nonneg _) pay))

theorem sharp (w : X → ℝ) (live : 0 < ∑ x, w x ^ 2) :
    ∃ f : X → ℝ, total f = 1 ∧ ‖coherent w f‖^2 = ∑ x, w x ^ 2 := by
  let b := Real.sqrt (∑ x, w x ^ 2)
  have positive : 0 < b := Real.sqrt_pos.2 live
  have sq : b^2 = ∑ x, w x ^ 2 := Real.sq_sqrt live.le
  refine ⟨fun x => w x / b,?_,?_⟩
  · simp only [total,Real.norm_eq_abs,sq_abs,div_pow,← sum_div,← sq]
    exact div_self (pow_ne_zero _ positive.ne')
  · simp only [coherent,smul_eq_mul,← mul_div_assoc,← pow_two,← sum_div,Real.norm_eq_abs,sq_abs]
    rw [← sq,pow_two b,mul_div_cancel_right₀ _ positive.ne',pow_two b]

end Joint

namespace Block.Circuit
variable {I E : Type} {q : I → Reading} {b : Block q} {p : ∀ j, Order (q j)}
    (u : Circuit b p)

/-- A label may be either Bool. The older letter has odds t:1 against
its alternative, with t < 1 in the application. The clock may carry
an arbitrary independent scale (the factor on a P or Q output). -/
structure Row (u : Circuit b p) where
  t : ℝ
  rare : 0 < t ∧ t < 1
  read : Bool → ℝ
  fixed : read b.old ≠ 0
  ratio : read (!b.old)^2 = t * read b.old^2
  unit : ∑ x, (u.paid.weight b.old x)^2 = 1
  mass : ∀ x,
    (u.paid.weight (u.paid.step (b.old,x)).1 (u.paid.step (b.old,x)).2)^2 =
    (if (u.paid.step (b.old,x)).1 = b.old then 1 else t) * u.paid.weight b.old x ^ 2

/-- These assumptions are on full end records. In particular they do
not require that the issued old name survives the permutation. -/
def fromPrices (π : Bool → ℝ) (pos : ∀ i, 0 < π i)
    (rare : π b.old < π (!b.old)) (read : Bool → ℝ) (scale : 0 < read b.old ^ 2)
    (detail : read (!b.old)^2 * π (!b.old) = read b.old^2 * π b.old)
    (unit : ∑ x, u.paid.weight b.old x ^ 2 = 1)
    (full : ∀ x, let y := u.paid.step (b.old,x)
                 π y.1 * u.paid.weight y.1 y.2 ^ 2 = π b.old * u.paid.weight b.old x ^ 2) :
    Row u where
  t := π b.old / π (!b.old)
  rare := ⟨div_pos (pos _) (pos _),(div_lt_one (pos _)).mpr rare⟩
  read := read
  fixed := by exact fun e => by simp [e] at scale
  ratio := by
    rw [div_mul_eq_mul_div,mul_comm (π b.old)]
    exact (eq_div_iff (pos _).ne').mpr detail
  unit := unit
  mass x := by
    have move := full x
    dsimp only at move
    split
    · rename_i same
      rw [same] at move
      rw [one_mul,same]
      exact mul_left_cancel₀ (pos b.old).ne' move
    · rename_i ne
      have alt : (u.paid.step (b.old,x)).1 = !b.old := by
        cases h : b.old <;> cases k : (u.paid.step (b.old,x)).1 <;> simp_all only
          [Bool.not_false,Bool.not_true,Bool.false_eq_true,Bool.true_eq_false]
      rw [alt] at move
      rw [alt,div_mul_eq_mul_div,eq_div_iff (pos _).ne',mul_comm]
      exact move

namespace Row
variable {u} (r : Row u)

def coeff (x : b.X) :=
  let y := u.paid.step (b.old,x)
  r.read y.1 * u.paid.weight y.1 y.2

def loss (x : b.X) :=
  if (u.paid.step (b.old,x)).1 = b.old then (0 : ℝ) else (u.paid.weight b.old x)^2

theorem power (x : b.X) : (r.coeff x)^2 =
    r.read b.old ^ 2 * ((u.paid.weight b.old x)^2 - (1-r.t^2)*loss (u := u) x) := by
  simp only [coeff,loss,mul_pow,r.mass]
  split
  · rename_i e
    rw [e]
    ring
  · rename_i e
    have alt : (u.paid.step (b.old,x)).1 = !b.old := by
      cases h : b.old <;> cases k : (u.paid.step (b.old,x)).1 <;> simp_all only
        [Bool.not_false,Bool.not_true,Bool.false_eq_true,Bool.true_eq_false]
    rw [alt,r.ratio]
    ring

theorem exact_capacity :
    (∑ x, r.coeff x ^ 2) = r.read b.old^2 *
       (1 - (1-r.t^2) * ∑ x, loss (u := u) x) := by
  simp only [r.power,← mul_sum,sum_sub_distrib,r.unit]

variable [NormedAddCommGroup E] [InnerProductSpace ℝ E]

theorem bound (f : b.X → E) (pay : Joint.total f ≤ 1) :
    ‖Joint.coherent r.coeff f‖^2 ≤ r.read b.old^2 *
       (1 - (1-r.t^2) * ∑ x, loss (u := u) x) :=
  (Joint.capacity r.coeff f pay).trans_eq r.exact_capacity

theorem determines (f : b.X → E) (pay : Joint.total f ≤ 1)
    (old : r.read b.old^2 ≤ ‖Joint.coherent r.coeff f‖^2) :
    ∀ j, (p j).good := by
  have t := r.rare
  have small : 0 < 1-r.t^2 := by nlinarith
  have z := le_of_mul_le_mul_left (show r.read b.old^2 * 1 ≤ r.read b.old^2 *
      (1 - (1-r.t^2) * ∑ x, loss (u := u) x) by
    rw [mul_one]; exact old.trans (r.bound f pay)) (sq_pos_of_ne_zero r.fixed)
  have null : ∑ x, loss (u := u) x = 0 := by
    have nn : 0 ≤ ∑ x, loss (u := u) x := sum_nonneg fun _ _ => by
      unfold loss; split <;> positivity
    exact le_antisymm (le_of_mul_le_mul_left (by rw [mul_zero]; linarith) small) nn
  rw [sum_eq_zero_iff_of_nonneg fun _ _ => by unfold loss; split <;> positivity] at null
  apply u.full.mp
  intro x
  by_contra ne
  simpa [loss,ne,u.paid.live] using null x (mem_univ _)

end Row
end Block.Circuit
end
end D0.Independent
