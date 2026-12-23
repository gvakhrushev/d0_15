import D0GRExecution

/-! What one compulsory, exact use of a binary record implies at a specified
    handover. Neither the handover nor this use is asserted by M1 alone. -/
namespace D0.TwoQuestions

/-- The only visible letter at the first return is r. The diagonal fixes
    the encoding. No decoder is supplied with the other letter. -/
theorem first_use (r : Bool → Bool → Bool) (read ask : Bool → Bool)
    (live : ask false ≠ ask true) (diagonal : ∀ a, r a a = a)
    (correct : ∀ a c, read (r a c) = ask a) (a c : Bool) : r a c = a := by
  have own (b) : read b = ask b := by simpa only [diagonal] using correct b b
  have eq := (own (r a c)).symm.trans (correct a c)
  generalize r a c = b at *
  cases b <;> cases a <;> simp_all

/-- The yes effect acts as 1 or 0 on certain answers (Book 0 §00.3a).
    The same effect must answer at the old and delivered inputs. -/
theorem opposite {V : Type*} [NormedAddCommGroup V] [InnerProductSpace ℝ V]
    (E : V → V) (symm : ∀ u v, inner ℝ (E u) v = inner ℝ u (E v))
    (ask : Bool → Bool) (live : ask false ≠ ask true) (u v : V)
    (yes : E u = if ask true then u else 0)
    (no : E v = if ask false then v else 0) : inner ℝ u v = 0 := by
  have h := symm u v
  rw [yes, no] at h
  cases h₁ : ask true <;> cases h₀ : ask false <;>
    simp_all

/-- The two overlap formulae are the expansion of (Ск86я.1) on the same
    paid paths. The first receipt is counted before further work on e.
    No fixed gain or separately calibrated detector is an input. -/
theorem second_use {T X V : Type*} [Fintype T] [Fintype X]
    [NormedAddCommGroup V] [InnerProductSpace ℝ V]
    (μ f : X → ℝ) (r s u : T → X → ℝ)
    (mass : ∀ x, 0 < μ x) (total : ∑ x, μ x = 1)
    (gross : ∀ t x, 0 < r t x) (code : ∀ t, ∑ x, r t x ≤ 1)
    (start : ∀ t x, μ x ≤ s t x) (finish : ∀ t x, μ x ≤ u t x)
    (paths : ∀ x, f x ^ 2 = ∏ t, r t x ^ 2 / (s t x * u t x))
    (p γ k : ℝ) (hp : 0 < p) (small : p < 1) (mix : k ≠ 0)
    (stop : p / (p + (1-p) * (∑ x, μ x * f x ^ 2)) ≤ p)
    (x₁ v₁ v₀ : V)
    (old : inner ℝ x₁ v₀ = k * ((∑ x, μ x * f x) - γ))
    (new : inner ℝ v₁ v₀ = k * ((∑ x, μ x * f x ^ 2) - γ ^ 2))
    (E : V → V) (symm : ∀ a b, inner ℝ (E a) b = inner ℝ a (E b))
    (ask : Bool → Bool) (live : ask false ≠ ask true)
    (original : E x₁ = if ask true then x₁ else 0)
    (one : E v₁ = if ask true then v₁ else 0)
    (zero : E v₀ = if ask false then v₀ else 0) :
    ∀ t x, r t x = μ x ∧ s t x = μ x ∧ u t x = μ x := by
  have q := sub_eq_zero.mp ((mul_eq_zero.mp (old.symm.trans
    (opposite E symm ask live x₁ v₀ original zero))).resolve_left mix)
  have Z := sub_eq_zero.mp ((mul_eq_zero.mp (new.symm.trans
    (opposite E symm ask live v₁ v₀ one zero))).resolve_left mix)
  refine D0GRExecution.paid_whole μ r s u (fun t x => r t x ^ 2 / (s t x * u t x))
    mass total gross code start finish (fun _ _ => rfl) f paths ?_ (Or.inl ?_)
  · rw [Z] at stop ⊢
    have d := sub_pos.mpr small
    have bound := (div_le_iff₀ (show 0 < p + (1-p) * γ^2 by positivity)).mp stop
    have h := (le_mul_iff_one_le_right hp).mp bound
    exact le_of_mul_le_mul_left (by linarith : (1-p)*1 ≤ (1-p)*γ^2) d
  · rw [q, Z]

/-- A signed comparison of two Boolean outcomes has only one nonzero
    scale. The sign follows the offered versions, not the chosen pairing
    of their names. H is the common part of the price, s the loss per
    missing match from (Ск33б, Ск86я.5), L the scale in (Ск43в). -/
theorem same_response {I : Type*} [Fintype I]
    (a b : I → Bool) (pair : I ≃ I) (read : Bool → Bool → ℝ)
    (reverse : ∀ x y, read x y = -read y x) (sensitive : read true false ≠ 0)
    (H s L : ℝ) (paid : 0 < s) (scale : 0 < L) :
    (∑ i, read (a i) (b (pair i))) / (read true false * L) =
    ((H - s * (∑ i, if b i then (1:ℝ) else 0)) -
     (H - s * (∑ i, if a i then (1:ℝ) else 0))) / (s * L) := by
  let bit (x : Bool) : ℝ := if x then 1 else 0
  have single (x y : Bool) : read x y = read true false * (bit x - bit y) := by
    cases x <;> cases y <;> simp [bit] <;>
      linarith [reverse false false, reverse true true, reverse false true]
  have eq : (∑ i, read (a i) (b (pair i))) =
      read true false * ((∑ i, bit (a i)) - ∑ i, bit (b i)) := by
    have reindex : (∑ i, bit (b (pair i))) = ∑ i, bit (b i) :=
      Equiv.sum_comp pair (fun i => bit (b i))
    rw [← reindex, ← Finset.sum_sub_distrib, Finset.mul_sum]
    exact Finset.sum_congr rfl fun i _ => single _ _
  rw [eq]
  unfold bit
  field_simp
  ring

/-- The two moments reproduce the entire price including births. No
    assertion about the spectrum of other devices is used. -/
theorem same_action {I : Type*} [Fintype I] (p H : ℝ) (eigen : I → ℝ) (j : ℝ → ℝ)
    (hp : 0 < p) (small : p < 1) (free : j 0 = 0)
    (spectrum : ∀ i, eigen i = 0 ∨ eigen i = p ∨ eigen i = 1) :
    H + ∑ i, j (eigen i) = H +
      ((j p - p^2 * j 1) / (p-p^2) * (∑ i, eigen i) +
       (p * j 1 - j p) / (p-p^2) * (∑ i, eigen i ^ 2)) := by
  have d : p - p^2 ≠ 0 := ne_of_gt (by nlinarith [mul_pos hp (sub_pos.mpr small)])
  rw [Finset.mul_sum, Finset.mul_sum, ← Finset.sum_add_distrib]
  congr 1
  refine Finset.sum_congr rfl fun i _ => ?_
  rcases spectrum i with h | h | h
  · simp [h, free]
  · rw [h, div_mul_eq_mul_div, div_mul_eq_mul_div, ← add_div, eq_div_iff d]
    ring
  · rw [h, div_mul_eq_mul_div, div_mul_eq_mul_div, ← add_div, eq_div_iff d]
    ring

#print axioms first_use
#print axioms second_use
#print axioms same_response
#print axioms same_action
end D0.TwoQuestions
