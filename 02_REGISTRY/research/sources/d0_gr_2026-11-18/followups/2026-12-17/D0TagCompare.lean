import Mathlib.Analysis.Matrix.PosDef
import Mathlib.Analysis.Normed.Algebra.MatrixExponential
import Mathlib.Analysis.SpecialFunctions.Log.Basic
import Mathlib.LinearAlgebra.Matrix.Kronecker
import Mathlib.Data.Real.StarOrdered
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.Positivity
import Mathlib.Tactic.Ring

/-!
The same returned sign on either copy. Its second pointer component
compares the delayed columns with a reference frame. All matrices are
real. The finite feedback is transported before the logarithm is taken.
-/

namespace D0TagCompare

open Matrix

/-- Enter a clean pointer, conjugate its sign, and return.
The second output has the actual successful block of the operation. -/
theorem pointer (a b z : ℝ) :
    (a*a - b*b, (b*a + a*b)*z) = (a^2 - b^2, 2*a*b*z) := by
  ext <;> ring

/-- The other port of the inverse rotation subtracts the reference.
This also works for a single real component of a vector. -/
theorem difference (a b u v : ℝ) :
    -b*(a*u)+a*(b*v) = a*b*(v-u) := by ring

theorem inverse_weight (p : ℝ) (gold : p + p^2 = 1) :
    1-(p^3)^2 = 4*p^3 := by
  linear_combination (-p^4+p^3-2*p^2-p-1) * gold

variable {n m r : Type*} [Fintype n] [Fintype m] [Fintype r]

/-- The equal pointer components cancel. Both mixed pointer sectors
are orthogonal. Here the second component is 2ab times y. -/
def wrong (a b h : ℝ) (x : n → ℝ) (y : m → ℝ) : ℝ :=
  ∑ i, ∑ j,
    (a*b*(h*x i*x j - x i*(h*x j)))^2 +
  (∑ i, ∑ j, (a*b*(x i*(2*a*b*y j)))^2) +
  (∑ j, ∑ i, (a*b*((2*a*b*y j)*x i))^2)

theorem two_replicas (a p h : ℝ) (ha : a^2 = p)
    (x : n → ℝ) (unit : ∑ i, x i ^ 2 = 1) (y : m → ℝ) :
    wrong a p h x y = 8*p^6*(∑ j, y j ^ 2) := by
  have f (i : n) (j : m) :
      (a*p*(x i*(2*a*p*y j)))^2 = x i^2*(4*p^6*y j^2) := by
    rw [show a*p*(x i*(2*a*p*y j)) = 2*a^2*p^2*x i*y j by ring, ha]
    ring
  have g (i : n) (j : m) :
      (a*p*((2*a*p*y j)*x i))^2 = x i^2*(4*p^6*y j^2) := by
    rw [mul_comm (2*a*p*y j), f]
  have z (i j : n) : h*x i*x j - x i*(h*x j) = 0 := by ring
  unfold wrong
  simp_rw [z, mul_zero, zero_pow (by decide : 2 ≠ 0), Finset.sum_const_zero,
    zero_add, f, g, ← Finset.mul_sum, ← Finset.sum_mul, unit, one_mul]
  rw [← Finset.mul_sum]
  ring

theorem guaranteed (p : ℝ) (hp : 0 < p) (gold : p+p^2 = 1) :
    0 < (p - p^2)^2 ∧ p-p^2 = p^3 := by
  have h : p-p^2 = p^3 := by linear_combination -p * gold
  rw [h]
  exact ⟨by positivity, rfl⟩

/-- This covers any exact reader on the tag alone, even one allowed
to adjust its basis. The overlap contains the guaranteed pointer. -/
theorem any_reader (p u : ℝ) (hp : 0 < p) (hu : 0 ≤ u) :
    8*p^6*u*(p^6+4*p^3*u+p^6) = 0 ↔ u = 0 := by
  have pos : 0 < p^6+4*p^3*u+p^6 := by positivity
  simp [mul_eq_zero, pos.ne', hp.ne']

/-- The measured response on a root basis is the squared size
of the actual successful block, with the two-copy coefficient. -/
def mass (p : ℝ) (Y : Matrix n m ℝ) : ℝ :=
  8*p^6*trace (Yᴴ * Y)

theorem all_inputs (a p h : ℝ) (ha : a^2 = p)
    (x : m → n → ℝ) (unit : ∀ j, ∑ i, x j i ^ 2 = 1)
    (Y : Matrix r m ℝ) :
    (∑ j, wrong a p h (x j) (fun i => Y i j)) = mass p Y := by
  simp_rw [two_replicas a p h ha _ (unit _), ← Finset.mul_sum]
  simp only [mass, Matrix.trace, diag_apply, Matrix.mul_apply,
    conjTranspose_apply, star_trivial, sq]

theorem scaled (p c : ℝ) (Y : Matrix n m ℝ) :
    mass p (c • Y) = 8*p^6*c^2*trace (Yᴴ * Y) := by
  rw [mass, conjTranspose_smul, star_trivial, Matrix.smul_mul,
    Matrix.mul_smul, trace_smul, trace_smul, smul_eq_mul, smul_eq_mul]
  ring

theorem read_clock (a p : ℝ) (hp : 0 < p) (ha : a^2 = p)
    (J : Matrix n r ℝ) [DecidableEq r] (root : Jᴴ*J = 1)
    (C B : Matrix r r ℝ) :
    mass p ((a*p) • (J*(C-B))) = 0 ↔ C = B := by
  have ha0 : a ≠ 0 := by intro h; rw [h] at ha; nlinarith
  rw [scaled, conjTranspose_mul, Matrix.mul_assoc, ← Matrix.mul_assoc Jᴴ,
    root, Matrix.one_mul]
  have pos : 0 < 8*p^6*(a*p)^2 := by
    have pos : 0 < (a*p)^2 := sq_pos_of_ne_zero (mul_ne_zero ha0 hp.ne')
    positivity
  rw [mul_eq_zero, or_iff_right pos.ne', trace_conjTranspose_mul_self_eq_zero_iff,
    sub_eq_zero]

variable [DecidableEq n]

/-- The cross sum of two rectangular orbit matrices is computed
directly from their columns. Only the reference needs a known dual. -/
def across (X R : Matrix n m ℝ) (W : Matrix m m ℝ) : Matrix n n ℝ :=
  X * W * Rᴴ

theorem frame (X R : Matrix n m ℝ) (W : Matrix m m ℝ)
    (dual : R * W * Rᴴ = 1) (gram : Xᴴ * X = Rᴴ * R) :
    (across X R W)ᴴ * across X R W = 1 ∧
    across X R W * (across X R W)ᴴ = 1 ∧ across X R W * R = X := by
  let V := across X R W
  have left : Xᴴ * V = Rᴴ := by
    unfold V across
    rw [← Matrix.mul_assoc, ← Matrix.mul_assoc, gram, Matrix.mul_assoc,
      Matrix.mul_assoc, ← Matrix.mul_assoc R, dual, Matrix.mul_one]
  have right : Vᴴ * X = R := by
    simpa only [conjTranspose_mul, conjTranspose_conjTranspose] using
      congrArg Matrix.conjTranspose left
  have iso : Vᴴ * V = 1 := by
    change Vᴴ * (X * W * Rᴴ) = 1
    rw [← Matrix.mul_assoc, ← Matrix.mul_assoc, right, dual]
  have onto : V * Vᴴ = 1 := mul_eq_one_comm.mp iso
  refine ⟨iso, onto, ?_⟩
  change V * R = X
  rw [← right, ← Matrix.mul_assoc, onto, Matrix.one_mul]

theorem intertwine (X R : Matrix n m ℝ) (W : Matrix m m ℝ)
    (dual : R * W * Rᴴ = 1) (gram : Xᴴ * X = Rᴴ * R)
    (T U : Matrix n n ℝ) (step : T * X = across X R W * U * R) :
    T * across X R W = across X R W * U := by
  let V := across X R W
  have eq : V * R = X := (frame X R W dual gram).2.2
  change T * V = V * U
  calc
    _ = T * V * (R * W * Rᴴ) := by rw [dual, Matrix.mul_one]
    _ = V * U := by
      change T * X = V * U * R at step
      rw [← Matrix.mul_assoc, ← Matrix.mul_assoc, Matrix.mul_assoc T, eq, step,
        Matrix.mul_assoc (V*U), Matrix.mul_assoc (V*U), dual, Matrix.mul_one]

/-- It is enough to compare inner products with one added paid step.
The intertwining relation is not an extra physical requirement. -/
theorem shifted (X R : Matrix n m ℝ) (W : Matrix m m ℝ)
    (dual : R * W * Rᴴ = 1) (gram : Xᴴ * X = Rᴴ * R)
    (T U : Matrix n n ℝ) (shift : Xᴴ*T*X = Rᴴ*U*R) :
    T * X = across X R W * U * R := by
  let V := across X R W
  have onto : V * Vᴴ = 1 := (frame X R W dual gram).2.1
  have adj := congrArg Matrix.conjTranspose dual
  rw [conjTranspose_mul, conjTranspose_mul, conjTranspose_conjTranspose, conjTranspose_one] at adj
  have act : Vᴴ * (T*X) = U*R := by
    unfold V across
    rw [conjTranspose_mul, conjTranspose_mul, conjTranspose_conjTranspose,
      Matrix.mul_assoc, Matrix.mul_assoc, ← Matrix.mul_assoc Xᴴ, shift,
      Matrix.mul_assoc (Rᴴ), ← Matrix.mul_assoc Wᴴ, ← Matrix.mul_assoc R, adj,
      Matrix.one_mul]
  change T*X = V*U*R
  rw [Matrix.mul_assoc V, ← act, ← Matrix.mul_assoc V, onto, Matrix.one_mul]

/-- The square clock becomes unitary after transport. -/
theorem unitary (T U V : Matrix n n ℝ) (iso : Vᴴ*V = 1) (onto : V*Vᴴ = 1)
    (gold : Uᴴ*U = 1) (step : T*V = V*U) : Tᴴ*T = 1 := by
  have law : T = V*U*Vᴴ := by rw [← step, Matrix.mul_assoc, onto, Matrix.mul_one]
  rw [law, conjTranspose_mul, conjTranspose_mul, conjTranspose_conjTranspose,
    ← Matrix.mul_assoc, Matrix.mul_assoc V (Uᴴ*Vᴴ), ← Matrix.mul_assoc (Uᴴ*Vᴴ),
    Matrix.mul_assoc Uᴴ Vᴴ V, iso, Matrix.mul_one, gold, Matrix.mul_one, onto]

omit [DecidableEq n] in
theorem positive (Y : Matrix n m ℝ) : 0 ≤ trace (Yᴴ*Y) :=
  (posSemidef_conjTranspose_mul_self Y).trace_nonneg

/-- No coordinate choice for the actual live axes is assumed.
P is on the device. E is the proposed live subspace of the reference.
V is the cross sum built from the actual responses. -/
def leak (P V E : Matrix n n ℝ) : ℝ :=
  trace ((P*V*(1-E))ᴴ * (P*V*(1-E)))

theorem cross_count (p κ : ℝ) (P V E : Matrix n n ℝ) :
    mass p ((κ*(4*p^3)) • (P*V*(1-E))) =
      128*p^12*κ^2*leak P V E := by
  rw [scaled, leak]
  ring

theorem leak_trace (P V E : Matrix n n ℝ) (hp : Pᴴ = P) (pp : P*P = P)
    (he : Eᴴ = E) (ee : E*E = E) (onto : V*Vᴴ = 1) :
    leak P V E = trace P - trace (Vᴴ*P*V*E) := by
  have c : (1-E)*(1-E) = 1-E := by
    rw [Matrix.sub_mul, Matrix.one_mul, Matrix.mul_sub, Matrix.mul_one, ee, sub_self,
      sub_zero]
  rw [leak, conjTranspose_mul, conjTranspose_mul, conjTranspose_sub,
    conjTranspose_one, hp, he, Matrix.mul_assoc, ← Matrix.mul_assoc (Vᴴ*P),
    ← Matrix.mul_assoc (Vᴴ*P), Matrix.mul_assoc Vᴴ P P, pp, trace_mul_cycle',
    ← Matrix.mul_assoc (1-E) (1-E), c, trace_mul_comm, Matrix.mul_sub, Matrix.mul_one,
    trace_sub, trace_mul_cycle, onto, Matrix.one_mul]

theorem separation (P V E : Matrix n n ℝ) (hp : Pᴴ = P) (pp : P*P = P)
    (he : Eᴴ = E) (ee : E*E = E) (iso : Vᴴ*V = 1) (onto : V*Vᴴ = 1) :
    trace ((P*V-V*E)ᴴ * (P*V-V*E)) =
      2*leak P V E + trace E - trace P := by
  have h : trace (E*Vᴴ*(P*V)) = trace (Vᴴ*P*V*E) := by
    rw [Matrix.mul_assoc, trace_mul_comm, ← Matrix.mul_assoc]
  have k : trace (Vᴴ*P*V) = trace P := by
    rw [trace_mul_cycle, onto, Matrix.one_mul]
  rw [leak_trace P V E hp pp he ee onto, conjTranspose_sub, conjTranspose_mul,
    conjTranspose_mul, hp, he, Matrix.sub_mul, Matrix.mul_sub, Matrix.mul_sub,
    trace_sub, trace_sub, trace_sub, h, ← Matrix.mul_assoc (Vᴴ*P),
    Matrix.mul_assoc Vᴴ P P, pp, k, ← Matrix.mul_assoc (Vᴴ*P),
    ← Matrix.mul_assoc (E*Vᴴ), Matrix.mul_assoc E Vᴴ V, iso, Matrix.mul_one, ee]
  ring

theorem cut_iff (p κ : ℝ) (hp0 : 0 < p) (hk : 0 < κ)
    (P V E : Matrix n n ℝ) (hp : Pᴴ = P) (pp : P*P = P)
    (he : Eᴴ = E) (ee : E*E = E) (iso : Vᴴ*V = 1) (onto : V*Vᴴ = 1)
    (old : trace E ≤ trace P) :
    mass p ((κ*(4*p^3)) • (P*V*(1-E))) = 0 ↔ P*V = V*E := by
  rw [cross_count, mul_eq_zero, or_iff_right (by positivity : 128*p^12*κ^2 ≠ 0)]
  constructor
  · intro zero
    have h := separation P V E hp pp he ee iso onto
    rw [zero] at h
    exact sub_eq_zero.mp (trace_conjTranspose_mul_self_eq_zero_iff.mp
      (le_antisymm (by linarith) (positive (P*V-V*E))))
  · intro eq
    rw [leak, eq, Matrix.mul_assoc, Matrix.mul_sub E, Matrix.mul_one, ee, sub_self,
      Matrix.mul_zero, Matrix.mul_zero, trace_zero]

def exit (T P : Matrix n n ℝ) := (1-P)*T*P

theorem transport (T U V P E : Matrix n n ℝ)
    (step : T*V = V*U) (cut : P*V = V*E) :
    exit T P * V = V * exit U E := by
  have q : (1-P)*V = V*(1-E) := by
    rw [Matrix.sub_mul, Matrix.one_mul, cut, Matrix.mul_sub, Matrix.mul_one]
  unfold exit
  rw [Matrix.mul_assoc, cut, ← Matrix.mul_assoc, Matrix.mul_assoc (1-P), step,
    ← Matrix.mul_assoc (1-P), q, Matrix.mul_assoc V, Matrix.mul_assoc V]

def feedback (T P : Matrix n n ℝ) := (exit T P)ᴴ * exit T P

theorem feedback_map (T U V P E : Matrix n n ℝ) (iso : Vᴴ*V = 1)
    (step : T*V = V*U) (cut : P*V = V*E) :
    Vᴴ * feedback T P * V = feedback U E := by
  have h := transport T U V P E step cut
  rw [feedback, feedback, ← Matrix.mul_assoc, Matrix.mul_assoc _ (exit T P),
    ← conjTranspose_mul, h, conjTranspose_mul, ← Matrix.mul_assoc,
    Matrix.mul_assoc (exit U E)ᴴ, iso, Matrix.mul_one]

theorem price_selector (p κ : ℝ) (hp0 : 0 < p) (hk : 0 < κ)
    (P V E T U : Matrix n n ℝ) (hp : Pᴴ = P) (pp : P*P = P)
    (he : Eᴴ = E) (ee : E*E = E) (iso : Vᴴ*V = 1) (onto : V*Vᴴ = 1)
    (old : trace E ≤ trace P) (step : T*V = V*U)
    (zero : mass p ((κ*(4*p^3)) • (P*V*(1-E))) = 0) (z : ℝ) :
    (1-z • feedback T P).det = (1-z • feedback U E).det := by
  have cut := (cut_iff p κ hp0 hk P V E hp pp he ee iso onto old).mp zero
  have law := feedback_map T U V P E iso step cut
  have h : Vᴴ * (1-z • feedback T P) * V = 1-z • feedback U E := by
    rw [Matrix.mul_sub, Matrix.mul_one, Matrix.mul_smul, Matrix.sub_mul,
      Matrix.smul_mul, iso, law]
  have id : V.det * Vᴴ.det = 1 := by rw [← det_mul, onto, det_one]
  rw [← h, det_mul, det_mul, mul_comm _ V.det, ← mul_assoc, id, one_mul]

open scoped Kronecker
open NormedSpace

/-- Similarity on the full time factor, including the adjoint. -/
theorem both_ways (T U V : Matrix n n ℝ) (iso : Vᴴ*V = 1) (onto : V*Vᴴ = 1)
    (step : T*V = V*U) : (T+Tᴴ)*V = V*(U+Uᴴ) := by
  have h := congrArg Matrix.conjTranspose step
  rw [conjTranspose_mul, conjTranspose_mul] at h
  have k : Tᴴ*V = V*Uᴴ := by
    calc
      _ = (V*Vᴴ)*Tᴴ*V := by rw [onto, Matrix.one_mul]
      _ = V*Uᴴ := by
        rw [Matrix.mul_assoc V, h, Matrix.mul_assoc V, Matrix.mul_assoc Uᴴ,
          iso, Matrix.mul_one]
  rw [Matrix.add_mul, Matrix.mul_add, step, k]

variable [DecidableEq m]

def lap (B C : Matrix m m ℝ) (T : Matrix n n ℝ) : Matrix (m × n) (m × n) ℝ :=
  1 - B ⊗ₖ (1 : Matrix n n ℝ) - C ⊗ₖ (T+Tᴴ)

theorem lap_map (T U V : Matrix n n ℝ) (iso : Vᴴ*V = 1) (onto : V*Vᴴ = 1)
    (step : T*V = V*U) (B C : Matrix m m ℝ) :
    lap B C T * ((1 : Matrix m m ℝ) ⊗ₖ V) =
      ((1 : Matrix m m ℝ) ⊗ₖ V) * lap B C U := by
  unfold lap
  rw [Matrix.sub_mul, Matrix.sub_mul, Matrix.mul_sub, Matrix.mul_sub, Matrix.one_mul,
    Matrix.mul_one, ← mul_kronecker_mul, ← mul_kronecker_mul, ← mul_kronecker_mul,
    ← mul_kronecker_mul, both_ways T U V iso onto step]
  simp only [Matrix.one_mul, Matrix.mul_one]

theorem trace_exp (A B V S : Matrix n n ℝ) (vs : V*S = 1) (sv : S*V = 1)
    (law : A*V = V*B) :
    trace (exp A) = trace (exp B) := by
  let Q : (Matrix n n ℝ)ˣ := ⟨V, S, vs, sv⟩
  have eq : A = (Q : Matrix n n ℝ)*B*(↑(Q⁻¹) : Matrix n n ℝ) := by
    change A = V * B * S
    rw [← law, Matrix.mul_assoc, vs, Matrix.mul_one]
  rw [eq, Matrix.exp_units_conj, trace_mul_cycle]
  change trace (S*V*exp B) = _
  rw [sv, Matrix.one_mul]

theorem heat (T U V : Matrix n n ℝ) (iso : Vᴴ*V = 1) (onto : V*Vᴴ = 1)
    (step : T*V = V*U) (B C : Matrix m m ℝ) (β : ℝ) :
    trace (exp ((-β) • lap B C T)) = trace (exp ((-β) • lap B C U)) := by
  apply trace_exp _ _ ((1 : Matrix m m ℝ) ⊗ₖ V) ((1 : Matrix m m ℝ) ⊗ₖ Vᴴ)
  · rw [← mul_kronecker_mul, Matrix.one_mul, onto, one_kronecker_one]
  · rw [← mul_kronecker_mul, Matrix.one_mul, iso, one_kronecker_one]
  · rw [Matrix.smul_mul, Matrix.mul_smul, lap_map T U V iso onto step]

/-- G13 and G14 with the full harmonic offset and the degree-zero cut. -/
noncomputable def book (B C : Matrix (Fin 33) (Fin 33) ℝ) (T P : Matrix n n ℝ) (β z : ℝ) : ℝ :=
  β⁻¹ * Real.log (2*trace (exp ((-β) • lap B C T)) + 359*Fintype.card n) -
    Real.log ((1-z • feedback T P).det)

omit [DecidableEq m] in
theorem full_price (p κ : ℝ) (hp0 : 0 < p) (hk : 0 < κ)
    (P E T U : Matrix n n ℝ) (hp : Pᴴ = P) (pp : P*P = P)
    (he : Eᴴ = E) (ee : E*E = E) (old : trace E ≤ trace P)
    (X R : Matrix n m ℝ) (W : Matrix m m ℝ)
    (dual : R * W * Rᴴ = 1) (gram : Xᴴ * X = Rᴴ * R)
    (gold : Uᴴ*U = 1) (shift : Xᴴ*T*X = Rᴴ*U*R)
    (zero : mass p ((κ*(4*p^3)) • (P*across X R W*(1-E))) = 0)
    (B C : Matrix (Fin 33) (Fin 33) ℝ) (β z : ℝ) :
    Tᴴ*T = 1 ∧ P*across X R W = across X R W*E ∧ book B C T P β z = book B C U E β z := by
  obtain ⟨iso, onto, _⟩ := frame X R W dual gram
  have step := shifted X R W dual gram T U shift
  have move := intertwine X R W dual gram T U step
  have cut := (cut_iff p κ hp0 hk P _ E hp pp he ee iso onto old).mp zero
  refine ⟨unitary _ _ _ iso onto gold move, cut, ?_⟩
  unfold book
  rw [heat T U _ iso onto move B C β,
    price_selector p κ hp0 hk P _ E T U hp pp he ee iso onto old move zero z]

variable {k : Type*} [Fintype k] [DecidableEq r]

omit [DecidableEq n] in
theorem clock_blocks (a p : ℝ) (hp : 0 < p) (ha : a^2 = p)
    (J : Matrix n r ℝ) (root : Jᴴ*J = 1)
    (D : k → Matrix m r ℝ) (slots : ∑ i, (D i)*(D i)ᴴ = 1)
    (F A : Matrix m m ℝ)
    (test : ∀ i j, mass p ((a*p) • (J*((D i)ᴴ*F*D j - (D i)ᴴ*A*D j))) = 0) :
    F = A := by
  have eq (i j : k) := (read_clock a p hp ha J root _ _).mp (test i j)
  calc
    F = (∑ i, (D i)*(D i)ᴴ) * F * (∑ j, (D j)*(D j)ᴴ) := by
      rw [slots, Matrix.one_mul, Matrix.mul_one]
    _ = (∑ i, (D i)*(D i)ᴴ) * A * (∑ j, (D j)*(D j)ᴴ) := by
      rw [Matrix.sum_mul, Matrix.sum_mul, Matrix.sum_mul, Matrix.sum_mul]
      apply Finset.sum_congr rfl
      intro i _
      rw [Matrix.mul_sum, Matrix.mul_sum]
      apply Finset.sum_congr rfl
      intro j _
      rw [← Matrix.mul_assoc _ (D j), Matrix.mul_assoc (D i), Matrix.mul_assoc (D i),
        eq, ← Matrix.mul_assoc _ (D j), Matrix.mul_assoc (D i), Matrix.mul_assoc (D i)]
      simp only [Matrix.mul_assoc]
    _ = A := by rw [slots, Matrix.one_mul, Matrix.mul_one]

omit [DecidableEq r] [DecidableEq n] in
theorem sum_inputs (p : ℝ) (Y : Matrix n m ℝ)
    (D : k → Matrix m r ℝ) (slots : ∑ i, (D i)*(D i)ᴴ = 1) :
    (∑ i, mass p (Y * D i)) = mass p Y := by
  simp only [mass, conjTranspose_mul, Matrix.mul_assoc, ← Finset.mul_sum]
  simp_rw [← Matrix.mul_assoc Yᴴ, trace_mul_cycle' (D _)ᴴ, ← Matrix.mul_assoc (D _)]
  rw [← trace_sum, ← Matrix.sum_mul, slots, Matrix.one_mul]

/-- The hypotheses of the two comparisons are per delay, per input
slot and per old basis. No predetermined image of the old cut on
the unknown machine appears among them. -/
theorem observed_price (a p κ : ℝ) (hp0 : 0 < p) (ha : a^2 = p) (hk : 0 < κ)
    (P E T U : Matrix n n ℝ) (hp : Pᴴ = P) (pp : P*P = P)
    (he : Eᴴ = E) (ee : E*E = E) (old : trace E ≤ trace P)
    (X R : Matrix n m ℝ) (W : Matrix m m ℝ)
    (dual : R * W * Rᴴ = 1) (gold : Uᴴ*U = 1)
    (J : Matrix n r ℝ) (root : Jᴴ*J = 1)
    (D : k → Matrix m r ℝ) (slots : ∑ i, (D i)*(D i)ᴴ = 1)
    (G : k → Matrix n r ℝ) (all : ∑ i, (G i)*(G i)ᴴ = 1)
    (base : ∀ i j, mass p ((a*p) • (J*((D i)ᴴ*(Xᴴ*X)*D j - (D i)ᴴ*(Rᴴ*R)*D j))) = 0)
    (next : ∀ i j, mass p ((a*p) • (J*((D i)ᴴ*(Xᴴ*T*X)*D j - (D i)ᴴ*(Rᴴ*U*R)*D j))) = 0)
    (cut : ∀ i, mass p (((κ*(4*p^3)) • (P*across X R W*(1-E)))*G i) = 0)
    (B C : Matrix (Fin 33) (Fin 33) ℝ) (β z : ℝ) :
    Tᴴ*T = 1 ∧ P*across X R W = across X R W*E ∧ book B C T P β z = book B C U E β z := by
  have gram := clock_blocks a p hp0 ha J root D slots _ _ base
  have shift := clock_blocks a p hp0 ha J root D slots _ _ next
  apply full_price p κ hp0 hk P E T U hp pp he ee old X R W dual gram gold shift _ B C β z
  rw [← sum_inputs _ _ G all]
  exact Finset.sum_eq_zero fun i _ => cut i

end D0TagCompare
