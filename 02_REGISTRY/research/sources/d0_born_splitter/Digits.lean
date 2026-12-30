import Application
import Mathlib.RingTheory.IntegralClosure.IntegrallyClosed

/-!
Every address of a finite command word has algebraic-integer real and
imaginary components. Thus a centered ternary cell always contains the
signal in its interior. No decision on a knife edge is required.
-/
set_option autoImplicit false
noncomputable section
open Filter Topology Polynomial
namespace D0Audit.Splitter

variable {I H : Type} {t p : ℝ}

/-- A finite state preparation, without a length cap or any extension in width. -/
inductive Made [DecidableEq I] (t p : ℝ) (a : I) : (I → ℂ) → Prop
  | basis : Made t p a (fun j => if j = a then 1 else 0)
  | gate {z} (h : Made t p a z) {b c : I} (bc : b ≠ c) :
      Made t p a (act b c (mix t p) z)
  | phase {z} (h : Made t p a z) {b c : I} (bc : b ≠ c) :
      Made t p a (act b c J₂ z)

def IntegralPair (z : ℂ) : Prop := IsIntegral ℤ z.re ∧ IsIntegral ℤ z.im

theorem golden_integral (root : p + p^2 = 1) (square : t^2 = p) :
    IsIntegral ℤ t ∧ IsIntegral ℤ p := by
  have hp : IsIntegral ℤ p := by
    refine ⟨(X^2 + (X - 1) : ℤ[X]), monic_X_pow_add ?_, ?_⟩
    · compute_degree!
    · simp
      linarith
  exact ⟨IsIntegral.of_pow (n := 2) (by decide) (square.symm ▸ hp), hp⟩

theorem int_real (m : ℤ) : IsIntegral ℤ (m : ℝ) := by
  simpa using (isIntegral_algebraMap (R := ℤ) (A := ℝ) (x := m))

theorem not_half : ¬ IsIntegral ℤ (1 / 2 : ℝ) := by
  intro h
  have q : IsIntegral ℤ (1 / 2 : ℚ) := by
    apply (isIntegral_algebraMap_iff (B := ℝ) (algebraMap ℚ ℝ).injective).mp
    simpa using h
  obtain ⟨m, hm⟩ := IsIntegrallyClosed.isIntegral_iff.mp q
  have e : (m : ℚ) = 1 / 2 := by simpa using hm
  have w : m * 2 = 1 := by exact_mod_cast (eq_div_iff (by norm_num : (2 : ℚ) ≠ 0)).mp e
  omega

theorem Made.integral [DecidableEq I] {a : I} {z : I → ℂ} (h : Made t p a z)
    (root : p + p^2 = 1) (square : t^2 = p) (j : I) : IntegralPair (z j) := by
  obtain ⟨ht, hp⟩ := golden_integral root square
  induction h generalizing j with
  | basis =>
    by_cases ja : j = a <;> simp [ja, IntegralPair, isIntegral_one, isIntegral_zero]
  | @gate z _ b c _ ih =>
    by_cases jb : j = b
    · simp [act, put, jb, mix, IntegralPair]
      exact ⟨(ht.mul (ih b).1).sub (hp.mul (ih c).1),
        (ht.mul (ih b).2).sub (hp.mul (ih c).2)⟩
    by_cases jc : j = c
    · simp only [act, put, if_neg jb, if_pos jc]
      simp [mix, IntegralPair]
      exact ⟨(hp.mul (ih b).1).add (ht.mul (ih c).1),
        (hp.mul (ih b).2).add (ht.mul (ih c).2)⟩
    simpa [act, put, jb, jc] using ih j
  | @phase z _ b c _ ih =>
    by_cases jb : j = b
    · simpa [act, put, jb, J₂] using ih b
    by_cases jc : j = c
    · simp only [act, put, if_neg jb, if_pos jc]
      simp [J₂, IntegralPair]
      exact ⟨(ih c).2, (ih c).1⟩
    simpa [act, put, jb, jc] using ih j

def digit (n : ℕ) (x : ℝ) : ℤ := ⌊(3:ℝ)^n * x + 1/2⌋

theorem strict_digit {x : ℝ} (h : IsIntegral ℤ x) (n : ℕ) :
    (digit n x : ℝ) < 3^n * x + 1/2 := by
  apply lt_of_le_of_ne (Int.floor_le _)
  intro eq
  have three : IsIntegral ℤ (3:ℝ) := by simpa using int_real 3
  have hi := (int_real (digit n x)).sub ((three.pow n).mul h)
  apply not_half
  rwa [show (1:ℝ) / 2 = digit n x - 3^n * x by unfold digit; rw [eq]; ring]

theorem same_digit {x : ℝ} (h : IsIntegral ℤ x) (n : ℕ) :
    ∀ᶠ y in 𝓝 x, digit n y = digit n x := by
  have lim : Tendsto (fun y : ℝ => (3:ℝ)^n * y + 1/2) (𝓝 x) (𝓝 (3^n * x + 1/2)) :=
    (by fun_prop : Continuous (fun y : ℝ => (3:ℝ)^n * y + 1/2)).tendsto x
  filter_upwards [lim.eventually (lt_mem_nhds (strict_digit h n)),
    lim.eventually (gt_mem_nhds (Int.lt_floor_add_one _))] with y lo hi
  exact Int.floor_eq_iff.mpr ⟨le_of_lt lo, hi⟩

def record (n : ℕ) (z : I → ℂ) (j : I) := (digit n (z j).re, digit n (z j).im)

theorem same_record [Fintype I] {z : I → ℂ} (h : ∀ j, IntegralPair (z j)) (n : ℕ) :
    ∃ ρ : ℝ, 0 < ρ ∧ ∀ w : I → ℂ, (∀ j, dist (w j) (z j) < ρ) →
      record n w = record n z := by
  have ev : ∀ᶠ w in 𝓝 z, ∀ j : I, record n w j = record n z j := by
    apply eventually_all.mpr
    intro j
    have re : Continuous (fun w : I → ℂ => (w j).re) := by fun_prop
    have im : Continuous (fun w : I → ℂ => (w j).im) := by fun_prop
    filter_upwards [(re.tendsto z).eventually (same_digit (h j).1 n),
      (im.tendsto z).eventually (same_digit (h j).2 n)] with w hr hi
    exact Prod.ext hr hi
  obtain ⟨ρ, pos, f⟩ := Metric.eventually_nhds_iff.mp ev
  exact ⟨ρ, pos, fun _ hw => funext (f ((dist_pi_lt_iff pos).mpr hw))⟩

end D0Audit.Splitter
