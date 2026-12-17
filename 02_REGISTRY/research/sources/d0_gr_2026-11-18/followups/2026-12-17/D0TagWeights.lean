import Mathlib.Data.Real.Basic
import Mathlib.Tactic.FieldSimp
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.LinearCombination
import Mathlib.Tactic.NormNum
import Mathlib.Tactic.Positivity
import Mathlib.Tactic.Ring

/-!
Local lossless directions of a two-port block with arbitrary integer
exponents. No parity assumptions on individual entries.
-/

namespace D0TagWeights

noncomputable def gap (x d y z : ℝ) : ℝ :=
  1 - x^2 - d^2 - y^2 - z^2 + (x*d + y*z)^2

theorem swap_d (x d y z : ℝ) : gap x d y z = gap d x y z := by unfold gap; ring
theorem swap_z (x d y z : ℝ) : gap x d y z = gap x d z y := by unfold gap; ring
theorem swap_pairs (x d y z : ℝ) : gap x d y z = gap y z x d := by unfold gap; ring

theorem slice (x X d y z : ℝ) (hx : 0 < x) (le : x ≤ X)
    (hd : d^2 ≤ 1) (lo : 0 ≤ gap 0 d y z) (hi : 0 < gap X d y z) :
    0 < gap x d y z := by
  have hp := hx.trans_le le
  have h : 0 < X * gap x d y z := by
    have eq : X * gap x d y z = (X-x) * gap 0 d y z + x * gap X d y z +
        (1-d^2)*x*X*(X-x) := by unfold gap; ring
    rw [eq]
    exact add_pos_of_pos_of_nonneg
      (add_pos_of_nonneg_of_pos (mul_nonneg (sub_nonneg.mpr le) lo) (mul_pos hx hi))
      (mul_nonneg (mul_nonneg (mul_nonneg (sub_nonneg.mpr hd) hx.le) hp.le)
        (sub_nonneg.mpr le))
  exact pos_of_mul_pos_right h hp.le

theorem face (d y z D Y Z : ℝ)
    (d0 : 0 ≤ d) (y0 : 0 ≤ y) (z0 : 0 ≤ z)
    (dd : d ≤ D) (yy : y ≤ Y) (zz : z ≤ Z) (y1 : Y^2 ≤ 1) (z1 : Z^2 ≤ 1)
    (h : D^2 ≤ (1-Y^2)*(1-Z^2)) : 0 ≤ gap 0 d y z := by
  have e : gap 0 d y z = (1-y^2)*(1-z^2)-d^2 := by unfold gap; ring
  rw [e]
  exact sub_nonneg.mpr (((pow_le_pow_left₀ d0 dd 2).trans h).trans
    (mul_le_mul (sub_le_sub_left (pow_le_pow_left₀ y0 yy 2) _)
      (sub_le_sub_left (pow_le_pow_left₀ z0 zz 2) _) (sub_nonneg.mpr z1)
      (sub_nonneg.mpr ((pow_le_pow_left₀ y0 yy 2).trans y1))))

theorem box (x d y z X D Y Z : ℝ) (hx : 0 < x) (hd : 0 < d)
    (hy : 0 < y) (hz : 0 < z) (xx : x ≤ X) (dd : d ≤ D) (yy : y ≤ Y) (zz : z ≤ Z)
    (dX : D ≤ X) (zY : Z ≤ Y) (x1 : X^2 ≤ 1) (y1 : Y^2 ≤ 1)
    (capX : X^2 ≤ (1-Y^2)*(1-Z^2)) (capY : Y^2 ≤ (1-X^2)*(1-D^2))
    (top : 0 < gap X D Y Z) : 0 < gap x d y z := by
  have hp := hx.le.trans xx
  have dp := hd.le.trans dd
  have yp := hy.le.trans yy
  have zp := hz.le.trans zz
  have d1 := (pow_le_pow_left₀ dp dX 2).trans x1
  have z1 := (pow_le_pow_left₀ zp zY 2).trans y1
  apply slice _ X _ _ _ hx xx ((pow_le_pow_left₀ hd.le dd 2).trans d1)
  · exact face _ _ _ X Y Z hd.le hy.le hz.le (dd.trans dX) yy zz y1 z1 capX
  rw [swap_d]
  apply slice _ D _ _ _ hd dd x1
  · exact face _ _ _ X Y Z hp hy.le hz.le le_rfl yy zz y1 z1 capX
  rw [swap_d, swap_pairs]
  apply slice _ Y _ _ _ hy yy ((pow_le_pow_left₀ hz.le zz 2).trans z1)
  · exact face _ _ _ Y X D hz.le hp dp (zz.trans zY) le_rfl le_rfl x1 d1 capY
  rw [swap_d]
  apply slice _ Z _ _ _ hz zz y1
  · exact face _ _ _ Y X D yp hp dp le_rfl le_rfl le_rfl x1 d1 capY
  rw [swap_d, swap_pairs]
  exact top

theorem bounds (a : ℝ) (pos : 0 < a) (eq : a^4+a^2 = 1) :
    78615/100000 < a ∧ a < 78616/100000 := by
  constructor
  · by_contra! h
    linarith [pow_le_pow_left₀ pos.le h 4, pow_le_pow_left₀ pos.le h 2]
  · by_contra! h
    linarith [pow_le_pow_left₀ (by norm_num : (0:ℝ) ≤ 78616/100000) h 4,
      pow_le_pow_left₀ (by norm_num : (0:ℝ) ≤ 78616/100000) h 2]

theorem bound_pp (a : ℝ) (pos : 0 < a) (eq : a^4+a^2 = 1) :
    0 < gap (a^2) (a^2) (a^2) (a^2) := by
  have b := bounds a pos eq
  have rewrite : gap (a^2) (a^2) (a^2) (a^2) = 5 - 8*a^2 := by
    unfold gap
    linear_combination (4*a^4 - 4*a^2 + 4) * eq
  rw [rewrite]
  linarith only [pow_le_pow_left₀ pos.le b.2.le 2]

theorem bound_aa (a : ℝ) (pos : 0 < a) (eq : a^4+a^2 = 1) :
    0 < gap a a (a^4) (a^4) := by
  have b := bounds a pos eq
  have rewrite : gap a a (a^4) (a^4) = 5 - 8*a^2 := by
    unfold gap
    linear_combination (a^12 - a^10 + 2*a^8 - a^6 + a^4 - 2*a^2 + 4) * eq
  rw [rewrite]
  linarith only [pow_le_pow_left₀ pos.le b.2.le 2]

theorem bound_mix (a : ℝ) (pos : 0 < a) (eq : a^4+a^2 = 1) :
    0 < gap a (a^2) (a^3) (a^4) := by
  have b := bounds a pos eq
  have rewrite : gap a (a^2) (a^3) (a^4) = 26*a^2 - 16 := by
    unfold gap
    linear_combination (a^10 - a^8 + 4*a^6 - 6*a^4 + 10*a^2 - 17) * eq
  rw [rewrite]
  linarith only [pow_le_pow_left₀ (by norm_num : (0:ℝ) ≤ 78615/100000) b.1.le 2]

theorem bound_ca (a : ℝ) (pos : 0 < a) (eq : a^4+a^2 = 1) :
    0 < (1-(a^4)^2)*(1-(a^4)^2)-a^2 := by
  have b := bounds a pos eq
  have rewrite : (1-(a^4)^2)*(1-(a^4)^2)-a^2 = 10 - 16*a^2 := by
    linear_combination (a^12 - a^10 + 2*a^8 - 3*a^6 + 3*a^4 - 6*a^2 + 9) * eq
  rw [rewrite]
  linarith only [pow_le_pow_left₀ pos.le b.2.le 2]

theorem bound_cm (a : ℝ) (pos : 0 < a) (eq : a^4+a^2 = 1) :
    0 < (1-(a^3)^2)*(1-(a^4)^2)-a^2 := by
  have b := bounds a pos eq
  have rewrite : (1-(a^3)^2)*(1-(a^4)^2)-a^2 = 13*a^2 - 8 := by
    linear_combination (a^10 - a^8 + 2*a^6 - 4*a^4 + 5*a^2 - 9) * eq
  rw [rewrite]
  linarith only [pow_le_pow_left₀ (by norm_num : (0:ℝ) ≤ 78615/100000) b.1.le 2]

theorem bound_s9 (a : ℝ) (pos : 0 < a) (eq : a^4+a^2 = 1) :
    0 < gap a (a^9) (a^3) (a^3) := by
  have b := bounds a pos eq
  have rewrite : gap a (a^9) (a^3) (a^3) = 89 - 144*a^2 := by
    unfold gap
    linear_combination (a^16 - 2*a^14 + 5*a^12 - 7*a^10 + 13*a^8 - 20*a^6 + 33*a^4 - 55*a^2 + 88) * eq
  rw [rewrite]
  linarith only [pow_le_pow_left₀ pos.le b.2.le 2]

theorem bound_s2 (a : ℝ) (pos : 0 < a) (eq : a^4+a^2 = 1) :
    0 < gap a (a^2) (a^3) (a^3) := by
  have b := bounds a pos eq
  have rewrite : gap a (a^2) (a^3) (a^3) = -6*a^3 - 10*a^2 + 4*a + 6 := by
    unfold gap
    linear_combination (a^8 - a^6 + 2*a^5 + 2*a^4 - 2*a^3 - 4*a^2 + 4*a + 5) * eq
  rw [rewrite]
  linarith only [b.1,
    pow_le_pow_left₀ pos.le b.2.le 2,
    pow_le_pow_left₀ pos.le b.2.le 3]

theorem bound_s10 (a : ℝ) (pos : 0 < a) (eq : a^4+a^2 = 1) :
    0 < -(gap a (a^10) (a^3) (a^3)) := by
  have b := bounds a pos eq
  have rewrite : -(gap a (a^10) (a^3) (a^3)) = 42*a^3 - 131*a^2 - 26*a + 81 := by
    unfold gap
    linear_combination (-a^18 + 2*a^16 - 3*a^14 - 2*a^13 + 5*a^12 + 2*a^11 - 8*a^10 - 4*a^9 + 12*a^8 + 6*a^7 - 20*a^6 - 10*a^5 + 32*a^4 + 16*a^3 - 50*a^2 - 26*a + 82) * eq
  rw [rewrite]
  linarith only [b.2,
    pow_le_pow_left₀ pos.le b.2.le 2,
    pow_le_pow_left₀ (by norm_num : (0:ℝ) ≤ 78615/100000) b.1.le 3]

theorem bound_dif6 (a : ℝ) (pos : 0 < a) (eq : a^4+a^2 = 1) :
    0 < 1-a^2-a^3+(1-a^3)*a^6 := by
  have b := bounds a pos eq
  have rewrite : 1-a^2-a^3+(1-a^3)*a^6 = 2*a^3 + a^2 - 2*a := by
    linear_combination (-a^5 + a^3 + a^2 - 2*a - 1) * eq
  rw [rewrite]
  linarith only [b.2,
    pow_le_pow_left₀ (by norm_num : (0:ℝ) ≤ 78615/100000) b.1.le 2,
    pow_le_pow_left₀ (by norm_num : (0:ℝ) ≤ 78615/100000) b.1.le 3]

theorem bound_dif7 (a : ℝ) (pos : 0 < a) (eq : a^4+a^2 = 1) :
    0 < -(1-a^2-a^3+(1-a^3)*a^7) := by
  have b := bounds a pos eq
  have rewrite : -(1-a^2-a^3+(1-a^3)*a^7) = -a^3 + 6*a^2 + a - 4 := by
    linear_combination (a^6 - a^4 - a^3 + 2*a^2 + a - 3) * eq
  rw [rewrite]
  linarith only [b.1,
    pow_le_pow_left₀ (by norm_num : (0:ℝ) ≤ 78615/100000) b.1.le 2,
    pow_le_pow_left₀ pos.le b.2.le 3]

theorem low_all (a : ℝ) (pos : 0 < a) (eq : a^4+a^2 = 1)
    (x d y z : ℝ) (hx : 0 < x) (hd : 0 < d) (hy : 0 < y) (hz : 0 < z)
    (xx : x ≤ a^2) (dd : d ≤ a^2) (yy : y ≤ a^2) (zz : z ≤ a^2) :
    0 < gap x d y z := by
  have one : (a^2)^2 ≤ 1 := by linarith [sq_nonneg a]
  have cap : (a^2)^2 ≤ (1-(a^2)^2)*(1-(a^2)^2) := by
    rw [show 1-(a^2)^2 = a^2 by linarith]
    exact le_of_eq (pow_two (a^2))
  exact box x d y z _ _ _ _ hx hd hy hz xx dd yy zz le_rfl le_rfl one one cap cap
    (bound_pp a pos eq)

theorem low_cross (a : ℝ) (pos : 0 < a) (eq : a^4+a^2 = 1)
    (d y z : ℝ) (hd : 0 < d) (hy : 0 < y) (hz : 0 < z)
    (dd : d ≤ a) (yy : y ≤ a^4) (zz : z ≤ a^4) : 0 < gap a d y z := by
  have one : a ≤ 1 := by linarith [(bounds a pos eq).2]
  have cap : (a^4)^2 ≤ (1-a^2)*(1-a^2) := by
    rw [show 1-a^2 = a^4 by linarith]
    exact le_of_eq (pow_two (a^4))
  exact box a d y z a a (a^4) (a^4) pos hd hy hz le_rfl dd yy zz le_rfl le_rfl
    (pow_le_one₀ pos.le one) (pow_le_one₀ (by positivity) (pow_le_one₀ pos.le one))
    (sub_nonneg.mp (bound_ca a pos eq).le) cap (bound_aa a pos eq)

theorem low_mixed (a : ℝ) (pos : 0 < a) (eq : a^4+a^2 = 1)
    (d z : ℝ) (hd : 0 < d) (hz : 0 < z) (dd : d ≤ a^2) (zz : z ≤ a^4) :
    0 < gap a d (a^3) z := by
  have one : a ≤ 1 := by linarith [(bounds a pos eq).2]
  have cap : (a^3)^2 ≤ (1-a^2)*(1-(a^2)^2) := by
    rw [show 1-a^2 = a^4 by linarith, show 1-(a^2)^2 = a^2 by linarith]
    exact le_of_eq (by ring)
  have h := pow_le_pow_of_le_one pos.le one (show 3 ≤ 4 by decide)
  exact box a d (a^3) z a (a^2) (a^3) (a^4) pos hd (by positivity) hz le_rfl dd
    le_rfl zz (by nlinarith) h (pow_le_one₀ pos.le one)
    (pow_le_one₀ (by positivity) (pow_le_one₀ pos.le one))
    (sub_nonneg.mp (bound_cm a pos eq).le) cap (bound_mix a pos eq)

theorem both_large (a : ℝ) (pos : 0 < a) (eq : a^4+a^2 = 1)
    (k : ℕ) (hk : 3 ≤ k) : gap a a (a^3) (a^k) ≠ 0 := by
  have one : a < 1 := by linarith [(bounds a pos eq).2]
  have bound := pow_le_pow_of_le_one pos.le one.le hk
  have a3 := pow_lt_one₀ pos.le one (by decide : 3 ≠ 0)
  have e : gap a a (a^3) (a^k) = (1-a^2-a^3+(1-a^3)*a^k) *
      (1-a^2-a^3*a^k + (a^3-a^k)) := by unfold gap; ring
  have right : 0 < 1-a^2-a^3*a^k + (a^3-a^k) := by
    have lt : a^3*a^k < a^4 := by
      rw [← pow_add]
      exact pow_lt_pow_right_of_lt_one₀ pos one (by omega)
    linarith
  rw [e]
  apply mul_ne_zero _ right.ne'
  rcases le_or_gt k 6 with lo | hi
  · have cmp := pow_le_pow_of_le_one pos.le one.le lo
    exact ne_of_gt (by linarith [bound_dif6 a pos eq,
      mul_le_mul_of_nonneg_left cmp (sub_nonneg.mpr a3.le)])
  · have cmp := pow_le_pow_of_le_one pos.le one.le (show 7 ≤ k by omega)
    exact ne_of_lt (by linarith [bound_dif7 a pos eq,
      mul_le_mul_of_nonneg_left cmp (sub_nonneg.mpr a3.le)])

theorem two_thirds (a : ℝ) (pos : 0 < a) (eq : a^4+a^2 = 1)
    (k : ℕ) (hk : 2 ≤ k) : gap a (a^k) (a^3) (a^3) ≠ 0 := by
  have one : a < 1 := by linarith [(bounds a pos eq).2]
  have cap := pow_le_pow_of_le_one pos.le one.le hk
  have lp : 0 < 1-a^2 := sub_pos.mpr (pow_lt_one₀ pos.le one (by decide : 2 ≠ 0))
  rcases le_or_gt k 9 with lo | hi
  · have st := pow_le_pow_of_le_one pos.le one.le lo
    have h : a^9 < a^2 := pow_lt_pow_right_of_lt_one₀ pos one (show 2 < 9 by decide)
    have mid : 0 < (a^2-a^9)*gap a (a^k) (a^3) (a^3) := by
      have left := mul_pos (sub_pos.mpr h) (bound_s9 a pos eq)
      have lower := sub_nonneg.mpr st
      have upper := sub_nonneg.mpr cap
      have mix := mul_nonneg (mul_nonneg (mul_nonneg lower upper) lp.le) (sub_nonneg.mpr h.le)
      by_cases he : a^k = a^9
      · rw [he]; exact left
      have right := mul_pos (sub_pos.mpr (lt_of_le_of_ne st (Ne.symm he))) (bound_s2 a pos eq)
      have bottom := mul_nonneg upper (bound_s9 a pos eq).le
      unfold gap at bottom right ⊢
      linear_combination mix + bottom + right
    exact (pos_of_mul_pos_right mid (sub_nonneg.mpr h.le)).ne'
  · have small := pow_le_pow_of_le_one pos.le one.le (show 10 ≤ k by omega)
    have le : (1-a^2)*(a^10+a^k) ≤ 2*a^7 := by
      have h := pow_le_pow_of_le_one pos.le one.le (show 7 ≤ 10 by decide)
      nlinarith [mul_nonneg (sq_nonneg a) (show 0 ≤ a^10+a^k by positivity)]
    have h := mul_nonneg (sub_nonneg.mpr small) (sub_nonneg.mpr le)
    have neg := bound_s10 a pos eq
    unfold gap at neg ⊢
    exact ne_of_lt (by linear_combination neg + h)

theorem one_large (a : ℝ) (pos : 0 < a) (eq : a^4+a^2 = 1)
    (k l m : ℕ) (hk : 1 ≤ k) (hl : 3 ≤ l) (hm : 3 ≤ m) :
    gap a (a^k) (a^l) (a^m) ≠ 0 := by
  have one : a ≤ 1 := by linarith [(bounds a pos eq).2]
  have step (j : ℕ) (hj : 3 ≤ j) : gap a (a^k) (a^3) (a^j) ≠ 0 := by
    by_cases e : k = 1
    · rw [e, pow_one]
      exact both_large a pos eq j hj
    by_cases t : j = 3
    · rw [t]
      exact two_thirds a pos eq k (by omega)
    exact (low_mixed a pos eq _ _ (by positivity) (by positivity)
      (pow_le_pow_of_le_one pos.le one (by omega))
      (pow_le_pow_of_le_one pos.le one (by omega))).ne'
  by_cases t : l = 3
  · rw [t]; exact step m hm
  by_cases u : m = 3
  · rw [u, swap_z]; exact step l hl
  have h := pow_le_pow_of_le_one pos.le one hk
  rw [pow_one] at h
  exact (low_cross a pos eq _ _ _ (by positivity) (by positivity) (by positivity) h
    (pow_le_pow_of_le_one pos.le one (by omega))
    (pow_le_pow_of_le_one pos.le one (by omega))).ne'

/-- There is an adjacent pair with exponents one and two on any
contractive signed pair which retains a unit direction. The four
lower bounds on sums exclude two adjacent exponents both equal to one. -/
theorem lossless_pair (a : ℝ) (pos : 0 < a) (eq : a^4+a^2 = 1)
    (i j k l : ℕ) (hi : 1 ≤ i) (hj : 1 ≤ j) (hk : 1 ≤ k) (hl : 1 ≤ l)
    (hik : 3 ≤ i+k) (hil : 3 ≤ i+l) (hjk : 3 ≤ j+k) (hjl : 3 ≤ j+l)
    (sat : gap (a^i) (a^j) (a^k) (a^l) = 0) :
    ((i = 1 ∨ j = 1) ∧ (k = 2 ∨ l = 2)) ∨
    ((k = 1 ∨ l = 1) ∧ (i = 2 ∨ j = 2)) := by
  by_contra h
  by_cases ei : i = 1
  · rw [ei, pow_one] at sat
    exact one_large a pos eq j k l hj (by omega) (by omega) sat
  by_cases ej : j = 1
  · rw [swap_d, ej, pow_one] at sat
    exact one_large a pos eq i k l hi (by omega) (by omega) sat
  by_cases ek : k = 1
  · rw [swap_pairs, ek, pow_one] at sat
    exact one_large a pos eq l i j hl (by omega) (by omega) sat
  by_cases el : l = 1
  · rw [swap_pairs, swap_d, el, pow_one] at sat
    exact one_large a pos eq k i j hk (by omega) (by omega) sat
  have one : a ≤ 1 := by linarith [(bounds a pos eq).2]
  exact (low_all a pos eq _ _ _ _ (by positivity) (by positivity) (by positivity)
    (by positivity) (pow_le_pow_of_le_one pos.le one (by omega))
    (pow_le_pow_of_le_one pos.le one (by omega))
    (pow_le_pow_of_le_one pos.le one (by omega))
    (pow_le_pow_of_le_one pos.le one (by omega))).ne' sat

end D0TagWeights
