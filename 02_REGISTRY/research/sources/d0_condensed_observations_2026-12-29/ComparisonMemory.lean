import ArchiveReadiness
import Mathlib.Tactic.FinCases
import Mathlib.Data.Fintype.Sum

/-!
Memory in the single comparison of ONE_COMPARISON_RU.md. A state has a
residual relation on all pairs of unread tails. Only its FOUR corner
values are needed to separate the five compulsory classes. A second
test distinguishes the phases of a deterministic controller within
each contact class. No estimates on the number of microscopic states
or on the physical price of a register are assumed.
-/

namespace D0.ComparisonMemory
open D0.Condensed.Records

noncomputable section

abbrev Pattern := Bool × Bool × Bool × Bool

open scoped Classical in
def corners (R : History → History → Prop) : Pattern :=
  (decide (R allA allA), decide (R allA allB),
   decide (R allB allA), decide (R allB allB))

def pending : Fin 3 → History → History → Prop :=
  ![fun s t => z s = z t, fun s t => z (put true s) = z t,
    fun s t => z (put false s) = z t]

def contact (a : Bool) (s t : History) : Prop :=
  if a then z s = 1 ∧ z t = 0 else z s = 0 ∧ z t = 1

/-- The normalized first disagreement is PA versus PB.
Its only possible equal value is the common endpoint. -/
theorem meet (s t : History) :
    z (put true s) = z (put false t) ↔ contact true s t := by
  simp only [z_A, z_B, contact, if_true]
  constructor
  · intro eq
    have l := mul_le_of_le_one_right r_pos.le (z_le_one s)
    have nonneg := mul_nonneg (sq_nonneg r) (z_nonneg t)
    have right : r^2 * z t = 0 := by linarith
    exact ⟨mul_left_cancel₀ r_pos.ne' (by linarith),
      (mul_eq_zero.mp right).resolve_left (pow_ne_zero 2 r_pos.ne')⟩
  · rintro ⟨a,b⟩
    rw [a,b]
    ring

private def shape : Fin 3 ⊕ Bool → Pattern
  | .inl i => ![(true,false,false,true), (true,false,false,false),
      (false,false,false,true)] i
  | .inr true => (false,false,true,false)
  | .inr false => (false,true,false,false)

theorem first_three (i : Fin 3) :
    corners (pending i) = shape (.inl i) := by
  have a : z (put true allA) = 0 := by rw [z_A, z_allA, mul_zero]
  have b : z (put true allB) = r := by rw [z_A, z_allB, mul_one]
  have c : z (put false allA) = r := by rw [z_B, z_allA, mul_zero, add_zero]
  have d : z (put false allB) = 1 := by rw [z_B, z_allB, mul_one, r_law]
  have nz := r_pos.ne'
  have no := r_lt.ne
  generalize r = p at b c nz no
  fin_cases i <;> simp [corners, pending, shape, -z_A, -z_B, a, b, c, d, nz, no]

theorem last_two (a : Bool) :
    corners (contact a) = shape (.inr a) := by
  cases a <;> simp [contact, corners, shape]

private theorem unique_shape : Function.Injective shape := by
  intro i j
  rcases i with i|a <;> rcases j with j|b
  · fin_cases i <;> fin_cases j <;> decide
  · fin_cases i <;> cases b <;> decide
  · cases a <;> fin_cases j <;> decide
  · cases a <;> cases b <;> decide

variable {Q : Type*}

/-- These are actual reachable states of the controller. The hypotheses
only need the residual tests on four constant pairs of tails. -/
theorem capacity [Fintype Q] (R : Q → History → History → Prop)
    (p : Fin 3 → Q) (hp : ∀ i, corners (R (p i)) = corners (pending i))
    {n : ℕ} (f : Bool → Fin n → Q)
    (hf : ∀ a k, corners (R (f a k)) = corners (contact a))
    (distinct : ∀ a, Function.Injective (f a)) :
    3 + 2*n ≤ Fintype.card Q := by
  let lab : Fin 3 ⊕ (Bool × Fin n) → Fin 3 ⊕ Bool :=
    Sum.elim Sum.inl (fun z => Sum.inr z.1)
  let enc : Fin 3 ⊕ (Bool × Fin n) → Q := Sum.elim p (fun z => f z.1 z.2)
  have profile (x) : corners (R (enc x)) = shape (lab x) := by
    rcases x with i|⟨a,k⟩
    · exact (hp i).trans (first_three i)
    · exact (hf a k).trans (last_two a)
  have inj : Function.Injective enc := by
    intro i j eq
    have same := unique_shape ((profile i).symm.trans
      ((congrArg (fun q => corners (R q)) eq).trans (profile j)))
    rcases i with i|⟨a,k⟩ <;> rcases j with j|⟨b,l⟩ <;> simp [lab] at same
    · rw [same]
    · subst b
      rw [distinct a (show f a k = f a l from eq)]
  simpa using Fintype.card_le_of_injective enc inj

/-- Each contact orientation requires at least one state for each input.
Swapping the original lines, if needed, makes the first read be on line 1. -/
theorem seven [Fintype Q] (R : Q → History → History → Prop)
    (p : Fin 3 → Q) (hp : ∀ i, corners (R (p i)) = corners (pending i))
    (f : Bool → Fin 2 → Q) (hf : ∀ a k, corners (R (f a k)) = corners (contact a))
    (line : Q → Fin 2) (hl : ∀ a k, line (f a k) = k) :
    7 ≤ Fintype.card Q :=
  capacity R p hp f hf (fun a => Function.LeftInverse.injective (hl a))

/-- On a true touching pair the remaining letters are always B and A.
The choice of the next state is deterministic. Balance increases by two
for a left read or a wasted tick, decreases by one for a right read.
This is the change in (left length - right length + 2 * wastes). -/
structure Run (Q : Type*) where
  q : ℕ → Q
  next : Q → Q
  step : ∀ n, q (n+1) = next (q n)
  w : Q → ℤ
  letters : ∀ a, w a = 2 ∨ w a = -1
  b : ℕ → ℤ
  change : ∀ n, b (n+1) = b n + w (q n)
  bound : ℕ
  low : ∀ n, -(bound : ℤ) ≤ b n
  high : ∀ n, b n ≤ (bound : ℤ)

theorem Run.no_two (a : Run Q) (n : ℕ) : a.q n ≠ a.q (n+2) := by
  intro e
  let v := a.w (a.q n) + a.w (a.q (n+1))
  have jump (k : ℕ) : a.q (n+2*k) = a.q n ∧
      a.b (n+2*k) = a.b n + (k : ℤ)*v := by
    induction k with
    | zero => simp
    | succ k ih =>
      rw [show n+2*(k+1) = n+2*k+1+1 by omega]
      have u : a.q (n+2*k+1) = a.q (n+1) := by rw [a.step, ih.1, ← a.step]
      constructor
      · rw [a.step, u, ← a.step]
        exact e.symm
      · rw [a.change, a.change, u, ih.2, ih.1, Nat.cast_succ]
        dsimp [v]
        ring
  let k := a.bound+a.bound+1
  have up := a.high (n+2*k)
  have down := a.low (n+2*k)
  rw [(jump k).2] at up down
  have base := a.low n
  have top := a.high n
  dsimp [k,v] at up down
  rcases a.letters (a.q n) with e0|e0 <;> rcases a.letters (a.q (n+1)) with e1|e1 <;>
    rw [e0,e1] at up down <;> omega

theorem Run.three (a : Run Q) : Function.Injective (fun i : Fin 3 => a.q i.val) := by
  have one (n : ℕ) : a.q n ≠ a.q (n+1) := by
    intro eq
    apply a.no_two n
    exact eq.trans ((a.step n).trans ((congrArg a.next eq).trans (a.step (n+1)).symm))
  have h01 := one 0
  have h12 := one 1
  have h02 := a.no_two 0
  intro i j
  fin_cases i <;> fin_cases j <;>
    simp [h01, h12, h02, Ne.symm h01, Ne.symm h12, Ne.symm h02]

theorem nine [Fintype Q] (R : Q → History → History → Prop)
    (p : Fin 3 → Q) (hp : ∀ i, corners (R (p i)) = corners (pending i))
    (a : Bool → Run Q)
    (hf : ∀ e k, corners (R ((a e).q k)) = corners (contact e)) :
    9 ≤ Fintype.card Q :=
  capacity R p hp (fun e (i : Fin 3) => (a e).q i.val)
    (fun e i => hf e i.val) (fun e => (a e).three)

namespace Agenda

/-- Index n corresponds to precision H=n+1. d n = K_H - 2H. The two
adversarial necessary conditions are proved in ONE_COMPARISON_RU §3.
The two three-letter orders in §5b realize the efficient profiles. -/
def Admits (d : ℕ → ℕ) : Prop :=
  (∀ n, 3 ≤ d n) ∧ (∀ n, d (n+1) = 3 → 5 ≤ d n)

def Independent (f : ℕ → ℕ) : Prop :=
  (∀ n, f n + f (n+1) ≤ 1) ∧ f 0 + f 1 = 1

def bill (f : ℕ → ℕ) (n : ℕ) : ℕ := 4 + f (n+1) - f n

def Efficient (d : ℕ → ℕ) : Prop :=
  Admits d ∧ ∀ e, Admits e → (∀ n, e n ≤ d n) → e = d

def priority (d : ℕ → ℕ) : ℕ → ℕ
  | 0 => if d 1 = 3 then 0 else 1
  | n+1 => if d (n+1) = 3 then 1 else 0

theorem project {d} (h : Admits d) :
    Independent (priority d) ∧ ∀ n, bill (priority d) n ≤ d n := by
  obtain ⟨lb,prev⟩ := h
  constructor
  · constructor
    · intro n
      cases n with
      | zero => simp [priority]; split <;> decide
      | succ n =>
        have := prev (n+1)
        simp only [priority]
        split_ifs <;> omega
    · simp [priority]; split <;> decide
  · intro n
    have a := lb n
    have b := prev n
    unfold bill
    cases n <;> simp only [priority] at * <;> split_ifs <;> omega

theorem exact_frontier (d : ℕ → ℕ) :
    Efficient d ↔ ∃ f, Independent f ∧ d = bill f := by
  constructor
  · rintro ⟨hd,minimal⟩
    obtain ⟨hf,le⟩ := project hd
    refine ⟨priority d,hf,(minimal _ ?_ le).symm⟩
    constructor
    · intro n
      have := hf.1 n
      unfold bill
      omega
    · intro n
      have hnow := hf.1 n
      have hnext := hf.1 (n+1)
      unfold bill
      omega
  · rintro ⟨f,⟨h,first⟩,rfl⟩
    constructor
    · constructor
      · intro n
        have := h n
        unfold bill
        omega
      · intro n
        have hn := h n
        have hn' := h (n+1)
        unfold bill
        omega
    · rintro e ⟨floor,trade⟩ le
      funext n
      apply le_antisymm (le n)
      have lo := floor n
      have now := h n
      by_cases fast : f (n+1) = 1
      · have u := h (n+1)
        have v := le (n+1)
        have follow := trade n
        have base := floor (n+1)
        unfold bill at *
        omega
      cases n with
      | zero =>
        change f 1 ≠ 1 at fast
        change 4 + f 1 - f 0 ≤ _
        omega
      | succ n =>
        have u := le n
        have v := floor (n+1)
        have w := trade n
        have := h n
        unfold bill at *
        omega

theorem cancellation (f : ℕ → ℕ) (h : Independent f) (n : ℕ) :
    (∑ j ∈ Finset.range n, bill f j) + f 0 = 4*n + f n := by
  induction n with
  | zero => simp
  | succ n ih =>
    rw [Finset.sum_range_succ]
    have := h.1 n
    have eq : bill f n = 4 + f (n+1) - f n := rfl
    omega

end Agenda

#print axioms Agenda.exact_frontier
#print axioms Agenda.cancellation

#print axioms meet
#print axioms seven
#print axioms nine

end
end D0.ComparisonMemory
