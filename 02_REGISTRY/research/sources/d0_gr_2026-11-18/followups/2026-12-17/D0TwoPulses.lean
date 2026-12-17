import Mathlib.Analysis.Matrix.Order
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.Ring

namespace D0TwoPulses
open Matrix

section
variable {ι : Type*} [Fintype ι] [DecidableEq ι]

def angle (U : Matrix ι ι ℝ) (c : ℝ) : Prop :=
  ∀ X : Matrix ι ι ℝ, c * trace (Xᴴ * X) ≤ trace (Xᴴ * (U * X))

omit [DecidableEq ι] in
theorem flip (X Y : Matrix ι ι ℝ) : trace (Xᴴ*Y) = trace (Yᴴ*X) := by
  have h := trace_conjTranspose (Xᴴ * Y)
  rw [conjTranspose_mul, conjTranspose_conjTranspose, star_trivial] at h
  exact h.symm

omit [DecidableEq ι] in
theorem shift (X U : Matrix ι ι ℝ) :
    trace (Xᴴ*(Uᴴ*X)) = trace (Xᴴ*(U*X)) := by
  rw [flip, conjTranspose_mul, conjTranspose_conjTranspose, Matrix.mul_assoc]

theorem layer (U D : Matrix ι ι ℝ) (c : ℝ)
    (h : U + Uᴴ = (2*c) • (1 : Matrix ι ι ℝ) + Dᴴ*D) :
    angle U c := by
  intro X
  have k := congrArg (fun T => trace (Xᴴ * (T * X))) h
  change trace (Xᴴ*((U+Uᴴ)*X)) =
    trace (Xᴴ*(((2*c) • (1 : Matrix ι ι ℝ) + Dᴴ*D)*X)) at k
  rw [Matrix.add_mul, Matrix.mul_add, trace_add, shift, Matrix.add_mul,
    Matrix.smul_mul, Matrix.one_mul, Matrix.mul_add, trace_add,
    Matrix.mul_smul, trace_smul, smul_eq_mul, Matrix.mul_assoc Dᴴ D X,
    ← Matrix.mul_assoc Xᴴ Dᴴ, ← conjTranspose_mul] at k
  linarith [(posSemidef_conjTranspose_mul_self (D*X)).trace_nonneg]

theorem two_layers (A B : Matrix ι ι ℝ) (a : ℝ) (ha : 0 ≤ a)
    (u : Aᴴ*A = 1) (v : B*Bᴴ = 1) (ga : angle A a) (gb : angle B a) :
    angle (B*A) (2*a^2-1) := by
  intro X
  have k := (posSemidef_conjTranspose_mul_self (A*X + Bᴴ*X - (2*a) • X)).trace_nonneg
  rw [conjTranspose_sub, conjTranspose_add, conjTranspose_smul, star_trivial] at k
  simp only [Matrix.sub_mul, Matrix.mul_sub, Matrix.add_mul, Matrix.mul_add, trace_sub,
    trace_add, Matrix.smul_mul, Matrix.mul_smul, trace_smul, smul_eq_mul] at k
  rw [flip (A*X) (Bᴴ*X), flip (A*X) X, flip (Bᴴ*X) X, shift X B,
    conjTranspose_mul A X, conjTranspose_mul Bᴴ X, conjTranspose_conjTranspose,
    Matrix.mul_assoc Xᴴ Aᴴ, ← Matrix.mul_assoc Aᴴ, u, Matrix.one_mul,
    Matrix.mul_assoc Xᴴ B (Bᴴ*X), ← Matrix.mul_assoc B Bᴴ, v, Matrix.one_mul,
    Matrix.mul_assoc Xᴴ B (A*X), ← Matrix.mul_assoc B A X] at k
  linarith [mul_le_mul_of_nonneg_left (ga X) ha, mul_le_mul_of_nonneg_left (gb X) ha]

theorem golden_margin (p a : ℝ) (hp : p+p*p = 1) (h : a*a=p) :
    2*a^2-1 = p^3 := by
  linear_combination 2*h + (1-p)*hp

omit [DecidableEq ι] in
theorem no_perpendicular (P U X : Matrix ι ι ℝ) (c : ℝ) (hc : 0 < c)
    (g : angle U c) (ps : Pᴴ = P) (px : P*X = X) (zero : P*(U*X) = 0) :
    X = 0 := by
  have j : trace (Xᴴ*(U*X)) = 0 := by
    have f := congrArg Matrix.conjTranspose px
    rw [conjTranspose_mul, ps] at f
    rw [← f, Matrix.mul_assoc, zero, Matrix.mul_zero, trace_zero]
  have l := g X
  rw [j] at l
  apply trace_conjTranspose_mul_self_eq_zero_iff.mp
  exact le_antisymm (nonpos_of_mul_nonpos_right l hc)
    (posSemidef_conjTranspose_mul_self X).trace_nonneg

theorem commute (P U : Matrix ι ι ℝ) (c : ℝ) (hc : 0 < c)
    (g : angle U c) (ps : Pᴴ = P) (pp : P*P = P)
    (v : U*Uᴴ = 1) (trial : (1-P)*(Uᴴ*P*U)*P = 0) : P*U = U*P := by
  let R := Uᴴ*P*U
  have k : P*(R*P) = R*P := by
    change (1-P)*R*P = 0 at trial
    rw [Matrix.mul_assoc, Matrix.sub_mul, Matrix.one_mul] at trial
    exact (sub_eq_zero.mp trial).symm
  have z : P-R*P = 0 := by
    refine no_perpendicular P U _ c hc g ps ?_ ?_
    · rw [Matrix.mul_sub, pp, k]
    · dsimp [R]
      rw [Matrix.mul_sub, Matrix.mul_sub, ← Matrix.mul_assoc U,
        ← Matrix.mul_assoc U, ← Matrix.mul_assoc U, v, Matrix.one_mul,
        ← Matrix.mul_assoc P, ← Matrix.mul_assoc P, ← Matrix.mul_assoc P P, pp, sub_self]
  have rp := (sub_eq_zero.mp z).symm
  have pr := congrArg Matrix.conjTranspose rp
  have rs : Rᴴ = R := by
    dsimp [R]
    rw [conjTranspose_mul, conjTranspose_mul, ps, conjTranspose_conjTranspose,
      Matrix.mul_assoc]
  rw [conjTranspose_mul, ps, rs] at pr
  have rr : R*R = R := by
    dsimp [R]
    rw [← Matrix.mul_assoc, ← Matrix.mul_assoc, Matrix.mul_assoc (Uᴴ*P) U Uᴴ,
      v, Matrix.mul_one, Matrix.mul_assoc Uᴴ P P, pp]
  have t : trace R = trace P := by
    dsimp [R]
    rw [trace_mul_cycle, v, Matrix.one_mul]
  have eq : R = P := by
    apply sub_eq_zero.mp
    apply trace_conjTranspose_mul_self_eq_zero_iff.mp
    rw [conjTranspose_sub, rs, ps, Matrix.sub_mul, Matrix.mul_sub, Matrix.mul_sub,
      rr, rp, pr, pp, sub_self, sub_zero, trace_sub, t, sub_self]
  have h := congrArg (fun T => U*T) eq
  change U*(Uᴴ*P*U) = U*P at h
  rw [← Matrix.mul_assoc, ← Matrix.mul_assoc, v, Matrix.one_mul] at h
  exact h

end

section
variable {ι κ : Type*} [Fintype ι] [Fintype κ] [DecidableEq ι]

omit [Fintype κ] [DecidableEq ι] in
theorem neighbor (P U : Matrix ι ι ℝ) (Y Z : Matrix ι κ ℝ)
    (a b : ℝ) (hb : b ≠ 0) (comm : P*U = U*P)
    (move : U*Y = a • Y + b • Z) (zero : P*Y = 0) : P*Z = 0 := by
  have k : P*(U*Y) = 0 := by
    rw [← Matrix.mul_assoc, comm, Matrix.mul_assoc, zero, Matrix.mul_zero]
  rw [move, Matrix.mul_add, Matrix.mul_smul, Matrix.mul_smul, zero, smul_zero,
    zero_add] at k
  exact (smul_eq_zero.mp k).resolve_left hb

omit [Fintype κ] [DecidableEq ι] in
theorem tag_anchor (P : Matrix ι ι ℝ) (X Y Z : Matrix ι κ ℝ)
    (a b : ℝ) (hb : b ≠ 0) (live : P*X = X)
    (mark : Z = a • X + b • Y) (ok : P*Z = a • X) : P*Y = 0 := by
  rw [mark, Matrix.mul_add, Matrix.mul_smul, Matrix.mul_smul, live] at ok
  exact (smul_eq_zero.mp (add_eq_left.mp ok)).resolve_left hb

omit [Fintype κ] in
theorem powers_kill (P U : Matrix ι ι ℝ) (Y : Matrix ι κ ℝ)
    (h : P*U = U*P) (zero : P*Y = 0) (n : ℕ) :
    P*(U^n * Y) = 0 := by
  induction n with
  | zero => simpa
  | succ n ih =>
    rw [pow_succ', Matrix.mul_assoc, ← Matrix.mul_assoc P U, h,
      Matrix.mul_assoc, ih, Matrix.mul_zero]

theorem span_selects (P E : Matrix ι ι ℝ) (Y : ℕ → Matrix ι κ ℝ) (n : ℕ)
    (pe : P*E = E) (cover : (∑ i ∈ Finset.range n, Y i*(Y i)ᴴ) = 1-E)
    (kills : ∀ i < n, P*Y i = 0) : P = E := by
  have k : P*(1-E) = 0 := by
    rw [← cover, Matrix.mul_sum]
    exact Finset.sum_eq_zero (fun i hi => by
      rw [← Matrix.mul_assoc, kills i (Finset.mem_range.mp hi), Matrix.zero_mul])
  rw [Matrix.mul_sub, Matrix.mul_one, pe] at k
  exact sub_eq_zero.mp k

theorem two_pulses_select (P E : Matrix ι ι ℝ) (V : ℕ → Matrix ι ι ℝ)
    (Y : ℕ → Matrix ι κ ℝ) (a p : ℝ) (n : ℕ) (ha : 0 < a) (hp : p ≠ 0)
    (ps : Pᴴ = P) (pp : P*P = P) (pe : P*E = E) (anchor : P*Y 0 = 0)
    (cover : (∑ i ∈ Finset.range n, Y i*(Y i)ᴴ) = 1-E)
    (g : ∀ i, i+1 < n → angle (V i) a)
    (unit : ∀ i, i+1 < n → V i * (V i)ᴴ = 1)
    (step : ∀ i, i+1 < n → V i * Y i = a • Y i + p • Y (i+1))
    (trial : ∀ i, i+1 < n → (1-P)*((V i)ᴴ * P * V i)*P = 0) : P = E := by
  refine span_selects P E Y n pe cover ?_
  intro i
  induction i with
  | zero => exact fun _ => anchor
  | succ i ih =>
    intro hi
    have comm := commute P (V i) a ha (g i hi) ps pp
      (unit i hi) (trial i hi)
    exact neighbor P (V i) (Y i) (Y (i+1)) a p hp comm (step i hi)
      (ih (Nat.lt_of_succ_lt hi))

end

section
variable {ι : Type*} [Fintype ι] [DecidableEq ι]

def sign (P : Matrix ι ι ℝ) : Matrix ι ι ℝ := P + P - 1

theorem involution (P : Matrix ι ι ℝ) (h : P*P = P) :
    sign P * sign P = 1 := by
  unfold sign
  simp only [Matrix.sub_mul, Matrix.mul_sub, Matrix.add_mul, Matrix.mul_add,
    Matrix.one_mul, Matrix.mul_one, h]
  abel

theorem loop_word (P R : Matrix ι ι ℝ) (hp : P*P = P) (hr : R*R = R) :
    let T := sign P * sign R
    T*T-1 = T * ((4:ℝ) • (P*R-R*P)) := by
  dsimp only
  have x : sign P * sign R * (sign R * sign P) = 1 := by
    rw [← Matrix.mul_assoc, Matrix.mul_assoc (sign P) (sign R) (sign R),
      involution _ hr, Matrix.mul_one, involution _ hp]
  have y : sign P * sign R - sign R * sign P = (4:ℝ) • (P*R-R*P) := by
    unfold sign
    rw [show (4:ℝ) = 1+1+1+1 by norm_num, add_smul, add_smul, add_smul, one_smul]
    simp only [Matrix.sub_mul, Matrix.mul_sub, Matrix.add_mul, Matrix.mul_add,
      Matrix.one_mul, Matrix.mul_one]
    abel
  rw [← y, Matrix.mul_sub, x]

theorem symmetry_norm (P R : Matrix ι ι ℝ) (hp : P*P = P)
    (ps : Pᴴ = P) (rs : Rᴴ = R) :
    let Z := (1-P)*R*P
    let C := P*R-R*P
    trace (Cᴴ*C) = 2 * trace (Zᴴ*Z) := by
  let Z := (1-P)*R*P
  have hs : Zᴴ = P*R*(1-P) := by
    unfold Z
    rw [conjTranspose_mul, conjTranspose_mul, conjTranspose_sub, conjTranspose_one,
      ps, rs, Matrix.mul_assoc]
  have zz : Z*Z = 0 := by
    unfold Z
    have y : P*(1-P) = 0 := by rw [Matrix.mul_sub, Matrix.mul_one, hp, sub_self]
    rw [← Matrix.mul_assoc, ← Matrix.mul_assoc, Matrix.mul_assoc _ P (1-P), y,
      Matrix.mul_zero, Matrix.zero_mul, Matrix.zero_mul]
  have eq : P*R-R*P = Zᴴ-Z := by
    rw [hs]
    unfold Z
    rw [Matrix.mul_sub, Matrix.mul_one, Matrix.sub_mul, Matrix.one_mul,
      Matrix.sub_mul]
    abel
  dsimp only
  rw [eq, conjTranspose_sub, conjTranspose_conjTranspose, Matrix.sub_mul,
    Matrix.mul_sub, Matrix.mul_sub, zz, ← conjTranspose_mul, zz, conjTranspose_zero,
    sub_zero, zero_sub, sub_neg_eq_add, trace_add, trace_mul_comm Z Zᴴ, two_mul]

end

theorem cutoff_sum (m t b e : ℝ) (ht : 0 ≤ t) (hb : 0 ≤ b) (he : 0 ≤ e)
    (h : t ≤ b+e) (hm : 0 ≤ m) : m*t^2 ≤ 2*m*b^2+2*m*e^2 := by
  have h1 : t^2 ≤ 2*b^2+2*e^2 := by
    nlinarith [sq_nonneg (b-e), mul_nonneg (show 0 ≤ b+e-t by linarith)
      (show 0 ≤ b+e+t by linarith)]
  linarith [mul_le_mul_of_nonneg_left h1 hm]

theorem pulses_invoice (r d n m u price j : ℝ) :
    m*n*price + m*(r+u*d/2)*j =
      m*(n*price+(r+u*d/2)*j) := by ring

theorem clock_invoice (j q : ℝ) :
    8192*16*(q+j) + 8192*(1+3*16/2)*j = 8192*(41*j+16*q) := by ring

section
variable {ι κ : Type*} [Fintype ι] [DecidableEq ι]

omit [DecidableEq ι] in
theorem local_factor (Y X : Matrix ι κ ℝ) (a b : ℝ)
    (ha : a ≠ 0) (hb : b ≠ 0) (B : Matrix ι ι ℝ) (h : B*B = B)
    (y : Y = B*X) (err : b • (X+(a-1) • Y) = 0) : X = 0 := by
  have j := (smul_eq_zero.mp err).resolve_left hb
  have k := congrArg (fun T => B*T) j
  change B*(X+(a-1) • Y) = B*0 at k
  have r : B*Y = Y := by rw [y, ← Matrix.mul_assoc, h]
  rw [Matrix.mul_add, Matrix.mul_smul, r, ← y, Matrix.mul_zero, sub_smul,
      one_smul, add_sub_cancel] at k
  have d := (smul_eq_zero.mp k).resolve_left ha
  rwa [d, smul_zero, add_zero] at j

theorem spot (Y R : Matrix ι ι ℝ) (X : Matrix ι κ ℝ)
    (a b : ℝ) (ha : a ≠ 0) (hb : b ≠ 0) (h : Y*Y = Y) :
    b • ((1+(a-1) • Y)*(R*(Y*X))) = 0 ↔ R*(Y*X) = 0 := by
  constructor
  · intro e
    rw [Matrix.add_mul, Matrix.one_mul, Matrix.smul_mul] at e
    exact local_factor _ _ a b ha hb Y h rfl e
  · intro e
    rw [e, Matrix.mul_zero, smul_zero]

theorem monitor_word (P R : Matrix ι ι ℝ)
    (hp : P*P = P) (hr : R*R = R)
    (word : sign P * sign R * (sign P * sign R) = 1) :
    (1-P)*R*P = 0 := by
  have k := loop_word P R hp hr
  dsimp only at k
  rw [word, sub_self] at k
  have z := congrArg (fun X => (sign P*sign R)*X) k
  change sign P*sign R*0 =
    sign P*sign R*(sign P*sign R*((4:ℝ) • (P*R-R*P))) at z
  rw [Matrix.mul_zero, ← Matrix.mul_assoc, word, Matrix.one_mul] at z
  have c := sub_eq_zero.mp ((smul_eq_zero.mp z.symm).resolve_left (by norm_num))
  rw [Matrix.mul_assoc, ← c, ← Matrix.mul_assoc, Matrix.sub_mul, Matrix.one_mul,
    hp, sub_self, Matrix.zero_mul]

omit [Fintype ι] [DecidableEq ι] in
theorem split_overlap (X T : Matrix ι κ ℝ) (p a : ℝ)
    (ha : a ≠ 0) (hp : p ≠ 0) (g : p+p^2 = 1)
    (e : (a*p) • (T-X) = 0) : p • X + p^2 • T = X := by
  rw [sub_eq_zero.mp ((smul_eq_zero.mp e).resolve_left (mul_ne_zero ha hp)),
    ← add_smul, g, one_smul]

end

end D0TwoPulses
