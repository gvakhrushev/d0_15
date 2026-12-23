import GRFinish

/-!
The two outcomes used by §7.7с.6. All charges and both end credits
are variables. There is one joint denominator at the early stop.
The second run keeps the amplitude of the error AND the refused part.
-/
namespace D0.Physical
open D0GRExecution

noncomputable section
structure Bill where
  steps : ℕ
  names : ℕ
  μ : Fin (names + 1) → ℝ
  spend : Fin (steps + 1) → Fin (names + 1) → ℝ
  first : Fin (steps + 1) → Fin (names + 1) → ℝ
  last : Fin (steps + 1) → Fin (names + 1) → ℝ
  f : Fin (names + 1) → ℝ
  p : ℝ
  γ : ℝ
  mass : ∀ x, 0 < μ x
  total : ∑ x, μ x = 1
  occupied : ∀ t x, 0 < spend t x
  code : ∀ t, ∑ x, spend t x ≤ 1
  lower₀ : ∀ t x, μ x ≤ first t x
  lower₁ : ∀ t x, μ x ≤ last t x
  path : ∀ x, f x ^ 2 = ∏ t, spend t x ^ 2 / (first t x * last t x)
  positive : ∀ x, 0 < f x
  mixed : 0 < p
  other : p < 1

def power (b : Bill) := ∑ x, b.μ x * b.f x ^ 2
def mean (b : Bill) := ∑ x, b.μ x * b.f x
def variance (b : Bill) := ∑ x, b.μ x * (b.f x - mean b)^2

def firstStop (b : Bill) := b.p / (b.p + (1 - b.p) * power b) ≤ b.p
def secondStop (b : Bill) :=
  b.p^3 * (mean b - b.γ)^2 + b.p^2 * variance b = 0

def literal (b : Bill) := b.γ = 1 ∧ ∀ t x,
  b.spend t x = b.μ x ∧ b.first t x = b.μ x ∧ b.last t x = b.μ x

theorem first_iff (b : Bill) : firstStop b ↔ 1 ≤ power b := by
  have hp := b.mixed
  have ho := sub_pos.mpr b.other
  have h : 0 ≤ power b :=
    Finset.sum_nonneg (fun x _ => mul_nonneg (b.mass x).le (sq_nonneg _))
  rw [firstStop,div_le_iff₀ (by positivity)]
  conv_lhs => lhs; rw [← mul_one b.p]
  rw [mul_le_mul_iff_right₀ hp,← sub_le_iff_le_add']
  constructor
  · intro h
    exact le_of_mul_le_mul_left (by rw [mul_one]; exact h) ho
  · intro e
    exact le_mul_of_one_le_right ho.le e

theorem unit_mean (b : Bill) (a : ℝ) (eq : ∀ x, b.f x = a) :
    mean b = a ∧ power b = a^2 ∧ variance b = 0 := by
  have m : mean b = a := by simp [mean,eq,← Finset.sum_mul,b.total]
  exact ⟨m,by simp [power,eq,← Finset.sum_mul,b.total], by simp [variance,m,eq]⟩

theorem second_iff (b : Bill) : secondStop b ↔ ∀ x, b.f x = b.γ := by
  constructor
  · intro h
    have hp := b.mixed
    have d (x) (_ : x ∈ Finset.univ) :
        0 ≤ b.μ x * (b.f x - mean b)^2 :=
      mul_nonneg (b.mass x).le (sq_nonneg _)
    have v : 0 ≤ variance b := Finset.sum_nonneg d
    unfold secondStop at h
    obtain ⟨hz,hw⟩ := (add_eq_zero_iff_of_nonneg (by positivity) (by positivity)).mp h
    have hq := sub_eq_zero.mp (sq_eq_zero_iff.mp
      ((mul_eq_zero.mp hz).resolve_left (by positivity)))
    have eq := (mul_eq_zero.mp hw).resolve_left (by positivity)
    intro x
    have e := (Finset.sum_eq_zero_iff_of_nonneg d).mp eq x (Finset.mem_univ _)
    exact (sub_eq_zero.mp (sq_eq_zero_iff.mp
      ((mul_eq_zero.mp e).resolve_left (b.mass x).ne'))).trans hq
  · intro e
    obtain ⟨m,_,v⟩ := unit_mean b b.γ e
    simp [secondStop,m,v]

theorem saturated (b : Bill) (e : ∀ t x,
    b.spend t x = b.μ x ∧ b.first t x = b.μ x ∧ b.last t x = b.μ x) :
    ∀ x, b.f x = 1 := by
  intro x
  have h := b.path x
  have a (t) : b.spend t x ^ 2 / (b.first t x * b.last t x) = 1 := by
    rw [(e t x).1,(e t x).2.1,(e t x).2.2,pow_two,div_self (by have := b.mass x; positivity)]
  simp only [a,Finset.prod_const_one] at h
  nlinarith [b.positive x]

theorem first_and_second (b : Bill) :
    firstStop b ∧ secondStop b ↔ literal b := by
  rw [first_iff,second_iff]
  constructor
  · rintro ⟨e,late⟩
    obtain ⟨m,z,_⟩ := unit_mean b b.γ late
    have bound : power b ≤ mean b ^ 2 := by rw [m,z]
    have exactCost := paid_whole b.μ b.spend b.first b.last
      (fun t x => b.spend t x ^ 2 / (b.first t x * b.last t x)) b.mass b.total
      b.occupied b.code b.lower₀ b.lower₁ (fun _ _ => rfl) b.f b.path e (Or.inl bound)
    exact ⟨(late 0).symm.trans (saturated b exactCost 0),exactCost⟩
  · rintro ⟨g,e⟩
    have j := saturated b e
    exact ⟨by simp [(unit_mean b 1 j).2.1],by simpa [g] using j⟩

def attenuated : Bill where
  steps := 0
  names := 0
  μ _ := 1
  spend _ _ := 1/2
  first _ _ := 1
  last _ _ := 1
  f _ := 1/2
  p := 1/2
  γ := 1/2
  mass := by intros; norm_num
  total := by norm_num
  occupied := by intros; norm_num
  code := by intros; norm_num
  lower₀ := by intros; norm_num
  lower₁ := by intros; norm_num
  path := by intros; norm_num
  positive := by intros; norm_num
  mixed := by norm_num
  other := by norm_num

theorem late_without_early :
    secondStop attenuated ∧ ¬ firstStop attenuated ∧ ¬ literal attenuated := by
  rw [second_iff,first_iff]
  refine ⟨fun _ => rfl,?_,fun h => ?_⟩
  · change ¬ (1:ℝ) ≤ ∑ _ : Fin 1, (1:ℝ) * (1/2:ℝ)^2
    norm_num
  · have a : (1/2 : ℝ) = 1 := h.1
    norm_num at a

def tilted : Bill where
  steps := 0
  names := 1
  μ _ := 1/2
  spend _ x := if x = 0 then 3/4 else 1/4
  first _ _ := 1/2
  last _ _ := 1/2
  f x := if x = 0 then 3/2 else 1/2
  p := 1/2
  γ := 1
  mass := by intros; norm_num
  total := by norm_num [Fin.sum_univ_two]
  occupied := by intros; split <;> norm_num
  code := by
    intro _
    change (∑ x : Fin 2, if x = 0 then (3/4:ℝ) else 1/4) ≤ 1
    norm_num [Fin.sum_univ_two]
  lower₀ := by intros; norm_num
  lower₁ := by intros; norm_num
  path := by intro x; by_cases h : x = 0 <;> norm_num [h]
  positive := by intros; split <;> norm_num
  mixed := by norm_num
  other := by norm_num

theorem early_without_late :
    firstStop tilted ∧ ¬ secondStop tilted ∧ ¬ literal tilted := by
  have n : ¬ secondStop tilted := by
    intro h
    have e := (second_iff tilted).mp h 0
    change (3/2 : ℝ) = 1 at e
    norm_num at e
  refine ⟨?_,n,fun h => n (((first_and_second tilted).mpr h).2)⟩
  rw [first_iff]
  change (1:ℝ) ≤ ∑ x : Fin 2, (1/2:ℝ) * (if x = 0 then (3/2:ℝ) else 1/2)^2
  norm_num [Fin.sum_univ_two]

end
end D0.Physical
