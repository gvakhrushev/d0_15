import D0.Condensed.RecordIntervals
import Mathlib.Analysis.SpecialFunctions.Log.Basic

/-!
Arithmetic used in the continuation proof. The first part permits zero
outcomes and does not assume that unvisited branches already have a law.
The recurrence in the last part is for the single old comparison clock.
-/

noncomputable section
namespace D0.ComparisonLaw

open D0.Condensed.Records Filter Topology

def H (q : ℝ) := -(q * Real.log q + (1-q) * Real.log (1-q)) / (-Real.log r)
def work (q : ℝ) := q + (1-q)*2

theorem unit_pos : 0 < -Real.log r := neg_pos.mpr (Real.log_neg r_pos r_lt)

/-- Includes x = 0. The reference price y remains strictly positive. -/
theorem strict_term {x y : ℝ} (hx : 0 ≤ x) (hy : 0 < y) (ne : x ≠ y) :
    x - y < x * (Real.log x - Real.log y) := by
  rcases hx.eq_or_lt with e|h
  · subst x
    linarith
  have off : y/x ≠ 1 := fun eq => ne ((div_eq_one_iff_eq h.ne').mp eq).symm
  have b := mul_lt_mul_of_pos_right (Real.log_lt_sub_one_of_pos (div_pos hy h) off) h
  rw [Real.log_div hy.ne' h.ne', sub_mul (y/x), div_mul_cancel₀ _ h.ne'] at b
  linarith

theorem gain_strict {q : ℝ} (lo : 0 ≤ q) (hi : q ≤ 1) (ne : q ≠ r) :
    H q < work q := by
  have aux : 1-q ≠ r^2 := by intro e; apply ne; linarith [r_law]
  have a := strict_term lo r_pos ne
  have b := strict_term (sub_nonneg.mpr hi) (sq_pos_of_pos r_pos) aux
  rw [Real.log_pow, Nat.cast_ofNat] at b
  unfold H work
  rw [div_lt_iff₀ unit_pos]
  linarith [r_law]

theorem calibrated : H r = work r := by
  unfold H work
  rw [div_eq_iff unit_pos.ne', show 1-r = r^2 by linarith [r_law],
    Real.log_pow, Nat.cast_ofNat]
  ring

theorem gain_iff {q : ℝ} (lo : 0 ≤ q) (hi : q ≤ 1) :
    H q = work q ↔ q = r :=
  ⟨fun e => by_contra (fun ne => (gain_strict lo hi ne).ne e),
    fun e => e.symm ▸ calibrated⟩

/-- No value of a conditional probability at a null prefix is used.
    Inputs are the two actual clock atoms, with a fresh run after a match. -/
theorem short_clocks {q t u : ℝ} (lo : 0 ≤ q) (pos : 0 < t)
    (six : u = q^2*t) : u = r^2*t ↔ q = r := by
  rw [six, mul_left_inj' pos.ne']
  have hr := r_pos
  constructor
  · intro e
    nlinarith
  · intro e
    rw [e]

/-- The exact Bellman assignment at a fresh edge of duration d followed
    by its deterministic independent re-reading. -/
theorem repeat_visit (d : ℕ) :
    ((d:ℝ) + Real.log (r^d) / (-Real.log r) + 0 - (-(d:ℝ)) = d) ∧
    ((d:ℝ) + Real.log 1 / (-Real.log r) + (-(d:ℝ)) - 0 = 0) := by
  constructor
  · have l := unit_pos.ne'
    rw [Real.log_pow, show (d:ℝ) * Real.log r / (-Real.log r) = -(d:ℝ) by
      rw [div_eq_iff l]; ring]
    ring
  · rw [Real.log_one, zero_div]
    ring

#print axioms gain_iff
#print axioms short_clocks
#print axioms repeat_visit

/-- X n = Pr(no refutation by tick 2n) / r^n for the reference source.
    The inhomogeneous terms include the unfinished second tick of B. -/
structure Clock (X : ℕ → ℝ) : Prop where
  zero : X 0 = 1
  one : X 1 = 1+r
  even : ∀ j, X (2*j+2) = r*X (2*j+1) + r^2*X (2*j) + 2*r^(2*j+3)
  odd : ∀ j, X (2*j+3) = r*X (2*j+2) + r^2*X (2*j+1) + 2*r^(2*j+2)

def Y (X : ℕ → ℝ) (i : ℕ) := X (i+1) + r^2*X i

variable {X : ℕ → ℝ}

theorem sums (c : Clock X) (j : ℕ) :
    Y X (2*j) = 4-2*r^(2*j) ∧ Y X (2*j+1) = 4-4*r^(2*j+2) := by
  have plus (i : ℕ) (base : Y X (2*i) = 4-2*r^(2*i)) :
      Y X (2*i+1) = 4-4*r^(2*i+2) := by
    have h : 2*r^2 + r^3 = 1 := by nlinarith [r_law, congrArg (r * ·) r_law]
    unfold Y at base ⊢
    rw [c.even, pow_add, pow_add]
    linarith only [base, congrArg (· * X (2*i+1)) r_law, congrArg (· * r^(2*i)) h]
  induction j with
  | zero =>
    have e : Y X (2*0) = 4-2*r^(2*0) := by
      change X 1 + r^2*X 0 = 4-2*r^0
      rw [c.zero, c.one, pow_zero]
      linarith [r_law]
    exact ⟨e, plus _ e⟩
  | succ j ih =>
    have step : Y X (2*(j+1)) = 4-2*r^(2*(j+1)) := by
      rw [Nat.mul_succ]
      have h := ih.2
      unfold Y at h ⊢
      rw [c.odd]
      linarith only [h, congrArg (· * X (2*j+2)) r_law]
    exact ⟨step, plus _ step⟩

theorem tail (c : Clock X) (n : ℕ) :
    |Y X n - 4| ≤ 4 * r^(n+1) := by
  have cases' : (∃ j, n = 2*j) ∨ ∃ j, n = 2*j+1 := by
    by_cases h : n % 2 = 0
    · exact Or.inl ⟨n/2, by omega⟩
    · exact Or.inr ⟨n/2, by omega⟩
  rcases cases' with ⟨j, rfl⟩|⟨j, rfl⟩
  · rw [(sums c j).1, pow_succ]
    have hr : 2 ≤ 4*r := by linarith [r_law, mul_lt_mul_of_pos_left r_lt r_pos]
    rw [abs_le]
    constructor <;> linarith [mul_le_mul_of_nonneg_right hr (pow_pos r_pos (2*j)).le,
      pow_pos r_pos (2*j)]
  · rw [(sums c j).2, abs_le]
    constructor <;> linarith [pow_pos r_pos (2*j+2)]

def κ : ℝ := 4/(1+r^2)

theorem estimate (c : Clock X) (n : ℕ) :
    |X n - κ| ≤ 4*(2+r)*r^n := by
  have core : κ * (1+r^2) = 4 := div_mul_cancel₀ _ (by positivity)
  induction n with
  | zero =>
    have a : 0 ≤ κ := by unfold κ; positivity
    have b := mul_nonneg a (sq_nonneg r)
    rw [c.zero, pow_zero, abs_le]
    constructor <;> linarith [r_pos]
  | succ n ih =>
    have eq : X (n+1) - κ = (Y X n - 4) - r^2*(X n - κ) := by
      unfold Y
      linarith only [core]
    rw [eq]
    refine (abs_sub _ _).trans ?_
    rw [abs_mul, abs_of_nonneg (sq_nonneg r)]
    refine (add_le_add (tail c n) (mul_le_mul_of_nonneg_left ih (sq_nonneg _))).trans ?_
    rw [pow_succ]
    have a : r + r^2 * (2+r) = (2+r)*r := by
      nlinarith [r_law, congrArg (r * ·) r_law]
    exact le_of_eq (by linarith only [congrArg (· * r^n) a])

theorem clock_limit (c : Clock X) : Tendsto X atTop (𝓝 κ) := by
  apply tendsto_iff_norm_sub_tendsto_zero.mpr
  have hi : Tendsto (fun n : ℕ => 4*(2+r)*r^n) atTop (𝓝 0) := by
    simpa only [mul_zero] using
      (tendsto_pow_atTop_nhds_zero_of_lt_one r_pos.le r_lt).const_mul (4*(2+r))
  exact squeeze_zero (fun _ => norm_nonneg _) (fun n => by
    rw [Real.norm_eq_abs]; exact estimate c n) hi

#print axioms clock_limit

/-- Under a common exponential clock law a single rank-one test on
    the first two observed letters fixes its previously unknown base. -/
theorem base_from_first_pair {x m : ℝ} (hx : 0 ≤ x) (hm : 0 ≤ m)
    (mass : x^2 + x^4 + 2*m = 1) (rank : x^2 * x^4 = m*m) : x = r := by
  have cube : 0 ≤ x^3 := by positivity
  have e : m = x^3 := by nlinarith only [rank, cube, hm]
  have pos : 0 ≤ x + x^2 := by positivity
  have norm : (x+x^2)^2 = 1 := by linarith only [mass, e]
  have inv : x+x^2 = 1 := by nlinarith only [norm, pos]
  nlinarith [r_pos, r_law]

/-- Entropy bound for ANY finite stopped tree. The benchmark b need not
    sum to one. Its common upper budget is independent of the cut. -/
theorem finite_entropy {α : Type*} [Fintype α] (p b : α → ℝ) (K : ℝ)
    (hp : ∀ i, 0 ≤ p i) (hb : ∀ i, 0 < b i)
    (hk : 0 < K) (norm : ∑ i, p i = 1) (budget : ∑ i, b i ≤ K) :
    -(∑ i, p i * Real.log (p i)) ≤ Real.log K - ∑ i, p i * Real.log (b i) := by
  have each (i : α) :
      p i - b i / K ≤ p i * Real.log (p i) - p i * Real.log (b i) + p i * Real.log K := by
    have a : p i - b i / K ≤ p i * (Real.log (p i) - Real.log (b i / K)) := by
      by_cases eq : p i = b i / K
      · simp only [eq, sub_self, mul_zero, le_refl]
      · exact (strict_term (hp i) (div_pos (hb i) hk) eq).le
    rw [Real.log_div (hb i).ne' hk.ne'] at a
    linarith
  have s := Finset.sum_le_sum (s := Finset.univ) (fun i _ => each i)
  rw [Finset.sum_sub_distrib, ← Finset.sum_div, Finset.sum_add_distrib,
      Finset.sum_sub_distrib, ← Finset.sum_mul, norm] at s
  linarith [(div_le_one hk).mpr budget]

#print axioms base_from_first_pair
#print axioms finite_entropy

end D0.ComparisonLaw
end
