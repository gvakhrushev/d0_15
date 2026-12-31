import RoundFreedom
import RoundEscape

/-!
On a tested named history one can take every allowed combination
of columns. All remain on the same prepared execution up to the cut.
All pass the original long trials, and fit at every successive date.
-/
noncomputable section
namespace D0.Origin.Path
open D0.ScenePrice D0.Stationary D0.Far D0.Bias D0.JointTest D0.Origin.Competition
open D0.Foundation.VerifiabilityNecessity D0.Foundation.EndogenousActionQuantum
open D0.Meter D0.Shared Filter Serial
open scoped Classical Topology

variable {p r k : ℝ} {i j n l d t M N c : ℕ} {s u : Zone}
  {y : ℕ → Vertex} {f : ℕ → ℕ} {F : ∀ d, D0.Bias.Stream d ℕ}
  {P : VerificationProtocol} {R : Type} {emit : R → List Bool} {work : Expenses ℕ}

variable {g : ℕ → ℕ}

theorem column_pace (h : Scale p r k) (fund : Funded y f) (other : Funded y g)
    (old : ∀ j ≤ i, f j = g j) (pick : columns p r k fund g i) :
    pace (account other) () k := by
  intro ε pos
  obtain ⟨B,lim⟩ := recovers fund h i ε pos
  refine ⟨B+1,fun j => ?_⟩
  have cost := lim j
  rw [amount,Nat.zero_add] at cost ⊢
  have same : dueAt y f i 0 = g 0 :=
    (past _ _ _ _ (Nat.zero_le i)).symm.trans (old 0 (Nat.zero_le i))
  have cap : g j ≤ dueAt y f i j + 1 := by
    by_cases early : j ≤ i
    · rw [← old _ early,← past _ _ _ j early]
      omega
    obtain ⟨l,rfl⟩ := Nat.exists_eq_add_of_le (by omega : i ≤ j)
    have branch := (digit_offer h fund (show 0 < l by omega) _).mp (pick l (by omega))
    unfold askPrice at branch
    rw [← quote_nat fund]
    omega
  have real : (g j:ℝ) ≤ ↑(dueAt y f i j) + (1:ℝ) := by exact_mod_cast cap
  rw [same] at cost
  linarith

theorem every_tested_choice (h : Scale p r k) (sharp : SharpPrices p r k)
    (fund : Funded (routeOf F) f) (rec : Record F) (V : VerificationContract P)
    (ready : supplies emit) (live : tests (account fund) () P emit work F c)
    (old : ∀ j ≤ i, f j = g j) :
    columns p r k fund g i ↔ ∃ other : Funded (routeOf F) g,
      samePreparation fund other i ∧ acceptsAll (account other) F ∧
      tests (account other) () P emit work F 1 ∧
      ∀ j ≥ i, fitsHere p other rec P emit work j := by
  constructor
  · intro pick
    let other := solvent_columns h sharp fund old pick
    have al := ((uniform_readers h V (retained fund) rec ready).mp ⟨_,live⟩).1
    have all : acceptsAll (account other) F := fun {_} v {_} _ _ =>
      sound h v rec (spread h V ready (retained fund) rec live) other (column_pace h fund other old pick)
    have pass := probes h al (all V emit work).2.2.2
    refine ⟨other,⟨fun j le => preserved fund other (fun t lt => old _ (lt.trans le)),?_⟩,
      all,pass,fun j le => (fits_here_iff h other rec V ready pass j).mpr ?_⟩
    · intro j lt
      change [advance (routeOf F) f j] = [advance (routeOf F) g j]
      rw [advance,advance,old _ lt,old j lt.le]
    exact inside_span (no_rise_columns fund old pick (j+1)) le (by omega)
  rintro ⟨other,_,_,pass,fit⟩
  exact (all_choices h sharp fund old).mpr ⟨other,fun d =>
    (frequency_window h other rec V ready pass i d).mp (fun j le _ => fit j le)⟩

#print axioms D0.Origin.Path.column_pace
#print axioms D0.Origin.Path.every_tested_choice
end D0.Origin.Path
