import Mathlib.Data.Real.Basic
import Mathlib.Algebra.BigOperators.Group.Finset.Basic
import Mathlib.Algebra.Order.BigOperators.Group.Finset
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.Ring
import Mathlib.Tactic.Abel
import Mathlib.Tactic.NoncommRing
import Mathlib.Tactic.Positivity
import Mathlib.Tactic.LinearCombination

namespace D0CarWalks

section
variable {R : Type*} [Ring R]

-- Two different role letters act on a different factor from the transports.
theorem pair_filter (g h a b : R) (hg : g*h = -(h*g))
    (ha : a*h = h*a) (hb : b*g = g*b) :
    (g*a)*(h*b) + (h*b)*(g*a) = (g*h)*(a*b-b*a) := by
  rw [← mul_assoc, mul_assoc g a h, ha, ← mul_assoc (h*b) g a,
    mul_assoc h b g, hb, ← mul_assoc g h a, ← mul_assoc h g b, hg]
  noncomm_ring

-- First variation of an arbitrary power with one insertion.
def response (s b : R) : ℕ → R
  | 0 => 0
  | n+1 => response s b n*s + s^n*b

theorem power_first (s b : R) (hc : Commute b s) (n : ℕ) :
    response s b (n+1) = ((n+1 : ℕ) : R)*s^n*b := by
  induction n with
  | zero => simp [response]
  | succ n ih =>
    rw [response, ih, mul_assoc _ b s, hc.eq, ← mul_assoc, mul_assoc _ (s^n) s,
        ← pow_succ, Nat.cast_succ (n+1), add_mul, add_mul, one_mul]

end

-- First two coordinates name the two ordered roles. The other two are free.
abbrev Grid := ℤ → ℤ → ℤ → ℤ → ℤ

def hop (f : Grid) : Grid := fun a b c d =>
  8*f a b c d + f (a+2) b c d + f (a-2) b c d +
  f a (b+2) c d + f a (b-2) c d +
  f a b (c+2) d + f a b (c-2) d +
  f a b c (d+2) + f a b c (d-2)

def edge (a : ℤ) : ℤ := if a = 1 then 1 else if a = -1 then -1 else 0

def seed : Grid := fun a b c d => if c = 0 ∧ d = 0 then edge a*edge b else 0

def kernel : ℕ → Grid
  | 0 => seed
  | n+1 => hop (kernel n)

def oddLeft (f : Grid) : Prop := ∀ a b c d, f (-a) b c d = -f a b c d
def oddRight (f : Grid) : Prop := ∀ a b c d, f a (-b) c d = -f a b c d
def chamber (f : Grid) : Prop := ∀ a b c d, 0 ≤ a → 0 ≤ b → 0 ≤ f a b c d

theorem edge_neg (a : ℤ) : edge (-a) = -edge a := by
  unfold edge
  split_ifs <;> omega

theorem edge_pos (a : ℤ) (h : 0 ≤ a) : 0 ≤ edge a := by
  unfold edge
  split_ifs <;> omega

theorem seed_good : oddLeft seed ∧ oddRight seed ∧ chamber seed := by
  refine ⟨?_, ?_, ?_⟩
  · intro a b c d
    simp [seed, edge_neg, apply_ite Neg.neg]
  · intro a b c d
    simp [seed, edge_neg, apply_ite Neg.neg]
  · intro a b c d ha hb
    unfold seed
    split
    · exact mul_nonneg (edge_pos _ ha) (edge_pos _ hb)
    · exact le_rfl

theorem reflectL (f : Grid) (h : oddLeft f) : oddLeft (hop f) := by
  intro a b c d
  unfold hop
  rw [show -a+2 = -(a-2) by omega, show -a-2 = -(a+2) by omega]
  unfold oddLeft at h
  simp only [h]
  ring

theorem reflectR (f : Grid) (h : oddRight f) : oddRight (hop f) := by
  intro a b c d
  unfold hop
  rw [show -b+2 = -(b-2) by omega, show -b-2 = -(b+2) by omega]
  unfold oddRight at h
  simp only [h]
  ring

theorem walls (f : Grid) (l : oddLeft f) (r : oddRight f) (p : chamber f)
    (a b c d : ℤ) (ha : 0 ≤ a) (hb : 0 ≤ b) :
    6*f a b c d ≤ hop f a b c d := by
  by_cases ax : a = 0
  · subst a
    have h := l 0 b c d
    have q := reflectL f l 0 b c d
    simp only [neg_zero] at h q
    omega
  by_cases bx : b = 0
  · subst b
    have h := r a 0 c d
    have q := reflectR f r a 0 c d
    simp only [neg_zero] at h q
    omega
  have m := p a b c d ha hb
  have hx : -f a b c d ≤ f (a-2) b c d := by
    by_cases hp : a = 1
    · rw [show a-2 = -a by omega, l]
    · exact le_trans (neg_nonpos.mpr m) (p _ _ _ _ (by omega) hb)
  have hy : -f a b c d ≤ f a (b-2) c d := by
    by_cases hp : b = 1
    · rw [show b-2 = -b by omega, r]
    · exact le_trans (neg_nonpos.mpr m) (p _ _ _ _ ha (by omega))
  unfold hop
  linarith only [hx, hy, p (a+2) b c d (by omega) hb, p a (b+2) c d ha (by omega),
    p a b (c+2) d ha hb, p a b (c-2) d ha hb, p a b c (d+2) ha hb,
    p a b c (d-2) ha hb]

theorem walk_chamber (n : ℕ) :
    oddLeft (kernel n) ∧ oddRight (kernel n) ∧ chamber (kernel n) := by
  induction n with
  | zero => exact seed_good
  | succ n ih =>
    obtain ⟨l,r,p⟩ := ih
    rw [kernel]
    refine ⟨reflectL _ l, reflectR _ r, ?_⟩
    intro a b c d ha hb
    exact le_trans (mul_nonneg (by decide) (p _ _ _ _ ha hb))
      (walls _ l r p a b c d ha hb)

theorem corner (n : ℕ) : (6 : ℤ)^n ≤ kernel n 1 1 0 0 := by
  induction n with
  | zero => decide
  | succ n ih =>
    obtain ⟨l,r,p⟩ := walk_chamber n
    rw [pow_succ', kernel]
    exact le_trans (mul_le_mul_of_nonneg_left ih (by decide))
      (walls _ l r p 1 1 0 0 (by decide) (by decide))

theorem charged (n : ℕ) :
    0 < ((n+1 : ℕ) : ℤ)*kernel n 1 1 0 0 ∧
    kernel n 1 1 0 0 + kernel n (-1) 1 0 0 +
      kernel n 1 (-1) 0 0 + kernel n (-1) (-1) 0 0 = 0 := by
  have hp : 0 < kernel n 1 1 0 0 := lt_of_lt_of_le (by positivity) (corner n)
  obtain ⟨l,r,_⟩ := walk_chamber n
  refine ⟨by positivity, ?_⟩
  rw [l 1 1, l 1 (-1), r 1 1]
  ring

-- A charge on each sense of both axes. The mixed component is the only one
-- that pairs with the coefficient found in the chamber.
theorem four_ends (n : ℕ) (x y z t : ℤ) :
    x*kernel n 1 1 0 0 + y*kernel n (-1) 1 0 0 +
     z*kernel n 1 (-1) 0 0 + t*kernel n (-1) (-1) 0 0 =
    (x-y-z+t)*kernel n 1 1 0 0 := by
  obtain ⟨l,r,_⟩ := walk_chamber n
  rw [l 1 1, l 1 (-1), r 1 1]
  ring

theorem all_lengths {ι : Type*} (s : Finset ι) (length : ι → ℕ)
    (w : ι → ℝ) (nonneg : ∀ i ∈ s, 0 ≤ w i) (hit : ∃ i ∈ s, 0 < w i) :
    0 < ∑ i ∈ s, w i * (((length i+1 : ℕ) : ℝ)*kernel (length i) 1 1 0 0) := by
  have pos (i : ι) : (0 : ℝ) < ((length i+1 : ℕ) : ℝ)*kernel (length i) 1 1 0 0 := by
    exact_mod_cast (charged (length i)).1
  refine Finset.sum_pos' ?_ ?_
  · exact fun i hi => mul_nonneg (nonneg i hi) (pos i).le
  · obtain ⟨i, hi, hp⟩ := hit
    exact ⟨i, hi, mul_pos hp (pos i)⟩

-- At a flag-only reader, identical payloads cannot license a report of difference.
theorem flag_only (a b x y z : ℝ) (hn : a*a+b*b = 1)
    (hx : x*a+y*b = 0) (hz : y*a+z*b = 0) :
    x = (x+z)*b*b ∧ y = -(x+z)*a*b ∧ z = (x+z)*a*a := by
  refine ⟨?_, ?_, ?_⟩
  · linear_combination a*hx-b*hz-x*hn
  · linear_combination b*hx+a*hz-y*hn
  · linear_combination b*hz-a*hx-z*hn

theorem sharp_flag (a b l : ℝ) (hn : a*a+b*b = 1) (hp : 0 < l)
    (idemp : (l*b*b)^2+2*(-l*a*b)^2+(l*a*a)^2 = l) : l = 1 := by
  have eq : l*l = l := by
    linear_combination idemp - l^2*(a*a+b*b+1)*hn
  exact mul_left_cancel₀ hp.ne' (eq.trans (mul_one l).symm)

theorem paid_response (p u : ℝ) (gold : p+p^2 = 1) :
    1-2*p^3*(1-u) = p^2+p^4+2*p^3*u ∧
    2*(p^2+p^4)-1 = p^6 := by
  constructor
  · linear_combination -(p^2+p+1)*gold
  · linear_combination (-p^4+p^3+p+1)*gold

theorem partially_seen (q l : ℝ) (half : 1 < 2*q) (live : 0 < l) (bound : l ≤ 1) :
    1 < 2*(1-l*(1-q)) := by
  nlinarith [mul_pos live (sub_pos.mpr half)]

-- The unmarked test at zero amplitude has no linear term.
theorem charged_vs_born (r t x y : ℝ) :
    (r+t*x)^2 - (r+t*y)^2 = t*(x-y)*(2*r+t*(x+y)) := by ring

-- A perfect same-sign calibration fixes the whole output, not just the flag.
section
variable {ι : Type*} [Fintype ι]

def scalar (a b : ι → ℝ) := ∑ i, a i*b i

theorem contrast (a b c d : ι → ℝ) :
    scalar a c - scalar a d - scalar b c + scalar b d =
      ∑ i, (a i - b i)*(c i - d i) := by
  unfold scalar
  rw [← Finset.sum_sub_distrib, ← Finset.sum_sub_distrib, ← Finset.sum_add_distrib]
  exact Finset.sum_congr rfl fun i _ => by ring

theorem retained (a b : ι → ℝ) :
    scalar a a - scalar a b - scalar b a + scalar b b =
    ∑ i, (a i-b i)^2 := by
  rw [contrast]
  simp only [pow_two]

theorem separates (a b : ι → ℝ) (h : a ≠ b) :
    0 < scalar a a - scalar a b - scalar b a + scalar b b := by
  rw [retained]
  have hw : ∃ i, a i ≠ b i := by
    by_contra! hn
    exact h (funext hn)
  obtain ⟨i, hi⟩ := hw
  exact Finset.sum_pos' (fun _ _ => sq_nonneg _)
    ⟨i, Finset.mem_univ i, sq_pos_of_ne_zero (sub_ne_zero.mpr hi)⟩

theorem same_payload (a b : ι → ℝ) (p : ℝ) (hp : 0 < p)
    (h : p^3 * (∑ i, (a i-b i)^2) = 0) : a = b := by
  by_contra hn
  have q := separates a b hn
  rw [retained] at q
  exact (mul_pos (by positivity : 0 < p^3) q).ne' h

theorem exact_bit (a b : ι → ℝ) (ha : scalar a a = 1)
    (hb : scalar b b = 1) (hab : scalar a b = 0) :
    scalar a a - scalar a b - scalar b a + scalar b b = 2 := by
  have hba : scalar b a = scalar a b := by
    unfold scalar
    exact Finset.sum_congr rfl fun _ _ => mul_comm _ _
  rw [hba, hab, ha, hb]
  norm_num

end

end D0CarWalks
