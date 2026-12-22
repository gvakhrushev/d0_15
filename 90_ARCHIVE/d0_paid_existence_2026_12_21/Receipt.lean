import D0GRExecution
import D0.Foundation.VerifiabilityNecessity

/-!
Two ways to use the full-exchange input of #334. Section 11 compares
unnormalized positive responses. Section 12 uses two independently
variable deadlines. Identifying the actual inputs is explicit in both.
-/
namespace D0.Receipt
open Matrix

-- h is an old effect on the final names. The local test fixes its
-- reference response. The composed test sees the actual paid word.
theorem old_test {X : Type*} [Fintype X] (μ h w : X → ℝ)
    {z f b : ℝ} (hf : 0 < f) (hb : 0 < b)
    (origin : ∀ x, w x / f = μ x)
    (localTest : ∑ x, h x * μ x = b)
    (throughWord : ∑ x, h x * w x = b * z) :
    z = f := by
  apply mul_left_cancel₀ hb.ne'
  rw [← throughWord, ← localTest, Finset.sum_mul]
  apply Finset.sum_congr rfl
  intro x _
  rw [mul_assoc, ← (div_eq_iff hf.ne').mp (origin x)]

-- This conclusion is about every gross price and both endpoint
-- credits of every step, including the previous unobserved children.
theorem paid_from_one_old_test {T X : Type*} [Fintype T] [Fintype X]
    (μ h : X → ℝ) (r s u power : T → X → ℝ)
    (positive : ∀ x, 0 < μ x) (total : ∑ x, μ x = 1)
    (gross : ∀ t x, 0 < r t x) (prefixCode : ∀ t, ∑ x, r t x ≤ 1)
    (start : ∀ t x, μ x ≤ s t x) (finish : ∀ t x, μ x ≤ u t x)
    (joint : ∀ t x, power t x = r t x ^ 2 / (s t x * u t x))
    {z f b : ℝ} (hz : 0 < z) (hf : 0 < f) (hb : 0 < b)
    (origin : ∀ x, μ x * (z * ∏ t, power t x) / f = μ x)
    (localTest : ∑ x, h x * μ x = b)
    (throughWord : ∑ x, h x * (μ x * (z * ∏ t, power t x)) = b * z) :
    ∀ t x, r t x = μ x ∧ s t x = μ x ∧ u t x = μ x := by
  have tie := old_test μ h (fun x => μ x * (z * ∏ t, power t x))
    hf hb origin localTest throughWord
  exact D0GRExecution.paid_interval μ r s u power positive total gross
    prefixCode start finish joint hz tie origin

-- Book I 01.15: reduce the actual response operator on the old
-- orthonormal support, before computing any probability.
theorem compression {I Y : Type*} [Fintype I] [Fintype Y] [DecidableEq I]
    (J : Matrix Y I ℝ) (R : Matrix I I ℝ) (S : Matrix Y Y ℝ)
    (iso : Jᴴ * J = 1) (natural : Jᴴ * S = R * Jᴴ) :
    Jᴴ * S * J = R := by
  rw [natural, Matrix.mul_assoc, iso, Matrix.mul_one]

-- Apply this to the same old input test, first locally, then through
-- the chronological word. The response can be a mixture (any linear
-- functional on the old matrices). The receiver's absolute scale is free.
theorem paid_from_projection {T X I Y : Type*}
    [Fintype T] [Fintype X] [Fintype I] [Fintype Y] [DecidableEq I]
    (μ h : X → ℝ) (r s u power : T → X → ℝ)
    (positive : ∀ x, 0 < μ x) (total : ∑ x, μ x = 1)
    (gross : ∀ t x, 0 < r t x) (prefixCode : ∀ t, ∑ x, r t x ≤ 1)
    (start : ∀ t x, μ x ≤ s t x) (finish : ∀ t x, μ x ≤ u t x)
    (joint : ∀ t x, power t x = r t x ^ 2 / (s t x * u t x))
    {f : ℝ} (hf : 0 < f)
    (origin : ∀ x, μ x * (∏ t, power t x) / f = μ x)
    (J : Matrix Y I ℝ) (R : Matrix I I ℝ) (localR paidR : Matrix Y Y ℝ)
    (eval : Matrix I I ℝ →ₗ[ℝ] ℝ) (nonzero : 0 < eval R)
    (iso : Jᴴ * J = 1) (direct : Jᴴ * localR = R * Jᴴ)
    (forward : Jᴴ * paidR = R * Jᴴ)
    (localReading : ∑ x, h x * μ x = eval (Jᴴ * localR * J))
    (paidReading : ∑ x, h x * (μ x * ∏ t, power t x) =
        eval (Jᴴ * paidR * J)) :
    ∀ t x, r t x = μ x ∧ s t x = μ x ∧ u t x = μ x := by
  rw [compression J R localR iso direct] at localReading
  rw [compression J R paidR iso forward] at paidReading
  exact paid_from_one_old_test μ h r s u power positive total gross prefixCode
    start finish joint (z := 1) zero_lt_one hf nonzero
    (by simpa only [one_mul] using origin) localReading
    (by simpa only [one_mul, mul_one] using paidReading)

-- On a fixed sign the projection is the identity in the old axis.
-- If a charged map is a lift of this same test, both local and pulled
-- back responses agree with their old values. No calibrated number.
theorem sign_projection {a b z f : ℝ} (hb : 0 < b)
    (localTest : a = b) (throughWord : a * f = b * z) :
    z = f := by
  apply mul_left_cancel₀ hb.ne'
  rwa [localTest, eq_comm] at throughWord

-- Every normalized test can survive an arbitrary common loss.
theorem conditional_blind {x y c : ℝ} (hc : c ≠ 0) :
    (c*x)/(c*y) = x/y := mul_div_mul_left x y hc

-- Even without a known gain, the composed response cannot stay nonzero
-- through a vanishing total if the detector effects are bounded.
theorem effective_floor {X : Type*} [Fintype X] (h w : X → ℝ)
    {b : ℝ} (weight : ∀ x, 0 ≤ w x) (effect : ∀ x, h x ≤ 1)
    (present : b ≤ ∑ x, h x * w x) :
    b ≤ ∑ x, w x := by
  refine present.trans (Finset.sum_le_sum fun x _ => ?_)
  exact mul_le_of_le_one_left (weight x) (effect x)

section TwoLines
open D0.Foundation.VerifiabilityNecessity

-- The same ledger X and the same statistic for each setting i of the
-- first reader, even when the other reader switches j. No assumption
-- about sampling the ledger follows from correct comparison alone.
theorem preserved_answer {P : VerificationProtocol} (V : VerificationContract P)
    {X : Type*} (x y : X → P.State) (line : Bool → Bool → P.Line)
    (c : P.Catalogue) (read : Bool → (X → Bool) → ℝ)
    (O : Bool → Bool → ℝ)
    (ledger : ∀ i j, O i j =
      read i (fun a => P.compare (line i j) c (P.record (x a)) (P.record (y a)))) :
    ∀ i, O i false = O i true := by
  intro i
  rw [ledger, ledger]
  exact congrArg (read i) (funext fun a =>
    verification_lines_agree V _ _ c c (x a) (y a))

-- Both readers use one passage. Time ends at the last requested
-- receipt. Unknown local gains may differ across readers and times.
theorem shared_word (O : Bool → Bool → ℝ) (L R : Bool → ℝ)
    (s : ℝ) (pair : ∀ i j, O i j = L i * R j * (if i || j then s else 1)) :
    O false true * O true false = O false false * O true true * s := by
  simp only [pair, Bool.false_or, Bool.true_or, if_true, Bool.false_eq_true, if_false]
  ring

-- The converse gives the full ambiguity under independent local
-- changes of units and explains why three entries do not identify s.
theorem realize_pair {a b c d s : ℝ} (ha : 0 < a) (hs : 0 < s)
    (cross : b * c = a * d * s) :
    ∃ l r : ℝ, b = a * r * s ∧ c = l * s ∧ d = l * r * s := by
  refine ⟨c / s, b / (a*s), ?_, ?_, ?_⟩
  · field_simp
  · field_simp
  · field_simp
    nlinarith [cross]

-- The scale is computed from the actual path to one old name A.
-- No compatibility assumption on the composite detector is used.
theorem paid_from_two_lines {P : VerificationProtocol} (V : VerificationContract P)
    {T X : Type*} [Fintype T] [Fintype X] (A : X)
    (μ : X → ℝ) (r s u power : T → X → ℝ)
    (positive : ∀ x, 0 < μ x) (total : ∑ x, μ x = 1)
    (gross : ∀ t x, 0 < r t x) (prefixCode : ∀ t, ∑ x, r t x ≤ 1)
    (start : ∀ t x, μ x ≤ s t x) (finish : ∀ t x, μ x ≤ u t x)
    (joint : ∀ t x, power t x = r t x ^ 2 / (s t x * u t x))
    {f : ℝ} (hf : 0 < f)
    (origin : ∀ x, μ x * (∏ t, power t x) / f = μ x)
    (x y : X → P.State) (line : Bool → Bool → P.Line)
    (c : P.Catalogue) (read : Bool → (X → Bool) → ℝ)
    (O : Bool → Bool → ℝ) (L R : Bool → ℝ)
    (visible : 0 < O false false * O true true)
    (ledger : ∀ i j, O i j =
      read i (fun a => P.compare (line i j) c (P.record (x a)) (P.record (y a))))
    (pair : ∀ i j, O i j =
      L i * R j * (if i || j then ∏ t, power t A else 1)) :
    ∀ t x, r t x = μ x ∧ s t x = μ x ∧ u t x = μ x := by
  have same := preserved_answer V x y line c read O ledger
  have cross := shared_word O L R _ pair
  have plain : O false false * O true true = O false false * O true true * (∏ t, power t A) := by
    conv_lhs => rw [same false, ← same true]
    exact cross
  have unit : (∏ t, power t A) = 1 :=
    mul_left_cancel₀ visible.ne' (plain.symm.trans (mul_one _).symm)
  have tie := (div_eq_iff hf.ne').mp (origin A)
  rw [unit] at tie
  exact D0GRExecution.paid_interval μ r s u power positive total gross prefixCode
    start finish joint (z := 1) zero_lt_one (mul_left_cancel₀ (positive A).ne' tie)
    (by simpa only [one_mul] using origin)

#print axioms preserved_answer
#print axioms shared_word
#print axioms realize_pair
#print axioms paid_from_two_lines
end TwoLines

#print axioms old_test
#print axioms paid_from_one_old_test
#print axioms compression
#print axioms paid_from_projection
#print axioms sign_projection
#print axioms conditional_blind
#print axioms effective_floor
end D0.Receipt
