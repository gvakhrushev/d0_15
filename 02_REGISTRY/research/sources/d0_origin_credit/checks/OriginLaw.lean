import Multiplicity
import AddressCredit

/-!
No absolute reference in the normalized weights. The price of the
pre-existing old test and the multiplicities remove the unknown shift.
-/
noncomputable section
namespace D0.Origin
open D0.ScenePrice D0.Stationary D0.Far D0.Bias Filter
open scoped Topology Classical

variable {d : ℕ} {s : Zone} {p r k : ℝ} {F : Family d s}
variable {A : Finset (Orders d s)} {u v : Orders d s}

def J (p r : ℝ) (u : Orders d s) := -Real.logb p (D0.Bias.weight r d s u)
def I (p r : ℝ) (A : Finset (Orders d s)) := -Real.logb p (mass r A)

theorem same_end (h : Scale p r k)
    (eq : D0.Bias.weight r d s u = D0.Bias.weight r d s v) :
    arriving d s u = arriving d s v := by
  have rp : 0 < r := by linarith [h.left]
  have w : amp r (arriving d s u) = amp r (arriving d s v) :=
    (div_left_inj' (mul_pos (pow_pos rp d) (amp_pos h s)).ne').mp eq
  have both := common_constant h (arriving d s u) (arriving d s v)
  rw [w] at both
  have z := add_left_cancel (mul_left_cancel₀ (amp_pos h _).ne' both)
  generalize arriving d s u = x at z ⊢
  generalize arriving d s v = y at z ⊢
  cases x <;> cases y <;> first | rfl | norm_num [size] at z

/-- Only a common *difference* is tested. No normalization constant,
mean Info, prescribed source, or comparison of different depths. -/
def FlatLoss (p r δ : ℝ) (F : Family d s) :=
  ∀ A ∈ F, ∀ u ∈ A, J p r u - I p r A = δ

theorem spread (h : Scale p r k) (hu : u ∈ A) :
    p ^ (J p r u - I p r A) = mass r A / D0.Bias.weight r d s u := by
  have pp : 0 < p := by linarith [h.lo]
  have pn : p ≠ 1 := by linarith [h.lo]
  rw [J,I,neg_sub_neg,Real.rpow_sub pp, Real.rpow_logb pp pn (mass_pos h ⟨u,hu⟩),
    Real.rpow_logb pp pn (weight_pos h _ _ _)]

theorem homogeneous (h : Scale p r k) {δ : ℝ} (test : FlatLoss p r δ F)
    (ha : A ∈ F) (hu : u ∈ A) :
    (A.card : ℝ) = p ^ δ ∧ ∀ v ∈ A, arriving d s v = arriving d s u := by
  have pp : 0 < p := by linarith [h.lo]
  have proportional (v) (hv : v ∈ A) :
      mass r A = p ^ δ * D0.Bias.weight r d s v := by
    have e := spread h hv
    rw [test A ha v hv] at e
    exact (div_eq_iff (weight_pos h _ _ _).ne').mp e.symm
  have eq (v) (hv : v ∈ A) : D0.Bias.weight r d s v = D0.Bias.weight r d s u :=
    mul_left_cancel₀ (Real.rpow_pos_of_pos pp δ).ne'
      ((proportional v hv).symm.trans (proportional u hu))
  refine ⟨?_,fun v hv => same_end h (eq v hv)⟩
  have both : mass r A = A.card * D0.Bias.weight r d s u := by
    unfold mass
    rw [Finset.sum_congr rfl eq,Finset.sum_const,nsmul_eq_mul]
  exact mul_right_cancel₀ (weight_pos h _ _ _).ne' (both.symm.trans (proportional u hu))

def Faithful (F : Family d s) := ∀ A ∈ F, ∀ u ∈ A, A = {u}

theorem origin (h : Scale p r k) (cover : Covers F) (joins : Joins F)
    {δ : ℝ} (test : FlatLoss p r δ F) :
    δ = 0 ∧ Faithful F := by
  let q := (number d s).symm ⟨0,D0.ScenePrice.nonempty d s⟩
  obtain ⟨B,hb,bq⟩ := cover q
  have anchor := (homogeneous h test hb bq).1
  have uniform : Uniform F B.card := by
    intro A ha u hu
    obtain ⟨num,last⟩ := homogeneous h test ha hu
    exact ⟨by exact_mod_cast num.trans anchor.symm,last⟩
  obtain ⟨_,each⟩ := rigidity cover joins uniform
  refine ⟨?_,each⟩
  rw [← test B hb q bq,each B hb q bq]
  simp [I,J,mass]

/-- The reverse implication does not need compatibility between receipts. -/
theorem absolute (full : Faithful F) (p r : ℝ) : FlatLoss p r 0 F := by
  intro A ha u hu
  rw [full A ha u hu]
  simp [I,J,mass]

/-- Index false checks the original named events. Index true instead
checks the visible events, when the gross bill is itself visible on
each event. The latter reading is a probability law only for a partition. -/
def Tested (p r g Z : ℝ) (visible : Bool) (F : Family d s) :=
  0 < Z ∧ ∀ A ∈ F, ∀ u ∈ A,
    p ^ (-(g + 2*J p r u - I p r A)) =
      Z * (if visible then mass r A else D0.Bias.weight r d s u)

theorem offset (h : Scale p r k) {g Z : ℝ} {visible : Bool}
    (test : Tested p r g Z visible F) :
    FlatLoss p r ((-g - Real.logb p Z) / (if visible then 2 else 1)) F := by
  intro A ha u hu
  have pp : 0 < p := by linarith [h.lo]
  have pn : p ≠ 1 := by linarith [h.lo]
  have e := congrArg (Real.logb p) (test.2 A ha u hu)
  rw [Real.logb_rpow pp pn] at e
  unfold J I at *
  cases visible
  · simp only [Bool.false_eq_true,↓reduceIte,div_one] at e ⊢
    rw [Real.logb_mul test.1.ne' (weight_pos h _ _ _).ne'] at e
    linarith
  · simp only [↓reduceIte] at e ⊢
    rw [Real.logb_mul test.1.ne' (mass_pos h ⟨u,hu⟩).ne'] at e
    linarith

theorem calibrated (h : Scale p r k) (cover : Covers F) (joins : Joins F)
    {g Z : ℝ} {visible : Bool} (test : Tested p r g Z visible F) :
    Z = p ^ (-g) ∧ Faithful F ∧ ∀ A ∈ F, ∀ u ∈ A,
      I p r A = J p r u ∧ ∀ x K, Tendsto (mean (released A x K)) atTop (𝓝 (J p r u)) := by
  obtain ⟨vanish,each⟩ := origin h cover joins (offset h test)
  have balance : Real.logb p Z = -g := by
    cases visible <;> norm_num at vanish <;> linarith
  refine ⟨?_,each,?_⟩
  · rw [← balance,Real.rpow_logb (by linarith [h.lo] : 0 < p) (by linarith [h.lo]) test.1]
  intro A ha u hu
  have eq := (sub_eq_zero.mp (absolute each p r A ha u hu)).symm
  refine ⟨eq,fun x K => ?_⟩
  rw [← eq]
  exact saving h ⟨u,hu⟩ x K

end D0.Origin

#print axioms D0.Origin.same_end
#print axioms D0.Origin.spread
#print axioms D0.Origin.homogeneous
#print axioms D0.Origin.origin
#print axioms D0.Origin.absolute
#print axioms D0.Origin.offset
#print axioms D0.Origin.calibrated
