import OldAddress

/-! The least integer stopping budget and its exact logarithmic band. -/
noncomputable section
namespace D0.Far
open D0.Stationary Filter Real
open scoped Topology

theorem enough_bits (m : ℕ) : ∃ w, m ≤ Nat.fib (w+1) :=
  ⟨m+4,le_trans (by omega : m ≤ m+4+1) (Nat.le_fib_self (by omega))⟩

def fee (m : ℕ) : ℕ := Nat.find (enough_bits m)

theorem fits (m : ℕ) : m ≤ Nat.fib (fee m+1) := Nat.find_spec (enough_bits m)

theorem exact_price (m w : ℕ) : fee m ≤ w ↔ m ≤ Nat.fib (w+1) :=
  ⟨fun h => (fits m).trans (Nat.fib_mono (by omega)), Nat.find_min' (enough_bits m)⟩

theorem low {m : ℕ} (h : 0 < m) : Nat.fib (fee m) < m := by
  by_cases free : fee m = 0
  · simpa [free] using h
  by_contra! e
  have better := (exact_price m (fee m-1)).mpr (by rwa [Nat.sub_add_cancel (by omega)])
  omega

theorem subdivision (s x : D0.ScenePrice.Zone) (T n w : ℕ) :
    fee (address s x T n) ≤ w ↔ labels s T n ≤ Nat.fib (w+1) * places x n := by
  rw [exact_price,invoice]

variable {p r k : ℝ} (h : Scale p r k)
include h

theorem fib (n : ℕ) :
    (Nat.fib n:ℝ)*(2*p-1) = p^n-(1-p)^n := by
  induction n using Nat.twoStepInduction with
  | zero => norm_num
  | one => norm_num; ring
  | more n a b =>
    rw [Nat.fib_add_two, Nat.cast_add,add_mul,a,b,pow_add p n 2,pow_add (1-p) n 2,
      pow_succ p n,pow_succ (1-p) n]
    linear_combination ((1-p)^n-p^n)*h.golden

theorem fib_ratio : Tendsto (fun n : ℕ => (Nat.fib n:ℝ) / p^n)
    atTop (𝓝 (1/(2*p-1))) := by
  have pos : 0 < p := by linarith [h.lo]
  have den : 0 < 2*p-1 := by linarith [h.lo]
  have small : ‖(1-p)/p‖ < 1 := by
    rw [Real.norm_eq_abs,abs_div,abs_of_pos pos,
      abs_of_neg (by linarith [h.lo] : 1-p < 0),div_lt_iff₀ pos]
    linarith
  have e := ((tendsto_pow_atTop_nhds_zero_of_norm_lt_one small).const_sub 1).div_const (2*p-1)
  rw [sub_zero] at e
  apply e.congr'
  filter_upwards with n
  rw [div_pow]
  field_simp
  apply (div_eq_iff (show p*2-1≠0 by linarith)).mpr
  linarith [fib h n]

theorem log_price : Tendsto (fun n : ℕ => logb p (Nat.fib n) - n)
    atTop (𝓝 (logb p (1/(2*p-1)))) := by
  have pos : 0 < p := by linarith [h.lo]
  have w : logb p p = 1 := by
    simpa only [rpow_one] using (logb_rpow (x:=(1:ℝ)) pos (by linarith [h.lo]))
  have den : 0 < 2*p-1 := by linarith [h.lo]
  have limit := (fib_ratio h).logb (b:=p) (by positivity)
  apply limit.congr'
  filter_upwards [eventually_gt_atTop 0] with n hn
  rw [logb_div (by exact_mod_cast (Nat.fib_pos.mpr hn).ne') (pow_ne_zero n pos.ne'),
    logb_pow,w,mul_one]

theorem area {u : ℝ} (a : 0 < u) {P : ℕ → ℕ}
    (g : Tendsto (fun n : ℕ => (P n:ℝ)/r^n) atTop (𝓝 u)) :
    Tendsto (fun n => logb p (P n) - k*n) atTop (𝓝 (logb p u)) ∧
    Tendsto (fun n => fee (P n)) atTop atTop := by
  have pos : 0 < p := by linarith [h.lo]
  have up : 1 < r := by linarith [h.left]
  have rp : 0 < r := by linarith
  have size : Tendsto (fun n => (P n:ℝ)) atTop atTop := by
    have tall := g.pos_mul_atTop a (tendsto_pow_atTop_atTop_of_one_lt up)
    simpa only [div_mul_cancel₀ _ (pow_ne_zero _ rp.ne')] using tall
  constructor
  · apply (g.logb (b:=p) a.ne').congr'
    filter_upwards [size.eventually (eventually_gt_atTop 0)] with n hn
    have law : logb p r = k := by rw [← h.rate,logb_rpow pos (by linarith [h.lo])]
    rw [logb_div hn.ne' (pow_ne_zero _ rp.ne'),logb_pow,law,mul_comm]
  · apply tendsto_atTop.2
    intro j
    filter_upwards [size.eventually (eventually_gt_atTop (Nat.fib (j+1):ℝ))] with n large
    by_contra! short
    exact (not_le.mpr large) (by exact_mod_cast (exact_price (P n) j).mp short.le)

theorem discrete {u : ℝ} (a : 0 < u) {P : ℕ → ℕ}
    (g : Tendsto (fun n : ℕ => (P n:ℝ)/r^n) atTop (𝓝 u)) :
    Rounded k (logb p u - logb p (1/(2*p-1)) - 1) (fun n => fee (P n)) := by
  obtain ⟨A,B⟩ := area h a g
  have l := A.sub ((log_price h).comp B)
  have t := A.sub ((log_price h).comp ((tendsto_add_atTop_nat 1).comp B))
  have hp : 1 < p := by linarith [h.lo]
  intro ε he
  filter_upwards [B.eventually (eventually_gt_atTop 0),
    t.eventually (lt_mem_nhds (show logb p u - logb p (1/(2*p-1))-ε <
      logb p u - logb p (1/(2*p-1)) by linarith)),
    l.eventually (gt_mem_nhds (show logb p u - logb p (1/(2*p-1)) <
      logb p u - logb p (1/(2*p-1))+ε by linarith))] with n pos below above
  have msg : 0 < P n := by
    by_contra! hz
    have := (exact_price (P n) 0).mpr (by omega)
    omega
  have l1 := logb_le_logb_of_le hp (show (0:ℝ)<P n by exact_mod_cast msg)
    (by exact_mod_cast fits (P n) : (P n:ℝ) ≤ Nat.fib (fee (P n)+1))
  have l2 := logb_lt_logb hp (show (0:ℝ)<Nat.fib (fee (P n)) by
      exact_mod_cast Nat.fib_pos.mpr pos)
    (by exact_mod_cast low msg : (Nat.fib (fee (P n)):ℝ) < P n)
  simp only [Function.comp_apply,Nat.cast_add,Nat.cast_one] at below above
  constructor <;> linarith

#print axioms exact_price
#print axioms subdivision
#print axioms fib
#print axioms fib_ratio
#print axioms log_price
#print axioms area
#print axioms discrete
end D0.Far
