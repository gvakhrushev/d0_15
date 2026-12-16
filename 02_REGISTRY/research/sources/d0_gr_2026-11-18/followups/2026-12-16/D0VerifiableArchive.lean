import D0.Foundation.VerificationCore
import Mathlib.Analysis.SpecialFunctions.Log.Basic

/-!
Two separate encoders answer a late question about agreement. The encoders
are not assumed to be injective. The second part is a finite tree induction
in natural log units. The bound B on *conditional* mean redundancy is a
hypothesis here. Its source for optimal trees is given in the research note.
-/

namespace D0VerifiableArchive

open D0.Foundation.EmpiricalTheoryFactorization
open D0.Foundation.VerifiabilityNecessity
open D0.Foundation.VerificationCore

section Challenge

variable {X L R Q Y : Type} {ask : X → Q → Y} {left : X → L} {right : X → R}
  {check : L → R → Q → Bool}

/-- Correctness is for two independently supplied inputs, including disagreements. -/
theorem both_preserve
    (valid : ∀ x y q, check (left x) (right y) q = true ↔ ask x q = ask y q)
    {x y : X} (h : left x = left y ∨ right x = right y) : ask x = ask y := by
  funext q
  apply (valid x y q).mp
  rcases h with hl | hr
  · rw [hl]
    exact (valid y y q).mpr rfl
  · rw [← hr]
    exact (valid x x q).mpr rfl

theorem need_further_access
    (valid : ∀ x y q, check (left x) (right y) q = true ↔ ask x q = ask y q)
    {x y : X} (hne : ask x ≠ ask y)
    {V : Type} (view : X → V) (same : view x = view y) :
    (¬ ∃ f : V → L, ∀ z, left z = f (view z)) ∧
    (¬ ∃ g : V → R, ∀ z, right z = g (view z)) := by
  constructor
  · rintro ⟨f, hf⟩
    exact hne (both_preserve valid (.inl (by rw [hf x, hf y, same])))
  · rintro ⟨g, hg⟩
    exact hne (both_preserve valid (.inr (by rw [hg x, hg y, same])))

/-- Application to the existing complete future carrier, with its own record. -/
theorem late_comparison_preserves_record
    {F : FutureExecution} (E : TheoryVerification F.futureEmpiricalTheory)
    (u : F.State → L) (v : F.State → R)
    (judge : L → R → List F.Action × F.Test → Bool)
    (valid : ∀ x y (q : List F.Action × F.Test),
      judge (u x) (v y) q = true ↔ F.profile x q.1 q.2 = F.profile y q.1 q.2)
    {x y : F.State} (h : u x = u y ∨ v x = v y) :
    representedRecord E x = representedRecord E y := by
  have he := both_preserve (ask := fun s (q : List F.Action × F.Test) =>
    F.profile s q.1 q.2) (left := u) (right := v) (check := judge) valid h
  apply (representedRecord_eq_iff E x y).mpr
  funext w t
  exact congrFun he (w, t)

theorem later_probe {F : FutureExecution} (E : TheoryVerification F.futureEmpiricalTheory)
    {x y : F.State}
    (now : ∀ t, F.profile x [] t = F.profile y [] t)
    (distinct : representedRecord E x ≠ representedRecord E y) :
    ∃ (a : F.Action) (w : List F.Action) (t : F.Test),
      F.profile x (a :: w) t ≠ F.profile y (a :: w) t := by
  by_contra! h
  apply distinct
  apply (representedRecord_eq_iff E x y).mpr
  funext w t
  cases w with
  | nil => exact now t
  | cons a w => exact h a w t

end Challenge

section Moment

/-- Scalar bound. No lower bound on the conditional probability is required. -/
theorem edge (y : ℝ) (hy : y ≤ 2) :
    y^2 ≤ 4 * (y - 1 + Real.exp (-y)) := by
  have h := Real.add_one_le_exp (-y/2)
  have he : Real.exp (-y) = Real.exp (-y/2) * Real.exp (-y/2) := by
    rw [← Real.exp_add]
    ring_nf
  rw [he]
  nlinarith [mul_self_le_mul_self (show 0 ≤ -y/2+1 by linarith) h]

/-- At each split a and b are conditional probabilities, u and v are
log likelihood ratios against the two letters. The exponential identity
is the local Kraft equality. The second parameter is the raw second moment. -/
inductive Tree (B : ℝ) : ℝ → ℝ → Prop where
  | leaf : Tree B 0 0
  | fork {a b u v x y s t : ℝ}
      (ha : 0 ≤ a) (hb : 0 ≤ b) (sum : a+b=1)
      (hu : u ≤ 2) (hv : v ≤ 2)
      (kraft : a*Real.exp (-u) + b*Real.exp (-v) = 1)
      (cap : a*(u+x)+b*(v+y) ≤ B)
      (left : Tree B x s) (right : Tree B y t) :
      Tree B (a*(u+x)+b*(v+y))
        (a*(s+2*u*x+u^2)+b*(t+2*v*y+v^2))

theorem split_step {a b u v x y s t B : ℝ}
    (ha : 0 ≤ a) (hb : 0 ≤ b) (sum : a+b=1)
    (hu : u ≤ 2) (hv : v ≤ 2)
    (kraft : a*Real.exp (-u) + b*Real.exp (-v) = 1)
    (cap : a*(u+x)+b*(v+y) ≤ B)
    (left : s ≤ (8+4*B)*x-x^2) (right : t ≤ (8+4*B)*y-y^2) :
    a*(s+2*u*x+u^2)+b*(t+2*v*y+v^2) ≤
      (8+4*B)*(a*(u+x)+b*(v+y))-(a*(u+x)+b*(v+y))^2 := by
  have h2 : a*u^2+b*v^2 ≤ 4*(a*u+b*v) := by
    linarith [mul_le_mul_of_nonneg_left (edge u hu) ha,
      mul_le_mul_of_nonneg_left (edge v hv) hb]
  have h0 : 0 ≤ a*u+b*v := by
    linarith [mul_nonneg ha (sq_nonneg u), mul_nonneg hb (sq_nonneg v)]
  have hj : (a*(x-u)+b*(y-v))^2 ≤ a*(x-u)^2+b*(y-v)^2 := by
    have hbval : b = 1-a := by linarith only [sum]
    rw [hbval] at hb ⊢
    nlinarith only [mul_nonneg (mul_nonneg ha hb) (sq_nonneg (x-u-(y-v)))]
  linarith only [mul_le_mul_of_nonneg_left left ha,
    mul_le_mul_of_nonneg_left right hb, hj, h2,
    mul_nonneg (sub_nonneg.mpr cap) h0, sq_nonneg (a*u+b*v)]

theorem second_moment {B x s : ℝ} (tree : Tree B x s) :
    s ≤ (8+4*B)*x-x^2 := by
  induction tree with
  | leaf => simp
  | fork ha hb hsum hu hv hk hc _ _ ihl ihr =>
    exact split_step ha hb hsum hu hv hk hc ihl ihr

/-- All winners, even at a tie, have the same size-independent bound. -/
theorem uniform_second_moment {B x s : ℝ} (tree : Tree B x s) (hB : 0 ≤ B) :
    s ≤ (8+4*B)*B := by
  have hx : x ≤ B := by
    cases tree with
    | leaf => exact hB
    | fork _ _ _ _ _ _ cap _ _ => exact cap
  exact (second_moment tree).trans ((sub_le_self _ (sq_nonneg x)).trans
    (mul_le_mul_of_nonneg_left hx (by positivity)))

end Moment
section Credit

open Real
variable {α : Type} [Fintype α] {p c i : α → ℝ} {z h k : ℝ}

/-- c and i are gross work and credits in nats. z, h and k are log
normalizers of the net weights, the half-work weights and the credits. -/
theorem normalizers
    (net : ∑ x, exp (-c x+i x-z) = 1)
    (half : ∑ x, exp (-c x/2-h) = 1)
    (credit : ∑ x, exp (-i x-k) = 1) :
    2*h ≤ z+k := by
  have amgm (u v : ℝ) : 2*exp ((u+v)/2) ≤ exp u + exp v := by
    have eq (a : ℝ) : exp a = exp (a/2) * exp (a/2) := by
      rw [← exp_add]
      ring_nf
    rw [add_div, exp_add]
    nlinarith only [eq u, eq v, sq_nonneg (exp (u/2)-exp (v/2))]
  have pt (x : α) : 2 * exp (h-(z+k)/2) * exp (-c x/2-h) ≤
      exp (-c x+i x-z) + exp (-i x-k) := by
    rw [mul_assoc, ← exp_add]
    convert amgm (-c x+i x-z) (-i x-k) using 3
    ring
  have hs := Finset.sum_le_sum (s := Finset.univ) (fun x _ => pt x)
  rw [← Finset.mul_sum, half, Finset.sum_add_distrib, net, credit] at hs
  have he : exp (h-(z+k)/2) ≤ exp 0 := by rw [Real.exp_zero]; linarith
  linarith [Real.exp_le_exp.mp he]

/-- Every *one* joint finite history law obeys the relative entropy
budget. No product, prefix agreement or integer-price assumption. -/
theorem whole_budget
    (hp : ∀ x, 0 ≤ p x) (total : ∑ x, p x = 1)
    (net : ∑ x, exp (-c x+i x-z) = 1)
    (half : ∑ x, exp (-c x/2-h) = 1)
    (credit : ∑ x, exp (-i x-k) = 1) :
    2 * ∑ x, p x * (log (p x)+c x/2+h) ≤
    (∑ x, p x * (log (p x)+c x-i x+z)) +
    (∑ x, p x * (log (p x)+i x)) + k := by
  have a := normalizers net half credit
  have b : k = ∑ x, p x * k := by rw [← Finset.sum_mul, total, one_mul]
  conv_rhs => rhs; rw [b]
  rw [Finset.mul_sum, ← Finset.sum_add_distrib, ← Finset.sum_add_distrib]
  exact Finset.sum_le_sum fun x _ => by
    linarith only [mul_le_mul_of_nonneg_left a (hp x)]

/-- On the positive support vanishing KL forces the actual normalized law. -/
theorem identify {l : α → ℝ} (pos : ∀ x, 0 < p x) (total : ∑ x, p x = 1)
    (norm : ∑ x, exp (l x) = 1) (budget : ∑ x, p x * (log (p x)-l x) ≤ 0) :
    ∀ x, p x = exp (l x) := by
  have relation (x : α) :
      p x * exp (l x-log (p x)) = exp (l x) := by
    rw [exp_sub, exp_log (pos x)]
    field_simp [(pos x).ne']
  have aux (x : α) : 0 ≤ exp (l x) - p x + p x * (log (p x)-l x) := by
    linarith only [relation x, mul_le_mul_of_nonneg_left
      (add_one_le_exp (l x-log (p x))) (pos x).le]
  have zero : ∑ x, (exp (l x) - p x + p x * (log (p x)-l x)) = 0 := by
    apply le_antisymm
    · rw [Finset.sum_add_distrib, Finset.sum_sub_distrib, norm, total]
      linarith
    · exact Finset.sum_nonneg fun x _ => aux x
  intro x
  have hx := (Finset.sum_eq_zero_iff_of_nonneg (fun a _ => aux a)).mp zero x
    (Finset.mem_univ _)
  by_contra hn
  have ne : l x-log (p x) ≠ 0 := by
    intro he
    exact hn (by rw [sub_eq_zero.mp he, exp_log (pos x)])
  linarith only [hx, relation x, mul_lt_mul_of_pos_left (add_one_lt_exp ne) (pos x)]

/-- Positive normalized net weights coincide with the observed law.
The mean gain equals entropy. Kraft feasibility then fixes every gross
weight up to a common scale. -/
theorem forced_half_law
    (pos : ∀ x, 0 < p x) (total : ∑ x, p x = 1)
    (net : ∑ x, exp (-c x+i x-z) = 1)
    (half : ∑ x, exp (-c x/2-h) = 1)
    (credit : ∑ x, exp (-i x-k) = 1)
    (born : ∀ x, p x = exp (-c x+i x-z))
    (gain : ∑ x, p x * (log (p x)+i x) = 0)
    (kraft : k ≤ 0) :
    ∀ x, p x = exp (-c x/2-h) := by
  have b := whole_budget (fun x => (pos x).le) total net half credit
  have zero : ∑ x, p x * (log (p x)+c x-i x+z) = 0 := by
    apply Finset.sum_eq_zero
    intro x _
    have hl := congrArg log (born x)
    rw [log_exp] at hl
    rw [hl]
    ring
  rw [gain, zero] at b
  refine identify pos total half ?_
  have eq (x : α) : log (p x)-(-c x/2-h) = log (p x)+c x/2+h := by ring
  simp_rw [eq]
  linarith

end Credit

section LatePort

/-- Two reports with masses a > b, each formed by merging a pair with
the same product t > 0. If gross work is the same before and after the
merge, the fine and coarse half-work laws cannot both hold, even with
two unrelated normalizers. This includes the compatible LB83 port. -/
theorem incompatible_merge {a b t j : ℝ} (ha : b < a) (hb : 0 < b)
    (ht : 0 < t) (hj : 0 < j) :
    ¬ ∃ k : ℝ, j*(a^2-2*t) = k*a^2 ∧ j*(b^2-2*t) = k*b^2 := by
  rintro ⟨k, h₁, h₂⟩
  have hp : 0 < 2*j*t*(a-b)*(a+b) := by
    have le : 0 < a := lt_trans hb ha
    have hd : 0 < a-b := sub_pos.mpr ha
    positivity
  linarith only [hp, congrArg (· * b^2) h₁, congrArg (· * a^2) h₂]

/-- At the early terminal the ratio of the two squared probabilities
fixes the gross mass of the continuation. Even an arbitrary continuation
with collision probability at most one leaves a positive Kraft gap. -/
theorem anchor_mass {p w c : ℝ} (pos : 0 < p) (gold : p+p^2=1)
    (wpos : 0 ≤ w) (cap : w ≤ p) (collision : c ≤ 1) :
    w*(1+p^2*c) ≤ 1-p^4 := by
  calc
    w*(1+p^2*c) ≤ w*(1+p^2) := by
      gcongr
      nlinarith [mul_le_mul_of_nonneg_left collision (sq_nonneg p)]
    _ ≤ p*(1+p^2) := by gcongr
    _ = 1-p^4 := by
      linear_combination (p^2 + 1) * gold

/-- KR6 on the actual rooted address law. Even without the work type
or the common offset, a noninitial departure has factor below 3/4. -/
theorem departure {p m : ℝ} (pos : 0 < p) (gold : p+p^2=1)
    (lo : 1/4 < m) (hi : m ≤ p^2) :
    1-m < 3/4 ∧ m/p < 3/4 := by
  constructor
  · linarith
  · rw [div_lt_iff₀ pos]
    have hp : p < 3/4 := by nlinarith
    nlinarith

/-- Summation over a hidden fiber cannot undo a common pathwise loss. -/
theorem fiber_bound {α : Type} [Fintype α] {a b : α → ℝ}
    (cap : ∀ x, a x ≤ (3/4 : ℝ)^8 * b x) (total : 0 < ∑ x, b x) :
    (∑ x, a x) / (∑ x, b x) < 1/8 := by
  rw [div_lt_iff₀ total]
  have h := Finset.sum_le_sum (s := Finset.univ) (fun x _ => cap x)
  rw [← Finset.mul_sum] at h
  linarith

end LatePort
end D0VerifiableArchive
