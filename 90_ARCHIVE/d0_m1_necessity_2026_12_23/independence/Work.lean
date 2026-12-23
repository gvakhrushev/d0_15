import Precision

/-!
Bridge to the full covector of GRFinish on *all* tapes. Display the actual
factor of two, number of independent copies, price of one changed address,
raw signed step, old directions and lift norm. The determinant identity after
calibration and consistency of the stencil remain mathematical inputs.
-/
namespace D0.Independent
open Filter Topology D0.GRFinish D0.Foundation.VerifiabilityNecessity
noncomputable section

inductive Readings (d : Bill) : Prop
  | literal (visits : ∀ t x, d.r t x ≤ d.μ x) (early : d.early ≤ d.a) (late : d.a ≤ d.late)
  | exact (P : VerificationProtocol) (M : VerificationContract P)
      (read : Option d.X → P.State) (one : Function.Injective read)
      (l : P.Line) (c : P.Catalogue)
      (obs : distance P read l c d.birth d.stop + (d.early - d.late) ≤ 0)
  | finite (P : VerificationProtocol) (M : VerificationContract P)
      (read : Option d.X → P.State) (one : Function.Injective read)
      (l : P.Line) (c : P.Catalogue) (r : ℝ) (pos : 0 < r) (hr : r < 1)
      (gap : ∀ x, d.f x^2 < 1 → d.f x^2 ≤ r)
      (time : d.clock < 1 → d.clock ≤ r)
      (first : ∀ x, distance P read l c d.birth d.stop < d.floor r x)
      (last : d.a*r / (d.a*r+d.b) < d.late)

theorem Readings.paid {d : Bill} (h : Readings d) : d.calibrated := by
  cases h with
  | literal visits early late => exact d.tariff early late (Or.inl visits)
  | exact P M read one l c obs => exact (d.compare_only P M read one l c).mp obs
  | finite P M read one l c r pos hr gap time first last =>
    exact d.precise P M read one l c r pos hr gap time first last

/-- The measured account, before testing its two endpoints. -/
structure Account (s : Stage) where
  I : Type
  [finite : Fintype I]
  -- The sum runs over copies, nodes, all coordinates and both signs.
  count : ℝ
  c : ℝ
  M : ℝ
  U : ℝ
  cell : ℝ
  copies : 0 < count
  contact : 0 < c
  resolution : 0 < M
  unit : 0 < U
  volume : 0 < cell
  gain : s.gain = 2 * count * (c * U * M / cell)
  right : Function.RightInverse s.lift s.project
  side : I → ℝ
  orientation : ∀ i, side i = 1 ∨ side i = -1
  K : I → ℝ
  row : I → ℝ
  δ : I → ℝ
  coordinate : I → (s.V →L[ℝ] ℝ)
  bill : I → Bool → Bill
  determinant : ∀ i, (∀ b, (bill i b).calibrated) → δ i = -2 * c * K i
  history : s.V →L[ℝ] ℝ
  work : s.paid = history + ∑ i, (side i * M * δ i) • coordinate i
  source : s.pull = ∑ i, (-(cell / count) * row i) • coordinate i

attribute [instance] Account.finite

/-- Attach the endpoint evidence only after the charge has been
identified. This permits different experiments on the same data. -/
structure Price (s : Stage) extends Account s where
  check : ∀ i b, Readings (bill i b)

namespace Price
variable {s : Stage} (p : Price s)

def x (i : p.I) := p.side i * p.K i / p.U
def weight := p.cell / p.count
def size := ∑ i, p.weight * ‖p.coordinate i‖

include p in
theorem positive : 0 < s.gain := by
  rw [p.gain]
  exact mul_pos (mul_pos (by norm_num) p.copies)
    (div_pos (mul_pos (mul_pos p.contact p.unit) p.resolution) p.volume)

theorem normalized (i : p.I) :
    s.gain⁻¹ * (p.side i * p.M * p.δ i) = -p.weight * p.x i := by
  rw [p.determinant i (fun b => (p.check i b).paid),p.gain,weight,x]
  have nc := p.contact.ne'
  have nu := p.unit.ne'
  have nm := p.resolution.ne'
  have nv := p.volume.ne'
  have np := p.copies.ne'
  field_simp

theorem expand :
    s.normalized = s.gain⁻¹ • p.history +
    ∑ i, (-p.weight * p.x i) • p.coordinate i := by
  simp only [Stage.normalized,p.work,smul_add,Finset.smul_sum,smul_smul,p.normalized]

end Price

/-- Common form of the normalized covector. The literal bill below
uses uniform weights. Flat prices on a menu use the measured gains
on each copy. Their finite discrepancies stay in history. -/
structure Response (s : Stage) where
  I : Type
  [finite : Fintype I]
  positive : 0 < s.gain
  right : Function.RightInverse s.lift s.project
  x : I → ℝ
  row : I → ℝ
  weight : I → ℝ
  strict : ∀ i, 0 < weight i
  coordinate : I → (s.V →L[ℝ] ℝ)
  history : s.V →L[ℝ] ℝ
  expand : s.normalized = s.gain⁻¹ • history +
    ∑ i, (-weight i * x i) • coordinate i
  source : s.pull = ∑ i, (-weight i * row i) • coordinate i

attribute [instance] Response.finite

def Price.response {s : Stage} (p : Price s) : Response s :=
  ⟨p.I,p.positive,p.right,p.x,p.row,fun _ => p.weight,
    fun _ => div_pos p.volume p.copies,p.coordinate,p.history,p.expand,p.source⟩

namespace Response
variable {s : Stage} (p : Response s)

def size := ∑ i, p.weight i * ‖p.coordinate i‖

theorem error_bound (eps old : ℝ) (row : ∀ i, |p.x i - p.row i| ≤ eps)
    (history : ‖p.history‖ ≤ s.gain * old) :
    ‖s.normalized - s.pull‖ ≤ old + p.size * eps := by
  have hg := p.positive
  rw [p.expand,p.source,add_sub_assoc,← Finset.sum_sub_distrib]
  apply (norm_add_le _ _).trans
  apply add_le_add
  · rw [norm_smul,Real.norm_eq_abs,abs_of_pos (inv_pos.mpr hg)]
    exact (inv_mul_le_iff₀ hg).mpr history
  · apply (norm_sum_le _ _).trans
    rw [size,Finset.sum_mul]
    refine Finset.sum_le_sum fun i _ => ?_
    have hw := p.strict i
    change ‖(-p.weight i * p.x i) • p.coordinate i - (-p.weight i * p.row i) •
      p.coordinate i‖ ≤ _
    rw [← sub_smul (-p.weight i * p.x i) (-p.weight i * p.row i) (p.coordinate i),
      ← mul_sub, norm_smul, Real.norm_eq_abs,abs_mul,abs_neg,
      abs_of_pos hw, mul_right_comm]
    exact mul_le_mul_of_nonneg_left (row i) (mul_nonneg hw.le (norm_nonneg _))

end Response

theorem Price.error_bound {s : Stage} (p : Price s) (eps old : ℝ)
    (row : ∀ i, |p.x i - p.row i| ≤ eps)
    (history : ‖p.history‖ ≤ s.gain * old) :
    ‖s.normalized - s.pull‖ ≤ old + p.size * eps :=
  p.response.error_bound eps old row history

structure Record (F : Family) where
  stage : ∀ t n, Response (F.stage t n)
  eps : F.Tape → ℕ → ℝ
  old : F.Tape → ℕ → ℝ
  stencil : ∀ t n i, |(stage t n).x i - (stage t n).row i| ≤ eps t n
  archive : ∀ t n, ‖(stage t n).history‖ ≤ (F.stage t n).gain * old t n
  decay : ∀ t, Tendsto (fun n => (1 + ‖(F.stage t n).lift‖) *
    (old t n + (stage t n).size * eps t n)) atTop (𝓝 0)

namespace Record
variable {F : Family} (d : Record F)

include d in
theorem work : F.Work := by
  refine ⟨fun t n => (d.stage t n).positive,fun t n => (d.stage t n).right,fun t => ?_⟩
  unfold Family.small
  exact squeeze_zero (fun _ => by positivity)
    (fun n => mul_le_mul_of_nonneg_left ((d.stage t n).error_bound _ _
      (d.stencil t n) (d.archive t n)) (by positivity)) (d.decay t)

include d in
theorem complete (inputs : Execution.Trials F)
    (use : ∀ t, F.issued t → ∀ n, (inputs t n).available)
    (issue : ∀ t, F.liftCandidate t → (∀ n, (inputs t n).available) → F.issued t)
    (limits : F.Limits) : F.Conclusion :=
  F.sameFamily limits (Execution.admission F inputs use issue) d.work

end Record
end
end D0.Independent
