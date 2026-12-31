import OriginLaw
import Account

/-!
The full-tail hypothesis can be dropped. Start with an arbitrary common
old domain, not one denominator chosen separately for every outcome.
The same masked reference check makes the surviving sets disjoint.
-/
noncomputable section
namespace D0.Origin
open D0.ScenePrice D0.Far D0.Bias D0.Stationary Filter
open scoped Topology Classical

variable {d T K n : ℕ} {s : Zone} {p r k : ℝ}

def quotient (m : ℕ → ℕ) (x : Zone) (n : ℕ) := ⌈(m n : ℝ) / places x n⌉₊
def priceOf (m : ℕ → ℕ) (x : Zone) (n : ℕ) := fee (quotient m x n)

theorem frontier {Q : Type} (S : Finset Q) (x : Zone) (n w : ℕ) :
    Addressable {a // a ∈ S} (Orders n x × Orders n x) w ↔
      fee ⌈(S.card : ℝ) / places x n⌉₊ ≤ w := by
  rw [equivalent (Fintype.equivFin _) (paired x n) (room x n),Fintype.card_coe,
    exact_price,Nat.ceil_le,div_le_iff₀ (by exact_mod_cast room x n : 0 < (places x n : ℝ))]
  norm_cast

/-- Tightness is a statement about the price quoted, not an axiom
that the actual dynamics always take a shortest trajectory. -/
theorem general_quote {Q R : Type} (S : Finset Q) (b : Q → R)
    (x : Zone) (n w : ℕ) :
    AtLimit (Using (fun a : {a // a ∈ S} => a.val) b (Orders n x × Orders n x)) w ↔
      (∀ a ∈ S, Isolated b a) ∧ w = fee ⌈(S.card : ℝ) / places x n⌉₊ := by
  simp only [AtLimit, reference_iff Subtype.val_injective,frontier,Subtype.forall]
  constructor
  · rintro ⟨⟨ok,cap⟩,refuse⟩
    refine ⟨ok,?_⟩
    by_contra ne
    exact refuse (by omega) ⟨ok,by omega⟩
  · rintro ⟨ok,eq⟩
    exact ⟨⟨ok,eq.ge⟩,fun hw h => by have := h.2; omega⟩

theorem scale_count (h : Scale p r k) {m : ℕ → ℕ} {x : Zone} {a : ℝ}
    (law : Tendsto (fun n => ((m n : ℝ)/places x n)/r^n) atTop (𝓝 a)) :
    Tendsto (fun n => (quotient m x n : ℝ)/r^n) atTop (𝓝 a) := by
  have hr : 1 < r := by linarith [h.left]
  have pos : 0 < r := by linarith
  have small : Tendsto (fun n : ℕ => (1:ℝ)/r^n) atTop (𝓝 0) := by
    simpa only [one_div,inv_pow] using
      (tendsto_pow_atTop_nhds_zero_of_lt_one (inv_nonneg.mpr pos.le) (inv_lt_one_of_one_lt₀ hr))
  have top := law.add small
  rw [add_zero] at top
  apply tendsto_of_tendsto_of_tendsto_of_le_of_le law top
  · exact fun n => div_le_div_of_nonneg_right (Nat.le_ceil _) (pow_nonneg pos.le n)
  · intro n
    change _ ≤ _ / _ + _ / _
    rw [← add_div]
    exact div_le_div_of_nonneg_right (Nat.ceil_lt_add_one (by positivity)).le
      (pow_nonneg pos.le n)

def proportion (l m : ℕ → ℕ) (n : ℕ) : ℝ := (l n:ℝ)/m n

/-- Derive the calibration of the price gap from a surviving fraction,
even if the domains are neither full cylinders nor stationary. -/
theorem fractions (h : Scale p r k) {m l : ℕ → ℕ} {x : Zone} {a f : ℝ}
    (pos : ∀ n, 0 < m n) (pa : 0 < a) (pf : 0 < f)
    (law : Tendsto (fun n => ((m n : ℝ)/places x n)/r^n) atTop (𝓝 a))
    (part : Tendsto (proportion l m) atTop (𝓝 f)) :
    Tendsto (mean (diff (priceOf m x) (priceOf l x))) atTop (𝓝 (-Real.logb p f)) := by
  have low : Tendsto (fun n => ((l n:ℝ)/places x n)/r^n) atTop (𝓝 (a*f)) := by
    refine (law.mul part).congr' (Eventually.of_forall ?_)
    intro n
    have nz : (m n:ℝ) ≠ 0 := by exact_mod_cast (pos n).ne'
    have pr : 0 < r := by linarith [h.left]
    have slots : (places x n : ℝ) ≠ 0 := by exact_mod_cast (room x n).ne'
    unfold proportion
    field_simp
  have b := discrete h pa (scale_count h law)
  have c := discrete h (mul_pos pa pf) (scale_count h low)
  have result := difference (irrational h) b c
  rw [Real.logb_mul pa.ne' pf.ne'] at result
  unfold priceOf
  convert result using 2
  ring

/-- Exact diagnostic: the exponential of the hidden common loss is
the total of the actual surviving fractions, with multiplicity. -/
theorem sum_factor (h : Scale p r k)
    {f : Orders d s → ℝ} (pos : ∀ u, 0 < f u) {δ : ℝ}
    (gap : ∀ u, J p r u - (-Real.logb p (f u)) = δ) :
    (∑ u, f u) = p ^ δ ∧ ∀ u, f u = p ^ δ * D0.Bias.weight r d s u := by
  have pp : 0 < p := by linarith [h.lo]
  have pn : p ≠ 1 := by linarith [h.lo]
  have all (u) : f u = p ^ δ * D0.Bias.weight r d s u := by
    have g := gap u
    rw [J,neg_sub_neg] at g
    rw [← g,Real.rpow_sub pp, Real.rpow_logb pp pn (pos u),
      Real.rpow_logb pp pn (weight_pos h _ _ _),div_mul_cancel₀ _ (weight_pos h _ _ _).ne']
  refine ⟨?_,all⟩
  simp only [all,← Finset.mul_sum,weight_sum h,mul_one]

theorem conserved {α : Type} [Fintype α] {m : ℕ → ℕ} {l : α → ℕ → ℕ} {f : α → ℝ}
    (pos : ∀ n, 0 < m n) (once : ∀ n, m n = ∑ i, l i n)
    (part : ∀ i, Tendsto (proportion (l i) m) atTop (𝓝 (f i))) :
    (∑ i, f i) = 1 := by
  have lim := tendsto_finsetSum (f:=fun i => proportion (l i) m) (a:=f)
    Finset.univ (fun i _ => part i)
  have same (n : ℕ) : (∑ i, proportion (l i) m n) = 1 := by
    rw [show (∑ i, proportion (l i) m n) = (m n:ℝ) / m n by
      simp only [proportion,← Finset.sum_div,← Nat.cast_sum,← once n]]
    exact div_self (by exact_mod_cast (pos n).ne')
  exact tendsto_nhds_unique lim (by simp only [same]; exact tendsto_const_nhds)

end D0.Origin

#print axioms D0.Origin.frontier
#print axioms D0.Origin.general_quote
#print axioms D0.Origin.scale_count
#print axioms D0.Origin.fractions
#print axioms D0.Origin.sum_factor
#print axioms D0.Origin.conserved
