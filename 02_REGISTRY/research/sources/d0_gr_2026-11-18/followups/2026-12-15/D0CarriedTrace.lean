import Mathlib.Algebra.BigOperators.Field
import Mathlib.Algebra.Order.BigOperators.Group.Finset
import Mathlib.Data.Real.Basic
import Mathlib.Tactic.FieldSimp
import Mathlib.Tactic.Ring

/-!
Finite refinement of a trace.  The mass already present at i is carried
by the fibre above i, with total coefficient one.  Only d is additional.
The statements concern the scalar trace after the indicated decomposition.
-/

namespace D0CarriedTrace

noncomputable section

variable {I J : Type*} [Fintype I] [Fintype J] [DecidableEq I]

def fibre (π : J → I) (f : J → ℝ) (i : I) : ℝ :=
  ∑ j with π j = i, f j

def refined (π : J → I) (u : I → ℝ) (q d : J → ℝ) (j : J) : ℝ :=
  q j * u (π j) + d j

variable {π : J → I} {u : I → ℝ} {q d : J → ℝ} {i₀ : I}

theorem sum_fibre (π : J → I) (f : J → ℝ) :
    ∑ i, fibre π f i = ∑ j, f j :=
  Finset.sum_fiberwise Finset.univ π f

omit [Fintype I] in
theorem fibre_refined (h : ∀ i, fibre π q i = 1) (u : I → ℝ) (d : J → ℝ) (i : I) :
    fibre π (refined π u q d) i = u i + fibre π d i := by
  unfold fibre refined
  rw [Finset.sum_add_distrib]
  congr 1
  calc
    _ = ∑ j with π j = i, q j * u i := Finset.sum_congr rfl fun j hj => by
      rw [(Finset.mem_filter.mp hj).2]
    _ = fibre π q i * u i := (Finset.sum_mul _ _ _).symm
    _ = u i := by rw [h, one_mul]

theorem sum_refined (h : ∀ i, fibre π q i = 1) (u : I → ℝ) (d : J → ℝ) :
    ∑ j, refined π u q d j = (∑ i, u i) + ∑ j, d j := by
  rw [← sum_fibre π (refined π u q d)]
  simp only [fibre_refined h, Finset.sum_add_distrib, sum_fibre]

theorem pos_refined (h : ∀ i, fibre π q i = 1) (hU : 0 < ∑ i, u i)
    (hd : ∀ j, 0 ≤ d j) : 0 < ∑ j, refined π u q d j := by
  rw [sum_refined h]
  exact add_pos_of_pos_of_nonneg hU (Finset.sum_nonneg fun j _ => hd j)

/-- The probability loss at a single untouched fibre, relative to its
old probability, is exactly the fraction of all new trace due to d. -/
theorem added_fraction (h : ∀ i, fibre π q i = 1) (hU : 0 < ∑ i, u i)
    (hd : ∀ j, 0 ≤ d j) (hi : 0 < u i₀) (h₀ : fibre π d i₀ = 0) :
    (∑ j, d j) / (∑ j, refined π u q d j) =
      1 - (fibre π (refined π u q d) i₀ / (∑ j, refined π u q d j)) /
        (u i₀ / (∑ i, u i)) := by
  have hV := pos_refined h hU hd
  rw [fibre_refined h, h₀, add_zero]
  field_simp
  rw [sum_refined h]
  ring

/-- Preserving the probability of an untouched positive fibre forces
every nonnegative addition to vanish, including at other fibres. -/
theorem no_additions (h : ∀ i, fibre π q i = 1) (hU : 0 < ∑ i, u i)
    (hd : ∀ j, 0 ≤ d j) (hi : 0 < u i₀) (h₀ : fibre π d i₀ = 0)
    (hprob : fibre π (refined π u q d) i₀ / (∑ j, refined π u q d j) =
      u i₀ / (∑ i, u i)) :
    (∑ j, refined π u q d j) = (∑ i, u i) ∧ ∀ j, d j = 0 := by
  have hfrac := added_fraction h hU hd hi h₀
  rw [hprob, div_self (div_pos hi hU).ne', sub_self] at hfrac
  have hsum := (div_eq_zero_iff.mp hfrac).resolve_right (pos_refined h hU hd).ne'
  refine ⟨by rw [sum_refined h, hsum, add_zero], fun j => ?_⟩
  exact (Finset.sum_eq_zero_iff_of_nonneg (fun i _ => hd i)).mp hsum j (Finset.mem_univ j)

/-- Total variation on the old labels is at most the added fraction.
Nonnegativity of q is not needed for the coarse probabilities. -/
theorem tv_le_added_fraction (h : ∀ i, fibre π q i = 1) (hU : 0 < ∑ i, u i)
    (hu : ∀ i, 0 ≤ u i) (hd : ∀ j, 0 ≤ d j) :
    (∑ i, |fibre π (refined π u q d) i / (∑ j, refined π u q d j) -
      u i / (∑ i, u i)|) / 2 ≤ (∑ j, d j) / (∑ j, refined π u q d j) := by
  let U := ∑ i, u i
  let V := ∑ j, refined π u q d j
  let D := ∑ j, d j
  have hV : 0 < V := pos_refined h hU hd
  have hD : 0 ≤ D := Finset.sum_nonneg fun j _ => hd j
  have hUV : V = U + D := sum_refined h u d
  have step (i : I) :
      |fibre π (refined π u q d) i / V - u i / U| ≤
        fibre π d i / V + u i * (D / (U * V)) := by
    have ht : fibre π (refined π u q d) i / V - u i / U =
        fibre π d i / V - u i * (D / (U * V)) := by
      rw [fibre_refined h]
      change 0 < U at hU
      field_simp
      rw [hUV]
      ring
    rw [ht]
    have he : 0 ≤ fibre π d i := Finset.sum_nonneg fun j _ => hd j
    have hb : 0 ≤ u i * (D / (U * V)) := mul_nonneg (hu i) (div_nonneg hD (mul_nonneg hU.le hV.le))
    simpa only [abs_of_nonneg (div_nonneg he hV.le), abs_of_nonneg hb] using
      abs_sub (fibre π d i / V) (u i * (D / (U * V)))
  refine div_le_iff₀ (by norm_num : (0 : ℝ) < 2) |>.mpr ?_
  refine (Finset.sum_le_sum fun i _ => step i).trans ?_
  rw [Finset.sum_add_distrib, ← Finset.sum_div, ← Finset.sum_mul, sum_fibre]
  change D / V + U * (D / (U * V)) ≤ D / V * 2
  change 0 < U at hU
  exact le_of_eq (by field_simp; ring)

end

end D0CarriedTrace
