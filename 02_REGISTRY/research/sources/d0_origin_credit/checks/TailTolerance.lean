import TailNormalize

/-!
The constant factor in a fit may be entirely unknown.  If the log
errors share a band of radius one tenth, no error exceeds one fifth.
All candidates must be attainable from the same old tape.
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

open D0.Bias.EdgeBill
variable {a : Orders i s} {m : ℕ}

theorem bounded_offsets (h : Scale p r k) (V : VerificationContract P) (ready : supplies emit)
    (fund : Funded (routeOf F) f) (w : Orders 1 (arriving i s a) → ℝ)
    (covered : ∀ e, offersPrice fund P emit work a e m (w e)) (z : ℝ)
    (fit : ∀ e, |w e-stepPrice p r k (arriving i s a) e-z| ≤ 1/10) (e) :
    w e-stepPrice p r k (arriving i s a) e ≤ 1/5 := by
  let J := stepPrice p r k (arriving i s a)
  change ∀ e, |w e-J e-z| ≤ 1/10 at fit
  change w e-J e ≤ 1/5
  by_contra! large
  have high (b) : J b < w b := by linarith [(abs_le.mp (fit b)).1,(abs_le.mp (fit e)).2]
  obtain ⟨x,t,lt⟩ := split_names (arriving i s a)
  have sep : 1/5 < 2*J t-2*J x ∧ 2*J t-2*J x < 4/5 := by
    obtain ⟨lo,hi⟩ := tariff_spacing h lt
    unfold J stepPrice potential
    unfold potential at lo hi
    constructor <;> linarith
  obtain ⟨l,left⟩ := costly_offer h V ready fund (covered x) (high x)
  obtain ⟨n,right⟩ := costly_offer h V ready fund (covered t) (high t)
  let D := carryDue p r k (routeOf F) f i
  change (l:ℝ) = 2*J x + (D+(w x-J x)) at left
  change (n:ℝ) = 2*J t + (D+(w t-J t)) at right
  have above : (l:ℝ) < n := by linarith [sep.1,(abs_le.mp (fit x)).2,(abs_le.mp (fit t)).1]
  have below : (n:ℝ) < l + 1 := by linarith [sep.2,(abs_le.mp (fit x)).1,(abs_le.mp (fit t)).2]
  have more : l < n := by exact_mod_cast above
  have less : n < l + 1 := by exact_mod_cast below
  omega

#print axioms D0.Origin.Path.bounded_offsets
end D0.Origin.Path
