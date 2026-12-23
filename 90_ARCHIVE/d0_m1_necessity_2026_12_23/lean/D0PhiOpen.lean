import D0PhiLimit
import D0PhiNames

/-! A model of the implication being tested. Neither the four test
profiles nor these signature tables are a computation of all the
determinants in Book III. The separate test on those determinants
uses the original integer kernel. -/
namespace D0.PhiTest
open D0.GRFinish D0.M1Test D0.Physical D0.Resolution Filter Topology

theorem wide_room (k : ℕ) : 2*copies k ≤ middle k := by
  have mh : 16 ≤ marks k := by
    have pos : 0 < threads k := by unfold threads ruler fieldSize; positivity
    unfold marks
    omega
  calc
    _ ≤ perRow k := Nat.mul_le_mul_right _ (by decide : 2 ≤ 18)
    _ ≤ _ := Nat.le_mul_of_pos_left _ (by omega : 0 < marks k - 1)

def base (k : ℕ) : Fin (slots k) :=
  ⟨middle k,by unfold slots perRow; have := copies_positive k; omega⟩

def place (k : ℕ) (f : Bool) : Fin (slots k) :=
  ⟨(1 + f.toNat) * copies k,by
    apply lt_of_le_of_lt _ (base k).isLt
    exact le_trans (Nat.mul_le_mul_right _ (by cases f <;> decide : 1 + f.toNat ≤ 2))
      (wide_room k)⟩

def sheet (k : ℕ) (l r z : Bool) : Reading where
  size := slots k
  left := Finset.Iio (place k l)
  right := Finset.Iio (place k r)
  last := if z then Finset.Ici (base k) else ∅

def request (k : ℕ) (x : Pair) (i : Fin 74) (s : Bool) : Reading :=
  sheet k (flag x i s) (flag x i (!s)) (terminal wide x i)

theorem sheet_counts (k : ℕ) (l r z : Bool) :
    (sheet k l r z).left.card = (1+l.toNat)*copies k ∧
    (sheet k l r z).right.card = (1+r.toNat)*copies k ∧
    (sheet k l r z).last.card = if z then perRow k else 0 := by
  refine ⟨Fin.card_Iio (place k l),Fin.card_Iio (place k r),?_⟩
  cases z
  · rfl
  · exact (Fin.card_Ici (base k)).trans
      (show middle k + perRow k - middle k = perRow k by omega)

theorem before_iff (k : ℕ) (l r z : Bool) :
    (sheet k l r z).bound ↔ l = r ∨ z = true := by
  obtain ⟨a,b,c⟩ := sheet_counts k l r z
  rw [Reading.bound,a,b,c,perRow]
  have h := copies_positive k
  cases l <;> cases r <;> cases z <;> simp <;> omega

theorem ledger_eq (k : ℕ) (x : Pair) (i : Fin 74) (s : Bool) :
    (request k x i s).left.card = ticks wide x i s * copies k ∧
    (request k x i s).right.card = ticks wide x i (!s) * copies k := by
  obtain ⟨a,b,_⟩ := sheet_counts k (flag x i s) (flag x i (!s)) (terminal wide x i)
  unfold request
  rw [a,b]
  simp [ticks,wide]

theorem order_read (k : ℕ) (x : Pair) (i : Fin 74) (s : Bool) :
    (request k x i s).possible ↔ contact wide x i s = true := by
  simp only [access,request,before_iff,contact,Bool.or_eq_true,beq_iff_eq]

/-- Include the entire active part and one last place. Temporarily
sending a surplus to any later place changes this one detector bit. -/
def localBlock (k : ℕ) := Finset.Iic (base k)

theorem before_base (k : ℕ) (f : Bool) :
    Finset.Iio (place k f) ⊆ localBlock k := by
  intro i hi
  have h := Finset.mem_Iio.mp hi
  apply Finset.mem_Iic.mpr
  apply h.le.trans
  change (1 + f.toNat) * copies k ≤ middle k
  exact le_trans (Nat.mul_le_mul_right _ (by cases f <;> decide : 1 + f.toNat ≤ 2))
    (wide_room k)

theorem local_change (k : ℕ) (l r z : Bool) :
    localized (sheet k l r z) (localBlock k) := by
  exact (Finset.sdiff_eq_empty_iff_subset.mpr (before_base k l)).trans
    (Finset.sdiff_eq_empty_iff_subset.mpr (before_base k r)).symm

theorem inside_card (k : ℕ) (l r z : Bool) :
    ((sheet k l r z).last ∩ localBlock k).card = z.toNat := by
  have e : Finset.Ici (base k) ∩ Finset.Iic (base k) = {base k} := by
    ext i
    simp [le_antisymm_iff, and_comm]
  change ((if z then Finset.Ici (base k) else ∅) ∩ Finset.Iic (base k)).card = _
  cases z <;> simp [e]

theorem local_answer (k : ℕ) (l r z : Bool) :
    (narrow (sheet k l r z) (localBlock k)).bound ↔ l = r := by
  obtain ⟨a,b,_⟩ := sheet_counts k l r z
  simp only [Reading.bound,narrow,a,b,inside_card]
  have h := many k
  cases l <;> cases r <;> cases z <;> simp <;> omega

theorem late_share (k : ℕ) (l r : Bool) :
    share (sheet k l r true) (localBlock k) = (perRow k : ℝ)⁻¹ := by
  rw [share,inside_card,(sheet_counts k l r true).2.2]
  simp [fraction]

/-- Every full program can restore the original address by inversion.
The same program need not preserve even one intermediate predicate. -/
theorem original_not_protected (k : ℕ) :
    let r := sheet k false true true
    (∃ w : Plan r, exchanges r w ∧ safe r w ∧
      (∀ i, w.1.symm (w.1 i) = i ∧ w.2.1.symm (w.2.1 i) = i)) ∧
    (∀ w : Plan r, safe r w → ¬ holds r (localBlock k) w ∧
      (copies k : ℝ) - 1 ≤ |flux r (localBlock k) w|) := by
  let r := sheet k false true true
  have ok := (access r).mpr ((before_iff k false true true).mpr (Or.inr rfl))
  obtain ⟨w,h,u⟩ := exchange_plan r ok
  refine ⟨⟨w,h,u,fun i => ⟨w.1.symm_apply_apply i,w.2.1.symm_apply_apply i⟩⟩,?_⟩
  intro z admissible
  constructor
  · intro bad
    have e := limited r _ (local_change _ _ _ _) z bad admissible
    have clash := (local_answer k false true true).mp ((access _).mp e)
    contradiction
  · have b := inside_bound r _ z (local_change _ _ _ _) admissible
    obtain ⟨a,c,_⟩ := sheet_counts k false true true
    dsimp only [r] at b ⊢
    rw [a,c,inside_card,abs_le] at b
    push_cast at b
    simp only [Bool.toNat_false,Bool.toNat_true,Nat.cast_zero,Nat.cast_one] at b
    linarith [neg_le_abs (flux (sheet k false true true) (localBlock k) z)]

noncomputable section

def expanded (x : Pair) (k : ℕ) : Stage :=
  {station wide x k with
    paid := (copies k : ℝ) • measured wide x k
    gain := (copies k : ℝ) * gain k}

def openClock : Family :=
  {family wide with
    question := fun x k _ i s => request k x i s
    stage := expanded}

def tracked : Blocks openClock where
  zone _ k _ := localBlock k
  near _ k _ := local_change k _ _ _

theorem actual_charge (k : ℕ) (x : Pair) (v : Bank k) :
    (expanded x k).paid v = ∑ c : Fin (k+1), ∑ i : Fin 74,
      (((request k x i true).left.card : ℝ) - (request k x i true).right.card) * v c i := by
  change ((copies k : ℝ) • measured wide x k) v = _
  rw [ContinuousLinearMap.smul_apply,smul_eq_mul,all_columns wide x k v []]
  simp only [Finset.mul_sum,meter_exact]
  apply Finset.sum_congr rfl
  intro c _
  apply Finset.sum_congr rfl
  intro i _
  rw [(ledger_eq k x i true).1,(ledger_eq k x i true).2]
  simp only [observe, Bool.not_true, Nat.cast_mul]
  ring

theorem same_density (x : Pair) (k : ℕ) :
    (expanded x k).normalized = (station wide x k).normalized := by
  have h : (0:ℝ) < copies k := by exact_mod_cast copies_positive k
  change ((copies k : ℝ)*gain k)⁻¹ • ((copies k : ℝ) • measured wide x k) =
    (gain k)⁻¹ • measured wide x k
  rw [mul_inv_rev, mul_smul,inv_smul_smul₀ h.ne']

theorem full_bill : openClock.Work := by
  have o := without_limits.2.1
  refine ⟨fun _ k => mul_pos (by exact_mod_cast copies_positive k) (gain_pos _),
    fun _ k => right k,?_⟩
  intro t
  have eq : (fun k => (expanded t k).normalized - (expanded t k).pull) =
      (fun k => (station wide t k).normalized - (station wide t k).pull) := by
    funext k
    exact congrArg (fun u => u - (expanded t k).pull) (same_density t k)
  change (family wide).small t (fun k => (expanded t k).normalized - (expanded t k).pull)
  rw [eq]
  exact o.residual t

theorem physical_agreement (x : Pair) :
    openClock.tests x Reading.possible ↔ (family wide).tests x Reading.possible := by
  have q (k : ℕ) (c : Fin (k+1)) (i : Fin 74) (s : Bool) :
      (openClock.question x k c i s).possible ↔ ((family wide).question x k c i s).possible :=
    (order_read k x i s).trans ((contact_exact wide x i s).symm.trans (access _).symm)
  constructor
  · exact fun h k c i s => (q k c i s).mp (h k c i s)
  · exact fun h k c i s => (q k c i s).mpr (h k c i s)

theorem actual_open : openClock.Admission := by
  have a := without_limits.1
  exact ⟨fun x h => (physical_agreement x).mpr (a.required x h),
    fun x h t => a.allowed x h ((physical_agreement x).mp t)⟩

theorem not_moving : ¬ openClock.stationary (false,true) := by
  change ¬ (family wide).small (false,true) (fun k => (expanded (false,true) k).normalized)
  simp only [same_density]
  exact fun u => (by norm_num [amount,contrast,ticks,wide,flag] :
    amount wide (false,true) ≠ 0) ((stationary_iff _ _).mp u)

theorem still_open : openClock.Admission ∧ openClock.Work ∧
    ¬ openClock.Limits ∧ ¬ openClock.Conclusion := by
  have issue : openClock.issued (false,true) := by
    change deliver wide (false,true) = true
    decide
  refine ⟨actual_open,full_bill,?_,fun h => not_moving (h.2.1 _ issue)⟩
  intro bad
  exact not_moving ((openClock.transfer full_bill _).mpr
    (bad.count _ ((openClock.capacity _).mp (actual_open.required _ issue))))

theorem tracked_positive : (atOrigin tracked).Limits ∧ (atOrigin tracked).Admission ∧
    (atOrigin tracked).Work ∧ (atOrigin tracked).Conclusion := by
  have agree (x : Pair) :
      (atOrigin tracked).tests x Reading.bound ↔ (family ordinary).tests x Reading.bound := by
    have q (k : ℕ) (i : Fin 74) (s : Bool) :
        (narrow (request k x i s) (localBlock k)).bound ↔ (reading ordinary x i s).bound := by
      simp only [request,local_answer,contact_exact,contact,terminal,ordinary,
        Bool.false_and,Bool.and_false,Bool.or_false,beq_iff_eq]
    exact ⟨fun h k c i s => (q k i s).mp (h k c i s),
      fun h k c i s => (q k i s).mpr (h k c i s)⟩
  have orig := (limits_iff ordinary).mpr rfl
  have w : (atOrigin tracked).Work := ⟨full_bill.positive,full_bill.right,full_bill.residual⟩
  have adm := origin_admission tracked
  have lim : (atOrigin tracked).Limits := by
    refine ⟨orig.inhabited,orig.offShell,fun t h => orig.count t ((agree t).mp h),
      orig.forward,?_⟩
    intro x hx
    obtain ⟨t,ok,tx,pass⟩ := orig.backward x hx
    exact ⟨t,ok,tx,(agree t).mpr pass⟩
  exact ⟨lim,adm,w,(atOrigin tracked).sameFamily lim adm w⟩

end
end D0.PhiTest
