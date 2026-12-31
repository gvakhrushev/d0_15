import WasteBound

/-!
Keep the old stopping task. Also retain, from the start of the test,
the positive permissions and budget capabilities required at each cut.
This is an explicit stronger goal, not an assertion that M1 demands it.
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
variable {S : Type} {σ : ℕ → S} {a l t₀ : ℕ}

def rights (q r : Tape) :=
  (∀ m, permitted q m → permitted r m) ∧
    ∀ n b, answersAt q n b → answersAt r n b

def keepGoal (fund : Funded y f) (d n : ℕ) (q : Tape) :=
  SingleBill.goal ((account fund).here d ()) n q ∧
    ∀ i, d < i → i ≤ d+n → rights ((account fund).here i ()) (recallAt q i)

theorem rights_of_menu (b : Funded y f) (a : Funded y g)
    (same : menu (account b) (account a)) (i : ℕ) :
    rights ((account b).here i ()) ((account a).here i ()) := by
  refine ⟨?_,?_⟩
  · intro m ok
    exact ((same i [m] 1).1.mp ⟨ok,trivial⟩).1
  intro n c
  change answersAt (D0.Stationary.tape f y i) n c → answersAt (D0.Stationary.tape g y i) n c
  rw [reads_at b,reads_at a,(menu_readings b a).mp same]
  exact id

variable (fund : Funded y f)
include fund

theorem covers_small {q : Tape} (yes : keepGoal fund d n q) (τ : ℕ → ℕ) :
    smallRequest fund τ d (d+n) q := by
  refine ⟨yes.1.1,?_⟩
  intro j after late
  obtain ⟨moves,asks⟩ := yes.2 (j+1) (by omega) late
  have ok : answersAt ((account fund).here (j+1) ()) (τ j)
      ((account fund).quote (j+1) (τ j) ()) := (reads_at fund _ _ _).mpr le_rfl
  exact ⟨asks _ _ ok,fun _ u ne => moves _ (two_allowed fund (j+1) u ne)⟩

theorem keep_actual (d n : ℕ) :
    keepGoal fund d n (device.run ((account fund).here d ()) ((account fund).prefixAt d n ())) := by
  have ok := (account fund).observed d n ()
  rw [ok.2.1]
  refine ⟨ok.2.2,fun i _ le => ?_⟩
  change rights _ (recallAt (D0.Stationary.tape f y (d+n)) i)
  rw [recall_earlier _ _ _ _ le]
  exact ⟨fun _ => id,fun _ _ => id⟩

theorem at_start (d : ℕ) :
    (account fund).here d () = (account (cut_bill fund d)).here d () :=
  preserved fund (cut_bill fund d) (fun j le => (keeps_past fund d j le).symm)

theorem keeps_every (d n : ℕ) :
    keepGoal fund d n (device.run ((account fund).here d ())
      ((account (cut_bill fund d)).prefixAt d n ())) := by
  have ok := (account (cut_bill fund d)).observed d n ()
  rw [at_start fund d,ok.2.1]
  refine ⟨?_,fun i _ le => ?_⟩
  · rw [at_start fund d]
    exact ok.2.2
  change rights _ (recallAt (D0.Stationary.tape _ y (d+n)) i)
  rw [recall_earlier _ _ _ _ le]
  exact rights_of_menu fund (cut_bill fund d) (cut_menu fund d) i

theorem compare_finite (d n : ℕ) {τ : ℕ → ℕ} (tight : attains fund τ)
    (w : List Move) (yes : smallRequest fund τ d (d+n) (finish ((account fund).here d ()) w)) :
    (account (cut_bill fund d)).priceAt () d n ≤ device.totalPrice ((account fund).here d ()) w := by
  have cap := (prefix_bound fund tight w yes (d+n) (by omega) le_rfl).1
  let q := (account fund).here d ()
  have lo : (cumulative (trim fund d) (d+n):ℝ) ≤ ((finish q w).now : ℝ) := by
    rw [Tape.now,show (finish q w).depth = d+n from yes.1]
    exact Nat.cast_le.mpr cap
  rw [D0.Meter.ledger] at lo
  have start : q.now = f d := by simp [q,account,Tape.now,D0.Stationary.tape]
  rw [start] at lo
  rw [amount,keeps_past fund d _ le_rfl]
  exact sub_le_iff_le_add'.mpr lo

#print axioms D0.Origin.Path.rights_of_menu
#print axioms D0.Origin.Path.covers_small
#print axioms D0.Origin.Path.keep_actual
#print axioms D0.Origin.Path.at_start
#print axioms D0.Origin.Path.keeps_every
#print axioms D0.Origin.Path.compare_finite
end D0.Origin.Path
