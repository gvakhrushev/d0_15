import Calibration

/-! The detector cost of a fixed word is allowed to depend on all of its
physical letters and the entire old address. Balance the integer counts
of the price classes. The values of the three prices need not be used to
choose the coefficients, and the physical fixed set is not an input. -/
namespace D0.Independent.Charge
noncomputable section

variable {I X C : Type} [AddCommGroup X] [Fintype X] [DecidableEq C]

abbrev Label (I X C : Type) := (I → Bool) → X → C

def flag (l : Label I X C) (r : C) (t : I → Bool) (x : X) : ℝ :=
  if l t x = r then 1 else 0

def mass (l : Label I X C) (r : C) (t : I → Bool) :=
  (∑ x, flag l r t x) / Fintype.card X

def deviation (l : Label I X C) (r : C) : Table I X :=
  fun t x => flag l r t x - mass l r t

theorem centred (l : Label I X C) (r : C) (t : I → Bool) :
    ∑ x, deviation l r t x = 0 := by
  have nz : (Fintype.card X : ℝ) ≠ 0 := by positivity
  simp only [deviation,mass,Finset.sum_sub_distrib,Finset.sum_const,
    Finset.card_univ,nsmul_eq_mul]
  rw [mul_div_cancel₀ _ nz,sub_self]

theorem unit (l : Label I X C) (r : C) (t : I → Bool) (x : X) :
    |deviation l r t x| ≤ 1 := by
  have h (y) : 0 ≤ flag l r t y ∧ flag l r t y ≤ 1 := by
    unfold flag
    split <;> norm_num
  have b : 0 ≤ mass l r t := div_nonneg
    (Finset.sum_nonneg fun y _ => (h y).1) (by positivity)
  have e : mass l r t ≤ 1 := by
    apply (div_le_iff₀ (by positivity : 0 < (Fintype.card X : ℝ))).mpr
    simpa using (Finset.sum_le_sum (s := Finset.univ) fun y _ => (h y).2)
  unfold deviation
  exact abs_le.mpr ⟨by linarith [(h x).1], by linarith [(h x).2]⟩

variable [Fintype I] [DecidableEq I] [Fintype C]

/-- Total per logical name, hence 2^w times the physical mean per
well-formatted word. Padding and false submissions are included. -/
def reference (l : Label I X C) (j : C → ℝ) :=
  ∑ r, j r * ∑ t, mass l r t

def actual (u : I → X) (l : Label I X C) (j : C → ℝ) (z : Finset X) :=
  ∑ x ∈ z, ∑ t, j (l t (x + shift u t))

theorem split (u : I → X) (l : Label I X C) (j : C → ℝ) (z : Finset X) :
    actual u l j z - z.card * reference l j =
       ∑ r, j r * (∑ x ∈ z, ∑ t, deviation l r t (x + shift u t)) := by
  have decode (x : X) (t : I → Bool) :
      ∑ r, j r * flag l r t x = j (l t x) := by
    simp [flag,mul_ite]
  have e (x) : ∑ t, j (l t (x + shift u t)) =
      ∑ r, j r * ∑ t, flag l r t (x + shift u t) := by
    simp only [Finset.mul_sum]
    rw [Finset.sum_comm]
    exact Finset.sum_congr rfl fun t _ => (decode _ _).symm
  simp only [actual,e,reference]
  rw [Finset.sum_comm,Finset.mul_sum,← Finset.sum_sub_distrib]
  refine Finset.sum_congr rfl fun r _ => ?_
  simp only [deviation,Finset.sum_sub_distrib,Finset.sum_const,nsmul_eq_mul,← Finset.mul_sum]
  ring

def debt (u : I → X) (l : Label I X C) := ∑ r, cost u (deviation l r)

theorem discrepancy (u : I → X) (l : Label I X C) (j : C → ℝ)
    (c : ℝ) (nn : 0 ≤ c) (rate : ∀ r, |j r| ≤ c) (z : Finset X) :
    |actual u l j z - z.card * reference l j| ≤ c * debt u l := by
  rw [split,debt,Finset.mul_sum]
  apply (Finset.abs_sum_le_sum_abs _ _).trans
  refine Finset.sum_le_sum fun r _ => ?_
  rw [abs_mul]
  refine mul_le_mul (rate r) ?_ (abs_nonneg _) nn
  exact (Finset.abs_sum_le_sum_abs _ _).trans
    (Finset.sum_le_sum_of_subset_of_nonneg (Finset.subset_univ z)
      (fun _ _ _ => abs_nonneg _))

end
end D0.Independent.Charge
