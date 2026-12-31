import TailWaste
import TailTolerance

/-!
An empirical fit must include the measured price of the actual
continuation, not merely an alternative with the same next name.
All other prices must be attainable on exactly that old preparation.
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
variable {a : Orders i s} {e : Orders 1 (arriving i s a)} {m : ℕ}

def representsActual (p : ℝ) (fund : Funded (routeOf F) f) (rec : Record F)
    (P : VerificationProtocol) (emit : R → List Bool) (work : Expenses ℕ)
    (a : Orders i s) (e : Orders 1 (arriving i s a)) (m : ℕ) :=
  ∃ (w : Orders 1 (arriving i s a) → ℝ) (Z : ℝ),
    (∀ b, offersPrice fund P emit work a b m (w b)) ∧ pricedAt rec fund a e m (w e) ∧
    ∀ b, Tendsto (fun n => Z*(empirical F s (D0.Bias.attach i s a b) n /
          empirical F s a n)) atTop (𝓝 (p ^ (-(w b))))

variable (h : Scale p r k) (fund : Funded (routeOf F) f) (rec : Record F)
  (V : VerificationContract P) (ready : supplies emit) (live : tests (account fund) () P emit work F c)
include h fund rec V ready live

theorem fits_iff (read : item F i 0 = ⟨s,a⟩)
    (word : item F (i+1) 0 = ⟨s,D0.Bias.attach i s a e⟩) (m : ℕ) :
    representsActual p fund rec P emit work a e m ↔ stableSpan p r k (routeOf F) f i 1 := by
  let J := stepPrice p r k (arriving i s a)
  constructor
  · rintro ⟨w,Z,cover,at_e,all⟩
    have eq := (fit_frequencies h fund rec V ready live read w cover Z).mp all
    have t := (price_value h V ready fund rec live read word m _).mp at_e
    rw [eq.2] at t
    exact sub_eq_zero.mp (show rise p r k (routeOf F) f i = 0 by linarith)
  intro ok
  have cover (b) : offersPrice fund P emit work a b m (J b) :=
    (least_offer h fund rec V ready work read b m).1
  refine ⟨J,1,cover,(price_value h V ready fund rec live read word m _).mpr ?_,
    (fit_frequencies h fund rec V ready live read J cover 1).mpr ⟨rfl,rfl⟩⟩
  rw [show rise p r k (routeOf F) f i = 0 from sub_eq_zero.mpr ok,add_zero]

theorem approx_requires_saving (read : item F i 0 = ⟨s,a⟩)
    (word : item F (i+1) 0 = ⟨s,D0.Bias.attach i s a e⟩)
    (w : Orders 1 (arriving i s a) → ℝ)
    (covered : ∀ b, offersPrice fund P emit work a b m (w b))
    (measured : pricedAt rec fund a e m (w e)) (z : ℝ)
    (fit : ∀ b, |w b-stepPrice p r k (arriving i s a) b-z| ≤ 1/10) :
    servesRights fund i 1 := by
  have low := bounded_offsets h V ready fund w covered z fit e
  have eq := (price_value h V ready fund rec live read word m _).mp measured
  by_contra bad
  linarith [detectable_loss h fund bad]

#print axioms D0.Origin.Path.fits_iff
#print axioms D0.Origin.Path.approx_requires_saving
end D0.Origin.Path
