import PathOmission
import PathExample

/-!
The quantifier over dates is essential on the actual device.
The ordinary serial obligations are compatible even with a single
archive losing attainable one-pair distinctions arbitrarily late.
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
variable {B : Stream 1 ℕ} {j₀ : Fin 502} {l₀ : Fin 457}

variable (h : Scale p r k) (board : Board N w work) (V : VerificationContract P)
  (ready : supplies emit)
include h board V ready

theorem all_dates_needed (selected : ℕ → Prop) :
    (∀ {G : ∀ d : ℕ, D0.Bias.Stream d ℕ} {a : ℕ → ℕ}
      (fund : Funded (routeOf G) a) {slope : ℕ},
      Record G → alignedAt G → tests (account fund) () P emit work G slope →
      (∀ t > 0, selected t → checkedDate fund P emit work N w t) →
      ∀ i n, (account fund).HasRun () i n) ↔
      (∀ t > 0, selected t) := by
  constructor
  · intro all t pos
    by_contra no
    obtain ⟨G,rec,alignedG,_,fund,_,live,_,_,rest,bad⟩ :=
      single_date h board V ready t pos
    exact bad (all fund rec alignedG live
      (fun j early used => rest j early (fun eq => no (eq ▸ used))) _ _)
  intro every G a fund slope rec _ live checks i n
  refine (whole fund 0).mp ?_ i (Nat.zero_le i) n
  intro j _
  exact dated h board V ready rec fund live (j+1) (by omega)
    (checks _ (by omega) (every _ (by omega)))

theorem everlasting :
    ∃ G : ∀ d : ℕ, D0.Bias.Stream d ℕ, Record G ∧ aligned G ∧
      ∃ b : Run device Unit, acceptsAll b G ∧ tests b () P emit work G 1 ∧
        ∀ B : ℕ, ∃ i ≥ B, loses b G P emit work N w i := by
  obtain ⟨rec,_,al,light⟩ := generated .a h
  let edge := legal rec
  let original := funded h squares (untouched squares) edge
  have all : acceptsAll (account original) (made .a h) :=
    fun {_} ok {_} _ _ => sound h ok rec light original (paced h squares (untouched squares) edge)
  have live := probes h al (all V emit work).2.2.2
  refine ⟨_,rec,al,_,all,live,fun B => ?_⟩
  let i := (B+1)*(B+1)-1
  have big : B+1 ≤ (B+1)*(B+1) := Nat.le_mul_of_pos_left _ (by omega)
  have more : i.sqrt < (i+1).sqrt := by
    have next : i+1 = (B+1)*(B+1) := by unfold i; omega
    rw [next,Nat.sqrt_eq]
    exact Nat.sqrt_lt.mpr (by unfold i; omega)
  refine ⟨i,by unfold i; omega,permanent_loss h board V ready rec original live
    (after_cut squares i).grows (by simp only [Nat.sub_self]; omega) ?_⟩
  intro n
  let other := funded h squares (after_cut squares i) edge
  have same := extra h squares (after_cut squares i) edge i n
  rw [amount (funded h squares (after_cut squares i) edge)] at same
  refine ⟨_,switch original other ?_ n,same⟩
  intro j le
  rw [← give_back squares (after_cut squares i) k j,
    Nat.sub_eq_zero_of_le (squares.grows le),Nat.add_zero]

#print axioms D0.Origin.Path.all_dates_needed
#print axioms D0.Origin.Path.everlasting
end D0.Origin.Path
