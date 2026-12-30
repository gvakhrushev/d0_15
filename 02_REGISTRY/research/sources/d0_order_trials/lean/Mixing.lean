import SwapWord

/-!
Elementary uniqueness for nonnegative backward solutions on three zones.
No stationary law of the terminal zone is used. Each row has a common
successor with every other row. Oscillation contracts by at least 1/4.
-/
noncomputable section
namespace D0.Bias
open D0.ScenePrice Zone Filter
open scoped Topology

def low (v : Zone → ℝ) := min (v a) (min (v b) (v c))
def top (v : Zone → ℝ) := max (v a) (max (v b) (v c))

theorem between (v : Zone → ℝ) (s : Zone) : low v ≤ v s ∧ v s ≤ top v := by
  cases s <;> simp [low,top]

theorem lo_le (v : Zone → ℝ) : ∃ s, low v = v s := by
  unfold low
  rcases le_total (v a) (min (v b) (v c)) with e|e
  · exact ⟨a,min_eq_left e⟩
  rw [min_eq_right e]
  rcases le_total (v b) (v c) with e|e
  · exact ⟨b,min_eq_left e⟩
  · exact ⟨c,min_eq_right e⟩

theorem hi_le (v : Zone → ℝ) : ∃ s, top v = v s := by
  unfold top
  rcases le_total (v a) (max (v b) (v c)) with e|e
  · rw [max_eq_right e]
    rcases le_total (v b) (v c) with e|e
    · exact ⟨c,max_eq_right e⟩
    · exact ⟨b,max_eq_left e⟩
  · exact ⟨a,max_eq_left e⟩

theorem common (s t : Zone) : ∃ z, s ≠ z ∧ t ≠ z := by
  cases s <;> cases t <;>
    solve | (refine ⟨a,?_⟩; simp) | (refine ⟨b,?_⟩; simp) | (refine ⟨c,?_⟩; simp)

def Pull (v w : Zone → ℝ) : Prop :=
  ∀ s t, s ≠ t → 3*low w + w t ≤ 4*v s ∧ 4*v s ≤ 3*top w + w t

structure Reverse (v : ℕ → Zone → ℝ) : Prop where
  nonneg : ∀ n s, 0 ≤ v n s
  step : ∀ n, Pull (v n) (v (n+1))

namespace Reverse

variable {v : ℕ → Zone → ℝ} (h : Reverse v)
include h

theorem minimum (n : ℕ) : 0 ≤ low (v n) ∧ low (v (n+1)) ≤ low (v n) := by
  obtain ⟨s,e⟩ := lo_le (v n)
  obtain ⟨t,f,_⟩ := common s s
  rw [e]
  exact ⟨h.nonneg n s,by linarith [(h.step n s t f).1,(between (v (n+1)) t).1]⟩

theorem two (n : ℕ) : top (v (n+2)) ≤ 16*low (v n) := by
  obtain ⟨s,e⟩ := lo_le (v n)
  obtain ⟨t,g⟩ := hi_le (v (n+2))
  obtain ⟨z,x,y⟩ := common s t
  rw [e,g]
  linarith [(h.step n s z x).1,(h.step (n+1) z t (Ne.symm y)).1,
    (h.minimum (n+1)).1,(h.minimum (n+2)).1]

theorem contraction (n : ℕ) :
    top (v n)-low (v n) ≤ (3/4)*(top (v (n+1))-low (v (n+1))) := by
  obtain ⟨s,e⟩ := lo_le (v n)
  obtain ⟨t,g⟩ := hi_le (v n)
  obtain ⟨z,x,y⟩ := common s t
  rw [e,g]
  linarith [(h.step n s z x).1,(h.step n t z y).2]

theorem fixed (n : ℕ) : top (v n) = low (v n) := by
  have w (j : ℕ) : top (v n) - low (v n) ≤
      (3/4)^j * (top (v (n+j))-low (v (n+j))) := by
    induction j with
    | zero => simp
    | succ j ih =>
      rw [pow_succ,mul_assoc, ← Nat.add_assoc]
      exact ih.trans (mul_le_mul_of_nonneg_left (h.contraction (n+j)) (by positivity))
  have m (j : ℕ) : low (v (n+j)) ≤ low (v n) := by
    induction j with
    | zero => exact le_rfl
    | succ j ih => exact (h.minimum _).2.trans ih
  have t := (tendsto_pow_atTop_nhds_zero_of_lt_one
    (show (0:ℝ)≤3/4 by norm_num) (by norm_num)).mul_const (16*low (v n))
  rw [zero_mul] at t
  have a : top (v n)-low (v n) ≤ 0 := by
    apply ge_of_tendsto t
    filter_upwards [eventually_ge_atTop 2] with j hj
    obtain ⟨i,rfl⟩ := Nat.exists_eq_add_of_le hj
    apply le_trans (w _)
    apply mul_le_mul_of_nonneg_left _ (by positivity)
    rw [show n+(2+i)=(n+i)+2 by omega]
    linarith [h.two (n+i),m i,(h.minimum (n+i+2)).1]
  exact le_antisymm (sub_nonpos.mp a) ((between _ Zone.a).1.trans (between _ Zone.a).2)

theorem uniform (n : ℕ) (s t : Zone) : v n s = v n t := by
  linarith [(between (v n) s).1,(between (v n) s).2,
    (between (v n) t).1,(between (v n) t).2,h.fixed n]

#print axioms minimum
#print axioms two
#print axioms contraction
#print axioms fixed
#print axioms uniform

end Reverse
end D0.Bias
