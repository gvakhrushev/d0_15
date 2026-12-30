import FarEnd
import Mathlib.Analysis.SpecificLimits.Basic
import Mathlib.Analysis.Normed.Group.Continuity

/-!
Recover the full residual contribution at the original stopping times.
A different minimizing continuation may be used for every service.
No individual continuation price is set equal to the old clock.
-/
noncomputable section
open Filter MeasureTheory
open scoped Topology
namespace D0.Far

def ledger (f : ℕ → ℝ) (N : ℕ) := ∑ n ∈ Finset.range N, f (n+1)
def mean (f : ℕ → ℝ) (N : ℕ) := ledger f N / N

theorem slide (e : ℕ → ℝ) (d t : ℕ) :
    (∑ j ∈ Finset.range d, e (t+1+j)) - (∑ j ∈ Finset.range d, e (t+j)) = e (t+d) - e t := by
  have a := Finset.sum_range_succ (fun j => e (t+j)) d
  rw [Finset.sum_range_succ'] at a
  have swap (j : ℕ) : e (t+(j+1)) = e (t+1+j) := by rw [show t+(j+1)=t+1+j by omega]
  simp only [swap, Nat.add_zero] at a
  linarith

/-- A purely deterministic receipt identity. Finite exceptions disappear
only in the average; they are never erased from the underlying bills. -/
theorem boundary {k paid C H : ℝ} {d : ℕ} {Q R : ℕ → ℝ}
    (lo : ∀ n : ℕ, k*n-C ≤ Q n) (hi : ∀ n : ℕ, Q n ≤ k*n+H)
    (closes : ∀ᶠ n in atTop, paid + R n = Q (d+n)) :
    Tendsto (mean (fun n => paid + R n - Q n)) atTop (𝓝 (k*d)) := by
  let e := fun n : ℕ => Q n - k*n
  let g := fun n : ℕ => paid + R n - Q n
  let w := fun N : ℕ => ∑ j ∈ Finset.range d, e (N+1+j)
  let b := fun N : ℕ => ledger g N - k*d*N - w N
  have cap (N : ℕ) : |w N| ≤ (d:ℝ)*max C H := by
    calc
      _ ≤ ∑ j ∈ Finset.range d, |e (N+1+j)| := Finset.abs_sum_le_sum_abs _ _
      _ ≤ ∑ _j ∈ Finset.range d, max C H := by
        refine Finset.sum_le_sum fun j _ => ?_
        unfold e
        exact abs_le.mpr ⟨by linarith [lo (N+1+j),le_max_left C H],
          by linarith [hi (N+1+j),le_max_right C H]⟩
      _ = _ := by simp
  obtain ⟨T,ok⟩ := eventually_atTop.1 closes
  have stable (N : ℕ) (hN : T ≤ N) : b N = b T := by
    induction N, hN using Nat.le_induction with
    | base => rfl
    | succ N hn ih =>
      have diff : w (N+1)-w N = e (N+1+d)-e (N+1) := slide e d (N+1)
      have z : g (N+1) = k*d+(e (N+1+d)-e (N+1)) := by
        unfold e g
        rw [ok _ (by omega),add_comm d (N+1),Nat.cast_add (N+1) d]
        ring
      rw [← ih]
      unfold b ledger
      rw [Finset.sum_range_succ,Nat.cast_succ,z,← diff]
      ring
  apply tendsto_iff_norm_sub_tendsto_zero.mpr
  apply tendsto_of_tendsto_of_tendsto_of_le_of_le' (f := fun N => ‖mean g N - k*d‖)
    tendsto_const_nhds (tendsto_const_div_atTop_nhds_zero_nat (|b T| + (d:ℝ)*max C H))
  · exact Eventually.of_forall (fun _ => norm_nonneg _)
  filter_upwards [eventually_ge_atTop T,eventually_gt_atTop 0] with N hN pos
  have nz : (N:ℝ) ≠ 0 := by positivity
  have showN : mean g N - k*d = (b T + w N)/(N:ℝ) := by
    rw [← stable N hN]
    unfold mean b
    field_simp
    ring
  rw [showN,Real.norm_eq_abs,abs_div,abs_of_pos (show (0:ℝ) < N by positivity)]
  exact div_le_div_of_nonneg_right ((abs_add_le _ _).trans
    (add_le_add_right (cap N) _)) (by positivity)

#print axioms slide
#print axioms boundary
end D0.Far
