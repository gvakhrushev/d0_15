import GRFinish
import D0.Foundation.VerifiabilityNecessity

/-!
A frequency at the complementary output of the two occupied switches.
The physical identification of the trials is separate from the finite proof.
-/

namespace D0.Independent
open D0GRExecution D0.GRFinish

noncomputable section

def bit (b : Bool) : ℝ := if b then 1 else 0

/-- A common alphabet, with arbitrary positive laws in the two preparations.
Even conditional independence given a hidden register is not required. -/
structure Input where
  X : Type
  [finite : Fintype X]
  mass : Bool → X → ℝ
  fresh : Bool → X → Bool
  support : ∀ a x, 0 < mass a x
  total : ∀ a, ∑ x, mass a x = 1
  baseline : ∑ x, mass true x * bit (fresh true x) =
             ∑ x, mass false x * bit (fresh false x)

attribute [instance] Input.finite

namespace Input
variable (d : Input)

abbrev Output := Bool → d.X → Bool × Bool

def mean (out : d.Output) (a : Bool) :=
  ∑ x, d.mass a x * bit (out a x).2

def loss (out : d.Output) (a : Bool) :=
  ∑ x, d.mass a x * bit ((out a x).1 != a)

def gap (out : d.Output) := d.mean out true - d.mean out false

/-- This condition is a conservation law on two letters. It does not require
a decoder or a measurement of the old letter during the first pass. -/
def conserved (out : d.Output) :=
  ∀ a x, bit (out a x).1 + bit (out a x).2 = bit a + bit (d.fresh a x)

theorem balance (out : d.Output) (h : d.conserved out) :
    d.gap out = d.loss out true + d.loss out false := by
  have ht (x : d.X) : bit (out true x).2 =
      bit (d.fresh true x) + bit ((out true x).1 != true) := by
    have e := h true x
    cases eq : (out true x).1 <;> simp [eq,bit] at e ⊢ <;> linarith
  have hf (x : d.X) : bit (out false x).2 =
      bit (d.fresh false x) - bit ((out false x).1 != false) := by
    have e := h false x
    cases eq : (out false x).1 <;> simp [eq,bit] at e ⊢ <;> linarith
  simp only [gap, mean, loss, ht, hf, mul_add, mul_sub, Finset.sum_add_distrib,
    Finset.sum_sub_distrib, d.baseline]
  ring

theorem loss_nonneg (out : d.Output) (a : Bool) : 0 ≤ d.loss out a := by
  apply Finset.sum_nonneg
  exact fun x _ => mul_nonneg (d.support a x).le (by unfold bit; split <;> norm_num)

theorem gap_zero (out : d.Output) (h : d.conserved out) :
    d.gap out = 0 ↔ ∀ a x, (out a x).1 = a := by
  rw [d.balance out h]
  have one (a) : d.loss out a = 0 ↔ ∀ x, (out a x).1 = a := by
    have pos (x : d.X) (_ : x ∈ Finset.univ) :
        0 ≤ d.mass a x * bit ((out a x).1 != a) :=
      mul_nonneg (d.support a x).le (by unfold bit; split <;> norm_num)
    rw [loss, Finset.sum_eq_zero_iff_of_nonneg pos]
    simp [bit, (d.support _ _).ne']
  rw [add_eq_zero_iff_of_nonneg (d.loss_nonneg out true) (d.loss_nonneg out false),
    one, one]
  simp [and_comm]

/-- Columns are probabilities of one event of any subsequent question.
The conditional channel may be stochastic, but cannot read a by a side wire. -/
def reply (out : d.Output) (k : Bool → ℝ) (a : Bool) :=
  ∑ x, d.mass a x * k (out a x).2

theorem channel (out : d.Output) (k : Bool → ℝ) :
    d.reply out k true - d.reply out k false = (k true - k false) * d.gap out := by
  have e (a) : d.reply out k a = k false + (k true - k false) * d.mean out a := by
    have aff (b) : k b = k false + (k true - k false) * bit b := by
      cases b <;> simp [bit]
    calc
      _ = ∑ x, (d.mass a x * k false +
          (k true - k false) * (d.mass a x * bit (out a x).2)) := by
        apply Finset.sum_congr rfl
        intro x _
        rw [aff (out a x).2]
        ring
      _ = _ := by
        rw [Finset.sum_add_distrib, ← Finset.sum_mul, ← Finset.mul_sum, d.total]
        simp [mean]
  rw [e, e, gap]
  ring

def uses (out : d.Output) :=
  ∃ k : Bool → ℝ, (∀ b, k b ∈ Set.Icc (0 : ℝ) 1) ∧ k true ≠ k false ∧
    d.reply out k true = d.reply out k false

theorem independent_iff (out : d.Output) (h : d.conserved out) :
    d.uses out ↔ ∀ a x, (out a x).1 = a := by
  rw [← d.gap_zero out h]
  constructor
  · rintro ⟨k, _, sep, eq⟩
    have z := (d.channel out k).symm.trans (sub_eq_zero.mpr eq)
    exact (mul_eq_zero.mp z).resolve_left (sub_ne_zero.mpr sep)
  · intro z
    exact ⟨bit, fun b => by cases b <;> norm_num [bit], by norm_num [bit],
      sub_eq_zero.mp (by rw [channel, z, mul_zero])⟩

/-- Book 00 §00.3c for the two binary records. Use any nondegenerate
frequency u of the preparation 1. No numerical Golden ratio is required. -/
theorem defect (out : d.Output) (u : ℝ) :
    let x := d.mean out true
    let y := d.mean out false
    let z := u*x+(1-u)*y
    (u*x-u*z)^2+(u*(1-x)-u*(1-z))^2+((1-u)*y-(1-u)*z)^2+
      ((1-u)*(1-y)-(1-u)*(1-z))^2 = 4*(u*(1-u)*d.gap out)^2 := by
  dsimp only [gap]
  ring

end Input
end
end D0.Independent
