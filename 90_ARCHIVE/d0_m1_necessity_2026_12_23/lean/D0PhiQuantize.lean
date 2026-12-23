import D0PhiInterval

/-!
No gate position is reserved for an independent tag of the input.
The measured number is the floor of the left endpoint in the original
integer units. All finite prefixes have a distinct paid count.
-/
namespace D0.PhiTest
open Filter Topology
noncomputable section

def stamp (x : Path) (k : ℕ) := ⌊basePrice x (k+1) * copies k⌋₊
def stamped (x : Path) (k : ℕ) : ℝ := (stamp x k : ℝ) / copies k

theorem stamp_lt (x : Path) (k : ℕ) : stamp x k < copies k := by
  have lt := (gold_unit x (k+1)).2.1.trans_le (gold_unit x (k+1)).2.2
  have pos : (0:ℝ) < copies k := by exact_mod_cast copies_positive k
  exact (Nat.floor_lt (mul_nonneg (gold_unit x _).1 pos.le)).mpr
    (mul_lt_of_lt_one_left pos lt)

theorem floor_estimate (x : Path) (k : ℕ) :
    stamped x k ≤ basePrice x (k+1) ∧
    basePrice x (k+1) < stamped x k + (1/2:ℝ)^bits k := by
  have pos : (0:ℝ) < copies k := by exact_mod_cast copies_positive k
  have e : (1/2:ℝ)^bits k = 1 / (copies k : ℝ) := by simp [copies]
  rw [stamped,e,← add_div,div_le_iff₀ pos,lt_div_iff₀ pos]
  exact ⟨Nat.floor_le (mul_nonneg (gold_unit x _).1 pos.le),Nat.lt_floor_add_one _⟩

theorem cells_fit (x : Path) (k : ℕ) :
    (1/2:ℝ)^bits k ≤ mass x (k+1) := by
  have e : (1/2:ℝ)^2 ≤ p^2 := by nlinarith [p_bounds.1]
  calc
    _ ≤ (1/2:ℝ)^(2*(k+1)) := pow_le_pow_of_le_one (by norm_num) (by norm_num)
      (show 2*(k+1) ≤ bits k by unfold bits; omega)
    _ ≤ (p^2)^(k+1) := by rw [pow_mul]; gcongr
    _ ≤ _ := (mass_bounds _ _).1

theorem stamp_front (x y : Path) (k : ℕ) :
    stamp x k = stamp y k ↔ front (k+1) x = front (k+1) y := by
  constructor
  · intro e
    have same : stamped x k = stamped y k := by rw [stamped,stamped,e]
    have a := floor_estimate x k
    have b := floor_estimate y k
    by_contra ne
    rcases gold_separate x y ne with h|h
    · unfold topPrice at h
      linarith [a.1,b.2,cells_fit x k]
    · unfold topPrice at h
      linarith [a.2,b.1,cells_fit y k]
  · intro h
    rw [stamp,stamp,(gold_front _ _ h).1]

theorem stamp_estimate (x : Path) (k : ℕ) :
    0 ≤ stamped x k ∧ stamped x k ≤ goldPrice x ∧
    goldPrice x ≤ stamped x k + ((1/2:ℝ)^bits k + p^(k+1)) := by
  obtain ⟨e,f⟩ := gold_interval x (k+1)
  obtain ⟨h,u⟩ := floor_estimate x k
  unfold topPrice at f
  exact ⟨by unfold stamped; positivity,h.trans e,by linarith [(mass_bounds x (k+1)).2]⟩

theorem stamped_limit (x : Path) : Tendsto (stamped x) atTop (𝓝 (goldPrice x)) := by
  have a := (tendsto_pow_atTop_nhds_zero_of_lt_one
    (by norm_num : (0:ℝ) ≤ 1/2) (by norm_num)).comp ruler_grows
  have b := (tendsto_pow_atTop_nhds_zero_of_lt_one p_pos.le p_bounds.2).comp
    (tendsto_atTop_mono (fun k => Nat.le_succ k) tendsto_id)
  have bound : Tendsto (fun k => goldPrice x - ((1/2:ℝ)^bits k + p^(k+1))) atTop
      (𝓝 (goldPrice x)) := by
    simpa [Function.comp_def] using (tendsto_const_nhds (x := goldPrice x)).sub (a.add b)
  exact tendsto_of_tendsto_of_tendsto_of_le_of_le bound tendsto_const_nhds
    (fun k => by linarith [(stamp_estimate x k).2.2]) (fun k => (stamp_estimate x k).2.1)

theorem gold_diameter (k : ℕ) :
    (∀ x y, stamp x k = stamp y k → dist (goldPrice x) (goldPrice y) ≤ p^(k+1)) ∧
    (∃ x y, stamp x k = stamp y k ∧ dist (goldPrice x) (goldPrice y) = p^(k+1)) := by
  constructor
  · intro x y eq
    obtain ⟨lo,hi⟩ := gold_front x y ((stamp_front x y k).mp eq)
    have h := gold_interval x (k+1)
    have g := gold_interval y (k+1)
    rw [← lo,← hi] at g
    unfold topPrice at h g
    rw [Real.dist_eq,abs_le]
    constructor <;> linarith [h.1,h.2,g.1,g.2,(mass_bounds x (k+1)).2]
  · refine ⟨plainPath,goldenTail (k+1),(stamp_front _ _ _).mpr ?_,?_⟩
    · funext i
      simp [front,plainPath,goldenTail,i.isLt.not_ge]
    · have := p_pos
      rw [Real.dist_eq,all_plain,late_value,zero_sub,abs_neg,abs_of_nonneg (by positivity)]

/-- An ordinary finite conversion of the actual count into the existing
meter's input. Values beyond n do not contribute. -/
def packCount : ℕ → ℕ → Path
  | 0,_ => plainPath
  | n+1,m => fun i => if i = n then decide (m % 2 = 1) else packCount n (m/2) i

theorem pack_exact (n m : ℕ) (h : m < 2^n) : digits (packCount n m) n = m := by
  induction n generalizing m with
  | zero => simp [digits]; omega
  | succ n ih =>
    rw [pow_succ] at h
    have eq : front n (packCount (n+1) m) = front n (packCount n (m/2)) := by
      funext i
      simp [front,packCount,i.isLt.ne]
    rw [digits,digits_agree _ _ _ eq,ih _ (by omega)]
    by_cases r : m % 2 = 1 <;> simp [packCount,r] <;> omega

def inputAt (x : Path) (k : ℕ) := packCount (bits k) (stamp x k)
theorem input_count (x : Path) (k : ℕ) :
    digits (inputAt x k) (bits k) = stamp x k :=
  pack_exact _ _ (stamp_lt x k)

theorem input_exact (x : Path) (k : ℕ) :
    lower (inputAt x k) (bits k) = stamped x k := by
  rw [lower,input_count,stamped,copies,Nat.cast_pow,Nat.cast_ofNat]

end
end D0.PhiTest
