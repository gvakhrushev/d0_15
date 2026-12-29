import D0.Foundation.EndogenousActionQuantum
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
