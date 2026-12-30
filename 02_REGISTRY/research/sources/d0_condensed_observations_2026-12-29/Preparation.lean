import D0.Foundation.ProspectiveExecution
import Mathlib.Analysis.SpecialFunctions.Log.Basic
import Mathlib.Analysis.LocallyConvex.Separation
import Mathlib.Tactic.FieldSimp
import Mathlib.Data.Real.Basic
import Mathlib.Algebra.Order.BigOperators.Ring.Finset
import Mathlib.Tactic.Ring
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.Positivity
import Mathlib.Data.Real.Archimedean
import Mathlib.Algebra.Order.Floor.Div
import Mathlib.Tactic.LinearCombination
import Mathlib.LinearAlgebra.Matrix.Rank
import Mathlib.Analysis.Normed.Module.Basic
import Mathlib.Algebra.Ring.GeomSum
import Mathlib.Computability.Halting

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

/-! Checking a statement with an untrusted line, ONE_COMPARISON_RU (247)–(256).
The reduction from almost sure success to absence of a profitable old packet
uses the repeated experiment in the text. In particular it is NOT assumed
that admission of a formal address makes it physically readable. -/
namespace D0.PaidPreparation

/-- A positive decision on the observations must be sound for the entire
fibre. Losing the current reading need only permit *one* false alternative. -/
theorem requires_origin {S Z : Type*} (read : S → Z) (equal live : S → Prop) (z : Z)
    (honest : ∀ s, read s = z → live s → equal s)
    (replace : ∀ s, read s = z → ¬ live s → ∃ t, read t = z ∧ ¬ equal t) :
    (∃ accept : Z → Bool, accept z = true ∧ ∀ s, accept (read s) = true → equal s) ↔
    ∀ s, read s = z → live s := by
  classical
  constructor
  · rintro ⟨accept, yes, sound⟩ s hs
    by_contra dead
    obtain ⟨t, ht, no⟩ := replace s hs dead
    exact no (sound t (by rw [ht, yes]))
  · intro all
    refine ⟨fun y => decide (y = z), by simp, ?_⟩
    intro s ok
    have h : read s = z := of_decide_eq_true ok
    exact honest s h (all s h)

/-- Before each next packet the consumed signs plus its full price are
already covered by the seed and past slots. No borrowing from later clocks. -/
theorem prefetched (cost slots : ℕ → ℝ) (D q : ℝ)
    (bound : ∀ i, cost i ≤ D)
    (reserve : ∀ n, -q ≤ ∑ i ∈ Finset.range n, (slots i - cost i)) (n : ℕ) :
    ∑ i ∈ Finset.range (n+1), cost i ≤ D + q + ∑ i ∈ Finset.range n, slots i := by
  have h := reserve n
  rw [Finset.sum_sub_distrib] at h
  rw [Finset.sum_range_succ]
  linarith [bound n]

/-- Extra signs required to keep the first n packet budgets nonnegative. -/
noncomputable def shortage : ℕ → (ℕ → ℝ) → ℝ
  | 0, _ => 0
  | n+1, x => max 0 (shortage n (fun i => x (i+1)) - x 0)

theorem shortage_iff (n : ℕ) (x : ℕ → ℝ) (a : ℝ) :
    shortage n x ≤ a ↔ ∀ m ≤ n, -a ≤ ∑ j ∈ Finset.range m, x j := by
  induction n generalizing x a with
  | zero => simp [shortage]
  | succ n ih =>
    rw [shortage, max_le_iff, sub_le_iff_le_add, ih]
    constructor
    · rintro ⟨ha, h⟩ (_|m) hm
      · simpa using ha
      · rw [Finset.sum_range_succ']
        linarith [h m (by omega)]
    · intro h
      refine ⟨by simpa using h 0 (Nat.zero_le _), ?_⟩
      intro m hm
      have k := h (m+1) (by omega)
      rw [Finset.sum_range_succ'] at k
      linarith

/-- At a fixed window the observable is whether a verdict is still
unavailable. Stationarity is only used on the shorter, overlapping windows. -/
theorem drift_bound {V : Type*} [Fintype V] (n : ℕ) (w : V → ℝ) (x : V → ℕ → ℝ)
    (B : ℝ) (pending : V → ℝ) (hw : ∀ v, 0 ≤ w v) (hb : 0 ≤ B)
    (upper : ∀ v, x v 0 ≤ B) (pos : ∀ v, 0 ≤ pending v)
    (unresolved : ∀ v, (∀ m ≤ n+1, 0 ≤ ∑ j ∈ Finset.range m, x v j) → 1 ≤ pending v)
    (shift : (∑ v, w v * shortage n (fun i => x v (i+1))) =
      ∑ v, w v * shortage n (x v)) :
    ∑ v, w v * x v 0 ≤ B * ∑ v, w v * pending v := by
  have point (v : V) : x v 0 ≤ shortage n (fun i => x v (i+1)) - shortage n (x v) +
      B * pending v := by
    have mono : shortage n (x v) ≤ shortage (n+1) (x v) := by
      apply (shortage_iff _ _ _).mpr
      intro m hm
      exact (shortage_iff _ _ _).mp le_rfl m (by omega)
    have nn (y : ℕ → ℝ) : 0 ≤ shortage n y := by
      have h := (shortage_iff n y _).mp le_rfl 0 (Nat.zero_le _)
      simpa using h
    by_cases h : shortage (n+1) (x v) ≤ 0
    · have k := unresolved v (by simpa using (shortage_iff _ _ _).mp h)
      have m := mul_le_mul_of_nonneg_left k hb
      linarith [nn (fun i => x v (i+1)), upper v]
    · rw [shortage] at h mono
      rw [max_eq_right (by simp only [max_le_iff, le_refl, true_and] at h
                           exact le_of_not_ge h)] at mono
      linarith [mul_nonneg hb (pos v)]
  have le := Finset.sum_le_sum (s := Finset.univ) (fun v _ =>
    mul_le_mul_of_nonneg_left (point v) (hw v))
  simp only [mul_add, mul_sub, Finset.sum_add_distrib, Finset.sum_sub_distrib, shift,
    sub_self, zero_add, mul_left_comm (w _) B, ← Finset.mul_sum] at le
  exact le

/-- Repeated finite experiments after a funded beginning. No rate is
specified for the decreasing mass of inconclusive observations. -/
def eventualTest (drift : ℝ) : Prop :=
  ∃ B : ℝ, 0 ≤ B ∧ ∀ ε : ℝ, 0 < ε →
    ∃ (n m : ℕ) (w : Fin m → ℝ) (x : Fin m → ℕ → ℝ) (pending : Fin m → ℝ),
      (∀ v, 0 ≤ w v) ∧ (∑ v, w v) = 1 ∧ (∀ v, x v 0 ≤ B) ∧ (∀ v, 0 ≤ pending v) ∧
      (∀ v, (∀ l ≤ n+1, 0 ≤ ∑ j ∈ Finset.range l, x v j) → 1 ≤ pending v) ∧
      (∑ v, w v * shortage n (fun i => x v (i+1))) = (∑ v, w v * shortage n (x v)) ∧
      (∑ v, w v * x v 0) = drift ∧ (∑ v, w v * pending v) ≤ ε

theorem no_gain_of_test {d : ℝ} (h : eventualTest d) : d ≤ 0 := by
  obtain ⟨B, hb, test⟩ := h
  by_contra! hd
  have b : 0 < B + 1 := by linarith
  obtain ⟨n, _, w, x, p, hw, _, up, pos, unresolved, shift, eq, small⟩ :=
    test (d/(B+1)) (div_pos hd b)
  have le := drift_bound n w x B p hw hb up pos unresolved shift
  rw [eq] at le
  have a := le.trans (mul_le_mul_of_nonneg_left small hb)
  rw [← mul_div_assoc, le_div_iff₀ b] at a
  nlinarith

/-- The code need only attain the entropy rate arbitrarily closely for
one finite size at a time. All packet costs here are expected costs. -/
theorem port_ceiling (slots entropy : ℝ) (admit : ℕ → ℝ → Prop)
    (codes : ∀ ε : ℝ, 0 < ε → ∃ k : ℕ, 0 < k ∧ ∃ c, admit k c ∧ c < k * (entropy + ε))
    (noSaving : ∀ k c, admit k c → k * slots ≤ c) :
    slots ≤ entropy := by
  by_contra! h
  obtain ⟨k, hk, c, a, small⟩ := codes (slots-entropy) (sub_pos.mpr h)
  rw [show entropy + (slots - entropy) = slots by ring] at small
  exact (not_lt_of_ge (noSaving k c a)) small

/-- Strict relative entropy including zero actual masses. -/
private theorem atom_gap {x y : ℝ} (hx : 0 ≤ x) (hy : 0 < y) :
    0 ≤ y-x + x*Real.log x - x*Real.log y ∧
    (y-x + x*Real.log x - x*Real.log y ≤ 0 → x = y) := by
  by_cases h : x = y
  · subst x
    simp
  suffices k : 0 < y-x + x*Real.log x - x*Real.log y from
    ⟨k.le, fun bad => False.elim (k.not_ge bad)⟩
  rcases hx.eq_or_lt with h0 | pos
  · rw [← h0]
    simpa using hy
  have ne : y / x ≠ 1 := fun e => h ((div_eq_one_iff_eq pos.ne').mp e).symm
  have d := mul_lt_mul_of_pos_left (Real.log_lt_sub_one_of_pos (div_pos hy pos) ne) pos
  rw [Real.log_div hy.ne' pos.ne', mul_sub, mul_sub, mul_div_cancel₀ _ pos.ne'] at d
  linarith

variable {W : Type*} [Fintype W]

/-- (256) pays for one extra sign on each late trial. Even one missing
word or a positive probability of delay gives a strict contradiction. -/
theorem entropy_clock (p : ℝ) (hp : 0 < p) (hp1 : p < 1)
    (len : W → ℕ) (s : W → ℝ) (late : ℝ) (hl : 0 ≤ late) (hs : ∀ i, 0 ≤ s i)
    (mass : ∑ i, s i = 1) (norm : ∑ i, p ^ len i = 1)
    (limit : (∑ i, s i * (len i : ℝ)) + late ≤
      -(∑ i, s i * Real.log (s i)) / (-Real.log p)) :
    late = 0 ∧ s = fun i => p ^ len i := by
  have hn : 0 < -Real.log p := neg_pos.mpr (Real.log_neg hp hp1)
  let gap (i : W) := p ^ len i - s i + s i * Real.log (s i) - s i * Real.log (p ^ len i)
  have each (i : W) : 0 ≤ gap i := (atom_gap (hs i) (pow_pos hp (len i))).1
  have total : (∑ i, gap i) + late * (-Real.log p) ≤ 0 := by
    have z := (le_div_iff₀ hn).mp limit
    simp only [gap, Finset.sum_sub_distrib, Finset.sum_add_distrib, norm, mass,
      Real.log_pow, ← mul_assoc, ← Finset.sum_mul]
    linarith
  have nonneg : 0 ≤ ∑ i, gap i := Finset.sum_nonneg (fun i _ => each i)
  have zl : late * (-Real.log p) = 0 :=
    le_antisymm (by linarith) (mul_nonneg hl hn.le)
  refine ⟨(mul_eq_zero.mp zl).resolve_right hn.ne', ?_⟩
  funext i
  apply (atom_gap (hs i) (pow_pos hp (len i))).2
  have h := Finset.single_le_sum (s := Finset.univ) (fun j _ => each j) (Finset.mem_univ i)
  exact h.trans (by linarith)

/-- Composition with the existing deadline test and paid history theorem.
A clock per word is used here only after the physical timing test. -/
theorem origin_paid_cut (p : ℝ) (hp : 0 < p) (hp1 : p < 1) (base : ℕ)
    (len clock : W → ℕ) (s : W → ℝ) (late : ℝ) (hl : 0 ≤ late) (hs : ∀ i, 0 ≤ s i)
    (mass : ∑ i, s i = 1) (norm : ∑ i, p ^ len i = 1)
    (floor : ∀ i, base + 2 * len i ≤ clock i)
    (timely : late = 0 → ∀ i, 0 < s i → clock i ≤ base + 2 * len i)
    (admit : ℕ → ℝ → Prop)
    (codes : ∀ ε : ℝ, 0 < ε → ∃ k : ℕ, 0 < k ∧ ∃ c, admit k c ∧
      c < k * (-(∑ i, s i * Real.log (s i)) / (-Real.log p) + ε))
    (test : ∀ k c, admit k c → eventualTest (k * ((∑ i, s i * (len i : ℝ)) + late) - c)) :
    late = 0 ∧ (∀ i, clock i = base + 2 * len i) ∧
      (∀ i, s i = p ^ (clock i - len i) / p ^ base) ∧
      (∑ i, s i * (len i : ℝ)) = -(∑ i, s i * Real.log (s i)) / (-Real.log p) := by
  obtain ⟨zl, law⟩ := entropy_clock p hp hp1 len s late hl hs mass norm
    (port_ceiling _ _ admit codes (fun k c a => sub_nonpos.mp (no_gain_of_test (test k c a))))
  have full : (∑ i, s i) + late = 1 := by rw [mass, zl, add_zero]
  apply paid_cut_law p hp hp1 base len clock s late full norm floor (timely zl)
  exact (paired_iff s _ late (fun i => pow_pos hp _) full norm).mpr ⟨zl, law⟩

#print axioms requires_origin
#print axioms prefetched
#print axioms shortage_iff
#print axioms drift_bound
#print axioms no_gain_of_test
#print axioms port_ceiling
#print axioms entropy_clock
#print axioms origin_paid_cut

end D0.PaidPreparation

/-! The clock-to-action application only constrains transitions actually
reached with positive weight. Unused transitions retain their excess. -/
namespace D0.PaidPreparation
open D0.Foundation.VerifiabilityNecessity D0.Foundation.EndogenousActionQuantum

variable {P : VerificationProtocol} {W Z : Type*} [Fintype W] [Fintype Z]

/-- At least two nonidentity traversals per delivered sign. Additional
nonnegative work need not be a multiple of the nominal action quantum. -/
theorem action_bill (A : ActionProtocol P) (L n : ℕ) (x y : Fin n → P.State)
    (changes : ∀ i, x i ≠ y i) (copies : 2*L ≤ n) (fixed : ℝ) (hf : 0 ≤ fixed) :
    let R := fixed + (∑ i, A.action (x i) (y i)) - 2 * (L : ℝ)
    0 ≤ R ∧ (min 1 R ≤ 0 → fixed = 0 ∧ n = 2*L ∧ ∀ i, A.action (x i) (y i) = S_min) := by
  have d (i : Fin n) : 0 ≤ A.action (x i) (y i) - 1 :=
    sub_nonneg.mpr (A.action_nontrivial _ _ (changes i))
  have tot : 0 ≤ ∑ i, (A.action (x i) (y i) - 1) :=
    Finset.sum_nonneg (fun i _ => d i)
  have e : (∑ i, (A.action (x i) (y i) - 1)) = (∑ i, A.action (x i) (y i)) - n := by
    simp [Finset.sum_sub_distrib]
  have bound : 2 * (L : ℝ) ≤ n := by exact_mod_cast copies
  dsimp only
  refine ⟨by linarith, fun h => ?_⟩
  have k := (min_le_iff.mp h).resolve_left (by norm_num)
  refine ⟨by linarith, ?_, ?_⟩
  · have h' : (n : ℝ) = 2 * (L : ℝ) := by linarith
    exact_mod_cast h'
  · intro i
    have single := Finset.single_le_sum (s := Finset.univ) (fun j _ => d j) (Finset.mem_univ i)
    unfold S_min
    linarith [d i]

/-- The physical input is that the cumulative usable budget covers the
sum of nominal signs and clipped excess, up to bounded rounding. The finite
window test is applied after preloading, as in (257). -/
theorem origin_action [DecidableEq W] (A : ActionProtocol P)
    (p : ℝ) (hp : 0 < p) (hp1 : p < 1)
    (len : W → ℕ) (word : Z → W) (μ : Z → ℝ) (hm : ∀ z, 0 ≤ μ z) (total : ∑ z, μ z = 1)
    (norm : ∑ w, p ^ len w = 1)
    (n : Z → ℕ) (x y : ∀ z, Fin (n z) → P.State) (changes : ∀ z i, x z i ≠ y z i)
    (copies : ∀ z, 2 * len (word z) ≤ n z) (fixed : Z → ℝ) (hf : ∀ z, 0 ≤ fixed z)
    (admit : ℕ → ℝ → Prop) :
    let s (w : W) := ∑ z, if word z = w then μ z else 0
    let R (z : Z) := fixed z + (∑ i, A.action (x z i) (y z i)) - 2 * (len (word z) : ℝ)
    let extra := ∑ z, μ z * min 1 (R z)
    (∀ ε : ℝ, 0 < ε → ∃ k : ℕ, 0 < k ∧ ∃ c, admit k c ∧
      c < k * (-(∑ w, s w * Real.log (s w)) / (-Real.log p) + ε)) →
    (∀ k c, admit k c → eventualTest (k * ((∑ w, s w * (len w : ℝ)) + extra) - c)) →
    (∀ w, s w = p ^ len w) ∧ ∀ z, 0 < μ z → fixed z = 0 ∧ n z = 2 * len (word z) ∧
      ∀ i, A.action (x z i) (y z i) = S_min := by
  intro s R extra codes test
  have hs (w : W) : 0 ≤ s w := by
    apply Finset.sum_nonneg
    intro z _
    split
    · exact hm z
    · exact le_rfl
  have mass : ∑ w, s w = 1 := by
    unfold s
    rw [Finset.sum_comm]
    simpa using total
  have bill (z : Z) := action_bill A (len (word z)) (n z) (x z) (y z)
    (changes z) (copies z) (fixed z) (hf z)
  have pos (z : Z) : 0 ≤ μ z * min 1 (R z) :=
    mul_nonneg (hm z) (le_min zero_le_one (bill z).1)
  have nonneg : 0 ≤ extra := Finset.sum_nonneg (fun z _ => pos z)
  obtain ⟨no, law⟩ := entropy_clock p hp hp1 len s extra nonneg hs mass norm
    (port_ceiling _ _ admit codes (fun k c a => sub_nonpos.mp (no_gain_of_test (test k c a))))
  refine ⟨congrFun law, fun z hz => (bill z).2 ?_⟩
  have single : μ z * min 1 (R z) ≤ extra :=
    Finset.single_le_sum (fun j _ => pos j) (Finset.mem_univ z)
  rw [no] at single
  exact nonpos_of_mul_nonpos_right single hz

#print axioms action_bill
#print axioms origin_action
end D0.PaidPreparation

/-! Finite response tests and their profinite closure. -/
namespace D0.PaidPreparation
open Filter Topology

/-- An open opportunity for each admitted state in a compact space
already has a common finite horizon. The successful words can differ. -/
theorem compact_opportunity {K A : Type*} [TopologicalSpace K]
    (states : Set K) (compact : IsCompact states) (yes : K → List A → Prop)
    (obs : ∀ w, IsOpen {x | yes x w}) (existsWord : ∀ x ∈ states, ∃ w, yes x w) :
    ∃ n : ℕ, ∀ x ∈ states, ∃ w, w.length ≤ n ∧ yes x w := by
  have cover : states ⊆ ⋃ w, {x | yes x w} := by
    intro x h
    exact Set.mem_iUnion.mpr (existsWord x h)
  obtain ⟨s, hs⟩ := compact.elim_finite_subcover _ obs cover
  refine ⟨s.sup List.length, ?_⟩
  intro x hx
  obtain ⟨w, hw, hit⟩ := Set.mem_iUnion₂.mp (hs hx)
  exact ⟨w, Finset.le_sup hw, hit⟩

/-- All actual unresolved prefixes can eventually receive a certificate.
Arbitrarily long windows with no possible certificate put the zero profile
in the closure and rule out a finite set of actual profiles. -/
theorem zero_profile {U A : Type*} (q : U → List A → Bool)
    (escape : ∀ u, ∃ w, q u w = true)
    (hard : ∀ n : ℕ, ∃ u, ∀ w, w.length ≤ n → q u w = false) :
    (fun _ => false) ∈ closure (Set.range q) \ Set.range q ∧
    (Set.range q).Infinite := by
  choose u hu using hard
  have limit : Tendsto (fun n => q (u n)) atTop (𝓝 (fun _ => false)) := by
    apply tendsto_pi_nhds.mpr
    intro w
    apply tendsto_const_nhds.congr'
    exact (eventually_ge_atTop w.length).mono (fun n hn => (hu n w hn).symm)
  have h : (fun _ => false) ∈ closure (Set.range q) :=
    mem_closure_of_tendsto limit (Eventually.of_forall (fun n => ⟨u n, rfl⟩))
  have no : (fun _ => false) ∉ Set.range q := by
    rintro ⟨x, eq⟩
    obtain ⟨w, hw⟩ := escape x
    simp [eq] at hw
  refine ⟨⟨h, no⟩, ?_⟩
  intro fin
  rw [fin.isClosed.closure_eq] at h
  exact no h

#print axioms compact_opportunity
#print axioms zero_profile
end D0.PaidPreparation

/-! Executing a finite test of earlier entries while the paid stream
continues. No bound on the local table size or identification of this
atomic operation with physical hardware is asserted here. -/
namespace D0.PaidPreparation
open D0.Foundation.VerifiabilityNecessity D0.Foundation.EndogenousActionQuantum
open D0.Foundation.PopperianBootstrap

/-- Each tape is finite after any finite prefix. The first records port
events and the second records the state of the finite program. -/
def tapeTest : VerificationProtocol where
  State := List Bool × List Bool
  Record := List Bool × List Bool
  Line := Bool
  Catalogue := Unit
  record := id
  compare _ _ a b := decide (a ≠ b)

theorem tape_correct : KillingTest tapeTest where
  prediction_violation := ⟨([], []), ([true], []), by simp [tapeTest]⟩
  two_witnesses := ⟨true, false, by simp [tapeTest]⟩
  runnable := ⟨()⟩
  verdict := by intro _ _ _ _; rfl

/-- Same endpoints, two different choices of an allowed primitive.
An intermediate event cannot be erased from the serial trace. -/
theorem joint_or_serial (sign : Bool) (wire old next : List Bool) (changed : old ≠ next) :
    let a := (canonicalActionProtocol tapeTest).action
    a (wire, old) (sign :: wire, next) = 1 ∧
    a (wire, old) (sign :: wire, old) + a (sign :: wire, old) (sign :: wire, next) = 2 := by
  have diff : wire ≠ sign :: wire := fun h => by
    have k := congrArg List.length h
    simp at k
  have h {z : List Bool} : (wire, old) ≠ (sign :: wire, z) :=
    fun e => diff (congrArg Prod.fst e)
  have h' : (sign :: wire, old) ≠ (sign :: wire, next) :=
    fun e => changed (congrArg Prod.snd e)
  simp only [canonicalActionProtocol, tapeTest]
  norm_num [h (z := next), h (z := old), h', diff, changed]

/-- Work for prefix j+1, indexed by j. Start only once its entire
input has arrived, advance one local instruction per subsequent pair. -/
def doneAt (steps : ℕ → ℕ) (t : ℕ) : ℕ :=
  1 + ∑ j ∈ Finset.range t, steps j

theorem serial_monitor (steps : ℕ → ℕ) (pos : ∀ i, 1 ≤ steps i) (t : ℕ)
    (bound : ℕ) (cap : ∀ i < t, steps i ≤ bound) :
    (∀ i, i+1 ≤ doneAt steps i ∧ doneAt steps (i+1) = doneAt steps i + steps i) ∧
    doneAt steps t ≤ 1 + t * bound := by
  constructor
  · intro i
    have le := Finset.sum_le_sum (s := Finset.range i) (fun j _ => pos j)
    simp only [Finset.sum_const, Finset.card_range, smul_eq_mul, mul_one] at le
    unfold doneAt
    rw [Finset.sum_range_succ]
    omega
  · have le := Finset.sum_le_sum (s := Finset.range t)
      (fun j h => cap j (Finset.mem_range.mp h))
    simp only [Finset.sum_const, Finset.card_range, smul_eq_mul] at le
    exact Nat.add_le_add_left le _

#print axioms tape_correct
#print axioms joint_or_serial
#print axioms serial_monitor
end D0.PaidPreparation

/-! A single clock comparison after deleting any chosen terminal subset
of the marked pauses. The residual phase is the *entire* extra input
available to this comparator. -/
namespace D0.PaidPreparation

/-- Check the same remaining service once from the original start and
once from the interruption. The remaining work need not be constant. -/
theorem two_origins {X R : Type*} (receipt : X → R)
    (elapsed tail : X → ℕ) (fits : R → Bool → ℕ → Bool)
    (start : ∀ x T, fits (receipt x) true T = true ↔ elapsed x + tail x ≤ T)
    (resume : ∀ x T, fits (receipt x) false T = true ↔ tail x ≤ T) :
    ∀ x y, receipt x = receipt y → elapsed x = elapsed y := by
  intro x y h
  have le (u v : X) (e : receipt u = receipt v) :
      elapsed u + tail u ≤ elapsed v + tail v ∧ tail u ≤ tail v := by
    constructor
    · rw [← start, e]
      exact (start _ _).mpr le_rfl
    · rw [← resume, e]
      exact (resume _ _).mpr le_rfl
  have := le x y h
  have := le y x h.symm
  omega

/-- A decoder for the retained count is a consequence of the two tests.
Only injectivity on the deletion menu is needed. -/
theorem clock_from_budget {X R : Type*} (receipt : X → R)
    (elapsed tail : X → ℕ) (distinct : Function.Injective elapsed)
    (fits : R → Bool → ℕ → Bool)
    (start : ∀ x T, fits (receipt x) true T = true ↔ elapsed x + tail x ≤ T)
    (resume : ∀ x T, fits (receipt x) false T = true ↔ tail x ≤ T) :
    ∃ judge : R → X → Bool, ∀ x i, judge (receipt x) i = true ↔ x = i := by
  classical
  refine ⟨fun r i => decide (r = receipt i), ?_⟩
  intro x i
  simp only [decide_eq_true_eq]
  exact ⟨fun h => distinct (two_origins receipt elapsed tail fits start resume x i h),
    congrArg receipt⟩

#print axioms clock_from_budget

structure DelayTest (L J N m d : ℕ) where
  head : Fin (J+1) → ℕ
  phase : Fin (J+1) → Fin m
  before : Fin (J+1) → ℕ
  rest : Fin (J+1) → ℕ
  low : ∀ j, L ≤ head j + d
  speed : ∀ j, head j ≤ before j + rest j
  retain : ∀ j, before j + rest j ≤ N + d
  judge : ℕ → Fin m → Fin (J+1) → Bool
  agrees : ∀ j i, judge (head j) (phase j) i = true ↔ j = i

variable {L J N m d : ℕ}

theorem nested_bound (t : DelayTest L J N m d) (j : Fin (J+1)) :
    t.head j ≤ N + d := (t.speed j).trans (t.retain j)

theorem count_marks (t : DelayTest L J N m d) :
    J+1 ≤ (N+2*d+1-L)*m ∧ L + J / m ≤ N + 2*d := by
  have hl : L ≤ N + 2*d := by have := t.low 0; have := nested_bound t 0; omega
  let f (j : Fin (J+1)) : Fin (N+2*d+1-L) × Fin m :=
    (⟨t.head j + d - L, by have := nested_bound t j; omega⟩, t.phase j)
  have inj : Function.Injective f := by
    intro j i e
    have eh : t.head j + d - L = t.head i + d - L := congrArg (fun a => a.1.val) e
    have ep : t.phase j = t.phase i := congrArg Prod.snd e
    have he : t.head j = t.head i := by have := t.low j; have := t.low i; omega
    apply (t.agrees j i).mp
    rw [he, ep]
    exact (t.agrees i i).mpr rfl
  have card := Fintype.card_le_of_injective f inj
  rw [Fintype.card_prod, Fintype.card_fin, Fintype.card_fin, Fintype.card_fin] at card
  have hm : 0 < m := Nat.zero_lt_of_lt (t.phase 0).isLt
  have lt := (Nat.div_lt_iff_lt_mul hm).mpr (show J < (N+2*d+1-L)*m from card)
  exact ⟨card, by omega⟩

theorem required_advance (t : DelayTest L J N m 0) (enough : m ≤ J) :
    L < N := by
  have hm : 0 < m := Nat.zero_lt_of_lt (t.phase 0).isLt
  have one : 1 ≤ J / m := (Nat.le_div_iff_mul_le hm).mpr (by simpa using enough)
  have limit := (count_marks t).2
  omega

theorem paid_marks (t : DelayTest L J N m 1) :
    (L : ℝ) + (J : ℝ) / m < N + 3 := by
  have hm : 0 < (m : ℝ) := by exact_mod_cast Nat.zero_lt_of_lt (t.phase 0).isLt
  have hl : L ≤ N + 3 := by have := t.low 0; have := nested_bound t 0; omega
  have lt : J < (N+3-L)*m := by simpa using (count_marks t).1
  have lt' : (J : ℝ) < ((N+3-L : ℕ) : ℝ) * m := by exact_mod_cast lt
  rw [Nat.cast_sub hl, Nat.cast_add, Nat.cast_ofNat] at lt'
  linarith [(div_lt_iff₀ hm).mpr lt']

/-- Even if only fully closed packet boundaries are used, one paid
group more than the seed in §6у buys a full group of decoding time.
All signs through packet n+1 are present at the start of packet n. -/
theorem ahead (cost slots : ℕ → ℝ) (D : ℝ)
    (bound : ∀ i, cost i ≤ D)
    (reserve : ∀ n, 0 ≤ ∑ i ∈ Finset.range n, (slots i - cost i))
    (n : ℕ) (cover : (∑ i ∈ Finset.range n, slots i) = (L : ℝ) + (J : ℝ) / m)
    (t : DelayTest L J N m 1) :
    ∑ i ∈ Finset.range (n+2), cost i ≤ 2*D + 3 + N := by
  have a := prefetched cost slots D 0 bound (by simpa using reserve) n
  rw [Finset.sum_range_succ _ (n+1)]
  linarith [paid_marks t, bound (n+1)]

#print axioms count_marks
#print axioms required_advance
#print axioms paid_marks
#print axioms ahead
end D0.PaidPreparation

/-! The second proof of the paid aperture uses only consecutive cuts
of one run. It never chooses a run after observing the new samples. -/
namespace D0.PaidPreparation

open D0.Foundation.VerifiabilityNecessity D0.Foundation.EndogenousActionQuantum

/-- The number of paid impulses missing in both projections is exactly
the number of unchanged pairs of prefix positions. -/
theorem missing_impulses (f n : ℕ → ℕ) (T : ℕ)
    (mono : ∀ i < T, f i ≤ f (i+1) ∧ n i ≤ n (i+1))
    (serial : ∀ i < T, f (i+1)+n (i+1) ≤ f i+n i+1) :
    f T + n T + ∑ i ∈ Finset.range T,
      (if f (i+1) = f i ∧ n (i+1) = n i then 1 else 0) = f 0 + n 0 + T := by
  induction T with
  | zero => simp
  | succ t ih =>
    have eq := ih (fun i h => mono i (by omega)) (fun i h => serial i (by omega))
    have := mono t (by omega)
    have := serial t (by omega)
    rw [Finset.sum_range_succ]
    split <;> omega

/-- The same paid prefixes have the same data for both budget tests.
A head that stood still while the first head stood still would predict
two different elapsed durations on this one pair. -/
theorem budget_impulses {R : Type*} (f n : ℕ → ℕ) (T : ℕ)
    (mono : ∀ i < T, f i ≤ f (i+1) ∧ n i ≤ n (i+1))
    (serial : ∀ i < T, f (i+1)+n (i+1) ≤ f i+n i+1)
    (receipt : ℕ → R) (tail : ℕ → ℕ) (fits : R → Bool → ℕ → Bool)
    (start : ∀ i ≤ T, ∀ z, fits (receipt i) true z = true ↔ i + tail i ≤ z)
    (resume : ∀ i ≤ T, ∀ z, fits (receipt i) false z = true ↔ tail i ≤ z)
    (same : ∀ i < T, f (i+1) = f i → n (i+1) = n i → receipt (i+1) = receipt i) :
    f T + n T = f 0 + n 0 + T := by
  have inj := two_origins (fun i : Fin (T+1) => receipt i) (fun i => i.val)
    (fun i => tail i) fits (fun i => start i (Nat.le_of_lt_succ i.isLt))
      (fun i => resume i (Nat.le_of_lt_succ i.isLt))
  have pos (i : ℕ) (hi : i < T) : ¬(f (i+1) = f i ∧ n (i+1) = n i) := by
    rintro ⟨a,b⟩
    exact Nat.succ_ne_self i
      (inj ⟨i+1, by omega⟩ ⟨i, by omega⟩ (same i hi a b))
  have eq := missing_impulses f n T mono serial
  rw [Finset.sum_eq_zero (fun i hi => if_neg (pos i (Finset.mem_range.mp hi))),
    Nat.add_zero] at eq
  exact eq

/-- Only positivity on the individual paid impulses is used here,
not a unit price hypothesis on transitions. -/
theorem action_impulses {P : VerificationProtocol} (A : ActionProtocol P)
    (f n : ℕ → ℕ) (T : ℕ) (s : ℕ → P.State)
    (mono : ∀ i < T, f i ≤ f (i+1) ∧ n i ≤ n (i+1))
    (serial : ∀ i < T, f (i+1)+n (i+1) ≤ f i+n i+1)
    (positive : ∀ i < T, 0 < A.action (s i) (s (i+1)))
    (same : ∀ i < T, f (i+1) = f i → n (i+1) = n i → s (i+1) = s i) :
    f T + n T = f 0 + n 0 + T := by
  have pos (i : ℕ) (hi : i < T) : ¬(f (i+1) = f i ∧ n (i+1) = n i) := by
    rintro ⟨a,b⟩
    have pay := positive i hi
    rw [same i hi a b, A.action_refl] at pay
    exact lt_irrefl _ pay
  have eq := missing_impulses f n T mono serial
  rw [Finset.sum_eq_zero (fun i hi => if_neg (pos i (Finset.mem_range.mp hi))),
    Nat.add_zero] at eq
  exact eq

#print axioms missing_impulses
#print axioms budget_impulses
#print axioms action_impulses
end D0.PaidPreparation

/-! Origin of an execution on a physical clock with internal phases.
The observed trials carry no optimality field. The comparison is always
against executable alternatives for the original complete initial state. -/
noncomputable section
namespace D0.PaidPreparation

open D0.Foundation.EndogenousActionQuantum

/-- A lower price for an elementary operation. A progress mark is a
serviced sign. Phase costs may be positive or negative on open paths. -/
structure Service (D : ProspectiveDynamics) where
  unitCost : ℝ
  pos : 0 < unitCost
  phase : D.State → ℝ
  marks : D.State → D.Action → ℕ
  floor : ∀ s a, D.allowed s a →
    unitCost * marks s a + phase (D.step s a) ≤ D.price s a + phase s

variable {D : ProspectiveDynamics} (S : Service D)

def Service.count (s : D.State) : List D.Action → ℕ
  | [] => 0
  | a :: w => S.marks s a + Service.count (D.step s a) w

theorem Service.path (s : D.State) (w : List D.Action) (run : D.executable s w) :
    S.unitCost * S.count s w + S.phase (D.run s w) ≤ D.totalPrice s w + S.phase s := by
  induction w generalizing s with
  | nil => simp [Service.count, ProspectiveDynamics.run, ProspectiveDynamics.totalPrice]
  | cons a w ih =>
    have next := ih (D.step s a) run.2
    rw [Service.count, Nat.cast_add, ProspectiveDynamics.run, ProspectiveDynamics.totalPrice]
    linarith [S.floor s a run.1]

/-- Stationary preparation of a finite window. The only price statistic
transferred through the physical clock is its actual mean in the test.
Neither the mean nor the chosen execution is required to hit the lower bound. -/
structure Trials {D : ProspectiveDynamics} (S : Service D) (Z W : Type)
    [Fintype Z] [Fintype W] [DecidableEq W] where
  prep : Z → D.State
  planned : Z → List D.Action
  executable : ∀ z, D.executable (prep z) (planned z)
  weight : Z → ℝ
  nonneg : ∀ z, 0 ≤ weight z
  full : ∑ z, weight z = 1
  word : Z → W
  size : W → ℕ
  recorded : ∀ z, S.count (prep z) (planned z) = size (word z)
  p : ℝ
  prob : 0 < p ∧ p < 1
  cut : ∑ w, p ^ size w = 1
  admit : ℕ → ℝ → Prop
  codes : ∀ ε : ℝ, 0 < ε → ∃ k : ℕ, 0 < k ∧ ∃ c, admit k c ∧
    let s (w : W) := ∑ z, if word z = w then weight z else 0
    c < k * (-(∑ w, s w * Real.log (s w)) / (-Real.log p) + ε)
  test : ∀ k c, admit k c →
    eventualTest (k * ((∑ z, weight z * D.totalPrice (prep z) (planned z)) / S.unitCost) - c)

variable {Z W : Type} [Fintype Z] [Fintype W] [DecidableEq W] {S : Service D}
  (T : Trials S Z W)

def Trials.balanced : Prop :=
  ∑ z, T.weight z * S.phase (D.run (T.prep z) (T.planned z)) =
    ∑ z, T.weight z * S.phase (T.prep z)

/-- Any nonnegative decomposition of the excess bill with the same mean
vanishes separately at all observations of positive weight. -/
theorem Trials.zero_gap (gap : Z → ℝ) (le : ∀ z, 0 ≤ gap z)
    (bill_gap : (∑ z, T.weight z * gap z) =
      (∑ z, T.weight z * D.totalPrice (T.prep z) (T.planned z)) -
        S.unitCost * (∑ z, T.weight z * T.size (T.word z))) :
    (∀ w, (∑ z, if T.word z = w then T.weight z else 0) = T.p ^ T.size w) ∧
    ∀ z, 0 < T.weight z → gap z = 0 := by
  let s (w : W) := ∑ z, if T.word z = w then T.weight z else 0
  let bill (z : Z) := D.totalPrice (T.prep z) (T.planned z)
  have pos (z : Z) : 0 ≤ T.weight z * gap z := mul_nonneg (T.nonneg z) (le z)
  have hs (w : W) : 0 ≤ s w := by
    apply Finset.sum_nonneg
    intro z _
    split
    · exact T.nonneg _
    · exact le_rfl
  have total : ∑ w, s w = 1 := by
    unfold s
    rw [Finset.sum_comm]
    simpa using T.full
  have mean : (∑ w, s w * T.size w) = ∑ z, T.weight z * T.size (T.word z) := by
    unfold s
    simp_rw [Finset.sum_mul]
    rw [Finset.sum_comm]
    simp [ite_mul]
  have paid : (∑ z, T.weight z * gap z) =
      (∑ z, T.weight z * bill z) - S.unitCost * (∑ w, s w * T.size w) := by
    rw [mean]
    exact bill_gap
  have ceiling := port_ceiling _ _ T.admit T.codes
    (fun k c a => sub_nonpos.mp (no_gain_of_test (T.test k c a)))
  have price : (∑ w, s w * T.size w) + (∑ z, T.weight z * gap z) / S.unitCost =
      (∑ z, T.weight z * bill z) / S.unitCost := by
    rw [paid]
    have := S.pos.ne'
    field_simp
    ring
  have nn : 0 ≤ ∑ z, T.weight z * gap z := Finset.sum_nonneg (fun z _ => pos z)
  obtain ⟨zero, law⟩ := entropy_clock T.p T.prob.1 T.prob.2 T.size s _
    (div_nonneg nn S.pos.le) hs total T.cut (price.le.trans ceiling)
  have no := (div_eq_zero_iff.mp zero).resolve_right S.pos.ne'
  refine ⟨congrFun law, fun z hz => ?_⟩
  have single := Finset.single_le_sum (fun i _ => pos i) (Finset.mem_univ z)
  rw [no] at single
  exact le_antisymm (nonpos_of_mul_nonpos_right single hz) (le z)

theorem Trials.attained (balance : T.balanced) :
    (∀ w, (∑ z, if T.word z = w then T.weight z else 0) = T.p ^ T.size w) ∧
    ∀ z, 0 < T.weight z →
      D.totalPrice (T.prep z) (T.planned z) + S.phase (T.prep z) =
        S.unitCost * S.count (T.prep z) (T.planned z) +
          S.phase (D.run (T.prep z) (T.planned z)) := by
  let bill (z : Z) := D.totalPrice (T.prep z) (T.planned z)
  let past (z : Z) := S.phase (T.prep z)
  let future (z : Z) := S.phase (D.run (T.prep z) (T.planned z))
  let gap (z : Z) := bill z + past z - (S.unitCost * T.size (T.word z) + future z)
  have le (z : Z) : 0 ≤ gap z := by
    have h := S.path _ _ (T.executable z)
    rw [T.recorded] at h
    exact sub_nonneg.mpr h
  have paid : (∑ z, T.weight z * gap z) =
      (∑ z, T.weight z * bill z) - S.unitCost * (∑ z, T.weight z * T.size (T.word z)) := by
    have keep : ∑ z, T.weight z * future z = ∑ z, T.weight z * past z := balance
    rw [Finset.mul_sum]
    simp only [gap, mul_sub, mul_add, Finset.sum_sub_distrib, Finset.sum_add_distrib,
      keep, mul_left_comm (T.weight _) S.unitCost]
    ring
  obtain ⟨law, zero⟩ := T.zero_gap gap le paid
  refine ⟨law, fun z hz => ?_⟩
  rw [T.recorded]
  exact sub_eq_zero.mp (zero z hz)

/-- Demand and terminal calibration are checked on the *same goal*
for all admissible alternatives. Their intermediate states and
finishing clocks can differ. No time or cost optimum is an input. -/
def Trials.execution (balance : T.balanced) (z : Z) (used : 0 < T.weight z) (goal : D.State → Prop)
    (hit : goal (D.run (T.prep z) (T.planned z)))
    (required : ∀ w, D.executable (T.prep z) w → goal (D.run (T.prep z) w) →
      T.size (T.word z) ≤ S.count (T.prep z) w)
    (boundary : ∀ w, D.executable (T.prep z) w → goal (D.run (T.prep z) w) →
      S.phase (D.run (T.prep z) (T.planned z)) ≤ S.phase (D.run (T.prep z) w)) :
    ProspectiveExecution D where
  initial := T.prep z
  goal := goal
  chosen := T.planned z
  chosen_executable := T.executable z
  chosen_goal := hit
  optimal w h g := by
    have obs := (T.attained balance).2 z used
    rw [T.recorded] at obs
    have need := Nat.cast_le (α := ℝ) |>.mpr (required w h g)
    linarith [mul_le_mul_of_nonneg_left need S.pos.le, boundary w h g, S.path _ _ h]

/-- A one-bit capability test, performed if selected after the handover. -/
def Service.offers (S : Service D) (s : D.State) (n : ℕ) (B : ℝ) : Prop :=
  ∃ w, D.executable s w ∧ n ≤ S.count s w ∧ D.totalPrice s w ≤ B

/-- A future test at the actual terminal phase witnesses its potential.
Any replacement preserving this opportunity has at least that potential.
The alternative need not reach the same terminal state or use the same clock. -/
theorem Service.compare_future (S : Service D) (nonneg : ∀ t, 0 ≤ S.phase t)
    (s t : D.State) (n : ℕ) (B : ℝ)
    (meter : S.phase s = S.unitCost * n - B) (keep : S.offers t n B) :
    S.phase s ≤ S.phase t := by
  obtain ⟨w, run, count, bill⟩ := keep
  have demand : (n : ℝ) ≤ S.count t w := by exact_mod_cast count
  linarith [S.path _ _ run, nonneg (D.run t w), mul_le_mul_of_nonneg_left demand S.pos.le]

/-- A single preserved service opportunity suffices at handover.
The time and amount are fixed by an independently checkable future test. -/
def Trials.with_future (balance : T.balanced) (z : Z) (used : 0 < T.weight z) (goal : D.State → Prop)
    (hit : goal (D.run (T.prep z) (T.planned z)))
    (required : ∀ w, D.executable (T.prep z) w → goal (D.run (T.prep z) w) →
      T.size (T.word z) ≤ S.count (T.prep z) w)
    (nonneg : ∀ s, 0 ≤ S.phase s)
    (n : ℕ) (B : ℝ)
    (meter : S.phase (D.run (T.prep z) (T.planned z)) = S.unitCost * n - B)
    (keep : ∀ s, goal s → S.offers s n B) :
    ProspectiveExecution D :=
  T.execution balance z used goal hit required (fun _ _ h =>
    S.compare_future nonneg _ _ n B meter (keep _ h))

/-- Price the same execution by the two measured remaining-work thresholds.
The work of an operation is unchanged. The credit is the drop in the bill
for the single outstanding order, with no second payment at an interior cut. -/
def carry (D : ProspectiveDynamics) (b : D.State → ℝ) : ProspectiveDynamics :=
  { D with price := fun s a => D.price s a + (b (D.step s a) - b s) }

theorem carry_run (b : D.State → ℝ) (s : D.State) (w : List D.Action) :
    (carry D b).run s w = D.run s w := by
  induction w generalizing s with
  | nil => rfl
  | cons a w ih => exact ih (D.step s a)

theorem carry_executable (b : D.State → ℝ) (s : D.State) (w : List D.Action) :
    (carry D b).executable s w ↔ D.executable s w := by
  induction w generalizing s with
  | nil => exact Iff.rfl
  | cons a w ih => exact and_congr Iff.rfl (ih (D.step s a))

theorem carry_cost (b : D.State → ℝ) (s : D.State) (w : List D.Action) :
    (carry D b).totalPrice s w = D.totalPrice s w + (b (D.run s w) - b s) := by
  induction w generalizing s with
  | nil => simp [ProspectiveDynamics.totalPrice, ProspectiveDynamics.run]
  | cons a w ih =>
    change D.price s a + (b (D.step s a) - b s) + (carry D b).totalPrice (D.step s a) w =
      D.price s a + D.totalPrice (D.step s a) w + (b (D.run (D.step s a) w) - b s)
    rw [ih]
    ring

/-- One fixed outstanding service order. Its measured price b may vary
at different ends of competing paths. Only the observed end has to offer
the order at its phase bound. There is no common resumption deadline. -/
def Trials.settle (balance : T.balanced) (z : Z) (used : 0 < T.weight z) (goal : D.State → Prop)
    (hit : goal (D.run (T.prep z) (T.planned z)))
    (required : ∀ w, D.executable (T.prep z) w → goal (D.run (T.prep z) w) →
      T.size (T.word z) ≤ S.count (T.prep z) w)
    (nonneg : ∀ s, 0 ≤ S.phase s)
    (n : ℕ) (b : D.State → ℝ)
    (meter : S.phase (D.run (T.prep z) (T.planned z)) =
         S.unitCost * n - b (D.run (T.prep z) (T.planned z)))
    (keep : ∀ s, goal s → S.offers s n (b s)) :
    ProspectiveExecution (carry D b) where
  initial := T.prep z
  goal := goal
  chosen := T.planned z
  chosen_executable := (carry_executable b _ _).mpr (T.executable z)
  chosen_goal := by rw [carry_run]; exact hit
  optimal w h g := by
    rw [carry_executable] at h
    rw [carry_run] at g
    rw [carry_cost, carry_cost]
    obtain ⟨u, run, size, cost⟩ := keep _ g
    have tail : (n : ℝ) ≤ S.count (D.run (T.prep z) w) u := by exact_mod_cast size
    have need := Nat.cast_le (α := ℝ) |>.mpr (required w h g)
    have obs := (T.attained balance).2 z used
    rw [T.recorded] at obs
    linarith [S.path _ _ run, S.path _ _ h, nonneg (D.run (D.run (T.prep z) w) u),
      mul_le_mul_of_nonneg_left tail S.pos.le, mul_le_mul_of_nonneg_left need S.pos.le]

/-- With a common calibrated order at both ends only the sustained
price of delivered signs remains in the full net bill. -/
theorem Trials.settled_bill (balance : T.balanced) (z : Z) (used : 0 < T.weight z)
    (n : ℕ) (b : D.State → ℝ)
    (start : S.phase (T.prep z) + b (T.prep z) = S.unitCost * n)
    (stop : S.phase (D.run (T.prep z) (T.planned z)) +
          b (D.run (T.prep z) (T.planned z)) = S.unitCost * n) :
    (carry D b).totalPrice (T.prep z) (T.planned z) = S.unitCost * T.size (T.word z) := by
  have obs := (T.attained balance).2 z used
  rw [T.recorded] at obs
  rw [carry_cost]
  linarith

/-- At preparation, a measured next order must survive each actual trial.
Only the starting state is used to set the amount and the deadline.
No balance or stationarity of hidden phases is assumed. -/
theorem Trials.retained (n : Z → ℕ) (B : Z → ℝ)
    (nonneg : ∀ s, 0 ≤ S.phase s)
    (initial : ∀ z, S.phase (T.prep z) = S.unitCost * n z - B z)
    (keep : ∀ z, S.offers (D.run (T.prep z) (T.planned z)) (n z) (B z)) :
    (∀ w, (∑ z, if T.word z = w then T.weight z else 0) = T.p ^ T.size w) ∧
    ∀ z, 0 < T.weight z →
      D.totalPrice (T.prep z) (T.planned z) = S.unitCost * T.size (T.word z) ∧
      S.phase (D.run (T.prep z) (T.planned z)) = S.phase (T.prep z) := by
  let gap (z : Z) := D.totalPrice (T.prep z) (T.planned z) - S.unitCost * T.size (T.word z)
  have held (z : Z) : S.phase (T.prep z) ≤ S.phase (D.run (T.prep z) (T.planned z)) :=
    S.compare_future nonneg _ _ _ _ (initial z) (keep z)
  have lower (z : Z) := S.path _ _ (T.executable z)
  have bill (z : Z) : 0 ≤ gap z := by
    have h := lower z
    rw [T.recorded] at h
    unfold gap
    linarith [held z]
  have paid : (∑ z, T.weight z * gap z) =
      (∑ z, T.weight z * D.totalPrice (T.prep z) (T.planned z)) -
        S.unitCost * (∑ z, T.weight z * T.size (T.word z)) := by
    rw [Finset.mul_sum]
    simp only [gap, mul_sub, Finset.sum_sub_distrib, mul_left_comm (T.weight _) S.unitCost]
  obtain ⟨law, zero⟩ := T.zero_gap gap bill paid
  refine ⟨law, fun z hz => ?_⟩
  have exactBill := sub_eq_zero.mp (zero z hz)
  have h := lower z
  rw [T.recorded, exactBill] at h
  exact ⟨exactBill, le_antisymm (by linarith) (held z)⟩

/-- A single pre-existing promise on every preparation suffices for optimality
when the same original goal also preserves it on competing executions. -/
def Trials.reserved (n : Z → ℕ) (B : Z → ℝ)
    (nonneg : ∀ s, 0 ≤ S.phase s)
    (initial : ∀ z, S.phase (T.prep z) = S.unitCost * n z - B z)
    (goal : Z → D.State → Prop)
    (hit : ∀ z, goal z (D.run (T.prep z) (T.planned z)))
    (keep : ∀ z s, goal z s → S.offers s (n z) (B z))
    (z : Z) (used : 0 < T.weight z)
    (required : ∀ w, D.executable (T.prep z) w → goal z (D.run (T.prep z) w) →
      T.size (T.word z) ≤ S.count (T.prep z) w) :
    ProspectiveExecution D where
  initial := T.prep z
  goal := goal z
  chosen := T.planned z
  chosen_executable := T.executable z
  chosen_goal := hit z
  optimal w h g := by
    have obs := (T.retained n B nonneg initial (fun i => keep i _ (hit i))).2 z used
    have bound := S.compare_future nonneg _ _ _ _ (initial z) (keep z _ g)
    have need := Nat.cast_le (α := ℝ) |>.mpr (required w h g)
    rw [obs.1]
    linarith [mul_le_mul_of_nonneg_left need S.pos.le, S.path _ _ h]

#print axioms Trials.retained
#print axioms Trials.reserved
#print axioms Trials.settle
#print axioms Trials.settled_bill
#print axioms Trials.with_future
#print axioms Service.path
#print axioms Trials.attained
#print axioms Trials.execution
end D0.PaidPreparation
end

/-! A finite old port may branch on incoming data and on the interruptions
of the other line. One operation is selected before the next disturbance. -/
noncomputable section
namespace D0.PaidPreparation

open Classical

structure Reader (Q A : Type) where
  allowed : Q → A → Prop
  next : Q → A → Q → Prop
  responds : ∀ q a, allowed q a → ∃ t, next q a t

variable {Q A : Type} [Fintype Q] (P : Reader Q A)

def Reader.step (s : Finset Q) : Finset Q :=
  Finset.univ.filter (fun q => ∃ a, P.allowed q a ∧ ∀ t, P.next q a t → t ∈ s)

def Reader.good : ℕ → Finset Q
  | 0 => Finset.univ
  | n + 1 => P.step (Reader.good n)

theorem Reader.next_iff (q : Q) (n : ℕ) :
    q ∈ P.good (n+1) ↔ ∃ a, P.allowed q a ∧ ∀ t, P.next q a t → t ∈ P.good n := by
  simp [Reader.good, Reader.step]

theorem Reader.shrink (n : ℕ) : P.good (n+1) ⊆ P.good n := by
  induction n with
  | zero => exact Finset.subset_univ _
  | succ n ih =>
    intro q h
    obtain ⟨a, ok, continuations⟩ := (P.next_iff q (n+1)).mp h
    exact (P.next_iff q n).mpr ⟨a, ok, fun t e => ih (continuations t e)⟩

theorem Reader.before {m n : ℕ} (le : m ≤ n) : P.good n ⊆ P.good m := by
  induction le with
  | refl => exact fun _ h => h
  | step h ih => exact Finset.Subset.trans (P.shrink _) ih

/-- After at most |Q| deletions there is one table working for all horizons.
This counts the whole relevant control, not only the label of the address. -/
theorem Reader.fixed :
    P.good (Fintype.card Q + 1) = P.good (Fintype.card Q) := by
  have propagate {n k : ℕ} (e : P.good (n+1) = P.good n) (h : n ≤ k) :
      P.good (k+1) = P.good k := by
    induction h with
    | refl => exact e
    | step h ih => exact congrArg P.step ih
  by_contra bad
  have bound (k : ℕ) (le : k ≤ Fintype.card Q + 1) :
      (P.good k).card + k ≤ Fintype.card Q := by
    induction k with
    | zero => simp [Reader.good]
    | succ k ih =>
      have neq : P.good (k+1) ≠ P.good k := fun e => bad (propagate e (by omega))
      have lt := Finset.card_lt_card (Finset.ssubset_iff_subset_ne.mpr ⟨P.shrink k, neq⟩)
      have prev := ih (by omega)
      omega
  have := bound (Fintype.card Q + 1) le_rfl
  omega

/-- Only the one selected move has to preserve each available deadline.
All its possible outcomes are included, even those of zero observed frequency. -/
theorem Reader.handover (q : Q) :
    q ∈ P.good (Fintype.card Q) ↔
      ∃ a, P.allowed q a ∧ ∀ t, P.next q a t →
        ∀ n < Fintype.card Q, q ∈ P.good n → t ∈ P.good n := by
  constructor
  · intro h
    obtain ⟨a, ok, closed⟩ :=
      (P.next_iff q _).mp (show q ∈ P.good (Fintype.card Q + 1) by rwa [P.fixed])
    exact ⟨a, ok, fun t e _ lt _ => P.before lt.le (closed t e)⟩
  · rintro ⟨a, ok, keep⟩
    suffices h : ∀ n ≤ Fintype.card Q, q ∈ P.good n from h _ le_rfl
    intro n le
    induction n with
    | zero => simp [Reader.good]
    | succ n ih =>
      exact (P.next_iff q n).mpr ⟨a, ok, fun t e => keep t e n le (ih (by omega))⟩

/-- A price answer claimed for an unchanged paid old record has to survive
the handover. Hidden state is allowed, but cannot change this answer. -/
theorem Reader.paid {R : Type} (receipt : Q → R) (q : Q) (a : A)
    (ok : P.allowed q a)
    (same : ∀ t, P.next q a t → receipt q = receipt t)
    (answer : R → ℕ → Prop)
    (check : ∀ t, t = q ∨ P.next q a t →
      ∀ n < Fintype.card Q, t ∈ P.good n ↔ answer (receipt t) n) :
    q ∈ P.good (Fintype.card Q) := by
  refine (P.handover q).mpr ⟨a, ok, ?_⟩
  intro t e n lt h
  rw [check t (.inr e) n lt, ← same t e]
  exact (check q (.inl rfl) n lt).mp h

theorem Reader.repeatable :
    ∀ q ∈ P.good (Fintype.card Q), ∃ a, P.allowed q a ∧
       ∀ t, P.next q a t → t ∈ P.good (Fintype.card Q) := by
  intro q h
  exact (P.next_iff q _).mp (by rwa [P.fixed])

#print axioms Reader.paid
#print axioms Reader.repeatable
end D0.PaidPreparation
end

/-! Conditional prices on the same finite histories.
The index contains a reachable finite past and one permitted next result.
The past mass is repeated over its allowed continuations. -/
noncomputable section
namespace D0.PaidPreparation

variable {Z : Type} [Fintype Z]

structure Observation (Z : Type) [Fintype Z] where
  p : ℝ
  prob : 0 < p ∧ p < 1
  joint : Z → ℝ
  nonneg : ∀ z, 0 ≤ joint z
  mass : ∑ z, joint z = 1
  past : Z → ℝ
  active : ∀ z, 0 < past z

variable (U : Observation Z)

def Observation.entropy :=
  -(∑ z, U.joint z * (Real.log (U.joint z) - Real.log (U.past z))) / (-Real.log U.p)

/-- All admitted packet costs face a test. The approximation is from above
and may use different grouping and admission parameters on the two sides. -/
def Observation.tested (bill : ℝ) : Prop :=
  ∃ admit : ℕ → ℝ → Prop,
    (∀ ε : ℝ, 0 < ε → ∃ k : ℕ, 0 < k ∧ ∃ c, admit k c ∧ c < k * (U.entropy + ε)) ∧
    (∀ k c, admit k c → eventualTest (k * bill - c))

/-- A sub-normalized comparison law, including possible unobserved branches.
Terms due to phase or pressure need only have the right mean sign. -/
theorem Observation.forced (r : Z → ℝ) (pos : ∀ z, 0 < r z)
    (capacity : ∑ z, U.past z * r z ≤ 1) (bill : ℝ) (test : U.tested bill)
    (floor : -(∑ z, U.joint z * Real.log (r z)) ≤ bill * (-Real.log U.p)) :
    (∀ z, U.joint z = U.past z * r z) ∧
    -(∑ z, U.joint z * Real.log (r z)) = bill * (-Real.log U.p) := by
  obtain ⟨admit, codes, tested⟩ := test
  have stop := port_ceiling _ _ admit codes
    (fun k c a => sub_nonpos.mp (no_gain_of_test (tested k c a)))
  have base : 0 < -Real.log U.p := neg_pos.mpr (Real.log_neg U.prob.1 U.prob.2)
  have cap := (le_div_iff₀ base).mp stop
  simp only [mul_sub, Finset.sum_sub_distrib] at cap
  let gap (z : Z) := U.past z * r z - U.joint z +
    U.joint z * Real.log (U.joint z) - U.joint z * Real.log (U.past z * r z)
  have step (z : Z) := atom_gap (U.nonneg z) (mul_pos (U.active z) (pos z))
  have nn (z : Z) : 0 ≤ gap z := (step z).1
  have total : 0 ≤ ∑ z, gap z := Finset.sum_nonneg (fun z _ => nn z)
  have eq : (∑ z, gap z) =
      (∑ z, U.past z * r z) - 1 + (∑ z, U.joint z * Real.log (U.joint z)) -
        ((∑ z, U.joint z * Real.log (U.past z)) + ∑ z, U.joint z * Real.log (r z)) := by
    simp only [gap, Real.log_mul (U.active _).ne' (pos _).ne', mul_add,
      Finset.sum_sub_distrib, Finset.sum_add_distrib, U.mass]
  refine ⟨fun z => ?_, by linarith⟩
  apply (step z).2
  have le := Finset.single_le_sum (fun i _ => nn i) (Finset.mem_univ z)
  exact le.trans (by linarith)

/-- A late independent comparison restricts the possible history prices,
while loss of access on this side tests the mean paid opportunity. -/
def Observation.side (L : Z → ℕ) : Prop :=
  (∑ z, U.past z * U.p ^ L z) ≤ 1 ∧ U.tested (∑ z, U.joint z * L z)

theorem Observation.paid_side (L : Z → ℕ) (a : U.side L) :
    ∀ z, U.joint z = U.past z * U.p ^ L z := by
  apply (U.forced (fun z => U.p ^ L z) (fun z => pow_pos U.prob.1 _) a.1 _ a.2 ?_).1
  simp only [Real.log_pow, ← mul_assoc, ← Finset.sum_mul, mul_neg]
  exact le_rfl

/-- Both actual reading prices, the measured single credit and the net
price agree, pointwise, for every permitted continuation of an active past. -/
theorem Observation.two_sides (first second : Z → ℕ)
    (a : U.side first) (b : U.side second) (credit : Z → ℕ)
    (measured : ∀ z, credit z = first z) :
    ∀ z, first z = second z ∧
      U.joint z = U.past z * U.p ^ (first z + second z - credit z) ∧
      (credit z : ℝ) * (-Real.log U.p) = Real.log (U.past z) - Real.log (U.joint z) := by
  intro z
  have f := U.paid_side _ a z
  have g := U.paid_side _ b z
  have e := mul_left_cancel₀ (U.active z).ne' (f.symm.trans g)
  have l := congrArg Real.log e
  rw [Real.log_pow, Real.log_pow] at l
  have ne := (Real.log_neg U.prob.1 U.prob.2).ne
  have same : first z = second z := by exact_mod_cast mul_right_cancel₀ ne l
  refine ⟨same, ?_, ?_⟩
  · rw [measured, Nat.add_sub_cancel_left]
    exact g
  · rw [measured, f, Real.log_mul (U.active z).ne' (pow_pos U.prob.1 _).ne', Real.log_pow]
    ring

#print axioms Observation.forced
#print axioms Observation.two_sides
end D0.PaidPreparation
end

/-! A single old input, with no reset or packet restriction. For a finite
horizon z is the ratio of compatible old cylinders to current true mass,
stopped and capped at D on its first crossing. -/
noncomputable section
namespace D0.PaidPreparation

def room (D x : ℝ) := 2*D*x-x^2

def changeEnergy (z : ℕ → ℝ) (i : ℕ) := (z (i+1)-z i)^2

theorem room_step (D : ℝ) (z : ℕ → ℝ) (i : ℕ) :
    room D (z (i+1)) + changeEnergy z i =
      room D (z i) + 2*((D-z i)*(z (i+1)-z i)) := by
  unfold room changeEnergy
  ring

/-- At a surviving leaf either the capped process has reached the barrier
or the total squared variation is at least the square of the barrier.
A nonpositive weighted drift follows from disjoint children on each fibre. -/
theorem single_input_bound {Ω : Type*} [Fintype Ω]
    (p : Ω → ℝ) (pos : ∀ w, 0 ≤ p w) (mass : ∑ w, p w = 1)
    (N : ℕ) (D : ℝ) (hd : 0 < D)
    (z : Ω → ℕ → ℝ) (start : ∀ w, z w 0 = 1)
    (bounded : ∀ w, 0 ≤ z w N ∧ z w N ≤ D)
    (drift : ∀ i < N, (∑ w, p w * ((D-z w i)*(z w (i+1)-z w i))) ≤ 0)
    (pending : Ω → ℝ)
    (survive : ∀ w, pending w = 0 ∨ (pending w = 1 ∧
      (z w N = D ∨ D^2 ≤ ∑ i ∈ Finset.range N, changeEnergy (z w) i))) :
    D * (∑ w, p w * pending w) ≤ 2 := by
  let bank (w : Ω) (n : ℕ) :=
    room D (z w n) + ∑ i ∈ Finset.range n, changeEnergy (z w) i
  have total (n : ℕ) (hn : n ≤ N) : ∑ w, p w * bank w n ≤ 2*D := by
    induction n with
    | zero =>
      simp only [bank, start, Finset.range_zero, Finset.sum_empty, add_zero,
        ← Finset.sum_mul, mass, one_mul, room]
      linarith
    | succ n ih =>
      have step (w : Ω) : p w * bank w (n+1) = p w * bank w n +
          2 * (p w * ((D-z w n)*(z w (n+1)-z w n))) := by
        unfold bank
        rw [Finset.sum_range_succ]
        linear_combination p w * room_step D (z w) n
      simp_rw [step]
      rw [Finset.sum_add_distrib, ← Finset.mul_sum]
      linarith [drift n hn, ih (by omega)]
  have each (w : Ω) : D^2 * pending w ≤ bank w N := by
    have spent : 0 ≤ ∑ i ∈ Finset.range N, changeEnergy (z w) i :=
      Finset.sum_nonneg (fun _ _ => sq_nonneg _)
    have left : 0 ≤ room D (z w N) := by
      obtain ⟨a, b⟩ := bounded w
      unfold room
      nlinarith [mul_nonneg a (sub_nonneg.mpr b)]
    unfold bank
    rcases survive w with no | ⟨yes, hit | cost⟩
    · rw [no, mul_zero]
      exact add_nonneg left spent
    · rw [yes, mul_one, hit]
      unfold room
      linarith
    · rw [yes, mul_one]
      exact cost.trans (le_add_of_nonneg_left left)
  have le := Finset.sum_le_sum (s := Finset.univ) (fun w _ =>
    mul_le_mul_of_nonneg_left (each w) (pos w))
  have eq (w : Ω) : p w * (D^2 * pending w) = D^2 * (p w * pending w) := by ring
  simp_rw [eq] at le
  rw [← Finset.mul_sum] at le
  apply le_of_mul_le_mul_left _ hd
  linarith [total N le_rfl]

/-- On the other side of the same test, a conserving allocation can
only lose finite prefixes by first leaving the half-unit band. -/
theorem replay_bound {Ω : Type*} [Fintype Ω]
    (p : Ω → ℝ) (pos : ∀ w, 0 ≤ p w) (mass : ∑ w, p w = 1)
    (N : ℕ) (z : Ω → ℕ → ℝ) (start : ∀ w, z w 0 = 1)
    (conserve : ∀ i < N, (∑ w, p w * ((z w i-1)*(z w (i+1)-z w i))) = 0)
    (budget : ℕ → ℝ)
    (inc : ∀ w i, i < N → changeEnergy (z w) i ≤ budget i)
    (lost : Ω → ℝ) (exit : ∀ w, lost w ≤ 4*(z w N-1)^2) :
    (∑ w, p w * lost w) ≤ 4 * ∑ i ∈ Finset.range N, budget i := by
  have total (n : ℕ) (hn : n ≤ N) :
      (∑ w, p w * (z w n-1)^2) ≤ ∑ i ∈ Finset.range n, budget i := by
    induction n with
    | zero => simp [start]
    | succ n ih =>
      have step (w : Ω) : p w * (z w (n+1)-1)^2 =
          p w * (z w n-1)^2 + 2 * (p w * ((z w n-1)*(z w (n+1)-z w n))) +
          p w * changeEnergy (z w) n := by
        unfold changeEnergy
        ring
      have extra := Finset.sum_le_sum (s := Finset.univ) (fun w _ =>
        mul_le_mul_of_nonneg_left (inc w n hn) (pos w))
      rw [← Finset.sum_mul, mass, one_mul] at extra
      simp_rw [step]
      rw [Finset.sum_add_distrib, Finset.sum_add_distrib, ← Finset.mul_sum,
        conserve n hn, mul_zero, add_zero, Finset.sum_range_succ]
      exact add_le_add (ih (by omega)) extra
  have le := Finset.sum_le_sum (s := Finset.univ) (fun w _ =>
    mul_le_mul_of_nonneg_left (exit w) (pos w))
  have eq (w : Ω) : p w * (4*(z w N-1)^2) = 4 * (p w * (z w N-1)^2) := by ring
  simp_rw [eq] at le
  rw [← Finset.mul_sum] at le
  exact le.trans (mul_le_mul_of_nonneg_left (total N le_rfl) (by norm_num))

#print axioms single_input_bound
#print axioms replay_bound
end D0.PaidPreparation
end

/-! Terminal accounting for one realized history. PRICE_OF_ORDER_RU
(65) supplies the log size of the first order and the terminal capacity
differences. Casts to real work do not remove the paid integer observations. -/
noncomputable section
namespace D0.PaidPreparation

/-- Two stopping bills on the same sequence of scheduled ticks.
Only the first and last d terms contribute to their difference. -/
theorem window_charge (C : ℕ → ℝ) (d N : ℕ) :
    (∑ i ∈ Finset.range N, (C (i+d) - C i)) =
    ∑ j ∈ Finset.range d, (C (N+j) - C j) := by
  have h := Finset.sum_range_add C d N
  rw [Nat.add_comm d N, Finset.sum_range_add C N d] at h
  simp only [Nat.add_comm d, Finset.sum_sub_distrib] at h ⊢
  linarith

/-- The two observed endpoint differences are separate. The first old
order loses V units beyond the leading price. The joint terminal capacity
has its own measured price W. No relation between V and W is an input. -/
theorem terminal_test {Ω : Type*} [Fintype Ω]
    (β : ℝ) (positive : 0 < β) (L V W C R P : Ω → ℝ) (M : ℝ)
    (law : ∀ x, P x = Real.exp (-β*(L x + V x)))
    (unit : ∑ x, P x = 1)
    (complete : ∀ x, C x + R x = 2 * L x + W x) :
    let value := fun x => Real.exp (-β*(C x - (L x+V x+M-R x)))
    (∀ x, value x = (∑ i, value i) * P x) ↔
    (∀ x y, W x - 2*V x = W y - 2*V y) := by
  intro value
  let factor := fun x => Real.exp (β*(M-(W x-2*V x)))
  have rule (x : Ω) : value x = factor x * P x := by
    unfold value factor
    rw [law, ← Real.exp_add]
    congr 1
    linear_combination -β * complete x
  constructor
  · intro h x y
    have single (i : Ω) : factor i = ∑ j, value j := by
      have pos : 0 < P i := by
        rw [law]
        exact Real.exp_pos _
      exact mul_right_cancel₀ pos.ne' ((rule i).symm.trans (h i))
    have e := Real.exp_injective ((single x).trans (single y).symm)
    have eq := mul_left_cancel₀ positive.ne' e
    linarith
  · intro h x
    have sum : (∑ i, value i) = factor x := by
      have eq (i : Ω) : value i = factor x * P i := by
        rw [rule]
        unfold factor
        rw [h i x]
      simp_rw [eq]
      rw [← Finset.mul_sum, unit, mul_one]
    rw [sum, rule]

/-- At a reached prefix the same conditional remaining bill gives
both the mean information gain and the backward update. -/
theorem terminal_visit {Ω : Type*} [Fintype Ω]
    (p J C R : Ω → ℝ) (mass : ∑ i, p i = 1)
    (current j0 c0 : ℝ) (bill : current = ∑ i, p i * R i) :
    let I := fun i => J i + current - R i
    let f := current - (2*j0 - c0)
    let g := fun i => R i - (2*(j0 + J i) - (c0 + C i))
    (∑ i, p i * I i) = (∑ i, p i * J i) ∧
    f = 2*(∑ i, p i * J i) - (∑ i, p i * C i) + (∑ i, p i * g i) ∧
    (∀ i, I i = C i - J i + f - g i) := by
  intro I f g
  have point (i : Ω) : I i = C i - J i + f - g i := by
    unfold I f g
    ring
  have gain : (∑ i, p i * I i) = ∑ i, p i * J i := by
    simp only [I, mul_sub, mul_add, Finset.sum_sub_distrib, Finset.sum_add_distrib,
      ← Finset.sum_mul, mass, one_mul]
    linarith
  refine ⟨gain, ?_, point⟩
  simp_rw [point] at gain
  simp only [mul_sub, mul_add, Finset.sum_sub_distrib, Finset.sum_add_distrib,
    ← Finset.sum_mul, mass, one_mul] at gain
  linarith

#print axioms window_charge
#print axioms terminal_test
#print axioms terminal_visit
end D0.PaidPreparation
end

/-! Fresh preparations and a single measured nonstationary path.
The public old word is fixed separately in each trial. -/
noncomputable section
namespace D0.PaidPreparation

/-- Compactness is used for starting a new comparison, with its own
initial queue. It is not asserted for all unfinished reader states. -/
theorem uniform_tail {K : Type*} [TopologicalSpace K]
    (states : Set K) (compact : IsCompact states) (risk : ℕ → K → ℝ)
    (mono : ∀ q ∈ states, Antitone (fun n => risk n q))
    (ε : ℝ) (openRisk : ∀ n, IsOpen {q | risk n q < ε})
    (eventual : ∀ q ∈ states, ∃ n, risk n q < ε) :
    ∃ n, ∀ q ∈ states, risk n q < ε := by
  let ok (q : K) (w : List Unit) := risk w.length q < ε
  have has (q : K) (h : q ∈ states) : ∃ w, ok q w := by
    obtain ⟨n, hn⟩ := eventual q h
    exact ⟨List.replicate n (), by simpa [ok] using hn⟩
  obtain ⟨n, all⟩ := compact_opportunity states compact ok (fun w => openRisk w.length) has
  refine ⟨n, fun q h => ?_⟩
  obtain ⟨w, le, hit⟩ := all q h
  exact lt_of_le_of_lt (mono q h le) hit

/-- Count compatible restarts through the end of this very sample.
No stationarity, infinite extension, or independence of starts is required. -/
theorem suffix_pressure (n : ℕ) (B : ℝ) (nonneg : 0 ≤ B)
    (x pending : ℕ → ℝ)
    (upper : ∀ i < n, x i ≤ B) (pos : ∀ i < n, 0 ≤ pending i)
    (admit : ∀ i < n, (∀ k ≤ n-i, 0 ≤ ∑ j ∈ Finset.range k, x (j+i)) →
      1 ≤ pending i) :
    (∑ i ∈ Finset.range n, x i) + shortage n x ≤ B * ∑ i ∈ Finset.range n, pending i := by
  induction n generalizing x pending with
  | zero => simp [shortage]
  | succ n ih =>
    let y (k : ℕ) := x (k+1)
    have tail := ih y (fun k => pending (k+1))
      (fun i h => upper (i+1) (by omega)) (fun i h => pos (i+1) (by omega))
      (fun i h cut => admit (i+1) (by omega) (fun k hk => by
        simpa only [y, Nat.add_assoc] using cut k (by omega)))
    have step : x 0 + shortage (n+1) x ≤ shortage n y + B * pending 0 := by
      by_cases h : shortage (n+1) x ≤ 0
      · have ready := admit 0 (by omega) (by
          simpa using (shortage_iff (n+1) x 0).mp h)
        have nn := (shortage_iff n y _).mp le_rfl 0 (Nat.zero_le _)
        simp only [Finset.range_zero, Finset.sum_empty] at nn
        linarith [upper 0 (by omega), mul_le_mul_of_nonneg_left ready nonneg]
      · rw [shortage] at h ⊢
        rw [max_eq_right (by simp only [max_le_iff, le_refl, true_and] at h
                             exact le_of_not_ge h)]
        change x 0 + (shortage n y - x 0) ≤ _
        linarith [mul_nonneg nonneg (pos 0 (by omega))]
    rw [Finset.sum_range_succ', Finset.sum_range_succ']
    unfold y at step tail
    linarith

/-- If marks and phase are independent, a decoder using the stored
time word can guess only as many phase classes at each mark prefix as
it has distinct eligible reports. Here 'hit' counts the contribution
to the probability of a correct guess, not a conditional probability. -/
theorem phase_capacity {U : Type*} [Fintype U]
    (p hit m : U → ℝ) (width atoms rooms : ℝ)
    (pos : 0 ≤ width) (nn : ∀ u, 0 ≤ m u)
    (small : ∀ u, p u ≤ width)
    (independent : ∀ u, atoms * hit u ≤ p u * m u)
    (capacity : (∑ u, m u) ≤ rooms) :
    atoms * (∑ u, hit u) ≤ width * rooms := by
  rw [Finset.mul_sum]
  calc
    _ ≤ ∑ u, width * m u := Finset.sum_le_sum (fun u _ =>
      (independent u).trans (mul_le_mul_of_nonneg_right (small u) (nn u)))
    _ ≤ width * rooms := by
      rw [← Finset.mul_sum]
      exact mul_le_mul_of_nonneg_left capacity pos

/-- Count all receipts with a look-back included in the same budget.
There are at most j+1 observed pasts at depth j. Each placement costs
a factor r per step of access, in addition to the remaining message. -/
theorem paid_past_budget (n : ℕ) (r width : ℝ)
    (hr : 0 ≤ r) (less : r < 1) (hw : 0 ≤ width) (count : ℕ → ℝ)
    (cost : ∀ j < n, count j ≤ width * ((j : ℝ) + 1) * r ^ j) :
    (∑ j ∈ Finset.range n, count j) ≤ width / (1-r)^2 := by
  have series (k : ℕ) :
      (∑ j ∈ Finset.range k, width * ((j : ℝ) + 1) * r ^ j) * (1-r)^2 =
        width * (1 - r ^ k * (1 + k * (1-r))) := by
    induction k with
    | zero => simp
    | succ k ih =>
      rw [Finset.sum_range_succ, add_mul, ih, pow_succ, Nat.cast_succ]
      ring
  have one : 0 < 1-r := sub_pos.mpr less
  refine (Finset.sum_le_sum (s := Finset.range n)
    (fun j hj => cost j (Finset.mem_range.mp hj))).trans ?_
  rw [le_div_iff₀ (by positivity : 0 < (1-r)^2), series]
  have rest : 0 ≤ width * (r ^ n * (1 + n * (1-r))) := by positivity
  linarith

/-- At visits to the same recorded neighbourhood, a forecast obeying
the stated local oscillation bound is tested by the actual responses.
All quantities are unnormalised counts except for the forecast and errors. -/
theorem visit_forecast (n : ℕ) (visits prediction hits : ℕ → ℝ)
    (p q ε sampling table : ℝ)
    (localError : ∀ i < n, |visits i * (prediction i - p)| ≤ visits i * ε)
    (observed : |∑ i ∈ Finset.range n, (hits i - visits i * prediction i)| ≤ sampling)
    (measured : |∑ i ∈ Finset.range n, (hits i - visits i * q)| ≤ table) :
    |(∑ i ∈ Finset.range n, visits i) * (p-q)| ≤
      (∑ i ∈ Finset.range n, visits i) * ε + sampling + table := by
  have osc : |∑ i ∈ Finset.range n, visits i * (prediction i - p)| ≤
      (∑ i ∈ Finset.range n, visits i) * ε := by
    rw [Finset.sum_mul]
    exact (Finset.abs_sum_le_sum_abs _ _).trans
      (Finset.sum_le_sum (fun i hi => localError i (Finset.mem_range.mp hi)))
  have eq : (∑ i ∈ Finset.range n, visits i * (prediction i - p)) +
      (∑ i ∈ Finset.range n, (hits i - visits i * prediction i)) +
      (∑ i ∈ Finset.range n, visits i) * (p-q) =
        ∑ i ∈ Finset.range n, (hits i - visits i * q) := by
    rw [Finset.sum_mul, ← Finset.sum_add_distrib, ← Finset.sum_add_distrib]
    exact Finset.sum_congr rfl (fun i _ => by ring)
  rw [abs_le] at osc observed measured ⊢
  constructor <;> linarith

/-- A single phase pool would split additively. At the first
two horizons the same left cell fixes the scale. Even the largest
permitted refund on the right cannot cover this deficit. -/
theorem phase_split (f parent first second : ℝ)
    (lo : 40 / 100 ≤ f) (hi : f ≤ 41 / 100)
    (old : (1-f)^2 * (8/13) ≤ parent)
    (young : first ≤ f^2) (last : second ≤ (1-2*f)^2) :
    3/500 < parent - (first + second) := by
  have a : (59/100 : ℝ)^2 ≤ (1-f)^2 := by
    apply pow_le_pow_left₀ <;> linarith
  have b : f^2 ≤ (41/100 : ℝ)^2 := by
    apply pow_le_pow_left₀ <;> linarith
  have c : (1-2*f)^2 ≤ (1/5 : ℝ)^2 := by
    apply pow_le_pow_left₀ <;> linarith
  linarith

/-- Two independently chosen schedules split into both diagonal
rectangles and the two distinguishable mixed rectangles. -/
theorem phase_pairs (m k : ℕ) :
    (m+k)^2 = m^2 + k^2 + 2*m*k := by ring

/-- The leftmost cell has no possible refund. When the service
capacity already has the required square ratio, matching weights
on the same leaves is equivalent to no mean refund anywhere. -/
theorem phase_refund {U : Type*} (root : U) (v w refund : U → ℝ)
    (square : ∀ u, w u = 2 * v u - refund u)
    (leftmost : refund root = 0) :
    (∀ u t, w u - 2 * v u = w t - 2 * v t) ↔ ∀ u, refund u = 0 := by
  constructor
  · intro h u
    linarith [h u root, square root, square u]
  · intro h u t
    linarith [h u, h t, square u, square t]

#print axioms phase_split
#print axioms phase_pairs
#print axioms phase_refund
#print axioms paid_past_budget
#print axioms visit_forecast
#print axioms phase_capacity
#print axioms uniform_tail
#print axioms suffix_pressure
end D0.PaidPreparation
end

/-! Price of ongoing service. The continuation offered after a cut
does not have to be the realised one. Its cost to the cut is fixed. -/
namespace D0.PaidPreparation

/-- The least stock which makes the remaining deliveries feasible.
A witness that uses the whole budget at one later deadline suffices. -/
theorem reserved_stock {Ω : Type*} (allowed : Ω → ℕ → Prop)
    (supply : ℕ → ℕ) (charge : Ω → ℕ → ℕ) (now paid stock : ℕ)
    (fits : ∀ u j, allowed u j → charge u j ≤ supply j)
    (tight : ∃ u j, allowed u j ∧ charge u j = supply j) :
    (∀ u j, allowed u j →
      charge u j + supply now ≤ paid + supply j + stock) ↔
      supply now ≤ paid + stock := by
  constructor
  · intro h
    obtain ⟨u, j, ok, full⟩ := tight
    have := h u j ok
    omega
  · intro h u j ok
    have := fits u j ok
    omega

/-- At the next tight deadline a transfer is bounded by other genuinely
paid resources. Borrowing stock does not constitute final savings. -/
theorem transfer_limit {Ω : Type*} (allowed : Ω → ℕ → Prop)
    (supply : ℕ → ℕ) (charge added : Ω → ℕ → ℕ) (transferred : ℕ)
    (paid : ∀ u j, allowed u j → charge u j + transferred ≤ supply j + added u j)
    (u : Ω) (j : ℕ) (ok : allowed u j) (tight : charge u j = supply j) :
    transferred ≤ added u j := by
  have := paid u j ok
  omega

/-- On a finite menu, a common transfer works precisely when it fits
under the least slack. The empty menu is intentionally excluded. -/
theorem deadline_menu {Ω : Type*} (s : Finset Ω) (active : s.Nonempty)
    (supply charge : Ω → ℕ) (fits : ∀ u ∈ s, charge u ≤ supply u) (r : ℕ) :
    (∀ u ∈ s, charge u + r ≤ supply u) ↔
      r ≤ s.inf' active (fun u => supply u - charge u) := by
  rw [Finset.le_inf'_iff]
  constructor
  · intro h u hu
    have := h u hu
    omega
  · intro h u hu
    have b := h u hu
    have a := fits u hu
    omega

/-- All phases below the current threshold can temporarily save one unit.
Comparing along one actual continuation detects whether it must be kept. -/
theorem stock_balance (supply charge held : ℕ → ℕ)
    (balance : ∀ i, held i + charge i = supply i)
    (i j : ℕ) (step : i ≤ j) (grow : Monotone supply) (work : Monotone charge) :
    held i + (supply j - supply i) = (charge j - charge i) + held j := by
  have hi := balance i
  have hj := balance j
  have a := grow step
  have b := work step
  omega

#print axioms reserved_stock
#print axioms transfer_limit
#print axioms deadline_menu
#print axioms stock_balance
end D0.PaidPreparation

/-! One equality after the source disappears. In a fixed context the
two observations below erase different last answers. -/
namespace D0.PaidPreparation

open D0.Foundation.VerifiabilityNecessity D0.Foundation.EndogenousActionQuantum

section Erasure
variable {X A B : Type*} [Fintype A] [Fintype B]

/-- Messages already determined by the surviving observation. -/
noncomputable def singles (s : Finset X) (f : X → A) : Finset X := by
  classical
  exact s.filter fun x => ∀ y ∈ s, f y = f x → y = x

theorem fewer_singles (s : Finset X) (f : X → A)
    (crowded : Fintype.card A < s.card) :
    (singles s f).card < Fintype.card A := by
  classical
  have mem {x : X} : x ∈ singles s f ↔
      x ∈ s ∧ ∀ y ∈ s, f y = f x → y = x := Finset.mem_filter
  have inj : Set.InjOn f ↑(singles s f) := by
    intro x hx y hy eq
    exact (mem.mp hy).2 x (mem.mp hx).1 eq
  have small : (singles s f).image f ⊂ Finset.univ := by
    refine ⟨Finset.subset_univ _, fun all => ?_⟩
    have subset : s ⊆ singles s f := by
      intro x hx
      obtain ⟨y, hy, e⟩ := Finset.mem_image.mp (all (Finset.mem_univ (f x)))
      rwa [(mem.mp hy).2 x hx e.symm]
    have a := Finset.card_le_card subset
    have b := Finset.card_le_univ ((singles s f).image f)
    rw [Finset.card_image_iff.mpr inj] at b
    omega
  simpa only [Finset.card_image_iff.mpr inj, Finset.card_univ] using
    Finset.card_lt_card small

/-- Sharp bound per common context. With two alphabets of sizes r,s
at least two, all but r+s-2 messages have a separate rival for either
erasure. Both rivals are relative to the same genuine message. -/
theorem two_erasures (s : Finset X) (a : X → A) (b : X → B)
    (ra : 2 ≤ Fintype.card A) (rb : 2 ≤ Fintype.card B) :
    ∃ t : Finset X, t ⊆ s ∧ s.card + 2 ≤ t.card + Fintype.card A + Fintype.card B ∧
      ∀ x ∈ t, (∃ y ∈ s, a y = a x ∧ y ≠ x) ∧ (∃ z ∈ s, b z = b x ∧ z ≠ x) := by
  classical
  let bad := singles s a ∪ singles s b
  have sub : bad ⊆ s := Finset.union_subset
    (Finset.filter_subset _ _) (Finset.filter_subset _ _)
  have small : bad.card + 2 ≤ Fintype.card A + Fintype.card B := by
    have x := Finset.card_le_card sub
    by_cases h : Fintype.card A < s.card
    · by_cases k : Fintype.card B < s.card
      · have q := Finset.card_union_le (singles s a) (singles s b)
        have qa := fewer_singles s a h
        have qb := fewer_singles s b k
        unfold bad
        omega
      · omega
    · omega
  refine ⟨s \ bad, Finset.sdiff_subset, ?_, ?_⟩
  · rw [Finset.card_sdiff_of_subset sub]
    omega
  · intro x hx
    obtain ⟨hs, hn⟩ := Finset.mem_sdiff.mp hx
    simp only [bad, Finset.mem_union, singles, Finset.mem_filter, hs, true_and,
      not_or] at hn
    constructor
    · by_contra! e
      exact hn.1 e
    · by_contra! e
      exact hn.2 e

end Erasure

#print axioms fewer_singles
#print axioms two_erasures
end D0.PaidPreparation

/-! A real extra transition has a lower action bound only in the stated
units. The next two bounds concern one fixed, auditable continuation. -/
namespace D0.PaidPreparation
open D0.Foundation.VerifiabilityNecessity D0.Foundation.EndogenousActionQuantum

/-- If a second start can supply at most one unit and actually needs
a separate nonidentity transition in those units, it gives no net gain. -/
theorem charged_start {P : VerificationProtocol} (A : ActionProtocol P)
    (x y : P.State) (changed : x ≠ y) (gain : ℝ) (one : gain ≤ 1) :
    gain - A.action x y ≤ 0 :=
  sub_nonpos.mpr (one.trans (A.action_nontrivial _ _ changed))

/-- Compare an uncut supply with a new rounded calendar. A single
extra unit is visible precisely as the defect of additivity. -/
theorem split_defect (b : ℕ → ℤ) (m k l : ℕ) :
    let e := fun i j => b i + b j - b (i+j)
    b k - (b (m+k) - b m) = e m k ∧
    e m k + e (m+k) l = e m (k+l) + e k l := by
  dsimp only
  rw [Nat.add_assoc]
  omega

/-- The set of messages coverable by short words, by an erasure
without a rival or by a clock exception is too small. On the other
messages the price must also fit at a single later tight deadline.
Payment is signed so that an actual refund is counted only once. -/
theorem late_price {X : Type*} (s short single late : Finset X)
    (gap : short.card + single.card + late.card < s.card)
    (price nominal extra : ℤ) (length : X → ℤ)
    (small : ∀ x ∈ s, length x < nominal → x ∈ short)
    (paid : ∀ x ∈ s, x ∉ single → x ∉ late → nominal ≤ length x →
      ∃ B cost grant : ℤ, cost = B ∧ grant ≤ extra ∧
        cost + length x ≤ B + price + grant) :
    nominal ≤ price + extra := by
  classical
  by_contra! cheap
  have sub : s ⊆ short ∪ single ∪ late := by
    intro x hx
    simp only [Finset.mem_union]
    by_contra! missed
    obtain ⟨⟨h₁, h₂⟩, h₃⟩ := missed
    have ge : nominal ≤ length x := le_of_not_gt fun bad => h₁ (small x hx bad)
    obtain ⟨B, cost, grant, eq, cap, fits⟩ := paid x hx h₂ h₃ ge
    omega
  have h := Finset.card_le_card sub
  have h₁ := Finset.card_union_le short single
  have h₂ := Finset.card_union_le (short ∪ single) late
  omega

/-- A common, nondecreasing reserve may change between the receipt
and its witness. Total overestimation on a window is bounded by its
boundary stock plus the explicit charge on exceptional dates. -/
theorem delayed_credit (H discount bad : ℕ → ℝ) (d k N : ℕ)
    (nonneg : ∀ i, 0 ≤ H i) (grow : Monotone H)
    (lo : ∀ i < N, H (i+d) ≤ discount i)
    (hi : ∀ i < N, discount i ≤ H (i+(d+k)) + bad i) :
    0 ≤ ∑ i ∈ Finset.range N, (discount i - H i) ∧
    ∑ i ∈ Finset.range N, (discount i - H i) ≤
      ((d+k : ℕ) : ℝ) * H (N+(d+k)) + ∑ i ∈ Finset.range N, bad i := by
  constructor
  · exact Finset.sum_nonneg fun i hi =>
      sub_nonneg.mpr ((grow (Nat.le_add_right _ _)).trans (lo i (Finset.mem_range.mp hi)))
  · calc
      _ ≤ ∑ i ∈ Finset.range N, ((H (i+(d+k)) - H i) + bad i) := by
        refine Finset.sum_le_sum fun i h => ?_
        linarith [hi i (Finset.mem_range.mp h)]
      _ = (∑ j ∈ Finset.range (d+k), (H (N+j) - H j)) +
          ∑ i ∈ Finset.range N, bad i := by
        rw [Finset.sum_add_distrib, window_charge]
      _ ≤ (∑ _j ∈ Finset.range (d+k), H (N+(d+k))) +
          ∑ i ∈ Finset.range N, bad i := by
        refine add_le_add ?_ le_rfl
        refine Finset.sum_le_sum fun j hj => ?_
        exact (sub_le_self _ (nonneg j)).trans (grow
          (Nat.add_le_add_left (Finset.mem_range.mp hj).le N))
      _ = _ := by simp

#print axioms charged_start
#print axioms split_defect
#print axioms late_price
#print axioms delayed_credit
end D0.PaidPreparation

/-! A finite set of future deadlines. Phase ranks preserve all weak
inequalities, including the two boundary cases of a timing cell. -/
namespace D0.PaidPreparation

/-- Two probes suffice for the common transferable amount even when
money available above the nominal schedule rises and falls. -/
theorem funding_thresholds {ι : Type*} (s : Finset ι) (ne : s.Nonempty)
    (q phase : ι → ℕ) (r a b : ℕ) (u v : ι)
    (base : ∀ j ∈ s, r ≤ q j)
    (hu : u ∈ s) (low : q u = r) (hv : v ∈ s) (near : q v ≤ r+1)
    (top : ∀ j ∈ s, q j = r → phase j ≤ phase u)
    (next : ∀ j ∈ s, q j ≤ r+1 → phase j ≤ phase v) :
    let g := s.inf' ne (fun j => q j + (if phase j ≤ a then 1 else 0) +
                                        (if phase j ≤ b then 1 else 0))
    r ≤ g ∧ g ≤ r+2 ∧
    (r+1 ≤ g ↔ phase u ≤ a ∨ phase u ≤ b) ∧
    (r+2 ≤ g ↔ (phase u ≤ a ∧ phase u ≤ b) ∧
                  (phase v ≤ a ∨ phase v ≤ b)) := by
  dsimp only
  have hu' := Finset.inf'_le (s := s)
    (fun j => q j + (if phase j ≤ a then 1 else 0) +
                    (if phase j ≤ b then 1 else 0)) hu
  refine ⟨?_, ?_, ?_, ?_⟩
  · rw [Finset.le_inf'_iff]
    intro j hj
    have := base j hj
    omega
  · split_ifs at hu' <;> omega
  · rw [Finset.le_inf'_iff]
    constructor
    · intro h
      have := h u hu
      split_ifs at this <;> omega
    · intro h j hj
      have := base j hj
      have t := top j hj
      split_ifs <;> omega
  · rw [Finset.le_inf'_iff]
    constructor
    · intro h
      constructor
      · have := h u hu
        split_ifs at this <;> omega
      · have := h v hv
        split_ifs at this <;> omega
    · intro h j hj
      have := base j hj
      have t := top j hj
      have n := next j hj
      split_ifs <;> omega

/-- Upper and lower bounds on window income put the observed
excesses in phase order, irrespective of the chronological order. -/
theorem funding_order (B b : ℕ → ℤ) (x : ℕ → ℝ)
    (window : ∀ i j, i < j →
      2*(b (j-i)-1) ≤ B j - B i ∧ B j - B i ≤ 2*b (j-i))
    (rounding : ∀ i j, i < j →
      b (j-i) - (b j - b i) = if x i < x j then 1 else 0)
    (m n : ℕ) (lt : x m < x n) :
    B m - 2*b m ≤ B n - 2*b n := by
  rcases lt_trichotomy m n with h | h | h
  · have t := window m n h
    have e := rounding m n h
    rw [if_pos lt] at e
    omega
  · rw [h]
  · have t := window n m h
    have e := rounding n m h
    rw [if_neg (not_lt.mpr lt.le)] at e
    omega

#print axioms funding_thresholds
#print axioms funding_order
end D0.PaidPreparation

namespace D0.PaidPreparation

/-- Common packing argument for a measured binary supplement. -/
theorem probe_bound {X : Type*} (s short single : Finset X) (Q : ℕ)
    (labels : s.card = 2 * Q^2) (price now grant cap : ℤ) (length : X → ℤ)
    (realise : price ≤ 2 - grant) (delay : now+1 ≤ grant + cap)
    (byCut : ∀ x ∈ s, length x ≤ now + price)
    (one : short.card ≤ Q^2) (small : ∀ x ∈ s, length x < 2 → x ∈ short)
    (sparse : (∀ x ∈ s, length x ≤ cap) → single.card < Q^2)
    (paid : ∀ x ∈ s, x ∉ single → 2 ≤ length x →
      ∃ B cost : ℤ, B - cost ≤ grant ∧ cost + length x ≤ B + price) :
    price = 2 - grant := by
  by_contra! fail
  have count := sparse (by intro x hx; have := byCut x hx; omega)
  have gap : short.card + single.card + (∅ : Finset X).card < s.card := by
    rw [Finset.card_empty]
    omega
  have t : (2 : ℤ) ≤ price + grant := by
    apply late_price s short single ∅ gap price 2 grant length small
    intro x hx no _ ge
    obtain ⟨B, cost, extra, fits⟩ := paid x hx no ge
    exact ⟨cost, cost, B-cost, rfl, extra, by omega⟩
  omega

/-- A measured equality on two orders and one additional bit. The
record is unrestricted except for a self-terminating address, the
erasure bound on the long pages and the actual late cost certificate.
No sign is forced to be sent. The surplus is inferred by subtraction. -/
theorem probe_price {X : Type*} (s short single : Finset X) (Q : ℕ)
    (alphabet : 9 ≤ Q) (labels : s.card = 2 * Q^2)
    (price now grant : ℤ) (length : X → ℤ)
    (realise : price ≤ 2 - grant) (delay : now ≤ grant + 2)
    (byCut : ∀ x ∈ s, length x ≤ now + price)
    (one : short.card ≤ Q^2) (small : ∀ x ∈ s, length x < 2 → x ∈ short)
    (pages : (∀ x ∈ s, length x ≤ 3) → single.card ≤ 5*(2*Q-2))
    (paid : ∀ x ∈ s, x ∉ single → 2 ≤ length x →
      ∃ B cost : ℤ, B - cost ≤ grant ∧ cost + length x ≤ B + price) :
    price = 2 - grant := by
  apply probe_bound s short single Q labels price now grant 3 length
    realise (by omega) byCut one small _ paid
  intro h
  apply lt_of_le_of_lt (pages h)
  have t : 10*Q < Q^2 + 10 := by nlinarith
  omega

#print axioms probe_bound
#print axioms probe_price
end D0.PaidPreparation

/-! One later settlement against two disjoint, already paid receipts.
There are no new signs from the earlier windows. -/
namespace D0.PaidPreparation

/-- If the sum is at most n times the minimum plus n-2, two different
parts must have attained the minimum. Parts can be disjoint by construction. -/
theorem two_previous_bills {ι : Type*} (s : Finset ι) (fee : ι → ℕ) (base : ℕ)
    (lower : ∀ i ∈ s, base ≤ fee i)
    (small : (∑ i ∈ s, fee i) + 2 ≤ s.card * (base+1)) :
    ∃ i ∈ s, ∃ j ∈ s, i ≠ j ∧ fee i = base ∧ fee j = base := by
  classical
  have exists_min (t : Finset ι) (sub : t ⊆ s)
      (under : (∑ i ∈ t, fee i) < t.card * (base+1)) : ∃ i ∈ t, fee i = base := by
    by_contra! all
    have h : (∑ _i ∈ t, (base+1)) ≤ ∑ i ∈ t, fee i := by
      apply Finset.sum_le_sum
      intro i hi
      have := all i hi
      have := lower i (sub hi)
      omega
    simp only [Finset.sum_const, smul_eq_mul] at h
    omega
  obtain ⟨i, hi, eq⟩ := exists_min s (Finset.Subset.refl s) (by omega)
  have e := Finset.sum_erase_add _ fee hi
  have c := Finset.card_erase_add_one hi
  have lt : (∑ j ∈ s.erase i, fee j) < (s.erase i).card * (base+1) := by
    rw [← c, Nat.add_mul, Nat.one_mul] at small
    omega
  obtain ⟨j, hj, ej⟩ := exists_min (s.erase i) (Finset.erase_subset i s) lt
  exact ⟨i, hi, j, (Finset.mem_erase.mp hj).2, (Finset.mem_erase.mp hj).1.symm, eq, ej⟩

/-- A late check can temporarily recognize at most the sum of two
receipts. Any ordinary income not recognized is returned after the deadline.
d counts the long clocks before transfer. r bounds the retained excess
from below, even if the income drops after the cut. -/
theorem receipt_margin (b spent d q r low one two next income : ℤ)
    (cut : spent = 2*b-2+d) (before : 0 ≤ d)
    (first : low ≤ one) (second : low ≤ two)
    (cap : next ≤ 2*low+2)
    (atCut : r ≤ q) (funded : spent + next + r ≤ income) :
    let slack := min income (2*b+q+one+two) - (spent+next)
    r-d ≤ slack ∧
    (q = r → one = low → two = low → next = 2*low+2 → slack = r-d) := by
  dsimp only
  rw [min_def]
  split <;> constructor <;> intros <;> omega

/-- On the leftmost clock cell an unchanged price and at least one
authorized pair of flags determine the permitted rule in this model. -/
theorem admissible_flags (ok : Bool → Bool → Prop) (base : ℤ)
    (somePair : ∃ x y, ok x y)
    (unchanged : ∀ x y, ok x y →
      base + (if x then 1 else 0) + (if y then 1 else 0) ≤ base) :
    ∀ x y, ok x y ↔ x = false ∧ y = false := by
  have h (x y : Bool) (e : ok x y) : x = false ∧ y = false := by
    have p := unchanged x y e
    cases x <;> cases y <;> simp at p ⊢
  obtain ⟨a,b,hab⟩ := somePair
  obtain ⟨rfl,rfl⟩ := h a b hab
  rintro x y
  exact ⟨h x y, by rintro ⟨rfl,rfl⟩; exact hab⟩

#print axioms two_previous_bills
#print axioms receipt_margin
#print axioms admissible_flags
end D0.PaidPreparation

namespace D0.PaidPreparation

/-- A single older interval gives a common bill. At phase separation
at least one half, two old short charges cannot be followed by two long
ones of that length from a cut at which both cumulative charges were short. -/
theorem mixed_receipt (a b pastLeft pastRight cut mark : ℝ)
    (apart : 1 ≤ 2*(b-a))
    (samePhases : pastRight-pastLeft = b-a ∨ pastRight-pastLeft = b-a-1)
    (unitLeft : pastLeft < 1) (unitRight : pastRight < 1)
    (shortLeft : mark ≤ pastLeft) (shortRight : mark ≤ pastRight)
    (cutShort : cut ≤ a) : mark < b-cut := by
  rcases samePhases with h | h <;> linarith

/-- For a binary supplement, enough orders force one long page with
two rivals even if a terminal check has raised the bill. -/
theorem calibrated_probe {X : Type*} (s short single : Finset X) (Q : ℕ)
    (alphabet : 35 ≤ Q) (labels : s.card = 2 * Q^2)
    (price now r d : ℤ) (length : X → ℤ)
    (realise : price ≤ 2 - r + d) (delay : now + d ≤ r + 4)
    (byCut : ∀ x ∈ s, length x ≤ now + price)
    (one : short.card ≤ Q^2) (small : ∀ x ∈ s, length x < 2 → x ∈ short)
    (pages : (∀ x ∈ s, length x ≤ 5) → single.card ≤ 18*(2*Q-2))
    (paid : ∀ x ∈ s, x ∉ single → 2 ≤ length x →
      ∃ B cost : ℤ, B - cost ≤ r-d ∧ cost + length x ≤ B + price) :
    price = 2 - r + d := by
  rw [show (2:ℤ)-r+d = 2-(r-d) by ring]
  apply probe_bound s short single Q labels price now (r-d) 5 length
    (by omega) (by omega) byCut one small _ paid
  intro h
  apply lt_of_le_of_lt (pages h)
  have t : 36*Q < Q^2 + 36 := by nlinarith
  omega

#print axioms mixed_receipt
#print axioms calibrated_probe
end D0.PaidPreparation

namespace D0.PaidPreparation

/-- The upper income bound alone propagates a minimum excess
to every later lower phase. No lower bound for new credits is used. -/
theorem later_low (incomeI incomeJ bI bJ r : ℤ)
    (old : incomeI = 2*bI+r) (lower : 2*bJ+r ≤ incomeJ)
    (window : incomeJ-incomeI ≤ 2*(bJ-bI)) :
    incomeJ = 2*bJ+r := by omega

/-- If allowed relative shifts miss an arc, a later long charge
on the high side and two short earlier charges would place an
allowed shift in that very arc. -/
theorem missed_shifts (a b later cut mark gap : ℝ)
    (old₁ : mark ≤ a) (old₂ : mark ≤ b) (first : a < 1) (second : b < 1)
    (miss : gap ≤ |a-b|)
    (high : 1 - gap + cut ≤ later) :
    mark ≤ later - cut := by
  rcases le_abs.mp miss with h | h <;> linarith

#print axioms later_low
#print axioms missed_shifts
end D0.PaidPreparation

/-! A full invoice at the leftmost clock word, with automatic settlement. -/
namespace D0.PaidPreparation

/-- Seeing only the first two excesses suffices. A low full invoice
bounds the address *at the cut* even with a large original endowment. -/
theorem left_invoice {X : Type*} (s short single : Finset X)
    (nominal paid q floor : ℤ) (length : X → ℤ)
    (ordinary : paid ≤ q-floor)
    (cut : ∀ x ∈ s, length x ≤ nominal+paid)
    (brief : ∀ x ∈ s, length x < nominal → x ∈ short)
    (few : (∀ x ∈ s, length x ≤ nominal+1) → short.card + single.card < s.card)
    (later : ∀ x ∈ s, x ∉ single → nominal ≤ length x →
      ∃ cash work : ℤ, cash - work ≤ floor ∧ work + length x ≤ cash + nominal + paid - q) :
    min 2 paid = min 2 (q-floor) := by
  by_cases big : 2 ≤ paid
  · omega
  have gap := few (by intro x hx; have := cut x hx; omega)
  have lower : nominal ≤ nominal + paid - q + floor := by
    apply late_price s short single ∅ (by simpa using gap)
      (nominal + paid - q) nominal floor length brief
    intro x hx no _ ge
    obtain ⟨cash, work, slack, fit⟩ := later x hx no ge
    exact ⟨work, work, cash-work, rfl, slack, by omega⟩
  omega

/-- An early zero premium propagates on lower phases, even before
the eventual minimum or the initial stored amount has been measured. -/
theorem invoice_floor (q : ℕ → ℤ) (x : ℕ → ℝ) (m : ℕ) (paid floor : ℤ)
    (low : ∀ j, m ≤ j → floor ≤ q j)
    (later : ∀ j, m < j → x j < x m → q j ≤ q m)
    (bill : min 2 paid = min 2 (q m-floor)) (tight : paid ≤ 0) :
    q m = floor ∧ ∀ j, m < j → x j < x m → q j = floor := by
  have := low m le_rfl
  refine ⟨by omega, ?_⟩
  intro j after phase
  have := later j after phase
  have := low j after.le
  omega

/-- A cheap receipt above any chosen phase threshold is equivalent
to arbitrarily late low-excess receipts there. Only an upper bound
on incoming work and return to open phase intervals are required. -/
theorem invoice_threshold (q floor paid : ℕ → ℤ) (x : ℕ → ℝ)
    (r i : ℤ) (u : ℝ) (cutoff : i ≤ 1)
    (bill : ∀ m, min 2 (paid m) = min 2 (q m-floor m))
    (base : ∀ m, floor m ≤ r) (settled : ∃ n, ∀ m ≥ n, floor m = r)
    (later : ∀ m j, m < j → x j < x m → q j ≤ q m)
    (visit : ∀ m N, u < x m → ∃ j, N ≤ j ∧ u < x j ∧ x j < x m) :
    (∃ m, u < x m ∧ paid m ≤ i) ↔
    ∀ N, ∃ j, N ≤ j ∧ u < x j ∧ q j ≤ r+i := by
  constructor
  · rintro ⟨m, hm, small⟩ N
    obtain ⟨j, gt, hv, lt⟩ := visit m (max (m+1) N) hm
    refine ⟨j, by omega, hv, ?_⟩
    have := bill m
    have := base m
    have := later m j (by omega) lt
    omega
  · intro h
    obtain ⟨n, hn⟩ := settled
    obtain ⟨m, hm, hv, low⟩ := h n
    have := hn m hm
    have := bill m
    exact ⟨m, hv, by omega⟩

/-- For excess factors 0 <= x <= cap, the excess mass above the
mean is bounded sharply by concentrating the factors at the endpoints.
Divide by cap*(1+z) to get the total variation bound. -/
theorem invoice_variation {X : Type*} (s : Finset X) (p x : X → ℝ)
    (cap z : ℝ) (nonneg : 0 ≤ z) (small : z ≤ cap)
    (mass : ∀ y ∈ s, 0 ≤ p y) (range_x : ∀ y ∈ s, 0 ≤ x y ∧ x y ≤ cap)
    (mean : ∑ y ∈ s, p y * x y = z) :
    cap * ∑ y ∈ s, p y * max (x y-z) 0 ≤ z*(cap-z) := by
  calc
    _ = ∑ y ∈ s, cap * (p y * max (x y-z) 0) := Finset.mul_sum ..
    _ ≤ ∑ y ∈ s, p y * x y * (cap-z) := by
        refine Finset.sum_le_sum ?_
        intro y hy
        obtain ⟨lo, hi⟩ := range_x y hy
        rw [mul_left_comm, mul_assoc]
        apply mul_le_mul_of_nonneg_left _ (mass y hy)
        rw [max_def]
        split
        · nlinarith [mul_le_mul_of_nonneg_left hi nonneg]
        · nlinarith [mul_nonneg lo (sub_nonneg.mpr small)]
    _ = _ := by rw [← Finset.sum_mul, mean]

/-- Algebraic comparison used on either side of the maximum. -/
theorem invoice_gap (cap a b : ℝ) :
    b*(cap-b)*(1+a) - a*(cap-a)*(1+b) =
      (b-a)*(cap-a-b-a*b) := by ring

#print axioms left_invoice
#print axioms invoice_floor
#print axioms invoice_threshold
#print axioms invoice_variation
#print axioms invoice_gap
end D0.PaidPreparation

/-! The original comparison, no reordering of payments. -/
namespace D0.PaidPreparation

/-- All integer release tests see the same budget after any cut
iff each earlier margin can be challenged again or undercut. -/
theorem release_iff (s : ℕ → ℤ) :
    (∀ m d, (∀ j ≥ m, d ≤ s j) ↔ (∀ j, d ≤ s j)) ↔
    ∀ i m, ∃ j ≥ m, s j ≤ s i := by
  constructor
  · intro eq i m
    by_contra! large
    have full := (eq m (s i + 1)).mp (by intro j hj; have := large j hj; omega)
    have := full i
    omega
  · intro later m d
    refine ⟨?_, fun h j _ => h j⟩
    intro h i
    obtain ⟨j, hj, le⟩ := later i m
    exact le_trans (h j hj) le

private theorem same_mark (t a : ℝ) (ht : 0 < t) :
    ∃ u, 0 ≤ u ∧ u < t ∧ ∀ y, u < y → y < t →
      (if y ≤ a then (1:ℤ) else 0) = (if t ≤ a then (1:ℤ) else 0) := by
  by_cases h : t ≤ a
  · refine ⟨0, le_rfl, ht, ?_⟩
    intro y _ hy
    simp [h, le_trans hy.le h]
  · refine ⟨max 0 a, le_max_left _ _, max_lt ht (lt_of_not_ge h), ?_⟩
    intro y hy _
    simp [h, not_le.mpr (lt_of_le_of_lt (le_max_right _ _) hy)]

/-- Density and one-sided propagation of excess imply an actual
later deadline of at most the same slack at every pair of phases,
including the initial deposit before either line has worked. -/
theorem no_second_opening (s q : ℕ → ℤ) (x : ℕ → ℝ) (a b : ℝ)
    (ha : a < 1) (hb : b < 1)
    (circle : ∀ i, 0 < i → 0 < x i ∧ x i ≤ 1)
    (dense : ∀ u v : ℝ, 0 ≤ u → u < v → v ≤ 1 → ∀ n, ∃ j > n, u < x j ∧ x j < v)
    (initial : ∀ j, 0 < j → q j ≤ s 0)
    (later : ∀ i j, 0 < i → i < j → x j < x i → q j ≤ q i)
    (spent : ∀ j, 0 < j →
      s j = q j + (if x j ≤ a then 1 else 0) + (if x j ≤ b then 1 else 0)) :
    ∀ m d, (∀ j ≥ m, d ≤ s j) ↔ (∀ j, d ≤ s j) := by
  apply (release_iff s).mpr
  intro i m
  by_cases zero : i = 0
  · subst i
    obtain ⟨j, hj, low, _⟩ := dense (max 0 (max a b)) 1 (le_max_left _ _)
      (max_lt zero_lt_one (max_lt ha hb)) le_rfl m
    have hj0 : 0 < j := by omega
    have h := (max_lt_iff.mp (max_lt_iff.mp low).2)
    refine ⟨j, hj.le, ?_⟩
    rw [spent j hj0, if_neg (not_le.mpr h.1), if_neg (not_le.mpr h.2)]
    simpa using initial j hj0
  have hi : 0 < i := by omega
  obtain ⟨pos, top⟩ := circle i hi
  obtain ⟨u, hu, ul, one⟩ := same_mark (x i) a pos
  obtain ⟨v, _, vl, two⟩ := same_mark (x i) b pos
  obtain ⟨j, hj, low, high⟩ := dense (max u v) (x i)
    (le_trans hu (le_max_left _ _)) (max_lt ul vl) top (max m i)
  obtain ⟨lu, lv⟩ := max_lt_iff.mp low
  refine ⟨j, by omega, ?_⟩
  rw [spent j (by omega), spent i hi, one _ lu high, two _ lv high]
  have := later i j hi (by omega) high
  omega

/-- The next lower phase repays every measured positive advance.
This computation is independent of the absolute initial budget. -/
theorem advance_due (old now later aid : ℤ)
    (credit : old + aid ≤ now) (low : later ≤ old) :
    aid ≤ now - later := by omega

#print axioms release_iff
#print axioms no_second_opening
#print axioms advance_due
end D0.PaidPreparation

namespace D0.PaidPreparation

/-- On a full clock partition the weighted first interval has length
f plus the positive parts from two steps. Requiring even the unweighted
share f forces both positive thresholds to lie at the endpoint. -/
theorem first_mark (f u v gain : ℝ) (hf : 0 < f) (less : f < 1)
    (pos : 0 < u) (uv : u ≤ v) (top : v ≤ 1) (inc : 0 < gain) :
    f * (1 + gain*(1-u) + (1-v)) ≤
      f + gain*max (f-u) 0 + max (f-v) 0 ↔ u = 1 ∧ v = 1 := by
  have step (t : ℝ) (p : 0 < t) (h : t < 1) :
      max (f-t) 0 < f*(1-t) := by
    rw [max_lt_iff]
    constructor
    · nlinarith [mul_pos p (sub_pos.mpr less)]
    · exact mul_pos hf (sub_pos.mpr h)
  constructor
  · intro enough
    by_cases eq : u = 1
    · exact ⟨eq, by linarith⟩
    have ht := step u pos (lt_of_le_of_ne (le_trans uv top) eq)
    have hv : max (f-v) 0 ≤ f*(1-v) := by
      rcases top.eq_or_lt with last | lt
      · rw [last, max_eq_right (by linarith)]
        ring_nf
        exact le_rfl
      · exact (step v (lt_of_lt_of_le pos uv) lt).le
    linarith [mul_lt_mul_of_pos_left ht inc]
  · rintro ⟨rfl, rfl⟩
    rw [max_eq_right (by linarith : f - 1 ≤ 0)]
    simp

#print axioms first_mark
end D0.PaidPreparation

/-! Amount inherited by an unfinished comparison. No assumed storage
operation, and no shared calendar beyond the two indicated observations. -/
namespace D0.PaidPreparation

/-- The old commitment calls for effective work from before the cut,
even if the instrument has no explicit operation called "carry". -/
theorem inherited {Ω : Type*} (future : Ω → ℕ → Prop)
    (cash : ℕ → ℤ) (work : Ω → ℕ → ℤ) (now : ℕ) (used free old : ℤ)
    (holds : ∀ u j, future u j → work u j + free ≤ cash j)
    (due : ∃ u j, future u j ∧ work u j + free = cash j) :
    (∀ u j, future u j → work u j - used ≤ cash j - cash now + old) ↔
      cash now - used - free ≤ old := by
  constructor
  · intro h
    obtain ⟨u, j, ok, full⟩ := due
    have := h u j ok
    omega
  · intro h u j ok
    have := holds u j ok
    omega

/-- Three compatible income segments, three different true executions.
The last units cannot all be produced after their respective cuts. -/
theorem three_continuations (start l2 m2 m7 h7 h8 : ℤ)
    (single : h8 - start ≤ 90)
    (same : l2 - m2 + (m7 - h7) ≤ 0) :
    2 ≤ 14 - (l2-start) ∨ 2 ≤ 66 - (m7-m2) ∨ 2 ≤ 14 - (h8-h7) := by
  omega

/-- Along the relatively cheap history, each split with an alternative
costing two more raises the margin by at least one if a carry of two is
forbidden on the alternative. This eventually contradicts a finite cap. -/
theorem concealed_splits (margin alternative : ℕ → ℤ) (n : ℕ)
    (same : ∀ i < n, margin (i+1) = alternative i + 2)
    (upper : margin n < margin 0 + n) :
    ∃ i < n, 2 ≤ margin i - alternative i := by
  by_contra! low
  have grow : ∀ i ≤ n, margin 0 + i ≤ margin i := by
    intro i
    induction i with
    | zero => intros; simp
    | succ i ih =>
      intro hi
      have := same i (by omega)
      have := low i (by omega)
      have := ih (by omega)
      omega
  have := grow n le_rfl
  omega

/-- A protocol with no unbounded accumulation of spare paid work
can be tested at a single return of a small margin. -/
theorem two_splits_return (start first second final : ℤ)
    (back : final ≤ start) :
    2 ≤ start - (first-2) ∨ 2 ≤ first - (second-2) ∨ 2 ≤ second - final := by
  omega

#print axioms inherited
#print axioms three_continuations
#print axioms concealed_splits
#print axioms two_splits_return
end D0.PaidPreparation

/-! How many early payment rules can cover the same unfinished question?
The rule may react to every earlier answer. Only the charge at an actual
first difference is compared. The bounds are on cumulative margins. -/
namespace D0.PaidPreparation

/-- The return date can depend on the clock. It lies after every date
being compared. A bound on inherited work then holds in both directions. -/
theorem return_range (s : ℕ → ℤ) (n t h : ℕ) (late : n < t)
    (back : ∀ i, 1 ≤ i → i ≤ n → s t ≤ s i)
    (debt : ∀ i, 1 ≤ i → i < t → s i - s t ≤ h) :
    ∀ i j, 1 ≤ i → i ≤ n → 1 ≤ j → j ≤ n → s i ≤ s j + h := by
  intro i j hi hi' hj hj'
  have := back j hj hj'
  have := debt i hi (lt_of_le_of_lt hi' late)
  omega

/-- Zero carry: normalized margins are constant. A first difference of
even one unit at an identical advance charge requires a different rule. -/
theorem zero_carry_plans {X Z I : Type*} [Fintype X] [Fintype Z]
    (plan : X → Z) (margin : X → I → ℤ) (start : I)
    (flat : ∀ x i j, margin x i ≤ margin x j)
    (fork : ∀ x y, x ≠ y → plan x = plan y →
      ∃ t, margin x t - margin x start ≠ margin y t - margin y start) :
    Fintype.card X ≤ Fintype.card Z := by
  apply Fintype.card_le_of_injective plan
  intro x y same
  by_contra ne
  obtain ⟨t, diff⟩ := fork x y ne same
  have := flat x t start
  have := flat x start t
  have := flat y t start
  have := flat y start t
  omega

/-- When the two normalized margins differ by two at the first split,
only one trajectory can ever rise above the common initial level. -/
theorem fork_sides {I : Type*} (a b : I → ℤ) (start t : I)
    (ra : ∀ i j, a i ≤ a j + 1) (rb : ∀ i j, b i ≤ b j + 1)
    (fork : a t - a start + 2 = b t - b start) :
    (¬ ∃ i, a start < a i) ∧ (∃ i, b start < b i) := by
  have := ra start t
  have := rb t start
  constructor
  · rintro ⟨i, hi⟩
    have := ra i t
    omega
  · exact ⟨t, by omega⟩

/-- One inherited unit: at most two diagonal histories per rule, even
if each rule is adaptive and the rule labels can depend on the future. -/
theorem fork_encoding {X Z I : Type*}
    (plan : X → Z) (margin : X → I → ℤ) (start : I)
    (span : ∀ x i j, margin x i ≤ margin x j + 1)
    (fork : ∀ x y, x ≠ y → plan x = plan y → ∃ t,
      margin x t - margin x start + 2 = margin y t - margin y start ∨
      margin y t - margin y start + 2 = margin x t - margin x start) :
    ∃ code : X → Z × Bool, Function.Injective code := by
  classical
  let high (x : X) : Prop := ∃ i, margin x start < margin x i
  let code (x : X) : Z × Bool := (plan x, decide (high x))
  have inj : Function.Injective code := by
    intro x y eq
    have pair := Prod.mk.inj eq
    have iff : high x ↔ high y := by
      have h : decide (high x) = decide (high y) := pair.2
      simpa using congrArg (fun b : Bool => b = true) h
    by_contra ne
    obtain ⟨t, h | h⟩ := fork x y ne pair.1
    · have sol := fork_sides _ _ start t (span x) (span y) h
      exact sol.1 (iff.mpr sol.2)
    · have sol := fork_sides _ _ start t (span y) (span x) h
      exact sol.1 (iff.mp sol.2)
  exact ⟨code, inj⟩

/-- Finite form of the same encoding. -/
theorem one_carry_plans {X Z I : Type*} [Fintype X] [Fintype Z]
    (plan : X → Z) (margin : X → I → ℤ) (start : I)
    (span : ∀ x i j, margin x i ≤ margin x j + 1)
    (fork : ∀ x y, x ≠ y → plan x = plan y → ∃ t,
      margin x t - margin x start + 2 = margin y t - margin y start ∨
      margin y t - margin y start + 2 = margin x t - margin x start) :
    Fintype.card X ≤ 2 * Fintype.card Z := by
  obtain ⟨code, inj⟩ := fork_encoding plan margin start span fork
  have bound := Fintype.card_le_of_injective code inj
  simpa [Fintype.card_prod, Nat.mul_comm] using bound

/-- Two consecutive splits. The upper history takes the cheap
branch twice, with a different opponent at each fork. The final receipt returns to the start. -/
theorem right_forks (early late stop : ℤ)
    (first : -1 ≤ early - 2) (second : early - (late - 2) ≤ 1)
    (back : stop ≤ 0) (last : late - stop ≤ 1) : False := by
  omega

/-- Two consecutive splits in reverse order: the more expensive branch
of the first split now has its own earlier return bound. -/
theorem left_forks (early late stop : ℤ)
    (first : early + 2 ≤ 1) (second : -1 ≤ late - 2)
    (back : stop ≤ early) (last : late - stop ≤ 1) : False := by
  omega

/-- The six clock words at step ten cannot use only two early labels.
The first two exclusions take the right fork twice; the third uses
the return at step nine on the left fork. -/
theorem six_words (a b c d e f : Bool)
    (right : ∀ x ∈ [a,b,c,d], x = e → e ≠ f)
    (inside : a = c → c ≠ d)
    (left : ∀ z ∈ [e,f],
      (a = b → b ≠ z) ∧ (a = c → c ≠ z) ∧ (b = c → c ≠ z)) : False := by
  have other (x y z : Bool) (hx : x ≠ z) (hy : y ≠ z) : x = y := by
    cases x <;> cases y <;> cases z <;> simp_all
  by_cases ef : e = f
  · have miss (x : Bool) (hx : x ∈ [a,b,c,d]) : x ≠ e :=
      fun he => right x hx he ef
    have na := miss a (by simp)
    have nc := miss c (by simp)
    have nd := miss d (by simp)
    exact inside (other _ _ _ na nc) (other _ _ _ nc nd)
  · have le := left e (by simp)
    have lf := left f (by simp)
    have ab : a ≠ b := fun h => ef (other _ _ _ (le.1 h).symm (lf.1 h).symm)
    have ac : a ≠ c := fun h => ef (other _ _ _ (le.2.1 h).symm (lf.2.1 h).symm)
    have bc := other _ _ _ ab.symm ac.symm
    exact ef (other _ _ _ (le.2.2 bc).symm (lf.2.2 bc).symm)

#print axioms return_range
#print axioms zero_carry_plans
#print axioms fork_sides
#print axioms fork_encoding
#print axioms one_carry_plans
#print axioms right_forks
#print axioms left_forks
#print axioms six_words
end D0.PaidPreparation

/-! Paid information about future charges. The compulsory work by the
appointment already exhausts every possible receipt after the initial date. -/
namespace D0.PaidPreparation

/-- Later paid actions count too, including the ones after the last fork. -/
theorem bill_at_return (cashStart cashEnd workStart workEnd fee cap : ℤ)
    (initial : cashStart - workStart ≤ cap)
    (window : cashEnd - cashStart ≤ workEnd - workStart)
    (covered : workEnd + fee ≤ cashEnd) :
    fee ≤ cap ∧ (fee = cap → cashStart - workStart = cashEnd - workEnd) := by
  omega

/-- The total amount inherited by the appointment includes any cost of
eliciting a new signal after the selected cut. Normalize the raw initial
margin to zero. -/
theorem new_signal (atFork last spent paidByFork : ℤ)
    (charges : 0 ≤ paidByFork ∧ paidByFork ≤ spent)
    (back : last ≤ 0 ∧ last ≤ atFork)
    (first : spent - last ≤ 1)
    (second : atFork - last + (spent - paidByFork) ≤ 1) :
    spent ≤ 1 ∧ -1 ≤ atFork ∧ atFork ≤ 1 ∧
    (0 < spent → last = 0 ∧ 0 ≤ atFork ∧ atFork ≤ paidByFork) := by
  omega

/-- With an eventual new charge, a first disagreement cannot precede the
query. Even a simultaneous query must distinguish the two alternatives. -/
theorem query_before_split (a b paid : ℤ)
    (one : 0 ≤ a ∧ a ≤ paid ∧ paid ≤ 1) (other : -1 ≤ b ∧ b ≤ 1)
    (fork : a + 2 = b ∨ b + 2 = a) : 0 < paid ∧ b < 0 := by
  omega

/-- Among the diagonal tests, a short label serves at most two. A label
spending the entire initial cap serves at most one. Long and short label
sets need not be independent of the actual tests. -/
theorem priced_plans {X P Q I : Type*} [Fintype X] [Fintype P] [Fintype Q]
    (plan : X → P ⊕ Q) (margin : X → I → ℤ) (start : I)
    (span : ∀ x i j, margin x i ≤ margin x j + 1)
    (full : ∀ x q, plan x = Sum.inr q → ∀ i, margin x start ≤ margin x i)
    (fork : ∀ x y, x ≠ y → plan x = plan y → ∃ t,
      margin x t - margin x start + 2 = margin y t - margin y start ∨
      margin y t - margin y start + 2 = margin x t - margin x start) :
    Fintype.card X ≤ 2 * Fintype.card P + Fintype.card Q := by
  classical
  let high (x : X) : Prop := ∃ i, margin x start < margin x i
  let code (x : X) : (P × Bool) ⊕ Q := match plan x with
    | .inl p => .inl (p, decide (high x))
    | .inr q => .inr q
  have inj : Function.Injective code := by
    intro x y h
    by_contra ne
    cases ex : plan x with
    | inl p =>
      cases ey : plan y with
      | inl r =>
        simp only [code, ex, ey, Sum.inl.injEq, Prod.mk.injEq] at h
        obtain ⟨t, e | e⟩ := fork x y ne (by rw [ex, ey, h.1])
        · have sides := fork_sides _ _ start t (span x) (span y) e
          have iff : high x ↔ high y := by
            simpa using congrArg (fun b : Bool => b = true) h.2
          exact sides.1 (iff.mpr sides.2)
        · have sides := fork_sides _ _ start t (span y) (span x) e
          have iff : high x ↔ high y := by
            simpa using congrArg (fun b : Bool => b = true) h.2
          exact sides.1 (iff.mp sides.2)
      | inr s => simp [code, ex, ey] at h
    | inr q =>
      cases ey : plan y with
      | inl r => simp [code, ex, ey] at h
      | inr s =>
        simp only [code, ex, ey, Sum.inr.injEq] at h
        obtain ⟨t, e⟩ := fork x y ne (by rw [ex, ey, h])
        have := full x q ex t
        have := full y s ey t
        have := span x t start
        have := span y t start
        omega
  have bound := Fintype.card_le_of_injective code inj
  simpa [Fintype.card_sum, Fintype.card_prod, Nat.mul_comm] using bound

/-- Add the last symbol of a paid label. A words cost one, B words two.
At positive remaining capacity a leaf can itself cover two tests. -/
theorem paired_capacity (n : ℕ) :
    Nat.fib (n+3) = 2 * Nat.fib (n+1) + Nat.fib n := by
  rw [Nat.fib_add_two (n := n+1), Nat.fib_add_two (n := n)]
  omega

#print axioms bill_at_return
#print axioms new_signal
#print axioms query_before_split
#print axioms priced_plans
#print axioms paired_capacity
end D0.PaidPreparation

/-! Past-only release in the nonstationary test of (183) and (184). -/
namespace D0.PaidPreparation

/-- A one-unit guarantee at every cut lets the observer use the running
maximum, without knowing the future minimum. -/
theorem release_peak (s p : ℕ → ℤ) (j : ℕ)
    (nonneg : 0 ≤ s j)
    (above : s j ≤ p j) (atPeak : ∃ i ≤ j, s i = p j)
    (carry : ∀ i ≤ j, s i - s j ≤ 1) :
    p j - 1 ≤ s j ∧ 0 ≤ s j - max 0 (p j - 1) ∧
      s j - max 0 (p j - 1) ≤ 1 := by
  obtain ⟨i, hi, peak⟩ := atPeak
  have := carry i hi
  omega

/-- A newly released increment fits into this very step's receipts. -/
theorem peak_increment (old high income work : ℤ)
    (above : old ≤ high) (paid : 0 ≤ income) (used : 0 ≤ work) :
    0 ≤ max 0 (max high (old + income - work) - 1) - max 0 (high - 1) ∧
    max 0 (max high (old + income - work) - 1) - max 0 (high - 1) ≤ income := by
  omega

/-- Count window/step incidences. A fixed increase is covered at most b
times. The steps are the ones on which the running maximum increased. -/
theorem rising_windows {X T : Type*} [Fintype X] [Fintype T]
    (hit : X → T → ℕ) (b : ℕ)
    (witness : ∀ x, 1 ≤ ∑ t, hit x t)
    (overlap : ∀ t, ∑ x, hit x t ≤ b) :
    Fintype.card X ≤ b * Fintype.card T := by
  calc
    Fintype.card X = ∑ _x : X, 1 := by simp
    _ ≤ ∑ x, ∑ t, hit x t := Finset.sum_le_sum (fun x _ => witness x)
    _ = ∑ t, ∑ x, hit x t := Finset.sum_comm
    _ ≤ ∑ _t : T, b := Finset.sum_le_sum (fun t _ => overlap t)
    _ = b * Fintype.card T := by simp [Nat.mul_comm]

#print axioms release_peak
#print axioms peak_increment
#print axioms rising_windows
end D0.PaidPreparation

/-! Compact families of verified settings and two successive refinements.
The positive finite test needs to be available against one's own reference
only. The sizes of the two state spaces may be entirely different. -/
namespace D0.PaidPreparation
open D0.Foundation.VerifiabilityNecessity D0.Foundation.EndogenousActionQuantum

/-- A finite successful test leaves an open neighbourhood on the actual
probe. Soundness of this comparison makes each such neighbourhood constant
as a family of operational states. No uniform time bound is assumed. -/
theorem verified_settings {P : VerificationProtocol} (V : VerificationContract P)
    {X : Type*} [TopologicalSpace X] (K : Set X) (compact : IsCompact K)
    (state : X → P.State)
    (test : ∀ x ∈ K, ∃ U : Set X, IsOpen U ∧ x ∈ U ∧ ∃ l c,
      ∀ y ∈ K, y ∈ U → P.compare l c (P.record (state x)) (P.record (state y)) = false) :
    (state '' K).Finite := by
  have localTest (x : K) := test x x.property
  choose U opened contains stable using localTest
  have cover : K ⊆ ⋃ x : K, U x := by
    intro x hx
    exact Set.mem_iUnion.mpr ⟨⟨x, hx⟩, contains ⟨x, hx⟩⟩
  obtain ⟨s, h⟩ := compact.elim_finite_subcover U opened cover
  refine (s.finite_toSet.image (fun x : K => state x.val)).subset ?_
  rintro _ ⟨y, hy, rfl⟩
  obtain ⟨x, hx, hit⟩ := Set.mem_iUnion₂.mp (h hy)
  obtain ⟨l, c, same⟩ := stable x
  have eq := same y hy hit
  rw [V.correct] at eq
  exact ⟨x, hx, by simpa using eq⟩

/-- A paid separate transition cannot be followed by another change of
its register within one unit of additional work. In particular its new
record is still distinguishable at the next cut. -/
theorem unchanged_after_signal {P : VerificationProtocol} (V : VerificationContract P)
    (A : ActionProtocol P) (p : P.State) (run : ℕ → P.State) (n : ℕ)
    (change : p ≠ run 0)
    (cost : ∀ j < n, A.action p (run 0) + A.action (run j) (run (j+1)) ≤ 1) :
    run n = run 0 ∧ P.record p ≠ P.record (run n) := by
  have fixed : ∀ i ≤ n, run i = run 0 := by
    intro i
    induction i with
    | zero => intro; rfl
    | succ j ih =>
      intro hj
      have eq : run j = run (j+1) := by
        by_contra ne
        linarith [A.action_nontrivial p (run 0) change,
          A.action_nontrivial _ _ ne, cost j (by omega)]
      exact eq.symm.trans (ih (by omega))
  have endEq := fixed n le_rfl
  exact ⟨endEq, fun h => change ((record_injective V h).trans endEq)⟩

/-- Two levels of clock alternatives suffice even if the time of the
single extra change can itself reveal information. The remaining charges
are counted to each trajectory's own late return. -/
theorem two_level_carry {X Y K L I : Type*}
    [Fintype X] [Fintype Y] [Fintype K] [Fintype L]
    (start midpt : I) (first : X → Y → K) (next : X → Y → L)
    (s due : X → Y → I → ℤ) (last : X → Y → ℤ)
    (many : 2 * Fintype.card K < Fintype.card X)
    (deeper : 2 * Fintype.card L < Fintype.card Y)
    (back : ∀ x y i, last x y ≤ s x y i)
    (nonneg : ∀ x y i, 0 ≤ due x y i)
    (spent : ∀ x y, due x y midpt ≤ due x y start)
    (early : ∀ x x' y y', x ≠ x' → first x y = first x' y' →
      due x y start = due x y midpt → due x' y' start = due x' y' midpt →
      ∃ t, s x y t - s x y start + 2 = s x' y' t - s x' y' start ∨
           s x' y' t - s x' y' start + 2 = s x y t - s x y start)
    (late : ∀ x y y', y ≠ y' → next x y = next x y' →
      due x y midpt = 0 → due x y' midpt = 0 →
      ∃ t, s x y t - s x y midpt + 2 = s x y' t - s x y' midpt ∨
           s x y' t - s x y' midpt + 2 = s x y t - s x y midpt) :
    ∃ x y i, 2 ≤ s x y i - last x y + due x y i := by
  classical
  by_contra! low
  have span (x : X) (y : Y) (i j : I) : s x y i ≤ s x y j + 1 := by
    have := low x y i
    have := nonneg x y i
    have := back x y j
    omega
  by_cases untouched : ∀ x, ∃ y, due x y start = due x y midpt
  · choose y quiet using untouched
    exact many.not_ge (one_carry_plans (fun x => first x (y x))
      (fun x => s x (y x)) start (fun x => span x (y x))
      (fun x x' ne h => early x x' _ _ ne h (quiet x) (quiet x')))
  · push Not at untouched
    obtain ⟨x, changed⟩ := untouched
    have empty (y : Y) : due x y midpt = 0 := by
      have := low x y start
      have := back x y start
      have := changed y
      have := spent x y
      have := nonneg x y midpt
      omega
    exact deeper.not_ge (one_carry_plans (next x) (s x) midpt (span x)
      (fun y y' ne h => late x y y' ne h (empty y) (empty y')))

#print axioms verified_settings
#print axioms unchanged_after_signal
#print axioms two_level_carry
end D0.PaidPreparation

/-! No common finite bound on the settings, or even on the raw margin,
is needed along a coherent family of clock programs. -/
namespace D0.PaidPreparation

/-- An arbitrarily late bounded raw margin suffices. The last charge and
the maximum of the raw margin can occur on different dates. -/
theorem quiet_tail (s fee : ℕ → ℤ) (rising : Monotone fee)
    (paid : ∀ i, fee i ≤ s i)
    (carry : ∀ i j, i ≤ j → s i - s j + (fee j - fee i) ≤ 1)
    (back : ∃ C, ∀ i, ∃ j ≥ i, s j ≤ C) :
    ∃ b, (∀ i ≥ b, fee i = fee b) ∧
      (∀ i ≥ b, ∀ j ≥ b, s i ≤ s j + 1) := by
  obtain ⟨C, late⟩ := back
  have bound (i : ℕ) : s i ≤ C + 1 := by
    obtain ⟨j, le, low⟩ := late i
    have := rising le
    have := carry i j le
    omega
  have peak (f : ℕ → ℤ) (limit : ∀ i, f i ≤ C + 1) : ∃ k, ∀ i, f i ≤ f k := by
    have hb : ∃ M, ∀ z, (∃ i, f i = z) → z ≤ M := by
      refine ⟨C+1, ?_⟩
      rintro z ⟨i, rfl⟩
      exact limit i
    obtain ⟨z, ⟨i, hi⟩, top⟩ := Int.exists_greatest_of_bdd hb ⟨f 0, 0, rfl⟩
    exact ⟨i, fun j => (top _ ⟨j, rfl⟩).trans_eq hi.symm⟩
  obtain ⟨u, high⟩ := peak s bound
  obtain ⟨v, done⟩ := peak fee (fun i => (paid i).trans (bound i))
  refine ⟨max u v, ?_, ?_⟩
  · intro i hi
    exact le_antisymm ((done i).trans (rising (le_max_right _ _))) (rising hi)
  · intro i _ j hj
    have le : u ≤ j := le_trans (le_max_left _ _) hj
    have := high i
    have := rising le
    have := carry u j le
    omega

/-- Each strategy is available via a finite description of unbounded
length. Include the visible prefix in the description. A fork after the
last paid change now gives a countable encoding of the clock programs. -/
theorem countable_clocks {X Z : Type*} [Countable Z] (record : X → ℕ → Z)
    (s fee : X → ℕ → ℤ)
    (rising : ∀ x, Monotone (fee x)) (paid : ∀ x i, fee x i ≤ s x i)
    (carry : ∀ x i j, i ≤ j → s x i - s x j + (fee x j - fee x i) ≤ 1)
    (back : ∀ x, ∃ C, ∀ i, ∃ j ≥ i, s x j ≤ C)
    (fork : ∀ x y, x ≠ y → ∀ b, record x b = record y b →
      (∀ i ≥ b, fee x i = fee x b) → (∀ i ≥ b, fee y i = fee y b) →
      ∃ t ≥ b, s x t - s x b + 2 = s y t - s y b ∨
               s y t - s y b + 2 = s x t - s x b) :
    Countable X := by
  choose cut quiet span using fun x => quiet_tail (s x) (fee x)
    (rising x) (paid x) (carry x) (back x)
  let tag (x : X) := (cut x, record x (cut x))
  let rest (x : X) (i : ℕ) := s x (cut x + i)
  have strip (x : X) (i j : ℕ) : rest x i ≤ rest x j + 1 :=
    span x _ (by omega : cut x ≤ cut x + i) _ (by omega : cut x ≤ cut x + j)
  have split (x y : X) (ne : x ≠ y) (same : tag x = tag y) :
      ∃ t, rest x t - rest x 0 + 2 = rest y t - rest y 0 ∨
           rest y t - rest y 0 + 2 = rest x t - rest x 0 := by
    obtain ⟨eq, h⟩ := Prod.mk.inj same
    rw [← eq] at h
    have qy := quiet y
    rw [← eq] at qy
    obtain ⟨t, later, diff⟩ := fork x y ne (cut x) h (quiet x) qy
    exact ⟨t - cut x, by simpa [rest, ← eq, Nat.add_sub_of_le later] using diff⟩
  obtain ⟨code, inj⟩ := fork_encoding tag rest 0 strip split
  exact inj.countable

/-- A held packet of price at most 18 can be sent before its two
commands. A supply of six extra signs per requested group makes every
continuation of the target length compatible with the old reader. -/
theorem packet_stock (r t : ℤ) (enter : 3 ≤ r ∧ r ≤ 27)
    (elapsed : 12 ≤ t ∧ t ≤ 13) :
    let price : ℤ := if r < 18 then 3 else 18
    price ≤ r ∧ 12 ≤ r - price + t ∧ r - price + t ≤ 27 := by
  dsimp
  split <;> omega

theorem prepaid_groups (r extra length groups : ℤ)
    (ready : 12 ≤ r) (more : 6 * length ≤ extra) (due : 1 ≤ groups ∧ groups ≤ length) :
    18 * groups ≤ r + extra + 12 * (groups - 1) := by
  omega

/-- Open opportunities on a compact family of pending packet tests
bound what is already at the disposal of the same old reader. A word
is indexed by whole groups, and a hit must exclude this reader. -/
theorem pending_stock {K A : Type*} [TopologicalSpace K]
    (states : Set K) (compact : IsCompact states)
    (ok : K → List A → Prop) (obs : ∀ w, IsOpen {x | ok x w})
    (possible : ∀ x ∈ states, ∃ w, ok x w)
    (stock extra : K → ℤ) (ready : ∀ x ∈ states, 12 ≤ stock x)
    (excludes : ∀ x ∈ states, ∀ w, ok x w →
      ∃ u : ℤ, 1 ≤ u ∧ u ≤ w.length ∧ stock x + extra x + 12 * (u - 1) < 18 * u) :
    ∃ n : ℕ, ∀ x ∈ states, extra x < 6 * (n : ℤ) := by
  obtain ⟨n, bound⟩ := compact_opportunity states compact ok obs possible
  refine ⟨n, fun x h => ?_⟩
  obtain ⟨w, le, hit⟩ := bound x h
  obtain ⟨u, pos, due, short⟩ := excludes x h w hit
  by_contra! more
  exact short.not_ge (prepaid_groups _ _ _ _ (ready x h) more ⟨pos, by omega⟩)

#print axioms quiet_tail
#print axioms countable_clocks
#print axioms packet_stock
#print axioms prepaid_groups
#print axioms pending_stock
end D0.PaidPreparation

/-! One debit account and the two late comparisons, including a mandatory
old reply. The order on the signs is arbitrary and may depend on the
old reply, the outcome vector and the private input of the first reader. -/
namespace D0.PaidPreparation

/-- Exact alphabet size when the encoder knows the whole input. A later
question can ask for any component of the old reply or the new verdict
without giving the private sign. Each rank represents a distinct answer
word at that particular private input. -/
theorem shared_alphabet {R Y S M : Type*} [Fintype R] [Fintype Y] [Fintype M]
    (n : R → Y → S → ℕ) (m : R → Y → ℕ) (best : R → Y → S)
    (upper : ∀ r y s, n r y s ≤ m r y)
    (attained : ∀ r y, m r y ≤ n r y (best r y)) :
    (∃ write : (r : R) → (y : Y) → (s : S) → Fin (n r y s) → M,
      ∀ r y s i r' y' s' i', write r y s i = write r' y' s' i' →
        r = r' ∧ y = y' ∧ (s = s' → i.val = i'.val)) ↔
    (∑ r, ∑ y, m r y) ≤ Fintype.card M := by
  let K := (r : R) × (y : Y) × Fin (m r y)
  have size : Fintype.card K = ∑ r, ∑ y, m r y := by
    simp [K, Fintype.card_sigma]
  rw [← size]
  constructor
  · rintro ⟨write, correct⟩
    let code : K → M := fun ⟨r, y, i⟩ =>
      write r y (best r y) ⟨i.val, lt_of_lt_of_le i.isLt (attained r y)⟩
    apply Fintype.card_le_of_injective code
    rintro ⟨r, y, i⟩ ⟨r', y', i'⟩ eq
    dsimp [code] at eq
    obtain ⟨rfl, rfl, same⟩ := correct _ _ _ _ _ _ _ _ eq
    have equal : i = i' := Fin.ext (same rfl)
    rw [equal]
  · intro le
    obtain ⟨pack⟩ := Function.Embedding.nonempty_of_card_le le
    refine ⟨fun r y s i => pack ⟨r, y, ⟨i.val, lt_of_lt_of_le i.isLt (upper r y s)⟩⟩, ?_⟩
    intro r y s i r' y' s' i' eq
    have h := pack.injective eq
    have rr := congrArg (fun v : K => v.1) h
    have yy := congrArg (fun v : K => v.2.1) h
    exact ⟨rr, yy, fun _ => congrArg (fun v : K => v.2.2.val) h⟩

/-- An operational overlap joins views of the same compulsory test.
Every compatible binary verdict factors through the chosen observation
exactly when these overlaps connect each fibre. -/
theorem overlap_criterion {X B : Type*} (p : X → B) (edge : X → X → Prop) :
    (∀ f : X → Prop, (∀ a b, edge a b → (f a ↔ f b)) →
      ∀ x y, p x = p y → (f x ↔ f y)) ↔
    ∀ x y, p x = p y → Relation.EqvGen edge x y := by
  constructor
  · intro h x y same
    have link (a b : X) (e : edge a b) :
        Relation.EqvGen edge x a ↔ Relation.EqvGen edge x b := by
      have step := Relation.EqvGen.rel a b e
      exact ⟨fun u => .trans _ _ _ u step, fun v => .trans _ _ _ v (.symm _ _ step)⟩
    exact (h _ link x y same).mp (.refl _)
  · intro h f compat x y same
    have conn := h x y same
    clear same
    induction conn with
    | rel a b e => exact compat a b e
    | refl a => exact Iff.rfl
    | symm _ _ _ ih => exact ih.symm
    | trans _ _ _ _ _ h₁ h₂ => exact h₁.trans h₂

/-- If boundedness on the outcomes of indistinguishable preparations
annihilates every continuous linear test, every nonempty open verdict
cell occurs. The Fourier argument supplies annihilation in B51. -/
theorem local_verdict {E : Type*} [NormedAddCommGroup E] [NormedSpace ℝ E]
    (out : Set E) (conv : Convex ℝ out) (has : out.Nonempty)
    (onlyZero : ∀ f : E →L[ℝ] ℝ, (∃ c : ℝ, ∀ x ∈ out, f x ≤ c) → f = 0)
    (cell : Set E) (op : IsOpen cell) (ne : cell.Nonempty) :
    (cell ∩ out).Nonempty := by
  obtain ⟨x, hx⟩ := ne
  suffices x ∈ closure out from mem_closure_iff.mp this cell op hx
  by_contra miss
  obtain ⟨f, c, bound, small⟩ :=
    geometric_hahn_banach_closed_point conv.closure isClosed_closure miss
  have zero := onlyZero f ⟨c, fun a ha => (bound a (subset_closure ha)).le⟩
  obtain ⟨a, ha⟩ := has
  have bad := lt_trans (bound a (subset_closure ha)) small
  simp [zero] at bad

#print axioms shared_alphabet
#print axioms overlap_criterion
#print axioms local_verdict
end D0.PaidPreparation

/-! The correction in the actual two-meter comparison and the independent
threshold test. The differential limit is taken in the accompanying text. -/
namespace D0.PaidPreparation

/-- The sign and the orientation of relative entropy are fixed by the
old scalar readout and the normalized linear coefficient of the angle. -/
theorem relative_credit {I : Type*} [Fintype I] (p f φ q : I → ℝ) (F : ℝ)
    (pos : ∀ i, 0 < p i) (nondeg : ∀ i, 0 < f i) (pf : 0 < F)
    (unit : ∑ i, p i = 1) (mass : ∀ i, q i = p i * f i / F) :
    (∑ i, p i * φ i) + Real.log F / 2 -
        (∑ i, p i * (φ i + Real.log (f i) / 2)) =
      (∑ i, p i * Real.log (p i / q i)) / 2 := by
  have term (i : I) : p i * Real.log (p i / q i) =
      2 * (p i * φ i) + p i * Real.log F - 2 * (p i * (φ i + Real.log (f i) / 2)) := by
    have hp := (pos i).ne'
    have hf := (nondeg i).ne'
    have hF := pf.ne'
    rw [mass, Real.log_div hp (div_ne_zero (mul_ne_zero hp hf) hF),
      Real.log_div (mul_ne_zero hp hf) hF, Real.log_mul hp hf]
    ring
  simp_rw [term]
  rw [Finset.sum_sub_distrib, Finset.sum_add_distrib,
      ← Finset.mul_sum, ← Finset.mul_sum, ← Finset.sum_mul, unit]
  ring

/-- Every correction preserving the same determinant differences on
a connected system of readings has just one free additive constant. -/
theorem credit_unique {X : Type*} (edge : X → X → Prop)
    (connected : ∀ x y, Relation.EqvGen edge x y)
    (start : X) (raw measured credit other : X → ℝ)
    (recovers : ∀ x, measured x = raw x - credit x)
    (kept : ∀ x y, edge x y →
      (raw y - other y) - (raw x - other x) = measured y - measured x) :
    ∃ c, ∀ x, other x = credit x + c := by
  have same (x y : X) (chain : Relation.EqvGen edge x y) :
      other x - credit x = other y - credit y := by
    induction chain with
    | rel a b e => linarith [recovers a, recovers b, kept a b e]
    | refl _ => rfl
    | symm _ _ _ ih => exact ih.symm
    | trans _ _ _ _ _ ih jh => exact ih.trans jh
  exact ⟨other start - credit start, fun x => by linarith [same x start (connected x start)]⟩

/-- An independently chosen threshold at either reading only returns one
bit. This pointwise inequality controls even nodes of very small volume. -/
theorem two_thresholds (x y : ℝ) :
    let d := (x - y)^2
    let a := min (1+x^2) d / 2
    let b := min (1+y^2) d / 2
    a ≤ d / 2 ∧ b ≤ d / 2 ∧ d ≤ 4 * (a+b) := by
  dsimp
  refine ⟨by linarith [min_le_right (1+x^2) ((x-y)^2)],
    by linarith [min_le_right (1+y^2) ((x-y)^2)], ?_⟩
  rw [min_def, min_def]
  split_ifs <;> nlinarith [sq_nonneg x, sq_nonneg y, sq_nonneg (x+y), sq_nonneg (x-y)]

/-- No envelope on the norms is needed. Compare to a single sufficiently
late issue in both orders and absorb the cost of the more expensive one. -/
theorem charged_bound (a b d p q : ℝ)
    (pa : 0 ≤ a) (pb : 0 ≤ b) (link : a ≤ 2*d + 2*b)
    (tested : d ≤ 4 * (a*p+b*q)) (low : p ≤ 1/16) (back : q ≤ 1/16) :
    a ≤ 5*b := by
  linarith [mul_le_mul_of_nonneg_left low pa, mul_le_mul_of_nonneg_left back pb]

#print axioms relative_credit
#print axioms credit_unique
#print axioms two_thresholds
#print axioms charged_bound
end D0.PaidPreparation

/-! Opposite first choices on the same paid interval, §6я.15.
The integer rounding, mask census and physical substitution are separate. -/
namespace D0.PaidPreparation

/-- Whichever side moves first, no choice prevents completion iff
both diagonal inputs fit. No answer code is supplied. -/
theorem both_first_moves (v a b : ℝ) (ha : 0 ≤ a) (hb : 0 ≤ b) :
    let pp := |v+a-b| ≤ 1
    let pm := |v+a+b| ≤ 1
    let mp := |v-a-b| ≤ 1
    let mm := |v-a+b| ≤ 1
    (pp ∨ pm) ∧ (mp ∨ mm) ∧ (pp ∨ mp) ∧ (pm ∨ mm) ↔ pp ∧ mm := by
  dsimp only
  simp only [abs_le]
  constructor
  · rintro ⟨r, s, t, u⟩
    constructor
    · constructor
      · rcases t with h | h <;> linarith [h.1]
      · rcases r with h | h <;> linarith [h.2]
    · constructor
      · rcases s with h | h <;> linarith [h.1]
      · rcases u with h | h <;> linarith [h.2]
  · rintro ⟨p, q⟩
    exact ⟨Or.inl p, Or.inr q, Or.inl p, Or.inr q⟩

/-- Exact length fraction when the offset is uniform on (-1,1). -/
noncomputable def lostFraction (z w : ℝ) := min 1 (max w ((w+|z|)/2))

theorem rate_bounds (z w : ℝ) (hw : 0 ≤ w) :
    min 1 w ≤ lostFraction z w ∧ min 1 |z| / 2 ≤ lostFraction z w := by
  unfold lostFraction
  constructor
  · exact min_le_min le_rfl (le_max_left _ _)
  · refine le_min (by linarith [min_le_left 1 |z|]) ?_
    apply le_trans _ (le_max_right _ _)
    linarith [min_le_right 1 |z|]

/-- The gap in the two offset counts forces *both* gains.
In particular a nearly silent input cannot hide a fixed discrepancy. -/
theorem gain_gap (z a b : ℝ) (ha : 0 ≤ a) (hb : 0 ≤ b) :
    lostFraction z (a+b) - lostFraction z |a-b| ≤ 2 * min a b := by
  have lip (x y : ℝ) (h : x ≤ y) :
      lostFraction z y - lostFraction z x ≤ y-x := by
    unfold lostFraction
    by_cases hx : 1 ≤ max x ((x+|z|)/2)
    · rw [min_eq_left hx]
      linarith [min_le_left 1 (max y ((y+|z|)/2))]
    rw [min_eq_right (le_of_not_ge hx)]
    have : max y ((y+|z|)/2) ≤ max x ((x+|z|)/2) + (y-x) := by
      apply max_le
      · linarith [le_max_left x ((x+|z|)/2)]
      · linarith [le_max_right x ((x+|z|)/2)]
    linarith [min_le_right 1 (max y ((y+|z|)/2))]
  have h := lip |a-b| (a+b) (abs_le.mpr ⟨by linarith, by linarith⟩)
  rcases le_total a b with ab | ab
  · rw [abs_of_nonpos (sub_nonpos.mpr ab)] at h
    rw [min_eq_left ab, abs_of_nonpos (sub_nonpos.mpr ab)]
    linarith
  · rw [abs_of_nonneg (sub_nonneg.mpr ab)] at h
    rw [min_eq_right ab, abs_of_nonneg (sub_nonneg.mpr ab)]
    linarith

/-- Anti-concentration for an arbitrary finite set of precommitted probes.
For t = |S|/s the assumptions are precisely the normalized moments (221). -/
theorem fourth_bridge {I : Type*} [Fintype I] (p t : I → ℝ) (s : ℝ)
    (hs : 0 ≤ s) (hp : ∀ i, 0 ≤ p i) (ht : ∀ i, 0 ≤ t i)
    (second : ∑ i, p i * (t i)^2 = 1)
    (fourth : ∑ i, p i * (t i)^4 ≤ 4) :
    min 1 s / 4 ≤ ∑ i, p i * min 1 (s*t i) := by
  have pos : 0 ≤ min 1 s := le_min zero_le_one hs
  have bound (x : ℝ) (hx : 0 ≤ x) :
      min 1 s * (x^2/2 - x^4/16) ≤ min 1 (s*x) := by
    have lo : x^2/2 - x^4/16 ≤ 1 := by nlinarith [sq_nonneg (x^2-4)]
    have hi : x^2/2 - x^4/16 ≤ x := by
      rcases le_total x 1 with h | h
      · nlinarith [sq_nonneg (x^2)]
      · exact lo.trans h
    refine le_min ?_ ?_
    · have h := mul_le_mul_of_nonneg_left lo pos
      linarith [min_le_left 1 s]
    · exact (mul_le_mul_of_nonneg_left hi pos).trans
        (mul_le_mul_of_nonneg_right (min_le_right _ _) hx)
  calc
    _ ≤ min 1 s * ((∑ i, p i * (t i)^2) * (1/2) -
            (∑ i, p i * (t i)^4) * (1/16)) := by
        rw [second]
        nlinarith [mul_le_mul_of_nonneg_left fourth pos]
    _ ≤ _ := by
        rw [Finset.sum_mul, Finset.sum_mul, ← Finset.sum_sub_distrib, Finset.mul_sum]
        refine Finset.sum_le_sum fun i _ => ?_
        convert mul_le_mul_of_nonneg_left (bound (t i) (ht i)) (hp i) using 1
        ring


/-- Recover a distance from two unnormalized rates even if the
frequency of any refusal is arbitrarily low. This is (225), one side. -/
theorem recover_unscaled {E : Type*} [NormedAddCommGroup E] [NormedSpace ℝ E]
    (x y : E) (a b e f : ℝ) (ha : 0 ≤ a)
    (offset : min 1 |a-b| ≤ e)
    (probe : min 1 ‖a • x - b • y‖ / 8 ≤ e)
    (gap : f-e ≤ 2 * min a b) (low : e < 1/8) :
    (f-e) * ‖x-y‖ ≤ 2*e*(8+‖y‖) := by
  have small : |a-b| ≤ e := (min_le_iff.mp offset).resolve_left (by linarith)
  have delta : ‖a • x - b • y‖ ≤ 8*e := by
    have aux : min 1 ‖a • x - b • y‖ ≤ 8*e := by linarith
    exact (min_le_iff.mp aux).resolve_left (by linarith)
  have h := norm_sub_le (a • x - b • y) ((a-b) • y)
  have ident : a • x - b • y - (a-b) • y = a • (x-y) := by
    rw [smul_sub, sub_smul]
    abel
  rw [ident, norm_smul, norm_smul, Real.norm_eq_abs, Real.norm_eq_abs, abs_of_nonneg ha] at h
  have ga : f-e ≤ 2*a := by linarith [min_le_left a b]
  linarith [mul_le_mul_of_nonneg_right ga (norm_nonneg (x-y)),
    mul_le_mul_of_nonneg_right small (norm_nonneg y)]

/-- Fix one sufficiently late record to obtain a uniform bound, then let
both records vary. The cases with f=0 have deliberately been excluded. -/
theorem normalized_pairs {E : Type*} [NormedAddCommGroup E]
    (x : ℕ → E) (e f : ℕ → ℕ → ℝ)
    (late : ∀ d : ℝ, 0 < d → ∃ k, ∀ j ≥ k, ∀ l ≥ k,
      0 < f j l ∧ 0 ≤ e j l ∧ e j l ≤ d * f j l ∧
      (f j l - e j l) * ‖x j - x l‖ ≤ 2 * e j l * (8 + ‖x l‖)) :
    CauchySeq x := by
  have control (d : ℝ) (hd : 0 < d) (upper : d ≤ 1/2) :
      ∃ k, ∀ j ≥ k, ∀ l ≥ k, ‖x j-x l‖ ≤ 4*d*(8+‖x l‖) := by
    obtain ⟨k, h⟩ := late d hd
    refine ⟨k, fun j hj l hl => ?_⟩
    obtain ⟨p, _, m, n⟩ := h j hj l hl
    have u : f j l / 2 ≤ f j l - e j l := by
      linarith [mul_le_mul_of_nonneg_right upper p.le]
    apply le_of_mul_le_mul_left _ p
    linarith [mul_le_mul_of_nonneg_right m (show 0 ≤ 8+‖x l‖ by positivity),
      mul_le_mul_of_nonneg_right u (norm_nonneg (x j-x l))]
  obtain ⟨k, h⟩ := control (1/4) (by norm_num) (by norm_num)
  let C := 16 + 2 * ‖x k‖
  have pos : 0 < C := by unfold C; positivity
  have norm (j : ℕ) (hj : j ≥ k) : 8 + ‖x j‖ ≤ C := by
    have t := norm_add_le (x j-x k) (x k)
    rw [sub_add_cancel] at t
    unfold C
    linarith [h j hj k le_rfl]
  refine Metric.cauchySeq_iff.mpr ?_
  intro ε hε
  let d := min (1/2) (ε/(8*C))
  have pd : 0 < d := lt_min (by norm_num) (by positivity)
  obtain ⟨l, b⟩ := control d pd (min_le_left _ _)
  refine ⟨max k l, fun i hi j hj => ?_⟩
  rw [dist_eq_norm]
  have k1 := (max_le_iff.mp hi).2
  obtain ⟨k2, k3⟩ := max_le_iff.mp hj
  have aux : d * (8*C) ≤ ε := (le_div_iff₀ (by positivity)).mp (min_le_right _ _)
  linarith [b i k1 j k3, mul_le_mul_of_nonneg_left (norm j k2) pd.le]


/-- One finite census of two archived issues. The list of signs and
the integer implementation must provide the moment and count identities. -/
theorem census_distance {E I : Type*} [NormedAddCommGroup E] [NormedSpace ℝ E]
    [Fintype I] (x y : E) (a b : ℝ) (p z : I → ℝ) (e f : ℝ)
    (ha : 0 ≤ a) (hb : 0 ≤ b)
    (hp : ∀ i, 0 ≤ p i) (unit : ∑ i, p i = 1)
    (second : ∑ i, p i * (z i)^2 = ‖a • x - b • y‖^2)
    (fourth : ∑ i, p i * (z i)^4 ≤ 4*‖a • x - b • y‖^4)
    (dead : ∑ i, p i * lostFraction (z i) |a-b| = e)
    (risk : ∑ i, p i * lostFraction (z i) (a+b) = f)
    (low : e < 1/8) :
    (f-e) * ‖x-y‖ ≤ 2*e*(8+‖y‖) := by
  apply recover_unscaled x y a b e f ha _ _ _ low
  · calc
      _ = (∑ i, p i) * min 1 |a-b| := by rw [unit, one_mul]
      _ ≤ e := by
        rw [Finset.sum_mul, ← dead]
        exact Finset.sum_le_sum fun i _ =>
          mul_le_mul_of_nonneg_left (rate_bounds _ _ (abs_nonneg _)).1 (hp i)
  · have half : (∑ i, p i * min 1 |z i|) / 2 ≤ e := by
      rw [Finset.sum_div, ← dead]
      refine Finset.sum_le_sum fun i _ => ?_
      rw [mul_div_assoc]
      exact mul_le_mul_of_nonneg_left (rate_bounds _ _ (abs_nonneg _)).2 (hp i)
    let s := ‖a • x - b • y‖
    have n : 0 ≤ s := norm_nonneg _
    change min 1 s / 8 ≤ e
    rcases eq_or_lt_of_le n with h | h
    · have nonneg : 0 ≤ ∑ i, p i * min 1 |z i| :=
        Finset.sum_nonneg fun i _ => mul_nonneg (hp i) (le_min zero_le_one (abs_nonneg _))
      linarith [min_le_right 1 s]
    let t := fun i => |z i| / s
    have mom (k : ℕ) (hk : Even k) :
        ∑ i, p i * (t i)^k = (∑ i, p i * (z i)^k) / s^k := by
      rw [Finset.sum_div]
      refine Finset.sum_congr rfl fun i _ => ?_
      dsimp [t]
      rw [div_pow, hk.pow_abs, mul_div_assoc]
    have two : ∑ i, p i * (t i)^2 = 1 := by
      rw [mom 2 (by decide), second]
      exact div_self (pow_ne_zero 2 h.ne')
    have four : ∑ i, p i * (t i)^4 ≤ 4 := by
      rw [mom 4 (by decide), div_le_iff₀ (by positivity)]
      exact fourth
    have cert := fourth_bridge p t s n hp
      (fun i => div_nonneg (abs_nonneg _) n) two four
    have mult (i : I) : s*t i = |z i| := mul_div_cancel₀ _ h.ne'
    simp_rw [mult] at cert
    linarith
  · rw [← risk, ← dead, ← Finset.sum_sub_distrib]
    calc
      _ ≤ ∑ i, p i * (2 * min a b) := by
        refine Finset.sum_le_sum fun i _ => ?_
        rw [← mul_sub]
        exact mul_le_mul_of_nonneg_left (gain_gap _ _ _ ha hb) (hp i)
      _ = _ := by rw [← Finset.sum_mul, unit, one_mul]

#print axioms census_distance
#print axioms both_first_moves
#print axioms rate_bounds
#print axioms gain_gap
#print axioms fourth_bridge
#print axioms recover_unscaled
#print axioms normalized_pairs

end D0.PaidPreparation


/-! Passing from a restriction on all solutions to a finite external
measurement. The differential identity and the domain of dependence
used to prove the annihilator condition are in PRICE_OF_ORDER_RU. -/
namespace D0.PaidPreparation

/-- On a compact set of pairs which have opposite central readings,
separation by the exterior transcript implies separation by one fixed
finite list. The two preparations need not be in the same space. -/
theorem finite_patch {X Y I V : Type*} [TopologicalSpace X] [TopologicalSpace Y]
    [TopologicalSpace V] [T2Space V] (K : Set (X × Y)) (compact : IsCompact K)
    (a : I → X → V) (b : I → Y → V)
    (ca : ∀ i, Continuous (a i)) (cb : ∀ i, Continuous (b i))
    (separate : ∀ p ∈ K, ∃ i, a i p.1 ≠ b i p.2) :
    ∃ s : Finset I, ∀ p ∈ K, ∃ i ∈ s, a i p.1 ≠ b i p.2 := by
  let U := fun i => {p : X × Y | a i p.1 ≠ b i p.2}
  have opened (i : I) : IsOpen (U i) :=
    isOpen_ne_fun ((ca i).comp continuous_fst) ((cb i).comp continuous_snd)
  have cover : K ⊆ ⋃ i, U i := by
    intro p hp
    exact Set.mem_iUnion.mpr (separate p hp)
  obtain ⟨s, h⟩ := compact.elim_finite_subcover U opened cover
  refine ⟨s, fun p hp => ?_⟩
  obtain ⟨i, hi, hi'⟩ := Set.mem_iUnion₂.mp (h hp)
  exact ⟨i, hi, hi'⟩

variable {E : Type*} [NormedAddCommGroup E] [NormedSpace ℝ E]

/-- One exterior measurement works simultaneously for *every* record.
The annihilator condition concerns exact solutions. The result also bounds
the error on inexact solutions by the residual at one interior test. -/
theorem exterior_test (patch rows : Submodule ℝ E) (central : E)
    (unique : ∀ f : E →L[ℝ] ℝ, (∀ a ∈ patch, f a = 0) →
      (∀ b ∈ rows, f b = 0) → f central = 0)
    (ε : ℝ) (pos : 0 < ε) :
    ∃ a ∈ patch, ∃ b ∈ rows, ‖central - (a+b)‖ < ε ∧
      ∀ f : E →L[ℝ] ℝ, |f central - f a| ≤ ε * ‖f‖ + |f b| := by
  let S := patch ⊔ rows
  have close : central ∈ closure (S : Set E) := by
    by_contra miss
    obtain ⟨f, c, bound, gap⟩ :=
      geometric_hahn_banach_closed_point S.convex.closure isClosed_closure miss
    have vanish (x : E) (hx : x ∈ S) : f x = 0 := by
      by_contra nz
      have h := bound _ (subset_closure (S.smul_mem (c / f x) hx))
      rw [map_smul, smul_eq_mul, div_mul_cancel₀ _ nz] at h
      exact (lt_irrefl _ h)
    have zero := unique f (fun x hx => vanish x ((show patch ≤ S from le_sup_left) hx))
      (fun x hx => vanish x ((show rows ≤ S from le_sup_right) hx))
    have bad := lt_trans (bound _ (subset_closure S.zero_mem)) gap
    simp [zero] at bad
  obtain ⟨x, hx, d⟩ := Metric.mem_closure_iff.mp close ε pos
  obtain ⟨a, ha, b, hb, rfl⟩ := Submodule.mem_sup.mp hx
  rw [dist_eq_norm] at d
  refine ⟨a, ha, b, hb, d, fun f => ?_⟩
  calc
    _ = |f (central - (a+b)) + f b| := by
      rw [map_sub, map_add, sub_add_eq_sub_sub, sub_add_cancel]
    _ ≤ |f (central - (a+b))| + |f b| := abs_add_le _ _
    _ ≤ _ := by
      rw [← Real.norm_eq_abs, mul_comm ε]
      exact add_le_add_left (le_trans (f.le_opNorm _)
        (mul_le_mul_of_nonneg_left d.le (norm_nonneg _))) _

#print axioms finite_patch
#print axioms exterior_test
end D0.PaidPreparation

/-! Two actual time cuts in a chain of interacting pulses. A change
of orientation at the first cut is visible at the second cut. -/
namespace D0.PaidPreparation

/-- If the within-pair products are already known, a possible choice
of orientation is one bit per pair. The bit on the intervening gap
compares the right sign of this pair to the left sign of the next. -/
def gapAnswers {n : ℕ} (old left : Fin (n+1) → Bool) (i : Fin n) : Bool :=
  (left i.castSucc ^^ old i.castSucc) ^^ left i.succ

/-- No hypothesis of independent gap outcomes. Realize every gap word
on one chain of pairs with the same prescribed early products. -/
theorem gap_words {n : ℕ} (old : Fin (n+1) → Bool) :
    Function.Surjective (gapAnswers old) := by
  intro gaps
  let f : ℕ → Bool := Nat.rec false (fun i b =>
    if hi : i < n then (b ^^ old (Fin.castSucc ⟨i, hi⟩)) ^^ gaps ⟨i, hi⟩ else false)
  refine ⟨fun i => f i.val, ?_⟩
  funext i
  have step : f (i.val+1) = ((f i.val ^^ old i.castSucc) ^^ gaps i) := by
    change (if h : i.val < n then
      (f i.val ^^ old (Fin.castSucc ⟨i.val, h⟩)) ^^ gaps ⟨i.val, h⟩ else false) = _
    rw [dif_pos i.isLt]
  change ((f i.val ^^ old i.castSucc) ^^ f (i.val+1)) = _
  rw [step, ← Bool.xor_assoc, Bool.xor_self, Bool.false_xor]

/-- One gap may be chosen *after* the first geometry is separated
from the internal state. This is the exact size of the latter at each
fixed early geometry. Equivalent encodings are allowed. -/
theorem stored_for_later {n : ℕ} (old : Fin (n+1) → Bool)
    (M : Type*) [Fintype M] :
    (∃ store : (Fin (n+1) → Bool) → M, ∀ x y, store x = store y →
      ∀ i, gapAnswers old x i = gapAnswers old y i) ↔ 2^n ≤ Fintype.card M := by
  have size : Fintype.card (Fin n → Bool) = 2^n := by simp
  rw [← size]
  constructor
  · rintro ⟨store, ok⟩
    choose fill hf using gap_words old
    apply Fintype.card_le_of_injective (fun v => store (fill v))
    intro v w eq
    exact (hf v).symm.trans ((funext (ok _ _ eq)).trans (hf w))
  · intro enough
    obtain ⟨pack⟩ := Function.Embedding.nonempty_of_card_le enough
    exact ⟨fun v => pack (gapAnswers old v), fun _ _ h i =>
      congrFun (pack.injective h) i⟩

/-- The geometric sign persists under independent endpoint errors.
Values are scaled by b²h² and oriented by minus the product of signs. -/
theorem diamond_margin (l gain error : ℝ)
    (band : 3/2 < l ∧ l < 5) (mult : 15/16 ≤ gain ∧ gain ≤ 16/15)
    (loss : |error| ≤ 1/16) : 1 < gain*l + error ∧ gain*l + error < 6 := by
  obtain ⟨lo, hi⟩ := abs_le.mp loss
  have a := mul_le_mul mult.1 band.1.le (by norm_num) (by linarith [mult.1])
  have b := mul_le_mul mult.2 band.2.le (by linarith [band.1]) (by norm_num)
  constructor <;> linarith

/-- The old integer comparison, with no branch based on the input sign.
The absolute-value test used by the receiver is valid at either polarity. -/
theorem delayed_charge (z k L : ℝ) (positive : 0 < L) (room : |z| < 1/2)
    (enough : 1 < L*|z|) (rounding : |k - (L+L*z)| ≤ 1/2) :
    0 < k ∧ k < 2*L ∧ (L < |k| ↔ 0 < z) := by
  obtain ⟨small, large⟩ := abs_lt.mp room
  obtain ⟨lo, hi⟩ := abs_le.mp rounding
  have reserve := lt_trans enough (mul_lt_mul_of_pos_left room positive)
  have low := mul_lt_mul_of_pos_left small positive
  have high := mul_lt_mul_of_pos_left large positive
  have hk : 0 < k := by linarith
  refine ⟨hk, by linarith, ?_⟩
  rw [abs_of_pos hk]
  rcases le_or_gt z 0 with hz | hz
  · rw [abs_of_nonpos hz] at enough
    constructor <;> intro <;> linarith
  · rw [abs_of_pos hz] at enough
    exact iff_of_true (by linarith) hz

#print axioms gap_words
#print axioms stored_for_later
#print axioms diamond_margin
#print axioms delayed_charge
end D0.PaidPreparation

/-! A reply at a protected time cut. The coefficient array at the cut
is a sum of simple tensors. Opening a transmitted register multiplies
the number of terms by at most its dimension, in either time direction. -/
namespace D0.PaidPreparation
section
variable {k : Type*} [Field k]
variable {A B R D W : Type*} [Fintype R] [Fintype D] [Fintype W]

/-- Move the whole carrier D from the first to the second side. -/
theorem pass_register (a : R → A → D → k) (b : R → B → k) :
    ∃ (x : R × D → A → k) (y : R × D → D → B → k), ∀ i d j,
      (∑ r, a r i d * b r j) = ∑ p, x p i * y p d j := by
  classical
  refine ⟨fun p i => a p.1 i p.2, fun p d j => if d = p.2 then b p.1 j else 0, ?_⟩
  intro i d j
  simp [Fintype.sum_prod_type, mul_ite]

/-- Each of the two holders can distinguish the chosen witness words.
One nonzero coefficient per matching pair suffices. No hypothesis about
the other entries of the state outside this submatrix is used. -/
theorem protected_witnesses (a : R → A → k) (b : R → B → k)
    (x : W → A) (y : W → B)
    (live : ∀ i, (∑ r, a r (x i) * b r (y i)) ≠ 0)
    (apart : ∀ i j, i ≠ j → (∑ r, a r (x i) * b r (y j)) = 0) :
    Fintype.card W ≤ Fintype.card R := by
  classical
  let left : Matrix W R k := Matrix.of fun i r =>
    (∑ s, a s (x i) * b s (y i))⁻¹ * a r (x i)
  let right : Matrix R W k := Matrix.of fun r j => b r (y j)
  have product : left * right = 1 := by
    ext i j
    simp only [left, right, Matrix.mul_apply, Matrix.of_apply,
      Matrix.one_apply, mul_assoc, ← Finset.mul_sum]
    by_cases h : i = j
    · subst j
      simp [live i]
    · simp [h, apart i j h]
  have rank := (Matrix.rank_mul_le_left left right).trans left.rank_le_card_width
  rwa [product, Matrix.rank_one] at rank
end

/-- Maximum size of a self-terminating 0/10 message in 2n paid positions
is strictly below the three-way obstruction for n positive. -/
theorem two_ticks_return (n : ℕ) : Nat.fib (2*(n+1)+1) < 3^(n+1) := by
  induction n with
  | zero => decide
  | succ n ih =>
    have h : Nat.fib (2*(n+1)) ≤ Nat.fib (2*(n+1)+1) := Nat.fib_le_fib_succ
    rw [show 2*(n+1+1)+1 = 2*(n+1)+1+2 by omega, Nat.fib_add_two,
      Nat.fib_add_two (n := 2*(n+1)), pow_succ _ (n+1)]
    omega

/-- d is the number of pairwise distinguishable one-site witnesses.
Once at least two outcomes are possible a strict bound rules out a
third. No particular form of the decoder was required. -/
theorem forced_two (d n r budget : ℕ) (both : 2 ≤ d)
    (cut : d^(n+1) ≤ r*budget) (limit : r*budget ≤ Nat.fib (2*(n+1)+1)) :
    d = 2 := by
  by_contra neq
  have h : 3 ≤ d := by omega
  exact (not_lt_of_ge (Nat.pow_le_pow_left h (n+1)))
    (lt_of_le_of_lt (cut.trans limit) (two_ticks_return n))

/-- Robust bound from the two projectors at the cut, with mass a on K
orthogonal equally weighted alternatives. The remaining records are
not silently excluded. -/
theorem late_refusal (a K kept missed other good : ℝ) (hk : 0 < K)
    (rest : other ≤ 1-a) (proj : K*good ≤ a*kept)
    (test : 1-missed ≤ other+good) :
    a*(K-kept) ≤ K*missed := by
  have h : a-missed ≤ good := by linarith
  linarith [mul_le_mul_of_nonneg_left h hk.le]

#print axioms pass_register
#print axioms protected_witnesses
#print axioms two_ticks_return
#print axioms forced_two
#print axioms late_refusal
end D0.PaidPreparation

/-! A previously occupied threshold, and an aggregate error test
before resolving the name that supplied the command. -/
namespace D0.PaidPreparation

/-- Once a nonzero old bit is reachable, the particular retained
comparison c=f fixes the repair at this address. Extra memory does
not change the claim being returned. -/
theorem old_collision_bit (left right before after : Bool)
    (correct : (before = (left == right)) ↔ (after = true)) :
    (before ^^ after) = (left ^^ right) := by
  cases left <;> cases right <;> cases before <;> cases after <;> simp_all

/-- The marker sees the sign of the actual 01 column once its
distance to zero exceeds both the residual and a half step. -/
theorem occupied_threshold (p value radius mesh : ℝ)
    (mesh_pos : 0 < mesh) (residual : |value-p| ≤ radius)
    (gap : radius + 1/(2*mesh) < |p|) :
    1 ≤ 2*mesh*value ↔ 0 < p := by
  obtain ⟨a,b⟩ := abs_le.mp residual
  have h : 0 < 2*mesh := by positivity
  rcases le_or_gt p 0 with hp | hp
  · rw [abs_of_nonpos hp] at gap
    have bad : value < 1/(2*mesh) := by linarith [show 0 < 1/(2*mesh) by positivity]
    rw [mul_comm]
    exact iff_of_false (not_le.mpr ((lt_div_iff₀ h).mp bad)) (not_lt.mpr hp)
  · rw [abs_of_pos hp] at gap
    have good : 1/(2*mesh) < value := by linarith
    exact iff_of_true (by rw [mul_comm]; exact ((div_lt_iff₀ h).mp good).le) hp

/-- The unknown gain on the early branch cannot cancel a transverse
loss. q is the signed overlap at the old input. This inequality
does not divide by a least input probability. -/
theorem origin_spread (p g z q : ℝ) (pos : 0 < p) (hz : 0 < z)
    (gold : p + p^2 = 1) :
    p^2*(1-q^2/z) ≤ 1-(p*g+p^2*q)^2/(p*g^2+p^2*z) := by
  have h : 0 < p*g^2+p^2*z := by positivity
  have d : 0 ≤ p*p^2*(z-g*q)^2 := by positivity
  have one : 1-p^2=p := by linarith
  have eq : 1-(p*g+p^2*q)^2/(p*g^2+p^2*z)-p^2*(1-q^2/z)
      = (p*p^2*(z-g*q)^2)/(z*(p*g^2+p^2*z)) := by
    have fact : 1-(p*g+p^2*q)^2/(p*g^2+p^2*z)-p^2*(1-q^2/z)
        = (1-p^2)+p^2*q^2/z-(p*g+p^2*q)^2/(p*g^2+p^2*z) := by ring
    rw [fact, one]
    field_simp
    ring
  rw [← sub_nonneg, eq]
  exact div_nonneg d (mul_pos hz h).le

/-- Orthogonal split: a success event of prior mass a, conditional
overlap f, and current mass b. x,y are its two unweighted contributions. -/
theorem chosen_branch (a b x y f : ℝ) (chosen : x^2 ≤ a*b*f^2)
    (outside : y^2 ≤ (1-a)*(1-b)) (ha : a ∈ Set.Icc (0:ℝ) 1)
    (hb : b ∈ Set.Icc (0:ℝ) 1) :
    a*(1-f^2) ≤ 1-(x+y)^2 := by
  have right : 0 ≤ (1-a)*(1-b) :=
    mul_nonneg (sub_nonneg.mpr ha.2) (sub_nonneg.mpr hb.2)
  have sq : (x*y)^2 ≤ (a*f^2)*(1-b)*((1-a)*b) := by
    rw [mul_pow]
    exact (mul_le_mul chosen outside (sq_nonneg _) (by
      have := ha.1
      have := hb.1
      positivity)).trans (le_of_eq (by ring))
  have low : 0 ≤ (a*f^2)*(1-b)+(1-a)*b :=
    add_nonneg (mul_nonneg (mul_nonneg ha.1 (sq_nonneg _)) (sub_nonneg.mpr hb.2))
      (mul_nonneg (sub_nonneg.mpr ha.2) hb.1)
  have cross : 2*(x*y) ≤ (a*f^2)*(1-b)+(1-a)*b := by
    apply le_of_sq_le_sq _ low
    nlinarith [sq_nonneg (a*f^2*(1-b)-(1-a)*b)]
  linarith

#print axioms old_collision_bit
#print axioms occupied_threshold
#print axioms origin_spread
#print axioms chosen_branch
end D0.PaidPreparation

/-! A coarse reader has a single answer on one interval of the
operation count. Neither small powers nor a derivative are assumed. -/
namespace D0.PaidPreparation
open Finset

theorem shared_endpoint {ι : Type*} [DecidableEq ι] {S T U : Finset ι}
    (hs : S ⊆ U) (ht : T ⊆ U) (a : U.card < 2*S.card) (b : U.card < 2*T.card) :
    ∃ x ∈ S, x ∈ T := by
  have h := card_le_card (union_subset hs ht)
  have hh := card_union_add_card_inter S T
  obtain ⟨x,hx⟩ := card_pos.mp (show 0 < (S ∩ T).card by omega)
  exact ⟨x,mem_inter.mp hx⟩

/-- No fixed margin above one half is needed. -/
theorem shifted_counts (n r : ℕ) (S : Finset ℕ) (inside : S ⊆ range n)
    (more : n < 2*S.card) (hr : r ≤ n) :
    ∃ i ∈ S, ∃ j ∈ S, r+i = j ∨ r+i = n+j := by
  let f (i : ℕ) := if r+i < n then r+i else r+i-n
  have into : S.image f ⊆ range n := by
    intro v hv
    obtain ⟨i,hi,rfl⟩ := mem_image.mp hv
    have := mem_range.mp (inside hi)
    simp only [mem_range,f]
    split <;> omega
  have size : (S.image f).card = S.card := by
    apply card_image_of_injOn
    intro i hi j hj e
    have ai := mem_range.mp (inside hi)
    have aj := mem_range.mp (inside hj)
    simp only [f] at e
    split at e <;> split at e <;> omega
  obtain ⟨j,hj,hf⟩ := shared_endpoint inside into (by simpa)
    (by rw [card_range,size]; exact more)
  obtain ⟨i,hi,rfl⟩ := mem_image.mp hf
  exact ⟨i,hi,f i,hj,by unfold f; split <;> omega⟩

theorem majority_in_one_block (m : ℕ) (T : Finset ℕ) (S : ℕ → Finset ℕ)
    (more : T.card * m < 2 * ∑ t ∈ T, (S t).card) :
    ∃ t ∈ T, m < 2*(S t).card := by
  apply exists_lt_of_sum_lt
  rw [← mul_sum]
  simpa using more

theorem paired_errors (n a b lost : ℕ) (e : lost ≤ a+b) (ha : 4*a < n)
    (hb : 4*b < n) : n < 2*(n-lost) := by omega

section
variable {A : Type*} [NormedRing A]

private theorem shift_error (x y : A) :
    ‖x*y-1‖ ≤ ‖x-1‖*‖y-1‖ + ‖x-1‖ + ‖y-1‖ := by
  have eq : x*y-1 = (x-1)*(y-1)+(x-1)+(y-1) := by
    rw [mul_sub,sub_mul,one_mul,mul_one,sub_add_cancel]
    abel
  calc
    _ = ‖(x-1)*(y-1)+(x-1)+(y-1)‖ := congrArg norm eq
    _ ≤ _ := by
      have a := norm_add_le ((x-1)*(y-1)+(x-1)) (y-1)
      have b := norm_add_le ((x-1)*(y-1)) (x-1)
      linarith [norm_mul_le (x-1) (y-1)]

private theorem divided_error (x y : A) (h : ‖y-1‖ ≤ 1/32) :
    31*‖x-1‖ ≤ 32*‖x*y-1‖ + 1 := by
  have eq : x-1 = ((x*y-1)-(y-1))-(x-1)*(y-1) := by
    rw [mul_sub,sub_mul,one_mul,mul_one]
    abel
  have a := norm_sub_le ((x*y-1)-(y-1)) ((x-1)*(y-1))
  rw [← eq] at a
  linarith [norm_sub_le (x*y-1) (y-1), norm_mul_le (x-1) (y-1),
    mul_le_mul_of_nonneg_left h (norm_nonneg (x-1))]

/-- The common right matrix can include the actual old inverse and
an arbitrary starting exponent. We never divide by its norm. -/
theorem majority_powers (B C : A) (m : ℕ) (S : Finset ℕ)
    (inside : S ⊆ range (2*m)) (more : 2*m < 2*S.card)
    (good : ∀ i ∈ S, ‖B^i*C-1‖ ≤ 1/32) :
    ∀ r ≤ 2*m, ‖B^r-1‖ ≤ 1/4 := by
  have half : ∃ i ∈ S, m+i ∈ S := by
    obtain ⟨i,hi,j,hj,h⟩ := shifted_counts _ m S inside more (by omega)
    rcases h with h | h
    · exact ⟨i,hi,h.symm ▸ hj⟩
    · have e : m+j=i := by omega
      exact ⟨j,hj,e.symm ▸ hi⟩
  obtain ⟨a,ha,hma⟩ := half
  have f := good (m+a) hma
  rw [pow_add,mul_assoc] at f
  have halfSmall : ‖B^m-1‖ ≤ 1/15 := by
    linarith [divided_error (B^m) (B^a*C) (good a ha)]
  have full : ‖B^(2*m)-1‖ ≤ 1/7 := by
    rw [two_mul,pow_add]
    have pair := mul_le_mul halfSmall halfSmall (norm_nonneg _) (by norm_num)
    linarith [shift_error (B^m) (B^m)]
  intro r hr
  obtain ⟨i,hi,j,hj,h⟩ := shifted_counts _ r S inside more hr
  have q : ‖B^r*(B^i*C)-1‖ ≤ 5/28 := by
    rw [← mul_assoc, ← pow_add]
    rcases h with h | h
    · rw [h]
      linarith [good j hj]
    · rw [h,pow_add,mul_assoc]
      have pair := mul_le_mul full (good j hj) (norm_nonneg _) (by norm_num)
      linarith [shift_error (B^(2*m)) (B^j*C), good j hj]
  linarith [divided_error (B^r) (B^i*C) (good i hi)]

/-- X is transport between two starts. The surviving endpoint,
the long transport measured from the second start, and the
reader's declaration can all be unknown. -/
theorem short_from_long (S T U : Finset ℕ)
    (hs : S ⊆ U) (ht : T ⊆ U) (a : U.card < 2*S.card) (b : U.card < 2*T.card)
    (X : A) (Y : ℕ → A) (ε : ℝ)
    (first : ∀ i ∈ S, ‖X*Y i-1‖ ≤ ε)
    (second : ∀ i ∈ T, ‖Y i-1‖ ≤ ε) :
    (1-ε)*‖X-1‖ ≤ 2*ε := by
  obtain ⟨i,hi,hj⟩ := shared_endpoint hs ht a b
  have eq : X-1 = ((X*Y i-1)-(Y i-1))-(X-1)*(Y i-1) := by
    rw [mul_sub,sub_mul,one_mul,mul_one]
    abel
  have z := norm_sub_le ((X*Y i-1)-(Y i-1)) ((X-1)*(Y i-1))
  rw [← eq] at z
  linarith [norm_sub_le (X*Y i-1) (Y i-1), norm_mul_le (X-1) (Y i-1),
    mul_le_mul_of_nonneg_left (second i hj) (norm_nonneg (X-1)), first i hi, second i hj]

variable [NormedSpace ℝ A]

theorem power_rate (B : A) (n : ℕ) (small : ∀ i ≤ n, ‖B^i-1‖ ≤ 1/4) :
    3*n*‖B-1‖ ≤ 1 := by
  have error : ‖∑ i ∈ range n, (B^i-1)‖ ≤ (n:ℝ)/4 := by
    refine (norm_sum_le _ _).trans ?_
    calc
      _ ≤ ∑ _i ∈ range n, (1:ℝ)/4 := sum_le_sum fun i hi => small i (mem_range.mp hi).le
      _ = _ := by simp; ring
  have eq : n • (B-1) = (B^n-1) - (B-1)*(∑ i ∈ range n, (B^i-1)) := by
    rw [sum_sub_distrib,mul_sub,mul_geom_sum,sub_sub_cancel,Finset.mul_sum]
    simp [mul_sub]
  have bound := norm_sub_le (B^n-1) ((B-1)*(∑ i ∈ range n, (B^i-1)))
  rw [← eq, ← Nat.cast_smul_eq_nsmul ℝ, norm_smul, Real.norm_natCast] at bound
  linarith [(norm_mul_le (B-1) (∑ i ∈ range n, (B^i-1))).trans
    (mul_le_mul_of_nonneg_left error (norm_nonneg _)), small n le_rfl]

theorem issued_rate (B C : A) (m : ℕ) (S : Finset ℕ)
    (inside : S ⊆ range (2*m)) (more : 2*m < 2*S.card)
    (good : ∀ i ∈ S, ‖B^i*C-1‖ ≤ 1/32) :
    3*((2*m:ℕ):ℝ)*‖B-1‖ ≤ 1 :=
  power_rate B _ (majority_powers B C m S inside more good)

end
#print axioms shared_endpoint
#print axioms shifted_counts
#print axioms paired_errors
#print axioms majority_in_one_block
#print axioms short_from_long
#print axioms majority_powers
#print axioms power_rate
#print axioms issued_rate
end D0.PaidPreparation

namespace D0.PaidPreparation
open Finset

/- The only part of the one-meter response that can mix two weak limits.
   Both real and imaginary parts separately satisfy the real system (160).
   u = 1/g, p = (1 - cos k)/2. The scalar row must be kept. -/
theorem transverse_pair {ι : Type*} [DecidableEq ι] (I : Finset ι)
    (x t j : ι) (hx : x ∈ I) (ht : t ∈ I) (hj : j ∈ I)
    (xt : x ≠ t) (xj : x ≠ j) (tj : t ≠ j)
    (u p b : ι → ℝ) (D : ℝ) (ut : u t = -u x) (ux : u x < 0)
    (un : ∀ i ∈ I, i ≠ x → i ≠ t → u i < 0)
    (active : ∀ i ∈ I, b i ≠ 0 → 0 < p i)
    (unit : ∀ i ∈ I, p i < 1) (size : ∀ i ∈ I, 1 - p i < D)
    (angle : ∀ i ∈ I, ∀ r ∈ I, i ≠ r →
       (1 - 2*p i)*b i = p i*b r)
    (scale : ∑ i ∈ I, (D - (1 - p i))*(4*(1 - p i)*b i)*u i = 0) :
    b x = 0 := by
  by_contra ne
  have px := active x hx ne
  have rest (i : ι) (hi : i ∈ I) (ix : i ≠ x) : b i = b t := by
    apply mul_left_cancel₀ px.ne'
    rw [← angle x hx i hi (Ne.symm ix), ← angle x hx t ht xt]
  have nt : b t ≠ 0 := by
    intro zero
    rw [sum_eq_single_of_mem x hx] at scale
    · have pos : 0 < D - (1 - p x) := sub_pos.mpr (size x hx)
      have pn : 0 < 1 - p x := sub_pos.mpr (unit x hx)
      exact (mul_ne_zero (mul_ne_zero pos.ne'
        (mul_ne_zero (mul_ne_zero (by norm_num : (4:ℝ) ≠ 0) pn.ne') ne)) ux.ne) scale
    · intro i hi ix
      rw [rest i hi ix, zero]
      ring
  have eq : b x = b t := by
    apply mul_left_cancel₀ (active t ht nt).ne'
    calc
      _ = (1-2*p t)*b t := (angle t ht x hx (Ne.symm xt)).symm
      _ = p t * b j := angle t ht j hj tj
      _ = p t * b t := by rw [rest j hj (Ne.symm xj)]
  have be (i : ι) (hi : i ∈ I) : b i = b t := by
    by_cases h : i = x
    · rwa [h]
    · exact rest i hi h
  have pe (i : ι) (hi : i ∈ I) : p i = 1/3 := by
    have aux (r : ι) (hr : r ∈ I) (ir : i ≠ r) : p i = 1/3 := by
      have h := angle i hi r hr ir
      rw [be i hi, be r hr] at h
      linarith only [mul_right_cancel₀ nt h]
    by_cases h : i = t
    · exact aux x hx (h ▸ Ne.symm xt)
    · exact aux t ht h
  have neg : ∑ i ∈ I, u i < 0 := by
    rw [← sum_erase_add _ _ hx, ← sum_erase_add _ _ (mem_erase.mpr ⟨Ne.symm xt, ht⟩)]
    have restNeg : ∑ i ∈ (I.erase x).erase t, u i < 0 := by
      apply sum_neg
      · intro i hi
        obtain ⟨it, h⟩ := mem_erase.mp hi
        obtain ⟨ix, iI⟩ := mem_erase.mp h
        exact un i iI ix it
      · exact ⟨j, mem_erase.mpr ⟨Ne.symm tj, mem_erase.mpr ⟨Ne.symm xj, hj⟩⟩⟩
    linarith only [restNeg, ut]
  have total : (D - (1-1/3))*(4*(1-1/3)*b t)*(∑ i ∈ I, u i) = 0 := by
    rw [mul_sum, ← scale]
    refine sum_congr rfl fun i hi => ?_
    rw [pe i hi, be i hi]
  have pos := sub_pos.mpr (size t ht)
  rw [pe t ht] at pos
  exact (mul_ne_zero (mul_ne_zero pos.ne'
    (mul_ne_zero (by norm_num : (4:ℝ)*(1-1/3) ≠ 0) nt)) neg.ne) total

/-- Binary splitting with an unknown first threshold. size counts possibilities,
    not the number of direct calls to the underlying comparison. -/
def locate (read : ℕ → Bool) (lo hi : ℕ) : ℕ → ℕ
  | 0 => lo
  | n+1 =>
    let mid := (lo+hi)/2
    if lo = hi then lo
    else if read mid then locate read (mid+1) hi n
    else locate read lo mid n

theorem old_split (read : ℕ → Bool) (m n lo hi : ℕ)
    (left : lo ≤ m) (right : m ≤ hi)
    (answer : ∀ k, lo ≤ k → k < hi → (read k = true ↔ k < m))
    (room : hi+1 ≤ lo + 2^n) : locate read lo hi n = m := by
  induction n generalizing lo hi with
  | zero =>
    simp only [locate]
    rw [pow_zero] at room
    omega
  | succ n ih =>
    simp only [locate]
    rw [pow_succ] at room
    split
    · omega
    · have cut := answer ((lo+hi)/2) (by omega) (by omega)
      split
      · rename_i hit
        have := cut.mp hit
        exact ih _ _ (by omega) right
          (fun k l r => answer k (by omega) r) (by omega)
      · rename_i missed
        have := mt cut.mpr missed
        exact ih _ _ left (by omega)
          (fun k l r => answer k l (by omega)) (by omega)

theorem four_cuts (L : ℕ) (a b c d : ℕ → ℤ) (sign : ℤ)
    (ma mb mc md : ℕ)
    (sa : ∑ i ∈ range L, a i = 2*(ma:ℤ)-L)
    (sb : ∑ i ∈ range L, b i = 2*(mb:ℤ)-L)
    (sc : ∑ i ∈ range L, c i = 2*(mc:ℤ)-L)
    (sd : ∑ i ∈ range L, d i = 2*(md:ℤ)-L) :
    (∑ i ∈ range L, ∑ j ∈ range L, ∑ k ∈ range L, ∑ l ∈ range L,
      sign*a i*b j*c k*d l) =
        sign*(2*(ma:ℤ)-L)*(2*(mb:ℤ)-L)*(2*(mc:ℤ)-L)*(2*(md:ℤ)-L) := by
  rw [← sa, ← sb, ← sc, ← sd]
  rw [mul_sum _ _ sign, sum_mul, sum_mul, sum_mul]
  refine sum_congr rfl fun i _ => ?_
  rw [mul_sum _ _ (sign*a i), sum_mul, sum_mul]
  refine sum_congr rfl fun j _ => ?_
  rw [mul_sum _ _ (sign*a i*b j), sum_mul]
  refine sum_congr rfl fun k _ => ?_
  rw [mul_sum]

theorem one_address {ι : Type*} [DecidableEq ι] (sites bad : Finset ι) (paid : ι → ℝ)
    (W gap : ℝ) (inside : bad ⊆ sites)
    (same : ∀ i ∈ sites \ bad, 0 ≤ paid i)
    (bound : ∀ i ∈ bad, -W ≤ paid i)
    (tolerance : bad.card*W ≤ gap*sites.card) :
    -(gap*sites.card) ≤ ∑ i ∈ sites, paid i := by
  have h := sum_le_sum bound
  rw [sum_const, nsmul_eq_mul] at h
  have u := sum_nonneg same
  rw [← sum_sdiff inside]
  linarith

#print axioms transverse_pair
#print axioms old_split
#print axioms four_cuts
#print axioms one_address
end D0.PaidPreparation

namespace D0.PaidPreparation
open Finset

/-- In (168) the names held on the two sides may have different laws.
    The conditional errors need only cover the incompatible answers. -/
theorem issued_overlap {ι : Type*} (F : Finset ι) (p q a b : ι → ℝ)
    (hp : ∀ i ∈ F, 0 ≤ p i) (hq : ∀ i ∈ F, 0 ≤ q i)
    (ha : ∀ i ∈ F, 0 ≤ a i) (hb : ∀ i ∈ F, 0 ≤ b i)
    (disjoint : ∀ i ∈ F, 1 ≤ a i + b i) :
    ∑ i ∈ F, min (p i) (q i) ≤ ∑ i ∈ F, (p i * a i + q i * b i) := by
  refine sum_le_sum ?_
  intro i hi
  calc
    _ ≤ min (p i) (q i) * (a i + b i) :=
      le_mul_of_one_le_right (le_min (hp _ hi) (hq _ hi)) (disjoint _ hi)
    _ ≤ _ := by
      rw [mul_add]
      exact add_le_add (mul_le_mul_of_nonneg_right (min_le_left _ _) (ha _ hi))
        (mul_le_mul_of_nonneg_right (min_le_right _ _) (hb _ hi))

/-- Nothing about the sizes of individual blocks of errors is assumed. -/
theorem one_forecast_block {ι : Type*} (T : Finset ι) (m : ℕ)
    (loss : ι → ℕ → ℝ) (good : ι → Finset ℕ) (r : ℝ)
    (hr : 0 ≤ r)
    (nonneg : ∀ t ∈ T, ∀ i ∈ range (2*m), 0 ≤ loss t i)
    (separated : ∀ t ∈ T, ∀ i ∈ range (2*m), i ∉ good t → r ≤ loss t i)
    (total : (∑ t ∈ T, ∑ i ∈ range (2*m), loss t i) < T.card * (m:ℝ) * r) :
    ∃ t ∈ T, 2*m < 2*(good t).card := by
  by_contra failed
  apply (not_le_of_gt total)
  calc
    _ = ∑ _t ∈ T, (m:ℝ)*r := by rw [sum_const, nsmul_eq_mul, mul_assoc]
    _ ≤ _ := by
      refine sum_le_sum fun t ht => ?_
      let S := range (2*m) \ good t
      have few : (good t).card ≤ m := by
        by_contra h
        exact failed ⟨t,ht,by omega⟩
      have many : m ≤ S.card := by
        have h : (range (2*m)).card ≤ S.card + (good t).card :=
          card_le_card_sdiff_add_card
        rw [card_range] at h
        omega
      calc
        _ ≤ (S.card:ℝ)*r := mul_le_mul_of_nonneg_right (by exact_mod_cast many) hr
        _ = ∑ _i ∈ S, r := by rw [sum_const, nsmul_eq_mul]
        _ ≤ ∑ i ∈ S, loss t i := sum_le_sum fun i hi =>
          separated t ht i (mem_sdiff.mp hi).1 (mem_sdiff.mp hi).2
        _ ≤ _ := sum_le_sum_of_subset_of_nonneg sdiff_subset
          (fun i hi _ => nonneg t ht i hi)

/-- From one early comparison with an independently selected sample
    to the actual rate. C t includes the sample inverse in block t.
    The errors may include refusals. Only the common finite part F of
    the two output alphabets is needed. -/
theorem forecast_rate {ι κ A : Type*} [NormedRing A] [NormedSpace ℝ A]
    (B : A) (C : ι → A)
    (T : Finset ι) (m : ℕ) (F : Finset κ) (p q : κ → ℝ)
    (a b : ι → ℕ → κ → ℝ)
    (hp : ∀ i ∈ F, 0 ≤ p i) (hq : ∀ i ∈ F, 0 ≤ q i)
    (ha : ∀ t ∈ T, ∀ i ∈ range (2*m), ∀ y ∈ F, 0 ≤ a t i y)
    (hb : ∀ t ∈ T, ∀ i ∈ range (2*m), ∀ y ∈ F, 0 ≤ b t i y)
    (binary : ∀ t ∈ T, ∀ i ∈ range (2*m), 1/32 < ‖B^i*C t - 1‖ →
      ∀ y ∈ F, 1 ≤ a t i y + b t i y)
    (paid : (∑ t ∈ T, ∑ i ∈ range (2*m), ∑ y ∈ F, (p y*a t i y + q y*b t i y)) <
      T.card * (m:ℝ) * ∑ y ∈ F, min (p y) (q y)) :
    3*((2*m:ℕ):ℝ)*‖B-1‖ ≤ 1 := by
  classical
  let good := fun t => (range (2*m)).filter fun i => ‖B^i*C t - 1‖ ≤ 1/32
  let loss := fun t i => ∑ y ∈ F, (p y*a t i y + q y*b t i y)
  let r := ∑ y ∈ F, min (p y) (q y)
  have hr : 0 ≤ r := sum_nonneg fun y hy => le_min (hp _ hy) (hq _ hy)
  have hn : ∀ t ∈ T, ∀ i ∈ range (2*m), 0 ≤ loss t i := by
    intro t ht i hi
    exact sum_nonneg fun y hy => add_nonneg (mul_nonneg (hp _ hy) (ha _ ht _ hi _ hy))
      (mul_nonneg (hq _ hy) (hb _ ht _ hi _ hy))
  have sep : ∀ t ∈ T, ∀ i ∈ range (2*m), i ∉ good t → r ≤ loss t i := by
    intro t ht i hi miss
    have h : 1/32 < ‖B^i*C t - 1‖ :=
      lt_of_not_ge (fun ok => miss (mem_filter.mpr ⟨hi,ok⟩))
    exact issued_overlap F p q _ _ hp hq (ha _ ht _ hi) (hb _ ht _ hi) (binary _ ht _ hi h)
  obtain ⟨t,_,more⟩ := one_forecast_block T m loss good r hr hn sep paid
  exact issued_rate B (C t) m (good t) (filter_subset _ _) more
    (fun _ hi => (mem_filter.mp hi).2)

#print axioms issued_overlap
#print axioms one_forecast_block
#print axioms forecast_rate
end D0.PaidPreparation

namespace D0.PaidPreparation

section
variable {A : Type*} [NormedRing A] [NormedSpace ℝ A]

private theorem twice_error (X : A) (bound : ‖X - 1‖ ≤ 1/4) :
    2 * (‖X - 1‖ + ‖X - 1‖^2) ≤ ‖X^2 - 1‖ + ‖X^2 - 1‖^2 := by
  have eq : (2:ℕ) • (X-1) = (X^2-1) - (X-1)*(X-1) := by
    rw [two_smul,pow_two,sub_mul,mul_sub,mul_one,one_mul]
    abel
  have a := norm_sub_le (X^2-1) ((X-1)*(X-1))
  rw [← eq, ← Nat.cast_smul_eq_nsmul ℝ, norm_smul, Real.norm_natCast] at a
  norm_num at a
  have b : 2*‖X-1‖ ≤ ‖X^2-1‖ + ‖X-1‖^2 := by
    linarith [norm_mul_le (X-1) (X-1)]
  have d : 7/4*‖X-1‖ ≤ ‖X^2-1‖ := by
    linarith [mul_le_mul_of_nonneg_right bound (norm_nonneg (X-1))]
  have hh := mul_le_mul d d (by positivity) (norm_nonneg _)
  linarith [sq_nonneg ‖X-1‖]

/-- Only binary lengths, including one step. No matrix logarithm and
    no common bound on all the intermediate powers. -/
theorem binary_rate (B : A) (r : ℕ) (seen : ∀ i ≤ r, ‖B^(2^i:ℕ)-1‖ ≤ 1/4) :
    (2:ℝ)^r*‖B-1‖ ≤ 5/16 := by
  have step : ∀ k ≤ r, (2:ℝ)^k*(‖B-1‖ + ‖B-1‖^2) ≤
      ‖B^(2^k:ℕ)-1‖ + ‖B^(2^k:ℕ)-1‖^2 := by
    intro k
    induction k with
    | zero => intro _; simp
    | succ k ih =>
      intro hk
      have a := twice_error _ (seen k (by omega))
      rw [pow_succ, pow_succ (2:ℕ), pow_mul]
      linarith [ih (by omega)]
  have b := seen r le_rfl
  have c := mul_le_mul b b (norm_nonneg _) (by norm_num)
  linarith [step r le_rfl, mul_nonneg (by positivity : 0 ≤ (2:ℝ)^r) (sq_nonneg ‖B-1‖)]
end
#print axioms binary_rate
end D0.PaidPreparation

namespace D0.PaidPreparation

open Nat.Partrec (Code)
open Nat.Partrec.Code Encodable

/-- A total selector may stay silent or issue one effective late objection.
    Only its first nonzero entry is used. A checker even sees the *code*
    of the selector. Its positive certificates alone are enumerable.
    The conclusion is a finite depth with no eligible objection. -/
theorem late_objection (bad : ℕ → ℕ → Prop)
    (effective : ComputablePred (fun a : ℕ × ℕ => bad a.1 a.2))
    (yes : Code → Prop) (recognize : REPred yes)
    (empty : ∀ c, (∀ t, eval c t = Part.some 0) → yes c)
    (safe : ∀ c, (∀ t, (eval c t).Dom) → ∀ t w,
      (∀ s < t, eval c s = Part.some 0) → eval c t = Part.some (w+1) →
      bad t w → ¬yes c) :
    ∃ t, ∀ w, ¬bad t w := by
  classical
  by_contra! all
  let find : ℕ → ℕ := fun t => Nat.find (all t)
  have hf : Computable find := Computable.find effective all
  let program : Code → ℕ → ℕ := fun c t =>
    cond (evaln t c 0).isSome (find t + 1) 0
  have hp : Computable₂ program := by
    have test : Computable (fun a : Code × ℕ => (evaln a.2 a.1 0).isSome) :=
      Primrec.option_isSome.to_comp.comp (primrec_evaln.to_comp.comp
        ((Computable.snd.pair Computable.fst).pair (Computable.const 0)))
    exact test.cond (Primrec.succ.to_comp.comp (hf.comp Computable.snd)) (Computable.const 0)
  obtain ⟨cg, ecg⟩ := exists_code.mp hp
  let emit : Code → Code := fun c => curry cg (encode c)
  have he : Computable emit :=
    primrec₂_curry.to_comp.comp (Computable.const cg) Computable.encode
  have run (c : Code) (t : ℕ) : eval (emit c) t = Part.some (program c t) := by
    simp [emit, eval_curry, ecg]
  have total (c : Code) (t : ℕ) : (eval (emit c) t).Dom := by rw [run]; trivial
  have enumerate : REPred (fun c => yes (emit c)) := Partrec.comp recognize he
  apply ComputablePred.halting_problem_not_re 0
  refine enumerate.of_eq fun c => ?_
  constructor
  · intro ok halt
    obtain ⟨x,hx⟩ := Part.dom_iff_mem.mp halt
    obtain ⟨k,hk⟩ := evaln_complete.mp hx
    have used : ∃ t, (evaln t c 0).isSome := ⟨k, Option.isSome_iff_exists.mpr ⟨x,hk⟩⟩
    refine safe (emit c) (total c) (Nat.find used) (find (Nat.find used)) ?_ ?_
      (Nat.find_spec (all (Nat.find used))) ok
    · intro s hs
      have h := Nat.find_min used hs
      rw [run]
      simp [program, Bool.eq_false_iff.mpr h]
    · rw [run]
      simp [program, Nat.find_spec used]
  · intro diverges
    apply empty
    intro t
    rw [run]
    have h : evaln t c 0 = none := by
      cases heq : evaln t c 0 with
      | none => rfl
      | some x =>
        exact False.elim (diverges (Part.dom_iff_mem.mpr
          ⟨x, evaln_sound (show x ∈ evaln t c 0 from heq)⟩))
    simp [program, h]

/-- Violations are detected on actual dyadic words. The coefficient
    of the resulting rate is independent of the address (including
    the choice of meter and orientation). Use d=4 or d=2. -/
theorem scale_from_late_test {A ι : Type*} [NormedRing A] [NormedSpace ℝ A]
    (d : ℕ) (B : ℕ → ι → A)
    (bad : ℕ → ℕ → Prop)
    (effective : ComputablePred (fun a : ℕ × ℕ => bad a.1 a.2))
    (yes : Code → Prop) (recognize : REPred yes)
    (empty : ∀ c, (∀ t, eval c t = Part.some 0) → yes c)
    (safe : ∀ c, (∀ t, (eval c t).Dom) → ∀ t w,
      (∀ s < t, eval c s = Part.some 0) → eval c t = Part.some (w+1) →
      bad t w → ¬yes c)
    (read : ∀ p k x r, d*p+r < d*k → 1/4 < ‖B k x ^ (2^r:ℕ)-1‖ →
      ∃ w, bad p w) :
    ∃ p : ℕ, ∀ k x, d*p < d*k →
      (2:ℝ)^(d*k)*‖B k x-1‖ ≤ (5/8)*(2:ℝ)^(d*p) := by
  obtain ⟨p, h⟩ := late_objection bad effective yes recognize empty safe
  refine ⟨p, fun k x hk => ?_⟩
  let r := d*k - d*p - 1
  have a : ∀ i ≤ r, ‖B k x ^ (2^i:ℕ)-1‖ ≤ 1/4 := by
    intro i hi
    by_contra! larger
    obtain ⟨w, hw⟩ := read p k x i (by unfold r at hi; omega) larger
    exact h w hw
  have b := binary_rate (B k x) r a
  have eq : d*k = d*p+(r+1) := by unfold r; omega
  rw [eq, pow_add, pow_succ]
  linarith [mul_le_mul_of_nonneg_left b (show 0 ≤ (2:ℝ)^(d*p) by positivity)]

open D0.Foundation.VerifiabilityNecessity

/-- The actual verification kernel has to compare the designated old
    answer only on one line and at one catalogue value. Effectiveness of
    positive checks on the names of programs is a separate hypothesis. -/
theorem verified_scale {P : VerificationProtocol} (V : VerificationContract P)
    (line : P.Line) (catalogue : P.Catalogue)
    (outcome : Code → P.State) (old : P.State)
    (recognize : REPred (fun c =>
      P.compare line catalogue (P.record (outcome c)) (P.record old) = false))
    {A ι : Type*} [NormedRing A] [NormedSpace ℝ A]
    (d : ℕ) (B : ℕ → ι → A)
    (bad : ℕ → ℕ → Prop)
    (effective : ComputablePred (fun a : ℕ × ℕ => bad a.1 a.2))
    (quiet : ∀ c, (∀ t, eval c t = Part.some 0) → outcome c = old)
    (changed : ∀ c, (∀ t, (eval c t).Dom) → ∀ t w,
      (∀ s < t, eval c s = Part.some 0) → eval c t = Part.some (w+1) →
      bad t w → outcome c ≠ old)
    (read : ∀ p k x r, d*p+r < d*k → 1/4 < ‖B k x ^ (2^r:ℕ)-1‖ →
      ∃ w, bad p w) :
    ∃ p : ℕ, ∀ k x, d*p < d*k →
      (2:ℝ)^(d*k)*‖B k x-1‖ ≤ (5/8)*(2:ℝ)^(d*p) := by
  refine scale_from_late_test d B bad effective _ recognize ?_ ?_ read
  · intro c hc
    simp [V.correct, quiet c hc]
  · intro c hc t w prev step wrong
    simp [V.correct, changed c hc t w prev step wrong]

#print axioms verified_scale
#print axioms scale_from_late_test
#print axioms late_objection
end D0.PaidPreparation

namespace D0.PaidPreparation

/-- One signed return on a word can be inserted in any context as a
    scalar. A visible word therefore has a two-sided inverse up to sign,
    even if no inverse on the original raw states was promised. -/
theorem visible_inverse {W : Type*} [Monoid W] (L : W → ℝ)
    (cycle : ∀ u v, L (u*v) = L (v*u))
    (old : ∀ w, L w ≠ 0 → ∀ u, L (u*w) = L w * L u)
    (a g b : W) (seen : L (a*g*b) ≠ 0) :
    ∃ h, L (g*h) ≠ 0 ∧ ∀ u v,
      L (u*(g*h)*v) = L (g*h)*L (u*v) ∧
      L (u*(h*g)*v) = L (g*h)*L (u*v) := by
  have hit : L (g*(b*a)) ≠ 0 := by
    rw [mul_assoc,cycle a, mul_assoc] at seen
    exact seen
  have shift (w : W) (ok : L w ≠ 0) (u v : W) :
      L (u*w*v) = L w * L (u*v) := by
    rw [cycle (u*w), ← mul_assoc, old _ ok, cycle v u]
  refine ⟨b*a, hit, fun u v => ⟨shift _ hit u v, ?_⟩⟩
  have back : L (b*a*g) ≠ 0 := by rw [cycle]; exact hit
  rw [shift _ back, cycle (b*a) g]

#print axioms visible_inverse

section
variable {G E : Type*} [Group G] [AddCommGroup E] [Module ℝ E]

/-- Four tests on two old directions. Neither a noncommuting pair nor
    an a priori bound on the number of names is an input. -/
theorem forced_square (z : G) (zz : z*z = 1)
    (L : G → ℝ) (unit : L 1 = 1) (sign : L z = -1)
    (miss : ∀ g, g ≠ 1 → g ≠ z → L g = 0)
    (cycle : ∀ u v, L (u*v) = L (v*u))
    (name : G → E) (B : E →ₗ[ℝ] E →ₗ[ℝ] ℝ)
    (read : ∀ u v, B (name u) (name v) = L (u*v))
    (oneSide : ∀ a b c d, B a a < 0 → B b b < 0 → B a b = 0 →
      0 < B c c → 0 < B d d → B c d = 0 → False)
    (x y : G) (hx : x*x ≠ 1) (hy : y*y ≠ 1)
    (mix : L (x*y) = 0) (apart : L (y*x⁻¹) = 0) :
    ∀ g : G, g ≠ 1 → g ≠ z → g*g = z := by
  have le (u : G) (h : u ≠ 1) : L u ≤ 0 := by
    by_cases e : u = z
    · rw [e, sign]; norm_num
    · rw [miss u h e]
  have neg (u : G) (h : u*u ≠ 1) :
      B (name u - name u⁻¹) (name u - name u⁻¹) < 0 := by
    have hi : u⁻¹*u⁻¹ ≠ 1 := by rw [← mul_inv_rev]; exact inv_ne_one.mpr h
    simp only [map_sub, LinearMap.sub_apply, read, mul_inv_cancel, inv_mul_cancel, unit]
    linarith [le _ h, le _ hi]
  have gz := inv_eq_of_mul_eq_one_right zz
  have rev (u : G) : L u⁻¹ = L u := by
    by_cases h : u = 1
    · simp [h]
    by_cases k : u = z
    · simp [k, gz]
    rw [miss u h k, miss _ (inv_ne_one.mpr h)
      (fun e => k ((inv_eq_iff_eq_inv.mp e).trans gz))]
  have orth : B (name x - name x⁻¹) (name y - name y⁻¹) = 0 := by
    have b : L (x*y⁻¹) = 0 := by rw [← rev, mul_inv_rev, inv_inv, apart]
    have c : L (x⁻¹*y) = 0 := by rw [cycle, apart]
    have d : L (x⁻¹*y⁻¹) = 0 := by rw [← mul_inv_rev, rev, cycle, mix]
    simp only [map_sub, LinearMap.sub_apply, read, mix, b, c, d, sub_zero]
  intro g n s
  by_contra no
  have inv : g⁻¹ ≠ z := by
    intro e; exact s ((inv_eq_iff_eq_inv.mp e).trans gz)
  have ii : g⁻¹*g⁻¹ ≠ z := by
    rw [← mul_inv_rev]; intro e; exact no ((inv_eq_iff_eq_inv.mp e).trans gz)
  have nonneg (u : G) (h : u ≠ z) : 0 ≤ L u := by
    by_cases e : u = 1
    · rw [e,unit]; norm_num
    · rw [miss u e h]
  apply oneSide _ _ (name 1) (name g + name g⁻¹) (neg _ hx) (neg _ hy) orth
  · rw [read,one_mul,unit]; norm_num
  · simp only [map_add, LinearMap.add_apply, read, mul_inv_cancel, inv_mul_cancel, unit]
    linarith [nonneg _ no, nonneg _ ii]
  · simp only [map_add,read,one_mul,miss _ n s,miss _ (inv_ne_one.mpr n) inv, add_zero]

/-- Once the square has been inferred, every further signed word is
    one of four names with the two old signs. -/
theorem four_names (z : G) (nz : z ≠ 1) (zz : z*z = 1)
    (central : ∀ g, Commute z g)
    (sq : ∀ g : G, g ≠ 1 → g ≠ z → g*g = z)
    (x y : G) (hx : x*x ≠ 1) (hy : y*y ≠ 1)
    (diff : y ≠ x) (opp : y ≠ z*x) :
    y*x = z*(x*y) ∧
    ∀ g : G, g = 1 ∨ g = z ∨ g = x ∨ g = z*x ∨
      g = y ∨ g = z*y ∨ g = x*y ∨ g = z*(x*y) := by
  have inverse (a : G) (n : a ≠ 1) (s : a ≠ z) : a⁻¹ = z*a := by
    apply inv_eq_of_mul_eq_one_left
    rw [mul_assoc,sq a n s,zz]
  have unlike (a b : G) (na : a ≠ 1) (sa : a ≠ z)
      (diff : b ≠ a) (opp : b ≠ z*a) : a*b ≠ 1 ∧ a*b ≠ z := by
    constructor
    · intro e
      exact opp ((inv_eq_of_mul_eq_one_right e).symm.trans (inverse a na sa))
    · intro e
      exact diff (mul_left_cancel (e.trans (sq a na sa).symm))
  have switch (a b : G) (na : a ≠ 1) (sa : a ≠ z) (nb : b ≠ 1) (sb : b ≠ z)
      (diff : b ≠ a) (opp : b ≠ z*a) : b*a = z*(a*b) := by
    have h := unlike a b na sa diff opp
    rw [← inverse (a*b) h.1 h.2, mul_inv_rev, inverse a na sa, inverse b nb sb,
        ← mul_assoc, mul_assoc z b z, ← (central b).eq, ← mul_assoc, zz, one_mul]
  have nx : x ≠ 1 := by intro h; exact hx (by simp [h])
  have sx : x ≠ z := by intro h; exact hx (by rw [h, zz])
  have ny : y ≠ 1 := by intro h; exact hy (by simp [h])
  have sy : y ≠ z := by intro h; exact hy (by rw [h, zz])
  refine ⟨switch x y nx sx ny sy diff opp, ?_⟩
  intro g
  by_contra! h
  obtain ⟨n,s,dx,ox,dy,oy,dxy,oxy⟩ := h
  have na := unlike x y nx sx diff opp
  have a := switch x g nx sx n s dx ox
  have b := switch y g ny sy n s dy oy
  have both := switch (x*y) g na.1 na.2 n s dxy oxy
  have commute : g*(x*y) = (x*y)*g := by
    rw [← mul_assoc, a, mul_assoc, mul_assoc, b, ← mul_assoc x z,
        ← (central x).eq]
    simp only [← mul_assoc, zz, one_mul]
  have eq : z*((x*y)*g) = 1*((x*y)*g) := by rw [← both, commute, one_mul]
  exact nz (mul_right_cancel eq)

theorem signed_table (z : G) (zz : z*z = 1) (central : ∀ g, Commute z g)
    (L : G → ℝ) (unit : L 1 = 1) (sign : L z = -1)
    (miss : ∀ g, g ≠ 1 → g ≠ z → L g = 0)
    (cycle : ∀ u v, L (u*v) = L (v*u))
    (name : G → E) (B : E →ₗ[ℝ] E →ₗ[ℝ] ℝ)
    (read : ∀ u v, B (name u) (name v) = L (u*v))
    (oneSide : ∀ a b c d, B a a < 0 → B b b < 0 → B a b = 0 →
      0 < B c c → 0 < B d d → B c d = 0 → False)
    (x y : G) (tx : L (x*x) ≠ 1) (ty : L (y*y) ≠ 1)
    (mix : L (x*y) = 0) (apart : L (y*x⁻¹) = 0) :
    (∀ g : G, g ≠ 1 → g ≠ z → g*g = z) ∧
    ¬Commute x y ∧ y*x = z*(x*y) ∧
    ∀ g : G, g = 1 ∨ g = z ∨ g = x ∨ g = z*x ∨
      g = y ∨ g = z*y ∨ g = x*y ∨ g = z*(x*y) := by
  have nz : z ≠ 1 := by intro h; rw [h,unit] at sign; norm_num at sign
  have hx : x*x ≠ 1 := fun e => tx (e ▸ unit)
  have hy : y*y ≠ 1 := fun e => ty (e ▸ unit)
  have dx : y ≠ x := by
    intro h; rw [h, mul_inv_cancel, unit] at apart; norm_num at apart
  have ox : y ≠ z*x := by
    intro h; rw [h, mul_inv_cancel_right, sign] at apart; norm_num at apart
  have s := forced_square z zz L unit sign miss cycle name B read oneSide x y hx hy mix apart
  have h := four_names z nz zz central s x y hx hy dx ox
  refine ⟨s, ?_, h⟩
  intro eq
  have t : z*(x*y) = 1*(x*y) := by rw [← h.1, one_mul, eq.eq]
  exact nz (mul_right_cancel t)
end

#print axioms signed_table
#print axioms forced_square
#print axioms four_names
end D0.PaidPreparation

namespace D0.PaidPreparation
open Finset

/-- The depth cost in (198) from actual successive units at the
    endpoints of the occupied coarse cells. No smoothness is assumed. -/
theorem recorded_depth (x : ℕ → ℝ) (m b p : ℕ) (size : m ≤ 4^p)
    (pos : ∀ i ≤ m, 0 < x i)
    (quiet : ∀ i < m, 32*(2:ℝ)^b * |x (i+1)/x i - 1| ≤ 1) :
    31*(2:ℝ)^b * |Real.log (x m) - Real.log (x 0)| ≤ (4:ℝ)^p := by
  have h (i : ℕ) (hi : i < m) :
      31*(2:ℝ)^b * |Real.log (x (i+1)) - Real.log (x i)| ≤ 1 := by
    have h0 := pos i hi.le
    have h1 := pos (i+1) hi
    rw [← Real.log_div h1.ne' h0.ne']
    let r := x (i+1) / x i
    have rpos : 0 < r := div_pos h1 h0
    have base : (1:ℝ) ≤ 2^b := one_le_pow₀ (by norm_num)
    have pm : -(1:ℝ) ≤ 32*2^b*(r-1) ∧ 32*2^b*(r-1) ≤ (1:ℝ) := by
      apply abs_le.mp
      rw [abs_mul,abs_of_pos (by positivity : (0:ℝ) < 32*2^b)]
      exact quiet i hi
    have minr : 31 ≤ 32*r := by
      by_contra! e
      linarith [mul_le_mul_of_nonneg_right base (show 0 ≤ 1-r by linarith)]
    rw [← abs_of_pos (by positivity : 0 < 31*(2:ℝ)^b), ← abs_mul]
    apply abs_le.mpr
    constructor
    · have inv : -Real.log r ≤ r⁻¹ - 1 := by
        simpa using Real.log_le_sub_one_of_pos (inv_pos.mpr rpos)
      have low := mul_le_mul_of_nonneg_left inv rpos.le
      rw [mul_sub, mul_inv_cancel₀ rpos.ne', mul_one] at low
      change -1 ≤ 31*2^b*Real.log r
      apply le_of_mul_le_mul_left _ rpos
      linarith [mul_le_mul_of_nonneg_left low (show 0 ≤ (31:ℝ)*2^b by positivity),
        mul_le_mul_of_nonneg_left pm.1 (by norm_num : (0:ℝ) ≤ 31)]
    · change 31*2^b*Real.log r ≤ 1
      linarith [mul_le_mul_of_nonneg_left (Real.log_le_sub_one_of_pos rpos)
        (by positivity : (0:ℝ) ≤ 31*2^b)]
  rw [← sum_range_sub (fun i => Real.log (x i))]
  refine (mul_le_mul_of_nonneg_left (abs_sum_le_sum_abs _ _) (by positivity)).trans ?_
  rw [mul_sum]
  calc
    _ ≤ ∑ _i ∈ range m, (1:ℝ) := sum_le_sum fun i hi => h i (mem_range.mp hi)
    _ ≤ _ := by simpa using (show (m:ℝ) ≤ (4:ℝ)^p by exact_mod_cast size)

#print axioms recorded_depth
end D0.PaidPreparation

namespace D0.PaidPreparation
open Finset

/-- A later event on a retained successful receipt is part of the
    original effect on every input. No restriction on the output memory.
    In particular the two conditional frequencies agree whenever both
    receipts have positive mass. -/
theorem on_receipt {V E : Type*} [AddCommGroup V] [Module ℝ V]
    [NormedAddCommGroup E] [NormedSpace ℝ E]
    (L : V →ₗ[ℝ] ℝ) (K : V →ₗ[ℝ] E)
    (within : ∀ v, ‖K v‖^2 ≤ (L v)^2) (e x : V) :
    (L x)^2 * ‖K e‖^2 = (L e)^2 * ‖K x‖^2 := by
  have bound := within (L x • e - L e • x)
  have zero : L (L x • e - L e • x) = 0 := by
    simp only [map_sub, map_smul, smul_eq_mul, mul_comm, sub_self]
  rw [zero, zero_pow (by decide : 2 ≠ 0)] at bound
  have h : K (L x • e - L e • x) = 0 := by
    apply norm_eq_zero.mp
    nlinarith [norm_nonneg (K (L x • e - L e • x))]
  rw [map_sub, map_smul, map_smul, sub_eq_zero] at h
  have hh := congrArg (fun u : E => ‖u‖^2) h
  simpa only [norm_smul, Real.norm_eq_abs, mul_pow, sq_abs] using hh

/-- An operational input for a single *finite* test. Link violations
    of a named word to unequal rates after the same retained receipt.
    No claim of effectiveness for an infinite future is involved. -/
theorem receipt_test {V E W : Type*} [AddCommGroup V] [Module ℝ V]
    [NormedAddCommGroup E] [NormedSpace ℝ E]
    (bad : W → Prop) (L : W → V →ₗ[ℝ] ℝ) (K : W → V →ₗ[ℝ] E)
    (e x : W → V) (within : ∀ w v, ‖K w v‖^2 ≤ (L w v)^2)
    (distinguish : ∀ w, bad w →
      (L w (x w))^2 * ‖K w (e w)‖^2 ≠ (L w (e w))^2 * ‖K w (x w)‖^2) :
    ∀ w, ¬ bad w := by
  intro w h
  exact distinguish w h (on_receipt _ _ (within w) _ _)

#print axioms on_receipt
#print axioms receipt_test
end D0.PaidPreparation

namespace D0.PaidPreparation
open Finset

/-- a,b are square roots of two conditional report laws.
    The report may include all the public information and refusals. -/
theorem one_contrast {n : ℕ} (a b : Fin n → ℝ)
    (ha : ∀ i, 0 ≤ a i) (hb : ∀ i, 0 ≤ b i)
    (sa : ∑ i, (a i)^2 = 1) (sb : ∑ i, (b i)^2 = 1)
    (d : ℝ) (lo : 0 ≤ d)
    (test : 2*d ≤ ∑ i, |(a i)^2 - (b i)^2|) :
    (∑ i, a i * b i)^2 ≤ 1 - d^2 := by
  have cut : 2*d ≤ ∑ i, |a i - b i| * (a i + b i) := by
    refine test.trans_eq (sum_congr rfl fun i _ => ?_)
    rw [sq_sub_sq, abs_mul, abs_of_nonneg (add_nonneg (ha i) (hb i)), mul_comm]
  have pos := mul_le_mul cut cut (by positivity) ((by positivity : 0 ≤ 2*d).trans cut)
  have lm : ∑ i, |a i-b i|^2 = 2 - 2*∑ i, a i*b i := by
    simp_rw [sq_abs, sub_sq, mul_assoc (2:ℝ), sum_add_distrib, sum_sub_distrib,
      ← mul_sum, sa, sb]
    ring
  have lp : ∑ i, (a i+b i)^2 = 2 + 2*∑ i, a i*b i := by
    simp_rw [add_sq, mul_assoc (2:ℝ), sum_add_distrib, ← mul_sum, sa, sb]
    ring
  have cs := sum_mul_sq_le_sq_mul_sq univ (fun i => |a i-b i|) (fun i => a i+b i)
  rw [lm, lp] at cs
  nlinarith only [cs, pos]

/-- The two experiments may change all conditional laws after each
    reply. t records the overlap of the full transcripts. Subtrees
    with a zero incoming weight can use arbitrary completions. -/
inductive Rechecks : List ℝ → ℝ → Prop
| done : Rechecks [] 1
| step {n : ℕ} (a b t : Fin n → ℝ) {d : ℝ} {tail : List ℝ}
    (ha : ∀ i, 0 ≤ a i) (hb : ∀ i, 0 ≤ b i)
    (sa : ∑ i, (a i)^2 = 1) (sb : ∑ i, (b i)^2 = 1)
    (lo : 0 ≤ d) (test : 2*d ≤ ∑ i, |(a i)^2 - (b i)^2|)
    (next : ∀ i, Rechecks tail (t i)) :
    Rechecks (d :: tail) (∑ i, a i*b i*t i)

theorem contrast_tree {ds : List ℝ} {h : ℝ} (r : Rechecks ds h) :
    0 ≤ h ∧ h^2 ≤ (ds.map fun d => 1-d^2).prod := by
  induction r with
  | done => simp
  | @step n a b t d tail ha hb sa sb lo test _ ih =>
    let T := (tail.map fun x => 1-x^2).prod
    have pos : 0 ≤ ∑ i, a i*b i*t i :=
      sum_nonneg fun i _ => mul_nonneg (mul_nonneg (ha i) (hb i)) (ih i).1
    have i : Nonempty (Fin n) := by
      by_contra h
      haveI : IsEmpty (Fin n) := not_nonempty_iff.mp h
      simp at sa
    have tp : 0 ≤ T := (sq_nonneg (t (Classical.choice i))).trans (ih _).2
    have bound : ∑ i, a i*b i*t i ≤ (∑ i, a i*b i) * Real.sqrt T := by
      rw [sum_mul]
      refine sum_le_sum fun j _ => mul_le_mul_of_nonneg_left ?_ (mul_nonneg (ha j) (hb j))
      exact (Real.le_sqrt (ih j).1 tp).mpr (ih j).2
    refine ⟨pos, ?_⟩
    have sq := pow_le_pow_left₀ pos bound 2
    rw [mul_pow, Real.sq_sqrt tp] at sq
    exact sq.trans (mul_le_mul_of_nonneg_right (one_contrast a b ha hb sa sb d lo test) tp)

/-- Cauchy on each joint outcome and the actual matrix element for
    the public answer. The histories are not assumed independent. -/
theorem receipt_overlap {n : ℕ} (f : Fin n → ℝ)
    (p q mu r h : ℝ) (hp : 0 < p)
    (marginal : (∑ i, f i)^2 = p*q*mu)
    (joint : (∑ i, |f i|)^2 ≤ p*r*h^2) :
    q*mu ≤ r*h^2 := by
  have hle := abs_sum_le_sum_abs f univ
  have sq := pow_le_pow_left₀ (abs_nonneg _) hle 2
  rw [sq_abs, marginal] at sq
  apply le_of_mul_le_mul_left _ hp
  linarith [sq.trans joint]

#print axioms receipt_overlap

/-- Accepted fractions for the signed input are r,s. Cross-terms of
    each joint effect bound the two conditional transcript overlaps.
    The public origin may also have a refusal on this input. -/
theorem retained_budget {ds : List ℝ} {u v : ℝ}
    (a : Rechecks ds u) (b : Rechecks ds v)
    (p q mu r s : ℝ) (weights : p+q = 1)
    (hr : 0 ≤ r) (hs : 0 ≤ s)
    (first : q*mu ≤ r*u^2) (second : p*mu ≤ s*v^2) :
    mu ≤ (r+s)*(ds.map fun d => 1-d^2).prod := by
  rw [add_mul]
  calc
    mu = q*mu + p*mu := by rw [← add_mul, add_comm q, weights, one_mul]
    _ ≤ _ := add_le_add
      (first.trans (mul_le_mul_of_nonneg_left (contrast_tree a).2 hr))
      (second.trans (mul_le_mul_of_nonneg_left (contrast_tree b).2 hs))

#print axioms one_contrast
#print axioms contrast_tree
#print axioms retained_budget
end D0.PaidPreparation

namespace D0.PaidPreparation
open Finset

/-- Keep one of the two equally weighted names AB, BA by default,
    both or neither when the two signed differences are nonzero.
    The two lines, including their reference trials, have product law.
    The lists d and t encode the signed differences directly. -/
theorem continue_weight {I J : Type*} [Fintype I] [Fintype J]
    (a d : I → ℝ) (b t : J → ℝ) (c : ℝ)
    (ha : ∑ i, a i = 1) (hb : ∑ j, b j = 1) :
    (∑ i, ∑ j, a i * b j * (c*(1-d i*t j))) =
       c*(1-(∑ i, a i*d i)*(∑ j, b j*t j)) := by
  calc
    _ = c*((∑ i, a i)*(∑ j, b j)-(∑ i, a i*d i)*(∑ j, b j*t j)) := by
      simp only [sum_mul, mul_sum, ← sum_sub_distrib]
      rw [sum_comm]
      apply sum_congr rfl
      intro i _
      apply sum_congr rfl
      intro j _
      ring
    _ = _ := by rw [ha, hb, one_mul]

/-- After an irreversible stop the original label is no longer demanded.
    On the continuing part write u,v for the two right amplitudes and
    y,x for the wrong ones at the same outputs. Environmental registers
    and real and imaginary parts can be included in the index. -/
theorem continuation_loss {I : Type*} [Fintype I]
    (u v x y : I → ℝ) :
    ((∑ i, u i*y i)+(∑ i, v i*x i))^2 ≤
      ((∑ i, (u i)^2)+(∑ i, (v i)^2))*((∑ i, (x i)^2)+(∑ i, (y i)^2)) := by
  have h := sum_mul_sq_le_sq_mul_sq univ (Sum.elim u v) (Sum.elim y x)
  rw [Fintype.sum_sum_type, Fintype.sum_sum_type, Fintype.sum_sum_type] at h
  rw [add_comm (∑ i, (x i)^2)]
  exact h

/-- The two incoming vectors are r e + s Ω and -s e + r Ω.
    The tested continue effect is diagonal on the occupied names.
    Its early probability is c. All correlations after continuation
    are allowed, including a different decoder for each question. -/
theorem stopped_origin {I J : Type*} [Fintype I] [Fintype J]
    (u v x y : I → ℝ) (mu d t : J → ℝ) (c r s : ℝ)
    (mass : ∑ j, mu j = 1)
    (entries : (∑ i, u i*y i)+(∑ i, v i*x i) =
      -r*s*c + s*r*(∑ j, mu j*(c*(1-d j*t j)))) :
    (r*s*c)^2 * (∑ j, mu j*(d j*t j))^2 ≤
      ((∑ i, (u i)^2)+(∑ i, (v i)^2))*((∑ i, (x i)^2)+(∑ i, (y i)^2)) := by
  have decomp : (∑ j, mu j*(c*(1-d j*t j))) =
      c*(1-(∑ j, mu j*(d j*t j))) := by
    calc
      _ = c*((∑ j, mu j) - ∑ j, mu j*(d j*t j)) := by
        simp only [← sum_sub_distrib, mul_sum]
        refine sum_congr rfl fun j _ => ?_
        ring
      _ = _ := by rw [mass]
  have h := continuation_loss u v x y
  rw [entries, decomp] at h
  convert h using 1
  ring

/-- Agreement in the direction of the two changes suffices.
    Exact recovery on the retained trials kills every individual
    contrast, even when the price of one name is arbitrarily high. -/
theorem no_stopped_contrast {I J : Type*} [Fintype I] [Fintype J]
    (u v x y : I → ℝ) (mu d t : J → ℝ) (c r s : ℝ)
    (mass : ∑ j, mu j = 1) (hm : ∀ j, 0 < mu j)
    (hc : 0 < c) (hr : 0 < r) (hs : 0 < s)
    (entries : (∑ i, u i*y i)+(∑ i, v i*x i) =
      -r*s*c + s*r*(∑ j, mu j*(c*(1-d j*t j))))
    (agree : ∀ j, 0 ≤ d j*t j)
    (old : (∑ i, (x i)^2)+(∑ i, (y i)^2) = 0) :
    ∀ j, d j*t j = 0 := by
  have h := stopped_origin u v x y mu d t c r s mass entries
  rw [old, mul_zero] at h
  have sum0 : ∑ j, mu j*(d j*t j) = 0 := by
    by_contra ne
    exact (not_lt_of_ge h) (by positivity)
  have pos (j : J) (_ : j ∈ (univ : Finset J)) : 0 ≤ mu j*(d j*t j) :=
    mul_nonneg (hm j).le (agree j)
  intro j
  exact (mul_eq_zero.mp ((sum_eq_zero_iff_of_nonneg pos).mp sum0 j (mem_univ j))).resolve_left
    (hm j).ne'

/-- For equal response laws, a calibration contrast at one signed
    presentation gives a lower bound without resolving any other name. -/
theorem single_name_loss {I J : Type*} [Fintype I] [Fintype J]
    (u v x y : I → ℝ) (mu d : J → ℝ) (c r s : ℝ)
    (mass : ∑ j, mu j = 1) (hm : ∀ j, 0 ≤ mu j)
    (entries : (∑ i, u i*y i)+(∑ i, v i*x i) =
      -r*s*c + s*r*(∑ j, mu j*(c*(1-d j*d j)))) (j : J) :
    (r*s*c)^2 * (mu j*(d j)^2)^2 ≤
      ((∑ i, (u i)^2)+(∑ i, (v i)^2))*((∑ i, (x i)^2)+(∑ i, (y i)^2)) := by
  have h := stopped_origin u v x y mu d d c r s mass entries
  have hn (i : J) (_ : i ∈ (univ : Finset J)) : 0 ≤ mu i*(d i*d i) :=
    mul_nonneg (hm i) (mul_self_nonneg _)
  rw [sq (d j)]
  have bound := single_le_sum hn (mem_univ j)
  exact le_trans (mul_le_mul_of_nonneg_left
    (pow_le_pow_left₀ (hn j (mem_univ j)) bound 2) (sq_nonneg _)) h

#print axioms single_name_loss
#print axioms continue_weight
#print axioms continuation_loss
#print axioms stopped_origin
#print axioms no_stopped_contrast
end D0.PaidPreparation

namespace D0.PaidPreparation
open Finset

/-- The first observer receives a transcript but not the origin label.
    Work with the real parts of the two joint matrix elements at each
    transcript. Squared upper bounds come from the positive effects.
    u^2 and v^2 are the two transcript laws on the signed inputs. -/
theorem outside_overlap {I : Type*} [Fintype I]
    (a b c d f g u v : I → ℝ)
    (hf : ∀ i, (f i)^2 ≤ (a i)^2 * (b i)^2)
    (hg : ∀ i, (g i)^2 ≤ (c i)^2 * (d i)^2)
    (early : ∀ i, (a i)^2+(c i)^2 = (u i)^2)
    (late : ∀ i, (b i)^2+(d i)^2 = (v i)^2)
    (hu : ∀ i, 0 ≤ u i) (hv : ∀ i, 0 ≤ v i) :
    |(∑ i, f i)-(∑ i, g i)| ≤ ∑ i, u i*v i := by
  rw [← sum_sub_distrib]
  refine le_trans (abs_sum_le_sum_abs _ _) (sum_le_sum fun i _ => ?_)
  have h0 : |f i| ≤ |a i*b i| := by
    apply le_of_sq_le_sq _ (abs_nonneg _)
    rw [sq_abs, sq_abs, mul_pow]
    exact hf i
  have h1 : |g i| ≤ |c i*d i| := by
    apply le_of_sq_le_sq _ (abs_nonneg _)
    rw [sq_abs, sq_abs, mul_pow]
    exact hg i
  refine le_trans (abs_sub _ _) (le_trans (add_le_add h0 h1) ?_)
  rw [abs_mul, abs_mul]
  apply le_of_sq_le_sq _ (mul_nonneg (hu i) (hv i))
  rw [mul_pow, ← early i, ← late i]
  have l := sq_nonneg (|a i| * |d i| - |b i| * |c i|)
  rw [sub_sq, mul_pow, mul_pow, sq_abs, sq_abs, sq_abs, sq_abs] at l
  rw [add_sq, mul_pow, mul_pow, sq_abs, sq_abs, sq_abs, sq_abs]
  linarith

/-- The errors dx and dy bound how much an active first reader changes
    the second line on its two known inputs. All the transcript
    probabilities here are unconditional on the second line. -/
theorem outside_influence (r s w dx dy err₀ err₁ h : ℝ)
    (norm : r^2+s^2 = 1)
    (first : dx^2 ≤ err₀) (second : dy^2 ≤ err₁)
    (bound : |2*r*s*w - 2*(r*dx+s*dy)| ≤ h) :
    2*r*s*w ≤ h+2*Real.sqrt (err₀+err₁) := by
  have sq : (r*dx+s*dy)^2 ≤ err₀+err₁ := by
    calc
      _ ≤ (r^2+s^2)*(dx^2+dy^2) := by
        nlinarith [sq_nonneg (r*dy-s*dx)]
      _ ≤ _ := by rw [norm, one_mul]; exact add_le_add first second
  have le := (le_abs_self _).trans bound
  linarith [Real.le_sqrt_of_sq_le sq]

/-- Repeated checks without access to the original answer. -/
theorem outside_budget {ds : List ℝ} {h : ℝ} (a : Rechecks ds h)
    (p q mu r s w : ℝ) (hr : r^2 = p) (hs : s^2 = q) (hw : w^2 = mu)
    (bound : |2*r*s*w| ≤ h) :
    4*p*q*mu ≤ (ds.map fun d => 1-d^2).prod := by
  have m := pow_le_pow_left₀ (abs_nonneg _) bound 2
  rw [sq_abs, mul_pow, mul_pow, mul_pow, hr, hs, hw] at m
  norm_num at m
  exact le_trans m (contrast_tree a).2

#print axioms outside_overlap
#print axioms outside_influence
#print axioms outside_budget
end D0.PaidPreparation
