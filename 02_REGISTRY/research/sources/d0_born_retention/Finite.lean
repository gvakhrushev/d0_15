import Tree

/-! A positive observable recovery error on a fixed finite menu, including a triple that omits zero. -/
set_option autoImplicit false
noncomputable section
open Relation Finset Filter Topology MeasureTheory
namespace D0Audit.Splitter.Board.Retention

variable {H : Type} {D : Device Addr H} {t p η β : ℝ} (A : Bench D t p)
    (law : ∀ h i, D.out h i = ‖D.amp h i‖ ^ 2) {s : H} {i j k : Addr} {n m : ℕ}

def Falsifier (K : Finset Addr) (s : H) (n m : ℕ) (η β : ℝ) :=
  ∃ L : List (Probe H), L.length + 4 ≤ 6*2^m ∧ (∀ z ∈ L, Allowed A s K z) ∧
    ∀ (Ω : Type) [MeasurableSpace Ω] (μ : Measure Ω) [IsProbabilityMeasure μ]
      (R : D.Protocol μ), β ≤ μ.real (R.stopped s n) → ∃ z ∈ L, ¬ Pass R η z

include law in
theorem start_part (init : D.amp s = start) {Ω : Type} [MeasurableSpace Ω]
    {μ : Measure Ω} [IsProbabilityMeasure μ] (R : D.Protocol μ) (n : ℕ) :
    μ.real (R.stopped s n ∩ hit R s 0) = μ.real (R.stopped s n) := by
  have full := measureReal_inter_add_diff (show MeasurableSet (hit R s 0) from R.event s 0)
    (measure_ne_top μ (R.stopped s n))
  have yes : μ.real (hit R s 0) = 1 := by rw [freq,law,init]; simp [start]
  have miss : μ.real (hit R s 0)ᶜ = 0 := by
    rw [measureReal_compl (show MeasurableSet (hit R s 0) from R.event s 0),yes,probReal_univ,sub_self]
  have zero := measureReal_mono_null (Set.diff_subset_compl (R.stopped s n) _) miss
  rwa [zero,add_zero] at full

include law in
theorem two_lists (K : Finset Addr) (init : D.amp s = start)
    (hi : i ∈ K) (hj : j ∈ K) (hk : k ∈ K)
    (ik : i ≠ k) (jk : j ≠ k) (ij : i ≠ j) (i0 : i ≠ 0) (j0 : j ≠ 0)
    (depth : (1:ℝ)/2 ≤ 2^m * halfCell n ^ 2) (pos : 0 ≤ η) (unit : η < 1)
    (gap : (6*2^m-3)*η < β) : Falsifier A K s n m η β := by
  let δ := (β - (6*2^m-3)*η)/(2*2^m)
  have delta : 0 < δ := div_pos (sub_pos.mpr gap) (by positivity)
  have exact_gap : 2*cost η δ m + η + 2*δ = β := by
    have z : 2*2^m*δ = β - (6*2^m-3)*η :=
      mul_div_cancel₀ _ (by positivity : (2:ℝ)*2^m ≠ 0)
    rw [cost_formula]
    linarith
  obtain ⟨h,v,fst,snd,li,lj,tiny,last⟩ :=
    begin_probe A law init ik jk ij i0 pos unit delta
  have here := reach_next A (reach_next A .refl fst) snd
  have plans := build_list A law K init n pos delta k hk m
  obtain ⟨L,ll,al,l⟩ := plans i j hi hj ik jk ij i0 j0 h (by linarith) li
  obtain ⟨M,lm,am,r⟩ := plans j i hj hi jk ik ij.symm j0 i0 h (by linarith) lj
  refine ⟨L ++ M,?_,?_,?_⟩
  · rw [List.length_append]
    omega
  · intro z ok
    exact (List.mem_append.mp ok).elim (al here z) (am here z)
  intro Ω inst μ prob R stop
  by_contra! good
  let E := R.stopped s n ∩ hit R s 0
  have me : MeasurableSet E := (R.measurable s n).inter (R.event s 0)
  have mass : β ≤ μ.real E := stop.trans_eq (start_part law init R n).symm
  have left := l Ω μ R (fun z e => good z (by simp [e])) E me (Set.Subset.refl _)
  have right := r Ω μ R (fun z e => good z (by simp [e])) E me (Set.Subset.refl _)
  linarith only [mass,left,right,tiny,last,(part_bounds R E h k).2,slack R me h ik jk ij,exact_gap]

include law in
/-- The list depends on the experiment, n, β and η. Its quantifier
precedes the hidden space, the specific reader and all decoding tables. -/
theorem finite_three (init : D.amp s = start) (ij : i ≠ j) (ik : i ≠ k) (jk : j ≠ k)
    (depth : (1:ℝ)/2 ≤ 2^m * halfCell n ^ 2) (pos : 0 ≤ η) (unit : η < 1)
    (gap : (6*2^m-3)*η < β) : Falsifier A {i,j,k} s n m η β := by
  by_cases a : i = 0
  · subst i
    exact two_lists A law _ init (i := j) (j := k) (k := 0) (by simp) (by simp) (by simp)
      ij.symm ik.symm jk ij.symm ik.symm depth pos unit gap
  by_cases b : j = 0
  · subst j
    exact two_lists A law _ init (i := i) (j := k) (k := 0) (by simp) (by simp) (by simp)
      ij jk.symm ik ij jk.symm depth pos unit gap
  exact two_lists A law _ init (i := i) (j := j) (k := k) (by simp) (by simp) (by simp)
    ik jk ij a b depth pos unit gap

end D0Audit.Splitter.Board.Retention
