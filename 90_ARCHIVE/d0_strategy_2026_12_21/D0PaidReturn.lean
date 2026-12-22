import Mathlib.NumberTheory.Real.GoldenRatio
import D0.Foundation.EndogenousActionQuantum
import D0.Foundation.ObservableCompletionCanonicity
/-! Results on the second line, §§60–82, §§85–86 and §§88–98. This file uses the existing verification
and action interfaces. An admissible abstract charge is not a physical admission
of that charge in Book III. No choice of detectors or dynamics is added to D0.
-/

namespace D0PaidReturn

open D0.Foundation.VerifiabilityNecessity
open D0.Foundation.EndogenousActionQuantum

variable {P : VerificationProtocol}

/-- A property of a record, shared by all lines. -/
def held (P : VerificationProtocol) (r : P.Record → Bool) (x : P.State) : ℝ :=
  if r (P.record x) then 1 else 0

/-- Ordinary transitions cost three, plus the change of a zero/one reserve. -/
def pay (P : VerificationProtocol) (r : P.Record → Bool) : ActionProtocol P where
  action x y := (if x = y then 0 else 3) + held P r y - held P r x
  action_refl := by intro x; simp
  action_nontrivial := by
    intro x y h
    simp only [if_neg h, held]
    split_ifs <;> norm_num

/-- The list consists of the intermediate states, so the empty list is one edge. -/
noncomputable def bill (A : ActionProtocol P) : List P.State → P.State → P.State → ℝ
  | [], x, y => A.action x y
  | z :: rest, x, y => A.action x z + bill A rest z y

theorem endpoints (r : P.Record → Bool) (via : List P.State) (x y : P.State) :
    bill (pay P r) via x y =
      bill (pay P (fun _ => false)) via x y + held P r y - held P r x := by
  induction via generalizing x with
  | nil => simp [bill, pay, held]
  | cons z rest ih =>
    rw [bill, bill, ih z]
    simp only [pay, held, Bool.false_eq_true, if_false]
    ring

theorem closed_bill (r : P.Record → Bool) (via : List P.State) (x : P.State) :
    bill (pay P r) via x x = bill (pay P (fun _ => false)) via x x := by
  rw [endpoints]
  ring

/-- Even arbitrary detours cannot reduce the direct charge. -/
theorem no_cheaper_route (r : P.Record → Bool) (via : List P.State) (x y : P.State) :
    (pay P r).action x y ≤ bill (pay P r) via x y := by
  induction via generalizing x with
  | nil => exact le_rfl
  | cons z rest ih =>
    rw [bill]
    refine le_trans ?_ (add_le_add_right (ih z) _)
    change (pay P r).action x y ≤ (pay P r).action x z + (pay P r).action z y
    simp only [pay]
    by_cases hx : x = z
    · subst z; simp
    by_cases hy : z = y
    · subst z; simp
    simp only [if_neg hx, if_neg hy]
    split <;> linarith

/-- Restore a tested property, even if the history now has a new receipt
and the final state is different. -/
theorem return_with_receipt (r : P.Record → Bool) {x y z : P.State}
    (hx : r (P.record x) = true) (hy : r (P.record y) = false)
    (hz : r (P.record z) = true) :
    (pay P r).action x y = 2 ∧ (pay P r).action y z = 4 ∧
      (∀ via, 4 ≤ bill (pay P r) via y z) ∧
      ∀ via, bill (pay P r) via x z = bill (pay P (fun _ => false)) via x z := by
  have xy : x ≠ y := by intro h; subst y; simp [hx] at hy
  have yz : y ≠ z := by intro h; subst z; simp [hy] at hz
  have back : (pay P r).action y z = 4 := by norm_num [pay, held, hy, hz, yz]
  refine ⟨?_, back, fun via => back ▸ no_cheaper_route r via y z, ?_⟩
  · norm_num [pay, held, hx, hy, xy]
  · intro via
    rw [endpoints]
    simp [held, hx, hz]

/-- Use the old record itself as the reference. The chosen line and catalogue
disappear from the answer on every actual record. -/
def oldMark (P : VerificationProtocol) (l : P.Line) (c : P.Catalogue) (x : P.State) :
    P.Record → Bool := fun w => !(P.compare l c (P.record x) w)

theorem oldMark_iff (V : VerificationContract P) (l : P.Line) (c : P.Catalogue) (x z : P.State) :
    oldMark P l c x (P.record z) = true ↔ x = z := by
  simp [oldMark, V.correct]

/-- The same record and two correct lines. For the price computed using either
line, all closed bills agree with the flat price. EVERY different destination
costs two to reach from the old reference, and at least four to return from. -/
theorem two_lines_with_surcharge (V : VerificationContract P) (x : P.State) :
    ∃ (l₀ l₁ : P.Line) (c : P.Catalogue) (A : ActionProtocol P),
      l₀ ≠ l₁ ∧ A = pay P (oldMark P l₀ c x) ∧
      (∀ l d z, oldMark P l d x (P.record z) = oldMark P l₀ c x (P.record z)) ∧
      (∀ z w, verificationLineOutcome P l₀ c z w = verificationLineOutcome P l₁ c z w) ∧
      (∀ via z, bill A via z z = bill (pay P (fun _ => false)) via z z) ∧
      (∃ y, P.record x ≠ P.record y) ∧
      ∀ y, x ≠ y → A.action x y = 2 ∧ A.action y x = 4 ∧
        ∀ via, A.action x y + 2 ≤ bill A via y x := by
  obtain ⟨l₀, l₁, h⟩ := V.line_nontrivial.exists_pair_ne
  obtain ⟨c⟩ := V.catalogue_nonempty
  let r := oldMark P l₀ c x
  refine ⟨l₀, l₁, c, pay P r, h, rfl, ?_, ?_, closed_bill r, ?_, ?_⟩
  · intro l d z
    simp only [oldMark, V.correct]
  · intro z w
    rw [verificationLineOutcome_eq V l₀ l₁]
  · letI := V.state_nontrivial
    obtain ⟨y, hy⟩ := exists_ne x
    exact ⟨y, (record_injective V).ne (Ne.symm hy)⟩
  · intro y xy
    have fee : (pay P r).action x y = 2 := by
      norm_num [pay, held, r, oldMark, V.correct, xy]
    have back : (pay P r).action y x = 4 := by
      norm_num [pay, held, r, oldMark, V.correct, Ne.symm xy, xy]
    refine ⟨fee, back, fun via => ?_⟩
    have route := no_cheaper_route r via y x
    linarith

/-- The extra observable in §61. The two occurrences of b are the same
relative gain of the lines. The middle odds must be obtained before the return. -/
theorem no_surcharge_iff {p c back info b o₀ o₁ o₂ : ℝ}
    (hp : 0 < p) (hp' : p < 1) (h₀ : 0 < o₀) (h₂ : 0 < o₂)
    (first : o₁ * p ^ (2 * back - info) = b * o₀ * p ^ (2 * c - info))
    (last : o₂ * p ^ (2 * c - info) = b * o₁ * p ^ (2 * back - info)) :
    o₁ ^ 2 ≤ o₀ * o₂ ↔ back ≤ c := by
  let f := p ^ (2 * c - info)
  let r := p ^ (2 * back - info)
  have pf : 0 < f := Real.rpow_pos_of_pos hp _
  have pr : 0 < r := Real.rpow_pos_of_pos hp _
  change o₁ * r = b * o₀ * f at first
  change o₂ * f = b * o₁ * r at last
  have cross : o₁ ^ 2 * r ^ 2 = o₀ * o₂ * f ^ 2 := by
    calc
      _ = (o₁ * r) * (o₁ * r) := by ring
      _ = (b * o₀ * f) * (o₁ * r) := by rw [first]
      _ = o₀ * f * (b * o₁ * r) := by ring
      _ = o₀ * o₂ * f ^ 2 := by rw [← last]; ring
  rw [← mul_le_mul_iff_left₀ (show 0 < r ^ 2 by positivity), cross,
      mul_le_mul_iff_right₀ (mul_pos h₀ h₂), sq_le_sq₀ pf.le pr.le]
  unfold f r
  rw [(Real.strictAnti_rpow_of_base_lt_one hp hp').le_iff_ge]
  constructor <;> intro h <;> linarith

/-- One hold per stage. Old and new counts are the sums for the two
places in the same payment frame. A hold consumes one odd position per G.
Only the NET purchase has to be nonnegative on these particular cells. -/
theorem calibrated_without_reverse {ι : Type} [Fintype ι]
    (m k old new cost : ι → ℤ)
    (cycle : ∑ t, m t = 0)
    (holds : ∀ t, old t - new t = k t)
    (paid : ∀ t, 2 * cost t - old t - new t = k t + 2 * m t)
    (purchase : ∀ t, old t ≤ cost t) :
    ∀ t, m t = 0 := by
  have h : ∀ t ∈ Finset.univ, 0 ≤ m t := by
    intro t _
    linarith [holds t, paid t, purchase t]
  exact fun t => (Finset.sum_eq_zero_iff_of_nonneg h).mp cycle t (Finset.mem_univ t)

/-- At either place, n counts new pairs, h the other work. The payment for
a nontrivial move is positive even when the work on a G drops by one.
Keeping the bit with an odd slot consumes that slot without any refund. -/
theorem separate_purchase (r k m : ℤ) (hr : 0 ≤ r ∧ r ≤ 1)
    (step : (k = 0 ∧ m = 0) ∨ (1 ≤ k ∧ k ≤ 2 ∧ -1 ≤ m)) :
    let s := (r + k) % 2
    let n := (k + s - r) / 2
    let h := 1 + r + m
    let c := h + n
    0 ≤ n ∧ r + 2 * n = k + s ∧ 0 ≤ h ∧ 1 ≤ c ∧
    2 * c - (1 + r) - (1 + s) = k + 2 * m ∧
    (r = 1 → k = 1 → n = 0 ∧ c - (1 + r) = m) := by
  dsimp
  omega

/-- A changed old record at each of two places. The application must pay
these actions *in addition* to the new pairs, on this very transition. -/
theorem two_paid_changes {Q : VerificationProtocol} {ι : Type} [Fintype ι]
    (A : ActionProtocol P) (B : ActionProtocol Q)
    (x y : ι → P.State) (u v : ι → Q.State)
    (m k cost pairs : ι → ℝ)
    (changedA : ∀ t, P.record (x t) ≠ P.record (y t))
    (changedB : ∀ t, Q.record (u t) ≠ Q.record (v t))
    (space : ∀ t, k t ≤ 2 * pairs t)
    (invoice : ∀ t, pairs t + A.action (x t) (y t) + B.action (u t) (v t) ≤ cost t)
    (cell : ∀ t, 2 * cost t - 4 = k t + 2 * m t)
    (cycle : ∑ t, m t = 0) : ∀ t, m t = 0 := by
  have h : ∀ t ∈ Finset.univ, 0 ≤ m t := by
    intro t _
    have a := A.action_nontrivial (x t) (y t) (fun e => changedA t (congrArg P.record e))
    have b := B.action_nontrivial (u t) (v t) (fun e => changedB t (congrArg Q.record e))
    linarith [space t, invoice t, cell t]
  exact fun t => (Finset.sum_eq_zero_iff_of_nonneg h).mp cycle t (Finset.mem_univ t)

/-- Keep the whole prefix while changing the old bit and appending 10. -/
abbrev Tape := Bool × List Bool

def tapeProtocol : VerificationProtocol where
  State := Tape
  Record := Tape
  Line := Bool
  Catalogue := PUnit
  stateDecidableEq := inferInstance
  record := id
  compare := fun l _ x y => if l then decide (x ≠ y) else decide (y ≠ x)

theorem joint_charge :
    VerificationContract tapeProtocol ∧
    ∀ (b : Bool) (w : List Bool),
      (canonicalActionProtocol tapeProtocol).action
        (b, w) (!b, w ++ [true, false]) = 1 := by
  constructor
  · refine ⟨⟨⟨(false, []), (true, []), ?_⟩⟩, ⟨⟨false, true, ?_⟩⟩, ⟨PUnit.unit⟩, ?_⟩
    · intro e; cases e
    · intro e; cases e
    · intro l c x y
      cases l <;> simp [tapeProtocol, ne_comm]
  · intro b w
    cases b <;> simp [canonicalActionProtocol, tapeProtocol]

/-- Exact ratio for the first two ticks. The real overlaps z and w of the
retained records belong to [-1,1]. The total common weight has cancelled.
An orthogonal tag on the destructive pair (z = 0) adds at least one half. -/
theorem retained_count_gap {p z w : ℝ} (hp : 0 < p)
    (hz : z ≤ 1) (hw : w ≤ 1) (live : -1 < w) :
    let R := (p ^ 3 + 2 * (1 - z)) / (2 * (1 + w))
    p ^ 3 / 4 + (1 - z) / 2 ≤ R ∧
      (R = p ^ 3 / 4 ↔ z = 1 ∧ w = 1) := by
  dsimp
  have pos : 0 < 2 * (1 + w) := by linarith
  have base : 0 < p ^ 3 := by positivity
  have h : p ^ 3 / 4 + (1 - z) / 2 ≤ (p ^ 3 + 2 * (1 - z)) / (2 * (1 + w)) := by
    rw [le_div_iff₀ pos]
    nlinarith [mul_nonneg (sub_nonneg.mpr hw) (sub_nonneg.mpr hz),
               mul_nonneg (sub_nonneg.mpr hw) base.le]
  refine ⟨h, ?_, ?_⟩
  · intro e
    rw [e] at h
    have one : z = 1 := by linarith
    rw [eq_div_iff (show (4 : ℝ) ≠ 0 by norm_num), div_mul_eq_mul_div,
        div_eq_iff pos.ne', one] at e
    exact ⟨one, by apply (mul_left_cancel₀ base.ne' : ∀ {a b : ℝ}, p ^ 3 * a = p ^ 3 * b → a = b); linarith⟩
  · rintro ⟨rfl, rfl⟩
    ring

/-- The two parity vectors have real inner product 1-t. The unchanged
response has unit total mass and active fraction q. Orthogonal tags give
total mass M and fraction r. Only the common final normalization is used. -/
theorem price_tag_invisible_iff {t M q r : ℝ}
    (ht : 0 ≤ t) (hM : 1 ≤ M) (hr : r < q) :
    let active := ((1-t)*q + t*M*r)/(1+t*(M-1))
    (active = q ↔ t = 0) ∧
      (1 ≤ t*M → (q-r)/2 ≤ q-active) := by
  dsimp
  have hp : 0 < 1+t*(M-1) := by
    linarith [mul_nonneg ht (sub_nonneg.mpr hM)]
  have gap := sub_pos.mpr hr
  refine ⟨⟨?_, ?_⟩, ?_⟩
  · intro eq
    rw [div_eq_iff hp.ne'] at eq
    have h : t * (M * (q-r)) = 0 := by linarith
    exact (mul_eq_zero.mp h).resolve_right (mul_pos (by linarith) gap).ne'
  · rintro rfl
    simp
  · intro strong
    rw [le_sub_comm, div_le_iff₀ hp]
    nlinarith [mul_nonneg (sub_nonneg.mpr strong) gap.le, mul_nonneg ht gap.le]

/-- A net pair refund needs two spare positions beyond the new word.
Two single remainders cannot fund it, even when pooled. -/
theorem paid_stock (free k n : ℤ) (room : k ≤ free + 2 * n) :
    (n < 0 → k + 2 ≤ free) ∧ (free ≤ 2 → 1 ≤ k → 0 ≤ n) := by
  omega

/-- Two work flips write four positions. At most one old position is free.
A negative second purchase under a first gross charge of three can only be
a one-pair refund. Then nothing on the first invoice remains outside purchases. -/
theorem refund_limit (free n₁ n₂ h₁ : ℤ)
    (stock : 0 ≤ free ∧ free ≤ 1) (room : 4 ≤ free + 2 * (n₁ + n₂))
    (invoice : n₁ + h₁ = 3) (work : 0 ≤ h₁) :
    h₁ - 1 ≤ n₂ ∧ (1 ≤ h₁ → 0 ≤ n₂) ∧
    (n₂ < 0 → n₁ = 3 ∧ n₂ = -1 ∧ h₁ = 0) := by
  omega

/-- One input index, four possible outcomes ordered by remaining position.
The unchanged charges at the other three corners anchor the unit in which
the last one is read. A common shift m cancels, without assuming it zero. -/
theorem four_bills (a b c d x input m u v w z : ℤ)
    (localLengths : u + z = v + w)
    (p00 : 2*a = u + input + 2 + 2*m) (p01 : 2*b = v + input + 3 + 2*m)
    (p10 : 2*c = w + input + 3 + 2*m) (p11 : 2*d = z + input + x + 2*m) :
    let gap := a + d - b - c
    let raw := (a-input-2) + (d-input-x) - (b-input-3) - (c-input-3)
    2*gap = x - 4 ∧ raw = -gap ∧
    (raw = 0 ↔ x = 4) ∧ (raw < 1 ↔ 4 ≤ x) := by
  dsimp
  omega

/-- One charged occurrence, including its absence. The datum at the occurrence
can depend on either local result, but not on both. This is the exact condition
for every function of that datum to have zero mixed difference. -/
theorem one_site_iff {α : Type} (a b c d : α) :
    ((a = b ∧ c = d) ∨ (a = c ∧ b = d)) ↔
    ∀ q : α → ℝ, q a + q d = q b + q c := by
  classical
  constructor
  · rintro (⟨rfl, rfl⟩ | ⟨rfl, rfl⟩) q <;> ring
  · intro h
    have hit (z : α) := h (fun w => if w = z then 1 else 0)
    by_cases ab : a = b
    · left
      refine ⟨ab, ?_⟩
      by_contra cd
      have t := hit d
      rw [ab] at t
      simp [cd] at t
    · right
      have ac : a = c := by
        by_contra ac
        have t := hit a
        simp [Ne.symm ab, Ne.symm ac] at t
        split_ifs at t <;> norm_num at t
      refine ⟨ac, ?_⟩
      by_contra bd
      have t := hit d
      rw [ac] at t
      simp [bd] at t

/-- Sum over the paid occurrences of a single clock interval, keeping any
common preparation and any fixed shared tick. No normalization is used. -/
theorem separate_increments {ι α : Type} [Fintype ι] (q : ι → α → ℝ)
    (a b c d : ι → α)
    (locality : ∀ s, (a s = b s ∧ c s = d s) ∨ (a s = c s ∧ b s = d s)) :
    let C := fun x : ι → α => ∑ s, q s (x s)
    C c - C a = C d - C b := by
  dsimp
  rw [← Finset.sum_sub_distrib, ← Finset.sum_sub_distrib]
  apply Finset.sum_congr rfl
  intro s _
  linarith [(one_site_iff _ _ _ _).mp (locality s) (q s)]

/-- Project the registered state to the two old bits. A joint edge can charge
one extra unit if either changes, while the entire old prefix stays recorded. -/
def anyChange {α : Type} [DecidableEq α] (read : P.Record → α) : ActionProtocol P where
  action x y := (if x = y then 0 else 3) +
      (if read (P.record x) = read (P.record y) then 0 else 1)
  action_refl := by intro x; simp
  action_nontrivial := by
    intro x y ne
    simp only [if_neg ne]
    split <;> norm_num

theorem anyChange_triangle {α : Type} [DecidableEq α] (read : P.Record → α)
    (x y z : P.State) :
    (anyChange (P := P) read).action x z ≤
      (anyChange (P := P) read).action x y + (anyChange (P := P) read).action y z := by
  by_cases xy : x = y
  · subst y; simp [ActionProtocol.action_refl]
  by_cases yz : y = z
  · subst z; simp [ActionProtocol.action_refl]
  simp only [anyChange, if_neg xy, if_neg yz]
  split_ifs <;> norm_num

/-- When the pair is itself registered, any valid line computes precisely
this extra bit, without a distinguished catalogue. -/
theorem anyChange_compare {Q : VerificationProtocol} (V : VerificationContract Q)
    (read : P.Record → Q.State) (l : Q.Line) (c : Q.Catalogue)
    {x y : P.State} (changed : x ≠ y) :
    (anyChange (P := P) read).action x y =
      3 + if Q.compare l c (Q.record (read (P.record x))) (Q.record (read (P.record y)))
        then 1 else 0 := by
  by_cases e : read (P.record x) = read (P.record y) <;>
    simp [anyChange, changed, V.correct, e]

open D0.Foundation D0.Foundation.ObservableCompletionCanonicity

/-- s and t are marginal probabilities of a one. r is their joint probability.
Only the mean of actual gross charges under a classical law is used. -/
def meanBill (s t a b c d r : ℝ) : ℝ :=
  (1-s-t+r)*a + (t-r)*b + (s-r)*c + r*d

/-- Apply the repository M1 criterion to any nonempty set of joint laws
at the fixed marginals. A single admissible pairing law is a genuine
alternative to vanishing mixed differences of the four charges. -/
theorem pairing_m1 (s t a b c d : ℝ) (allowed : ℝ → Prop) (live : ∃ r, allowed r) :
    (∃ v, M1Forced (CompletionForcesReadout allowed (meanBill s t a b c d)) v) ↔
    (∀ r u, allowed r → allowed u → r = u) ∨ c-a = d-b := by
  rw [observable_canonicity_criterion _ _ live]
  have change (r u : ℝ) :
      meanBill s t a b c d r = meanBill s t a b c d u ↔ r = u ∨ c-a = d-b := by
    rw [← sub_eq_zero, show meanBill s t a b c d r - meanBill s t a b c d u =
        (u-r)*((c-a)-(d-b)) by unfold meanBill; ring, mul_eq_zero, sub_eq_zero, sub_eq_zero]
    rw [eq_comm (a := u)]
  constructor
  · intro h
    by_cases e : c-a = d-b
    · exact Or.inr e
    exact Or.inl fun r u hr hu => ((change r u).mp (h r u hr hu)).resolve_right e
  · intro h r u hr hu
    exact (change r u).mpr (h.imp_left fun unique => unique r u hr hu)

/-- Binary specialization of the squared defect in Book 00, §00.3c. -/
theorem pairing_defect (s t r : ℝ) :
    (1-s-t+r-(1-s)*(1-t))^2 + (t-r-(1-s)*t)^2 +
    (s-r-s*(1-t))^2 + (r-s*t)^2 = 4*(r-s*t)^2 := by ring

/-- At a cut, a is the cost of the incoming edge, j the intermediate Info,
b the cost to one fixed active successor for each work result. Indices are
(f,g), with f the medium. Edge lengths add on both steps. The incoming
ratio and the cancellation ratio acquire the very same exponent change. -/
theorem cut_ratios (a j b : Bool → Bool → ℤ) (i : ℤ) (out : Bool → ℤ)
    (first : let k := fun f g => 2*a f g - i - j f g
             k false false + k true true = k false true + k true false)
    (next : let k := fun f g => 2*b f g - j f g - out g
            k false false + k true true = k false true + k true false) :
    let fee := a false false + a true true - a false true - a true false
    let raw := fun f g => a f g - i - j f g
    let before := fun g => raw true g - raw false g
    let cancel := fun g => (b false g - out g) - (b true g - out g)
    (cancel true = cancel false ↔ fee = 0) ∧
    cancel true - cancel false = -fee ∧ before true - before false = -fee ∧
    before true - cancel true = before false - cancel false := by
  dsimp at first next ⊢
  omega

/-- Two consecutive paid segments. The final medium result is fixed.
The final work record may vary with g. S charges the cut exactly once.
No absolute calibration of either layer or separated invoice is assumed. -/
theorem glued_increments (a j b : Bool → Bool → ℤ) (i : ℤ) (out : Bool → ℤ)
    (first : let k := fun f g => 2*a f g - i - j f g
             k false false + k true true = k false true + k true false)
    (next : let k := fun f g => 2*b f g - j f g - out g
            k false false + k true true = k false true + k true false) :
    let S := fun f g => a f g + b f g - i - j f g - out g
    S true false - S false false = S true true - S false true := by
  have h := (cut_ratios a j b i out first next).2.2.2
  dsimp at h ⊢
  linarith

/-- The two outgoing fractions leave exactly five possible exponent triples.
No search cutoff, no absolute column norm. -/
private theorem one_column (f : ℤ → ℝ) (lt : StrictAnti f) (pos : ∀ i, 0 < f i)
    (step : ∀ i, f i = f (i+1) + f (i+2))
    (u v w : ℤ) (hu : 2 ≤ u) (hv : v ≤ w)
    (e : 2*f 1 = 2*f u + f v + f w) :
    (u = 2 ∧ v = 3 ∧ w = 3) ∨ (u = 2 ∧ v = 2 ∧ w = 5) ∨
    (u = 3 ∧ v = 2 ∧ w = 2) ∨ (u = 3 ∧ v = 1 ∧ w = 4) ∨
    (u = 5 ∧ v = 0 ∧ w = 6) := by
  have h0 := pos w
  have h5 := pos u
  have h1 := lt.antitone hv
  have h2 := lt.antitone hu
  have h3 := lt (show (6 : ℤ) < 7 by decide)
  have h4 := pos 7
  have s0 := step (-1)
  have s1 := step 0
  have s2 := step 1
  have s3 := step 2
  have s4 := step 3
  have s5 := step 4
  have s6 := step 5
  norm_num only at s0 s1 s2 s3 s4 s5 s6
  have low : 0 ≤ v := by
    by_contra! h
    linarith [lt.antitone (show v ≤ -1 by omega)]
  have high : v ≤ 3 := by
    by_contra! h
    linarith [lt.antitone (show 4 ≤ v by omega)]
  interval_cases v
  · have lo : 5 ≤ u := by
      by_contra! h
      linarith [lt.antitone (show u ≤ 4 by omega)]
    by_cases a : u = 5
    · have b : w = 6 := lt.injective (by rw [a] at e; linarith)
      omega
    have b : 3 < w := lt.lt_iff_gt.mp (by linarith)
    by_cases c : u = 6
    · have d : 4 < w := lt.lt_iff_gt.mp (by rw [c] at e; linarith)
      have g : w < 5 := lt.lt_iff_gt.mp (by rw [c] at e; linarith)
      omega
    have d : w < 4 := lt.lt_iff_gt.mp (by linarith [lt.antitone (show 7 ≤ u by omega)])
    omega
  · have b : 1 < w := lt.lt_iff_gt.mp (by linarith)
    have a : 3 ≤ u := by
      by_contra! h
      linarith [lt.antitone (show u ≤ 2 by omega)]
    have c : u ≤ 4 := by
      by_contra! h
      linarith [lt.antitone (show 5 ≤ u by omega), lt.antitone (show 2 ≤ w by omega)]
    interval_cases u
    · have d : w = 4 := lt.injective (by linarith)
      omega
    have d : 2 < w := lt.lt_iff_gt.mp (by linarith)
    have g : w < 3 := lt.lt_iff_gt.mp (by linarith)
    omega
  · have a : u ≤ 3 := by
      by_contra! h
      linarith [lt.antitone (show 4 ≤ u by omega)]
    interval_cases u
    · have d : w = 5 := lt.injective (by linarith)
      omega
    have d : w = 2 := lt.injective (by linarith)
    omega
  · have a : u = 2 := lt.injective (by linarith)
    have b : w = 3 := lt.injective (by linarith)
    omega

/-- Each arrow is used once on either side of the product of path moduli.
Hence the two exponent defects add to zero. -/
theorem two_columns {p : ℝ} (hp : 0 < p) (gold : p + p^2 = 1)
    (u v w r s t : ℤ) (hu : 2 ≤ u) (hv : v ≤ w) (hr : 2 ≤ r) (hs : s ≤ t)
    (left : 2*p = 2*p^u + p^v + p^w) (right : 2*p = 2*p^r + p^s + p^t)
    (edges : (u + 4 - v - w) + (r + 4 - s - t) = 0) :
    u = 2 ∧ v = 3 ∧ w = 3 ∧ r = 2 ∧ s = 3 ∧ t = 3 := by
  let f (i : ℤ) := p^i
  have lt : StrictAnti f := zpow_right_strictAnti₀ hp (by nlinarith)
  have step (i : ℤ) : f i = f (i+1) + f (i+2) := by
    dsimp [f]
    rw [zpow_add₀ hp.ne', zpow_add₀ hp.ne', ← mul_add, zpow_one, zpow_ofNat, gold, mul_one]
  have pos (i : ℤ) : 0 < f i := zpow_pos hp i
  have a := one_column f lt pos step u v w hu hv (by simpa [f] using left)
  have b := one_column f lt pos step r s t hr hs (by simpa [f] using right)
  omega

/-- Two single-site readings on a square of powers. Only one strict
distinction is needed. The time or the mass of the test can be unknown. -/
theorem two_marginals (f : ℤ → ℝ) (lt : StrictAnti f)
    (step : ∀ i, f i = f (i+1) + f (i+2))
    {i j k l : ℤ} (different : j ≠ i)
    (row : f (i+1) + f (j+1) = f k + f l)
    (col : f (i+1) + f (k+1) = f j + f l) :
    j = i+1 ∧ k = i+1 ∧ l = i+2 := by
  have same : j = k := by
    rcases lt_trichotomy j k with h | h | h
    · linarith [lt h, lt (show j+1 < k+1 by omega)]
    · exact h
    · linarith [lt h, lt (show k+1 < j+1 by omega)]
  subst k
  have pos (x : ℤ) : 0 < f x := by
    have h := step (x-2)
    rw [show x-2+2 = x by omega] at h
    linarith [lt (show x-2 < x-2+1 by omega)]
  have e : f (i+1) = f (j+2) + f l := by linarith [step j]
  have a : i+1 < j+2 := lt.lt_iff_gt.mp (by linarith [pos l])
  have b : i+1 < l := lt.lt_iff_gt.mp (by linarith [pos (j+2)])
  have c := lt.antitone (show i+3 ≤ j+2 by omega)
  have d := lt.antitone (show i+2 ≤ l by omega)
  have h := step (i+1)
  rw [show i+1+1 = i+2 by omega, show i+1+2 = i+3 by omega] at h
  have q : i+3 = j+2 := lt.injective (by linarith)
  have r : i+2 = l := lt.injective (by linarith)
  omega

/-- A binary continuation has squared gain p^(2*m) on each old address.
Preserving the two old marginal fractions fixes all four gains up to one scalar. -/
theorem same_second_charge (f : ℤ → ℝ) (lt : StrictAnti f)
    (step : ∀ i, f i = f (i+1) + f (i+2)) (i a b c d : ℤ)
    (row : f (i+2*a+1) + f (i+1+2*b+1) = f (i+1+2*c) + f (i+2+2*d))
    (col : f (i+2*a+1) + f (i+1+2*c+1) = f (i+1+2*b) + f (i+2+2*d)) :
    b = a ∧ c = a ∧ d = a := by
  have h := two_marginals f lt step (i := i+2*a) (j := i+1+2*b)
    (k := i+1+2*c) (l := i+2+2*d) (by omega) row col
  omega

/-- Compare the amplitude ratio to p^(3/2)/2. The three smaller moduli
in units of the largest are p*x, sqrt(p)*y and sqrt(p)*z. -/
theorem least_return {p x y z : ℝ} (hp : 0 < p) (gold : p+p^2 = 1)
    (hx : x ≤ 1) (hy : y ≤ 1) (hz : z ≤ 1) :
    2*(1-p*x) ≥ p^2*(y+z) ∧
    (2*(1-p*x) ≤ p^2*(y+z) → x = 1 ∧ y = 1 ∧ z = 1) := by
  have a := mul_nonneg hp.le (sub_nonneg.mpr hx)
  have b := mul_nonneg (sq_nonneg p) (sub_nonneg.mpr hy)
  have c := mul_nonneg (sq_nonneg p) (sub_nonneg.mpr hz)
  constructor
  · linarith
  intro e
  have r : p * (1-x) = 0 := by linarith
  have s : p^2 * (1-y) = 0 := by linarith
  have t : p^2 * (1-z) = 0 := by linarith
  have ne := pow_ne_zero 2 hp.ne'
  exact ⟨(sub_eq_zero.mp ((mul_eq_zero.mp r).resolve_left hp.ne')).symm,
    (sub_eq_zero.mp ((mul_eq_zero.mp s).resolve_left ne)).symm,
    (sub_eq_zero.mp ((mul_eq_zero.mp t).resolve_left ne)).symm⟩

/-- d is half the out-degree. The gap is at least one tenth of a
unit per displaced integer, even if successive bills compensate. -/
theorem charge_gap {p d : ℝ} (hp : 0 < p) (gold : p+p^2 = 1)
    (hd : 1 ≤ d) (hd' : d ≤ 2) (m : ℤ) :
    |(m : ℝ)| / 10 ≤ (p^2)^m - 1 + (3/8 : ℝ) * (2*d*m) := by
  have lo : 3/5 < p := by nlinarith
  have hi : p < 13/20 := by nlinarith
  rcases le_or_gt 0 m with h | h
  · lift m to ℕ using h
    rw [zpow_natCast, Int.cast_natCast, abs_of_nonneg (Nat.cast_nonneg _)]
    have t := one_add_mul_le_pow (show -2 ≤ -p by linarith) m
    rw [show 1 + -p = p^2 by linarith] at t
    have u : 0 ≤ (m : ℝ) := by positivity
    nlinarith [mul_le_mul_of_nonneg_right hd u, mul_le_mul_of_nonneg_right hi.le u]
  · obtain ⟨n, hn⟩ : ∃ n : ℕ, m = -(n : ℤ) := ⟨(-m).toNat, by omega⟩
    subst m
    rw [zpow_neg, zpow_natCast, ← inv_pow, Int.cast_neg, Int.cast_natCast,
        abs_neg, abs_of_nonneg (Nat.cast_nonneg _)]
    have inv : (p^2)⁻¹ = 1 + (1+p) := by
      apply inv_eq_of_mul_eq_one_right
      nlinarith [congrArg (fun x : ℝ => x*p) gold]
    rw [inv]
    have t := one_add_mul_le_pow (show -2 ≤ 1+p by linarith) n
    have u : 0 ≤ (n : ℝ) := by positivity
    nlinarith [mul_le_mul_of_nonneg_right hd' u, mul_le_mul_of_nonneg_right lo.le u]

/-- A single raw mass bound with one gross invoice suffices. No common
scale across inputs, stage radius or individual contraction is assumed. -/
theorem one_total {ι : Type} [Fintype ι] {p : ℝ} (hp : 0 < p) (gold : p+p^2 = 1)
    (d : ι → ℝ) (m : ι → ℤ) (arrows : ∀ i, 1 ≤ d i ∧ d i ≤ 2)
    (gross : ∑ i, 2*d i*(m i : ℝ) ≤ 0)
    (mass : ∑ i, ((p^2)^(m i) - 1) ≤ 0) :
    ∀ i, m i = 0 := by
  have h := Finset.sum_le_sum (s := Finset.univ) fun i _ =>
    charge_gap hp gold (arrows i).1 (arrows i).2 (m i)
  rw [Finset.sum_add_distrib, ← Finset.mul_sum] at h
  have pos (i : ι) (_ : i ∈ Finset.univ) : 0 ≤ |(m i : ℝ)| / 10 := by positivity
  have van : ∑ i, |(m i : ℝ)| / 10 = 0 :=
    le_antisymm (by linarith) (Finset.sum_nonneg pos)
  intro i
  have s := (Finset.sum_eq_zero_iff_of_nonneg pos).mp van i (Finset.mem_univ i)
  simpa using s

/-- Compare two distinct inverse degrees in the very same degree-zero
response. Rank one rules out a gain depending on the old input address. -/
theorem scene_independence {c d x y : ℝ} (cd : c ≠ d) :
    (1+c*(x-1))*(1+d*(y-1)) = (1+c*(y-1))*(1+d*(x-1)) ↔ x = y := by
  constructor
  · intro e
    have h : (c-d)*(x-y) = 0 := by linarith
    exact sub_eq_zero.mp ((mul_eq_zero.mp h).resolve_left (sub_ne_zero.mpr cd))
  · rintro rfl
    ring

/-- A single normalized fraction on the two output sectors of G12.
c is the sum of the 33 inverse degrees. No unitary expansion of G13. -/
theorem temporal_fraction {c g : ℝ} (hc : 0 < c) (hs : 0 < 33-2*c) (hg : 0 ≤ g) :
    c*(1+g)/(33-2*c+c*(1+g)) ≤ 2*c/33 ↔ g ≤ 1 := by
  have pos : 0 < 33-2*c+c*(1+g) := add_pos hs (by positivity)
  rw [div_le_div_iff₀ pos (by norm_num : (0 : ℝ) < 33)]
  rw [← sub_nonneg (a := 1) (b := g), ← mul_nonneg_iff_of_pos_left (mul_pos hc hs)]
  constructor <;> intro h <;> linarith

/-- Feed the normalized observation back to the integer price bound. -/
theorem one_scene_reading {ι : Type} [Fintype ι] [Nonempty ι]
    {p c : ℝ} (hp : 0 < p) (gold : p+p^2 = 1) (hc : 0 < c) (hs : 0 < 33-2*c)
    (d : ι → ℝ) (m : ι → ℤ) (arrows : ∀ i, 1 ≤ d i ∧ d i ≤ 2)
    (gross : ∑ i, 2*d i*(m i : ℝ) ≤ 0)
    (reading : let g := (∑ i, (p^2)^(m i)) / (Fintype.card ι : ℝ)
               c*(1+g)/(33-2*c+c*(1+g)) ≤ 2*c/33) :
    ∀ i, m i = 0 := by
  have n : 0 < (Fintype.card ι : ℝ) := by exact_mod_cast Fintype.card_pos
  have bound := (temporal_fraction hc hs
    (show 0 ≤ (∑ i, (p^2)^(m i)) / (Fintype.card ι : ℝ) by positivity)).mp reading
  rw [div_le_iff₀ n, one_mul] at bound
  apply one_total hp gold d m arrows gross
  rw [Finset.sum_sub_distrib, sub_nonpos]
  simpa using bound

/-- A function of an existing record shifts ANY original bill in the
range 3..5. It preserves the path comparison even for detours not in the
clock. No change to the two observers or to the verification predicate. -/
theorem change_of_bill (A : ActionProtocol P)
    (bounds : ∀ x y, x ≠ y → 3 ≤ A.action x y ∧ A.action x y ≤ 5)
    (r : P.Record → ℝ) (range : ∀ x, -1 ≤ r x ∧ r x ≤ 1) :
    ∃ B : ActionProtocol P,
      (∀ x y, B.action x y = A.action x y + r (P.record y) - r (P.record x)) ∧
      (∀ via x y, bill B via x y =
        bill A via x y + r (P.record y) - r (P.record x)) ∧
      (∀ via x y, B.action x y ≤ bill B via x y) := by
  let B : ActionProtocol P :=
    { action := fun x y => A.action x y + r (P.record y) - r (P.record x)
      action_refl := by intro x; rw [A.action_refl]; ring
      action_nontrivial := by
        intro x y h
        linarith [(bounds x y h).1, (range (P.record x)).2, (range (P.record y)).1] }
  have e (x y) : B.action x y = A.action x y + r (P.record y) - r (P.record x) := rfl
  have upper (x y) : A.action x y ≤ 5 := by
    by_cases h : x = y
    · subst y; rw [A.action_refl]; norm_num
    · exact (bounds x y h).2
  refine ⟨B, e, ?_, ?_⟩
  · intro via x y
    induction via generalizing x with
    | nil => exact e x y
    | cons z rest ih => rw [bill, bill, e, ih]; ring
  · intro via x y
    induction via generalizing x with
    | nil => exact le_rfl
    | cons z rest ih =>
      rw [bill]
      refine le_trans ?_ (add_le_add_right (ih z) _)
      by_cases hx : x = z
      · subst z; rw [B.action_refl, zero_add]
      by_cases hy : z = y
      · subst z; rw [B.action_refl, add_zero]
      rw [e, e, e]
      linarith [upper x y, (bounds x z hx).1, (bounds z y hy).1]

/-- The first four trials need only give independent target outputs in
one invariant block. A fifth with all coordinates nonzero ties the gains. -/
theorem common_gain {ι V : Type} [Fintype ι] [AddCommGroup V] [Module ℝ V]
    (U M : V →ₗ[ℝ] V) (x : ι → V) (a b : ι → ℝ) (c : ℝ)
    (basis : LinearIndependent ℝ (fun i => U (x i))) (live : ∀ i, a i ≠ 0)
    (rays : ∀ i, M (x i) = b i • U (x i))
    (last : M (∑ i, a i • x i) = c • U (∑ i, a i • x i)) :
    ∀ i, b i = c := by
  rw [Fintype.linearIndependent_iff] at basis
  have h : ∑ i, (a i * (b i - c)) • U (x i) = 0 := by
    simp only [map_sum, map_smul, rays, Finset.smul_sum, smul_smul] at last
    simp_rw [mul_comm c] at last
    simp only [mul_sub, sub_smul, Finset.sum_sub_distrib, last, sub_self]
  intro i
  exact sub_eq_zero.mp ((mul_eq_zero.mp (basis _ h i)).resolve_left (live i))

/-- After both paths at each exit have been identified, normalized
probabilities at one intermediate stop suffice if its support is full. -/
theorem full_cut {ι : Type} (d w : ι → ℝ) (s : ℝ)
    (pos : ∀ j, 0 < d j) (support : ∀ j, w j ≠ 0)
    (norm : ∀ j, (d j * w j)^2 = s * (w j)^2) :
    ∀ j k, d j = d k := by
  have h (j) : (d j)^2 = s := by
    have e := norm j
    rw [mul_pow] at e
    exact mul_right_cancel₀ (pow_ne_zero _ (support j)) e
  intro j k
  have e : (d j - d k)*(d j + d k) = 0 := by nlinarith [h j, h k]
  exact sub_eq_zero.mp ((mul_eq_zero.mp e).resolve_right (add_pos (pos j) (pos k)).ne')

/-- Both values of every Laurent monomial use the same two integers. -/
private theorem conjugate_coeffs {q : ℝ} (hq : 0 < q) (unit : q + q⁻¹ = 3) (m : ℤ) :
    ∃ a b : ℤ, q^m = a + b*q ∧ (q⁻¹)^m = a + b*q⁻¹ := by
  have prod : q*q⁻¹ = 1 := mul_inv_cancel₀ hq.ne'
  have qa : q^2 = 3*q-1 := by nlinarith
  have qb : (q⁻¹)^2 = 3*q⁻¹-1 := by nlinarith
  induction m using Int.induction_on with
  | zero => exact ⟨1, 0, by simp⟩
  | succ n ih =>
    obtain ⟨a,b,ha,hb⟩ := ih
    refine ⟨-b, a+3*b, ?_, ?_⟩
    · rw [zpow_add₀ hq.ne', ha, zpow_one]
      push_cast
      linear_combination b * qa
    · rw [zpow_add₀ (inv_pos.mpr hq).ne', hb, zpow_one]
      push_cast
      linear_combination b * qb
  | pred n ih =>
    obtain ⟨a,b,ha,hb⟩ := ih
    refine ⟨3*a+b, -a, ?_, ?_⟩
    · rw [zpow_sub₀ hq.ne', ha, zpow_one, div_eq_mul_inv]
      push_cast
      linear_combination a * unit + b * prod
    · rw [zpow_sub₀ (inv_pos.mpr hq).ne', hb, zpow_one, div_eq_mul_inv, inv_inv]
      push_cast
      linear_combination a * unit + b * prod

/-- One exact total fixes every integer offset. No gross invoice, radius
or bound on the number or size of positive or negative shifts. -/
theorem exact_mass {ι : Type} [Fintype ι] {p : ℝ} (hp : 0 < p)
    (gold : p+p^2 = 1) (m : ι → ℤ)
    (mass : ∑ i, (p^2)^(m i) = (Fintype.card ι : ℝ)) :
    ∀ i, m i = 0 := by
  let q := p^2
  have hq : 0 < q := by dsimp [q]; positivity
  have small : q < 1 := by dsimp [q]; linarith
  have ir : Irrational q := by
    have root : p+1 = Real.goldenRatio := by
      have eq : (p+1-Real.goldenRatio)*(p+Real.goldenRatio) = 0 := by
        nlinarith [Real.goldenRatio_sq]
      exact sub_eq_zero.mp ((mul_eq_zero.mp eq).resolve_right
        (add_pos hp Real.goldenRatio_pos).ne')
    rw [show q = 2 - Real.goldenRatio by dsimp [q]; linarith]
    simpa using Real.goldenRatio_irrational.ratCast_sub 2
  have unit : q + q⁻¹ = 3 := by
    have inv : (p^2)⁻¹ = 1 + (1+p) := by
      apply inv_eq_of_mul_eq_one_right
      nlinarith [congrArg (fun x : ℝ => x*p) gold]
    dsimp [q]
    rw [inv]
    linarith
  choose a b ha hb using fun i => conjugate_coeffs hq unit (m i)
  change ∑ i, q^(m i) = _ at mass
  have val : ((∑ i, a i : ℤ) : ℝ) + (∑ i, b i : ℤ) * q = Fintype.card ι := by
    simp_rw [ha] at mass
    push_cast
    rw [Finset.sum_mul, ← Finset.sum_add_distrib]
    exact mass
  have van : (∑ i, b i : ℤ) = 0 := by
    by_contra hn
    apply ir.ne_rational ((Fintype.card ι : ℤ) - ∑ i, a i) (∑ i, b i)
    rw [eq_div_iff (by exact_mod_cast hn : ((∑ i, b i : ℤ) : ℝ) ≠ 0)]
    push_cast at val ⊢
    linarith
  have dual : ∑ i, (q⁻¹)^(m i) = (Fintype.card ι : ℝ) := by
    simp_rw [hb]
    rw [Finset.sum_add_distrib, ← Finset.sum_mul, ← Int.cast_sum, ← Int.cast_sum, van]
    rw [van] at val
    simpa using val
  have gap (i : ι) (_ : i ∈ Finset.univ) : 0 ≤ q^(m i) + (q⁻¹)^(m i) - 2 := by
    rw [inv_zpow]
    have u := zpow_pos hq (m i)
    have v := mul_inv_cancel₀ u.ne'
    apply nonneg_of_mul_nonneg_left _ u
    nlinarith [sq_nonneg (q^(m i)-1)]
  have all : ∑ i, (q^(m i) + (q⁻¹)^(m i) - 2) = 0 := by
    rw [Finset.sum_sub_distrib, Finset.sum_add_distrib, mass, dual]
    simp
    ring
  intro i
  have eq := (Finset.sum_eq_zero_iff_of_nonneg gap).mp all i (Finset.mem_univ i)
  rw [inv_zpow] at eq
  have v := mul_inv_cancel₀ (zpow_pos hq (m i)).ne'
  apply (zpow_right_strictAnti₀ hq small).injective
  change q^(m i) = q^(0 : ℤ)
  rw [zpow_zero]
  have h : (q^(m i)-1)^2 = 0 := by
    nlinarith [congrArg (fun t : ℝ => q^(m i)*t) eq]
  exact sub_eq_zero.mp (sq_eq_zero_iff.mp h)

/-- Compare the weighted amount in all transported entries against the
identity part of the SAME clock. The measurement can have an unknown
positive common factor. The offsets may differ on every single arrow. -/
theorem one_comparison {ι : Type} [Fintype ι] {p a : ℝ} (hp : 0 < p)
    (gold : p+p^2 = 1) (ha : 0 < a) (K : ℤ) (k m : ι → ℤ)
    (obs : ι → ℝ)
    (paid : ∀ i, obs i = a * p ^ (k i + 2*m i))
    (reading : ∑ i, p^(K-k i) * obs i = a * p^K * (Fintype.card ι : ℝ)) :
    ∀ i, m i = 0 := by
  have term (i) : p^(K-k i)*obs i = a*p^K*(p^2)^(m i) := by
    rw [paid, ← zpow_ofNat (n := 2) (a := p), ← zpow_mul]
    calc
      _ = a * (p^(K-k i) * p^(k i + 2*m i)) := by ring
      _ = a * p^K * p^((2 : ℤ)*m i) := by
        rw [← zpow_add₀ hp.ne', show K-k i+(k i+2*m i) = K+2*m i by ring,
            zpow_add₀ hp.ne', mul_assoc]
  simp_rw [term] at reading
  rw [← Finset.mul_sum] at reading
  exact exact_mass hp gold m (mul_left_cancel₀ (mul_pos ha (zpow_pos hp K)).ne' reading)

/-- The reference can differ across all the reached inputs. Only the
identity and transport parts at that same input must use the same scale. -/
theorem local_reference {ι : Type} [Fintype ι] {p : ℝ} (hp : 0 < p)
    (gold : p+p^2 = 1) (K : ℤ) (k m : ι → ℤ)
    (ref obs : ι → ℝ) (live : ∀ i, 0 < ref i)
    (paid : ∀ i, obs i = ref i * p^(k i + 2*m i))
    (reading : ∑ i, p^(K-k i) * (obs i / ref i) = p^K * (Fintype.card ι : ℝ)) :
    ∀ i, m i = 0 := by
  refine one_comparison hp gold (a := 1) one_pos K k m (fun i => obs i / ref i) ?_ ?_
  · intro i
    dsimp only
    rw [paid, mul_div_cancel_left₀ _ (live i).ne', one_mul]
  · simpa using reading

/-- Only the primitive pair splits one power into two positive powers.
No bound on the integer prices is assumed. -/
theorem binary_powers (f : ℤ → ℝ) (lt : StrictAnti f) (pos : ∀ n, 0 < f n)
    (split : ∀ n, f n = f (n+1) + f (n+2)) (n u v : ℤ)
    (eq : f u + f v = f n) :
    (u = n+1 ∧ v = n+2) ∨ (v = n+1 ∧ u = n+2) := by
  have hu : n < u := lt.lt_iff_gt.mp (by linarith [pos v])
  have hv : n < v := lt.lt_iff_gt.mp (by linarith [pos u])
  by_cases a : u = n+1
  · exact Or.inl ⟨a, lt.injective (by rw [a] at eq; linarith [split n])⟩
  by_cases b : v = n+1
  · exact Or.inr ⟨b, lt.injective (by rw [b] at eq; linarith [split n])⟩
  linarith [split n, lt (show n+1 < n+2 by omega),
    lt.antitone (show n+2 ≤ u by omega), lt.antitone (show n+2 ≤ v by omega)]

/-- The two even exponents and the two odd exponents are each sorted.
This bounds the *entire* search for a signed unitary square in §81. -/
theorem four_powers (f : ℤ → ℝ) (lt : StrictAnti f) (pos : ∀ n, 0 < f n)
    (split : ∀ n, f n = f (n+1) + f (n+2)) (i j k l : ℤ)
    (hi : i % 2 = 0) (hj : j % 2 = 0) (hk : k % 2 = 1) (hl : l % 2 = 1)
    (ij : i ≤ j) (kl : k ≤ l) (eq : f i + f j + f k + f l = f 0) :
    (i = 2 ∧ j = 4 ∧ k = 3 ∧ l = 3) ∨
    (i = 4 ∧ j = 4 ∧ k = 1 ∧ l = 5) := by
  have a : 0 < i := lt.lt_iff_gt.mp (by linarith [pos j, pos k, pos l])
  have b : 0 < k := lt.lt_iff_gt.mp (by linarith [pos i, pos j, pos l])
  have s0 : f 0 = f 1 + f 2 := split 0
  have s1 : f 1 = f 2 + f 3 := split 1
  have s2 : f 2 = f 3 + f 4 := split 2
  have s3 : f 3 = f 4 + f 5 := split 3
  by_cases h : k = 1
  · subst k
    have c : 2 < i := lt.lt_iff_gt.mp (by linarith [pos j, pos l])
    have d : 2 < l := lt.lt_iff_gt.mp (by linarith [pos i, pos j])
    by_cases e : l = 3
    · subst l
      have pair := binary_powers f lt pos split 4 i j (by linarith)
      omega
    have bi := lt.antitone (show 4 ≤ i by omega)
    have bj := lt.antitone (show 4 ≤ j by omega)
    have bl := lt.antitone (show 5 ≤ l by omega)
    exact Or.inr ⟨lt.injective (by linarith), lt.injective (by linarith), rfl,
      lt.injective (by linarith)⟩
  by_cases e : j = 2
  · have hi2 : i = 2 := by omega
    subst i; subst j
    have pair := binary_powers f lt pos split 3 k l (by linarith)
    omega
  have bi := lt.antitone (show 2 ≤ i by omega)
  have bj := lt.antitone (show 4 ≤ j by omega)
  have bk := lt.antitone (show 3 ≤ k by omega)
  have bl := lt.antitone (show 3 ≤ l by omega)
  exact Or.inl ⟨lt.injective (by linarith), lt.injective (by linarith),
    lt.injective (by linarith), lt.injective (by linarith)⟩

/-- One retained frequency on a preparation covering all blocks.
This concerns the current split. A flag from an earlier tick gives no such
lower bound on the current frequency. -/
theorem issued_yes {ι : Type} [Fintype ι] {p : ℝ} (gap : p^2 < p)
    (w hold : ι → ℝ) (live : ∀ i, 0 < w i)
    (shape : ∀ i, hold i = p ∨ hold i = p^2)
    (issued : ∑ i, w i * p ≤ ∑ i, w i * hold i) : ∀ i, hold i = p := by
  intro i
  rcases shape i with h | h
  · exact h
  exfalso
  apply (not_lt_of_ge issued)
  refine Finset.sum_lt_sum ?_ ⟨i, Finset.mem_univ i, ?_⟩
  · intro j _
    apply mul_le_mul_of_nonneg_left _ (live j).le
    rcases shape j with e | e
    · exact e.le
    · exact e.le.trans gap.le
  · exact mul_lt_mul_of_pos_left (by rw [h]; exact gap) (live i)

/-- An old affirmative label already conditions the input of the next paid
tick. Even the original orientation loses p^2 of this mass from the port. -/
theorem previous_yes_loss {ι : Type} [Fintype ι] {p : ℝ}
    (gold : p+p^2 = 1) (gap : p^2 < p) (w hold : ι → ℝ)
    (mass : ∀ i, 0 ≤ w i) (shape : ∀ i, hold i = p ∨ hold i = p^2) :
    p^2 * ∑ i, w i ≤ ∑ i, w i * (1 - hold i) := by
  rw [Finset.mul_sum]
  refine Finset.sum_le_sum fun i _ => ?_
  rw [mul_comm]
  apply mul_le_mul_of_nonneg_left _ (mass i)
  rcases shape i with h | h <;> linarith

/-- A score with a positive floor cannot be the indicator of an old
registered event. The weights are the fine responses on the old "no". -/
theorem old_no_floor {ι : Type} [Fintype ι] {b : ℝ} (hb : 0 < b)
    (w score : ι → ℝ) (mass : ∀ i, 0 ≤ w i) (oldNo : 0 < ∑ i, w i)
    (floor : ∀ i, b ≤ score i) :
    0 < ∑ i, w i * score i := by
  refine lt_of_lt_of_le (mul_pos oldNo hb) ?_
  rw [Finset.sum_mul]
  exact Finset.sum_le_sum fun i _ => mul_le_mul_of_nonneg_left (floor i) (mass i)

/-- Two encodings of the old bit on a single real two-dimensional register.
A fixed symmetric effect killing the encoded one and fixing the encoded
zero is the projector onto the latter. Compute the loss on the swapped ray. -/
theorem old_port_loss {a p x y z : ℝ} (ha : a^2 = p) (gold : p+p^2 = 1)
    (zero₁ : x*a+y*p = a) (zero₂ : y*a+z*p = p)
    (one₁ : x*(-p)+y*a = 0) (one₂ : y*(-p)+z*a = 0) :
    1 - (p*(x*p+y*a) + a*(y*p+z*a)) = p^6 := by
  have unit : a^2+p^2=1 := by linarith
  have hx : x = a^2 := by
    linear_combination a*zero₁ - p*one₁ - x*unit
  have hy : y = a*p := by
    linear_combination p*zero₁ + a*one₁ - y*unit
  have hz : z = p^2 := by
    linear_combination p*zero₂ + a*one₂ - z*unit
  rw [hx,hy,hz]
  have g : p-p^2=p^3 := by linear_combination -p*gold
  rw [show (6 : ℕ) = 3*2 from rfl, pow_mul, ← g]
  linear_combination -(1+p^2+a^2)*unit + (a^2+p-2*p^2)*ha

/-- The work and the phase labels are inaccessible. For uniform old blocks,
the excess over the source comparison is precisely the read error divided
by 2p^2. Uses only the number d of reversed blocks, not their locations. -/
theorem reader_excess {p d : ℝ} (hp : 0 < p) :
    (3+d/16)*p^4 - 3*p^4 = (d/8*p^6)/(2*p^2) := by
  field_simp
  ring

/-- Unnormalised inner product of the two rotated outputs of a real test.
D is any Gram entry. A single old comparison forces D = 0 before rotation. -/
theorem rotated_test {a b M N D : ℝ} (orth : D = 0) (ab : a*b ≠ 0)
    (test : -a*b*M + (a*a-b*b)*D + b*a*N = 0) : M = N := by
  have h : a*b*(N-M) = 0 := by
    rw [orth] at test
    linarith
  exact (sub_eq_zero.mp ((mul_eq_zero.mp h).resolve_left ab)).symm

/-- The inner products of opposite code words on G12, before any column
normalisation. Change the scene vertex of just one address in one pair.
No known reference turn, common clock gain or stability radius is used. -/
theorem scene_isometry {ι : Type} [DecidableEq ι] (o j : ι)
    (K : ι → ι → ℝ) {c d a b : ℝ} (hc : c ≠ 0) (different : c ≠ d)
    (ab : a*b ≠ 0)
    (plain : ∀ i k, i ≠ k → c*K i k = 0)
    (rot : ∀ i, i ≠ o →
      -a*b*(1+c*(K o o-1)) + (a*a-b*b)*(c*K o i) + b*a*(1+c*(K i i-1)) = 0)
    (move : -a*b*(1+d*(K o o-1)) + b*a*(1+c*(K j j-1)) = 0) :
    ∀ i k, K i k = if i = k then 1 else 0 := by
  have diag (i : ι) : K o o = K i i := by
    by_cases h : i = o
    · subst i; rfl
    have e := rotated_test (plain o i (Ne.symm h)) ab (rot i h)
    have v := mul_left_cancel₀ hc (add_left_cancel e)
    linarith
  rw [← diag j] at move
  have base : K o o = 1 := by
    have e : a*b*((c-d)*(K o o-1)) = 0 := by linarith
    have v := (mul_eq_zero.mp e).resolve_left ab
    exact sub_eq_zero.mp ((mul_eq_zero.mp v).resolve_left (sub_ne_zero.mpr different))
  intro i k
  by_cases h : i = k
  · rw [if_pos h, h, ← diag k, base]
  · rw [if_neg h]
    exact (mul_eq_zero.mp (plain i k h)).resolve_left hc

/-- The same two old events read once, in the original prefix order.
The six positive deviations cannot cancel a loss from AA*. The unknown
integer coefficients u,v encode the remaining suffix mass minus twice AB*. -/
theorem prefix_no_cancel {p : ℝ} (irr : Irrational p) (gold : p+p^2 = 1)
    (a b c d u v : ℤ) (ha : 0 ≤ a ∧ a ≤ 1) (hb : 0 ≤ b ∧ b ≤ 1)
    (hc : 0 ≤ c ∧ c ≤ 1) (hd : 0 ≤ d ∧ d ≤ 1)
    (balance : (a:ℝ) + b*p - 3*(c*p+d*p^2) = (32*p-19)*(u+v*p)) :
    a = 0 ∧ b = 0 ∧ c = 0 ∧ d = 0 ∧ u = 0 ∧ v = 0 := by
  let x : ℤ := a-3*d+19*u-32*v
  let y : ℤ := b-3*c+3*d-32*u+51*v
  have eq : (x:ℝ) + y*p = 0 := by
    dsimp [x,y]
    push_cast
    linear_combination balance + (3*(d:ℝ)+32*v) * gold
  have hz : y = 0 := by
    by_contra hn
    apply irr.ne_rational (-x) y
    rw [eq_div_iff (by exact_mod_cast hn : (y:ℝ) ≠ 0)]
    push_cast
    linarith
  rw [hz, Int.cast_zero, zero_mul, add_zero] at eq
  have hx : x = 0 := by exact_mod_cast eq
  dsimp [x,y] at hx hz
  have res : 32*a+19*b = 57*c+39*d+55*v := by linarith
  have digit (i : ℤ) (hi : 0 ≤ i ∧ i ≤ 1) : i = 0 ∨ i = 1 := by omega
  rcases digit a ha with rfl | rfl <;> rcases digit b hb with rfl | rfl <;>
    rcases digit c hc with rfl | rfl <;> rcases digit d hd with rfl | rfl <;> omega

/-- On the calibration basis the binary result is certain. Bounds on
each two-dimensional plane already leave no off-diagonal response. -/
theorem fixed_bit_reader {ι : Type} [DecidableEq ι] (E : ι → ι → ℝ)
    (known : ∀ i, E i i = 0 ∨ E i i = 1)
    (effect : ∀ i j, i ≠ j → ∀ t : ℝ,
      0 ≤ E i i + 2*t*E i j + t^2*E j j ∧
      E i i + 2*t*E i j + t^2*E j j ≤ 1+t^2) :
    ∀ i j, E i j = if i = j then E i i else 0 := by
  intro i j
  by_cases h : i = j
  · subst j; simp
  rw [if_neg h]
  rcases known i with u | u
  · have q := (effect i j h (-(E i j))).1
    rcases known j with w | w <;> rw [u,w] at q <;> nlinarith [sq_nonneg (E i j)]
  · have q := (effect i j h (E i j)).2
    rcases known j with w | w <;> rw [u,w] at q <;> nlinarith [sq_nonneg (E i j)]

/-- The disagreement of the two old flags is a positive power of the
local B frequency. A single aggregate upper bound detects every rise. -/
theorem old_disagreement {ι : Type} [Fintype ι] {p : ℝ}
    (w x : ι → ℝ) (n : ι → ℕ) (live : ∀ i, 0 < w i)
    (pos : ∀ i, n i ≠ 0) (lower : ∀ i, p^2 ≤ x i)
    (old : ∑ i, w i * (p^2)^(n i) = 2*p^4)
    (read : ∑ i, w i * (x i)^(n i) ≤ 2*p^4) :
    ∀ i, x i = p^2 := by
  intro i
  by_contra h
  apply (not_lt_of_ge (read.trans old.ge))
  refine Finset.sum_lt_sum ?_ ⟨i, Finset.mem_univ i, ?_⟩
  · intro j _
    exact mul_le_mul_of_nonneg_left (pow_le_pow_left₀ (sq_nonneg p) (lower j) _) (live j).le
  · exact mul_lt_mul_of_pos_left
      (pow_lt_pow_left₀ (lt_of_le_of_ne (lower i) (Ne.symm h)) (sq_nonneg p) (pos i)) (live i)

#print axioms fixed_bit_reader
#print axioms old_disagreement
#print axioms prefix_no_cancel
#print axioms rotated_test
#print axioms scene_isometry
#print axioms old_port_loss
#print axioms reader_excess
#print axioms previous_yes_loss
#print axioms old_no_floor
#print axioms binary_powers
#print axioms four_powers
#print axioms issued_yes
#print axioms local_reference
#print axioms exact_mass
#print axioms one_comparison
#print axioms common_gain
#print axioms full_cut
#print axioms scene_independence
#print axioms temporal_fraction
#print axioms one_scene_reading
#print axioms change_of_bill
#print axioms charge_gap
#print axioms one_total
#print axioms two_marginals
#print axioms same_second_charge
#print axioms least_return
#print axioms two_columns
#print axioms glued_increments
#print axioms cut_ratios
#print axioms pairing_m1
#print axioms pairing_defect
#print axioms one_site_iff
#print axioms separate_increments
#print axioms anyChange_triangle
#print axioms anyChange_compare
#print axioms four_bills
#print axioms paid_stock
#print axioms refund_limit
#print axioms price_tag_invisible_iff
#print axioms retained_count_gap
#print axioms two_paid_changes
#print axioms joint_charge
#print axioms separate_purchase
#print axioms calibrated_without_reverse
#print axioms return_with_receipt
#print axioms two_lines_with_surcharge
#print axioms no_surcharge_iff

/-- A fixed detector accepts v with certainty. On u + t v, positivity
and the identity bound force acceptance on u >= |<u,v>|^2 after
alignment of the phase. No hypotheses on how the detector is built. -/
theorem certain_yes_floor {q b w : ℝ}
    (effect : ∀ t : ℝ, 0 ≤ q + 2*t*b + t^2 ∧
        q + 2*t*b + t^2 ≤ 1 + 2*t*w + t^2) :
    w^2 ≤ q := by
  have h : b = w := by
    by_contra ne
    have hi := mul_inv_cancel₀ (sub_ne_zero.mpr ne)
    have lower := (effect 0).1
    have upper := (effect (b-w)⁻¹).2
    nlinarith
  rw [← h]
  nlinarith [(effect (-b)).1]

/-- On a reversed block compare reference BA with actual BB.
The same effect can depend on the current tariff. Only the two
presentations at that tariff must share it. -/
theorem crossed_calibration {a p r q b : ℝ} (root : a^2 = p)
    (effect : ∀ t : ℝ, 0 ≤ q + 2*t*b + t^2 ∧
        q + 2*t*b + t^2 ≤ 1 + 2*t*(2*a*p*p^3*r) + t^2) :
    4*p^9*r^2 ≤ q := by
  calc
    _ = (2*a*p*p^3*r)^2 := by rw [show (2*a*p*p^3*r)^2 = 4*a^2*p^8*r^2 by ring, root]; ring
    _ ≤ _ := certain_yes_floor effect

theorem exact_crossed_needs_orthogonal_tag {p r : ℝ} (hp : 0 < p)
    (floor : 4*p^9*r^2 ≤ 0) : r = 0 := by
  by_contra hn
  exact (not_lt_of_ge floor) (by positivity)

#print axioms certain_yes_floor
#print axioms crossed_calibration
#print axioms exact_crossed_needs_orthogonal_tag

/-- Average the errors in the two orders as a mathematical test. The
letters retain their actual conditional Book I weights p and p^2.
Here a and b are the responses on the two fixed output directions. -/
theorem order_error {p : ℝ} (hp : 0 < p) (gold : p+p^2 = 1)
    {a b : ℝ} (ha : a ≤ 1) (hb : 0 ≤ b) :
    p^6 ≤ p*(a*p^6 + b*(1-p^6)) +
           p^2*((1-a)*(1-p^6) + (1-b)*p^6) := by
  have small : p ≤ 1 := by nlinarith
  have h1 : p^6 ≤ p := by simpa using
    (pow_le_pow_of_le_one hp.le small (show (1:ℕ) ≤ 6 by decide))
  have h2 : p^6 ≤ p^2 :=
    pow_le_pow_of_le_one hp.le small (show (2:ℕ) ≤ 6 by decide)
  have step := add_nonneg (mul_nonneg (sub_nonneg.mpr h2) (sub_nonneg.mpr ha))
    (mul_nonneg (sub_nonneg.mpr h1) hb)
  calc
    _ ≤ p^6 + ((p^2-p^6)*(1-a) + (p-p^6)*b) := le_add_of_nonneg_right step
    _ = _ := by linear_combination (b-a) * p^6 * gold

#print axioms order_error

/-- A nonnegative quadratic response which vanishes on x has no
cross term between x and w. It is enough to vary the x coefficient. -/
theorem no_cross_when_silent {b c : ℝ}
    (pos : ∀ s : ℝ, 0 ≤ 2*s*b + c) : b = 0 := by
  by_contra hn
  have ei := mul_inv_cancel₀ hn
  have bad := pos (-(c+1)*b⁻¹)
  have hc := pos 0
  nlinarith [congrArg (fun x : ℝ => (c+1)*x) ei]

/-- At one current price, the verdict is exact on x (no) and y (yes).
The two joint cells mean "yes and the old bit is reported as 0 or 1".
The old bit was encoded as a*x+p*w or -p*x+a*w. Only the responses
on the two planes x,w and w,y enter. Further errors can only add. -/
theorem retained_bit_error {a p r u v b c d e f err : ℝ}
    (hp : 0 < p) (root : a^2 = p)
    (j0 : ∀ s t : ℝ, 0 ≤ u*s^2 + 2*s*t*b + c*t^2)
    (j1 : ∀ s t : ℝ, 0 ≤ v*s^2 + 2*s*t*d + e*t^2)
    (no : u + v = 0)
    (yes : ∀ t : ℝ, 0 ≤ (c+e) + 2*t*f + t^2 ∧
           (c+e) + 2*t*f + t^2 ≤ 1 + 2*t*(4*a*p^4*r) + t^2)
    (both : p*(v*a^2 + 2*a*p*d + e*p^2) +
            p^2*(u*(-p)^2 + 2*(-p)*a*b + c*a^2) ≤ err) :
    16*p^12*r^2 ≤ err := by
  have hu : u = 0 := by nlinarith [j0 1 0, j1 1 0]
  have hv : v = 0 := by linarith
  have hb : b = 0 := no_cross_when_silent (c := c) (by
    intro s
    simpa [hu] using j0 s 1)
  have hd : d = 0 := no_cross_when_silent (c := e) (by
    intro s
    simpa [hv] using j1 s 1)
  calc
    _ = p^3 * (4*a*p^4*r)^2 := by
      rw [show (4*a*p^4*r)^2 = 16*a^2*p^8*r^2 by ring, root]
      ring
    _ ≤ p^3 * (c+e) := mul_le_mul_of_nonneg_left (certain_yes_floor yes) (by positivity)
    _ ≤ err := by
      rw [hu,hv,hb,hd,root] at both
      linarith

#print axioms no_cross_when_silent
#print axioms retained_bit_error

/-- On an empty pair at the reader, the work factor of (B T)* has
second components a²-p² for G and zero for V. The first wire has
squared second component p² or p. Only the old question is used. -/
theorem empty_pair {p a : ℝ} (gold : p+p^2 = 1) (root : a^2 = p) :
    (a*a-p*p)^2 = p^6 ∧ (-a*p+p*a)^2 = 0 ∧
    (p+p^2*p^2)*p^6 = 2*p^8 := by
  have h : a*a-p*p = p^3 := by linear_combination root - p*gold
  rw [h]
  refine ⟨by ring, by ring, ?_⟩
  linear_combination p^6*(p-1)^2*gold + p^6*(p-1)*gold

/-- For equal-time orders, test the *same* old empty vector on
the output side. The remaining work factor is either one or p^6. -/
theorem empty_orders {p a : ℝ} (gold : p+p^2 = 1) (root : a^2 = p) :
    (2*p*a*a + p^3*p)^2 - (2*p*a*a - p^3*p)^2 = 8*p^6 ∧
    (-a*a+p*p)^2 = p^6 := by
  constructor
  · linear_combination 8*p^5*root
  · rw [show -a*a+p*p = -(a*a-p*p) by ring, neg_sq]
    exact (empty_pair gold root).1

/-- A single missing suffix incurs its whole loss. This applies
to a zero signal as well as to a strict resolution threshold. -/
theorem one_blank_excludes_changes {ι : Type} [Fintype ι]
    (changed : ι → Prop) [DecidablePred changed]
    (loss : ι → ℝ) (bound : ℝ) (pos : 0 < bound)
    (lower : ∀ i, bound ≤ loss i)
    (gap : (∑ i, if changed i then loss i else 0) < bound) :
    ∀ i, ¬ changed i := by
  intro i hi
  have nonneg (j : ι) (_ : j ∈ Finset.univ) :
      0 ≤ if changed j then loss j else 0 := by
    split
    · exact pos.le.trans (lower j)
    · exact le_rfl
  have h := Finset.single_le_sum nonneg (Finset.mem_univ i)
  rw [if_pos hi] at h
  exact (not_lt_of_ge ((lower i).trans h)) gap

#print axioms empty_pair
#print axioms empty_orders
#print axioms one_blank_excludes_changes

/-- Only one entry of the response descent is used. The fresh
selector is (a,p). Its perpendicular (-p,a) projects to zero.
Each sector can have its own exact reader at the current tariff. -/
theorem blank_response_descent {p a qp qm c : ℝ}
    (hp : 0 < p) (root : a^2 = p)
    (entry : a*qp*(-p) + p*qm*a = c*(a*(-p) + p*a)) : qm = qp := by
  have ha : a ≠ 0 := by
    intro z
    rw [z] at root
    nlinarith
  have h : (a*p)*(qm-qp) = 0 := by linear_combination entry
  exact sub_eq_zero.mp ((mul_eq_zero.mp h).resolve_left (mul_ne_zero ha hp.ne'))

#print axioms blank_response_descent

/-- Interior charges and both equal-parity halves can have either sign. -/
theorem integer_price_power {p : ℝ} (hp : 0 < p) (gold : p+p^2 = 1) (m : ℤ) :
    ∃ x y : ℤ, p^m = x + y*p := by
  induction m using Int.induction_on with
  | zero => exact ⟨1, 0, by simp⟩
  | succ n ih =>
    obtain ⟨x,y,e⟩ := ih
    refine ⟨y, x-y, ?_⟩
    rw [zpow_add₀ hp.ne', zpow_one, e]
    push_cast
    linear_combination y * gold
  | pred n ih =>
    obtain ⟨x,y,e⟩ := ih
    refine ⟨x+y, x, ?_⟩
    rw [zpow_sub₀ hp.ne', zpow_one, e, div_eq_iff hp.ne']
    push_cast
    linear_combination -x * gold

/-- Every accepted cell has odd difference of the two endpoint
information counts. After adding signed histories within a cell
the amplitude is sqrt p times (x + y*p). The probability of all the
cells together can never be one. No upper bound on the charges. -/
theorem odd_receipt_ne_one {ι : Type} [Fintype ι] {p : ℝ}
    (hp : 0 < p) (gold : p+p^2 = 1) (x y : ι → ℤ) :
    ∑ i, p*((x i : ℝ) + y i*p)^2 ≠ 1 := by
  have ir : Irrational p := by
    have root : p+1 = Real.goldenRatio := by
      have eq : (p+1-Real.goldenRatio)*(p+Real.goldenRatio) = 0 := by
        nlinarith [Real.goldenRatio_sq]
      exact sub_eq_zero.mp ((mul_eq_zero.mp eq).resolve_right
        (add_pos hp Real.goldenRatio_pos).ne')
    rw [show p = Real.goldenRatio - 1 by linarith]
    simpa using Real.goldenRatio_irrational.sub_ratCast 1
  let a (i : ι) : ℤ := 2*x i*y i - y i^2
  let b (i : ι) : ℤ := (x i-y i)^2+y i^2
  have expand (i : ι) : p*((x i : ℝ)+y i*p)^2 = a i + (b i : ℝ)*p := by
    dsimp [a,b]
    push_cast
    linear_combination (2*x i*y i + (p-1)*(y i:ℝ)^2) * gold
  have bound : ∑ i, a i ≤ 2 * ∑ i, b i := by
    rw [Finset.mul_sum]
    refine Finset.sum_le_sum (fun i _ => ?_)
    dsimp [a,b]
    linarith [sq_nonneg (x i-2*y i), sq_nonneg (x i-y i)]
  intro total
  simp_rw [expand] at total
  rw [Finset.sum_add_distrib, ← Finset.sum_mul, ← Int.cast_sum, ← Int.cast_sum] at total
  have ne : ∑ i, b i ≠ 0 := by
    intro h
    rw [h, mul_zero] at bound
    rw [h] at total
    have ha : ((∑ i, a i : ℤ) : ℝ) ≤ 0 := by exact_mod_cast bound
    rw [Int.cast_zero, zero_mul, add_zero] at total
    linarith
  apply ir.ne_rational (1 - ∑ i, a i) (∑ i, b i)
  rw [eq_div_iff (by exact_mod_cast ne : ((∑ i, b i : ℤ) : ℝ) ≠ 0)]
  push_cast at total ⊢
  linarith

#print axioms integer_price_power
#print axioms odd_receipt_ne_one

/-- A common number of fresh letters at the two ends adds their
word costs as amplitudes and their B-counts to the address colours.
Internal visits are charged twice in the doubled exponent. -/
theorem fresh_receipt_parity (net oldIn oldOut k b c fullIn fullOut : ℤ)
    (left : fullIn % 2 = (oldIn+b) % 2)
    (right : fullOut % 2 = (oldOut+c) % 2) :
    (2*net-fullIn-fullOut + (k+b) + (k+c)) % 2 = (oldOut-oldIn) % 2 := by
  omega

/-- Path form of the obstruction. A cell is a terminal address.
The inner sum is coherent, the outer sum retains every accepted
address. Integer coefficients permit signs, multiplicities and
padding by zero when the numbers of paths differ. -/
theorem odd_paid_paths_ne_one {ι κ : Type} [Fintype ι] [Fintype κ]
    {p a : ℝ} (hp : 0 < p) (gold : p+p^2 = 1) (root : a^2 = p)
    (sign power : ι → κ → ℤ) :
    ∑ i, (a * ∑ j, (sign i j : ℝ) * p^(power i j))^2 ≠ 1 := by
  choose x y rep using fun i j => integer_price_power hp gold (power i j)
  let X (i : ι) := ∑ j, sign i j * x i j
  let Y (i : ι) := ∑ j, sign i j * y i j
  have eq (i : ι) : ∑ j, (sign i j : ℝ) * p^(power i j) =
      (X i : ℝ) + (Y i : ℝ)*p := by
    dsimp [X, Y]
    push_cast
    rw [Finset.sum_mul, ← Finset.sum_add_distrib]
    refine Finset.sum_congr rfl fun j _ => ?_
    rw [rep i j]
    ring
  intro total
  apply odd_receipt_ne_one hp gold X Y
  rw [← total]
  refine Finset.sum_congr rfl fun i _ => ?_
  rw [eq i, mul_pow a, root]

#print axioms fresh_receipt_parity
#print axioms odd_paid_paths_ne_one

/-- Rebilling an unchanged paid path by integers cannot change the
difference of the two endpoint colours. The interior cancels. -/
theorem fixed_path_colour (net net' i j i' j' : ℤ)
    (same : 2*net-i-j = 2*net'-i'-j') :
    (j-i) % 2 = (j'-i') % 2 := by
  omega

#print axioms fixed_path_colour

/-- A registered first completion can occur at a different time on
each continuation. The continuations include zero-mass limit points.
The open sets concern the actual jointly recorded events. -/
theorem finite_receipt_bound {X : Type} [TopologicalSpace X] {S : Set X}
    (compact : IsCompact S) (seen : ℕ → Set X)
    (finiteWitness : ∀ n, IsOpen (seen n))
    (eventual : ∀ x ∈ S, ∃ n, x ∈ seen n) :
    ∃ N : ℕ, ∀ x ∈ S, ∃ n ≤ N, x ∈ seen n := by
  obtain ⟨t, cover⟩ := compact.elim_finite_subcover seen finiteWitness
    (fun x hx => Set.mem_iUnion.mpr (eventual x hx))
  refine ⟨t.sup id, fun x hx => ?_⟩
  obtain ⟨n, hn⟩ := Set.mem_iUnion.mp (cover hx)
  obtain ⟨ht, h⟩ := Set.mem_iUnion.mp hn
  exact ⟨n, Finset.le_sup (f := id) ht, h⟩

/-- For each finite horizon N, collect the disjoint FIRST paid
confirmations through N. All accepted addresses have odd endpoint
difference. Once the cover is complete their mass must equal the
original probability q, without conditioning on a selected time. -/
theorem later_odd_receipt {X : Type} [TopologicalSpace X] {S : Set X}
    (compact : IsCompact S) (seen : ℕ → Set X)
    (finiteWitness : ∀ n, IsOpen (seen n))
    (eventual : ∀ x ∈ S, ∃ n, x ∈ seen n)
    {p a q : ℝ} (hp : 0 < p) (gold : p+p^2 = 1) (root : a^2 = p)
    (cells paths : ℕ → ℕ)
    (sign power : ∀ n, Fin (cells n) → Fin (paths n) → ℤ)
    (kept : ∀ N, (∀ x ∈ S, ∃ n ≤ N, x ∈ seen n) →
        (∑ i, (a * ∑ j, (sign N i j : ℝ)*p^(power N i j))^2) = q) :
    q ≠ 1 := by
  obtain ⟨N, h⟩ := finite_receipt_bound compact seen finiteWitness eventual
  rw [← kept N h]
  exact odd_paid_paths_ne_one hp gold root (sign N) (power N)

/-- Stopping at the first A instead leaves B^n after n attempts.
Every finite successful leaf has odd exponent, yet the limiting
mass is one. Thus almost sure availability would be too weak. -/
theorem first_A_tail {p : ℝ} (gold : p+p^2 = 1) (n : ℕ) :
    (∑ k ∈ Finset.range n, p^(2*k+1)) + p^(2*n) = 1 := by
  induction n with
  | zero => simp
  | succ n ih =>
    rw [Finset.sum_range_succ, Nat.mul_succ, pow_add p (2*n) 2, pow_succ]
    linear_combination ih + p^(2*n) * gold

#print axioms finite_receipt_bound
#print axioms later_odd_receipt
#print axioms first_A_tail

/-- A common old end of the two orders needs no relative phase
calibration between different tariffs. The two return amplitudes
are the same diagonal entry before the reversal of the old frame. -/
theorem old_order_diagonal {ι : Type} [Fintype ι] (K : ι → ι → ℝ) (x : ι → ℝ) :
    (∑ i, ∑ j, x i * K i j * x j) = ∑ i, ∑ j, x i * K j i * x j := by
  rw [Finset.sum_comm]
  exact Finset.sum_congr rfl fun i _ => Finset.sum_congr rfl fun j _ => by ring

/-- At a common old letter the two port amplitudes are (1,0) or
(2ap,p³), up to the common diagonal entry. The same two numbers
are the medium components with the original price. -/
theorem two_return_ports {a p : ℝ} (gold : p+p^2 = 1) (root : a^2 = p) :
    a*a+p*p = 1 ∧ a*p-p*a = 0 ∧ a*p+p*a = 2*a*p ∧
    a*a-p*p = p^3 ∧ (2*a*p)^2 + (p^3)^2 = 1 := by
  have gap : a*a-p*p = p^3 := by
    linear_combination root - p*gold
  have total : a*a+p*p = 1 := by nlinarith
  refine ⟨total, by ring, by ring, gap, ?_⟩
  rw [← gap]
  linear_combination (a*a+p*p+1)*total

/-- The two ports write opposite bits. For the changed part (x,y)
on the chosen tape the two readings are complementary projections.
The unchanged blank drops out. Other registers can be arbitrary. -/
theorem one_tape_error {a p : ℝ} (gold : p+p^2 = 1) (root : a^2 = p)
    (c x y r : ℝ) :
    (c*(-p*(a*r-x)+a*(p*r-y))*p^3)^2 +
      (c*(a*x+p*y)*p^3)^2 = p^6*c^2*(x^2+y^2) := by
  have unit : a^2+p^2=1 := by linarith
  linear_combination p^6*c^2*(x^2+y^2)*unit

/-- Aggregate incoherently over the retained old letters and the
unread levels. No assumption on the colour at any issue time. -/
theorem one_tape_zero {ι : Type} [Fintype ι] {a p c : ℝ}
    (hp : 0 < p) (hc : c ≠ 0) (gold : p+p^2 = 1) (root : a^2 = p)
    (x y r : ι → ℝ)
    (noFalse : (∑ i, ((c*(-p*(a*r i-x i)+a*(p*r i-y i))*p^3)^2 +
      (c*(a*x i+p*y i)*p^3)^2)) = 0) :
    ∀ i, x i = 0 ∧ y i = 0 := by
  simp_rw [one_tape_error gold root] at noFalse
  rw [← Finset.mul_sum] at noFalse
  have h := (mul_eq_zero.mp noFalse).resolve_left (by positivity)
  intro i
  have le := Finset.single_le_sum
    (f := fun j => x j ^ 2 + y j ^ 2) (fun _ _ => by positivity) (Finset.mem_univ i)
  rw [h] at le
  constructor <;> nlinarith [sq_nonneg (x i), sq_nonneg (y i)]

#print axioms old_order_diagonal
#print axioms two_return_ports
#print axioms one_tape_error
#print axioms one_tape_zero

/-- A finite signed reader has entries in Z[a], a²=p.
Coefficients of even powers lie in the following subring. -/
private def inPair (p x : ℝ) : Prop := ∃ i j : ℤ, x = i + j*p

private theorem inPair_sub {p x y : ℝ} (hx : inPair p x) (hy : inPair p y) :
    inPair p (x-y) := by
  obtain ⟨i,j,rfl⟩ := hx
  obtain ⟨k,l,rfl⟩ := hy
  exact ⟨i-k,j-l,by push_cast; ring⟩

private theorem inPair_mul {p x y : ℝ} (gold : p+p^2=1)
    (hx : inPair p x) (hy : inPair p y) : inPair p (x*y) := by
  obtain ⟨i,j,rfl⟩ := hx
  obtain ⟨k,l,rfl⟩ := hy
  refine ⟨i*k+j*l,i*l+j*k-j*l,?_⟩
  push_cast
  linear_combination j*l*gold

/-- If a quadratic integer is invertible even after adjoining a,
its norm over the integers must divide one. -/
theorem price_unit {p a : ℝ} (gold : p+p^2=1) (irr : Irrational p) (root : a^2=p)
    (u v b d e f : ℤ)
    (inv : ((u : ℝ)+v*p) * ((b : ℝ)+d*p + a*((e : ℝ)+f*p)) = 1) :
    u*(u-v)-v^2 ∣ (1 : ℤ) := by
  let t := (u : ℝ) + v*p
  let x := (b : ℝ) + d*p
  let y := (e : ℝ) + f*p
  have ht : inPair p t := ⟨u,v,rfl⟩
  have hx : inPair p x := ⟨b,d,rfl⟩
  have hy : inPair p y := ⟨e,f,rfl⟩
  have htwo : inPair p 2 := ⟨2,0,by norm_num⟩
  have hbase : inPair p p := ⟨0,1,by norm_num⟩
  have pair := inPair_sub (inPair_mul gold htwo hx) (inPair_mul gold ht
    (inPair_sub (inPair_mul gold hx hx)
      (inPair_mul gold hbase (inPair_mul gold hy hy))))
  obtain ⟨i,j,ij⟩ := pair
  have iden : t * ((i : ℝ)+j*p) = 1 := by
    rw [← ij]
    change t * (x+a*y) = 1 at inv
    linear_combination (1-t*(x-a*y))*inv - t^2*y^2*root
  let A := u*i+v*j
  let B := u*j+v*i-v*j
  have eq : (A : ℝ) + B*p = 1 := by
    unfold A B
    push_cast
    unfold t at iden
    linear_combination iden - v*j*gold
  have bz : B = 0 := by
    by_contra ne
    apply irr.ne_rational (1-A) B
    rw [eq_div_iff (by exact_mod_cast ne : (B : ℝ) ≠ 0)]
    push_cast
    linarith
  rw [bz,Int.cast_zero,zero_mul,add_zero] at eq
  have ao : A = 1 := by exact_mod_cast eq
  refine ⟨i*(i-j)-j^2, ?_⟩
  calc
    (1:ℤ) = A*(A-B)-B^2 := by rw [ao,bz]; norm_num
    _ = _ := by unfold A B; ring

/-- A reader which fixes the first column and kills the second
forces an inverse to the *unconditional* branch weight. Its basis,
implementation and price are free to depend on the current device. -/
theorem old_bit_inverse {p x y r s b : ℝ}
    (unit : x^2+y^2=1) (undo : p^6*b=1)
    (yes : r*(p^3*x)+s*y = p^3*x) (no : -r*y+s*(p^3*x) = 0) :
    ((p^3*x)^2+y^2)*(1+(b-1)*r) = 1 := by
  linear_combination (b-1)*(p^3*x)*yes - (b-1)*y*no + x^2*undo + unit

/-- After the trigger, even a new reader with all four coefficients
free cannot make a nonunit weight exactly readable. -/
theorem no_exact_old_reader {p a x y r s : ℝ}
    (gold : p+p^2=1) (irr : Irrational p) (root : a^2=p)
    (unit : x^2+y^2=1) (u v : ℤ)
    (weight : (p^3*x)^2+y^2 = (u : ℝ)+v*p)
    (bad : ¬ u*(u-v)-v^2 ∣ (1 : ℤ))
    (paid : ∃ b d e f : ℤ, r = (b : ℝ)+d*p+a*((e : ℝ)+f*p))
    (yes : r*(p^3*x)+s*y = p^3*x) (no : -r*y+s*(p^3*x) = 0) : False := by
  have undo : p^6*(13+8*p) = 1 := by
    have eq : (1+p)^6 = 13+8*p := by
      linear_combination (p^4+5*p^3+11*p^2+14*p+12)*gold
    rw [← eq, ← mul_pow, show p*(1+p)=1 by linarith, one_pow]
  have inv := old_bit_inverse unit undo yes no
  obtain ⟨b,d,e,f,pr⟩ := paid
  apply bad
  apply price_unit gold irr root u v (1+12*b+8*d) (8*b+4*d) (12*e+8*f) (8*e+4*f)
  rw [← weight, ← inv]
  congr 1
  rw [pr]
  push_cast
  linear_combination -8*(d+a*f)*gold

#print axioms no_exact_old_reader
#print axioms price_unit
#print axioms old_bit_inverse

/-- Cutoff for a changed old letter. m is the changed mass in its
four tape cells. z is the mass in the two off-diagonal cells after
the inverse preparation. c2 is the squared diagonal of K. -/
theorem joint_alarm_lower {p m z c2 : ℝ}
    (hp : 0 < p) (gold : p+p^2=1) (hg : p^6 ≤ c2) (hz : z ≤ m)
    (changed : (m = 1 ∧ z = 0) ∨ (p^4 ≤ m ∧ 2*p^9 ≤ z)) :
    p^12 ≤ p^6 * (2*z + c2*(m-z)) := by
  have half : 1/2 < p := by nlinarith
  have small : 2*p^2 < 1 := by linarith
  have unit : p^6 + 4*p^3 = 1 := by
    linear_combination (p^4-p^3+2*p^2+p+1)*gold
  have non : 0 < 2-p^6 := by linarith [pow_pos hp 3]
  have cmp : p^6*(m-z) ≤ c2*(m-z) :=
    mul_le_mul_of_nonneg_right hg (sub_nonneg.mpr hz)
  rw [show p^12 = p^6*p^6 by ring]
  apply mul_le_mul_of_nonneg_left _ (by positivity)
  rcases changed with ⟨rfl,rfl⟩ | ⟨hm,hd⟩
  · linarith
  have hlow : 1 < p^4+2*(2-p^6)*p^3 := by
    have h3 : 0 < 1-2*p^3 := by linarith [pow_pos hp 6]
    linarith [mul_pos (pow_pos hp 4) (sub_pos.mpr small), mul_pos (pow_pos hp 6) h3]
  calc
    p^6 ≤ p^6*(p^4+2*(2-p^6)*p^3) := le_mul_of_one_le_right (by positivity) hlow.le
    _ = p^6*p^4 + (2-p^6)*(2*p^9) := by ring
    _ ≤ p^6*m + (2-p^6)*z := add_le_add
      (mul_le_mul_of_nonneg_left hm (by positivity)) (mul_le_mul_of_nonneg_left hd non.le)
    _ ≤ 2*z + c2*(m-z) := by linarith

/-- The readout error is an explicit extra assumption. -/
theorem joint_alarm_cut {p q estimate : ℝ}
    (hp : 0 < p) (gold : p+p^2=1)
    (alt : q = 0 ∨ p^14 ≤ q) (err : |estimate-q| ≤ p^16) :
    estimate < p^14/2 ↔ q=0 := by
  have half : 1/2 < p := by nlinarith
  have margin : 2*p^16 < p^14 := by
    linarith [mul_pos (pow_pos hp 14) (show 0 < 1-2*p^2 by linarith)]
  obtain ⟨lo,hi⟩ := abs_le.mp err
  constructor
  · intro small
    exact alt.resolve_right (by linarith)
  · intro h
    linarith

#print axioms joint_alarm_lower
#print axioms joint_alarm_cut

/-- §95, converse obstruction. An all-even finite receipt cannot
carry the ordinary probability 4p³, even with a retuned reader.
The constant coefficient of each squared amplitude is nonnegative. -/
theorem even_receipt_ne_change {ι : Type} [Fintype ι] {p : ℝ}
    (gold : p+p^2=1) (irr : Irrational p) (x y : ι → ℤ) :
    ∑ i, ((x i : ℝ) + y i*p)^2 ≠ 4*p^3 := by
  let A (i : ι) : ℤ := x i ^ 2 + y i ^ 2
  let B (i : ι) : ℤ := 2*x i*y i - y i ^ 2
  have step (i : ι) :
      ((x i : ℝ)+y i*p)^2 = (A i : ℝ) + B i*p := by
    unfold A B
    push_cast
    linear_combination (y i : ℝ)^2*gold
  have q : 4*p^3 = -4+8*p := by
    linear_combination 4*(p-1)*gold
  have pos : 0 ≤ ((∑ i, A i : ℤ) : ℝ) := by
    rw [Int.cast_sum]
    refine Finset.sum_nonneg fun i _ => ?_
    unfold A
    push_cast
    positivity
  intro eq
  simp_rw [step] at eq
  rw [Finset.sum_add_distrib, ← Finset.sum_mul, ← Int.cast_sum, ← Int.cast_sum, q] at eq
  have ne : (8 : ℝ) - ((∑ i, B i : ℤ) : ℝ) ≠ 0 := by
    intro h
    linarith [congrArg (fun z : ℝ => z*p) h]
  apply irr.ne_rational (4 + ∑ i, A i) (8 - ∑ i, B i)
  rw [eq_div_iff (by push_cast at ne ⊢; exact ne)]
  push_cast at eq ⊢
  linarith

#print axioms even_receipt_ne_change

end D0PaidReturn
