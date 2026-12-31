import GRFinish
import D0.Foundation.ComparisonExchange
import D0.Foundation.DirectedObjections

/-!
A consequence on the same family, with a different conclusion from
D0.GRFinish.Family.sameFamily. We ask whether the old comparisons can
be made consistently. No identification of an actual paid action or
admission of the programs is inferred. The missing physical step is why
a verification must instantiate these comparisons on the same data.
-/
namespace D0.GRFinish

open Filter Topology D0.Foundation.ComparisonExchange

namespace Reading

/-- Two proofs of the same old assertion can use different histories
and take different numbers of steps. The correspondence of the old
origins must be given independently of their resulting signs.
On the interior, the same translations apply before and after the
temporary hypothesis. No decoder for "sign was preserved" is required. -/
structure Origins (q : Reading) where
  H₀ : Type
  H₁ : Type
  Q₀ : Type
  Q₁ : Type
  p : Presentation H₀ (Fin q.size) Q₀
  r : Presentation H₁ (Fin q.size) Q₁
  reindex : Fin q.size ≃ Fin q.size
  toR : Fin q.size → (Q₀ → Bool) → Q₁ → Bool
  toP : Fin q.size → (Q₁ → Bool) → Q₀ → Bool
  lists₀ : ∀ i, i ∈ q.left ↔ i ∈ p.retained
  lists₁ : ∀ i, i ∈ q.right ↔ i ∈ r.retained
  initial₀ : ∀ i, i ∉ q.last → toR i (p.initial i) = r.initial (reindex i)
  terminal₀ : ∀ i, i ∉ q.last → toR i (p.terminal i) = r.terminal (reindex i)
  initial₁ : ∀ i, i ∉ q.last → toP i (r.initial (reindex i)) = p.initial i
  terminal₁ : ∀ i, i ∉ q.last → toP i (r.terminal (reindex i)) = p.terminal i

theorem Origins.same {q : Reading} (o : q.Origins) (i : Fin q.size) (hi : i ∉ q.last) :
    i ∈ q.left ↔ o.reindex i ∈ q.right := by
  rw [o.lists₀, o.lists₁, o.p.retained_eq, o.r.retained_eq]
  constructor
  · intro h
    exact (o.initial₀ i hi).symm.trans ((congrArg (o.toR i) h).trans (o.terminal₀ i hi))
  · intro h
    exact (o.initial₁ i hi).symm.trans ((congrArg (o.toP i) h).trans (o.terminal₁ i hi))

theorem Origins.bound {q : Reading} (o : q.Origins) : q.bound := by
  let right := q.right.map o.reindex.symm.toEmbedding
  have align (i : Fin q.size) (hi : i ∉ q.last) : i ∈ q.left ↔ i ∈ right := by
    rw [o.same i hi]
    simp [right]
  simpa [Reading.bound, right] using D0GRExecution.kept_count_bound q.left right q.last align

/-- The old polarity is still open immediately before a binary premise
settles it. Both submissions have a common possible prior context for
each interior address. Extra information at other addresses is free.
The alignments refer to actual occurrences in the two signed lists. -/
structure Decision (q : Reading) where
  Hist : Type
  Context : Type
  old : Hist → Bool
  premise : Hist → Bool
  prior : Hist → Context
  complete : ∀ i j, prior i = prior j → premise i = premise j → old i = old j
  run₀ : Fin q.size → Hist
  run₁ : Fin q.size → Hist
  index₀ : Fin q.size ≃ Fin q.size
  index₁ : Fin q.size ≃ Fin q.size
  left : ∀ i, index₀ i ∈ q.left ↔ old (run₀ i) = premise (run₀ i)
  right : ∀ i, index₁ i ∈ q.right ↔ old (run₁ i) = premise (run₁ i)
  exposed : ∀ i, i ∉ q.last →
    prior (run₀ i) = prior (run₁ i) ∧ unresolved old prior (run₀ i)

private theorem count_hits {N : ℕ} (u : Finset (Fin N)) (e : Fin N ≃ Fin N)
    (a b : Fin N → Bool) (observed : ∀ i, e i ∈ u ↔ a i = b i) :
    (∑ i, hit (a i) (b i)) = u.card := by
  have h : (∑ i, if e i ∈ u then (1 : ℤ) else 0) =
      ∑ i, if i ∈ u then (1 : ℤ) else 0 :=
    e.sum_comp (fun j => if j ∈ u then (1 : ℤ) else 0)
  simp only [observed] at h
  rw [Finset.sum_boole] at h
  simpa [hit] using h

theorem Decision.bound {q : Reading} (d : q.Decision) : q.bound := by
  have h := prior_difference d.old d.premise d.prior d.complete
    d.run₀ d.run₁ q.last d.exposed
  rw [count_hits q.left d.index₀ (fun i => d.old (d.run₀ i))
      (fun i => d.premise (d.run₀ i)) d.left,
      count_hits q.right d.index₁ (fun i => d.old (d.run₁ i))
      (fun i => d.premise (d.run₁ i)) d.right] at h
  rw [abs_le] at h
  unfold Reading.bound
  omega

/-- The argument need not use the same means of proof on every
coordinate, side, copy or level. -/
def supported (q : Reading) : Prop := Nonempty q.Origins ∨ Nonempty q.Decision

theorem supported_bound {q : Reading} (p : q.supported) : q.bound := by
  rcases p with o | d
  · exact o.some.bound
  · exact d.some.bound

/-- On the original finite lists every compatible alignment has the
stated form of a decision. This is an algebraic converse. It does not
give a physical holder access to the constructed map. -/
theorem decision_of_lists {q : Reading} (ok : q.possible) : Nonempty q.Decision := by
  obtain ⟨p, r, write, read, valid⟩ := ok
  let H := Fin q.size × Bool × Bool
  let old : H → Bool := fun x => write x.1 x.2.2
  let premise : H → Bool := fun x =>
    D0GRExecution.delivered (if x.2.1 then q.right.image r else q.left.image p) x.1 (old x)
  let prior : H → Fin q.size × Option Bool := fun x =>
    (x.1, if x.1 ∈ q.last then some x.2.2 else none)
  have read_inside (x : H) (hx : x.1 ∉ q.last) : read x.1 (premise x) = x.2.2 := by
    rcases x with ⟨i, s, m⟩
    have h := valid i hx m
    cases s
    · exact h.1
    · exact h.2
  have member (w : Finset (Fin q.size)) (f : Equiv.Perm (Fin q.size))
      (i : Fin q.size) (b : Bool) :
      f.symm i ∈ w ↔ b = D0GRExecution.delivered (w.image f) i b := by
    have h : i ∈ w.image f ↔ f.symm i ∈ w := by
      simp [Finset.mem_image, ← Equiv.eq_symm_apply]
    unfold D0GRExecution.delivered
    rw [← h]
    by_cases hi : i ∈ w.image f <;> cases b <;> simp [hi]
  refine ⟨⟨H, _, old, premise, prior, ?_, (fun i => (i, false, false)),
    (fun i => (i, true, false)), p.symm, r.symm,
    (fun i => member _ p i (write i false)), (fun i => member _ r i (write i false)), ?_⟩⟩
  · rintro ⟨i, s, m⟩ ⟨j, t, u⟩ same letter
    have eq : i = j := congrArg Prod.fst same
    subst j
    have hm : m = u := by
      by_cases hi : i ∈ q.last
      · simpa [prior, hi] using same
      · exact (read_inside (i, s, m) hi).symm.trans
          ((congrArg (read i) letter).trans (read_inside (i, t, u) hi))
    exact congrArg (write i) hm
  · intro i hi
    refine ⟨rfl, (i, false, true), ?_, ?_⟩
    · simp [prior, hi]
    · exact (write i).injective.ne (by decide : false ≠ true)

/-- As a bare existence assertion the criterion is equivalent to the
finite bound. A physical proof has to obtain the histories upstream. -/
theorem supported_iff_possible (q : Reading) : q.supported ↔ q.possible :=
  ⟨fun h => (D0GRExecution.first_reading_iff q.left q.right q.last).mpr
    (supported_bound h), fun h => Or.inr (decision_of_lists h)⟩

/-- The two literal occupied exchanges are a normal form for the
feasibility of these questions. No assertion of unique hardware. -/
theorem supported_iff_exchanges (q : Reading) :
    q.supported ↔ D0GRExecution.oldComparison q.left q.right q.last :=
  q.supported_iff_possible.trans (D0GRExecution.early_iff_old q.left q.right q.last)

end Reading

namespace Family

variable (F : Family)

/-- Only the geometric right inverse is needed to read the complete
limiting source from its pullback, independently of any action price. -/
theorem source_of_counts
    (count : ∀ t, F.tests t Reading.bound → F.small t (fun n => (F.stage t n).pull))
    (t : F.Tape) (right : ∀ n,
      Function.RightInverse (F.stage t n).lift (F.stage t n).project)
    (counts : F.tests t Reading.bound) :
    Tendsto (fun n => ‖(F.stage t n).source‖) atTop (𝓝 0) := by
  refine squeeze_zero (fun _ => norm_nonneg _) (fun n => ?_) (count t counts)
  let s := F.stage t n
  have reconstruct : s.pull.comp s.lift = s.source :=
    ContinuousLinearMap.ext fun x => congrArg s.source (right n x)
  calc
    ‖s.source‖ = ‖s.pull.comp s.lift‖ := congrArg norm reconstruct.symm
    _ ≤ ‖s.pull‖ * ‖s.lift‖ := s.pull.opNorm_comp_le s.lift
    _ ≤ (1 + ‖s.lift‖) * ‖s.pull‖ := by
      rw [mul_comm]
      exact mul_le_mul_of_nonneg_right (by simp) (norm_nonneg _)

/-- This implication uses the count estimate and forward limit for
the full 74 signed directions. It does not use Admission or Work. -/
theorem from_origins
    (count : ∀ t, F.tests t Reading.bound → F.small t (fun n => (F.stage t n).pull))
    (forward : ∀ t x, F.tends t x →
      Tendsto (fun n => ‖(F.stage t n).source‖) atTop (𝓝 0) → F.solves x)
    (t : F.Tape) (x : F.Field) (tends : F.tends t x)
    (right : ∀ n, Function.RightInverse (F.stage t n).lift (F.stage t n).project)
    (proofs : F.tests t Reading.supported) : F.solves x := by
  apply forward t x tends
  apply F.source_of_counts count t right
  intro n c i sign
  exact Reading.supported_bound (proofs n c i sign)

/-- The converse concerns the *possibility* of compatible lists, not
a claim that every implementation physically issues those lists. -/
theorem compatible_iff (limits : F.Limits)
    (right : ∀ t n, Function.RightInverse (F.stage t n).lift (F.stage t n).project)
    (x : F.Field) :
    F.solves x ↔ ∃ t, F.tends t x ∧ F.tests t Reading.possible := by
  constructor
  · intro sol
    obtain ⟨t, _, tends, bounds⟩ := limits.backward x sol
    exact ⟨t, tends, (F.capacity t).mpr bounds⟩
  · rintro ⟨t, tends, ok⟩
    exact limits.forward t x tends
      (F.source_of_counts limits.count t (right t) ((F.capacity t).mp ok))

/-- Violating the equations forces a particular lost comparison on
one real question. The quantifier over the family has not changed. -/
theorem obstruction (limits : F.Limits)
    (t : F.Tape) (x : F.Field) (tends : F.tends t x)
    (right : ∀ n, Function.RightInverse (F.stage t n).lift (F.stage t n).project)
    (fails : ¬F.solves x) :
    ∃ n c i sign, let q := F.question t n c i sign
                  ¬q.possible ∧ ¬q.supported := by
  by_contra! all
  apply fails
  apply limits.forward t x tends
  apply F.source_of_counts limits.count t right
  intro n c i sign
  let q := F.question t n c i sign
  by_cases h : q.possible
  · exact (D0GRExecution.first_reading_iff q.left q.right q.last).mp h
  · apply Reading.supported_bound
    by_contra hs
    exact all n c i sign ⟨h, hs⟩

end Family

/-! ## From signed objections to the four-list term of the same execution -/

namespace Orders

open D0 D0.Claims D0.Foundation.DirectedObjections D0GRExecution

/-- The two owners list exactly the same eight names in different orders. -/
def index : Fin 8 → Fin 8 := ![0,4,3,7,1,5,2,6]

def value (a : Fin 8) : Quaternion ℤ := issuedSign (index a)

local instance : DecidableEq (Quaternion ℤ) := fun x y =>
  decidable_of_iff (x.re = y.re ∧ x.imI = y.imI ∧ x.imJ = y.imJ ∧ x.imK = y.imK)
    QuaternionAlgebra.ext_iff.symm

theorem injective : Function.Injective value := by
  unfold Function.Injective
  decide +kernel

theorem product : ∀ i j, value (Q8.mul i j) = value i * value j := by decide +kernel

theorem inverse : ∀ i, value (Q8.inv i) = star (value i) := by decide +kernel

theorem opposite : ∀ i, value (Q8.mul 1 i) = -value i := by decide +kernel

theorem old_match (a c d b : Fin 8) :
    response a c d b = oldMatch (value a) (value c) (value d) (value b) := by
  have transfer (i j k) :
      value (extend i j k) = value j * star (value i) * value k := by
    rw [extend, product, product, inverse]
  unfold response oldMatch
  simp only [← transfer, ← opposite, injective.eq_iff]

variable {I J K L : Type*} [Fintype I] [Fintype J] [Fintype K] [Fintype L]

def signed (s : Bool) (x : Omega8) := value (label s x)

def determinant (s : Bool) (a : I → Omega8) (c : J → Omega8)
    (d : K → Omega8) (b : L → Omega8) : ℤ :=
  (oldRows (∑ i, signed s (a i)) (∑ j, signed s (c j))
    (∑ k, signed s (d k)) (∑ l, signed s (b l))).det

theorem response_sum (s : Bool) (a : I → Omega8) (c : J → Omega8)
    (d : K → Omega8) (b : L → Omega8) :
    (∑ i, ∑ j, ∑ k, ∑ l,
      response (label s (a i)) (label s (c j)) (label s (d k)) (label s (b l))) =
      determinant s a c d b := by
  simp_rw [old_match]
  exact price_determinant (fun i => index (label s (a i))) (fun j => index (label s (c j)))
    (fun k => index (label s (d k))) (fun l => index (label s (b l)))

/-- A competing derivation uses only the three supplied questions.
It agrees with the old issue at a and objects to the proposed result at d. -/
def objection (ask : Questions) (a c d result : Omega8) : Prop :=
  ∃ w, allowed w ∧ run ask w a = c ∧ run ask w d ≠ result

/-- No putative physical readout, cost, linearity or group operation
is assumed of the two reported answers p and q. A difference from
the determinant exhibits a specific disputed answer. -/
theorem determinant_or_objection (ask : Questions) (h : ∀ u, u ≠ A → distinguishes u (ask u)) :
    ∃ s, Function.Bijective (label s) ∧ (∀ g, produces ask s g) ∧
    ∀ (a : I → Omega8) (c : J → Omega8) (d : K → Omega8) (b : L → Omega8)
      (p q : I → J → K → L → Omega8),
      (∑ i, ∑ j, ∑ k, ∑ l, contrast (p i j k l) (q i j k l) (b l)) =
        determinant s a c d b ∨
      ∃ i j k l, objection ask (a i) (c j) (d k) (p i j k l) ∨
        objection ask (a i) (d k) (c j) (q i j k l) := by
  obtain ⟨s, bij, gen⟩ := all_eight ask h
  refine ⟨s, bij, gen, ?_⟩
  intro a c d b p q
  by_cases bad : ∃ i j k l, objection ask (a i) (c j) (d k) (p i j k l) ∨
      objection ask (a i) (d k) (c j) (q i j k l)
  · exact Or.inr bad
  left
  rw [← response_sum]
  refine Finset.sum_congr rfl fun i _ => Finset.sum_congr rfl fun j _ =>
    Finset.sum_congr rfl fun k _ => Finset.sum_congr rfl fun l _ => ?_
  apply read_contrast
  · obtain ⟨v, hv, vc, act⟩ := other_start gen (a i) (c j)
    have same : run ask v (d k) = p i j k l := by
      by_contra diff
      exact bad ⟨i, j, k, l, Or.inl ⟨v, hv, vc, diff⟩⟩
    rw [← same, act]
  · obtain ⟨v, hv, vd, act⟩ := other_start gen (a i) (d k)
    have same : run ask v (c j) = q i j k l := by
      by_contra diff
      exact bad ⟨i, j, k, l, Or.inr ⟨v, hv, vd, diff⟩⟩
    rw [← same, act]


theorem scalar : ∀ g, returned g = (value g).re := by decide +kernel

/-- For the actual count of returns the two-list pairing is forced by
the Cartesian range of the two quantifiers. Linearity is a conclusion. -/
theorem paired_return (s : Bool) (a : I → Omega8) (b : J → Omega8) :
    (∑ i, ∑ j, returned (Q8.mul (label s (a i)) (label s (b j)))) =
      ((∑ i, signed s (a i)) * (∑ j, signed s (b j))).re := by
  simp only [scalar, product, signed, Finset.sum_mul, Finset.mul_sum, re_of_old_sum]
  exact Finset.sum_comm

theorem opposite_frame (x : Omega8) :
    signed true x = star (signed false x) := by
  revert x
  decide +kernel

/-- Reversing the global direction reverses the oriented determinant.
One must reverse the convention of positive order at the same time. -/
theorem determinant_frame (a : I → Omega8) (c : J → Omega8)
    (d : K → Omega8) (b : L → Omega8) :
    determinant true a c d b = -determinant false a c d b := by
  have flip (x y z t : Quaternion ℤ) :
      (oldRows (star x) (star y) (star z) (star t)).det = -(oldRows x y z t).det := by
    apply mul_left_cancel₀ (by decide : (2 : ℤ) ≠ 0)
    rw [mul_neg, ← two_old_orders, ← two_old_orders]
    simp [orderDifference, Quaternion.re_mul, Quaternion.imI_mul,
      Quaternion.imJ_mul, Quaternion.imK_mul]
    ring
  unfold determinant
  simp only [opposite_frame, ← star_sum, flip]

/-! ## Three old allegations, two ways to interchange adjacent ones -/

section Three

variable {ι : Type*} {G : Type*} [AddCommGroup G]

/-- A full chronology i,j,k may be checked by opening at the first
or at the last adjacent pair. The two accounts p and q are kept
independent. Any additional common contribution from that pair
drops out of their mixed difference. -/
def interchange (p q : ι → ι → ι → G) (i j k : ι) :=
  (p i j k - p j i k) - (q k i j - q k j i)

def cycleSum (d : ι → ι → ι → G) (i j k : ι) := d i j k + d j k i + d k i j

def alternating (r : ι → ι → ι → G) (i j k : ι) :=
  r i j k - r j i k + r j k i - r k j i + r k i j - r i k j

theorem interchange_cycle (p q : ι → ι → ι → G) (i j k : ι) :
    cycleSum (interchange p q) i j k = alternating (p - q) i j k := by
  simp only [interchange, cycleSum, alternating, Pi.sub_apply]
  abel

theorem no_mark (p : ι → ι → ι → G) (i j k : ι) :
    cycleSum (interchange p p) i j k = 0 := by
  rw [interchange_cycle, sub_self]
  simp [alternating]

theorem slot_contributions (p q : ι → ι → ι → G) (a b c : ι → G)
    (h : ∀ i j k, p i j k - q i j k = a i + b j + c k) (i j k : ι) :
    cycleSum (interchange p q) i j k = 0 := by
  rw [interchange_cycle]
  simp only [alternating, Pi.sub_apply, h]
  abel

theorem disputed_opening (p q : ι → ι → ι → G) (i j k : ι)
    (nonzero : cycleSum (interchange p q) i j k ≠ 0) :
    p i j k ≠ q i j k ∨ p j i k ≠ q j i k ∨ p j k i ≠ q j k i ∨
    p k j i ≠ q k j i ∨ p k i j ≠ q k i j ∨ p i k j ≠ q i k j := by
  by_contra! eq
  obtain ⟨a, b, c, d, e, f⟩ := eq
  rw [interchange_cycle] at nonzero
  simp [alternating, a, b, c, d, e, f] at nonzero

end Three

/-- Circularity check. Assigning values to the six chronologies after
seeing the differences adds nothing: precisely the vanishing cycle
admits such a solution. Actual earlier reports are needed. -/
theorem six_iff (x y z : ℤ) :
    (∃ a b c d e f : ℤ, (a - b) - (e - d) = x ∧
      (c - d) - (a - f) = y ∧ (e - f) - (c - b) = z) ↔ x + y + z = 0 := by
  constructor
  · rintro ⟨a,b,c,d,e,f,rfl,rfl,rfl⟩
    ring
  · intro hz
    exact ⟨0, -x, y, 0, 0, 0, by omega, by omega, by omega⟩


/-- Concatenation itself only needs to represent chronological
composition. The fixed scalar reading can be applied on the same old
evidence before any subtraction. -/
theorem double_commutator {ι R G : Type*} [Ring R] [AddCommGroup G]
    (read : R →+ G) (t : ι → R) (i j k : ι) :
    let pair := t i * t j - t j * t i
    let account := fun r s u => read (t r * t s * t u)
    read (pair * t k - t k * pair) = interchange account account i j k := by
  simp only [interchange, sub_mul, mul_sub, ← mul_assoc, map_sub]

theorem three_questions {ι : Type*} (account d : ι → ι → ι → ℝ)
    (i j k : ι) (h : ℝ)
    (paired : ∀ x y z, |d x y z - interchange account account x y z| ≤ h) :
    |cycleSum d i j k| ≤ 3 * h := by
  have same := no_mark account i j k
  unfold cycleSum at *
  rw [abs_le]
  have a := abs_le.mp (paired i j k)
  have b := abs_le.mp (paired j k i)
  have c := abs_le.mp (paired k i j)
  constructor <;> linarith

/-- A sharp algebraic bound; this construction depends on the proposed
differences and so cannot be their independent physical source. -/
theorem projected {ι : Type*} (d : ι → ι → ι → ℝ)
    (skew : ∀ x y z, d x y z = -d y x z) (i j k : ι) :
    let account : ι → ι → ι → ℝ := fun a b c => -d b c a / 3
    interchange account account i j k = d i j k - cycleSum d i j k / 3 := by
  dsimp only [interchange, cycleSum]
  rw [skew j i k, skew i k j]
  ring

/-- Any internal state space, with arbitrary memory. The early and late
readings count fixed old histories at the actual two cuts of one word.
The argument does not require either segment to be invertible. -/
theorem unmarked_cuts {ι X Y : Type} [Fintype X] [Fintype Y]
    (u : ι → ι → ι → X → Y) (v : ι → ι → ι → Y → X) (i j k : ι) :
    let p := fun a b c => ((Function.fixedPoints (v a b c ∘ u a b c)).ncard : ℤ)
    let q := fun a b c => ((Function.fixedPoints (u a b c ∘ v a b c)).ncard : ℤ)
    cycleSum (interchange p q) i j k = 0 := by
  intro p q
  have eq : p = q := by
    funext a b c
    exact congrArg Nat.cast (move_cut (u a b c) (v a b c)).ncard_eq
  rw [eq]
  exact no_mark q i j k


section Continuing

variable {B V : Type*} [AddCommGroup B] [Module ℝ B] [AddCommGroup V] [Module ℝ V]

/-- These are operations on the whole comparison record, including
any extra readable degrees of freedom. -/
def diff (S T : Module.End ℝ B) : Module.End ℝ B := S * T - T * S

def part (p : B →ₗ[ℝ] V) (j : V →ₗ[ℝ] B) (S : Module.End ℝ B) : Module.End ℝ V :=
  p.comp (S.comp j)

/-- Test exactly the old discrepancy that vanishes at the chosen cut. -/
def remainder (p : B →ₗ[ℝ] V) (j : V →ₗ[ℝ] B) (x : B) := x - j (p x)

def extra (p : B →ₗ[ℝ] V) (j : V →ₗ[ℝ] B) (S T : Module.End ℝ B) (v : V) :=
  p (S (remainder p j (T (j v)))) - p (T (remainder p j (S (j v))))

theorem cut_commutator (p : B →ₗ[ℝ] V) (j : V →ₗ[ℝ] B) (S T : Module.End ℝ B) (v : V) :
    diff (part p j S) (part p j T) v + extra p j S T v = part p j (diff S T) v := by
  simp only [diff, part, extra, remainder, LinearMap.comp_apply, LinearMap.sub_apply,
    Module.End.mul_apply, map_sub]
  abel

theorem projection_cycle (p : B →ₗ[ℝ] V) (j : V →ₗ[ℝ] B)
    (X Y Z : Module.End ℝ B) (v : V) :
    diff (part p j (diff X Y)) (part p j Z) v +
      diff (part p j (diff Y Z)) (part p j X) v +
      diff (part p j (diff Z X)) (part p j Y) v =
    -(extra p j (diff X Y) Z v + extra p j (diff Y Z) X v + extra p j (diff Z X) Y v) := by
  rw [eq_neg_iff_add_eq_zero]
  have sum : ∀ a b c d e f : V, a+b+c+(d+e+f) = (a+d)+(b+e)+(c+f) := by
    intros; abel
  rw [sum, cut_commutator, cut_commutator, cut_commutator]
  simp only [diff, part, LinearMap.comp_apply, LinearMap.sub_apply, Module.End.mul_apply,
    map_sub]
  abel

/-- A required comparison is independent of the internal presentation.
The condition is on the two-step order difference, not on either step. -/
def oldOnly (p : B →ₗ[ℝ] V) (S : Module.End ℝ B) :=
  ∀ x y, p x = p y → p (S x) = p (S y)

theorem remainder_zero {p : B →ₗ[ℝ] V} {j : V →ₗ[ℝ] B}
    (sectionEq : Function.RightInverse j p) (x : B) :
    p (remainder p j x) = 0 := by
  rw [remainder, map_sub, sectionEq (p x), sub_self]

theorem only_zero {p : B →ₗ[ℝ] V} {S : Module.End ℝ B} (h : oldOnly p S)
    {x : B} (hx : p x = 0) : p (S x) = 0 := by
  rw [h x 0 (by rw [hx, map_zero]), map_zero, map_zero]

theorem no_extra {p : B →ₗ[ℝ] V} {j : V →ₗ[ℝ] B}
    (sectionEq : Function.RightInverse j p) {S : Module.End ℝ B}
    (same : oldOnly p S) (lifted : ∀ a, S (j a) = j (p (S (j a))))
    (T : Module.End ℝ B) (v : V) :
    extra p j S T v = 0 := by
  have close : remainder p j (S (j v)) = 0 := sub_eq_zero.mpr (lifted v)
  rw [extra, only_zero same (remainder_zero sectionEq _), close, map_zero, map_zero, sub_zero]

end Continuing

/-- It is enough to test both directions of the old order comparison.
If neither distinguishes two preparations with the same old reading,
an arbitrary intervening single step cannot contribute a hidden term.
The positive pairing here is on the whole apparatus, not the Lorentz
return form of oriented names. -/
theorem both_orders {B V : Type*} [NormedAddCommGroup B] [InnerProductSpace ℝ B]
    [NormedAddCommGroup V] [InnerProductSpace ℝ V]
    {p : B →ₗ[ℝ] V} {j : V →ₗ[ℝ] B} (sectionEq : Function.RightInverse j p)
    (read : ∀ x a, inner ℝ x (j a) = inner ℝ (p x) a)
    {S S' : Module.End ℝ B} (other : ∀ x y, inner ℝ x (S y) = inner ℝ (S' x) y)
    (left : oldOnly p S) (right : oldOnly p S') (T : Module.End ℝ B) (v : V) :
    extra p j S T v = 0 := by
  apply no_extra sectionEq left _ T v
  intro a
  let r := remainder p j (S (j a))
  have hr : p r = 0 := remainder_zero sectionEq _
  have first : inner ℝ r (S (j a)) = 0 := by
    rw [other, read, only_zero right hr, inner_zero_left]
  have second : inner ℝ r (j (p (S (j a)))) = 0 := by
    rw [read, hr, inner_zero_left]
  apply sub_eq_zero.mp
  change r = 0
  apply (inner_self_eq_zero (𝕜 := ℝ)).mp
  change inner ℝ r (S (j a) - j (p (S (j a)))) = 0
  rw [inner_sub_right, first, second, sub_zero]


section Four

variable {ι A : Type*} [AddCommGroup A]

/-- A four-word receipt, with no choice of where to start reading. -/
def noStart (p : ι → ι → ι → ι → A) := ∀ i j k l, p i j k l = p j k l i

def twoPairs (p : ι → ι → ι → ι → A) (i j k l : ι) : A :=
  (p i j k l - p j i k l) - (p i j l k - p j i l k)

theorem pairs_skew (p : ι → ι → ι → ι → A) (i j k l : ι) :
    twoPairs p i j k l = -twoPairs p j i k l ∧
    twoPairs p i j k l = -twoPairs p i j l k := by
  unfold twoPairs
  constructor <;> abel

theorem pairs_exchange {p : ι → ι → ι → ι → A} (h : noStart p) (i j k l : ι) :
    twoPairs p i j k l = twoPairs p k l i j := by
  unfold twoPairs
  have turn (r s t u) : p r s t u = p t u r s := (h r s t u).trans (h s t u r)
  rw [turn i j k l, turn j i k l, turn i j l k, turn j i l k]
  abel

/-- The last pair does not have to be marked as a separate test. The
old four-word count itself gives the signed mixed decision in (В7). -/
theorem pairs_as_interchange {p : ι → ι → ι → ι → A} (h : noStart p) (i j k l : ι) :
    let a := fun r s t => p r s t l
    twoPairs p i j k l = interchange a a i j k := by
  unfold twoPairs
  dsimp only [interchange]
  rw [h k i j l, h k j i l]

theorem pairs_cycle {p : ι → ι → ι → ι → A} (h : noStart p) (i j k l : ι) :
    twoPairs p i j k l + twoPairs p j k i l + twoPairs p k i j l = 0 := by
  rw [pairs_as_interchange h, pairs_as_interchange h, pairs_as_interchange h]
  exact no_mark (fun r s t => p r s t l) i j k

/-- This includes partial information which never has to be observed
and irreversible substeps. Count one history for each fixed old start. -/
noncomputable def oldFour {X : Type} [Fintype X] (t : ι → X → X) (i j k l : ι) : ℤ :=
  (Function.fixedPoints (t i ∘ t j ∘ t k ∘ t l)).ncard

theorem four_no_start {X : Type} [Fintype X] (t : ι → X → X) : noStart (oldFour t) := by
  intro i j k l
  exact congrArg Nat.cast (move_cut (t j ∘ t k ∘ t l) (t i)).ncard_eq

theorem every_word {X : Type} [Fintype X] (t : ι → X → X) (i j k l : ι) :
    twoPairs (oldFour t) i j k l + twoPairs (oldFour t) j k i l +
      twoPairs (oldFour t) k i j l = 0 :=
  pairs_cycle (four_no_start t) i j k l

end Four

/-- Converse at the level of signed comparisons. It must not be used as
an identification of the physical carrier. -/
def fourAccount {ι : Type*} (c : ι → ι → ι → ι → ℚ) (i j k l : ι) : ℚ :=
  (c i j k l + c j k l i) / 6

theorem four_converse {ι : Type*} (c : ι → ι → ι → ι → ℚ)
    (left : ∀ i j k l, c i j k l = -c j i k l)
    (right : ∀ i j k l, c i j k l = -c i j l k)
    (pairs : ∀ i j k l, c i j k l = c k l i j)
    (cycle : ∀ i j k l, c i j k l + c j k i l + c k i j l = 0) :
    noStart (fourAccount c) ∧ twoPairs (fourAccount c) = c := by
  constructor
  · intro i j k l
    unfold fourAccount
    rw [pairs i j k l, add_comm]
  · funext i j k l
    unfold twoPairs fourAccount
    rw [left j i k l, left j i l k, right i j l k,
        right j k l i, right i k l j, left i k j l, pairs j l k i, pairs i l k j,
        left k j i l]
    linarith [cycle i j k l]


section Marked

variable {ι : Type*}

/-- Rotating the opening *with* the old origin and assigning different
roles to the same four letters need not coincide. This measures exactly
which part of that distinction survives the two comparisons. -/
theorem marked_difference {A : Type*} [AddCommGroup A] (p : ι → ι → ι → ι → A)
    (i j k l : ι) :
    let start := fun a b c => p a b c l
    let later := fun a b c => p b c l a
    twoPairs p i j k l + twoPairs p j k i l + twoPairs p k i j l =
      alternating (start - later) i j k := by
  intro start later
  rw [← interchange_cycle]
  rfl

/-- For a tensor skew in both pairs, the cyclic sum by itself already
forces symmetry under interchange of whole pairs. -/
theorem exchange_of_cycle (c : ι → ι → ι → ι → ℚ)
    (left : ∀ i j k l, c i j k l = -c j i k l)
    (right : ∀ i j k l, c i j k l = -c i j l k)
    (cycle : ∀ i j k l, c i j k l + c j k i l + c k i j l = 0) :
    ∀ i j k l, c i j k l = c k l i j := by
  intro i j k l
  have a := cycle i j k l
  have b := cycle i j l k
  have d := cycle k l i j
  have f := cycle k l j i
  rw [right i j l k, right j l i k, left l i j k] at b
  rw [left l i k j, right i l k j, left i k l j, right k i l j] at d
  rw [right k l j i, left l j k i, right j k l i] at f
  linarith

def average (c : ι → ι → ι → ι → ℚ) (i j k l : ι) : ℚ :=
  (c i j k l + c j k l i + c k l i j + c l i j k) / 12

theorem average_has_no_start (c : ι → ι → ι → ι → ℚ) : noStart (average c) := by
  intro i j k l
  unfold average
  ring

theorem preserves_iff (c : ι → ι → ι → ι → ℚ)
    (left : ∀ i j k l, c i j k l = -c j i k l)
    (right : ∀ i j k l, c i j k l = -c i j l k) :
    twoPairs (average c) = c ↔
      ∀ i j k l, c i j k l + c j k i l + c k i j l = 0 := by
  constructor
  · intro h i j k l
    rw [← h]
    exact pairs_cycle (average_has_no_start c) i j k l
  · intro cycle
    have ex := exchange_of_cycle c left right cycle
    have same : average c = fourAccount c := by
      funext i j k l
      unfold average fourAccount
      rw [ex k l i j, ex l i j k]
      ring
    rw [same]
    exact (four_converse c left right ex cycle).2

theorem project_once (c : ι → ι → ι → ι → ℚ) :
    let d := twoPairs (average c)
    twoPairs (average d) = d := by
  intro d
  exact (preserves_iff d (fun i j k l => (pairs_skew _ i j k l).1)
    (fun i j k l => (pairs_skew _ i j k l).2)).mpr (pairs_cycle (average_has_no_start c))

/-- Any old inversion commuting with the calls can be compared to the
actual return instead of comparing to the positive sign. -/
noncomputable def reversedFour {X : Type} [Fintype X] (z : X → X) (t : ι → X → X)
    (i j k l : ι) : ℤ :=
  (Function.fixedPoints (z ∘ t i ∘ t j ∘ t k ∘ t l)).ncard

theorem reversal_no_start {X : Type} [Fintype X] (z : X → X) (t : ι → X → X)
    (commutes : ∀ i, z ∘ t i = t i ∘ z) : noStart (reversedFour z t) := by
  intro i j k l
  change ((Function.fixedPoints ((z ∘ t i) ∘ t j ∘ t k ∘ t l)).ncard : ℤ) = _
  rw [commutes i]
  exact congrArg Nat.cast (move_cut (z ∘ t j ∘ t k ∘ t l) (t i)).ncard_eq

end Marked


section Handover

variable {ι : Type*}

/-- A and B need not implement the calls in the same manner or have
the same number of states. The word on X applies b first. -/
noncomputable def fromX {X Y : Type} [Fintype X]
    (a : ι → Y → X) (b : ι → X → Y) (i j k l : ι) : ℤ :=
  (Function.fixedPoints (a i ∘ b j ∘ a k ∘ b l)).ncard

theorem rotate_one {X Y : Type} [Fintype X] [Fintype Y]
    (a : ι → Y → X) (b : ι → X → Y) (i j k l : ι) :
    fromX a b i j k l = fromX b a j k l i :=
  congrArg Nat.cast (move_cut (b j ∘ a k ∘ b l) (a i)).ncard_eq

variable {G : Type*} [AddCommGroup G]

def sum3 (p : ι → ι → ι → ι → G) (i j k l : ι) :=
  twoPairs p i j k l + twoPairs p j k i l + twoPairs p k i j l

def alternatingSides (p q : ι → ι → ι → ι → G) : Prop :=
  (∀ i j k l, p i j k l = q j k l i) ∧ (∀ i j k l, q i j k l = p j k l i)

theorem rotating_twice {p q : ι → ι → ι → ι → G} (h : alternatingSides p q)
    (i j k l : ι) : twoPairs p i j k l = twoPairs p k l i j := by
  have r (x y z w) := (h.1 x y z w).trans (h.2 y z w x)
  unfold twoPairs
  rw [r i j k l, r j i k l, r i j l k, r j i l k]
  abel

theorem opposite_sums {p q : ι → ι → ι → ι → G} (h : alternatingSides p q)
    (i j k l : ι) : sum3 p i j k l + sum3 q i j k l = 0 := by
  have c : noStart (p+q) := by
    intro x y z w
    simp only [Pi.add_apply]
    rw [h.1 x y z w, h.2 x y z w, add_comm]
  have z := pairs_cycle c i j k l
  rw [← z]
  simp only [sum3, twoPairs, Pi.add_apply]
  abel

theorem sum3_anti {p q : ι → ι → ι → ι → G} (h : alternatingSides p q)
    (i j k l : ι) :
    sum3 p i j k l = -sum3 p j i k l ∧
    sum3 p i j k l = -sum3 p i k j l ∧
    sum3 p i j k l = -sum3 p i j l k := by
  unfold sum3
  refine ⟨?_, ?_, ?_⟩
  · rw [(pairs_skew p j i k l).1, (pairs_skew p i k j l).1, (pairs_skew p k j i l).1]
    abel
  · rw [(pairs_skew p j i k l).1, (pairs_skew p i k j l).1, (pairs_skew p k j i l).1]
    abel
  · rw [(pairs_skew p i j l k).2, rotating_twice h j l i k,
        rotating_twice h l i j k, (pairs_skew p i k j l).1, (pairs_skew p j k l i).2]
    abel

/-- In dimension four only one old binary comparison remains after
alternating the holders. The signs are calibrated on the same old order. -/
theorem one_question {p q : Fin 4 → Fin 4 → Fin 4 → Fin 4 → ℤ}
    (h : alternatingSides p q)
    (answer : 0 < sum3 p 0 1 2 3 ↔ 0 < sum3 q 0 1 2 3) :
    (∀ i j k l, sum3 p i j k l = 0) ∧ (∀ i j k l, sum3 q i j k l = 0) := by
  have base : sum3 p 0 1 2 3 = 0 := by
    have := opposite_sums h 0 1 2 3
    omega
  let r := sum3 p
  have ab (i j k l) : r i j k l = -r j i k l := (sum3_anti h i j k l).1
  have bc (i j k l) : r i j k l = -r i k j l := (sum3_anti h i j k l).2.1
  have cd (i j k l) : r i j k l = -r i j l k := (sum3_anti h i j k l).2.2
  have repeat_index (i j k l) (eq : i = j ∨ i = k ∨ i = l ∨ j = k ∨ j = l ∨ k = l) :
      r i j k l = 0 := by
    rcases eq with eq|eq|eq|eq|eq|eq
    · subst j; have := ab i i k l; omega
    · subst k; have := bc i j i l; have := ab i i j l; omega
    · subst l; have := cd i j k i; have := bc i j i k; have := ab i i j k; omega
    · subst k; have := bc i j j l; omega
    · subst l; have := cd i j k j; have := bc i j j k; omega
    · subst l; have := cd i j k k; omega
  have last (k l) : r 0 1 k l = 0 := by
    by_cases kl : k = 2 ∧ l = 3
    · rw [kl.1, kl.2]; exact base
    by_cases lk : k = 3 ∧ l = 2
    · rw [cd, lk.1, lk.2, show r 0 1 2 3 = 0 from base, neg_zero]
    apply repeat_index
    omega
  have start (j k l) : r 0 j k l = 0 := by
    by_cases a : j = 1
    · subst j; exact last k l
    by_cases b : k = 1
    · subst k; rw [bc, last, neg_zero]
    by_cases c : l = 1
    · subst l; rw [cd, bc, last, neg_zero, neg_zero]
    apply repeat_index
    omega
  have all (i j k l) : r i j k l = 0 := by
    by_cases a : i = 0
    · subst i; exact start j k l
    by_cases b : j = 0
    · subst j; rw [ab, start, neg_zero]
    by_cases c : k = 0
    · subst k; rw [bc, ab, start, neg_zero, neg_zero]
    by_cases d : l = 0
    · subst l; rw [cd, bc, ab, start, neg_zero, neg_zero, neg_zero]
    apply repeat_index
    omega
  refine ⟨all, ?_⟩
  intro i j k l
  have hz := opposite_sums h i j k l
  have hp : sum3 p i j k l = 0 := all _ _ _ _
  simpa only [hp, zero_add] using hz

theorem from_handover {X Y : Type} [Fintype X] [Fintype Y]
    (a : Fin 4 → Y → X) (b : Fin 4 → X → Y)
    (answer : 0 < sum3 (fromX a b) 0 1 2 3 ↔ 0 < sum3 (fromX b a) 0 1 2 3) :
    (∀ i j k l, sum3 (fromX a b) i j k l = 0) ∧
    (∀ i j k l, sum3 (fromX b a) i j k l = 0) :=
  one_question ⟨rotate_one a b, rotate_one b a⟩ answer

end Handover


section Challenges

variable {ι Q X Y : Type}

/-- A test about the old assertion can end either way or have no
conclusion. This includes the answer for every allowed continuation.
Unavailable words are left without a verdict. -/
abbrev Answers (ι Q : Type) := List ι → Q → Option Bool

def contradict (s : Answers ι Q) : Answers ι Q :=
  fun w u => (s w u).map Bool.not

theorem double_negation : Function.Involutive (contradict (ι := ι) (Q := Q)) := by
  intro s
  funext w u
  unfold contradict
  cases s w u <;> simp

/-- The classes are separated by their actual tests, not by their
internal hardware. After doing i, the remaining tests are the old
tests with prefix i. No commutation or negation rule on a, b is given. -/
structure Tests (a : ι → Y → X) (b : ι → X → Y)
    (p : X → Answers ι Q) (q : Y → Answers ι Q) : Prop where
  left : Function.Injective p
  right : Function.Injective q
  afterB : ∀ i x w u, q (b i x) w u = p x (i :: w) u
  afterA : ∀ i y w u, p (a i y) w u = q y (i :: w) u

variable {a : ι → Y → X} {b : ι → X → Y} {p : X → Answers ι Q} {q : Y → Answers ι Q}

theorem follow (h : Tests a b p q) {x y} (neg : q y = contradict (p x))
    (i : ι) : p (a i y) = contradict (q (b i x)) := by
  funext w u
  rw [h.afterA, neg]
  simp only [contradict, h.afterB]

theorem Tests.other (h : Tests a b p q) : Tests b a q p :=
  ⟨h.right, h.left, h.afterA, h.afterB⟩

theorem follows_return (h : Tests a b p q) (i j k l : ι) {x y}
    (same : x ∈ Function.fixedPoints (a i ∘ b j ∘ a k ∘ b l))
    (neg : q y = contradict (p x)) :
    y ∈ Function.fixedPoints (b i ∘ a j ∘ b k ∘ a l) := by
  change a i (b j (a k (b l x))) = x at same
  apply h.right
  exact (follow h.other (follow h (follow h.other (follow h neg l) k) j) i).trans
    (by rw [same, neg])

variable [Fintype X] [Fintype Y]

/-- One side suffices, only on its own successful returns. No match
is required for a nonreturning origin or for a hidden copy. -/
def answered (a : ι → Y → X) (b : ι → X → Y)
    (p : X → Answers ι Q) (q : Y → Answers ι Q) : Prop :=
  ∀ i j k l, ∀ x ∈ Function.fixedPoints (a i ∘ b j ∘ a k ∘ b l),
    ∃ y, q y = contradict (p x)

theorem one_side (h : Tests a b p q) (cover : answered a b p q) :
    noStart (fromX a b) := by
  have le (i j k l) : fromX a b i j k l ≤ fromX b a i j k l := by
    unfold fromX
    apply Nat.cast_le.mpr
    rw [← Set.ncard_image_of_injective _ (double_negation.injective.comp h.left),
        ← Set.ncard_image_of_injective (Function.fixedPoints (b i ∘ a j ∘ b k ∘ a l)) h.right]
    apply Set.ncard_le_ncard _ ((Set.toFinite _).image _)
    rintro _ ⟨x, hx, rfl⟩
    obtain ⟨y, hy⟩ := cover i j k l x hx
    exact ⟨y, follows_return h i j k l hx hy, hy⟩
  intro i j k l
  apply le_antisymm
  · exact (le i j k l).trans_eq (rotate_one b a i j k l)
  · exact (le j k l i).trans_eq (rotate_one a b i j k l).symm

theorem from_negation (h : Tests a b p q) (cover : answered a b p q)
    (i j k l : ι) : sum3 (fromX a b) i j k l = 0 :=
  pairs_cycle (one_side h cover) i j k l

/-- A surviving defect requires a returning origin on the first side
for which every proposed opposite differs on a finite test. -/
theorem different_test (h : Tests a b p q) {i j k l : ι}
    (gap : sum3 (fromX a b) i j k l ≠ 0) :
    ∃ r s t v, ∃ x ∈ Function.fixedPoints (a r ∘ b s ∘ a t ∘ b v),
      ∀ y, ∃ w u, q y w u ≠ (p x w u).map Bool.not := by
  by_contra! no
  refine gap (from_negation h ?_ i j k l)
  intro r s t v x hx
  obtain ⟨y, hy⟩ := no r s t v x hx
  exact ⟨y, funext fun w => funext (hy w)⟩

end Challenges

/-! ## Four separating questions from one nonzero old answer -/

def weight (x : Quaternion ℤ) : ℤ := x.re^2 + x.imI^2 + x.imJ^2 + x.imK^2

/-- First apply a word already generated in (В2), then ask for the
ordinary signed return. No second prepared copy of the old answer. -/
def probe (v u : Quaternion ℤ) (r : Fin 4) : ℤ := (value (mark r) * v * u).re

theorem four_probes (v u : Quaternion ℤ) :
    (∑ r, (probe v u r)^2) = weight v * weight u := by
  have h₀ : value (mark 0) = (⟨1,0,0,0⟩ : Quaternion ℤ) := by decide +kernel
  have h₁ : value (mark 1) = (⟨0,0,1,0⟩ : Quaternion ℤ) := by decide +kernel
  have h₂ : value (mark 2) = (⟨0,0,0,1⟩ : Quaternion ℤ) := by decide +kernel
  have h₃ : value (mark 3) = (⟨0,1,0,0⟩ : Quaternion ℤ) := by decide +kernel
  simp only [Fin.sum_univ_four, probe, h₀, h₁, h₂, h₃, weight]
  simp [Quaternion.re_mul, Quaternion.imI_mul, Quaternion.imJ_mul, Quaternion.imK_mul]
  ring

theorem weight_pos {u : Quaternion ℤ} (nonzero : u ≠ 0) : 0 < weight u := by
  have fact (x : ℤ) (hx : x ≠ 0) : 0 < x ^ 2 := sq_pos_of_ne_zero hx
  unfold weight
  by_contra! h
  apply nonzero
  apply QuaternionAlgebra.ext_iff.mpr
  have a := sq_nonneg u.re
  have b := sq_nonneg u.imI
  have c := sq_nonneg u.imJ
  have d := sq_nonneg u.imK
  change u.re = 0 ∧ u.imI = 0 ∧ u.imJ = 0 ∧ u.imK = 0
  refine ⟨?_, ?_, ?_, ?_⟩
  all_goals by_contra hx; have := fact _ hx; omega

theorem enough {v : Quaternion ℤ} (nonzero : v ≠ 0) (x y : Quaternion ℤ) :
    (∀ r, probe v x r = probe v y r) ↔ x = y := by
  refine ⟨?_, fun eq _ => by rw [eq]⟩
  intro tests
  by_contra ne
  have pos := mul_pos (weight_pos nonzero) (weight_pos (sub_ne_zero.mpr ne))
  rw [← four_probes] at pos
  have zero (r) : probe v (x - y) r = 0 := by
    unfold probe
    rw [mul_sub, Quaternion.re_sub]
    exact sub_eq_zero.mpr (tests r)
  simp [zero] at pos

theorem aggregate_probe (s : Bool) (v : I → Omega8) (u : J → Omega8) (r : Fin 4) :
    probe (∑ i, signed s (v i)) (∑ j, signed s (u j)) r =
    ∑ i, ∑ j, returned (Q8.mul (Q8.mul (mark r) (label s (v i))) (label s (u j))) := by
  unfold probe
  have expand : value (mark r) * (∑ i, signed s (v i)) = ∑ i, value (mark r) * signed s (v i) := by
    rw [Finset.mul_sum]
  rw [expand, Finset.sum_mul, re_of_old_sum]
  simp only [scalar, product, signed, Finset.mul_sum, re_of_old_sum]

end Orders

end D0.GRFinish
