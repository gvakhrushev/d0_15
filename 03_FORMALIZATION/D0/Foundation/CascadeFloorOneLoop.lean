import Mathlib.Tactic

/-!
# D0-CASCADE-FLOOR-ONE-LOOP-001 — value, count and order

Book 01 §01.6.1c compares specified state updates from a common start.
The first counts writes. The second also counts the operations.
Book 03 §03.23.2 distinguishes arbitrary coding of a value and a mode
from an additive embedding of two independent winding counters.
-/

namespace D0.Foundation

inductive Op where
  | write : Op
  | read : Op
  deriving DecidableEq, Repr

/-- Reading leaves this counter unchanged. -/
def stepOne : Op → ℤ → ℤ
  | Op.write, k => k + 1
  | Op.read, k => k

def runOne : List Op → ℤ → ℤ
  | [], k => k
  | o :: rest, k => runOne rest (stepOne o k)

/-- The second counter advances with every operation. -/
def stepTwo : Op → ℤ × ℤ → ℤ × ℤ
  | Op.write, (k, n) => (k + 1, n + 1)
  | Op.read, (k, n) => (k, n + 1)

def runTwo : List Op → ℤ × ℤ → ℤ × ℤ
  | [], s => s
  | o :: rest, s => runTwo rest (stepTwo o s)

def h₁ : List Op := [Op.read]
def h₂ : List Op := [Op.read, Op.read]

theorem histories_differ : h₁ ≠ h₂ := by decide

/-- Exact information retained at a fixed start. -/
theorem runOne_writes (h : List Op) (k : ℤ) :
    runOne h k = k + (h.count Op.write : ℤ) := by
  induction h generalizing k with
  | nil => simp [runOne]
  | cons o h ih =>
    cases o <;> simp [runOne, stepOne, ih]
    omega

theorem runTwo_counts (h : List Op) (k n : ℤ) :
    runTwo h (k, n) = (runOne h k, n + (h.length : ℤ)) := by
  induction h generalizing k n with
  | nil => simp [runOne, runTwo]
  | cons o h ih =>
    cases o <;> simp [runOne, runTwo, stepOne, stepTwo, ih] <;> omega

theorem runTwo_eq_iff (h g : List Op) (s : ℤ × ℤ) :
    runTwo h s = runTwo g s ↔ h.count Op.write = g.count Op.write ∧ h.length = g.length := by
  rcases s with ⟨k, n⟩
  simp [runTwo_counts, runOne_writes]

/-- Swapping a read and a write anywhere leaves both counters unchanged. -/
theorem runTwo_order_collision (u v : List Op) (s : ℤ × ℤ) :
    runTwo (u ++ Op.read :: Op.write :: v) s =
      runTwo (u ++ Op.write :: Op.read :: v) s := by
  rw [runTwo_eq_iff]
  simp

theorem one_loop_insufficient : ∀ k : ℤ, runOne h₁ k = runOne h₂ k := by
  intro k
  simp [runOne, h₁, h₂, stepOne]

theorem one_loop_forgets_all_reads (m n : ℕ) (k : ℤ) :
    runOne (List.replicate m Op.read) k = runOne (List.replicate n Op.read) k := by
  simp [runOne_writes, List.count_replicate]

theorem two_loops_control : runTwo h₁ (0, 0) ≠ runTwo h₂ (0, 0) := by
  decide

theorem two_loops_suffice_for_the_witness :
    runTwo h₁ (0, 0) = (0, 1) ∧ runTwo h₂ (0, 0) = (0, 2) := by
  constructor <;> decide

/-- One integer can carry a value and an access bit with this coding. -/
theorem value_mode_injective :
    Function.Injective (fun p : ℤ × Fin 2 => 2 * p.1 + (p.2.val : ℤ)) := by
  rintro ⟨x, i⟩ ⟨y, j⟩ h
  change 2*x + (i.val : ℤ) = 2*y + (j.val : ℤ) at h
  exact Prod.ext (show x = y by omega) (show i = j by omega)

/-- Additivity prevents encoding two independent integer counters in one. -/
theorem winding_pair_no_additive_embedding (f : ℤ × ℤ →+ ℤ) :
    ¬ Function.Injective f := by
  intro inj
  let u : ℤ × ℤ := (1, 0)
  let v : ℤ × ℤ := (0, 1)
  have h : f v • u = f u • v := by
    apply inj
    rw [map_zsmul, map_zsmul]
    simp [mul_comm]
  have hz : f v = 0 := by
    simpa [u, v] using congrArg Prod.fst h
  have hv := inj (hz.trans (map_zero f).symm)
  simp [v] at hv

/-- One and two reads give the same value and different operation counts. -/
theorem cascade_floor_one_loop :
    h₁ ≠ h₂ ∧
    (∀ k : ℤ, runOne h₁ k = runOne h₂ k) ∧
    runTwo h₁ (0, 0) ≠ runTwo h₂ (0, 0) ∧
    (∀ m n : ℕ, ∀ k : ℤ,
      runOne (List.replicate m Op.read) k = runOne (List.replicate n Op.read) k) :=
  ⟨histories_differ, one_loop_insufficient, two_loops_control, one_loop_forgets_all_reads⟩

end D0.Foundation
