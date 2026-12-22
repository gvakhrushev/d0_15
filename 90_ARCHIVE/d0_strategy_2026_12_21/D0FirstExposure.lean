import D0GRExecution
import Mathlib.Tactic.Abel

/-!
First exposure on a retained clock. The medium P, the observer K and
the physical input of the detector are separate. The last theorem uses
the original price lemma from the pinned clock, with no replacement
of the paid action by the observer's response.
-/

namespace D0.FirstExposure

/-- Nilpotent continuation has at most one solution, with no bound
on the norm and no limit of an infinite series. -/
theorem unique_forward {E : Type*} [AddCommGroup E] (C : E →+ E) (n : ℕ)
    (stop : ∀ v, C^[n] v = 0) {b x y : E}
    (one : x = b + C x) (two : y = b + C y) : x = y := by
  have h : C (x-y) = x-y := by
    rw [map_sub]
    exact (show C x - C y = (b + C x) - (b + C y) by abel).trans
      (congrArg₂ (· - ·) one two).symm
  exact sub_eq_zero.mp ((Function.iterate_fixed h n).symm.trans (stop _))

/-- F sends any request a to all arrivals up to and including the
first medium receipt. Retaining only those contacts selected by K
gives the same output whether the unused ones were removed at once
or after the medium calculation. No isometry of T is assumed. -/
theorem nested {E : Type*} [AddCommGroup E] (P K : E →+ E) (T F : E → E)
    (below : ∀ v, K (P v) = K v)
    (medium : ∀ a x, x = T (a + (x - P x)) ↔ x = F a) (a y : E) :
    (∃ x, x = T (a + (x - K x)) ∧ y = K x) ↔
      ∃ z, z = P (F (a + (z - K z))) ∧ y = K z := by
  constructor
  · rintro ⟨x, hx, rfl⟩
    have h : x = F (a + (P x - K x)) := by
      apply (medium _ _).mp
      conv => lhs; rw [hx]
      congr 1
      abel
    refine ⟨P x, ?_, (below x).symm⟩
    rw [below]
    exact congrArg P h
  · rintro ⟨z,hz,rfl⟩
    let x := F (a + (z - K z))
    have p : z = P x := hz
    have k : K z = K x := (congrArg K p).trans (below x)
    refine ⟨x,?_,k⟩
    have h := (medium (a + (z - K z)) x).mpr rfl
    rw [k,p] at h
    convert h using 2
    abel

/-- A is read on the first full handoff b. At the other handoff t
the B part is (1-p) times the full receipt. These two one-sided
inequalities suffice. No individual early B share enters. -/
theorem total_bound {p b t a : ℝ} (pos : 0 < p) (lt : p < 1)
    (early : p * b ≤ a)
    (mixed : a ≤ p * (a + (1-p) * t)) : b ≤ t := by
  have h : a ≤ p*t := by
    apply le_of_mul_le_mul_left _ (sub_pos.mpr lt : 0 < 1-p)
    linarith
  exact le_of_mul_le_mul_left (early.trans h) pos

/-- Write the mass at b, spread over its descendants, in units of
the unknown final total. Its sum is at most one by total_bound.
Index none is this vector, not a new paid event. The other rows run
over the two endpoint accounts of every real transfer. -/
theorem all_after_first {T X : Type*} [Fintype T] [Fintype X]
    (μ a : X → ℝ) (r s u power : T → X → ℝ)
    (positive : ∀ x, 0 < μ x) (total : ∑ x, μ x = 1)
    (first : ∀ x, 0 < a x) (bound : ∑ x, a x ≤ 1)
    (gross : ∀ t x, 0 < r t x) (prefixCode : ∀ t, ∑ x, r t x ≤ 1)
    (start : ∀ t x, μ x ≤ s t x) (finish : ∀ t x, μ x ≤ u t x)
    (joint : ∀ t x, power t x = r t x ^ 2 / (s t x * u t x))
    (last : ∀ x, a x * (∏ t, power t x) = μ x) :
    (∀ x, a x = μ x) ∧ ∀ t x, r t x = μ x ∧ s t x = μ x ∧ u t x = μ x := by
  let R : Option (T × Bool) → X → ℝ := fun w => w.elim a (fun i => r i.1)
  let S : Option (T × Bool) → X → ℝ := fun w =>
    w.elim μ (fun i => if i.2 then s i.1 else u i.1)
  have h : ∀ w x, R w x = μ x ∧ S w x = μ x := by
    apply D0GRExecution.every_occupied_price μ R S positive total
    · rintro (_|⟨t,b⟩) x
      · exact first x
      · exact gross t x
    · rintro (_|⟨t,b⟩)
      · exact bound
      · exact prefixCode t
    · rintro (_|⟨t,_|_⟩)
      · exact fun _ => le_rfl
      · exact finish t
      · exact start t
    · intro x
      rw [Fintype.prod_option, Fintype.prod_prod_type]
      simp only [Fintype.prod_bool, R, S, Option.elim, if_true, Bool.false_eq_true,
        if_false, div_mul_div_comm, ← pow_two, ← joint]
      rw [div_mul_eq_mul_div, last, div_self (positive x).ne']
  exact ⟨fun x => (h none x).1, fun t x =>
    ⟨(h (some (t,true)) x).1, (h (some (t,true)) x).2, (h (some (t,false)) x).2⟩⟩

#print axioms unique_forward
#print axioms nested
#print axioms total_bound
#print axioms all_after_first

/-! A late comparison can use both real output signs. Pairing the
two preparations does not change the command on the clock. -/
section LateComparison

open D0GRExecution

/-- A test of the original bit separates any two records of
opposite bits. A catalogue or a change of names cannot repair
two identical inputs of a single deterministic comparator. -/
theorem separate_bit {V : Type*} (judge : V → V → Bool) {x y : V}
    (self : judge x x = false) (other : judge x y = true) : x ≠ y := by
  rintro rfl
  rw [self] at other
  contradiction

/-- Exchange the old polarity, old calibration and later submission.
The delivered calibration and old relative sign are unchanged.
Keeping the old polarity on just one of the two inputs then erases
the observable difference at the pair of output slots. -/
theorem paired_slots (b z t a c : Bool) :
    ((z ^^ t ^^ false) = ((!z) ^^ t ^^ true)) ∧
    ((b ^^ z) = ((!b) ^^ (!z))) ∧
    ((a = b ↔ c = !b) ↔ a ≠ c) := by
  decide +revert

variable {X : Type*} [DecidableEq X]

/-- X runs over all original positions with their occupied b and z.
A, B are the actual sets of preserved polarities for the two submissions.
Z comprises the last marks. H is a set of pairs for which additional
physical inputs may separate the two histories. No invertibility of
an individual submitted chart as a function of b is assumed. -/
theorem late_count {W : Type*} (A B Z H : Finset X) (p : Equiv.Perm X)
    (b z : X → Bool) (θ : Bool)
    (swapB : ∀ x, b (p x) = !b x) (swapZ : ∀ x, z (p x) = !z x)
    (side : Bool → X → Set W)
    (overlap : ∀ x ∉ Z, x ∉ H → ∃ w, w ∈ side false x ∧ w ∈ side true (p x))
    (ver : X → (Bool × Bool × W) → (Bool × Bool × W) → Bool)
    (sound : ∀ x ∉ Z, ∀ w ∈ side false x, ∀ w' ∈ side true (p x),
      let a := (delivered A x (b x), z x ^^ θ ^^ false, w)
      let c := (delivered B (p x) (b (p x)), z (p x) ^^ θ ^^ true, w')
      ver x a a = false ∧ ver x a c = true) :
    A.card ≤ B.card + Z.card + H.card ∧ B.card ≤ A.card + Z.card + H.card := by
  have agree : ∀ x ∉ Z ∪ H, x ∈ A ↔ x ∈ B.image p.symm := by
    intro x hx
    rw [Finset.mem_union,not_or] at hx
    obtain ⟨w,hw,hv⟩ := overlap x hx.1 hx.2
    have ⟨h₀,h₁⟩ := sound x hx.1 w hw w hv
    have d := separate_bit (ver x) h₀ h₁
    rw [swapB,swapZ] at d
    have nz : delivered A x (b x) ≠ delivered B (p x) (!(b x)) := by
      intro e
      exact d (by rw [e, (paired_slots (b x) (z x) θ false false).1])
    have pair := (paired_slots (b x) (z x) θ _ _).2.2.mpr nz
    have pp : x ∈ B.image p.symm ↔ p x ∈ B := by
      simp only [Finset.mem_image,Equiv.symm_apply_eq]
      simp
    rw [pp]
    by_cases ha : x ∈ A <;> by_cases hb : p x ∈ B <;>
      simp [delivered,ha,hb] at pair ⊢
  have bound := kept_count_bound A (B.image p.symm) (Z ∪ H) agree
  rw [Finset.card_image_of_injective B p.symm.injective] at bound
  have := Finset.card_union_le Z H
  omega

/-- Choose the same two rank permutations at every calibration and
polarity. On all nonterminal positions the second line can compare
two original bits even without knowing the common interpretation of
their delivered polarities. This is the reverse construction. -/
theorem late_recovery [Fintype X] (A B Z : Finset X)
    (counts : A.card ≤ B.card + Z.card ∧ B.card ≤ A.card + Z.card) :
    ∃ p q : Equiv.Perm X, ∀ x ∉ Z, ∀ s t b c : Bool,
      (delivered (if s then B.image q else A.image p) x b =
       delivered (if t then B.image q else A.image p) x c ↔ b = c) := by
  obtain ⟨p,q,w,r,h⟩ := (first_reading_iff A B Z).mpr counts
  refine ⟨p,q,?_⟩
  intro x hx s t b c
  have same := old_bit_frozen
    (fun m => delivered (A.image p) x (w x m))
    (fun m => delivered (B.image q) x (w x m)) (r x) (h x hx)
  have eq := congrFun same false
  by_cases ha : x ∈ A.image p <;> by_cases hb : x ∈ B.image q <;>
    cases s <;> cases t <;> simp [delivered,ha,hb] at eq ⊢

/-- Two real slots suffice in a case where the first slot alone
changes on every address. The reference θ cancels between replicas. -/
theorem late_xor_example (r θ b z s c w t : Bool) :
    let out := fun a y u => a ^^ r ^^ y ^^ u
    let mark := fun y u => y ^^ θ ^^ u
    out b z (!s) ≠ out b z s ∧
    ((out b z s ^^ mark z s) = (out c w t ^^ mark w t) ↔ b = c) := by
  decide +revert

/-- Genuine old and new calibration together reveal which letter
differs from the independently chosen letter of the other copy.
The correction involves no choice of the unknown true order. -/
theorem full_return (s t θ : Bool) (out : Bool → Bool) :
    out s = (out t ^^ ((decide (s = θ) ^^ decide (t = θ)) &&
      (out false ^^ out true))) := by
  cases s <;> cases t <;> cases θ <;>
    cases out false <;> cases out true <;> rfl

#print axioms separate_bit
#print axioms paired_slots
#print axioms late_count
#print axioms late_recovery
#print axioms late_xor_example
#print axioms full_return

end LateComparison

end D0.FirstExposure
