import BlindMonitor
import Six
import WholeOrder

/-!
One fixed six-step dictionary. Its time of decision can be unbounded.
This argument does not require a clock law, stationarity or optimisation.
-/
noncomputable section
namespace D0.Origin.Blind
open D0.ScenePrice D0.Bias D0.Stationary D0.Far
open D0.Foundation.EndogenousActionQuantum D0.Foundation.VerifiabilityNecessity
open D0.OneReader MeasureTheory Filter
open scoped Classical

def sixWords (s : Zone) : Packet 3 (steps 1) s ≃ Orders 6 s :=
  let first : Packet 3 (steps 1) s ≃ Parts 3 3 s :=
    { toFun := fun u => ⟨u.1,u.2.1⟩
      invFun := fun u => ⟨u.1,u.2,()⟩
      left_inv := fun _ => rfl
      right_inv := fun _ => rfl }
  first.trans (orderEquiv 3 3 s)

def compact (t : Dictionary 3 1) :=
  ∀ s, (t s).work ≤ 40 ∧ ∀ a, Fits (fun q => a = q) (t s) 40

theorem tree_six : ∃ t, compact t := by
  have enough (s : Zone) : Fintype.card (Packet 3 (steps 1) s) ≤ Nat.fib (40+1) := by
    rw [Fintype.card_congr ((sixWords s).trans (number 6 s)),Fintype.card_fin]
    have slots := D0.ScenePrice.fits s 6
    rw [(MeterLaw.prices s).2.2] at slots
    exact slots
  choose t yes using fun s => D0.Addressed.reader_exists (enough s) (fun a q => a = q)
  exact ⟨t,yes⟩

variable {Ω R : Type} {a : Shipping 3 1 Ω} {t : Dictionary 3 1}

theorem fit_six (small : compact t) (s : Zone) (u : Packet 3 (steps 1) s) :
    ∃ w : List Bool, w.length ≤ 42 ∧
      ∀ tail, tagged (t s) (w ++ tail) = some ((fun q => u=q),tail) := by
  obtain ⟨w,len,read⟩ := path ((small s).2 u)
  exact ⟨true::false::w,by simp only [List.length_cons]; omega,by simp [tagged,read]⟩

theorem supply_six (small : compact t) (y : Ω) {slots : ℕ → ℝ}
    (cap : ∀ i : ℕ, 42*((i:ℝ)+1) ≤ slots i) : ∀ n, a.Replay t y n slots := by
  choose w len read using fun i => fit_six small _ (a.issue (a.turn y i))
  intro n
  refine ⟨w,fun i _ => ⟨?_,read i⟩⟩
  rw [tape_length]
  have paid := Finset.sum_le_sum (s:=Finset.range (i+1)) fun j _ => len j
  simp only [Finset.sum_const,Finset.card_range,smul_eq_mul] at paid
  apply le_trans (Nat.cast_le.mpr paid)
  push_cast
  rw [mul_comm]
  exact cap i

variable [MeasurableSpace Ω] [MeasurableSpace R]
  {μ : Measure Ω} {ν : Measure R} [IsProbabilityMeasure ν] {draw : R → List Bool}
  {P : VerificationProtocol} {D : ProspectiveDynamics} {x : Run D Ω}
  {slots : Ω → ℕ → ℝ} {q : Port a}

theorem save_seven (V : VerificationContract P) (small : compact t)
    (ready : samples a t μ ν draw) (ok : q.sound t slots μ ν draw P)
    (cut : ∀ᵐ y ∂μ, ∀ i : ℕ, x.priceAt y 0 (6*(i+2)) ≤ slots y i + 36) :
    ∀ᵐ y ∂μ, ∃ i : ℕ, x.priceAt y 0 (6*(i+2)) + 6 < 7*(6*((i:ℝ)+2)) := by
  filter_upwards [exposed V ready ok,cut] with y fail time
  obtain ⟨n,miss⟩ := fail
  by_contra! costly
  apply miss
  apply supply_six small
  intro i
  linarith [time i,costly i]

#print axioms D0.Origin.Blind.tree_six
#print axioms D0.Origin.Blind.fit_six
#print axioms D0.Origin.Blind.supply_six
#print axioms D0.Origin.Blind.save_seven
end D0.Origin.Blind
