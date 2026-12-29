import ArchiveReadiness
import Mathlib.Tactic.FinCases
import Mathlib.Data.Fintype.Sum

/-!
Memory in the single comparison of ONE_COMPARISON_RU.md. A state has a
residual relation on all pairs of unread tails. Only its FOUR corner
values are needed to separate the five compulsory classes. A second
test distinguishes the phases of a deterministic controller within
each contact class. No estimates on the number of microscopic states
or on the physical price of a register are assumed. The final section
uses bounded writes, separation under perturbations, and finite tests
to propagate a command rule to every finite run at a smaller tolerance.
-/

namespace D0.ComparisonMemory
open D0.Condensed.Records

noncomputable section

abbrev Pattern := Bool × Bool × Bool × Bool

open scoped Classical in
def corners (R : History → History → Prop) : Pattern :=
  (decide (R allA allA), decide (R allA allB),
   decide (R allB allA), decide (R allB allB))

def pending : Fin 3 → History → History → Prop :=
  ![fun s t => z s = z t, fun s t => z (put true s) = z t,
    fun s t => z (put false s) = z t]

def contact (a : Bool) (s t : History) : Prop :=
  if a then z s = 1 ∧ z t = 0 else z s = 0 ∧ z t = 1

/-- The normalized first disagreement is PA versus PB.
Its only possible equal value is the common endpoint. -/
theorem meet (s t : History) :
    z (put true s) = z (put false t) ↔ contact true s t := by
  simp only [z_A, z_B, contact, if_true]
  constructor
  · intro eq
    have l := mul_le_of_le_one_right r_pos.le (z_le_one s)
    have nonneg := mul_nonneg (sq_nonneg r) (z_nonneg t)
    have right : r^2 * z t = 0 := by linarith
    exact ⟨mul_left_cancel₀ r_pos.ne' (by linarith),
      (mul_eq_zero.mp right).resolve_left (pow_ne_zero 2 r_pos.ne')⟩
  · rintro ⟨a,b⟩
    rw [a,b]
    ring

private def shape : Fin 3 ⊕ Bool → Pattern
  | .inl i => ![(true,false,false,true), (true,false,false,false),
      (false,false,false,true)] i
  | .inr true => (false,false,true,false)
  | .inr false => (false,true,false,false)

theorem first_three (i : Fin 3) :
    corners (pending i) = shape (.inl i) := by
  have a : z (put true allA) = 0 := by rw [z_A, z_allA, mul_zero]
  have b : z (put true allB) = r := by rw [z_A, z_allB, mul_one]
  have c : z (put false allA) = r := by rw [z_B, z_allA, mul_zero, add_zero]
  have d : z (put false allB) = 1 := by rw [z_B, z_allB, mul_one, r_law]
  have nz := r_pos.ne'
  have no := r_lt.ne
  generalize r = p at b c nz no
  fin_cases i <;> simp [corners, pending, shape, -z_A, -z_B, a, b, c, d, nz, no]

theorem last_two (a : Bool) :
    corners (contact a) = shape (.inr a) := by
  cases a <;> simp [contact, corners, shape]

private theorem unique_shape : Function.Injective shape := by
  intro i j
  rcases i with i|a <;> rcases j with j|b
  · fin_cases i <;> fin_cases j <;> decide
  · fin_cases i <;> cases b <;> decide
  · cases a <;> fin_cases j <;> decide
  · cases a <;> cases b <;> decide

variable {Q : Type*}

/-- These are actual reachable states of the controller. The hypotheses
only need the residual tests on four constant pairs of tails. -/
theorem capacity [Fintype Q] (R : Q → History → History → Prop)
    (p : Fin 3 → Q) (hp : ∀ i, corners (R (p i)) = corners (pending i))
    {n : ℕ} (f : Bool → Fin n → Q)
    (hf : ∀ a k, corners (R (f a k)) = corners (contact a))
    (distinct : ∀ a, Function.Injective (f a)) :
    3 + 2*n ≤ Fintype.card Q := by
  let lab : Fin 3 ⊕ (Bool × Fin n) → Fin 3 ⊕ Bool :=
    Sum.elim Sum.inl (fun z => Sum.inr z.1)
  let enc : Fin 3 ⊕ (Bool × Fin n) → Q := Sum.elim p (fun z => f z.1 z.2)
  have profile (x) : corners (R (enc x)) = shape (lab x) := by
    rcases x with i|⟨a,k⟩
    · exact (hp i).trans (first_three i)
    · exact (hf a k).trans (last_two a)
  have inj : Function.Injective enc := by
    intro i j eq
    have same := unique_shape ((profile i).symm.trans
      ((congrArg (fun q => corners (R q)) eq).trans (profile j)))
    rcases i with i|⟨a,k⟩ <;> rcases j with j|⟨b,l⟩ <;> simp [lab] at same
    · rw [same]
    · subst b
      rw [distinct a (show f a k = f a l from eq)]
  simpa using Fintype.card_le_of_injective enc inj

/-- Each contact orientation requires at least one state for each input.
Swapping the original lines, if needed, makes the first read be on line 1. -/
theorem seven [Fintype Q] (R : Q → History → History → Prop)
    (p : Fin 3 → Q) (hp : ∀ i, corners (R (p i)) = corners (pending i))
    (f : Bool → Fin 2 → Q) (hf : ∀ a k, corners (R (f a k)) = corners (contact a))
    (line : Q → Fin 2) (hl : ∀ a k, line (f a k) = k) :
    7 ≤ Fintype.card Q :=
  capacity R p hp f hf (fun a => Function.LeftInverse.injective (hl a))

/-- On a true touching pair the remaining letters are always B and A.
The choice of the next state is deterministic. Balance increases by two
for a left read or a wasted tick, decreases by one for a right read.
This is the change in (left length - right length + 2 * wastes). -/
structure Run (Q : Type*) where
  q : ℕ → Q
  next : Q → Q
  step : ∀ n, q (n+1) = next (q n)
  w : Q → ℤ
  letters : ∀ a, w a = 2 ∨ w a = -1
  b : ℕ → ℤ
  change : ∀ n, b (n+1) = b n + w (q n)
  bound : ℕ
  low : ∀ n, -(bound : ℤ) ≤ b n
  high : ∀ n, b n ≤ (bound : ℤ)

theorem Run.no_two (a : Run Q) (n : ℕ) : a.q n ≠ a.q (n+2) := by
  intro e
  let v := a.w (a.q n) + a.w (a.q (n+1))
  have jump (k : ℕ) : a.q (n+2*k) = a.q n ∧
      a.b (n+2*k) = a.b n + (k : ℤ)*v := by
    induction k with
    | zero => simp
    | succ k ih =>
      rw [show n+2*(k+1) = n+2*k+1+1 by omega]
      have u : a.q (n+2*k+1) = a.q (n+1) := by rw [a.step, ih.1, ← a.step]
      constructor
      · rw [a.step, u, ← a.step]
        exact e.symm
      · rw [a.change, a.change, u, ih.2, ih.1, Nat.cast_succ]
        dsimp [v]
        ring
  let k := a.bound+a.bound+1
  have up := a.high (n+2*k)
  have down := a.low (n+2*k)
  rw [(jump k).2] at up down
  have base := a.low n
  have top := a.high n
  dsimp [k,v] at up down
  rcases a.letters (a.q n) with e0|e0 <;> rcases a.letters (a.q (n+1)) with e1|e1 <;>
    rw [e0,e1] at up down <;> omega

theorem Run.three (a : Run Q) : Function.Injective (fun i : Fin 3 => a.q i.val) := by
  have one (n : ℕ) : a.q n ≠ a.q (n+1) := by
    intro eq
    apply a.no_two n
    exact eq.trans ((a.step n).trans ((congrArg a.next eq).trans (a.step (n+1)).symm))
  have h01 := one 0
  have h12 := one 1
  have h02 := a.no_two 0
  intro i j
  fin_cases i <;> fin_cases j <;>
    simp [h01, h12, h02, Ne.symm h01, Ne.symm h12, Ne.symm h02]

theorem nine [Fintype Q] (R : Q → History → History → Prop)
    (p : Fin 3 → Q) (hp : ∀ i, corners (R (p i)) = corners (pending i))
    (a : Bool → Run Q)
    (hf : ∀ e k, corners (R ((a e).q k)) = corners (contact e)) :
    9 ≤ Fintype.card Q :=
  capacity R p hp (fun e (i : Fin 3) => (a e).q i.val)
    (fun e i => hf e i.val) (fun e => (a e).three)

namespace Agenda

/-- Index n corresponds to precision H=n+1. d n = K_H - 2H. The two
adversarial necessary conditions are proved in ONE_COMPARISON_RU §3.
The two three-letter orders in §5b realize the efficient profiles. -/
def Admits (d : ℕ → ℕ) : Prop :=
  (∀ n, 3 ≤ d n) ∧ (∀ n, d (n+1) = 3 → 5 ≤ d n)

def Independent (f : ℕ → ℕ) : Prop :=
  (∀ n, f n + f (n+1) ≤ 1) ∧ f 0 + f 1 = 1

def bill (f : ℕ → ℕ) (n : ℕ) : ℕ := 4 + f (n+1) - f n

def Efficient (d : ℕ → ℕ) : Prop :=
  Admits d ∧ ∀ e, Admits e → (∀ n, e n ≤ d n) → e = d

def priority (d : ℕ → ℕ) : ℕ → ℕ
  | 0 => if d 1 = 3 then 0 else 1
  | n+1 => if d (n+1) = 3 then 1 else 0

theorem project {d} (h : Admits d) :
    Independent (priority d) ∧ ∀ n, bill (priority d) n ≤ d n := by
  obtain ⟨lb,prev⟩ := h
  constructor
  · constructor
    · intro n
      cases n with
      | zero => simp [priority]; split <;> decide
      | succ n =>
        have := prev (n+1)
        simp only [priority]
        split_ifs <;> omega
    · simp [priority]; split <;> decide
  · intro n
    have a := lb n
    have b := prev n
    unfold bill
    cases n <;> simp only [priority] at * <;> split_ifs <;> omega

theorem exact_frontier (d : ℕ → ℕ) :
    Efficient d ↔ ∃ f, Independent f ∧ d = bill f := by
  constructor
  · rintro ⟨hd,minimal⟩
    obtain ⟨hf,le⟩ := project hd
    refine ⟨priority d,hf,(minimal _ ?_ le).symm⟩
    constructor
    · intro n
      have := hf.1 n
      unfold bill
      omega
    · intro n
      have hnow := hf.1 n
      have hnext := hf.1 (n+1)
      unfold bill
      omega
  · rintro ⟨f,⟨h,first⟩,rfl⟩
    constructor
    · constructor
      · intro n
        have := h n
        unfold bill
        omega
      · intro n
        have hn := h n
        have hn' := h (n+1)
        unfold bill
        omega
    · rintro e ⟨floor,trade⟩ le
      funext n
      apply le_antisymm (le n)
      have lo := floor n
      have now := h n
      by_cases fast : f (n+1) = 1
      · have u := h (n+1)
        have v := le (n+1)
        have follow := trade n
        have base := floor (n+1)
        unfold bill at *
        omega
      cases n with
      | zero =>
        change f 1 ≠ 1 at fast
        change 4 + f 1 - f 0 ≤ _
        omega
      | succ n =>
        have u := le n
        have v := floor (n+1)
        have w := trade n
        have := h n
        unfold bill at *
        omega

theorem cancellation (f : ℕ → ℕ) (h : Independent f) (n : ℕ) :
    (∑ j ∈ Finset.range n, bill f j) + f 0 = 4*n + f n := by
  induction n with
  | zero => simp
  | succ n ih =>
    rw [Finset.sum_range_succ]
    have := h.1 n
    have eq : bill f n = 4 + f (n+1) - f n := rfl
    omega

end Agenda

namespace Register

/-- r is the error radius under test. After indexing the nine labels
    by the rounding grid, nominal writes have these ranges. -/
abbrev Layers := ℕ → ℕ → ℝ → Prop

structure Tested (E : Layers) (k : ℕ) (r L : ℝ) : Prop where
  starts : ∀ i, i < 9 → ∃ x, E 0 i x
  nested : ∀ {s t i x}, s ≤ t → E s i x → E t i x
  bound : ∀ {i x}, i < 9 → E k i x →
    0 ≤ x ∧ x ≤ L ∧ 2 * (i : ℝ) * r ≤ x ∧ x ≤ 2 * ((i : ℝ) + 1) * r
  gap : ∀ {i j x y}, i < 9 → j < 9 → i ≠ j → E k i x → E k j y → 2*r < |x - y|

variable {E : Layers} {k : ℕ} {r L d : ℝ}

/-- Removing the eight compulsory gaps preserves strict order of labels. -/
theorem order (h : Tested E k r L) {i j : ℕ} {x y : ℝ}
    (hij : i < j) (hj : j < 9) (hx : E k i x) (hy : E k j y) :
    x - 2 * (i : ℝ) * r < y - 2 * (j : ℝ) * r := by
  induction j generalizing y with
  | zero => omega
  | succ j ih =>
    obtain ⟨z, hz, prev⟩ : ∃ z, E k j z ∧
        x - 2 * (i : ℝ) * r ≤ z - 2 * (j : ℝ) * r := by
      by_cases he : i = j
      · subst i
        exact ⟨x, hx, le_rfl⟩
      obtain ⟨z, hz⟩ := h.starts j (by omega)
      have hz' := h.nested (Nat.zero_le k) hz
      exact ⟨z, hz', (ih (by omega) (by omega) hz').le⟩
    have top := (h.bound (by omega) hz).2.2.2
    have bot := (h.bound hj hy).2.2.1
    have sep := h.gap (by omega) hj (by omega) hz hy
    rw [Nat.cast_succ] at bot ⊢
    rw [abs_of_nonpos (show z - y ≤ 0 by linarith)] at sep
    linarith

/-- Translate each label by its index times (2r - d). -/
def code (r d : ℝ) (i : ℕ) (x : ℝ) : ℝ := x - 2 * (i : ℝ) * r + (i : ℝ)*d

theorem apart (h : Tested E k r L) (hd : 0 < d) {i j : ℕ} {x y : ℝ}
    (hij : i < j) (hj : j < 9) (hx : E k i x) (hy : E k j y) :
    code r d i x + d < code r d j y := by
  have ij : (i : ℝ) + 1 ≤ (j : ℝ) := by
    rw [← Nat.cast_succ]
    exact Nat.cast_le.mpr hij
  unfold code
  linarith [mul_le_mul_of_nonneg_right ij hd.le, order h hij hj hx hy]

theorem within (h : Tested E k r L) (hd : 0 < d)
    (size : L ≤ 16*r + (k : ℝ)*d) {i : ℕ} {x : ℝ}
    (hi : i < 9) (hx : E k i x) :
    0 ≤ code r d i x ∧ code r d i x ≤ ((8 + k : ℕ) : ℝ)*d := by
  have b := h.bound hi hx
  unfold code
  constructor
  · exact add_nonneg (sub_nonneg.mpr b.2.2.1) (mul_nonneg (Nat.cast_nonneg _) hd.le)
  have ud : (i : ℝ)*d ≤ (8 : ℝ)*d := by
    have t : (i : ℝ) ≤ (8 : ℝ) := by exact_mod_cast (show i ≤ 8 by omega)
    exact mul_le_mul_of_nonneg_right t hd.le
  have top : x - 2*(i : ℝ)*r ≤ L - 16*r := by
    by_cases he : i = 8
    · subst i
      norm_num
      linarith [b.2.1]
    obtain ⟨y, hy⟩ := h.starts 8 (by decide)
    have hy' := h.nested (Nat.zero_le k) hy
    have a := order h (show i < 8 by omega) (by decide) hx hy'
    norm_num at a
    linarith [(h.bound (by decide) hy').2.1]
  push_cast
  linarith

def Bin (d : ℝ) (n : ℕ) (w : ℝ) : Prop := (n : ℝ)*d ≤ w ∧ w ≤ (n : ℝ)*d + d

theorem bin_exists {n : ℕ} {w : ℝ} (hn : 0 < n)
    (hw : 0 ≤ w) (hu : w ≤ (n : ℝ)*d) : ∃ a : Fin n, Bin d a.val w := by
  induction n with
  | zero => omega
  | succ n ih =>
    rw [Nat.cast_succ] at hu
    by_cases hl : (n : ℝ)*d ≤ w
    · exact ⟨⟨n, by omega⟩, hl, show w ≤ (n : ℝ)*d+d by linarith⟩
    have hn' : 0 < n := by
      by_contra! h
      have : n = 0 := by omega
      subst n
      simp at hl
      linarith
    obtain ⟨a, ha⟩ := ih hn' (le_of_not_ge hl)
    exact ⟨⟨a.val, by omega⟩, ha⟩

/-- If every allowed corruption of a tested write identifies the same
    projected row, two different rows cannot share even one later reading. -/
theorem ofResponses (f : ℝ → ℕ)
    (starts : ∀ i, i < 9 → ∃ x, E 0 i x)
    (nested : ∀ {s t i x}, s ≤ t → E s i x → E t i x)
    (size : L ≤ 18*r)
    (writes : ∀ {i x}, i < 9 → E k i x → 0 ≤ x ∧ x ≤ L)
    (grid : ∀ i : ℕ, i < 9 → f ((2*(i : ℝ) + 1)*r) = i)
    (repeatable : ∀ {i x}, i < 9 → E k i x → ∀ a, |a-x| ≤ r → f a = i) :
    Tested E k r L := by
  refine ⟨starts, nested, ?_, ?_⟩
  · intro i x hi hx
    obtain ⟨lo, up⟩ := writes hi hx
    have u : x ≤ (↑(9 : ℕ) : ℝ) * (2*r) := by
      push_cast
      linarith
    obtain ⟨j, hj, hj'⟩ := bin_exists (by decide) lo u
    have he : j.val = i := (grid j.val j.isLt).symm.trans
      (repeatable hi hx _ (abs_le.mpr (by constructor <;> linarith)))
    rw [he] at hj hj'
    exact ⟨lo, up, by linarith, by linarith⟩
  · intro i j x y hi hj ne hx hy
    by_contra! fail
    obtain ⟨l, u⟩ := abs_le.mp fail
    have a := repeatable hi hx ((x+y)/2) (abs_le.mpr (by constructor <;> linarith))
    have b := repeatable hj hy ((x+y)/2) (abs_le.mpr (by constructor <;> linarith))
    exact ne (a.symm.trans b)

#print axioms ofResponses

theorem same_bin (h : Tested E k r L) (hd : 0 < d) {i j n : ℕ} {x y : ℝ}
    (hi : i < 9) (hj : j < 9) (hx : E k i x) (hy : E k j y)
    (a : Bin d n (code r d i x)) (b : Bin d n (code r d j y)) :
    i = j ∧ |x-y| ≤ d := by
  obtain ⟨al, au⟩ := a
  obtain ⟨bl, bu⟩ := b
  rcases lt_trichotomy i j with lt | eq | gt
  · linarith [apart h hd lt hj hx hy]
  · subst j
    unfold code at *
    exact ⟨rfl, abs_le.mpr (by constructor <;> linarith)⟩
  · linarith [apart h hd gt hi hy hx]

/-- After testing k more commands from every access prefix, some
    consecutive levels cover one another within d, for every label. -/
theorem stable (h : Tested E k r L) (hd : 0 < d)
    (size : L ≤ 16*r + (k : ℝ)*d) :
    ∃ t < k, ∀ i, i < 9 → ∀ x, E (t+1) i x → ∃ y, E t i y ∧ |x-y| ≤ d := by
  classical
  let S (t : ℕ) := Finset.univ.filter (fun a : Fin (8+k) =>
    ∃ x, ∃ i < 9, E t i x ∧ Bin d a.val (code r d i x))
  have slots (t : ℕ) (ht : t ≤ k) (i : ℕ) (hi : i < 9)
      (x : ℝ) (hx : E t i x) :
      ∃ a : ↥(S t), Bin d a.val.val (code r d i x) := by
    have w := within h hd size hi (h.nested ht hx)
    obtain ⟨a, ha⟩ := bin_exists (by omega) w.1 w.2
    have mem : a ∈ S t :=
      Finset.mem_filter.mpr ⟨Finset.mem_univ _, x, i, hi, hx, ha⟩
    exact ⟨⟨a, mem⟩, ha⟩
  have start : 9 ≤ (S 0).card := by
    have pick (i : Fin 9) : ∃ a : ↥(S 0), ∃ x, E 0 i.val x ∧
        Bin d a.val.val (code r d i.val x) := by
      obtain ⟨x, hx⟩ := h.starts i.val i.isLt
      obtain ⟨a, ha⟩ := slots 0 (Nat.zero_le k) i.val i.isLt x hx
      exact ⟨a, x, hx, ha⟩
    let f (i : Fin 9) := Classical.choose (pick i)
    have inj : Function.Injective f := by
      intro i j eq
      obtain ⟨x, hx, ax⟩ := Classical.choose_spec (pick i)
      obtain ⟨y, hy, ay⟩ := Classical.choose_spec (pick j)
      change Bin d (f i).val.val _ at ax
      rw [eq] at ax
      exact Fin.ext (same_bin h hd i.isLt j.isLt
        (h.nested (Nat.zero_le k) hx) (h.nested (Nat.zero_le k) hy) ax ay).1
    simpa only [Fintype.card_fin, Fintype.card_coe] using
      Fintype.card_le_of_injective f inj
  have step (t : ℕ) : S t ⊆ S (t+1) := by
    intro a ha
    obtain ⟨_, x, i, hi, hx, b⟩ := Finset.mem_filter.mp ha
    exact Finset.mem_filter.mpr
      ⟨Finset.mem_univ _, x, i, hi, h.nested (Nat.le_succ t) hx, b⟩
  have repeats : ∃ t < k, S t = S (t+1) := by
    by_contra! fail
    have growth (t : ℕ) (ht : t ≤ k) : 9 + t ≤ (S t).card := by
      induction t with
      | zero => exact start
      | succ t ih =>
        have up := Finset.card_lt_card (show S t ⊂ S (t+1) from
          ⟨step t, fun rev => fail t ht (Finset.Subset.antisymm (step t) rev)⟩)
        have := ih (by omega)
        omega
    have bound := Finset.card_le_univ (S k)
    rw [Fintype.card_fin] at bound
    have := growth k le_rfl
    omega
  obtain ⟨t, ht, eq⟩ := repeats
  refine ⟨t, ht, ?_⟩
  intro i hi x hx
  obtain ⟨a, ax⟩ := slots (t+1) ht i hi x hx
  have old : a.val ∈ S t := eq.symm ▸ a.property
  obtain ⟨_, y, j, hj, hy, ay⟩ := Finset.mem_filter.mp old
  have match' := same_bin h hd hi hj (h.nested ht hx) (h.nested ht.le hy) ax ay
  exact ⟨y, match'.1.symm ▸ hy, match'.2⟩

/-- The test of a row controls all earlier accesses, including their
    perturbed writes. Keep the last command of a finite run, even if
    its answer terminates the comparison. -/
theorem continuation (h : Tested E k r L) {η : ℝ} (margin : η < r)
    (size : L ≤ 16*r + (k : ℝ)*(r-η))
    {N : ℕ} (q : ℕ → ℕ) (w readout : ℕ → ℝ) (ok : ℕ → Prop)
    (start : E 0 (q 0) (w 0))
    (labels : ∀ n < N, q n < 9)
    (err : ∀ n < N, |readout n - w n| ≤ η)
    (row : ∀ n < N, ∀ s < k, ∀ y, E s (q n) y → |readout n - y| ≤ r →
      ok n ∧ (n+1 < N → E (s+1) (q (n+1)) (w (n+1)))) :
    ∀ n < N, ok n := by
  obtain ⟨t, ht, close⟩ := stable h (sub_pos.mpr margin) size
  have step (n : ℕ) (hn : n < N) (wrote : E (t+1) (q n) (w n)) :
      ok n ∧ (n+1 < N → E (t+1) (q (n+1)) (w (n+1))) := by
    obtain ⟨y, hy, dxy⟩ := close (q n) (labels n hn) (w n) wrote
    apply row n hn t ht y hy
    linarith [err n hn, abs_sub_le (readout n) (w n) y]
  have loop (n : ℕ) (hn : n < N) : E (t+1) (q n) (w n) := by
    induction n with
    | zero => exact h.nested (Nat.zero_le _) start
    | succ n ih =>
      have prev : n < N := by omega
      exact (step n prev (ih prev)).2 hn
  exact fun n hn => (step n hn (loop n hn)).1

theorem interval (h : Tested E 2 r L) (hr : 0 < r) (size : L ≤ 18*r) :
    16*r < L ∧ ∃ t < 2, ∀ i, i < 9 → ∀ x, E (t+1) i x →
      ∃ y, E t i y ∧ |x-y| ≤ r := by
  obtain ⟨x, hx⟩ := h.starts 0 (by decide)
  obtain ⟨y, hy⟩ := h.starts 8 (by decide)
  have hx' := h.nested (show 0 ≤ 2 by decide) hx
  have hy' := h.nested (show 0 ≤ 2 by decide) hy
  have a := order h (by decide) (by decide) hx' hy'
  norm_num at a
  constructor
  · linarith [(h.bound (by decide) hx').1, (h.bound (by decide) hy').2.1]
  · exact stable h hr (by
      push_cast
      linarith)

#print axioms stable
#print axioms continuation
#print axioms interval

/-- For the shorter test a working reading must be reachable from
    EVERY incoming write of the same label. No choice of an incoming
    edge is transmitted to the reader. -/
theorem everyWrite (h : Tested E k r L) {η : ℝ} (margin : η < r)
    (size : L + η ≤ 17*r) {j : ℕ} (hj : j < 9) {x y z : ℝ}
    (hy : E k j y) (hz : E k j z) (actual : |x-y| ≤ η) :
    |x-z| ≤ r := by
  -- Freeze the base of this label at any chosen z, and apply one
  -- step of the packing theorem to all the allowable writes.
  let A : Layers := fun t i w => E k i w ∧ (t = 0 → i = j → w = z)
  have a : Tested A 1 r L := by
    refine ⟨?_, ?_, ?_, ?_⟩
    · intro i hi
      by_cases eq : i = j
      · subst i
        exact ⟨z, hz, fun _ _ => rfl⟩
      obtain ⟨u, hu⟩ := h.starts i hi
      exact ⟨u, h.nested (Nat.zero_le k) hu, fun _ e => False.elim (eq e)⟩
    · intro s t i u st hu
      exact ⟨hu.1, fun ht => hu.2 (by omega)⟩
    · exact fun hi hu => h.bound hi hu.1
    · exact fun hi hn ne hu hv => h.gap hi hn ne hu.1 hv.1
  have width : L ≤ 16*r + (↑(1 : ℕ) : ℝ)*(r-η) := by
    push_cast
    linarith
  obtain ⟨t, ht, near⟩ := stable a (sub_pos.mpr margin) width
  obtain rfl : t = 0 := by omega
  obtain ⟨u, hu, gap⟩ := near j hj y ⟨hy, fun no => by omega⟩
  have eq : u = z := hu.2 rfl rfl
  subst u
  linarith [abs_sub_le x y z]

#print axioms everyWrite

/-- One row works for every incoming edge. The tests may still leave
    several alternatives when only one of those edges is considered. -/
theorem intersectRows {Edge Row : Type} (h : Tested E k r L)
    {η : ℝ} (margin : η < r) (size : L + η ≤ 17*r)
    (dest : Edge → ℕ) (base : Edge → ℝ) (allow : Edge → Row → Prop)
    (read : ℝ → Row) (table : ℕ → Row)
    (baseWrite : ∀ a, E k (dest a) (base a))
    (probe : ∀ a x, |x - base a| ≤ r → allow a (read x))
    (unique : ∀ i, i < 9 → ∀ u, (∀ a, dest a = i → allow a u) → u = table i)
    {j : ℕ} (hj : j < 9) {x y : ℝ} (hy : E k j y) (err : |x-y| ≤ η) :
    read x = table j ∧ ∀ a, dest a = j → |x - base a| ≤ r := by
  have repeatable (a : Edge) (ha : dest a = j) : |x - base a| ≤ r :=
    everyWrite h margin size hj hy (ha ▸ baseWrite a) err
  exact ⟨unique j hj _ (fun a ha => probe a x (repeatable a ha)), repeatable⟩

#print axioms intersectRows

end Register

#print axioms Agenda.exact_frontier
#print axioms Agenda.cancellation

#print axioms meet
#print axioms seven
#print axioms nine

end
end D0.ComparisonMemory
