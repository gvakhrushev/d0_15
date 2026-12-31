import Deadline

/-!
A bound independent of the interruption date and the comparison
scale. The two old accounts will share the same date and precision.
-/
noncomputable section
namespace D0.Origin.Sequence
open D0.ScenePrice D0.Bias D0.Stationary D0.Far

variable {p r k : ℝ} (h : Scale p r k)
include h

theorem partition_count (s x : Zone) (T n : ℕ) :
    0.74*r^(n+T) ≤ D0.Far.split s x T n ∧ D0.Far.split s x T n ≤ 1.36*r^(n+T) := by
  have rp : 0 < r := by linarith [h.left]
  have n0 : 0 < (entries n x:ℝ) := by exact_mod_cast (nonempty n x)
  have stop : 0 < (places x n:ℝ) := by exact_mod_cast room x n
  have a := counts_est h (3*n+T) s
  have b := counts_est h n x
  rw [show 3*n+T = n+T+2*n by omega,pow_add,pow_mul] at a
  have lo := pow_le_pow_left₀ (by positivity) b.1 2
  have hi := pow_le_pow_left₀ (by positivity) b.2 2
  unfold D0.Far.split
  rw [le_div_iff₀ stop,div_le_iff₀ stop]
  unfold labels places
  rw [show 3*n+T = n+T+2*n by omega]
  push_cast
  rw [show (r^2)^n = (r^n)^2 by rw [← pow_mul,mul_comm,pow_mul]] at a
  constructor
  · linarith only [a.1,mul_le_mul_of_nonneg_left hi (pow_pos rp (n+T)).le,
      show 0 < r^(n+T)*(r^n)^2 from by positivity]
  · linarith only [a.2,mul_le_mul_of_nonneg_left lo (pow_pos rp (n+T)).le,
      show 0 < r^(n+T)*(r^n)^2 from by positivity]

theorem tick_power (s x : Zone) (T : ℕ) {n : ℕ} (pos : 0 < n) :
    0.95*r^(n+T) ≤ p^(old s x T n) ∧ p^(old s x T n) ≤ 3.1*r^(n+T) := by
  have rp : 1 < r := by linarith [h.left]
  have pp : 0 < p := by linarith [h.lo]
  have b := partition_count h s x T n
  have many : 13 < D0.Far.split s x T n := by
    have e := pow_le_pow_right₀ rp.le (show 1 ≤ n+T by omega)
    rw [pow_one] at e
    linarith [h.left]
  let a := D0.Far.address s x T n
  have enough : D0.Far.split s x T n ≤ a := Nat.le_ceil _
  have size : 13 < a := by exact_mod_cast many.trans_le enough
  have large : 7 ≤ D0.Far.fee a := by
    by_contra! q
    have few := (exact_price a 6).mp (by omega)
    exact size.not_ge (few.trans (by decide))
  have below : (Nat.fib (D0.Far.fee a):ℝ) < D0.Far.split s x T n :=
    lt_of_not_ge (fun t => (D0.Far.low (by omega : 0 < a)).not_ge (Nat.ceil_le.mpr t))
  have above : D0.Far.split s x T n ≤ (Nat.fib (D0.Far.fee a+1):ℝ) :=
    enough.trans (Nat.cast_le.mpr (D0.Far.fits a))
  have lower := b.1.trans above
  have upper := below.trans_le b.2
  change 0.95*r^(n+T) ≤ p^(D0.Far.fee a) ∧ p^(D0.Far.fee a) ≤ 3.1*r^(n+T)
  obtain ⟨j,eq⟩ : ∃ j, D0.Far.fee a = j+2 := ⟨D0.Far.fee a - 2, by omega⟩
  have fib := fib_est h j (by omega)
  rw [eq] at upper lower ⊢
  rw [pow_add p j,h.golden]
  constructor
  · nlinarith only [lower,fib.2,mul_le_mul_of_nonneg_left h.lo.le (pow_pos pp j).le,
      pow_pos pp j]
  · nlinarith only [upper,fib.1,mul_le_mul_of_nonneg_left h.hi.le (pow_pos pp j).le,
      pow_pos pp j]

theorem two_dates (s x z t : Zone) (T U : ℕ) {n : ℕ} (pos : 0 < n) :
    (old s x T n:ℝ) + k*(n+U:ℕ) ≤ (old z t U n:ℝ) + k*(n+T:ℕ) + 5/2 := by
  have hp : 1 < p := by linarith [h.lo]
  have zero : 0 < p := by linarith
  have greater : 62/19 < p^((5:ℝ)/2) := by
    have sq : (p^((5:ℝ)/2))^2 = p^5 := by
      rw [sq,← Real.rpow_add zero,show (5:ℝ)/2+5/2=(5:ℕ) by norm_num,Real.rpow_natCast]
    have w := pow_le_pow_left₀ (by norm_num) h.lo.le 5
    nlinarith only [sq,w,Real.rpow_pos_of_pos zero ((5:ℝ)/2)]
  have a := (tick_power h s x T pos).2
  have b := (tick_power h z t U pos).1
  have rp : 0 < r := by linarith [h.left]
  by_contra! gt
  have wrong := Real.rpow_lt_rpow_of_exponent_lt hp gt
  have units (i : ℕ) : p^(k*i) = r^i := by rw [Real.rpow_mul zero.le,h.rate,Real.rpow_natCast]
  rw [Real.rpow_add zero,Real.rpow_add zero,Real.rpow_add zero,units,units,
    Real.rpow_natCast,Real.rpow_natCast] at wrong
  linarith only [wrong,mul_le_mul_of_nonneg_right a (pow_pos rp (n+U)).le,
    mul_le_mul_of_nonneg_right b (pow_pos rp (n+T)).le,
    mul_le_mul_of_nonneg_left greater.le (mul_pos (pow_pos zero (old z t U n)) (pow_pos rp (n+T))).le]

theorem endpoints (s t : Zone) (d T : ℕ) (time : d ≤ T) {n : ℕ} (pos : 0 < n) :
    |(old t t (T-d) n:ℝ) - old s s T n + k*d| ≤ 5/2 := by
  have a := two_dates h s s t t T (T-d) pos
  have b := two_dates h t t s s (T-d) T pos
  simp only [Nat.cast_add,Nat.cast_sub time] at a b
  exact abs_le.mpr (by constructor <;> linarith)

theorem angle (s t : Zone) : |potential p r s t| ≤ 1/2 := by
  have one (s t : Zone) : potential p r s t ≤ 1/2 := by
    have hp : 1 < p := by linarith [h.lo]
    have zero : 0 < p := by linarith
    have head (u : Zone) : 0 < r+size u := by cases u <;> unfold size <;> linarith [h.left]
    have bound : 6/5 ≤ p^((1:ℝ)/2) := by
      have a : (p^((1:ℝ)/2))^2 = p := by
        rw [sq,← Real.rpow_add zero,show (1:ℝ)/2+1/2=1 by norm_num,Real.rpow_one]
      nlinarith only [a,h.lo,Real.rpow_pos_of_pos zero ((1:ℝ)/2)]
    have small : r+size t ≤ 6/5*(r+size s) := by
      cases t <;> cases s <;> unfold size <;> linarith [h.left]
    have e : potential p r s t = Real.logb p ((r+size t)/(r+size s)) := by
      unfold potential
      rw [Real.logb_div one_ne_zero (head s).ne',Real.logb_div one_ne_zero (head t).ne',
        Real.logb_div (head t).ne' (head s).ne']
      ring
    by_contra! gt
    have high := Real.rpow_lt_rpow_of_exponent_lt hp gt
    rw [e,Real.rpow_logb zero hp.ne' (div_pos (head t) (head s))] at high
    exact high.not_ge (((div_le_iff₀ (head s)).mpr small).trans bound)
  refine abs_le.mpr ⟨?_,one s t⟩
  have rev := one t s
  unfold potential at *
  linarith

#print axioms D0.Origin.Sequence.partition_count
#print axioms D0.Origin.Sequence.tick_power
#print axioms D0.Origin.Sequence.two_dates
#print axioms D0.Origin.Sequence.endpoints
#print axioms D0.Origin.Sequence.angle
end D0.Origin.Sequence
