import SharedBoundary

/-!
Two ordinary reads use one physical balance. The remaining reservation is
an actual ticket, not a price postulate. It can be fixed once for all cuts.
-/
noncomputable section
namespace D0.Origin.Serial
open D0.ScenePrice D0.Bias D0.Stationary D0.Far D0.JointTest D0.Origin.Competition
open D0.Foundation.VerifiabilityNecessity D0.Foundation.EndogenousActionQuantum
open MeasureTheory Filter
open scoped Classical

variable {Ω : Type} {D : ProspectiveDynamics} {x : Run D Ω}
  {p r k : ℝ} {N w d j : ℕ} {C : ℕ → Prop} {W F : ℕ → ℕ} {P : VerificationProtocol}
  {z : Zone} {a : Shipping d d Ω} {t u : Dictionary d d}


def reserve (N : ℕ) := Ticket (Orders N Zone.a ⊕ Orders N Zone.a)

def keeps (R : reserve N) := Ticket.covers R (D0.Shared.question (.a,.a) N)

def paidUp (x : Run D Ω) (N w : ℕ) (v : Ω) (j b : ℕ) :=
  ∃ R : reserve N, keeps R ∧
    ((R.work + w*(j+1) + b : ℕ):ℝ) ≤ x.priceAt v 0 (N*(j+2)) + 2

def free (x : Run D Ω) (N w : ℕ) (v : Ω) (j : ℕ) :=
  x.priceAt v 0 (N*(j+2))-(D0.Shared.joint .a N:ℝ)-w*(j+1:ℕ)

/-- Use a single certificate for the whole sequence of receipts. -/
theorem fixed (pos : 0 < N) :
    ∃ R : reserve N, keeps R ∧ R.work = D0.Shared.joint .a N+2 ∧
      ∀ S : reserve N, keeps S → R.work ≤ S.work := by
  obtain ⟨R,high,ok⟩ := (D0.Shared.packing (.a,.a) N (D0.Shared.joint .a N+2)).mpr
    (D0.Shared.covers _ _)
  have lo (S : reserve N) (yes : keeps S) : D0.Shared.joint .a N+2 ≤ S.work := by
    have size := (D0.Shared.packing (.a,.a) N S.work).mp ⟨S,le_rfl,yes⟩
    have small := D0.Shared.shortage pos (.a,.a)
    by_contra! bad
    exact small.not_ge (size.trans (Nat.fib_mono (by unfold D0.Shared.joint at bad; omega)))
  exact ⟨R,ok,le_antisymm high (lo R ok),fun S yes => high.trans (lo S yes)⟩

theorem affordable (pos : 0 < N) (v : Ω) (j b : ℕ) :
    paidUp x N w v j b ↔ (b:ℝ) ≤ free x N w v j := by
  obtain ⟨R,ok,eq,low⟩ := fixed pos
  unfold free
  constructor
  · rintro ⟨S,yes,cost⟩
    have more := low S yes
    rw [eq] at more
    have hi : (D0.Shared.joint .a N:ℝ)+2 ≤ S.work := by exact_mod_cast more
    push_cast at cost ⊢
    linarith
  · intro left
    refine ⟨R,ok,?_⟩
    rw [eq]
    push_cast at left ⊢
    linarith

/-- The cash identity includes the handling of the first period. -/
theorem difference (x : Run D Ω) (v : Ω) (j : ℕ) :
    free x N w v j + 2*(j+1:ℕ) =
      SingleBill.room x N w v j + w*(j+1:ℕ) + 2*(j:ℝ) := by
  unfold free SingleBill.room
  push_cast
  ring

theorem advance (x : Run D Ω) (v : Ω) (j : ℕ) :
    free x N w v (j+1) + w = free x N w v j + x.priceAt v (N*(j+2)) N := by
  unfold free
  rw [show N*(j+1+2) = N*(j+2)+N by ring,x.chain,zero_add]
  push_cast
  ring

#print axioms D0.Origin.Serial.fixed
#print axioms D0.Origin.Serial.affordable
#print axioms D0.Origin.Serial.difference
#print axioms D0.Origin.Serial.advance
end D0.Origin.Serial
