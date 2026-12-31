import LinkShort

/-!
A yes answer is witnessed by an executable list. State-aware composition
always holds. Allowing an independently obtained first quote to stand in
for the actual prefix is a different statement.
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

def admits (x : Run D Ω) (v : Ω) (i n b : ℕ) : Prop :=
  ∃ t ≤ b, x.possible i n v t

theorem budget : admits x v i n b ↔ x.quote i n v ≤ b := by
  refine ⟨?_,fun le => ⟨_,le,x.quoted i n v⟩⟩
  rintro ⟨t,le,w,go,goal,pay⟩
  have p := x.against i n v w go goal
  rw [pay] at p
  exact (Nat.cast_le.mp p).trans le

theorem asks_at (x : Run D Ω) (v : Ω) (i n : ℕ) :
    IsLeast {b | admits x v i n b} (x.quote i n v) :=
  ⟨budget.mpr le_rfl,fun _ h => budget.mp h⟩

theorem through_actual (paid : x.spent i v ≤ b) (yes : admits x v (i+1) n c) :
    admits x v i (n+1) (b+c) := budget.mpr
  ((x.join i n v).trans (add_le_add paid (budget.mp yes)))

/-- Unconditional joint report from two positive reports. The second
one is read at the actual state. The first is a feasibility answer. -/
def combines (x : Run D Ω) (v : Ω) (i n : ℕ) : Prop :=
  ∀ b c, admits x v i 1 b → admits x v (i+1) n c → admits x v i (n+1) (b+c)

theorem combines_iff : combines x v i n ↔
    x.quote i (n+1) v ≤ x.quote i 1 v + x.quote (i+1) n v := by
  constructor
  · intro ok
    exact budget.mp (ok _ _ (budget.mpr le_rfl) (budget.mpr le_rfl))
  intro le b c left right
  exact budget.mpr (le.trans (add_le_add (budget.mp left) (budget.mp right)))

theorem spent_one (x : Run D Ω) (v : Ω) (i : ℕ) :
    (x.spent i v:ℝ) = x.priceAt v i 1 := by
  rw [← x.paid i v]
  simp only [Run.priceAt,Run.prefixAt,List.append_nil]

theorem exact_combines (ok : x.HasRun v i 1) (n : ℕ) : combines x v i n := by
  have eq := (spent_one x v i).trans (correct_price ok)
  have same : x.spent i v = x.quote i 1 v := by exact_mod_cast eq
  intro b c left right
  exact through_actual (same.trans_le (budget.mp left)) right

/-- Require a single move to the literal next vertex of the actual path. -/
def sameName (fund : Funded y f) (i b : ℕ) : Prop :=
  let a := account fund
  let q := a.here i ()
  ∃ t ≤ b, device.executable q [(y (i+1),t)] ∧
    a.goal q 1 (device.run q [(y (i+1),t)]) ∧
    device.totalPrice q [(y (i+1),t)] = (t:ℝ)

variable (fund : Funded y f)
include fund

theorem quote_nat (i n : ℕ) :
    f i + (account fund).quote i n () = dueAt y f i (i+n) := by
  have u := bill_at fund i n
  exact_mod_cast (show (f i:ℝ) + ((account fund).quote i n ():ℝ) =
    (dueAt y f i (i+n):ℝ) by linarith)

theorem paid_nat (i : ℕ) :
    f i + (account fund).spent i () = f (i+1) := by
  have u := spent_one (account fund) () i
  rw [amount] at u
  exact_mod_cast (show (f i:ℝ) + ((account fund).spent i ():ℝ) =
    (f (i+1):ℝ) by linarith)

theorem same_name (i b : ℕ) :
    sameName fund i b ↔ admits (account fund) () i 1 b := by
  constructor
  · rintro ⟨t,le,go,goal,price⟩
    exact ⟨t,le,_,go,goal,price⟩
  intro yes
  let B := account (continues fund i)
  have e := quote_nat fund i 1
  have pr : f i = dueAt y f i i := past _ _ _ _ le_rfl
  have t : dueAt y f i (i+1)-dueAt y f i i = (account fund).quote i 1 () := by omega
  refine ⟨_,t.trans_le (budget.mp yes),?_⟩
  have ok := B.observed i 1 ()
  have win := ok.2.2
  rw [← ok.2.1] at win
  simp only [Run.prefixAt,List.append_nil] at win
  change device.executable ((account fund).here i ()) (B.step i ()) ∧
    _ ∧ device.totalPrice ((account fund).here i ()) (B.step i ()) = _
  rw [preserved fund (continues fund i) (past y f i)]
  exact ⟨B.live i (),win,by simp [B,account,advance,device,ProspectiveDynamics.totalPrice]⟩

#print axioms D0.Origin.Path.budget
#print axioms D0.Origin.Path.asks_at
#print axioms D0.Origin.Path.through_actual
#print axioms D0.Origin.Path.combines_iff
#print axioms D0.Origin.Path.spent_one
#print axioms D0.Origin.Path.exact_combines
#print axioms D0.Origin.Path.quote_nat
#print axioms D0.Origin.Path.paid_nat
#print axioms D0.Origin.Path.same_name
end D0.Origin.Path
