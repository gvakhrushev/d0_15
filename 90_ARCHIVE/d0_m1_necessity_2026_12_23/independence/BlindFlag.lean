import SharedVerdict

/-! Sharp upper bound for any flag without a named history. On a set
of possible violations the missing diagonal weight sums to at least
one when a flag cannot point at a single word. -/
namespace D0.Independent.Echo.RecordTest
open Finset Joint
noncomputable section
variable {X : Type} [Fintype X] (t : RecordTest X)
  (s : Gate) (w : X → ℝ)

def budget := ∀ z : X → ℝ,
  ‖coherent z (t.branch false)‖^2 + ‖coherent z (t.branch true)‖^2 ≤ ∑ i, z i ^ 2

theorem remove (sure : t.miss s w ≤ 0) (legal : t.budget)
    (x : X) (c : ℝ) :
    t.click x ≤ 1 - 2*c*w x + c^2 * ∑ i, w i ^ 2 := by
  classical
  let v (i : X) := (if x = i then (1:ℝ) else 0) - c*w i
  have eval (i : Bool) : coherent v (t.branch i) = t.branch i x := by
    have z := t.absent s w sure i
    simp only [coherent] at z
    simp [coherent,v,sub_smul,mul_smul,sum_sub_distrib,← smul_sum,z]
  have eq (i : X) : v i ^ 2 =
      (if x = i then (1:ℝ) - 2*c*w i else 0) + c^2 * w i^2 := by
    unfold v
    split <;> ring
  have h := legal v
  rw [eval,eval] at h
  simpa only [eq,sum_add_distrib,sum_ite_eq,mem_univ,if_true,← mul_sum] using h

theorem limited (sure : t.miss s w ≤ 0) (legal : t.budget)
    (r : ℝ) (sum : ∑ i, w i ^ 2 = r) (pos : 0 < r) (x : X) :
    t.click x ≤ 1 - w x ^ 2 / r := by
  apply (t.remove s w sure legal x (w x / r)).trans_eq
  rw [sum]
  field_simp
  ring

theorem hide (sure : t.miss s w ≤ 0) (legal : t.budget)
    (live : ∀ x, w x ≠ 0) (d : Finset X) (some : d.Nonempty)
    (safe : ∀ i x, x ∉ d → t.branch i x = 0) :
    1 ≤ ∑ x ∈ d, (1 - t.click x) := by
  classical
  let v (x : X) := if x ∈ d then w x else 0
  let r := ∑ x ∈ d, w x ^ 2
  have pos : 0 < r := sum_pos (fun i _ => sq_pos_of_ne_zero (live i)) some
  have eq (i : Bool) : coherent v (t.branch i) = coherent w (t.branch i) := by
    refine sum_congr rfl fun x _ => ?_
    by_cases k : x ∈ d
    · simp [v,k]
    simp [safe i x k]
  have kept : t.miss s v ≤ 0 := by simpa only [miss,eq] using sure
  have sum : ∑ i, v i ^ 2 = r := by
    simp [v,r,ite_pow]
  have a : ∑ x ∈ d, w x ^ 2 / r = 1 := by rw [← sum_div]; exact div_self pos.ne'
  rw [← a]
  refine sum_le_sum fun x hx => ?_
  have z := t.limited s v kept legal r sum pos x
  rw [show v x = w x from if_pos hx] at z
  linarith

end
end D0.Independent.Echo.RecordTest
