import D0PhiMeter

/-! The old pulse apparatus, summed over the actual tags. There is one
tagged transaction per copy, sign and coordinate, with the same request
on both verifiers. An earlier pulse keeps its original value on both
operator projections. -/
namespace D0.PhiTest
open D0.GRFinish D0.Physical D0.Resolution D0.M1Test
noncomputable section

def paper (x : Path) (k : ℕ) (a : Tagged k) : Request :=
  panel wide (person x a.2.2) a.1.val a.2.1

theorem paper_kept (x : Path) (k : ℕ) :
    restriction (keepTags k) * detector (paper x (k+1)) =
      detector (paper x k) * restriction (keepTags k) ∧
    restriction (keepTags k) * response (paper x (k+1)) =
      response (paper x k) * restriction (keepTags k) :=
  natural _ _ _ (fun _ => rfl)

def readPaper (x : Path) (k : ℕ) (u : Inputs k) : ℝ :=
  ∑ t : Fin (copies k), ∑ j : Fin 3,
    let a : Tagged k := ⟨Fin.last k,u,t⟩
    response (paper x k) (a,j) (a,j)

theorem read_count (x : Path) (k : ℕ) (c : Fin (k+1)) (i : Fin 74) (s : Bool) :
    readPaper x k (c,i,s) = counts x k i s := by
  unfold readPaper
  rw [← tick_count,Nat.cast_sum]
  apply Finset.sum_congr rfl
  intro t _
  exact (read_price (paper x k) ⟨Fin.last k,(c,i,s),t⟩ []).trans (meter_exact _ _)

def transaction (x : Path) (k : ℕ) (u : Inputs k) (t : Fin (copies k)) : Event :=
  ⟨⟨panel wide (person x t) k u,rfl⟩,
    ⟨copies k + t.val,by
      change _ < slots k
      have b : middle k < slots k := (base k).isLt
      have := wide_room k
      omega⟩⟩

theorem transaction_read (x : Path) (k : ℕ) (u : Inputs k) (t : Fin (copies k)) :
    let e := trace (transaction x k u t)
    e.2.2.1 = t.val ∧ e.1.length = ticks wide (person x t) u.2.1 u.2.2 := by
  refine ⟨(readings (transaction x k u t)).2.2.2.trans ?_,rfl⟩
  change (copies k + t.val) % copies k = t.val
  rw [Nat.add_mod,Nat.mod_self,zero_add,Nat.mod_mod,Nat.mod_eq_of_lt t.isLt]

theorem both_meters (x : Path) (k : ℕ) (c : Fin (k+1)) (i : Fin 74) (s : Bool) :
    (∑ t : Fin (copies k), (trace (transaction x k (c,i,s) t)).1.length : ℕ) =
        (measureAt x k i s).left.card ∧
    readPaper x k (c,i,s) = (measureAt x k i s).left.card := by
  rw [(measured_sizes x k i s).1,read_count]
  refine ⟨?_,rfl⟩
  rw [← tick_count]
  exact Finset.sum_congr rfl fun t _ => (transaction_read x k (c,i,s) t).2

theorem digits_recover (n : ℕ) (x y : Path) (e : digits x n = digits y n) :
    front n x = front n y := by
  induction n with
  | zero => funext i; exact Fin.elim0 i
  | succ n ih =>
    rw [digits,digits] at e
    have last : x n = y n := by
      cases a : x n <;> cases b : y n <;>
        simp only [a,b,Bool.toNat_true,Bool.toNat_false] at e ⊢ <;> omega
    rw [last] at e
    have prev := ih (by omega)
    funext i
    rcases lt_or_eq_of_le (Nat.le_of_lt_succ i.isLt) with earlier|now
    · exact congrFun prev ⟨i.val,earlier⟩
    · simp only [front,now,last]

/-- The record being refined is the actual paid count. The clock
cannot use an unmeasured extra label to establish separation. -/
theorem same_registration (k : ℕ) (x y : Path) :
    readPaper x k (0,0,false) = readPaper y k (0,0,false) ↔
      seen readAll k x = seen readAll k y := by
  rw [read_count,read_count]
  simp only [counts,and_self,if_true,Nat.cast_inj,Nat.add_left_cancel_iff]
  constructor
  · intro h
    exact congrArg (readAll.read k) (digits_recover (bits k) x y h)
  · intro e
    exact digits_agree _ _ _ ((tag_bijective k).1 (Fin.castSucc_injective _ e))

def billStage (x : Path) (k : ℕ) : Stage where
  V := Bank k
  W := Chart
  paid := (-(digits x (bits k) : ℝ)) • measured wide (true,false) k
  source := component (-lower x (bits k))
  gain := (copies k : ℝ) * gain k
  project := D0.M1Test.project k
  lift := D0.M1Test.lift k

theorem whole_bill (x : Path) (k : ℕ) (v : Bank k) :
    (billStage x k).paid v = ∑ c : Fin (k+1), ∑ i : Fin 74,
      (readPaper x k (c,i,true) - readPaper x k (c,i,false)) * v c i := by
  change ((-(digits x (bits k) : ℝ)) • measured wide (true,false) k) v = _
  rw [ContinuousLinearMap.smul_apply,smul_eq_mul,all_columns wide (true,false) k v []]
  simp only [Finset.mul_sum,meter_exact]
  apply Finset.sum_congr rfl
  intro c _
  apply Finset.sum_congr rfl
  intro i _
  rw [read_count,read_count]
  by_cases h : i = 0 <;> norm_num [observe,counts,ticks,flag,wide,h]

theorem calibrated_meter (x : Path) (k : ℕ) :
    (billStage x k).normalized = (billStage x k).pull := by
  have p : 0 < (copies k : ℝ) := by exact_mod_cast copies_positive k
  have g := gain_pos k
  have e : amount wide (true,false) = 1 := by norm_num [amount,contrast,ticks,flag,wide]
  apply ContinuousLinearMap.ext
  intro v
  change ((copies k : ℝ)*gain k)⁻¹ *
    (-(digits x (bits k) : ℝ)*(gain k * (amount wide (true,false) *
       (D0.M1Test.project k v) 0))) =
    (-lower x (bits k)) * (D0.M1Test.project k v) 0
  have size : (2:ℝ)^(bits k) = (copies k : ℝ) := by simp [copies]
  rw [e,lower,size]
  field_simp

end
end D0.PhiTest
