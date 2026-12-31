import Alphabet

/-!
A single old input is drawn separately from the preparation. No one
chooses a tape using a future outcome. A public instrument is allowed
any internal state. On-time equal packet answers update it by the same
rule. Only the parser sees the unused suffix and the source port.
-/
noncomputable section
namespace D0.Origin.Blind
open D0.ScenePrice D0.Bias D0.Stationary
open D0.Foundation.VerifiabilityNecessity MeasureTheory Filter
open scoped Classical

variable {Ω R : Type} {d L : ℕ} {a : Shipping d L Ω} {t : Dictionary d L}

structure Port (a : Shipping d L Ω) where
  State : Type
  init : Ω → State
  step : (y : Ω) → (i : ℕ) → State → (Packet d (steps L) (a.loc (a.turn y i)) → Prop) → State
  check : ℕ → State → Option Bool

namespace Port
variable (q : Port a) (t : Dictionary d L) (slots : Ω → ℕ → ℝ)

def direct (y : Ω) : ℕ → q.State
  | 0 => q.init y
  | i+1 => q.step y i (direct y i) (fun u => a.issue (a.turn y i) = u)

/-- There is one flat list, no list of packet lengths. Time is
the cumulative number of signs removed from that initial list. -/
def run (y : Ω) (w : List Bool) : ℕ → Option (q.State × List Bool)
  | 0 => some (q.init y,w)
  | i+1 => do
      let (s,v) ← run y w i
      let (answer,tail) ← tagged (t (a.loc (a.turn y i))) v
      if ((w.length - tail.length:ℕ):ℝ) ≤ slots y i then
        some (q.step y i s answer,tail)
      else none

theorem feeds (y : Ω) (w : ℕ → List Bool) (n : ℕ)
    (available : ∀ i < n, ((tape w (i+1)).length:ℝ) ≤ slots y i ∧
      ∀ tail, tagged (t (a.loc (a.turn y i))) (w i ++ tail) =
        some ((fun u => a.issue (a.turn y i) = u),tail)) (suffix : List Bool) :
    q.run t slots y (tape w n ++ suffix) n = some (q.direct y n,suffix) := by
  induction n generalizing suffix with
  | zero => rfl
  | succ i ih =>
    have go := available i (by omega)
    have old := ih (fun j le => available j (by omega)) (w i ++ suffix)
    rw [← List.append_assoc,← tape_step] at old
    rw [run,old]
    simp [go.2,go.1,direct]

variable [MeasurableSpace Ω] [MeasurableSpace R] (μ : Measure Ω) (ν : Measure R)
  (draw : R → List Bool) (P : VerificationProtocol)

/-- Success is required on fresh inputs. On the old port, a false
acceptance must have zero product measure. Silence there is allowed. -/
def sound :=
  ∃ l r : P.State, l ≠ r ∧
    (∀ᵐ y ∂μ, ∃ n : ℕ, ∀ line cat, q.check n (q.direct y (n+1)) =
      some (P.compare line cat (P.record l) (P.record l))) ∧
    ∀ᵐ z ∂μ.prod ν, ∀ n s v b,
      q.run t slots z.1 (draw z.2) (n+1) = some (s,v) → q.check n s = some b →
      ∀ line cat, P.compare line cat (P.record l) (P.record r) = b

end Port

variable [MeasurableSpace R] {ν : Measure R} {draw : R → List Bool}

/-- Any finite legal prefix has a chance, however small, to be supplied.
The old source is never asked to guess a particular infinite sequence. -/
def support (ν : Measure R) (draw : R → List Bool) :=
  ∀ head : List Bool, Written head → ν {z | ∃ rest, draw z = head ++ rest} ≠ 0

variable [MeasurableSpace Ω] {μ : Measure Ω} {P : VerificationProtocol}
  {q : Port a} {slots : Ω → ℕ → ℝ} [IsProbabilityMeasure ν]

/-- A much smaller support can suffice. One minimum-cost spelling per
finite emitted list suffices. The test never needs all spellings of a name. -/
def samples (a : Shipping d L Ω) (t : Dictionary d L) (μ : Measure Ω)
    (ν : Measure R) (draw : R → List Bool) :=
  ∀ᵐ y ∂μ, ∀ n : ℕ, ∃ w : ℕ → List Bool,
    ν {z | ∃ rest, draw z = tape w (n+1) ++ rest} ≠ 0 ∧
    ∀ i ≤ n, (∀ tail, tagged (t (a.loc (a.turn y i))) (w i ++ tail) =
      some ((fun u => a.issue (a.turn y i) = u),tail)) ∧
      ∀ v : List Bool, (∀ tail, tagged (t (a.loc (a.turn y i))) (v ++ tail) =
        some ((fun u => a.issue (a.turn y i) = u),tail)) → (w i).length ≤ v.length

omit [IsProbabilityMeasure ν] in
theorem supply (a : Shipping d L Ω) (ready : support ν draw) (known : ∀ s, Knows (t s)) :
    samples a t μ ν draw := by
  refine ae_of_all _ fun y n => ?_
  choose w length exactWord using fun j => least_word (known _) (a.issue (a.turn y j))
  exact ⟨w,ready _ (list w (n+1) (fun i _ => funded (exactWord i))),
    fun i _ => ⟨exactWord i,fun v accepts => (length i).le.trans (least_paid (known _) accepts)⟩⟩

theorem exposed (V : VerificationContract P) (ready : samples a t μ ν draw)
    (ok : q.sound t slots μ ν draw P) :
    ∀ᵐ y ∂μ, ∃ n, ¬ a.Replay t y n (slots y) := by
  obtain ⟨l,r,diff,accept,reject⟩ := ok
  obtain ⟨line,line',_⟩ := V.line_nontrivial.exists_pair_ne
  obtain ⟨cat⟩ := V.catalogue_nonempty
  filter_upwards [accept,Measure.ae_ae_of_ae_prod reject,ready] with y genuine blind sample
  obtain ⟨n,yes⟩ := genuine
  refine ⟨n,?_⟩
  rintro ⟨old,path⟩
  obtain ⟨w,prob,read⟩ := sample n
  have budget (i : ℕ) (lo : i ≤ n) : ((tape w (i+1)).length:ℝ) ≤ slots y i := by
    refine le_trans ?_ (path i lo).1
    rw [tape_length,tape_length]
    exact Nat.cast_le.mpr (Finset.sum_le_sum fun j hit =>
      (read j (by have := Finset.mem_range.mp hit; omega)).2 _
        (path j (by have := Finset.mem_range.mp hit; omega)).2)
  obtain ⟨seed,⟨rest,same⟩,correct⟩ :=
    Measure.exists_mem_of_measure_ne_zero_of_ae prob (ae_restrict_of_ae blind)
  have parsed : q.run t slots y (draw seed) (n+1) = some (q.direct y (n+1),rest) := by
    rw [same]
    exact q.feeds t slots y w (n+1) (fun i hi => ⟨budget i (by omega),(read i (by omega)).1⟩) rest
  have contradiction := correct n _ _ _ parsed (yes line cat) line' cat
  rw [V.correct,V.correct,decide_eq_true diff,decide_eq_false (by simp)] at contradiction
  cases contradiction

theorem recover (V : VerificationContract P) (ready : samples a t μ ν draw)
    (ok : q.sound t slots μ ν draw P) (known : ∀ s, Knows (t s)) :
    ∃ probe : Shipping.Trial P μ a t, probe.slots = slots :=
  a.makes t known slots V (exposed V ready ok)

#print axioms D0.Origin.Blind.Port.feeds
#print axioms D0.Origin.Blind.supply
#print axioms D0.Origin.Blind.exposed
#print axioms D0.Origin.Blind.recover
end D0.Origin.Blind
