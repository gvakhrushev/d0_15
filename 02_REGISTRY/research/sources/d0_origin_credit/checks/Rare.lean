import Ledger

/-!
A vanishing fraction cannot have finite mean saving when the original
ticket grows at the measured scene rate. This includes empty cells.
-/
noncomputable section
namespace D0.Origin.Rare
open D0.ScenePrice D0.Far D0.Stationary Filter
open scoped Topology

theorem cap (m : ℕ → ℕ) (x : Zone) (n w : ℕ) :
    priceOf m x n ≤ w ↔ m n ≤ Nat.fib (w+1) * places x n := by
  rw [priceOf,exact_price,quotient,Nat.ceil_le,
    div_le_iff₀ (by exact_mod_cast room x n : 0 < (places x n : ℝ))]
  norm_cast

theorem double (a : ℕ) (h : 0 < a) : Nat.fib (a+1) ≤ 2 * Nat.fib a := by
  obtain ⟨i,rfl⟩ := Nat.exists_eq_succ_of_ne_zero h.ne'
  change Nat.fib (i+2) ≤ 2 * Nat.fib (i+1)
  rw [Nat.fib_add_two]
  have : Nat.fib i ≤ Nat.fib (i+1) := Nat.fib_mono (Nat.le_succ i)
  omega

theorem slack (m : ℕ → ℕ) (x : Zone) (n : ℕ) :
    Nat.fib (priceOf m x n+1) * places x n ≤ 2*m n + places x n := by
  by_cases z : priceOf m x n = 0
  · simp [z]
  have lo : Nat.fib (priceOf m x n)*places x n < m n := by
    by_contra! e
    have q := (cap m x n (priceOf m x n - 1)).mpr (by rwa [Nat.sub_add_cancel (by omega)])
    omega
  have h := Nat.mul_le_mul_right (places x n) (double _ (Nat.pos_of_ne_zero z))
  rw [mul_assoc] at h
  omega

theorem power (a b : ℕ) (h : 0 < a) : Nat.fib (a+b) ≤ 2^b * Nat.fib a := by
  induction b with
  | zero => simp
  | succ b ih =>
    rw [pow_succ',mul_assoc]
    exact (double (a+b) (by omega)).trans (Nat.mul_le_mul_left _ ih)

theorem bound {m l : ℕ → ℕ} {x : Zone} {n b : ℕ}
    (h : priceOf m x n ≤ priceOf l x n + b) :
    m n ≤ 2^b*(2*l n + places x n) := by
  have price := (cap _ _ _ _).mp h
  rw [Nat.add_right_comm] at price
  have higher := Nat.mul_le_mul_right (places x n) (power (priceOf l x n+1) b (by omega))
  rw [mul_assoc] at higher
  exact (price.trans higher).trans (Nat.mul_le_mul_left _ (slack l x n))

theorem no_finite_mean {g : ℕ → ℝ}
    (large : ∀ b : ℕ, ∀ᶠ n in atTop, (b : ℝ) ≤ g n)
    {L : ℝ} (fin : Tendsto (mean g) atTop (𝓝 L)) : False := by
  obtain ⟨b,hb⟩ := exists_nat_gt L
  obtain ⟨n,hn⟩ := eventually_atTop.1 (large b)
  let c := ledger g n - n*(b:ℝ)
  have low : Tendsto (fun N : ℕ => (b:ℝ) + c/N) atTop (𝓝 (b:ℝ)) := by
    simpa only [add_zero] using
      (tendsto_const_div_atTop_nhds_zero_nat c).const_add (b:ℝ)
  apply hb.not_ge
  apply le_of_tendsto_of_tendsto low fin
  filter_upwards [eventually_ge_atTop (n+1)] with N hN
  have pos : 0 < (N:ℝ) := by exact_mod_cast (by omega : 0 < N)
  have high : ((N-n:ℕ):ℝ)*b ≤ ∑ i ∈ Finset.range (N-n), g (n+i+1) := by
    simpa using (Finset.sum_le_sum (s:=Finset.range (N-n)) (f:=fun _ => (b:ℝ))
      (g:=fun i => g (n+i+1)) (fun i _ => hn _ (by omega)))
  rw [Nat.cast_sub (by omega)] at high
  have sum : ledger g N = ledger g n + ∑ i ∈ Finset.range (N-n), g (n+i+1) := by
    unfold ledger
    rw [← Finset.sum_range_add (fun i => g (i+1)) n (N-n),Nat.add_sub_of_le (by omega)]
  change (b:ℝ) + c/N ≤ ledger g N / N
  rw [sum]
  unfold c
  field_simp
  linarith

theorem positive {p r k : ℝ} (h : Scale p r k)
    {m l : ℕ → ℕ} {x : Zone} {a f L : ℝ}
    (pos : ∀ n, 0 < m n) (pa : 0 < a)
    (law : Tendsto (fun n => ((m n : ℝ)/places x n)/r^n) atTop (𝓝 a))
    (share : Tendsto (proportion l m) atTop (𝓝 f))
    (fin : Tendsto (mean (diff (priceOf m x) (priceOf l x))) atTop (𝓝 L)) :
    0 < f := by
  have nn : 0 ≤ f := ge_of_tendsto share
    (Eventually.of_forall (fun n => by unfold proportion; positivity))
  by_contra! small
  have zero := le_antisymm small nn
  subst f
  have hr : 1 < r := by linarith [h.left]
  have rp : 0 < r := by linarith
  have tiny : Tendsto (fun n : ℕ => (1:ℝ)/r^n) atTop (𝓝 0) := by
    simpa only [one_div,inv_pow] using
      (tendsto_pow_atTop_nhds_zero_of_lt_one (inv_nonneg.mpr rp.le) (inv_lt_one_of_one_lt₀ hr))
  have vanish : Tendsto (fun n => ((l n:ℝ)/places x n)/r^n) atTop (𝓝 0) := by
    have lim := law.mul share
    rw [mul_zero] at lim
    refine lim.congr' (Eventually.of_forall ?_)
    intro n
    have nonzero : (m n:ℝ) ≠ 0 := by exact_mod_cast (pos n).ne'
    have slots : (places x n:ℝ) ≠ 0 := by exact_mod_cast (room x n).ne'
    unfold proportion
    field_simp
  refine no_finite_mean (fun b => ?_) fin
  have left := (((vanish.const_mul 2).add tiny).const_mul ((2:ℝ)^b))
  rw [mul_zero,zero_add,mul_zero] at left
  filter_upwards [left.eventually_lt law pa] with n large
  have slots : (0:ℝ) < places x n := by exact_mod_cast room x n
  have gt : priceOf l x n + b < priceOf m x n := by
    by_contra! bad
    have no : (m n:ℝ) ≤ 2^b*(2*(l n:ℝ) + places x n) := by exact_mod_cast bound bad
    field_simp at large
    linarith
  rw [diff,le_sub_iff_add_le,add_comm]
  exact_mod_cast gt.le

end D0.Origin.Rare

#print axioms D0.Origin.Rare.cap
#print axioms D0.Origin.Rare.double
#print axioms D0.Origin.Rare.slack
#print axioms D0.Origin.Rare.power
#print axioms D0.Origin.Rare.bound
#print axioms D0.Origin.Rare.no_finite_mean
#print axioms D0.Origin.Rare.positive
