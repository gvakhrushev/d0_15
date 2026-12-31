import WasteClass

/-!
On one tested history the long comparisons fix precisely the order
of the free cumulative payment. The qualification at saturated cuts
is necessary and sufficient for preservation of all public menus.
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

def negligiblePay (U : ℕ → ℕ) :=
  Tendsto (fun n => (cumulative U n:ℝ)/(n:ℝ)) atTop (𝓝 0)

theorem charge_at_zero (b : Funded y f) (n : ℕ) :
    (account b).priceAt () 0 n = (f n:ℝ) := by
  rw [amount,Nat.zero_add,b.zero,Nat.cast_zero,sub_zero]

variable (rec : Record F) (fund : Funded (routeOf F) f) (V : VerificationContract P)
  (ready : supplies emit) (live : tests (account fund) () P emit work F c)
include rec fund V ready live

theorem extra_iff (ok : optionalPay fund U) :
    (∃ c, tests (account (with_extra fund ok)) () P emit work F c) ↔ negligiblePay U := by
  obtain ⟨p,r,h⟩ := D0.Stationary.roots
  let b := cut_bill fund 0
  let a := with_extra fund ok
  have small := (all_checks rec fund V ready live 0).2 work
  have al := ((uniform_readers h V (retained fund) rec ready).mp ⟨_,live⟩).1
  have lim := rate h V ready (retained b) small 0
  have split (n : ℕ) : (account a).priceAt () 0 n =
      (account b).priceAt () 0 n+(cumulative U n:ℝ) := by
    rw [charge_at_zero,charge_at_zero,separation_of_cost,Nat.cast_add]
  constructor
  · rintro ⟨_,other⟩
    have li := (rate h V ready (retained a) other 0).sub lim
    rw [sub_self] at li
    apply li.congr
    intro n
    simp only [split,add_div,add_sub_cancel_left]
  intro zero
  apply (equivalent h V (retained a) rec ready al).mpr
  refine ⟨pace_of_limit ?_,spread h V ready (retained fund) rec live⟩
  have li := lim.add zero
  rw [add_zero] at li
  apply li.congr
  intro n
  rw [split,add_div]

theorem law_of_extra (g : ℕ → ℕ) :
    (∃ a : Funded (routeOf F) g, menu (account fund) (account a) ∧
      ∃ C, tests (account a) () P emit work F C) ↔
    ∃! U, optionalPay fund U ∧ g = withExtra fund U ∧ negligiblePay U := by
  constructor
  · rintro ⟨a,yes,past⟩
    obtain ⟨U,ok,rfl⟩ := recover_extra fund a yes
    refine ⟨U,⟨ok,rfl,(extra_iff rec fund V ready live ok).mp past⟩,?_⟩
    exact fun H other => only_extra fund H U other.2.1.symm
  rintro ⟨U,⟨ok,rfl,thin⟩,_⟩
  exact ⟨with_extra fund ok,with_menu fund ok,(extra_iff rec fund V ready live ok).mpr thin⟩

theorem excess_invisible (d i : ℕ) :
    Tendsto (fun n => ((returned fund d (i+n)-returned fund d i:ℕ):ℝ)/(n:ℝ)) atTop (𝓝 0) := by
  obtain ⟨p,r,h⟩ := D0.Stationary.roots
  have reducedOk := (all_checks rec fund V ready live d).2 work
  have lim := (rate h V ready (retained fund) live i).sub
    (rate h V ready (retained (cut_bill fund d)) reducedOk i)
  rw [sub_self] at lim
  apply lim.congr
  intro n
  rw [exact_refund fund d,add_div,add_sub_cancel_left]

#print axioms D0.Origin.Path.charge_at_zero
#print axioms D0.Origin.Path.extra_iff
#print axioms D0.Origin.Path.law_of_extra
#print axioms D0.Origin.Path.excess_invisible
end D0.Origin.Path
