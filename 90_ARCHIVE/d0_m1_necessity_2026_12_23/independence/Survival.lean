import Exposure

/-! A public choice may be made after every previous strategy has
changed the storage positions. A single old success is enough.
The listener need not give a word or a calibrated numerical error. -/
namespace D0.Independent.Sweep
open scoped Classical BigOperators
noncomputable section

variable {I R : Type} [Fintype I] [Fintype R] [Nonempty R]

/-- An accepted sign has no false source. When its conditional
probability is positive the posterior mean must have modulus one. -/
theorem honest (f c : Tail I → ℝ) (h : ∀ i, 0 ≤ c i ∧ c i ≤ 1)
    (p : ∀ i, 0 < c i → |f i| = 1) : (𝔼 i, c i) ≤ square f := by
  refine Finset.expect_le_expect fun i _ => ?_
  by_cases w : 0 < c i
  · rw [← sq_abs,p i w,one_pow]
    exact (h i).2
  exact le_trans (le_of_not_gt w) (sq_nonneg _)

/-- Even a noisy old answer with one fixed nonzero correlation
gives a lower bound on the available squared posterior means. -/
theorem correlation (f c : Tail I → ℝ) (h : ∀ i, |c i| ≤ 1) :
    (𝔼 i, c i * f i)^2 ≤ square f := by
  let u := 𝔼 i, c i * f i
  have e (i) : 2*u*(c i*f i)-u^2 ≤ (f i)^2 := by
    have t := mul_self_le_mul_self (abs_nonneg _) (h i)
    rw [← sq,sq_abs,one_mul] at t
    have b : (c i*f i)^2 ≤ (f i)^2 := by
      rw [mul_pow]
      exact mul_le_of_le_one_left (sq_nonneg _) t
    linarith only [b,sq_nonneg (c i*f i-u)]
  have a := Finset.expect_le_expect (s := Finset.univ) (fun i _ => e i)
  rw [Finset.expect_sub_distrib,← Finset.mul_expect,Fintype.expect_const] at a
  change 2*u*u-u^2 ≤ square f at a
  change u^2 ≤ square f
  linarith

theorem unchanged (f g : Tail I → ℝ) : exposed f g 0 0 = energy f g := by
  have a (p : Tail I → ℝ) : pair p p 0 = square p := by
    refine Finset.expect_congr rfl fun x _ => ?_
    rw [add_zero]
    ring
  have eq (v : Tail I) : pivot 0 0 v = 0 := by simp [pivot,parity]
  simp only [exposed,eq,Fintype.expect_const,after,if_true,a,energy]

variable {J : Type} [Fintype J] {x : J → ℝ} {z : Volume J x}
  (b : Layout z) (p : z.Plan)

/-- Use the actual fraction of disagreement of the charged layouts. -/
theorem contraction (d : b.Draw → Bit × Tail I)
    (zero : ∀ r, d r = 0 ↔ b.free p r)
    (f g : b.Draw → Tail I → ℝ)
    (fairMean : ∀ r, (𝔼 i, f r i) + (𝔼 i, g r i) = 0)
    {E : ℝ} (initial : ∀ r, energy (f r) (g r) ≤ E) :
    (𝔼 r, exposed (f r) (g r) (d r).1 (d r).2) ≤
      (1-(1-b.available p)/4) * E := by
  letI := b.takes
  have point (r) : exposed (f r) (g r) (d r).1 (d r).2 ≤
      3/4*E + (if b.free p r then (1:ℝ) else 0)*(E/4) := by
    by_cases h : b.free p r
    · rw [(zero r).mpr h,if_pos h,one_mul]
      change exposed _ _ 0 0 ≤ _
      rw [unchanged]
      linarith only [initial r]
    have hl : ((d r).1,(d r).2) ≠ 0 := fun j => h ((zero r).mp j)
    rw [if_neg h,zero_mul,add_zero]
    linarith only [hit (f r) (g r) (fairMean r) _ _ hl,initial r]
  have s := Finset.expect_le_expect (s := Finset.univ) (fun r _ => point r)
  rw [Finset.expect_add_distrib,Fintype.expect_const,← Finset.expect_mul,b.proportion] at s
  exact s.trans_eq (by ring)

def survives (a : ℕ → ℝ) (m : Meter) :=
  ∃ (k : ℕ) (δ : ℝ), 0 < δ ∧ ∀ n : ℕ,
    ∃ E : ℕ → ℝ, E 0 ≤ 1 ∧ (∀ j < n, E (j+1) ≤ a (j+k) * E j) ∧
      δ ≤ |m.mark (n+k)| * E n

variable {a : ℕ → ℝ} (m : Meter)

theorem reliability (q : ∀ n, 0 ≤ a n) : survives a m ↔ m.response a := by
  constructor
  · rintro ⟨k,d,p,f⟩
    refine ⟨k,d,p,fun n => ?_⟩
    obtain ⟨E,h,b,v⟩ := f n
    have s (j) (u : j ≤ n) : E j ≤ ∏ i ∈ Finset.range j, a (i+k) := by
      induction j with
      | zero => simpa using h
      | succ j ih =>
        rw [Finset.prod_range_succ,mul_comm]
        exact (b j u).trans (mul_le_mul_of_nonneg_left (ih (by omega)) (q _))
    rw [abs_mul,abs_of_nonneg (Finset.prod_nonneg (fun i _ => q (i+k))),mul_comm]
    exact v.trans (mul_le_mul_of_nonneg_left (s n le_rfl) (abs_nonneg _))
  rintro ⟨k,d,p,f⟩
  refine ⟨k,d,p,fun n => ⟨fun j => ∏ i ∈ Finset.range j, a (i+k),by simp,?_,?_⟩⟩
  · intro j _
    dsimp only
    rw [Finset.prod_range_succ,mul_comm]
  have t := f n
  rw [abs_mul,abs_of_nonneg (Finset.prod_nonneg (fun i _ => q (i+k))),mul_comm] at t
  exact t

theorem criterion (q : ∀ n, 0 ≤ a n ∧ a n ≤ 1) (unit : m.scale) :
    survives a m ↔ Summable (fun n => 1-a n) ∧ m.finite := by
  rw [reliability m (fun n => (q n).1)]
  have t (i : ℕ) : |a i| ≤ 1 := by rw [abs_of_nonneg (q i).1]; exact (q i).2
  have e (i : ℕ) : 0 ≤ 1 - a i := sub_nonneg.mpr (q i).2
  constructor
  · intro h
    obtain ⟨w,d⟩ := m.alive t h
    refine ⟨Relay.necessary e (fun n => ?_) w,d⟩
    rw [abs_of_nonneg (q n).1]
    linarith
  rintro ⟨l,b⟩
  exact m.extend unit b (Relay.enough e (fun _ => by linarith) l)

end
end D0.Independent.Sweep
