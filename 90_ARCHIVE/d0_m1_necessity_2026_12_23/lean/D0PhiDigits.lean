import D0PhiDecision

/-! Prices with genuinely improving, and never perfect finite resolution.
Each data bit is an order AB or BA (tag_law). Both orders have the same
weight. Counts, not a change in Fibonacci weights, give the binary units. -/
namespace D0.PhiTest
open Filter Topology
noncomputable section

def digits (x : Path) : ℕ → ℕ
  | 0 => 0
  | n+1 => 2*digits x n + (x n).toNat

theorem digits_lt (x : Path) (n : ℕ) : digits x n < 2^n := by
  induction n with
  | zero => simp [digits]
  | succ n ih =>
    rw [digits,pow_succ]
    cases x n <;> simp only [Bool.toNat_false,Bool.toNat_true] <;> omega

theorem digits_agree (x y : Path) (n : ℕ) (eq : front n x = front n y) :
    digits x n = digits y n := by
  induction n with
  | zero => rfl
  | succ n ih =>
    have prev : front n x = front n y := funext fun i => congrFun eq i.castSucc
    have now : x n = y n := congrFun eq (Fin.last n)
    rw [digits,digits,ih prev,now]

def lower (x : Path) (n : ℕ) := (digits x n : ℝ) / 2^n
def upper (x : Path) (n : ℕ) := ((digits x n : ℝ)+1) / 2^n
def priceFraction (x : Path) := ⨆ n, lower x n

theorem width_exact (x : Path) (n : ℕ) : upper x n - lower x n = (1/2:ℝ)^n := by
  rw [upper,lower,← sub_div,div_pow,one_pow]
  ring

theorem intervals (x : Path) :
    Monotone (lower x) ∧ Antitone (upper x) := by
  constructor
  · apply monotone_nat_of_le_succ
    intro k
    simp only [lower,digits,Nat.cast_add,Nat.cast_mul,Nat.cast_ofNat,pow_succ]
    field_simp
    linarith [Nat.cast_nonneg (α := ℝ) (x k).toNat]
  · apply antitone_nat_of_succ_le
    intro k
    simp only [upper,digits,Nat.cast_add,Nat.cast_mul,Nat.cast_ofNat,pow_succ]
    field_simp
    cases x k <;> norm_num <;> linarith

theorem price_interval (x : Path) (k : ℕ) :
    lower x k ≤ priceFraction x ∧ priceFraction x ≤ upper x k := by
  have b (j : ℕ) : lower x j ≤ upper x k := by
    have h : lower x (max j k) ≤ upper x (max j k) :=
      sub_nonneg.mp (by rw [width_exact]; positivity)
    exact ((intervals x).1 (le_max_left j k)).trans (h.trans ((intervals x).2 (le_max_right j k)))
  exact ⟨le_ciSup (show BddAbove (Set.range (lower x)) from
    ⟨upper x k,by rintro _ ⟨j,rfl⟩; exact b j⟩) k,ciSup_le b⟩

theorem true_width (k : ℕ) (x y : Path)
    (eq : seen readAll k x = seen readAll k y) :
    dist (priceFraction x) (priceFraction y) ≤ (1/2:ℝ)^bits k := by
  have h : front (bits k) x = front (bits k) y :=
    (tag_bijective k).1 (Fin.castSucc_injective _ eq)
  have same : lower x (bits k) = lower y (bits k) := by rw [lower,lower,digits_agree x y _ h]
  rw [Real.dist_eq,abs_le]
  have a := price_interval x (bits k)
  have b := price_interval y (bits k)
  constructor <;> linarith [a.1,a.2,b.1,b.2,width_exact x (bits k),width_exact y (bits k)]

theorem ruler_grows : Tendsto bits atTop atTop :=
  tendsto_atTop_mono (fun k => show k ≤ bits k by unfold bits; omega) tendsto_id

theorem actual_resolution : resolved readAll priceFraction := by
  intro ε ep
  have limit := (tendsto_pow_atTop_nhds_zero_of_lt_one
    (by norm_num : (0:ℝ) ≤ 1/2) (by norm_num)).comp ruler_grows
  filter_upwards [limit.eventually (gt_mem_nhds ep)] with k h
  exact fun x y e => (true_width k x y e).trans_lt h

theorem lower_limit (x : Path) : Tendsto (lower x) atTop (𝓝 (priceFraction x)) :=
  tendsto_atTop_ciSup (intervals x).1 ⟨priceFraction x,by rintro _ ⟨i,rfl⟩; exact (price_interval x i).1⟩

theorem all_zero (x : Path) : priceFraction x = 0 ↔ ∀ n, x n = false := by
  constructor
  · intro h n
    have e := (price_interval x (n+1)).1
    rw [h,lower,digits,div_nonpos_iff] at e
    have t : 0 < (2:ℝ)^(n+1) := by positivity
    cases hx : x n
    · rfl
    · simp only [hx,Bool.toNat_true,Nat.cast_add,Nat.cast_one] at e
      have u : (0:ℝ) ≤ ↑(2*digits x n) := by positivity
      rcases e with g|g <;> linarith [g.1,g.2]
  · intro h
    have z (n : ℕ) : digits x n = 0 := by
      induction n with
      | zero => rfl
      | succ n ih => simp [digits,ih,h]
    apply tendsto_nhds_unique (lower_limit x)
    exact (tendsto_const_nhds (x := (0:ℝ))).congr fun k => by simp [lower,z]

def after (k : ℕ) : Path := fun n => decide (bits k ≤ n)

theorem never_perfect (k : ℕ) :
    seen readAll k (fun _ => false) = seen readAll k (after k) ∧
      priceFraction (fun _ => false) ≠ priceFraction (after k) := by
  have e : front (bits k) (fun _ => false) = front (bits k) (after k) := by
    funext i
    simp [front,after,i.isLt.not_ge]
  refine ⟨congrArg (readAll.read k) e,?_⟩
  rw [(all_zero _).mpr (fun _ => rfl)]
  intro eq
  have g := (all_zero _).mp eq.symm (bits k)
  simp [after] at g

end
end D0.PhiTest
