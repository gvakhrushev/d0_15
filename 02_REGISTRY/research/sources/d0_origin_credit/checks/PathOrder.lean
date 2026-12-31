import PathWords

/-!
The old order is read twice from the same physical actions. Service
is required only after any fixed cutoff. A uniform reader may choose a
different slot and leaf at each occurrence, as in the original question.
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

/-- At every cut the short and long report use the same reader on the
actual initial state and executed list. -/
structure Reading (x : Run D Ω) (v : Ω) (F : ∀ d : ℕ, D0.Bias.Stream d ℕ) where
  decode : ∀ d, D.State → List D.Action → Item d
  issued : ∀ i d, decode d (x.here i v) (x.prefixAt i d v) = item F d i

variable {Q : Type}

/-- The cutoff belongs to the problem. The cost bound and the tree
are common to all subsequent appearances. -/
def serves (event : Q → ℕ → Prop) (slot : Type) (M w : ℕ) :=
  ∃ T : slot → Ticket Q, (∀ j, (T j).work ≤ w) ∧
    ∀ i ≥ M, ∀ q, event q i → ∃ j, ∃ f ∈ (T j).outputs, ∀ r, f r ↔ q=r

theorem coverage (event : Q → ℕ → Prop) (S : Finset Q) (slot : Type) (M w : ℕ)
    (all : ∀ q ∈ S, ∃ i ≥ M, event q i)
    (only : ∀ i ≥ M, ∀ q, event q i → q ∈ S) :
    serves event slot M w ↔ Addressable {a // a ∈ S} slot w := by
  have ok : ∀ q : {q // q ∈ S}, Isolated id q.val := fun _ _ h => h
  have cor := reference_iff (name:=fun q : {q // q ∈ S} => q.val) Subtype.val_injective id slot w
  rw [and_iff_right ok] at cor
  rw [← cor]
  constructor
  · rintro ⟨T,cap,yes⟩
    refine ⟨T,cap,fun q => ?_⟩
    obtain ⟨i,late,hit⟩ := all _ q.property
    exact yes i late q.val hit
  · rintro ⟨T,cap,yes⟩
    exact ⟨T,cap,fun i late q hit => yes ⟨q,only i late q hit⟩⟩

variable (read : Reading x v F)

def readout (a : Orders q z) (i : ℕ) :=
  read.decode q (x.here i v) (x.prefixAt i q v) = ⟨z,a⟩

def prior (a : Whole d z K n) := readout read (orderEquiv (3*n+K) d z a)
def together (u : Orders d z) (a : Whole d z K n) (i : ℕ) :=
  prior read a i ∧ readout read u i

theorem agree (rec : Record F) (u : Orders d z) (a : Whole d z K n) (i : ℕ) :
    together read u a i ↔ prior read a i ∧ a.1 = u := by
  unfold together prior readout
  rw [read.issued,read.issued]
  constructor
  · rintro ⟨long,short⟩
    have earlier := initial rec i d z a.1 _ a.2 long
    exact ⟨long,eq_of_heq (Sigma.mk.inj (earlier.symm.trans short)).2⟩
  · rintro ⟨long,rfl⟩
    exact ⟨long,initial rec i d z a.1 _ a.2 long⟩

def full (u : Orders d z) (K n M : ℕ) :=
  let t := arriving d z u
  serves (prior read : Whole d z K n → ℕ → Prop) (Orders n t × Orders n t) M

def cut (u : Orders d z) (K n M : ℕ) :=
  let t := arriving d z u
  serves (together read u : Whole d z K n → ℕ → Prop) (Orders n t × Orders n t) M

theorem restricted (u : Orders d z) (K n M w : ℕ) :
    full read u K n M w → cut read u K n M w := by
  rintro ⟨T,pay,all⟩
  exact ⟨T,pay,fun i more a got => all i more a got.1⟩

#print axioms D0.Origin.Path.coverage
#print axioms D0.Origin.Path.agree
#print axioms D0.Origin.Path.restricted
end D0.Origin.Path
