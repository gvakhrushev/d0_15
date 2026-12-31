import Issued

/-!
An integer prefix test on a longer order. The counting weights are
used only in the capacity proof. The reader needs neither them nor
the observed frequencies of the source.
-/
noncomputable section
namespace D0.Origin.OneReader
open D0.ScenePrice D0.Bias D0.Stationary D0.Far
open D0.Foundation.EndogenousActionQuantum D0.Foundation.VerifiabilityNecessity
open MeasureTheory Filter
open scoped Classical Topology

variable {p r k : ℝ} {d q m L : ℕ} {z : Zone}

def head (z : Zone) (q d : ℕ) (s : Zone) (w : Orders d s) : Option (Orders q z) :=
  if hs : s=z then
    if hi : q ≤ d then
      some (D0.Origin.separate (d-q) q z (cast (congrArg (fun n => Orders n z) (Nat.sub_add_cancel hi).symm) (hs ▸ w : Orders d z))).1
    else none
  else none

theorem whole (z : Zone) (q d : ℕ) (w : Parts d q z) :
    head z q (d+q) z (orderEquiv d q z w) = some w.1 := by
  have every (n : ℕ) (eq : d+q=n+q) : some (D0.Origin.separate n q z
      (cast (congrArg (fun i => Orders i z) eq) (orderEquiv d q z w))).1 = some w.1 := by
    obtain rfl := Nat.add_right_cancel eq
    exact congrArg (fun a : Parts d q z => some a.1) ((orderEquiv d q z).symm_apply_apply w)
  rw [head,dif_pos (rfl : z=z),dif_pos (Nat.le_add_left q d)]
  exact every (d+q-q) (Nat.sub_add_cancel (Nat.le_add_left q d)).symm

def mark (d : ℕ) (z : Zone) (u : Orders q z) : Feature d where
  count s w := if head z q d s w = some u then 1 else 0
  small := by intros; split <;> norm_num

theorem sum_counts (d : ℕ) (z s : Zone) (w : Orders d s) (q : ℕ) :
    (∑ u : Orders q z, (mark d z u).count s w) ≤ 1 := by
  cases h : head z q d s w with
  | none => simp [mark,h]
  | some u => simp [mark,h]

theorem exact_weight (h : Scale p r k) (z : Zone) (d q : ℕ) (w : Parts d q z) :
    weight r (d+q) z (orderEquiv d q z w) =
      weight r q z w.1 * weight r d (arriving q z w.1) w.2 := by
  have eq : arriving (d+q) z (orderEquiv d q z w) =
      arriving d (arriving q z w.1) w.2 := last d q z w.1 w.2
  have pos := amp_pos h (arriving q z w.1)
  have start := amp_pos h z
  have root : 0 < r := by linarith [h.left]
  unfold D0.Bias.weight
  rw [eq,pow_add]
  field_simp

theorem centered (h : Scale p r k) (z : Zone) (u : Orders q z) (hi : q ≤ d) (s : Zone) :
    forecast r (mark d z u) s = if s=z then weight r q z u else 0 := by
  by_cases same : s=z
  · subst s
    obtain ⟨n,rfl⟩ := Nat.exists_eq_add_of_le' hi
    rw [if_pos rfl,forecast,← Equiv.sum_comp (orderEquiv n q z)]
    simp only [exact_weight h,mark,whole,Option.some.injEq,mul_ite,mul_one,mul_zero]
    rw [Fintype.sum_sigma]
    rw [Finset.sum_eq_single u]
    · simp [← Finset.mul_sum,weight_sum h]
    · intro w _ ne; simp [ne]
    · simp
  · simp [forecast,mark,head,same]

theorem common (h : Scale p r k) {u v : Orders q z} (eq : arriving q z u = arriving q z v)
    (hi : q ≤ d) (s : Zone) : forecast r (mark d z u) s = forecast r (mark d z v) s := by
  rw [centered h _ _ hi,centered h _ _ hi]
  simp only [D0.Bias.weight,eq]

def count (d : ℕ) (z : Zone) (u : Orders q z) : (m : ℕ) → (s : Zone) → Packet d m s → ℕ
  | 0,_,_ => 0
  | m+1,s,a => (if head z q d s a.1 = some u then 1 else 0) +
      count d z u m (arriving d s a.1) a.2

theorem diff_count (h : Scale p r k) {u v : Orders q z} (eq : arriving q z u = arriving q z v)
    (hi : q ≤ d) (m : ℕ) (s : Zone) (a : Packet d m s) :
    tally r (mark d z u) m s a - tally r (mark d z v) m s a =
      (count d z u m s a:ℝ) - count d z v m s a := by
  induction m generalizing s with
  | zero => simp [count,tally]
  | succ m ih =>
    rw [count,count,tally,tally,score,score,common h eq hi s]
    have e := ih _ a.2
    simp only [Nat.cast_add,Nat.cast_ite,Nat.cast_one,Nat.cast_zero]
    unfold mark at *
    linarith

#print axioms D0.Origin.OneReader.whole
#print axioms D0.Origin.OneReader.sum_counts
#print axioms D0.Origin.OneReader.exact_weight
#print axioms D0.Origin.OneReader.centered
#print axioms D0.Origin.OneReader.common
#print axioms D0.Origin.OneReader.diff_count
end D0.Origin.OneReader
