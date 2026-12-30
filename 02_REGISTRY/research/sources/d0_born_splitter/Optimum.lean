import Cells

/-! The optimum is taken over ordinary signals with one fixed record.
The necessity direction recovers an actual conflicting execution, not
merely a limiting vector or a nonconstructive law on a sphere. -/
set_option autoImplicit false
noncomputable section
open Filter Topology Finset
namespace D0Audit.Splitter
variable {I H : Type} {n : ℕ} {z : I → ℂ}

def line (z w : I → ℂ) (t : ℝ) (i : I) := ((1-t:ℝ) : ℂ)*z i + (t:ℂ)*w i

theorem InDigit.segment {x : ℝ} {k : ℤ} (h : InDigit n k x) (high : Bool)
    {t : ℝ} (ht : t ∈ Set.Ico (0:ℝ) 1) :
    InDigit n k ((1-t)*x + t*point n high k) := by
  have bd := point_distance high k n
  rw [InDigit,abs_lt] at h ⊢
  rw [abs_le] at bd
  have a := ht.1
  have b := sub_pos.mpr ht.2
  constructor
  · linarith [mul_lt_mul_of_pos_left h.1 b, mul_le_mul_of_nonneg_left bd.1 a]
  · linarith [mul_lt_mul_of_pos_left h.2 b, mul_le_mul_of_nonneg_left bd.2 a]

theorem InCell.segment (h : InCell n z z) (high : Bool)
    {t : ℝ} (ht : t ∈ Set.Ico (0:ℝ) 1) : InCell n z (line z (face n high z) t) := by
  intro j
  simpa [line,face] using And.intro ((h j).1.segment high ht) ((h j).2.segment high ht)

theorem InCell.part (h : InCell n z z) (A : Finset I) (high : Bool)
    {u : ℝ} (between : u ∈ Set.uIcc (energy A z) (energy A (face n high z)))
    (ne : u ≠ energy A (face n high z)) : ∃ w, InCell n z w ∧ energy A w = u := by
  let g := fun t => energy A (line z (face n high z) t)
  have con : Continuous g := by
    unfold g energy
    apply continuous_finsetSum
    intro j _
    unfold line sq
    fun_prop
  have l : g 0 = energy A z := by simp [g,energy,line]
  have r : g 1 = energy A (face n high z) := by simp [g,energy,line]
  rw [← l, ← r] at between
  obtain ⟨t, ht, val⟩ := intermediate_value_uIcc con.continuousOn between
  rw [Set.uIcc_of_le zero_le_one] at ht
  have one : t ≠ 1 := fun eq => ne (by rw [← r,← val,eq])
  exact ⟨_, h.segment high ⟨ht.1,lt_of_le_of_ne ht.2 one⟩,val⟩

variable [Fintype I] [DecidableEq I]

def guaranteed (n : ℕ) (z : I → ℂ) (i : I) :=
  max (paid (allot I) n z i) (1 - ∑ j ∈ univ.erase i, paid (cap I) n z j)

theorem guaranteed_le (unit : energy univ z = 1) (n : ℕ) (i : I) :
    guaranteed n z i ≤ sq (z i) := by
  refine max_le (paid_le n z i) ?_
  have all := (sum_erase_add univ (fun j => sq (z j)) (mem_univ i)).trans unit
  have hm := sum_le_sum (s := univ.erase i) (fun j _ => cap_ge n z j)
  linarith

/-- Approach the lower endpoint by independently varying a port and
its complement inside the same record, then recombine on the unit sphere. -/
theorem InCell.redistribute (h : InCell n z z) (unit : energy univ z = 1) (i : I)
    {u : ℝ} (lo : guaranteed n z i < u) (hi : u < sq (z i)) :
    ∃ w, InCell n z w ∧ energy univ w = 1 ∧ sq (w i) = u := by
  rw [guaranteed,max_lt_iff] at lo
  let A := univ.erase i
  have small : energy {i} (face n false z) < u := by
    simpa [energy,face_power] using lo.1
  have big : 1 - u < energy A (face n true z) := by
    simp only [energy,A,face_power,if_true]
    linarith [lo.2]
  have left : energy A z + sq (z i) = 1 :=
    (sum_erase_add univ (fun j => sq (z j)) (mem_univ i)).trans unit
  obtain ⟨v,hv,vi⟩ := h.part {i} false (Set.mem_uIcc.mpr
    (Or.inr ⟨small.le,by simpa [energy] using hi.le⟩)) small.ne'
  obtain ⟨w,hw,wa⟩ := h.part A true (Set.mem_uIcc.mpr
    (Or.inl ⟨by linarith, big.le⟩)) big.ne
  let f := Function.update w i (v i)
  have at_i : f i = v i := by simp [f]
  have away (j : I) (ji : j ≠ i) : f j = w j := by simp [f,ji]
  have fi : sq (f i) = u := by simpa [energy,at_i] using vi
  refine ⟨f, ?_, ?_, fi⟩
  · intro j
    by_cases ji : j = i
    · rw [ji,at_i]
      exact hv i
    rw [away _ ji]
    exact hw j
  have rest : energy A f = energy A w := by
    exact sum_congr rfl (fun j hj => congrArg sq (away j (mem_erase.mp hj).1))
  have all : energy A f + sq (f i) = energy univ f :=
    sum_erase_add _ _ (mem_univ i)
  linarith

namespace Device
variable {D : Device I H} {s : H}

omit [DecidableEq I] in
theorem Local.sphere (loc : D.Local) (room : 2 ≤ Fintype.card I) (s : H)
    {w : I → ℂ} (unit : energy univ w = 1) : ∃ p, D.Frame w p := by
  obtain ⟨p,f,_⟩ := loc.move (D.actual s) univ (by simpa using room) w
    ((D.unit s).trans unit.symm) (by simp)
  exact ⟨p,f⟩

/-- A larger quota can be contradicted by an actual stop inside the
record cell. Probability convergence is used only after the law is proved. -/
theorem Local.refute (loc : D.Local) (room : 2 ≤ Fintype.card I)
    (law : ∀ h j, D.out h j = ‖D.amp h j‖ ^ 2)
    (cell : InCell n (D.amp s) (D.amp s)) {i : I} {u : ℝ}
    (large : guaranteed n (D.amp s) i < u) :
    ∃ h : H, record n (D.amp h) = record n (D.amp s) ∧ D.out h i < u := by
  by_cases already : D.out s i < u
  · exact ⟨s,rfl,already⟩
  obtain ⟨v,lv,vu⟩ := exists_between large
  have hi : v < sq (D.amp s i) := by
    rw [← show D.out s i = sq (D.amp s i) from law s i]
    exact vu.trans_le (le_of_not_gt already)
  obtain ⟨w,same,unit,wi⟩ := cell.redistribute (D.unit s) i lv hi
  obtain ⟨p,steps,hz,_⟩ := loc.sphere room s unit
  have good : ∀ᶠ k in atTop, D.out (steps k) i < u := by
    simp_rw [law]
    exact ((hz i).norm.pow 2).eventually (gt_mem_nhds (wi.trans_lt vu))
  obtain ⟨k,hk,hu⟩ := ((same.eventually hz).and good).exists
  exact ⟨steps k,hk,hu⟩

end Device
end D0Audit.Splitter
