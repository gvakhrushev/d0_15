import PathArchive
import PathDichotomy

/-!
An unconditional existence result in the verification model. A fixed
expensive execution is chosen before the cut, the size of the desired
saving, the independent verifier or the counterfactual tariff.
-/
noncomputable section
namespace D0.Origin.Path
open D0.ScenePrice D0.Stationary D0.Far D0.Bias D0.JointTest D0.Origin.Competition
open D0.Foundation.VerifiabilityNecessity D0.Foundation.EndogenousActionQuantum
open Filter
open scoped Classical Topology

variable {Ω : Type} {D : ProspectiveDynamics} {x : Run D Ω} {v : Ω}
  {p r k : ℝ} {N w d i j n K L M c b : ℕ} {P : VerificationProtocol}
  {t u : Dictionary d d} {z z' : Zone}

open Serial
variable {R : Type} {emit : R → List Bool} {A : Stream d ℕ} {work : Expenses ℕ}

variable {F : ∀ d : ℕ, D0.Bias.Stream d ℕ} {s : Zone} {g q : ℕ}

open D0.Meter
variable {y : ℕ → Vertex} {f g : ℕ → ℕ}
open D0.Foundation.M1ClassAdmissibility
variable {b₀ a₀ : Run device Unit} {H U : ℕ → ℕ}

def switched (H : ℕ → ℕ) (i j : ℕ) := H j - H i

theorem after_saving (ok : improves b₀ a₀ F (switched H i)) (sp : Sparse H) :
    (∀ j ≤ i, b₀.here j () = a₀.here j ()) ∧
    (∀ j < i, b₀.step j () = a₀.step j ()) ∧
    ∀ n, makes b₀ () i n (a₀.priceAt () i n) ∧
      b₀.priceAt () i n = a₀.priceAt () i n + (H (i+n)-H i:ℕ) := by
  have past (j) (le : j ≤ i) : switched H i j = 0 := Nat.sub_eq_zero_of_le (sp.grows le)
  exact ⟨fun j le => ok.2.2.2.2.2.2.1 j (past j le),
    fun j le => ok.2.2.2.2.2.2.2 j ((past (j+1) le).trans (past j le.le).symm),
    replay_saving ok (past i le_rfl)⟩

theorem grows_forever (i B : ℕ) :
    ∃ m : ℕ, ∀ n ≥ m, B < switched Nat.sqrt i (i+n) := by
  let a := B+i.sqrt+1
  refine ⟨a*a,fun n large => ?_⟩
  have hi : a ≤ (i+n).sqrt := Nat.le_sqrt.mpr (large.trans (Nat.le_add_left _ _))
  unfold switched
  unfold a at hi
  omega

theorem real_runs :
    VerificationContract archive ∧
    (∀ l, M1ClassAdmissible (verificationCatalogueSystem archive) l) ∧
    Serial.supplies Serial.spell ∧
    ∃ F : ∀ d : ℕ, D0.Bias.Stream d ℕ, Record F ∧ aligned F ∧
    ∃ b : Run device Unit, acceptsAll b F ∧
      (∀ work, tests b () archive Serial.spell work F 1) ∧
      (∀ {U}, Savings Nat.sqrt U → ∃ a : Run device Unit, improves b a F U) ∧
      ∀ i, ∃ a : Run device Unit, improves b a F (switched Nat.sqrt i) ∧
        (∀ j ≤ i, b.here j () = a.here j ()) ∧
        (∀ j < i, b.step j () = a.step j ()) ∧
        (∀ n, makes b () i n (a.priceAt () i n) ∧
          b.priceAt () i n = a.priceAt () i n + ((i+n).sqrt-i.sqrt:ℕ)) ∧
        ∀ B : ℕ, ∃ m : ℕ, ∀ n ≥ m, a.priceAt () i n+B < b.priceAt () i n ∧
          ¬ b.HasRun () i n ∧
          ∀ line cat tag, archive.compare line cat
            (archive.record (tag,b.prefixAt i n ())) (archive.record (tag,a.prefixAt i n ())) = true := by
  obtain ⟨p,r,h⟩ := D0.Stationary.roots
  obtain ⟨rec,_,align,light⟩ := generated .a h
  obtain ⟨b,live,offers⟩ := economical h squares rec light
  refine ⟨checks,independent_lines,Serial.extends_all Serial.internal.1,made .a h,rec,align,
    b,live,fun work => probes h align (live checks Serial.spell work).2.2.2,offers,?_⟩
  intro i
  obtain ⟨a,ok⟩ := offers (after_cut squares i)
  have gain := after_saving (H:=Nat.sqrt) (i:=i) ok squares
  refine ⟨a,ok,gain.1,gain.2.1,gain.2.2,fun B => ?_⟩
  obtain ⟨m,late⟩ := grows_forever i B
  refine ⟨m,fun n le => ⟨?_,distinguishes (U:=switched Nat.sqrt i) ok
    (i:=i) (Nat.sub_self _) (Nat.zero_lt_of_lt (late n le))⟩⟩
  rw [(gain.2.2 n).2]
  exact add_lt_add_right (Nat.cast_lt.mpr (late n le)) _

#print axioms D0.Origin.Path.after_saving
#print axioms D0.Origin.Path.grows_forever
#print axioms D0.Origin.Path.real_runs
end D0.Origin.Path
