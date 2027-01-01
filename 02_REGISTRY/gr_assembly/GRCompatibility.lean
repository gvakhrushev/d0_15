import GRFinish
import D0.Foundation.ComparisonExchange
import D0.Foundation.DirectedObjections

/-!
STATUS: FROZEN HORIZONTAL LAYER.
This file collects equivalent reformulations (`↔`) of `Reading.bound` / `keeps u.P`
on bare M1 over the abstract `Family` interface. Do not add further horizontal
biconditional namespaces here. The operational derivation discharging
`excluded_N / gain_N → 0` from two-verifier / two-experiment reproducibility
lives in `03_FORMALIZATION/D0/Condensed/TwoVerifierDeliveryBudgetReductio.lean`,
and the unified condensed GR closure lives in `M1CondensedGRBridge.lean`,
`CurvedCoframePropinquity.lean`, and `EinsteinSpectralClosureAndScalars.lean`.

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
old four-word count itself gives the signed mixed decision in (V7). -/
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


section OpenEnds

/-- Two readings of the same comparison can have independently named
signs at its two ends. The change in the reported relative sign is forced. -/
def changed (i j : Bool) := i ^^ j

def boundary (a c d b : Bool) := a ^^ c ^^ d ^^ b

def internalSigns (a c d b : Bool) : Prop :=
  ∃ i j k l : Bool, a = changed i j ∧ c = changed j k ∧ d = changed k l ∧ b = changed l i

theorem closes_iff (a c d b : Bool) : internalSigns a c d b ↔ boundary a c d b = false := by
  constructor
  · rintro ⟨i, j, k, l, rfl, rfl, rfl, rfl⟩
    revert i j k l
    decide +kernel
  · intro h
    refine ⟨false, a, a ^^ c, a ^^ c ^^ d, ?_⟩
    revert h
    revert a c d b
    decide +kernel

theorem twice_response (a c d b : Fin 8) :
    2 * response a c d b = orderDifference (value a) (value c) (value d) (value b) := by
  rw [old_match]
  exact (match_is_order (index a) (index c) (index d) (index b)).symm

theorem change_one (a c d b : Fin 8) :
    response (Q8.mul 1 a) c d b = -response a c d b ∧
    response a (Q8.mul 1 c) d b = -response a c d b ∧
    response a c (Q8.mul 1 d) b = -response a c d b ∧
    response a c d (Q8.mul 1 b) = -response a c d b := by
  have doubled (x y : ℤ) (h : 2*x = -(2*y)) : x = -y := by omega
  refine ⟨doubled _ _ ?_, doubled _ _ ?_, doubled _ _ ?_, doubled _ _ ?_⟩ <;>
    simp only [twice_response, opposite, orderDifference, star_neg, neg_mul, mul_neg,
      show ∀ x y : Quaternion ℤ, -x - -y = -(x-y) from fun x y => by abel, Quaternion.re_neg]

/-- Actual signed price comparison at each quadruple. An odd number
of changes reverses the answer. An even number leaves it unchanged. -/
theorem change_four (a c d b : Fin 8) (i j k l : Bool) :
    response (withVerdict i a) (withVerdict j c) (withVerdict k d) (withVerdict l b) =
      if boundary i j k l then -response a c d b else response a c d b := by
  have ha (x y z t) := (change_one x y z t).1
  have hc (x y z t) := (change_one x y z t).2.1
  have hd (x y z t) := (change_one x y z t).2.2.1
  have hb (x y z t) := (change_one x y z t).2.2.2
  cases i <;> cases j <;> cases k <;> cases l <;> simp [boundary, withVerdict, ha, hc, hd, hb]

theorem same_ground (a c d b : Fin 8) (i j k l : Bool) (live : response a c d b ≠ 0) :
    response (withVerdict i a) (withVerdict j c) (withVerdict k d) (withVerdict l b) =
      response a c d b ↔ internalSigns i j k l := by
  rw [change_four, closes_iff]
  cases boundary i j k l <;> simp
  omega


/-- The two submissions at one address have the same four axes.
Only their issued polarities can change. -/
structure Row where
  a : Fin 8
  c : Fin 8
  d : Fin 8
  b : Fin 8
  i : Bool
  j : Bool
  k : Bool
  l : Bool

def Row.before (r : Row) := response r.a r.c r.d r.b
def Row.after (r : Row) := response (withVerdict r.i r.a) (withVerdict r.j r.c)
    (withVerdict r.k r.d) (withVerdict r.l r.b)
def Row.unpaired (r : Row) : ℤ :=
  if boundary r.i r.j r.k r.l then r.before else 0

theorem Row.residue (r : Row) : r.before - r.after = 2 * r.unpaired := by
  unfold Row.after Row.unpaired Row.before
  rw [change_four]
  split <;> omega

theorem Row.unit (r : Row) : |r.unpaired| ≤ 1 := by
  unfold Row.unpaired Row.before response
  dsimp only
  split_ifs <;> norm_num

variable {X : Type} [Fintype X]

def misses (r : X → Row) (f : Equiv.Perm X) :=
  Finset.univ.filter (fun x => (r x).unpaired ≠ -(r (f x)).unpaired)

theorem residue_sum (r : X → Row) (f : Equiv.Perm X) :
    ∑ x, ((r x).before - (r x).after) =
      ∑ x ∈ misses r f, ((r x).unpaired + (r (f x)).unpaired) := by
  rw [show ∑ x ∈ misses r f, ((r x).unpaired + (r (f x)).unpaired) =
        ∑ x, ((r x).unpaired + (r (f x)).unpaired) by
          unfold misses
          rw [Finset.sum_filter]
          apply Finset.sum_congr rfl
          intro x _
          split
          · rfl
          · omega]
  rw [Finset.sum_add_distrib, Equiv.sum_comp f (fun x => (r x).unpaired)]
  simp_rw [Row.residue, two_mul, Finset.sum_add_distrib]

/-- A physical relabelling has to work on the occupied old names.
Every relabelling, including the identity, pays for an unbalanced
signed change at the same normalization. -/
theorem every_pairing (r : X → Row) (f : Equiv.Perm X) :
    |∑ x, ((r x).before - (r x).after)| ≤ 2 * ((misses r f).card : ℤ) := by
  rw [residue_sum r f]
  refine (Finset.abs_sum_le_sum_abs _ _).trans ?_
  calc
    _ ≤ ∑ _x ∈ misses r f, (2 : ℤ) := by
      apply Finset.sum_le_sum
      intro x _
      exact (abs_add_le _ _).trans (add_le_add (r x).unit (r (f x)).unit)
    _ = _ := by simp [mul_comm]

/-- The factor 16 is the one on the same signed price lists in (Sk43ch).
This object names the whole list of occurrences at the scale of the
actual count, including the fixed multiplicities. -/
structure Ledger (q : Reading) where
  size : ℕ
  rows : Fin size → Row
  exact_count : 16 * ((q.left.card : ℤ) - q.right.card) =
    ∑ x, ((rows x).before - (rows x).after)

def matched (q : Reading) : Prop :=
  ∃ (s : Ledger q) (f : Equiv.Perm (Fin s.size)),
    (misses s.rows f).card ≤ 8 * q.last.card

theorem matched_bound {q : Reading} (p : matched q) : q.bound := by
  obtain ⟨s, f, h⟩ := p
  have count := every_pairing s.rows f
  rw [← s.exact_count, abs_le] at count
  unfold Reading.bound
  omega

theorem measured (F : Family)
    (count : ∀ t, F.tests t Reading.bound → F.small t (fun n => (F.stage t n).pull))
    (forward : ∀ t x, F.tends t x →
      Tendsto (fun n => ‖(F.stage t n).source‖) atTop (𝓝 0) → F.solves x)
    (t : F.Tape) (x : F.Field) (tends : F.tends t x)
    (right : ∀ n, Function.RightInverse (F.stage t n).lift (F.stage t n).project)
    (pairs : F.tests t matched) : F.solves x :=
  forward t x tends (F.source_of_counts count t right fun n c i sign =>
    matched_bound (pairs n c i sign))

theorem measured_obstruction (F : Family) (limits : F.Limits)
    (t : F.Tape) (x : F.Field) (tends : F.tends t x)
    (right : ∀ n, Function.RightInverse (F.stage t n).lift (F.stage t n).project)
    (fails : ¬F.solves x) :
    ∃ n c i sign, let q := F.question t n c i sign
                  ¬q.bound ∧ ∀ (s : Ledger q) (f : Equiv.Perm (Fin s.size)),
                    8 * q.last.card < (misses s.rows f).card := by
  obtain ⟨n, c, i, sign, h⟩ := F.obstruction limits t x tends right fails
  let q := F.question t n c i sign
  have bad : ¬q.bound := fun ok =>
    h.1 ((D0GRExecution.first_reading_iff q.left q.right q.last).mpr ok)
  refine ⟨n, c, i, sign, bad, ?_⟩
  intro s f
  exact lt_of_not_ge fun z => bad (matched_bound ⟨s, f, z⟩)


/-- A grounded four-place comparison, specified before asking which
of the two orders agrees. -/
structure FourInputs where
  a : Fin 8
  c : Fin 8
  d : Fin 8
  b : Fin 8

def FourInputs.answer (p : FourInputs) := response p.a p.c p.d p.b

/-- At each join one can rename its two poles independently of the
other joins, but each occurrence must use both endpoint translations.
The actual word follows d, the inverse of a, c, the inverse of b. -/
def FourInputs.presents (p x : FourInputs) : Prop :=
  ∃ i j k l : Bool,
    x.a = withVerdict (changed j k) p.a ∧ x.c = withVerdict (changed k l) p.c ∧
    x.d = withVerdict (changed i j) p.d ∧ x.b = withVerdict (changed l i) p.b

theorem FourInputs.same {p x : FourInputs} (hp : p.presents x) :
    x.answer = p.answer := by
  obtain ⟨i, j, k, l, a, c, d, b⟩ := hp
  have zero : boundary (changed j k) (changed k l) (changed i j) (changed l i) = false := by
    exact (show ∀ i j k l, boundary (changed j k) (changed k l) (changed i j) (changed l i) =
      false from by decide +kernel) i j k l
  unfold FourInputs.answer
  rw [a, c, d, b, change_four, zero]
  rfl

theorem FourInputs.unit (p : FourInputs) : |p.answer| ≤ 1 := by
  unfold FourInputs.answer response
  dsimp only
  split_ifs <;> norm_num

def Row.leftInput (r : Row) : FourInputs := ⟨r.a,r.c,r.d,r.b⟩

def Row.rightInput (r : Row) : FourInputs :=
  ⟨withVerdict r.i r.a, withVerdict r.j r.c, withVerdict r.k r.d, withVerdict r.l r.b⟩

/-- Origins of statements include all its required prior evidence,
never a matching computed from the two resulting totals. A statement
can be reused, have several incoming proofs or no continuation. -/
structure Use {U : Type} (r : X → Row) (p : U → FourInputs) where
  first : X → U
  last : X → U
  start : ∀ x, (p (first x)).presents (r x).leftInput
  finish : ∀ x, (p (last x)).presents (r x).rightInput

variable {U : Type} [Fintype U] [DecidableEq U] {r : X → Row} {p : U → FourInputs}

def appearances (s : X → U) (u : U) : ℤ := (Finset.univ.filter (fun x => s x = u)).card

def Use.excess (h : Use r p) (u : U) : ℤ := appearances h.first u - appearances h.last u

theorem collect_by_origin (s : X → U) (v : U → ℤ) :
    ∑ x, v (s x) = ∑ u, appearances s u * v u := by
  calc
    _ = ∑ x, ∑ u, if s x = u then v u else 0 := by simp
    _ = _ := by
      rw [Finset.sum_comm]
      apply Finset.sum_congr rfl
      intro u _
      rw [← Finset.sum_filter]
      simp [appearances]

/-- Full signed imbalance. On each internal statement the incoming
and outgoing occurrences cancel. No matching of positive and negative
outcomes and no injectivity of the history maps is used. -/
theorem Use.incidence (h : Use r p) :
    ∑ x, ((r x).before - (r x).after) = ∑ u, h.excess u * (p u).answer := by
  have prior (x) : (r x).before = (p (h.first x)).answer := FourInputs.same (h.start x)
  have next (x) : (r x).after = (p (h.last x)).answer := FourInputs.same (h.finish x)
  simp_rw [prior, next, Use.excess, sub_mul, Finset.sum_sub_distrib]
  rw [collect_by_origin h.first (fun u => (p u).answer),
      collect_by_origin h.last (fun u => (p u).answer)]

theorem Use.bound (h : Use r p) :
    |∑ x, ((r x).before - (r x).after)| ≤ ∑ u, |h.excess u| := by
  rw [h.incidence]
  refine (Finset.abs_sum_le_sum_abs _ _).trans (Finset.sum_le_sum fun u _ => ?_)
  rw [abs_mul]
  exact mul_le_of_le_one_right (abs_nonneg _) (p u).unit

/-- Every ground can be identified before evaluating its two orders.
The permitted imbalance is measured on these grounds, not their answers. -/
def closedUses (q : Reading) : Prop :=
  ∃ (s : Ledger q) (n : ℕ) (p : Fin n → FourInputs) (h : Use s.rows p),
    ∑ u, |h.excess u| ≤ 16 * (q.last.card : ℤ)

theorem from_uses {q : Reading} (ok : closedUses q) : q.bound := by
  obtain ⟨s, n, p, h, cap⟩ := ok
  have diff := h.bound
  rw [← s.exact_count, abs_le] at diff
  unfold Reading.bound
  omega

theorem from_internal_statements (F : Family)
    (count : ∀ t, F.tests t Reading.bound → F.small t (fun n => (F.stage t n).pull))
    (forward : ∀ t x, F.tends t x →
      Tendsto (fun n => ‖(F.stage t n).source‖) atTop (𝓝 0) → F.solves x)
    (t : F.Tape) (x : F.Field) (tends : F.tends t x)
    (right : ∀ n, Function.RightInverse (F.stage t n).lift (F.stage t n).project)
    (grounded : F.tests t closedUses) : F.solves x :=
  forward t x tends (F.source_of_counts count t right fun n c i sign =>
    from_uses (grounded n c i sign))

theorem outstanding (F : Family) (limits : F.Limits)
    (t : F.Tape) (x : F.Field) (tends : F.tends t x)
    (right : ∀ n, Function.RightInverse (F.stage t n).lift (F.stage t n).project)
    (fails : ¬F.solves x) :
    ∃ n c i sign, let q := F.question t n c i sign
                  ¬q.bound ∧ ∀ (s : Ledger q) (m : ℕ) (p : Fin m → FourInputs)
                      (h : Use s.rows p), 16 * (q.last.card : ℤ) < ∑ u, |h.excess u| := by
  obtain ⟨n, c, i, sign, bad, _⟩ := measured_obstruction F limits t x tends right fails
  refine ⟨n, c, i, sign, bad, ?_⟩
  intro s m p h
  exact lt_of_not_ge fun z => bad (from_uses ⟨s, m, p, h, z⟩)


section ComparingNames

/-- A translation of the comparison language must transport denials
and the results of continuing any two challenges at a common starting
point. No additive or multiplicative coordinates are assumed. -/
structure Translation (f : Equiv.Perm (Fin 8)) : Prop where
  opposite : ∀ x, f (Q8.mul 1 x) = Q8.mul 1 (f x)
  next : ∀ a c d, f (extend a c d) = extend (f a) (f c) (f d)

theorem Translation.inverse {f : Equiv.Perm (Fin 8)} (h : Translation f) :
    Translation f.symm := by
  constructor
  · intro i
    apply f.injective
    rw [h.opposite, f.apply_symm_apply, f.apply_symm_apply]
  · intro i j k
    apply f.injective
    rw [h.next, f.apply_symm_apply, f.apply_symm_apply, f.apply_symm_apply,
        f.apply_symm_apply]

theorem Translation.thenDo {f g : Equiv.Perm (Fin 8)} (h : Translation f) (k : Translation g) :
    Translation (f.trans g) := by
  constructor
  · intro i
    simp only [Equiv.trans_apply, h.opposite, k.opposite]
  · intro i j t
    simp only [Equiv.trans_apply, h.next, k.next]

theorem Translation.preserves {f : Equiv.Perm (Fin 8)} (t : Translation f) (a c d b : Fin 8) :
    response (f a) (f c) (f d) (f b) = response a c d b := by
  unfold response
  simp only [← t.next, ← t.opposite, f.injective.eq_iff]

def axesFrom (g h : Fin 8) : Fin 8 → Fin 8 :=
  ![0,1,g,Q8.mul 1 g,h,Q8.mul 1 h,Q8.mul g h,Q8.mul h g]

theorem axes_inject (g h : Fin 8) (diff : Q8.mul g h ≠ Q8.mul h g) :
    Function.Injective (axesFrom g h) := by
  revert g h
  unfold Function.Injective
  decide +kernel

theorem axes_mul (g h : Fin 8) (diff : Q8.mul g h ≠ Q8.mul h g) (x y : Fin 8) :
    axesFrom g h (Q8.mul x y) = Q8.mul (axesFrom g h x) (axesFrom g h y) := by
  revert g h x y
  decide +kernel

theorem axes_inv (g h : Fin 8) (diff : Q8.mul g h ≠ Q8.mul h g) (x : Fin 8) :
    axesFrom g h (Q8.inv x) = Q8.inv (axesFrom g h x) := by
  revert g h x
  decide +kernel

theorem right_move (y : Fin 8) : Function.Injective (fun x => Q8.mul x y) := by
  revert y
  unfold Function.Injective
  decide +kernel

theorem right_issue (a c d y : Fin 8) :
    Q8.mul (extend a c d) y = extend (Q8.mul a y) (Q8.mul c y) (Q8.mul d y) := by
  revert a c d y
  decide +kernel

/-- Three surviving names fix the reading of *every* old name before
the disputed fourth has been received. -/
theorem make_frame (a c d : Fin 8) (live : extend a c d ≠ extend a d c) :
    ∃ f : Equiv.Perm (Fin 8), Translation f ∧ f 0 = a ∧ f 2 = c ∧ f 4 = d := by
  let g := Q8.mul c (Q8.inv a)
  let h := Q8.mul d (Q8.inv a)
  have diff : Q8.mul g h ≠ Q8.mul h g := by
    have e : ∀ a c d, extend a c d ≠ extend a d c →
        Q8.mul (Q8.mul c (Q8.inv a)) (Q8.mul d (Q8.inv a)) ≠
          Q8.mul (Q8.mul d (Q8.inv a)) (Q8.mul c (Q8.inv a)) := by decide +kernel
    exact e a c d live
  let f := fun x => Q8.mul (axesFrom g h x) a
  have bij : Function.Bijective f := Finite.injective_iff_bijective.mp
    ((right_move a).comp (axes_inject g h diff))
  refine ⟨Equiv.ofBijective f bij, ⟨?_, ?_⟩, ?_, ?_, ?_⟩
  · intro x
    change Q8.mul (axesFrom g h (Q8.mul 1 x)) a = Q8.mul 1 (Q8.mul (axesFrom g h x) a)
    rw [axes_mul g h diff, show axesFrom g h 1 = 1 from rfl]
    exact (show ∀ z t, Q8.mul (Q8.mul 1 z) t = Q8.mul 1 (Q8.mul z t)
      from by decide +kernel) _ _
  · intro x y z
    change Q8.mul (axesFrom g h (extend x y z)) a =
      extend (Q8.mul (axesFrom g h x) a) (Q8.mul (axesFrom g h y) a) (Q8.mul (axesFrom g h z) a)
    rw [← right_issue]
    simp only [extend, axes_mul g h diff, axes_inv g h diff]
  · change Q8.mul 0 a = a
    exact (show ∀ a, Q8.mul 0 a = a from by decide +kernel) _
  · exact extend_base a c
  · exact extend_base a d


theorem same_frame {f g : Equiv.Perm (Fin 8)} (p : Translation f) (q : Translation g)
    (a : f 0 = g 0) (c : f 2 = g 2) (d : f 4 = g 4) : f = g := by
  have opp (x) (h : f x = g x) : f (Q8.mul 1 x) = g (Q8.mul 1 x) := by
    rw [p.opposite, q.opposite, h]
  have u : f (extend 0 2 4) = g (extend 0 2 4) := by rw [p.next, q.next, a, c, d]
  have v : f (extend 0 4 2) = g (extend 0 4 2) := by rw [p.next, q.next, a, c, d]
  apply Equiv.ext
  intro x
  fin_cases x
  · exact a
  · exact opp 0 a
  · exact c
  · exact opp 2 c
  · exact d
  · exact opp 4 d
  · exact u
  · exact v

/-- The translation depends only on the three surviving issues.
It works simultaneously for every way to choose a fourth. -/
theorem determined_before_fourth (a c d a' c' d' : Fin 8)
    (live : extend a c d ≠ extend a d c)
    (live' : extend a' c' d' ≠ extend a' d' c') :
    ∃! t : Equiv.Perm (Fin 8), Translation t ∧ t a = a' ∧ t c = c' ∧ t d = d' := by
  obtain ⟨f, p, A, C, D⟩ := make_frame a c d live
  obtain ⟨g, q, A', C', D'⟩ := make_frame a' c' d' live'
  refine ⟨f.symm.trans g, ⟨p.inverse.thenDo q, ?_, ?_, ?_⟩, ?_⟩
  · simp only [← A, Equiv.trans_apply, f.symm_apply_apply, A']
  · simp only [← C, Equiv.trans_apply, f.symm_apply_apply, C']
  · simp only [← D, Equiv.trans_apply, f.symm_apply_apply, D']
  rintro t ⟨r, x, y, z⟩
  have eq : f.trans t = g := same_frame (p.thenDo r) q
    (by simp only [Equiv.trans_apply, A, x, A'])
    (by simp only [Equiv.trans_apply, C, y, C'])
    (by simp only [Equiv.trans_apply, D, z, D'])
  rw [← eq]
  ext w
  simp

/-- On a nonzero comparison the fourth is determined by the sign of
the order contrast. This fails for zero and is never used there. -/
theorem sign_separates {a c d b b' : Fin 8} (nz : response a c d b ≠ 0)
    (same : response a c d b = response a c d b') : b = b' := by
  let z := Q8.mul 1
  have inj : Function.Injective z := by
    unfold z Function.Injective
    decide +kernel
  have test (u v x y : Fin 8) :
      (if u = v then (0 : ℤ) else (if x = u then 1 else 0) - (if z x = u then 1 else 0)) ≠ 0 →
      (if u = v then (0 : ℤ) else (if x = u then 1 else 0) - (if z x = u then 1 else 0)) =
      (if u = v then (0 : ℤ) else (if y = u then 1 else 0) - (if z y = u then 1 else 0)) →
      x = y := by
    by_cases t : u = v
    · simp [t]
    simp only [if_neg t]
    by_cases l : x = u <;> by_cases r : y = u
    · exact fun _ _ => l.trans r.symm
    · simp [l, r]
      split_ifs <;> omega
    · simp [l, r]
      split_ifs <;> omega
    · by_cases e : z x = u
      · by_cases e' : z y = u
        · exact fun _ _ => inj (e.trans e'.symm)
        · simp [l, r, e, e']
      · simp [l, r, e]
  exact test (extend a c d) (extend a d c) b b' nz same

theorem fourth_iff {a c d a' c' d' b b' : Fin 8} {t : Equiv.Perm (Fin 8)}
    (p : Translation t) (A : t a = a') (C : t c = c') (D : t d = d')
    (nz : response a c d b ≠ 0) :
    t b = b' ↔ response a c d b = response a' c' d' b' := by
  have r := p.preserves a c d b
  rw [A, C, D] at r
  rw [← r]
  exact ⟨fun h => congrArg (response a' c' d') h,
    fun h => sign_separates (r.trans_ne nz) h⟩


/-- Two of the names coincide in all four controls. Thus the two
orders agree on each control. They do not involve measuring a loss,
nor do they anticipate its sign on any nondegenerate frame. -/
structure Neutral (a c d b : Fin 8 → Fin 8) : Prop where
  cover : Function.Surjective b
  keepD : ∀ x, extend (a 0) (c 0) (d x) = b x ∧ extend (a 0) (d x) (c 0) = b x
  keepC : ∀ x, extend (a 0) (d 0) (c x) = b x ∧ extend (a 0) (c x) (d 0) = b x
  keepZero : ∀ x, extend (a x) (c x) (d 0) = b 0
  repeatZero : ∀ x, extend (a x) (c 0) (d 0) = b (Q8.inv x)

theorem central_at (a c : Fin 8)
    (onto : ∀ z : Fin 8, ∃ d, extend a c d = z ∧ extend a d c = z) :
    ∃ s, c = withVerdict s a := by
  revert a c
  decide +kernel

theorem prefix_signed (a d : Fin 8) (s : Bool) :
    extend a (withVerdict s a) d = withVerdict s d := by
  revert a d s
  decide +kernel

theorem signed_cancel (a c d : Fin 8) (s : Bool)
    (h : extend a c d = withVerdict s d) : c = withVerdict s a := by
  revert a c d s
  decide +kernel

theorem marked_twice (s t : Bool) (x : Fin 8) :
    withVerdict s (withVerdict t x) = withVerdict (s ^^ t) x := by
  revert s t x
  decide +kernel

theorem sign_injective (s : Bool) : Function.Injective (withVerdict s) := by
  revert s
  unfold Function.Injective
  decide +kernel

theorem two_marks (a c d : Fin 8) (s t : Bool) :
    extend a (withVerdict s c) (withVerdict t d) = withVerdict (s ^^ t) (extend a c d) := by
  revert a c d s t
  decide +kernel

variable {a c d b : Fin 8 → Fin 8}

theorem Neutral.roles (h : Neutral a c d b) :
    ∃ s t, (∀ x, c x = withVerdict s (a x)) ∧ (∀ x, d x = withVerdict t (a x)) ∧
      (∀ x, b x = withVerdict (s ^^ t) (a x)) := by
  obtain ⟨s, cs⟩ := central_at (a 0) (c 0) (by
    intro z
    obtain ⟨x, rfl⟩ := h.cover z
    exact ⟨d x, h.keepD x⟩)
  obtain ⟨t, dt⟩ := central_at (a 0) (d 0) (by
    intro z
    obtain ⟨x, rfl⟩ := h.cover z
    exact ⟨c x, h.keepC x⟩)
  have bd (x) : b x = withVerdict s (d x) := by rw [← (h.keepD x).1, cs, prefix_signed]
  have bc (x) : b x = withVerdict t (c x) := by rw [← (h.keepC x).1, dt, prefix_signed]
  have ca (x) : c x = withVerdict s (a x) :=
    signed_cancel _ _ (d 0) _ ((h.keepZero x).trans (bd 0))
  have ba (x) : b x = withVerdict (s ^^ t) (a x) := by
    rw [bc, ca, marked_twice, Bool.xor_comm]
  refine ⟨s, t, ca, ?_, ba⟩
  intro x
  apply sign_injective s
  rw [← bd, ba, marked_twice]

theorem Neutral.common (h : Neutral a c d b) :
    Function.Injective a ∧ (∀ x, a (Q8.inv x) = extend (a x) (a 0) (a 0)) := by
  obtain ⟨s, t, u, v, w⟩ := h.roles
  constructor
  · have inj : Function.Injective b := Finite.injective_iff_surjective.mpr h.cover
    intro x y eq
    apply inj
    rw [w x, w y, eq]
  · intro x
    have r := h.repeatZero x
    rw [u, v, w, two_marks] at r
    exact ((sign_injective _) r).symm

theorem reflected_axis (a x : Fin 8) (ne : x ≠ a) (diff : x ≠ Q8.mul 1 a) :
    extend x a a = Q8.mul 1 x := by
  revert a x
  decide +kernel

theorem Neutral.negations (h : Neutral a c d b) :
    ∀ x, a (Q8.mul 1 x) = Q8.mul 1 (a x) := by
  obtain ⟨inj, inv⟩ := h.common
  have atOne : a 1 = Q8.mul 1 (a 0) := by
    by_contra bad
    have t := reflected_axis (a 0) (a 1) (inj.ne (by decide)) bad
    have r : a 1 = Q8.mul 1 (a 1) := (inv 1).trans t
    exact (show ∀ z, z ≠ Q8.mul 1 z from by decide +kernel) _ r
  intro x
  by_cases h0 : x = 0
  · subst x
    exact atOne
  by_cases h1 : x = 1
  · subst x
    change a 0 = Q8.mul 1 (a 1)
    rw [atOne]
    exact (show ∀ z, z = Q8.mul 1 (Q8.mul 1 z) from by decide +kernel) _
  have invNeg : Q8.mul 1 x = Q8.inv x := by
    revert x
    decide +kernel
  rw [invNeg, inv x]
  apply reflected_axis _ _ (inj.ne h0)
  exact (inj.ne h1).trans_eq atOne

def reflectK : Fin 8 → Fin 8 := ![0,1,2,3,4,5,7,6]

theorem reflect_order (x y z : Fin 8) :
    reflectK (extend x y z) = extend (reflectK x) (reflectK z) (reflectK y) := by
  revert x y z
  decide +kernel

theorem live_distinct (x y z : Fin 8) (xy : x ≠ y) (xy' : x ≠ Q8.mul 1 y)
    (xz : x ≠ z) (xz' : x ≠ Q8.mul 1 z) (yz : y ≠ z) (yz' : y ≠ Q8.mul 1 z) :
    extend x y z ≠ extend x z y := by
  revert x y z
  decide +kernel

/-- The first three axes leave exactly two mutually reversed conventions.
One cannot choose a convention separately for different triples. -/
theorem Neutral.two_orders (h : Neutral a c d b) :
    (∀ x y z, a (extend x y z) = extend (a x) (a y) (a z)) ∨
    (∀ x y z, a (extend x y z) = extend (a x) (a z) (a y)) := by
  have inj := h.common.1
  have live : extend (a 0) (a 2) (a 4) ≠ extend (a 0) (a 4) (a 2) := by
    apply live_distinct <;> simp only [← h.negations, inj.ne_iff] <;> decide +kernel
  obtain ⟨f, t, A, C, D⟩ := make_frame _ _ _ live
  let g : Fin 8 → Fin 8 := fun i => f.symm (a i)
  have ig : Function.Injective g := f.symm.injective.comp inj
  have ga : g 0 = 0 := by simp [g, ← A]
  have gc : g 2 = 2 := by simp [g, ← C]
  have gd : g 4 = 4 := by simp [g, ← D]
  have flip (x) : g (Q8.mul 1 x) = Q8.mul 1 (g x) := by
    unfold g
    rw [h.negations, t.inverse.opposite]
  have ng (x) (eq : g x = x) : g (Q8.mul 1 x) = Q8.mul 1 x := by rw [flip, eq]
  have ga' : g 1 = 1 := ng 0 ga
  have gc' : g 3 = 3 := ng 2 gc
  have gd' : g 5 = 5 := ng 4 gd
  have rest : g 6 = 6 ∨ g 6 = 7 := by
    have skip (x : Fin 8) (e : g x = x) (ne : 6 ≠ x) : g 6 ≠ x := (ig.ne ne).trans_eq e
    have u := skip 0 ga (by decide)
    have v := skip 1 ga' (by decide)
    have w := skip 2 gc (by decide)
    have x := skip 3 gc' (by decide)
    have y := skip 4 gd (by decide)
    have z := skip 5 gd' (by decide)
    omega
  have identify (x) : a x = f (g x) := (f.apply_symm_apply _).symm
  rcases rest with r | r
  · left
    have r' : g 7 = 7 := ng 6 r
    have self (x) : g x = x := by
      fin_cases x
      · exact ga
      · exact ga'
      · exact gc
      · exact gc'
      · exact gd
      · exact gd'
      · exact r
      · exact r'
    intro x y z
    simp only [identify, self, t.next]
  · right
    have r' : g 7 = 6 := by
      change g (Q8.mul 1 6) = 6
      rw [flip, r]
      rfl
    have ref (x) : g x = reflectK x := by
      fin_cases x
      · exact ga
      · exact ga'
      · exact gc
      · exact gc'
      · exact gd
      · exact gd'
      · exact r
      · exact r'
    intro x y z
    simp only [identify, ref, reflect_order, t.next]

def agrees (a c d b : Fin 8 → Fin 8) := extend (a 0) (c 2) (d 4) = b 6

theorem Neutral.direct (h : Neutral a c d b) (pos : agrees a c d b) :
    ∀ x y z, a (extend x y z) = extend (a x) (a y) (a z) := by
  rcases h.two_orders with right | mirror
  · exact right
  obtain ⟨s,t,cs,dt,w⟩ := h.roles
  unfold agrees at pos
  rw [cs,dt,w,two_marks] at pos
  have wrong : a 7 = a 6 := (mirror 0 4 2).trans (sign_injective _ pos)
  exact (h.common.1.ne (by decide : (7 : Fin 8) ≠ 6) wrong).elim

theorem Neutral.both (h : Neutral a c d b) (pos : agrees a c d b)
    (x y z : Fin 8) :
    extend (a x) (c y) (d z) = b (extend x y z) ∧
    extend (a x) (d z) (c y) = b (extend x z y) := by
  obtain ⟨s,t,cs,dt,w⟩ := h.roles
  rw [cs, dt, w, w, two_marks, two_marks, h.direct pos, h.direct pos, Bool.xor_comm t s]
  exact ⟨rfl, rfl⟩

theorem Neutral.all_contrasts (h : Neutral a c d b) (pos : agrees a c d b)
    (x y z w : Fin 8) :
    response (a x) (c y) (d z) (b w) = response x y z w := by
  obtain ⟨s,t,cs,dt,br⟩ := h.roles
  have neg (u) : b (Q8.mul 1 u) = Q8.mul 1 (b u) := by
    rw [br, br, h.negations]
    exact (show ∀ r x, withVerdict r (Q8.mul 1 x) = Q8.mul 1 (withVerdict r x)
      from by decide +kernel) _ _
  have inj := Finite.injective_iff_surjective.mpr h.cover
  unfold response
  simp only [(h.both pos x y z).1, (h.both pos x y z).2, ← neg, inj.eq_iff]


section EveryOccurrence

variable {I₁ I₂ I₃ I₄ : Type*}

/-- Only actual occurrences. Each of the four first readings has
representatives of the old eight names. Only the new fourth reading
is required to cover them. The representatives can be arbitrarily
nonuniform. No rule identifying equal labels of different rows is given. -/
structure OpenTests (a a' : I₁ → Fin 8) (c c' : I₂ → Fin 8) (d d' : I₃ → Fin 8)
    (b b' : I₄ → Fin 8) : Prop where
  hasA : Function.Surjective a
  hasC : Function.Surjective c
  hasD : Function.Surjective d
  hasB : Function.Surjective b
  hasB' : Function.Surjective b'
  D : ∀ i j k l, a i = 0 → c j = 0 → d k = b l →
      extend (a' i) (c' j) (d' k) = b' l ∧ extend (a' i) (d' k) (c' j) = b' l
  C : ∀ i j k l, a i = 0 → d k = 0 → c j = b l →
      extend (a' i) (d' k) (c' j) = b' l ∧ extend (a' i) (c' j) (d' k) = b' l
  A : ∀ i j k l, a i = c j → d k = 0 → b l = 0 → extend (a' i) (c' j) (d' k) = b' l
  repeats : ∀ i j k l, c j = 0 → d k = 0 → b l = Q8.inv (a i) →
      extend (a' i) (c' j) (d' k) = b' l

variable {a a' : I₁ → Fin 8} {c c' : I₂ → Fin 8}
    {d d' : I₃ → Fin 8} {b b' : I₄ → Fin 8}

/-- Agreement on the repeated-name comparisons already forces each
old name to have one translation in its role, even across disjoint
occurrences. -/
theorem OpenTests.descend (h : OpenTests a a' c c' d d' b b') :
    ∃ f g r s, Neutral f g r s ∧
      (∀ i, a' i = f (a i)) ∧ (∀ j, c' j = g (c j)) ∧
      (∀ k, d' k = r (d k)) ∧ (∀ l, b' l = s (b l)) := by
  choose ia ha using h.hasA
  choose ic hc using h.hasC
  choose id hd using h.hasD
  choose ib hb using h.hasB
  let f := a' ∘ ia
  let g := c' ∘ ic
  let r := d' ∘ id
  let s := b' ∘ ib
  have da (x) := h.D (ia 0) (ic 0) (id x) (ib x) (ha 0) (hc 0)
    ((hd x).trans (hb x).symm)
  have ca (x) := h.C (ia 0) (ic x) (id 0) (ib x) (ha 0) (hd 0)
    ((hc x).trans (hb x).symm)
  have out (l) : b' l = s (b l) :=
    (h.D (ia 0) (ic 0) (id (b l)) l (ha 0) (hc 0) (hd (b l))).1.symm.trans (da _).1
  have keep (x) := h.A (ia x) (ic x) (id 0) (ib 0)
    ((ha x).trans (hc x).symm) (hd 0) (hb 0)
  have rep (x) := h.repeats (ia x) (ic 0) (id 0) (ib (Q8.inv x)) (hc 0) (hd 0)
    (by rw [ha, hb])
  have surj : Function.Surjective s := by
    intro z
    obtain ⟨l, rfl⟩ := h.hasB' z
    exact ⟨b l, (out l).symm⟩
  refine ⟨f, g, r, s, ⟨surj, da, ca, keep, rep⟩, ?_, ?_, ?_, out⟩
  · intro i
    have inj : ∀ y z, Function.Injective (fun x => extend x y z) := by
      unfold Function.Injective
      decide +kernel
    exact inj (c' (ic (a i))) (d' (id 0))
      ((h.A i (ic (a i)) (id 0) (ib 0) (hc _).symm (hd 0) (hb 0)).trans (keep _).symm)
  · intro j
    have inj : ∀ x y, Function.Injective (extend x y) := by
      unfold Function.Injective
      decide +kernel
    exact inj (a' (ia 0)) (d' (id 0))
      ((h.C (ia 0) j (id 0) (ib (c j)) (ha 0) (hd 0) (hb _).symm).1.trans (ca _).1.symm)
  · intro k
    have inj : ∀ x y, Function.Injective (extend x y) := by
      unfold Function.Injective
      decide +kernel
    exact inj (a' (ia 0)) (c' (ic 0))
      ((h.D (ia 0) (ic 0) k (ib (d k)) (ha 0) (hc 0) (hb _).symm).1.trans (da _).1.symm)

/-- A single comparison of the order convention (1,i,j,k), prior to
the loss, suffices on top of the controls in which no order is lost. -/
def firstOrder (a a' : I₁ → Fin 8) (c c' : I₂ → Fin 8) (d d' : I₃ → Fin 8)
    (b b' : I₄ → Fin 8) : Prop :=
  ∃ i j k l, a i = 0 ∧ c j = 2 ∧ d k = 4 ∧ b l = 6 ∧ extend (a' i) (c' j) (d' k) = b' l

theorem OpenTests.unseen (h : OpenTests a a' c c' d d' b b')
    (order : firstOrder a a' c c' d d' b b') (i j k l) :
    response (a' i) (c' j) (d' k) (b' l) = response (a i) (c j) (d k) (b l) := by
  obtain ⟨f,g,r,s,t,u,v,w,z⟩ := h.descend
  have e : agrees f g r s := by
    obtain ⟨i,j,k,l,hi,hj,hk,hl,p⟩ := order
    rw [u, v, w, z, hi, hj, hk, hl] at p
    exact p
  rw [u, v, w, z]
  exact t.all_contrasts e _ _ _ _



/-- One concrete alternative protocol, with arbitrary words, histories
and role-by-role encodings. Only the no-loss controls and one orientation
are fixed. Any difference in the *whole* four-fold count gives a
specific word using the same surviving issues which refutes an output. -/
theorem protocol_or_objection (ask : Questions) (h : ∀ u, u ≠ A → distinguishes u (ask u)) :
    ∃ s, Function.Bijective (label s) ∧ (∀ g, produces ask s g) ∧
    ∀ (t : Bool) (a a' : I → Omega8) (c c' : J → Omega8)
      (d d' : K → Omega8) (b b' : L → Omega8)
      (p q : I → J → K → L → Omega8),
      OpenTests (label t ∘ a) (label s ∘ a') (label t ∘ c) (label s ∘ c')
        (label t ∘ d) (label s ∘ d') (label t ∘ b) (label s ∘ b') →
      firstOrder (label t ∘ a) (label s ∘ a') (label t ∘ c) (label s ∘ c')
        (label t ∘ d) (label s ∘ d') (label t ∘ b) (label s ∘ b') →
      (∑ i, ∑ j, ∑ k, ∑ l, contrast (p i j k l) (q i j k l) (b' l)) =
        determinant t a c d b ∨
      ∃ i j k l, objection ask (a' i) (c' j) (d' k) (p i j k l) ∨
        objection ask (a' i) (d' k) (c' j) (q i j k l) := by
  obtain ⟨s, bij, gen, check⟩ :=
    determinant_or_objection (I := I) (J := J) (K := K) (L := L) ask h
  refine ⟨s, bij, gen, ?_⟩
  intro t a a' c c' d d' b b' p q ctrl order
  rcases check a' c' d' b' p q with same | bad
  · left
    rw [same, ← response_sum, ← response_sum]
    exact Finset.sum_congr rfl fun i _ => Finset.sum_congr rfl fun j _ =>
      Finset.sum_congr rfl fun k _ => Finset.sum_congr rfl fun l _ =>
        ctrl.unseen order i j k l
  · exact Or.inr bad

theorem fixedAt {M : Type*} {p q : M → Fin 8} {j : Fin 8 → Fin 8}
    (first : ∀ x, ∃ m, p m = x ∧ q m = x) (second : ∀ m, q m = j (p m)) : q = p := by
  funext m
  obtain ⟨n, e, e'⟩ := first (p m)
  rw [second n, e] at e'
  exact (second m).trans e'

/-- A difference picked at one fixed address is visible already in
a repetition of a surviving name, whenever the eight old anchors are
held. The four tests only call expressions with two equal entries. -/
theorem OpenTests.pinned (h : OpenTests a a' c c' d d' b b')
    (aa : ∀ x, ∃ i, a i = x ∧ a' i = x)
    (cc : ∀ x, ∃ j, c j = x ∧ c' j = x) (dd : ∀ x, ∃ k, d k = x ∧ d' k = x)
    (bb : ∀ x, ∃ l, b l = x ∧ b' l = x) :
    a' = a ∧ c' = c ∧ d' = d ∧ b' = b := by
  obtain ⟨f,g,r,s,_,u,v,w,z⟩ := h.descend
  exact ⟨fixedAt aa u, fixedAt cc v, fixedAt dd w, fixedAt bb z⟩

end EveryOccurrence

end ComparingNames

end OpenEnds



/-! ## Four separating questions from one nonzero old answer -/

def weight (x : Quaternion ℤ) : ℤ := x.re^2 + x.imI^2 + x.imJ^2 + x.imK^2

/-- First apply a word already generated in (V2), then ask for the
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


namespace Earlier

/-- The answers for two proposed orders can be worked out as conditional
statements. Only one of the two needs to have been the actual order. -/
def amount (q : Reading) (arm : Bool) : ℤ :=
  if arm then q.right.card else q.left.card

def table (q : Reading) (arm : Bool) := if arm then q.right else q.left

/-- Use the same *old* reference at the actual return. The program can
choose its own indexing, use arbitrarily long histories and give any
answers at all on a wrong proposal. -/
structure Actual (q : Reading) where
  arm : Bool
  old : Fin q.size → Bool
  mark : Fin q.size → Bool
  order : Equiv.Perm (Fin q.size)
  authentic : ∀ i, i ∉ q.last → (order i ∈ table q arm ↔ old i = mark i)

variable {q : Reading}

/-- This number concerns only the two *earlier* propositions. -/
def prior (q : Reading) (old mark : Fin q.size → Bool) : ℤ :=
  (Finset.univ.filter fun i => i ∉ q.last ∧ old i = mark i).card

theorem limits (v : Actual q) :
    prior q v.old v.mark ≤ amount q v.arm ∧
    amount q v.arm ≤ prior q v.old v.mark + q.last.card := by
  let s := (table q v.arm).map v.order.symm.toEmbedding
  let init := Finset.univ.filter fun i => i ∉ q.last ∧ v.old i = v.mark i
  have card : amount q v.arm = (s.card : ℤ) := by
    unfold s table amount
    rw [Finset.card_map]
    split <;> rfl
  have mem (i) (hi : i ∉ q.last) : i ∈ s ↔ v.old i = v.mark i := by
    simpa [s] using v.authentic i hi
  have h₁ : init ⊆ s := by
    intro i hi
    obtain ⟨e, eq⟩ := (Finset.mem_filter.mp hi).2
    exact (mem i e).mpr eq
  have h₂ : s ⊆ init ∪ q.last := by
    intro i hi
    by_cases e : i ∈ q.last
    · exact Finset.mem_union_right init e
    · exact Finset.mem_union_left _ (Finset.mem_filter.mpr
        ⟨Finset.mem_univ _, e, (mem i e).mp hi⟩)
  rw [card]
  change (init.card : ℤ) ≤ _ ∧ _ ≤ (init.card : ℤ) + _
  have one := Finset.card_le_card h₁
  have two := (Finset.card_le_card h₂).trans (Finset.card_union_le _ _)
  omega

/-- The threshold and its direction use only the two submitted
conditional counts. No selector depending on the true order. -/
def decideFrom (left right estimate : ℤ) : Bool :=
  decide ((left < right) ↔ (min left right < estimate))

theorem from_interval (left right estimate width : ℤ) (arm : Bool)
    (lower : estimate ≤ if arm then right else left)
    (upper : (if arm then right else left) ≤ estimate + width)
    (apart : width < |left-right|) :
    decideFrom left right estimate = arm := by
  unfold decideFrom
  simp only [min_lt_iff]
  rw [lt_abs] at apart
  cases arm <;> simp only [Bool.false_eq_true, if_false, if_true] at lower upper
  · apply decide_eq_false
    omega
  · apply decide_eq_true
    omega

/-- A gap leaves an earlier proof even with a coarse lower estimate.
Only the genuine handover is used. The numerical input need not be
observable in a separate detector. Its availability in the premises
is a distinct requirement of an application. -/
theorem recovered (v : Actual q) (low error : ℤ)
    (estimate : low ≤ prior q v.old v.mark ∧ prior q v.old v.mark ≤ low + error)
    (apart : (q.last.card : ℤ) + error < |amount q false - amount q true|) :
    decideFrom (amount q false) (amount q true) low = v.arm := by
  apply from_interval _ _ _ (q.last.card + error) _ _ _ apart
  · have h := estimate.1.trans (limits v).1
    simpa [amount] using h
  · have aux : amount q v.arm ≤ low + (q.last.card + error) := by
      have := (limits v).2
      omega
    simpa [amount] using aux

theorem exact_prior (v : Actual q) (bad : ¬q.bound) :
    decideFrom (amount q false) (amount q true) (prior q v.old v.mark) = v.arm := by
  apply recovered v _ 0 ⟨le_rfl, by simp⟩
  simp only [amount, Bool.false_eq_true, if_false, if_true]
  unfold Reading.bound at bad
  rw [lt_abs]
  omega

/-- Even an arbitrary implementation with both the actual polarity
and its old reference present has an earlier answer at this probe. -/
theorem preceding (F : Family) (L : F.Limits)
    (t : F.Tape) (x : F.Field) (tends : F.tends t x)
    (right : ∀ n, Function.RightInverse (F.stage t n).lift (F.stage t n).project)
    (fails : ¬F.solves x) :
    ∃ n c i sign, let q := F.question t n c i sign
    ¬q.bound ∧ ∀ v : Actual q,
      decideFrom (amount q false) (amount q true) (prior q v.old v.mark) = v.arm := by
  obtain ⟨n, c, i, s, bad, _⟩ := Orders.measured_obstruction F L t x tends right fails
  exact ⟨n, c, i, s, bad, fun v => exact_prior v bad⟩


/-- Pose the denial of exactly the prediction furnished by the
earlier data. This is a choice of challenge, never a prescription
to change the past event that the challenge concerns. -/
def challenge (q : Reading) (y : ℤ) : Bool :=
  !(decideFrom (amount q false) (amount q true) y)

theorem single_contradiction (v : Actual q) (low error : ℤ)
    (estimate : low ≤ prior q v.old v.mark ∧ prior q v.old v.mark ≤ low + error)
    (asked : v.arm = challenge q low) :
    |amount q false - amount q true| ≤ (q.last.card : ℤ) + error := by
  by_contra! apart
  have e := (recovered v low error estimate apart).trans asked
  unfold challenge at e
  exact Bool.not_ne_self _ e.symm

def opposed (q : Reading) : Prop :=
  ∃ v : Actual q, v.arm = challenge q (prior q v.old v.mark)

theorem by_contradiction (h : opposed q) : q.bound := by
  obtain ⟨v, asked⟩ := h
  have e := single_contradiction v _ 0 ⟨le_rfl, by simp⟩ asked
  simp only [amount, Bool.false_eq_true, if_false, if_true, abs_le] at e
  unfold Reading.bound
  omega

theorem from_one_challenge (F : Family)
    (count : ∀ t, F.tests t Reading.bound → F.small t (fun n => (F.stage t n).pull))
    (forward : ∀ t x, F.tends t x →
      Tendsto (fun n => ‖(F.stage t n).source‖) atTop (𝓝 0) → F.solves x)
    (t : F.Tape) (x : F.Field) (tends : F.tends t x)
    (right : ∀ n, Function.RightInverse (F.stage t n).lift (F.stage t n).project)
    (deployed : F.tests t opposed) : F.solves x :=
  forward t x tends (F.source_of_counts count t right fun n c i sign =>
    by_contradiction (deployed n c i sign))


/-- Fix a single old proposition (possibly different on each row).
The decoder, fixed at its original two meanings, names it without
seeing the branch. Only one actual response sign is used on each
interior row of the requested arm. -/
def meaning (read : Fin q.size → Bool → Bool) (m : Fin q.size → Bool) :
    Fin q.size → Bool :=
  fun i => decide (read i false ≠ m i)

theorem meaning_iff {p : Bool → Bool} (inj : Function.Injective p) (m b : Bool) :
    p b = m ↔ b = decide (p false ≠ m) := by
  by_cases e : p false = m
  · subst m
    simp [inj.eq_iff]
  · obtain ⟨w, rfl⟩ := Finite.injective_iff_surjective.mp inj m
    have : w = true := by
      cases w
      · exact (e rfl).elim
      · rfl
    simp [this, inj.eq_iff]

theorem one_old_answer (saved m : Fin q.size → Bool) (read : Fin q.size → Bool → Bool)
    (names : ∀ i ∉ q.last, Function.Injective (read i))
    (call : Bool) (p : Equiv.Perm (Fin q.size))
    (chosen : call = challenge q (prior q saved (meaning (q := q) read m)))
    (returns : ∀ i ∉ q.last,
      read i (D0GRExecution.delivered ((table q call).image p) i (saved i)) = m i) :
    opposed q := by
  have ok (i) (hi : i ∉ q.last) : p.symm i ∈ table q call ↔
      saved i = meaning (q := q) read m i := by
    have hit := (meaning_iff (names i hi) _ _).mp (returns i hi)
    have entry : i ∈ (table q call).image p ↔ p.symm i ∈ table q call := by
      simp [Finset.mem_image, ← Equiv.eq_symm_apply]
    change D0GRExecution.delivered ((table q call).image p) i (saved i) =
      meaning (q := q) read m i at hit
    rw [← entry, ← hit]
    unfold D0GRExecution.delivered
    by_cases h : i ∈ (table q call).image p <;> cases saved i <;> simp [h]
  exact ⟨⟨call, saved, meaning (q := q) read m, p.symm, ok⟩, chosen⟩

theorem from_earlier_registers (both : q.possible) : opposed q := by
  obtain ⟨p,r,write,read,returns⟩ := both
  let saved (i) := write i false
  let m : Fin q.size → Bool := fun _ => false
  let ask := challenge q (prior q saved (meaning (q := q) read m))
  have names (i) (hi : i ∉ q.last) : Function.Injective (read i) := by
    refine Finite.injective_iff_surjective.mpr fun b => ?_
    exact ⟨_, (returns i hi b).1⟩
  apply one_old_answer saved m read names ask (if ask then r else p) rfl
  intro i hi
  have h := returns i hi false
  unfold table
  cases ask
  · exact h.1
  · exact h.2

/-- The existence of a successful challenge by arbitrary data fitted
afterwards is exactly the old bound. It is not the missing derivation. -/
theorem opposed_iff (q : Reading) : opposed q ↔ q.bound :=
  ⟨by_contradiction, fun h => from_earlier_registers
      ((D0GRExecution.first_reading_iff q.left q.right q.last).mpr h)⟩


/-- The literal polarity over a whole proof and over the interval
which the old count actually reads are different observables. The
rest consists of the two genuine translations to and from that interval. -/
structure Part where
  start : Bool
  incoming : Bool
  outgoing : Bool
  finish : Bool

def Part.outside (t : Part) := (t.start ^^ t.incoming) ^^ (t.outgoing ^^ t.finish)
def Part.whole (t : Part) := t.start ^^ t.finish
def Part.middle (t : Part) := hit t.incoming t.outgoing

theorem Part.split (t : Part) :
    t.whole = (t.outside ^^ (t.incoming ^^ t.outgoing)) := by
  rcases t with ⟨a,b,c,d⟩
  revert a b c d
  decide +kernel

/-- The full answer is unchanged even when the length, the internal
references and the two literal changes outside the interval vary. -/
theorem Part.sewn (p r : Part) (same : p.whole = r.whole) :
    p.middle - r.middle =
      (if p.whole then (-1 : ℤ) else 1) * (hit p.outside false - hit r.outside false) := by
  have f (v : Part) :
      v.middle = if v.whole then 1 - hit v.outside false else hit v.outside false := by
    rcases v with ⟨a,b,c,d⟩
    revert a b c d
    decide +kernel
  rw [f, f, ← same]
  split <;> ring

theorem whole_from_old (p r : Part) (s t : Bool)
    (first : p.start = s ↔ p.finish = t) (second : r.start = s ↔ r.finish = t) :
    p.whole = r.whole := by
  have a := (verdict_iff _ _ _ _).mp first
  have b := (verdict_iff _ _ _ _).mp second
  unfold Part.whole
  rw [a,b]
  exact (show ∀ x y s t, (x ^^ carry s t x) = (y ^^ carry s t y) from by decide +kernel)
    _ _ _ _

/-- Moving the reference by the new proposal, then discharging it.
The two order-dependent terms can be read directly on the old book
labels. No assertion is made that the extra reference is available. -/
def translated (b s p t : Bool) : Part :=
  ⟨b, carry s p b, carry p t (carry s p b), carry s t b⟩

theorem outside_change (b s p t : Bool) :
    (translated b s p t).middle = hit p t ∧
    (translated b s p t).outside = (s ^^ p) ∧
    (translated b s p t).whole = (s ^^ t) := by
  revert b s p t
  decide +kernel

theorem outside_recovers (b t : Bool) (p : Bool → Bool) (diff : p false ≠ p true)
    (actual call : Bool) :
    ((translated b (p actual) (p call) t).outside ^^ call) = actual := by
  rw [(outside_change _ _ _ _).2.1]
  cases actual <;> cases call <;> cases eq0 : p false <;> cases eq1 : p true <;>
    simp_all

variable {X : Type} [Fintype X]

theorem outside_account (p r : X → Part) (same : ∀ x, (p x).whole = (r x).whole) :
    ∑ x, ((p x).middle - (r x).middle) =
      ∑ x, (if (p x).whole then (-1 : ℤ) else 1) *
        (hit (p x).outside false - hit (r x).outside false) := by
  exact Finset.sum_congr rfl fun x _ => (p x).sewn (r x) (same x)

theorem needs_exterior (p r : X → Part) (same : ∀ x, (p x).whole = (r x).whole) :
    |∑ x, ((p x).middle - (r x).middle)| ≤
    ((Finset.univ.filter (fun x => (p x).outside ≠ (r x).outside)).card : ℤ) := by
  rw [outside_account p r same, ← Finset.sum_boole]
  refine (Finset.abs_sum_le_sum_abs _ _).trans (Finset.sum_le_sum fun x _ => ?_)
  cases w : (p x).whole <;> cases u : (p x).outside <;> cases v : (r x).outside <;>
    norm_num [hit]

/-- Serially earlier questions may change several fields together.
The directions include every induced term, with their actual gains.
All bounds here apply to a *single* physical covector. -/
structure Directions (s : Stage) (radius : ℝ) where
  size : ℕ
  call : Fin size → Reading
  v : Fin size → s.W
  gain : Fin size → ℝ
  width : Fin size → ℤ
  error : Fin size → ℝ
  nonneg : 0 ≤ radius
  calibration : ∀ i, |s.source (v i) - gain i *
    (((amount (call i) false - amount (call i) true : ℤ) : ℝ))| ≤ error i
  span : ∀ w : s.W, ∃ c : Fin size → ℝ,
    (∑ i, c i • v i) = w ∧
    ∑ i, |c i| * (|gain i| * (((((call i).last.card : ℤ) + width i : ℤ) : ℝ)) + error i)
      ≤ radius * ‖w‖

variable {s : Stage} {radius : ℝ}

def near (q : Reading) (width : ℤ) : Prop :=
  |amount q false - amount q true| ≤ (q.last.card : ℤ) + width

theorem Directions.small (z : Directions s radius)
    (control : ∀ i, near (z.call i) (z.width i)) :
    ‖s.source‖ ≤ radius := by
  apply ContinuousLinearMap.opNorm_le_bound _ z.nonneg
  intro w
  obtain ⟨c, eq, good⟩ := z.span w
  conv_lhs => rw [← eq, map_sum]
  refine (norm_sum_le _ _).trans ((Finset.sum_le_sum ?_).trans good)
  intro i _
  rw [map_smul, norm_smul, Real.norm_eq_abs, Real.norm_eq_abs]
  apply mul_le_mul_of_nonneg_left _ (abs_nonneg _)
  let n := amount (z.call i) false - amount (z.call i) true
  have lim : |(n : ℝ)| ≤ ((((z.call i).last.card : ℤ) + z.width i : ℤ) : ℝ) := by
    have yes : |n| ≤ ((z.call i).last.card : ℤ) + z.width i := control i
    exact_mod_cast yes
  calc
    _ ≤ |z.gain i * n| + |s.source (z.v i) - z.gain i * n| := by
      simpa only [add_comm (z.gain i * (n : ℝ)) (s.source (z.v i) - z.gain i * n), sub_add_cancel] using
        (abs_add_le (z.gain i * n) (s.source (z.v i) - z.gain i * n))
    _ ≤ _ := by
      rw [abs_mul]
      exact add_le_add (mul_le_mul_of_nonneg_left lim (abs_nonneg _)) (z.calibration i)

/-- An arbitrary later path and even a different set of mixed probes at
each stage suffice. A violation forces predictions arbitrarily far
along the original sequence, without one uniform choice of coordinate. -/
def earlierChoice (z : Directions s radius) (i : Fin z.size) : Prop :=
  let q := z.call i
  ¬near q (z.width i) ∧ ∀ (v : Actual q) (low : ℤ),
    low ≤ prior q v.old v.mark → prior q v.old v.mark ≤ low + z.width i →
    decideFrom (amount q false) (amount q true) low = v.arm

theorem Directions.dilemma (z : Directions s radius) :
    ‖s.source‖ ≤ radius ∨ ∃ i, earlierChoice z i := by
  by_cases all : ∀ i, near (z.call i) (z.width i)
  · exact Or.inl (z.small all)
  push Not at all
  obtain ⟨i, far⟩ := all
  exact Or.inr ⟨i, far, fun v low h k => recovered v low _ ⟨h, k⟩ (lt_of_not_ge far)⟩

theorem arbitrarily_late (F : Family)
    (forward : ∀ t x, F.tends t x →
      Tendsto (fun n => ‖(F.stage t n).source‖) atTop (𝓝 0) → F.solves x)
    (t : F.Tape) (x : F.Field) (tends : F.tends t x)
    (ε : ℕ → ℝ) (shrinks : Tendsto ε atTop (𝓝 0))
    (z : ∀ n, Directions (F.stage t n) (ε n)) (fails : ¬F.solves x) :
    ∀ N, ∃ n ≥ N, ∃ i, earlierChoice (z n) i := by
  intro N
  by_contra! notLater
  refine fails (forward t x tends ?_)
  apply squeeze_zero' (Eventually.of_forall fun n => norm_nonneg _) _ shrinks
  filter_upwards [eventually_ge_atTop N] with n hn
  exact (z n).dilemma.resolve_right (not_exists.mpr (notLater n hn))

/- Re-express two joint alternatives by a single letter. Keep the pivot
on every word and add it only at the other places of the difference mask.
No assumption on how many bits change, or on a measure of words. -/
namespace Pivot

variable {I : Type} [DecidableEq I] (j : I) (d : I → Bool)

def change (x : I → Bool) (i : I) :=
  if i = j then x i else x i ^^ (d i && x j)

theorem inverse (x : I → Bool) : change j d (change j d x) = x := by
  funext i
  by_cases e : i = j
  · simp [change, e]
  simp [change, e]

theorem add (x y : I → Bool) :
    change j d (fun i => x i ^^ y i) = fun i => change j d x i ^^ change j d y i := by
  funext i
  by_cases e : i = j
  · simp [change, e]
  simp only [change, e, if_false]
  cases x i <;> cases y i <;> cases d i <;> cases x j <;> cases y j <;> rfl

theorem one (h : d j = true) (x : I → Bool) (i : I) :
    change j d (fun k => x k ^^ d k) i =
      (change j d x i ^^ decide (i = j)) := by
  rw [add]
  by_cases e : i = j
  · simp [e, change, h]
  simp [e, change, h]

/-- The identical recoding of the reported order, actual order and
saved word intertwines the original update on every history. -/
theorem update (z t a : I → Bool) :
    change j d (fun i => z i ^^ t i ^^ a i) =
      fun i => change j d z i ^^ change j d t i ^^ change j d a i := by
  rw [add, add]

end Pivot

end Earlier


namespace ProofUse

open Discharge D0GRExecution

/-- The semantic mark is exactly the old operation on an issued case,
and the two uses of a pair are the two physical switches of that case. -/
theorem actual_mark (h : Branches) (b : Bool) :
    marked h b true = mark b h := by
  funext i
  by_cases e : i = b <;> simp [e, marked, mark]

theorem actual_pair (v : Bool × Bool) (h : Branches) (m b : Bool) :
    pass_pair (true && marked h b true m) (pass_pair (true && h m) v) =
    exchange (mark b h) m (exchange h m v) := by
  rw [actual_mark]
  rfl

theorem actual_discharge (u : Discharge.Use) (m : Bool) :
    returnsLetter m u.answer ↔ u.apply (fun x => x != m) = false :=
  (returnsLetter_iff _ _).trans (u.sound m).symm

variable {X : Type} [DecidableEq X] (A : Finset X)

/-- The very same question on both presentations. It can be posed
on a single polarity at each occurrence. -/
def stable (h : X → Branches) (old : X → Bool) : Prop :=
  ∀ i, h i (old i) = h i (delivered A i (old i))

theorem any_sign (h : X → Branches) (old : X → Bool) :
    stable A h old ↔ ∀ i, i ∉ A → h i false = h i true := by
  constructor
  · intro test i hi
    have heq := test i
    cases e : old i
    · simpa [delivered, hi, e] using heq
    · simpa [delivered, hi, e] using heq.symm
  · intro common i
    by_cases e : i ∈ A
    · simp [delivered,e]
    · cases k : old i <;> simp [delivered,e,common i e]

/-- Only the quotient by the displayed questions. Individual
presentations recorded elsewhere need not have been erased. -/
abbrev Origin := X ⊕ ↥A

def origin (i : X) (b : Bool) : Origin A :=
  if m : i ∈ A then if b then .inr ⟨i,m⟩ else .inl i else .inl i

theorem origin_onto : Function.Surjective (fun p : X × Bool => origin A p.1 p.2) := by
  rintro (i|⟨i,t⟩)
  · exact ⟨(i,false), by simp [origin]⟩
  · exact ⟨(i,true), by simp [origin,t]⟩

theorem continued (r : Origin A → Bool) (old : X → Bool) :
    stable A (fun i b => r (origin A i b)) old := by
  apply (any_sign A _ _).mpr
  intro i hi
  simp [origin, hi]

def onOrigin (h : X → Branches) : Origin A → Bool :=
  Sum.elim (fun i => h i false) (fun i => h i.val true)

theorem factor (h : X → Branches) (old : X → Bool) (same : stable A h old)
    (i : X) (b : Bool) : onOrigin A h (origin A i b) = h i b := by
  have common := (any_sign A h old).mp same i
  by_cases e : i ∈ A
  · cases b <;> simp [origin, e, onOrigin]
  · cases b <;> simp [origin, e, onOrigin, common e]

/-- At most one yes/no question has to be used. A difference of these
classes, however two histories are encoded, has an old separating test. -/
theorem all_old (old : X → Bool) (x y : X × Bool) :
    origin A x.1 x.2 = origin A y.1 y.2 ↔
    ∀ h : X → Branches, stable A h old → h x.1 x.2 = h y.1 y.2 := by
  constructor
  · intro eq h same
    rw [← factor _ _ _ same x.1 x.2, ← factor _ _ _ same y.1 y.2, eq]
  · intro test
    let r : Origin A → Bool := fun o => decide (origin A x.1 x.2 = o)
    have e := test _ (continued A r old)
    simpa [r] using e

omit [DecidableEq X] in
/-- The number of classes before any use of a variation, action or limit. -/
theorem classes [Fintype X] : Fintype.card (Origin A) = Fintype.card X + A.card := by
  simp [Origin]

theorem questions [Fintype X] (old : X → Bool) :
    Nat.card {h : X → Branches // stable A h old} = 2 ^ (Fintype.card X + A.card) := by
  let equiv : {h : X → Branches // stable A h old} ≃ (Origin A → Bool) :=
    { toFun := fun h => onOrigin A h.val
      invFun := fun u => ⟨_, continued A u old⟩
      left_inv := fun h => by
        apply Subtype.ext
        exact funext fun i => funext fun b => factor _ _ _ h.property i b
      right_inv := fun r => by
        funext i
        rcases i with i|⟨i,e⟩
        · simp [onOrigin,origin]
        · simp [onOrigin,origin] }
  rw [Nat.card_congr equiv, Nat.card_eq_fintype_card, Fintype.card_fun, classes]
  simp


/-- Allow a different way to name each of the two signed cases, and any
available evidence at the last positions. This does not presume that
each use is a permutation, or even acts separately on the two signs. -/
def passes (B Z : Finset X) (old now : X → Bool) (place : X × Bool → X × Bool) :=
  ∀ x y : X × Bool, ∀ h, stable A h old → h x.1 x.2 ≠ h y.1 y.2 →
    ∃ g, stable (B ∪ Z) g now ∧
      g (place x).1 (place x).2 ≠ g (place y).1 (place y).2

variable {A} {B Z : Finset X} {old now : X → Bool} {place : X × Bool → X × Bool}

/-- The second question may depend on the two cases being compared,
as well as on the first question. No common decoder is needed. -/
theorem passes.bound [Fintype X] (p : passes A B Z old now place) :
    A.card ≤ B.card + Z.card := by
  classical
  obtain ⟨represent, right⟩ := (origin_onto A).hasRightInverse
  let code := fun i : Origin A =>
    origin (B ∪ Z) (place (represent i)).1 (place (represent i)).2
  have inj : Function.Injective code := by
    intro i j e
    have agree := (all_old (B ∪ Z) now (place (represent i)) (place (represent j))).mp e
    refine (right i).symm.trans (Eq.trans ?_ (right j))
    apply (all_old A old (represent i) (represent j)).mpr
    intro h good
    by_contra diff
    obtain ⟨g, same, no⟩ := p _ _ _ good diff
    exact no (agree g same)
  have card := Fintype.card_le_of_injective _ inj
  rw [classes, classes] at card
  exact le_trans (Nat.le_of_add_le_add_left card) (Finset.card_union_le _ _)

theorem lost_ground [Fintype X] (large : B.card + Z.card < A.card)
    (first second : X → Bool) (name : X × Bool → X × Bool) :
    ∃ x y : X × Bool, ∃ h, stable A h first ∧ h x.1 x.2 ≠ h y.1 y.2 ∧
      ∀ g, stable (B ∪ Z) g second →
        g (name x).1 (name x).2 = g (name y).1 (name y).2 := by
  have bad : ¬passes A B Z first second name :=
    fun p => large.not_ge p.bound
  unfold passes at bad
  push Not at bad
  exact bad

/-- Only the direction from the larger family of distinctions is
consumed. No transfer is needed for a smaller family to a bigger one. -/
def carries (q : Reading) : Prop :=
  ∃ s : Bool, let A := Earlier.table q s
               let B := Earlier.table q (!s)
               B.card ≤ A.card ∧ ∃ Z : Finset (Fin q.size), Z.card ≤ q.last.card ∧
                 ∃ first second name, passes A B Z first second name

theorem bound {q : Reading} (c : carries q) : q.bound := by
  obtain ⟨s, above, Z, size, a, b, place, p⟩ := c
  have cap := p.bound
  unfold Reading.bound
  cases s <;> simp [Earlier.table] at above cap <;> omega

theorem equations (F : Family)
    (count : ∀ t, F.tests t Reading.bound → F.small t (fun n => (F.stage t n).pull))
    (forward : ∀ t x, F.tends t x →
      Tendsto (fun n => ‖(F.stage t n).source‖) atTop (𝓝 0) → F.solves x)
    (t : F.Tape) (x : F.Field) (tends : F.tends t x)
    (right : ∀ n, Function.RightInverse (F.stage t n).lift (F.stage t n).project)
    (enough : F.tests t carries) : F.solves x :=
  forward t x tends (F.source_of_counts count t right fun n c i sign =>
    bound (enough n c i sign))

theorem from_failure (F : Family) (limits : F.Limits)
    (t : F.Tape) (x : F.Field) (tends : F.tends t x)
    (right : ∀ n, Function.RightInverse (F.stage t n).lift (F.stage t n).project)
    (fails : ¬F.solves x) :
    ∃ n c i sign, let q := F.question t n c i sign
                  ∃ s : Bool, let A := Earlier.table q s
                              let B := Earlier.table q (!s)
                              ∀ Z : Finset (Fin q.size), Z.card ≤ q.last.card →
                              ∀ first second name, ¬passes A B Z first second name := by
  obtain ⟨n, c, i, sign, bad, _⟩ := Orders.measured_obstruction F limits t x tends right fails
  refine ⟨n,c,i,sign,?_⟩
  let q := F.question t n c i sign
  by_cases le : q.left.card ≤ q.right.card
  · exact ⟨true, fun Z h f r p ok => bad (bound ⟨true, le, Z, h, f, r, p, ok⟩)⟩
  exact ⟨false, fun Z h f r p ok =>
    bad (bound ⟨false, le_of_not_ge le, Z, h, f, r, p, ok⟩)⟩

/-- A full argument can use a table for one question and a completely
different one for another. Recovery is allowed to depend arbitrarily
on the entire new table and on the auxiliary answers. -/
abbrev Tables (A : Finset X) (f : X → Bool) :=
  {h : X → Branches // stable A h f}

theorem capacity [Fintype X] {k : ℕ}
    (translate : Tables A old → Tables B now)
    (aux : Tables A old → (Fin k → Bool))
    (separates : ∀ h g, translate h = translate g → aux h = aux g →
      ∀ i b, h.val i b = g.val i b) : A.card ≤ B.card + k := by
  classical
  letI : Fintype Branches := inferInstanceAs (Fintype (Bool → Bool))
  let all : Tables A old → Tables B now × (Fin k → Bool) :=
    fun h => (translate h, aux h)
  have inj : Function.Injective all := by
    intro h g same
    exact Subtype.ext (funext fun i => funext fun b =>
       separates h g (congrArg Prod.fst same) (congrArg Prod.snd same) i b)
  have bound := Nat.card_le_card_of_injective _ inj
  rw [Nat.card_prod, questions A, questions B,
    Nat.card_eq_fintype_card (α := Fin k → Bool), Fintype.card_fun,
    Fintype.card_bool, Fintype.card_fin, ← pow_add] at bound
  have exp := (pow_le_pow_iff_right₀ (by decide : (1 : ℕ) < 2)).mp bound
  omega

/-- Any two tables are chosen only after all common evidence is fixed.
If the coding loses too much, one old application will tell them apart.
No family of physically simultaneous queries is needed. -/
theorem lost_application [Fintype X] {k : ℕ}
    (large : B.card + k < A.card)
    (translate : Tables A old → Tables B now) (aux : Tables A old → (Fin k → Bool)) :
    ∃ h g, translate h = translate g ∧ aux h = aux g ∧
      ∃ i b, h.val i b ≠ g.val i b := by
  by_contra! none
  apply large.not_ge
  apply capacity translate aux
  exact none

def substitutes (q : Reading) : Prop :=
  ∃ s : Bool, let A := Earlier.table q s
               let B := Earlier.table q (!s)
               B.card ≤ A.card ∧ ∃ f g : Fin q.size → Bool,
               ∃ (tr : Tables A f → Tables B g)
                 (aux : Tables A f → (Fin q.last.card → Bool)),
               ∀ h k, tr h = tr k → aux h = aux k → ∀ i b, h.val i b = k.val i b

theorem substitutes_bound {q : Reading} (c : substitutes q) : q.bound := by
  obtain ⟨s, above, first, second, tr, aux, proof⟩ := c
  have cap := capacity tr aux proof
  unfold Reading.bound
  cases s <;> simp [Earlier.table] at above cap <;> omega

theorem from_substitutions (F : Family)
    (count : ∀ t, F.tests t Reading.bound → F.small t (fun n => (F.stage t n).pull))
    (forward : ∀ t x, F.tends t x →
      Tendsto (fun n => ‖(F.stage t n).source‖) atTop (𝓝 0) → F.solves x)
    (t : F.Tape) (x : F.Field) (tends : F.tends t x)
    (right : ∀ n, Function.RightInverse (F.stage t n).lift (F.stage t n).project)
    (enough : F.tests t substitutes) : F.solves x :=
  forward t x tends (F.source_of_counts count t right fun n c i sign =>
    substitutes_bound (enough n c i sign))

end ProofUse


namespace Double

open Objections

def first : Word Bool := id
def second : Word Bool := Bool.not

/-- Align four physical lists at the old occurrences before consulting
their answers. The two one-change lists have the same cardinality;
they are not assumed to preserve the same occurrences. -/
structure Paths (q : Reading) where
  flip : Fin q.size → Word Bool → Bool
  initial : (Finset.univ.filter (fun i => flip i zero = false)).card = q.left.card
  step : (Finset.univ.filter (fun i => flip i first = false)).card = q.right.card
  again : (Finset.univ.filter (fun i => flip i second = false)).card = q.right.card
  atRow : ∀ i, Square (flip i) first second

variable {q : Reading}

def Paths.twice (p : Paths q) : ℤ :=
  (Finset.univ.filter (fun i => p.flip i (plus first second) = false)).card

def Paths.bend (p : Paths q) : ℤ := (q.left.card : ℤ) - 2 * q.right.card + p.twice

/-- Count only the rows separating the two presentations of the same
increment or retaining an additional distinction that breaks the proof.
An unused old sign is included in the latter case. -/
noncomputable def Paths.exposed (p : Paths q) : Finset (Fin q.size) := by
  classical
  exact Finset.univ.filter fun i =>
    p.flip i first ≠ p.flip i second ∨ ¬(p.atRow i).linked

theorem Paths.double_bound (p : Paths q) :
    |(q.left.card : ℤ) - p.twice| ≤ (p.exposed.card : ℤ) := by
  classical
  unfold Paths.twice Paths.exposed
  rw [← p.initial]
  simp only [← Finset.sum_boole, ← Finset.sum_sub_distrib]
  refine (Finset.abs_sum_le_sum_abs _ _).trans (Finset.sum_le_sum fun i _ => ?_)
  by_cases witness : p.flip i first ≠ p.flip i second ∨ ¬(p.atRow i).linked
  · rw [if_pos witness]
    split_ifs <;> norm_num
  rw [if_neg witness]
  push Not at witness
  rw [(p.atRow i).closed witness.2 witness.1]
  simp

theorem Paths.original_bound (p : Paths q) :
    2 * |(q.left.card : ℤ) - q.right.card| ≤ p.exposed.card + |p.bend| := by
  have one := p.double_bound
  unfold Paths.bend
  have b := abs_le.mp one
  rw [abs_eq_max_neg, abs_eq_max_neg]
  omega

/-- The same original one-unit comparison follows. In the smooth limit
the second difference consumes a vanishing fraction of the last places. -/
def enough (q : Reading) :=
  ∃ p : Paths q, (p.exposed.card : ℤ) + |p.bend| ≤ 2 * q.last.card

theorem bound (c : enough q) : q.bound := by
  obtain ⟨p, small⟩ := c
  have e := p.original_bound.trans small
  unfold Reading.bound
  rw [abs_eq_max_neg] at e
  omega

theorem equations (F : Family)
    (count : ∀ t, F.tests t Reading.bound → F.small t (fun n => (F.stage t n).pull))
    (forward : ∀ t x, F.tends t x →
      Tendsto (fun n => ‖(F.stage t n).source‖) atTop (𝓝 0) → F.solves x)
    (t : F.Tape) (x : F.Field) (tends : F.tends t x)
    (right : ∀ n, Function.RightInverse (F.stage t n).lift (F.stage t n).project)
    (data : F.tests t enough) : F.solves x :=
  forward t x tends (F.source_of_counts count t right fun n c i sign =>
    bound (data n c i sign))

theorem obstruction (F : Family) (limits : F.Limits)
    (t : F.Tape) (x : F.Field) (tends : F.tends t x)
    (right : ∀ n, Function.RightInverse (F.stage t n).lift (F.stage t n).project)
    (fails : ¬F.solves x) :
    ∃ n c i sign, let q := F.question t n c i sign
                  ¬q.bound ∧ ∀ p : Paths q,
                    2 * (q.last.card : ℤ) < p.exposed.card + |p.bend| := by
  obtain ⟨n, c, i, sign, bad, _⟩ := Orders.measured_obstruction F limits t x tends right fails
  exact ⟨n, c, i, sign, bad, fun p => not_le.mp fun low => bad (bound ⟨p, low⟩)⟩

end Double


namespace SignedCases

open D0.Foundation.DirectedObjections

/-- All ways to read an occurrence on the two old orders. No value on
the other arguments is specified. The two presentations can place the
old occurrence at entirely different ranks. -/
structure Uses (q : Reading) where
  start : Fin q.size → Evidence
  question : Fin q.size → Evidence → Bool
  initial : Equiv.Perm (Fin q.size)
  terminal : Equiv.Perm (Fin q.size)
  current : ∀ i, initial i ∈ q.left ↔ question i (start i) = true
  opposite : ∀ i, terminal i ∈ q.right ↔ question i (reverseSign (start i)) = true

variable {q : Reading}

/-- The number already essential for the single supplied question and
its old continuations, before considering any additional observations. -/
def separates (f : Evidence → Bool) :=
  ∀ x y, Test.same f x y → x = y

theorem alternatives (f : Evidence → Bool) :
    separates f ↔ ∃ u, f u ≠ f (reverseSign u) := by
  constructor
  · intro all
    by_contra! agrees
    have h : Test.same f (false,0) (reverseSign (false,0)) := by
      intro w
      have step : ∀ v t, Test.act v (reverseSign t) = reverseSign (Test.act v t) :=
        by decide +kernel
      rw [step, ← agrees]
    exact opposite_answer _ (all _ _ h)
  · rintro ⟨u, yes⟩ x y same
    by_contra diff
    exact yes (Test.collapses x y diff same u)

noncomputable def Uses.allCases (u : Uses q) : Finset (Fin q.size) := by
  classical
  exact Finset.univ.filter fun i => separates (u.question i)

/-- Every changed term requires the full list of distinctions, not
merely a different spelling of the two old answers. -/
theorem Uses.bound (u : Uses q) :
    |(q.left.card : ℤ) - q.right.card| ≤ (u.allCases.card : ℤ) := by
  classical
  let l := q.left.map u.initial.symm.toEmbedding
  let r := q.right.map u.terminal.symm.toEmbedding
  have ok : ∀ i ∉ u.allCases, i ∈ l ↔ i ∈ r := by
    intro i hie
    have yes : ¬separates (u.question i) := by simpa [Uses.allCases] using hie
    rw [alternatives] at yes
    push Not at yes
    simpa [l,r] using (u.current i).trans
      ((iff_of_eq (congrArg (· = true) (yes (u.start i)))).trans (u.opposite i).symm)
  have limits := D0GRExecution.kept_count_bound l r u.allCases ok
  simp only [l,r,Finset.card_map] at limits
  rw [abs_le]
  omega

theorem Uses.information {ι H : Type} [Fintype ι] [Fintype H] (u : Uses q)
    (i : Fin q.size) (hi : i ∈ u.allCases)
    (store : (ι → Evidence) → H)
    (use : ∀ x y, store x = store y → ∀ k, Test.same (u.question i) (x k) (y k)) :
    16 ^ Fintype.card ι ≤ Fintype.card H := by
  classical
  have h : separates (u.question i) := by simpa [Uses.allCases] using hi
  obtain ⟨z, diff⟩ := (alternatives _).mp h
  exact Test.many (fun _ => z) (fun _ => u.question i) (fun _ => diff) store use

/-- A violation forces these applications under *every* continuation
of the two old values, even though the initial word may be chosen anew
at every old occurrence. -/
theorem from_failure (F : Family) (limits : F.Limits)
    (t : F.Tape) (x : F.Field) (tends : F.tends t x)
    (right : ∀ n, Function.RightInverse (F.stage t n).lift (F.stage t n).project)
    (fails : ¬F.solves x) :
    ∃ n c i sign, let q := F.question t n c i sign
                  ¬q.bound ∧ ∀ u : Uses q, q.last.card < u.allCases.card := by
  obtain ⟨n, c, i, sign, bad, _⟩ := Orders.measured_obstruction F limits t x tends right fails
  refine ⟨n,c,i,sign,bad,?_⟩
  intro u
  have eq := abs_le.mp u.bound
  apply lt_of_not_ge
  intro e
  apply bad
  unfold Reading.bound
  omega

/-- Use exactly the lists and signs of the original GR proof.
One answered distinction is enough. Multiplication by its nonzero
difference is the same on every quadruple. -/
theorem one_origin {I J K L : Type} [Fintype I] [Fintype J] [Fintype K] [Fintype L]
    (s : Bool) (a : I → D0.Omega8) (c : J → D0.Omega8)
    (d : K → D0.Omega8) (b : L → D0.Omega8) (f : Evidence → ℤ) (x : Evidence) :
    (∑ i, ∑ j, ∑ k, ∑ l, Point.read f x (label s (a i)) (label s (c j))
        (label s (d k)) (label s (b l))) =
      Orders.determinant s a c d b * Point.polarity f x := by
  rw [← Orders.response_sum]
  simp only [Finset.sum_mul, Point.first_order]

/-- The full input contrast uses the same single origin as the
symmetric form. A proposed discrepancy can be checked by a single
old order on a single quadruple. -/
theorem origin_or_objection {I J K L : Type} [Fintype I] [Fintype J] [Fintype K] [Fintype L]
    (s : Bool) (a : I → D0.Omega8) (c : J → D0.Omega8)
    (d : K → D0.Omega8) (b : L → D0.Omega8) (f : Evidence → ℤ) (x : Evidence)
    (offered : I → J → K → L → ℤ)
    (different : (∑ i, ∑ j, ∑ k, ∑ l, offered i j k l) ≠
      Orders.determinant s a c d b * Point.polarity f x) :
    ∃ i j k l, offered i j k l ≠ Point.read f x (label s (a i)) (label s (c j))
      (label s (d k)) (label s (b l)) := by
  by_contra! no
  apply different
  simpa only [no] using one_origin s a c d b f x

/-! Reading the outer polarity as the dependency of one conditional
continuation. The two rows use the same old unsigned name. -/
namespace Rows

open D0GRExecution D0.Claims

def atRow (x : Evidence) (b : Bool) := withVerdict (b && x.1) x.2
def sign (x : Evidence) (b : Bool) := (atRow x b).val % 2 == 1
def unsigned (x : Evidence) := x.2.val / 2
def cross (x : Evidence) : Evidence := (x.1,withVerdict x.1 x.2)
def discharge (b : Bool) (x : Evidence) :=
  if b then reverseSign (Point.outside x) else Point.outside x

theorem dependency (x : Evidence) : (sign x false ^^ sign x true) = x.1 := by
  revert x
  decide +kernel

theorem identified (x y : Evidence) (name : unsigned x = unsigned y)
    (rows : ∀ i, sign x i = sign y i) : x = y := by
  revert x y
  decide +kernel

theorem swap (x : Evidence) (b : Bool) :
    atRow (cross x) b = atRow x (!b) := by
  revert x b
  decide +kernel

theorem old (x : Evidence) (b : Bool) :
    unsigned (discharge b x) = unsigned x ∧
    sign (discharge b x) = marked (sign x) b true := by
  refine ⟨?_, ?_⟩
  · revert x b
    decide +kernel
  · funext i
    revert x b i
    decide +kernel

theorem unique (x y : Evidence) (b : Bool) (same : unsigned y = unsigned x)
    (effect : sign y = marked (sign x) b true) : y = discharge b x :=
  identified _ _ (same.trans (old x b).1.symm)
    (congrFun (effect.trans (old x b).2.symm))

theorem two_uses (v : Bool × Bool) (x : Evidence) (m b : Bool) :
    pass_pair (sign (discharge b x) m) (pass_pair (sign x m) v) =
    pass_pair (m != b) v := by
  rw [(old x b).2]
  rcases v with ⟨a,c⟩
  simpa using paired_switch a c m b true true (sign x)

theorem last (x : Evidence) :
    command 0 x = discharge false (cross x) := by
  revert x
  decide +kernel

theorem other (r : Fin 4) (hr : r ≠ 0) (x : Evidence) (b : Bool) :
    atRow (Point.gamma r x) b = Q8.mul (D0.Foundation.DirectedObjections.mark r) (atRow x (!b)) := by
  revert r hr x b
  decide +kernel

theorem change_at_zero (x : Evidence) :
    Point.gamma 0 x = discharge false x := rfl

theorem only_close (u : Evidence → Evidence)
    (h : ∀ x, u (Point.gamma 0 (Point.gamma 1 (Point.gamma 2 (Point.gamma 3 x)))) = x)
    (x : Evidence) :
    sign (u x) = marked (fun i => sign x (!i)) false true := by
  have swapSign : sign (cross x) = fun i => sign x (!i) := by
    funext i
    simp only [sign, swap]
  rw [Point.unique_close u h,last,(old (cross x) false).2,swapSign]

end Rows

end SignedCases


/-! ## One resolved use on every actual occurrence

The two presentations do not have to be aligned or to use the same
earlier predictions or even the same intermediate propositions.
-/
namespace Evaluation

open Substitute

def verdict (b : Bool) : ℤ := if b then -1 else 1

def issued (b m B : Bool) :=
  verdict b * (Substitute.error m (doneAt B) ((1 : ℤ),-1)).1

theorem signed (b m B : Bool) :
    issued b m B = 2 * (hit b B - hit b m) := by
  revert b m B
  decide +kernel

theorem accepted (b m B : Bool) :
    issued b m B = 0 ↔ D0GRExecution.returnsLetter m B := by
  rw [D0GRExecution.returnsLetter_iff]
  revert b m B
  decide +kernel

/-- Why a genuine use can never depend on the rejected row, even if
the proof leading to the output is entirely different. -/
theorem one_use (b m : Bool) (u : Discharge.Use) :
    issued b m u.answer = 0 ↔ u.apply (fun i => i != m) = false := by
  rw [accepted,ProofUse.actual_discharge]

structure Side {N : ℕ} (s : Finset (Fin N)) where
  stated : Fin N → Bool
  old : Fin N → Bool
  given : Fin N → Bool
  index : Equiv.Perm (Fin N)
  retained : ∀ i, index i ∈ s ↔ stated i = given i

namespace Side
variable {N : ℕ} {s : Finset (Fin N)} (p : Side s)

def before := ∑ i, hit (p.stated i) (p.old i)
def contribution := ∑ i, issued (p.stated i) (p.old i) (p.given i)

theorem count : p.contribution = 2 * ((s.card : ℤ) - p.before) := by
  unfold contribution before
  simp_rw [signed]
  rw [← Finset.mul_sum,Finset.sum_sub_distrib,
      Reading.count_hits s p.index p.stated p.given p.retained]

theorem from_path (n : Fin N → ℕ)
    (path : ∀ i, History ℤ (n i))
    (first : ∀ i, (path i).answer 0 = verdict (p.stated i) * verdict (p.old i))
    (last : ∀ i, (path i).answer (Fin.last (n i)) =
                  verdict (p.stated i) * verdict (p.given i)) :
    p.contribution = ∑ i, ∑ j, (path i).difference j := by
  unfold contribution
  apply Finset.sum_congr rfl
  intro i _
  rw [History.total, first,last]
  exact (show ∀ b m B, issued b m B = verdict b * verdict B - verdict b * verdict m
    from by decide +kernel) _ _ _

end Side

structure Accounts (q : Reading) where
  first : Side q.left
  second : Side q.right

namespace Accounts
variable {q : Reading} (a : Accounts q)

def change := a.first.before - a.second.before
def useChange := a.first.contribution - a.second.contribution

theorem full :
    16 * ((q.left.card : ℤ) - q.right.card) =
    16 * a.change + 8 * a.useChange := by
  unfold change useChange
  rw [Side.count,Side.count]
  ring

theorem bound (h : |2 * a.change + a.useChange| ≤ 2 * (q.last.card : ℤ)) :
    q.bound := by
  have eq := a.full
  rw [abs_le] at h
  unfold Reading.bound
  omega

end Accounts

theorem from_failure (F : Family) (limits : F.Limits)
    (t : F.Tape) (x : F.Field) (tends : F.tends t x)
    (right : ∀ n, Function.RightInverse (F.stage t n).lift (F.stage t n).project)
    (fails : ¬F.solves x) :
    ∃ n c i sign, let q := F.question t n c i sign
                  ∀ a : Accounts q, 2 * (q.last.card : ℤ) < |2 * a.change + a.useChange| := by
  obtain ⟨n,c,i,sign,bad,_⟩ := Orders.measured_obstruction F limits t x tends right fails
  exact ⟨n,c,i,sign,fun a => lt_of_not_ge fun h => bad (a.bound h)⟩

end Evaluation


namespace SignedCases
open D0.Foundation.DirectedObjections Third

/-- The terminal question alone selects the interpretation of its old
role. The supplied versions, signed starts and the selected row may
vary at every occurrence. -/
theorem all_starts {I J K L : Type} [Fintype I] [Fintype J] [Fintype K] [Fintype L]
    (s : Bool) (a : I → D0.Omega8) (c : J → D0.Omega8)
    (d : K → D0.Omega8) (b : L → D0.Omega8)
    (start : I → J → K → L → Evidence)
    (accepted : I → J → K → L → Bool) :
    (∑ i, ∑ j, ∑ k, ∑ l,
      (after (label s (b l)) (start i j k l)
        (pending (label s (a i)) (label s (c j)) (label s (d k)) (start i j k l))
        (accepted i j k l) -
       after (label s (b l)) (start i j k l)
        (pending (label s (a i)) (label s (d k)) (label s (c j)) (start i j k l))
        (accepted i j k l))) =
    2 * Orders.determinant s a c d b := by
  simp_rw [Third.first_minus_second,← Finset.mul_sum]
  rw [Orders.response_sum]

def settle (m : Bool) (x : Evidence) : Evidence := (false,row x m)

/-- A genuine use of the *settled name* commutes with substitution,
including for the old answer at the missing place. -/
theorem previous (m : Bool) (x : Evidence) (y : Fin 8) :
    settle m (oldAnswer y x) = oldAnswer y (settle m x) := by
  change (false,row (oldAnswer y x) m) = (false,D0.Claims.Q8.mul y (row x m))
  rw [old_action]

theorem after_conversion (m : Bool) (x : Evidence) (y : Fin 8) :
    settle m (conversion (realName y) (Point.issue (D0.Claims.Q8.inv y) x)) =
      conversion (realName y) (Point.issue (D0.Claims.Q8.inv y) (settle m x)) := by
  rw [convert,convert,previous]

end SignedCases

/-! ## Discharging the disputed order on the issued record -/
namespace TwoOrders

open D0.Foundation.DirectedObjections Occurrence Discharge

def pair (h : Branches) : Bool × Bool := (h false,h true)
def interchange (h : Branches) : Branches := fun i => h (!i)

def issue (side : Bool) (h : Branches) := interchange (Discharge.mark side h)

/-- No new table. These are the two possible changes of one row
followed by the literal exchange of the two positions. -/
theorem first (h : Branches) : pair (issue false h) = Occurrence.step (pair h) := by
  simp [pair,issue,interchange,Discharge.mark,Occurrence.step]

theorem opposite (m : Bool) (h : Branches) : issue (!m) (issue m h) = h := by
  funext i
  cases m <;> cases i <;> simp [issue,interchange,Discharge.mark]

theorem open_then_fixed (m : Bool) (h : Branches) (d : h false ≠ h true) :
    issue m h = fixed (h m) := by rw [issue, fixed_after m h d]; rfl

theorem old_resolution (a : Discharge.Use) (h : Branches) (d : h false ≠ h true) :
    issue a.answer h = fixed (a.apply h) := by rw [open_then_fixed _ h d, a.evaluate]

/-- The involution changing the names of both the condition and its
conclusion fixes every unresolved, nonconstant continuation. -/
def reflect (h : Branches) := deny (interchange h)

theorem twice (h : Branches) : reflect (reflect h) = h := by
  funext i
  simp [reflect,deny,interchange]

theorem mirrors (m : Bool) (h : Branches) :
    reflect (issue m h) = issue (!m) (reflect h) := by
  funext i
  cases m <;> cases i <;> simp [issue,reflect,deny,interchange,Discharge.mark]

theorem still (h : Branches) (d : h false ≠ h true) : reflect h = h := by
  rcases Discharge.forms h with e|e|e|e <;> rw [e] at d ⊢
  · exact (d rfl).elim
  · exact (d rfl).elim
  · funext i; simp [reflect,deny,interchange]
  · funext i; simp [reflect,deny,interchange]

/-- No assignment of the accepted row from this open continuation
alone can respect both changes of names. -/
theorem no_origin (h : Branches) (d : h false ≠ h true)
    (establish : Branches → Bool) : establish (reflect h) ≠ !(establish h) := by
  rw [still h d]
  simp

/-- All earlier information is included in Z. A difference cannot be
recovered from a context unchanged by the two changes of names. -/
theorem earlier {Z Y : Type*} (change : Z → Z) (r : Z → Branches → Bool → Y)
    (independent : ∀ z h m, r (change z) (reflect h) (!m) = r z h m)
    (z : Z) (h : Branches) (d : h false ≠ h true)
    (different : r z h false ≠ r z h true) : change z ≠ z := by
  intro eq
  have k := independent z h false
  rw [eq, still h d] at k
  exact different k.symm

def branch (u v : Evidence → Bool) (e : Bool) (x : Evidence) : Branches :=
  fun m => if m then v x ^^ e else u x

/-- Whatever two binary questions witness the two actual orders,
their change on every old start equals the previously forced issue.
The same renaming works on all starts. -/
theorem actual_issue (i j : Fin 4) (u v : Evidence → Bool) (r : Bool → Bool → Prop)
    (ok : Separates (middle i j) u v r) :
    ∃ e : Bool, (∀ a b, r a b ↔ b = (a ^^ e)) ∧
       ∀ x m, branch u v e (if m then (middle i j).symm x else middle i j x) =
                issue m (branch u v e x) := by
  obtain ⟨e,rule,next⟩ := (separated_iff (false,0)).mp ok
  have direct : ∀ x, branch u v e (middle i j x) = issue false (branch u v e x) := by
    intro x
    have k : pair (branch u v e (middle i j x)) = pair (issue false (branch u v e x)) :=
      by rw [first]; exact next x
    funext m
    cases m
    · exact congrArg Prod.fst k
    · exact congrArg Prod.snd k
  refine ⟨e,rule,?_⟩
  intro x m
  cases m
  · exact direct x
  · have h := direct ((middle i j).symm x)
    rw [Equiv.apply_symm_apply] at h
    change _ = issue (!false) (branch u v e x)
    rw [h, opposite, if_pos rfl]


/-- An opening on each of the sixteen old starts already supplies
the two questions of the classification. The command used to produce
the old sign was present before either of the disputed letters. -/
def openRows (i j : Fin 4) (x : Evidence) :=
  branch (oldBit ∘ command j) (oldBit ∘ command i) false x

theorem openRows_once (i j : Fin 4) (distinct : i ≠ j) (x : Evidence) (m : Bool) :
    openRows i j (if m then (middle i j).symm x else middle i j x) =
      issue m (openRows i j x) := by
  obtain ⟨e,rule,how⟩ := actual_issue i j _ _ _
    (available i j distinct oldBit oldBit_opposite)
  have h := (rule false false).mp rfl
  simp at h
  subst e
  exact how _ _

/-- One can choose an open case without using the order. -/
theorem old_open (i j : Fin 4) (distinct : i ≠ j) (x : Evidence) :
    ∃ y, (y = x ∨ y = middle i j x) ∧ openRows i j y false ≠ openRows i j y true := by
  by_cases h : openRows i j x false ≠ openRows i j x true
  · exact ⟨x,.inl rfl,h⟩
  have e : openRows i j (middle i j x) = issue false (openRows i j x) :=
    openRows_once i j distinct x false
  refine ⟨middle i j x,.inr rfl,?_⟩
  rw [e]
  simp only [issue,interchange,Discharge.mark]
  simp_all

/-- A use of an old unconditional answer is precisely what can
distinguish which row was selected. -/
theorem compare_old (h : Branches) (d : h false ≠ h true) (m : Bool) :
    (issue m h true = h false) ↔ m = false := by
  rw [open_then_fixed _ h d]
  cases m <;> simp [fixed,d.symm]

def other (b : Bool) (h : Branches) : Prop := h true = b

theorem other_fixed (b c : Bool) :
    other (!b) (reflect (fixed c)) ↔ other b (fixed c) := by
  simp [other,reflect,interchange,deny,fixed]

/- Opposing the interpretation of the grounded conclusion exchanges
the two trials. This remains true for arbitrary further uses. -/
variable {Z : Type} {q : Reading}

/-- An actual signed ledger. The incoming data are to be supplied
from the preparation, not by matching the resulting scores. -/
structure Prior (a : Orders.Ledger q) (g : Equiv.Perm Z) where
  origin : Fin a.size → Z
  h : Z → Branches
  unresolved : ∀ z, h z false ≠ h z true
  same : ∀ z, h (g z) = h z
  use : Z → Branches → ℤ
  natural : ∀ z b, use (g z) (fixed (!b)) = use z (fixed b)
  bounded : ∀ z b, |use z (fixed b)| ≤ 1
  forward : ∀ x, (a.rows x).before = use (origin x) (issue false (h (origin x)))
  backward : ∀ x, (a.rows x).after = use (origin x) (issue true (h (origin x)))

variable {a : Orders.Ledger q} {g : Equiv.Perm Z}

def Prior.signed (u : Prior a g) (z : Z) := u.use z (fixed (u.h z false))

theorem Prior.returned (u : Prior a g) (z : Z) :
    u.use z (issue true (u.h z)) = u.signed (g z) := by
  rw [open_then_fixed _ _ (u.unresolved z), Prior.signed, u.same]
  have e := Bool.eq_not_of_ne (u.unresolved z)
  rw [e, u.natural]

theorem Prior.old (u : Prior a g) (x : Fin a.size) :
    (a.rows x).before = u.signed (u.origin x) ∧
    (a.rows x).after = u.signed (g (u.origin x)) := by
  rw [u.forward,u.backward,u.returned,open_then_fixed false _ (u.unresolved _)]
  exact ⟨rfl,rfl⟩

variable [Fintype Z] [DecidableEq Z]

def Prior.weight (u : Prior a g) (z : Z) : ℤ :=
  Orders.appearances u.origin z - Orders.appearances (g ∘ u.origin) z

theorem Prior.collect (u : Prior a g) :
    16 * ((q.left.card : ℤ) - q.right.card) = ∑ z, u.weight z * u.signed z := by
  rw [a.exact_count]
  have h (x) : (a.rows x).before = u.signed (u.origin x) := (u.old x).1
  have k (x) : (a.rows x).after = u.signed ((g ∘ u.origin) x) := (u.old x).2
  simp_rw [h,k,Prior.weight, sub_mul, Finset.sum_sub_distrib]
  rw [Orders.collect_by_origin u.origin u.signed,
      Orders.collect_by_origin (g ∘ u.origin) u.signed]

theorem Prior.bound (u : Prior a g) :
    |16 * ((q.left.card : ℤ) - q.right.card)| ≤ ∑ z, |u.weight z| := by
  rw [u.collect]
  refine (Finset.abs_sum_le_sum_abs _ _).trans ?_
  refine Finset.sum_le_sum fun z _ => ?_
  rw [abs_mul]
  exact mul_le_of_le_one_right (abs_nonneg _) (u.bounded z _)

/-- This test can use any finite alphabet of actual earlier evidence.
Its full imbalance is counted before the disputed order. -/
def sufficient (q : Reading) : Prop :=
  ∃ (a : Orders.Ledger q) (n : ℕ) (g : Equiv.Perm (Fin n)) (u : Prior a g),
    ∑ z, |u.weight z| ≤ 16 * q.last.card

theorem from_prior {q : Reading} (ok : sufficient q) : q.bound := by
  obtain ⟨a,n,g,u,h⟩ := ok
  have p := u.bound.trans h
  rw [abs_le] at p
  unfold Reading.bound
  omega

theorem from_prior_counts (F : Family)
    (count : ∀ t, F.tests t Reading.bound → F.small t (fun n => (F.stage t n).pull))
    (forward : ∀ t x, F.tends t x →
      Tendsto (fun n => ‖(F.stage t n).source‖) atTop (𝓝 0) → F.solves x)
    (t : F.Tape) (x : F.Field) (tends : F.tends t x)
    (right : ∀ n, Function.RightInverse (F.stage t n).lift (F.stage t n).project)
    (earliest : F.tests t sufficient) : F.solves x :=
  forward t x tends (F.source_of_counts count t right fun n c i sign =>
    from_prior (earliest n c i sign))

theorem cases_in_field (F : Family) (l : F.Limits)
    (t : F.Tape) (x : F.Field) (tends : F.tends t x)
    (right : ∀ n, Function.RightInverse (F.stage t n).lift (F.stage t n).project)
    (fails : ¬F.solves x) :
    ∃ n c i sign, let w := F.question t n c i sign
                  ¬w.bound ∧ ∀ a : Orders.Ledger w,
                    (∀ (d : ℕ) (g : Equiv.Perm (Fin d)) (u : Prior a g),
                      16 * (w.last.card : ℤ) < ∑ z, |u.weight z|) ∧
                    ∃ affected : Finset (Fin a.size), 8 * w.last.card < affected.card ∧
                      ∀ b ∈ affected, (a.rows b).before ≠ (a.rows b).after ∧
                      ∀ (r t : Fin 4), r ≠ t →
                      ∀ (Y : Type) (p : Evidence → Y) (f : Y → Y → ℤ),
                        same_test (middle r t) p f (a.rows b).before (a.rows b).after →
                          ∀ e, Function.Injective (starts (middle r t) p e) := by
  obtain ⟨n,c,i,sign,bad,many⟩ := Orders.measured_obstruction F l t x tends right fails
  refine ⟨n,c,i,sign,bad,?_⟩
  intro a
  constructor
  · exact fun d g u => lt_of_not_ge fun e => bad (from_prior ⟨a,d,g,u,e⟩)
  refine ⟨Orders.misses a.rows (Equiv.refl _), many a (Equiv.refl _), ?_⟩
  intro b hb
  have diff : (a.rows b).before ≠ (a.rows b).after := by
    have h := (Finset.mem_filter.mp hb).2
    change (a.rows b).unpaired ≠ -(a.rows b).unpaired at h
    have p := (a.rows b).residue
    omega
  exact ⟨diff,fun r t d _ p f ok e =>
    needs_four (middle r t) p f ok diff e (four_steps r t d e)⟩

end TwoOrders

/-! ## One old conditional opposition, used before and after delivery -/
namespace Reuse

open D0GRExecution D0.Foundation.DirectedObjections

variable {n : ℕ}

abbrev Given (n : ℕ) := Fin n × Bool × Bool

/-- b is the original sign. The last bit denotes an arbitrary conclusion
or its opposite, not an additional unoccupied physical register. -/
def test (x : Given n) : Given n := (x.1,x.2.1,x.2.2 ^^ x.2.1)

def act (A : Finset (Fin n)) (x : Given n) : Given n :=
  (x.1,delivered A x.1 x.2.1,x.2.2)

theorem untest (x : Given n) : test (test x) = x := by
  rcases x with ⟨i,b,c⟩
  cases b <;> cases c <;> rfl

theorem undo (A : Finset (Fin n)) (x : Given n) : act A (act A x) = x := by
  rcases x with ⟨i,b,c⟩
  by_cases h : i ∈ A <;> simp [act,delivered,h]

def later (A : Finset (Fin n)) (x : Given n) := act A (test (act A x))

def line (x : Given n) : Bool × Bool := (x.2.2,x.2.2 ^^ x.2.1)

theorem two_steps (A : Finset (Fin n)) (x : Given n) :
    later A (test x) = (x.1, x.2.1, if x.1 ∈ A then x.2.2 else !x.2.2) := by
  rcases x with ⟨i,b,c⟩
  by_cases h : i ∈ A <;> cases b <;> cases c <;> simp [later,act,test,delivered,h]

theorem one_step (A : Finset (Fin n)) (x : Given n) (miss : x.1 ∉ A) :
    line (test (act A x)) = Occurrence.step (line x) := by
  rcases x with ⟨i,b,c⟩
  change i ∉ A at miss
  cases b <;> cases c <;> simp [line,test,act,delivered,miss,Occurrence.step]

theorem same (A : Finset (Fin n)) (x : Given n) :
    test x = later A x ↔ x.1 ∈ A := by
  rcases x with ⟨i,b,c⟩
  by_cases h : i ∈ A <;> cases b <;> cases c <;> simp [later,act,test,delivered,h]

theorem inactive (A : Finset (Fin n)) (x : Given n) :
    test x = x ∧ later A x = x ↔ x.1 ∈ A ∧ x.2.1 = false := by
  rcases x with ⟨i,b,c⟩
  by_cases h : i ∈ A <;> cases b <;> cases c <;> simp [later,act,test,delivered,h]

def neutral (A : Finset (Fin n)) : Finset (Given n) :=
  Finset.univ.filter (fun x => test x = x ∧ later A x = x)

theorem counted (A : Finset (Fin n)) : (neutral A).card = 2 * A.card := by
  have e : neutral A = A ×ˢ (({false} : Finset Bool) ×ˢ (Finset.univ : Finset Bool)) := by
    ext x
    simp only [neutral,Finset.mem_filter,Finset.mem_univ,true_and,inactive,
      Finset.mem_product,Finset.mem_singleton,and_true]
  rw [e]
  simp [Nat.mul_comm]

def combined (A : Finset (Fin n)) : Finset (Given n) :=
  Finset.univ.filter (fun x => test x = later A x)

theorem both (A : Finset (Fin n)) : (combined A).card = 4 * A.card := by
  have e : combined A = A ×ˢ ((Finset.univ : Finset Bool) ×ˢ (Finset.univ : Finset Bool)) := by
    ext x
    simp [combined,same]
  rw [e]
  simp [Nat.mul_comm]

/-- The meaning of further uses can be tested without separating the
two ends. Any proof formed by composing their effects preserves a case
where neither has an effect. -/
inductive Uses (A : Finset (Fin n)) : (Given n → Given n) → Prop
  | nothing : Uses A id
  | before : Uses A test
  | after : Uses A (later A)
  | compose {f g : Given n → Given n} : Uses A f → Uses A g → Uses A (f ∘ g)

theorem Uses.unchanged {A : Finset (Fin n)} {f : Given n → Given n} (h : Uses A f)
    {x : Given n} (p : x ∈ neutral A) : f x = x := by
  have old := (Finset.mem_filter.mp p).2
  induction h with
  | nothing => rfl
  | before => exact old.1
  | after => exact old.2
  | compose _ _ i j => rw [Function.comp_apply,j,i]

/-- When both ends are changed, their separate names need not survive.
At each old case a different word in the old uses can be selected. -/
def expresses (A B : Finset (Fin n)) (p : Given n → Given n) (x : Given n) : Prop :=
  (∃ f, Uses A f ∧ p (f x) = test (p x)) ∧
  ∃ f, Uses A f ∧ p (f x) = later B (p x)

theorem old_use {A B : Finset (Fin n)} {p : Given n → Given n} {x : Given n}
    (old : x ∈ neutral A) (h : expresses A B p x) : p x ∈ neutral B := by
  obtain ⟨⟨f,hf,u⟩,g,hg,v⟩ := h
  rw [hf.unchanged old] at u
  rw [hg.unchanged old] at v
  exact Finset.mem_filter.mpr ⟨Finset.mem_univ _,u.symm,v.symm⟩

/-- Only independent cases where neither condition acts have to be
recoverable. The map is arbitrary elsewhere. -/
structure Across (A B : Finset (Fin n)) where
  map : Given n → Given n
  enough : Finset (Given n)
  old : enough ⊆ neutral A
  distinct : Set.InjOn map (enough : Set (Given n))
  used : ∀ x ∈ enough, expresses A B map x

def Across.cost {A B : Finset (Fin n)} (v : Across A B) :=
  (neutral A \ v.enough).card

theorem Across.loss {A B : Finset (Fin n)} (v : Across A B) :
    2 * A.card ≤ 2 * B.card + v.cost := by
  have use : v.enough.image v.map ⊆ neutral B := by
    intro e h
    obtain ⟨x,hx,rfl⟩ := Finset.mem_image.mp h
    exact old_use (v.old hx) (v.used x hx)
  have c := Finset.card_le_card use
  rw [Finset.card_image_of_injOn v.distinct,counted] at c
  have d := Finset.card_le_card v.old
  rw [counted] at d
  unfold cost
  rw [Finset.card_sdiff_of_subset v.old,counted]
  omega

def reusable (q : Reading) : Prop :=
  (∃ v : Across q.left q.right, v.cost ≤ 2 * q.last.card) ∧
   ∃ v : Across q.right q.left, v.cost ≤ 2 * q.last.card

theorem reuse_bound {q : Reading} (ok : reusable q) : q.bound := by
  obtain ⟨⟨v,h⟩,w,g⟩ := ok
  have d := v.loss
  have e := w.loss
  unfold Reading.bound
  omega

/-- Alternative implementations can change all other aspects
of the transfer. Only the reuse of this old condition is needed. -/
theorem readout (A : Finset (Fin n)) (u : Equiv.Perm (Given n))
    (use : ∀ x, u.symm (test (u x)) = later A x) :
    (Finset.univ.filter (fun x => u (test x) = test (u x))).card = 4 * A.card := by
  have e : Finset.univ.filter (fun x => u (test x) = test (u x)) = combined A := by
    ext x
    simp only [combined,Finset.mem_filter,Finset.mem_univ,true_and,u.apply_eq_iff_eq_symm_apply,
      use]
  rw [e,both]

theorem from_reuse (F : Family)
    (count : ∀ t, F.tests t Reading.bound → F.small t (fun n => (F.stage t n).pull))
    (forward : ∀ t x, F.tends t x →
      Tendsto (fun n => ‖(F.stage t n).source‖) atTop (𝓝 0) → F.solves x)
    (t : F.Tape) (x : F.Field) (tends : F.tends t x)
    (right : ∀ n, Function.RightInverse (F.stage t n).lift (F.stage t n).project)
    (old : F.tests t reusable) : F.solves x :=
  forward t x tends (F.source_of_counts count t right fun n c i sign =>
    reuse_bound (old n c i sign))

/-- A failed equation singles out a direction of comparison. In this
direction *every* proposed transport of conditional uses must lose
or change too many independent old cases. -/
theorem lost_cases (F : Family) (l : F.Limits)
    (t : F.Tape) (x : F.Field) (tends : F.tends t x)
    (right : ∀ n, Function.RightInverse (F.stage t n).lift (F.stage t n).project)
    (fails : ¬F.solves x) :
    ∃ n c i sign, let q := F.question t n c i sign
                  (∀ u : Across q.left q.right, 2*q.last.card < u.cost) ∨
                  (∀ u : Across q.right q.left, 2*q.last.card < u.cost) := by
  obtain ⟨n,c,i,sign,h,_⟩ := Orders.measured_obstruction F l t x tends right fails
  refine ⟨n,c,i,sign,?_⟩
  dsimp only
  by_contra! bad
  exact h (reuse_bound bad)

end Reuse

/-! ## A change on only the unaccepted branch of one old assertion -/
namespace Rejected

variable {R Y : Type*} [DivisionRing R]

def gap (v : R × R) := v.2 - v.1

/-- Compare a proof using g with the proof using g iff the accepted premise. -/
def signed (T : R × R → R × R) (g : R) :=
  gap (T (g,g)) - gap (T (g,-g))

def acts (a b c d : R) (v : R × R) : R × R :=
  (a*v.1 + b*v.2, c*v.1 + d*v.2)

theorem second_only (a b c d g : R) :
    signed (acts a b c d) g = (d-b)*(g+g) := by
  simp only [signed,gap,acts,mul_neg,mul_add,sub_mul]
  abel

/-- An arbitrary later rule need distinguish only one old opposition.
Each comparison uses a pair of opposite occurrences of the same name.
There is no additive background supplied by the observer. -/
theorem one_opposition (read : R → Y) (x : R) (old : read x ≠ read (-x))
    (d : R) (agree : ∀ g, read (d*g) = read (-(d*g))) : d = 0 := by
  by_contra h
  have k := agree (d⁻¹ * x)
  rw [mul_inv_cancel_left₀ h] at k
  exact old k

theorem one_reading (two : (2:R) ≠ 0) (read : R → Y) (x : R) (old : read x ≠ read (-x))
    (a b c d : R)
    (agree : ∀ g, read (signed (acts a b c d) g) = read (-(signed (acts a b c d) g))) :
    b = d := by
  have h : (d-b)*2 = 0 := by
    apply one_opposition read x old
    intro g
    rw [mul_assoc,two_mul,← second_only a b c d]
    exact agree g
  have k : d - b = 0 := (mul_eq_zero.mp h).resolve_right two
  exact (sub_eq_zero.mp k).symm

variable {F : Type*} [Field F] [LinearOrder F] [IsStrictOrderedRing F]

def realPart (u : Quaternion F) : Quaternion F := ⟨u.re,0,0,0⟩
def otherPart (u : Quaternion F) : Quaternion F := ⟨0,u.imI,u.imJ,u.imK⟩

theorem no_two : (2:Quaternion F) ≠ 0 := by
  intro h
  rw [← one_add_one_eq_two] at h
  have k := congrArg QuaternionAlgebra.re h
  rw [Quaternion.re_add,Quaternion.re_one,Quaternion.re_zero] at k
  norm_num at k

def vector (u : Quaternion F) := acts (realPart u) (otherPart u) (otherPart u) (-realPart u)

def turn (u : Quaternion F) := acts (otherPart u) (-realPart u) (-realPart u) (-otherPart u)

def origin (u : Quaternion F) := acts (realPart u) (otherPart u) (-otherPart u) (realPart u)

def scale (z : R) := acts z 0 0 z

def silent (read : R → Y) (op : R × R → R × R) : Prop :=
  ∀ g, read (signed op g) = read (-(signed op g))

theorem full (u : Quaternion F) (rd : Quaternion F → Y) (x : Quaternion F)
    (old : rd x ≠ rd (-x))
    (ok : silent rd (vector u) ∨ silent rd (turn u) ∨ silent rd (origin u)) : u = 0 := by
  rcases ok with h|h|h
  · have r := one_reading no_two rd x old _ _ _ _ h
    simp only [otherPart,realPart,Quaternion.ext_iff, Quaternion.re_neg,Quaternion.imI_neg,
      Quaternion.imJ_neg,Quaternion.imK_neg, neg_zero,zero_eq_neg] at r
    exact Quaternion.ext_iff.mpr r
  · have r := one_reading no_two rd x old _ _ _ _ h
    have s := neg_inj.mp r
    simp only [otherPart,realPart,Quaternion.ext_iff] at s
    exact Quaternion.ext_iff.mpr ⟨s.1,s.2.1.symm,s.2.2.1.symm,s.2.2.2.symm⟩
  · have r := one_reading no_two rd x old _ _ _ _ h
    simp only [otherPart,realPart,Quaternion.ext_iff] at r
    exact Quaternion.ext_iff.mpr ⟨r.1.symm,r.2⟩

theorem flow (s : Quaternion F) (rd : Quaternion F → Y) (x : Quaternion F)
    (old : rd x ≠ rd (-x)) (ok : silent rd (scale s)) : s = 0 :=
  (one_reading no_two rd x old s 0 0 s ok).symm

theorem silent_of_one (two : (2:R) ≠ 0) (a b c d g : R) (ng : g ≠ 0)
    (one : signed (acts a b c d) g = 0) (read : R → Y) :
    silent read (acts a b c d) := by
  rw [second_only, ← two_mul] at one
  have e := (mul_eq_zero.mp one).resolve_right (mul_ne_zero two ng)
  intro y
  rw [second_only, e, zero_mul, neg_zero]

theorem opposite :
    (1 : Quaternion F) ≠ -1 := by
  intro h
  exact no_two (show (2 : Quaternion F) = 0 by
    rw [← one_add_one_eq_two,add_eq_zero_iff_eq_neg]
    exact h)

theorem one_name (u g : Quaternion F) (ng : g ≠ 0)
    (test : signed (vector u) g = 0 ∨ signed (turn u) g = 0 ∨ signed (origin u) g = 0) :
    u = 0 := by
  apply full u id 1 opposite
  rcases test with w|w|w
  · exact .inl (silent_of_one no_two _ _ _ _ g ng w id)
  · exact .inr (.inl (silent_of_one no_two _ _ _ _ g ng w id))
  · exact .inr (.inr (silent_of_one no_two _ _ _ _ g ng w id))

theorem one_scale (s g : Quaternion F) (ng : g ≠ 0) (eq : signed (scale s) g = 0) : s = 0 :=
  flow s id 1 opposite (silent_of_one no_two s 0 0 s g ng eq id)

/-- Put the two placements in opposition before using the old
operation of closing the rejected branch. The answer is then a
constant pair, whether or not the input was a constant pair. -/
def oppositeOrder (y : R × R) := (y.2,y.1)
def closeZero (y : R × R) := (y.1,-y.2)
def returned (y : R × R) := closeZero (oppositeOrder y - y)

theorem closed_pair (y : R × R) : returned y = (gap y,gap y) := by
  simp [returned,closeZero,oppositeOrder,gap]

theorem written (T : R × R → R × R) (g : R) :
    returned (T (g,g) - T (g,-g)) = (signed T g,signed T g) := by
  rw [closed_pair]
  have q : gap (T (g,g) - T (g,-g)) = signed T g := by
    simp only [signed,gap,Prod.fst_sub,Prod.snd_sub]
    abel
  rw [q]

theorem full_output (two : (2:R) ≠ 0) (read : R × R → Y) (x : R)
    (old : read (x,x) ≠ read (-x,-x)) (a b c d : R)
    (agree : ∀ g, let T := acts a b c d
      read (returned (T (g,g) - T (g,-g))) = read (returned (T (g,-g) - T (g,g)))) :
    b = d := by
  apply one_reading two (fun x => read (x,x)) x old a b c d
  intro g
  let T := acts a b c d
  have h := agree g
  change read (returned (T (g,g) - T (g,-g))) =
    read (returned (T (g,-g) - T (g,g))) at h
  rw [written, ← neg_sub (T (g,g)) (T (g,-g)),closed_pair] at h
  have k : gap (-(T (g,g)-T (g,-g))) = -signed T g := by
    simp only [gap,signed,Prod.fst_neg,Prod.snd_neg,Prod.fst_sub,Prod.snd_sub]
    abel
  rw [k] at h
  exact h

end Rejected

/-! ## Following only the accepted occurrence through a word -/
namespace Accepted

section Word
variable {A : Type*} [AddCommGroup A]

def read (m : Bool) (x : A × A) := if m then x.2 else x.1
def atRow (m : Bool) (a : A) : A × A := if m then (0,a) else (a,0)
def collect (x : A × A) := x.1 + x.2

/-- Each letter carries a single occurrence to a unique row. No
bijectivity, linearity or common storage across letters is assumed. -/
structure Step (A : Type*) [AddCommGroup A] where
  act : A × A → A × A
  shift : Bool → Bool
  keep : ∀ m x, act (atRow m (read m x)) = atRow (shift m) (read (shift m) (act x))

def plain (f g : A → A) (hf : f 0 = 0) (hg : g 0 = 0) : Step A where
  act x := (f x.1,g x.2)
  shift m := m
  keep := by intro m x; cases m <;> simp [read,atRow,hf,hg]

def swap (f g : A → A) (hf : f 0 = 0) (hg : g 0 = 0) : Step A where
  act x := (f x.2,g x.1)
  shift m := !m
  keep := by intro m x; cases m <;> simp [read,atRow,hf,hg]

def Step.thenDo (f g : Step A) : Step A where
  act x := g.act (f.act x)
  shift m := g.shift (f.shift m)
  keep := by intro m x; rw [f.keep, g.keep]

/-- A second proposed row cannot account for a nonzero old occurrence. -/
theorem forced (w : Step A) (x : A × A) (m b : Bool)
    (occurs : read (w.shift m) (w.act x) ≠ 0)
    (other : w.act (atRow m (read m x)) = atRow b (read b (w.act x))) :
    b = w.shift m := by
  rw [w.keep] at other
  cases h : w.shift m <;> cases b <;> simp_all [read,atRow]

theorem one_word (w : Step A) (x : A × A) (m : Bool) :
    collect (w.act (atRow m (read m x))) = read (w.shift m) (w.act x) := by
  rw [w.keep]
  cases w.shift m <;> simp [atRow,collect]

theorem all_words {ι : Type*} (s : Finset ι) (w : ι → Step A)
    (x : A × A) (m : Bool) :
    collect (∑ i ∈ s, (w i).act (atRow m (read m x))) =
      ∑ i ∈ s, read ((w i).shift m) ((w i).act x) := by
  simp_rw [← one_word]
  simp only [collect,Prod.fst_sum,Prod.snd_sum,Finset.sum_add_distrib]

theorem hidden {ι : Type*} (s : Finset ι) (w : ι → Step A)
    (x y : A × A) (m : Bool) (h : read m x = read m y) :
    (∑ i ∈ s, read ((w i).shift m) ((w i).act x)) =
      ∑ i ∈ s, read ((w i).shift m) ((w i).act y) := by
  rw [← all_words,← all_words,h]

end Word

section Oppositions
variable {A : Type*} [AddCommGroup A]

def opposite (x : A × A) : A × A := (x.2,-x.1)
def use (T : A × A → A × A) (g : A) := collect (T (g,0))

/-- A word with an odd number of gamma letters. -/
theorem odd (T : A × A → A × A) (h : ∀ x, T (opposite x) = -opposite (T x))
    (minus : ∀ x, T (-x) = -T x) (g : A) :
    (T (0,g)).2 - (T (0,g)).1 = -use T g := by
  have e := h (g,0)
  rw [show opposite (g,0) = -(0,g) by simp [opposite],minus,neg_inj] at e
  rw [e]
  simp [opposite,use,collect]
  abel

/-- An even word includes the case of no movement at all. -/
theorem even (T : A × A → A × A) (h : ∀ x, T (opposite x) = opposite (T x))
    (minus : ∀ x, T (-x) = -T x) (g : A) :
    (T (0,g)).2 - (T (0,g)).1 = use T g := by
  have e := h (g,0)
  rw [show opposite (g,0) = -(0,g) by simp [opposite],minus,neg_eq_iff_eq_neg] at e
  rw [e]
  simp [opposite,use,collect]

end Oppositions

/-! The two measures can share all three changes of sign. -/
section Chain
variable {A : Type*} [AddCommGroup A]

/-- In dimension n+1 the n comparisons suffice. The j-th comparison uses place
j of the first record and j+1 of the second. No measurement ever employs
just one of the two records. Only the entries through n are relevant. -/
theorem chain (n : ℕ) (a b : ℕ → ℕ → A)
    (sk : ∀ i j, i ≤ n → j ≤ n → a i j = -a j i)
    (tk : ∀ i j, i ≤ n → j ≤ n → b i j = -b j i)
    (noDouble : ∀ x : A, x = -x → x = 0)
    (joint : ∀ i j, i ≤ n → j < n → a i j + b i (j+1) = 0) :
    ∀ i j, i ≤ n → j ≤ n → a i j = 0 ∧ b i j = 0 := by
  have slide : ∀ i j, i < n → j < n → b i (j+1) = b (i+1) j := by
    intro i j hi hj
    have s := eq_neg_of_add_eq_zero_left (joint i j hi.le hj)
    have t := eq_neg_of_add_eq_zero_left (joint j i hj.le hi)
    rw [sk i j hi.le hj.le,t,tk j (i+1) hj.le hi,neg_neg] at s
    exact (neg_inj.mp s).symm
  have through : ∀ d i j, i+d ≤ n → j+d ≤ n → b i (j+d) = b (i+d) j := by
    intro d
    induction d with
    | zero => simp
    | succ d ih =>
      intro i j hi hj
      rw [← Nat.add_assoc j,slide i (j+d) (by omega) (by omega),
        ih (i+1) j (by omega) (by omega),show i+1+d=i+(d+1) by omega]
  have half : ∀ i j, i ≤ j → j ≤ n → b i j = 0 := by
    intro i j hij hj
    apply noDouble
    have t := through (j-i) i i (by omega) (by omega)
    rw [show i+(j-i) = j by omega] at t
    exact t.trans (tk j i hj (by omega))
  have vanish : ∀ i j, i ≤ n → j ≤ n → b i j = 0 := by
    intro i j hi hj
    rcases le_total i j with l|l
    · exact half i j l hj
    · rw [tk i j hi hj,half j i l hi,neg_zero]
  have inner : ∀ i j, i ≤ n → j < n → a i j = 0 := by
    intro i j hi hj
    have t := joint i j hi hj
    rwa [vanish i (j+1) hi hj,add_zero] at t
  intro i j hi hj
  refine ⟨?_,vanish i j hi hj⟩
  rcases hi.eq_or_lt with e|lt
  · rcases hj.eq_or_lt with f|l
    · subst i j
      exact noDouble _ (sk _ _ le_rfl le_rfl)
    · exact inner i j hi l
  · rw [sk i j hi hj,inner j i hj lt,neg_zero]

end Chain

section Old
open Rejected
variable {F : Type*} [Field F] [LinearOrder F] [IsStrictOrderedRing F]

theorem at_one (u g : Quaternion F) (ng : g ≠ 0)
    (zero : use (vector u) g = 0 ∨ use (turn u) g = 0 ∨ use (origin u) g = 0) :
    u = 0 := by
  apply one_name u g ng
  rcases zero with z|z|z
  · left
    have h : signed (vector u) g = -(use (vector u) g + use (vector u) g) := by
      simp only [signed,gap,use,collect,vector,acts,neg_mul,mul_neg,mul_zero]
      abel
    rw [h,z,add_zero,neg_zero]
  · right; left
    have h : signed (turn u) g = -(use (turn u) g + use (turn u) g) := by
      simp only [signed,gap,use,collect,turn,acts,neg_mul,mul_neg,mul_zero]
      abel
    rw [h,z,add_zero,neg_zero]
  · right; right
    have h : signed (origin u) g = use (origin u) g + use (origin u) g := by
      simp only [signed,gap,use,collect,origin,acts,neg_mul,mul_neg,mul_zero]
      abel
    rw [h,z,add_zero]

theorem at_scale (u g : Quaternion F) (ng : g ≠ 0)
    (zero : use (scale u) g = 0) : u = 0 := by
  simpa [use,collect,scale,acts,ng] using zero

/-- A product of two letters on the accepted name. -/
theorem mixed (v u g : Quaternion F) :
    use (vector v ∘ vector u) g = (realPart v * (realPart u - otherPart u)
        + otherPart v * (realPart u + otherPart u))*g := by
  simp only [use,collect,Function.comp_apply,vector,acts,neg_mul,mul_zero,
    add_zero, mul_sub,mul_add,add_mul,sub_mul,mul_assoc]
  abel

theorem single_turn (u g : Quaternion F) :
    use (turn u) g = (otherPart u - realPart u)*g := by
  simp [use,collect,turn,acts,add_mul,sub_eq_add_neg]

theorem old_sum (u : Quaternion F) : realPart u + otherPart u = u := by
  simp [Rejected.realPart,otherPart,Quaternion.ext_iff]

theorem same_line (v u g : Quaternion F) (ng : g ≠ 0) (nu : u ≠ 0)
    (z : use (vector v ∘ vector u) g = 0) :
    v = v.re • (1 - (realPart u - otherPart u)*u⁻¹) := by
  rw [mixed,old_sum u,mul_eq_zero] at z
  have r := eq_neg_of_add_eq_zero_right (z.resolve_right ng)
  have e : (v.re : Quaternion F) = realPart v := by
    simp [Rejected.realPart,Quaternion.ext_iff]
  have h : otherPart v = -(realPart v * (realPart u - otherPart u))*u⁻¹ := by
    rw [← r,mul_inv_cancel_right₀ nu]
  conv_lhs => rw [← old_sum v, h]
  rw [← e,← Quaternion.coe_mul_eq_smul,neg_mul,mul_assoc]
  conv_rhs => rw [mul_sub,mul_one,sub_eq_add_neg]

theorem from_two (v w u g : Quaternion F) (ng : g ≠ 0) (nv : v ≠ 0)
    (sep : ∀ c : F, w ≠ c • v)
    (z : use (vector v ∘ vector u) g = 0)
    (t : use (vector w ∘ vector u) g = 0) : u = 0 := by
  by_contra nu
  have h := same_line v u g ng nu z
  have k := same_line w u g ng nu t
  have r : v.re ≠ 0 := by
    intro q
    rw [q,zero_smul] at h
    exact nv h
  apply sep (w.re / v.re)
  conv_lhs => rw [k]
  conv_rhs => arg 2; rw [h]
  rw [smul_smul,div_mul_cancel₀ _ r]


theorem turn_opposed (u g : Quaternion F) :
    use (turn (-u)) g = -use (turn u) g := by
  rw [single_turn,single_turn,← neg_mul]
  apply congrArg (fun x => x*g)
  simp [Quaternion.ext_iff,otherPart,Rejected.realPart,sub_eq_add_neg]

theorem three (a b : ℕ → ℕ → Quaternion F)
    (sk : ∀ i j, i ≤ 3 → j ≤ 3 → a i j = -a j i)
    (tk : ∀ i j, i ≤ 3 → j ≤ 3 → b i j = -b j i)
    (g : Quaternion F) (ng : g ≠ 0)
    (s : ∀ i j, i ≤ 3 → j < 3 →
      use (turn (a i j)) g + use (turn (b i (j+1))) g = 0) :
    ∀ i j, i ≤ 3 → j ≤ 3 → a i j = 0 ∧ b i j = 0 := by
  have skew (c : ℕ → ℕ → Quaternion F)
      (h : ∀ i j, i ≤ 3 → j ≤ 3 → c i j = -c j i)
      (i j : ℕ) (hi : i ≤ 3) (hj : j ≤ 3) :
      use (turn (c i j)) g = -use (turn (c j i)) g := by
    rw [h i j hi hj, turn_opposed]
  have nd (x : Quaternion F) (k : x = -x) : x = 0 := by
    have z : 2*x = 0 := by rw [two_mul,add_eq_zero_iff_eq_neg]; exact k
    exact (mul_eq_zero.mp z).resolve_left no_two
  have both := chain 3 (fun i j => use (turn (a i j)) g)
    (fun i j => use (turn (b i j)) g) (skew a sk) (skew b tk) nd s
  intro i j hi hj
  obtain ⟨x,y⟩ := both i j hi hj
  exact ⟨at_one _ g ng (.inr (.inl x)),at_one _ g ng (.inr (.inl y))⟩

end Old
end Accepted

/-! ## Applying the same old operation before or after a comparison -/
namespace Placement

open Rejected hiding opposite
open Accepted

variable {F : Type*} [Field F] [LinearOrder F] [IsStrictOrderedRing F]
variable {D : Type*} [DivisionRing D]

def agrees (T : D × D → D × D) (g : D) :=
  use (T ∘ opposite) g = use (opposite ∘ T) g

theorem old_action (d g : D) : agrees (acts d 0 0 d) g := by
  simp [agrees,use,acts,opposite,collect]

theorem issued (u g : Quaternion F) :
    use (vector u ∘ opposite) g = (Rejected.realPart u - otherPart u)*g ∧
    use (opposite ∘ vector u) g = -((Rejected.realPart u - otherPart u)*g) := by
  simp [use,collect,opposite,vector,acts,sub_eq_add_neg,add_mul]
  abel

theorem at_end (u g : Quaternion F) (ng : g ≠ 0)
    (ok : agrees (vector u) g) : u = 0 := by
  have e := issued u g
  unfold agrees at ok
  rw [e.1,e.2] at ok
  have t : (2 : Quaternion F) * ((Rejected.realPart u - otherPart u)*g) = 0 := by
    rw [two_mul,add_eq_zero_iff_eq_neg]; exact ok
  have w := (mul_eq_zero.mp t).resolve_left no_two
  apply at_one u g ng
  right; left
  rw [single_turn, ← neg_sub, neg_mul, w,neg_zero]

theorem turn_before (u g : Quaternion F) :
    use (turn u ∘ opposite) g = u*g ∧ use (opposite ∘ turn u) g = -(u*g) := by
  have h := congrArg (fun z => z*g) (Accepted.old_sum u)
  change (Rejected.realPart u + otherPart u)*g = u*g at h
  simp only [← h, add_mul,use,collect,opposite,turn,acts,Function.comp_apply,
    mul_zero,neg_mul,mul_neg,neg_neg,zero_add,add_zero]
  exact ⟨trivial, by abel⟩

/-- At one independent direction and one prior name, seeing the
same result for the two placements is enough. -/
theorem two_turns (u v g : Quaternion F) (ng : g ≠ 0)
    (s : agrees (fun h => turn u h + turn v h) g) : u + v = 0 := by
  have b := turn_before u g
  have c := turn_before v g
  have r : use (turn u ∘ opposite) g + use (turn v ∘ opposite) g =
      use (opposite ∘ turn u) g + use (opposite ∘ turn v) g := by
    simp only [agrees,use,collect,opposite,Function.comp_apply,Prod.fst_add,Prod.snd_add] at s ⊢
    rw [add_add_add_comm,s]
    abel
  rw [b.1,c.1,b.2,c.2,← neg_add,← add_mul] at r
  have k : (2:Quaternion F)*((u+v)*g) = 0 := by
    rw [two_mul,add_eq_zero_iff_eq_neg]; exact r
  exact (mul_eq_zero.mp ((mul_eq_zero.mp k).resolve_left no_two)).resolve_right ng

theorem angles (a b : ℕ → ℕ → Quaternion F)
    (sk : ∀ i j, i ≤ 3 → j ≤ 3 → a i j = -a j i)
    (tk : ∀ i j, i ≤ 3 → j ≤ 3 → b i j = -b j i)
    (g : Quaternion F) (ng : g ≠ 0)
    (s : ∀ i j, i ≤ 3 → j < 3 →
      agrees (fun h => turn (a i j) h + turn (b i (j+1)) h) g) :
    ∀ i j, i ≤ 3 → j ≤ 3 → a i j = 0 ∧ b i j = 0 := by
  refine chain 3 a b sk tk ?_ (fun i j hi hj => two_turns _ _ g ng (s i j hi hj))
  intro x k
  have z : 2*x = 0 := by rw [two_mul,add_eq_zero_iff_eq_neg]; exact k
  exact (mul_eq_zero.mp z).resolve_left no_two

/-- Unknown naming of the two ends of an earlier opposition is allowed
separately in the two comparisons. -/
def sameSignClass (x y : D) := x = y ∨ x = -y

theorem two_labels (i j k u v g : D) (ng : g ≠ 0)
    (distinct : i ≠ k) (opposed : i ≠ -k)
    (ij : -i*j = -k) (jk : -j*k = -i)
    (ii : -i*i = 1) (jj : -j*j = 1)
    (s : sameSignClass (i*u*g) (j*v*g)) (t : sameSignClass (j*u*g) (k*v*g)) :
    u = 0 ∧ v = 0 := by
  have reduce (a b c : D) (aa : -a*a = 1) (ab : -a*b = -c)
      (h : sameSignClass (a*u*g) (b*v*g)) : sameSignClass u (c*v) := by
    unfold sameSignClass at h
    rcases h with h|h
    · have r := congrArg (fun z => -a*z) (mul_right_cancel₀ ng h)
      simp only [← mul_assoc,aa,ab,one_mul,neg_mul] at r
      exact Or.inr r
    · rw [← neg_mul] at h
      have r := congrArg (fun z => -a*z) (mul_right_cancel₀ ng h)
      simp only [mul_neg,← mul_assoc,aa,ab,one_mul,neg_mul,neg_neg] at r
      exact Or.inl r
  have left := reduce i j k ii ij s
  have right := reduce j k i jj jk t
  by_cases nv : v = 0
  · simpa [sameSignClass,nv] using left
  exfalso
  unfold sameSignClass at left right
  rw [← neg_mul] at left right
  rcases left with h|h <;> rcases right with r|r <;>
    have e := mul_right_cancel₀ nv (r.symm.trans h)
  · exact distinct e
  · exact opposed (neg_eq_iff_eq_neg.mp e)
  · exact opposed e
  · exact distinct (neg_inj.mp e)

theorem imaginary (q u g : Quaternion F) (r : q.re = 0) :
    use (vector q ∘ vector u) g = q*u*g := by
  have z : Rejected.realPart q = 0 := by unfold Rejected.realPart; rw [r]; rfl
  have k := old_sum q
  rw [z,zero_add] at k
  rw [mixed,old_sum,z,k,zero_mul,zero_add]

theorem same_return (d e g : Quaternion F) (ng : g ≠ 0)
    (s : sameSignClass (use (scale d) g) (use (scale e) g)) :
    sameSignClass d e := by
  simp only [use,scale,acts,collect,zero_mul,mul_zero,add_zero] at s
  rcases s with a|a
  · left; exact mul_right_cancel₀ ng a
  · rw [← neg_mul] at a
    right; exact mul_right_cancel₀ ng a

omit [LinearOrder F] [IsStrictOrderedRing F] in
/-- Pointwise sector of the contracted identity, with no fixed choice
of relative sign on different patches. -/
theorem cancel_current {V : Type*} [AddCommGroup V] [Module F V] (d e : F) (a b : V)
    (s : d = e ∨ d = -e) (nd : d ≠ 0)
    (balance : d • a + e • b = 0) :
    (d = e ∧ a + b = 0) ∨ (d = -e ∧ a - b = 0) := by
  rcases s with h|h
  · left
    refine ⟨h,?_⟩
    rw [← h,← smul_add] at balance
    exact (smul_eq_zero.mp balance).resolve_left nd
  · right
    refine ⟨h,?_⟩
    rw [show e = -d by rw [h,neg_neg],neg_smul,← sub_eq_add_neg,
      ← smul_sub] at balance
    exact (smul_eq_zero.mp balance).resolve_left nd

/-- Locality of the two divergences on equal and opposite currents is
enough. In particular the relative naming may vary across zeroes. -/
theorem currents {X V : Type*} [TopologicalSpace X] [AddCommGroup V] [Module ℝ V]
    (a b : X → V) (d e : X → ℝ) (hd : Continuous d) (he : Continuous e)
    (localEq : ∀ x, (∀ᶠ y in 𝓝 x, a y = b y) → d x = e x)
    (localNeg : ∀ x, (∀ᶠ y in 𝓝 x, a y = -b y) → d x = -e x)
    (s : ∀ x, d x = e x ∨ d x = -e x)
    (balance : ∀ x, d x • a x + e x • b x = 0) (x : X) :
    d x = 0 ∧ e x = 0 := by
  have sumzero : d x + e x = 0 := by
    by_contra h
    have t : ∀ᶠ y in 𝓝 x, d y + e y ≠ 0 :=
      (hd.add he).continuousAt.eventually_ne h
    apply h
    rw [add_eq_zero_iff_eq_neg]
    apply localNeg x
    filter_upwards [t] with y hy
    have pos : d y = e y := (s y).resolve_right (by simpa [add_eq_zero_iff_eq_neg] using hy)
    have nd : d y ≠ 0 := by intro w; apply hy; rw [←pos,w,add_zero]
    rcases cancel_current _ _ _ _ (s y) nd (balance y) with a|b
    · exact add_eq_zero_iff_eq_neg.mp a.2
    · exact (hy (add_eq_zero_iff_eq_neg.mpr b.1)).elim
  have diffzero : d x - e x = 0 := by
    by_contra h
    have t : ∀ᶠ y in 𝓝 x, d y - e y ≠ 0 :=
      (hd.sub he).continuousAt.eventually_ne h
    apply h
    rw [sub_eq_zero]
    apply localEq x
    filter_upwards [t] with y hy
    have neg : d y = -e y := (s y).resolve_left (by simpa [sub_eq_zero] using hy)
    have nd : d y ≠ 0 := by intro w; apply hy; rw [show e y = -d y by rw [neg,neg_neg],w]; simp
    rcases cancel_current _ _ _ _ (s y) nd (balance y) with a|b
    · exact (hy (sub_eq_zero.mpr a.1)).elim
    · exact sub_eq_zero.mp b.2
  constructor <;> linarith
end Placement

/-! ## Which old distinction is used in a comparison of two orders? -/
namespace PairReturn

variable {X Y I : Type*} [Fintype X] [Fintype Y]
variable {K : Type*} [CommRing K]

/-- A list of the visible answers to one old pair, first issued by b,
    with arbitrary other records in Y and later read by p. -/
def seen (p : Matrix X Y K) (b : Matrix Y X K) (u : Matrix Y Y K) : Matrix X X K :=
  p * u * b

/-- Additional answers needed when the earlier issue is replaced by
    the one chosen for that same visible answer. -/
def retained (p : Matrix X Y K) (b : Matrix Y X K) (u : Matrix Y Y K) : Matrix X Y K :=
  p * u - seen p b u * p

def old (p : Matrix X Y K) (b : Matrix Y X K) (u v : Matrix Y Y K) :=
  seen p b u * seen p b v - seen p b v * seen p b u

def more (p : Matrix X Y K) (b : Matrix Y X K) (u v : Matrix Y Y K) :=
  (retained p b u * v - retained p b v * u) * b

theorem two (p : Matrix X Y K) (b : Matrix Y X K) (u v : Matrix Y Y K) :
    seen p b (u*v - v*u) = old p b u v + more p b u v := by
  simp only [old, more, retained, seen, Matrix.mul_sub, Matrix.sub_mul, Matrix.mul_assoc]
  abel

theorem issued_again (p : Matrix X Y K) (b : Matrix Y X K) (u : Matrix Y Y K) :
    retained p b u = 0 ↔ p * u = p * u * (b * p) := by
  rw [retained, sub_eq_zero, seen, ← Matrix.mul_assoc]

theorem same_answer [DecidableEq X] (p : Matrix X Y K) (b : Matrix Y X K)
    (back : p*b = 1) (u : Matrix Y Y K) (needs : retained p b u ≠ 0) :
    ∃ y : Y, (∀ x, p x y = (p * (b * p)) x y) ∧
      ∃ x, (p*u) x y ≠ (p*u*(b*p)) x y := by
  have neq := mt (issued_again p b u).mpr needs
  have eq : p * (b*p) = p := by rw [← Matrix.mul_assoc,back,Matrix.one_mul]
  by_contra h
  apply neq
  ext x y
  by_contra n
  exact h ⟨y,by simp [eq],x,n⟩

theorem earlier_zero (p : Matrix X Y K) (b : Matrix Y X K) (u v : Matrix Y Y K) :
    (old p b u v).trace = 0 := by
  simp only [old, Matrix.trace_sub, Matrix.trace_mul_comm (seen p b u), sub_self]

def series (p : Matrix X Y K) (b : Matrix Y X K) (s : Finset I)
    (u v : I → Matrix Y Y K) :=
  ∑ i ∈ s, seen p b (u i * v i - v i * u i)

theorem trace_kept (p : Matrix X Y K) (b : Matrix Y X K) (s : Finset I)
    (u v : I → Matrix Y Y K) :
    (series p b s u v).trace = (∑ i ∈ s, more p b (u i) (v i)).trace := by
  simp only [series, two, Matrix.trace_sum, Matrix.trace_add, earlier_zero, zero_add]

theorem only_old (p : Matrix X Y K) (b : Matrix Y X K) (s : Finset I)
    (u v : I → Matrix Y Y K) (j : Matrix X X K)
    (answers : ∀ i ∈ s, retained p b (u i) = 0 ∧ retained p b (v i) = 0)
    (pass : ∀ i ∈ s, Commute (seen p b (u i)) j ∧ Commute (seen p b (v i)) j) :
    (series p b s u v).trace = 0 ∧ Commute (series p b s u v) j := by
  have h : series p b s u v = ∑ i ∈ s, old p b (u i) (v i) := by
    unfold series
    refine Finset.sum_congr rfl fun i hi => ?_
    obtain ⟨a,b'⟩ := answers i hi
    simp [two,more,a,b']
  rw [h]
  constructor
  · simp [Matrix.trace_sum,earlier_zero]
  · apply Commute.sum_left
    intro i hi
    obtain ⟨c,d⟩ := pass i hi
    exact (c.mul_left d).sub_left (d.mul_left c)

/-- If old answers suffice, one of two failures is witnessed in the old
    actions themselves or in information they did not return. -/
theorem objection (p : Matrix X Y K) (b : Matrix Y X K) (s : Finset I)
    (u v : I → Matrix Y Y K) (j : Matrix X X K)
    (fails : (series p b s u v).trace ≠ 0 ∨ ¬Commute (series p b s u v) j) :
    ∃ i ∈ s, ∃ w, (w = u i ∨ w = v i) ∧
      (retained p b w ≠ 0 ∨ ¬Commute (seen p b w) j) := by
  by_contra h
  have each (i : I) (hi : i ∈ s) (w) (hw : w = u i ∨ w = v i) :
      retained p b w = 0 ∧ Commute (seen p b w) j := by
    constructor
    · by_contra e; exact h ⟨i,hi,w,hw,.inl e⟩
    · by_contra e; exact h ⟨i,hi,w,hw,.inr e⟩
  obtain ⟨a,c⟩ := only_old p b s u v j
    (fun i hi => ⟨(each i hi _ (.inl rfl)).1,(each i hi _ (.inr rfl)).1⟩)
    (fun i hi => ⟨(each i hi _ (.inl rfl)).2,(each i hi _ (.inr rfl)).2⟩)
  exact fails.elim (fun n => n a) (fun n => n c)

/-- A calculation on all the internal labels has zero trace even if the
    compression to visible names has a nonzero trace. -/
theorem other_labels [DecidableEq Y] (p : Matrix X Y K) (b : Matrix Y X K)
    (u v : Matrix Y Y K) :
    (seen p b (u*v-v*u)).trace +
      (((1 : Matrix Y Y K) - b*p)*(u*v-v*u)).trace = 0 := by
  rw [seen,Matrix.trace_mul_comm,← Matrix.mul_assoc,Matrix.sub_mul,
      Matrix.one_mul, Matrix.trace_sub, add_sub_cancel, Matrix.trace_sub, Matrix.trace_mul_comm u v]
  simp

/-- Two old orders sharing a rectangular intermediate label. The
    reverse passage need not be a second application on visible pairs. -/
theorem distinct_slots (p : Matrix X Y K) (b : Matrix Y X K)
    (u v : Matrix Y Y K) :
    (seen p b (u*v-v*u)).trace = (((v*(b*p)-(b*p)*v)*u)).trace := by
  rw [seen, Matrix.mul_sub, Matrix.sub_mul, Matrix.trace_sub, Matrix.sub_mul,
      Matrix.trace_sub, Matrix.trace_mul_comm (p * (u*v)),
      Matrix.trace_mul_comm (p * (v*u)), ← Matrix.mul_assoc, ← Matrix.mul_assoc,
      ← Matrix.mul_assoc, ← Matrix.mul_assoc, Matrix.trace_mul_cycle (b*p) u v]

end PairReturn

/-! ## Reissue only a previous conclusion at the turn of a proof. -/
namespace Reissue

variable {X Y : Type*} [Fintype X] [Fintype Y] [DecidableEq X] [DecidableEq Y]
variable {K : Type*} [CommRing K]

/-- The old record is read by p. The same old answer can be supplied
    by b. The two passes u,v otherwise retain all of Y. -/
def readAgain (p : Matrix X Y K) (b : Matrix Y X K) (u v : Matrix Y Y K) :=
  p * v * b * p * u * b

theorem other (p : Matrix X Y K) (b : Matrix Y X K) (back : p * b = 1) :
    (1-b*p)*(1-b*p) = 1-b*p := by
  rw [Matrix.sub_mul,Matrix.one_mul, Matrix.mul_sub,Matrix.mul_one,
    Matrix.mul_assoc b p,← Matrix.mul_assoc p b,back,Matrix.one_mul,sub_self,sub_zero]

theorem lost (p : Matrix X Y K) (b : Matrix Y X K) (u v : Matrix Y Y K)
    (back : p*b = 1) (whole : v*u = 1) :
    readAgain p b u v - 1 = -(p*v*(1-b*p))*((1-b*p)*u*b) := by
  rw [Matrix.neg_mul,← Matrix.mul_assoc,← Matrix.mul_assoc,Matrix.mul_assoc (p*v),
    other p b back,Matrix.mul_sub,Matrix.mul_one,Matrix.sub_mul, Matrix.sub_mul,
    Matrix.mul_assoc p v u,whole,Matrix.mul_one,back,neg_sub,← Matrix.mul_assoc]
  rfl

theorem first_changes (p : Matrix X Y K) (b : Matrix Y X K) (u v : Matrix Y Y K)
    (back : p*b = 1) (whole : v*u = 1)
    (c : Matrix Y X K) (d : Matrix X Y K) (h : K)
    (outward : (1-b*p)*u*b = h • c) (inward : -(p*v*(1-b*p)) = h • d) :
    readAgain p b u v - 1 = (h^2) • (d*c) := by
  rw [lost p b u v back whole,outward,inward,Matrix.smul_mul,Matrix.mul_smul,
     smul_smul,sq]

theorem by_name (p : Matrix X Y K) (b : Matrix Y X K) (u v : Matrix Y Y K)
    (back : p*b = 1) (whole : v*u = 1)
    (c : Matrix Y X K) (d : Matrix X Y K) (h : K)
    (outward : (1-b*p)*u*b = h • c) (inward : -(p*v*(1-b*p)) = h • d) :
    (readAgain p b u v).trace - (1 : Matrix X X K).trace = h^2 * (d*c).trace := by
  rw [← Matrix.trace_sub, first_changes p b u v back whole c d h outward inward,
      Matrix.trace_smul, smul_eq_mul]

theorem earlier_only (p : Matrix X Y K) (b : Matrix Y X K) (u v : Matrix Y Y K)
    (back : p*b = 1) (whole : v*u = 1)
    (only : ∀ i j, (p*v) i j = (p*v*(b*p)) i j) : readAgain p b u v = 1 := by
  apply sub_eq_zero.mp
  have t : p*v = p*v*(b*p) := Matrix.ext only
  rw [lost p b u v back whole, Matrix.mul_sub, Matrix.mul_one,← t,sub_self,
      neg_zero, Matrix.zero_mul]

theorem must_read (p : Matrix X Y K) (b : Matrix Y X K) (u v : Matrix Y Y K)
    (back : p*b = 1) (whole : v*u = 1)
    (different : (readAgain p b u v).trace ≠ (1 : Matrix X X K).trace) :
    ∃ j : Y, (∀ i, p i j = (p * (b * p)) i j) ∧
      ∃ i, (p*v) i j ≠ (p*v*(b*p)) i j := by
  apply PairReturn.same_answer p b back v
  intro t
  have a := (PairReturn.issued_again p b v).mp t
  exact different (congrArg Matrix.trace (earlier_only p b u v back whole
    (fun i j => congrArg (fun m => m i j) a)))

/-- Only a comparison at an earlier tolerance is needed. If an order
    difference survives, the old bounds eventually fail on that record. -/
theorem bound_forces (h t d eps : ℕ → ℝ) (a : ℝ)
    (pos : ∀ᶠ n in atTop, h n ≠ 0)
    (steps : ∀ᶠ n in atTop, t n = (h n)^2 * d n)
    (small : Tendsto eps atTop (𝓝 0))
    (kept : ∀ᶠ n in atTop, |t n| ≤ (h n)^2 * eps n)
    (old : Tendsto d atTop (𝓝 a)) : a = 0 := by
  have force : ∀ᶠ n in atTop, |d n| ≤ eps n := by
    filter_upwards [pos,steps,kept] with n hp hs hk
    rw [hs,abs_mul, abs_of_nonneg (sq_nonneg _)] at hk
    exact le_of_mul_le_mul_left hk (sq_pos_of_ne_zero hp)
  have hh := le_of_tendsto_of_tendsto old.abs small force
  exact abs_nonpos_iff.mp hh

theorem no_return (h t d eps : ℕ → ℝ) (a : ℝ)
    (pos : ∀ᶠ n in atTop, h n ≠ 0)
    (steps : ∀ᶠ n in atTop, t n = (h n)^2 * d n)
    (small : Tendsto eps atTop (𝓝 0))
    (old : Tendsto d atTop (𝓝 a)) (ne : a ≠ 0) :
    ∀ᶠ n in atTop, (h n)^2 * eps n < |t n| := by
  have greater := small.eventually_lt old.abs (abs_pos.mpr ne)
  filter_upwards [pos,steps,greater] with n hp hs hg
  rw [hs,abs_mul,abs_of_nonneg (sq_nonneg _)]
  exact (mul_lt_mul_of_pos_left hg (sq_pos_of_ne_zero hp))

/-- Four readings of the same two ratios. -/
noncomputable def signs (x y : ℝ) : Fin 4 → ℝ :=
  ![(x+y)/2,(x-y)/2,(-x+y)/2,(-x-y)/2]

theorem fixed (r : Fin 4 → ℝ) (x y : ℝ)
    (a : r 0 - r 2 = x) (b : r 1 - r 3 = x)
    (c : r 0 - r 1 = y) (norm : ∑ i, r i = 0) :
    r = signs x y := by
  rw [Fin.sum_univ_four] at norm
  funext i
  fin_cases i <;> simp [signs] <;> linarith

theorem both (x y z w : ℝ) :
    3 * (∑ i, signs x y i * signs z w i) = 3 * (x*z+y*w) := by
  simp [Fin.sum_univ_four,signs]
  ring

theorem signed_zero (x y : ℝ) (one : signs x y 0 = 0) (other : signs x y 1 = 0) :
    x = 0 ∧ y = 0 := by
  simp [signs] at one other
  constructor <;> linarith

end Reissue

/-! ## Repeating all mutually exclusive old answers on occupied places. -/
namespace Occupied

variable {X I : Type*}

/-- A correct later reading of the old questions forces injectivity
    on every pair separated by a required question. -/
theorem old_answers {Q : Type*} (f : X → X) (ask read : Q → X → Prop)
    (sep : ∀ x y, (∀ q, ask q x ↔ ask q y) → x = y)
    (keep : ∀ q x, read q (f x) ↔ ask q x) : Function.Injective f := by
  intro x y he
  apply sep
  intro q
  rw [←keep, ←keep, he]

variable [Fintype X] [DecidableEq X]

noncomputable def missing (f : X → X) : ℕ :=
  (Finset.univ \ Finset.univ.image f).card

theorem one_side (f : X → X) (w : X → ℝ)
    (hn : ∀ x, 0 ≤ w x) (hu : ∀ x, w x ≤ 1) :
    (∑ x, w x) - (∑ x, w (f x)) ≤ missing f := by
  let t := Finset.univ.image f
  have ht : t ⊆ Finset.univ := Finset.subset_univ _
  have exactSum := Finset.sum_sdiff (f := w) ht
  have once : ∑ x ∈ t, w x ≤ ∑ x, w (f x) :=
    Finset.sum_image_le_of_nonneg (fun x _ => hn x)
  have bound : ∑ x ∈ Finset.univ \ t, w x ≤ (missing f : ℝ) := by
    simpa only [nsmul_eq_mul,mul_one] using
      (Finset.univ \ t).sum_le_card_nsmul w 1 (fun x _ => hu x)
  linarith

theorem two_sides (f : X → X) (w : X → ℝ)
    (hn : ∀ x, 0 ≤ w x) (hu : ∀ x, w x ≤ 1) :
    |(∑ x, w x) - ∑ x, w (f x)| ≤ missing f := by
  have rev := one_side f (fun x => 1-w x) (fun x => sub_nonneg.mpr (hu x))
    (fun x => sub_le_self _ (hn x))
  rw [Finset.sum_sub_distrib,Finset.sum_sub_distrib] at rev
  exact abs_le.mpr ⟨by linarith,one_side f w hn hu⟩

theorem none_missing (f : X → X) (h : Function.Injective f) : missing f = 0 := by
  unfold missing
  rw [Finset.card_sdiff_of_subset (Finset.subset_univ _),
      Finset.card_image_of_injective _ h, Nat.sub_self]

/-- The residual of the squared positive part lies between zero and the
    square of the increment, including crossings in either direction. -/
noncomputable def crossing (a b : ℝ) :=
  (max b 0)^2 - (max a 0)^2 + 2 * max a 0 * (a-b)

theorem crossing_bound (a b : ℝ) :
    0 ≤ crossing a b ∧ crossing a b ≤ (a-b)^2 := by
  unfold crossing
  rcases le_total a 0 with ha|ha <;> rcases le_total b 0 with hb|hb
  · rw [max_eq_right ha,max_eq_right hb]
    constructor <;> nlinarith [sq_nonneg (a-b)]
  · rw [max_eq_right ha,max_eq_left hb]
    constructor <;> nlinarith [mul_nonpos_of_nonpos_of_nonneg ha hb, sq_nonneg a]
  · rw [max_eq_left ha,max_eq_right hb]
    constructor <;> nlinarith [mul_nonpos_of_nonneg_of_nonpos ha hb, sq_nonneg b]
  · rw [max_eq_left ha,max_eq_left hb]
    constructor <;> nlinarith [sq_nonneg (a-b)]

variable [Fintype I]

noncomputable def level (x : I → ℝ) := 1 - ∑ i, (x i)^2

noncomputable def weight (x : I → ℝ) := max (level x) 0

theorem bounded (x : I → ℝ) : (weight x)^2 ≤ 1 := by
  have t : weight x ≤ 1 :=
    max_le (sub_le_self _ (Finset.sum_nonneg (fun _ _ => sq_nonneg _))) zero_le_one
  have a : 0 ≤ weight x := le_max_right _ _
  nlinarith

noncomputable def moment (x : X → I → ℝ) : Matrix I I ℝ :=
  ∑ z, weight (x z) • Matrix.vecMulVec (x z) (x z)

omit [DecidableEq X] in
theorem isotropic [DecidableEq I] (x : X → I → ℝ) (k : Matrix I I ℝ)
    (m : ℝ) (old : moment x = m • (1 : Matrix I I ℝ)) :
    (∑ z, weight (x z) * (k.mulVec (x z) ⬝ᵥ x z)) = m * k.trace := by
  have t := congrArg (fun p => (k * p).trace) old
  simp only [moment,Finset.mul_sum, Matrix.trace_sum, Matrix.mul_smul,
    Matrix.trace_smul,Matrix.mul_vecMulVec,Matrix.trace_vecMulVec,Matrix.mul_one,
    smul_eq_mul] at t
  exact t

noncomputable def spill (x : X → I → ℝ) (f : X → X) :=
  ∑ z, crossing (level (x z)) (level (x (f z)))

noncomputable def remainder (x : X → I → ℝ) (f : X → X) (t : ℝ) (k : Matrix I I ℝ) :=
  ∑ z, weight (x z) *
    (level (x z) - level (x (f z)) - 2*t*(k.mulVec (x z) ⬝ᵥ x z))

variable [DecidableEq I]

omit [DecidableEq X] in
theorem through_return (x : X → I → ℝ) (f : X → X)
    (k : Matrix I I ℝ) (t m : ℝ) (old : moment x = m • (1 : Matrix I I ℝ)) :
    4*t*m*k.trace = ((∑ z, weight (x z)^2) - ∑ z, weight (x (f z))^2)
      + spill x f - 2*remainder x f t k := by
  rw [show 4*t*m*k.trace = 4*t*(m*k.trace) from by ring, ← isotropic x k m old]
  unfold spill remainder
  simp only [Finset.mul_sum,← Finset.sum_sub_distrib, ← Finset.sum_add_distrib]
  refine Finset.sum_congr rfl ?_
  intro z _
  unfold crossing weight
  ring

/-- A nonzero trace incurred inside the old chart must be paid for by
    lost distinctions, an extra input or a change to the tested move. -/
theorem loss (x : X → I → ℝ) (f : X → X)
    (k : Matrix I I ℝ) (t m : ℝ) (old : moment x = m • (1 : Matrix I I ℝ)) :
    |4*t*m*k.trace| ≤ (missing f : ℝ) + spill x f + 2*|remainder x f t k| := by
  rw [through_return x f k t m old]
  have a := two_sides f (fun z => weight (x z)^2) (fun _ => sq_nonneg _)
    (fun z => bounded (x z))
  have b : 0 ≤ spill x f := Finset.sum_nonneg (fun z _ => (crossing_bound _ _).1)
  have c := abs_le.mp a
  have d := abs_le.mp (le_refl |remainder x f t k|)
  apply abs_le.mpr
  constructor <;> linarith

theorem kept (x : X → I → ℝ) (f : X → X)
    (k : Matrix I I ℝ) (t m : ℝ) (old : moment x = m • (1 : Matrix I I ℝ))
    (same : Function.Injective f) :
    |4*t*m*k.trace| ≤ spill x f + 2*|remainder x f t k| := by
  have h := loss x f k t m old
  rwa [none_missing f same, Nat.cast_zero,zero_add] at h

/-- No choice of extra names can evade the count on all their
    fillings. At a violating scale some required question is lost. -/
theorem incompatible {Q : Type*} (x : X → I → ℝ) (f : X → X)
    (k : Matrix I I ℝ) (t m : ℝ) (old : moment x = m • (1 : Matrix I I ℝ))
    (ask read : Q → X → Prop) (sep : ∀ z u, (∀ q, ask q z ↔ ask q u) → z = u)
    (gap : spill x f + 2*|remainder x f t k| < |4*t*m*k.trace|) :
    ∃ q z, ¬(read q (f z) ↔ ask q z) := by
  by_contra! h
  exact (not_le.mpr gap) (kept x f k t m old (old_answers f ask read sep h))

theorem limiting (T cost gain : ℕ → ℝ) (r : ℝ)
    (pos : ∀ᶠ n in atTop, 0 < gain n)
    (bound : ∀ᶠ n in atTop, |gain n * T n| ≤ cost n)
    (vanish : Tendsto (fun n => cost n / gain n) atTop (𝓝 0))
    (answer : Tendsto T atTop (𝓝 r)) : r = 0 := by
  have a : ∀ᶠ n in atTop, |T n| ≤ cost n / gain n := by
    filter_upwards [pos,bound] with n hp hb
    rw [abs_mul,abs_of_pos hp,mul_comm] at hb
    exact (le_div_iff₀ hp).mpr hb
  exact abs_nonpos_iff.mp (le_of_tendsto_of_tendsto answer.abs vanish a)

omit [Fintype X] [DecidableEq X] in
/-- In a mere change in the presentation of an open case, its
    translation cannot become impossible. Distinct cases are
    contradictory. No choice of a particular encoding is assumed. -/
theorem select_case (p : X → X → Prop)
    (possible : ∀ a, ∃ z, p a z)
    (apart : ∀ a b z, p a z → p b z → a = b) :
    ∃ f : X → X, Function.Injective f ∧ ∀ a, p a (f a) := by
  choose f ok using possible
  exact ⟨f, fun a b eq => apart a b (f b) (eq ▸ ok a) (ok b), ok⟩

omit [DecidableEq X] in
theorem translate_cases (p : X → X → Prop)
    (possible : ∀ a, ∃ z, p a z)
    (apart : ∀ a b z, p a z → p b z → a = b) :
    ∃ f : X ≃ X, ∀ a z, p a z ↔ f a = z := by
  obtain ⟨f,h,ht⟩ := select_case p possible apart
  have hs := Finite.injective_iff_surjective.mp h
  refine ⟨Equiv.ofBijective f ⟨h,hs⟩, ?_⟩
  intro a z
  change p a z ↔ f a = z
  constructor
  · intro t
    obtain ⟨b,rfl⟩ := hs z
    exact congrArg f (apart a b _ t (ht b))
  · rintro rfl
    exact ht a

omit [Fintype X] [DecidableEq X] in
/-- It suffices to compare the implication of each complete case
    for a later binary question. -/
theorem use_case (f : X ≃ X) (a b : X → Prop)
    (same : ∀ i, a i → b (f i))
    (opposite : ∀ i, ¬a i → ¬ b (f i)) (z : X) :
    b z ↔ a (f.symm z) := by
  obtain ⟨i,rfl⟩ := f.surjective z
  rw [Equiv.symm_apply_apply]
  exact ⟨fun t => by_contra (fun n => opposite i n t), same i⟩

omit [DecidableEq X] in
/-- Run the contradiction without a preassigned implementation. -/
theorem no_translation (x : X → I → ℝ) (k : Matrix I I ℝ)
    (t m : ℝ) (old : moment x = m • (1 : Matrix I I ℝ)) (p : X → X → Prop)
    (gap : ∀ f : X → X, (∀ a, p a (f a)) →
      spill x f + 2*|remainder x f t k| < |4*t*m*k.trace|) :
    (∃ a, ∀ z, ¬p a z) ∨ (∃ a b z, p a z ∧ p b z ∧ a ≠ b) := by
  classical
  by_contra! h
  have apart : ∀ a b z, p a z → p b z → a = b := h.2
  obtain ⟨f,hf,ok⟩ := select_case p h.1 apart
  exact not_le.mpr (gap f ok) (kept x f k t m old hf)

/-- On a supplied cyclic alphabet a shift depending only on a
    preserved query has a literal inverse, including at the boundary. -/
theorem shift {Y Z : Type*} [AddCommGroup Y] (q : Y → Z) (d : Z → Y)
    (add : ∀ y, q (y+d (q y)) = q y)
    (sub : ∀ y, q (y-d (q y)) = q y) :
    ∃ e : Y ≃ Y, (∀ y, e y = y+d (q y)) ∧ ∀ y, e.symm y = y-d (q y) := by
  let e : Y ≃ Y := {
    toFun := fun y => y+d (q y)
    invFun := fun y => y-d (q y)
    left_inv := fun y => by simp only [add, add_sub_cancel_right]
    right_inv := fun y => by simp only [sub, sub_add_cancel] }
  exact ⟨e, fun _ => rfl, fun _ => rfl⟩

end Occupied

/-! ## One return to the same open claim. -/
namespace RepeatCase

variable {X Y : Type*}

/-- It suffices for a finite list of old claims to be closed under
    the same use, even if the histories themselves are not finite. -/
theorem returns [Finite X] (p : X ≃ X) (f : Y → Y) (old : Y → X)
    (same : ∀ y, old (f y) = p (old y)) (start : Y) :
    ∃ n : ℕ, old (f^[n+1] start) = old start := by
  have all : ∀ n, old (f^[n] start) = p^[n] (old start) := by
    intro n
    induction n with
    | zero => rfl
    | succ n ih => rw [Function.iterate_succ_apply', same, ih, Function.iterate_succ_apply']
  have pos := orderOf_pos (p : Equiv.Perm X)
  refine ⟨orderOf (p : Equiv.Perm X)-1,?_⟩
  rw [Nat.sub_add_cancel pos, all, ← Equiv.Perm.coe_pow, pow_orderOf_eq_one]
  rfl

/-- The old radius need only be attained again. A larger statement
    about all open cases or about recurrence of the full history is
    not required. -/
theorem at_boundary (r : ℕ → ℝ) (n : ℕ) (again : r (n+1) = r 0) :
    ∃ k ≤ n, r k ≤ r 0 ∧ r 0 ≤ r (k+1) := by
  by_contra! no
  have less : ∀ j ≤ n, r (j+1) < r 0 := by
    intro j
    induction j with
    | zero => exact fun h => no 0 h le_rfl
    | succ j ih =>
      intro h
      exact no (j+1) h (ih (by omega)).le
  exact (ne_of_lt (less n le_rfl)) again

/-- A single obstruction to shortening the answer at all uses. -/
theorem step_error (r err : ℕ → ℝ) (n : ℕ) (a : ℝ)
    (again : r (n+1) = r 0) (pos : 0 ≤ 1-a)
    (use : ∀ k ≤ n, r k ≤ r 0 → r (k+1) ≤ (1-a)*r k + err k) :
    ∃ k ≤ n, r k ≤ r 0 ∧ a*r 0 ≤ err k := by
  obtain ⟨k,h,t,v⟩ := at_boundary r n again
  exact ⟨k,h,t,by nlinarith [use k h t, mul_le_mul_of_nonneg_left t pos]⟩

theorem one_word [Finite X] (p : X ≃ X) (f : Y → Y) (old : Y → X)
    (same : ∀ y, old (f y) = p (old y)) (start : Y) (s : X → ℝ) (a : ℝ)
    (pos : 0 ≤ 1-a) :
    ∃ k : ℕ, let y := f^[k] start
             s (old y) ≤ s (old start) ∧
             a*s (old start) ≤ s (old (f y)) - (1-a)*s (old y) := by
  obtain ⟨n,ht⟩ := returns p f old same start
  let r := fun k => s (old (f^[k] start))
  obtain ⟨k,_,h,b⟩ := step_error r (fun k => r (k+1)-(1-a)*r k)
    n a (congrArg s ht) pos (by intros; linarith)
  refine ⟨k,h,?_⟩
  unfold r at b
  rw [Function.iterate_succ_apply'] at b
  exact b

/-- One old yes/no question suffices. The tests at a given time k use
    the same procedure on any two earlier presentations. The history
    state Y may change and may be infinite. -/
theorem previous (f : Y → Y) (onto : Function.Surjective f) (old : Y → X)
    (p : Y → Prop) (s : Y) (n : ℕ)
    (kept : ∀ k ≤ n, ∀ u v, old u = old v → (p (f^[k] u) ↔ p (f^[k] v)))
    (yes : p s) (no : ∀ k, 0 < k → k ≤ n → ¬p (f^[k] s)) :
    ∃ pre : Fin (n+1) → Y, (∀ i, f^[i.val] (pre i) = s) ∧
      Function.Injective (old ∘ pre) := by
  choose pre back using fun i : Fin (n+1) => (onto.iterate i.val) s
  have ne : ∀ a b : Fin (n+1), a.val < b.val → old (pre a) ≠ old (pre b) := by
    intro a b lt eq
    have transfer : p (f^[b.val] (pre a)) := by
      apply (kept b.val (by omega) (pre a) (pre b) eq).mpr
      rwa [back]
    have zero := no (b.val - a.val) (by omega) (by omega)
    rw [← Nat.sub_add_cancel lt.le, Function.iterate_add_apply, back] at transfer
    exact zero transfer
  refine ⟨pre,back,?_⟩
  intro a b same
  by_contra diff
  rcases lt_or_gt_of_ne diff with lt | gt
  · exact ne a b lt same
  · exact ne b a gt same.symm

/-- Forward version. Only the question about the old threshold has to
    be recoverable, not the complete history. A common reading after
    k uses is needed only on the reached later answers. -/
theorem forward (n : ℕ) (read : ℕ → X → Prop) (z : ℕ → X) (p : ℕ → Prop)
    (earlier : ∀ i j, i ≤ j → j ≤ n → (read i (z j) ↔ p (j-i)))
    (yes : p 0) (no : ∀ k, 0 < k → k ≤ n → ¬p k) :
    Function.Injective (fun i : Fin (n+1) => z i.val) := by
  have aux : ∀ i j : Fin (n+1), i < j → z i.val ≠ z j.val := by
    intro i j lt eq
    have a := (earlier i.val i.val le_rfl (by omega)).mpr (by rwa [Nat.sub_self])
    rw [eq] at a
    exact no (j.val-i.val) (by omega) (by omega)
      ((earlier i.val j.val (by omega) (by omega)).mp a)
  intro i j eq
  by_contra diff
  exact (lt_or_gt_of_ne diff).elim (fun h => aux i j h eq) (fun h => aux j i h eq.symm)

theorem old_question [Fintype X] (n : ℕ) (size : Fintype.card X ≤ n)
    (read : ℕ → X → Prop) (z : ℕ → X) (p : ℕ → Prop)
    (earlier : ∀ i j, i ≤ j → j ≤ n → (read i (z j) ↔ p (j-i))) (yes : p 0) :
    ∃ k, 0 < k ∧ k ≤ n ∧ p k := by
  by_contra! no
  have large := Fintype.card_le_of_injective _ (forward n read z p earlier yes no)
  rw [Fintype.card_fin] at large
  omega

/-- There is no accumulation factor equal to the duration of the
    proof. One step inside the old radius incurs the entire gap. -/
theorem gap [Fintype X] (n : ℕ) (size : Fintype.card X ≤ n)
    (read : ℕ → X → Prop) (z : ℕ → X) (p : ℕ → Prop)
    (earlier : ∀ i j, i ≤ j → j ≤ n → (read i (z j) ↔ p (j-i))) (yes : p 0)
    (r : ℕ → ℝ) (a δ : ℝ) (pos : 0 ≤ 1-a) (nonneg : 0 ≤ δ)
    (test : ∀ j ≤ n, p j → r 0 - δ ≤ r j) :
    ∃ k < n, r k ≤ r 0 ∧ a*r 0 - δ ≤ r (k+1) - (1-a)*r k := by
  obtain ⟨j,jp,jn,y⟩ := old_question n size read z p earlier yes
  by_contra! bad
  have below : ∀ k < n, r (k+1) < r 0-δ := by
    intro k
    induction k with
    | zero =>
      intro h
      linarith [bad 0 h le_rfl]
    | succ k ih =>
      intro h
      have small : r (k+1) ≤ r 0 := by linarith [ih (by omega)]
      linarith [bad _ h small,mul_le_mul_of_nonneg_left small pos]
  obtain ⟨i,rfl⟩ := Nat.exists_eq_succ_of_ne_zero jp.ne'
  exact not_lt.mpr (test _ jn y) (below i jn)

variable {A J : Type*}

/-- In the actual full return the labels stay fixed, and the change
    in all borrowed signs is a function of those labels alone. -/
def update (g : A → J → Bool) (x : A × (J → Bool)) :=
  (x.1,fun j => x.2 j ^^ g x.1 j)

theorem combine (g h : A → J → Bool) :
    update h ∘ update g = update (fun a j => g a j ^^ h a j) := by
  funext x
  simp only [update,Function.comp_apply,Bool.xor_assoc]

theorem twice (g : A → J → Bool) (x : A × (J → Bool)) :
    update g (update g x) = x := by
  change (update g ∘ update g) x = x
  rw [combine]
  simp [update]

theorem rename (g : A → J → Bool) (p : A ≃ A) (r : J ≃ J) (x : A × (J → Bool)) :
    let y := update g (p x.1, x.2 ∘ r)
    (p.symm y.1, y.2 ∘ r.symm) =
      update (fun a j => g (p a) (r.symm j)) x := by
  simp [update, Function.comp_def]

theorem fixed_answer (g h : A → J → Bool) (x : A × (J → Bool)) (i : J) :
    ((update h (update g x)).2 i = (update g x).2 i) ↔
      ((update h x).2 i = x.2 i) := by
  simp only [update]
  cases g x.1 i <;> cases h x.1 i <;> cases x.2 i <;> decide

/-- The recorded answer to the question whether a sign stayed is
    unchanged upon reissue. An actual increment must reverse. -/
theorem same_value (f : X → X) (r d : X → ℝ) (s : X)
    (back : f (f s) = s) (yes : d (f s) = d s) :
    2 * |d s| ≤ |r (f s)-r s-d s| + |r (f (f s))-r (f s)-d (f s)| := by
  rw [yes,back]
  have a := abs_add_le (r (f s)-r s-d s) (r s-r (f s)-d s)
  rw [show (r (f s)-r s-d s)+(r s-r (f s)-d s) = -(2*d s) from by ring,
    abs_neg,abs_mul,abs_of_pos (by norm_num : (0:ℝ) < 2)] at a
  exact a

/-- Even an unlimited internal history cannot pay for a steady
    same-signed discrepancy out of a fixed earlier list. -/
theorem limited (m a : ℕ) (d : ℤ) (r : ℕ → ℤ)
    (lo : -(m : ℤ) ≤ r 0) (hi : r 0 ≤ m)
    (lo' : -(m : ℤ) ≤ r (2*m+1)) (hi' : r (2*m+1) ≤ m)
    (charge : ∀ k < 2*m+1, |r (k+1)-r k-d| ≤ a) : |d| ≤ a := by
  rw [abs_le]
  constructor
  · by_contra h
    have drop : ∀ j ≤ 2*m+1, r j ≤ r 0 - j := by
      intro j
      induction j with
      | zero => simp
      | succ j ih =>
        intro hj
        have t := abs_le.mp (charge j hj)
        have s := ih (by omega)
        omega
    have fin := drop _ le_rfl
    omega
  · by_contra h
    have rise : ∀ j ≤ 2*m+1, r 0 + j ≤ r j := by
      intro j
      induction j with
      | zero => simp
      | succ j ih =>
        intro hj
        have t := abs_le.mp (charge j hj)
        have s := ih (by omega)
        omega
    have fin := rise _ le_rfl
    omega

/-- The two old assertions, read after each use of the proof.
    The labels, the two tests and the hidden history can all vary. -/
structure OnList (q : Reading) where
  first : ℕ → Finset (Fin q.size)
  second : ℕ → Finset (Fin q.size)
  counted : ∀ k < 2*q.size+1,
    |(((first (k+1)).card : ℤ) - (second (k+1)).card)
      - ((first k).card - ((second k).card : ℤ))
      - ((q.left.card : ℤ) - q.right.card)| ≤ q.last.card

theorem on_list {q : Reading} (p : OnList q) : q.bound := by
  let r := fun k => ((p.first k).card : ℤ) - (p.second k).card
  have width : ∀ k, -(q.size : ℤ) ≤ r k ∧ r k ≤ q.size := by
    intro k
    have h := Finset.card_le_univ (p.first k)
    have g := Finset.card_le_univ (p.second k)
    rw [Fintype.card_fin] at h g
    dsimp [r]
    omega
  have b := abs_le.mp (limited q.size q.last.card ((q.left.card : ℤ) - q.right.card)
    r (width _).1 (width _).2 (width _).1 (width _).2 p.counted)
  unfold Reading.bound
  omega

theorem on_family (F : Family) (limits : F.Limits)
    (t : F.Tape) (x : F.Field) (tends : F.tends t x)
    (right : ∀ n, Function.RightInverse (F.stage t n).lift (F.stage t n).project)
    (uses : F.tests t (fun q => Nonempty (OnList q))) : F.solves x := by
  apply limits.forward t x tends
  apply F.source_of_counts limits.count t right
  exact fun n c i sign => on_list (uses n c i sign).some

/-- A bare existence quantifier over suitable lists is circular.
    To use the result one has to produce the actual two readings
    and the comparison in 'counted' before using the equations. -/
theorem lists_iff (q : Reading) : Nonempty (OnList q) ↔ q.bound := by
  refine ⟨fun h => on_list h.some, fun b => ?_⟩
  unfold Reading.bound at b
  refine ⟨⟨fun _ => ∅,fun _ => ∅,?_⟩⟩
  intro k hk
  rw [abs_le]
  simp only [Finset.card_empty]
  omega

theorem reference (f : X → X) (b : X → Bool) (x : X) (back : f (f x) = x) :
    let first : ℤ := if b x = b (f x) then 1 else 0
    let fixed : ℤ := if b x = b (f (f x)) then 1 else 0
    let new : ℤ := if b (f x) = b (f (f x)) then 1 else 0
    (new-1) - (fixed-first) = 2*(first-1) := by
  rw [back]
  by_cases h : b x = b (f x)
  · simp [h]
  · simp [h,Ne.symm h]

theorem radius_bound [Fintype X] (n : ℕ) (size : Fintype.card X ≤ n)
    (read : ℕ → X → Prop) (z : ℕ → X) (p : ℕ → Prop)
    (earlier : ∀ i j, i ≤ j → j ≤ n → (read i (z j) ↔ p (j-i))) (yes : p 0)
    (r : ℕ → ℝ) (t tr δ ε : ℝ) (ht : 0 < t)
    (pos : 0 ≤ 1-4*t*|tr|) (nonneg : 0 ≤ δ)
    (test : ∀ j ≤ n, p j → r 0 - t*δ ≤ r j)
    (steps : ∀ k < n, r k ≤ r 0 →
      r (k+1) ≤ (1-4*t*|tr|)*r k + t*ε) :
    4 * |tr| * r 0 ≤ ε+δ := by
  obtain ⟨k,h,small,g⟩ := gap n size read z p earlier yes r _ (t*δ)
    pos (mul_nonneg ht.le nonneg) test
  apply le_of_mul_le_mul_left _ ht
  linarith [steps _ h small]

end RepeatCase

namespace OldPartner

open Function

variable {X Y : Type*}

/-- Independent of *when* the other statement could be affirmed.
    Distinct possible partners can be tested on different preparations. -/
def Single (f : X → X) (attend : ℕ → Prop) (read : X → Y) (x : X) : Prop :=
  ∀ i j, attend i → attend j → read (f^[i] x) = read (f^[j] x)

theorem gap {f : X → X} (hf : Injective f) {a : ℕ → Prop}
    {r : X → Y} (hr : Injective r) {x : X} (h : Single f a r x)
    {i d : ℕ} (hi : a i) (hd : a (i+d)) : IsPeriodicPt f d x := by
  have e := hr (h _ _ hd hi)
  rw [iterate_add_apply] at e
  exact hf.iterate i e

theorem coprime {f : X → X} (hf : Injective f) {a : ℕ → Prop}
    {r : X → Y} (hr : Injective r) (x : X)
    {i j d e : ℕ} (hi : a i) (hd : a (i+d)) (hj : a j) (he : a (j+e))
    (one : Nat.Coprime d e) : Single f a r x ↔ f x = x := by
  constructor
  · intro h
    have g := (gap hf hr h hi hd).gcd (gap hf hr h hj he)
    rw [one.gcd_eq_one] at g
    exact g
  · intro fix i j _ _
    rw [iterate_fixed fix,iterate_fixed fix]

/-- All further receipts are immaterial if the earlier proposition has
    one value at entry and one after a lap. New labels may be present. -/
theorem old {H : Type*} (u : H → H) (x : H) (v : H → X)
    (a : ℕ → Prop) (zero : a 0) (one : a 1)
    (f : X → X) (along : ∀ h, v (u h) = f (v h)) :
    Single u a v x ↔ f (v x) = v x := by
  have c : Semiconj v u f := along
  refine ⟨fun h => ?_,fun e i j _ _ => ?_⟩
  · rw [← along]
    exact h 1 0 one zero
  · rw [c.iterate_right i x,c.iterate_right j x,iterate_fixed e,iterate_fixed e]

theorem before_after {f : X → X} (a : ℕ → Prop) (zero : a 0) (one : a 1)
    {r : X → Y} (x : X) (same : ∀ z, r (f (f z)) = r z) :
    Single f a r x ↔ r (f x) = r x := by
  refine ⟨fun h => h 1 0 one zero, fun e => ?_⟩
  have all : ∀ i, r (f^[i] x) = r x := by
    intro i
    induction i using Nat.twoStepInduction with
    | zero => rfl
    | one => exact e
    | more i h _ =>
      rw [iterate_succ_apply',iterate_succ_apply',same,h]
  exact fun i j _ _ => (all i).trans (all j).symm

variable {E : Type} {n : ℕ}

theorem lap (g : ℕ → E ≃ E) (x : Fin (n+1) → E)
    (a : ℕ → Prop) (zero : a 0) (one : a 1) :
    Single ((circulate g)^[n+1]) a id (atSlots g x) ↔
    ∀ i, before g (n+1) (x i) = x i := by
  rw [old ((circulate g)^[n+1]) _ id _ zero one ((circulate g)^[n+1]) (fun _ => rfl), id_eq, full_lap, Equiv.apply_eq_iff_eq]
  exact funext_iff

/-- The omitted shift of a version sign is irrelevant to an old
    question about the polarity. The full name includes both signs. -/
theorem version {A Z : Type*} (g : A → Bool) (t : A → Z → Z)
    (a : ℕ → Prop) (zero : a 0) (one : a 1) (x : A × Z × Bool) :
    Single (fun s : A × Z × Bool => (s.1,t s.1 s.2.1,s.2.2 ^^ g s.1))
      a (fun s => s.2.2) x ↔ g x.1 = false := by
  rw [before_after a zero one x (by intro s; simp)]
  change (x.2.2 ^^ g x.1) = x.2.2 ↔ g x.1 = false
  cases x.2.2 <;> cases g x.1 <;> decide

/-- Elementary amplification. A joint encoding of the receipt can
    vary with every old name. Its entire additional range is counted. -/
private theorem linear (b g k : ℕ) :
    (b+k*g) * b^k ≤ b*(b+g)^k := by
  induction k with
  | zero => simp
  | succ k ih =>
    rw [pow_succ, pow_succ, ← mul_assoc b]
    calc
      _ ≤ ((b+k*g)*b^k) * (b+g) := by
        rw [Nat.succ_mul]
        nlinarith only [Nat.zero_le (k*g*b^k*g)]
      _ ≤ _ := Nat.mul_le_mul_right _ ih

theorem one_bit (a b g l : ℕ) (hl : 0 < l) (old : b ≤ l*g)
    (lose : b+g < a) : 2*b^l < a^l := by
  by_cases hb : b = 0
  · rw [hb, zero_pow hl.ne', mul_zero]
    exact pow_pos (by omega) _
  apply lt_of_mul_lt_mul_left _ (Nat.zero_le b)
  calc
    _ = (b+b)*b^l := by ring
    _ ≤ (b+l*g)*b^l := Nat.mul_le_mul_right _ (by omega)
    _ ≤ b*(b+g)^l := linear _ _ _
    _ < _ := Nat.mul_lt_mul_of_pos_left (Nat.pow_lt_pow_left lose hl.ne') (by omega)

theorem many (a b g l m bits : ℕ) (hl : 0 < l) (hm : 0 < m)
    (old : b ≤ l*g) (room : bits*l ≤ m) (lose : b+g < a) :
    b^m * 2^bits < a^m := by
  by_cases zero : bits = 0
  · rw [zero,pow_zero,mul_one]
    exact Nat.pow_lt_pow_left (by omega) hm.ne'
  obtain ⟨r,hr⟩ := Nat.exists_eq_add_of_le room
  have h := Nat.pow_lt_pow_left (one_bit a b g l hl old lose) zero
  rw [mul_pow,← pow_mul, ← pow_mul, mul_comm l] at h
  rw [hr,pow_add,pow_add]
  calc
    _ = (2^bits*b^(bits*l))*b^r := by ring
    _ ≤ (2^bits*b^(bits*l))*a^r := Nat.mul_le_mul_left _ (Nat.pow_le_pow_left (by omega) r)
    _ < _ := Nat.mul_lt_mul_of_pos_right h (pow_pos (by omega) _)

/-- Old comparisons can be compiled jointly, and auxiliary data
    can be used throughout. The fixed cases are properties of the
    two *old* enquiries, represented by S and T. The records f and t
    are the returned old names and the remaining usable information.
    E.g. an old label whose contents must still be independently
    recoverable is included with all its inputs, on both sides. -/
structure Transfer {N : ℕ} (S T : Finset (Fin N)) (g : ℕ) where
  m : ℕ
  l : ℕ
  bits : ℕ
  copies : ℕ
  nonempty : 0 < copies
  slots : 0 < m
  length : 0 < l
  full : N ≤ l*g
  budget : bits*l ≤ m
  f : ((Fin m → S) × Fin copies) → (Fin m → Fin N)
  t : ((Fin m → S) × Fin copies) → Fin copies × (Fin bits → Bool)
  still : ∀ x i, f x i ∈ T
  separated : ∀ x y, f x = f y → t x = t y → x = y

theorem Transfer.count {N g : ℕ} {S T : Finset (Fin N)}
    (p : Transfer S T g) : S.card^p.m ≤ T.card^p.m * 2^p.bits := by
  let image := fun x => ((fun i => (⟨p.f x i,p.still x i⟩ : T)),p.t x)
  have inj : Injective image := by
    intro x y h
    exact p.separated x y
      (funext fun i => congrArg Subtype.val (congrFun (congrArg Prod.fst h) i))
      (congrArg Prod.snd h)
  have c := Fintype.card_le_of_injective _ inj
  simp only [Fintype.card_prod, Fintype.card_fun, Fintype.card_bool,
    Fintype.card_fin, Fintype.card_coe] at c
  rw [mul_comm p.copies (2^p.bits), ← mul_assoc] at c
  exact Nat.le_of_mul_le_mul_right c p.nonempty

theorem Transfer.bound {N g : ℕ} {S T : Finset (Fin N)}
    (p : Transfer S T g) : S.card ≤ T.card + g := by
  have b := Finset.card_le_univ T
  rw [Fintype.card_fin] at b
  by_contra! h
  exact (many _ _ g p.l p.m p.bits p.length p.slots (b.trans p.full)
    p.budget h).not_ge p.count

def Witness (q : Reading) :=
  Nonempty (Transfer q.left q.right q.last.card) ∧
  Nonempty (Transfer q.right q.left q.last.card)

theorem on_family (F : Family) (limits : F.Limits)
    (t : F.Tape) (x : F.Field) (tends : F.tends t x)
    (right : ∀ n, Function.RightInverse (F.stage t n).lift (F.stage t n).project)
    (uses : F.tests t Witness) : F.solves x := by
  apply limits.forward t x tends
  apply F.source_of_counts limits.count t right
  intro n c i sign
  obtain ⟨⟨a⟩,⟨b⟩⟩ := uses n c i sign
  exact ⟨a.bound,b.bound⟩

theorem either (F : Family) (limits : F.Limits)
    (t : F.Tape) (x : F.Field) (tends : F.tends t x)
    (right : ∀ n, Function.RightInverse (F.stage t n).lift (F.stage t n).project)
    (fails : ¬ F.solves x) : ¬ F.tests t Witness :=
  fun evidence => fails (on_family F limits t x tends right evidence)

/-- If every extra reply is obtained from these old data, then
    arbitrary numbers of such replies add no extra range. -/
theorem no_more {A B C I : Type*} [Fintype A] [Fintype B] [Fintype C]
    (c : 0 < Fintype.card C) (f : A × C → B × C) (r : B × C → I)
    (kept : ∀ x y, f x = f y → r (f x) = r (f y) → x = y) :
    Fintype.card A ≤ Fintype.card B := by
  have h := Fintype.card_le_of_injective f (fun x y e => kept x y e (congrArg r e))
  rw [Fintype.card_prod,Fintype.card_prod] at h
  exact Nat.le_of_mul_le_mul_right h c

theorem second {a : ℕ → Prop} {r : X → Y} {x : X} {f : X → X} :
    ¬ Single f a r x ↔ ∃ i j, a i ∧ a j ∧ r (f^[i] x) ≠ r (f^[j] x) := by
  unfold Single
  push Not
  rfl

/-- An individual time of issue can carry a valid explanation of the
    difference. This does not restore the unqualified old response. -/
theorem with_time (f : X ≃ X) (x : X) (i : ℕ) :
    (f.symm : X → X)^[i] ((f : X → X)^[i] x) = x := by
  induction i with
  | zero => rfl
  | succ i ih =>
    rw [iterate_succ_apply, iterate_succ_apply' (f : X → X), Equiv.symm_apply_apply, ih]

end OldPartner

namespace SameArgument
open Discharge

variable {A : Type}

/-- First W chooses the actual working address. It can depend on the
    pair, even if the two old inputs have different tables there. -/
abbrev Term (A : Type) := (A × A) × Branches

def opening (m : Bool) (x : Term A) : Term A :=
  (exchange x.2 m x.1,x.2)

def applyAt (B : A × A → Bool) (x : Term A) : Term A :=
  (x.1,mark (B x.1) x.2)

def step (m : Bool) (B : A × A → Bool) (x : Term A) : Term A :=
  opening m (applyAt B (opening m x))

def rename (x : Term A) : Term A := (x.1.swap,deny x.2)

theorem swap_twice (m : Bool) (x : Term A) : opening m (opening m x) = x := by
  cases x with
  | mk p h => cases e : h m <;> simp [opening,exchange,pass,e]

theorem single_step (m : Bool) (B : A × A → Bool) (x : Term A) :
    step m B x = (pass (m != B (opening m x).1) x.1,
      mark (B (opening m x).1) x.2) := by
  exact Prod.ext (pair m _ _ _) rfl

theorem restored (m : Bool) (B : A × A → Bool) (x : Term A) :
    step m B (step m B x) = x := by
  unfold step
  rw [swap_twice]
  have h : ∀ t, applyAt B (applyAt B t) = t := by
    rintro ⟨p,h⟩
    exact Prod.ext rfl (mark_involutive (B p) h)
  rw [h,swap_twice]

theorem old_address (m : Bool) (B : A × A → Bool) (x : Term A) :
    (opening m (step m B x)).1 = (opening m x).1 := by
  rw [step,swap_twice]
  rfl

theorem reversed (m : Bool) (x : Term A) :
    opening m ((opening m x).1,deny x.2) = rename x := by
  rcases x with ⟨p,h⟩
  cases e : h m <;> simp [opening,exchange,pass,e,deny,rename]

theorem marks (b c : Bool) (h : Branches) :
    mark c (mark b h) = if b = c then h else deny h := by
  funext j
  cases b <;> cases c <;> cases j <;> simp [mark,deny]

/-- The comparison is between the two presentations. No third
    trajectory with an edited intermediate register is assumed. -/
theorem both (m : Bool) (B C : A × A → Bool) (x : Term A) :
    step m C (step m B x) =
      if B (opening m x).1 = C (opening m x).1 then x else rename x := by
  unfold step
  rw [swap_twice]
  change opening m ((opening m x).1,mark (C (opening m x).1) (mark (B (opening m x).1) x.2)) = _
  rw [marks]
  by_cases e : B (opening m x).1 = C (opening m x).1
  · rw [if_pos e,if_pos e]
    exact swap_twice m x
  · rw [if_neg e,if_neg e]
    exact reversed m x

theorem matching (m : Bool) (B C : A × A → Bool) (x y : Term A) :
    step m C y = step m B x ↔
      y = if B (opening m x).1 = C (opening m x).1 then x else rename x := by
  rw [← both m B C x]
  exact ⟨fun e => by rw [← e,restored], fun e => by rw [e,restored]⟩

def useAt {Y : Type} (h : Branches) (q : Bool) (p : Y × Y) :=
  (pass (h q) p).1

theorem invisible (x : Term A) (q : Bool) :
    useAt (rename x).2 q (rename x).1 = useAt x.2 q x.1 := by
  cases e : x.2 q <;> simp [useAt,pass,rename,deny,e]

theorem only_two (x y : Term A) (diff : x.1.1 ≠ x.1.2)
    (size : y.1 = x.1 ∨ y.1 = x.1.swap)
    (same : ∀ q, useAt y.2 q y.1 = useAt x.2 q x.1) :
    y = x ∨ y = rename x := by
  rcases size with e | e
  · left
    refine Prod.ext e ?_
    funext q
    have a := same q
    rw [e] at a
    cases i : y.2 q <;> cases j : x.2 q <;>
      simp [useAt,pass,i,j,diff,diff.symm] at a ⊢
  · right
    refine Prod.ext e ?_
    funext q
    have a := same q
    rw [e] at a
    cases i : y.2 q <;> cases j : x.2 q <;>
      simp [useAt,pass,i,j,diff,diff.symm,rename,deny] at a ⊢

theorem on_other {Y : Type} {u v : Y} (diff : u ≠ v) (x : Term A) (q : Bool) :
    useAt (rename x).2 q (u,v) ≠ useAt x.2 q (u,v) := by
  cases e : x.2 q <;> simp [useAt,pass,rename,deny,e,diff,diff.symm]

theorem one_use {Y : Type} {u v : Y} (diff : u ≠ v) (m : Bool)
    (B C : A × A → Bool) (x : Term A) (q : Bool) :
    useAt (step m C x).2 q (u,v) = useAt (step m B x).2 q (u,v) ↔
      B (opening m x).1 = C (opening m x).1 := by
  have e := (matching m B C (step m B x) (step m C x)).mp
    (by rw [restored,restored])
  rw [old_address] at e
  by_cases same : B (opening m x).1 = C (opening m x).1
  · rw [if_pos same] at e
    rw [e]
    exact iff_of_true rfl same
  · rw [if_neg same] at e
    rw [e]
    exact iff_of_false (on_other diff _ _) same

/-- The rule has to apply on the indicated ordered pair only.
    A late use may have any further information, even the full path.
    It is not necessary to assume respect for negation on open cases. -/
def Constants {Y : Type} (u v : Y) (r : Branches → Y) :=
  r (fixed false) = u ∧ r (fixed true) = v

theorem constant_use {Y : Type} {u v : Y} {r : Branches → Y} (old : Constants u v r)
    (m : Bool) (B : A × A → Bool) (x : Term A) (free : x.2 false ≠ x.2 true) :
    r (step m B x).2 = if x.2 (B (opening m x).1) then v else u := by
  change r (mark _ x.2) = _
  rw [fixed_after _ _ free]
  cases x.2 (B (opening m x).1)
  · exact old.1
  · exact old.2

theorem forced {Y : Type} {u v : Y} (diff : u ≠ v) {r s : Branches → Y}
    (left : Constants u v r) (right : Constants u v s)
    (m : Bool) (B C : A × A → Bool) (x : Term A) (free : x.2 false ≠ x.2 true) :
    r (step m B x).2 = s (step m C x).2 ↔
      B (opening m x).1 = C (opening m x).1 := by
  rw [constant_use left _ _ _ free,constant_use right _ _ _ free]
  cases B (opening m x).1 <;> cases C (opening m x).1 <;>
    cases d : x.2 false <;> cases e : x.2 true <;>
    simp [d,e,diff,diff.symm] at free ⊢

/-- The whole step has an inverse. It suffices to match the *two*
    actual closed records, even if no intermediate reading is allowed. -/
theorem terminal {Y : Type} {u v : Y} (diff : u ≠ v) {r s : Branches → Y}
    (left : Constants u v r) (right : Constants u v s)
    (m : Bool) (B C : A × A → Bool) (x : Term A) (free : x.2 false ≠ x.2 true) :
    r (step m B (step m B (step m B x))).2 =
      s (step m C (step m C (step m C x))).2 ↔
      B (opening m x).1 = C (opening m x).1 := by
  rw [restored,restored]
  exact forced diff left right m B C x free

/-- A change of which constant means which result is always visible
    on some old constant. Changing only the argument of a constant
    function cannot have this effect. -/
theorem missing {Y : Type} {u v : Y} (diff : u ≠ v) (r s : Branches → Y)
    (m : Bool) (B C : A × A → Bool) (x : Term A) (free : x.2 false ≠ x.2 true)
    (changes : B (opening m x).1 ≠ C (opening m x).1)
    (same : r (step m B x).2 = s (step m C x).2) :
    ¬ Constants u v r ∨ ¬ Constants u v s := by
  by_contra! h
  exact changes ((forced diff h.1 h.2 _ _ _ _ free).mp same)

/-- Only a *single* prior agreement, with the constants distinguished
    on both sides. The two result alphabets can have unrelated names
    away from the two uses in question. -/
theorem anchor {Y : Type} (r s : Branches → Y)
    (l : r (fixed false) ≠ r (fixed true)) (p : s (fixed false) ≠ s (fixed true))
    (i : Bool) (a : r (fixed i) = s (fixed i))
    (m : Bool) (B C : A × A → Bool) (x : Term A) (free : x.2 false ≠ x.2 true)
    (same : r (step m B x).2 = s (step m C x).2) :
    B (opening m x).1 = C (opening m x).1 := by
  change r (mark _ x.2) = s (mark _ x.2) at same
  rw [fixed_after _ _ free,fixed_after _ _ free] at same
  have e : x.2 (B (opening m x).1) = x.2 (C (opening m x).1) := by
    cases ib : x.2 (B (opening m x).1) <;>
      cases ic : x.2 (C (opening m x).1) <;> cases i <;> rw [ib,ic] at same <;> grind
  cases b : B (opening m x).1 <;> cases c : C (opening m x).1 <;>
    rw [b,c] at e <;> grind

/-- In a complete old record the remaining entry can be any testimony
    at all. No level of the proof is required to share a decoder or
    a particular affirmative claim with another level. -/
structure Trial where
  m : Bool
  old : Bool
  B : Bool × Bool → Bool
  C : Bool × Bool → Bool
  x : Term Bool
  open_case : x.2 false ≠ x.2 true
  Answer : Type
  r : Branches → Answer
  s : Branches → Answer
  names : r (fixed false) ≠ r (fixed true)
  names' : s (fixed false) ≠ s (fixed true)
  reference : ∃ i, r (fixed i) = s (fixed i)
  result : r (step m B x).2 = s (step m C x).2

def Trial.kept (p : Trial) (B : Bool × Bool → Bool) :=
  p.old = B (opening p.m p.x).1

theorem Trial.same (p : Trial) : p.kept p.B ↔ p.kept p.C := by
  obtain ⟨i,a⟩ := p.reference
  unfold kept
  rw [anchor p.r p.s p.names p.names' i a p.m p.B p.C p.x p.open_case p.result]

/-- Only the working presentations are listed. The *different*
    reindexings act on complete inputs, including borrowed labels. -/
structure Trials (q : Reading) where
  l : Equiv.Perm (Fin q.size)
  r : Equiv.Perm (Fin q.size)
  test : ∀ i, i ∉ q.last → Trial
  first : ∀ i h, l i ∈ q.left ↔ (test i h).kept (test i h).B
  other : ∀ i h, r i ∈ q.right ↔ (test i h).kept (test i h).C

theorem Trials.bound {q : Reading} (p : Trials q) : q.bound := by
  have same : ∀ i, i ∉ q.last →
      (i ∈ q.left.map p.l.symm.toEmbedding ↔ i ∈ q.right.map p.r.symm.toEmbedding) := by
    intro i hi
    simpa using ((p.first i hi).trans ((p.test i hi).same.trans (p.other i hi).symm))
  simpa [Reading.bound] using D0GRExecution.kept_count_bound _ _ q.last same

theorem from_trials (F : Family) (limits : F.Limits)
    (t : F.Tape) (x : F.Field) (tends : F.tends t x)
    (right : ∀ n, Function.RightInverse (F.stage t n).lift (F.stage t n).project)
    (uses : F.tests t (fun q => Nonempty (Trials q))) : F.solves x := by
  apply limits.forward t x tends
  apply F.source_of_counts limits.count t right
  exact fun n c i sign => (uses n c i sign).some.bound

/-- The changed submission can be computed from the displayed one
    and the old address. If the two programs give different readings,
    replay on that new pair interchanges both old names. -/
theorem visible {Y : Type} {u v : Y} (diff : u ≠ v) (m : Bool)
    (B C : A × A → Bool) (x y : Term A) (q : Bool)
    (same : step m C y = step m B x) :
    (useAt y.2 q (u,v) = useAt x.2 q (u,v)) ↔ y = x := by
  refine ⟨fun h => ?_,fun h => by rw [h]⟩
  have a := (matching m B C x y).mp same
  split at a
  · exact a
  · rw [a] at h
    exact (on_other diff x q h).elim

theorem old_inputs (m : Bool) (B C : A × A → Bool) (y : Term A) :
    ∃ x z, step m B x = y ∧ step m C z = y ∧
      step m B (step m B x) = x ∧ step m C (step m C z) = z :=
  ⟨step m B y,step m C y,restored _ _ _,restored _ _ _,restored _ _ _,restored _ _ _⟩

theorem actual {h : Branches} (p : Bool × Bool) (m : Bool)
    (B : Bool × Bool → Bool) :
    let beta := D0GRExecution.pass_pair (true && h m) p
    let changed := D0GRExecution.marked h (B beta) true
    (D0GRExecution.pass_pair (true && changed m) beta,changed) =
      step m B (p,h) := by
  dsimp only
  rw [ProofUse.actual_mark]
  rfl

theorem moved (m : Bool) (B C : A × A → Bool) (x : Term A)
    (diff : x.1.1 ≠ x.1.2) :
    (step m C x).1.1 = (step m B x).1.1 ↔
      B (opening m x).1 = C (opening m x).1 := by
  rw [single_step,single_step]
  generalize B (opening m x).1 = b
  generalize C (opening m x).1 = c
  cases m <;> cases b <;> cases c <;> simp [pass,diff,diff.symm]

/-- The origin may be used many times in either order. There are two
    separate parities, one for each of the old unconditional results. -/
def many (m : Bool) (R : Bool → A × A → Bool) : List Bool → Term A → Term A
  | [], x => x
  | i::w, x => step m (R i) (many m R w x)

def traceOf (R : Bool → A × A → Bool) (p : A × A) (q : Bool) : List Bool → Bool
  | [] => false
  | i::w => (q != R i p) ^^ traceOf R p q w

theorem many_open (m : Bool) (R : Bool → A × A → Bool)
    (w : List Bool) (x : Term A) :
    (opening m (many m R w x)).1 = (opening m x).1 := by
  induction w with
  | nil => rfl
  | cons i w ih => rw [many,old_address,ih]

theorem many_apply (m : Bool) (R : Bool → A × A → Bool)
    (w : List Bool) (x : Term A) (q : Bool) :
    (many m R w x).2 q = (traceOf R (opening m x).1 q w ^^ x.2 q) := by
  induction w with
  | nil => simp [many,traceOf]
  | cons i w ih =>
    rw [many,single_step,many_open,traceOf,Bool.xor_assoc,← ih]
    by_cases e : q = R i (opening m x).1
    · simp [mark,e]
    · simp [mark,e,show (q != R i (opening m x).1) = true from by simpa]

theorem common (m : Bool) (R : Bool → A × A → Bool) (v w : List Bool)
    (x : Term A) (q : Bool) :
    (many m R (v ++ false :: w) x).2 q = (many m R (v ++ true :: w) x).2 q ↔
    R false (opening m x).1 = R true (opening m x).1 := by
  have a : ∀ us, ∀ i,
      traceOf R (opening m x).1 q (us ++ i :: w) =
      (traceOf R (opening m x).1 q us ^^ traceOf R (opening m x).1 q (i::w)) := by
    intro us i
    induction us with
    | nil => simp [traceOf]
    | cons j us ih =>
      rw [List.cons_append,traceOf,ih]
      simp only [traceOf, Bool.xor_assoc]
  rw [many_apply,many_apply,a v,a v]
  simp only [traceOf]
  generalize R false (opening m x).1 = b
  generalize R true (opening m x).1 = c
  generalize traceOf R (opening m x).1 q v = i
  generalize traceOf R (opening m x).1 q w = j
  generalize x.2 q = k
  cases q <;> cases b <;> cases c <;> cases i <;> cases j <;> cases k <;> decide

end SameArgument


namespace LastQuestion
open Discharge SameArgument

variable {Y A : Type}

/-- Both constants can be presented to the actual last W at the
    *same* working pair. The initial conditional is obtained by
    reopening the result and undoing the first W. -/
theorem calibrate (m : Bool) (B : A × A → Bool) (p : A × A) (i : Bool) :
    ∃ x : Term A, (opening m x).1 = p ∧ x.2 false ≠ x.2 true ∧
      applyAt B (opening m x) = (p,fixed i) ∧
      (step m B x).1 = pass i p := by
  let y : Term A := (p,mark (B p) (fixed i))
  have act : applyAt B y = (p,fixed i) := Prod.ext rfl (mark_involutive _ _)
  refine ⟨opening m y,?_,?_,?_,?_⟩
  · rw [swap_twice]
  · change mark (B p) (fixed i) false ≠ mark (B p) (fixed i) true
    cases B p <;> cases i <;> decide
  · rw [swap_twice,act]
  · rw [step,swap_twice,act]
    rfl

theorem contrasted {a c : A} (diff : a ≠ c) (m : Bool) :
    (opening m ((a,c), fixed false)).1.1 ≠
      (opening m ((a,c), fixed true)).1.1 := diff

/-- Keeping all current data except the one fresh letter. More
    generally it suffices that on a changed result its equal-letter
    rival can supply the same grounds for the old question. -/
abbrev Record (Y : Type) := (Bool × Y) × Bool

def reused {X Z : Type} (old : X → Bool) (available : X → Z) (f : Bool → A) :=
  ∀ x y, available x = available y → f (old x) = f (old y)

def keeps (P : Equiv.Perm (Record Y)) := ∀ v, (P v).1.1 = v.1.1

theorem either (P : Equiv.Perm (Record Y))
    (diag : ∀ v, (P v).1.1 = (P v).2 → (P v).1.1 = v.1.1) (f : Bool → A) :
    reused (fun x : Record Y => x.1.1) (fun x => (P x).1) f ↔
      f false = f true ∨ keeps P := by
  constructor
  · intro h
    by_cases e : f false = f true
    · exact .inl e
    right
    have inj : Function.Injective f := by
      intro a b h
      cases a <;> cases b <;> grind
    exact (D0GRExecution.omitted_letter_iff P diag).mp
      ⟨fun z => (P.symm (z,z.1)).1.1, fun v =>
       inj (h _ v (by simp))⟩
  · rintro (e|same) x y eq
    · change f x.1.1 = f y.1.1
      cases x.1.1 <;> cases y.1.1 <;> simp [e]
    · change f x.1.1 = f y.1.1
      change (P x).1 = (P y).1 at eq
      rw [← same x,← same y,eq]

/-- The *minimal* account for arbitrarily many reuses of an
    involutive substitution, before representing it by a device. -/
def history {X : Type} (old : X → A) (v : X → X) (x : X) :=
  (old x,old (v x))

theorem future {X : Type} (old : X → A) (v : X → X) (back : Function.Involutive v)
    (x y : X) : history old v x = history old v y ↔
      ∀ j : ℕ, old (v^[j] x) = old (v^[j] y) := by
  refine ⟨fun e j => ?_, fun h => Prod.ext (h 0) (h 1)⟩
  induction j using Nat.twoStepInduction with
  | zero => exact congrArg Prod.fst e
  | one => exact congrArg Prod.snd e
  | more j ih _ =>
    rw [Function.iterate_succ_apply',Function.iterate_succ_apply',
        Function.iterate_succ_apply' _ _ y,Function.iterate_succ_apply' _ _ y]
    simp [back _,ih]

theorem four {X : Type} (old : X → Bool) (v : X → X) (back : Function.Involutive v)
    (diagonal : ∀ a, ∃ x, old x = a ∧ old (v x) = a)
    (change : ∃ x, old x ≠ old (v x)) : Function.Surjective (history old v) := by
  rintro ⟨a,b⟩
  by_cases e : a = b
  · subst b
    obtain ⟨x,h,k⟩ := diagonal a
    exact ⟨x,Prod.ext h k⟩
  obtain ⟨x,h⟩ := change
  by_cases z : old x = a
  · exact ⟨x,Prod.ext z (by change old (v x) = b; cases a <;> cases b <;> grind)⟩
  · refine ⟨v x,?_⟩
    change (old (v x),old (v (v x))) = (a,b)
    rw [back x]
    cases a <;> cases b <;> grind

theorem four_needed {X Z : Type} [Fintype Z] (old : X → Bool) (v : X → X)
    (back : Function.Involutive v) (diagonal : ∀ a, ∃ x, old x = a ∧ old (v x) = a)
    (change : ∃ x, old x ≠ old (v x)) (record : X → Z)
    (can : ∀ x y, record x = record y → ∀ j : ℕ, old (v^[j] x) = old (v^[j] y)) :
    4 ≤ Fintype.card Z := by
  have all := four old v back diagonal change
  choose rep chosen using all
  have inj : Function.Injective (record ∘ rep) := by
    intro a b e
    exact (chosen a).symm.trans (((future old v back _ _).mpr (can _ _ e)).trans (chosen b))
  simpa using Fintype.card_le_of_injective _ inj

theorem just_one {X Z : Type} (old : X → Bool) (v : X → X)
    (back : Function.Involutive v) (diagonal : ∀ a, ∃ x, old x = a ∧ old (v x) = a)
    (read : Bool → Z) (diff : read false ≠ read true)
    (depends : reused old (old ∘ v) read) : ∀ x, old x = old (v x) := by
  by_contra! e
  have all := four old v back diagonal e
  obtain ⟨x,h⟩ := all (false,false)
  obtain ⟨y,k⟩ := all (true,false)
  have s : old (v x) = old (v y) := (congrArg Prod.snd h).trans (congrArg Prod.snd k).symm
  have t := depends x y s
  have a : old x = false := congrArg Prod.fst h
  have b : old y = true := congrArg Prod.fst k
  rw [a,b] at t
  exact diff t

/-- On a single earlier prefix. All pairs and workspace at that
    prefix belong to P. A terminal place is not a trial. -/
structure Checks (q : Reading) where
  Y : Type
  P : Equiv.Perm (Record Y)
  square : Function.Involutive P
  stay : ∀ a, ∃ v, v.1.1 = a ∧ (P v).1.1 = a
  diag : ∀ v, (P v).1.1 = (P v).2 → (P v).1.1 = v.1.1
  left : Equiv.Perm (Fin q.size)
  right : Equiv.Perm (Fin q.size)
  m : Fin q.size → Bool
  b : Fin q.size → Bool
  answer : Fin q.size → Bool → Bool
  l : ∀ i, left i ∈ q.left ↔ b i = answer i false
  r : ∀ i, right i ∈ q.right ↔ b i = answer i true
  present : ∀ i ∉ q.last, ∀ s, ∃ v : Record Y, v.1.1 ≠ v.2 ∧
    (P v).1.1 = (pass (m i != answer i s) (v.1.1,v.2)).1

theorem Checks.bound {q : Reading} (t : Checks q) (kept : keeps t.P) : q.bound := by
  have same : ∀ i ∉ q.last, ∀ s, t.answer i s = t.m i := by
    intro i hi s
    obtain ⟨v,diff,e⟩ := t.present i hi s
    rw [kept v] at e
    by_contra h
    exact diff (by simpa [pass,Ne.symm h] using e)
  have l : ∀ i, i ∉ q.last →
      (i ∈ q.left.map t.left.symm.toEmbedding ↔ i ∈ q.right.map t.right.symm.toEmbedding) := by
    intro i hi
    have a : t.left i ∈ q.left ↔ t.right i ∈ q.right := by
      rw [t.l,t.r,same i hi false,same i hi true]
    simpa using a
  simpa [Reading.bound] using D0GRExecution.kept_count_bound _ _ q.last l

def Survives {q : Reading} (c : Option (Checks q)) :=
  ∃ t, c = some t ∧ ∃ (A : Type) (f : Bool → A), f false ≠ f true ∧
    reused (fun x : Record t.Y => x.1.1) (fun x => (t.P x).1) f

theorem at_prefix {q : Reading} {c : Option (Checks q)} (r : Survives c) : q.bound := by
  obtain ⟨t,_,_,f,d,h⟩ := r
  exact t.bound (((either t.P t.diag f).mp h).resolve_left d)

def presentPairs {q : Reading} (t : Checks q) :=
  history (fun x : Record t.Y => x.1.1) t.P

theorem complete {q : Reading} (t : Checks q) (no : ¬ keeps t.P) :
    Function.Surjective (presentPairs t) := by
  apply four _ _ t.square t.stay
  unfold keeps at no
  push Not at no
  obtain ⟨v,h⟩ := no
  exact ⟨v,Ne.symm h⟩

def Link {q : Reading} (c : Option (Checks q)) :=
  ∃ t, c = some t ∧ ¬ Function.Surjective (presentPairs t)

theorem link_iff {q : Reading} (c : Option (Checks q)) : Link c ↔ Survives c := by
  constructor
  · rintro ⟨t,h,e⟩
    have k : keeps t.P := by_contra fun d => e (complete t d)
    exact ⟨t,h,Bool,id,Bool.false_ne_true, (either t.P t.diag id).mpr (.inr k)⟩
  · rintro ⟨t,h,A,f,d,r⟩
    have k := ((either t.P t.diag f).mp r).resolve_left d
    refine ⟨t,h,fun all => ?_⟩
    obtain ⟨v,e⟩ := all (false,true)
    have l : v.1.1 = false := congrArg Prod.fst e
    have g : (t.P v).1.1 = true := congrArg Prod.snd e
    rw [k v,l] at g
    contradiction

/-- A single deduction suffices. The conclusion can even be a
    different proposition and have a different orientation. -/
theorem inference {q : Reading} (t : Checks q) (premise result : Bool → Prop)
    (yes : ∃ a, premise a) (no : ∃ b, ¬ result b)
    (proved : ∀ x : Record t.Y, premise x.1.1 → result (t.P x).1.1) :
    Link (some t) := by
  obtain ⟨a,pa⟩ := yes
  obtain ⟨b,nb⟩ := no
  refine ⟨t,rfl,fun all => ?_⟩
  obtain ⟨v,e⟩ := all (a,b)
  have f : v.1.1 = a := congrArg Prod.fst e
  have g : (t.P v).1.1 = b := congrArg Prod.snd e
  exact nb (g ▸ proved v (f.symm ▸ pa))

theorem link_bound {q : Reading} {c : Option (Checks q)} (r : Link c) : q.bound :=
  at_prefix ((link_iff _).mp r)

/-- The signed count uses the real gain on this setting. -/
def difference (q : Reading) (scale : ℝ) :=
  scale * ((q.left.card : ℝ) - q.right.card)

theorem estimate (q : Reading) (s : ℝ) (hs : 0 ≤ s) (h : q.bound) :
    |difference q s| ≤ s * q.last.card := by
  rw [difference,abs_mul,abs_of_nonneg hs]
  apply mul_le_mul_of_nonneg_left _ hs
  have a : (q.left.card : ℝ) ≤ q.right.card + q.last.card := by exact_mod_cast h.1
  have b : (q.right.card : ℝ) ≤ q.left.card + q.last.card := by exact_mod_cast h.2
  rw [abs_le]
  constructor <;> linarith

/-- §7.7zh, (Sk37–38,43): one common centre before imposing
    the field equations. Vary the contributions independently.
    The last bound includes the lift, the old releases and any
    extra responses; it must be checked off shell, not inferred
    from convergence of a chosen copy. -/
structure Centres (F : Family) (t : F.Tape) where
  /-- The actual checks are fixed before the old proposition is chosen.
      A missing check cannot witness survival. -/
  actual : ∀ n c i s, Option (Checks (F.question t n c i s))
  factor : ∀ n, Fin (F.extraCopies t n + 1) → Fin 74 → Bool → ℝ
  /-- Multiple nodes or link origins must not be averaged into one
      common response. Group copies only at the very same site. -/
  site : ∀ n, Fin (F.extraCopies t n + 1) → ℕ
  centre : ℕ → ℕ → Fin 74 → ℝ
  tolerance : ℕ → ℝ
  gap : ℕ → ℝ
  tail : ℕ → ℝ
  C : ℝ
  positive : ∀ n c i u, 0 ≤ factor n c i u
  terminal : ∀ n c i u, factor n c i u * (F.question t n c i u).last.card ≤ tolerance n
  common : ∀ n c i u, abs (|difference (F.question t n c i u) (factor n c i u)| -
      |centre n (site n c) i|) ≤ gap n
  shrinks : Tendsto tolerance atTop (𝓝 0)
  close : Tendsto gap atTop (𝓝 0)
  remainder : Tendsto tail atTop (𝓝 0)
  norm : ∀ n b, (∀ c i u, |difference (F.question t n c i u) (factor n c i u)| ≤ b) →
    (1 + ‖(F.stage t n).lift‖) * ‖(F.stage t n).normalized‖ ≤ C*b + tail n

variable {F : Family} {t : F.Tape}

def any (p : Centres F t) (n : ℕ) :=
  ∀ c i, ∃ j u, p.site n j = p.site n c ∧ Link (p.actual n j i u)

theorem one_side (p : Centres F t) (n : ℕ)
    (h : ∀ c i, ∃ j u, p.site n j = p.site n c ∧
       ∃ (v : Checks (F.question t n j i u)), p.actual n j i u = some v ∧
         ∃ f g : Bool → Prop, (∃ a, f a) ∧ (∃ b, ¬ g b) ∧
          ∀ x : Record v.Y, f x.1.1 → g (v.P x).1.1) : any p n := by
  intro c i
  obtain ⟨j,u,e,v,r,f,g,a,b,d⟩ := h c i
  exact ⟨j,u,e,r.symm ▸ inference v f g a b d⟩

theorem on_copies (p : Centres F t) (n : ℕ) (h : any p n) (c i u) :
    |difference (F.question t n c i u) (p.factor n c i u)| ≤
      p.tolerance n + 2 * p.gap n := by
  obtain ⟨j,v,e,s⟩ := h c i
  have one := (estimate _ _ (p.positive n j i v) (link_bound s)).trans (p.terminal n j i v)
  have a := abs_le.mp (p.common n c i u)
  have b := abs_le.mp (p.common n j i v)
  rw [e] at b
  linarith

theorem paid (p : Centres F t) (h : ∀ᶠ n in atTop, any p n) : F.stationary t := by
  have small := (tendsto_const_nhds (x := p.C) |>.mul
    (p.shrinks.add ((tendsto_const_nhds (x := (2:ℝ))).mul p.close))).add p.remainder
  simp only [mul_zero,add_zero] at small
  unfold Family.stationary Family.small
  refine squeeze_zero' (Eventually.of_forall fun _ => by positivity) ?_ small
  filter_upwards [h] with n hn
  exact p.norm n _ (on_copies p n hn)

theorem equations (p : Centres F t) (limits : F.Limits) (work : F.Work)
    (x : F.Field) (toward : F.tends t x) (h : ∀ᶠ n in atTop, any p n) :
    F.solves x :=
  limits.forward _ _ toward (F.recoverSource work _ (paid p h))

theorem obstruction (p : Centres F t) (limits : F.Limits) (work : F.Work)
    (x : F.Field) (toward : F.tends t x) (no : ¬ F.solves x) :
    ∃ᶠ n in atTop, ∃ j i, ∀ c u, p.site n c = p.site n j → ¬ Link (p.actual n c i u) := by
  intro h
  apply no
  apply equations p limits work _ toward
  filter_upwards [h] with n hn
  unfold any
  push Not at hn
  exact hn

/-- One nonzero limiting row, as opposed to a lower bound on
    just a subsequence of the full norms. The row and its site
    can vary with the level. -/
theorem everywhere (p : Centres F t) (b : ℝ) (hb : 0 < b)
    (nonzero : ∀ᶠ n in atTop, ∃ j i, b ≤ |p.centre n (p.site n j) i|) :
    ∀ᶠ n in atTop, ∃ j i, ∀ c u, p.site n c = p.site n j → ¬ (F.question t n c i u).bound := by
  have sm := (p.shrinks.add p.close).eventually
    (gt_mem_nhds (show (0:ℝ)+0 < b by simpa))
  filter_upwards [sm,nonzero] with n low h
  obtain ⟨j,i,m⟩ := h
  refine ⟨j,i,fun c u k h => ?_⟩
  have e := (estimate _ _ (p.positive n c i u) h).trans (p.terminal n c i u)
  have d := abs_le.mp (p.common n c i u)
  rw [k] at d
  change p.tolerance n + p.gap n < b at low
  linarith

theorem all_constant {q : Reading} (t : Checks q) (no : ¬ q.bound)
    (f : Bool → A)
    (h : reused (fun x : Record t.Y => x.1.1) (fun x => (t.P x).1) f) :
    f false = f true :=
  ((either t.P t.diag f).mp h).resolve_right (fun keep => no (t.bound keep))

/-- Once stationarity has been derived on the issued records, keep
    exactly the old inverse construction, full source and work. -/
theorem conclusion (F : Family) (limits : F.Limits) (work : F.Work)
    (forward : ∀ t, F.issued t → F.stationary t)
    (build : ∀ t, F.liftCandidate t → F.tests t Reading.possible → F.issued t) :
    F.Conclusion := by
  have existsTape (x : F.Field) (h : F.solves x) : ∃ t, F.issued t ∧ F.tends t x := by
    obtain ⟨t,k,l,m⟩ := limits.backward x h
    exact ⟨t,build t k ((F.capacity t).mpr m),l⟩
  refine ⟨work.positive,forward,?_,?_,fun x => ⟨?_,?_⟩⟩
  · obtain ⟨t,x,h,g⟩ := limits.offShell
    exact ⟨t,x,h,g,fun s => g (limits.forward t x h (F.recoverSource work t s))⟩
  · obtain ⟨x,curved,sol⟩ := limits.inhabited
    obtain ⟨t,i,h⟩ := existsTape x sol
    exact ⟨t,x,i,h,curved,sol⟩
  · intro sol
    obtain ⟨t,i,h⟩ := existsTape x sol
    exact ⟨t,i,h,forward _ i⟩
  · rintro ⟨t,_,h,s⟩
    exact limits.forward _ x h (F.recoverSource work t s)

/-- Improved forward use with the original construction on regular
    solutions. No premise of 'required' or of exact finite readings
    on every address of every admitted history. -/
theorem family (F : Family) (limits : F.Limits) (work : F.Work)
    (data : ∀ t, F.issued t → Centres F t)
    (issued : ∀ t h, ∀ᶠ n in atTop, any (data t h) n)
    (build : ∀ t, F.liftCandidate t → F.tests t Reading.possible → F.issued t) :
    F.Conclusion := by
  exact conclusion F limits work (fun t ht => paid (data t ht) (issued t ht)) build

/-- One test on whole old words, with no restriction on the answers
    at the remaining prefixes. -/
theorem from_one {q : Reading} {I : Type} (t : Checks q) (p : I)
    (f : I → Bool → A) (d : f p false ≠ f p true)
    (same : ∀ x y, (t.P x).1 = (t.P y).1 → f p x.1.1 = f p y.1.1) :
    Link (some t) :=
  (link_iff _).mpr ⟨t,rfl,A,f p,d,same⟩

theorem compulsory {q : Reading} (t : Checks q) (no : ¬ q.bound) :
    Function.Surjective (presentPairs t) :=
  complete t (fun k => no (t.bound k))

theorem width {q : Reading} (t : Checks q) (no : ¬ q.bound) {Z : Type} [Fintype Z]
    (f : Record t.Y → Z)
    (s : ∀ x y, f x = f y → ∀ j : ℕ, (t.P^[j] x).1.1 = (t.P^[j] y).1.1) :
    4 ≤ Fintype.card Z := by
  obtain ⟨v,e⟩ := compulsory t no (true,false)
  have h : v.1.1 = true := congrArg Prod.fst e
  have g : (t.P v).1.1 = false := congrArg Prod.snd e
  exact four_needed (fun x => x.1.1) _ t.square t.stay
    ⟨v,by change v.1.1 ≠ (t.P v).1.1; rw [h,g]; decide⟩ _ s

end LastQuestion

namespace UnnamedAnswers

variable {n k : ℕ}

/-- Orient each pair *after* it has been presented. No naming of the
    two possible outcomes needs to survive from one use to another. -/
def Different (a : Finset (Fin n)) (k : ℕ) :=
  Nonempty (Fin k ↪ ↥a) ∧ Nonempty (Fin k ↪ ↥(aᶜ))

def number (n a : ℕ) := min a (n-a)

theorem pairs (a : Finset (Fin n)) (k : ℕ) :
    Different a k ↔ k ≤ number n a.card := by
  unfold Different number
  rw [le_min_iff]
  constructor
  · rintro ⟨⟨e⟩,⟨f⟩⟩
    have l := Fintype.card_le_of_embedding e
    have r := Fintype.card_le_of_embedding f
    simp only [Fintype.card_fin,Fintype.card_coe,Finset.card_compl] at l r
    exact ⟨l,r⟩
  · rintro ⟨l,r⟩
    constructor
    · apply Function.Embedding.nonempty_of_card_le
      simpa using l
    · apply Function.Embedding.nonempty_of_card_le
      simpa using r

theorem unoriented (a : Finset (Fin n)) (k : ℕ) :
    Different aᶜ k ↔ Different a k := by
  unfold Different
  rw [compl_compl,and_comm]

/-- The least number of distinguishable pairs which must be lost in
    *this direction*. The capacity test does not exhibit an actual
    identification of the individual old arguments. -/
def lost (n a b : ℕ) := number n a - number n b

def carry (a b : Finset (Fin n)) (h : ℕ) :=
  ∀ k, Different a k → Different b (k-h)

theorem carry_iff (a b : Finset (Fin n)) (h : ℕ) :
    carry a b h ↔ lost n a.card b.card ≤ h := by
  simp only [carry,pairs,lost]
  constructor
  · intro t
    have := t _ le_rfl
    omega
  · intro t k hk
    omega

/-- A genuine continuation, with possibly different histories and
    different ways of submitting the old names for each pair. -/
theorem continued {a b : Finset (Fin n)} {h : ℕ}
    (f : ∀ k, Different a k → Fin (k-h) → Bool → Fin n)
    (distinct : ∀ k (e : Different a k) (i j : Fin (k-h)), i ≠ j →
      ∀ s t, f k e i s ≠ f k e j t)
    (apart : ∀ k (e : Different a k) i, f k e i false ∈ b ↔ f k e i true ∉ b) :
    carry a b h := by
  classical
  intro k e
  let z i : Bool := decide (f k e i false ∉ b)
  have right i : f k e i (z i) ∈ b := by
    simp only [z]
    by_cases m : f k e i false ∈ b
    · simp [m]
    · simpa only [m,not_false_eq_true,decide_true] using
        (not_not.mp (mt (apart k e i).mpr m))
  have left i : f k e i (!(z i)) ∈ bᶜ := by
    rw [Finset.mem_compl]
    simp only [z]
    by_cases m : f k e i false ∈ b
    · simpa only [m,not_true_eq_false,decide_false,Bool.not_false] using (apart k e i).mp m
    · simp [m]
  constructor
  · refine ⟨⟨fun i => ⟨_,right i⟩,?_⟩⟩
    intro i j same
    exact by_contra fun d => distinct k e i j d _ _ (congrArg Subtype.val same)
  · refine ⟨⟨fun i => ⟨_,left i⟩,?_⟩⟩
    intro i j same
    exact by_contra fun d => distinct k e i j d _ _ (congrArg Subtype.val same)

/-- The larger of the two one-way losses controls a signed difference.
    The second difference is bounded on the *unconstrained* data. -/
def loss (n a b c : ℕ) := max (lost n a b) (lost n a c)

def bend (a b c : ℕ) : ℤ := (b : ℤ) - a + (c - (a : ℤ))
def change (a b : ℕ) : ℤ := (b : ℤ) - a

theorem lower (a b : ℕ) : (lost n a b : ℤ) ≤ |change a b| := by
  unfold lost number change
  rw [abs_eq_max_neg]
  omega

theorem upper {a b c : ℕ} (a₁ : a ≤ n) (b₁ : b ≤ n) (c₁ : c ≤ n) :
    |change a b| ≤ (loss n a b c : ℤ) + |bend a b c| := by
  unfold change loss lost number bend
  rw [abs_eq_max_neg,abs_eq_max_neg]
  omega

theorem between {a b c : ℕ} (a₁ : a ≤ n) (b₁ : b ≤ n) (c₁ : c ≤ n) :
    (loss n a b c : ℤ) ≤ max |change a b| |change a c| ∧
    max |change a b| |change a c| ≤ (loss n a b c : ℤ) + |bend a b c| := by
  constructor
  · unfold loss
    exact_mod_cast max_le_max (lower (n := n) a b) (lower (n := n) a c)
  · refine max_le (upper a₁ b₁ c₁) ?_
    have other := upper (b := c) (c := b) a₁ c₁ b₁
    simpa only [loss,bend,max_comm (lost n a c),add_comm ((c : ℤ)-a)] using other

theorem force {a b c : ℕ} (a₁ : a ≤ n) (b₁ : b ≤ n) (c₁ : c ≤ n) {h : ℕ} (big : (h:ℤ)+|bend a b c| < |change a b|) :
    h < lost n a b ∨ h < lost n a c := by
  have u := upper (b:=b) (c:=c) a₁ b₁ c₁
  unfold loss at u
  omega

/-- If at most H pairs are carried to equal *literal* answers,
    all others still consume both outcomes. -/
theorem collisions {a b : Finset (Fin n)} (x : Fin k → Bool → Fin n)
    (full : k = number n a.card)
    (diff : ∀ i j, i ≠ j → ∀ s t, x i s ≠ x j t)
    (bad : Finset (Fin k))
    (good : ∀ i ∉ bad, x i false ∈ b ↔ x i true ∉ b) :
    lost n a.card b.card ≤ bad.card := by
  apply (carry_iff _ _ _).mp
  have select : ∀ j, Different a j → Nonempty (Fin (j-bad.card) ↪ ↥(badᶜ)) := by
    intro j hj
    obtain size := (pairs _ _).mp hj
    apply Function.Embedding.nonempty_of_card_le
    simp only [Fintype.card_fin,Fintype.card_coe,Finset.card_compl]
    omega
  let pick (j) (e : Different a j) := Classical.choice (select j e)
  exact continued (fun j e i => x (pick j e i).val)
    (fun j e i k d => diff _ _ (fun h => d ((pick j e).injective (Subtype.ext h))))
    (fun j e i => good _ (Finset.mem_compl.mp (pick j e i).property))

/-- The actual centre can be either member of a signed comparison. -/
def present (q : Reading) (s : Bool) := if s then q.right else q.left
def nearby (q : Reading) (s : Bool) := present q (!s)

theorem size (q : Reading) (s : Bool) : (present q s).card ≤ q.size := by
  simpa using (present q s).card_le_univ

theorem signed (q : Reading) (s : Bool) (w : ℝ) (h : 0 ≤ w) :
    |LastQuestion.difference q w| =
       w * |(change (present q s).card (nearby q s).card : ℝ)| := by
  rw [LastQuestion.difference,abs_mul,abs_of_nonneg h]
  cases s <;> simp only [change,present,nearby,Bool.not_true,Bool.not_false,
    if_true, Bool.false_eq_true, if_false,Int.cast_sub, Int.cast_natCast]
  exact congrArg (w * ·) (abs_sub_comm _ _)

structure Sides (Q : Bool → Reading) where
  atCentre : Bool → Bool
  share : (present (Q true) (atCentre true)).card = (present (Q false) (atCentre false)).card
  same : (Q true).size = (Q false).size

variable {Q : Bool → Reading}

def Sides.a (d : Sides Q) := (present (Q false) (d.atCentre false)).card
def Sides.b (d : Sides Q) (s : Bool) := (nearby (Q s) (d.atCentre s)).card

def Sides.h (d : Sides Q) (s : Bool) :=
  lost (Q s).size d.a (d.b s)

theorem Sides.one (d : Sides Q) (s : Bool) :
    (present (Q s) (d.atCentre s)).card = d.a := by
  cases s
  · rfl
  · exact d.share

theorem Sides.ask (d : Sides Q) (s : Bool) (j : ℕ) :
    carry (present (Q s) (d.atCentre s)) (nearby (Q s) (d.atCentre s)) j ↔ d.h s ≤ j := by
  rw [carry_iff,d.one]
  rfl

theorem Sides.magnitude (d : Sides Q) (s : Bool) (w : ℝ) (h : 0 ≤ w) :
    |LastQuestion.difference (Q s) w| = w * |(change d.a (d.b s) : ℝ)| := by
  rw [signed _ (d.atCentre s) _ h, d.one]
  rfl

theorem Sides.cap (d : Sides Q) :
    max |change d.a (d.b false)| |change d.a (d.b true)| ≤
      (max (d.h false) (d.h true) : ℕ) + |bend d.a (d.b false) (d.b true)| := by
  have f : d.b true ≤ (Q false).size := by
    rw [← d.same]
    exact size _ _
  have t := between (a:=d.a) (b:=d.b false) (c:=d.b true) (size _ _) (size _ _) f
  unfold Sides.h
  rw [d.same]
  exact t.2

theorem Sides.weighted (d : Sides Q) (w : ℝ) (pos : 0 ≤ w) (s : Bool) :
    |LastQuestion.difference (Q s) w| ≤
    w * (max (d.h false) (d.h true) : ℕ) +
    w * |(bend d.a (d.b false) (d.b true) : ℝ)| := by
  rw [d.magnitude s w pos, ← mul_add]
  apply mul_le_mul_of_nonneg_left _ pos
  have sm : |change d.a (d.b s)| ≤ (max (d.h false) (d.h true) : ℕ) +
      |bend d.a (d.b false) (d.b true)| := by
    cases s
    · exact (le_max_left _ _).trans d.cap
    · exact (le_max_right _ _).trans d.cap
  exact_mod_cast sm

/-- Off-shell accounting on the same physical grid. A change to
    the origin of a link or to one bit of the ordinary measurements
    uses the two rankings in the *original* question. -/
structure Comparison (F : Family) (t : F.Tape) where
  p : LastQuestion.Centres F t
  row : ∀ n c i, Sides (F.question t n c i)
  both : ∀ n c i, p.factor n c i true = p.factor n c i false
  rem : ℕ → ℝ
  small : Tendsto rem atTop (𝓝 0)
  smooth : ∀ n c i, let d := row n c i
                    p.factor n c i false * |(bend d.a (d.b false) (d.b true) : ℝ)| ≤ rem n

variable {F : Family} {t : F.Tape}

def Comparison.deficit (v : Comparison F t) (n : ℕ) (c : Fin (F.extraCopies t n + 1))
    (i : Fin 74) :=
  v.p.factor n c i false * (max ((v.row n c i).h false) ((v.row n c i).h true) : ℕ)

/-- Recover the magnitude of *each* response even though we do
    not identify a positive answer across uses. -/
theorem Comparison.actual (v : Comparison F t) (n c i s) :
    |LastQuestion.difference (F.question t n c i s) (v.p.factor n c i s)| ≤
      v.deficit n c i + v.rem n := by
  have eq : v.p.factor n c i s = v.p.factor n c i false := by
    cases s
    · rfl
    · exact v.both n c i
  rw [eq]
  exact ((v.row n c i).weighted _ (v.p.positive n c i false) s).trans
    (add_le_add_right (v.smooth n c i) _)

theorem Comparison.opposite (v : Comparison F t) (n c i) :
    ∃ s, v.deficit n c i ≤
      |LastQuestion.difference (F.question t n c i s) (v.p.factor n c i s)| := by
  let d := v.row n c i
  let w := v.p.factor n c i false
  have hw : 0 ≤ w := v.p.positive n c i false
  obtain ⟨s,g⟩ : ∃ s, max (d.h false) (d.h true) = d.h s := by
    rcases le_total (d.h false) (d.h true) with l | r
    · exact ⟨true,max_eq_right l⟩
    · exact ⟨false,max_eq_left r⟩
  have same : v.p.factor n c i s = w := by
    cases s
    · rfl
    · exact v.both n c i
  refine ⟨s,?_⟩
  rw [same, d.magnitude s w hw]
  change w * (max (d.h false) (d.h true) : ℕ) ≤ _
  rw [g]
  apply mul_le_mul_of_nonneg_left _ hw
  have l : (d.h s : ℤ) ≤ |change d.a (d.b s)| := lower _ _
  exact_mod_cast l

def Comparison.one (v : Comparison F t) (n : ℕ) (b : ℝ) :=
  ∀ c i, ∃ j, v.p.site n j = v.p.site n c ∧ v.deficit n j i ≤ b

theorem Comparison.all (v : Comparison F t) (n : ℕ) (b : ℝ) (h : v.one n b) (c i s) :
    |LastQuestion.difference (F.question t n c i s) (v.p.factor n c i s)| ≤
      b + v.rem n + 2 * v.p.gap n := by
  obtain ⟨j,e,r⟩ := h c i
  have test := v.actual n j i false
  have p := abs_le.mp (v.p.common n j i false)
  have q := abs_le.mp (v.p.common n c i s)
  rw [e] at p
  linarith

theorem paid (v : Comparison F t) (b : ℕ → ℝ) (zero : Tendsto b atTop (𝓝 0))
    (h : ∀ᶠ n in atTop, v.one n (b n)) : F.stationary t := by
  have small := (tendsto_const_nhds (x := v.p.C) |>.mul
    ((zero.add v.small).add ((tendsto_const_nhds (x := (2:ℝ))).mul v.p.close))).add
       v.p.remainder
  simp only [mul_zero,add_zero] at small
  unfold Family.stationary Family.small
  refine squeeze_zero' (Eventually.of_forall fun _ => by positivity) ?_ small
  filter_upwards [h] with n hn
  exact v.p.norm n _ (v.all n _ hn)

theorem equations (v : Comparison F t) (limits : F.Limits) (work : F.Work)
    (x : F.Field) (toward : F.tends t x) (b : ℕ → ℝ) (zero : Tendsto b atTop (𝓝 0))
    (h : ∀ᶠ n in atTop, v.one n (b n)) : F.solves x :=
  limits.forward _ _ toward (F.recoverSource work _ (paid v b zero h))

/-- Failure requires loss in *every* copy at an affected site.
    The two signs never need to be given consistent names. -/
theorem objection (v : Comparison F t) (limits : F.Limits) (work : F.Work)
    (x : F.Field) (toward : F.tends t x) (b : ℕ → ℝ) (zero : Tendsto b atTop (𝓝 0))
    (no : ¬ F.solves x) :
    ∃ᶠ n in atTop, ∃ j i, ∀ c, v.p.site n c = v.p.site n j → b n < v.deficit n c i := by
  intro h
  apply no
  apply equations v limits work _ toward b zero
  filter_upwards [h] with n hn
  unfold Comparison.one
  push Not at hn
  exact hn

def copies (v : Comparison F t) (n : ℕ) :=
  ∀ c i, ∃ j, v.p.site n j = v.p.site n c ∧
    ∀ s, let q := F.question t n j i s
         let w := (v.row n j i).atCentre s
         carry (present q w) (nearby q w) q.last.card

theorem from_copies (v : Comparison F t) (n : ℕ) (pass : copies v n) :
    v.one n (v.p.tolerance n) := by
  intro c i
  obtain ⟨j,e,h⟩ := pass c i
  refine ⟨j,e,?_⟩
  let d := v.row n j i
  let w := v.p.factor n j i false
  have each (s : Bool) : w * d.h s ≤ v.p.tolerance n := by
    have same : w = v.p.factor n j i s := by
      cases s
      · rfl
      · exact (v.both n j i).symm
    rw [same]
    apply le_trans _ (v.p.terminal n j i s)
    exact mul_le_mul_of_nonneg_left (by exact_mod_cast (d.ask s _).mp (h s))
      (v.p.positive n j i s)
  change w * (max (d.h false) (d.h true) : ℕ) ≤ _
  rcases le_total (d.h false) (d.h true) with l | r
  · rw [max_eq_right l]
    exact each true
  · rw [max_eq_left r]
    exact each false

theorem family (F : Family) (limits : F.Limits) (work : F.Work)
    (data : ∀ t, F.issued t → Comparison F t)
    (issued : ∀ t h, ∀ᶠ n in atTop, copies (data t h) n)
    (build : ∀ t, F.liftCandidate t → F.tests t Reading.possible → F.issued t) :
    F.Conclusion := by
  apply LastQuestion.conclusion F limits work _ build
  intro t h
  let v := data t h
  apply paid v v.p.tolerance v.p.shrinks
  filter_upwards [issued t h] with n hn
  exact from_copies v n hn

end UnnamedAnswers

namespace FullOpposition

variable {X W : Type}

/-- Full name of a working place after a lap, including the request,
    the reply to the request and every borrowed letter. -/
abbrev Same (u : X → X) := {r : X → Bool // ∀ x, r (u x) = r x}

theorem repeated (u : X → X) (r : Same u) (x : X) (j : ℕ) :
    r.val (u^[j] x) = r.val x := by
  induction j with
  | zero => rfl
  | succ j h => rw [Function.iterate_succ_apply', r.property,h]

theorem tell (u : X → X) (back : Function.Involutive u) (x y : X) :
    (∀ r : Same u, r.val x = r.val y) ↔ y = x ∨ y = u x := by
  classical
  constructor
  · intro h
    let r : Same u := ⟨fun z => decide (z = x ∨ z = u x),fun z => by
      have t : u z = x ↔ z = u x :=
        (back.injective.eq_iff (a:=u z) (b:=x)).symm.trans (by rw [back z])
      simp only [back.injective.eq_iff,t,or_comm]⟩
    have yes : r.val y = true := (h r).symm.trans (by simp [r])
    exact of_decide_eq_true yes
  · rintro (rfl | rfl) r
    · rfl
    · exact (r.property _).symm

/- The auxiliary order on the finite names is used *only* to
    count one representative per orbit. -/
section Count

variable [LinearOrder X] (u : X → X)

abbrev Chosen := {x : X // x ≤ u x}

def first (back : Function.Involutive u) (x : X) : Chosen u :=
  ⟨min x (u x), by
     rcases le_total x (u x) with l | r
     · rw [min_eq_left l]
       exact l
     · rw [min_eq_right r,back x]
       exact r⟩

def code (back : Function.Involutive u) : (Same u) ≃ (Chosen u → Bool) where
  toFun r a := r.val a.val
  invFun h := ⟨fun x => h (first u back x), fun x => congrArg h (Subtype.ext (by
    simp only [first,back _,min_comm (u x)]))⟩
  left_inv r := by
    apply Subtype.ext
    ext x
    change r.val (min x (u x)) = r.val x
    rcases le_total x (u x) with l | l
    · rw [min_eq_left l]
    · rw [min_eq_right l, r.property]
  right_inv h := by
    ext x
    apply congrArg h
    exact Subtype.ext (min_eq_left x.property)

variable [Fintype X]
def returns := (Finset.univ.filter fun x => u x = x).card
def count := Fintype.card (Chosen u)

theorem classes (back : Function.Involutive u) :
    2 * count u = Fintype.card X + returns u := by
  have one := Finset.card_filter_add_card_filter_not
    (s:=Finset.univ) (fun x => x ≤ u x)
  have two := Finset.card_filter_add_card_filter_not
    (s:=Finset.univ.filter fun x => x ≤ u x) (fun x => u x = x)
  have eq : ((Finset.univ.filter fun x => x ≤ u x).filter fun x => u x = x) =
            (Finset.univ.filter fun x => u x = x) := by
    ext x
    simp only [Finset.mem_filter, Finset.mem_univ,true_and]
    exact and_iff_right_of_imp fun h => le_of_eq h.symm
  have same : (Finset.univ.filter fun x => ¬ x ≤ u x).card =
      ((Finset.univ.filter fun x => x ≤ u x).filter fun x => ¬ u x = x).card := by
    apply Finset.card_bij (fun x _ => u x)
    · intro x hx
      simp only [Finset.mem_filter,Finset.mem_univ,true_and,not_le] at hx
      simpa only [Finset.mem_filter,Finset.mem_univ,true_and,back x] using
        And.intro hx.le (Ne.symm hx.ne)
    · exact fun _ _ _ _ e => back.injective e
    · intro x hx
      simp only [Finset.mem_filter,Finset.mem_univ,true_and] at hx
      refine ⟨u x,?_,back x⟩
      simpa only [Finset.mem_filter,Finset.mem_univ,true_and,not_le,back x] using
        lt_of_le_of_ne hx.1 (Ne.symm hx.2)
  rw [eq] at two
  rw [same, Finset.card_univ] at one
  unfold count returns Chosen
  rw [Fintype.card_subtype]
  omega

theorem all_answers (back : Function.Involutive u) :
    Nat.card (Same u) = 2 ^ count u := by
  rw [Nat.card_congr (code u back),Nat.card_fun]
  simp [count]

end Count

/-- At a full name x which goes to its opposite y in one use, the
    internal changes can depend on *which* of the two was present. -/
def distinguish (f g : W → W) : Prop :=
  ∃ a b : W → Bool, (∀ w, a w ≠ b w) ∧
    (∀ w, b (f w) = a w) ∧ (∀ w, a (g w) = b w)

def changes (f g : W → W) : Prop :=
  ∃ a : W → Bool, (∀ w, a (f w) = !(a w)) ∧ (∀ w, a (g w) = !(a w))

theorem phase (f g : W → W) : distinguish f g ↔ changes f g := by
  constructor
  · rintro ⟨a,b,d,l,r⟩
    have opp w : b w = !(a w) := by
      have h := d w
      cases e : a w <;> cases v : b w <;> simp [e,v] at h ⊢
    refine ⟨a, fun w => ?_, fun w => (r w).trans (opp w)⟩
    have t := l w
    rw [opp] at t
    rw [← t, Bool.not_not]
  · rintro ⟨a,l,r⟩
    exact ⟨a,fun w => !(a w),by simp,fun w => by simp only [l,Bool.not_not], r⟩

inductive Path (f g : W → W) : W → W → Bool → Prop
  | stay (x : W) : Path f g x x false
  | step (x : W) : Path f g x (f x) true
  | other (x : W) : Path f g x (g x) true
  | back {x y i} : Path f g x y i → Path f g y x i
  | join {x y z i j} : Path f g x y i → Path f g y z j → Path f g x z (i ^^ j)

theorem no_odd (f g : W → W) : changes f g ↔ ∀ w, ¬ Path f g w w true := by
  classical
  constructor
  · rintro ⟨a,l,r⟩
    have along (x y : W) (i : Bool) (p : Path f g x y i) : a y = (a x ^^ i) := by
      induction p with
      | stay => simp
      | step => simp [l]
      | other => simp [r]
      | back _ ih => rw [ih]; simp
      | join _ _ ih ik => rw [ik,ih,Bool.xor_assoc]
    intro w t
    simpa using along _ _ _ t
  intro h
  let fromX (x y : W) : Prop := ∃ i, Path f g x y i
  have ne x : ∃ y, fromX x y := ⟨x,false,.stay x⟩
  let origin x := Classical.choose (ne x)
  have proof x : fromX x (origin x) := Classical.choose_spec (ne x)
  have same {x y : W} {i} (p : Path f g x y i) : origin x = origin y := by
    have eq : fromX x = fromX y := by
      funext z
      apply propext
      constructor
      · rintro ⟨j,t⟩
        exact ⟨_,(.join (.back p) t)⟩
      · rintro ⟨j,t⟩
        exact ⟨_,(.join p t)⟩
    unfold origin
    congr
  let col x := Classical.choose (proof x)
  have lit x : Path f g x (origin x) (col x) := Classical.choose_spec (proof x)
  have diff {x y : W} (p : Path f g x y true) : col y = !(col x) := by
    have a := lit x
    rw [same p] at a
    have q := Path.join (.join p (lit y)) (.back a)
    have z : (true ^^ col y ^^ col x) ≠ true := fun k => h x (k ▸ q)
    cases i : col x <;> cases j : col y <;> simp [i,j] at z ⊢
  exact ⟨col,fun w => diff (.step w),fun w => diff (.other w)⟩

theorem obstruction_at (u : X → X) (move : X → W → W)
    (r : X → W → Bool) (same : ∀ x w, r (u x) (move x w) = r x w)
    (x y : X) (l : u x = y) (q : u y = x)
    (d : ∀ w, r x w ≠ r y w) : ∀ w, ¬ Path (move x) (move y) w w true := by
  apply (no_odd _ _).mp
  apply (phase _ _).mp
  exact ⟨r x,r y,d,by simpa only [l] using same x,by simpa only [q] using same y⟩

variable {I : Type}

abbrev Name (I X : Type) := (I → Bool) × (I → Bool) × X × Bool

def run (t : I → Bool) (f : (I → Bool) → X → Bool) (x : Name I X) : Name I X :=
  (x.1,fun i => x.2.1 i ^^ t i ^^ x.1 i,x.2.2.1,x.2.2.2 ^^ f x.1 x.2.2.1)

def flip [DecidableEq I] (j : I) (z : I → Bool) : I → Bool :=
  fun i => z i ^^ decide (j = i)

def oppose [DecidableEq I] (j : I) (x : Name I X) : Name I X :=
  (x.1,flip j x.2.1,x.2.2)

variable [DecidableEq I] (t : I → Bool) (f : (I → Bool) → X → Bool) (j : I)

omit [DecidableEq I] in
theorem twice : Function.Involutive (run t f) := by
  rintro ⟨s,z,x,b⟩
  simp only [run, Prod.mk.injEq,true_and]
  constructor
  · funext i
    cases z i <;> cases t i <;> cases s i <;> decide
  · simp

theorem one_dissent : run (flip j t) f = oppose j ∘ run t f := by
  ext x
  all_goals simp [run,flip,oppose,Bool.xor_left_comm,Bool.xor_comm]

theorem both_dissent : oppose j ∘ run t f ∘ oppose j = run t f := by
  ext x
  all_goals simp [run,flip,oppose,Bool.xor_left_comm,Bool.xor_comm]

omit [DecidableEq I] in
theorem truthful (x : Name I X) : run t f x = x ↔ x.1 = t ∧ f x.1 x.2.2.1 = false := by
  rcases x with ⟨s,z,x,b⟩
  simp only [run, Prod.mk.injEq,true_and]
  rw [funext_iff,funext_iff (f:=s)]
  apply and_congr
  · exact forall_congr' fun i => by cases z i <;> cases t i <;> cases s i <;> decide
  · cases b <;> cases f s x <;> decide

theorem negated (x : Name I X) : run t f x = oppose j x ↔
    x.1 = flip j t ∧ f x.1 x.2.2.1 = false := by
  rw [← truthful (flip j t) f x,one_dissent,Function.comp_apply]
  have inv : Function.Involutive (oppose (X:=X) j) := by
    rintro ⟨s,z,u,b⟩
    simp [oppose]
    funext i
    simp [flip]
  exact Iff.intro (fun h => by rw [h,inv x]) (fun h => (inv (run t f x)).symm.trans (congrArg _ h))

theorem whole (x : Name I X) :
    (∀ r : Same (run t f), r.val x = r.val (oppose j x)) ↔
       x.1 = flip j t ∧ f x.1 x.2.2.1 = false := by
  rw [tell _ (twice t f),← negated t f j]
  have different : oppose j x ≠ x := by
    intro z
    have e := congrArg (fun y : Name I X => y.2.1 j) z
    simp [oppose,flip] at e
  exact ⟨fun h => (h.resolve_left different).symm,fun h => Or.inr h.symm⟩

/-- Arbitrary translations of complete reusable judgements. It is
    enough that every former *difference* can be used again. -/
def carry (u v : X → X) (w : ℕ) :=
  Nonempty (Same u ↪ (Same v × (Fin w → Bool)))

theorem usable (u v : X → X) (w : ℕ) (r : Same u → Same v)
    (extra : Same u → Fin w → Bool)
    (survives : ∀ a b : Same u, r a = r b → extra a = extra b →
      ∀ x, a.val x = b.val x) : carry u v w := by
  refine ⟨⟨fun a => (r a,extra a),?_⟩⟩
  intro a b h
  exact Subtype.ext (funext (survives a b (congrArg Prod.fst h) (congrArg Prod.snd h)))

theorem capacity [Fintype X] [LinearOrder X] (u v : X → X)
    (a : Function.Involutive u) (b : Function.Involutive v) (w : ℕ) :
    carry u v w ↔ returns u ≤ returns v + 2*w := by
  classical
  have e : carry u v w ↔ Nat.card (Same u) ≤ Nat.card (Same v × (Fin w → Bool)) := by
    rw [Nat.card_eq_fintype_card,Nat.card_eq_fintype_card]
    exact ⟨fun ⟨f⟩ => Fintype.card_le_of_embedding f,Function.Embedding.nonempty_of_card_le⟩
  rw [e, Nat.card_prod, all_answers _ a,all_answers _ b,Nat.card_fun]
  simp only [Nat.card_eq_fintype_card, Fintype.card_fin, Fintype.card_bool]
  rw [← pow_add,Nat.pow_le_pow_iff_right (by decide)]
  have h := classes u a
  have k := classes v b
  omega

open UnnamedAnswers

/-- Same two uses on all names, including the names on which the
    trial is declined. Only the *difference* of the returns is needed.
    Here it is the (Sk26,43kh) count, before the change of units. -/
structure Whole (q : Reading) (origin : Bool) where
  size : ℕ
  use : Fin size → Fin size
  other : Fin size → Fin size
  first : Function.Involutive use
  opposite : Function.Involutive other
  account : returns use + 16 * (nearby q origin).card =
    returns other + 16 * (present q origin).card

variable {q : Reading} {o : Bool}

theorem Whole.single (r : Whole q o) (w : ℕ) :
    carry r.use r.other w ↔ 8 * (present q o).card ≤ 8 * (nearby q o).card + w := by
  rw [capacity _ _ r.first r.opposite]
  have exactCount := r.account
  omega

theorem Whole.other_direction (r : Whole q o) (w : ℕ) :
    carry r.other r.use w ↔ 8 * (nearby q o).card ≤ 8 * (present q o).card + w := by
  rw [capacity _ _ r.opposite r.first]
  have exactCount := r.account
  omega

theorem Whole.two (r : Whole q o) :
    (carry r.use r.other (8*q.last.card) ∧ carry r.other r.use (8*q.last.card)) ↔
      q.bound := by
  rw [r.single,r.other_direction]
  cases o <;> simp only [nearby,present,Bool.not_false,Bool.not_true,
    Bool.false_eq_true,if_true,if_false,Reading.bound] <;> omega

variable {Q : Bool → Reading}
def one (d : Sides Q) (s : Bool) :=
  ∃ p : Whole (Q s) (d.atCentre s), carry p.use p.other (8*(Q s).last.card)

theorem single (d : Sides Q) (s : Bool) (h : one d s) :
    d.a ≤ d.b s + (Q s).last.card := by
  obtain ⟨r,t⟩ := h
  rw [r.single,d.one] at t
  unfold Sides.b
  omega

/-- No backward translation. The very same comparison is available
    on the two sides at the same centre. -/
theorem both (d : Sides Q) (h : ∀ s, one d s) (s : Bool) :
    |change d.a (d.b s)| ≤
       ((max (Q false).last.card (Q true).last.card : ℕ) : ℤ) +
       |bend d.a (d.b false) (d.b true)| := by
  have l := single d false (h false)
  have r := single d true (h true)
  unfold bend change
  rw [abs_eq_max_neg,abs_eq_max_neg]
  cases s <;> omega

variable {F : Family} {t : F.Tape}

/-- The two actual operations at every submitted address go into the
    data. The physical account and the off-shell estimates are retained. -/
structure Actual (F : Family) (t : F.Tape) where
  v : Comparison F t
  blocks : ∀ n c i s, Whole (F.question t n c i s) ((v.row n c i).atCentre s)

def ready (a : Actual F t) (n : ℕ) :=
  ∀ c i, ∃ j, a.v.p.site n j = a.v.p.site n c ∧
    ∀ s, let p := a.blocks n j i s
         carry p.use p.other (8*(F.question t n j i s).last.card)

theorem upper (a : Actual F t) (n : ℕ) (edge : ready a n) :
    a.v.one n (a.v.p.tolerance n + a.v.rem n) := by
  intro c i
  obtain ⟨j,e,h⟩ := edge c i
  let d := a.v.row n j i
  let w := a.v.p.factor n j i false
  have pos : 0 ≤ w := a.v.p.positive n j i false
  obtain ⟨s,k⟩ := a.v.opposite n j i
  have sw (u : Bool) : a.v.p.factor n j i u = w := by
    cases u
    · rfl
    · exact a.v.both n j i
  rw [sw,d.magnitude s w pos] at k
  let last (u) := (F.question t n j i u).last.card
  have fin (u) : w * last u ≤ a.v.p.tolerance n := by
    rw [← sw u]
    exact a.v.p.terminal n j i u
  have hi : w * (max (last false) (last true) : ℕ) ≤ a.v.p.tolerance n := by
    rcases le_total (last false) (last true) with l|r
    · rw [max_eq_right l]
      exact fin true
    · rw [max_eq_left r]
      exact fin false
  have span : |(change d.a (d.b s) : ℝ)| ≤
      (max (last false) (last true) : ℕ) + |(bend d.a (d.b false) (d.b true) : ℝ)| := by
    have l := both d (fun u => ⟨a.blocks n j i u,h u⟩) s
    exact_mod_cast l
  refine ⟨j,e,k.trans ?_⟩
  apply le_trans (mul_le_mul_of_nonneg_left span pos)
  rw [mul_add]
  exact add_le_add hi (a.v.smooth n j i)

/-- The forward proof consumes no selected Admission.required.
    Neither the backward construction nor the off-shell price is dropped. -/
theorem family (F : Family) (limits : F.Limits) (work : F.Work)
    (data : ∀ t, F.issued t → Actual F t)
    (issued : ∀ t h, ∀ᶠ n in atTop, ready (data t h) n)
    (build : ∀ t, F.liftCandidate t → F.tests t Reading.possible → F.issued t) :
    F.Conclusion := by
  apply LastQuestion.conclusion F limits work _ build
  intro t ht
  let a := data t ht
  apply UnnamedAnswers.paid a.v (fun n => a.v.p.tolerance n + a.v.rem n)
    (by simpa using (a.v.p.shrinks.add a.v.small))
  filter_upwards [issued t ht] with n hn
  exact upper a n hn

theorem obstruction (a : Actual F t) (limits : F.Limits) (work : F.Work)
    (x : F.Field) (toward : F.tends t x) (fails : ¬ F.solves x) :
    ∃ᶠ n in atTop, ∃ j i, ∀ c, a.v.p.site n c = a.v.p.site n j →
        ∃ s, let p := a.blocks n c i s
             ¬ carry p.use p.other (8*(F.question t n c i s).last.card) := by
  intro h
  apply fails
  apply UnnamedAnswers.equations a.v limits work _ toward
    (fun n => a.v.p.tolerance n + a.v.rem n)
    (by simpa using (a.v.p.shrinks.add a.v.small))
  filter_upwards [h] with n hn
  apply upper
  unfold ready
  dsimp only at hn
  push Not at hn
  exact hn

/-- Compare two old facts after any presentation, not necessarily
    surjective, even if different pairs are distinguished in different
    ways. The old method need only cover one occurrence of each fact. -/
theorem separate [LinearOrder X] [Fintype X] (u v : X → X)
    (a : Function.Involutive u) (b : Function.Involutive v)
    (f : X → X) (except : Finset (Chosen u))
    (h : ∀ x ∉ except, ∀ y ∉ except, x ≠ y →
      ∃ t : Same v, t.val (f x.val) ≠ t.val (f y.val)) :
    carry u v except.card := by
  let k : ↥(exceptᶜ) → Chosen v := fun i => first v b (f i.val.val)
  have uniq : Function.Injective k := by
    intro x y e
    apply Subtype.ext
    by_contra z
    obtain ⟨t,tellv⟩ := h _ (Finset.mem_compl.mp x.property) _
       (Finset.mem_compl.mp y.property) z
    apply tellv
    have same x : (code v b t) (first v b x) = t.val x := by
      change t.val (min x (v x)) = t.val x
      rcases le_total x (v x) with l|r
      · rw [min_eq_left l]
      · rw [min_eq_right r,t.property]
    exact (same _).symm.trans ((congrArg (code v b t) e).trans (same _))
  have small := Fintype.card_le_of_injective k uniq
  rw [Fintype.card_coe, Finset.card_compl] at small
  have len := classes u a
  have endLen := classes v b
  rw [capacity _ _ a b]
  unfold count at len endLen
  omega

end FullOpposition

namespace Essential
open FullOpposition

variable {X : Type}

structure Turn (X : Type) where
  u : X → X
  t : X → X
  back : Function.Involutive u
  opp : Function.Involutive t
  free : ∀ x, t x ≠ x
  same : ∀ x, u (t x) = t (u x)

variable (p : Turn X)

def revised : Turn X where
  u := p.t ∘ p.u
  t := p.t
  back x := by simp [p.same,p.opp _,p.back _]
  opp := p.opp
  free := p.free
  same x := by simp [p.same,p.opp _]

/-- A question used on the record, did challenging this one
    argument affect the answer? -/
def matters (r : Same p.u) (x : X) := r.val x ^^ r.val (p.t x)

theorem independent (r : Same p.u) (x : X) :
    matters p r (p.u x) = matters p r x ∧ matters p r (p.t x) = matters p r x ∧
    matters p r ((revised p).u x) = matters p r x := by
  simp only [matters, revised,Function.comp_apply, ← p.same, p.opp _,r.property]
  simp [Bool.xor_comm]

theorem changed (r : Same p.u) (x : X) :
    r.val ((revised p).u x) = (r.val x ^^ matters p r x) := by
  simp [revised,matters,← p.same,r.property]

theorem possible (x : X) :
    (∃ r : Same p.u, matters p r x = true) ↔ (revised p).u x ≠ x := by
  have t : (revised p).u x = x ↔ p.t x = p.u x := by
    change p.t (p.u x) = x ↔ _
    rw [← p.opp.injective.eq_iff (a:=p.t (p.u x)) (b:=x),p.opp _,eq_comm]
  have eq := tell p.u p.back x (p.t x)
  rw [or_iff_right (p.free _)] at eq
  rw [ne_eq,t,← eq]
  push Not
  simp [matters]

section Single
variable [LinearOrder X]

def lower (x : X) := min x (p.u x)
theorem lower_back (x : X) : lower p (p.u x) = lower p x := by
  simp only [lower, p.back _, min_comm (p.u x)]

def use : Same p.u :=
  ⟨fun x => decide (lower p x < lower p (p.t x)),
    fun x => by simp only [← p.same,lower_back]⟩

theorem witness (x : X) : matters p (use p) x = true ↔ (revised p).u x ≠ x := by
  constructor
  · intro h
    exact (possible p x).mp ⟨use p,h⟩
  intro h
  obtain ⟨r,d⟩ := (possible p x).mpr h
  have apart : lower p x ≠ lower p (p.t x) := by
    have val (y) : r.val (lower p y) = r.val y := by
      unfold lower
      rcases le_total y (p.u y) with l | l
      · rw [min_eq_left l]
      · rw [min_eq_right l,r.property]
    intro z
    have e := (val x).symm.trans ((congrArg r.val z).trans (val _))
    simp [matters,e] at d
  simp only [matters,use,p.opp x]
  rcases lt_or_gt_of_ne apart with l | l
  · simp [l,not_lt_of_ge l.le]
  · simp [l,not_lt_of_ge l.le]

theorem once (r : Same p.u) (x : X) (h : r.val x ≠ r.val (p.t x)) :
    (use p).val x ≠ (use p).val (p.t x) := by
  have s := (witness p x).mpr ((possible p x).mp ⟨r,by simp [matters,h]⟩)
  simpa [matters] using s

/-- Retain the *place* where a supposition matters, with no
    orientation, outcomes or algorithm for its proof. -/
abbrev Ground (p : Turn X) := {h : X → Bool //
    (∀ x, h (p.u x) = h x) ∧ ∀ x, h (p.t x) = h x}

abbrev Support (p : Turn X) := {d : Ground p //
    ∀ x, (revised p).u x = x → d.val x = false}

def mark (r : Same p.u) : Support p :=
  ⟨⟨matters p r, fun x => (independent p r x).1,fun x => (independent p r x).2.1⟩,
    fun x e => Bool.eq_false_iff.mpr (fun d => (possible p x).mp ⟨r,d⟩ e)⟩

def neutral (r : Same p.u) : Ground p := by
  let l := fun x => r.val x ^^ (matters p r x && (use p).val x)
  refine ⟨l,fun x => ?_,fun x => ?_⟩
  · simp only [l,r.property,(independent p r x).1,(use p).property]
  · simp only [l,(independent p r x).2.1]
    by_cases h : r.val x = r.val (p.t x)
    · simp [matters,h]
    have z := once p r x h
    simp only [matters]
    revert h z
    cases r.val x <;> cases r.val (p.t x) <;>
      cases (use p).val x <;> cases (use p).val (p.t x) <;> decide

def restore (g : Ground p) (d : Support p) : Same p.u :=
  ⟨fun x => g.val x ^^ (d.val.val x && (use p).val x),
    fun x => by simp only [g.property.1,d.val.property.1,(use p).property]⟩

theorem reconstruct (r : Same p.u) : restore p (neutral p r) (mark p r) = r := by
  apply Subtype.ext
  funext x
  simp [restore,neutral,mark]

theorem every (g : Ground p) (d : Support p) : mark p (restore p g d) = d := by
  apply Subtype.ext
  apply Subtype.ext
  funext x
  change matters p (restore p g d) x = d.val.val x
  by_cases l : d.val.val x = false
  · simp [matters,restore,g.property.2,d.val.property.2,l]
  have h : matters p (use p) x = true :=
    (witness p x).mpr (fun k => l (d.property x k))
  rw [matters] at h
  have t := Bool.eq_true_of_not_eq_false l
  simp only [matters, restore, g.property.2,d.val.property.2,t, Bool.true_and]
  revert h
  cases g.val x <;> cases (use p).val x <;> cases (use p).val (p.t x) <;> decide

def splitAll : Same p.u ≃ Ground p × Support p where
  toFun r := (neutral p r,mark p r)
  invFun r := restore p r.1 r.2
  left_inv r := reconstruct p r
  right_inv k := by
    rcases k with ⟨g,d⟩
    refine Prod.ext ?_ (every p g d)
    apply Subtype.ext
    funext x
    change ((restore p g d).val x ^^ (matters p (restore p g d) x && (use p).val x))
      = g.val x
    have eq : matters p (restore p g d) x = d.val.val x :=
      congrArg (fun t : Support p => t.val.val x) (every p g d)
    rw [eq]
    simp [restore]

end Single

/-- A common fact remains common with just one sign changed. -/
def groundEquiv : Ground p ≃ Ground (revised p) where
  toFun g := ⟨g.val, fun x => (g.property.2 _).trans (g.property.1 x), g.property.2⟩
  invFun g := ⟨g.val, fun x => (g.property.2 _).symm.trans (g.property.1 x), g.property.2⟩
  left_inv _ := rfl
  right_inv _ := rfl

def useOnly (w : ℕ) :=
  Nonempty (Support p ↪ (Support (revised p) × (Fin w → Bool)))

theorem translation [LinearOrder X] (w : ℕ) (h : useOnly p w) :
    FullOpposition.carry p.u (revised p).u w := by
  obtain ⟨m⟩ := h
  let f (r : Same p.u) := ((splitAll (revised p)).symm (groundEquiv p (neutral p r), (m (mark p r)).1),
    (m (mark p r)).2)
  refine ⟨⟨f,?_⟩⟩
  intro r s eq
  have first := congrArg (fun t => splitAll (revised p) t.1) eq
  simp only [f,Equiv.apply_symm_apply] at first
  have endEq := congrArg Prod.snd eq
  apply (splitAll p).injective
  exact Prod.ext ((groundEquiv p).injective (congrArg Prod.fst first))
    (m.injective (Prod.ext (congrArg Prod.snd first) endEq))
section Renewal
variable {Y : Type}

/-- Two actions on the new records. Any internal history yielding
    different cases is included in Y. No reversibility or commutation
    of the actions is used for this implication. -/
def reusable (v w : Y → Y) (y : Y) :=
  ∃ a : Same v, a.val y ≠ a.val (w y)

theorem apart {v w : Y → Y} {y : Y} (h : reusable v w y) : v y ≠ w y := by
  rintro e
  obtain ⟨a,k⟩ := h
  exact k (by rw [← e,a.property])

theorem again (v w : Y → Y) (b : Function.Involutive v)
    (free : ∀ y, w y ≠ y) (y : Y) :
    reusable v w y ↔ v y ≠ w y := by
  refine ⟨apart,fun h => ?_⟩
  by_contra no
  apply h
  apply Eq.symm
  apply Or.resolve_left ((tell v b y (w y)).mp _) (free _)
  exact fun r => by_contra (fun n => no ⟨r,n⟩)

variable [Fintype X] [LinearOrder X] [Fintype Y] [DecidableEq Y]

def meet (v w : Y → Y) := (Finset.univ.filter (fun y => v y = w y)).card

theorem twiceAt (v : Y → Y) (w : Y ≃ Y) :
    meet v w = (Finset.univ.filter (fun y => w.symm (v y) = y)).card := by
  simp only [meet, Equiv.symm_apply_eq]

/-- It suffices to retain each previous use of the *one* proof, with
    any renewed proof, even one chosen separately at each argument. -/
def renew (v w : Y → Y) (l : ℕ) : Prop :=
  ∃ (f : X → Y) (miss : Finset X), miss.card ≤ l ∧
    Set.InjOn f {x | matters p (use p) x = true ∧ x ∉ miss} ∧
    ∀ x, matters p (use p) x = true → x ∉ miss → reusable v w (f x)

theorem loss (v w : Y → Y) (l : ℕ) (h : renew p v w l) :
    Fintype.card X + meet v w ≤ Fintype.card Y + returns (revised p).u + l := by
  obtain ⟨f,m,d,i,j⟩ := h
  let s := Finset.univ.filter (fun x => ¬(revised p).u x = x)
  let t := Finset.univ.filter (fun y => ¬v y = w y)
  have live (x : X) (h : x ∈ s \ m) : matters p (use p) x = true ∧ x ∉ m := by
    simpa only [s,Finset.mem_sdiff,Finset.mem_filter,Finset.mem_univ,true_and,
      witness,ne_eq] using h
  have ok : (s \ m).card ≤ t.card := by
    apply Finset.card_le_card_of_injOn f
    · intro x hx
      have ⟨a,b⟩ := live x hx
      exact Finset.mem_filter.mpr ⟨Finset.mem_univ _,apart (j x a b)⟩
    · exact fun x hx y hy => i (live x hx) (live y hy)
  have drop := Finset.le_card_sdiff m s
  have a : returns (revised p).u + s.card = Fintype.card X := by
    rw [← Finset.card_univ]
    exact Finset.card_filter_add_card_filter_not _
  have b : meet v w + t.card = Fintype.card Y := by
    rw [← Finset.card_univ]
    exact Finset.card_filter_add_card_filter_not _
  omega

end Renewal

/- Count the restoration on the actual assigned arguments, without
    bounding the total memory, or requiring an injection into it. -/
section Original
variable {Y : Type} [Fintype X] [LinearOrder X] [DecidableEq Y]

def coincide (v w : Y → Y) (f : X → Y) :=
  (Finset.univ.filter (fun x => v (f x) = w (f x))).card

def missed (v w : Y → Y) (f : X → Y) (l : ℕ) :=
  ∃ miss : Finset X, miss.card ≤ l ∧ ∀ x, matters p (use p) x = true →
    x ∉ miss → reusable v w (f x)

theorem direct (v w : Y → Y) (f : X → Y) (l : ℕ) (h : missed p v w f l) :
    coincide v w f ≤ returns (revised p).u + l := by
  obtain ⟨m,d,j⟩ := h
  let s := Finset.univ.filter (fun x => v (f x) = w (f x))
  let u := Finset.univ.filter (fun x => (revised p).u x = x)
  have sub : s ⊆ u ∪ m := by
    intro x hx
    have e := (Finset.mem_filter.mp hx).2
    rw [Finset.mem_union]
    by_cases hm : x ∈ m
    · exact Or.inr hm
    refine Or.inl (Finset.mem_filter.mpr ⟨Finset.mem_univ _,?_⟩)
    exact by_contra fun a => apart (j x ((witness p x).mpr a) hm) e
  exact (Finset.card_le_card sub).trans
    ((Finset.card_union_le u m).trans (Nat.add_le_add_left d _))

omit [Fintype X] in
/-- Matching the active arguments by the identity usually does not
    work even at zero response. A return of the first action is a
    forced disagreement of the two readings. -/
theorem identity_loss (x : X) (h : p.u x = x) :
    matters p (use p) x = true ∧ ¬reusable (revised p).u p.t x := by
  have eq : (revised p).u x = p.t x := by simp [revised,h]
  exact ⟨(witness p x).mpr (eq.symm ▸ p.free x),fun l => apart l eq⟩

end Original

variable {q : Reading} {o : Bool}

structure Trial (r : Whole q o) where
  t : Fin r.size → Fin r.size
  opp : Function.Involutive t
  free : ∀ x, t x ≠ x
  same : ∀ x, r.use (t x) = t (r.use x)
  other : r.other = t ∘ r.use

def Trial.base {r : Whole q o} (b : Trial r) : Turn (Fin r.size) :=
  ⟨r.use,b.t,r.first,b.opp,b.free,b.same⟩

theorem Trial.back {r : Whole q o} (b : Trial r) : meet r.other b.t = returns r.use := by
  simp only [meet,FullOpposition.returns,b.other,Function.comp_apply,b.opp.injective.eq_iff]

/-- The count is on the complete records including auxiliaries.
    No map on raw names, and no preservation of a designated reading,
    enters the test of the return v y = w y. -/
def finite (r : Whole q o) : Prop :=
  ∃ (b : Trial r) (m l : ℕ) (v w : Fin m → Fin m),
    renew b.base v w l ∧
    m + returns r.use + l ≤ r.size + meet v w + 16*q.last.card

theorem bounded (r : Whole q o) (h : finite r) :
    carry r.use r.other (8*q.last.card) := by
  rw [capacity _ _ r.first r.opposite]
  obtain ⟨b,m,l,v,w,t,z⟩ := h
  have c := loss b.base v w l t
  rw [Fintype.card_fin,Fintype.card_fin,
      show (revised b.base).u = r.other from b.other.symm] at c
  omega

theorem sameNames (r : Whole q o) (b : Trial r)
    (h : renew b.base r.other b.t (16*q.last.card)) :
    finite r := by
  refine ⟨b,r.size,_,r.other,b.t,h,?_⟩
  rw [b.back]

theorem restoring {Y : Type} [DecidableEq Y] (r : Whole q o) (b : Trial r)
    (v w : Y → Y) (f : Fin r.size → Y) (l : ℕ) (h : missed b.base v w f l)
    (back : returns r.use + l ≤ coincide v w f + 16*q.last.card) :
    carry r.use r.other (8*q.last.card) := by
  rw [capacity _ _ r.first r.opposite]
  have eq := direct b.base v w f l h
  rw [show (revised b.base).u = r.other from b.other.symm] at eq
  omega

/-- Allow even an infinite set of histories. Count the second
    comparison only on the same initial assignments as the first. -/
def maintained (r : Whole q o) : Prop :=
  finite r ∨ ∃ (b : Trial r) (Y : Type) (d : DecidableEq Y) (v w : Y → Y)
    (f : Fin r.size → Y) (l : ℕ),
    missed b.base v w f l ∧
    returns r.use + l ≤ @coincide _ _ _ d v w f + 16*q.last.card

theorem retained (r : Whole q o) (h : maintained r) :
    carry r.use r.other (8*q.last.card) := by
  rcases h with h|⟨b,Y,d,v,w,f,l,h,k⟩
  · exact bounded r h
  letI := d
  exact restoring r b v w f l h k

variable {F : Family} {t : F.Tape}

def onBoth (a : Actual F t) (n : ℕ) :=
  ∀ c i, ∃ j, a.v.p.site n j = a.v.p.site n c ∧
    ∀ s, maintained (a.blocks n j i s)

theorem enough (a : Actual F t) (n : ℕ) (h : onBoth a n) : ready a n := by
  intro c i
  obtain ⟨j,e,s⟩ := h c i
  exact ⟨j,e,fun u => retained _ (s u)⟩

theorem family (F : Family) (limits : F.Limits) (work : F.Work)
    (data : ∀ t, F.issued t → Actual F t)
    (issued : ∀ t h, ∀ᶠ n in atTop, onBoth (data t h) n)
    (build : ∀ t, F.liftCandidate t → F.tests t Reading.possible → F.issued t) :
    F.Conclusion := by
  apply FullOpposition.family F limits work data _ build
  intro t h
  filter_upwards [issued t h] with n hy
  exact enough (data t h) n hy

theorem obstruction (a : Actual F t) (limits : F.Limits) (work : F.Work)
    (x : F.Field) (toward : F.tends t x) (fails : ¬ F.solves x) :
    ∃ᶠ n in atTop, ∃ j i, ∀ c, a.v.p.site n c = a.v.p.site n j →
        ∃ s, ¬ maintained (a.blocks n c i s) := by
  apply (FullOpposition.obstruction a limits work x toward fails).mono
  rintro n ⟨j,i,l⟩
  refine ⟨j,i,fun c d => ?_⟩
  obtain ⟨s,p⟩ := l c d
  exact ⟨s,fun h => p (retained _ h)⟩

/- Under a change of presentation that distributes the secondary
    comparison over all the old names, there are only two possible
    sources for the *signed* difference. -/
section Balance
variable [Fintype X] [LinearOrder X]

def gone (f : X ≃ X) :=
  (Finset.univ.filter fun x => matters p (use p) x = true ∧ p.u (f x) = f x).card

def newUse (f : X ≃ X) :=
  (Finset.univ.filter fun x => (revised p).u x = x ∧ p.u (f x) ≠ f x).card

theorem balance (f : X ≃ X) :
    returns p.u + newUse p f = returns (revised p).u + gone p f := by
  let left (x) := (revised p).u x = x
  let right (x) := p.u (f x) = f x
  have l := Finset.card_filter_add_card_filter_not (s:=Finset.univ.filter left) right
  have r := Finset.card_filter_add_card_filter_not (s:=Finset.univ.filter right) left
  have order : ((Finset.univ.filter right).filter left) =
      ((Finset.univ.filter left).filter right) := by
    ext x
    simp [and_comm]
  have e : (Finset.univ.filter right).card = returns p.u := by
    apply Finset.card_bij (fun x _ => f x)
    · intro x h
      exact Finset.mem_filter.mpr ⟨Finset.mem_univ _,(Finset.mem_filter.mp h).2⟩
    · exact fun _ _ _ _ h => f.injective h
    · intro x h
      exact ⟨f.symm x, by simpa [right] using h,f.apply_symm_apply x⟩
  rw [order, e] at r
  have a : newUse p f = ((Finset.univ.filter left).filter fun x => ¬right x).card := by
    simp [newUse,Finset.filter_filter, left, right]
  have b : gone p f = ((Finset.univ.filter right).filter fun x => ¬left x).card := by
    simp [gone,Finset.filter_filter,left,right,witness,and_comm]
  rw [a,b,show returns (revised p).u = (Finset.univ.filter left).card from rfl]
  omega

/-- A mere identification of raw places produces a loss at *every*
    old fixed point, whatever the equations. -/
theorem fixed (f : X ≃ X) (e : ∀ x, p.u (f x) = f x ↔ p.u x = x) :
    gone p f = returns p.u := by
  unfold gone FullOpposition.returns
  congr 1
  ext x
  simp only [Finset.mem_filter,Finset.mem_univ,true_and,e]
  exact and_iff_right_of_imp fun h => (identity_loss p x h).1

end Balance

end Essential

namespace SharedReason
open Discharge

variable {H Y : Type}

/-- H can be a set of *available* future uses of any size. Agreement
    at even one fixed verdict rules out a mere simultaneous reversal. -/
structure Answers (H : Type) where
  same : Bool → H
  deny : H → H
  left : H → Bool
  right : H → Bool
  first : ∀ b, left (same b) = b
  second : ∀ b, right (same b) = b
  l : ∀ h, left (deny h) = !(left h)
  r : ∀ h, right (deny h) = !(right h)

def whole (u v : H → Bool) : Prop :=
  ∀ i j, ∃ h, u h = i ∧ v h = j

def follows (u : H → Bool) (f : H → Y) : Prop :=
  ∀ h k, u h = u k → f h = f k

def changes (f : H → Y) : Prop := ∃ h k, f h ≠ f k

def common (u v : H → Bool) :=
  ∃ f : H → Bool, changes f ∧ follows u f ∧ follows v f

theorem cross {u v : H → Bool} (all : whole u v) {f : H → Y}
    (l : follows u f) (r : follows v f) (h k : H) : f h = f k := by
  obtain ⟨g,a,b⟩ := all (u h) (v k)
  exact (l h g a.symm).trans (r g k b)

theorem square (s : Answers H) (d : s.left ≠ s.right) :
    whole s.left s.right := by
  obtain ⟨h,a⟩ := Function.ne_iff.mp d
  intro i j
  by_cases e : i = j
  · exact ⟨s.same i,s.first i,(s.second i).trans e⟩
  by_cases c : s.left h = i
  · refine ⟨h,c,?_⟩
    revert a e c
    cases s.left h <;> cases s.right h <;> cases i <;> cases j <;> decide
  refine ⟨s.deny h,?_⟩
  rw [s.l,s.r]
  revert a e c
  cases s.left h <;> cases s.right h <;> cases i <;> cases j <;> decide

theorem required (s : Answers H) {f : H → Y} (d : changes f)
    (l : follows s.left f) (r : follows s.right f) :
    s.left = s.right := by
  by_contra n
  obtain ⟨h,k,a⟩ := d
  exact a (cross (square s n) l r h k)

theorem one (s : Answers H) : common s.left s.right ↔ s.left = s.right := by
  constructor
  · rintro ⟨f,d,l,r⟩
    exact required s d l r
  intro e
  exact ⟨s.left,⟨s.same false,s.same true,by simp [s.first]⟩,
    fun _ _ d => d,by rw [e];exact fun _ _ d => d⟩

/-- If a retained fact uses extra data on the right, inspect the
    right input at *either* fixed value. Different values on the left
    must then be separated by the extra data alone. -/
theorem extra {u v : H → Bool} {z : H → Y} (all : whole u v)
    (correct : ∀ h k, z h = z k → v h = v k → u h = u k)
    (t : Bool) :
    ∃ h k, v h = t ∧ v k = t ∧ u h ≠ u k ∧ z h ≠ z k := by
  obtain ⟨h,a,b⟩ := all false t
  obtain ⟨k,c,d⟩ := all true t
  have e : u h ≠ u k := by simp [a,c]
  exact ⟨h,k,b,d,e,fun n => e (correct h k n (b.trans d.symm))⟩

/-- Two branches inside one already named proof. -/
def ask (m : Bool) (h : Branches) := h m
def pair (b c : Bool) : Answers Branches :=
  ⟨fixed,deny,ask b,ask c,fun _ => rfl,fun _ => rfl,fun _ => rfl,fun _ => rfl⟩

theorem fixedUse (b c : Bool) :
    common (ask b) (ask c) ↔ b = c := by
  change common (pair b c).left (pair b c).right ↔ _
  rw [one]
  exact ⟨fun h => congrFun h id, fun e => by subst c;rfl⟩

def holds (b : Bool) (f : Branches → Y) :=
  ∀ h, f (mark b h) = f h

theorem bothWays (b : Bool) (f : Branches → Y) :
    holds b f ↔ follows (ask b) f := by
  refine ⟨fun t h k a => ?_,fun t h => t _ _ (by simp [ask,mark])⟩
  by_cases z : h = k
  · rw [z]
  have e := (mark_unique b k h).mpr ⟨a,z⟩
  rw [e,t]

def survives (b c : Bool) := ∃ f : Branches → Bool, changes f ∧ holds b f ∧ holds c f

theorem two (b c : Bool) : survives b c ↔ b = c := by
  rw [← fixedUse]
  simp only [survives,common,bothWays]

/-- Compare the *unordered* pair of two incoming proofs.
    Forget even which one was the conditional proof. -/
def alternatives (b : Bool) (h : Branches) : Set Branches :=
  {k | h = k ∨ mark b h = k}

theorem unlabelled (b : Bool) (h k : Branches) :
    alternatives b h = alternatives b k ↔ h b = k b := by
  constructor
  · intro e
    have m : k ∈ alternatives b h := by rw [e];exact .inl rfl
    rcases m with rfl|e
    · rfl
    rw [← e]
    simp [mark]
  intro e
  by_cases hk : k = h
  · rw [hk]
  have p := (mark_unique b h k).mpr ⟨e.symm,hk⟩
  rw [p]
  ext x
  simp only [alternatives,Set.mem_setOf_eq,mark_involutive b h,or_comm]

def affirmed (F : Branches → Y) := ∀ h, F h ≠ F (deny h)

def test (a : Bool) := if a then deny id else (id : Branches)

theorem opposites (F : Branches → Y) (diff : affirmed F)
    (b c i j : Bool)
    (l : F (test i) = F (fixed (test i b)))
    (r : F (test j) = F (fixed (test j c))) : b = c := by
  have a : F (fixed false) ≠ F (fixed true) := diff (fixed false)
  have d : F (test false) ≠ F (test true) := diff id
  revert l r
  cases i <;> cases j <;> cases b <;> cases c <;>
    simp only [test, deny, id_eq, if_true,Bool.not_false,Bool.not_true] at * <;>
    grind

/-- Keeping any varying fact on three of the four actual contractions
    suffices. The omitted one can be on either side, in either order. -/
theorem three (F : Branches → Y) (d : changes F) (b c : Bool)
    (l : holds b F)
    (i : Bool) (r : F (test i) = F (fixed (test i c))) : b = c := by
  by_contra bc
  have t := (bothWays b F).mp l
  have k (h : Branches) : F h = F (fixed (h b)) := t _ _ rfl
  have eq := (k (test i)).symm.trans r
  have a : F (fixed false) = F (fixed true) := by
    revert eq bc
    cases b <;> cases c <;> cases i <;> simp [test,deny] <;> grind
  obtain ⟨h,x,hx⟩ := d
  apply hx
  rw [k h,k x]
  cases h b <;> cases x b <;> simp [a]

/- Reconstruct the literal selection at either end of a single
    actual application. Each of the four records occurs on entry. -/
open SameArgument
variable {A : Type}

def input (m : Bool) (p : A × A) (h : Branches) := opening m (p,h)

theorem coming (m : Bool) (B : A × A → Bool) (p : A × A) (h : Branches) :
    opening m (input m p h) = (p,h) ∧
    step m B (input m p h) = input m p (mark (B p) h) := by
  simp [input,step,swap_twice,applyAt]

theorem origin {a c : A} (diff : a ≠ c)
    (m : Bool) (h k : Branches) :
    (input m (a,c) h).1.1 = (input m (a,c) k).1.1 ↔ h m = k m := by
  cases e : h m <;> cases i : k m <;>
    simp [input,opening,exchange,pass,e,i,diff,diff.symm]

theorem initial {a c : A} (diff : a ≠ c)
    (m b : Bool) (h : Branches) :
    (input m (a,c) h).1.1 = (input m (a,c) (mark b h)).1.1 ↔ b = m := by
  rw [origin diff]
  by_cases e : m = b <;> simp [mark,e,Ne.symm]

/-- Losing the entire choice of names can mask this on both
    argument values, even on the whole conditional expression. -/
theorem expression (m : Bool) (B : A × A → Bool) (x : Term A) (q : Bool) :
    useAt (step m B x).2 q (step m B x).1 = useAt (mark m x.2) q x.1 := by
  rw [single_step]
  generalize B (opening m x).1 = b
  rcases x with ⟨⟨a,c⟩,h⟩
  cases m <;> cases b <;> cases q <;> cases l : h false <;> cases d : h true <;> simp [useAt,mark,pass,l,d]

open LastQuestion
variable {q : Reading}

/-- Each price comparison counts occasions with a nontrivial
    common logical consequence, without an orientation on it. -/
theorem names (t : Checks q) (i : Fin q.size) :
    (t.left i ∈ q.left ↔ survives (t.b i) (t.answer i false)) ∧
    (t.right i ∈ q.right ↔ survives (t.b i) (t.answer i true)) := by
  rw [two,two,t.l,t.r]
  exact ⟨Iff.rfl,Iff.rfl⟩

def keep (t : Checks q) :=
  ∀ i ∉ q.last, survives (t.answer i false) (t.answer i true)

theorem exact_bound (t : Checks q) (h : keep t) : q.bound := by
  have test : ∀ i ∉ q.last,
      (i ∈ q.left.map t.left.symm.toEmbedding ↔
       i ∈ q.right.map t.right.symm.toEmbedding) := by
    intro i hi
    have a : t.left i ∈ q.left ↔ t.right i ∈ q.right := by
      rw [(names t i).1,(names t i).2,(two _ _).mp (h i hi)]
    simpa using a
  simpa [Reading.bound] using D0GRExecution.kept_count_bound _ _ q.last test

/-- At an offending argument the two usable values determine
    every conditional, and no nonconstant fact survives both. -/
theorem not_shared (t : Checks q) (h : ¬ keep t) :
    ∃ i, i ∉ q.last ∧
       (∀ f : Branches → Y, holds (t.answer i false) f → holds (t.answer i true) f →
         ∀ g k, f g = f k) ∧
       Function.Bijective (fun g : Branches => (g (t.answer i false),g (t.answer i true))) := by
  unfold keep at h
  push Not at h
  obtain ⟨i,u,d⟩ := h
  have sep := mt (two _ _).mpr d
  have all := square (pair (t.answer i false) (t.answer i true)) (fun e => sep (congrFun e id))
  refine ⟨i,u,fun f l r => cross all ((bothWays _ _).mp l) ((bothWays _ _).mp r),?_,?_⟩
  · intro g k e
    funext a
    have s := congrArg Prod.fst e
    have j := congrArg Prod.snd e
    have k₀ : a = t.answer i false ∨ a = t.answer i true := by
      revert sep
      cases a <;> cases t.answer i false <;> cases t.answer i true <;> decide
    rcases k₀ with l|l
    · rw [l]
      exact s
    rw [l]
    exact j
  · rintro ⟨a,b⟩
    obtain ⟨g,e,l⟩ := all a b
    exact ⟨g,Prod.ext e l⟩

variable {F : Family} {t : F.Tape}

/-- The actual inputs must be among the experiments of the family.
    One common fact per interior argument in a single copy on
    a single side per field coordinate suffices. -/
def grounded (p : Centres F t) (n : ℕ) :=
  ∀ c i, ∃ j u, p.site n j = p.site n c ∧
    ∃ b, p.actual n j i u = some b ∧ keep b

theorem all_rows (p : Centres F t) (n : ℕ) (h : grounded p n) (c i u) :
    |difference (F.question t n c i u) (p.factor n c i u)| ≤
      p.tolerance n + 2 * p.gap n := by
  obtain ⟨j,v,e,b,_,a⟩ := h c i
  have one := (estimate _ _ (p.positive n j i v) (exact_bound b a)).trans (p.terminal n j i v)
  have first := abs_le.mp (p.common n j i v)
  have other := abs_le.mp (p.common n c i u)
  rw [e] at first
  linarith

theorem total (p : Centres F t) (h : ∀ᶠ n in atTop, grounded p n) : F.stationary t := by
  have small := (tendsto_const_nhds (x := p.C) |>.mul
    (p.shrinks.add ((tendsto_const_nhds (x := (2:ℝ))).mul p.close))).add p.remainder
  simp only [mul_zero,add_zero] at small
  unfold Family.stationary Family.small
  refine squeeze_zero' (Eventually.of_forall fun _ => by positivity) ?_ small
  filter_upwards [h] with n hn
  exact p.norm n _ (all_rows p n hn)

theorem family (F : Family) (limits : F.Limits) (work : F.Work)
    (data : ∀ t, F.issued t → Centres F t)
    (issued : ∀ t h, ∀ᶠ n in atTop, grounded (data t h) n)
    (build : ∀ t, F.liftCandidate t → F.tests t Reading.possible → F.issued t) :
    F.Conclusion :=
  conclusion F limits work (fun t h => total (data t h) (issued t h)) build

theorem obstruction (p : Centres F t) (limits : F.Limits) (work : F.Work)
    (x : F.Field) (toward : F.tends t x) (no : ¬ F.solves x) :
    ∃ᶠ n in atTop, ∃ j i, ∀ c u, p.site n c = p.site n j →
        ∀ b, p.actual n c i u = some b → ¬ keep b := by
  intro h
  apply no
  apply limits.forward _ _ toward (F.recoverSource work _ (total p ?_))
  filter_upwards [h] with n hn
  unfold grounded
  push Not at hn
  exact hn

section AnyPresentation

/-- Even a single common, nonconstant consequence forces equality of
    the two partitions. There need not be a common name for 'true'. -/
theorem complete {u : H → Bool} {f : H → Y} (d : changes f)
    (e : follows u f) (x y : H) : f x = f y ↔ u x = u y := by
  refine ⟨fun a => ?_, e x y⟩
  by_contra ne
  have t (w : H) : f w = f y := by
    have q : u w = u x ∨ u w = u y := by
      revert ne
      cases u w <;> cases u x <;> cases u y <;> decide
    rcases q with r|r
    · exact (e w x r).trans a
    exact e w y r
  obtain ⟨b,c,r⟩ := d
  exact r ((t b).trans (t c).symm)

theorem same_test {u v : H → Bool} (a : common u v) (x y : H) :
    u x = u y ↔ v x = v y := by
  obtain ⟨f,d,k,t⟩ := a
  exact (complete d k x y).symm.trans (complete d t x y)

def selected (s : H → Branches) (i : Bool) := fun h => s h i
def mixed (s : H → Branches) :=
  (∃ h, s h false = s h true) ∧ ∃ k, s k false ≠ s k true

/-- One conditional and one closed argument *on the target* suffice
    to transport a positive item in the original count. The relation
    consists of arbitrary pairs of actual, possibly repeated uses. -/
theorem transfer (p q : H → Branches) (b B c C : Bool)
    (old : common (selected p b) (selected q c))
    (used : common (selected p B) (selected q C))
    (both : mixed q) (eq : b = B) : c = C := by
  subst B
  obtain ⟨⟨h,a⟩,⟨k,d⟩⟩ := both
  have test : q h c = q k c ↔ q h C = q k C :=
    (same_test old h k).symm.trans (same_test used h k)
  revert test
  cases c <;> cases C <;> simp [a] <;>
    revert d <;> cases q h true <;> cases q k false <;> cases q k true <;> decide

theorem equivalent (p q : H → Branches) (b B c C : Bool)
    (old : common (selected p b) (selected q c))
    (used : common (selected p B) (selected q C))
    (l : mixed p) (r : mixed q) : b = B ↔ c = C := by
  have rev {u v : H → Bool} (t : common u v) : common v u := by
    obtain ⟨f,d,x,y⟩ := t
    exact ⟨f,d,y,x⟩
  exact ⟨transfer p q b B c C old used r,transfer q p c C b B (rev old) (rev used) l⟩

end AnyPresentation

/-- No common ordering, direction of the two readings or bijection of
    the arguments. The elements of H are jointly admitted uses. -/
def link (b B c C : Bool) : Prop :=
  ∃ (D : Type) (p q : D → Branches), mixed q ∧
    common (selected p b) (selected q c) ∧ common (selected p B) (selected q C)

theorem connected (t : Checks q)
    (h : ∀ i ∉ q.last, link (t.b i) (t.answer i false) (t.b i) (t.answer i true) ∧
      link (t.b i) (t.answer i true) (t.b i) (t.answer i false)) : keep t := by
  intro i hi
  have get {a A b B : Bool} (w : link a A b B) : a = A → b = B := by
    obtain ⟨_,l,r,m,k,s⟩ := w
    exact transfer _ _ _ _ _ _ k s m
  have k := h i hi
  rw [two]
  have l := get k.1
  have s := get k.2
  revert l s
  cases t.answer i false <;> cases t.answer i true <;> cases t.b i <;> decide

open UnnamedAnswers FullOpposition

/-- One direction only, with no requirement to match the cases *inside*
    either admitted set. Pair the submitted whole names at the outset,
    leaving the terminal margin untested. -/
structure Pairing (q : Reading) (o : Bool) where
  l : Equiv.Perm (Fin q.size)
  r : Equiv.Perm (Fin q.size)
  before : Fin q.size → Bool
  after : Fin q.size → Bool
  previous : Fin q.size → Bool
  latest : Fin q.size → Bool
  a : ∀ i, l i ∈ present q o ↔ before i = after i
  b : ∀ i, r i ∈ nearby q o ↔ previous i = latest i
  possible : ∀ i ∉ q.last, link (before i) (after i) (previous i) (latest i)

variable {o : Bool}

theorem forward (x : Pairing q o) :
    (present q o).card ≤ (nearby q o).card + q.last.card := by
  let a := (present q o).map x.l.symm.toEmbedding
  let b := (nearby q o).map x.r.symm.toEmbedding
  have sub : a ⊆ b ∪ q.last := by
    intro i hi
    by_cases t : i ∈ q.last
    · exact Finset.mem_union.mpr (Or.inr t)
    obtain ⟨D,p,r,m,k,s⟩ := x.possible i t
    have eq := (x.b i).mpr (transfer _ _ _ _ _ _ k s m
       ((x.a i).mp (by simpa [a] using hi)))
    exact Finset.mem_union.mpr (Or.inl (by simpa [b] using eq))
  simpa [a,b] using (Finset.card_le_card sub).trans (Finset.card_union_le b q.last)

theorem whole_count (p : Whole q o) (x : Pairing q o) :
    FullOpposition.carry p.use p.other (8*q.last.card) := by
  rw [p.single]
  have h := forward x
  omega

def fromPairs (p : Actual F t) (n : ℕ) :=
  ∀ c i, ∃ j, p.v.p.site n j = p.v.p.site n c ∧
    ∀ u, Nonempty (Pairing (F.question t n j i u) ((p.v.row n j i).atCentre u))

theorem one_way (F : Family) (limits : F.Limits) (work : F.Work)
    (data : ∀ t, F.issued t → Actual F t)
    (issued : ∀ t h, ∀ᶠ n in atTop, fromPairs (data t h) n)
    (build : ∀ t, F.liftCandidate t → F.tests t Reading.possible → F.issued t) :
    F.Conclusion := by
  apply FullOpposition.family F limits work data _ build
  intro t h
  filter_upwards [issued t h] with n hn
  intro c i
  obtain ⟨j,g,k⟩ := hn c i
  exact ⟨j,g,fun u => whole_count _ (k u).some⟩

end SharedReason

namespace TrueCase
open Discharge SharedReason LastQuestion

/-- In §7.7zh.5 match like with like, then fill the remaining
    ranks in order. No information on the order of the matches is used. -/
def finalPart {N : ℕ} (a b : Finset (Fin N)) :=
  ∀ i j : Fin N, i ≤ j → i ∈ a → i ∉ b → j ∈ a ∧ j ∉ b

variable {N : ℕ} {a b : Finset (Fin N)}

theorem final_gap (h : finalPart a b) (i : Fin N) :
    (i ∈ a ∧ i ∉ b) ↔ (a \ b).card > N-1-i.val := by
  constructor
  · rintro ⟨p,q⟩
    have l : Finset.Ici i ⊆ (a \ b) :=
      fun j hj => Finset.mem_sdiff.mpr (h i j (Finset.mem_Ici.mp hj) p q)
    have s := Finset.card_le_card l
    rw [Fin.card_Ici] at s
    omega
  · intro s
    by_contra c
    have l : (a \ b) ⊆ Finset.Ioi i := by
      intro j hj
      refine Finset.mem_Ioi.mpr (lt_of_not_ge fun n => ?_)
      exact c (h j i n (Finset.mem_sdiff.mp hj).1 (Finset.mem_sdiff.mp hj).2)
    have d := Finset.card_le_card l
    rw [Fin.card_Ioi] at d
    omega

theorem gap (l : finalPart a b) (r : finalPart b a) (i : Fin N) :
    (i ∈ a ∧ i ∉ b) ↔ a.card > b.card + (N-1-i.val) := by
  have comp : a ⊆ b ∨ b ⊆ a := by
    by_cases t : a ⊆ b
    · exact .inl t
    right
    rw [Finset.subset_iff] at t
    push Not at t
    obtain ⟨x,x₁,x₂⟩ := t
    intro j hj
    by_contra e
    rcases le_total x j with k|k
    · exact (l x j k x₁ x₂).2 hj
    · exact (r j x k hj e).2 x₁
  rcases comp with t|t
  · have c := Finset.card_le_card t
    exact ⟨fun h => False.elim (h.2 (t h.1)), fun n => by omega⟩
  rw [final_gap l,Finset.card_sdiff_of_subset t]
  omega

theorem cut (l : finalPart a b) (r : finalPart b a) (i : Fin N) :
    (i ∈ a ↔ i ∈ b) ↔ a.card ≤ b.card + (N-1-i.val) ∧
      b.card ≤ a.card + (N-1-i.val) := by
  have a₀ := gap l r i
  have a₁ := gap r l i
  grind

variable {q : Reading}

/-- One preassigned schedule, indexed on the positive entry of
    the original word. Each rank stands for both old polarities.
    Any repetitions, e.g. of all the borrowed letters, scale all
    three sizes together. -/
structure Ranks (q : Reading) where
  size : ℕ
  a : Finset (Fin size)
  b : Finset (Fin size)
  l : finalPart a b
  r : finalPart b a
  mult : ℕ
  copies : 0 < mult
  atRank : Fin size
  all : q.size = 2*mult*size
  first : q.left.card = 2*mult*a.card
  second : q.right.card = 2*mult*b.card
  last : q.last.card = 2*mult*(size-1-atRank.val)

def encode (m s : Bool) := m ^^ (!s)
def issued (x : Ranks q) (m : Bool) :=
  encode (encode m (decide (x.atRank ∈ x.a))) (decide (x.atRank ∈ x.b))

theorem signed (m a b : Bool) :
    (encode (encode m a) b = m ↔ a = b) ∧
    (encode (encode m a) b = true ↔ encode m a = b) := by
  cases m <;> cases a <;> cases b <;> decide

theorem bound (x : Ranks q) (m : Bool) : issued x m = m ↔ q.bound := by
  have h : 0 < 2*x.mult := Nat.mul_pos (by decide) x.copies
  have e : (issued x m = m) ↔ (x.atRank ∈ x.a ↔ x.atRank ∈ x.b) := by
    rw [issued,(signed _ _ _).1]
    simp
  rw [e,cut x.l x.r,Reading.bound,x.first,x.second,x.last,
      ← Nat.mul_add,← Nat.mul_add]
  exact (and_congr (mul_le_mul_iff_right₀ h).symm (mul_le_mul_iff_right₀ h).symm)

theorem truth (x : Ranks q) :
    issued x false = true ↔
      encode false (decide (x.atRank ∈ x.a)) = decide (x.atRank ∈ x.b) :=
  (signed _ _ _).2

theorem any_fact (x : Ranks q) :
    survives false (issued x false) ↔ q.bound := by
  rw [two,eq_comm,bound]

theorem first_name (x : Ranks q) {A : Type} {a c : A} (diff : a ≠ c) :
    (input false (a,c) id).1.1 =
     (input false (a,c) (mark (issued x false) id)).1.1 ↔ q.bound := by
  rw [initial diff, bound]

theorem impossible (x : Ranks q) (d : ¬q.bound) :
    issued x false = true ∧
    mark (issued x false) id = fixed true ∧
    (∀ f : Branches → Bool, holds false f → holds (issued x false) f →
      ∀ i j, f i = f j) := by
  have k := mt (bound x false).mp d
  have r : issued x false = true := Bool.eq_true_of_not_eq_false k
  refine ⟨r,?_,?_⟩
  · rw [r]
    funext i
    cases i <;> rfl
  intro f l s i j
  by_contra e
  exact d ((any_fact x).mp ⟨f,⟨i,j,e⟩,l,s⟩)

/-- The occurrence is actually among the tests on this prefix.
    The first list fixes the polarity before the last digit. The
    computation of the other bit is needed only on the genuine input. -/
structure Schedule (t : Checks q) where
  x : Ranks q
  rank : Fin q.size → Fin x.size
  chosen : Fin q.size
  interior : chosen ∉ q.last
  place : rank chosen = x.atRank
  equalMarks : t.m chosen = false
  reference : t.b chosen = encode (t.m chosen) (decide (rank chosen ∈ x.a))
  later : ∀ i ∉ q.last, rank i ≤ x.atRank
  left : ∀ i ∉ q.last, t.left i ∈ q.left ↔ rank i ∈ x.a
  right : ∀ i ∉ q.last, t.right i ∈ q.right ↔ rank i ∈ x.b

variable {u : Checks q}

theorem at_entry (s : Schedule u) :
    u.answer s.chosen true = issued s.x false := by
  have k := (s.right s.chosen s.interior).symm.trans (u.r s.chosen)
  rw [s.reference,s.place,s.equalMarks] at k
  suffices a : u.answer s.chosen true = true ↔ issued s.x false = true by
    cases h : u.answer s.chosen true <;> cases g : issued s.x false <;> simp_all
  rw [truth]
  revert k
  by_cases p : s.x.atRank ∈ s.x.a <;> by_cases e : s.x.atRank ∈ s.x.b <;>
    cases u.answer s.chosen true <;> simp [p,e,encode]

def at_true (s : Schedule u) := survives false (u.answer s.chosen true)

theorem decisive (s : Schedule u) : at_true s ↔ q.bound := by
  rw [at_true,at_entry s,any_fact]

theorem prior (s : Schedule u) {A : Type} {a c : A} (diff : a ≠ c) :
    (input false (a,c) id).1.1 =
     (input false (a,c) (mark (u.answer s.chosen true) id)).1.1 ↔ at_true s := by
  rw [at_entry s,first_name _ diff,decisive]

theorem extends_all (s : Schedule u) (h : at_true s) : keep u := by
  have e := (bound s.x false).mpr ((decisive s).mp h)
  have w : s.x.atRank ∈ s.x.a ↔ s.x.atRank ∈ s.x.b := by
    rw [issued,(signed _ _ _).1] at e
    simpa using e
  intro i hi
  have p : s.rank i ∈ s.x.a ↔ s.rank i ∈ s.x.b :=
    ⟨fun a => by
       by_contra b
       obtain ⟨k,n⟩ := s.x.l _ _ (s.later i hi) a b
       exact n (w.mp k),
     fun b => by
       by_contra a
       obtain ⟨k,n⟩ := s.x.r _ _ (s.later i hi) b a
       exact n (w.mpr k)⟩
  rw [← s.left i hi,← s.right i hi,u.l,u.r] at p
  rw [two]
  revert p
  cases u.b i <;> cases u.answer i false <;> cases u.answer i true <;> decide

variable {F : Family} {t : F.Tape}

/-- The choice of the genuine side and the actual labels is made
    before deciding which fact of the old question is to be used. -/
def positive (p : Centres F t) (n : ℕ) :=
  ∀ c i, ∃ j v, p.site n j = p.site n c ∧ ∃ b, p.actual n j i v = some b ∧
    ∃ s : Schedule b, at_true s

theorem recover (p : Centres F t) (n : ℕ) (h : positive p n) : grounded p n := by
  intro c i
  obtain ⟨j,v,e,b,f,s,k⟩ := h c i
  exact ⟨j,v,e,b,f,extends_all s k⟩

theorem family (F : Family) (limits : F.Limits) (work : F.Work)
    (data : ∀ t, F.issued t → Centres F t)
    (all : ∀ t h, ∀ᶠ n in atTop, positive (data t h) n)
    (build : ∀ t, F.liftCandidate t → F.tests t Reading.possible → F.issued t) :
    F.Conclusion := by
  apply SharedReason.family F limits work data _ build
  intro t h
  filter_upwards [all t h] with n hn
  exact recover _ _ hn

theorem violated (p : Centres F t) (limits : F.Limits) (work : F.Work)
    (x : F.Field) (toward : F.tends t x) (no : ¬ F.solves x) :
    ∃ᶠ n in atTop, ∃ j i, ∀ c v, p.site n c = p.site n j →
        ∀ b, p.actual n c i v = some b → ∀ s : Schedule b,
          b.answer s.chosen true = true ∧
          mark (b.answer s.chosen true) id = fixed true ∧ ¬ at_true s := by
  apply (SharedReason.obstruction p limits work x toward no).mono
  rintro n ⟨j,i,h⟩
  refine ⟨j,i,?_⟩
  intro c v eq b f s
  have d := mt (extends_all s) (h c v eq b f)
  have m := impossible s.x (mt (decisive s).mpr d)
  rw [at_entry s]
  exact ⟨m.1,m.2.1,d⟩

end TrueCase

namespace FreeLetter
open Discharge SameArgument LastQuestion TrueCase

variable {A Y : Type}

/-- Hold fixed the first working address, every original sign and
    all decisions of the genuine calculation. The assignment of
    ranks ignores the borrowed second letter at this address. -/
def start (a c : A) : Term A := ((a,c),id)

theorem taken (a c : A) : opening false (start a c) = start a c := rfl

theorem at_work (B : A × A → Bool) (a c : A) :
    step false B (start a c) = (pass (B (a,c)) (a,c),fixed (B (a,c))) := by
  rw [single_step,taken]
  simp only [start]
  cases B (a,c) <;> refine Prod.ext rfl ?_ <;> funext i <;> cases i <;> rfl

def read (i : Bool) (x : Term A) := (pass i x.1).1

theorem position (B : A × A → Bool) (a : A) (b : Bool)
    (unused : ∀ c, B (a,c) = b) (c : A) (i : Bool) :
    read i (step false B (start a c)) = if i = b then a else c := by
  rw [at_work,unused]
  cases i <;> cases b <;> rfl

/-- If a change of the free letter has no effect on a varying
    conclusion about one place then the old letter is there. No
    choice of a unit or a name for its negative is made. -/
def stable (B : A × A → Bool) (a : A) (i : Bool) :=
   ∀ c d, read i (step false B (start a c)) = read i (step false B (start a d))

theorem where_old [Nontrivial A] (B : A × A → Bool) (a : A) (b : Bool)
    (unused : ∀ c, B (a,c) = b) (i : Bool) :
    stable B a i ↔ i = b := by
  refine ⟨fun h => ?_, fun e c d => by simp [position B a b unused,e]⟩
  by_contra k
  obtain ⟨c,d,neq⟩ := exists_pair_ne A
  exact neq (by simpa [position B a b unused,k] using h c d)

/-- Even if inference uses an arbitrary extra record at the old
    end, the moved-to-first letter is eliminable in that inference,
    unless the record itself notices the free substitution. -/
theorem remove (B : A × A → Bool) (a : A) (unused : ∀ c, B (a,c) = true)
    {Z : Type} (info : A → Z) (fact : A → Z → Y)
    (unchanged : ∀ c d, info c = info d)
    (old : ∀ c d, fact (read false (step false B (start a c))) (info c) =
        fact (read false (step false B (start a d))) (info d))
    (c d : A) : fact c (info a) = fact d (info a) := by
  simpa [position B a true unused,unchanged c a,unchanged d a] using old c d

theorem decoded (B : A × A → Bool) (a c : A) :
    read ((step false B (start a c)).2 false) (step false B (start a c)) = a := by
  rw [at_work]
  cases B (a,c) <;> rfl

/-- A row may change its own notation, and so may a column.
    Returning around four genuine presentations cancels *both*
    changes. -/
abbrev Board := Bool → Bool → Bool

def turn (d : Board) := d false false ^^ d true false ^^ d true true ^^ d false true
def shift (d : Board) (p q : Bool → Bool) : Board := fun r j => p r ^^ d r j ^^ q j

theorem independent (d : Board) (p q : Bool → Bool) : turn (shift d p q) = turn d := by
  simp only [turn,shift]
  generalize d false false = a
  generalize d false true = b
  generalize d true false = c
  generalize d true true = e
  generalize p false = x
  generalize p true = y
  generalize q false = v
  generalize q true = w
  revert a b c e x y v w
  decide

theorem split (d : Board) : turn d = false ↔
    ∃ p q : Bool → Bool, ∀ r j, d r j = (p r ^^ q j) := by
  constructor
  · intro e
    refine ⟨fun r => d r false,fun j => d false j ^^ d false false,?_⟩
    intro r j
    change d r j = (d r false ^^ (d false j ^^ d false false))
    unfold turn at e
    cases r <;> cases j <;> revert e <;>
      cases d false false <;> cases d false true <;>
      cases d true false <;> cases d true true <;> decide
  · rintro ⟨p,q,h⟩
    simp only [turn,h]
    generalize p false = a
    generalize p true = b
    generalize q false = c
    generalize q true = e
    revert a b c e
    decide

/-- Four separate one-way implications. No common label, converse,
    or comparison of the two fresh letters is assumed along an edge. -/
def follows (d : Board) :=
  ∃ L R : Bool → Bool → Prop,
    (∃ x, L false x ∧ ¬ L false (!x)) ∧
    (∀ x, L false x → R false (x ^^ d false false)) ∧
    (∀ x, R false x → L true (x ^^ d true false)) ∧
    (∀ x, L true x → R true (x ^^ d true true)) ∧
    (∀ x, R true x → L false (x ^^ d false true))

theorem consistent (d : Board) : follows d ↔ turn d = false := by
  constructor
  · rintro ⟨L,R,⟨x,h,k⟩,a,b,c,e⟩
    have q := e _ (c _ (b _ (a _ h)))
    simp only [Bool.xor_assoc] at q
    have t : L false (x ^^ turn d) := by simpa only [turn,Bool.xor_assoc] using q
    cases h' : turn d
    · rfl
    · exact False.elim (k (by simpa [h'] using t))
  · intro h
    obtain ⟨p,q,k⟩ := (split d).mp h
    refine ⟨fun r x => x = p r, fun j x => x = q j,⟨p false,rfl,by simp⟩,
      ?_,?_,?_,?_⟩
    all_goals
      intro x e
      rw [e,k]
      simp [Bool.xor_left_comm,Bool.xor_comm]

variable {q r : Reading} {u : Checks q} {v : Checks r}

/-- Positive last digit uses the right table. Negative last digit
    uses the left table. Both are genuine. The other row can be
    any old common match; it need not be the first. -/
structure Joint (u : Checks q) (v : Checks r) where
  chosen : Schedule u
  earlier : Fin q.size
  inside : earlier ∉ q.last
  zero : u.m earlier = false
  early : u.b earlier = encode (u.m earlier) (decide (u.left earlier ∈ q.left))
  matchAt : (u.left earlier ∈ q.left ↔ u.right earlier ∈ q.right)
  other : Bool → Fin r.size
  interior : ∀ i, other i ∉ r.last
  equal : ∀ i, v.m (other i) = false
  ref : ∀ i, v.b (other i) =
    encode (v.m (other i)) (decide (v.left (other i) ∈ r.left))

def signs (p : Joint u v) : Board :=
  fun i j => if j then u.answer (if i then p.chosen.chosen else p.earlier) true
                  else v.answer (p.other i) false

theorem early_ref (u : Checks q) (k : Fin q.size) (e : u.m k = false)
    (f : u.b k = encode (u.m k) (decide (u.left k ∈ q.left))) :
    u.answer k false = false := by
  have d := u.l k
  rw [f,e] at d
  revert d
  by_cases z : u.left k ∈ q.left <;> cases u.answer k false <;> simp [z,encode]

theorem matrix (p : Joint u v) (i j : Bool) :
    signs p i j = (i && j && u.answer p.chosen.chosen true) := by
  have a := early_ref u p.earlier p.zero p.early
  have h := p.matchAt
  rw [u.l,u.r,a] at h
  have s : u.answer p.earlier true = false := by
    revert h
    cases u.b p.earlier <;> cases u.answer p.earlier true <;> decide
  have b (i : Bool) := early_ref v _ (p.equal i) (p.ref i)
  cases i <;> cases j <;> simp [signs,b,s]

theorem literal (p : Joint u v) (B : Bool → Bool → Bool × Bool → Bool)
    (a : Bool) (unused : ∀ i j c, B i j (a,c) = signs p i j)
    (i j k : Bool) : stable (B i j) a k ↔ k = signs p i j :=
  where_old _ a _ (unused i j) k

theorem square (p : Joint u v) :
    turn (signs p) = u.answer p.chosen.chosen true := by
  simp [turn,matrix p]

theorem inference (p : Joint u v) (l r' : Bool → Bool) :
    follows (shift (signs p) l r') ↔ at_true p.chosen := by
  rw [consistent,independent,square,at_true,SharedReason.two,eq_comm]

theorem separate (p : Joint u v) :
    (∃ a b : Bool → Bool, ∀ i j, signs p i j = (a i ^^ b j)) ↔ q.bound := by
  rw [← split,square,at_entry,TrueCase.bound]

def adjust (d c : Board) : Board := fun i j => d i j ^^ c i j

theorem mixed (d c : Board) : follows (adjust d c) ↔ turn d = turn c := by
  rw [consistent]
  simp only [adjust,turn]
  generalize d false false = a
  generalize d false true = b
  generalize d true false = e
  generalize d true true = f
  generalize c false false = k
  generalize c false true = h
  generalize c true false = i
  generalize c true true = j
  revert a b e f k h i j
  decide

theorem internal (p : Joint u v) (B : Bool → Bool → Bool × Bool → Bool)
    (a c : Bool) (unused : ∀ i j d, B i j (a,d) = signs p i j) :
    follows (adjust (signs p) (fun i j => (step false (B i j) (start a c)).2 false)) := by
  rw [mixed]
  simp [at_work,unused,fixed]

/-- The result holds with arbitrary histories behind the effective
    relabeling of a binary conclusion. An actual failure makes every
    sign of the old word recoverable from its mixed part. -/
theorem necessary (p : Joint u v) (d : ¬ q.bound) (c : Board)
    (h : follows (adjust (signs p) c)) :
    turn c = true := by
  have e := (mixed _ _).mp h
  rw [← e,square,at_entry]
  exact (impossible _ d).1

theorem last_sign {I J : Type} (used : I → Bool) (old : J → Bool)
    (v : I) (j : J) (e : used v = false) (t : old j = false)
    (c : I → J → Bool)
    (h : ∀ u k, follows (adjust (fun r s =>
           used (if r then u else v) && old (if s then k else j))
           (fun r s => c (if r then u else v) (if s then k else j))))
    (u : I) (hv : used u = true) (k : J) :
    (c v j ^^ c u j ^^ c u k ^^ c v k) = old k := by
  simpa [turn,e,t,hv] using ((mixed _ _).mp (h u k)).symm

variable {F : Family} {t : F.Tape}

def one_cycle (p : Centres F t) (n : ℕ) :=
  ∀ c i, ∃ j w, p.site n j = p.site n c ∧
    ∃ u v, p.actual n j i w = some u ∧ p.actual n j i (!w) = some v ∧
      ∃ (t : Joint u v) (l r : Bool → Bool), follows (shift (signs t) l r)

theorem family (F : Family) (limits : F.Limits) (work : F.Work)
    (data : ∀ t, F.issued t → Centres F t)
    (all : ∀ t h, ∀ᶠ n in atTop, one_cycle (data t h) n)
    (build : ∀ t, F.liftCandidate t → F.tests t Reading.possible → F.issued t) :
    F.Conclusion := by
  apply TrueCase.family F limits work data _ build
  intro t h
  filter_upwards [all t h] with n hn
  intro c i
  obtain ⟨j,w,d,u,v,e,_,p,l,r,a⟩ := hn c i
  exact ⟨j,w,d,u,e,p.chosen,(inference p l r).mp a⟩

end FreeLetter

namespace Specialize
open Discharge SameArgument FreeLetter TrueCase LastQuestion

variable {A R Z : Type}

def diagonal (a : A) (h : Branches) : Term A := ((a,a),h)
def first (x : Term A) := diagonal x.1.1 x.2
def chosen (m : Bool) (x : Term A) := diagonal (read (x.2 m) x) x.2

/-- Exact endpoints. Only the two old diagonal cases are needed.
    In particular no outcome need be decoded on a disputed pair. -/
theorem ends (B : A × A → Bool) (a c : A) (b : Bool)
    (left : B (a,a) = b) (right : B (a,c) = b) :
    step false B (first (start a c)) = diagonal a (fixed b) ∧
    first (step false B (start a c)) = diagonal (if b then c else a) (fixed b) ∧
    chosen false (step false B (start a c)) = diagonal a (fixed b) := by
  change step false B (start a a) = _ ∧ _ ∧ _
  rw [at_work B a a,at_work B a c,left,right]
  cases b <;> exact ⟨rfl,rfl,rfl⟩

theorem same (B : A × A → Bool) {a c : A} (d : a ≠ c)
    (b : Bool) (l : B (a,a) = b) (r : B (a,c) = b) :
    step false B (first (start a c)) = first (step false B (start a c)) ↔
      b = false := by
  obtain ⟨i,j,_⟩ := ends B a c b l r
  rw [i,j]
  cases b <;> simp [diagonal,d]

/-- Change every representation at both ends, including the
    representation of specialization. -/
theorem renamed {P Q : Type} (u : P → P) (v : Q → Q) (f : P → Q)
    (i : P ≃ R) (j : Q ≃ Z) (x : P) :
    (j ∘ f ∘ i.symm) ((i ∘ u ∘ i.symm) (i x)) =
      (j ∘ v ∘ j.symm) ((j ∘ f ∘ i.symm) (i x)) ↔ f (u x) = v (f x) := by
  simp

theorem meaning (m : Bool) (B : A × A → Bool)
    (unread : ∀ a c, B (a,c) = B (a,a)) (x : Term A) :
    step m B (chosen m x) = chosen m (step m B x) := by
  have s (a : A) (h : Branches) :
      opening m (diagonal a h) = diagonal a h := by
    cases k : h m <;> simp [opening,diagonal,exchange,pass,k]
  have t : (opening m x).1.1 = read (x.2 m) x := rfl
  have k := congrArg Prod.fst (old_address m B x)
  change read ((step m B x).2 m) (step m B x) = read (x.2 m) x at k
  rw [chosen,chosen,k]
  have e : B (opening m x).1 = B (read (x.2 m) x,read (x.2 m) x) := by
    rw [← t]
    exact unread _ _
  change opening m (applyAt B (opening m (diagonal _ _))) = diagonal _ (mark _ _)
  rw [s,e]
  exact s _ _

/-- A substitution that is uniform in the two values can only pick
    a slot. This is naturality just for maps out of the two cases. -/
theorem slot (s : Bool → Bool → Bool) (f : A → A → A)
    (all : ∀ (g : Bool → A) i j, f (g i) (g j) = g (s i j)) (a c : A) :
    f a c = (pass (s false true) (a,c)).1 := by
  have p := all (fun j => if j then c else a) false true
  cases e : s false true <;> rwa [e] at p

def atSlot (s : Branches → Bool) (x : Term A) := read (s x.2) x

theorem transfer (s : Branches → Bool) (m : Bool) (B : A × A → Bool)
    {a c : A} (d : a ≠ c) (h : Branches) :
    atSlot s (step m B (SharedReason.input m (a,c) h)) =
       atSlot s (SharedReason.input m (a,c) h) ↔
      s (mark (B (a,c)) h) = (s h ^^ (m != B (a,c))) := by
  have p := SharedReason.coming m B (a,c) h
  rw [single_step,p.1]
  simp only [SharedReason.input,opening,exchange,atSlot,FreeLetter.read]
  generalize B (a,c) = b
  cases m <;> cases b <;> cases i : s h <;> cases j : s (mark _ h) <;>
      cases k : h _ <;> simp [pass,d,d.symm]

/-- In a genuine disagreement, the two choices reduce the four
    continuations to the two functions selecting the working roles. -/
theorem only_two (s : Branches → Bool) (m : Bool) :
    (∀ b h, s (mark b h) = (s h ^^ (m != b))) ↔
       ∃ k, ∀ h, s h = (h m ^^ k) := by
  constructor
  · intro a
    let f : Branches → Bool := fun h => s h ^^ h m
    have stable (b : Bool) : SharedReason.holds b f := by
      intro h
      simp only [f,a]
      cases m <;> cases b <;> simp [mark]
    have const (h k : Branches) : f h = f k := by
      by_contra x
      have t := (SharedReason.two false true).mp
        ⟨f,⟨h,k,x⟩,stable false,stable true⟩
      contradiction
    refine ⟨f id,fun h => ?_⟩
    rw [← const h id]
    change s h = (h m ^^ (s h ^^ h m))
    cases s h <;> cases h m <;> rfl
  · rintro ⟨k,r⟩ b h
    rw [r,r]
    cases m <;> cases b <;> cases k <;> simp [mark]

/-- Specializing an unoccupied variable at either end of an
    inference. All auxiliary data can be retained; the question
    of consistency has only diagonal cases as arguments. -/
def agree (f g : R → R) (fact : R → Z) (x : R) :=
  fact (f x) = fact (g x)

theorem extension (f g : R → R) (fact : R → Z) :
    (∃ z : R → Z, ∀ x, z x = fact (f x) ∧ z x = fact (g x)) ↔ ∀ x, agree f g fact x :=
  ⟨fun ⟨_,h⟩ x => (h x).1.symm.trans (h x).2,fun e => ⟨fact ∘ f, fun x => ⟨rfl,e x⟩⟩⟩

def possible (B : A × A → Bool) (a c : A) :=
  ∃ t : Term A → Bool,
    t (diagonal a (fixed true)) ≠ t (diagonal c (fixed true)) ∧
      agree (step false B ∘ first) (first ∘ step false B) t (start a c)

theorem decisive (B : A × A → Bool) {a c : A} (d : a ≠ c)
    (b : Bool) (l : B (a,a) = b) (r : B (a,c) = b) :
    possible B a c ↔ b = false := by
  constructor
  · rintro ⟨f,k,p⟩
    obtain ⟨u,v,_⟩ := ends B a c b l r
    change f (step false B _) = f (first _) at p
    rw [u,v] at p
    cases b
    · rfl
    exact False.elim (k p)
  · intro h
    classical
    refine ⟨fun x => decide (x.1.1 = a), by simp [diagonal,d.symm], ?_⟩
    exact congrArg (fun x : Term A => decide (x.1.1 = a)) ((same B d b l r).mpr h)

variable {q : Reading} {u : Checks q}

/-- Both runs use the same actual working address, regardless of
    the free letter. Other addresses may have completely different
    decisions, including inactive cases outside this comparison. -/
def on_record (s : Schedule u) :=
  ∃ (B : Bool × Bool → Bool) (a : Bool),
    (∀ c, B (a,c) = u.answer s.chosen true) ∧ possible B a (!a)

theorem on_record_iff (s : Schedule u) : on_record s ↔ at_true s := by
  rw [at_true,SharedReason.two,eq_comm]
  constructor
  · rintro ⟨B,a,e,p⟩
    exact (decisive B (show a ≠ !a by simp) _ (e a) (e (!a))).mp p
  · intro d
    exact ⟨fun _ => u.answer s.chosen true,false,fun _ => rfl,
           (decisive _ Bool.false_ne_true _ rfl rfl).mpr d⟩

/-- Two changes to the conclusion, never to the old claim. Only
    one conditional and the two declarations of the constant fact
    have to be compared, on a common representation of its origin. -/
theorem old (s : Branches → Bool) (m b : Bool) (h : Branches)
    (remove : s (mark m h) = s h)
    (opposite : s (deny (mark m h)) = s (mark m h))
    (issued : s (mark b h) = (s h ^^ (m != b))) : b = m := by
  by_contra d
  have e : mark b h = deny (mark m h) := by
    funext k
    revert d
    cases b <;> cases m <;> cases k <;> simp [mark,deny]
  rw [e,opposite,remove] at issued
  generalize s h = x at issued
  revert d issued
  cases b <;> cases m <;> cases x <;> decide

theorem forced {a c : A} (d : a ≠ c)
    (s : Branches → Bool) (m : Bool) (B : A × A → Bool)
    (h : Branches)
    (r : s (mark m h) = s h)
    (opp : s (deny (mark m h)) = s (mark m h))
    (keep : atSlot s (step m B (SharedReason.input m (a,c) h)) =
           atSlot s (SharedReason.input m (a,c) h)) :
    B (a,c) = m :=
  old s m _ h r opp ((transfer s m B d h).mp keep)

variable {F : Family} {t : F.Tape}

def diagonal_cases (p : Centres F t) (n : ℕ) :=
  ∀ c i, ∃ j w, p.site n j = p.site n c ∧
    ∃ u, p.actual n j i w = some u ∧ ∃ s : Schedule u, on_record s

theorem family (F : Family) (limits : F.Limits) (work : F.Work)
    (data : ∀ t, F.issued t → Centres F t)
    (all : ∀ t h, ∀ᶠ n in atTop, diagonal_cases (data t h) n)
    (build : ∀ t, F.liftCandidate t → F.tests t Reading.possible → F.issued t) :
    F.Conclusion := by
  apply TrueCase.family F limits work data _ build
  intro t h
  filter_upwards [all t h] with n hn
  intro c i
  obtain ⟨j,w,d,u,e,s,a⟩ := hn c i
  exact ⟨j,w,d,u,e,s,(on_record_iff s).mp a⟩

end Specialize

namespace TwoProofs
open LastQuestion

variable {q : Reading} {u : Checks q}

/-- Use the actual repeated substitution on all its cells.
    Only regroup the two new inputs into a single index. -/
def action (u : Checks q) : Equiv.Perm (Bool × (u.Y × Bool)) :=
  let s := Equiv.prodAssoc Bool u.Y Bool
  (s.symm.trans u.P).trans s

def answer (u : Checks q) (i : Bool) (x : u.Y × Bool) := (action u (i,x)).1

theorem self (u : Checks q) (i : Bool) (x : u.Y × Bool)
    (e : x.2 = i) : answer u i x = i := by
  let y : Record u.Y := ((i,x.1),x.2)
  have d := u.diag (u.P y) (by rw [u.square y];exact e.symm)
  rw [u.square y] at d
  exact d.symm

structure Measure (u : Checks q) [Fintype u.Y] where
  w : u.Y × Bool → ℝ
  pos : ∀ x, 0 < w x
  total : ∑ x, w x = 1
  μ : Bool → ℝ
  live : ∀ i, 0 < μ i
  unit : μ false + μ true = 1
  same : ∀ i, (∑ x, if x.2 = i then 0 else w x) = μ (!i)
  preserve : ∀ x, μ (action u x).1 * w (action u x).2 = μ x.1 * w x.2

variable [Fintype u.Y]

def risk (d : Measure u) (i : Bool) :=
  ∑ x, if answer u i x = i then 0 else d.w x

def disagreement (d : Measure u) (i : Bool) :=
  ∑ x, ∑ y, if answer u i x = answer u i y then 0 else d.w x * d.w y

theorem limits (d : Measure u) (i : Bool) :
    0 ≤ risk d i ∧ risk d i ≤ d.μ (!i) := by
  unfold risk
  constructor
  · exact Finset.sum_nonneg fun x _ => by split; exacts [le_rfl,(d.pos x).le]
  rw [← d.same]
  apply Finset.sum_le_sum
  intro x _
  by_cases e : x.2 = i
  · simp [e,self _ _ _ e]
  rw [if_neg e]
  split; exacts [(d.pos x).le,le_rfl]

theorem silent (d : Measure u) (i : Bool) :
    risk d i = 0 ↔ ∀ x, answer u i x = i := by
  refine ⟨fun h x => ?_,fun h => by simp [risk,h]⟩
  have z := (Finset.sum_eq_zero_iff_of_nonneg (s := Finset.univ)
    (f := fun y => if answer u i y = i then 0 else d.w y) (fun y _ => by
      dsimp only; split; exacts [le_rfl,(d.pos y).le])).mp h x (Finset.mem_univ _)
  by_contra e
  exact (d.pos x).ne' (by simpa [e] using z)

theorem match_weight (d : Measure u) (i : Bool) :
    (∑ x, if answer u i x = i then d.w x else 0) = 1-risk d i := by
  rw [eq_sub_iff_add_eq,risk,← Finset.sum_add_distrib,← d.total]
  exact Finset.sum_congr rfl fun x _ => by split <;> simp

theorem paired (d : Measure u) (i : Bool) :
    disagreement d i = 2*risk d i*(1-risk d i) := by
  have one (x : u.Y × Bool) :
      (∑ y, if answer u i x = answer u i y then 0 else d.w x*d.w y) =
        (if answer u i x = i then d.w x else 0)*risk d i +
        (if answer u i x = i then 0 else d.w x)*(1-risk d i) := by
    rw [← match_weight,risk,Finset.mul_sum,Finset.mul_sum,← Finset.sum_add_distrib]
    apply Finset.sum_congr rfl
    intro y _
    generalize answer u i x = a
    generalize answer u i y = b
    cases a <;> cases b <;> cases i <;> simp
  simp_rw [disagreement,one]
  rw [Finset.sum_add_distrib,← Finset.sum_mul,← Finset.sum_mul,match_weight]
  unfold risk
  ring

theorem balance (d : Measure u) : d.μ false*risk d false = d.μ true*risk d true := by
  let cost (z : Bool × (u.Y × Bool)) := if z.1 then d.μ z.1*d.w z.2 else 0
  have a := Equiv.sum_comp (action u) cost
  have col (i : Bool) : (∑ x, cost (action u (i,x))) =
      d.μ i * (if i then 1-risk d i else risk d i) := by
    rw [← match_weight,risk]
    cases i <;> simp only [if_true,Bool.false_eq_true,if_false] <;>
      rw [Finset.mul_sum] <;> apply Finset.sum_congr rfl <;>
      intro x _ <;> simp only [cost,d.preserve,answer] <;> split <;> simp_all
  rw [Fintype.sum_prod_type,Fintype.sum_prod_type,Fintype.sum_bool,Fintype.sum_bool,
      col,col] at a
  simp [cost,← Finset.mul_sum,d.total] at a
  linarith

def mix (d : Measure u) := risk d false + risk d true

theorem probability (d : Measure u) :
    0 ≤ mix d ∧ mix d ≤ 1 :=
  ⟨add_nonneg (limits d false).1 (limits d true).1,
    (add_le_add (limits d false).2 (limits d true).2).trans_eq
      (by simpa [add_comm] using d.unit)⟩

theorem share (d : Measure u) (i : Bool) :
    risk d i = d.μ (!i)*mix d := by
  unfold mix
  cases i
  · simp only [Bool.not_false]
    linear_combination -risk d false * d.unit + balance d
  · simp only [Bool.not_true]
    linear_combination -risk d true * d.unit - balance d

def both (d : Measure u) :=
  d.μ false*disagreement d false + d.μ true*disagreement d true

theorem all (d : Measure u) :
    both d = 2*d.μ false*d.μ true*mix d*(2-mix d) := by
  rw [both,paired,paired,share d false,share d true]
  simp only [Bool.not_false,Bool.not_true]
  linear_combination -2*d.μ false*d.μ true*(mix d)^2 * d.unit

theorem returned (d : Measure u) (i : Bool) :
    (∑ x, ∑ y, if answer u (answer u i x) y = i then 0 else d.w x*d.w y) =
      d.μ (!i)*mix d*(2-mix d) := by
  have one (x : u.Y × Bool) :
      (∑ y, if answer u (answer u i x) y = i then 0 else d.w x*d.w y) =
       (if answer u i x = i then d.w x else 0)*risk d i +
       (if answer u i x = i then 0 else d.w x)*(1-risk d (!i)) := by
    rw [← match_weight,risk,Finset.mul_sum,Finset.mul_sum,← Finset.sum_add_distrib]
    apply Finset.sum_congr rfl
    intro y _
    generalize answer u i x = a
    cases a <;> cases i <;> simp <;> split <;> simp_all
  simp_rw [one]
  rw [Finset.sum_add_distrib,← Finset.sum_mul,← Finset.sum_mul,match_weight]
  change (1 - risk d i)*risk d i + risk d i * (1 - risk d (!i)) = _
  have b : risk d i + risk d (!i) = mix d := by cases i <;> simp [mix,add_comm]
  calc
    _ = risk d i * (2-(risk d i + risk d (!i))) := by ring
    _ = _ := by rw [b,← share]

noncomputable def lost (d : Measure u) (l : Bool → ℝ) :=
  ∑ i : Bool, ((l i)^2 - (l i*(1-risk d i/d.μ (!i)))^2)

theorem old_power (d : Measure u) (p : ℝ) (h : 0 < p)
    (l : Bool → ℝ) (pre : ∀ i, (l i)^2 = p*d.μ (!i)) :
    lost d l = p*mix d*(2-mix d) := by
  have one (i : Bool) := (D0GRExecution.previous_delay p (d.μ (!i)) (l i) (risk d i)
    h (d.live _) (limits d i).1 (limits d i).2 (pre i)).1
  rw [lost,Fintype.sum_bool,one,one,share d false,share d true]
  simp only [Bool.not_false,Bool.not_true,
    mul_div_cancel_left₀ _ (d.live false).ne',mul_div_cancel_left₀ _ (d.live true).ne']
  linear_combination p*mix d*(2-mix d)*d.unit

theorem calibrated (d : Measure u) (p : ℝ) (h : 0 < p)
    (l : Bool → ℝ) (pre : ∀ i, (l i)^2 = p*d.μ (!i))
    (birth : d.μ false*d.μ true = p^3) :
    both d = 2*p^2*lost d l := by
  rw [old_power d p h l pre,all]
  linear_combination 2*mix d*(2-mix d)*birth

theorem reliable (d : Measure u) : mix d = 0 ↔ keeps u.P := by
  constructor
  · intro h x
    obtain ⟨⟨i,y⟩,c⟩ := x
    exact (silent d i).mp (by rw [share,h,mul_zero]) (y,c)
  · intro k
    have z (i : Bool) := (silent d i).mpr (fun x => k ((i,x.1),x.2))
    rw [mix,z,z,add_zero]

theorem absent (d : Measure u) (i : Bool) : disagreement d i = 0 ↔ keeps u.P := by
  rw [paired,← reliable d]
  have less : risk d i < 1 := by
    apply lt_of_le_of_lt (limits d i).2
    cases i <;> simp <;> linarith [d.unit,d.live true,d.live false]
  have b : 0 < 1 - risk d i := by linarith
  rw [mul_eq_zero,or_iff_left b.ne',mul_eq_zero,or_iff_right (by norm_num : (2:ℝ) ≠ 0)]
  rw [share,mul_eq_zero,or_iff_right (d.live _).ne']

theorem same_word (d : Measure u) : both d = 0 ↔ keeps u.P := by
  rw [all,← reliable d]
  have e : 0 < 2 - mix d := by linarith [(probability d).2]
  have h : 0 < 2*d.μ false*d.μ true := by have := d.live false; have := d.live true; positivity
  rw [mul_eq_zero,or_iff_left e.ne',mul_eq_zero,or_iff_right h.ne']

/-- Even one consequence in one direction between independent
    proofs on a single old value. No comparison with the old
    value or an apparatus at the output is needed for this step. -/
theorem inference (d : Measure u) (i : Bool) (L R : Bool → Prop)
    (yes : ∃ a, L a) (no : ∃ b, ¬ R b)
    (h : ∀ x y, L (answer u i x) → R (answer u i y)) : both d = 0 := by
  by_contra ne
  have bad : risk d i ≠ 0 := by
    intro e
    exact ne ((same_word d).mpr ((absent d i).mp (by rw [paired,e];ring)))
  have f := mt (silent d i).mpr bad
  push Not at f
  obtain ⟨x,e⟩ := f
  have all (b : Bool) : ∃ y, answer u i y = b := by
    by_cases eq : b = i
    · exact ⟨(x.1,i),(self u i _ rfl).trans eq.symm⟩
    refine ⟨x,?_⟩
    revert e eq
    generalize answer u i x = j
    cases i <;> cases b <;> cases j <;> decide
  obtain ⟨a,ha⟩ := yes
  obtain ⟨b,hb⟩ := no
  obtain ⟨x,g⟩ := all a
  obtain ⟨y,k⟩ := all b
  exact hb (k ▸ h x y (g.symm ▸ ha))

theorem lower (d : Measure u) (i : Bool) :
    2*d.μ i*risk d i ≤ both d := by
  rw [share,all]
  have h : 0 ≤ 2*d.μ false*d.μ true*mix d :=
    mul_nonneg (mul_nonneg (mul_nonneg (by norm_num) (d.live false).le)
      (d.live true).le) (probability d).1
  apply le_trans _ (le_mul_of_one_le_right h (by linarith [(probability d).2] : 1 ≤ 2-mix d))
  cases i <;> simp only [Bool.not_true,Bool.not_false] <;> apply le_of_eq <;> ring

theorem individual (d : Measure u) (i : Bool) (x : u.Y × Bool)
    (h : answer u i x ≠ i) : 2*d.μ i*d.w x ≤ both d := by
  apply le_trans _ (lower d i)
  apply mul_le_mul_of_nonneg_left _ (mul_nonneg (by norm_num) (d.live i).le)
  have s : (if answer u i x = i then 0 else d.w x) ≤ risk d i :=
    Finset.single_le_sum (f := fun y => if answer u i y = i then 0 else d.w y)
      (fun y _ => by dsimp only; split; exacts [le_rfl,(d.pos y).le]) (Finset.mem_univ x)
  rwa [if_neg h] at s

open TrueCase

def less (s : Schedule u) (d : Measure u) :=
  ∃ (i : Bool) (x : u.Y × Bool), answer u i x = (i ^^ u.answer s.chosen true) ∧
       both d < 2*d.μ i*d.w x

theorem enough (s : Schedule u) (d : Measure u) (a : less s d) : at_true s := by
  obtain ⟨i,x,e,h⟩ := a
  have f : answer u i x = i := by_contra fun n => (not_lt.mpr (individual d i x n)) h
  rw [at_true,SharedReason.two]
  rw [f] at e
  revert e
  cases i <;> cases u.answer s.chosen true <;> decide

theorem exact_agreement (s : Schedule u) (d : Measure u) (h : both d = 0) : less s d := by
  obtain ⟨⟨⟨i,y⟩,c⟩,e,g⟩ := u.present s.chosen s.interior true
  refine ⟨i,(y,c),?_,?_⟩
  · change (u.P ((i,y),c)).1.1 = _
    rw [g,s.equalMarks]
    change i ≠ c at e
    change (Discharge.pass (false != u.answer s.chosen true) (i,c)).1 = _
    revert e
    cases i <;> cases c <;> cases u.answer s.chosen true <;> decide
  rw [h]
  exact mul_pos (mul_pos (by norm_num) (d.live _)) (d.pos _)

variable {F : Family} {t : F.Tape}

def witnessed (b : Checks q) :=
  ∃ (inst : Fintype b.Y) (d : @Measure _ b inst) (s : Schedule b), @less _ b inst s d

def repeatable (p : Centres F t) (n : ℕ) :=
  ∀ c i, ∃ j w, p.site n j = p.site n c ∧
    ∃ b, p.actual n j i w = some b ∧ witnessed b

theorem family (F : Family) (limits : F.Limits) (work : F.Work)
    (data : ∀ t, F.issued t → Centres F t)
    (all : ∀ t h, ∀ᶠ n in atTop, repeatable (data t h) n)
    (build : ∀ t, F.liftCandidate t → F.tests t Reading.possible → F.issued t) :
    F.Conclusion := by
  apply TrueCase.family F limits work data _ build
  intro t h
  filter_upwards [all t h] with n hn
  intro c i
  obtain ⟨j,w,e,b,k,inst,d,s,a⟩ := hn c i
  exact ⟨j,w,e,b,k,s,@enough _ b inst s d a⟩

end TwoProofs

end D0.GRFinish
