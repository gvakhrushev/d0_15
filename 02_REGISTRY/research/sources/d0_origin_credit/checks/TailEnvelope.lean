import TailCharge

/-!
Attainability for each next name is part of the proof. The least
possible score agrees with the observed continuation weights on
one original history. No inference to selection of an actual path.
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
variable {a : Orders i s}
variable (h : Scale p r k) (fund : Funded (routeOf F) f) (rec : Record F)
  (V : VerificationContract P) (ready : supplies emit)
include h fund rec V ready

theorem least_offer (work : Expenses ℕ) (read : item F i 0 = ⟨s,a⟩)
    (e : Orders 1 (arriving i s a)) (m : ℕ) :
    IsLeast {v | offersPrice fund P emit work a e m v}
      (stepPrice p r k (arriving i s a) e) := by
  constructor
  · obtain ⟨G,g,other,rec',pre,word,same,_,live,_,ideal⟩ :=
      every_name h fund rec V emit work read e
    refine ⟨G,g,other,rec',pre,word,same,⟨1,live⟩,?_⟩
    apply (price_value h V ready other rec' live pre word m _).mpr
    rw [show rise p r k (routeOf G) g i = 0 from sub_eq_zero.mpr (ideal 1),add_zero]
  · rintro v ⟨G,g,other,rec',pre,word,_,⟨c,live⟩,paid⟩
    rw [(price_value h V ready other rec' live pre word m v).mp paid]
    exact le_add_of_nonneg_right (rise_nonneg _)

theorem price_matching (live : tests (account fund) () P emit work F c)
    (read : item F i 0 = ⟨s,a⟩) (e : Orders 1 (arriving i s a)) (m : ℕ) :
    ∃ v, IsLeast {v | offersPrice fund P emit work a e m v} v ∧
      Tendsto (fun n => empirical F s (D0.Bias.attach i s a e) n / empirical F s a n)
        atTop (𝓝 (p ^ (-v))) :=
  ⟨_,least_offer h fund rec V ready work read e m,
    law h V ready (retained fund) rec live a e⟩

theorem envelope_law (live : tests (account fund) () P emit work F c)
    (read : item F i 0 = ⟨s,a⟩) (m : ℕ) :
    let J := stepPrice p r k (arriving i s a)
    let Q := D0.Bias.weight r 1 (arriving i s a)
    (∀ e, IsLeast {v | offersPrice fund P emit work a e m v} (J e)) ∧
    (∀ e, Tendsto (fun n => empirical F s (D0.Bias.attach i s a e) n / empirical F s a n)
      atTop (𝓝 (Q e))) ∧
    Forecast.probability Q ∧ (∀ e, Q e = p ^ (-J e)) ∧
    (∀ w, Forecast.probability w → Forecast.entropy p w ≤ Forecast.expected w J ∧
      (Forecast.entropy p w = Forecast.expected w J ↔ w = Q)) := by
  intro J Q
  have normal := Forecast.predicted_law h (arriving i s a)
  refine ⟨fun e => least_offer h fund rec V ready work read e m,?_,normal⟩
  intro e
  unfold Q
  rw [normal.2.1 e]
  exact law h V ready (retained fund) rec live a e

#print axioms D0.Origin.Path.least_offer
#print axioms D0.Origin.Path.price_matching
#print axioms D0.Origin.Path.envelope_law
end D0.Origin.Path
