import TailRoute

/-!
An offered score is measured by two actual address comparisons and
the complete quoted price difference. No optimum, partition function,
Boltzmann law, stationarity or choice of correction is in the definition.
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
variable {G : ∀ d, D0.Bias.Stream d ℕ} {g : ℕ → ℕ}
  {a : Orders i s} {e : Orders 1 (arriving i s a)} {m : ℕ} {v : ℝ}

def pricedAt (rec : Record G) (other : Funded (routeOf G) g)
    (a : Orders i s) (e : Orders 1 (arriving i s a)) (m : ℕ) (v : ℝ) :=
  let T := i+1+m
  ∃ L H, returns (named rec other) a T L ∧
    returns (named rec other) (D0.Bias.attach i s a e) T H ∧
    Tendsto (fun n => quotedStep other i T n - SameRun.increment L H n) atTop (𝓝 v)

def offersPrice (fund : Funded (routeOf F) f) (P : VerificationProtocol)
    (emit : R → List Bool) (work : Expenses ℕ)
    (a : Orders i s) (e : Orders 1 (arriving i s a)) (m : ℕ) (v : ℝ) :=
  ∃ G : ∀ d, D0.Bias.Stream d ℕ, ∃ g, ∃ other : Funded (routeOf G) g, ∃ rec : Record G,
    item G i 0 = ⟨s,a⟩ ∧ item G (i+1) 0 = ⟨s,D0.Bias.attach i s a e⟩ ∧
    samePreparation fund other i ∧ (∃ c, tests (account other) () P emit work G c) ∧
    pricedAt rec other a e m v

theorem has_name (rec : Record G) (read : item G i 0 = ⟨s,a⟩)
    (endAt : item G (i+1) 0 = ⟨s,D0.Bias.attach i s a e⟩) :
    localInfo p r k (routeOf G) i = stepPrice p r k (arriving i s a) e := by
  rw [localInfo,reached rec a read,reached rec _ endAt,D0.Bias.complete,stepPrice]

variable (h : Scale p r k) (V : VerificationContract P) (ready : supplies emit)
include h V ready

theorem price_value (other : Funded (routeOf G) g) (rec : Record G)
    (live : tests (account other) () P emit work G c)
    (read : item G i 0 = ⟨s,a⟩) (endAt : item G (i+1) 0 = ⟨s,D0.Bias.attach i s a e⟩)
    (m : ℕ) (v : ℝ) :
    pricedAt rec other a e m v ↔
      v = stepPrice p r k (arriving i s a) e + rise p r k (routeOf G) g i := by
  let J := stepPrice p r k (arriving i s a) e
  let T := i+1+m
  obtain ⟨L,H,l,r',_,credit,_⟩ :=
    prices h V ready (retained other) rec live (named rec other) a e m
  have lim := (quoted_step_limit other h i T).sub credit
  rw [has_name rec read endAt,
    show 2*stepPrice p r k _ e + rise p r k (routeOf G) g i - stepPrice p r k _ e =
      J + rise p r k (routeOf G) g i by unfold J; ring] at lim
  refine ⟨?_,fun eq => ⟨L,H,l,r',eq.symm ▸ lim⟩⟩
  rintro ⟨X,Y,one,two,found⟩
  obtain ⟨A,_,first,_⟩ := refund h V ready (retained other) rec live (named rec other) a
    (show i ≤ T by unfold T; omega)
  obtain ⟨B,_,last,_⟩ := refund h V ready (retained other) rec live (named rec other)
    (D0.Bias.attach i s a e) (show i+1 ≤ T by unfold T; omega)
  have aa := ((first X).mp one).trans ((first L).mp l).symm
  have bb := ((last Y).mp two).trans ((last H).mp r').symm
  rw [aa,bb] at found
  exact tendsto_nhds_unique found lim

#print axioms D0.Origin.Path.has_name
#print axioms D0.Origin.Path.price_value
end D0.Origin.Path
