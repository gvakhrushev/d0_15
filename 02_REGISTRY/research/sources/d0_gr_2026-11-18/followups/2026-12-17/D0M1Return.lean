import D0.Foundation.ObservableCompletionCanonicity
import D0.Foundation.FutureExecution
import Mathlib.Algebra.BigOperators.Ring.Finset
import Mathlib.LinearAlgebra.Matrix.DotProduct
import Mathlib.Data.Real.StarOrdered
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.Ring
import Mathlib.Tactic.Abel

/-! M1 applied to a fixed future profile and to the value of the physical row.
The classification of the stationary matrices is in the accompanying note. -/
namespace D0M1Return

open D0.Foundation
open D0.Foundation.EmpiricalTheoryFactorization
open D0.Foundation.ObservableCompletionCanonicity

theorem any_word (F : FutureExecution) (x y : F.State)
    (same : F.profile x = F.profile y) (w : List F.Action) :
    F.profile (F.run w x) = F.profile (F.run w y) := by
  induction w generalizing x y with
  | nil => exact same
  | cons a w ih => exact ih _ _ (F.profile_step_congr same a)

/-- Equal records of two physical mixtures, no locality of the instrument. -/
theorem two_arguments (p q q₀ q₁ q₂ rest : ℝ) (hp : p ≠ 0)
    (same : p*q + p*q₀ + rest = p*q₁ + p*q₂ + rest) :
    q = q₁ + q₂ - q₀ := by
  apply mul_left_cancel₀ hp
  linarith

theorem slots (a b c d : ℤ)
    (n : a+b+c+d=8) (l : a+b=6) (r : a+c=6)
    (noThird : a-b-c+d=0) :
    a = 4 ∧ b = 2 ∧ c = 2 ∧ d = 0 := by
  constructor
  · linarith
  constructor
  · linarith
  constructor <;> linarith

/-- All two-line fills, as opposed to a probability model for the fills. -/
theorem signed_pairs {α β : Type} (s : Finset α) (t : Finset β)
    (x : α → ℤ) (y : β → ℤ) :
    (∑ i ∈ s, ∑ j ∈ t, x i * y j) = (∑ i ∈ s, x i) * (∑ j ∈ t, y j) := by
  rw [Finset.sum_mul]
  simp_rw [Finset.mul_sum]

theorem retained_axis (q d : ℝ) (hq : q < 1) :
    (1-q)*d = 0 ↔ d = 0 := by
  simp [mul_eq_zero, sub_ne_zero.mpr hq.ne']

theorem schur_factor (z q : ℝ) :
    (1-z)*(1-z*q) + z*((1-z)*q) = 1-z := by ring

theorem order_identity (z x y : ℝ) :
    (1-z)*x*(1-z*y)-(1-z)*y*(1-z*x) = (1-z)*(x-y) := by ring

theorem schur_derivative (z q : ℝ) :
    z*(1-z) = z*((1-z)*(1-z*q) + z*((1-z)*q)) := by ring

theorem rotated_gap (q u v : ℝ) :
    2*(q+u) - ((q+u)+(q+v)) = u-v := by ring

/-- A completion can delete any collection of directions. In the actual
    application the entries index a simultaneous eigenbasis of A and Π. -/
structure Completion (ι : Type) where
  hidden : ι → Bool
  old : ι → ℝ
  fired : ι → ℝ

variable {ι : Type} [Fintype ι]

def admissible (c : Completion ι) : Prop :=
  ∀ i, 0 < c.old i ∧
    c.fired i = c.old i * (if c.hidden i then 1 else 0)

def verified (c : Completion ι) : Prop :=
  admissible c ∧ ∀ i, c.fired i = 0

def row (v : ι → ℝ) (c : Completion ι) : ℝ :=
  ∑ i, if c.hidden i then 0 else v i

theorem forced_row (v : ι → ℝ) :
    M1Forced (CompletionForcesReadout verified (row v)) (∑ i, v i) := by
  let c₀ : Completion ι := ⟨fun _ => false, fun _ => 1, fun _ => 0⟩
  have real : verified c₀ := by simp [verified, admissible, c₀]
  have equal (c : Completion ι) (hc : verified c) : row v c = ∑ i, v i := by
    apply Finset.sum_congr rfl
    intro i _
    have hi := (hc.1 i).1
    have hz := (hc.1 i).2
    rw [hc.2 i] at hz
    cases e : c.hidden i
    · simp
    · simp [e] at hz
      linarith
  rw [← equal c₀ real]
  exact constant_readout_m1_forced _ _ c₀ real
    (fun c h => (equal c h).trans (equal c₀ real).symm)

/-- Same number of hidden axes. A plus and a minus are removed on one
    completion, two plus axes on the other. The remaining rows differ. -/
def blindA : Completion (Fin 3) :=
  ⟨fun i => decide (i ≠ 1), fun _ => 1, fun i => if i ≠ 1 then 1 else 0⟩

def blindB : Completion (Fin 3) :=
  ⟨fun i => decide (i ≠ 2), fun _ => 1, fun i => if i ≠ 2 then 1 else 0⟩

def weak (c : Completion (Fin 3)) : Prop :=
  admissible c ∧ (∑ i, if c.hidden i then (1:ℕ) else 0) = 2

theorem blind_not_forced (v : Fin 3 → ℝ) (hne : v 1 ≠ v 2) :
    ¬ ∃ x, M1Forced (CompletionForcesReadout weak (row v)) x := by
  have a : weak blindA := by simp [weak, admissible, blindA, Fin.sum_univ_succ]
  have b : weak blindB := by simp [weak, admissible, blindB, Fin.sum_univ_succ]
  apply distinct_readouts_no_m1_forced _ _ a b
  simpa [row, blindA, blindB, Fin.sum_univ_succ] using hne

theorem different_sources (x y : ℝ) :
    2*x - (x-y) = x+y ∧ 2*x + (x-y) = 3*x-y := by
  constructor <;> ring

open Matrix
open scoped Matrix

section Return
variable {m n : Type} [Fintype m] [Fintype n] [DecidableEq n]

/-- §01.15 for the return channel and its positive response. -/
theorem natural_return (J : Matrix m n ℝ) (T : Matrix m m ℝ) (S : Matrix n n ℝ)
    (iso : Jᴴ * J = 1) (sym : Sᴴ = S)
    (chan : Jᴴ * T = S * Jᴴ)
    (resp : Jᴴ * (Tᴴ * T) = S * S * Jᴴ) :
    T * J = J * S ∧ Tᴴ * J = J * S := by
  have adj := congrArg (fun A => Aᴴ) chan
  simp only [conjTranspose_mul, conjTranspose_conjTranspose, sym] at adj
  refine ⟨?_, adj⟩
  let Y := T * J - J * S
  have ortho : Jᴴ * Y = 0 := by
    unfold Y
    rw [Matrix.mul_sub, ← Matrix.mul_assoc, chan, Matrix.mul_assoc,
        ← Matrix.mul_assoc Jᴴ J, iso, Matrix.one_mul, Matrix.mul_one, sub_self]
  have first : Yᴴ * (T * J) = 0 := by
    unfold Y
    rw [conjTranspose_sub, conjTranspose_mul, conjTranspose_mul, sym, Matrix.sub_mul,
        ← Matrix.mul_assoc, Matrix.mul_assoc Jᴴ, resp,
        ← Matrix.mul_assoc (S * Jᴴ), Matrix.mul_assoc S Jᴴ, chan,
        ← Matrix.mul_assoc S S, sub_self]
  have second : Yᴴ * J = 0 := by
    have h := congrArg (fun A => Aᴴ) ortho
    simpa only [conjTranspose_mul, conjTranspose_conjTranspose, conjTranspose_zero] using h
  apply sub_eq_zero.mp
  apply Matrix.conjTranspose_mul_self_eq_zero.mp
  change Yᴴ * (T * J - J * S) = 0
  rw [Matrix.mul_sub, first, ← Matrix.mul_assoc, second, Matrix.zero_mul, sub_self]

theorem port_keeps_old (J : Matrix m n ℝ) (P T : Matrix m m ℝ)
    (S R : Matrix n n ℝ) (inv : S * R = 1)
    (port : P * T = T) (ret : T * J = J * S) : P * J = J := by
  have fact : T * J * R = J := by
    rw [ret, Matrix.mul_assoc, inv, Matrix.mul_one]
  calc
    P * J = P * (T * J * R) := by rw [fact]
    _ = J := by rw [← Matrix.mul_assoc, ← Matrix.mul_assoc, port, fact]

/-- Physical coordinates after conjugating by V. The incoming and
    returning projectors are separate variables. -/
theorem two_ports (J : Matrix m n ℝ) (P Q C : Matrix m m ℝ)
    (S R : Matrix n n ℝ) (iso : Jᴴ * J = 1) (sym : Sᴴ = S)
    (inv : S * R = 1) (p : P * P = P) (q : Q * Q = Q)
    (ps : Pᴴ = P) (qs : Qᴴ = Q) (cs : Cᴴ = C) :
    (Jᴴ * (Q * C * P) = S * Jᴴ ∧
     Jᴴ * ((Q * C * P)ᴴ * (Q * C * P)) = S * S * Jᴴ) ↔
    (P * J = J ∧ Q * J = J ∧ P * C * J = J * S ∧ Q * C * J = J * S) := by
  have adj : (Q * C * P)ᴴ = P * C * Q := by
    rw [conjTranspose_mul, conjTranspose_mul, ps, cs, qs, Matrix.mul_assoc]
  constructor
  · rintro ⟨hc, hr⟩
    obtain ⟨t, u⟩ := natural_return J _ S iso sym hc hr
    rw [adj] at u
    have qj := port_keeps_old J Q (Q * C * P) S R inv
      (by rw [← Matrix.mul_assoc, ← Matrix.mul_assoc, q]) t
    have pj := port_keeps_old J P (P * C * Q) S R inv
      (by rw [← Matrix.mul_assoc, ← Matrix.mul_assoc, p]) u
    rw [Matrix.mul_assoc (Q * C), pj] at t
    rw [Matrix.mul_assoc (P * C), qj] at u
    exact ⟨pj, qj, u, t⟩
  · rintro ⟨pj, qj, u, t⟩
    have a : (Q * C * P)ᴴ * J = J * S := by
      rw [adj, Matrix.mul_assoc (P * C), qj, u]
    have b : Q * C * P * J = J * S := by
      rw [Matrix.mul_assoc (Q * C), pj, t]
    have ch := congrArg (fun A => Aᴴ) a
    have back := congrArg (fun A => Aᴴ) b
    simp only [conjTranspose_mul, conjTranspose_conjTranspose, sym] at ch back
    refine ⟨ch, ?_⟩
    rw [← Matrix.mul_assoc, conjTranspose_mul (Q * C) P,
        conjTranspose_mul Q C, back, Matrix.mul_assoc, ch, ← Matrix.mul_assoc S S]

theorem paid_return (d b p q x y price : ℝ) :
    (d-p)*price + x + (y+(b-q)*price) + q*price =
      (d-p+b)*price + x + y := by ring

/-- Accessible histories with a positive central answer and at least
    one successful endpoint. No decoder or orientation is preselected. -/
theorem blind_comparison (live : Bool → Bool → Bool → Bool → Prop)
    (base : live true true true true)
    (active : ∀ a e u v, live a e u v → a = true ∨ e = true)
    (left : ∀ a e u v, live a e u v → a = true → u = true)
    (right : ∀ a e u v, live a e u v → e = true → v = true) :
    (∃ read : Bool → Bool → Bool, ∀ a e u v, live a e u v →
        read u v = (a != e)) ↔
      (¬live true false true true ∧ ¬live false true true true) := by
  constructor
  · rintro ⟨read, reread⟩
    have same := reread _ _ _ _ base
    constructor
    · intro h
      have diff := reread _ _ _ _ h
      rw [same] at diff
      contradiction
    · intro h
      have diff := reread _ _ _ _ h
      rw [same] at diff
      contradiction
  · rintro ⟨no₁, no₂⟩
    refine ⟨fun u v => u != v, ?_⟩
    intro a e u v h
    have ha := active a e u v h
    have hu := left a e u v h
    have hv := right a e u v h
    cases a <;> cases e <;> cases u <;> cases v <;>
      simp_all

/-- Summing over forgotten outcomes preserves every transmitted sector,
    independently of the angles on its orthogonal complement. -/
theorem forgotten_sector [DecidableEq m] (P H : Matrix m m ℝ)
    (pp : P * P = P) (ph : P * H = H) (hp : H * P = H) :
    P * (1-H) * P + (1-P) * (1-H) * (1-P) = 1-H := by
  have cut : (1-P) * (1-H) = 1-P := by
    rw [Matrix.mul_sub, Matrix.mul_one, Matrix.sub_mul, Matrix.one_mul,
        ph, sub_self, sub_zero]
  have idem : (1-P) * (1-P) = 1-P := by
    rw [Matrix.mul_sub, Matrix.mul_one, Matrix.sub_mul, Matrix.one_mul,
        pp, sub_self, sub_zero]
  rw [cut, idem, Matrix.mul_sub, Matrix.mul_one, ph, Matrix.sub_mul, pp, hp]
  abel

theorem reverse_chain (x y b r price : ℝ) :
    x + (y+(b-r)*price) + r*price = b*price+x+y := by ring

end Return

end D0M1Return
