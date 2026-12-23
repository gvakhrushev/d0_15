import D0M1Device

/-!
The actual signed count for every copy and every probe. Coordinates are on the
section of the 32 internal equations. The field chart has 42 directions. At the
four wave centres only its first covector component may be nonzero.
-/
namespace D0.M1Test
open D0.GRFinish
open Filter Topology

noncomputable section

abbrev Chart := Fin 42 → ℝ
abbrev Bank (n : ℕ) := Fin (n+1) → Fin 74 → ℝ

def gain (n : ℕ) : ℝ := (n : ℝ) + 1
theorem gain_pos (n : ℕ) : 0 < gain n := by unfold gain; positivity

def col (i : Fin 42) : Fin 74 := ⟨i.val,by omega⟩

def project (n : ℕ) : Bank n →L[ℝ] Chart :=
  ContinuousLinearMap.pi fun i =>
    (gain n)⁻¹ • ∑ c : Fin (n+1),
      (ContinuousLinearMap.proj (R := ℝ) (φ := fun _ : Fin 74 => ℝ) (col i)).comp
      (ContinuousLinearMap.proj (R := ℝ) (φ := fun _ : Fin (n+1) => Fin 74 → ℝ) c)

def lift (n : ℕ) : Chart →L[ℝ] Bank n :=
  ContinuousLinearMap.pi fun _ => ContinuousLinearMap.pi fun i =>
    if h : i.val < 42 then
      ContinuousLinearMap.proj (R := ℝ) (φ := fun _ : Fin 42 => ℝ) ⟨i.val,h⟩
    else 0

theorem project_eval (n : ℕ) (v : Bank n) (i : Fin 42) :
    project n v i = (gain n)⁻¹ * ∑ c, v c (col i) := by
  simp [project]

theorem right (n : ℕ) : Function.RightInverse (lift n) (project n) := by
  intro w
  ext i
  rw [project_eval]
  have single (c : Fin (n+1)) : lift n w c (col i) = w i := by
    simp [lift, col, i.isLt]
  simp only [single, Finset.sum_const, Finset.card_univ, Fintype.card_fin, nsmul_eq_mul,
    Nat.cast_add, Nat.cast_one]
  exact inv_mul_cancel_left₀ (gain_pos n).ne' (w i)

/-- A signed finite difference of two actually recorded costs, per copy. -/
def contrast (a : Setup) (x : Pair) (i : Fin 74) : ℝ :=
  (ticks a x i true : ℝ) - (ticks a x i false : ℝ)

def amount (a : Setup) (x : Pair) : ℝ := contrast a x 0
def defect (x : Pair) : ℝ := (x.1.toNat : ℝ) - (x.2.toNat : ℝ)

theorem contrast_off (a : Setup) (x : Pair) {i : Fin 74} (h : i ≠ 0) :
    contrast a x i = 0 := by
  have b : (i == 0) = false := by simpa using h
  simp [contrast, ticks, flag, b]

theorem amount_eq (a : Setup) (e : a.reread = false) (x : Pair) :
    amount a x = defect x := by
  simp [amount, contrast, ticks, flag, defect, e]

theorem defect_zero (x : Pair) : defect x = 0 ↔ x.1 = x.2 := by
  rcases x with ⟨b,c⟩
  cases b <;> cases c <;> norm_num [defect]

def component (d : ℝ) : Chart →L[ℝ] ℝ :=
  d • ContinuousLinearMap.proj (R := ℝ) (φ := fun _ : Fin 42 => ℝ) (0 : Fin 42)

@[simp] theorem component_apply (d : ℝ) (v : Chart) : component d v = d * v 0 := rfl

theorem component_zero (d : ℝ) : component d = 0 ↔ d = 0 := by
  constructor
  · intro h
    simpa using DFunLike.congr_fun h (fun _ => (1:ℝ))
  · rintro rfl
    simp [component]

def measured (a : Setup) (x : Pair) (n : ℕ) : Bank n →L[ℝ] ℝ :=
  gain n • ((component (amount a x)).comp (project n))

/-- The operator is the sum of the recorded contrasts, without a choice
of scale after looking at the field. -/
theorem all_columns (a : Setup) (x : Pair) (n : ℕ) (v : Bank n) (h : History) :
    measured a x n v = ∑ c : Fin (n+1), ∑ i : Fin 74,
      (meter.action h (⟨a,x,n,c,i,true⟩ :: h) -
       meter.action h (⟨a,x,n,c,i,false⟩ :: h)) * v c i := by
  have only0 (c : Fin (n+1)) :
      (∑ i : Fin 74, contrast a x i * v c i) = amount a x * v c 0 := by
    rw [Finset.sum_eq_single (0 : Fin 74)]
    · rfl
    · intro i _ hi
      rw [contrast_off a x hi, zero_mul]
    · simp
  simp only [meter_exact]
  change measured a x n v = ∑ c : Fin (n+1), ∑ i : Fin 74, contrast a x i * v c i
  simp only [only0, ← Finset.mul_sum, measured, ContinuousLinearMap.smul_apply,
    ContinuousLinearMap.comp_apply, component_apply, project_eval, smul_eq_mul]
  change gain n * (amount a x * ((gain n)⁻¹ * ∑ c, v c 0)) = _
  rw [mul_left_comm, mul_inv_cancel_left₀ (gain_pos n).ne']

def station (a : Setup) (x : Pair) (n : ℕ) : Stage where
  V := Bank n
  W := Chart
  gain := gain n
  paid := measured a x n
  source := component (defect x)
  project := project n
  lift := lift n

theorem normalized (a : Setup) (x : Pair) (n : ℕ) :
    (station a x n).normalized = (component (amount a x)).comp (project n) := by
  change (gain n)⁻¹ • (gain n • _) = _
  exact inv_smul_smul₀ (gain_pos n).ne' _

/-- Polarization of the transverse quadratic part. Its mixed coefficient
equals the nonzero curvature component, in the frame of the wave calculation. -/
def profile (x : Pair) (u v : ℝ) : ℝ :=
  2*u*v + (3/32) * (x.1.toNat : ℝ) * u^2

def mixed (x : Pair) : ℝ :=
  profile x 1 1 - profile x 1 0 - profile x 0 1 + profile x 0 0

theorem mixed_ne (x : Pair) : mixed x ≠ 0 := by
  have e : mixed x = 2 := by unfold mixed profile; ring
  rw [e]
  norm_num

def family (a : Setup) : Family where
  Tape := Pair
  Field := Pair
  issued x := deliver a x = true
  liftCandidate _ := True
  tends t x := t = x
  curved x := mixed x ≠ 0
  equation x i := component (defect x) (Pi.single i 1) = 0
  extraCopies _ n := n
  question x _ _ i s := reading a x i s
  stage := station a

theorem solves_iff (a : Setup) (x : Pair) : (family a).solves x ↔ x.1 = x.2 := by
  constructor
  · intro h
    have z : component (defect x) (Pi.single 0 1) = 0 := h 0
    apply (defect_zero x).mp
    simpa using z
  · intro h i
    change component (defect x) (Pi.single i 1) = 0
    rw [(component_zero _).mpr ((defect_zero x).mpr h)]
    rfl

/-- The full price is read at the actual gain. A persistent defect of any
magnitude, on any one coordinate, cannot be concealed on the refining bank. -/
theorem small_iff (a : Setup) (x : Pair) (d : ℝ) :
    (family a).small x (fun n => (component d).comp (project n)) ↔ d = 0 := by
  constructor
  · intro h
    have top : Tendsto (fun _ : ℕ => ‖component d‖) atTop (𝓝 0) := by
      refine squeeze_zero (fun _ => norm_nonneg _) (fun n => ?_) h
      have eq : ((component d).comp (project n)).comp (lift n) = component d :=
        ContinuousLinearMap.ext fun w => congrArg (component d) (right n w)
      calc
        ‖component d‖ = ‖((component d).comp (project n)).comp (lift n)‖ :=
          congrArg norm eq.symm
        _ ≤ ‖(component d).comp (project n)‖ * ‖lift n‖ :=
          ContinuousLinearMap.opNorm_comp_le _ _
        _ ≤ (1 + ‖lift n‖) * ‖(component d).comp (project n)‖ := by
          rw [mul_comm]
          exact mul_le_mul_of_nonneg_right (by simp) (norm_nonneg _)
    exact (component_zero d).mp (norm_eq_zero.mp (tendsto_nhds_unique tendsto_const_nhds top))
  · rintro rfl
    unfold Family.small
    simp only [(component_zero 0).mpr rfl, ContinuousLinearMap.zero_comp, norm_zero, mul_zero]
    exact tendsto_const_nhds

theorem stationary_iff (a : Setup) (x : Pair) :
    (family a).stationary x ↔ amount a x = 0 := by
  have eq : (fun n => (station a x n).normalized) =
      fun n => (component (amount a x)).comp (project n) := funext (normalized a x)
  change (family a).small x (fun n => (station a x n).normalized) ↔ _
  rw [eq]
  exact small_iff a x (amount a x)

theorem work_iff (a : Setup) :
    (family a).Work ↔ ∀ x, amount a x = defect x := by
  have eq (x : Pair) :
      (fun n => (station a x n).normalized - (station a x n).pull) =
      fun n => (component (amount a x - defect x)).comp (project n) := by
    funext n
    rw [normalized]
    change _ - (component (defect x)).comp (project n) = _
    ext v
    simp only [ContinuousLinearMap.sub_apply, ContinuousLinearMap.comp_apply,
      component_apply, sub_mul]
  constructor
  · intro w x
    have r := w.residual x
    change (family a).small x (fun n => (station a x n).normalized - (station a x n).pull) at r
    rw [eq] at r
    exact sub_eq_zero.mp ((small_iff a x _).mp r)
  · intro e
    refine ⟨fun _ n => gain_pos n, fun _ n => right n, ?_⟩
    intro x
    change (family a).small x (fun n => (station a x n).normalized - (station a x n).pull)
    rw [eq]
    exact (small_iff a x _).mpr (sub_eq_zero.mpr (e x))

end
end D0.M1Test
