import Walsh

/-! Exact one-release loss for an arbitrary menu of public reversible
changes of coordinates preceding a hidden fair choice of two settings. -/
namespace D0.Independent.Sweep
open scoped Classical BigOperators
noncomputable section

variable {I R : Type} [Fintype I] [Fintype R] [Nonempty R] (d : R → Tail I)

def loss (a : Tail I) :=
  𝔼 r, if parity a (d r) = 0 then (0:ℝ) else 1

theorem domain (a : Tail I) : 0 ≤ loss d a ∧ loss d a ≤ 1 := by
  constructor
  · exact Finset.le_expect Finset.univ_nonempty fun _ _ => by split <;> norm_num
  exact Finset.expect_le Finset.univ_nonempty fun _ _ => by split <;> norm_num

def output (f : Tail I → ℝ) := 𝔼 r, square (average f (d r))

theorem spectral (f : Tail I → ℝ) :
    output d f = ∑ a, (1-loss d a) * (coef f a)^2 := by
  simp_rw [output,← parseval]
  rw [Finset.expect_sum_comm]
  refine Finset.sum_congr rfl fun a _ => ?_
  have g (r : R) : (coef (average f (d r)) a)^2 =
      (1-(if parity a (d r) = 0 then (0:ℝ) else 1)) * (coef f a)^2 := by
    rw [averaged]
    split <;> simp
  simp_rw [g,← Finset.expect_mul,Finset.expect_sub_distrib,Fintype.expect_const,loss]

theorem phase (a : Tail I) (h : a ≠ 0) : (𝔼 x, wave a x) = 0 ∧ square (wave a) = 1 ∧
    output d (wave a) = 1-loss d a := by
  have q (x) : (wave a x)^2 = 1 := by
    rw [sq,← wave_add,double]
    simp [wave,pol,parity]
  have t (r : R) (x : Tail I) : (average (wave a) (d r) x)^2 =
      1-(if parity a (d r) = 0 then (0:ℝ) else 1) := by
    unfold average
    rw [wave_add]
    have p : wave a (d r) = if parity a (d r) = 0 then 1 else -1 := rfl
    rw [p]
    split <;> nlinarith only [q x]
  refine ⟨?_,?_,?_⟩
  · have p := wave_avg a
    rw [if_neg h] at p
    rw [← p]
    exact Finset.expect_congr rfl fun i _ => symmetric a i
  · simp_rw [square,q,Fintype.expect_const]
  simp_rw [output,square,t,Fintype.expect_const,Finset.expect_sub_distrib,Fintype.expect_const,loss]

theorem controls (a : Tail I) (w : ∀ b, b ≠ 0 → loss d a ≤ loss d b)
    (f : Tail I → ℝ) (z : (𝔼 x, f x) = 0) :
    output d f ≤ (1-loss d a) * square f := by
  rw [spectral,← parseval,Finset.mul_sum]
  refine Finset.sum_le_sum fun b _ => ?_
  by_cases q : b = 0
  · have k : coef f 0 = 0 := by simpa [coef,wave,pol,parity] using z
    rw [q,k]
    simp
  exact mul_le_mul_of_nonneg_right (sub_le_sub_left (w _ q) _) (sq_nonneg _)

theorem sharp [Nonempty I] :
    ∃ a, a ≠ 0 ∧ (∀ b, b ≠ 0 → loss d a ≤ loss d b) ∧
      (∀ f, (𝔼 x, f x) = 0 → output d f ≤ (1-loss d a) * square f) ∧
      output d (wave a) = 1-loss d a := by
  have g : (1 : Tail I) ≠ 0 := one_ne_zero
  obtain ⟨a,m,w⟩ := Finset.exists_min_image (Finset.univ.erase 0) (loss d)
    ⟨1,by simp [g]⟩
  have l : a ≠ 0 := (Finset.mem_erase.mp m).1
  have h (b) (n : b ≠ 0) : loss d a ≤ loss d b := w b (by simp [n])
  exact ⟨a,l,h,controls d a h,(phase d a l).2.2⟩

end
end D0.Independent.Sweep
