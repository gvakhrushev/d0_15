import Answers

/-! Two uses of the reachable set. Neither is a continuity assumption on the hidden record. -/
set_option autoImplicit false
noncomputable section
open Relation Finset Filter Topology MeasureTheory
namespace D0Audit.Splitter.Board.Retention

variable {H : Type} {D : Device Addr H} {t p : ℝ} (A : Bench D t p)
    (law : ∀ h i, D.out h i = ‖D.amp h i‖ ^ 2)
    {i j k : Addr} {h s : H}

def peak (D : Device Addr H) (h : H) (i k : Addr) : Vector :=
  fun a => if a = i then D.amp h i else if a = k then posAmp (1 - D.out h i) else 0

include law in
theorem peak_unit (h : H) (ik : i ≠ k) : energy univ (peak D h i k) = 1 := by
  have form (a : Addr) : sq (peak D h i k a) =
      (if i = a then D.out h i else 0) + (if k = a then 1 - D.out h i else 0) := by
    by_cases ai : a = i
    · subst a
      simp [peak,ik.symm,law,sq]
    by_cases ak : a = k
    · subst a
      simp [peak,ik,ik.symm,sq_posAmp (sub_nonneg.mpr (D.prob h i).2)]
    simp [peak,ai,ak,Ne.symm ai,Ne.symm ak]
  simp [energy,form,sum_add_distrib]

theorem peak_near (init : D.amp s = start) (h : H) (i0 : i ≠ 0)
    (n : ℕ) (small : D.out h i < halfCell n ^ 2)
    (at_i : D.out h i = ‖D.amp h i‖ ^ 2) (a : Addr) :
    dist (peak D h i 0 a) (D.amp s a) < halfCell n := by
  rw [BoardControl.basis init]
  have r := halfCell_pos n
  by_cases ai : a = i
  · subst a
    simp [peak,i0]
    nlinarith [norm_nonneg (D.amp h i)]
  by_cases az : a = 0
  · subst a
    have t₀ := (D.prob h i).1
    have t₁ := (D.prob h i).2
    have hsq := Real.sq_sqrt (sub_nonneg.mpr t₁)
    have hn := Real.sqrt_nonneg (1-D.out h i)
    have hu : Real.sqrt (1-D.out h i) ≤ 1 := by nlinarith
    have lower : 1 - D.out h i ≤ Real.sqrt (1-D.out h i) := by nlinarith
    simp only [peak,if_neg ai,ite_true,posAmp,dist_eq_norm,← Complex.ofReal_one,
      ← Complex.ofReal_sub,Complex.norm_real,Real.norm_eq_abs]
    rw [abs_lt]
    constructor <;> nlinarith [halfCell_lt n]
  simpa [peak,ai,az] using r

include law in
theorem approach (h : H) (ik : i ≠ k) :
    ∃ u : ℕ → H, (∀ᶠ n in atTop, Follows A i h (u n)) ∧
      (∀ a, Tendsto (fun n => D.amp (u n) a) atTop (𝓝 (peak D h i k a))) ∧
      Tendsto (fun n => D.out (u n) k) atTop (𝓝 (1 - D.out h i)) := by
  obtain ⟨u,leg,amp⟩ := steer A h i _ (by simp [peak]) (peak_unit law h ik)
  refine ⟨u,leg,amp,?_⟩
  have eq : ‖peak D h i k k‖ ^ 2 = 1 - D.out h i := by
    change sq _ = _
    simp [peak,ik.symm,sq_posAmp (sub_nonneg.mpr (D.prob h i).2)]
  simp_rw [law] at eq ⊢
  exact eq ▸ ((amp k).norm.pow 2)

include law in
theorem concentrate (h : H) (ik : i ≠ k)
    (pos : 0 < D.out h i) (small : D.out h i < 1/2) :
    ∃ g, Follows A i h g ∧ 1/2 < D.out g k ∧ 1 < (3/2) * D.out h i + D.out g k := by
  obtain ⟨u,leg,_,lim⟩ := approach A law h ik
  obtain ⟨n,ok,large,gap⟩ := (leg.and
    ((lim.eventually (lt_mem_nhds (show 1/2 < 1 - D.out h i by linarith))).and
     (lim.eventually (lt_mem_nhds (show 1 - (3/2) * D.out h i < 1 - D.out h i by linarith))))).exists
  exact ⟨_,ok,large,by linarith⟩

include law in
theorem near_start (init : D.amp s = start) (h : H) (i0 : i ≠ 0) (n : ℕ)
    (pos : 0 < D.out h i) (small : D.out h i < halfCell n ^ 2) :
    ∃ g, Follows A i h g ∧ D.out h i < D.out g 0 ∧ 1 < 2 * D.out h i + D.out g 0 ∧
      record n (D.amp g) = record n (D.amp s) := by
  obtain ⟨u,leg,amp,lim⟩ := approach A law h i0
  have inside : ∀ᶠ m in atTop, ∀ a, dist (D.amp (u m) a) (D.amp s a) < halfCell n := by
    apply eventually_all.mpr
    intro a
    exact ((amp a).dist tendsto_const_nhds).eventually
      (gt_mem_nhds (peak_near init h i0 n small (law h i) a))
  have r : halfCell n ≤ 1/2 := by
    unfold halfCell
    exact one_div_le_one_div_of_le (by norm_num) (by linarith [one_le_pow₀ (by norm_num : (1:ℝ) ≤ 3) (n := n)])
  obtain ⟨m,ok,cell,large,gap⟩ := (leg.and (inside.and
    ((lim.eventually (lt_mem_nhds (show D.out h i < 1 - D.out h i by
      nlinarith [halfCell_pos n]))).and
     (lim.eventually (lt_mem_nhds (show 1 - 2 * D.out h i < 1 - D.out h i by linarith)))))).exists
  exact ⟨_,ok,large,by linarith,cell_basis (BoardControl.basis init) cell⟩

def halves (D : Device Addr H) (h : H) (k i j : Addr) : Vector :=
  fun a => if a = k then D.amp h k else
    if a = i ∨ a = j then posAmp ((1 - D.out h k)/2) else 0

include law in
theorem halves_unit (h : H) (ki : k ≠ i) (kj : k ≠ j) (ij : i ≠ j) :
    energy univ (halves D h k i j) = 1 := by
  let c := (1 - D.out h k)/2
  have nonneg : 0 ≤ (1 - D.out h k)/2 := by linarith [(D.prob h k).2]
  have form (a : Addr) : sq (halves D h k i j a) =
      (if k = a then D.out h k else 0) + (if i = a then c else 0) + (if j = a then c else 0) := by
    by_cases ak : a = k
    · subst a
      simp [halves,ki.symm,kj.symm,law,sq]
    by_cases ai : a = i
    · subst a
      simp [halves,ki,ki.symm,ij.symm,sq_posAmp nonneg,c]
    by_cases aj : a = j
    · subst a
      simp [halves,kj,kj.symm,ij,sq_posAmp nonneg,c]
    simp [halves,ak,ai,aj,Ne.symm ak,Ne.symm ai,Ne.symm aj]
  simp only [energy,form,sum_add_distrib,sum_ite_eq,mem_univ,ite_true,c]
  ring

include law in
theorem split_towards (h : H) (ki : k ≠ i) (kj : k ≠ j) (ij : i ≠ j)
    {b δ : ℝ} (room : (1 - D.out h k)/2 < b) (pos : 0 < δ) :
    ∃ g, Follows A k h g ∧ D.out g i < b ∧ D.out g j < b ∧
      1 - D.out g i - D.out g j - D.out g k < δ := by
  obtain ⟨u,leg,amp⟩ := steer A h k _ (by simp [halves]) (halves_unit law h ki kj ij)
  let c := (1 - D.out h k)/2
  have nonneg : 0 ≤ (1 - D.out h k)/2 := by linarith [(D.prob h k).2]
  have dist (a : Addr) (ok : a = i ∨ a = j) :
      Tendsto (fun n => D.out (u n) a) atTop (𝓝 c) := by
    have ak : a ≠ k := by rcases ok with rfl | rfl <;> exact Ne.symm (by assumption)
    have eq : ‖halves D h k i j a‖ ^ 2 = c := by
      change sq _ = _
      rw [halves,if_neg ak,if_pos ok,sq_posAmp nonneg]
    convert (amp a).norm.pow 2 using 1
    · simp_rw [law]
    · rw [eq]
  have li := dist i (.inl rfl)
  have lj := dist j (.inr rfl)
  have lo : c - δ/2 < c := by linarith
  obtain ⟨n,run,ii,jj,low₁,low₂⟩ := (leg.and ((li.eventually (gt_mem_nhds room)).and
    ((lj.eventually (gt_mem_nhds room)).and
      ((li.eventually (lt_mem_nhds lo)).and (lj.eventually (lt_mem_nhds lo)))))).exists
  refine ⟨_,run,ii,jj,?_⟩
  have eq : D.out (u n) k = D.out h k := by rw [law,law, fixed A run]
  unfold c at low₁ low₂
  linarith

end D0Audit.Splitter.Board.Retention
