import Descent

/-! Any three public questions prevent even a positive probability of a finite stop at the start. -/
set_option autoImplicit false
noncomputable section
open Relation Finset Filter Topology MeasureTheory
namespace D0Audit.Splitter.Board.Retention

variable {H Ω : Type} {D : Device Addr H} {t p : ℝ} (A : Bench D t p)
    (law : ∀ h i, D.out h i = ‖D.amp h i‖ ^ 2) {s : H} {i j k : Addr}

def transfer (k j : Addr) (d : ℝ) : Vector :=
  fun a => if a = k then posAmp d else if a = j then posAmp (1 - d) else 0

theorem transfer_unit (kj : k ≠ j) {d : ℝ} (lo : 0 ≤ d) (hi : d ≤ 1) :
    energy univ (transfer k j d) = 1 := by
  have form (a : Addr) : sq (transfer k j d a) =
      (if k = a then d else 0) + (if j = a then 1-d else 0) := by
    by_cases ak : a = k
    · subst a
      simp [transfer,kj.symm,sq_posAmp lo]
    by_cases aj : a = j
    · subst a
      simp [transfer,kj,kj.symm,sq_posAmp (sub_nonneg.mpr hi)]
    simp [transfer,ak,aj,Ne.symm ak,Ne.symm aj]
  simp [energy,form,sum_add_distrib]

include law in
theorem small_positive (init : D.amp s = start) (ik : i ≠ k) (jk : j ≠ k) (ij : i ≠ j)
    (i0 : i ≠ 0) {ε : ℝ} (pos : 0 < ε) :
    ∃ h, Follows A i s h ∧ 0 < D.out h k ∧ D.out h k < ε := by
  let d := min ε 1 / 2
  have lo : 0 < d := half_pos (lt_min pos zero_lt_one)
  have hi : d ≤ 1 := by unfold d; linarith [min_le_right ε 1]
  have lt : d < ε := by unfold d; linarith [min_le_left ε 1]
  have idle : transfer k j d i = D.amp s i := by simp [transfer,ik,ij,BoardControl.basis init,i0]
  obtain ⟨u,leg,amp⟩ := steer A s i _ idle (transfer_unit jk.symm lo.le hi)
  have lim : Tendsto (fun n => D.out (u n) k) atTop (𝓝 d) := by
    have eq : ‖transfer k j d k‖ ^ 2 = d := by
      change sq _ = _
      simp [transfer,sq_posAmp lo.le]
    simp_rw [law]
    convert (amp k).norm.pow 2 using 1
    rw [eq]
  obtain ⟨n,run,l,r⟩ := (leg.and ((lim.eventually (lt_mem_nhds lo)).and
    (lim.eventually (gt_mem_nhds lt)))).exists
  exact ⟨_,run,l,r⟩

variable [MeasurableSpace Ω] {μ : Measure Ω} [IsProbabilityMeasure μ] (R : D.Protocol μ)

include law in
theorem empty_part (init : D.amp s = start)
    (ri : Recover R A i) (rj : Recover R A j) (rk : Recover R A k)
    (ik : i ≠ k) (jk : j ≠ k) (ij : i ≠ j) (i0 : i ≠ 0) (j0 : j ≠ 0)
    (n : ℕ) {E : Set Ω} (good : E ⊆ R.stopped s n ∩ hit R s 0) (me : MeasurableSet E) :
    μ.real E = 0 := by
  apply le_antisymm _ measureReal_nonneg
  by_contra! pos
  obtain ⟨h,_,live,low⟩ := small_positive A law init ik jk ij i0 (half_pos pos)
  obtain ⟨g,run,li,lj,tiny⟩ := split_towards A law h ik.symm jk.symm ij
    (b := 1/2) (by linarith) (half_pos pos)
  have qi := vanishes R law init ri rj rk ik jk ij i0 j0 n good me g li
  have qj := vanishes R law init rj ri rk jk ik ij.symm j0 i0 n good me g lj
  linarith [unchanged law run,(part_bounds R E g k).2,slack R me g ik jk ij]

include law in
theorem no_stop (init : D.amp s = start)
    (ri : Recover R A i) (rj : Recover R A j) (rk : Recover R A k)
    (ik : i ≠ k) (jk : j ≠ k) (ij : i ≠ j) (i0 : i ≠ 0) (j0 : j ≠ 0)
    (n : ℕ) : μ (R.stopped s n) = 0 := by
  have full := measureReal_inter_add_diff (show MeasurableSet (hit R s 0) from R.event s 0)
    (measure_ne_top μ (R.stopped s n))
  have yes : μ.real (hit R s 0) = 1 := by rw [freq,law,init]; simp [start]
  have miss : μ.real (hit R s 0)ᶜ = 0 := by
    rw [measureReal_compl (show MeasurableSet (hit R s 0) from R.event s 0),yes,probReal_univ,sub_self]
  have zero := measureReal_mono_null (Set.diff_subset_compl (R.stopped s n) _) miss
  have no := empty_part A law R init ri rj rk ik jk ij i0 j0 n (Set.Subset.refl _)
    ((R.measurable s n).inter (R.event s 0))
  rw [no,zero,add_zero] at full
  exact (measureReal_eq_zero_iff (measure_ne_top μ _)).mp full.symm

include law in
/-- The three addresses can include or exclude the start address. -/
theorem three_zero (init : D.amp s = start)
    (ri : Recover R A i) (rj : Recover R A j) (rk : Recover R A k)
    (ij : i ≠ j) (ik : i ≠ k) (jk : j ≠ k) :
    μ (⋃ n, R.stopped s n) = 0 := by
  apply measure_iUnion_null
  intro n
  by_cases a : i = 0
  · subst i
    exact no_stop A law R init rj rk ri ij.symm ik.symm jk ij.symm ik.symm n
  by_cases b : j = 0
  · subst j
    exact no_stop A law R init ri rk rj ij jk.symm ik ij jk.symm n
  exact no_stop A law R init ri rj rk ik jk ij a b n

include law in
theorem no_three (init : D.amp s = start) (stop : R.Finishes s)
    (ri : Recover R A i) (rj : Recover R A j) (rk : Recover R A k)
    (ij : i ≠ j) (ik : i ≠ k) (jk : j ≠ k) : False := by
  exact zero_ne_one ((three_zero A law R init ri rj rk ij ik jk).symm.trans stop)

end D0Audit.Splitter.Board.Retention
