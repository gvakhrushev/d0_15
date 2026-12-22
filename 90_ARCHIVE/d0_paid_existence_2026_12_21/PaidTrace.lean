import D0.Foundation.VerificationCore
import D0.Foundation.EndogenousActionQuantum

/-! Registered addresses, conditional recovery of debits, and the scalar
    identities used for the two returns. The register and the tariff are
    separate inputs. No physical availability of a measurement is inferred. -/

namespace D0.PaidTrace
open D0.Foundation.EmpiricalTheoryFactorization
open D0.Foundation.VerificationCore
open D0.Foundation.VerifiabilityNecessity
open D0.Foundation.EndogenousActionQuantum

variable {F : FutureExecution} {E : TheoryVerification F.futureEmpiricalTheory}

def located (E : TheoryVerification F.futureEmpiricalTheory)
    (x : F.State × E.protocol.Line) : E.protocol.State × E.protocol.Line :=
  (representedState E x.1, x.2)

def bill (E : TheoryVerification F.futureEmpiricalTheory) (A : ActionProtocol E.protocol)
    (x y : F.State × E.protocol.Line) :=
  (located E x, located E y, A.action (located E x).1 (located E y).1)

/-- Two lines looking at a stored position recover the same verified
    address and provenance. Arbitrary later appends leave this answer alone. -/
theorem retained_position (W : SigmaWitness E)
    (h k : List (F.State × E.protocol.Line)) (r s : List (List W.Symbol))
    (n : Nat) (x y : F.State × E.protocol.Line)
    (hx : h[n]? = some x) (hy : k[n]? = some y)
    (same : W.query (W.archive h ++ r) n = W.query (W.archive k ++ s) n) :
    located E x = located E y := by
  have bh : n < (W.archive h).length := by
    rw [W.archive_length]
    exact (List.getElem?_eq_some_iff.mp hx).choose
  have bk : n < (W.archive k).length := by
    rw [W.archive_length]
    exact (List.getElem?_eq_some_iff.mp hy).choose
  rw [W.query_append_retains _ _ _ bh, W.query_append_retains _ _ _ bk,
      W.query_archive, W.query_archive, hx, hy] at same
  have hc : W.archiveCode x = W.archiveCode y := Option.some.inj same
  have hp := (W.archiveCode_eq_iff x.1 y.1 x.2 y.2).mp hc
  exact Prod.ext ((representedState_eq_iff E _ _).mpr hp.1) hp.2

/-- A different ordered bill at an occupied step forces a difference at
    one of its two recorded positions. A single, fixed tariff is essential. -/
theorem bill_difference_has_position (W : SigmaWitness E) (A : ActionProtocol E.protocol)
    (h k : List (F.State × E.protocol.Line)) (r s : List (List W.Symbol))
    (n : Nat) (x y u v : F.State × E.protocol.Line)
    (hx : h[n]? = some x) (hy : h[n+1]? = some y)
    (hu : k[n]? = some u) (hv : k[n+1]? = some v)
    (changed : bill E A x y ≠ bill E A u v) :
    W.query (W.archive h ++ r) n ≠ W.query (W.archive k ++ s) n ∨
    W.query (W.archive h ++ r) (n+1) ≠ W.query (W.archive k ++ s) (n+1) := by
  by_contra! equal
  apply changed
  unfold bill
  rw [retained_position W h k r s n x u hx hu equal.1,
      retained_position W h k r s (n+1) y v hy hv equal.2]

/-- A common archive and the true sum of two charges cannot recover the
    first charge uniformly over the existing action protocols. The two
    tariffs used here are symmetric and both attain the unit floor. -/
theorem no_tariff_free_decoder (W : SigmaWitness E)
    (x y z : F.State × E.protocol.Line)
    (hxy : (located E x).1 ≠ (located E y).1)
    (hyz : (located E y).1 ≠ (located E z).1)
    (hxz : (located E x).1 ≠ (located E z).1) :
    ¬ ∃ read : List (List W.Symbol) → ℝ → ℝ, ∀ A : ActionProtocol E.protocol,
      read (W.archive [x,y,z]) ((bill E A x y).2.2 + (bill E A y z).2.2) =
        (bill E A x y).2.2 := by
  rintro ⟨read, ok⟩
  have l := ok (markedActionProtocol E.protocol (located E x).1)
  have r := ok (markedActionProtocol E.protocol (located E z).1)
  simp only [bill, markedActionProtocol] at l r
  have one : read (W.archive [x,y,z]) 3 = 2 := by
    norm_num [hxy, hyz, hxz, Ne.symm hxy, Ne.symm hxz] at l
    exact l
  have two : read (W.archive [x,y,z]) 3 = 1 := by
    norm_num [hxy, hyz, hxz] at r
    exact r
  linarith

/-- An integer balance need not be printed. Enough continuation tests
    to ask whether a given number of common units remains suffice. -/
theorem balance_unique {a b : ℕ} (tests : ∀ k : ℕ, k ≤ a ↔ k ≤ b) : a = b :=
  le_antisymm ((tests a).mp le_rfl) ((tests b).mpr le_rfl)

theorem different_debit_has_test {a b c a' b' c' : ℕ}
    (left : a = b + c) (right : a' = b' + c') (different : c ≠ c') :
    ∃ k : ℕ, ¬ ((k ≤ a ↔ k ≤ a') ∧ (k ≤ b ↔ k ≤ b')) := by
  by_contra! all
  have ha := balance_unique (fun k => (all k).1)
  have hb := balance_unique (fun k => (all k).2)
  omega

/-- An unchanged detector with a passive first-branch tag must have
    unit real overlap when its two amplitudes interfere. -/
theorem tag_overlap {k c r : ℝ} (hk : k ≠ 0) (hc : c ≠ 0)
    (same : k * (1 - r*c) = k * (1 - c)) : r = 1 := by
  have h := mul_left_cancel₀ hk same
  exact mul_right_cancel₀ hc (show r*c = 1*c by linarith)

/-- For normalized real tags the interference answer forces identical
    tags, even when the readout has not actually been used. -/
theorem identical_tags {ι : Type} [Fintype ι] (x y : ι → ℝ)
    (hx : ∑ i, x i ^ 2 = 1) (hy : ∑ i, y i ^ 2 = 1)
    (h : ∑ i, x i * y i = 1) : x = y := by
  have zero : ∑ i, (x i - y i)^2 = 0 := by
    simp only [sub_sq, Finset.sum_add_distrib, Finset.sum_sub_distrib,
      mul_assoc, ← Finset.mul_sum, hx, hy, h]
    norm_num
  funext i
  have h0 := (Finset.sum_eq_zero_iff_of_nonneg
    (fun j _ => sq_nonneg (x j - y j))).mp zero i (Finset.mem_univ i)
  nlinarith

/-- One binary order comparison. Adjacent masses are a ≥ b, and t
    is the remaining tail starting at b. These are JOINT weights. -/
theorem order_separates {a b t : ℝ} (ha : 0 < a) (hab : b ≤ a) (ht : 0 ≤ t) :
    a^2 ≤ a*(a+t) - b*t ∧ b*t < a*(a+t) := by
  have h := mul_nonneg (sub_nonneg.mpr hab) ht
  constructor <;> nlinarith [sq_pos_of_pos ha]

/-- Uniqueness of the real infinitesimal generator from the derivative
    of one mixed density in the central frame, including diagonal entries. -/
theorem recover_skew {ι : Type} (w : ι → ℝ) (hw : Function.Injective w)
    (X Y : ι → ι → ℝ) (hx : ∀ i, X i i = 0) (hy : ∀ i, Y i i = 0)
    (same : ∀ i j, (w j - w i) * X i j = (w j - w i) * Y i j) : X = Y := by
  funext i j
  by_cases h : j = i
  · rw [h, hx, hy]
  · exact mul_left_cancel₀ (sub_ne_zero.mpr (hw.ne h)) (same i j)

/-- The support of an integer balance can be tested without branch names.
    At a deadline the available trials are exactly the thresholds ≤ B.
    The shifted device answers k by the old answer at k + r. -/
theorem two_thresholds_fix_shift (test : ℤ → Prop) (B r : ℤ)
    (cut : ∀ k, test k ↔ k ≤ B) (last : test (B+r))
    (next : ¬ test (B+1+r)) : r = 0 := by
  rw [cut] at last next
  omega

/-- A stage-common price redistribution telescopes in the balance.
    This premise concerns the actual remaining resource, not two copies
    of a printed invoice or a sum of independently chosen lower bounds. -/
theorem no_prefix_shift (test : ℕ → ℤ → Prop) (B r m : ℕ → ℤ) (L : ℕ)
    (cut : ∀ t ≤ L, ∀ k, test t k ↔ k ≤ B t)
    (last : ∀ t ≤ L, test t (B t + r t))
    (next : ∀ t ≤ L, ¬ test t (B t + 1 + r t))
    (charge : ∀ t < L, m t = r (t+1) - r t) :
    ∀ t < L, m t = 0 := by
  have h : ∀ t ≤ L, r t = 0 := fun t ht =>
    two_thresholds_fix_shift _ _ _ (cut t ht) (last t ht) (next t ht)
  intro t ht
  rw [charge t ht, h (t+1) ht, h t (Nat.le_of_lt ht), sub_zero]

#print axioms retained_position
#print axioms bill_difference_has_position
#print axioms no_tariff_free_decoder
#print axioms balance_unique
#print axioms different_debit_has_test
#print axioms tag_overlap
#print axioms identical_tags
#print axioms order_separates
#print axioms recover_skew
#print axioms two_thresholds_fix_shift
#print axioms no_prefix_shift
end D0.PaidTrace
