import TailCommon

/-!
Locate a transition by decoding the actual prefixes of the one
retained run. No use of an independently sampled transition matrix.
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

theorem reached (rec : Record F) (a : Orders d s)
    (read : item F d 0 = ⟨s,a⟩) :
    (routeOf F d).1 = arriving d s a := by
  obtain ⟨u,x,_,first,last,_⟩ := pieces rec 0 0 d
  have same : u=s := congrArg Sigma.fst (first.symm.trans read)
  subst u
  have eq : x=a := eq_of_heq (Sigma.mk.inj (first.symm.trans read)).2
  subst x
  rw [Nat.zero_add] at last
  rw [route_zone rec,last]

theorem named_transition (rec : Record F) (d : ℕ) :
    ∃ s, ∃ a : Orders d s, ∃ e : Orders 1 (arriving d s a),
      item F d 0 = ⟨s,a⟩ ∧
      item F (d+1) 0 = ⟨s,D0.Bias.attach d s a e⟩ ∧
      stepPrice p r k (arriving d s a) e = localInfo p r k (routeOf F) d := by
  obtain ⟨s,a,first⟩ : ∃ s, ∃ a, item F d 0 = ⟨s,a⟩ :=
    ⟨(item F d 0).1,(item F d 0).2,rfl⟩
  obtain ⟨e,last⟩ := (rec.extend 0 d s a).mp first
  refine ⟨s,a,e,first,last,?_⟩
  rw [stepPrice,localInfo,reached rec a first,reached rec _ last,D0.Bias.complete]

def twoCharges (fund : Funded y f) (s t u : Zone) (d T N : ℕ) :=
  quotedStep fund d T N - SingleBill.gross (account fund) () s t u T d N

variable (h : Scale p r k) (rec : Record F) (fund : Funded (routeOf F) f)
  (V : VerificationContract P) (ready : supplies emit)
  (live : tests (account fund) () P emit work F c)
include h rec fund V ready live

theorem measured_change (d m : ℕ) :
    let T := d+1+m
    let J := localInfo p r k (routeOf F) d
    let Δ := rise p r k (routeOf F) f d
    ∃ s, ∃ a : Orders d s, ∃ e : Orders 1 (arriving d s a),
      item F d 0 = ⟨s,a⟩ ∧ item F (d+1) 0 = ⟨s,D0.Bias.attach d s a e⟩ ∧
      Tendsto (fun n => empirical F s (D0.Bias.attach d s a e) n / empirical F s a n)
        atTop (𝓝 (p ^ (-J))) ∧
      ∃ L H, returns (named rec fund) a T L ∧
        returns (named rec fund) (D0.Bias.attach d s a e) T H ∧
        Tendsto (SameRun.increment L H) atTop (𝓝 J) ∧
        Tendsto (twoCharges fund s (arriving d s a) (arriving 1 _ e) d T) atTop (𝓝 Δ) ∧
        Tendsto (fun n => quotedStep fund d T n - SameRun.increment L H n)
          atTop (𝓝 (J+Δ)) := by
  intro T J Δ
  obtain ⟨s,a,e,first,last,price⟩ := named_transition (p:=p) (r:=r) (k:=k) rec d
  obtain ⟨prob,L,H,left,right,actual,credit,_⟩ :=
    law_and_cost h V ready (retained fund) rec live (named rec fund) a e m
  rw [price] at prob actual credit
  refine ⟨s,a,e,first,last,prob,L,H,left,right,credit,?_,?_⟩
  · have both := (quoted_step_limit fund h d T).sub actual
    rwa [add_sub_cancel_left] at both
  · have both := (quoted_step_limit fund h d T).sub credit
    convert both using 2
    unfold J Δ
    ring

#print axioms D0.Origin.Path.reached
#print axioms D0.Origin.Path.named_transition
#print axioms D0.Origin.Path.measured_change
end D0.Origin.Path
