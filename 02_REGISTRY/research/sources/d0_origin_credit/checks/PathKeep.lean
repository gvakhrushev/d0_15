import PathSparse

/-!
Two increments on the older clock suffice to make every preceding
constraint with a different counter index redundant, for a single
question and for the old choice between two sides.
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
open D0.Origin.SingleBill
variable {H : ℕ → ℕ} {l : ℕ}

theorem reserve_two (h : Scale p r k) (z t : Zone) (i j n : ℕ) (le : i ≤ j) :
    high k i + D0.Shared.joint z (j-i+n) ≤ high k j+2+D0.Shared.joint t n := by
  have kp := D0.Bias.strict h
  have paid : (high k i:ℝ) ≤ 2*k*i := Nat.floor_le (by positivity)
  have later : 2*k*j < (high k j:ℝ)+1 := Nat.lt_floor_add_one _
  have first : (D0.Shared.joint z (j-i+n):ℝ) ≤ 2*k*((j-i+n:ℕ):ℝ) := by
    by_cases zero : j-i+n=0
    · simp [zero,D0.Shared.joint]
    linarith [room_left h z (Nat.pos_of_ne_zero zero)]
  have last : 2*k*n < (D0.Shared.joint t n:ℝ)+19/10 := by
    by_cases zero : n=0
    · rw [zero,Nat.cast_zero,mul_zero]; positivity
    exact margin h (Nat.pos_of_ne_zero zero) (t,t)
  rw [Nat.cast_add,Nat.cast_sub le] at first
  have strict : (high k i:ℝ)+D0.Shared.joint z (j-i+n) < high k j+3+(D0.Shared.joint t n:ℝ) :=
    by linarith
  have exactN : high k i+D0.Shared.joint z (j-i+n) < high k j+3+D0.Shared.joint t n := by
    exact_mod_cast strict
  omega

theorem ordinary_two (h : Scale p r k) (z t : Zone) (i j n : ℕ) (le : i ≤ j) :
    high k i + price z (j-i+n) ≤ high k j + 2 + price t n := by
  have kp := D0.Bias.strict h
  have hi := Pulse.bridge h z t (j-i) n
  have start : high k i + price z (j-i) ≤ high k j := by
    rcases le.eq_or_lt with eq|lt
    · simp [eq]
    have paid : (high k i:ℝ) ≤ 2*k*i := Nat.floor_le (by positivity)
    have due := (strict_gap h z (j-i) (by omega)).1
    have nonneg : 0 ≤ k*(j-i:ℕ) := by positivity
    rw [Nat.cast_sub le] at nonneg due
    apply Nat.le_floor
    rw [Nat.cast_add]
    linarith
  omega

theorem holds {U : ℕ → ℕ} (sp : Sparse H) (sel : Savings H U) (k : ℝ) (y : ℕ → Vertex) (R : Zone → ℕ → ℕ)
    (limit : ∀ z t i j n, i ≤ j → high k i+R z (j-i+n) ≤ high k j+2+R t n)
    (j n b : ℕ) :
    SingleBill.fits (D0.Stationary.tape (charge k H (fun _ => 0)) y j) R n b ↔
      SingleBill.fits (D0.Stationary.tape (charge k H U) y j) R n b := by
  have form (u) :
      SingleBill.fits (D0.Stationary.tape (charge k H u) y j) R n b ↔
      ∀ i ≤ j, charge k H u i+R (y i).1 (j-i+n) ≤ charge k H u j+b := by
    unfold SingleBill.fits
    apply forall_congr'
    intro i
    apply forall_congr'
    intro le
    change i ≤ j at le
    simp only [D0.Stationary.tape,Tape.zone,Tape.now,min_eq_left le,min_self]
  rw [form,form]
  constructor
  · intro paid i le
    have before := paid i le
    have take := sel.within le
    have more := sel.grows le
    have a := within_rate sp sel i
    have d := within_rate sp sel j
    rcases (sp.grows le).eq_or_lt with eq|less
    · simp only [charge,Nat.sub_zero] at before ⊢; omega
    have now := paid j le_rfl
    rw [Nat.sub_self,zero_add] at now
    have use := limit (y i).1 (y j).1 i j n le
    unfold charge at now ⊢
    omega
  · intro paid i le
    have before := paid i le
    have more := sel.grows le
    have a := within_rate sp sel i
    have d := within_rate sp sel j
    simp only [charge,Nat.sub_zero] at before ⊢
    omega

#print axioms D0.Origin.Path.reserve_two
#print axioms D0.Origin.Path.ordinary_two
#print axioms D0.Origin.Path.holds
end D0.Origin.Path
