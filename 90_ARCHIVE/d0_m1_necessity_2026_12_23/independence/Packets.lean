import Sorted

/-!
The verifier uses a preannounced set of g old ranks. It can read the
turnaround polarity, with neither version supplied. No yes/no deadline for
the old letter, no locality or frequency postulate on a field. Minimax
contraction is computed from the actual permutations, before limits.
-/
namespace D0.Independent
open D0.GRFinish D0GRExecution
noncomputable section

namespace Order
variable {q : Reading} (p : Order q)

/-- A column on which the two incoming versions have different images. -/
def blind := Finset.univ.filter fun i => p.send i false false ≠ p.send i true false

theorem blind_iff (i : Fin q.size) :
    i ∈ p.blind ↔ p.send i false false ≠ p.send i true false := by
  simp [blind]

theorem variation : H q ≤ p.blind.card := by
  have same : ∀ i ∉ p.blind, i ∈ q.left.image p.first ↔ i ∈ q.right.image p.second := by
    intro i hi
    rw [blind_iff,not_not] at hi
    by_cases l : i ∈ q.left.image p.first <;> by_cases r : i ∈ q.right.image p.second <;>
      simp [send,delivered,l,r,-Finset.mem_image] at hi ⊢
  have k := kept_count_bound _ _ _ same
  rw [Finset.card_image_of_injective q.left p.first.injective,
    Finset.card_image_of_injective q.right p.second.injective] at k
  unfold H
  omega

theorem opposite (i : Fin q.size) (s : Bool) :
    p.send i s true = !p.send i s false := by
  have diff : p.write i true ≠ p.write i false := (p.write i).injective.ne (by decide)
  have eq : p.write i true = !p.write i false := by
    cases a : p.write i true <;> cases b : p.write i false <;> simp_all
  cases s <;> simp only [send,Bool.false_eq_true,if_false,if_true,delivered,eq] <;>
    split <;> simp

/-- Even a decoder given the rank must refuse on both outputs here.
Off this set the two versions give exactly the same bijection. -/
theorem erase_iff (i : Fin q.size) :
    i ∈ p.blind ↔ ∃ s t, p.send i s false = p.send i t true := by
  rw [p.blind_iff]
  constructor
  · intro h
    refine ⟨false,true,?_⟩
    rw [opposite]
    revert h
    cases p.send i false false <;> cases p.send i true false <;> decide
  · rintro ⟨s,t,e⟩ h
    rw [opposite] at e
    cases s <;> cases t <;> simp [h] at e

def spin (m : Bool) : ℝ := if m then -1 else 1
def signal (i : Fin q.size) (m : Bool) :=
  (spin (p.send i false m) + spin (p.send i true m))/2

theorem two (i : Fin q.size) (m : Bool) :
    p.signal i m = p.signal i false * spin m := by
  cases m
  · simp [spin]
  · unfold signal
    rw [opposite,opposite]
    cases p.send i false false <;> cases p.send i true false <;> norm_num [spin]

theorem single (i : Fin q.size) :
    |p.signal i false| = if i ∈ p.blind then 0 else 1 := by
  simp only [signal,blind_iff]
  cases p.send i false false <;> cases p.send i true false <;> norm_num [spin]

variable (z : Finset (Fin q.size))

def loss := ((z ∩ p.blind).card : ℝ) / z.card
def gain := (∑ i ∈ z, p.signal i false) / (z.card : ℝ)

theorem mean (m : Bool) :
    (∑ i ∈ z, p.signal i m)/(z.card : ℝ) = p.gain z * spin m := by
  simp_rw [two p _ m]
  rw [gain,← Finset.sum_mul,div_mul_eq_mul_div]

theorem nonneg : 0 ≤ p.loss z := by unfold loss; positivity

theorem available (pos : 0 < z.card) :
    (∑ i ∈ z, |p.signal i false|)/(z.card : ℝ) = 1-p.loss z := by
  have e : ∑ i ∈ z, |p.signal i false| = ((z \ p.blind).card : ℝ) := by
    have t (i) : |p.signal i false| = if i ∉ p.blind then 1 else 0 := by
      rw [single,ite_not]
    simp only [t,← Finset.sum_filter,← Finset.sdiff_eq_filter,
      Finset.sum_const,nsmul_eq_mul,mul_one]
  have h : ((z \ p.blind).card : ℝ)+(z ∩ p.blind).card = z.card := by
    exact_mod_cast Finset.card_sdiff_add_card_inter z p.blind
  have nz : (z.card : ℝ) ≠ 0 := by exact_mod_cast pos.ne'
  rw [e,loss,← sub_eq_iff_eq_add.mpr (show (z.card : ℝ) =
    ((z \ p.blind).card : ℝ)+(z ∩ p.blind).card from h.symm),sub_div,div_self nz]

theorem contract (pos : 0 < z.card) :
    |p.gain z| ≤ 1-p.loss z := by
  rw [gain,abs_div,abs_of_pos (by exact_mod_cast pos : 0 < (z.card : ℝ)),
    ← p.available z pos]
  exact div_le_div_of_nonneg_right (Finset.abs_sum_le_sum_abs _ _) (by positivity)

end Order
end
end D0.Independent
