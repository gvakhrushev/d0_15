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

set_option maxHeartbeats 1800000 in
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

end Orders

end D0.GRFinish
