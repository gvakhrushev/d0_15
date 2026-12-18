import Mathlib.Analysis.Matrix.Order
import Mathlib.Analysis.Matrix.PosDef
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.LinearCombination
import Mathlib.Tactic.Positivity
import Mathlib.Tactic.Ring

/-! A false receipt in a repeated comparison. The held record has
two directions per old name. No pairwise commutation of the hidden
measurements, even on the same Spin space, is required. -/
namespace D0FalseReceipt

open Matrix
open scoped ComplexOrder

section
variable {n : Type*} [Fintype n]

noncomputable def tr (U : Matrix n n ℂ) : ℝ := (trace U).re
noncomputable def hs (U : Matrix n n ℂ) : ℝ := tr (Uᴴ * U)
def sharp (U : Matrix n n ℂ) : Prop := Uᴴ = U ∧ U * U = U

theorem hs_nonneg (U : Matrix n n ℂ) : 0 ≤ hs U :=
  (posSemidef_conjTranspose_mul_self U).trace_nonneg.1

theorem hs_flip (U : Matrix n n ℂ) : hs Uᴴ = hs U := by
  unfold hs tr
  rw [conjTranspose_conjTranspose, trace_mul_comm]

theorem hs_zero (U : Matrix n n ℂ) (z : hs U = 0) : U = 0 := by
  have a := (posSemidef_conjTranspose_mul_self U).trace_nonneg
  exact trace_conjTranspose_mul_self_eq_zero_iff.mp (Complex.ext z a.2.symm)

theorem split (U P : Matrix n n ℂ) (hp : sharp P) :
    hs (P * U) + hs (U-P * U) = hs U := by
  unfold hs tr
  rw [conjTranspose_sub, conjTranspose_mul, hp.1, Matrix.sub_mul,
    Matrix.mul_sub, Matrix.mul_sub, Matrix.mul_assoc, ← Matrix.mul_assoc P P, hp.2,
    Matrix.mul_assoc Uᴴ P U, sub_self, sub_zero, trace_sub, Complex.sub_re]
  ring

theorem left_step (U P : Matrix n n ℂ) (hp : sharp P) :
    hs (P * U) ≤ hs U := by
  linarith only [split U P hp, hs_nonneg (U-P*U)]

theorem right_step (U P : Matrix n n ℂ) (hp : sharp P) :
    hs (U * P) ≤ hs U := by
  rw [← hs_flip (U*P), conjTranspose_mul, hp.1, ← hs_flip U]
  exact left_step Uᴴ P hp

theorem diagonal_trace (P : Matrix n n ℂ) (hp : sharp P) : hs P = tr P := by
  rw [hs, hp.1, hp.2]

theorem pair_bound (U V : Matrix n n ℂ) :
    2*tr (Uᴴ*V) ≤ hs U + hs V := by
  have h := hs_nonneg (U-V)
  have eq : tr (Vᴴ*U) = tr (Uᴴ*V) := by
    unfold tr
    rw [show Vᴴ*U = (Uᴴ*V)ᴴ by rw [conjTranspose_mul, conjTranspose_conjTranspose]]
    rw [trace_conjTranspose, Complex.star_def, Complex.conj_re]
  unfold hs tr at h ⊢
  unfold tr at eq
  rw [conjTranspose_sub, Matrix.sub_mul, Matrix.mul_sub, Matrix.mul_sub,
    trace_sub, trace_sub, trace_sub, Complex.sub_re, Complex.sub_re, Complex.sub_re] at h
  linarith only [h, eq]

variable [DecidableEq n]

theorem left_word (U : Matrix n n ℂ) (xs : List (Matrix n n ℂ))
    (h : ∀ P ∈ xs, sharp P) : hs (xs.prod * U) ≤ hs U := by
  induction xs with
  | nil => simp
  | cons P tail ih =>
      rw [List.prod_cons, Matrix.mul_assoc]
      exact (left_step _ P (h P (List.mem_cons_self ..))).trans
        (ih (fun Q hq => h Q (List.mem_cons_of_mem _ hq)))

theorem right_word (U : Matrix n n ℂ) (xs : List (Matrix n n ℂ))
    (h : ∀ P ∈ xs, sharp P) : hs (U * xs.prod) ≤ hs U := by
  induction xs generalizing U with
  | nil => simp
  | cons P tail ih =>
      rw [List.prod_cons, ← Matrix.mul_assoc]
      exact (ih (U*P) (fun Q hq => h Q (List.mem_cons_of_mem _ hq))).trans
        (right_step _ P (h P (List.mem_cons_self ..)))

/-- The real trace of a product of arbitrary orthogonal projections is
at most the trace of each factor. No sign of the complex trace is assumed. -/
theorem one_factor (A B : List (Matrix n n ℂ)) (P : Matrix n n ℂ)
    (ha : ∀ U ∈ A, sharp U) (hb : ∀ U ∈ B, sharp U) (hp : sharp P) :
    tr (A.prod * P * B.prod) ≤ tr P := by
  have h := pair_bound (A.prod * P)ᴴ (P * B.prod)
  rw [hs_flip, conjTranspose_conjTranspose, ← Matrix.mul_assoc,
    Matrix.mul_assoc A.prod P P, hp.2] at h
  linarith only [h, left_word P A ha, right_word P B hb, diagonal_trace P hp]

theorem loss (xs : List (Matrix n n ℂ)) (P : Matrix n n ℂ)
    (h : ∀ U ∈ xs, sharp U) (member : P ∈ xs) :
    hs (1-P) ≤ tr (1 : Matrix n n ℂ) - tr xs.prod := by
  have hp := h P member
  obtain ⟨A, B, rfl⟩ := List.append_of_mem member
  have ha : ∀ U ∈ A, sharp U := fun U hu => h U (List.mem_append_left _ hu)
  have hb : ∀ U ∈ B, sharp U := fun U hu =>
    h U (List.mem_append_right _ (List.mem_cons_of_mem _ hu))
  rw [List.prod_append, List.prod_cons, ← mul_assoc]
  have e : hs (1-P) = tr (1 : Matrix n n ℂ) - tr P := by
    rw [hs, conjTranspose_sub, conjTranspose_one, hp.1, Matrix.sub_mul, Matrix.one_mul,
      Matrix.mul_sub, Matrix.mul_one, hp.2, sub_self, sub_zero]
    unfold tr
    rw [trace_sub, Complex.sub_re]
  rw [e]
  exact sub_le_sub_left (one_factor A B P ha hb hp) _

end

section
variable {n : Type*} [Fintype n] [DecidableEq n]

noncomputable def deficit (xs : List (Matrix n n ℂ)) (Q : Matrix n n ℂ) : ℝ :=
  2 * (tr (1 : Matrix n n ℂ) - tr xs.prod) - hs (1-Q)

/-- Dropping the trials on which the second b requests f removes only
one deficiency, while the two interfering alternatives give twice that bound. -/
theorem deficit_ge (xs : List (Matrix n n ℂ)) (Q P : Matrix n n ℂ)
    (cert : ∀ U ∈ xs, sharp U) (hq : Q ∈ xs) (hp : P ∈ xs) :
    hs (1-P) ≤ deficit xs Q := by
  unfold deficit
  linarith only [loss xs P cert hp, loss xs Q cert hq]

theorem exact_selection (xs : List (Matrix n n ℂ)) (Q : Matrix n n ℂ)
    (cert : ∀ U ∈ xs, sharp U) (hq : Q ∈ xs) :
    deficit xs Q = 0 ↔ ∀ P ∈ xs, P = 1 := by
  constructor
  · intro h P hp
    have zero : hs (1-P) = 0 := le_antisymm
      ((deficit_ge xs Q P cert hq hp).trans_eq h) (hs_nonneg _)
    exact (sub_eq_zero.mp (hs_zero (1-P) zero)).symm
  · intro all
    have hprod := List.prod_eq_one all
    rw [deficit, hprod, all _ hq, sub_self, sub_self]
    simp [hs, tr]

/-- Trace update on the right block. Both outcomes are retained. -/
theorem pinch_trace (Q X : Matrix n n ℂ) (hq : sharp Q) :
    tr (Q*X*Q+(1-Q)*X*(1-Q)) = tr X := by
  have h : (1-Q)*(1-Q) = 1-Q := by
    rw [Matrix.sub_mul, Matrix.one_mul, Matrix.mul_sub, Matrix.mul_one, hq.2,
        sub_self, sub_zero]
  unfold tr
  rw [trace_add, trace_mul_comm _ Q, trace_mul_comm _ (1-Q), ← Matrix.mul_assoc,
    hq.2, ← Matrix.mul_assoc (1-Q), h, ← trace_add, ← Matrix.add_mul,
    add_sub_cancel, Matrix.one_mul]

theorem pinch_identity (Q : Matrix n n ℂ) (hq : sharp Q) :
    Q * Q + (1-Q)*(1-Q) = 1 := by
  rw [hq.2, Matrix.sub_mul, Matrix.one_mul, Matrix.mul_sub,
    Matrix.mul_one, hq.2, sub_self, sub_zero, add_sub_cancel]

theorem overlap_word (xs : List (Matrix n n ℂ)) (X : Matrix n n ℂ) :
    xs.foldr (fun Q A => Q*A) X = xs.prod * X := by
  induction xs with
  | nil => simp
  | cons Q tail ih => rw [List.foldr_cons, ih, List.prod_cons, Matrix.mul_assoc]

/-- A single forced answer, with all before and after readings summed
only at the level of amplitudes of zero-probability histories. -/
theorem select_place {ι κ m : Type*} [Fintype ι] [Fintype κ]
    (A : ι → Matrix n n ℂ) (B : κ → Matrix n n ℂ)
    (W : Matrix m n ℂ) (U : Matrix n n ℂ) (V : Matrix n m ℂ)
    (prior : ∑ i, A i = 1) (after : ∑ k, B k = 1)
    (wrong : ∀ i k, W * (B k * U * A i) * V = 0) :
    W * U * V = 0 := by
  have z : ∑ k, ∑ i, W * (B k * U * A i) * V = 0 := by simp [wrong]
  simp_rw [← Matrix.sum_mul, ← Matrix.mul_sum, prior, Matrix.mul_one] at z
  rw [← Matrix.sum_mul, after, Matrix.one_mul] at z
  exact z

theorem remove_direction {m : Type*} [Fintype m] (W : Matrix n m ℂ)
    (V Y : Matrix m n ℂ) (D : Matrix n n ℂ) (a b : ℂ)
    (ha : a ≠ 0) (hb : b ≠ 0) (left : W * Y = a • (1 : Matrix n n ℂ))
    (right : Yᴴ * V = b • (1 : Matrix n n ℂ))
    (gap : W * (Y * D * Yᴴ) * V = 0) : D = 0 := by
  rw [← Matrix.mul_assoc, ← Matrix.mul_assoc, left, Matrix.smul_mul,
      Matrix.one_mul, Matrix.mul_assoc, right, Matrix.mul_smul, Matrix.mul_one] at gap
  exact (smul_eq_zero.mp ((smul_eq_zero.mp gap).resolve_left hb)).resolve_left ha

end

/-- The real part of the off-diagonal block is represented by the
trace of the product of rejected components. This formula is for
the joint event. There is no division by the second refusal rate. -/
theorem opposite_reads (c d r a t : ℝ) :
    d^2*(c^2*r) + c^2*(d^2*(r-a)) - 2*c*d*(c*d*t) =
      (c*d)^2 * (2*(r-t)-a) ∧
    c^2*(d^2*r) + d^2*(c^2*(r-a)) - 2*d*c*(d*c*t) =
      (c*d)^2 * (2*(r-t)-a) := by
  constructor <;> ring

theorem golden_probability (p u : ℝ) (gold : p+p^2 = 1) :
    p^2*(p^3*u)+p*(p^2+p^4)*(p^3*u) = (p^4+p^8)*u := by
  linear_combination p^4*u*gold

theorem f_averaging (p x y u : ℝ) (actual : x = p*u) (second : y = p^2*u) :
    p*(p*x+p^2*y) = p*(p^2+p^4)*u := by
  rw [actual, second]
  ring

section
variable {n m : Type*} [Fintype n] [DecidableEq n]

/-- A nonzero rank cannot have zero cost in the comparison. A full
normalised receipt on the old input forces every hidden cut to vanish. -/
theorem word_selects (xs : List (Matrix n n ℂ)) (Q : Matrix n n ℂ)
    (cert : ∀ U ∈ xs, sharp U) (hq : Q ∈ xs)
    (weight r prob : ℝ) (positive : 0 < weight) (full : 0 < r)
    (actual : r*prob = weight * deficit xs Q) :
    prob = 0 ↔ ∀ P ∈ xs, P = 1 := by
  rw [← exact_selection xs Q cert hq]
  constructor
  · intro h
    rw [h, mul_zero, eq_comm] at actual
    exact (mul_eq_zero.mp actual).resolve_left positive.ne'
  · intro h
    rw [h, mul_zero] at actual
    exact (mul_eq_zero.mp actual).resolve_left full.ne'

theorem finite_gap (xs : List (Matrix n n ℂ)) (Q P : Matrix n n ℂ)
    (cert : ∀ U ∈ xs, sharp U) (hq : Q ∈ xs) (hp : P ∈ xs)
    (extra : 1 ≤ hs (1-P)) (weight r prob : ℝ) (pos : 0 < weight)
    (full : 0 < r) (actual : r*prob = weight * deficit xs Q) :
    weight/r ≤ prob := by
  rw [div_le_iff₀ full, mul_comm prob, actual]
  exact le_mul_of_one_le_right pos.le (extra.trans (deficit_ge xs Q P cert hq hp))

/-- On every site the old aperture is recovered, including the position
where the old part is zero. C denotes the isometry of the free axis. -/
theorem all_sites {ι : Type*} (xs : List (Matrix n n ℂ)) (Q : Matrix n n ℂ)
    (cert : ∀ U ∈ xs, sharp U) (hq : Q ∈ xs)
    (D : ι → Matrix n n ℂ) (C : ι → Matrix m n ℂ)
    (P E : ι → Matrix m m ℂ) (listed : ∀ i, 1-D i ∈ xs)
    (shape : ∀ i, P i = E i + C i * D i * (C i)ᴴ)
    (weight r prob : ℝ) (positive : 0 < weight) (full : 0 < r)
    (actual : r*prob = weight * deficit xs Q) (clean : prob = 0) :
    P = E := by
  have every := (word_selects xs Q cert hq weight r prob positive full actual).mp clean
  funext i
  have one := every _ (listed i)
  have d : D i = 0 := sub_eq_self.mp one
  rw [shape, d, Matrix.mul_zero, Matrix.zero_mul, add_zero]

end

/-- Branch assignment from the success rate and the zero error of
the sign on the already recorded b. p is the weight of the live branch.
A pure wrong-bit state has overlap squared at most 1-p with the old input. -/
theorem real_b (p wrong extra : ℝ) (size : 1-p < p)
    (returned : (1-2*wrong)^2 = 1) (orientation : wrong = 1 → p ≤ 1-p)
    (norm : wrong = 0 → p+extra ≤ p) (pos : 0 ≤ extra) :
    wrong = 0 ∧ extra = 0 := by
  have w : wrong = 0 ∨ wrong = 1 := by
    have h : wrong*(wrong-1) = 0 := by linear_combination returned/4
    rcases mul_eq_zero.mp h with z | z
    · exact Or.inl z
    · exact Or.inr (sub_eq_zero.mp z)
  have z : wrong = 0 := w.resolve_right (fun e => size.not_ge (orientation e))
  exact ⟨z, le_antisymm (by linarith only [norm z]) pos⟩

theorem selected_sum (A B : ℝ) (ha : 0 ≤ A) (hb : 0 ≤ B) :
    A+B = 0 ↔ A = 0 ∧ B = 0 := by
  constructor
  · intro h
    constructor <;> linarith
  · rintro ⟨rfl, rfl⟩
    exact add_zero _

/-- The two diagonal blocks and the lower off-diagonal block of a
Hermitian matrix on Y and Z. All three matrices may mix the old names. -/
structure Blocks (n : Type*) where
  yy : Matrix n n ℂ
  zz : Matrix n n ℂ
  zy : Matrix n n ℂ

section
variable {n : Type*} [Fintype n] [DecidableEq n]

noncomputable def both (Q : Matrix n n ℂ) (s : Blocks n) : Blocks n :=
  ⟨s.yy, Q*s.zz*Q + (1-Q)*s.zz*(1-Q), Q*s.zy⟩

noncomputable def negative (Q : Matrix n n ℂ) (s : Blocks n) : Blocks n :=
  ⟨s.yy, Q*s.zz*Q, Q*s.zy⟩

noncomputable def cascade (A : List (Matrix n n ℂ)) (s : Blocks n) : Blocks n :=
  A.foldr both s

noncomputable def initial (n : Type*) [DecidableEq n] (c d : ℝ) : Blocks n :=
  ⟨((c^2 : ℝ) : ℂ) • (1 : Matrix n n ℂ), ((d^2 : ℝ) : ℂ) • (1 : Matrix n n ℂ),
    ((c*d : ℝ) : ℂ) • (1 : Matrix n n ℂ)⟩

noncomputable def opposite (c d : ℝ) (s : Blocks n) : ℝ :=
  d^2*tr s.yy + c^2*tr s.zz - 2*c*d*tr s.zy

theorem cascade_law (xs : List (Matrix n n ℂ)) (s : Blocks n)
    (h : ∀ U ∈ xs, sharp U) :
    (cascade xs s).yy = s.yy ∧
    tr (cascade xs s).zz = tr s.zz ∧
    (cascade xs s).zy = xs.prod * s.zy := by
  induction xs with
  | nil => simp [cascade]
  | cons Q tail ih =>
      obtain ⟨h1, h2, h3⟩ := ih (fun U hu => h U (List.mem_cons_of_mem _ hu))
      have cq : cascade (Q::tail) s = both Q (cascade tail s) := rfl
      rw [cq]
      refine ⟨h1, ?_, ?_⟩
      · exact (pinch_trace Q _ (h Q (List.mem_cons_self ..))).trans h2
      · simp only [both, h3, List.prod_cons, Matrix.mul_assoc]

theorem first_zz (xs : List (Matrix n n ℂ)) (c d : ℝ)
    (h : ∀ U ∈ xs, sharp U) :
    (cascade xs (initial n c d)).zz = ((d^2 : ℝ) : ℂ) • (1 : Matrix n n ℂ) := by
  induction xs with
  | nil => rfl
  | cons Q tail ih =>
      have cq : cascade (Q::tail) (initial n c d) =
          both Q (cascade tail (initial n c d)) := rfl
      rw [cq]
      simp only [both, ih (fun U hu => h U (List.mem_cons_of_mem _ hu)), Matrix.mul_smul,
        Matrix.mul_one, Matrix.smul_mul, ← smul_add, pinch_identity _ (h Q (List.mem_cons_self ..))]

omit [DecidableEq n] in
theorem scaled_trace (c : ℝ) (X : Matrix n n ℂ) :
    tr ((c : ℂ) • X) = c*tr X := by
  simp [tr, trace_smul]

theorem trajectory (A B : List (Matrix n n ℂ)) (Q : Matrix n n ℂ) (c d : ℝ)
    (ha : ∀ U ∈ A, sharp U) (hb : ∀ U ∈ B, sharp U) (hq : sharp Q) :
    opposite c d (cascade A (negative Q (cascade B (initial n c d)))) =
      (c*d)^2 * deficit (A ++ Q::B) Q := by
  obtain ⟨byy, _, bzy⟩ := cascade_law B (initial n c d) hb
  obtain ⟨ayy, azz, azy⟩ := cascade_law A (negative Q (cascade B (initial n c d))) ha
  have missing : hs (1-Q) = tr (1 : Matrix n n ℂ) - tr Q := by
    rw [hs, conjTranspose_sub, conjTranspose_one, hq.1, Matrix.sub_mul, Matrix.one_mul,
      Matrix.mul_sub, Matrix.mul_one, hq.2, sub_self, sub_zero]
    unfold tr
    rw [trace_sub, Complex.sub_re]
  rw [opposite, ayy, azz, azy]
  simp only [negative, byy, bzy, first_zz B c d hb]
  simp only [initial, Matrix.mul_smul,
     Matrix.mul_one, Matrix.smul_mul, hq.2, scaled_trace, deficit, missing, List.prod_append,
     List.prod_cons]
  ring

noncomputable def attempt (A B : List (Matrix n n ℂ)) (Q : Matrix n n ℂ) (c d : ℝ) : ℝ :=
  opposite c d (cascade A (negative Q (cascade B (initial n c d))))

/-- Full error including the natural weights of the first f read, on the
unnormalised sum over old names. t uses (p,a), continuation (a,-p). -/
noncomputable def wrong (A B : List (Matrix n n ℂ)) (Q : Matrix n n ℂ) (p a : ℝ) : ℝ :=
  p^2 * attempt A B Q p a +
    p * (p * (p * attempt A B Q a (-p)) + p^2 * (p^2 * attempt A B Q a (-p)))

theorem comparison (A B : List (Matrix n n ℂ)) (Q : Matrix n n ℂ) (p a : ℝ)
    (ha : ∀ U ∈ A, sharp U) (hb : ∀ U ∈ B, sharp U) (hq : sharp Q)
    (gold : p+p^2=1) (rot : a^2=p) :
    wrong A B Q p a = (p^4+p^8) * deficit (A ++ Q::B) Q := by
  have pos : (p*a)^2 = p^3 := by rw [mul_pow, rot]; ring
  have neg : (a*(-p))^2 = p^3 := by rw [mul_pow, rot]; ring
  unfold wrong attempt
  rw [trajectory A B Q _ _ ha hb hq, trajectory A B Q _ _ ha hb hq, pos, neg,
    ← golden_probability p _ gold]
  ring

theorem no_extra (A B : List (Matrix n n ℂ)) (Q : Matrix n n ℂ) (p a : ℝ)
    (ha : ∀ U ∈ A, sharp U) (hb : ∀ U ∈ B, sharp U) (hq : sharp Q)
    (gold : p+p^2=1) (rot : a^2=p) (hp : 0 < p) :
    wrong A B Q p a = 0 ↔ ∀ U ∈ (A ++ Q::B), U = 1 := by
  have cert : ∀ U ∈ A ++ Q::B, sharp U := by
    intro U hu
    rcases List.mem_append.mp hu with h | h
    · exact ha _ h
    rcases List.mem_cons.mp h with h | h
    · exact h.symm ▸ hq
    exact hb _ h
  have member : Q ∈ A ++ Q::B := List.mem_append_right _ (List.mem_cons_self ..)
  rw [comparison A B Q p a ha hb hq gold rot, mul_eq_zero, or_iff_right
      (show p^4+p^8 ≠ 0 by positivity), exact_selection _ Q cert member]

end

section
variable {m n ι : Type*} [Fintype m] [Fintype ι] [DecidableEq m]

omit [DecidableEq m] [Fintype ι] in
/-- For each first answer the whole range of physically possible
columns must be distinguished. In particular, any two linear sums
of the separate columns are orthogonal. -/
theorem orthogonal_sums (A : ι → Matrix m m ℂ) (V W : Matrix m n ℂ)
    (disjoint : ∀ i j, (A i * V)ᴴ * (A j * W) = 0)
    (I J : Finset ι) :
    ((∑ i ∈ I, A i) * V)ᴴ * ((∑ j ∈ J, A j) * W) = 0 := by
  rw [Matrix.sum_mul, Matrix.sum_mul, conjTranspose_sum, Matrix.sum_mul]
  apply Finset.sum_eq_zero
  intro i _
  rw [Matrix.mul_sum]
  exact Finset.sum_eq_zero (fun j _ => disjoint i j)

/-- An arbitrary decoder, not assumed to read a prescribed sign, removes
the hidden part of the second b first. -/
theorem public_effect (A : ι → Matrix m m ℂ) (V W : Matrix m n ℂ)
    (Q : Matrix m m ℂ) (hq : sharp Q)
    (total : ∑ i, A i = Q)
    (disjoint : ∀ i j, (A i * V)ᴴ * (A j * W) = 0)
    (orth : Vᴴ * W = 0) :
    Vᴴ * (1-Q) * W = 0 := by
  have z := orthogonal_sums A V W disjoint Finset.univ Finset.univ
  rw [total, conjTranspose_mul, hq.1, Matrix.mul_assoc Vᴴ, ← Matrix.mul_assoc Q, hq.2] at z
  rw [Matrix.mul_sub, Matrix.mul_one, Matrix.sub_mul, orth, Matrix.mul_assoc, z, sub_zero]

theorem private_effect (A : ι → Matrix m m ℂ) (V W : Matrix m n ℂ)
    (total : ∑ i, A i = 1)
    (disjoint : ∀ i j, (A i * V)ᴴ * (A j * W) = 0)
    (J : Finset ι) :
    Vᴴ * (∑ i ∈ J, A i) * W = 0 := by
  have z := orthogonal_sums A V W disjoint Finset.univ J
  rw [total, Matrix.one_mul, ← Matrix.mul_assoc] at z
  exact z

/-- The designated detector only has to be allowed to try to
distinguish the old bit on genuine second refusals. All axes and
angles may depend on the location. -/
theorem from_distinction [Fintype n] [DecidableEq n] {σ : Type*}
    (A : ι → Matrix m m ℂ) (V W : Matrix m n ℂ)
    (D : σ → Matrix n n ℂ) (Y : σ → Matrix m n ℂ)
    (a b : σ → ℂ) (ha : ∀ s, a s ≠ 0) (hb : ∀ s, b s ≠ 0)
    (left : ∀ s, Vᴴ * Y s = a s • (1 : Matrix n n ℂ))
    (right : ∀ s, (Y s)ᴴ * W = b s • (1 : Matrix n n ℂ))
    (pivot : σ) (Q : Matrix m m ℂ) (hq : sharp Q)
    (total : ∑ i, A i = Q)
    (marked : 1-Q = Y pivot * D pivot * (Y pivot)ᴴ)
    (read : Q = 1 → ∀ s, ∃ J : Finset ι, ∑ i ∈ J, A i = Y s * D s * (Y s)ᴴ)
    (orth : Vᴴ * W = 0)
    (disjoint : ∀ i j, (A i * V)ᴴ * (A j * W) = 0) :
    ∀ s, D s = 0 := by
  have fst := public_effect A V W Q hq total disjoint orth
  rw [marked] at fst
  have d := remove_direction Vᴴ W _ _ _ _ (ha pivot) (hb pivot) (left pivot) (right pivot) fst
  rw [d, Matrix.mul_zero, Matrix.zero_mul, sub_eq_zero] at marked
  intro s
  obtain ⟨J, eq⟩ := read marked.symm s
  have seq := private_effect A V W (total.trans marked.symm) disjoint J
  rw [eq] at seq
  exact remove_direction Vᴴ W _ _ _ _ (ha s) (hb s) (left s) (right s) seq

end

section
variable {n m : Type*} [Fintype n] [DecidableEq n]

/-- The yy block on the common kernel for a true first answer.
The same statement with c and d interchanged holds on the other input. -/
theorem common_block (A B : List (Matrix n n ℂ)) (Q : Matrix n n ℂ)
    (c d : ℝ) (R : Matrix n m ℂ)
    (ha : ∀ U ∈ A, sharp U) (hb : ∀ U ∈ B, sharp U)
    (ker : (A ++ Q::B).prod * R = 0) :
    let s := cascade A (negative Q (cascade B (initial n c d)))
    s.yy * R = ((c^2 : ℝ) : ℂ) • R ∧ s.zy * R = 0 := by
  obtain ⟨byy, _, bzy⟩ := cascade_law B (initial n c d) hb
  obtain ⟨ayy, _, azy⟩ := cascade_law A (negative Q (cascade B (initial n c d))) ha
  rw [List.prod_append, List.prod_cons, Matrix.mul_assoc, Matrix.mul_assoc] at ker
  simp only [ayy, azy]
  simp only [negative, byy, bzy]
  simp only [initial, Matrix.smul_mul, Matrix.mul_smul, Matrix.one_mul, Matrix.mul_one,
    Matrix.mul_assoc, ker, smul_zero, and_self]

/-- Both ensembles contain the same positive part. An arbitrary pair
of positive detection effects must spend its full trace on that part. -/
theorem measurement_floor (E D C X Y : Matrix n n ℂ)
    (sum : E + D = 1) (ok1 : 0 ≤ tr (E*X)) (ok2 : 0 ≤ tr (D*Y)) :
    tr C ≤ tr (E * (C+X)) + tr (D * (C+Y)) := by
  have z : tr (E*C) + tr (D*C) = tr C := by
    unfold tr
    rw [← Complex.add_re, ← trace_add, ← Matrix.add_mul, sum, Matrix.one_mul]
  have add_tr (U V : Matrix n n ℂ) : tr (U + V) = tr U + tr V := by
    unfold tr
    rw [trace_add, Complex.add_re]
  rw [Matrix.mul_add, Matrix.mul_add, add_tr, add_tr]
  linarith only [ok1, ok2, z]

end

end D0FalseReceipt
