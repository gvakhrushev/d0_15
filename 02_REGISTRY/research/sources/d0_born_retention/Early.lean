import Reader

/-! All six protected pairs reach the stopping threshold of the finite experiment with room to spare. -/
set_option autoImplicit false
noncomputable section
open Relation Finset Filter Topology MeasureTheory
namespace D0Audit.Splitter.Board.Retention

variable {H : Type} {D : Device Addr H} {t p : ℝ} {s : H} {i j : Addr}

theorem start_tickets (S : Finset Addr) (zero : 0 ∈ S) :
    (25:ℝ)/36 ≤ fraction 1 start S := by
  have v : 25 ≤ count 1 (record 1 start) S := by
    apply le_trans _ (single_le_sum
      (f := allot Addr 1 (record 1 start)) (fun _ _ => Nat.zero_le _) zero)
    norm_num [allot,record,digit,start,inner]
    decide
  have hi : (25:ℝ) ≤ ↑(count 1 (record 1 start) S) := by exact_mod_cast v
  rw [count_ratio]
  norm_num [budget]
  linarith

variable (law : ∀ h i, D.out h i = ‖D.amp h i‖ ^ 2)

theorem early_stop (e : Order) (init : D.amp s = start) :
    (7:ℝ)/18 ≤ uniform.real ((reader law e).stopped s 1) := by
  let S := Set.Ico ((11:ℝ)/36) (25/36)
  have a : 25/36 ≤ fraction 1 start (through e 0) := start_tickets _ (by simp [through])
  have b : 25/36 ≤ fraction 1 start (fromHere e 0) := start_tickets _ (by simp [fromHere])
  have inside' : S ⊆ Set.Ico (0:ℝ) 1 := Set.Ico_subset_Ico (by norm_num) (by norm_num)
  have sub : S ⊆ (reader law e).stopped s 1 := by
    intro x hx
    change chooseSlot e 1 (record 1 (D.amp s)) (slot 1 x) ≠ none
    rw [init]
    apply if_member (i := 0)
    rw [in_pool,unitDraw,if_pos (inside' hx)]
    exact ⟨hx.2.trans_le a,by linarith [hx.1]⟩
  apply le_trans _ (measureReal_mono (μ := uniform) sub)
  rw [uniform,measureReal_restrict_apply' measurableSet_Ico,
    Set.inter_eq_self_of_subset_left inside',Real.volume_real_Ico]
  norm_num

include law in
theorem early_pair (A : Bench D t p) (init : D.amp s = start) (ij : i ≠ j) :
    ∃ R : D.Protocol uniform, (∀ h, R.Finishes h) ∧ Same R A i ∧ Same R A j ∧
      (7:ℝ)/18 ≤ uniform.real (R.stopped s 1) := by
  obtain ⟨e,l,r⟩ := endpoints ij
  exact ⟨reader law e,finishes law e,kept_left law e l,kept_right law e r,early_stop law e init⟩

end D0Audit.Splitter.Board.Retention
