import D0.Foundation.ProspectiveExecution
import Mathlib.Analysis.Calculus.LocalExtr.Basic

/-! Which future changes? The words of enabled controls, the replies to
    those controls and the cost of reaching a task are different data. -/
namespace D0.PaidFutures
open D0.Foundation.VerifiabilityNecessity
open D0.Foundation.EndogenousActionQuantum

def language (D : ProspectiveDynamics) (s : D.State) : Set (List D.Action) :=
  {w | D.executable s w}

def copies {α : Type} (w : List α) : ℕ → List α
  | 0 => []
  | n+1 => w ++ copies w n

/-- If not even one continuation is lost, every finite repetition is
    legal. This does not identify the full states before and after. -/
theorem inclusion_pumps (D : ProspectiveDynamics) (s : D.State) (w : List D.Action)
    (first : D.executable s w)
    (noLoss : language D s ⊆ language D (D.run s w)) :
    ∀ n, D.executable s (copies w n) := by
  intro n
  induction n with
  | zero => trivial
  | succ n ih =>
    exact (D.executable_append s w (copies w n)).2 ⟨first, noLoss ih⟩

/-- The first forbidden repetition yields a disappearing continuation.
    No numerical balance or measurement of the command price is needed. -/
theorem finite_stop_loses_word (D : ProspectiveDynamics) (s : D.State) (w : List D.Action)
    (first : D.executable s w) (stop : ∃ n, ¬ D.executable s (copies w n)) :
    ∃ k, copies w k ∈ language D s ∧ copies w k ∉ language D (D.run s w) := by
  by_contra! h
  have every : ∀ n, D.executable s (copies w n) := by
    intro n
    induction n with
    | zero => trivial
    | succ n ih =>
      exact (D.executable_append s w (copies w n)).2 ⟨first, h n ih⟩
  obtain ⟨n,hn⟩ := stop
  exact hn (every n)

/-- The extra resource premise can be required only on this repeated
    command. No order on other commands, no optimum and no clock axiom. -/
theorem bounded_stock_loses_word (D : ProspectiveDynamics) (s : D.State) (w : List D.Action)
    (first : D.executable s w) (stock : D.State → ℕ)
    (debit : ∀ t, D.executable t w → stock (D.run t w) < stock t) :
    ∃ k, copies w k ∈ language D s ∧ copies w k ∉ language D (D.run s w) := by
  have bound : ∀ n t, D.executable t (copies w n) → n ≤ stock t := by
    intro n
    induction n with
    | zero => intros; omega
    | succ n ih =>
      intro t ht
      obtain ⟨hw,hn⟩ := (D.executable_append t w (copies w n)).1 ht
      exact Nat.succ_le_of_lt (lt_of_le_of_lt (ih _ hn) (debit t hw))
  exact finite_stop_loses_word D s w first
    ⟨stock s + 1, fun h => Nat.not_succ_le_self _ (bound _ s h)⟩

/-- An append-only countermodel. Every state is its entire record.
    The two lines and every catalogue compare it correctly. -/
def logProtocol : VerificationProtocol where
  State := List Bool
  Record := List Bool
  Line := Bool
  Catalogue := Bool
  stateDecidableEq := inferInstance
  record := id
  compare := fun _ _ x y => decide (x ≠ y)

theorem log_correct : VerificationContract logProtocol where
  state_nontrivial := ⟨[], [true], by change ([] : List Bool) ≠ [true]; decide⟩
  line_nontrivial := ⟨false, true, by change (false : Bool) ≠ true; decide⟩
  catalogue_nonempty := ⟨false⟩
  correct := by intros; rfl

def writeLog : ProspectiveDynamics where
  State := List Bool
  Action := Bool
  step := fun s a => s ++ [a]
  allowed := fun _ _ => True
  price := fun s a => (canonicalActionProtocol logProtocol).action s (s ++ [a])

theorem write_cost (s : List Bool) (a : Bool) : writeLog.price s a = 1 := by
  have h : s ≠ s ++ [a] := by
    intro he
    have := congrArg List.length he
    simp at this
  change (if s = s ++ [a] then (0 : ℝ) else 1) = 1
  simp [h]

theorem write_all (s w : List Bool) :
    writeLog.executable s w ∧ writeLog.totalPrice s w = (w.length : ℝ) ∧
    writeLog.run s w = s ++ w := by
  induction w generalizing s with
  | nil => exact ⟨trivial, by simp [ProspectiveDynamics.totalPrice],
      by simp [ProspectiveDynamics.run]⟩
  | cons a w ih =>
    obtain ⟨he,hp,hr⟩ := ih (s ++ [a])
    refine ⟨⟨trivial,he⟩,?_,?_⟩
    · change writeLog.price s a + writeLog.totalPrice (s ++ [a]) w = _
      rw [write_cost,hp]
      simp [add_comm]
    · change writeLog.run (s ++ [a]) w = _
      rw [hr]
      simp

def bestWrite : ProspectiveExecution writeLog where
  initial := []
  chosen := [true]
  goal := fun s => s = [true]
  chosen_executable := (write_all [] [true]).1
  chosen_goal := rfl
  optimal := by
    intro alt _ hgoal
    have equal : alt = [true] := by
      rw [(write_all [] alt).2.2] at hgoal
      exact hgoal
    exact le_of_eq (congrArg (writeLog.totalPrice []) equal.symm)

theorem positive_same_language :
    VerificationContract logProtocol ∧
    0 < writeLog.totalPrice bestWrite.initial bestWrite.chosen ∧
    writeLog.run bestWrite.initial bestWrite.chosen ≠ bestWrite.initial ∧
    language writeLog bestWrite.initial =
      language writeLog (writeLog.run bestWrite.initial bestWrite.chosen) := by
  refine ⟨log_correct,?_,?_,?_⟩
  · exact lt_of_lt_of_eq (by norm_num : 0 < (([true] : List Bool).length : ℝ))
      (write_all [] [true]).2.1.symm
  · change [true] ≠ ([] : List Bool)
    decide
  · ext w
    exact ⟨fun _ => (write_all _ w).1, fun _ => (write_all _ w).1⟩

/-- With the separate optimality premise, the same suffix at its exact
    price is newly affordable for the fixed goal. This is a statement
    about valued goal completions, not about the bare set of enabled words. -/
def succeeds (D : ProspectiveDynamics) (goal : D.State → Prop) (s : D.State)
    (w : List D.Action) (limit : ℝ) : Prop :=
  D.executable s w ∧ goal (D.run s w) ∧ D.totalPrice s w ≤ limit

theorem new_goal_continuation {D : ProspectiveDynamics} (E : ProspectiveExecution D)
    (start paid tail : List D.Action)
    (h : E.chosen = start ++ (paid ++ tail))
    (charge : 0 < D.totalPrice (D.run E.initial start) paid) :
    let s := D.run E.initial start
    let t := D.run s paid
    let b := D.totalPrice t tail
    succeeds D E.goal t tail b ∧ ¬ succeeds D E.goal s tail b := by
  dsimp only
  have all := E.chosen_executable
  rw [h,D.executable_append,D.executable_append] at all
  have goal := E.chosen_goal
  rw [h,D.run_append,D.run_append] at goal
  refine ⟨⟨all.2.2,goal,le_rfl⟩,?_⟩
  rintro ⟨he,hg,hp⟩
  have hopt := E.optimal_suffix start (paid ++ tail) tail h all.1 he hg
  rw [D.totalPrice_append] at hopt
  exact (not_lt_of_ge (hopt.trans hp)) (lt_add_of_pos_left _ charge)

/-- Finite stock is not enough if a repeated order can be an identity.
    This machine can set a single retained bit. Further attempts are legal,
    leave the bit set and consume nothing. -/
def latchProtocol : VerificationProtocol where
  State := Bool
  Record := Bool
  Line := Bool
  Catalogue := Bool
  stateDecidableEq := inferInstance
  record := id
  compare := fun _ _ x y => decide (x ≠ y)

theorem latch_correct : VerificationContract latchProtocol where
  state_nontrivial := ⟨false, true, by change (false : Bool) ≠ true; decide⟩
  line_nontrivial := ⟨false, true, by change (false : Bool) ≠ true; decide⟩
  catalogue_nonempty := ⟨false⟩
  correct := by intros; rfl

def latch : ProspectiveDynamics where
  State := Bool
  Action := Unit
  step := fun _ _ => true
  allowed := fun _ _ => True
  price := fun s _ => (canonicalActionProtocol latchProtocol).action s true

def remaining (s : Bool) : ℝ := if s then 0 else 1

theorem latch_spends (s : Bool) (a : Unit) :
    remaining s = latch.price s a + remaining (latch.step s a) := by
  cases s
  · change (1 : ℝ) = 1 + 0
    norm_num
  · change (0 : ℝ) = 0 + 0
    norm_num

theorem latch_all (w : List Unit) (s : Bool) : latch.executable s w := by
  induction w generalizing s with
  | nil => trivial
  | cons _ _ ih => exact ⟨trivial, ih _⟩

theorem depleted_same_language :
    VerificationContract latchProtocol ∧ latch.price false () = 1 ∧
    remaining (latch.step false ()) = 0 ∧
    language latch false = language latch (latch.step false ()) := by
  refine ⟨latch_correct, rfl, rfl, ?_⟩
  ext w
  exact ⟨fun _ => latch_all w _, fun _ => latch_all w _⟩

/-- Comparing stays SSS with flips FSF around a work permutation.
    A rise of 2 in the exponent sum with unchanged endpoint and interior
    information sums gives one extra integer unit of gross price. -/
theorem triple_unit (c d k ends middle : ℤ)
    (h : 2*c = k + ends + 2*middle) (h' : 2*d = k+2 + ends + 2*middle) :
    d = c+1 := by omega

/-- One budget B. For each of consecutive deadlines there are k and k+1
    completed substitutions such that both prefixes reach the last
    command. Compare its enablement, without choosing its random output. -/
theorem common_budget_identifies (B B' : ℤ) (a L : ℕ)
    (base shift : ℕ → ℤ) (room : ℕ)
    (slack : ∀ n, a ≤ n → n ≤ a+L → 0 ≤ B-base n ∧ B-base n < (room : ℤ))
    (same : ∀ n, a ≤ n → n ≤ a+L → ∀ k : ℤ, 0 ≤ k → k ≤ (room : ℤ) →
        base n + k ≤ B+1 →
        (base n + k ≤ B ↔ base n + k + shift n ≤ B')) :
    (∀ n, a ≤ n → n ≤ a+L → shift n = B'-B) ∧
    (∀ n, a ≤ n → n < a+L → shift (n+1) - shift n = 0) := by
  have atTime : ∀ n, a ≤ n → n ≤ a+L → shift n = B'-B := by
    intro n ha hb
    obtain ⟨hl,hu⟩ := slack n ha hb
    have low := same n ha hb (B-base n) hl (by omega) (by omega)
    have high := same n ha hb (B-base n+1) (by omega) (by omega) (by omega)
    omega
  refine ⟨atTime, ?_⟩
  intro n ha hn
  rw [atTime (n+1) (by omega) hn, atTime n ha hn.le, sub_self]

/-- Analytic part of the binding-deadline argument. A positive probability
    at the centre and continuity imply local feasibility for a two-sided
    perturbation. The required capacity minus the budget touches zero. -/
theorem positive_at_boundary {prob gap : ℝ → ℝ} {slope : ℝ}
    (positive : 0 < prob 0) (regular : ContinuousAt prob 0)
    (funded : ∀ x, 0 < prob x → gap x ≤ 0) (binding : gap 0 = 0)
    (der : HasDerivAt gap slope 0) : slope = 0 := by
  have high : IsLocalMax gap 0 := by
    filter_upwards [regular.eventually (lt_mem_nhds positive)] with x hx
    exact (funded x hx).trans (le_of_eq binding.symm)
  exact high.hasDerivAt_eq_zero der

/-- A closed finite transfer with both unit sums cannot strictly lower
    a single potential anywhere while never increasing it. -/
theorem balanced_no_loss {ι : Type} [Fintype ι] (P : ι → ι → ℝ)
    (nonneg : ∀ i j, 0 ≤ P i j) (row : ∀ i, ∑ j, P i j = 1)
    (col : ∀ j, ∑ i, P i j = 1)
    (b : ι → ℝ) (mono : ∀ i j, 0 < P i j → b j ≤ b i)
    (i j : ι) (edge : 0 < P i j) : b i = b j := by
  let d := fun x y => P x y * (b x - b y)
  have nn : ∀ x y, 0 ≤ d x y := by
    intro x y
    rcases (nonneg x y).eq_or_lt with h | h
    · simp [d, ← h]
    · exact mul_nonneg h.le (sub_nonneg.mpr (mono x y h))
  have total : ∑ x, ∑ y, d x y = 0 := by
    simp only [d, mul_sub, Finset.sum_sub_distrib]
    apply sub_eq_zero.mpr
    conv => rhs; rw [Finset.sum_comm]
    simp only [← Finset.sum_mul, row, col, one_mul]
  have zero := (Finset.sum_eq_zero_iff_of_nonneg
    (fun x _ => Finset.sum_nonneg (fun y _ => nn x y))).mp total i (Finset.mem_univ i)
  have e := (Finset.sum_eq_zero_iff_of_nonneg
    (fun y _ => nn i y)).mp zero j (Finset.mem_univ j)
  exact sub_eq_zero.mp ((mul_eq_zero.mp e).resolve_left edge.ne')

/-- Apply the previous identity to the membership of each individual word.
    The state-indexed sets may be infinite. Incomparable sets are allowed
    outside the monotonicity hypothesis. -/
theorem nested_sets_constant {ι α : Type} [Fintype ι] (P : ι → ι → ℝ)
    (nonneg : ∀ i j, 0 ≤ P i j) (row : ∀ i, ∑ j, P i j = 1)
    (col : ∀ j, ∑ i, P i j = 1)
    (words : ι → Set α) (mono : ∀ i j, 0 < P i j → words j ⊆ words i)
    (i j : ι) (edge : 0 < P i j) : words i = words j := by
  classical
  refine Set.Subset.antisymm ?_ (mono i j edge)
  intro w hw
  let b := fun x => if w ∈ words x then (1 : ℝ) else 0
  have hm : ∀ x y, 0 < P x y → b y ≤ b x := by
    intro x y h
    by_cases hy : w ∈ words y
    · simp [b, hy, mono x y h hy]
    · by_cases hx : w ∈ words x <;> simp [b, hx, hy]
  have eq := balanced_no_loss P nonneg row col b hm i j edge
  by_contra no
  simp [b, hw, no] at eq

/-- At an integer threshold, a change of the cumulative price cannot
    hide between two jumps of a fixed stopping-time law. -/
theorem survival_resolves_threshold (F : ℤ → ℝ) (mon : Monotone F) (B b : ℤ)
    (eps : ℝ) (left : eps ≤ F B - F (B-1)) (right : eps ≤ F (B+1) - F B)
    (close : |F b - F B| < eps) : b = B := by
  obtain ⟨lo,hi⟩ := abs_lt.mp close
  rcases lt_trichotomy b B with h | h | h
  · have bound := mon (show b ≤ B-1 by omega)
    linarith
  · exact h
  · have bound := mon (show B+1 ≤ b by omega)
    linarith

/-- The two increments imply a zero common stage shift. The two global
    budgets are allowed to be unknown. -/
theorem two_deadlines (old fresh r s : ℤ) (F G : ℤ → ℝ)
    (f : Monotone F) (g : Monotone G) (eps : ℝ)
    (l : eps ≤ F old - F (old-1)) (u : eps ≤ F (old+1) - F old)
    (l' : eps ≤ G old - G (old-1)) (u' : eps ≤ G (old+1) - G old)
    (d : |F (fresh-r) - F old| < eps) (d' : |G (fresh-s) - G old| < eps) :
    s-r = 0 := by
  have a := survival_resolves_threshold F f old (fresh-r) eps l u d
  have b := survival_resolves_threshold G g old (fresh-s) eps l' u' d'
  omega

#print axioms inclusion_pumps
#print axioms finite_stop_loses_word
#print axioms bounded_stock_loses_word
#print axioms log_correct
#print axioms write_cost
#print axioms write_all
#print axioms positive_same_language
#print axioms new_goal_continuation
#print axioms latch_correct
#print axioms latch_spends
#print axioms latch_all
#print axioms depleted_same_language
#print axioms triple_unit
#print axioms common_budget_identifies
#print axioms positive_at_boundary
#print axioms balanced_no_loss
#print axioms nested_sets_constant
#print axioms survival_resolves_threshold
#print axioms two_deadlines
end D0.PaidFutures
