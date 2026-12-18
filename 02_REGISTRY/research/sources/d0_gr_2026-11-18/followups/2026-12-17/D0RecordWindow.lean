import Mathlib.Analysis.Matrix.Order
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.NoncommRing
import Mathlib.Tactic.Ring

namespace D0RecordWindow
open Matrix

section
variable {ι κ τ : Type*} [Fintype ι] [DecidableEq ι] [Fintype κ] [Fintype τ]

theorem same_blank (P A : Matrix ι ι ℝ)
    (hp : P*P = P) (ha : A*A = A) (ps : Pᴴ = P) (asymm : Aᴴ = A)
    (blank : ∀ X, P*X = 0 ↔ A*X = 0) : P = A := by
  have h : P*(1-A) = 0 := (blank _).mpr (by rw [Matrix.mul_sub, Matrix.mul_one, ha, sub_self])
  have k : A*(1-P) = 0 := (blank _).mp (by rw [Matrix.mul_sub, Matrix.mul_one, hp, sub_self])
  rw [Matrix.mul_sub, Matrix.mul_one] at h k
  have c := congrArg Matrix.conjTranspose (sub_eq_zero.mp k)
  rw [conjTranspose_mul, asymm, ps] at c
  exact (sub_eq_zero.mp h).trans c.symm

omit [Fintype κ] [Fintype τ] in
theorem issue_selects (P A : Matrix ι ι ℝ) (E : τ → Matrix κ ι ℝ)
    (hp : P*P = P) (ha : A*A = A) (ps : Pᴴ = P) (hs : Aᴴ = A)
    (medium : ∀ X, P*X = 0 ↔ ∀ i, E i*X = 0)
    (issue : ∀ X, A*X = 0 ↔ ∀ i, E i*X = 0) : P = A :=
  same_blank P A hp ha ps hs fun X => (medium X).trans (issue X).symm

omit [DecidableEq ι] in
theorem finite_inclusion (P R : Matrix ι ι ℝ)
    (hp : P*P = P) (hr : R*R = R) (ps : Pᴴ = P) (rs : Rᴴ = R)
    (inc : P*R = P) (ht : trace R = trace P) : R = P := by
  have k := congrArg Matrix.conjTranspose inc
  rw [conjTranspose_mul, rs, ps] at k
  apply sub_eq_zero.mp
  apply trace_conjTranspose_mul_self_eq_zero_iff.mp
  rw [conjTranspose_sub, rs, ps, Matrix.sub_mul, Matrix.mul_sub, Matrix.mul_sub,
      hr, hp, inc, k, sub_self, sub_zero, trace_sub, ht, sub_self]

theorem complete_future (P U : Matrix ι ι ℝ)
    (hp : P*P = P) (ps : Pᴴ = P)
    (u : Uᴴ*U = 1) (v : U*Uᴴ = 1)
    (advance : ∀ X, P*X = 0 → P*(U*X) = 0) :
    (1-P)*U*P = 0 := by
  have h := advance (1-P) (by rw [Matrix.mul_sub, Matrix.mul_one, hp, sub_self])
  rw [← Matrix.mul_assoc, Matrix.mul_sub, Matrix.mul_one] at h
  have h1 := sub_eq_zero.mp h
  have k : U*P*Uᴴ = P := by
    refine finite_inclusion P _ hp ?_ ps ?_ ?_ ?_
    · rw [← Matrix.mul_assoc, ← Matrix.mul_assoc, Matrix.mul_assoc (U*P) Uᴴ U,
          u, Matrix.mul_one, Matrix.mul_assoc U P P, hp]
    · rw [conjTranspose_mul, conjTranspose_mul, conjTranspose_conjTranspose,
          ps, Matrix.mul_assoc]
    · rw [← Matrix.mul_assoc, ← Matrix.mul_assoc, ← h1,
          Matrix.mul_assoc, v, Matrix.mul_one]
    · rw [trace_mul_cycle, u, Matrix.one_mul]
  have j := congrArg (fun x => x*U) k
  change U*P*Uᴴ*U = P*U at j
  rw [Matrix.mul_assoc, u, Matrix.mul_one] at j
  rw [Matrix.sub_mul, Matrix.one_mul, Matrix.sub_mul, ← h1, j, sub_self]

omit [DecidableEq ι] in
theorem no_hidden_branch (A B : Matrix κ ι ℝ) (X : Matrix ι ι ℝ)
    (h : (Aᴴ*A+Bᴴ*B)*X = 0) : A*X = 0 := by
  have hz : (A*X)ᴴ*(A*X)+(B*X)ᴴ*(B*X) = 0 := by
    rw [conjTranspose_mul, conjTranspose_mul, Matrix.mul_assoc, Matrix.mul_assoc,
        ← Matrix.mul_add, ← Matrix.mul_assoc Aᴴ A, ← Matrix.mul_assoc Bᴴ B,
        ← Matrix.add_mul, h, Matrix.mul_zero]
  have ht := congrArg Matrix.trace hz
  rw [trace_add, trace_zero] at ht
  apply trace_conjTranspose_mul_self_eq_zero_iff.mp
  have ha := (posSemidef_conjTranspose_mul_self (A*X)).trace_nonneg
  have hb := (posSemidef_conjTranspose_mul_self (B*X)).trace_nonneg
  linarith

theorem joint_record (H C : Matrix ι ι ℝ) (A B D E : Matrix κ ι ℝ)
    (hp : H*H = H) (ps : Hᴴ = H) (cs : Cᴴ = C)
    (yes : Aᴴ*A+Bᴴ*B = H) (no : Dᴴ*D+Eᴴ*E = 1-H)
    (later : Aᴴ*A+Dᴴ*D = C) : H*C = C*H := by
  have h := no_hidden_branch A B (1-H) (by rw [yes, Matrix.mul_sub, Matrix.mul_one, hp, sub_self])
  have d := no_hidden_branch D E H (by rw [no, Matrix.sub_mul, Matrix.one_mul, hp, sub_self])
  rw [Matrix.mul_sub, Matrix.mul_one] at h
  have k : C*H = Aᴴ*A := by
    rw [← later, Matrix.add_mul, Matrix.mul_assoc, Matrix.mul_assoc, ← sub_eq_zero.mp h,
        d, Matrix.mul_zero, add_zero]
  have l := congrArg Matrix.conjTranspose k
  rw [conjTranspose_mul, ps, cs, conjTranspose_mul, conjTranspose_conjTranspose] at l
  exact l.trans k.symm

omit [DecidableEq ι] in
theorem joint_compression (H C : Matrix ι ι ℝ)
    (hp : H*H = H) (hc : C*C = C) (comm : H*C = C*H) :
    H*C*H*(H*C*H) = H*C*H := by
  have k : H*C*H = C*H := by rw [comm, Matrix.mul_assoc, hp]
  rw [k, Matrix.mul_assoc, ← Matrix.mul_assoc H, comm, Matrix.mul_assoc C H,
      hp, ← Matrix.mul_assoc, hc]

theorem no_two_issues (H C : Matrix ι ι ℝ) (A B D E : Matrix κ ι ℝ)
    (hp : H*H = H) (hc : C*C = C) (ps : Hᴴ = H) (cs : Cᴴ = C)
    (signal : H*C*H*(H*C*H) ≠ H*C*H)
    (yes : Aᴴ*A+Bᴴ*B = H) (no : Dᴴ*D+Eᴴ*E = 1-H)
    (later : Aᴴ*A+Dᴴ*D = C) : False :=
  signal (joint_compression H C hp hc (joint_record H C A B D E hp ps cs yes no later))

end


section
variable {R : Type*} [Ring R]

theorem no_joint_hidden (H C B : R) (b : B*B=B)
    (bh : B*H=H*B) (bc : B*C=C*B) :
    (B+(1-B)*H)*(1-(B+(1-B)*C))*(B+(1-B)*H) =
    (1-B)*(H*(1-C)*H) := by
  have hp : B*((1-B)*H)=0 := by rw [← mul_assoc, mul_sub, mul_one, b, sub_self, zero_mul]
  have r : (B+(1-B)*H)*(1-B)=(1-B)*H := by
    have ha : H*(1-B)=(1-B)*H := by rw [mul_sub, mul_one, sub_mul, one_mul, bh]
    rw [add_mul, mul_sub B, mul_one, b, sub_self, zero_add, mul_assoc, ha, sub_mul,
        one_mul, hp, sub_zero]
  have c : 1-(B+(1-B)*C)=(1-B)*(1-C) := by noncomm_ring
  have t : (1-C)*(1-B)=(1-B)*(1-C) := by
    rw [sub_mul, one_mul, mul_sub C, mul_one, mul_sub (1-B), mul_one, sub_mul,
        one_mul, bc]
  have z : (1-B)*H*B=0 := by rw [mul_assoc, ← bh, ← mul_assoc, sub_mul, one_mul,
      b, sub_self, zero_mul]
  have u : (1-B)*H*(1-C)*B=0 := by
    rw [mul_assoc, sub_mul 1 C B, one_mul, ← bc, mul_sub, z, ← mul_assoc, z,
        zero_mul, sub_self]
  rw [c, ← mul_assoc, r, mul_add, u, zero_add, mul_assoc, ← mul_assoc (1-C),
      t, ← mul_assoc, ← mul_assoc, mul_sub ((1-B)*H) 1 B, mul_one, z, sub_zero]
  simp only [mul_assoc]

theorem nested_loss (X Y : R) (h : Y*X=Y) (k : X*Y=Y) (x : X*X=X) (y : Y*Y=Y) :
    X*(1-Y)*X=X-Y ∧ (X-Y)*(X-Y)=X-Y := by
  constructor
  · rw [mul_sub, mul_one, k, sub_mul, x, h]
  · rw [sub_mul, mul_sub, mul_sub, x, k, h, y, sub_self, sub_zero]

end

theorem deadline (g l : ℕ) (hg : 0 < g)
    (covered : ∀ t < g, t < l) (single : ¬ g < l) : l = g := by
  have := covered (g-1) (by omega)
  omega

theorem only_one (old new : Prop)
    (cover : old ∨ new) (joint : old → new → False) : old ↔ ¬new := by
  exact ⟨joint, fun h => cover.resolve_right h⟩

theorem monotone_change (x : ℕ → ℝ) (n : ℕ) (h : x 0 = 0) (k : x n = 1)
    (bit : ∀ i, x i = 0 ∨ x i = 1) (m : ∀ i < n, x i ≤ x (i+1)) :
    ∑ i ∈ Finset.range n, (x (i+1)-x i)^2 = 1 := by
  calc
    _ = ∑ i ∈ Finset.range n, (x (i+1)-x i) := by
      refine Finset.sum_congr rfl fun i hi => ?_
      have le := m i (Finset.mem_range.mp hi)
      rcases bit i with a|a <;> rcases bit (i+1) with b|b <;> rw [a,b] <;>
        nlinarith
    _ = _ := by rw [Finset.sum_range_sub, h, k, sub_zero]

theorem edge_mass (x y v w j : ℝ) (h : x = 0 ∨ x = 1) (k : y = 0 ∨ y = 1) :
    (1-x)*y*v + x*(1-y)*(v+w*j) = (y-x)^2*(v+w*j/2)-(y-x)*w*j/2 := by
  rcases h with h|h <;> rcases k with k|k <;> rw [h,k] <;> ring

theorem clock_mass (x : ℕ → ℝ) (n : ℕ) (v b r j : ℝ)
    (bit : ∀ i, x i = 0 ∨ x i = 1) (close : x n = x 0) :
    r*j + (∑ i ∈ Finset.range n, ((1-x i)*x (i+1)*v +
      x i*(1-x (i+1))*(v+(b-r)*j))) =
    r*j + (∑ i ∈ Finset.range n, (x (i+1)-x i)^2)*(v+(b-r)*j/2) := by
  congr 1
  calc
    _ = ∑ i ∈ Finset.range n, ((x (i+1)-x i)^2*(v+(b-r)*j/2)-
        (x (i+1)-x i)*(b-r)*j/2) :=
      Finset.sum_congr rfl fun i _ => edge_mass _ _ _ _ _ (bit i) (bit (i+1))
    _ = _ := by
      rw [Finset.sum_sub_distrib, ← Finset.sum_mul, ← Finset.sum_div,
          ← Finset.sum_mul, ← Finset.sum_mul, Finset.sum_range_sub, close]
      ring

theorem two_contacts (b r j v : ℝ) :
    r*j + 2*(v+(b-r)*j/2) = b*j+2*v := by ring

theorem strict_issue (q : ℝ) (h : 0 < q) (k : q < 1) :
    (1-q)^2 ≠ 1-q := by
  have hp := mul_pos h (sub_pos.mpr k)
  intro u
  nlinarith

theorem two_errors (a b x : ℝ)
    (h : x ≤ a^2+b^2+2*a*b) : x ≤ 4*max (a^2) (b^2) := by
  have ka := le_max_left (a^2) (b^2)
  have kb := le_max_right (a^2) (b^2)
  nlinarith [sq_nonneg (a-b)]

end D0RecordWindow
