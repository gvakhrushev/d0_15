import D0.Condensed.SectionResidual

/- An audit of the literal quantifiers of RowReadout. A fixed harmonic row
and any preselected cutoff still allow the unknown residual to be encoded
in an unregulated input budget. This construction is NOT a physical readout. -/

noncomputable section
namespace Audit.FixedRow
open Filter Topology D0.GRClosure D0.Condensed.SectionOperator

def a (j : ℕ) : ℝ := 1 / ((j : ℝ) + 1)

def amplitude (s : Stage) (k : ℕ) : ℝ :=
  ((k : ℝ) + 1) * ‖s.normalized - s.pull‖

theorem pos_amp (s : Stage) (k : ℕ) : 0 ≤ amplitude s k := by
  unfold amplitude
  positivity

theorem exact_scale (s : Stage) (k : ℕ) :
    a k * amplitude s k = ‖s.normalized - s.pull‖ := by
  unfold a amplitude
  have hk : (k : ℝ) + 1 ≠ 0 := by positivity
  field_simp

def spike (D : ℝ) (k j : ℕ) : ℝ := if j = k then D else 0

theorem spike_bound {D : ℝ} (hD : 0 ≤ D) (k : ℕ) {p : ℝ} (hp : 0 < p) :
    Bound p (D ^ p) (spike D k) := by
  intro n
  have hsum : (∑ j ∈ Finset.range n, |spike D k j| ^ p) =
      ∑ j ∈ Finset.range n, if j = k then D ^ p else (0 : ℝ) := by
    apply Finset.sum_congr rfl
    intro j hj
    by_cases h : j = k
    · simp [spike,h,abs_of_nonneg hD]
    · simp [spike,h,Real.zero_rpow hp.ne']
  rw [hsum, Finset.sum_ite_eq']
  split
  · exact le_rfl
  · exact Real.rpow_nonneg hD _

theorem tail_eq (D : ℝ) (k : ℕ) :
    (∑' j, a j * spike D k j) - ∑ j ∈ Finset.range k, a j * spike D k j = a k * D := by
  have z (j : ℕ) (h : j ≠ k) : a j * spike D k j = 0 := by simp [spike,h]
  rw [tsum_eq_single k z, Finset.sum_eq_zero (fun j hj => z j (Finset.mem_range.mp hj).ne)]
  simp [spike]

/-- A constant input works for every unit variation, independent of its direction. -/
def supply (s : Stage) (k : ℕ) {p : ℝ} (hp : 0 < p) (D : ℝ) (hD : 0 ≤ D)
    (h : ‖s.normalized - s.pull‖ ≤ a k * D) : RowReadout s p where
  a := a
  cut := k
  budget := D ^ p
  nonnegative := Real.rpow_nonneg hD p
  tail := a k
  decay := tendsto_one_div_add_atTop_nhds_zero_nat
  bound := by
    intro j hj
    unfold a
    rw [abs_of_pos (by positivity)]
    exact one_div_le_one_div_of_le (by positivity) (by exact_mod_cast Nat.add_le_add_right hj 1)
  read := by
    intro v hv
    refine ⟨spike D k, spike_bound hD k hp, ?_⟩
    have h0 : 0 ≤ a k * D := (norm_nonneg _).trans h
    rw [tail_eq, abs_of_nonneg h0, ← Real.norm_eq_abs]
    apply le_trans _ h
    simpa only [hv,mul_one] using (s.normalized - s.pull).le_opNorm v

/-- If the coefficient row, the cutoff and a radius D are specified externally,
the abstract existence condition tests exactly one operator-norm inequality. -/
theorem fixed_radius_iff (s : Stage) (k : ℕ) {p : ℝ} (hp : 0 < p) (h1 : p ≤ 1)
    {D : ℝ} (hD : 0 ≤ D) :
    (∃ r : RowReadout s p, r.a = a ∧ r.cut = k ∧ r.tail = a k ∧ r.budget = D ^ p) ↔
    ‖s.normalized - s.pull‖ ≤ a k * D := by
  constructor
  · rintro ⟨r,_,_,ht,hb⟩
    have h := r.norm_le hp h1
    rwa [ht, hb, Real.rpow_rpow_inv hD hp.ne'] at h
  · intro h
    exact ⟨supply s k hp D hD h, rfl,rfl,rfl,rfl⟩

def record (s : Stage) (k : ℕ) {p : ℝ} (hp : 0 < p) : RowReadout s p :=
  supply s k hp (amplitude s k) (pos_amp s k) (exact_scale s k).ge

theorem exact_budget (s : Stage) (k : ℕ) {p : ℝ} (hp : 0 < p) :
    (record s k hp).tail * (record s k hp).budget ^ p⁻¹ = ‖s.normalized - s.pull‖ := by
  change a k * (amplitude s k ^ p) ^ p⁻¹ = _
  rw [Real.rpow_rpow_inv (pos_amp s k) hp.ne', exact_scale]

variable {E P : Type} (F : CoreFamily E P)

theorem work_iff_fixed_row {p : ℝ} (hp : 0 < p) (h1 : p ≤ 1)
    (N : F.Tape → ℕ → ℕ) :
    F.Work ↔
       (∀ t n, 0 < (F.stage t n).gain) ∧
       (∀ t n, Function.RightInverse (F.stage t n).lift (F.stage t n).project) ∧
       ∃ r : ∀ t n, RowReadout (F.stage t n) p,
         (∀ t n, (r t n).a = a ∧ (r t n).cut = N t n ∧ (r t n).tail = a (N t n)) ∧
         (∀ t, Tendsto (fun n => (1 + ‖(F.stage t n).lift‖) *
           ((r t n).tail * (r t n).budget ^ p⁻¹)) atTop (𝓝 0)) := by
  constructor
  · intro w
    refine ⟨w.positive, w.right, fun t n => record (F.stage t n) (N t n) hp,
      fun _ _ => ⟨rfl,rfl,rfl⟩, ?_⟩
    intro t
    simp only [exact_budget]
    exact w.residual t
  · rintro ⟨hpos,hright,r,_,hrate⟩
    exact work_of_row_error hp h1 hpos hright r hrate

#print axioms work_iff_fixed_row
#print axioms fixed_radius_iff
#print axioms tail_eq
#print axioms exact_budget
end Audit.FixedRow
