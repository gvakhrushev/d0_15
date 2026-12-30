import Tickets
import TwoStops
import BookRead

/-!
Converse and non-vacuity of the finite reader. There are four initial
tickets, each with nine children. Already assigned tickets can keep
their labels on every refinement. No amplitude is read with infinite
precision at any finite stage.
-/
set_option autoImplicit false
noncomputable section
open Finset Topology Filter
namespace D0Audit.Splitter
variable {I H : Type} {t p x : ℝ}

def inner (k : ℤ) := (2 * |k| - 1).toNat

def lower (n : ℕ) (x : ℝ) : ℝ :=
  (inner (digit n x) : ℝ) / (2 * 3^n)

theorem inner_cast (k : ℤ) : (inner k : ℝ) = max (2*|(k:ℝ)| - 1) 0 := by
  rw [← Int.cast_natCast, inner, Int.ofNat_toNat, Int.cast_max]
  push_cast
  rfl

theorem digit_range (n : ℕ) (x : ℝ) :
    (digit n x : ℝ) ≤ 3^n * x + 1/2 ∧ 3^n * x + 1/2 < (digit n x : ℝ) + 1 :=
  Int.floor_eq_iff.mp (rfl : ⌊(3:ℝ)^n*x + 1/2⌋ = digit n x)

theorem lower_range (n : ℕ) (x : ℝ) :
    0 ≤ lower n x ∧ |x| - (3^n:ℝ)⁻¹ ≤ lower n x ∧ lower n x ≤ |x| := by
  have pos : (0:ℝ) < 3^n := by positivity
  have err : |(digit n x : ℝ) - 3^n*x| ≤ 1/2 := by
    obtain ⟨lo,hi⟩ := digit_range n x
    exact abs_le.mpr ⟨by linarith, by linarith⟩
  have gap := (abs_abs_sub_abs_le_abs_sub _ _).trans err
  rw [abs_mul, abs_of_pos pos, abs_le] at gap
  unfold lower
  refine ⟨by positivity, ?_, ?_⟩
  · rw [le_div_iff₀ (by positivity), inner_cast]
    apply le_max_of_le_left
    rw [sub_mul, mul_left_comm (3^n:ℝ)⁻¹ 2, inv_mul_cancel₀ pos.ne']
    linarith
  rw [div_le_iff₀ (by positivity), inner_cast]
  exact max_le (by linarith) (by positivity)

/-- Previous cells are determined by finer integer addresses. -/
theorem nested (n : ℕ) (x : ℝ) :
    3 * digit n x - 1 ≤ digit (n+1) x ∧ digit (n+1) x ≤ 3 * digit n x + 1 := by
  obtain ⟨lo,hi⟩ := digit_range n x
  obtain ⟨l,u⟩ := digit_range (n+1) x
  rw [pow_succ] at l u
  have a : ((3 * digit n x - 2 : ℤ) : ℝ) < digit (n+1) x := by push_cast; linarith
  have b : (digit (n+1) x : ℝ) < ((3 * digit n x + 2 : ℤ) : ℝ) := by push_cast; linarith
  have c := Int.cast_lt.mp a
  have d := Int.cast_lt.mp b
  omega

theorem refine_inner (n : ℕ) (x : ℝ) :
    3 * inner (digit n x) ≤ inner (digit (n+1) x) := by
  obtain ⟨l,h⟩ := nested n x
  unfold inner
  rw [abs_eq_max_neg, abs_eq_max_neg]
  omega

def allot (I : Type) : Tickets I := fun _ recd j =>
  inner (recd j).1 ^ 2 + inner (recd j).2 ^ 2

theorem allot_nested (n : ℕ) (z : I → ℂ) (j : I) :
    9 * allot I n (record n z) j ≤ allot I (n+1) (record (n+1) z) j := by
  have a := Nat.pow_le_pow_left (refine_inner n (z j).re) 2
  have b := Nat.pow_le_pow_left (refine_inner n (z j).im) 2
  simp only [allot, record]
  rw [mul_pow] at a b
  rw [mul_add]
  exact add_le_add a b

theorem paid_allot (n : ℕ) (z : I → ℂ) (j : I) :
    paid (allot I) n z j = lower n (z j).re ^ 2 + lower n (z j).im ^ 2 := by
  simp only [paid, budget, allot, record, lower, div_pow]
  push_cast
  ring

theorem paid_le (n : ℕ) (z : I → ℂ) (j : I) :
    paid (allot I) n z j ≤ sq (z j) := by
  have small (u : ℝ) : lower n u ^ 2 ≤ u^2 := by
    simpa using (sq_le_sq₀ (lower_range n u).1 (abs_nonneg _)).mpr (lower_range n u).2.2
  rw [paid_allot, sq, Complex.sq_norm, Complex.normSq_apply, ← pow_two, ← pow_two]
  exact add_le_add (small _) (small _)

theorem lower_limit (x : ℝ) : Tendsto (fun n => lower n x) atTop (𝓝 |x|) := by
  have lim : Tendsto (fun n : ℕ => ((3:ℝ)^n)⁻¹) atTop (𝓝 0) :=
    tendsto_inv_atTop_zero.comp (tendsto_pow_atTop_atTop_of_one_lt (by norm_num))
  have l := (tendsto_const_nhds (x := |x|)).sub lim
  rw [sub_zero] at l
  exact tendsto_of_tendsto_of_tendsto_of_le_of_le l tendsto_const_nhds
    (fun n => (lower_range n x).2.1) (fun n => (lower_range n x).2.2)

variable [Fintype I]

theorem settle {z : I → ℂ} (unit : energy univ z = 1) : Full (allot I) z := by
  have lim (j : I) : Tendsto (fun n => paid (allot I) n z j) atTop (𝓝 (sq (z j))) := by
    simp_rw [paid_allot, sq, Complex.sq_norm, Complex.normSq_apply, ← pow_two]
    simpa using ((lower_limit (z j).re).pow 2).add ((lower_limit (z j).im).pow 2)
  have all := tendsto_finsetSum univ (fun j _ => lim j)
  unfold energy at unit
  rw [unit] at all
  intro ε pos
  obtain ⟨n,h⟩ := (all.eventually (lt_mem_nhds (show 1 - ε < 1 by linarith))).exists
  exact ⟨n, le_of_lt h⟩

namespace Device.Routing
variable [DecidableEq I] {D : Device I H} (r : D.Routing t p)

theorem by_two_records (G : D.Golden t p) {A : Tickets I} (ok : D.Honors A)
    (s : Full A (D.amp r.start)) (m : Full A (D.amp r.tie))
    (yes : D.out r.start r.a = 1) (order : D.out r.tie r.a ≤ D.out r.tie r.b)
    (u : H) (j : I) : D.out u j = ‖D.amp u j‖ ^ 2 :=
  r.universal G (ok.word G r.made_start s) (ok.word G r.made_tie m) yes order u j

/-- Existence of a common compatible procedure is necessary as well.
This is a realization in the protocol, not a claim about the microscopic
implementation of the procedure by an actual detector. -/
theorem two_records_iff (G : D.Golden t p) :
    (∀ u j, D.out u j = ‖D.amp u j‖ ^ 2) ↔
      D.out r.start r.a = 1 ∧ D.out r.tie r.a ≤ D.out r.tie r.b ∧
      ∃ A : Tickets I, D.Honors A ∧ Full A (D.amp r.start) ∧ Full A (D.amp r.tie) := by
  constructor
  · intro law
    refine ⟨by simp [law,r.initial], ?_, allot I, ?_, settle (D.unit _), settle (D.unit _)⟩
    · rw [law,law,(r.tied G).1,(r.tied G).2.1]
    intro w n i
    rw [law]
    exact paid_le n _ i
  rintro ⟨yes,order,A,ok,s,m⟩
  exact r.by_two_records G ok s m yes order

end Device.Routing
end D0Audit.Splitter
