import Anytime

/-!
A test specified before the next observation may use the entire old
order. The counter and the sum below read the actual nested record,
without assuming it is a fresh run after each interruption.
-/
noncomputable section
namespace D0.Origin.Sequence
open D0.ScenePrice D0.ScenePrice.Zone D0.Bias D0.Stationary
open scoped Classical

/-- Decomposition at d+1, in the indexing of HistoryBook.extend. -/
def stripLast : (d : ℕ) → (s : Zone) → Orders (d+1) s → Parts 1 d s
  | 0, _, w => ⟨(),w⟩
  | d+1, a, .inl i => let q := stripLast d b i.2; ⟨.inl (i.1,q.1),q.2⟩
  | d+1, a, .inr i => let q := stripLast d c i.2; ⟨.inr (i.1,q.1),q.2⟩
  | d+1, b, .inl i => let q := stripLast d a i.2; ⟨.inl (i.1,q.1),q.2⟩
  | d+1, b, .inr i => let q := stripLast d c i.2; ⟨.inr (i.1,q.1),q.2⟩
  | d+1, c, .inl i => let q := stripLast d a i.2; ⟨.inl (i.1,q.1),q.2⟩
  | d+1, c, .inr i => let q := stripLast d b i.2; ⟨.inr (i.1,q.1),q.2⟩

theorem peel (d : ℕ) (s : Zone) (w : Orders d s) (e : Orders 1 (arriving d s w)) :
    stripLast d s (attach d s w e) = ⟨w,e⟩ := by
  induction d generalizing s with
  | zero => rfl
  | succ d ih =>
    cases s <;> cases w <;> simp only [stripLast,attach] <;> rw [ih]

variable {s : Zone} {p r k : ℝ}

abbrev Question (s : Zone) :=
  (d : ℕ) → (u : Orders d s) → Orders 1 (arriving d s u) → ℝ

def readSum (f : Question s) : Process s
  | 0,_ => 0
  | d+1,w => let v := stripLast d s w
             readSum f d v.1 + f d v.1 v.2

theorem push (f : Question s) (d : ℕ) (u : Orders d s) (e : Orders 1 (arriving d s u)) :
    readSum f (d+1) (attach d s u e) = readSum f d u + f d u e := by
  rw [readSum,peel]

structure Plan (s : Zone) where
  choose : (d : ℕ) → Orders d s → Prop
  ask : (d : ℕ) → (u : Orders d s) → Orders 1 (arriving d s u) → Prop

namespace Plan
variable (m : Plan s)

def out : Question s := fun d u e => if m.ask d u e then 1 else 0

def expect (r : ℝ) (d : ℕ) (u : Orders d s) :=
  ∑ e, weight r 1 (arriving d s u) e * m.out d u e

def calls : Process s := readSum (fun d u _ => if m.choose d u then 1 else 0)
def actual : Process s := readSum (fun d u e => if m.choose d u then m.out d u e else 0)
def forecast (r : ℝ) : Process s :=
  readSum (fun d u _ => if m.choose d u then m.expect r d u else 0)
def difference (r : ℝ) (d : ℕ) (u : Orders d s) := m.actual d u - m.forecast r d u

theorem update (r : ℝ) (d : ℕ) (u : Orders d s) (e : Orders 1 (arriving d s u)) :
    m.difference r (d+1) (attach d s u e) = m.difference r d u +
      (if m.choose d u then m.out d u e - m.expect r d u else 0) := by
  unfold difference actual forecast
  rw [push,push]
  split <;> ring

theorem normalized (h : Scale p r k) (d : ℕ) (u : Orders d s) :
    0 ≤ m.expect r d u ∧ m.expect r d u ≤ 1 := by
  constructor
  · exact Finset.sum_nonneg fun e _ => mul_nonneg (weight_pos h _ _ _).le
      (by unfold out; split <;> norm_num)
  · conv_rhs => rw [← weight_sum h 1 (arriving d s u)]
    exact Finset.sum_le_sum fun e _ => mul_le_of_le_one_right (weight_pos h _ _ _).le
      (by unfold out; split <;> norm_num)

theorem deviation (h : Scale p r k) (d : ℕ) (u : Orders d s) (e : Orders 1 (arriving d s u)) :
    |m.out d u e - m.expect r d u| ≤ 1 := by
  have q := m.normalized h d u
  rw [abs_le]
  unfold out
  split <;> constructor <;> linarith

theorem centered (h : Scale p r k) (d : ℕ) (u : Orders d s) :
    ∑ e, weight r 1 (arriving d s u) e * (m.out d u e - m.expect r d u) = 0 := by
  simp_rw [mul_sub]
  rw [Finset.sum_sub_distrib,← Finset.sum_mul,weight_sum h,one_mul]
  exact sub_self _

end Plan
#print axioms D0.Origin.Sequence.peel
#print axioms D0.Origin.Sequence.push
#print axioms D0.Origin.Sequence.Plan.update
#print axioms D0.Origin.Sequence.Plan.normalized
#print axioms D0.Origin.Sequence.Plan.deviation
#print axioms D0.Origin.Sequence.Plan.centered
end D0.Origin.Sequence
