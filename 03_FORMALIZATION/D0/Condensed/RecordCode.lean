import D0.Condensed.RecordCut
import D0.Condensed.GoldenMarkovPartition

/-!
# Raw histories and the golden shift

A is true in a raw word and encodes as 0. B is false and encodes as 10.
A cut ending on the 1 includes that last B without charging another choice.
-/

namespace D0.Condensed.Records

open Function D0.CondensedAnchor

theorem split_history (s : History) : ∃ a t, s = put a t :=
  ⟨s 0, drop s, (put_drop s).symm⟩

def tape (s : History) : ℕ → Bool
  | 0 => !(s 0)
  | n+1 => if s 0 then tape (drop s) n else
      match n with
      | 0 => false
      | k+1 => tape (drop s) k

theorem tape_A (s : History) : tape (put true s) = put false (tape s) := by
  funext n
  match n with
  | 0 => rfl
  | 1 => rfl
  | k+2 => rfl

theorem tape_B (s : History) : tape (put false s) = put true (put false (tape s)) := by
  funext n
  match n with
  | 0 => rfl
  | 1 => rfl
  | k+2 => rfl

theorem tape_golden (s : History) : IsGoldenWord (tape s) := by
  intro n
  induction n using Nat.strong_induction_on generalizing s with
  | h n ih =>
    obtain ⟨a, t, rfl⟩ := split_history s
    cases a with
    | true =>
      rw [tape_A]
      cases n with
      | zero => simp
      | succ k => exact ih k (by omega) t
    | false =>
      rw [tape_B]
      match n with
      | 0 => exact fun _ => rfl
      | 1 => exact fun h => Bool.false_ne_true h |>.elim
      | k+2 => exact ih k (by omega) t

def code (s : History) : GoldenSFT := ⟨tape s, tape_golden s⟩

theorem agree_put (n : ℕ) (a b : Bool) (s t : History) :
    Agree (n+1) (put a s) (put b t) ↔ a = b ∧ Agree n s t := by
  constructor
  · intro e
    exact ⟨e 0 (by omega), fun j hj => e (j+1) (by omega)⟩
  · rintro ⟨he, ht⟩ j hj
    cases j with
    | zero => exact he
    | succ j => exact ht j (by omega)

theorem agree_zero (s t : History) : Agree 0 s t := fun j hj => by omega

/-- A block of h coded symbols carries precisely the cut of budget h.
This also handles a missing final zero, including h=1 and first letter B. -/
theorem cut_eq_iff_tape (h : ℕ) (s t : History) :
    cut h s = cut h t ↔ Agree h (tape s) (tape t) := by
  induction h using Nat.strong_induction_on generalizing s t with
  | h h ih =>
    cases h with
    | zero => exact iff_of_true (by simp) (agree_zero _ _)
    | succ n =>
      obtain ⟨a, u, rfl⟩ := split_history s
      obtain ⟨b, v, rfl⟩ := split_history t
      rw [cut_put, cut_put, List.cons.injEq]
      cases a <;> cases b
      · rw [tape_B, tape_B, agree_put]
        cases n with
        | zero => simp [cost, agree_zero]
        | succ n =>
          rw [agree_put]
          simpa [cost] using ih n (by omega) u v
      · simp [tape_B, tape_A, agree_put]
      · simp [tape_A, tape_B, agree_put]
      · rw [tape_A, tape_A, agree_put]
        simpa [cost] using ih n (by omega) u v

theorem tape_local (j : ℕ) : IsLocallyConstant (fun s => tape s j) :=
  local_of_prefix (j+1) fun s t h =>
    (cut_eq_iff_tape (j+1) s t).mp (cut_of_agree _ h) j (by omega)

theorem continuous_tape : Continuous tape := continuous_pi fun j => (tape_local j).continuous

/-- The parser reads the Boolean tape directly. Its cursor consumes one bit
for A and two for B. Legality of the second bit is used in `tape_parse`. -/
private def parseBits (u : History) : ℕ → Bool
  | 0 => !(u 0)
  | n+1 => parseBits (if u 0 then drop (drop u) else drop u) n

def parse (w : GoldenSFT) : ℕ → Bool := parseBits w.val

theorem parse_decompose (w : GoldenSFT) :
    parse w = put (!(w.val 0)) (parse (if w.val 0 then w.shift.shift else w.shift)) := by
  funext n
  cases n with
  | zero => rfl
  | succ n =>
    change parseBits (if w.val 0 then drop (drop w.val) else drop w.val) n =
      parseBits (if w.val 0 then w.shift.shift else w.shift).val n
    cases w.val 0 <;> rfl

@[simp] theorem tape_parse (w : GoldenSFT) : tape (parse w) = w.val := by
  funext n
  induction n using Nat.strong_induction_on generalizing w with
  | h n ih =>
    rw [parse_decompose w]
    cases h : w.val 0 with
    | false =>
      simp only [Bool.not_false, Bool.false_eq_true, if_false, tape_A]
      cases n with
      | zero => exact h.symm
      | succ n => exact ih n (by omega) w.shift
    | true =>
      simp only [Bool.not_true, if_true, tape_B]
      match n with
      | 0 => exact h.symm
      | 1 => exact (w.property 0 h).symm
      | k+2 => exact ih k (by omega) w.shift.shift

@[simp] theorem code_parse (w : GoldenSFT) : code (parse w) = w :=
  Subtype.ext (tape_parse w)

theorem tape_injective : Injective tape := by
  intro s t e
  funext n
  have he := (cut_eq_iff_tape (2*(n+1)) s t).mpr (fun j _ => congrFun e j)
  exact agree_of_cut (n+1) _ le_rfl he n (by omega)

@[simp] theorem parse_code (s : History) : parse (code s) = s :=
  tape_injective (tape_parse (code s))

def goldenEquiv : History ≃ GoldenSFT where
  toFun := code
  invFun := parse
  left_inv := parse_code
  right_inv := code_parse

/-- Finite concatenation counts precisely the existing exponent of cylWeight. -/
def encodeWord : List Bool → List Bool
  | [] => []
  | true :: u => false :: encodeWord u
  | false :: u => true :: false :: encodeWord u

theorem encodeWord_length (u : List Bool) : (encodeWord u).length = weightExp u := by
  induction u with
  | nil => rfl
  | cons a u ih => cases a <;> simp [encodeWord, ih, cost] <;> omega

theorem tape_prepend (u : List Bool) (s : History) :
    tape (prepend u s) = prepend (encodeWord u) (tape s) := by
  induction u with
  | nil => rfl
  | cons a u ih => cases a <;> simp [prepend, encodeWord, tape_A, tape_B, ih]

/-- A cut ending after an unpaired 1 costs exactly h+1. -/
theorem cost_last (n : ℕ) (s : History) :
    weightExp (cut (n+1) s) = n+1 + (if tape s n then 1 else 0) := by
  induction n using Nat.strong_induction_on generalizing s with
  | h n ih =>
    obtain ⟨a, t, rfl⟩ := split_history s
    cases a with
    | true =>
      rw [cut_put, weight_cons, tape_A]
      cases n with
      | zero => simp [cost, weightExp]
      | succ n =>
        change 1 + weightExp (cut (n+1) t) = n+1+1 + (if tape t n then 1 else 0)
        rw [ih n (by omega)]
        omega
    | false =>
      rw [cut_put, weight_cons, tape_B]
      match n with
      | 0 => simp [cost, weightExp]
      | 1 => simp [cost, weightExp, put]
      | k+2 =>
        change 2 + weightExp (cut (k+1) t) = k+2+1 + (if tape t k then 1 else 0)
        rw [ih k (by omega)]
        omega

end D0.Condensed.Records
