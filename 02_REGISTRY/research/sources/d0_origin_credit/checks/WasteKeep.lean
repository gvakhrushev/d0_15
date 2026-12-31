import WasteReduce

/-!
An arbitrary finite contender at the old device. At any earlier cut,
read only the initial segment of its physical record. Enabling one more
future comparison is allowed. No extension of the contender is assumed.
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

/-- The past reconstructed from the actual terminal tape. -/
def recallAt (q : Tape) (j : ℕ) := D0.Stationary.tape q.balance q.point j

theorem recall_earlier (y : ℕ → Vertex) (f : ℕ → ℕ) (i j : ℕ) (le : j ≤ i) :
    recallAt (D0.Stationary.tape f y i) j = D0.Stationary.tape f y j := by
  simp only [recallAt,D0.Stationary.tape,Tape.mk.injEq,true_and]
  constructor <;> funext t <;>
    rw [min_eq_left ((min_le_right t j).trans le)]

def answersAt (q : Tape) (n b : ℕ) : Prop :=
  ∃ t ≤ b, ∃ w : List Move, device.executable q w ∧
    SingleBill.goal q n (finish q w) ∧ device.totalPrice q w = (t:ℝ)

theorem reads_at (b : Funded y f) (i n c : ℕ) :
    answersAt (D0.Stationary.tape f y i) n c ↔ (account b).quote i n () ≤ c :=
  budget (x:=account b) (v:=()) (i:=i) (n:=n) (b:=c)

def pressure (q : Tape) (i n : ℕ) :=
  D0.Shared.total q.balance (pairOf q.point) i n

theorem pressure_low {q : Tape} (ok : answersAt (recallAt q i) n b) :
    pressure q i n ≤ q.balance i+b := by
  obtain ⟨t,le,w,_,win,pay⟩ := ok
  let r := recallAt q i
  change SingleBill.goal r n (finish r w) at win
  obtain ⟨depth,tests⟩ := (SingleBill.endpoint _ _ _).mp win
  change (finish r w).depth=i+n at depth
  obtain ⟨j,lj,eq⟩ := D0.Shared.tight q.balance (pairOf q.point) i n
  have paid := tests j (by omega)
  obtain ⟨lo,hi⟩ := D0.Meter.old r w (t:=j) lj
  rw [lo,hi,depth,Nat.add_zero,Nat.add_zero,show i+n-j=i-j+n by omega] at paid
  have bound : pressure q i n ≤ (finish r w).now := by
    rw [pressure,eq]
    simpa only [r,recallAt,D0.Stationary.tape,Tape.zone,min_eq_left lj,pairOf,D0.Shared.joint]
      using paid
  have ledger := D0.Meter.ledger r w
  change device.totalPrice r w = _ at pay
  have start : r.now = q.balance i := by simp [r,recallAt,Tape.now,D0.Stationary.tape]
  rw [pay,start] at ledger
  have cost : (finish r w).now = q.balance i+t := by exact_mod_cast ledger
  omega

def firstVertexOf (s : Zone) : Vertex := ⟨s,⟨0,by cases s <;> decide⟩⟩

def twoMoves (s : Zone) (q : Tape) : Prop :=
  ∀ v : Zone, s ≠ v → permitted q (firstVertexOf v,price s 1)

theorem two_allowed (a : Funded y f) (i : ℕ) :
    twoMoves (y i).1 ((account a).here i ()) := by
  intro v ne
  rw [SingleBill.next]
  change _ ∧ SingleBill.fits (D0.Stationary.tape f y i) price 1 (price (y i).1 1)
  rw [ordinary_at a]
  exact ⟨by simpa only [firstVertexOf,account,Tape.zone,D0.Stationary.tape,min_self] using ne,le_rfl⟩

theorem zone_from_permission {s : Zone} (q : Tape) (j : ℕ)
    (can : twoMoves s (recallAt q j)) : s = q.zone j := by
  by_contra neq
  have no := (SingleBill.next _ _).mp (can _ neq)
  exact no.1 (by simp [firstVertexOf,recallAt,Tape.zone,D0.Stationary.tape])

theorem same_past (fund : Funded y f) (d n : ℕ) (w : List Move) :
    pressure (finish ((account fund).here d ()) w) d n = f d+(account fund).quote d n () := by
  rw [pressure,total_paid]
  let r : Tape := D0.Stationary.tape f y d
  let q := finish r w
  have eq (i : ℕ) (le : i ≤ d) : q.balance i + D0.Shared.fee (pairOf q.point i) (d-i+n) =
      f i + D0.Shared.fee (pairOf y i) (d-i+n) := by
    have known := D0.Meter.old r w (t:=i) le
    change q.balance i + D0.Shared.joint (q.zone i) _ = _
    rw [known.1,known.2]
    simp only [r,D0.Stationary.tape,Tape.zone,min_eq_left le,pairOf,D0.Shared.joint]
  change D0.Shared.total q.balance (pairOf q.point) d n = _
  apply le_antisymm
  · obtain ⟨t,le,hit⟩ := D0.Shared.tight q.balance (pairOf q.point) d n
    rw [hit,eq t le]
    exact D0.Shared.posted f (pairOf y) d le n
  obtain ⟨t,le,hit⟩ := D0.Shared.tight f (pairOf y) d n
  rw [hit,← eq t le]
  exact D0.Shared.posted q.balance (pairOf q.point) d le n

#print axioms D0.Origin.Path.recall_earlier
#print axioms D0.Origin.Path.reads_at
#print axioms D0.Origin.Path.pressure_low
#print axioms D0.Origin.Path.two_allowed
#print axioms D0.Origin.Path.zone_from_permission
#print axioms D0.Origin.Path.same_past
end D0.Origin.Path
