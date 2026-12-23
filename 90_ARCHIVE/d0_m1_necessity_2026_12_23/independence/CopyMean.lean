import Reissue
import OrderCost

/-!
The price and the fraction of disputed ranks can weight the old
addresses very differently. Control one signed discrepancy, without
any uniform lower bound for a single address beyond strict positivity.
-/
namespace D0.Independent.Join
open D0.GRFinish Filter Topology
noncomputable section

variable {A : Type} [Fintype A]

theorem average_gap (w z m : A → ℝ) (hw : ∀ i, 0 ≤ w i) (hz : ∀ i, 0 ≤ z i)
    (u : ∑ i, w i = 1) (v : ∑ i, z i = 1) {δ : ℝ}
    (spread : ∀ i j, |m i - m j| ≤ δ) :
    |(∑ i, w i * m i) - (∑ i, z i * m i)| ≤ δ := by
  have e (i) : ∑ j, z j * (m i-m j) = m i - ∑ j, z j * m j := by
    simp only [mul_sub,Finset.sum_sub_distrib,← Finset.sum_mul,v,one_mul]
  have f : (∑ i, w i * ∑ j, z j * (m i-m j)) =
      (∑ i, w i * m i) - ∑ i, z i * m i := by
    simp only [e]
    simp only [mul_sub,Finset.sum_sub_distrib,← Finset.sum_mul,u,one_mul]
  rw [← f]
  apply (Finset.abs_sum_le_sum_abs _ _).trans
  calc
    _ ≤ ∑ i, w i * δ := by
      refine Finset.sum_le_sum fun i _ => ?_
      rw [abs_mul,abs_of_nonneg (hw i)]
      apply mul_le_mul_of_nonneg_left _ (hw i)
      apply (Finset.abs_sum_le_sum_abs _ _).trans
      calc
        _ ≤ ∑ j, z j * δ := by
          refine Finset.sum_le_sum fun j _ => ?_
          rw [abs_mul,abs_of_nonneg (hz j)]
          exact mul_le_mul_of_nonneg_left (spread i j) (hz j)
        _ = δ := by rw [← Finset.sum_mul,v,one_mul]
    _ = δ := by rw [← Finset.sum_mul,u,one_mul]

variable {F : Family} {d : Ledger F}

theorem mean_iff (t : F.Tape) (a : ∀ n, Volume (d.p t n).I (d.p t n).x)
    (tested : ∀ n, (d.p t n).tests) (free : ∀ n, (d.p t n).free)
    {B c : ℝ} (lift : ∀ n, 1 + ‖(F.stage t n).lift‖ ≤ B) (pos : 0 < c)
    (common : Tendsto (fun n => (d.p t n).mass - c*(a n).load) atTop (𝓝 0)) :
    Volume.robust a ↔ F.stationary t := by
  rw [Volume.threshold]
  constructor
  · intro h
    have k := common.add (h.const_mul c)
    simp only [sub_add_cancel,mul_zero,add_zero] at k
    have g := ((d.past t).add k).const_mul B
    simp only [add_zero,mul_zero] at g
    exact squeeze_zero (fun _ => by positivity)
      (fun n => mul_le_mul (lift n) ((d.p t n).up (tested n)) (norm_nonneg _)
        ((by positivity : 0 ≤ 1+‖(F.stage t n).lift‖).trans (lift n))) g
  intro h
  have k : Tendsto (fun n => ‖(F.stage t n).normalized‖) atTop (𝓝 0) :=
    squeeze_zero (fun _ => norm_nonneg _) (fun _ => le_mul_of_one_le_left
      (norm_nonneg _) (le_add_of_nonneg_right (norm_nonneg _))) h
  have g := (((k.add (d.past t)).const_mul 2).sub common).div_const c
  simp only [add_zero,mul_zero,sub_zero,zero_div] at g
  refine squeeze_zero (fun n => by unfold Volume.load; positivity) (fun n => ?_) g
  rw [le_div_iff₀' pos]
  linarith only [(d.p t n).down (free n)]

end
end D0.Independent.Join
