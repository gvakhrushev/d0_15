import Trials

/-!
Any tested prefix can be the starting point of a later comparison.
Stop at the first high value, or never. No extra reserve per stop,
common horizon, independent draws or convergence of frequencies.
-/
noncomputable section
namespace D0.Origin.Sequence
open D0.ScenePrice D0.Bias D0.Stationary D0.Far
open D0.Foundation.EndogenousActionQuantum D0.Foundation.VerifiabilityNecessity
open MeasureTheory Filter
open scoped Topology

abbrev Process (s : Zone) := (d : ℕ) → Orders d s → ℝ

variable {Ω : Type} [MeasurableSpace Ω] {μ : Measure Ω} [IsProbabilityMeasure μ]
  {P : VerificationProtocol} {p r k : ℝ} {s : Zone}
  {H : HistoryBook μ s} {D : ProspectiveDynamics} {x : Run D Ω} {Y : Ω → Ω}
  {b : Process s} {a : ℝ}

def funded (r : ℝ) (b : Process s) :=
  (∀ d u, 0 ≤ b d u) ∧
  ∀ d u, ∑ e, weight r 1 (arriving d s u) e * b (d+1) (attach d s u e) ≤ b d u

def within (H : HistoryBook μ s) (b : Process s) (a : ℝ) (d : ℕ) (u : Orders d s) (n : ℕ) :=
  {y | y ∈ (H.frame d).named s u ∧ ∃ j, d ≤ j ∧ j < d+n ∧
    ∃ w, y ∈ (H.frame j).named s w ∧ a ≤ b j w}

def ever (H : HistoryBook μ s) (b : Process s) (a : ℝ) (d : ℕ) (u : Orders d s) :=
  {y | y ∈ (H.frame d).named s u ∧ ∃ j ≥ d, ∃ w, y ∈ (H.frame j).named s w ∧ a ≤ b j w}

omit [IsProbabilityMeasure μ] in
theorem later {d : ℕ} {u : Orders d s} (miss : b d u < a) (n : ℕ) :
    within H b a d u (n+1) ⊆ ⋃ e, within H b a (d+1) (attach d s u e) n := by
  rintro y ⟨hit,j,le,lt,w,which,win⟩
  have ne : d ≠ j := by
    rintro rfl
    have eq : (⟨s,u⟩ : Item d) = ⟨s,w⟩ := Eq.trans (Eq.symm hit) which
    have uw := eq_of_heq (Sigma.mk.inj eq).2
    exact miss.not_ge (uw.symm ▸ win)
  rw [H.extend, Set.mem_iUnion] at hit
  obtain ⟨e,yes⟩ := hit
  exact Set.mem_iUnion.mpr ⟨e,yes,j,by omega,by omega,w,which,win⟩

theorem branching (h : Scale p r k) (fair : H.Fair) (d : ℕ) (u : Orders d s)
    (e : Orders 1 (arriving d s u)) :
    H.value (d+1) (attach d s u e) = H.value d u * weight r 1 (arriving d s u) e := by
  rw [H.from_swaps h fair,H.from_swaps h fair,H.same]
  unfold D0.Bias.weight
  rw [complete,pow_one,pow_succ]
  have posr : 0 < r := by linarith [h.left]
  have h1 := (amp_pos h (arriving d s u)).ne'
  have h2 := (amp_pos h s).ne'
  field_simp

theorem before (h : Scale p r k) (fair : H.Fair) (ok : funded r b) (pos : 0 < a)
    (n d : ℕ) (u : Orders d s) :
    a * μ.real (within H b a d u n) ≤ H.value d u * b d u := by
  induction n generalizing d with
  | zero =>
    have empty : within H b a d u 0 = ∅ := by
      apply Set.eq_empty_of_forall_notMem
      rintro y ⟨_,j,le,lt,_⟩
      omega
    rw [empty,measureReal_empty,mul_zero]
    exact mul_nonneg measureReal_nonneg (ok.1 d u)
  | succ n ih =>
    by_cases high : a ≤ b d u
    · rw [mul_comm]
      exact mul_le_mul (measureReal_mono (fun _ e => e.1)) high pos.le measureReal_nonneg
    let E (e : Orders 1 (arriving d s u)) := within H b a (d+1) (attach d s u e) n
    have cover : μ.real (within H b a d u (n+1)) ≤ ∑ e, μ.real (E e) :=
      (measureReal_mono (later (lt_of_not_ge high) n)).trans (measureReal_iUnion_fintype_le E)
    apply (mul_le_mul_of_nonneg_left cover pos.le).trans
    apply le_trans _ (mul_le_mul_of_nonneg_left (ok.2 d u) measureReal_nonneg)
    rw [Finset.mul_sum,Finset.mul_sum]
    refine Finset.sum_le_sum fun e _ => ?_
    have step := ih _ (attach d s u e)
    rw [branching h fair,mul_assoc] at step
    exact step

theorem maximal (h : Scale p r k) (fair : H.Fair) (ok : funded r b) (pos : 0 < a)
    (d : ℕ) (u : Orders d s) :
    a * μ.real (ever H b a d u) ≤ H.value d u * b d u := by
  have chain : Monotone (within H b a d u) := by
    rintro n m le y ⟨hit,j,lo,hi,yes⟩
    exact ⟨hit,j,lo,by omega,yes⟩
  have union : ever H b a d u = ⋃ n, within H b a d u n := by
    ext y
    rw [Set.mem_iUnion]
    constructor
    · rintro ⟨hit,j,lo,yes⟩
      exact ⟨j+1,hit,j,lo,by omega,yes⟩
    · rintro ⟨_,hit,j,lo,_,yes⟩
      exact ⟨hit,j,lo,yes⟩
  rw [union]
  have lim : Tendsto (fun n => μ.real (within H b a d u n)) atTop
      (𝓝 (μ.real (⋃ n, within H b a d u n))) :=
    (ENNReal.tendsto_toReal (measure_ne_top μ _)).comp (tendsto_measure_iUnion_atTop chain)
  exact le_of_tendsto (lim.const_mul a) (Eventually.of_forall fun n => before h fair ok pos n d u)

theorem bounded (h : Scale p r k) (fair : H.Fair) (ok : funded r b)
    (d : ℕ) (u : Orders d s) :
    ∀ᵐ y ∂μ, y ∈ (H.frame d).named s u → ∃ B : ℝ,
      ∀ j ≥ d, ∀ w, y ∈ (H.frame j).named s w → b j w ≤ B := by
  let bad := {y | ¬(y ∈ (H.frame d).named s u → ∃ B : ℝ,
      ∀ j ≥ d, ∀ w, y ∈ (H.frame j).named s w → b j w ≤ B)}
  have contained (a : ℝ) : bad ⊆ ever H b a d u := by
    intro y no
    change ¬(_ → ∃ B : ℝ, ∀ j ≥ d, ∀ w, y ∈ (H.frame j).named s w → b j w ≤ B) at no
    push Not at no
    obtain ⟨j,lo,w,yes,win⟩ := no.2 a
    exact ⟨no.1,j,lo,w,yes,win.le⟩
  apply ae_iff.mpr
  change μ bad = 0
  apply (measureReal_eq_zero_iff (measure_ne_top μ bad)).mp
  by_contra ne
  have pos := lt_of_le_of_ne measureReal_nonneg (Ne.symm ne)
  let a := (H.value d u * b d u + 1) / μ.real bad
  have den : 0 < a := div_pos (by
    have := mul_nonneg (show 0 ≤ H.value d u from measureReal_nonneg) (ok.1 d u)
    linarith) pos
  have large := (mul_le_mul_of_nonneg_left (measureReal_mono (contained a)) den.le).trans
    (maximal h fair ok den d u)
  unfold a at large
  rw [div_mul_cancel₀ _ pos.ne'] at large
  linarith

#print axioms D0.Origin.Sequence.later
#print axioms D0.Origin.Sequence.branching
#print axioms D0.Origin.Sequence.before
#print axioms D0.Origin.Sequence.maximal
#print axioms D0.Origin.Sequence.bounded
end D0.Origin.Sequence
