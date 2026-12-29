import Mathlib.Analysis.SpecialFunctions.Log.Basic
import Mathlib.Tactic.FieldSimp
import Mathlib.Data.Real.Basic
import Mathlib.Algebra.Order.BigOperators.Ring.Finset
import Mathlib.Tactic.Ring
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.Positivity
import Mathlib.Data.Real.Archimedean
import Mathlib.Algebra.Order.Floor.Div
import Mathlib.Tactic.LinearCombination

/-!
Finite part of PREPARATION_RU.md. The auxiliary state is allowed to be
correlated with the visible evidence. No probability model of unobserved
branches, independence of letters or preferred code is used.
-/

namespace D0.PaidPreparation

variable {X Y H : Type*} [Fintype H]

/-- Cauchy with a general upper bound on each summand squared. -/
theorem rare (s : Finset Y) (a b c : Y → ℝ)
    (hb : ∀ y, 0 ≤ b y) (hc : ∀ y, 0 ≤ c y) (h : ∀ y, a y ^ 2 ≤ b y * c y) :
    (∑ y ∈ s, a y) ^ 2 ≤ (∑ y ∈ s, b y) * (∑ y ∈ s, c y) :=
  Finset.sum_sq_le_sum_mul_sum_of_sq_le_mul s
    (fun y _ => hb y) (fun y _ => hc y) (fun y _ => h y)

/-- a is the distribution of the evidence after forgetting the side label. -/
theorem visible (a : Y → H → ℝ) (y : Y) :
    (∑ i, a y i) ^ 2 ≤ Fintype.card H * ∑ i, (a y i) ^ 2 := by
  simpa using rare Finset.univ (a y) (fun _ => 1) (fun i => a y i ^ 2)
    (fun _ => zero_le_one) (fun _ => sq_nonneg _) (by simp)

variable [Fintype X] [Fintype Y]

/-- Every required input can be recovered from the pair of records.
The forward operation can be random and can leave extra evidence. -/
theorem recoverable [DecidableEq X] (r : Y → H → X) (a : Y → H → ℝ)
    (q : X → ℝ) (ha : ∀ y i, 0 ≤ a y i)
    (recover : ∀ x, q x = ∑ y, ∑ i, if r y i = x then a y i else 0) :
    ∑ y, (∑ i, a y i)^2 ≤ Fintype.card H * ∑ x, (q x)^2 := by
  have part (y : Y) (i : H) : a y i ≤ q (r y i) := by
    rw [recover]
    have hn (v : Y) (j : H) : 0 ≤ if r v j = r y i then a v j else 0 := by
      split
      · exact ha v j
      · exact le_rfl
    refine le_trans ?_ (Finset.single_le_sum (f := fun v =>
      ∑ j, if r v j = r y i then a v j else 0)
      (fun v _ => Finset.sum_nonneg (fun j _ => hn v j)) (Finset.mem_univ y))
    simpa using Finset.single_le_sum (f := fun j => if r y j = r y i then a y j else 0)
      (fun j _ => hn y j) (Finset.mem_univ i)
  have fine : ∑ y, ∑ i, a y i ^ 2 ≤ ∑ x, q x ^ 2 := by
    calc
      _ ≤ ∑ y, ∑ i, a y i * q (r y i) := by
        apply Finset.sum_le_sum
        intro y _
        apply Finset.sum_le_sum
        intro i _
        rw [pow_two]
        exact mul_le_mul_of_nonneg_left (part y i) (ha y i)
      _ = ∑ x, (∑ y, ∑ i, if r y i = x then a y i else 0) * q x := by
        simp only [Finset.sum_mul]
        rw [Finset.sum_comm (s := (Finset.univ : Finset X))]
        apply Finset.sum_congr rfl
        intro y _
        rw [Finset.sum_comm (s := (Finset.univ : Finset X))]
        apply Finset.sum_congr rfl
        intro i _
        simp [ite_mul]
      _ = _ := by
        apply Finset.sum_congr rfl
        intro x _
        rw [← recover x, pow_two]
  calc
    _ ≤ ∑ y, (Fintype.card H : ℝ) * ∑ i, a y i ^ 2 := Finset.sum_le_sum (fun y _ => visible a y)
    _ ≤ _ := by
      rw [← Finset.mul_sum]
      exact mul_le_mul_of_nonneg_left fine (Nat.cast_nonneg _)

/-- Signed input coordinates sent through a stochastic rule never
increase their total absolute mass. Applied after conjugation only. -/
theorem signed_rule (w : X → ℝ) (k : X → Y → ℝ)
    (hk : ∀ x y, 0 ≤ k x y) (hs : ∀ x, ∑ y, k x y = 1) :
    ∑ y, |∑ x, w x * k x y| ≤ ∑ x, |w x| := by
  calc
    _ ≤ ∑ y, ∑ x, |w x * k x y| :=
      Finset.sum_le_sum (fun _ _ => Finset.abs_sum_le_sum_abs _ _)
    _ = _ := by
      rw [Finset.sum_comm]
      apply Finset.sum_congr rfl
      intro x _
      simp only [abs_mul, abs_of_nonneg (hk x _), ← Finset.mul_sum, hs, mul_one]

/-- A raw equality test on a fine cut. a and b are the fine and
projected coarse densities times the square root of the fine mass.
Their cross term is fixed by consistency; r is the carry factor. -/
theorem cut_error (a b r : X → ℝ) (hr : ∀ i, (r i)^2 ≤ 1)
    (cross : ∑ i, a i * b i = ∑ i, (b i)^2) :
    (∑ i, (b i)^2) ≤ ∑ i, (a i)^2 ∧
    (∑ i, r i * ((b i)^2 - (a i)^2))^2 ≤
      ((∑ i, (a i)^2) - (∑ i, (b i)^2)) * (4 * ∑ i, (a i)^2) := by
  have sub : (∑ i, (b i - a i)^2) = (∑ i, (a i)^2) - ∑ i, (b i)^2 := by
    simp only [show ∀ u v : ℝ, (u - v)^2 = v^2 + u^2 - 2 * (v * u) by
      intros; ring, Finset.sum_sub_distrib, Finset.sum_add_distrib,
      ← Finset.mul_sum, cross]
    ring
  have h0 : 0 ≤ ∑ i, (b i - a i)^2 := Finset.sum_nonneg (fun _ _ => sq_nonneg _)
  have le := sub_nonneg.mp (sub ▸ h0 : 0 ≤ (∑ i, (a i)^2) - ∑ i, (b i)^2)
  have add : (∑ i, (b i + a i)^2) ≤ 4 * ∑ i, (a i)^2 := by
    simp only [show ∀ u v : ℝ, (u + v)^2 = v^2 + u^2 + 2 * (v * u) by
      intros; ring, Finset.sum_add_distrib, ← Finset.mul_sum, cross]
    linarith
  refine ⟨le, ?_⟩
  have bound := rare Finset.univ (fun i => r i * ((b i)^2 - (a i)^2))
    (fun i => (b i - a i)^2) (fun i => (b i + a i)^2)
    (fun i => sq_nonneg _) (fun i => sq_nonneg _) (fun i => by
      have q := mul_le_mul_of_nonneg_right (hr i)
        (show 0 ≤ ((b i)^2 - (a i)^2)^2 from sq_nonneg _)
      dsimp only
      rw [mul_pow]
      refine q.trans_eq ?_
      ring)
  exact bound.trans (by rw [← sub]; exact mul_le_mul_of_nonneg_left add h0)

/-- The limiting comparison only needs good tests arbitrarily far
out for each fixed coarse level. No stationarity of preparations. -/
theorem no_old_excess (M T : ℕ → ℝ) (U : ℕ → ℕ → ℝ)
    (c B : ℝ) (hc : 0 < c) (hB : 0 < B) (mono : Monotone M)
    (bound : ∀ n, M n ≤ B)
    (control : ∀ h n, h < n →
      (U h n - T n)^2 ≤ (M n - M h) * (4 * M n))
    (test : ∀ h ε, 0 < ε → ∃ n, h < n ∧ c * (M h - 1) - ε ≤ U h n - T n) :
    ∀ h, M h ≤ 1 := by
  intro i
  by_contra! hi
  let d := c * (M i - 1) / 2
  have hd : 0 < d := by unfold d; positivity
  let s := sSup (Set.range M)
  have top (n : ℕ) : M n ≤ s :=
    le_csSup (show BddAbove (Set.range M) from
      ⟨B, by rintro _ ⟨j, rfl⟩; exact bound j⟩) (Set.mem_range_self _)
  have small : s - d^2/(4*B) < s := sub_lt_self _ (by positivity)
  obtain ⟨_, ⟨j, rfl⟩, hj⟩ :=
    exists_lt_of_lt_csSup (Set.range_nonempty M) small
  let h := max i j
  have hi' : M i ≤ M h := mono (le_max_left _ _)
  have hj' : M j ≤ M h := mono (le_max_right _ _)
  obtain ⟨n, hn, hp⟩ := test h d hd
  have ge : d ≤ U h n - T n := by
    apply le_trans _ hp
    unfold d
    nlinarith
  have low : d^2 ≤ (M n - M h) * (4*B) := by
    refine (pow_le_pow_left₀ hd.le ge 2).trans ((control h n hn).trans ?_)
    exact mul_le_mul_of_nonneg_left (by linarith [bound n]) (sub_nonneg.mpr (mono hn.le))
  have high : M n - M h < d^2/(4*B) := by linarith [top n]
  exact (not_lt_of_ge low) ((lt_div_iff₀ (by positivity : 0 < 4*B)).mp high)

/-- Two binary verdicts remove the orientation ambiguity of one. -/
theorem first_letter (a p t : ℝ) (same : a^2 + (1-a)^2 = p^2 + (1-p)^2)
    (carry : (1-a)^2 ≤ t) (test : t < p^2) : a = p := by
  have h : (a - p) * (a + p - 1) = 0 := by nlinarith
  rcases mul_eq_zero.mp h with h | h
  · linarith
  · have e : 1 - a = p := by linarith
    rw [e] at carry
    exact False.elim ((not_lt_of_ge carry) test)

/-- At the next decision d*s cells split. B consumes one more tick on
which the supply grows by e, while its output is already determined. -/
theorem cells (a b d e s : ℕ) (hd : 0 < d) (he : 0 < e) :
    ((a + b ⌈/⌉ e) ⌈/⌉ d ≤ s) ↔
      ∃ j k : ℕ, j + k = d * s ∧ a ≤ j ∧ b ≤ e * k := by
  rw [ceilDiv_le_iff_le_mul hd]
  constructor
  · intro h
    exact ⟨a, d * s - a, by omega, le_rfl, (ceilDiv_le_iff_le_mul he).mp (by omega)⟩
  · rintro ⟨j, k, h, hj, hk⟩
    have h' := (ceilDiv_le_iff_le_mul he).mpr hk
    omega

/-- Required numbers of incoming dyadic cells, by remaining horizon
and current paid time. -/
def need (d : ℕ → ℕ) : ℕ → ℕ → ℕ
  | 0, _ => 1
  | n + 1, t =>
    (need d n (t + 1) + need d (n - 1) (t + 2) ⌈/⌉ d (t + 1)) ⌈/⌉ d t
termination_by n _ => n

/-- An allocation reaching every possible answer with immutable earlier bits. -/
def covers (d : ℕ → ℕ) : ℕ → ℕ → ℕ → Prop
  | 0, _, s => 1 ≤ s
  | n + 1, t, s => ∃ j k, j + k = d t * s ∧
    covers d n (t + 1) j ∧ covers d (n - 1) (t + 2) (d (t + 1) * k)
termination_by n _ _ => n

theorem exact_need (d : ℕ → ℕ) (hd : ∀ t, 0 < d t) (n t s : ℕ) :
    need d n t ≤ s ↔ covers d n t s := by
  induction n using Nat.strong_induction_on generalizing t s with
  | h n ih =>
    cases n with
    | zero => rw [need, covers]
    | succ n =>
      rw [need, covers, cells _ _ _ _ _ (hd t) (hd (t + 1))]
      simp only [ih n (Nat.lt_succ_self _), ih (n - 1) (by omega)]

/-- Multiplication of the rounding errors follows from p+p²=1.
j is the A count among M cells. The integer terms on the right can
only disappear when consecutive rounding errors are both small. -/
theorem child_errors (p M j D K : ℝ) (hp : p + p^2 = 1) :
    K - p * (D * j) = (K - D * (M-j)) - D * (1+p) * (j-p*M) ∧
    K - p * (D * (M-j)) = (K - D * (2*j-M)) + D * (2+p) * (j-p*M) := by
  constructor
  · linear_combination -D * M * hp
  · linear_combination D * M * hp

end D0.PaidPreparation

/-! Finite, time-limited comparison in ONE_COMPARISON_RU.md, (242).
The probabilities s need not exhaust the reference partition. In particular
the test counts runs that did not finish by the deadline. -/
namespace D0.PaidPreparation

/-- A blind table indexed by the old address fits a transcript exactly
when two calls to the same address never require different answers. -/
theorem blind_table_iff {Time Address : Type*} (slot : Time → Address) (response : Time → Bool) :
    (∃ tab : Address → Bool, ∀ i, tab (slot i) = response i) ↔
      ∀ i j, slot i = slot j → response i = response j := by
  classical
  constructor
  · rintro ⟨tab, same⟩ i j e
    rw [← same i, ← same j, e]
  · intro consistent
    refine ⟨fun x => decide (∃ j, slot j = x ∧ response j = true), ?_⟩
    intro i
    cases hi : response i with
    | false =>
      have h : ¬∃ j, slot j = slot i ∧ response j = true := by
        rintro ⟨j, eq, val⟩
        have bad := consistent j i eq
        simp [val, hi] at bad
      simp [h]
    | true =>
      have h : ∃ j, slot j = slot i ∧ response j = true := ⟨i, rfl, hi⟩
      simp [h]

variable {W : Type*} [Fintype W]

theorem paired_gap (s v : W → ℝ) (late : ℝ) (pos : ∀ i, 0 < v i)
    (all : (∑ i, s i) + late = 1) (norm : ∑ i, v i = 1) :
    2*late + (∑ i, s i ^ 2 / v i) - 1 = ∑ i, (s i - v i)^2 / v i := by
  have point (i : W) : (s i-v i)^2 / v i = s i^2 / v i - 2*s i + v i := by
    have h := (pos i).ne'
    field_simp
    ring
  simp only [point, Finset.sum_add_distrib, Finset.sum_sub_distrib,
    ← Finset.mul_sum, norm]
  linarith

theorem paired_iff (s v : W → ℝ) (late : ℝ) (pos : ∀ i, 0 < v i)
    (all : (∑ i, s i) + late = 1) (norm : ∑ i, v i = 1) :
    2*late + (∑ i, s i ^ 2 / v i) ≤ 1 ↔ late = 0 ∧ s = v := by
  rw [← sub_nonpos, paired_gap s v late pos all norm]
  constructor
  · intro bound
    have hn (i : W) : 0 ≤ (s i - v i)^2 / v i :=
      div_nonneg (sq_nonneg _) (pos i).le
    have eq : s = v := by
      funext i
      have a := Finset.single_le_sum (s := Finset.univ)
        (fun j _ => hn j) (Finset.mem_univ i)
      have z := le_antisymm (a.trans bound) (hn i)
      have t := (div_eq_zero_iff.mp z).resolve_right (pos i).ne'
      exact sub_eq_zero.mp (sq_eq_zero_iff.mp t)
    rw [eq, norm] at all
    exact ⟨by linarith, eq⟩
  · rintro ⟨_, rfl⟩
    simp

/-- One finite complete cut, no restriction on path lengths. The clock
floor and the upper bound only on timely deliveries are separate. The
old work discharged by each timely word is its length (188). -/
theorem paid_cut_law (p : ℝ) (hp : 0 < p) (hp1 : p < 1) (base : ℕ)
    (len clock : W → ℕ) (s : W → ℝ) (late : ℝ)
    (all : (∑ i, s i) + late = 1) (norm : ∑ i, p ^ len i = 1)
    (floor : ∀ i, base + 2 * len i ≤ clock i)
    (timely : ∀ i, 0 < s i → clock i ≤ base + 2 * len i)
    (test : 2*late + (∑ i, s i ^ 2 / p ^ len i) ≤ 1) :
    late = 0 ∧ (∀ i, clock i = base + 2 * len i) ∧
      (∀ i, s i = p ^ (clock i - len i) / p ^ base) ∧
      (∑ i, s i * (len i : ℝ)) = -(∑ i, s i * Real.log (s i)) / (-Real.log p) := by
  obtain ⟨zl, eq⟩ := (paired_iff s (fun i => p ^ len i) late
    (fun _ => pow_pos hp _) all norm).mp test
  have cost (i : W) : clock i = base + 2 * len i :=
    le_antisymm (timely i (by rw [eq]; exact pow_pos hp _)) (floor i)
  refine ⟨zl, cost, ?_, ?_⟩
  · intro i
    have a : clock i - len i = len i + base := by rw [cost]; omega
    rw [eq, a, pow_add, mul_div_cancel_right₀ _ (pow_pos hp base).ne']
  · have hn : 0 < -Real.log p := neg_pos.mpr (Real.log_neg hp hp1)
    apply (eq_div_iff hn.ne').mpr
    rw [Finset.sum_mul, ← Finset.sum_neg_distrib]
    apply Finset.sum_congr rfl
    intro i _
    simp only [eq, Real.log_pow]
    ring

#print axioms blind_table_iff
#print axioms paired_gap
#print axioms paired_iff
#print axioms paid_cut_law

end D0.PaidPreparation
