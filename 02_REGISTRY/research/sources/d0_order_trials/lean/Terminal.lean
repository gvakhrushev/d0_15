import Extinction

/-!
Construct a trial with a fixed reader. This is an admissible mathematical
service, not a demonstration that a particular physical device can execute
all of these replacements. The verifier sees a mismatch or a ledger of
packet fees and public slots. It is not allowed to observe the source bit.
-/
noncomputable section
namespace D0.Bias
open D0.ScenePrice D0.Stationary MeasureTheory Filter
open D0.Foundation.VerifiabilityNecessity
open scoped Classical

variable {Ω : Type} {d L : ℕ}
namespace Shipping
variable (a : Shipping d L Ω) (t : Dictionary d L) (ok : ∀ s, Knows (t s))
  (slots : Ω → ℕ → ℝ)

def comes (w : ℕ → List Bool) (y : Ω) (n : ℕ) : Prop :=
  ∀ i ≤ n, ((tape w (i+1)).length:ℝ) ≤ slots y i ∧
    ∀ tail, tagged (t (a.loc (a.turn y i))) (w i ++ tail) =
      some ((fun q => a.issue (a.turn y i)=q),tail)

def fees (y : Ω) (i : ℕ) :=
  least (t (a.loc (a.turn y i))) (ok _) (a.issue (a.turn y i))

def invoice (y : Ω) (n : ℕ) : List (ℕ × ℝ) :=
  (List.range (n+1)).map fun i =>
    (∑ j ∈ Finset.range (i+1), a.fees t ok y j, slots y i)

def fitsAll (l : List (ℕ × ℝ)) := ∀ w ∈ l, (w.1:ℝ) ≤ w.2

theorem ledger (y : Ω) (n : ℕ) :
    a.Replay t y n (slots y) ↔ fitsAll (a.invoice t ok slots y n) := by
  constructor
  · rintro ⟨w,h⟩ e he
    obtain ⟨i,hi,rfl⟩ := List.mem_map.mp he
    have p := Nat.le_of_lt_succ (List.mem_range.mp hi)
    apply le_trans _ (h i p).1
    rw [tape_length]
    apply Nat.cast_le.mpr
    exact Finset.sum_le_sum fun j hj => least_paid (ok _)
      (h j ((Nat.le_of_lt_succ (Finset.mem_range.mp hj)).trans p)).2
  · intro all
    choose w len code using fun i => least_word (ok _) (a.issue (a.turn y i))
    refine ⟨w,fun i hi => ⟨?_,code i⟩⟩
    have h := all _ (List.mem_map_of_mem (f:=fun j =>
      (∑ l ∈ Finset.range (j+1), a.fees t ok y l, slots y j))
      (List.mem_range.mpr (Nat.lt_succ_of_le hi)))
    rw [tape_length]
    simp only [len]
    exact h

abbrev Source (Ω : Type) := Ω × Option (ℕ → List Bool)
abbrev Ledger := Option (List (ℕ × ℝ))

/-- A shortage of the received prefix or any disagreement of the two
outputs is visible. An old word which arrived on time and printed the
same packet leaves exactly the same evidence. -/
def retained (n : ℕ) : Source Ω → Ledger
  | (y,none) => some (a.invoice t ok slots y n)
  | (y,some w) => if a.comes t slots w y n then some (a.invoice t ok slots y n) else none

def inspect : Ledger → Option Bool
  | none => some true
  | some l => if fitsAll l then none else some false

variable [MeasurableSpace Ω] {μ : Measure Ω} {P : VerificationProtocol}

include ok

/-- Two fixed states from the original D0 contract. One and the same
verifier is sound on every address, line and catalogue. -/
theorem makes (V : VerificationContract P)
    (done : ∀ᵐ y ∂μ, ∃ n, ¬ a.Replay t y n (slots y)) :
    ∃ z : Trial P μ a t, z.slots = slots := by
  obtain ⟨l,r,ne⟩ := V.state_nontrivial.exists_pair_ne
  refine ⟨{ Outcome := Source Ω
            Record := Ledger
            actual := fun y => (y,none)
            left := fun _ => l
            right := fun o => if o.2.isSome then r else l
            same := by simp
            view := a.retained t ok slots
            slots := slots
            replace := ?_
            check := fun _ => inspect
            sound := ?_
            ends := ?_ },rfl⟩
  · rintro y n ⟨w,hit⟩
    have yes : a.comes t slots w y n := hit
    exact ⟨(y,some w), by simp [retained,yes], by simpa using ne⟩
  · rintro n ⟨y,_|w⟩ b e line cat
    · rw [V.correct]
      simp only [retained,inspect] at e
      split at e
      · contradiction
      · simp [← Option.some.inj e]
    · by_cases yes : a.comes t slots w y n
      · have good := (a.ledger t ok slots y n).mp ⟨w,yes⟩
        simp [retained,yes,inspect,good] at e
      · simp [retained,yes,inspect] at e
        simp [V.correct,ne,← e]
  · filter_upwards [done] with y hy
    obtain ⟨n,no⟩ := hy
    have e := mt (a.ledger t ok slots y n).mpr no
    exact ⟨n,false,by simp [retained,inspect,e]⟩

#print axioms ledger
#print axioms makes
end Shipping
end D0.Bias
