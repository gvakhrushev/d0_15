import StopParity

/-!
A permanent integer bound on one shifted price difference also bounds
its exact Cesàro mean. This uses the old irrational rounding theorem
on the very same counts as the two-sided stopping test.
-/
noncomputable section
namespace D0.Origin.Path
open D0.ScenePrice D0.Stationary D0.Far Filter
open scoped Classical Topology

variable {p r k x y : ℝ} {s t : Zone} {l j n b : ℕ}

open Real D0.Shared
def band (p r : ℝ) (s : Zone) :=
  2*logb p (amp r s) - logb p (1/(2*p-1)) - 3

theorem joint_high (s : Zone) (n : ℕ) : n ≤ joint s n := by
  induction n with
  | zero => exact Nat.zero_le _
  | succ n ih =>
    have step := (steps_12_13 s n).1
    omega

variable (h : Scale p r k)
include h

theorem joint_band (s : Zone) : Rounded (2*k) (band p r s) (joint s) := by
  have price := (area h (amp_pos h s) (P:=fun n => entries n s) (ratio h s)).1
  have big (m : ℕ) : Tendsto (fun n => joint s n+m) atTop atTop := by
    apply tendsto_atTop_mono (f:=id) _ tendsto_id
    intro n
    exact (joint_high s n).trans (Nat.le_add_right _ _)
  have a := (price.const_mul 2).sub ((log_price h).comp (big 2))
  have b := (price.const_mul 2).sub ((log_price h).comp (big 3))
  have hp : 1 < p := by linarith [h.lo]
  intro ε pos
  let c := 2*logb p (amp r s) - logb p (1/(2*p-1))
  filter_upwards [eventually_gt_atTop 0, a.eventually (gt_mem_nhds (show c < c+ε by linarith)),
    b.eventually (lt_mem_nhds (show c-ε < c by linarith))] with n hn above below
  have en : (0:ℝ) < entries n s := by
    exact_mod_cast (show 0 < entries n s from D0.ScenePrice.nonempty n s)
  have lo := logb_lt_logb hp
    (show (0:ℝ) < Nat.fib (joint s n+2) by exact_mod_cast Nat.fib_pos.mpr (by omega))
    (show (Nat.fib (joint s n+2):ℝ) < entries n s * (entries n s:ℝ) by
      exact_mod_cast D0.Shared.shortage hn (s,s))
  have hi := logb_le_logb_of_le hp (mul_pos en en)
    (show (entries n s:ℝ)*entries n s ≤ Nat.fib (joint s n+3) by
      exact_mod_cast D0.Shared.covers (s,s) n)
  rw [logb_mul en.ne' en.ne'] at lo hi
  simp only [Function.comp_apply,Nat.cast_add,Nat.cast_ofNat,c] at above below
  unfold band
  constructor <;> linarith

theorem shifted_band (s : Zone) (l : ℕ) :
    Rounded (2*k) (band p r s + 2*k*l) (fun n => joint s (l+n)) := by
  intro ε pos
  filter_upwards [((tendsto_add_atTop_nat l).eventually (joint_band h s ε pos))] with n eq
  rw [add_comm l]
  simp only [Nat.cast_add] at eq
  constructor <;> linarith [eq.1,eq.2]

theorem joint_mean (s t : Zone) (l : ℕ) :
    Tendsto (mean (diff (fun n => joint s (l+n)) (joint t))) atTop
      (𝓝 (2*logb p (amp r s)+2*k*l-2*logb p (amp r t))) := by
  have irr : Irrational (2*k) := by
    simpa using (irrational h).natCast_mul (m:=2) (by decide)
  have both := difference irr (shifted_band h s l) (joint_band h t)
  rw [show band p r s + 2*k*l - band p r t =
      2*logb p (amp r s)+2*k*l-2*logb p (amp r t) by unfold band; ring] at both
  exact both

#print axioms D0.Origin.Path.joint_high
#print axioms D0.Origin.Path.joint_band
#print axioms D0.Origin.Path.shifted_band
#print axioms D0.Origin.Path.joint_mean
end D0.Origin.Path
