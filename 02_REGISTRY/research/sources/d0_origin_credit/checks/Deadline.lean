import Anytime
import JointMinimum
import TagCost

/-!
An adaptive rival can encode the next name differently at every
retained history. Full equality to a later independent name is the
only decoding request. The competing lengths need not be worst-case
lengths. No word probability or price normalization is imposed on the
rival. The benchmark uses the settled two-account panel.
-/
noncomputable section
namespace D0.Origin.Sequence
open D0.ScenePrice D0.Bias D0.Bias.EdgeBill D0.Stationary D0.Far
open D0.Foundation.EndogenousActionQuantum D0.Foundation.VerifiabilityNecessity
open D0.JointTest D0.Origin.Forecast MeasureTheory Filter
open scoped Topology

variable {Ω : Type} [MeasurableSpace Ω] {μ : Measure Ω} [IsProbabilityMeasure μ]
  {P : VerificationProtocol} {p r k : ℝ} {s : Zone}
  {H : HistoryBook μ s} {D : ProspectiveDynamics} {x : Run D Ω} {Y : Ω → Ω}
  {c : Process s}

def settled (p r k : ℝ) (s : Zone) : Process s :=
  fun d u => k*d + potential p r s (arriving d s u)

theorem increase (p r k : ℝ) (d : ℕ) (u : Orders d s) (e : Orders 1 (arriving d s u)) :
    settled p r k s (d+1) (attach d s u e) - settled p r k s d u =
      stepPrice p r k (arriving d s u) e := by
  unfold settled stepPrice
  rw [complete,Nat.cast_succ]
  unfold potential
  ring

def live (c : Process s) :=
  ∀ d u, ∃ (reader : Ticket (Orders 1 (arriving d s u))) (b : Orders 1 (arriving d s u) → ℕ),
    ∀ e, D0.OneReader.Fits (fun q => e=q) reader (b e) ∧
      (b e:ℝ) ≤ c (d+1) (attach d s u e) - c d u

def pays (p : ℝ) (c : Process s) :=
  ∀ d u, ∑ e, p ^ (-(c (d+1) (attach d s u e) - c d u)) ≤ 1

theorem capacity (h : Scale p r k) (allowed : live c) : pays p c := by
  intro d u
  obtain ⟨t,b,fit⟩ := allowed d u
  have hp : 1 < p := by linarith [h.lo]
  have zero : 0 < p := by linarith
  have gold : p⁻¹ + (p⁻¹)^2 = 1 := by
    field_simp
    linarith [h.golden]
  apply le_trans _ (kraft (inv_pos.mpr zero) gold t b Finset.univ (fun e _ => (fit e).1))
  refine Finset.sum_le_sum fun e _ => ?_
  rw [inv_pow,← Real.rpow_natCast,← Real.rpow_neg zero.le]
  exact Real.rpow_le_rpow_of_exponent_le hp.le (neg_le_neg (fit e).2)

def ratio (p r k : ℝ) (c : Process s) : Process s :=
  fun d u => p ^ (settled p r k s d u - c d u)

theorem no_grant (h : Scale p r k) (allowed : pays p c) : funded r (ratio p r k c) := by
  have hp : 0 < p := by linarith [h.lo]
  refine ⟨fun _ _ => (Real.rpow_pos_of_pos hp _).le,fun d u => ?_⟩
  have cap := mul_le_mul_of_nonneg_right (allowed d u)
    (show 0 ≤ ratio p r k c d u from (Real.rpow_pos_of_pos hp _).le)
  rw [one_mul,Finset.sum_mul] at cap
  refine le_trans (le_of_eq (Finset.sum_congr rfl (fun e _ => ?_))) cap
  rw [(predicted_law h (arriving d s u)).2.1 e,← increase p r k d u e]
  unfold ratio
  rw [← Real.rpow_add hp,← Real.rpow_add hp]
  congr 1
  ring

def profit (H : HistoryBook μ s) (p r k : ℝ) (c : Process s) (a : ℝ) (d : ℕ) (u : Orders d s) :=
  {y | y ∈ (H.frame d).named s u ∧ ∃ j ≥ d, ∃ w, y ∈ (H.frame j).named s w ∧
    a ≤ (settled p r k s j w - settled p r k s d u) - (c j w - c d u)}

theorem stops (h : Scale p r k) (fair : H.Fair) (allowed : pays p c)
    (a : ℝ) (d : ℕ) (u : Orders d s) :
    p^a * μ.real (profit H p r k c a d u) ≤ H.value d u := by
  have hp : 1 < p := by linarith [h.lo]
  have zero : 0 < p := by linarith
  let B := ratio p r k c d u
  have positive : 0 < B := Real.rpow_pos_of_pos zero _
  have pos := mul_pos (Real.rpow_pos_of_pos zero a) positive
  have sub : profit H p r k c a d u ⊆ ever H (ratio p r k c) (p^a*B) d u := by
    rintro y ⟨start,j,lo,w,yes,win⟩
    refine ⟨start,j,lo,w,yes,?_⟩
    unfold B ratio
    rw [← Real.rpow_add zero]
    exact Real.rpow_le_rpow_of_exponent_le hp.le (by linarith)
  apply le_of_mul_le_mul_right _ positive
  rw [mul_right_comm]
  exact (mul_le_mul_of_nonneg_left (measureReal_mono sub) pos.le).trans
    (maximal h fair (no_grant h allowed) pos d u)

theorem reader (h : Scale p r k) (V : VerificationContract P)
    (one : Instrument x H Y) (tests : Trials x H P) (allowed : live c)
    (d : ℕ) (u : Orders d s) :
    (∀ a : ℝ, p^a * μ.real (profit H p r k c a d u) ≤ H.value d u) ∧
    (∀ᵐ y ∂μ, y ∈ (H.frame d).named s u → ∃ B : ℝ,
      ∀ j ≥ d, ∀ w, y ∈ (H.frame j).named s w → settled p r k s j w - c j w ≤ B) := by
  have fair := Trials.fair h V one tests
  have ok := capacity h allowed
  refine ⟨fun a => stops h fair ok a d u,?_⟩
  filter_upwards [bounded h fair (no_grant h ok) d u] with y bound
  intro event
  obtain ⟨B,cap⟩ := bound event
  have hp : 1 < p := by linarith [h.lo]
  have pos := (Real.rpow_pos_of_pos (by linarith : 0 < p) _).trans_le (cap d le_rfl u event)
  refine ⟨Real.logb p B,fun j lo w seen => ?_⟩
  by_contra! smaller
  have lt := Real.rpow_lt_rpow_of_exponent_lt hp smaller
  rw [Real.rpow_logb (by linarith : 0 < p) hp.ne' pos] at lt
  exact lt.not_ge (cap j lo w seen)

#print axioms D0.Origin.Sequence.increase
#print axioms D0.Origin.Sequence.capacity
#print axioms D0.Origin.Sequence.no_grant
#print axioms D0.Origin.Sequence.stops
#print axioms D0.Origin.Sequence.reader
end D0.Origin.Sequence
