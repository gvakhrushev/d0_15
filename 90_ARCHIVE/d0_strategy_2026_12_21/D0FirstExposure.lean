import D0GRExecution
import Mathlib.Tactic.Abel

/-!
First exposure on a retained clock. The medium P, the observer K and
the physical input of the detector are separate. The price bounds use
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

/-- One simultaneous, open delivery. z is the sum of the gross code
weights at a stage, a is the actual excess factor of its A leaf.
Only ONE product budget is used. In particular z t ≤ a t is not assumed
on any prescribed stage, and no norm on hidden columns is assumed. -/
theorem one_full_delivery {T X : Type*} [Fintype T] [Fintype X]
    (μ : X → ℝ) (r s u : T → X → ℝ) (a z : T → ℝ) (A : X)
    (positive : ∀ x, 0 < μ x) (total : ∑ x, μ x = 1)
    (gross : ∀ t x, 0 < r t x) (paid : ∀ t, 0 < a t)
    (mass : ∀ t, ∑ x, r t x = z t)
    (leaf : ∀ t, r t A = a t * μ A)
    (start : ∀ t x, μ x ≤ s t x) (finish : ∀ t x, μ x ≤ u t x)
    (last : ∀ x, (∏ t, (r t x / a t) ^ 2 / (s t x * u t x)) = 1)
    (budget : (∏ t, z t) ≤ ∏ t, a t) :
    ∀ t x, r t x = a t * μ x ∧ s t x = μ x ∧ u t x = μ x := by
  have pos : ∀ t, 0 < z t := by
    intro t
    rw [← mass]
    exact Finset.sum_pos (fun i _ => gross t i) ⟨A, Finset.mem_univ _⟩
  let b := ∏ t, z t / a t
  have bp : 0 < b := Finset.prod_pos fun t _ => div_pos (pos t) (paid t)
  have bound : b ≤ 1 := by
    unfold b
    rw [Finset.prod_div_distrib]
    exact (div_le_one (Finset.prod_pos fun t _ => paid t)).mpr budget
  let R t x := r t x / z t
  let B t x := (R t x)^2 / (s t x * u t x)
  have hB : ∀ x, b^2 * (∏ t, B t x) = 1 := by
    intro x
    unfold b
    rw [← Finset.prod_pow, ← Finset.prod_mul_distrib, ← last x]
    apply Finset.prod_congr rfl
    intro t _
    unfold B R
    have hz := (pos t).ne'
    rw [← mul_div_assoc, ← mul_pow, mul_comm (z t / a t), div_mul_div_cancel₀ hz]
  have data := all_after_first μ (fun x => μ x*b^2) R s u B positive total
    (fun x => mul_pos (positive x) (sq_pos_of_pos bp))
    (by rw [← Finset.sum_mul, total, one_mul]; nlinarith)
    (fun t x => div_pos (gross t x) (pos t))
    (by
      intro t
      unfold R
      rw [← Finset.sum_div, mass, div_self (pos t).ne'])
    start finish (fun _ _ => rfl)
    (by intro x; rw [mul_assoc, hB, mul_one])
  have forced (t : T) (x : X) : r t x = μ x * z t :=
    (div_eq_iff (pos t).ne').mp (data.2 t x).1
  intro t x
  have ht : z t = a t := by
    apply mul_left_cancel₀ (positive A).ne'
    rw [← forced, leaf, mul_comm]
  exact ⟨by rw [forced, ht, mul_comm], (data.2 t x).2⟩

#print axioms one_full_delivery

/-- For one accurate full receipt, v is the actual first power divided
by the final power, spread over descendants in the original proportions.
Its sum can never be less than one. Equality detects both the first
distribution and every later gross charge and credit, including delays. -/
theorem exposure_excess {T X : Type*} [Fintype T] [Fintype X]
    (μ v : X → ℝ) (r s u power : T → X → ℝ)
    (positive : ∀ x, 0 < μ x) (total : ∑ x, μ x = 1)
    (first : ∀ x, 0 < v x)
    (gross : ∀ t x, 0 < r t x) (prefixCode : ∀ t, ∑ x, r t x ≤ 1)
    (start : ∀ t x, μ x ≤ s t x) (finish : ∀ t x, μ x ≤ u t x)
    (joint : ∀ t x, power t x = r t x ^ 2 / (s t x * u t x))
    (last : ∀ x, v x * (∏ t, power t x) = μ x) :
    1 ≤ ∑ x, v x ∧
    ((∑ x, v x) = 1 ↔
      (∀ x, v x = μ x) ∧ ∀ t x, r t x = μ x ∧ s t x = μ x ∧ u t x = μ x) := by
  have forced := fun (h : ∑ x, v x ≤ 1) =>
    all_after_first μ v r s u power positive total first h gross prefixCode
      start finish joint last
  have sum_eq (h : ∀ x, v x = μ x) : (∑ x, v x) = 1 := by
    rw [funext h, total]
  constructor
  · by_contra! lt
    exact lt.ne (sum_eq (forced lt.le).1)
  · exact ⟨fun h => forced h.le, fun h => sum_eq h.1⟩

#print axioms exposure_excess


/-- A single bit, late rather than prompt, bounds the combined early
power. The A subtree cannot gain at a later step, by its own gross code.
The first BB need only be no heavier than p times the first BA.
No operator contraction is used. -/
theorem first_delay_bound {p Z a b h : ℝ}
    (hp : 0 < p) (gold : p+p^2 = 1)
    (A : p*Z ≤ a)
    (late : p^4 * (a+b+p^4*Z) ≤ p^4*Z)
    (child : h ≤ p*b) :
    a+b+h ≤ Z := by
  have pt : p+p^3+p^4 = 1 := by linear_combination (p^2+1)*gold
  have both : a+b+p^4*Z ≤ Z := le_of_mul_le_mul_left late (by positivity)
  have short : b ≤ p^3*Z := by linarith [congrArg (· * Z) pt]
  have long : h ≤ p^4*Z := by
    exact child.trans (by simpa [← mul_assoc, ← pow_succ'] using
      mul_le_mul_of_nonneg_left short hp.le)
  linarith

/-- The one-time full output and the late bit are on the same word.
The first row is the old received mass in units of Z, including BB.
Without a hidden-column norm bound they already force every later row. -/
theorem from_first_delay {T X : Type*} [Fintype T] [Fintype X]
    (μ v : X → ℝ) (r s u power : T → X → ℝ)
    (positive : ∀ x, 0 < μ x) (total : ∑ x, μ x = 1)
    (first : ∀ x, 0 < v x)
    (gross : ∀ t x, 0 < r t x) (prefixCode : ∀ t, ∑ x, r t x ≤ 1)
    (start : ∀ t x, μ x ≤ s t x) (finish : ∀ t x, μ x ≤ u t x)
    (joint : ∀ t x, power t x = r t x ^ 2 / (s t x * u t x))
    (last : ∀ x, v x * (∏ t, power t x) = μ x)
    {p Z a b h : ℝ} (hp : 0 < p) (gold : p+p^2 = 1) (hz : 0 < Z)
    (ledger : (∑ x, v x) * Z = a+b+h)
    (A : p*Z ≤ a)
    (late : p^4 * (a+b+p^4*Z) ≤ p^4*Z)
    (child : h ≤ p*b) :
    (∀ x, v x = μ x) ∧ ∀ t x, r t x = μ x ∧ s t x = μ x ∧ u t x = μ x := by
  have bill : ∑ x, v x ≤ 1 := by
    apply le_of_mul_le_mul_right _ hz
    rw [ledger, one_mul]
    exact first_delay_bound hp gold A late child
  have result := exposure_excess μ v r s u power positive total first gross prefixCode
    start finish joint last
  exact result.2.mp (le_antisymm bill result.1)

#print axioms first_delay_bound
#print axioms from_first_delay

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


/-! Full occupied packet. At each submission the receiver's record
must be reversible once that submission is disclosed. The comparison
itself can use the whole record and has no time or circuit bound. -/
section WholePacket

open D0GRExecution

variable {X Y : Type*} [DecidableEq X] [Fintype X] [Fintype Y]

private theorem packed_one (A B Z : Finset X) (f g : X → Y)
    (hf : Function.Injective f) (hg : Function.Injective g)
    (separate : ∀ x y, x ∉ Z → y ∉ Z → x ∈ A → y ∉ B → f x ≠ g y) :
    A.card + Fintype.card X ≤ B.card + Fintype.card Y + 2 * Z.card := by
  classical
  have dis : Disjoint ((A \ Z).image f) (((Finset.univ \ B) \ Z).image g) := by
    refine Finset.disjoint_left.mpr ?_
    intro w hw hv
    obtain ⟨x,hx,rfl⟩ := Finset.mem_image.mp hw
    obtain ⟨y,hy,e⟩ := Finset.mem_image.mp hv
    obtain ⟨a,z⟩ := Finset.mem_sdiff.mp hx
    obtain ⟨d,t⟩ := Finset.mem_sdiff.mp hy
    exact separate x y z t a (Finset.mem_sdiff.mp d).2 e.symm
  have h := Finset.card_le_univ (((A \ Z).image f) ∪ (((Finset.univ \ B) \ Z).image g))
  rw [Finset.card_union_of_disjoint dis, Finset.card_image_of_injective _ hf,
      Finset.card_image_of_injective _ hg] at h
  have aux (U : Finset X) : U.card ≤ (U \ Z).card + Z.card := by
    rw [Finset.card_sdiff_add_card]
    exact Finset.card_le_card Finset.subset_union_left
  have ha := aux A
  have hb := aux (Finset.univ \ B)
  have hu := Finset.card_sdiff_add_card_eq_card (Finset.subset_univ B)
  rw [Finset.card_univ] at hu
  omega

/-- A and B are counted on *different* working charts. Z need only
contain the inputs on which the old question differs from the literal
old polarity. Only a comparison of two records is required. -/
theorem whole_packet (A B Z : Finset X) (b m : X → Bool)
    (old : ∀ x ∉ Z, m x = b x)
    (f g : X → Y) (back₀ back₁ : Y → X)
    (restore₀ : Function.LeftInverse back₀ f) (restore₁ : Function.LeftInverse back₁ g)
    (read : Y → Bool)
    (show₀ : ∀ x, read (f x) = delivered A x (b x))
    (show₁ : ∀ x, read (g x) = delivered B x (b x))
    (judge : Y → Y → Bool)
    (self : ∀ x, judge (f x) (f x) = false)
    (other : ∀ x y, m x ≠ m y → judge (f x) (g y) = true) :
    A.card + Fintype.card X ≤ B.card + Fintype.card Y + 2 * Z.card ∧
    B.card + Fintype.card X ≤ A.card + Fintype.card Y + 2 * Z.card := by
  have agree : ∀ x y, x ∉ Z → y ∉ Z → f x = g y → (x ∈ A ↔ y ∈ B) := by
    intro x y hx hy e
    have eqm : m x = m y := by
      by_contra h
      exact separate_bit judge (self x) (other x y h) e
    rw [old x hx,old y hy] at eqm
    have out := congrArg read e
    rw [show₀,show₁,eqm] at out
    by_cases ha : x ∈ A <;> by_cases hb : y ∈ B <;>
      simp [delivered,ha,hb] at out ⊢
  exact ⟨packed_one A B Z f g restore₀.injective restore₁.injective
    (fun x y hx hy ha hb e => hb ((agree x y hx hy e).mp ha)),
    packed_one B A Z g f restore₁.injective restore₀.injective
    (fun y x hy hx hb ha e => ha ((agree x y hx hy e.symm).mpr hb))⟩

/-- Restore only the original number at the open turn. Both genuine
answers remain on their physical places. This map also performs the
reverse operation once the private letter is made available. -/
def turnWord (C : Finset X) (θ s : Bool) (v : X × Bool × Bool) :
    X × Bool × Bool :=
  (v.1, delivered C v.1 v.2.1, v.2.2 ^^ θ ^^ s)

omit [Fintype X] in
theorem restore_word (C : Finset X) (θ s : Bool) :
    Function.Involutive (turnWord C θ s) := by
  rintro ⟨x,b,z⟩
  by_cases h : x ∈ C <;> cases z <;> cases s <;> cases θ <;>
    simp [turnWord,delivered,h]

/-- The same decoder works for arbitrary original marks without knowing
either submission or the actual order. The literal b is used throughout.
Z here contains all terminal indices before the fourfold replication. -/
theorem recover_packet (A B Z : Finset X)
    (counts : A.card ≤ B.card + Z.card ∧ B.card ≤ A.card + Z.card) :
    ∃ (p q : Equiv.Perm X) (ask : X × Bool × Bool → Bool),
      ∀ (θ s : Bool) (x : X) (b z : Bool),
        ask (turnWord (if s then B.image q else A.image p) θ s (x,b,z)) =
          if x ∈ Z then false else b := by
  obtain ⟨p,q,ok⟩ := late_recovery A B Z counts
  refine ⟨p,q,fun v => if v.1 ∈ Z then false else delivered (A.image p) v.1 v.2.1,?_⟩
  intro θ s x b z
  by_cases hz : x ∈ Z
  · simp [turnWord,hz]
  · have eq := (ok x hz s false b b).mpr rfl
    simp only [Bool.false_eq_true, if_false] at eq
    simp only [turnWord,eq]
    by_cases h : x ∈ A.image p <;> simp [delivered,h,hz]

#print axioms whole_packet
#print axioms restore_word
#print axioms recover_packet

end WholePacket


/-! One originally distinct pair on a given active stage, then a
comparison at a requested number of actual receipts. No common
normalization of the different issuance times is assumed. -/
section ActualReceipts

/-- The two columns are carried to disjoint sets of names. a, b are
the old nonzero mixing coefficients. Response normalization on either
whole ray may be different. Only orthogonality survives. -/
theorem contrast (a b r s u v : ℝ) (ha : a ≠ 0) (hb : b ≠ 0)
    (hr : r ≠ 0) (hs : s ≠ 0)
    (separate : (r*a)*(-s*b)*u + (r*b)*(s*a)*v = 0) : u = v := by
  have h : r*s*a*b*(u-v) = 0 := by linear_combination -separate
  exact sub_eq_zero.mp ((mul_eq_zero.mp h).resolve_left
    (mul_ne_zero (mul_ne_zero (mul_ne_zero hr hs) ha) hb))

variable {X : Type*} [Fintype X]

/-- The new nodes need not arrive at the same date. Z is the cumulative
power of the always available A. Here C x is its power one tick after
node x, capped at the terminal date. M is the true next-receipt kernel
of squared amplitudes, with the last nodes made absorbing. -/
theorem advance_mass (m n Z C W : X → ℝ) (M : X → X → ℝ)
    (hm : ∀ x, 0 ≤ m x) (hM : ∀ x y, 0 ≤ M x y)
    (hz : ∀ x, 0 < Z x) (hc : ∀ x, 0 < C x) (hw : ∀ y, 0 < W y)
    (push : ∀ y, n y = ∑ x, m x * M x y)
    (row : ∀ x, 0 < m x → C x ≤ Z x * ∑ y, M x y)
    (later : ∀ x y, 0 < M x y → W y ≤ C x) :
    (∑ x, m x / Z x) ≤ ∑ y, n y / W y := by
  simp_rw [push,Finset.sum_div]
  rw [Finset.sum_comm (f := fun y x => m x * M x y / W y)]
  refine Finset.sum_le_sum fun x _ => ?_
  calc
    m x / Z x ≤ ∑ y, m x * M x y / C x := by
      rw [← Finset.sum_div,← Finset.mul_sum]
      rcases (hm x).eq_or_lt with h|h
      · simp [← h]
      apply (div_le_div_iff₀ (hz x) (hc x)).mpr
      calc
        m x * C x ≤ m x * (Z x * ∑ y, M x y) :=
          mul_le_mul_of_nonneg_left (row x h) h.le
        _ = m x * (∑ y, M x y) * Z x := by ring
    _ ≤ ∑ y, m x * M x y / W y := by
      refine Finset.sum_le_sum fun y _ => ?_
      rcases (hM x y).eq_or_lt with h|h
      · simp [← h]
      exact div_le_div_of_nonneg_left (mul_nonneg (hm x) h.le) (hw y) (later x y h)

/-- A single positive delayed history rules out a drop at date r
if a comparison at receipt r preserves the original distinction. -/
theorem late_forces_equal (Z : ℕ → ℝ) (anti : Antitone Z) (pos : ∀ r, 0 < Z r)
    (r : ℕ) (m : X → ℝ) (t : X → ℕ) (nonneg : ∀ x, 0 ≤ m x)
    (date : ∀ x, r ≤ t x) (delay : ∃ x, r < t x ∧ 0 < m x)
    (top : (∑ x, m x / Z (t x)) ≤ 1)
    (answer : Z r ≤ ∑ x, m x) : Z (r+1) = Z r := by
  by_contra drop
  have lower := lt_of_le_of_ne (anti (Nat.le_succ r)) drop
  obtain ⟨v,hv,hm⟩ := delay
  have h : (∑ x, m x / Z r) < ∑ x, m x / Z (t x) := by
    refine Finset.sum_lt_sum (fun x _ =>
      div_le_div_of_nonneg_left (nonneg x) (pos _) (anti (date x))) ?_
    exact ⟨v,Finset.mem_univ _,div_lt_div_of_pos_left hm (pos _)
      ((anti (Nat.succ_le_of_lt hv)).trans_lt lower)⟩
  rw [← Finset.sum_div] at h
  exact (not_lt_of_ge ((one_le_div (pos r)).mpr answer)) (h.trans_le top)

/-- Unroll by receipt number, not clock date. It is enough to verify
the earlier binary answer locally at the next receipt and from the
initial preparation at every requested count. No local per-date
tariff, interior provenance law, or stage coherence is assumed. -/
theorem only_first (L : ℕ) (Z : ℕ → ℝ) (anti : Antitone Z) (pos : ∀ r, 0 < Z r)
    (m : ℕ → X → ℝ) (t : ℕ → X → ℕ) (M : ℕ → X → X → ℝ)
    (nonneg : ∀ r x, 0 ≤ m r x) (edges : ∀ r x y, 0 ≤ M r x y)
    (date : ∀ r ≤ L, ∀ x, r ≤ t r x)
    (finish : ∀ x, t L x = L) (final : ∑ x, m L x = Z L)
    (push : ∀ r < L, ∀ y, m (r+1) y = ∑ x, m r x * M r x y)
    (localTest : ∀ r < L, ∀ x, 0 < m r x →
      Z (min (t r x+1) L) ≤ Z (t r x) * ∑ y, M r x y)
    (later : ∀ r < L, ∀ x y, 0 < M r x y →
      min (t r x+1) L ≤ t (r+1) y)
    (delay : ∀ r, 0 < r → r < L → ∃ x, r < t r x ∧ 0 < m r x)
    (repeatTest : ∀ r, 0 < r → r < L → Z r ≤ ∑ x, m r x) :
    ∀ r, 0 < r → r ≤ L → Z r = Z 1 := by
  let F := fun r => ∑ x, m r x / Z (t r x)
  have step (r) (h : r < L) : F r ≤ F (r+1) := by
    exact advance_mass (m r) (m (r+1)) (fun x => Z (t r x))
      (fun x => Z (min (t r x+1) L)) (fun x => Z (t (r+1) x))
      (M r) (nonneg r) (edges r) (fun _ => pos _) (fun _ => pos _)
      (fun _ => pos _) (push r h) (localTest r h)
      (fun x y e => anti (later r h x y e))
  have top : ∀ r ≤ L, F r ≤ 1 := by
    intro r hr
    induction hr using Nat.decreasingInduction with
    | self =>
      dsimp [F]
      simp_rw [finish]
      rw [← Finset.sum_div,final,div_self (pos L).ne']
    | of_succ n hn ih => exact (step n hn).trans ih
  intro r hr hl
  induction r with
  | zero => omega
  | succ n ih =>
    by_cases h : n = 0
    · subst n
      rfl
    have p : 0 < n := by omega
    exact (late_forces_equal Z anti pos n (m n) (t n) (nonneg n)
      (date n (by omega)) (delay n p hl) (top n (by omega))
      (repeatTest n p hl)).trans (ih p (by omega))

/-- Calendar cuts need not be sets of nodes at a fixed request
number. Sum the true incoming and outgoing equations between an open
calendar cut and the terminal exchange. No dummy moves are charged. -/
theorem cut_mass (w first last : X → ℝ) (M : X → X → ℝ)
    (incoming : ∀ y, w y = first y + ∑ x, w x * M x y)
    (outgoing : ∀ x, w x ≤ last x + w x * ∑ y, M x y) :
    ∑ x, first x ≤ ∑ x, last x := by
  have hi := Finset.sum_congr (Eq.refl (Finset.univ : Finset X))
    (fun y _ => incoming y)
  have ho := Finset.sum_le_sum (s := Finset.univ) (fun x _ => outgoing x)
  rw [Finset.sum_add_distrib,Finset.sum_comm] at hi
  simp_rw [Finset.mul_sum] at ho
  rw [Finset.sum_add_distrib] at ho
  linarith

/-- Spread first-cut mass over final descendants. The two totals
may be unknown. Substitution into the existing full price lemma only
uses their order, not absolute calibration. -/
theorem priced_arrivals {T : Type*} [Fintype T]
    (μ a : X → ℝ) (Z : ℝ) (r s u power : T → X → ℝ)
    (positive : ∀ x, 0 < μ x) (total : ∑ x, μ x = 1) (hz : 0 < Z)
    (first : ∀ x, 0 < a x) (bound : ∑ x, a x ≤ Z)
    (gross : ∀ t x, 0 < r t x) (prefixCode : ∀ t, ∑ x, r t x ≤ 1)
    (start : ∀ t x, μ x ≤ s t x) (finish : ∀ t x, μ x ≤ u t x)
    (joint : ∀ t x, power t x = r t x ^ 2 / (s t x * u t x))
    (last : ∀ x, a x * (∏ t, power t x) = Z * μ x) :
    ∀ t x, r t x = μ x ∧ s t x = μ x ∧ u t x = μ x := by
  have hb : ∑ x, a x / Z ≤ 1 := by
    rw [← Finset.sum_div]
    exact (div_le_one hz).mpr bound
  refine (all_after_first μ (fun x => a x / Z) r s u power positive total
    (fun x => div_pos (first x) hz) hb gross prefixCode start finish joint ?_).2
  intro x
  rw [div_mul_eq_mul_div,last,mul_comm Z,mul_div_cancel_right₀ _ hz.ne']

#print axioms cut_mass
#print axioms priced_arrivals
#print axioms contrast
#print axioms advance_mass
#print axioms late_forces_equal
#print axioms only_first

end ActualReceipts

/-! Both readings on one retained record. If the earlier report
reveals the occupied letter, a later phase reading has no contrast,
including when the procedure and all later data depend on the report. -/
section PhaseAfterIssue

open D0GRExecution

/-- Index all joint outcomes. In each cell err and ok are the
diagonal entries in the order "wrong letter, right letter". b is
the real part of the off-diagonal entry before that reordering.
The sum over hit is half the plus/minus probability difference. -/
theorem phase_bound {I : Type*} [Fintype I] (err ok b : I → ℝ) (hit : I → Bool)
    (e : ℝ) (he : ∀ i, 0 ≤ err i) (ho : ∀ i, 0 ≤ ok i)
    (pos : ∀ i, b i ^ 2 ≤ err i * ok i) (cancel : ∑ i, b i = 0)
    (miss : ∑ i, err i = 2 * e) (good : ∑ i, ok i = 2 * (1-e)) :
    (2 * ∑ i, if hit i then b i else 0) ^ 2 ≤ 4 * e * (1-e) := by
  let v := fun i => if hit i then b i else -b i
  have h := Finset.sum_sq_le_sum_mul_sum_of_sq_le_mul (r := v)
    Finset.univ (fun i _ => he i) (fun i _ => ho i)
    (fun i _ => by cases h : hit i <;> simpa [v,h] using pos i)
  have hv : ∑ i, v i = 2 * ∑ i, if hit i then b i else 0 := by
    calc
      ∑ i, v i = (2 * ∑ i, if hit i then b i else 0) - ∑ i, b i := by
        rw [Finset.mul_sum, ← Finset.sum_sub_distrib]
        exact Finset.sum_congr rfl fun i _ => by
          cases hi : hit i <;> simp [v,hi]
          ring
      _ = _ := by rw [cancel,sub_zero]
  rw [hv,miss,good] at h
  convert h using 1
  ring

/-- The same joint effects must give the correct current polarity
on each of the two basis submissions. No calibration of the later
question is input, only a nonzero change outside H. -/
theorem phase_count {X I : Type*} [DecidableEq X] [Fintype I]
    (A B Z H : Finset X) (b : X → Bool)
    (u v cross : X → I → ℝ) (issued hit : X → I → Bool)
    (pos : ∀ x i, cross x i ^ 2 ≤ u x i * v x i)
    (zero : ∀ x ∉ Z, ∀ i, issued x i ≠ delivered A x (b x) → u x i = 0)
    (one : ∀ x ∉ Z, ∀ i, issued x i ≠ delivered B x (b x) → v x i = 0)
    (visible : ∀ x ∉ Z, x ∉ H → (∑ i, if hit x i then cross x i else 0) ≠ 0) :
    A.card ≤ B.card + Z.card + H.card ∧ B.card ≤ A.card + Z.card + H.card := by
  have keep : ∀ x ∉ Z ∪ H, x ∈ A ↔ x ∈ B := by
    intro x hx
    rw [Finset.mem_union,not_or] at hx
    have same : delivered A x (b x) = delivered B x (b x) := by
      by_contra ne
      apply visible x hx.1 hx.2
      refine Finset.sum_eq_zero fun i _ => ?_
      have h := pos x i
      have hv : cross x i = 0 := by
        by_cases hi : issued x i = delivered A x (b x)
        · rw [one x hx.1 i (fun eq => ne (hi.symm.trans eq)), mul_zero] at h
          nlinarith
        · rw [zero x hx.1 i hi, zero_mul] at h
          nlinarith
      simp [hv]
    by_cases a : x ∈ A <;> by_cases c : x ∈ B <;> simp [delivered,a,c] at same ⊢
  have := kept_count_bound A B (Z ∪ H) keep
  have := Finset.card_union_le Z H
  omega


/-- The same A arm is used with two working names whose lasting
reports differ. On an outcome incompatible with a given name, the
two decisions have only A weight left. Here u and v are these
disjoint portions of A, the first an error for the first ray,
the second for the second ray. Each e is the average with equal
priors. Missing reports are allowed on A. -/
theorem common_arm_error {p d₀ d₁ u₀ v₀ u₁ v₁ e₀ e₁ : ℝ}
    (hp : 0 < p) (hp1 : p ≤ 1)
    (split : d₀ + d₁ ≤ 1)
    (cover₀ : 1 - d₀ ≤ u₀ + v₀) (cover₁ : 1 - d₁ ≤ u₁ + v₁)
    (u₀pos : 0 ≤ u₀) (u₁pos : 0 ≤ u₁)
    (loss₀ : p * u₀ + p^2 * v₀ ≤ 2 * e₀)
    (loss₁ : p * u₁ + p^2 * v₁ ≤ 2 * e₁) :
    p^2 / 4 ≤ e₀ ∨ p^2 / 4 ≤ e₁ := by
  have tot : 1 ≤ u₀ + v₀ + u₁ + v₁ := by linarith
  have h := mul_le_mul_of_nonneg_left tot (sq_nonneg p)
  have price : 0 ≤ (p-p^2)*(u₀+u₁) :=
    mul_nonneg (by nlinarith) (add_nonneg u₀pos u₁pos)
  by_contra! bad
  linarith

#print axioms common_arm_error


#print axioms phase_bound
#print axioms phase_count
end PhaseAfterIssue

section OlderReadings

open D0GRExecution

/-- A,B are the two old origins. The first appointment, the last
appointment and the mixed appointment have the very same A or B
components at coinciding inputs. No nominal proportion is assumed. -/
theorem one_origin {a b c d : ℝ} (ha : 0 < a) (hb : 0 < b) (hd : 0 < d)
    (first : a / b ≥ a / d) (last : c / d ≥ a / d) :
    a+b ≤ c+d := by
  have h₁ : b ≤ d := by
    exact le_of_mul_le_mul_left ((div_le_div_iff₀ hd hb).mp first) ha
  exact add_le_add ((div_le_div_iff_of_pos_right hd).mp last) h₁

/-- Literal, cell-by-cell gross lower bound. There is no prior
hypothesis on the distribution of the individual final names. -/
theorem one_origin_price {X T : Type*} [Fintype T] [Fintype X]
    (μ a : X → ℝ) (r s u power : T → X → ℝ)
    (positive : ∀ x, 0 < μ x) (total : ∑ x, μ x = 1) (early : ∀ x, 0 < a x)
    (gross : ∀ t x, 0 < r t x) (cells : ∀ t x, r t x ≤ μ x)
    (start : ∀ t x, μ x ≤ s t x) (finish : ∀ t x, μ x ≤ u t x)
    (joint : ∀ t x, power t x = r t x ^ 2 / (s t x * u t x))
    (bound : ∑ x, a x ≤ ∑ x, a x * ∏ t, power t x) :
    ∀ t x, r t x = μ x ∧ s t x = μ x ∧ u t x = μ x := by
  have le (x) : a x * (∏ t, power t x) ≤ a x := by
    apply mul_le_of_le_one_right (early x).le
    apply Finset.prod_le_one
    · intro t _
      rw [joint]
      exact div_nonneg (sq_nonneg _) (mul_nonneg
        ((positive x).le.trans (start t x)) ((positive x).le.trans (finish t x)))
    · intro t _
      rw [joint, div_le_one (mul_pos ((positive x).trans_le (start t x))
        ((positive x).trans_le (finish t x))), sq]
      exact mul_le_mul ((cells t x).trans (start t x)) ((cells t x).trans (finish t x))
        (gross t x).le ((positive x).le.trans (start t x))
  have eq := (Finset.sum_eq_sum_iff_of_le (s := Finset.univ)
    (fun x _ => le x)).mp (le_antisymm (Finset.sum_le_sum (fun x _ => le x)) bound)
  refine paid_interval μ r s u power positive total gross
    (fun t => (Finset.sum_le_sum (fun x _ => cells t x)).trans total.le)
    start finish joint one_pos rfl ?_
  intro x
  have h : ∏ t, power t x = 1 := by
    apply mul_left_cancel₀ (early x).ne'
    rw [mul_one]
    exact eq x (Finset.mem_univ x)
  simp [h]

/-- After raw agreement, purify all remaining history into W. In the
two registers only diagonal words survive. The squared disagreement
of the second comparison is a sum of differences of the vectors
attached to these words. No determination of the environment needed. -/
theorem no_label {X W : Type*} [Fintype X] [Fintype W]
    (h : X → X → ℝ) (v : X → W → ℝ) (nz : ∀ i j, h i j ≠ 0)
    (pass : ∑ i, ∑ j, ∑ w, (h i j * (v i w - v j w)) ^ 2 = 0) :
    ∀ i j, v i = v j := by
  have row := (Finset.sum_eq_zero_iff_of_nonneg
    (fun i _ => Finset.sum_nonneg
      (fun j _ => Finset.sum_nonneg (fun w _ => sq_nonneg
        (h i j * (v i w - v j w)))))).mp pass
  intro i j
  funext w
  have cell := (Finset.sum_eq_zero_iff_of_nonneg
    (fun j _ => Finset.sum_nonneg (fun w _ => sq_nonneg
      (h i j * (v i w - v j w))))).mp (row i (Finset.mem_univ i)) j (Finset.mem_univ j)
  have entry := (Finset.sum_eq_zero_iff_of_nonneg
    (fun w _ => sq_nonneg (h i j * (v i w - v j w)))).mp cell w (Finset.mem_univ w)
  exact sub_eq_zero.mp ((mul_eq_zero.mp (sq_eq_zero_iff.mp entry)).resolve_left (nz i j))

/-- Real part of the issued effect in order AA, AB, BA, BB. Truth
on AB and BA kills all off-diagonals meeting those two positions.
The unknown AA--BB block may still mix. -/
def oldForm (d q r f z : ℝ) (x y : Fin 4 → ℝ) : ℝ :=
  d*x 0*y 0 + q*x 1*y 1 + r*x 2*y 2 + f*x 3*y 3 + z*(x 0*y 3+x 3*y 0)

/-- Reveal either one old answer *after* issue. Taking the two
partial traces eliminates even the unknown response on AA and BB. -/
theorem opened_trace (a b d q r f z : ℝ) (norm : a^2+b^2=1) :
    let u : Fin 4 → ℝ := ![a^2,a*b,a*b,b^2]
    let v : Fin 4 → ℝ := ![-a*b,a^2,-b^2,a*b]
    let w : Fin 4 → ℝ := ![-a*b,-b^2,a^2,a*b]
    let t : Fin 4 → ℝ := ![b^2,-a*b,-a*b,a^2]
    let h := oldForm d q r f z
    h u w + h v t - h u v - h w t = 2*a*b*(r-q) := by
  dsimp [oldForm]
  linear_combination 2*a*b*(r-q)*norm

/-- The hypotheses on each joint test follow from phase_bound,
with "hit" the already issued report. No phase measurement is used. -/
theorem opening_error {a b q r j k l m e₀ e₁ e₂ e₃ : ℝ}
    (overlap : j+k-l-m = 2*a*b*(r-q))
    (u : j^2 ≤ e₀) (v : k^2 ≤ e₁) (w : l^2 ≤ e₂) (t : m^2 ≤ e₃) :
    (a*b)^2*(r-q)^2 ≤ e₀+e₁+e₂+e₃ := by
  have eq : (j+k-l-m)^2 = 4*(a*b)^2*(r-q)^2 := by rw [overlap]; ring
  linarith [sq_nonneg (j-k), sq_nonneg (l-m), sq_nonneg (j+k+l+m)]

/-- Convert the summed error of the four ordinary comparisons to
the very same counting bound used for the field equations. -/
theorem opening_count {X : Type*} [DecidableEq X] [Fintype X]
    (A B Z : Finset X) (b : X → Bool) (E : X → ℝ) (c : ℝ)
    (hc : 0 < c) (he : ∀ x, 0 ≤ E x)
    (bad : ∀ x ∉ Z, delivered A x (b x) ≠ delivered B x (b x) → c ≤ E x) :
    c * (A.card : ℝ) ≤ c * (B.card + (Z.card : ℝ)) + ∑ x, E x ∧
    c * (B.card : ℝ) ≤ c * (A.card + (Z.card : ℝ)) + ∑ x, E x := by
  let H := Finset.univ.filter (fun x => c ≤ E x)
  have keep : ∀ x ∉ Z ∪ H, x ∈ A ↔ x ∈ B := by
    intro x hx
    rw [Finset.mem_union,not_or] at hx
    have same : delivered A x (b x) = delivered B x (b x) := by
      by_contra diff
      exact hx.2 (Finset.mem_filter.mpr ⟨Finset.mem_univ x, bad x hx.1 diff⟩)
    by_cases a : x ∈ A <;> by_cases y : x ∈ B <;> simp [delivered,a,y] at same ⊢
  have fee : c * (H.card : ℝ) ≤ ∑ x, E x := by
    calc
      c * (H.card : ℝ) = ∑ _x ∈ H, c := by simp [mul_comm]
      _ ≤ ∑ x ∈ H, E x := Finset.sum_le_sum (fun _ h => (Finset.mem_filter.mp h).2)
      _ ≤ ∑ x, E x := Finset.sum_le_sum_of_subset_of_nonneg
        (Finset.subset_univ H) (fun x _ _ => he x)
  have h := kept_count_bound A B (Z ∪ H) keep
  have := Finset.card_union_le Z H
  have h₁ : (A.card : ℝ) ≤ B.card + (Z.card : ℝ) + H.card := by
    exact_mod_cast (show A.card ≤ B.card + Z.card + H.card by omega)
  have h₂ : (B.card : ℝ) ≤ A.card + (Z.card : ℝ) + H.card := by
    exact_mod_cast (show B.card ≤ A.card + Z.card + H.card by omega)
  constructor
  · linarith [mul_le_mul_of_nonneg_left h₁ hc.le]
  · linarith [mul_le_mul_of_nonneg_left h₂ hc.le]

/-- The first A fraction fixes both charges on the unresolved B arm.
After multiplying the mass equation by p^4 its first exponent is
odd, the second and the total are even. The root and the joined
endpoint use their actual information credits. -/
theorem one_origin_first {p : ℝ} (hp : 0 < p) (gold : p+p^2=1)
    (A BA BB : ℕ)
    (measured : p^(2*BA+1) + p^(2*BB) = p^(2*A+4)) :
    BA = A+2 ∧ BB = A+3 := by
  have one : p < 1 := by nlinarith
  have strict := pow_right_strictAnti₀ hp one
  have i : 2*A+4 < 2*BA+1 :=
    (pow_lt_pow_iff_right_of_lt_one₀ hp one).mp (by
      rw [← measured]
      exact lt_add_of_pos_right _ (by positivity))
  have j : 2*A+4 < 2*BB :=
    (pow_lt_pow_iff_right_of_lt_one₀ hp one).mp (by
      rw [← measured]
      exact lt_add_of_pos_left _ (by positivity))
  have split : p^(2*A+4+1) + p^(2*A+4+2) = p^(2*A+4) := by
    rw [pow_add _ (2*A+4) 1,pow_add _ (2*A+4) 2,pow_one,← mul_add,gold,mul_one]
  have a : p^(2*BA+1) ≤ p^(2*A+4+1) := strict.antitone (by omega)
  have b : p^(2*BB) ≤ p^(2*A+4+2) := strict.antitone (by omega)
  have ea : 2*BA+1 = 2*A+4+1 := strict.injective (by linarith)
  have eb : 2*BB = 2*A+4+2 := strict.injective (by linarith)
  omega

#print axioms one_origin_first


#print axioms one_origin
#print axioms one_origin_price
#print axioms no_label
#print axioms opened_trace
#print axioms opening_error
#print axioms opening_count

end OlderReadings

section BirthReturn
open scoped InnerProductSpace
variable {H : Type*} [NormedAddCommGroup H] [InnerProductSpace ℝ H]

/-- x is the returned raw control. y is the return from the two
births. The accepted effect P checks the retained name together
with the public answer. z is the component of y at the old port. -/
theorem parent_overlap (P : H →ₗ[ℝ] H) (x y z : H)
    (sym : ∀ a b, ⟪P a,b⟫_ℝ = ⟪a,P b⟫_ℝ) (hx : ‖x‖ = 1) (hy : ‖y‖ = 1) :
    ⟪x,y⟫_ℝ ≤ ‖P z‖ + ‖P (y-z)‖ + ‖x-P x‖ := by
  have f := real_inner_le_norm (x-P x) y
  rw [inner_sub_left,sym,hy,mul_one] at f
  have g := real_inner_le_norm x (P y)
  rw [hx,one_mul] at g
  have t := norm_add_le (P z) (P (y-z))
  have eq : z+(y-z) = y := by abel
  rw [← map_add,eq] at t
  linarith

/-- Both controls have overlap t with the same two-birth output y.
On its old-port component z the two joint tests can accept total
power at most t^2, because their report sectors are disjoint.
Allow arbitrary errors, including failure to restore a basis name. -/
theorem parent_floor (P Q : H →ₗ[ℝ] H) (x w y z : H) (t : ℝ)
    (p : ∀ a b, ⟪P a,b⟫_ℝ = ⟪a,P b⟫_ℝ) (q : ∀ a b, ⟪Q a,b⟫_ℝ = ⟪a,Q b⟫_ℝ)
    (hx : ‖x‖ = 1) (hw : ‖w‖ = 1) (hy : ‖y‖ = 1)
    (ht : 0 ≤ t) (a : ⟪x,y⟫_ℝ = t) (b : ⟪w,y⟫_ℝ = t)
    (ports : ‖P z‖^2 + ‖Q z‖^2 ≤ t^2)
    (rest : ‖P (y-z)‖^2 + ‖Q (y-z)‖^2 ≤ ‖y-z‖^2) :
    (2-Real.sqrt 2)^2*t^2/4 ≤ ‖y-z‖^2 + ‖x-P x‖^2 + ‖w-Q w‖^2 := by
  have p₀ := parent_overlap P x y z p hx hy
  have p₁ := parent_overlap Q w y z q hw hy
  rw [a] at p₀
  rw [b] at p₁
  have rt : (Real.sqrt 2)^2 = 2 := Real.sq_sqrt (by norm_num)
  have s : ‖P z‖ + ‖Q z‖ ≤ Real.sqrt 2*t := by
    have step : (‖P z‖ + ‖Q z‖)^2 ≤ (Real.sqrt 2*t)^2 := by
      rw [mul_pow,rt]
      nlinarith [sq_nonneg (‖P z‖ - ‖Q z‖)]
    exact le_of_sq_le_sq step (by positivity)
  let r := ‖P (y-z)‖
  let u := ‖Q (y-z)‖
  let v := ‖x-P x‖
  let d := ‖w-Q w‖
  have lo : 0 ≤ (2-Real.sqrt 2)*t := by
    exact mul_nonneg (by nlinarith [Real.sqrt_nonneg 2]) ht
  have gap : (2-Real.sqrt 2)*t ≤ r+u+v+d := by
    unfold r u v d
    linarith
  have sq := pow_le_pow_left₀ lo gap 2
  rw [mul_pow] at sq
  have four : (r+u+v+d)^2 ≤ 4*(r^2+u^2+v^2+d^2) := by
    linarith [sq_nonneg (r-u),sq_nonneg (v-d),sq_nonneg (r+u-v-d)]
  change r^2+u^2 ≤ _ at rest
  change _ ≤ ‖y-z‖^2+v^2+d^2
  linarith

#print axioms parent_overlap
#print axioms parent_floor
end BirthReturn


section OneOutput

/-- In each sector of the public record one of the two raw names
would refute it. a is that coordinate, b the normalized remainder
of the birth direction, d the power outside their plane. -/
theorem output_sector (α β t c k a b d : ℝ)
    (hb : 0 < β) (ha : k < α) (hk : k ≤ β)
    (norm : t^2+c^2 = 1) (root : k*(α+β-k)=α*β*t^2)
    (hd : 0 ≤ d) :
    k*(a^2+b^2+d) ≤ α*a^2+β*((c*a-t*b)^2+d) := by
  let m := α+β*c^2-k
  have hm : 0 < m := by
    unfold m
    linarith [mul_nonneg hb.le (sq_nonneg c)]
  have det : m*(β*t^2-k)=(β*c*t)^2 := by
    unfold m
    linear_combination -root - β*k*norm
  have sq : m*(α*a^2+β*(c*a-t*b)^2-k*(a^2+b^2)) =
      (m*a-β*c*t*b)^2 := by
    unfold m at det ⊢
    linear_combination b^2*det
  have pos : 0 ≤ α*a^2+β*(c*a-t*b)^2-k*(a^2+b^2) := by
    apply nonneg_of_mul_nonneg_right _ hm
    rw [sq]
    exact sq_nonneg _
  linarith [mul_le_mul_of_nonneg_right hk hd]

/-- Sum over every hidden coordinate and every already delivered
answer, allowing arbitrary purifications. No comparison of the
operation on different input preparations is needed. -/
theorem output_floor {ι : Type*} [Fintype ι] (α β t c k f e : ℝ)
    (hb : 0 < β) (ha : k < α) (hk : k ≤ β)
    (norm : t^2+c^2 = 1) (root : k*(α+β-k)=α*β*t^2)
    (a b d : ι → ℝ) (hd : ∀ i, 0 ≤ d i)
    (mass : ∑ i, (a i^2+b i^2+d i) = 1)
    (raw : ∑ i, a i^2 ≤ f) (back : ∑ i, ((c*a i-t*b i)^2+d i) ≤ e)
    (hp : 0 < α) : k ≤ α*f+β*e := by
  have total := Finset.sum_le_sum (s := Finset.univ)
    (fun i _ => output_sector α β t c k (a i) (b i) (d i) hb ha hk norm root (hd i))
  rw [Finset.sum_add_distrib, ← Finset.mul_sum, ← Finset.mul_sum,
    ← Finset.mul_sum, mass, mul_one] at total
  exact total.trans (add_le_add (mul_le_mul_of_nonneg_left raw hp.le)
    (mul_le_mul_of_nonneg_left back hb.le))

#print axioms output_sector
#print axioms output_floor
end OneOutput

end D0.FirstExposure
