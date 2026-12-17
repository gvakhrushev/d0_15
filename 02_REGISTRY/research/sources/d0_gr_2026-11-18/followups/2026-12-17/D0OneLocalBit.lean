import D0.Representation.GoldenCoherentMemory

/-! Finite algebra of the one-bit criterion, not a physical admissibility axiom. -/
namespace D0OneLocalBit

theorem rank_gap (d k : ℝ) (hd : 5 ≤ d) (hk : 2 ≤ k) (hle : k ≤ d) :
    2*d - 2 < 2*k*(d-k) + k*(k-1)/2 := by
  have pos := mul_pos (show 0 < k-1 by linarith)
    (show 0 < d-4+3*(d-k) by linarith)
  linarith

theorem collision (a b c d : ℝ) (h : a+b+c+d = 1) :
    (a-(a+b)*(a+c))^2 + (b-(a+b)*(b+d))^2 +
    (c-(c+d)*(a+c))^2 + (d-(c+d)*(b+d))^2 =
    4*(d-(c+d)*(b+d))^2 := by
  rw [show a = 1-b-c-d by linarith]
  ring

theorem probability_gap (b δ : ℝ) (hδ : δ < b/4)
    (s t : ℝ) (hs : s ≤ 4*δ) (ht : t ≤ 4*δ) : max s t < b :=
  max_lt (by linarith) (by linarith)

theorem golden_diagonal (p : ℝ) (hp : 0 < p) (h : p+p^2 = 1) :
    0 < p-p^2 := by
  have h1 : p < 1 := by linarith [sq_pos_of_pos hp]
  nlinarith [mul_pos hp (sub_pos.mpr h1)]

open D0.Representation.GoldenCoherentMemory

/-- Literal probabilities on the active/fresh pair, with the owner's basis order. -/
theorem fullStep_probabilities (a p : ℝ) (ha : a^2 = p) :
    fullStep a p 0 0 ^ 2 = p ∧ fullStep a p 3 0 ^ 2 = p^2 ∧
    fullStep a p 0 2 ^ 2 = p^2 ∧ fullStep a p 3 2 ^ 2 = p ∧
    fullStep a p 1 0 = 0 ∧ fullStep a p 2 0 = 0 ∧
    fullStep a p 1 2 = 0 ∧ fullStep a p 2 2 = 0 := by
  simp [fullStep, ha]

theorem fullStep_defect (a p : ℝ) (ha : a^2 = p) (h : p+p^2 = 1) :
    4*((fullStep a p 3 0)^2 -
      ((fullStep a p 2 0)^2 + (fullStep a p 3 0)^2) *
      ((fullStep a p 1 0)^2 + (fullStep a p 3 0)^2))^2 = 4*p^6 := by
  obtain ⟨_, h3, _, _, h1, h2, _, _⟩ := fullStep_probabilities a p ha
  rw [h1, h2, h3]
  have e : p^2 - p^2*p^2 = p^3 := by
    nlinarith [congrArg (fun t : ℝ => p^2*t) h]
  rw [show (0:ℝ)^2 = 0 by norm_num, zero_add, e]
  ring

/-- No effect on either marginal can perfectly recover the original bit. -/
theorem fullStep_no_local_read (p a b : ℝ) (hp : 0 < p) (h : p+p^2 = 1)
    (ha : 0 ≤ a) (hb : b ≤ 1) :
    (p*b+p^2*a) - (p^2*b+p*a) < 1 := by
  have pos := golden_diagonal p hp h
  nlinarith [mul_le_mul_of_nonneg_left (show b-a ≤ 1 by linarith) pos.le,
             sq_pos_of_pos hp]

/-- In the controlled form U(i,y) = (aᵢ,Bᵢ y), the second local question
intertwines block i with a single reference block r. Only those edges
are needed. The input is qᵢ Bᵢ = tᵢ Bᵣ, after right multiplication by Bᵣ. -/
theorem one_column_forces_signs {α β : Type} [Fintype β]
    (B : α → β → β → ℝ) (r : α) (col : β)
    (q t : α → ℝ) (nonzero : ∀ i, q i ≠ 0)
    (unit : ∀ i, ∑ j, B i j col ^ 2 = 1)
    (edge : ∀ i j k, q i * B i j k = t i * B r j k) :
    ∀ i, (∀ j k, B i j k = B r j k) ∨ (∀ j k, B i j k = -B r j k) := by
  intro i
  have sq : q i ^ 2 = t i ^ 2 := by
    calc
      _ = q i ^ 2 * ∑ j, B i j col ^ 2 := by rw [unit i, mul_one]
      _ = t i ^ 2 * ∑ j, B r j col ^ 2 := by
        rw [Finset.mul_sum, Finset.mul_sum]
        apply Finset.sum_congr rfl
        intro j _
        rw [← mul_pow, ← mul_pow, edge i j col]
      _ = t i ^ 2 := by rw [unit r, mul_one]
  have fact : (q i - t i)*(q i + t i) = 0 := by nlinarith
  rcases mul_eq_zero.mp fact with h | h
  · left
    intro j k
    apply mul_left_cancel₀ (nonzero i)
    rw [edge i j k, sub_eq_zero.mp h]
  · right
    intro j k
    apply mul_left_cancel₀ (nonzero i)
    rw [edge i j k, show t i = -q i by linarith]
    ring

/-- At most d+1 orthogonal blocks. A uniform bound on all probes bounds
the squared norm of the entire pulled-back row. -/
theorem probe_budget {α : Type} [Fintype α] (block : α → ℝ) (b e : ℝ)
    (h : ∀ i, block i ^ 2 ≤ b ^ 2) (decomp : e^2 = ∑ i, block i ^ 2) :
    e^2 ≤ (Fintype.card α : ℝ) * b^2 := by
  rw [decomp]
  calc
    _ ≤ ∑ _i : α, b^2 := Finset.sum_le_sum (fun i _ => h i)
    _ = _ := by simp

/-- Closeness to a product bounds both marginal eigenvalue deficits quadratically. -/
theorem marginal_loss (a b c e : ℝ) (overlap : c = 1 - e^2/2)
    (first : c^2 ≤ a) (second : c^2 ≤ b) :
    2*(1-a)+2*(1-b) ≤ 4*e^2 := by
  rw [overlap] at first second
  nlinarith [sq_nonneg (e^2)]

/-- Clearing the positive denominator in (14) loses no factor of sqrt M. -/
theorem quadratic_transfer (s k e m r u : ℝ) (hs : 0 < s) (hk : 0 < k)
    (before : (k*s*e)^2 ≤ (m+1)*r^2)
    (rotation : u ≤ r + k*s*e^2) :
    u ≤ r + (m+1)*r^2/(k*s) := by
  have pos := mul_pos hk hs
  have bound : k*s*e^2 ≤ (m+1)*r^2/(k*s) := by
    apply (le_div_iff₀ pos).mpr
    calc
      _ = (k*s*e)^2 := by ring
      _ ≤ _ := before
  linarith

end D0OneLocalBit
