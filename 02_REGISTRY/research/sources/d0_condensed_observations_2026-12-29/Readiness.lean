import Mathlib.Data.Real.Archimedean
import Mathlib.Analysis.SpecificLimits.Basic
import Mathlib.Algebra.BigOperators.Group.Finset.Basic
import Mathlib.Topology.Compactness.Compact
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.Ring
import Mathlib.Tactic.NormNum
import Mathlib.Algebra.Order.Field.Power

/-!
Robust verification with adaptive probes. Each probe can have arbitrarily
many simultaneous real coordinates. A tape construction supplies the
witnesses and sensitivity bounds in READINESS_RU.md, section 2.
-/

namespace D0.PrecisionReadiness

variable {X I : Type*}

/-- Latest observation first. The controller can read the entire transcript. -/
abbrev History (I : Type*) := List (I → ℝ)
abbrev Probe (X I : Type*) := History I → X → I → ℝ

def Admits (g : Probe X I) (δ : ℝ) (x : X) : History I → Prop
  | [] => True
  | y :: t => Admits g δ x t ∧ ∀ i, |y i - g t x i| ≤ δ

/-- The clean trace of x can be replayed by y, with all decisions fixed.
Only values on the actual suffixes of the trace are constrained. -/
theorem replay (g : Probe X I) (δ : ℝ) (x y : X) (t : History I)
    (clean : Admits g 0 x t)
    (near : ∀ u v, (v :: u).IsSuffix t → ∀ i, |g u x i - g u y i| ≤ δ) :
    Admits g δ y t := by
  induction t with
  | nil => trivial
  | cons v t ih =>
    rw [Admits] at clean ⊢
    refine ⟨ih clean.1 ?_, ?_⟩
    · intro u w h
      exact near u w (h.trans (List.suffix_cons v t))
    · intro i
      have eq : v i = g t x i :=
        sub_eq_zero.mp (abs_eq_zero.mp (le_antisymm (clean.2 i) (abs_nonneg _)))
      rw [eq]
      exact near t v List.suffix_rfl i

/-- One common adaptive run of any specified finite length. The closed
endpoint belongs to both allowed noise cubes. The gap is only needed
on post-opening prefixes admissible for the first (tight) input. -/
theorem overlap_on_left (g : Probe X I) (δ : ℝ) (x y : X) (m : ℕ)
    (gap : ∀ u : History I, u.length < m → Admits g δ x u → ∀ i, |g u x i - g u y i| ≤ 2 * δ) :
    ∃ u : History I, u.length = m ∧ Admits g δ x u ∧ Admits g δ y u := by
  induction m with
  | zero => exact ⟨[], rfl, trivial, trivial⟩
  | succ m ih =>
    obtain ⟨u, len, hx, hy⟩ := ih (fun v h => gap v (Nat.lt_succ_of_lt h))
    let z := fun i => (g u x i + g u y i) / 2
    refine ⟨z :: u, by simp [len], ?_, ?_⟩
    · rw [Admits]
      refine ⟨hx, ?_⟩
      intro i
      have h := abs_le.mp (gap u (by omega) hx i)
      unfold z
      exact abs_le.mpr ⟨by linarith [h.1, h.2], by linarith [h.1, h.2]⟩
    · rw [Admits]
      refine ⟨hy, ?_⟩
      intro i
      have h := abs_le.mp (gap u (by omega) hx i)
      unfold z
      exact abs_le.mpr ⟨by linarith [h.1, h.2], by linarith [h.1, h.2]⟩

theorem overlap (g : Probe X I) (δ : ℝ) (x y : X) (m : ℕ)
    (gap : ∀ u : History I, u.length < m → ∀ i, |g u x i - g u y i| ≤ 2 * δ) :
    ∃ u : History I, u.length = m ∧ Admits g δ x u ∧ Admits g δ y u :=
  overlap_on_left g δ x y m (fun u h _ => gap u h)

private theorem attenuate (p : ℝ) (hp : 0 < p) (hlt : p < 1)
    {a b d : ℕ} (hle : a + d ≤ b) :
    (p⁻¹)^a * p^b ≤ p^d := by
  obtain ⟨e, he⟩ := Nat.exists_eq_add_of_le hle
  rw [he, pow_add, pow_add, inv_pow]
  have h : (p^a)⁻¹ * (p^a * p^d * p^e) = p^d * p^e := by
    rw [← mul_assoc, ← mul_assoc, inv_mul_cancel₀ (pow_ne_zero _ hp.ne'), one_mul]
  rw [h]
  exact mul_le_of_le_one_right (pow_nonneg hp.le _) (pow_le_one₀ hp.le hlt.le)

/-- A correct post-request bit separates the witnesses at the stated
deadline. The input bounds are on the clean old protocol and common new
protocols. No comparison of unequal controller histories is required.
Use W=A_n for holding and W=2*A_n when early amplification is available. -/
theorem masked_response
    (g : Probe X I) (k : History I → Probe X I) (out : History I → History I → Bool)
    (answer : X → Bool) (δ p : ℝ) (hp : 0 < p) (hlt : p < 1)
    (D n W r reads : ℕ) (dOK : p^(D+3) ≤ 2*δ)
    (a b : X) (t : History I)
    (left : Admits g δ a t) (right : Admits g δ b t) (different : answer a ≠ answer b)
    (later : ∀ u : History I, u.length < reads → Admits (k t) δ a u →
      ∀ i, |k t u a i - k t u b i| ≤ (p⁻¹)^(W+r) * p^n * p^(r+2))
    (correct : ∀ y, Admits g δ y t → ∀ u : History I, u.length = reads →
      Admits (k t) δ y u → out t u = answer y) :
    n ≤ W + D := by
  by_contra short
  have late : (p⁻¹)^(W+r) * p^n * p^(r+2) ≤ 2*δ := by
    rw [mul_assoc, ← pow_add]
    exact (attenuate p hp hlt (a := W+r) (b := n+(r+2)) (d := D+3) (by omega)).trans dOK
  obtain ⟨u, len, ha, hb⟩ := overlap_on_left (k t) δ a b reads (by
    intro v h admissible i
    exact (later v h admissible i).trans late)
  have ca := correct a left u len ha
  have cb := correct b right u len hb
  exact different (ca.symm.trans cb)

/-- A missed hold and a missing stage of the variable linear scan consume
the same resource. The previous stage b still has overlapping noise boxes.
The bound may use the tight first word alone, with arbitrary later probes. -/
theorem scan_recovery (g : Probe X I) (out : History I → Bool)
    (answer : X → Bool) (δ p γ : ℝ) (hp : 0 < p) (hlt : p < 1)
    (hδ : 0 ≤ δ) (k b loss available reads : ℕ) (last : γ ≤ p^b * (2*δ))
    (x y : X) (different : answer x ≠ answer y)
    (gain : ∀ u : History I, u.length < reads → Admits g δ x u → ∀ i,
      |g u x i - g u y i| ≤ (p⁻¹)^(k+available) * p^(k+loss) * γ)
    (correct : ∀ z, ∀ u : History I, u.length = reads → Admits g δ z u →
      out u = answer z) :
    loss + (b+1) ≤ available := by
  by_contra bad
  have h : (p⁻¹)^(k+available) * p^(k+loss) * γ ≤ 2*δ := by
    calc
      _ ≤ (p⁻¹)^(k+available) * p^(k+loss) * (p^b * (2*δ)) :=
        mul_le_mul_of_nonneg_left last (by positivity)
      _ = ((p⁻¹)^(k+available) * p^(k+loss+b)) * (2*δ) := by rw [pow_add]; ring
      _ ≤ p^0 * (2*δ) := mul_le_mul_of_nonneg_right (attenuate p hp hlt (by omega))
        (by positivity)
      _ = _ := by simp
  obtain ⟨u, len, hx, hy⟩ := overlap_on_left g δ x y reads (by
    intro v hv a i
    exact (gain v hv a i).trans h)
  exact different ((correct x u len hx).symm.trans (correct y u len hy))

theorem response_work
    (g : Probe X I) (k : History I → Probe X I) (out : History I → History I → Bool)
    (answer : X → Bool) (δ p : ℝ) (hp : 0 < p) (hlt : p < 1)
    (q D M n W r reads : ℕ) (qOK : p^q ≤ δ) (dOK : p^(D+3) ≤ 2*δ)
    (deep : M+q ≤ r)
    (x a b : X) (t : History I)
    (clean : Admits g 0 x t) (different : answer a ≠ answer b)
    (old : ∀ y, y = a ∨ y = b → ∀ u v, (v :: u).IsSuffix t →
      ∀ i, |g u x i - g u y i| ≤ (p⁻¹)^M * p^r)
    (later : ∀ u : History I, u.length < reads → Admits (k t) δ a u →
      ∀ i, |k t u a i - k t u b i| ≤ (p⁻¹)^(W+r) * p^n * p^(r+2))
    (correct : ∀ y, Admits g δ y t → ∀ u : History I, u.length = reads →
      Admits (k t) δ y u → out t u = answer y) :
    n ≤ W + D := by
  have replayed (y : X) (h : y = a ∨ y = b) : Admits g δ y t := by
    apply replay g δ x y t clean
    intro u v tail i
    exact (old y h u v tail i).trans ((attenuate p hp hlt deep).trans qOK)
  exact masked_response g k out answer δ p hp hlt D n W r reads dOK a b t
    (replayed a (Or.inl rfl)) (replayed b (Or.inr rfl)) different later correct

theorem waiting_work
    (g : Probe X I) (k : History I → Probe X I) (out : History I → History I → Bool)
    (answer : X → Bool) (δ p : ℝ) (hp : 0 < p) (hlt : p < 1)
    (q D M n W r : ℕ) (qOK : p^q ≤ δ) (dOK : p^(D+3) ≤ 2*δ)
    (deep : M+q ≤ r)
    (x a b : X) (t : History I)
    (clean : Admits g 0 x t) (different : answer a ≠ answer b)
    (old : ∀ y, y = a ∨ y = b → ∀ u v, (v :: u).IsSuffix t →
      ∀ i, |g u x i - g u y i| ≤ (p⁻¹)^M * p^r)
    (later : ∀ u : History I, u.length ≤ r →
      ∀ i, |k t u a i - k t u b i| ≤ (p⁻¹)^(W+r) * p^n * p^(r+2))
    (correct : ∀ y, Admits g δ y t → ∀ u : History I, u.length = r+1 →
      Admits (k t) δ y u → out t u = answer y) :
    n ≤ W + D := by
  exact response_work g k out answer δ p hp hlt q D M n W r (r+1) qOK dOK deep
    x a b t clean different old (fun u h _ => later u (by omega)) correct

/-- The device itself chose to begin delivery at j. No correctness
assumption at any earlier request time. Each subsequent holding tick
can add at most one to the active count. Recovery includes any extra
permitted gain before the distinguishing decision. -/
theorem committed_prefix
    (g : Probe X I) (k : History I → Probe X I) (out : History I → History I → Bool)
    (answer : X → Bool) (δ p : ℝ) (hp : 0 < p) (hlt : p < 1)
    (D j active recovery r reads elapsed held : ℕ) (dOK : p^(D+3) ≤ 2*δ)
    (before : elapsed ≤ j) (unit : active ≤ held + (j-elapsed))
    (a b : X) (t : History I)
    (left : Admits g δ a t) (right : Admits g δ b t) (different : answer a ≠ answer b)
    (later : ∀ u : History I, u.length < reads → Admits (k t) δ a u →
      ∀ i, |k t u a i - k t u b i| ≤ (p⁻¹)^(active+recovery+r) * p^j * p^(r+2))
    (correct : ∀ y, Admits g δ y t → ∀ u : History I, u.length = reads →
      Admits (k t) δ y u → out t u = answer y) :
    elapsed ≤ held + recovery + D := by
  have cost := masked_response g k out answer δ p hp hlt D j (active+recovery) r reads
    dOK a b t left right different later correct
  omega

/-- A strict control at the noise value used in the two explicit machines. -/
theorem golden_bounds (p : ℝ) (hp : 0 < p) (root : p + p^2 = 1) :
    p^4 < 1/6 ∧ 1/6 < p^3 ∧ p^3 < 2*(1/6) ∧ 2*(1/6) < p^2 := by
  have low : 11/18 < p := by
    by_contra! e
    nlinarith [mul_nonneg hp.le (sub_nonneg.mpr e)]
  have high : p < 2/3 := by
    by_contra! e
    nlinarith [mul_nonneg hp.le (sub_nonneg.mpr e)]
  have h3 : p^3 = 2*p-1 := by nlinarith [congrArg (fun z => z*p) root]
  have h4 : p^4 = 2-3*p := by nlinarith [congrArg (fun z => z*p) h3]
  exact ⟨by linarith, by linarith, by linarith, by linarith⟩

/-- An unresolved positive mass needs unbounded available work when every
active slot costs a fixed positive amount, even after an initial allowance. -/
theorem no_silent_mass (mass unitCost budget allowance : ℝ)
    (hm : 0 ≤ mass) (hu : 0 < unitCost)
    (required : ∀ n : ℕ, n * (mass * unitCost) ≤ budget + allowance) :
    mass = 0 := by
  by_contra h
  have hp := mul_pos (lt_of_le_of_ne hm (Ne.symm h)) hu
  obtain ⟨n, hn⟩ := exists_nat_gt ((budget+allowance)/(mass*unitCost))
  exact (not_lt_of_ge (required n)) ((div_lt_iff₀ hp).mp hn)

/-- The horizon is uniform if every input must terminate and a finite
transcript can already certify termination. No measure enters this lemma. -/
theorem finite_deadline [TopologicalSpace X] [CompactSpace X]
    (done : ℕ → Set X) (early : Monotone done) (open_done : ∀ t, IsOpen (done t))
    (all : ∀ x, ∃ t, x ∈ done t) :
    ∃ t, ∀ x, x ∈ done t := by
  have h : Set.univ ⊆ ⋃ t, done t := fun x _ => Set.mem_iUnion.mpr (all x)
  have hd : Directed (· ⊆ ·) done :=
    fun i j => ⟨max i j, early (le_max_left _ _), early (le_max_right _ _)⟩
  obtain ⟨t, ht⟩ := isCompact_univ.elim_directed_cover done open_done h hd
  exact ⟨t, fun x => ht (Set.mem_univ x)⟩

/-- Finite Kraft deficit of the literal words A^j B with 0 ≤ j ≤ N. -/
theorem deadline_loss (p : ℝ) (root : p + p^2 = 1) (N : ℕ) :
    (∑ j ∈ Finset.range (N+1), p^(j+2)) + p^(N+1) = 1 := by
  induction N with
  | zero => simpa [add_comm] using root
  | succ n ih =>
    rw [Finset.sum_range_succ]
    have he : p^(n+1+2) + p^(n+1+1) = p^(n+1) := by
      rw [pow_add _ _ 2, pow_succ p (n+1), ← mul_add, add_comm (p^2), root, mul_one]
    rw [add_assoc, he, ih]

/-- When only the content was previously owed, waiting is charged twice.
The completion mass at a still-active node is uniquely determined. -/
theorem active_price (p z : ℝ) (hp : 0 < p) (root : p + p^2 = 1) :
    (z = p^2 * z + p^4 ↔ z = p^3) ∧ p^4 / p^3 = p := by
  have h : 1 - p^2 = p := by linarith
  have step : z = p^2 * z + p^4 ↔ (1-p^2) * z = p^4 := by
    rw [sub_mul, one_mul]
    constructor <;> intro e <;> linarith
  rw [step, h, show p^4 = p * p^3 by ring]
  exact ⟨mul_right_inj' hp.ne', mul_div_cancel_right₀ _ (pow_ne_zero 3 hp.ne')⟩

/-- Sum of completed costs before an arbitrary observation boundary
and the cost of the remaining branch with its genuine completion weight. -/
theorem outstanding (p : ℝ) (root : p + p^2 = 1) (m : ℕ) :
    (∑ j ∈ Finset.range m, (p^2)^j * p^4) + (p^2)^m * p^3 = p^3 := by
  have step : p^4 + p^2*p^3 = p^3 := by
    calc
      _ = (p+p^2)*p^3 := by ring
      _ = _ := by rw [root, one_mul]
  induction m with
  | zero => simp
  | succ m ih =>
    rw [Finset.sum_range_succ, pow_succ (p^2) m, add_assoc, mul_assoc,
      ← mul_add, step, ih]

/- Irreversible storage errors. Ordinary observations can be arbitrarily
late. Before the question, two worlds move towards each other on one
coordinate of the retained state, staying inside its original interval. -/
def radius (p ξ : ℝ) : ℕ → ℝ
  | 0 => 0
  | n+1 => p * radius p ξ n + ξ

noncomputable def drift (p ξ g : ℝ) (d : ℕ) : ℝ := min (radius p ξ d) (p^d * g / 2)

theorem drift_step (p ξ g : ℝ) (hp : 0 ≤ p) (hx : 0 ≤ ξ) (d : ℕ) :
    0 ≤ drift p ξ g (d+1) - p * drift p ξ g d ∧
    drift p ξ g (d+1) - p * drift p ξ g d ≤ ξ := by
  have first := mul_le_mul_of_nonneg_left (min_le_left (radius p ξ d) (p^d*g/2)) hp
  have second := mul_le_mul_of_nonneg_left (min_le_right (radius p ξ d) (p^d*g/2)) hp
  simp only [drift, radius, pow_succ]
  constructor
  · apply sub_nonneg.mpr
    exact le_min (by linarith only [first, hx]) (by linarith only [second])
  · rcases le_total (radius p ξ d) (p^d*g/2) with h|h
    · rw [min_eq_left h]
      linarith only [min_le_left (p * radius p ξ d + ξ) (p^d * p * g / 2)]
    · rw [min_eq_right h]
      linarith only [hx, min_le_right (p * radius p ξ d + ξ) (p^d * p * g / 2)]

theorem residual_gap (p ξ g : ℝ) (d : ℕ) :
    p^d*g - 2*drift p ξ g d = max 0 (p^d*g-2*radius p ξ d) := by
  unfold drift
  rcases le_total (radius p ξ d) (p^d*g/2) with h|h
  · rw [min_eq_left h, max_eq_right (by linarith)]
  · rw [min_eq_right h, max_eq_left (by linarith)]
    ring

/-- Exact inequality for a scan with k ordinary shifts and a extra stages. -/
def Enough (p ξ δ g : ℝ) (k d a : ℕ) : Prop :=
  2 * (radius p ξ d + δ*p^(k+a)) < p^d*g

/-- Only the residual physical separation decides whether *some* finite
number of later boosts suffices, even without a response deadline. -/
theorem eventually_readable (p ξ δ g : ℝ) (hp : 0 < p) (lt : p < 1)
    (hd : 0 ≤ δ) (k d : ℕ) :
    (∃ a, Enough p ξ δ g k d a) ↔ 2*radius p ξ d < p^d*g := by
  constructor
  · rintro ⟨a, h⟩
    unfold Enough at h
    linarith [mul_nonneg hd (pow_nonneg hp.le (k+a))]
  · intro h
    have small := tendsto_pow_atTop_nhds_zero_of_lt_one hp.le lt
    have tend := (small.const_mul (δ * p^k)).eventually
      (gt_mem_nhds (show (δ * p^k) * 0 < p^d*g/2-radius p ξ d by linarith))
    obtain ⟨a, ha⟩ := tend.exists
    refine ⟨a, ?_⟩
    unfold Enough
    rw [pow_add]
    change δ * p^k * p^a < p^d*g/2-radius p ξ d at ha
    linarith

/-- Idling cannot reduce the residual work, even at an arbitrarily
late delivery. The aperture lost to one idle step costs at least one gain. -/
theorem unskip (p ξ δ g : ℝ) (hp : 0 < p) (lt : p < 1)
    (hx : 0 ≤ ξ) (hd : 0 ≤ δ) (k d a : ℕ)
    (edge : p*g ≤ 2*δ*p^k) (ok : Enough p ξ δ g k (d+1) a) :
    0 < a ∧ Enough p ξ δ g k d (a-1) := by
  unfold Enough at ok ⊢
  rw [radius, pow_succ p d] at ok
  cases a with
  | zero =>
    simp only [Nat.add_zero] at ok
    have pos : ∀ n, 0 ≤ radius p ξ n := by
      intro n
      induction n with
      | zero => exact le_rfl
      | succ n ih => rw [radius]; exact add_nonneg (mul_nonneg hp.le ih) hx
    have h := (mul_le_mul_of_nonneg_left edge (pow_nonneg hp.le d)).trans
      (mul_le_of_le_one_left (by positivity) (pow_le_one₀ hp.le lt.le))
    exfalso
    linarith only [ok, hx, h, mul_nonneg hp.le (pos d)]
  | succ a =>
    rw [← Nat.add_assoc, pow_succ] at ok
    refine ⟨Nat.succ_pos _, ?_⟩
    simp only [Nat.add_sub_cancel]
    apply lt_of_mul_lt_mul_left _ hp.le
    linarith only [ok, hx]

/-- Any later admissible scan pays back every intervening idle.
The controller need not choose a cheapest scan. -/
theorem pay_back (p ξ δ g : ℝ) (hp : 0 < p) (lt : p < 1)
    (hx : 0 ≤ ξ) (hd : 0 ≤ δ) (k d i a : ℕ)
    (edge : p*g ≤ 2*δ*p^k) (ok : Enough p ξ δ g k (d+i) a) :
    ∃ b, a = i + b ∧ Enough p ξ δ g k d b := by
  induction i generalizing a with
  | zero => exact ⟨a, by omega, ok⟩
  | succ i ih =>
    obtain ⟨pos, prev⟩ := unskip p ξ δ g hp lt hx hd k (d+i) a edge ok
    obtain ⟨b, eq, good⟩ := ih (a-1) prev
    exact ⟨b, by omega, good⟩

/-- The cost for a comparison after T more opportunities is attained
with all holds. Any mixture which still returns the long row costs at
least this much, even if idling consumes no work. -/
theorem holding_bill (p ξ δ g : ℝ) (hp : 0 < p) (lt : p < 1)
    (hx : 0 ≤ ξ) (hd : 0 ≤ δ) (k d a : ℕ) (edge : p*g ≤ 2*δ*p^k)
    (least : ∀ b, Enough p ξ δ g k d b → a ≤ b)
    (T i b : ℕ) (hi : i ≤ T) (works : Enough p ξ δ g k (d+i) b) :
    T + (k+2) + a ≤ T-i + (k+2) + b := by
  obtain ⟨c, eq, ok⟩ := pay_back p ξ δ g hp lt hx hd k d i b edge works
  have := least c ok
  omega

/-- Two distinct physical bounds. A release at any later date is
possible in principle, or with at most s extra work over the control. -/
theorem reserve_boundary (p ξ δ g : ℝ) (k d a s : ℕ) :
    Enough p ξ δ g k d (a+d+s) ↔
      2*radius p ξ d < p^d*(g-2*δ*p^(k+a+s)) := by
  unfold Enough
  rw [show k+(a+d+s) = d+(k+a+s) by omega, pow_add p d]
  constructor <;> intro h <;> linarith only [h]

#print axioms residual_gap
#print axioms eventually_readable
#print axioms holding_bill
#print axioms reserve_boundary

end D0.PrecisionReadiness
