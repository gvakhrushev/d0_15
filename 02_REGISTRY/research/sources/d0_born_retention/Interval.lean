import Answers
import Mathlib.MeasureTheory.Measure.Lebesgue.Basic

/-! A single uniform coordinate. A public permutation places the two protected addresses at opposite ends. -/
set_option autoImplicit false
noncomputable section
open Relation Finset Filter Topology MeasureTheory
namespace D0Audit.Splitter.Board.Retention

abbrev Order := Addr ≃ Addr

variable {H : Type} {D : Device Addr H} {e : Order} {h : H} {i j : Addr}

def leftOf (e : Order) (i : Addr) := univ.filter fun a => e a < e i
def through (e : Order) (i : Addr) := univ.filter fun a => e a ≤ e i
def fromHere (e : Order) (i : Addr) := univ.filter fun a => e i ≤ e a

def weight (D : Device Addr H) (h : H) (s : Finset Addr) := ∑ a ∈ s, D.out h a

theorem weight_mono (D : Device Addr H) (h : H) {s u : Finset Addr}
    (inc : s ⊆ u) : weight D h s ≤ weight D h u :=
  sum_le_sum_of_subset_of_nonneg inc (fun a _ _ => (D.prob h a).1)

theorem weight_range (D : Device Addr H) (h : H) (s : Finset Addr) :
    weight D h s ∈ Set.Icc (0 : ℝ) 1 := by
  refine ⟨sum_nonneg (fun a _ => (D.prob h a).1),?_⟩
  simpa [weight,D.one] using weight_mono D h (subset_univ s)

def window (D : Device Addr H) (e : Order) (h : H) (i : Addr) :=
  Set.Ico (weight D h (leftOf e i)) (weight D h (through e i))

theorem width (D : Device Addr H) (h : H) (e : Order) (i : Addr) :
    weight D h (through e i) = D.out h i + weight D h (leftOf e i) := by
  have add : through e i = insert i (leftOf e i) := by
    ext a
    simp [through,leftOf,le_iff_eq_or_lt]
  rw [add,weight,sum_insert (by simp [leftOf]),weight]

theorem complement (D : Device Addr H) (h : H) (e : Order) (i : Addr) :
    weight D h (leftOf e i) + weight D h (fromHere e i) = 1 := by
  have complement : fromHere e i = (leftOf e i)ᶜ := by
    ext a
    simp [fromHere,leftOf]
  rw [complement,weight,weight,sum_add_sum_compl,D.one]

theorem earlier (D : Device Addr H) (h : H) (lt : e i < e j) :
    weight D h (through e i) ≤ weight D h (leftOf e j) := by
  apply weight_mono
  intro a ha
  exact mem_filter.mpr ⟨mem_univ _,lt_of_le_of_lt (mem_filter.mp ha).2 lt⟩

theorem identify {u : ℝ} (l : u ∈ window D e h i) (r : u ∈ window D e h j) : i = j := by
  rcases lt_trichotomy (e i) (e j) with lt | eq | gt
  · exact (not_lt.mpr ((earlier D h lt).trans r.1) l.2).elim
  · exact e.injective eq
  exact (not_lt.mpr ((earlier D h gt).trans l.1) r.2).elim

def unitDraw (x : ℝ) := if x ∈ Set.Ico (0:ℝ) 1 then x else 0

theorem inside (x : ℝ) : unitDraw x ∈ Set.Ico (0:ℝ) 1 := by
  unfold unitDraw
  split
  · assumption
  simp

theorem cover (D : Device Addr H) (e : Order) (h : H) (x : ℝ) :
    ∃ i, unitDraw x ∈ window D e h i := by
  let S := univ.filter fun a => unitDraw x < weight D h (through e a)
  have last : through e (e.symm 3) = univ := by
    ext a
    simp only [through,mem_filter,Equiv.apply_symm_apply,mem_univ,true_and,iff_true]
    exact (show ∀ b : Addr, b ≤ 3 by decide) _
  have ne : S.Nonempty := by
    refine ⟨e.symm 3,mem_filter.mpr ⟨mem_univ _,?_⟩⟩
    rw [last,weight,D.one]
    exact (inside x).2
  obtain ⟨a,inS,first⟩ := S.exists_min_image e ne
  refine ⟨a,?_,(mem_filter.mp inS).2⟩
  by_contra! large
  have prev : (leftOf e a).Nonempty := by
    by_contra empty
    rw [not_nonempty_iff_eq_empty.mp empty,weight,sum_empty] at large
    exact not_lt_of_ge (inside x).1 large
  obtain ⟨b,hb,top⟩ := (leftOf e a).exists_max_image e prev
  have le := weight_mono D h (s := leftOf e a) (u := through e b)
    (fun j hj => mem_filter.mpr ⟨mem_univ _,top j hj⟩)
  exact not_le_of_gt (mem_filter.mp hb).2
    (first b (mem_filter.mpr ⟨mem_univ _,large.trans_le le⟩))

def pick (D : Device Addr H) (e : Order) (h : H) (x : ℝ) :=
  Classical.choose (cover D e h x)

theorem pick_iff (D : Device Addr H) (e : Order) (h : H) (i : Addr) (x : ℝ) :
    pick D e h x = i ↔ unitDraw x ∈ window D e h i := by
  have w : unitDraw x ∈ window D e h (pick D e h x) := Classical.choose_spec (cover D e h x)
  exact ⟨fun eq => eq ▸ w,identify w⟩

def uniform : Measure ℝ := volume.restrict (Set.Ico (0:ℝ) 1)

instance probUniform : IsProbabilityMeasure uniform where
  measure_univ := by simp [uniform,Real.volume_Ico]

theorem measurable_draw : Measurable unitDraw :=
  Measurable.ite measurableSet_Ico measurable_id measurable_const

theorem chosen (D : Device Addr H) (e : Order) (h : H) (i : Addr) :
    MeasurableSet {x | pick D e h x = i} := by
  simp_rw [pick_iff]
  exact measurable_draw measurableSet_Ico

theorem law_pick (D : Device Addr H) (e : Order) (h : H) (i : Addr) :
    D.out h i = uniform.real {x | pick D e h x = i} := by
  have eq : {x | pick D e h x = i} ∩ Set.Ico (0:ℝ) 1 = window D e h i := by
    ext x
    constructor
    · rintro ⟨p,a⟩
      simpa [unitDraw,a] using (pick_iff D e h i x).mp p
    intro w
    have a : x ∈ Set.Ico (0:ℝ) 1 := ⟨(weight_range D h _).1.trans w.1,
      w.2.trans_le (weight_range D h _).2⟩
    exact ⟨(pick_iff D e h i x).mpr (by rwa [unitDraw,if_pos a]),a⟩
  rw [uniform,measureReal_restrict_apply' measurableSet_Ico,eq,window,Real.volume_real_Ico,
    width,add_sub_cancel_right,max_eq_left (D.prob h i).1]

theorem endpoint_left (D : Device Addr H) (h : H) (first : e i = 0) :
    window D e h i = Set.Ico 0 (D.out h i) := by
  have empty : leftOf e i = ∅ := by
    ext a
    simp [leftOf,first]
  rw [window,width,empty,weight,sum_empty,add_zero]

theorem endpoint_right (D : Device Addr H) (h : H) (last : e j = 3) :
    window D e h j = Set.Ico (1 - D.out h j) 1 := by
  have all : through e j = univ := by
    ext a
    simp only [through,mem_filter,last,mem_univ,true_and,iff_true]
    exact (show ∀ b : Addr, b ≤ 3 by decide) _
  have one : weight D h (through e j) = 1 := by rw [all,weight,D.one]
  have lo : weight D h (leftOf e j) = 1 - D.out h j := by linarith [width D h e j]
  rw [window,one,lo]

theorem endpoints (ij : i ≠ j) : ∃ e : Order, e i = 0 ∧ e j = 3 := by
  let f : Order := Equiv.swap i 0
  have a : f i = 0 := Equiv.swap_apply_left _ _
  have b : 0 ≠ f j := fun h => ij (f.injective (a.trans h))
  exact ⟨f.trans (Equiv.swap (f j) 3),
    by simp [a,Equiv.swap_apply_of_ne_of_ne b (by decide : (0 : Addr) ≠ 3)],by simp⟩

end D0Audit.Splitter.Board.Retention
