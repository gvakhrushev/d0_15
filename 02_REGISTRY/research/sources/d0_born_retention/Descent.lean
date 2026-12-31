import Target

/-! A positive portion of the stopped trials would have to survive at arbitrarily small powers. -/
set_option autoImplicit false
noncomputable section
open Relation Finset Filter Topology MeasureTheory
namespace D0Audit.Splitter.Board.Retention

variable {H Ω : Type} {D : Device Addr H} {t p : ℝ} {A : Bench D t p}
    [MeasurableSpace Ω] {μ : Measure Ω} [IsProbabilityMeasure μ] (R : D.Protocol μ)
    {E : Set Ω} {i j k : Addr} {s h : H}

theorem sum_three (q : Addr → ℝ) (pos : ∀ a, 0 ≤ q a)
    (ik : i ≠ k) (jk : j ≠ k) (ij : i ≠ j) :
    q i + q j + q k ≤ ∑ a, q a := by
  have e : ∑ a ∈ ({i,j,k} : Finset Addr), q a ≤ ∑ a, q a :=
    sum_le_sum_of_subset_of_nonneg (subset_univ _) (fun a _ _ => pos a)
  simpa [ij,ik,jk,add_assoc] using e

theorem slack (me : MeasurableSet E) (g : H) (ik : i ≠ k) (jk : j ≠ k) (ij : i ≠ j) :
    μ.real E - part R E g k ≤ part R E g i + part R E g j +
      (1 - D.out g i - D.out g j - D.out g k) := by
  have drop := sum_three (fun a => D.out g a - part R E g a)
    (fun a => sub_nonneg.mpr (part_bounds R E g a).2) ik jk ij
  rw [sum_sub_distrib,D.one,part_sum R E me] at drop
  linarith

variable (law : ∀ h i, D.out h i = ‖D.amp h i‖ ^ 2)

include law in
theorem unchanged {g : H} (seq : Follows A i h g) : D.out g i = D.out h i := by
  rw [law,law,fixed A seq]

include law in
theorem excludes_small (init : D.amp s = start) (ri : Recover R A i) (i0 : i ≠ 0)
    (n : ℕ) (good : E ⊆ R.stopped s n ∩ hit R s 0) (h : H) (live : 0 < part R E h i) :
    halfCell n ^ 2 ≤ D.out h i := by
  by_contra! small
  have pos := live.trans_le (part_bounds R E h i).2
  obtain ⟨g,seq,large,gap,cell⟩ := near_start A law init h i0 n pos small
  have keep := unchanged law seq
  have eq := forced R h g i keep.symm (ri _ _ seq)
    (.inr ⟨0,i0,by rwa [keep],by rwa [keep]⟩)
  rw [part_eq R E eq] at live
  have none : E ∩ hit R g i = ∅ := by
    apply Set.eq_empty_of_forall_notMem
    rintro ω ⟨e,w⟩
    exact i0 ((show R.result g ω = i from w).symm.trans
      ((R.same_trial cell (good e).1).trans (good e).2))
  simp [part,none] at live

include law in
theorem smaller (me : MeasurableSet E) (ri : Recover R A i) (rk : Recover R A k)
    (ik : i ≠ k) (jk : j ≠ k) (ij : i ≠ j)
    (low : D.out h i < 1/2) (live : 0 < part R E h i) :
    ∃ g a, (a = i ∨ a = j) ∧ 0 < part R E g a ∧ D.out g a < (3/4) * D.out h i := by
  have pos := live.trans_le (part_bounds R E h i).2
  obtain ⟨v,seq,large,gap⟩ := concentrate A law h ik pos low
  have x := unchanged law seq
  have same := forced R h v i x.symm (ri _ _ seq)
    (.inr ⟨k,ik,by linarith,by linarith⟩)
  have pair := sum_three (part R E v) (fun a => (part_bounds R E v a).1) ik jk ij
  rw [part_sum R E me,← part_eq R E same] at pair
  obtain ⟨g,more,li,lj,tiny⟩ := split_towards A law v ik.symm jk.symm ij
    (b := (3/4) * D.out h i) (by linarith) live
  have y := unchanged law more
  have same' := forced R v g k y.symm (rk _ _ more) (.inl (by rwa [y]))
  rw [part_eq R E same'] at pair
  have room := slack R me g ik jk ij
  rcases lt_or_ge 0 (part R E g i) with yes|no
  · exact ⟨g,i,Or.inl rfl,yes,li⟩
  exact ⟨g,j,Or.inr rfl,by linarith [(part_bounds R E v j).1],lj⟩

include law in
theorem vanishes (init : D.amp s = start) (ri : Recover R A i) (rj : Recover R A j)
    (rk : Recover R A k) (ik : i ≠ k) (jk : j ≠ k) (ij : i ≠ j) (i0 : i ≠ 0) (j0 : j ≠ 0)
    (n : ℕ) (good : E ⊆ R.stopped s n ∩ hit R s 0) (me : MeasurableSet E) (h : H)
    (low : D.out h i < 1/2) : part R E h i = 0 := by
  apply le_antisymm _ (part_bounds R E h i).1
  by_contra! live
  have down (m : ℕ) : ∃ g a, (a = i ∨ a = j) ∧ 0 < part R E g a ∧
      D.out g a < 1/2 ∧ D.out g a < (3/4)^m := by
    induction m with
    | zero => exact ⟨h,i,Or.inl rfl,live,low,by norm_num; linarith⟩
    | succ m ih =>
      obtain ⟨v,a,which,old,lt,bound⟩ := ih
      have step : ∃ g b, (b = i ∨ b = j) ∧ 0 < part R E g b ∧
          D.out g b < (3/4) * D.out v a := by
        rcases which with rfl|rfl
        · exact smaller R law me ri rk ik jk ij lt old
        obtain ⟨g,b,hb,pb,db⟩ := smaller R law me rj rk jk ik ij.symm lt old
        exact ⟨g,b,hb.symm,pb,db⟩
      obtain ⟨g,b,hb,pb,db⟩ := step
      exact ⟨g,b,hb,pb,by linarith,by rw [pow_succ]; linarith⟩
  obtain ⟨m,sm⟩ := exists_pow_lt_of_lt_one (pow_pos (halfCell_pos n) 2)
    (by norm_num : (3:ℝ)/4 < 1)
  obtain ⟨g,a,which,old,_,small⟩ := down m
  apply not_le_of_gt (small.trans sm)
  rcases which with rfl|rfl
  · exact excludes_small R law init ri i0 n good g old
  exact excludes_small R law init rj j0 n good g old

end D0Audit.Splitter.Board.Retention
