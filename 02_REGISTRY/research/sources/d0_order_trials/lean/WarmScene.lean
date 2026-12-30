import Warm
import Readout
import SharedAccount

/-!
Both the single and the joint stopped-service fees allow the cuts in
Warm. Intermediate opportunities can use unequal initial zones.
-/
noncomputable section
namespace D0.Calendar
open D0.Stationary D0.Far D0.ScenePrice Filter Real
open scoped Topology

variable {p r k : ℝ} (scale : Scale p r k)
include scale

theorem band {z : Zone} {v a : ℝ} {f P : ℕ → ℕ}
    (leading : Tendsto (fun n => logb p (P n) - v*n) atTop (𝓝 a))
    (size : ∀ n, entries n z ≤ P n)
    (active : ∀ n, 0 < n → Nat.fib (f n+2) < P n)
    (enough : ∀ n, P n ≤ Nat.fib (f n+3)) :
    Rounded v (a-logb p (1/(2*p-1))-3) f := by
  have large := (area scale (amp_pos scale z) (P:=fun n => entries n z)
    (ratio scale z)).2
  have big : Tendsto (fun n => f n+2) atTop atTop := by
    apply tendsto_atTop.2
    intro b
    filter_upwards [large.eventually (eventually_ge_atTop b)] with n high
    exact high.trans ((exact_price _ _).mpr ((size n).trans (enough n)))
  have l := leading.sub ((log_price scale).comp big)
  have t := leading.sub ((log_price scale).comp ((tendsto_add_atTop_nat 1).comp big))
  have hp : 1 < p := by linarith [scale.lo]
  intro ε he
  filter_upwards [eventually_gt_atTop 0,
    t.eventually (lt_mem_nhds (show a-logb p (1/(2*p-1))-ε <
      a-logb p (1/(2*p-1)) by linarith)),
    l.eventually (gt_mem_nhds (show a-logb p (1/(2*p-1)) <
      a-logb p (1/(2*p-1))+ε by linarith))] with n pos below above
  have msg : 0 < P n := (nonempty n z).trans (size n)
  have l1 := logb_le_logb_of_le hp (show (0:ℝ)<P n by exact_mod_cast msg)
    (by exact_mod_cast enough n : (P n:ℝ) ≤ Nat.fib (f n+3))
  have l2 := logb_lt_logb hp (show (0:ℝ)<Nat.fib (f n+2) by
      exact_mod_cast Nat.fib_pos.mpr (by omega : 0 < f n+2))
    (by exact_mod_cast active n pos : (Nat.fib (f n+2):ℝ) < P n)
  simp only [Function.comp_apply,show ∀ b : ℕ, b+2+1=b+3 from fun _ => rfl] at below above
  push_cast at below above
  constructor <;> linarith

theorem alone (s : Zone) (T N : ℕ) :
    ∃ h ≥ N, ∃ i ≥ N, Windows (price s) k T h i := by
  have log := (area scale (amp_pos scale s) (P:=fun n => entries n s) (ratio scale s)).1
  exact choose (by linarith [(bounds scale).1]) (irrational scale)
    (band scale (z:=s) log (fun _ => le_rfl) (fun _ => edge s) (D0.ScenePrice.fits s)) T N

theorem joint (s t : Zone) (T N : ℕ) :
    ∃ h ≥ N, ∃ i ≥ N, Windows (D0.Shared.fee (s,t)) (2*k) T h i := by
  have log (z : Zone) := (area scale (amp_pos scale z) (P:=fun n => entries n z)
    (ratio scale z)).1
  have leading : Tendsto (fun n => logb p (D0.Shared.mass (s,t) n) - 2*k*n)
      atTop (𝓝 (logb p (amp r s)+logb p (amp r t))) := by
    apply ((log s).add (log t)).congr'
    refine Eventually.of_forall fun n => ?_
    have pos (z : Zone) : (entries n z:ℝ) ≠ 0 := by
      exact_mod_cast (show 0 < entries n z from nonempty n z).ne'
    simp only [D0.Shared.mass,Nat.cast_mul,logb_mul (pos s) (pos t)]
    ring
  have size (n : ℕ) : entries n s ≤ D0.Shared.mass (s,t) n :=
    Nat.le_mul_of_pos_right _ (nonempty n t)
  have irr : Irrational (2*k) := by
    simpa using (irrational scale).natCast_mul (m:=2) (by decide)
  exact choose (by linarith [(bounds scale).1]) irr
    (band scale leading size (fun _ m => D0.Shared.shortage m (s,t))
      (D0.Shared.covers (s,t))) T N

#print axioms band
#print axioms alone
#print axioms joint
end D0.Calendar
