import Mathlib.Algebra.BigOperators.Ring.Finset
import Mathlib.Tactic.NoncommRing
import Mathlib.Tactic.Abel
import Mathlib.Algebra.Field.Basic

/- A and B are the observed overlap and the reverse marked call.
   No spectral diagonalisation or commutation of different ports. -/
namespace D0FirstBreak

variable {R : Type*} [Ring R]

def wait (A B : R) : R := 1 - B * A
def exitEffect (A B : R) (n : ℕ) : R := (B * A) * wait A B ^ n
def openEnd (A B : R) (n : ℕ) : R := A * wait A B ^ n

theorem move_step (A B : R) : wait B A * A = A * wait A B := by
  unfold wait
  noncomm_ring

theorem move_steps (A B : R) (n : ℕ) :
    wait B A ^ n * A = A * wait A B ^ n := by
  induction n with
  | zero => simp
  | succ n ih =>
    rw [pow_succ, mul_assoc, move_step, ← mul_assoc, ih, mul_assoc, ← pow_succ]

theorem meeting_even (A B : R) (n : ℕ) :
    wait B A ^ n * A * wait A B ^ n = openEnd A B (n+n) := by
  rw [move_steps, mul_assoc, ← pow_add]
  rfl

theorem meeting_odd (A B : R) (n : ℕ) :
    -(wait B A ^ n * (-(wait B A * A)) * wait A B ^ n) =
    openEnd A B (n+n+1) := by
  rw [mul_neg, neg_mul, neg_neg, ← mul_assoc, ← pow_succ, move_steps,
      mul_assoc, ← pow_add, Nat.succ_add]
  rfl

theorem open_check (A B : R) (n : ℕ) :
    B * openEnd A B n = exitEffect A B n := by
  unfold openEnd exitEffect
  rw [← mul_assoc]

theorem stop_balance (A B : R) (n : ℕ) :
    exitEffect A B n + wait A B ^ (n+1) = wait A B ^ n := by
  rw [pow_succ']
  unfold exitEffect wait
  rw [sub_mul, one_mul, add_sub_cancel]

theorem all_stops (A B : R) (N : ℕ) :
    ∑ k ∈ Finset.range N, exitEffect A B k = 1 - wait A B ^ N := by
  induction N with
  | zero => simp
  | succ n ih =>
    rw [Finset.sum_range_succ, ih, ← stop_balance A B n]
    abel

theorem forced (A B Z : R) (hB : Function.Injective (fun x : R => B*x))
    (n : ℕ) (eq : B*Z = exitEffect A B n) : Z = openEnd A B n :=
  hB (eq.trans (open_check A B n).symm)

theorem closed_account {ι : Type*} (s : Finset ι) (Z K : ι → R)
    (B L : R) (check : ∀ i ∈ s, B * Z i = K i)
    (complete : ∑ i ∈ s, K i = 1 - L) :
    B * ∑ i ∈ s, Z i = 1 - L := by
  rw [Finset.mul_sum, Finset.sum_congr rfl check, complete]

theorem closed_right {ι : Type*} (s : Finset ι) (Z K : ι → R)
    (A L : R) (check : ∀ i ∈ s, Z i * A = K i)
    (complete : ∑ i ∈ s, K i = 1 - L) :
    (∑ i ∈ s, Z i) * A = 1 - L := by
  rw [Finset.sum_mul, Finset.sum_congr rfl check, complete]

theorem two_endpoints {ι κ : Type*} (s : Finset ι) (t : Finset κ)
    (X : ι → R) (Y : κ → R) (A B L M H : R)
    (lc : (∑ i ∈ s, X i) * A = 1 - L)
    (rc : B * ∑ j ∈ t, Y j = 1 - M) :
    ∑ i ∈ s, ∑ j ∈ t, X i * (A * H * B) * Y j = (1 - L) * H * (1 - M) := by
  rw [← lc, ← rc]
  simp only [← Finset.mul_sum, ← Finset.sum_mul, mul_assoc]

theorem stopped_sum (A B : R) (N : ℕ) :
    B * ∑ k ∈ Finset.range N, openEnd A B k = 1 - wait A B ^ N :=
  closed_account _ _ (exitEffect A B) B _ (fun k _ => open_check A B k) (all_stops A B N)

theorem right_sum (A B : R) (N : ℕ) :
    (∑ k ∈ Finset.range N, wait A B ^ k * B) * A = 1 - wait A B ^ N := by
  refine closed_right _ _ (exitEffect A B) A _ ?_ (all_stops A B N)
  intro k _
  rw [move_steps B A, mul_assoc, move_steps A B, ← mul_assoc]
  rfl

theorem two_clocks (A B C D H : R) (m n : ℕ) :
    ∑ i ∈ Finset.range m, ∑ j ∈ Finset.range n,
        (wait A B ^ i * B) * (A * H * D) * openEnd C D j =
    (1 - wait A B ^ m) * H * (1 - wait C D ^ n) :=
  two_endpoints _ _ _ _ _ _ _ _ _ (right_sum A B m) (stopped_sum C D n)


/-- One old name and the full reference. The extra line has no
    interaction with the first one after the reference preparation. -/
theorem old_reference {K ι : Type*} [Field K] [DecidableEq ι]
    (coeff : ι → K) (faithful : ∀ i, coeff i ≠ 0)
    (T : ι → ι → K) (b : K)
    (same : ∀ i j, coeff i * T i j = b * (if i = j then coeff i else 0)) :
    ∀ i j, T i j = if i = j then b else 0 := by
  intro i j
  apply mul_left_cancel₀ (faithful i)
  rw [same]
  split
  · exact mul_comm _ _
  · simp

theorem same_question (B X L b : R) (checked : B * X + b * L = b) :
    B * X = b * (1 - L) := by
  rw [mul_sub, mul_one]
  exact eq_sub_of_add_eq checked

theorem same_reader (B Z L : R) (inj : Function.Injective (fun x : R => B * x))
    (Y : R) (new : B * Z + L = 1) (old : B * Y + L = 1) : Z = Y :=
  inj (add_right_cancel (new.trans old.symm))

theorem tail_replaces_all_leaves (A B : R) (N : ℕ) :
    B * (∑ k ∈ Finset.range N, openEnd A B k) + wait A B ^ N = 1 := by
  rw [stopped_sum, sub_add_cancel]

end D0FirstBreak
