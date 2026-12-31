import BlindLaw

/-!
A sequence of start marks fixed before the observations. The parser
can charge one marker for a batch. No end lengths or free separators
are supplied. The lengths used by the proof are never passed to it.
-/
noncomputable section
namespace D0.Origin.Batch
open D0.ScenePrice D0.Bias D0.JointTest D0.Origin.Blind
open D0.Foundation.VerifiabilityNecessity MeasureTheory Filter

variable {A : Type} {g : A → Prop} {T : Ticket A} {w v : List Bool}
  {Ω R : Type} {d L : ℕ} {a : Shipping d L Ω}

def missing (keep : Bool) : ℕ := if keep then 0 else 2
def saved (keep : ℕ → Bool) (n : ℕ) := ∑ i ∈ Finset.range n, missing (keep i)
def read (keep : Bool) (T : Ticket A) (w : List Bool) := if keep then tagged T w else parse T w
def trim (keep : Bool) (w : List Bool) := if keep then w else w.drop 2

theorem short (yes : ∀ tail, tagged T (w ++ tail) = some (g,tail)) (b : Bool) :
    Written (trim b w) ∧ (trim b w).length + missing b = w.length ∧
      ∀ tail, read b T (trim b w ++ tail) = some (g,tail) := by
  have paid := Blind.funded yes
  cases b
  · have old := yes []
    rw [List.append_nil] at old
    match w with
    | [] => cases old
    | false::q => cases old
    | [true] => cases old
    | true::true::_ => cases old
    | true::false::q =>
      have legal : Written q := by cases paid; assumption
      exact ⟨legal,by simp [trim,missing],yes⟩
  · exact ⟨paid,rfl,yes⟩

theorem pay (b : Bool) (yes : read b T w = some (g,v)) :
    amount T g + v.length ≤ w.length + missing b := by
  cases b
  · exact paid (t:=T) (w:=true::false::w) yes
  · exact paid yes

variable (q : Port a) (keep : ℕ → Bool) (t : Dictionary d L) (slots : Ω → ℕ → ℝ)

def run (y : Ω) (w : List Bool) : ℕ → Option (q.State × List Bool)
  | 0 => some (q.init y,w)
  | i+1 => do
      let (s,v) ← run y w i
      let (answer,tail) ← read (keep i) (t (a.loc (a.turn y i))) v
      if ((w.length - tail.length:ℕ):ℝ) ≤ slots y i then
        some (q.step y i s answer,tail)
      else none

theorem feeds (y : Ω) (w : ℕ → List Bool) (n : ℕ)
    (available : ∀ i < n, ((tape w (i+1)).length:ℝ) ≤ slots y i ∧
      ∀ tail, read (keep i) (t (a.loc (a.turn y i))) (w i ++ tail) =
        some ((fun u => a.issue (a.turn y i) = u),tail)) (suffix : List Bool) :
    run q keep t slots y (tape w n ++ suffix) n = some (q.direct y n,suffix) := by
  induction n generalizing suffix with
  | zero => rfl
  | succ i ih =>
    have go := available i (by omega)
    have old := ih (fun j le => available j (by omega)) (w i ++ suffix)
    rw [← List.append_assoc,← tape_step] at old
    rw [run,old]
    simp [go.2,go.1,Port.direct]

variable [MeasurableSpace Ω] [MeasurableSpace R] (μ : Measure Ω) (ν : Measure R)
  (draw : R → List Bool) (P : VerificationProtocol)

def sound :=
  ∃ l r : P.State, l ≠ r ∧
    (∀ᵐ y ∂μ, ∃ n : ℕ, ∀ line cat, q.check n (q.direct y (n+1)) =
      some (P.compare line cat (P.record l) (P.record l))) ∧
    ∀ᵐ z ∂μ.prod ν, ∀ n s v b,
      run q keep t slots z.1 (draw z.2) (n+1) = some (s,v) → q.check n s = some b →
      ∀ line cat, P.compare line cat (P.record l) (P.record r) = b

#print axioms D0.Origin.Batch.short
#print axioms D0.Origin.Batch.pay
#print axioms D0.Origin.Batch.feeds
end D0.Origin.Batch
