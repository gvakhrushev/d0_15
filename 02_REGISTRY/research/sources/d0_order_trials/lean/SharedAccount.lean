import SharedJoin
import Ticks

/-!
A single aggregate bill. Its two-unit allowance is counted once.
There is no additivity assumption on the cost of encoding the pair.
-/
noncomputable section
namespace D0.Shared
open D0.ScenePrice
open D0.JointTest
open D0.Foundation.EndogenousActionQuantum

theorem separate_le (x : Cell) (n : ℕ) :
    price x.1 n + price x.2 n ≤ fee x n := by
  by_cases hn : n = 0
  · simp [hn]
  have pos : 0 < n := by omega
  have est := fib_product (five x.1 pos) (five x.2 pos)
  rw [mul_assoc] at est
  have first := edge x.1 pos
  have second := edge x.2 pos
  have pq := Nat.mul_lt_mul_of_lt_of_le first second.le (by omega)
  apply from_shortage
  unfold mass
  omega

theorem at_most_two (x : Cell) (n : ℕ) :
    fee x n ≤ price x.1 n + price x.2 n + 2 := by
  apply at_most
  unfold mass
  refine (Nat.mul_le_mul (fits x.1 n) (fits x.2 n)).trans ?_
  rw [show price x.1 n + price x.2 n + 2 + 3 =
        price x.1 n+2+(price x.2 n+2)+1 by omega, Nat.fib_add (price x.1 n+2) (price x.2 n+2)]
  exact Nat.le_add_left _ _

/-- All three integer differences really occur. -/
theorem examples :
    fee (.a,.a) 1 = 12 ∧ fee (.a,.a) 2 = 25 ∧ fee (.c,.c) 1 = 12 ∧
    price .a 1 = 6 ∧ price .a 2 = 12 ∧ price .c 1 = 5 := by
  have a2 : price .a 2 = 12 := by
    have hi : price .a 2 ≤ 12 := minimal (by norm_num [entries,D0.Fourteen.counts])
    by_contra! wrong
    have h := (fits .a 2).trans (Nat.fib_mono (show price .a 2 + 3 ≤ 14 by omega))
    norm_num [entries,D0.Fourteen.counts] at h
  refine ⟨le_antisymm (short (by decide) (by decide) _) (twelve (by decide) _),
    le_antisymm (short (by decide) (by decide) _) (from_shortage ?_),
    le_antisymm (short (by decide) (by decide) _) (twelve (by decide) _),
    first.1,a2,first.2.2⟩
  norm_num [mass,entries,D0.Fourteen.counts]

variable (A : ℕ → ℕ) (z : ℕ → Cell) (d : ℕ)

def solvent : Prop := ∀ t ≤ d, A t + fee (z t) (d-t) ≤ A d

def total (n : ℕ) :=
  (Finset.range (d+1)).sup (fun t => A t + fee (z t) (d-t+n))
def residual (n : ℕ) := total A z d n - A d

theorem posted {t : ℕ} (ht : t ≤ d) (n : ℕ) :
    A t + fee (z t) (d-t+n) ≤ total A z d n :=
  Finset.le_sup (f := fun r => A r + fee (z r) (d-r+n))
    (Finset.mem_range.mpr (by omega))

theorem tight (n : ℕ) : ∃ t ≤ d, total A z d n = A t + fee (z t) (d-t+n) := by
  obtain ⟨t,h,e⟩ := Finset.exists_mem_eq_sup (Finset.range (d+1))
    ⟨0,Finset.mem_range.mpr (by omega)⟩ (fun r => A r + fee (z r) (d-r+n))
  exact ⟨t,Nat.le_of_lt_succ (Finset.mem_range.mp h),e⟩

theorem add_once (n : ℕ) : A d + residual A z d n = total A z d n :=
  Nat.add_sub_of_le ((Nat.le_add_right _ _).trans (posted A z d (le_refl d) n))

theorem starts (paid : solvent A z d) : residual A z d 0 = 0 := by
  obtain ⟨t,ht,e⟩ := tight A z d 0
  rw [residual,e]
  exact Nat.sub_eq_zero_of_le (paid t ht)

theorem later {i : ℕ} (hi : 0 < i) (j : ℕ) (y : Cell) :
    residual A z d i + fee y j ≤ residual A z d (i+j) := by
  obtain ⟨t,ht,e⟩ := tight A z d i
  have bound := join (i := d-t+i) (j := j) (by omega) (z t) y
  rw [add_assoc] at bound
  have h := posted A z d ht (i+j)
  have level := add_once A z d i
  have endLevel := add_once A z d (i+j)
  omega

theorem fresh (x : Cell) (start : z 0 = x) (n : ℕ) :
    total (fee x) z d n = fee x (d+n) := by
  apply le_antisymm
  · obtain ⟨t,ht,e⟩ := tight (fee x) z d n
    rw [e]
    by_cases hz : t = 0
    · simp [hz,start]
    · simpa only [← add_assoc, Nat.add_sub_of_le ht] using
        join (i := t) (j := d-t+n) (by omega) x (z t)
  · simpa [start] using posted (fee x) z d (Nat.zero_le d) n

/-- One aggregate payment for both orders under a late choice of side.
This operational retest only needs to hold at the maximizing past cut. -/
def original {D : ProspectiveDynamics} {q : D.State} {goal : D.State → Prop}
    {n t : ℕ} (hn : 0 < n) (_ht : t ≤ d)
    (bind : total A z d n = A t + fee (z t) (d-t+n))
    (trial : ∀ w, D.executable q w → goal (D.run q w) →
      ∃ T : Ticket (Orders (d-t+n) (z t).1 ⊕ Orders (d-t+n) (z t).2),
        T.covers (question (z t) (d-t+n)) ∧
        (A t : ℝ) + T.work ≤ (A d : ℝ) + D.totalPrice q w + 2)
    (chosen : List D.Action) (ok : D.executable q chosen) (ends : goal (D.run q chosen))
    (upper : D.totalPrice q chosen ≤ (residual A z d n : ℝ)) :
    ProspectiveExecution D where
  initial := q
  goal := goal
  chosen := chosen
  chosen_executable := ok
  chosen_goal := ends
  optimal := by
    intro w live accept
    obtain ⟨T,answers,priceT⟩ := trial w live accept
    have full := (packing (z t) (d-t+n) T.work).mp ⟨T,le_rfl,answers⟩
    have low := shortage (i := d-t+n) (by omega) (z t)
    have need : fee (z t) (d-t+n)+2 ≤ T.work := by
      by_contra! cheap
      exact low.not_ge (full.trans (Nat.fib_mono (by omega)))
    have need' : (fee (z t) (d-t+n) : ℝ) + 2 ≤ T.work := by exact_mod_cast need
    have balance : (A d : ℝ) + residual A z d n = (A t : ℝ) + fee (z t) (d-t+n) := by
      exact_mod_cast (add_once A z d n).trans bind
    linarith

#print axioms separate_le
#print axioms at_most_two
#print axioms examples
#print axioms starts
#print axioms later
#print axioms fresh
#print axioms original
end D0.Shared
