import D0.Synthesis.ZoneCountFromSpectrum
import Mathlib.Data.List.Prime
import Mathlib.Analysis.SpecialFunctions.Log.Basic

/-! Book 01 §01.8.1. The pair of products identifies the scene up to
permutation for an arbitrary list of natural sizes. No sorted input,
length bound, or membership in the table of factorizations is required. -/

namespace D0.Synthesis.ZoneCountCompleteness

open D0.Synthesis.ZoneCountFromSpectrum

/-- A list of naturals each at least `2` has product at least `2 ^ length`; this bounds the number
of parts without any factorisation theory. -/
theorem two_pow_length_le_prod : ∀ (l : List ℕ), (∀ x ∈ l, 2 ≤ x) → 2 ^ l.length ≤ l.prod := by
  intro l
  induction l with
  | nil => intro _; simp
  | cons a t ih =>
    intro h2
    have ha : 2 ≤ a := h2 a (by simp)
    have ht : ∀ x ∈ t, 2 ≤ x := fun x hx => h2 x (by simp [hx])
    have hprod : 2 ^ t.length ≤ t.prod := ih ht
    simp only [List.length_cons, List.prod_cons, pow_succ]
    calc 2 ^ t.length * 2 ≤ t.prod * a := Nat.mul_le_mul hprod ha
      _ = a * t.prod := Nat.mul_comm _ _

/-- Consequently a factorisation of `1287` into parts `≥ 2` has at most ten of them. The sharp
bound is four (`1287 = 3 · 3 · 11 · 13`), but the completeness argument below needs no bound at
all — it forces the parts directly. -/
theorem length_bound (l : List ℕ) (h2 : ∀ x ∈ l, 2 ≤ x) (hp : l.prod = 1287) :
    l.length ≤ 10 := by
  by_contra h
  have h11 : 11 ≤ l.length := by omega
  have := two_pow_length_le_prod l h2
  rw [hp] at this
  have : (2 : ℕ) ^ 11 ≤ 2 ^ l.length := Nat.pow_le_pow_right (by norm_num) h11
  omega

/-- The divisors of `1287` that can occur as a part. -/
def parts : List ℕ := [3, 9, 11, 13, 33, 39, 99, 117, 143, 429, 1287]

theorem parts_divide : ∀ n ∈ parts, n ∣ 1287 := by decide

/-- **Only the part `11` carries the prime `5` into `H`.** -/
theorem only_eleven_carries_five : ∀ n ∈ parts, 5 ∣ (n - 1) → n = 11 := by decide

/-- **Only the part `13` carries the prime `3` into `H`.** -/
theorem only_thirteen_carries_three : ∀ n ∈ parts, 3 ∣ (n - 1) → n = 13 := by decide

/-- `960` carries both primes, so both parts are forced. -/
theorem target_carries_both : (5 ∣ 960) ∧ (3 ∣ 960) := by decide

/-- **The remainder is forced.** After removing `11` and `13` the product left is `9` and the
reduced product left is `8`; of the two factorisations of `9` into parts `≥ 2`, only `[9]` gives
`8`. -/
theorem remainder_forced :
    (1287 / (11 * 13) = 9) ∧ (960 / (10 * 12) = 8) ∧
    (([9] : List ℕ).prod = 9 ∧ (([9] : List ℕ).map (fun n => n - 1)).prod = 8) ∧
    (([3, 3] : List ℕ).prod = 9 ∧ (([3, 3] : List ℕ).map (fun n => n - 1)).prod = 4) := by
  refine ⟨by decide, by decide, ⟨by decide, by decide⟩, ⟨by decide, by decide⟩⟩

/-- **The backbone, assembled.** The parts `11` and `13` are forced by the primes `5` and `3`
dividing `H`; the remainder then has product `9` and reduced product `8`, which only `[9]` meets. -/
theorem completeness_backbone :
    (∀ n ∈ parts, 5 ∣ (n - 1) → n = 11) ∧
    (∀ n ∈ parts, 3 ∣ (n - 1) → n = 13) ∧
    (5 ∣ 960 ∧ 3 ∣ 960) ∧
    (1287 / (11 * 13) = 9 ∧ 960 / (10 * 12) = 8) :=
  ⟨only_eleven_carries_five, only_thirteen_carries_three, target_carries_both,
   ⟨remainder_forced.1, remainder_forced.2.1⟩⟩

/-- Split a divisor by the prime factors 3,3,11,13. -/
private theorem part_of_dvd {x : ℕ} (hx : x ∣ 1287) (hne : x ≠ 1) : x ∈ parts := by
  change x ∣ ((3 * 3) * 11) * 13 at hx
  obtain ⟨ab, c, hab, hc, rfl⟩ := dvd_mul.mp hx
  obtain ⟨aa, b, haa, hb, rfl⟩ := dvd_mul.mp hab
  obtain ⟨a, d, ha, hd, rfl⟩ := dvd_mul.mp haa
  rcases (Nat.dvd_prime Nat.prime_three).mp ha with rfl | rfl <;>
    rcases (Nat.dvd_prime Nat.prime_three).mp hd with rfl | rfl <;>
    rcases (Nat.dvd_prime (by decide : Nat.Prime 11)).mp hb with rfl | rfl <;>
    rcases (Nat.dvd_prime (by decide : Nat.Prime 13)).mp hc with rfl | rfl <;>
    first | exact (hne rfl).elim | decide

private theorem forced_part {l : List ℕ} (hd : dimTop l = 1287) (hh : betti l = 960)
    {p a : ℕ} (hp : Nat.Prime p) (hdv : p ∣ 960)
    (h : ∀ n ∈ parts, p ∣ (n - 1) → n = a) : a ∈ l := by
  rw [← hh] at hdv
  obtain ⟨m, hm, hpm⟩ := hp.prime.dvd_prod_iff.mp hdv
  obtain ⟨x, hx, rfl⟩ := List.mem_map.mp hm
  have hn : x ≠ 1 := by
    rintro rfl
    have := no_unit_part l hx
    omega
  have hdiv : x ∣ 1287 := hd ▸ (List.dvd_prod hx : x ∣ dimTop l)
  exact h x (part_of_dvd hdiv hn) hpm ▸ hx

private theorem betti_le_prod (l : List ℕ) : betti l ≤ l.prod := by
  induction l with
  | nil => exact le_rfl
  | cons x t ih => exact Nat.mul_le_mul (Nat.sub_le x 1) ih

/-- Losing only one on reducing every factor forces a single factor. -/
private theorem singleton_remainder {l : List ℕ} (hd : l.prod = 9) (hh : betti l = 8) :
    l = [9] := by
  cases l with
  | nil => contradiction
  | cons a t =>
    rw [List.prod_cons] at hd
    change (a - 1) * betti t = 8 at hh
    have he : t.prod = 1 := by
      have hle := Nat.mul_le_mul_left (a - 1) (betti_le_prod t)
      rw [hh, Nat.sub_mul, one_mul, hd] at hle
      have ht : 0 < t.prod := Nat.pos_of_dvd_of_pos
        (show t.prod ∣ 9 from ⟨a, hd.symm.trans (Nat.mul_comm _ _)⟩) (by decide)
      omega
    have hempty : t = [] := by
      cases t with
      | nil => rfl
      | cons b s =>
        have hb : b = 1 := Nat.dvd_one.mp ⟨s.prod, he.symm⟩
        simp [betti, hb] at hh
    subst t
    simpa using hd

theorem scene_from_products (l : List ℕ) (hd : dimTop l = 1287) (hh : betti l = 960) :
    l.Perm scene ∧ l.length = 3 := by
  have h11 := forced_part hd hh (by decide : Nat.Prime 5)
    target_carries_both.1 only_eleven_carries_five
  have h13 := forced_part hd hh Nat.prime_three
    target_carries_both.2 only_thirteen_carries_three
  have h13' : 13 ∈ l.erase 11 := (List.mem_erase_of_ne (by decide : 13 ≠ 11)).mpr h13
  have perm := (List.perm_cons_erase h11).trans ((List.perm_cons_erase h13').cons 11)
  let t := (l.erase 11).erase 13
  have hd' : 11 * (13 * t.prod) = 1287 := perm.prod_eq.symm.trans hd
  have hh' : 10 * (12 * betti t) = 960 :=
    (perm.map (fun n => n - 1)).prod_eq.symm.trans hh
  have ht := singleton_remainder (l := t) (by omega) (by omega)
  have hperm : l.Perm scene := by
    change l.Perm (11 :: 13 :: t) at perm
    rw [ht] at perm
    exact perm.trans (List.perm_middle (l₁ := [11, 13]) (l₂ := []) (a := 9))
  exact ⟨hperm, hperm.length_eq⟩

/-! ## Book 01 §01.8.2. A different input, three moments instead of products

For a part x use x(2x-2m-1)². The first three moments bound the sum of
these nonnegative terms by 35m-32. Already one part in [1,m-3] exceeds
this budget, by the chord joining the endpoints. Thus four parts cannot fit.
-/

private def squareTerm (a b x : ℤ) := x * (a*x - b)^2

private theorem square_total (a b : ℤ) (l : List ℤ) :
    (l.map (squareTerm a b)).sum = a^2 * (l.map (· ^ 3)).sum -
      2*a*b * (l.map (· ^ 2)).sum + b^2*l.sum := by
  induction l with
  | nil => simp
  | cons x l ih =>
    simp only [List.map_cons, List.sum_cons, ih]
    unfold squareTerm
    ring

private theorem square_nonneg (a b : ℤ) (l : List ℤ) (hp : ∀ x ∈ l, 0 < x) :
    0 ≤ (l.map (squareTerm a b)).sum := by
  apply List.sum_nonneg
  intro y hy
  obtain ⟨x, hx, rfl⟩ := List.mem_map.mp hy
  exact mul_nonneg (hp x hx).le (sq_nonneg _)

private abbrev penalty (m : ℤ) := squareTerm 2 (2*m+1)

private theorem small_part (m t : ℤ) (hm : 9 ≤ m) (ht : 1 ≤ t) (hs : t ≤ m-3) :
    35*m-32 < penalty m t := by
  have h₁ : 35*m-32 < penalty m 1 := by
    unfold penalty squareTerm
    nlinarith [sq_nonneg (m-9)]
  have h₂ : 35*m-32 < penalty m (m-3) := by
    unfold penalty squareTerm
    linarith
  have rem := mul_nonneg (mul_nonneg (show 0 ≤ t-1 by omega) (show 0 ≤ m-3-t by omega))
    (show 0 ≤ 4*(m-t)+12 by omega)
  have h : (m-4)*(35*m-32) < (m-4)*penalty m t := by
    have a := mul_nonneg (show 0 ≤ m-3-t by omega) (show 0 ≤ penalty m 1 - (35*m-32) - 1 by omega)
    have b := mul_nonneg (show 0 ≤ t-1 by omega) (show 0 ≤ penalty m (m-3) - (35*m-32) - 1 by omega)
    have c := mul_nonneg (show 0 ≤ m-4 by omega) rem
    unfold penalty squareTerm at *
    linarith
  exact lt_of_mul_lt_mul_left h (by omega)

private theorem centered_triple (a b c m : ℤ) (hab : a ≤ b) (hbc : b ≤ c)
    (hs : a+b+c = 3*m) (hq : a^2+b^2+c^2 = 3*m^2 + 8) :
    a = m-2 ∧ b = m ∧ c = m+2 := by
  have h : (a-m)^2 + (b-m)^2 + (c-m)^2 = 8 := by
    linarith only [hq, congrArg (fun z => z*m) hs]
  have ha : m-2 ≤ a := by
    by_contra! hn
    linarith only [h, sq_nonneg (b-m), sq_nonneg (c-m),
      mul_nonneg (show 0 ≤ m-a-3 by omega) (show 0 ≤ m-a+3 by omega)]
  have hc : c ≤ m+2 := by
    by_contra! hn
    linarith only [h, sq_nonneg (a-m), sq_nonneg (b-m),
      mul_nonneg (show 0 ≤ c-m-3 by omega) (show 0 ≤ c-m+3 by omega)]
  have hv : (b-a)^2 + (c-b)^2 + (c-a)^2 = 24 := by
    linarith only [hq, congrArg (fun z => z^2) hs]
  have hac : 4 ≤ c-a := by
    by_contra! he
    linarith only [hv, mul_nonneg (sub_nonneg.mpr hab) (sub_nonneg.mpr hbc),
      mul_nonneg (show 0 ≤ 3-(c-a) by omega) (show 0 ≤ 3+(c-a) by omega)]
  omega

/-- A sorted positive partition with the first two moments fixed cannot match
or improve the symmetric triple's third moment unless it is that triple. -/
theorem scene_from_moments (m : ℤ) (hm : 9 ≤ m) (l : List ℤ)
    (hp : ∀ x ∈ l, 0 < x) (ho : l.Pairwise (· ≤ ·))
    (hs : l.sum = 3*m) (hq : (l.map (· ^ 2)).sum = 3*m^2 + 8)
    (hc : (l.map (· ^ 3)).sum ≤ 3*m^3 + 24*m) :
    l = [m-2,m,m+2] := by
  have h : (l.map (penalty m)).sum ≤ 35*m-32 := by
    rw [penalty, square_total, hs, hq]
    linarith
  match l with
  | [] => simp at hs; omega
  | [a] => simp at hs hq; nlinarith [mul_self_le_mul_self (by omega : 0 ≤ 3*m) hs.ge]
  | [a,b] =>
    simp at hs hq
    nlinarith [sq_nonneg (a-b), congrArg (fun z => z^2) hs]
  | [a,b,c] =>
    simp [List.pairwise_cons] at ho hs hq
    obtain ⟨ha, hb, hc'⟩ := centered_triple a b c m ho.1.1 ho.2
      (by linarith) (by linarith)
    simp [ha, hb, hc']
  | t :: a :: b :: c :: rest =>
    let tail := a :: b :: c :: rest
    have hn := square_nonneg 2 (2*m+1) tail (fun x hx => hp x (List.mem_cons_of_mem _ hx))
    unfold penalty at h
    have hr : 0 ≤ rest.sum :=
      List.sum_nonneg (fun x hx => (hp x (by simp [hx])).le)
    simp only [List.map_cons, List.sum_cons] at h hs
    simp only [tail, List.map_cons, List.sum_cons] at hn
    have ht := (List.pairwise_cons.mp ho).1
    have hs' : t ≤ m-3 := by
      have := ht a (by simp)
      have htb := ht b (by simp)
      have htc := ht c (by simp)
      omega
    have := small_part m t hm (hp t (by simp)) hs'
    unfold penalty at this
    omega

theorem cubic_minimum (m : ℤ) (hm : 9 ≤ m) (l : List ℤ)
    (hp : ∀ x ∈ l, 0 < x) (ho : l.Pairwise (· ≤ ·))
    (hs : l.sum = 3*m) (hq : (l.map (· ^ 2)).sum = 3*m^2 + 8) :
    3*m^3 + 24*m ≤ (l.map (· ^ 3)).sum ∧
    ((l.map (· ^ 3)).sum = 3*m^3 + 24*m ↔ l = [m-2,m,m+2]) := by
  have only := scene_from_moments m hm l hp ho hs hq
  have eq (h : l = [m-2,m,m+2]) : (l.map (· ^ 3)).sum = 3*m^3 + 24*m := by
    rw [h]
    simp
    ring
  exact ⟨le_of_not_gt fun h => h.ne (eq (only h.le)), fun h => only h.le, eq⟩

/-- A fixed pair probability leaves a discrete scale ambiguity. -/
theorem scale_gap (N C : ℤ) (hN : 0 < N) (h : 1089*C = 371*N^2) :
    N = 33 ∨ 66 ≤ N := by
  have lift (p : ℤ) (hprime : Prime p) (hd : p ∣ 1089) (hn : ¬ p ∣ 371) : p ∣ N := by
    have hd' : p ∣ 371*N^2 := h ▸ dvd_mul_of_dvd_left hd C
    exact hprime.dvd_of_dvd_pow ((hprime.dvd_or_dvd hd').resolve_left hn)
  have h3 := lift 3 (by norm_num) (by decide) (by decide)
  have h11 := lift 11 (by norm_num) (by decide) (by decide)
  omega

/-! ## Finite capacity cost, conditional on P₂ = 371/1089

Writing r = P₃/P₂² gives the relative risk in the book. The cost function is
a hypothesis of this comparison. The proof does not select a physical price.
-/

noncomputable def collisionRatio (l : List ℤ) : ℝ :=
  (l.sum : ℝ) * (((l.map (· ^ 3)).sum : ℤ) : ℝ) / (((l.map (· ^ 2)).sum : ℤ) : ℝ)^2

noncomputable def relativeRisk (L r : ℝ) : ℝ :=
  (2 * (718 / 371) + 4 * (L-2) * (r-1)) / (L*(L-1))

noncomputable def comparisonCost (L w : ℝ) (l : List ℤ) : ℝ :=
  Real.log l.sum + w * Real.log (1 + relativeRisk L (collisionRatio l))

private theorem ratio_lower (l : List ℤ) (hp : ∀ x ∈ l, 0 < x)
    (hN : 0 < l.sum) (hC : 0 < (l.map (· ^ 2)).sum) : 1 ≤ collisionRatio l := by
  let C := (l.map (· ^ 2)).sum
  have h := square_nonneg l.sum C l hp
  rw [square_total] at h
  have h' : 0 ≤ l.sum * (l.sum * (l.map (· ^ 3)).sum - C^2) := by
    unfold C at *
    linarith
  have h'' := sub_nonneg.mp (nonneg_of_mul_nonneg_right h' hN)
  rw [collisionRatio, le_div_iff₀ (by positivity), one_mul]
  exact_mod_cast h''

private theorem risk_lower {L r : ℝ} (hL : 3 ≤ L) (hr : 1 ≤ r) :
    0 ≤ relativeRisk L r := by
  have : 0 < L := by linarith
  have : 0 < L-1 := by linarith
  have : 0 < L-2 := by linarith
  have : 0 ≤ r-1 := by linarith
  unfold relativeRisk
  positivity

private theorem risk_increasing {L : ℝ} (hL : 3 ≤ L) : StrictMono (relativeRisk L) := by
  intro x y hxy
  have h₁ : 0 < L := by linarith
  have h₂ : 0 < L-1 := by linarith
  have h₃ : 0 < L-2 := by linarith
  unfold relativeRisk
  exact div_lt_div_of_pos_right
    (add_lt_add_right (mul_lt_mul_of_pos_left (sub_lt_sub_right hxy 1)
      (by positivity : 0 < 4 * (L-2))) _) (mul_pos h₁ h₂)

private theorem scene_ratio : collisionRatio [9,11,13] = 140481 / 137641 := by
  norm_num [collisionRatio]

private theorem cost_gap {L w : ℝ} (hL : 3 ≤ L) (hw : w ≤ 1) :
    comparisonCost L w [9,11,13] < Real.log 66 := by
  have hr : 0 ≤ relativeRisk L (collisionRatio [9,11,13]) :=
    risk_lower hL (by rw [scene_ratio]; norm_num)
  have hlt : relativeRisk L (collisionRatio [9,11,13]) < 1 := by
    rw [scene_ratio, relativeRisk, div_lt_iff₀
      (mul_pos (by linarith : 0 < L) (by linarith : 0 < L-1))]
    nlinarith [sq_nonneg (L-3)]
  have h := mul_le_of_le_one_left (Real.log_nonneg (show 1 ≤
    1 + relativeRisk L (collisionRatio [9,11,13]) by linarith)) hw
  have k := Real.log_lt_log (show 0 < 1 + relativeRisk L (collisionRatio [9,11,13]) by linarith)
    (show 1 + relativeRisk L (collisionRatio [9,11,13]) < 2 by linarith)
  have eq : Real.log (66 : ℝ) = Real.log 33 + Real.log 2 := by
    rw [← Real.log_mul (by norm_num) (by norm_num)]
    norm_num
  unfold comparisonCost
  rw [eq, show (([9,11,13] : List ℤ).sum : ℝ) = 33 by norm_num]
  exact add_lt_add_right (h.trans_lt k) _

theorem scene_eligible :
    let l : List ℤ := [9,11,13]
    (∀ x ∈ l, 0 < x) ∧ l.Pairwise (· ≤ ·) ∧ 0 < l.sum ∧
    1089*(l.map (· ^ 2)).sum = 371*l.sum^2 := by
  norm_num [List.pairwise_cons]

/-- Global strict minimum over *all* positive integer capacities. The moment
ratio, estimator and cost remain inputs. Sorting names each partition once. -/
theorem finite_cost_selector {L w : ℝ} (hL : 3 ≤ L) (hw : 0 < w) (hw' : w ≤ 1)
    (l : List ℤ) (hp : ∀ x ∈ l, 0 < x) (ho : l.Pairwise (· ≤ ·))
    (hN : 0 < l.sum) (hp₂ : 1089*(l.map (· ^ 2)).sum = 371*l.sum^2)
    (hne : l ≠ [9,11,13]) :
    comparisonCost L w [9,11,13] < comparisonCost L w l := by
  rcases scale_gap _ _ hN hp₂ with h | h
  · have hq : (l.map (· ^ 2)).sum = 371 := by rw [h] at hp₂; omega
    have h₃ : 4257 < (l.map (· ^ 3)).sum := by
      by_contra! hh
      exact hne (scene_from_moments 11 (by decide) l hp ho h hq hh)
    have hr : collisionRatio [9,11,13] < collisionRatio l := by
      rw [scene_ratio, collisionRatio, h, hq]
      generalize (l.map (· ^ 3)).sum = u at h₃ ⊢
      norm_num
      linarith [show (4257 : ℝ) < u by exact_mod_cast h₃]
    have hr₀ : 0 ≤ relativeRisk L (collisionRatio [9,11,13]) :=
      risk_lower hL (by rw [scene_ratio]; norm_num)
    unfold comparisonCost
    rw [h, show ([9,11,13] : List ℤ).sum = 33 by decide]
    exact add_lt_add_right (mul_lt_mul_of_pos_left
      (Real.log_lt_log (by linarith) (add_lt_add_right (risk_increasing hL hr) _)) hw) _
  · have hC : 0 < (l.map (· ^ 2)).sum := by
      have : 0 < l.sum^2 := by positivity
      linarith
    have hr := risk_lower hL (ratio_lower l hp hN hC)
    have hlog := Real.log_le_log (by norm_num : (0:ℝ) < 66)
      (show (66:ℝ) ≤ l.sum by exact_mod_cast h)
    exact (cost_gap hL hw').trans_le (hlog.trans (le_add_of_nonneg_right
      (mul_nonneg hw.le (Real.log_nonneg (le_add_of_nonneg_right hr)))))

/-! ## Book 01 §01.22a. Counting complete records and atomic snapshots -/

def snapshotSize (q r k : ℕ) :=
  2 * q^r + 1 + if k = 0 then 0 else q^k

/-- The constant-step requirement is an input. The first two steps
determine the alphabet, and the third would break the equality. -/
theorem snapshot_arithmetic {q r : ℕ} (hq : 1 ≤ q) (hr : 2 ≤ r) :
    (∃ d : ℕ, 0 < d ∧ ∀ k, k < r → snapshotSize q r (k+1) = snapshotSize q r k + d)
      ↔ q = 2 ∧ r = 2 := by
  constructor
  · rintro ⟨d, _, h⟩
    have h₁ := h 0 (by omega)
    have h₂ := h 1 (by omega)
    norm_num [snapshotSize] at h₁ h₂
    have hd : q = d := by omega
    have hh : q = 2 := by
      have hqq : q*q = q*2 := by nlinarith
      exact Nat.eq_of_mul_eq_mul_left hq hqq
    refine ⟨hh, ?_⟩
    by_contra! hne
    have h₃ := h 2 (by omega)
    rw [← hd, hh] at h₃
    norm_num [snapshotSize] at h₃
    omega
  · rintro ⟨rfl, rfl⟩
    refine ⟨2, by decide, fun k hk => ?_⟩
    interval_cases k <;> decide

end D0.Synthesis.ZoneCountCompleteness
