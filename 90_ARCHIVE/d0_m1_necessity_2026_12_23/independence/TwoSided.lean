import Schedule

/-! The actual difference in heat and the two actual determinants are
inputs. The uniformly bounded error in the price is taken on every copy,
at both signed endpoints and with the actual right lift. -/
namespace D0.Independent.Charge
open D0.GRFinish
noncomputable section

structure Changes (s : Stage) where
  p : Schedule
  J : Type
  [signedRows : Fintype J]
  heat : p.A × J → ℝ
  bounded : ∀ i, |heat i| ≤ p.H
  start : p.A × J → Finset p.X
  stop : p.A × J → Finset p.X
  sign : p.A × J → ℝ
  side : ∀ i, sign i = 1 ∨ sign i = -1
  coordinate : p.A × J → (s.V →L[ℝ] ℝ)
  tested : ∀ i, ‖coordinate i‖ ≤ 1
  older : s.V →L[ℝ] ℝ
  row : p.A × J → ℝ
  gain : s.gain = p.gain
  localMap : p.A → s.V →L[ℝ] s.W
  copies : ∀ a w, localMap a (s.lift w) = w
  average : ∀ v, s.project v = ∑ a, (p.rate a / p.total) • localMap a v
  paid : s.paid = older + ∑ i, (sign i * p.step *
    (heat i - (p.charged i.1 (stop i) - p.charged i.1 (start i)))) • coordinate i
  pull : s.pull = ∑ i, (-p.weight i.1 * row i) • coordinate i

attribute [instance] Changes.signedRows

namespace Changes
variable {s : Stage} (d : Changes s)

def diff (i : d.p.A × d.J) := ((d.stop i).card : ℝ) - (d.start i).card
def x (i : d.p.A × d.J) := d.sign i * d.diff i / d.p.U
def error (i : d.p.A × d.J) := d.heat i -
  (d.p.charged i.1 (d.stop i) - d.p.charged i.1 (d.start i)) +
  d.p.κ * d.p.rate i.1 * d.diff i
def rest := d.older + ∑ i, (d.sign i * d.p.step * d.error i) • d.coordinate i

theorem residual (i : d.p.A × d.J) : |d.error i| ≤ d.p.budget i.1 :=
  d.p.estimate _ _ _ _ (d.bounded i)

theorem unit (i : d.p.A × d.J) :
    s.gain⁻¹ * (d.sign i * d.p.step * (d.heat i -
      (d.p.charged i.1 (d.stop i) - d.p.charged i.1 (d.start i)))) =
    s.gain⁻¹ * (d.sign i * d.p.step * d.error i) + -d.p.weight i.1 * d.x i := by
  have κ := d.p.count.ne'
  have total := d.p.found.ne'
  have step := d.p.resolution.ne'
  have U := d.p.unit.ne'
  have volume := d.p.volume.ne'
  rw [d.gain]
  unfold error x Schedule.gain Schedule.weight
  field_simp
  ring

theorem expand :
    s.normalized = s.gain⁻¹ • d.rest +
    ∑ i, (-d.p.weight i.1 * d.x i) • d.coordinate i := by
  simp only [Stage.normalized,d.paid,rest,smul_add,Finset.smul_sum,smul_smul,d.unit,
    add_smul,Finset.sum_add_distrib,add_assoc]

include d in
theorem right : Function.RightInverse s.lift s.project := by
  intro w
  rw [d.average]
  simp only [d.copies,← Finset.sum_smul,← Finset.sum_div]
  change (d.p.total / d.p.total) • w = w
  rw [div_self d.p.found.ne',one_smul]

def response : Response s :=
  ⟨d.p.A × d.J, d.p.scale.trans_eq d.gain.symm, d.right, d.x, d.row,
    fun i => d.p.weight i.1,fun i => div_pos
      (mul_pos d.p.volume (d.p.strict i.1)) d.p.found,d.coordinate,d.rest,d.expand,d.pull⟩

theorem cost (i : d.p.A × d.J) :
    ‖(d.sign i * d.p.step * d.error i) • d.coordinate i‖ ≤ d.p.step * d.p.budget i.1 := by
  have h : |d.sign i| = 1 := by rcases d.side i with e|e <;> simp [e]
  rw [norm_smul,Real.norm_eq_abs,abs_mul,abs_mul,h,one_mul,abs_of_pos d.p.resolution]
  exact (mul_le_of_le_one_right (mul_nonneg d.p.resolution.le (abs_nonneg _))
    (d.tested i)).trans (mul_le_mul_of_nonneg_left (d.residual i) d.p.resolution.le)

theorem paid_error :
    ‖d.rest‖ ≤ ‖d.older‖ + d.p.step * (Fintype.card d.J *
      (Fintype.card d.p.A * (d.p.H + d.p.κ * d.p.fee.excess))) := by
  apply (norm_add_le _ _).trans
  apply add_le_add le_rfl
  apply (norm_sum_le _ _).trans
  apply (Finset.sum_le_sum (s := Finset.univ) (fun i _ => d.cost i)).trans
  simp only [Fintype.sum_prod_type,Finset.sum_const,Finset.card_univ,
    nsmul_eq_mul,← Finset.mul_sum]
  exact mul_le_mul_of_nonneg_left
    (mul_le_mul_of_nonneg_left d.p.budget_sum (by positivity)) d.p.resolution.le

theorem variation_size : d.response.size ≤ d.p.cell * Fintype.card d.J := by
  change (∑ i : d.p.A × d.J, d.p.weight i.1 * ‖d.coordinate i‖) ≤ _
  calc
    _ ≤ ∑ i : d.p.A × d.J, d.p.weight i.1 :=
      Finset.sum_le_sum fun i _ => mul_le_of_le_one_right
        (div_pos (mul_pos d.p.volume (d.p.strict i.1)) d.p.found).le (d.tested i)
    _ = _ := by
      simp only [Fintype.sum_prod_type,Finset.sum_const,Finset.card_univ,nsmul_eq_mul,
        ← Finset.mul_sum,d.p.exact_weight]
      exact mul_comm _ _

end Changes
end
end D0.Independent.Charge
