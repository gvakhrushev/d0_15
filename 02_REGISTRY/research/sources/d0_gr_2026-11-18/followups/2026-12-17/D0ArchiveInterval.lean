import Mathlib.Analysis.Matrix.Order
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.FieldSimp
import Mathlib.Tactic.Ring
import Mathlib.Tactic.LinearCombination

namespace D0ArchiveInterval

open Matrix

section
variable {ι τ κ : Type*} [Fintype ι] [Fintype τ] [Fintype κ] [DecidableEq ι]

theorem arrival_flux (B : Matrix ι ι ℝ) (G : Matrix ι τ ℝ)
    (h : B * Bᴴ + G * Gᴴ = 1) (j : ℕ) :
    (B^j * G) * (B^j * G)ᴴ = B^j * (B^j)ᴴ - B^(j+1) * (B^(j+1))ᴴ := by
  have hg : G * Gᴴ = 1 - B * Bᴴ := eq_sub_of_add_eq' h
  rw [pow_succ, conjTranspose_mul, conjTranspose_mul]
  simp only [Matrix.mul_assoc]
  rw [← Matrix.mul_assoc G, hg, Matrix.sub_mul, Matrix.one_mul, Matrix.mul_sub]
  simp only [Matrix.mul_assoc]

theorem truncated_wait (B : Matrix ι ι ℝ) (G : Matrix ι τ ℝ)
    (h : B * Bᴴ + G * Gᴴ = 1) (n : ℕ) :
    (∑ j ∈ Finset.range n, trace ((B^j * G) * (B^j * G)ᴴ)) =
      trace (1 : Matrix ι ι ℝ) - trace (B^n * (B^n)ᴴ) := by
  induction n with
  | zero => simp
  | succ n ih =>
    rw [Finset.sum_range_succ, ih, arrival_flux B G h, trace_sub]
    ring

theorem root_measure (W : κ → Matrix ι τ ℝ) (F T : Matrix ι ι ℝ) (t : Matrix τ τ ℝ)
    (hw : ∑ i, W i * (W i)ᴴ = 1) (hi : ∀ i, W i * t = T * W i) :
    trace (t * (∑ i, (W i)ᴴ * F * W i)) = trace (T * F) := by
  rw [Matrix.mul_sum, Matrix.trace_sum]
  calc
    _ = ∑ i, trace (T * (W i * (W i)ᴴ) * F) := by
      refine Finset.sum_congr rfl fun i _ => ?_
      rw [trace_mul_cycle' t ((W i)ᴴ * F) (W i), ← Matrix.mul_assoc,
          hi i]
      simp only [Matrix.mul_assoc]
    _ = _ := by
      rw [← Matrix.trace_sum, ← Matrix.sum_mul, ← Matrix.mul_sum, hw, Matrix.mul_one]

omit [DecidableEq ι] in
theorem poisson_balance (Q T F V Y V' X X' : Matrix ι ι ℝ)
    (dual : trace ((Q - T * F) * V) = trace (Y * (V - V')))
    (stop : V - V' = X - X') (m t : ℝ)
    (arrivals : trace (T * F * V) = m * t) :
    trace (Q * V) - m * t = trace (Y * X) - trace (Y * X') := by
  rw [Matrix.sub_mul, Matrix.trace_sub, arrivals, stop, Matrix.mul_sub,
      Matrix.trace_sub] at dual
  exact dual

theorem weighted_flux (T : Matrix ι ι ℝ) (G : Matrix τ ι ℝ)
    (ht : (T - 1).PosSemidef) :
    trace (Gᴴ * G) ≤ trace (T * (Gᴴ * G)) := by
  have h := (ht.mul_mul_conjTranspose_same G).trace_nonneg
  rw [trace_mul_cycle, Matrix.mul_sub, Matrix.mul_one,
      Matrix.trace_sub] at h
  rw [trace_mul_comm T]
  exact sub_nonneg.mp h

theorem delay_selects (W : κ → Matrix ι τ ℝ) (F T : Matrix ι ι ℝ)
    (t : Matrix τ τ ℝ) (G X : Matrix ι ι ℝ)
    (hw : ∑ i, W i * (W i)ᴴ = 1) (hi : ∀ i, W i * t = T * W i)
    (ht : (T - 1).PosSemidef) (q : ℝ)
    (budget : trace (T * (F + Gᴴ * G)) + trace (Xᴴ * X) = q)
    (measured : q ≤ trace (t * (∑ i, (W i)ᴴ * F * W i))) :
    X = 0 ∧ G = 0 := by
  rw [root_measure W F T t hw hi] at measured
  rw [Matrix.mul_add, Matrix.trace_add] at budget
  have hx := (Matrix.posSemidef_conjTranspose_mul_self X).trace_nonneg
  have hg := (Matrix.posSemidef_conjTranspose_mul_self G).trace_nonneg
  have h := weighted_flux T G ht
  constructor
  · exact Matrix.trace_conjTranspose_mul_self_eq_zero_iff.mp (by linarith)
  · exact Matrix.trace_conjTranspose_mul_self_eq_zero_iff.mp (by linarith)

end

section
variable {q q₀ m m₀ d d₀ s δ b c ε u v L : ℝ}

theorem finite_difference (h0 : q₀ = m₀*d₀) (h : q = m*d)
    (hs : s = q₀-q) (hδ : δ = m-m₀) :
    s + d*δ = m₀*(d₀-d) ∧ s + d₀*δ = m*(d₀-d) := by
  rw [hs, hδ, h0, h]
  constructor <;> ring

theorem rank_cost_bound (h : s + δ ≤ b + 2*L*u*v)
    (hu : u^2 = s) (hv : v^2 = ε) :
    s/2 + δ ≤ b + 2*L^2*ε := by
  rw [← hu] at h
  rw [← hu, ← hv]
  linear_combination h + (1/2) * sq_nonneg (u - 2*L*v)

theorem discrete_rigidity (n : ℕ) (h : (n : ℝ)/2 + δ ≤ b)
    (hd : 0 ≤ δ) (hb : b < 1/2) : n = 0 := by
  by_contra hn
  have h1 : (1 : ℝ) ≤ n := by exact_mod_cast Nat.one_le_iff_ne_zero.mpr hn
  linarith

theorem free_ranks_bound (h : s + d₀*δ = m*(d₀-d)) (hδ : 0 ≤ δ)
    (hs : -c*δ ≤ s) (hc : c < d₀) (hm : 0 < m) :
    d ≤ d₀ ∧ δ ≤ m*(d₀-d)/(d₀-c) := by
  have h1 : (d₀-c)*δ ≤ m*(d₀-d) := by linarith
  have h2 : 0 ≤ m*(d₀-d) := le_trans (mul_nonneg (sub_nonneg.mpr hc.le) hδ) h1
  exact ⟨sub_nonneg.mp (nonneg_of_mul_nonneg_right h2 hm),
    (le_div_iff₀ (sub_pos.mpr hc)).mpr (by linarith)⟩

theorem free_ranks_zero (h : s + d₀*δ = m*(d₀-d)) (hδ : 0 ≤ δ)
    (hs : -c*δ ≤ s) (hc : c < d₀) (hm : 0 < m) (hobs : d₀ ≤ d) :
    δ = 0 ∧ s = 0 := by
  obtain ⟨h1, h2⟩ := free_ranks_bound h hδ hs hc hm
  rw [le_antisymm h1 hobs, sub_self, mul_zero, zero_div] at h2
  have hd := le_antisymm h2 hδ
  exact ⟨hd, by rw [hd, le_antisymm h1 hobs] at h; linarith⟩

theorem missing_directions (n a k η : ℝ) (hn : 0 ≤ n) (he : 0 < η)
    (hk : η*k ≤ a*δ) (hp : -n*k ≤ s) :
    -(n*a/η)*δ ≤ s := by
  apply le_trans _ hp
  rw [neg_mul, neg_mul, neg_le_neg_iff, div_mul_eq_mul_div]
  apply (le_div_iff₀ he).mpr
  linarith only [mul_le_mul_of_nonneg_left hk hn]

theorem irrational_prices (a c q₁ q₂ k₁ k₂ : ℚ) (p : ℝ)
    (hp : ∀ t : ℚ, (t : ℝ) ≠ p) (hc : c ≠ 0) (hq : q₁ ≠ 0)
    (h : (q₁:ℝ)*((a:ℝ)+(c:ℝ)*p+(k₂:ℝ)) =
          (q₂:ℝ)*((a:ℝ)+(c:ℝ)*p+(k₁:ℝ))) :
    q₁ = q₂ ∧ k₁ = k₂ := by
  have hn : (q₁:ℝ) ≠ 0 := by exact_mod_cast hq
  have heq : q₁ = q₂ := by
    by_contra hne
    apply hp ((q₂*(a+k₁)-q₁*(a+k₂))/(c*(q₁-q₂)))
    push_cast
    have hc' : (c:ℝ) ≠ 0 := by exact_mod_cast hc
    have hd : (q₁:ℝ) - (q₂:ℝ) ≠ 0 := sub_ne_zero.mpr (by exact_mod_cast hne)
    apply (div_eq_iff (mul_ne_zero hc' hd)).mpr
    linarith only [h]
  rw [← heq] at h
  have he : (k₁:ℝ) = (k₂:ℝ) := by linarith only [mul_left_cancel₀ hn h]
  exact ⟨heq, by exact_mod_cast he⟩

theorem old_price (heat work j₁ cost k : ℝ)
    (hc : cost = heat + work + k*j₁)
    (h : s+k ≤ b) (hs : 0 ≤ s) (hk : 0 ≤ k) (hb : b ≤ 0) :
    cost = heat + work := by
  have h0 : k = 0 := by linarith
  rw [hc, h0, zero_mul, add_zero]

end

section
variable {a b n m k l x y c δ ε : ℝ}

theorem two_arms_deficit (hk : 0 ≤ k) (hl : 0 ≤ l)
    (hx : x*k ≤ δ) (hy : y*l ≤ ε)
    (hn : n ≤ c*x) (hm : m ≤ c*y)
    (hc : 0 ≤ c) (hb : -(n*k+m*l) ≤ b) :
    -c*(δ+ε) ≤ b := by
  have h₁ := mul_le_mul_of_nonneg_right hn hk
  have h₂ := mul_le_mul_of_nonneg_right hm hl
  have h₃ := mul_le_mul_of_nonneg_left hx hc
  have h₄ := mul_le_mul_of_nonneg_left hy hc
  linarith

theorem symmetric_width (d r t s : ℝ) (hd : 0 < d)
    (hr : 8*r ≤ d) (ht : 2*l+2 ≤ t) (hl : 1 ≤ l)
    (hm : 0 < m) (hs : s ≤ 5*r/4) (he : m = d/2+s) :
    8*(l-1)/3 < (t*d-2*l*r-d/2)/m := by
  have hi : m ≤ 21*d/32 := by linarith
  have h1 := mul_le_mul_of_nonneg_right ht hd.le
  have h2 := mul_le_mul_of_nonneg_left hr (show 0 ≤ l by linarith)
  have h3 := mul_le_mul_of_nonneg_left hi (sub_nonneg.mpr hl)
  apply (lt_div_iff₀ hm).mpr
  linarith

theorem sector_bound (r w d m ξ : ℝ)
    (hr : 0 < r) (hw : 1 ≤ r*w)
    (h : w*max (d-m) 0 ≤ ξ) : d-r*ξ ≤ m := by
  have h1 := mul_le_mul_of_nonneg_left h hr.le
  have h2 := mul_le_mul_of_nonneg_right hw (le_max_right (d-m) 0)
  linarith [le_max_left (d-m) (0 : ℝ)]

theorem clock_error (M q s bound : ℝ) (hm : M = a + δ)
    (h : q = M*c) (h₀ : q+s = a*b) (hP : 0 ≤ c)
    (hδ : 0 ≤ δ) (h₂ : a*(b-c) ≤ bound) :
    s ≤ bound := by
  have ht : s + c*δ = a*(b-c) := by rw [mul_sub, ← h₀, h, hm]; ring
  linarith only [ht, h₂, mul_nonneg hP hδ]

end

end D0ArchiveInterval
