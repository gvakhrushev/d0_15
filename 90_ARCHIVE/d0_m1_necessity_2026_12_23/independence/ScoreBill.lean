import PairedRead

/-! Bind the two stopping times and the borrowed output to one bill.
It suffices to control gain on complete names. Literal pricing at
the individual visits is a special case. -/
namespace D0.Independent.Echo.Born
open Finset D0.GRFinish
noncomputable section

theorem literal (d : Bill) (raw : ∀ i w, d.r i w ≤ d.μ w) (w : d.X) :
    d.f w^2 ≤ 1 := by
  rw [d.path]
  apply prod_le_one
  · intro t _
    rw [d.charge]
    exact div_nonneg (sq_nonneg _) (mul_nonneg
      ((d.support w).le.trans (d.start t w)) ((d.support w).le.trans (d.finish t w)))
  intro t _
  rw [d.charge,div_le_one (mul_pos ((d.support w).trans_le (d.start t w))
    ((d.support w).trans_le (d.finish t w))),pow_two]
  exact mul_le_mul ((raw t w).trans (d.start t w)) ((raw t w).trans (d.finish t w))
    (d.gross t w).le ((d.support w).le.trans (d.start t w))

structure Stop (d : Bill) where
  gold : d.a^2 = d.b
  method : Method d
  yes : d.X → Bool

namespace Stop
variable {d : Bill} (s : Stop d)

def initial := ∑ x, if s.yes x then d.μ x else 0
def seen := ∑ x, if s.yes x then d.μ x * d.f x^2 else 0
def simple (r : ℝ) := target d.a d.b r ≤ score d.a d.b d.Z d.clock s.seen

theorem bound (passive : ∀ x, d.f x^2 ≤ 1) : d.Z ≤ 1 :=
  (sum_le_sum (s := univ) (f := fun x => d.μ x*d.f x^2) (g := d.μ)
    (fun x _ => mul_le_of_le_one_right (d.support x).le (passive x))).trans_eq d.total

theorem before (passive : ∀ x, d.f x^2 ≤ 1) : s.seen ≤ s.initial := by
  unfold seen initial
  refine sum_le_sum fun x _ => ?_
  split
  · exact mul_le_of_le_one_right (d.support x).le (passive x)
  exact le_rfl

theorem part : s.seen ≤ d.Z := by
  unfold seen Bill.Z
  refine sum_le_sum fun x _ => ?_
  split
  · exact le_rfl
  exact mul_nonneg (d.support x).le (sq_nonneg _)

theorem raw (passive : ∀ x, d.f x^2 ≤ 1) (z : d.Z=1) (g : d.clock=1) : d.calibrated := by
  refine ⟨d.individual g,d.no_discount ?_⟩
  have matchAll : ∑ x, (d.μ x-d.μ x*d.f x^2) = 0 := by
    rw [sum_sub_distrib,d.total]
    exact sub_eq_zero.mpr z.symm
  intro x
  have e := (sum_eq_zero_iff_of_nonneg (fun i _ => sub_nonneg.mpr
    (mul_le_of_le_one_right (d.support i).le (passive i)))).mp matchAll x (mem_univ _)
  apply le_of_mul_le_mul_left _ (d.support x)
  rw [mul_one]
  exact (sub_eq_zero.mp e).le

theorem one (passive : ∀ x, d.f x^2 ≤ 1) (r : ℝ) (room : r < 1) (correct : s.initial ≤ r) :
    s.simple r ↔ d.calibrated ∧ r ≤ s.initial := by
  have pos : 0 < d.clock := prod_pos fun t _ => (d.moving t).1
  have top : d.clock ≤ 1 := prod_le_one (fun t _ => (d.moving t).1.le)
    (fun t _ => (d.moving t).2)
  rw [simple,price _ _ _ _ _ _ d.left d.right d.positive pos d.full s.gold room
    (bound passive) top s.part ((s.before passive).trans correct)]
  constructor
  · rintro ⟨z,g,m⟩
    exact ⟨raw passive z g,m ▸ s.before passive⟩
  rintro ⟨paid,hit⟩
  have full := d.path_unit paid.2
  exact ⟨by simp only [Bill.Z,full,mul_one,d.total],
    by simp [Bill.clock,paid.1],by simpa only [seen,full,mul_one] using
      (show (∑ x, if s.yes x then d.μ x else 0) = r from le_antisymm correct hit)⟩

def passes (r : ℝ) :=
  match s.method with
  | .one _ => s.simple r
  | .two u => 2*(d.a*d.b)^2 ≤ paired d u r s.seen

theorem exact (r : ℝ) (room : r < 1) (correct : s.initial ≤ r) :
    s.passes r ↔ d.calibrated ∧ r ≤ s.initial := by
  unfold passes
  split
  · rename_i cap _
    exact s.one cap r room correct
  rename_i u _
  rw [paired_iff]
  constructor
  · rintro ⟨early,late⟩
    obtain ⟨z,all⟩ := at_stop d early
    apply (s.one (fun i => (all i).le) r room correct).mp
    change target _ _ _ ≤ d.a * (d.b*d.Z/(d.a+d.b*d.Z)) + d.b * lateAnswer d s.seen
    rw [← late,z,mul_one,d.full,div_one]
    exact le_rfl
  rintro ⟨paid,fit⟩
  have top := le_antisymm correct fit
  refine ⟨(d.no_loss.mpr paid).1,?_⟩
  have z := (at_stop d (d.no_loss.mpr paid).1).1
  have g : d.clock=1 := by simp [Bill.clock,paid.1]
  have k : s.seen=r := by simpa only [seen,d.path_unit paid.2,mul_one] using
    (show (∑ x, if s.yes x then d.μ x else 0)=r from top)
  rw [lateAnswer,g,z,k,mul_one,mul_one,d.full,div_one]

end Stop
end
end D0.Independent.Echo.Born
