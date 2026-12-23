import Std

/-!
Independent consistency check on the paid return in PR 474.

The mathematical application uses entire state columns, not measured paths.
At entry C choose i ∈ {0,1}. The first splitter gives head i. After the
next step the two arms occupy the stage pair 0 i. Stage pair L i is just
before the final G*. No intermediate stage occupies C. The last G* returns
the actual column C i. These are the one-step block relations to verify on
the physical matrices. They do not assume the time comparison below.

This file deliberately separates comparing the two terminal answers from
asking both clocks for an answer at the earlier time. It does not assume
that a given experiment requires the latter.
-/
namespace Receipt474

def evolve {S : Type} (U : S → S) (x : S) : Nat → S
  | 0 => x
  | n+1 => U (evolve U x n)

theorem evolve_add {S : Type} (U : S → S) (x : S) (m n : Nat) :
    evolve U x (m+n) = evolve U (evolve U x m) n := by
  induction n with
  | zero => rfl
  | succ n ih => exact congrArg U ih

structure Receipt where
  S : Type
  U : S → S
  L : Nat
  C : Bool → S
  head : Bool → S
  pair : Nat → Bool → S
  readC : S → Option Bool
  split : ∀ i, U (C i) = head i
  birth : ∀ i, U (head i) = pair 0 i
  step : ∀ j i, j < L → U (pair j i) = pair (j+1) i
  close : ∀ i, U (pair L i) = C i
  onC : ∀ i, readC (C i) = some i
  offHead : ∀ i, readC (head i) = none
  offPair : ∀ j i, j ≤ L → readC (pair j i) = none

namespace Receipt

def due (a : Receipt) := a.L + 3
def atTick (a : Receipt) (i : Bool) (n : Nat) := a.readC (evolve a.U (a.C i) n)

theorem on_pair (a : Receipt) (i : Bool) (j : Nat) (h : j ≤ a.L) :
    evolve a.U (a.C i) (2+j) = a.pair j i := by
  induction j with
  | zero => simp [evolve, a.split, a.birth]
  | succ j ih =>
    rw [Nat.add_succ, evolve, ih (by omega), a.step j i h]

theorem return_column (a : Receipt) (i : Bool) :
    evolve a.U (a.C i) a.due = a.C i := by
  rw [show a.due = 2+a.L+1 by unfold due; omega, evolve, a.on_pair i a.L (Nat.le_refl _), a.close]

theorem before_return (a : Receipt) (i : Bool) {n : Nat} (hn : 0 < n) (h : n < a.due) :
    a.atTick i n = none := by
  unfold atTick
  unfold due at h
  by_cases short : n = 1
  · rw [short, evolve, evolve, a.split, a.offHead]
  · have bound : n-2 ≤ a.L := by omega
    exact (show a.readC (evolve a.U (a.C i) n) = a.readC (a.pair (n-2) i) from
      congrArg a.readC (by
        have eq := a.on_pair i (n-2) bound
        rw [show 2+(n-2) = n by omega] at eq
        exact eq)).trans (a.offPair (n-2) i bound)

theorem terminal (a : Receipt) (i : Bool) : a.atTick i a.due = some i := by
  rw [atTick, a.return_column, a.onC]

theorem compare_endpoints (a b : Receipt) (i : Bool) :
    a.atTick i a.due = b.atTick i b.due := by
  rw [a.terminal, b.terminal]

theorem fixed_deadline (a b : Receipt) (longer : a.L < b.L) (i : Bool) :
    a.atTick i a.due = some i ∧ b.atTick i a.due = none := by
  exact ⟨a.terminal i, b.before_return i (by unfold due; omega) (by unfold due; omega)⟩

theorem no_preservation (a b : Receipt) (longer : a.L < b.L) :
    ¬ (∀ i n, n ≤ a.due → a.atTick i n = b.atTick i n) := by
  intro H
  have eq := H true a.due (Nat.le_refl _)
  obtain ⟨old, later⟩ := a.fixed_deadline b longer true
  rw [old, later] at eq
  contradiction

/-- An extra exact return of the entire state cannot silently precede a
different continuation under the same autonomous step. -/
theorem repeat_after_exact_return {S : Type} (U : S → S) (x : S) (t : Nat)
    (h : evolve U x t = x) (n : Nat) :
    evolve U x (t+n) = evolve U x n := by
  rw [evolve_add, h]

end Receipt

#print axioms Receipt.fixed_deadline
#print axioms Receipt.compare_endpoints
#print axioms Receipt.no_preservation
#print axioms Receipt.repeat_after_exact_return
end Receipt474
