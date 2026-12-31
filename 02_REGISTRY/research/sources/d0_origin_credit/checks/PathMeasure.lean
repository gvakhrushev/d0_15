import PathPair

/-!
Recover a single physical step from two thresholds at a shared end,
using only the names, the announced trees and the early verification
answers. The prices recovered this way include any avoidable work.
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


def known (A : Stream d ℕ) (t u : Dictionary d d) (N w i m : ℕ) :=
  let K := Calendar.width d
  let j := Calendar.frame N K m
  (D0.Shared.joint .a N:ℝ) + w*(j+1:ℕ) +
    (sumAt (A.send d) t u i (m+1):ℝ) - (Batch.saved (Calendar.keep N K) (m+1):ℝ)

theorem add_back (x : Run D Ω) (v : Ω) (A : Stream d ℕ) (t u : Dictionary d d)
    (N w i m : ℕ) : leftOver x v A t u N w i m + known A t u N w i m =
      x.priceAt v i (N*(Calendar.frame N (Calendar.width d) m+2)) := by
  unfold leftOver known
  dsimp only
  ring

def measured (x : Run D Ω) (v : Ω) (P : VerificationProtocol) (emit : R → List Bool)
    (A : Stream d ℕ) (t u : Dictionary d d) (N L w i : ℕ) (a : ℝ) :=
  ∃ b c : ℕ, lastFailure (byPair x v P emit A t u L w i 0) b ∧
    lastFailure (byPair x v P emit A t u N w (i+1) (w+3)) c ∧
    a = ((b:ℝ)+known A t u L w i 0) - ((c:ℝ)+known A t u N w (i+1) (w+3))

structure Settings (A : Stream d ℕ) (t u : Dictionary d d) (w N L : ℕ) : Prop where
  dated : Pairing d w N L
  jump : ∀ i, A.jump i = i+d
  left : OneReader.fits_all d .a d t
  right : OneReader.fits_all d .b d u

theorem fixed_readers (h : Scale p r k) (pair : Pairing d w N L) (jump : ∀ i, A.jump i = i+d) :
    ∃ t u, Settings A t u w N L := by
  obtain ⟨t,left⟩ := OneReader.table h pair.depth pair.depth .a
  obtain ⟨u,right⟩ := OneReader.table h pair.depth pair.depth .b
  exact ⟨t,u,pair,jump,left,right⟩

variable (h : Scale p r k) (V : VerificationContract P) (ready : supplies emit)
  (old : SingleBill.retest x) (settings : Settings A t u w N L)
include h V ready old settings

theorem observe (i : ℕ) (a : ℝ) :
    measured x v P emit A t u N L w i a ↔ a = x.priceAt v i 1 := by
  have pair := settings.dated
  have left (s) : Knows (t s) := fun a => ⟨_,(settings.left s).2.1 a⟩
  have right (s) : Knows (u s) := fun a => ⟨_,(settings.right s).2.1 a⟩
  have pn : 0 < N := Nat.zero_lt_of_lt (both_fit pair).1
  have pl : 0 < L := Nat.zero_lt_of_lt (both_fit pair).2
  have first (j) (le : j ≤ 0) : 0 ≤ leftOver x v A t u L w i j := by
    rw [Nat.eq_zero_of_le_zero le]
    exact ample h old pair.depth settings.jump pl settings.left settings.right (by omega)
      ((first_slot pair).1.trans_le (by decide)) (first_slot pair).2
  have second (j) (le : j ≤ w+3) : 0 ≤ leftOver x v A t u N w (i+1) j :=
    ample h old pair.depth settings.jump pn settings.left settings.right le
      (each_slot pair j le).1 (each_slot pair j le).2
  obtain ⟨b,agree,charge⟩ := last_failure V ready pl left right first
  obtain ⟨c,same,pay⟩ := last_failure V ready pn left right second
  have diff : ((b:ℝ)+known A t u L w i 0) - ((c:ℝ)+known A t u N w (i+1) (w+3)) =
      x.priceAt v i 1 := by
    rw [← charge,← pay,add_back,add_back,(first_slot pair).1,(at_second pair).1]
    have common := pair.sameEnd
    rw [show L*(0+2)=1+N*(1+2) by omega,x.chain]
    ring
  constructor
  · rintro ⟨b',c',gb,gc,rfl⟩
    rw [(agree _).mp gb,(same _).mp gc,diff]
  exact fun eq => ⟨b,c,(agree _).mpr rfl,(same _).mpr rfl,eq.trans diff.symm⟩

#print axioms D0.Origin.Path.add_back
#print axioms D0.Origin.Path.fixed_readers
#print axioms D0.Origin.Path.observe
end D0.Origin.Path
