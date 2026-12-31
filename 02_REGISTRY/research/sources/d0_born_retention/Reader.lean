import Lottery

/-! Exact retained decisions on finite data. The construction terminates almost surely on every input. -/
set_option autoImplicit false
noncomputable section
open Relation Finset Filter Topology MeasureTheory
namespace D0Audit.Splitter.Board.Retention

variable {H : Type} {D : Device Addr H} {t p : ℝ} {A : Bench D t p}
    {e : Order} {i j : Addr} {s : H}

theorem continues {n : ℕ} {z : Vector} {x : ℝ}
    (ok : i ∈ pool e n (record n z) (slot n x)) :
    i ∈ pool e (n+1) (record (n+1) z) (slot (n+1) x) := by
  obtain ⟨a,b⟩ := (in_pool _ _ _ _ _).mp ok
  exact (in_pool _ _ _ _ _).mpr ⟨a.trans_le (increase n z _),
    b.trans (add_le_add_left (increase n z _) _)⟩

theorem measurable_stop (e : Order) (n : ℕ) (r : Input) :
    MeasurableSet {x | chooseSlot e n r (slot n x) ≠ none} := by
  let f := fun a : Fin (budget n) =>
    if chooseSlot e n r a = none then (∅ : Set ℝ) else {x | slot n x = a}
  have eq : {x | chooseSlot e n r (slot n x) ≠ none} = ⋃ a, f a := by
    ext x
    constructor
    · intro hx
      exact Set.mem_iUnion.mpr ⟨slot n x, by rw [show f _ = _ from if_neg hx]; exact rfl⟩
    intro hx
    obtain ⟨a,ha⟩ := Set.mem_iUnion.mp hx
    unfold f at ha
    split at ha
    · exact False.elim ha
    rename_i ok
    change chooseSlot e n r (slot n x) ≠ none
    rw [show slot n x = a from ha]
    exact ok
  rw [eq]
  apply MeasurableSet.iUnion
  intro a
  unfold f
  split
  · exact MeasurableSet.empty
  exact slot_event _ _

variable (law : ∀ h i, D.out h i = ‖D.amp h i‖ ^ 2)

include law in
def reader (e : Order) : D.Protocol uniform where
  size := budget
  draw := slot
  decideAt := chooseSlot e
  result := pick D e
  event h i := chosen D e h i
  law h i := law_pick D e h i
  keep _ _ _ _ ok := settles law (from_pool ok)
  persists h n x i ok := by
    have a := continues (from_pool ok)
    obtain ⟨j,eq⟩ := Option.ne_none_iff_exists'.mp (if_member a)
    have same : j = i := (settles law (from_pool eq)).symm.trans (settles law a)
    exact same ▸ eq
  measurable _ n := measurable_stop e n _

theorem no_atom (a : ℝ) : ∀ᵐ x ∂uniform, unitDraw x ≠ a := by
  have inside' : ∀ᵐ x ∂uniform, x ∈ Set.Ico (0:ℝ) 1 := ae_restrict_mem measurableSet_Ico
  have avoid : ∀ᵐ x ∂uniform, x ∉ ({a} : Set ℝ) := by
    simp only [ae_iff,not_not,Set.setOf_mem_eq]
    unfold uniform
    exact measure_singleton _
  filter_upwards [inside',avoid] with x hx no
  rw [unitDraw,if_pos hx]
  exact no

theorem finishes (e : Order) (h : H) : (reader law e).Finishes h := by
  apply (mem_ae_iff_prob_eq_one (MeasurableSet.iUnion
    (fun n => (reader law e).measurable h n))).mp
  have all : ∀ᵐ x ∂uniform, ∀ a, unitDraw x ≠ weight D h (leftOf e a) :=
    ae_all_iff.mpr (fun _ => no_atom _)
  filter_upwards [all] with x clean
  let i := pick D e h x
  have win : unitDraw x ∈ window D e h i := (pick_iff D e h i x).mp rfl
  have lo := lt_of_le_of_ne win.1 (clean i).symm
  have large : 1 - unitDraw x < weight D h (fromHere e i) := by
    linarith [complement D h e i]
  obtain ⟨n,u,l⟩ := (((paid_limit law h (through e i)).eventually (lt_mem_nhds win.2)).and
    ((paid_limit law h (fromHere e i)).eventually (lt_mem_nhds large))).exists
  exact Set.mem_iUnion.mpr ⟨n,if_member ((in_pool _ _ _ _ _).mpr ⟨u,by linarith⟩)⟩

theorem kept_left (e : Order) (first : e i = 0) : Same (reader law e) A i := by
  intro h g seq
  have eq : window D e h i = window D e g i := by
    rw [endpoint_left D h first,endpoint_left D g first,law g i,law h i,fixed A seq]
  filter_upwards with x
  change (pick D e h x = i) = (pick D e g x = i)
  exact propext (by rw [pick_iff,pick_iff,eq])

theorem kept_right (e : Order) (last : e j = 3) : Same (reader law e) A j := by
  intro h g seq
  have eq : window D e h j = window D e g j := by
    rw [endpoint_right D h last,endpoint_right D g last,law g j,law h j,fixed A seq]
  filter_upwards with x
  change (pick D e h x = j) = (pick D e g x = j)
  exact propext (by rw [pick_iff,pick_iff,eq])

include law in
theorem two (A : Bench D t p) (ij : i ≠ j) :
    ∃ R : D.Protocol uniform, (∀ h, R.Finishes h) ∧ Same R A i ∧ Same R A j := by
  obtain ⟨e,l,r⟩ := endpoints ij
  exact ⟨reader law e,finishes law e,kept_left law e l,kept_right law e r⟩

end D0Audit.Splitter.Board.Retention
