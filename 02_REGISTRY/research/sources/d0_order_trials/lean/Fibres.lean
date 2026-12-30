import PortsRead

/-!
Auxiliary counting weights from the three root equations. No law of
observations enters. The outcomes are complete sequences of named edges.
-/
noncomputable section
namespace D0.Bias
open D0.Stationary D0.ScenePrice D0.Far Zone

scoped instance finite (d : ℕ) (s : Zone) : Fintype (Orders d s) :=
  Fintype.ofEquiv _ (number d s).symm

def arriving : (d : ℕ) → (s : Zone) → Orders d s → Zone
  | 0, s, _ => s
  | d+1, a, Sum.inl i => arriving d b i.2
  | d+1, a, Sum.inr i => arriving d c i.2
  | d+1, b, Sum.inl i => arriving d a i.2
  | d+1, b, Sum.inr i => arriving d c i.2
  | d+1, c, Sum.inl i => arriving d a i.2
  | d+1, c, Sum.inr i => arriving d b i.2

def weight (r : ℝ) (d : ℕ) (s : Zone) (u : Orders d s) :=
  amp r (arriving d s u) / (r^d * amp r s)

theorem branches {α β τ : Type} [Fintype α] [Fintype β] [Fintype τ]
    {m n : ℕ} (e : τ ≃ ((Fin m × α) ⊕ (Fin n × β)))
    (f : τ → ℝ) (x : α → ℝ) (y : β → ℝ)
    (l : ∀ i u, f (e.symm (.inl (i,u))) = x u)
    (g : ∀ i u, f (e.symm (.inr (i,u))) = y u) :
    (∑ t, f t) = m*(∑ u, x u) + n*(∑ u, y u) := by
  rw [← Equiv.sum_comp e.symm f,Fintype.sum_sum_type,Fintype.sum_prod_type,
    Fintype.sum_prod_type]
  simp only [l,g,Finset.sum_const,Finset.card_univ,Fintype.card_fin,nsmul_eq_mul]

variable {p r k : ℝ} (h : Scale p r k)
include h

theorem root_sums :
    11*amp r b + 13*amp r c = r*amp r a ∧
    9*amp r a + 13*amp r c = r*amp r b ∧
    9*amp r a + 11*amp r b = r*amp r c := by
  norm_num [amp,size,entries,D0.Fourteen.counts]
  refine ⟨?_,?_,?_⟩ <;> field_simp <;> congr 1 <;> linarith [h.root]

theorem path_sum (d : ℕ) (s : Zone) :
    (∑ u, amp r (arriving d s u)) = r^d*amp r s := by
  induction d generalizing s with
  | zero =>
    simp only [arriving, Finset.sum_const, Finset.card_univ,nsmul_eq_mul,pow_zero,one_mul]
    rw [Fintype.card_congr (number 0 s),Fintype.card_fin]
    cases s <;> norm_num [entries,D0.Fourteen.counts]
  | succ d ih =>
    let g := fun t u => amp r (arriving d t u)
    rw [pow_succ,mul_assoc]
    cases s with
    | a =>
      rw [branches (m:=11) (n:=13) (τ:=Orders (d+1) a) (Equiv.refl (Orders (d+1) a))
        (fun u => amp r (arriving (d+1) a u)) (g b) (g c)
        (by intros; rfl) (by intros; rfl)]
      simp only [g,ih,← (root_sums h).1]
      ring
    | b =>
      rw [branches (m:=9) (n:=13) (τ:=Orders (d+1) b) (Equiv.refl (Orders (d+1) b))
        (fun u => amp r (arriving (d+1) b u)) (g a) (g c)
        (by intros; rfl) (by intros; rfl)]
      simp only [g,ih,← (root_sums h).2.1]
      ring
    | c =>
      rw [branches (m:=9) (n:=11) (τ:=Orders (d+1) c) (Equiv.refl (Orders (d+1) c))
        (fun u => amp r (arriving (d+1) c u)) (g a) (g b)
        (by intros; rfl) (by intros; rfl)]
      simp only [g,ih,← (root_sums h).2.2]
      ring

theorem weight_sum (d : ℕ) (s : Zone) : (∑ u, weight r d s u) = 1 := by
  unfold weight
  rw [← Finset.sum_div, path_sum h]
  exact div_self (mul_pos (pow_pos (by linarith [h.left]) _) (amp_pos h s)).ne'

theorem weight_pos (d : ℕ) (s : Zone) (u : Orders d s) : 0 < weight r d s u :=
  div_pos (amp_pos h _) (mul_pos (pow_pos (by linarith [h.left]) _) (amp_pos h s))

theorem amp_close (s x : Zone) : amp r s ≤ 2*amp r x := by
  have left : 0 < r+size s := by cases s <;> unfold size <;> linarith [h.left]
  have step : r+size x ≤ 2*(r+size s) := by
    cases x <;> cases s <;> unfold size <;> linarith [h.left]
  apply le_of_mul_le_mul_right _ left
  rw [common_constant h s x]
  linarith [mul_le_mul_of_nonneg_left step (amp_pos h x).le]

theorem points (d : ℕ) (s : Zone) (u : Orders d s) :
    -Real.logb p (weight r d s u) = k*d + potential p r s (arriving d s u) := by
  have pos : 0 < p := by linarith [h.lo]
  have big : 0 < r := by linarith [h.left]
  have e : Real.logb p r = k := by rw [← h.rate,Real.logb_rpow pos (by linarith [h.lo])]
  rw [weight, Real.logb_div (amp_pos h _).ne' (mul_pos (pow_pos big _) (amp_pos h s)).ne',
    Real.logb_mul (pow_pos big _).ne' (amp_pos h s).ne', Real.logb_pow,e,← normalized h]
  ring

#print axioms root_sums
#print axioms path_sum
#print axioms weight_sum
#print axioms weight_pos
#print axioms amp_close
#print axioms points
end D0.Bias
