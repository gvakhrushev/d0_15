import Rates

/-! The choice of a tariff may differ on every earlier address. The
fixed sets of the two submitted field versions need not be known at
the time of selection, nor need the final values of the price units. -/
namespace D0.Independent.Charge
noncomputable section
variable {A M I C X : Type} [Fintype A] [Fintype M] [Fintype C] [DecidableEq C]
  [Fintype I] [DecidableEq I] [AddCommGroup X] [Fintype X]

def allowance (l : A → M → Label I X C) (u : I → X) (a : A) :=
  ∑ m, debt u (l a m)

theorem choose (l : A → M → Label I X C) :
    ∃ u : I → X, ∑ a, allowance l u a ≤ (Fintype.card A : ℝ) *
      (Fintype.card M * (Fintype.card C *
        (Fintype.card X * Real.sqrt (Fintype.card (I → Bool))))) := by
  let f := fun s : A × M × C => deviation (l s.1 s.2.1) s.2.2
  obtain ⟨u,h⟩ := design f (fun _ => centred _ _) (fun _ => unit _ _)
  refine ⟨u,?_⟩
  simpa only [Fintype.sum_prod_type,allowance,debt,f,Fintype.card_prod,
    Nat.cast_mul,mul_assoc] using h

theorem reference_eq (l : Label I X C) (j : C → ℝ) :
    reference l j * Fintype.card X = ∑ x, ∑ t, j (l t x) := by
  have nz : (Fintype.card X : ℝ) ≠ 0 := by positivity
  have e (t) (x) : j (l t x) = ∑ r, j r * flag l r t x := by
    simp [flag,mul_ite]
  simp only [reference,mass,← Finset.sum_div,Finset.sum_mul,mul_assoc,
    div_mul_cancel₀ _ nz]
  conv_rhs =>
    enter [2,x,2,t]
    rw [e t x]
  simp only [Finset.mul_sum]
  rw [Finset.sum_comm]
  conv_rhs => rw [Finset.sum_comm]
  apply Finset.sum_congr rfl
  intro t _
  rw [Finset.sum_comm]

theorem lower (l : Label I X C) (j : C → ℝ) (c : ℝ) (low : ∀ r, c ≤ j r) :
    (Fintype.card (I → Bool) : ℝ) * c ≤ reference l j := by
  apply le_of_mul_le_mul_right _ (show 0 < (Fintype.card X : ℝ) by positivity)
  rw [reference_eq]
  calc
    _ = ∑ _ : X, ∑ _ : (I → Bool), c := by simp [mul_comm]
    _ ≤ _ := Finset.sum_le_sum fun _ _ => Finset.sum_le_sum fun _ _ => low _

omit [Fintype A] in
theorem fixed_error (l : A → M → Label I X C) (u : I → X)
    (a : A) (m : M) (j : C → ℝ) (c : ℝ) (nn : 0 ≤ c) (bound : ∀ r, |j r| ≤ c)
    (z : Finset X) :
    |actual u (l a m) j z - z.card * reference (l a m) j| ≤ c * allowance l u a := by
  apply (discrepancy u (l a m) j c nn bound z).trans
  refine mul_le_mul_of_nonneg_left ?_ nn
  apply Finset.single_le_sum (f := fun b => debt u (l a b)) _ (Finset.mem_univ m)
  intro b _
  unfold debt cost
  exact Finset.sum_nonneg fun _ _ => Finset.sum_nonneg fun _ _ => abs_nonneg _

omit [Fintype A] in
theorem both_sides (l : A → M → Label I X C) (u : I → X)
    (a : A) (m : M) (j : C → ℝ) (c : ℝ) (nn : 0 ≤ c) (bound : ∀ r, |j r| ≤ c)
    (s t : Finset X) :
    |actual u (l a m) j t - actual u (l a m) j s -
       ((t.card : ℝ) - s.card) * reference (l a m) j| ≤ 2*c * allowance l u a := by
  have h := abs_le.mp (fixed_error l u a m j c nn bound s)
  have g := abs_le.mp (fixed_error l u a m j c nn bound t)
  apply abs_le.mpr
  constructor <;> linarith

end
end D0.Independent.Charge
