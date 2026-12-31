import WasteThreshold

/-!
All compatible replacements can be made simultaneously on one tape.
Every suffix is tested at its own actual cut. No past is reset and
every prefix must remain solvent.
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
open D0.Shared

def cumulative (w : ℕ → ℕ) : ℕ → ℕ
  | 0 => 0
  | i+1 => cumulative w i + w i

theorem renew (f : ℕ → ℕ) (y : ℕ → Vertex) (i n : ℕ) :
    D0.Shared.total f (pairOf y) (i+1) n =
      max (D0.Shared.total f (pairOf y) i (n+1)) (f (i+1) + joint (y (i+1)).1 n) := by
  apply le_antisymm
  · obtain ⟨t,le,eq⟩ := tight f (pairOf y) (i+1) n
    rw [eq]
    by_cases old : t ≤ i
    · rw [show i+1-t+n=i-t+(n+1) by omega]
      exact le_max_of_le_left (posted f (pairOf y) i old _)
    rw [show t=i+1 by omega,Nat.sub_self,zero_add]
    exact le_max_right _ _
  apply max_le
  · obtain ⟨t,le,eq⟩ := tight f (pairOf y) i (n+1)
    rw [eq,show i-t+(n+1)=i+1-t+n by omega]
    exact posted f (pairOf y) (i+1) (Nat.le_succ_of_le le) n
  have h := posted f (pairOf y) (i+1) (le_refl _) n
  rw [Nat.sub_self,zero_add] at h
  exact h

variable (fund : Funded y f) {w : ℕ → ℕ}
include fund

theorem transfer_all (ok : ∀ i, compatible fund i (w i)) (i n : ℕ) :
    D0.Shared.total (cumulative w) (pairOf y) i n = cumulative w i + (account fund).quote i n () := by
  induction i generalizing n with
  | zero =>
    obtain ⟨t,le,eq⟩ := tight (cumulative w) (pairOf y) 0 n
    obtain ⟨j,lo,old⟩ := inherited_charge fund 0 n
    rw [Nat.eq_zero_of_le_zero lo] at old
    rw [Nat.eq_zero_of_le_zero le] at eq
    have cost := Nat.add_left_cancel old
    rw [eq,cost]
    rfl
  | succ i ih =>
    rw [renew,ih,show cumulative w (i+1) = cumulative w i+w i by rfl]
    have joined := ok i n
    omega

theorem on_one_tape (ok : ∀ i, compatible fund i (w i)) : Funded y (cumulative w) := by
  refine ⟨fund.edge,rfl,?_⟩
  intro i t le
  have old := posted (cumulative w) (pairOf y) i le 0
  have blank := quote_nat fund i 0
  rw [Nat.add_zero,← past _ _ _ _ le_rfl] at blank
  rw [Nat.add_zero,transfer_all fund ok] at old
  omega

theorem preserves_all (ok : ∀ i, compatible fund i (w i)) :
    menu (account fund) (account (on_one_tape fund ok)) := by
  apply (menu_readings _ _).mpr
  intro i n
  have old := total_paid (on_one_tape fund ok) i n
  rw [transfer_all fund ok] at old
  exact (Nat.add_left_cancel old).symm

theorem must_clip (other : Funded y g) (keep : menu (account fund) (account other)) (i : ℕ) :
    compatible fund i ((account other).spent i ()) := by
  intro n
  have same := (menu_readings _ _).mp keep
  rw [same,same]
  exact bill_update other i n

theorem clipping_iff (other : Funded y g) :
    menu (account fund) (account other) ↔
      ∀ i, min ((account other).spent i ()) (saturation fund i) = reduced fund i := by
  constructor
  · intro keep i
    exact (compatibility fund i _).mp (must_clip fund other keep i)
  intro clips
  let w i := (account other).spent i ()
  have ok (i : ℕ) : compatible fund i (w i) := (compatibility fund i _).mpr (clips i)
  have eq : ∀ i, cumulative w i = g i := by
    intro i
    induction i with
    | zero => exact other.zero.symm
    | succ i ih =>
      rw [cumulative,ih]
      exact paid_nat other i
  apply (menu_readings _ _).mpr
  intro i n
  have both := transfer_all fund ok i n
  rw [funext eq,← total_paid other] at both
  exact (Nat.add_left_cancel both).symm

#print axioms D0.Origin.Path.renew
#print axioms D0.Origin.Path.transfer_all
#print axioms D0.Origin.Path.on_one_tape
#print axioms D0.Origin.Path.preserves_all
#print axioms D0.Origin.Path.must_clip
#print axioms D0.Origin.Path.clipping_iff
end D0.Origin.Path
