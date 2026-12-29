import D0.Condensed.RecordArchive
import D0.CondensedAnchor.DetectorSupportGoldenWeight
import Mathlib.Data.Nat.Fib.Basic

/-!
# Finite cuts of the raw tape

A costs one coded symbol, B costs two. A final B may straddle the budget.
The cut is a list of *raw* letters. Its lexicographic order has A before B.
-/

namespace D0.Condensed.Records

open D0.CondensedAnchor Function

def put (a : Bool) (s : History) : History
  | 0 => a
  | n+1 => s n

@[simp] theorem put_zero (a : Bool) (s : History) : put a s 0 = a := rfl
@[simp] theorem drop_put (a : Bool) (s : History) : drop (put a s) = s := rfl
@[simp] theorem put_drop (s : History) : put (s 0) (drop s) = s := by
  funext n
  cases n <;> rfl

def prepend : List Bool → History → History
  | [], s => s
  | a :: u, s => put a (prepend u s)

def cost (a : Bool) : ℕ := if a then 1 else 2

@[simp] theorem weight_cons (a : Bool) (u : List Bool) :
    weightExp (a :: u) = cost a + weightExp u := rfl

theorem cost_bounds (a : Bool) : 1 ≤ cost a ∧ cost a ≤ 2 := by
  cases a <;> decide

theorem smaller (n : ℕ) (a : Bool) : n + 1 - cost a < n + 1 := by
  have := cost_bounds a
  omega

def cut : ℕ → History → List Bool
  | 0, _ => []
  | n+1, s => s 0 :: cut (n + 1 - cost (s 0)) (drop s)
termination_by h _ => h
decreasing_by apply smaller

@[simp] theorem cut_zero (s : History) : cut 0 s = [] := by rw [cut]
theorem cut_succ (n : ℕ) (s : History) :
    cut (n + 1) s = s 0 :: cut (n + 1 - cost (s 0)) (drop s) := by rw [cut]

theorem cut_put (n : ℕ) (a : Bool) (s : History) :
    cut (n + 1) (put a s) = a :: cut (n + 1 - cost a) s := by
  rw [cut_succ, put_zero, drop_put]

theorem cut_weight (h : ℕ) (s : History) :
    h ≤ weightExp (cut h s) ∧ weightExp (cut h s) ≤ h + 1 := by
  induction h using Nat.strong_induction_on generalizing s with
  | h h ih =>
    cases h with
    | zero => simp [weightExp]
    | succ n =>
      have := ih _ (smaller n (s 0)) (drop s)
      have hc := cost_bounds (s 0)
      rw [cut_succ, weight_cons]
      by_cases hn : cost (s 0) ≤ n+1
      · omega
      · rw [show n+1-cost (s 0) = 0 by omega, cut_zero, weightExp]
        omega

/-- At every proper stopping point the code has not yet reached the budget. -/
theorem cut_minimal (h : ℕ) (s : History) (j : ℕ) (hj : j < (cut h s).length) :
    weightExp ((cut h s).take j) < h := by
  induction h using Nat.strong_induction_on generalizing s j with
  | h h ih =>
    cases h with
    | zero => simp at hj
    | succ n =>
      rw [cut_succ] at hj ⊢
      cases j with
      | zero => simp [weightExp]
      | succ j =>
        have h' := ih _ (smaller n (s 0)) (drop s) j (by simpa using hj)
        rw [List.take_succ_cons, weight_cons]
        omega

theorem cut_prefix (h : ℕ) (s : History) : ∃ t, s = prepend (cut h s) t := by
  induction h using Nat.strong_induction_on generalizing s with
  | h h ih =>
    cases h with
    | zero => exact ⟨s, by simp [prepend]⟩
    | succ n =>
      obtain ⟨t, ht⟩ := ih _ (smaller n (s 0)) (drop s)
      refine ⟨t, ?_⟩
      rw [cut_succ, prepend, ← ht, put_drop]

theorem cut_prepend (h : ℕ) (s t : History) :
    cut h (prepend (cut h s) t) = cut h s := by
  induction h using Nat.strong_induction_on generalizing s with
  | h h ih =>
    cases h with
    | zero => simp
    | succ n =>
      rw [cut_succ n s, prepend, cut_put, ih _ (smaller n (s 0))]

theorem cut_of_agree (h : ℕ) {s t : History} (e : Agree h s t) : cut h s = cut h t := by
  induction h using Nat.strong_induction_on generalizing s t with
  | h h ih =>
    cases h with
    | zero => simp
    | succ n =>
      rw [cut_succ, cut_succ n t, e 0 (by omega)]
      congr 1
      apply ih _ (smaller n (t 0))
      intro j hj
      have := smaller n (t 0)
      exact e (j + 1) (by omega)

theorem cut_local (h : ℕ) : IsLocallyConstant (cut h) :=
  local_of_prefix h fun _ _ => cut_of_agree h

theorem cut_at_stage (h : ℕ) : ReadsAt (stage h) (cut h ∘ beta) :=
  read_of_prefix h fun _ _ => cut_of_agree h

/-- A leaf at exact cost splits, a leaf with a pending zero stays intact. -/
theorem cut_refine (h : ℕ) (s : History) :
    cut (h+1) s = if weightExp (cut h s) = h
      then cut h s ++ [s (cut h s).length] else cut h s := by
  induction h using Nat.strong_induction_on generalizing s with
  | h h ih =>
    cases h with
    | zero =>
      have hz : 1 - cost (s 0) = 0 := by have := cost_bounds (s 0); omega
      simp [cut_succ, weightExp, hz]
    | succ n =>
      rw [cut_succ (n+1), cut_succ n, weight_cons, List.length_cons, List.cons_append]
      by_cases he : cost (s 0) ≤ n+1
      · rw [show n+1+1-cost (s 0) = n+1-cost (s 0)+1 by omega,
            ih _ (smaller n (s 0)) (drop s)]
        simp only [drop]
        split <;> split <;> first | rfl | omega
      · have hc := cost_bounds (s 0)
        rw [show n+1+1-cost (s 0) = 0 by omega, show n+1-cost (s 0) = 0 by omega,
            cut_zero, if_neg (by omega)]

theorem coarsen {h H : ℕ} (le : h ≤ H) {s t : History} (e : cut H s = cut H t) :
    cut h s = cut h t := by
  induction H using Nat.strong_induction_on generalizing h s t with
  | h H ih =>
    cases h with
    | zero => simp
    | succ k =>
      cases H with
      | zero => omega
      | succ n =>
        rw [cut_succ, cut_succ n t, List.cons.injEq] at e
        obtain ⟨ha, eu⟩ := e
        rw [ha] at eu
        rw [cut_succ, cut_succ k t, ha]
        exact congrArg (List.cons _) (ih _ (smaller n (t 0)) (Nat.sub_le_sub_right le _) eu)

/-- Two units always buy at least one raw letter. -/
theorem agree_of_cut (n h : ℕ) (hn : 2 * n ≤ h) {s t : History}
    (e : cut h s = cut h t) : Agree n s t := by
  induction n generalizing h s t with
  | zero => intro j hj; omega
  | succ n ih =>
    cases h with
    | zero => omega
    | succ k =>
      rw [cut_succ, cut_succ k t, List.cons.injEq] at e
      obtain ⟨ha, eu⟩ := e
      rw [ha] at eu
      have hc := cost_bounds (t 0)
      intro j hj
      cases j with
      | zero => exact ha
      | succ j => exact ih _ (by omega : 2*n ≤ k+1-cost (t 0)) eu j (by omega)

/-- The number of admissible cuts. -/
def count (h : ℕ) := Nat.fib (h + 2)

@[simp] theorem count_zero : count 0 = 1 := by decide

theorem count_succ (n : ℕ) : count (n + 1) = count n + count (n - 1) := by
  cases n with
  | zero => decide
  | succ n =>
    unfold count
    rw [Nat.succ_sub_one, Nat.fib_add_two (n := n + 2)]
    exact Nat.add_comm _ _

/-- Zero-based lexicographic index. A goes first. A B skips the entire
A-subtree including those cuts whose final code symbol is pending. -/
def rank (h : ℕ) : List Bool → ℕ
  | [] => 0
  | a :: u => (if a then 0 else count (h-1)) + rank (h-cost a) u

def index (h : ℕ) (s : History) := rank h (cut h s)

theorem index_succ (n : ℕ) (s : History) :
    index (n + 1) s = (if s 0 then 0 else count n) +
      index (n + 1 - cost (s 0)) (drop s) := by
  simp only [index, cut_succ, rank, Nat.add_sub_cancel]

@[simp] theorem index_A (n : ℕ) (s : History) :
    index (n + 1) (put true s) = index n s := by
  rw [index_succ]; simp [cost]

@[simp] theorem index_B (n : ℕ) (s : History) :
    index (n + 1) (put false s) = count n + index (n-1) s := by
  rw [index_succ]; simp [cost, show n + 1 - 2 = n - 1 by omega]

theorem index_lt (h : ℕ) (s : History) : index h s < count h := by
  induction h using Nat.strong_induction_on generalizing s with
  | h h ih =>
    cases h with
    | zero => simp [index, rank]
    | succ n =>
      have ha := ih n (by omega) (drop s)
      have hb := ih (n-1) (by omega) (drop s)
      rw [index_succ, count_succ]
      cases s 0 <;> simp [cost, show n + 1 - 2 = n - 1 by omega] <;> omega

theorem index_onto (h i : ℕ) (hi : i < count h) : ∃ s, index h s = i := by
  induction h using Nat.strong_induction_on generalizing i with
  | h h ih =>
    cases h with
    | zero =>
      rw [count_zero] at hi
      exact ⟨fun _ => true, by simp [index, rank]; omega⟩
    | succ n =>
      rw [count_succ] at hi
      by_cases ha : i < count n
      · obtain ⟨s, hs⟩ := ih n (by omega) i ha
        exact ⟨put true s, (index_A n s).trans hs⟩
      · obtain ⟨s, hs⟩ := ih (n-1) (by omega) (i-count n) (by omega)
        exact ⟨put false s, by rw [index_B, hs]; omega⟩

theorem index_eq_iff (h : ℕ) (s t : History) :
    index h s = index h t ↔ cut h s = cut h t := by
  refine ⟨?_, congrArg (rank h)⟩
  induction h using Nat.strong_induction_on generalizing s t with
  | h h ih =>
    cases h with
    | zero => simp
    | succ n =>
      intro e
      rw [index_succ, index_succ n t] at e
      have ha : s 0 = t 0 := by
        have hs := index_lt n (drop s)
        have ht := index_lt n (drop t)
        by_contra hn
        cases es : s 0 <;> cases et : t 0 <;>
          simp [es, et, cost] at e hn <;> omega
      rw [ha, Nat.add_left_cancel_iff] at e
      rw [cut_succ, cut_succ n t, ha, ih _ (smaller n (t 0)) _ _ e]

/-- The range of the actual cut is equivalent to the Fibonacci register. -/
noncomputable def cutEquiv (h : ℕ) : Set.range (cut h) ≃ Fin (count h) := by
  let f : Set.range (cut h) → Fin (count h) := fun u => ⟨rank h u.val, by
    obtain ⟨s, hs⟩ := u.property
    rw [← hs]
    exact index_lt h s⟩
  apply Equiv.ofBijective f
  constructor
  · rintro ⟨_, s, rfl⟩ ⟨_, t, rfl⟩ e
    exact Subtype.ext ((index_eq_iff h s t).mp (congrArg Fin.val e))
  · intro i
    obtain ⟨s, hs⟩ := index_onto h i i.isLt
    exact ⟨⟨_, s, rfl⟩, Fin.ext hs⟩

/-- The least significant bit of the rank. -/
def label (h : ℕ) (s : History) : Bool := decide (index h s % 2 = 1)

theorem label_local (h : ℕ) : IsLocallyConstant (label h) :=
  (cut_local h).comp (fun u => decide (rank h u % 2 = 1))

theorem label_eq (h : ℕ) {s t : History} (e : cut h s = cut h t) :
    label h s = label h t := by rw [label, label, (index_eq_iff h s t).mpr e]

theorem parity_gap (h : ℕ) {s t : History} (e : label h s = label h t)
    (lt : index h s < index h t) : index h s + 2 ≤ index h t := by
  simp only [label, decide_eq_decide] at e
  omega

end D0.Condensed.Records
