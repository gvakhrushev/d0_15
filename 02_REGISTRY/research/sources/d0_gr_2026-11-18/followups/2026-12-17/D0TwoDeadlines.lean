import Mathlib.Analysis.Matrix.Order
import Mathlib.Analysis.Matrix.PosDef
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.Positivity
import Mathlib.Tactic.Ring
import Mathlib.Tactic.FieldSimp

/-! Exact finite part of the two-deadline argument. The sums include
every projection history. A and B describe the interval from the
delivered columns to the old root and its short prefix, respectively. -/

namespace D0TwoDeadlines

open Matrix
open scoped ComplexOrder

section
variable {n a b : Type*} [Fintype n] [Fintype a] [Fintype b] [DecidableEq n]

noncomputable def run (A : a → Matrix n n ℂ) (X : Matrix n n ℂ) : Matrix n n ℂ :=
  ∑ i, A i * X * (A i)ᴴ

noncomputable def back (A : a → Matrix n n ℂ) (X : Matrix n n ℂ) : Matrix n n ℂ :=
  ∑ i, (A i)ᴴ * X * A i

omit [DecidableEq n] in
theorem adjoint (A : a → Matrix n n ℂ) (Y X : Matrix n n ℂ) :
    trace (Y * run A X) = trace (back A Y * X) := by
  rw [run, back, Matrix.mul_sum, Matrix.sum_mul, trace_sum, trace_sum]
  apply Finset.sum_congr rfl
  intro i _
  rw [← Matrix.mul_assoc, trace_mul_comm _ (A i)ᴴ]
  simp only [Matrix.mul_assoc]

omit [DecidableEq n] in
theorem discard_amplitude (A : a → Matrix n n ℂ) (Y X : Matrix n n ℂ)
    (yy : Yᴴ * Y = Y)
    (mass : trace (Y * run A (X*Xᴴ)) = 0) (i : a) :
    Y * A i * X = 0 := by
  have eq (j : a) : trace ((Y * A j * X)ᴴ * (Y * A j * X)) =
      trace (Y * (A j * (X*Xᴴ) * (A j)ᴴ)) := by
    rw [trace_mul_comm, conjTranspose_mul, ← Matrix.mul_assoc, Matrix.mul_assoc (Y * A j),
        conjTranspose_mul Y (A j), ← Matrix.mul_assoc, trace_mul_comm _ Yᴴ]
    simp only [← Matrix.mul_assoc]
    rw [yy]
  have zero : ∑ j, trace ((Y * A j * X)ᴴ * (Y * A j * X)) = 0 := by
    simp_rw [eq]
    rwa [run, Matrix.mul_sum, trace_sum] at mass
  have h := (Finset.sum_eq_zero_iff_of_nonneg (s := Finset.univ)
    (fun j _ => (posSemidef_conjTranspose_mul_self (Y * A j * X)).trace_nonneg)).mp zero
  exact trace_conjTranspose_mul_self_eq_zero_iff.mp (h i (Finset.mem_univ _))
omit [DecidableEq n] in
theorem discard (A : a → Matrix n n ℂ) (Y X : Matrix n n ℂ)
    (yy : Yᴴ * Y = Y) (xx : X * Xᴴ = X)
    (mass : trace (Y * run A X) = 0) (i : a) :
    Y * A i * X = 0 := by
  apply discard_amplitude A Y X yy _ i
  rwa [xx]

theorem complement (X : Matrix n n ℂ) (herm : Xᴴ = X) (sq : X * X = X) :
    (1-X) * (1-X)ᴴ = 1-X := by
  rw [conjTranspose_sub, conjTranspose_one, herm, Matrix.sub_mul, Matrix.one_mul,
      Matrix.mul_sub, Matrix.mul_one, sq, sub_self, sub_zero]

/-- The old output is filled. Every other input therefore misses it. -/
theorem outside (A : a → Matrix n n ℂ) (X Y : Matrix n n ℂ)
    (xx : X * X = X) (xh : Xᴴ = X) (yy : Yᴴ * Y = Y)
    (unital : run A 1 = 1)
    (hit : trace (Y * run A X) = trace Y) (i : a) :
    Y * A i * (1-X) = 0 := by
  apply discard A Y _ yy (complement X xh xx) _ i
  have eq : run A (1-X) = run A 1 - run A X := by
    simp only [run, Matrix.mul_sub, Matrix.sub_mul, Finset.sum_sub_distrib]
  rw [eq, unital, Matrix.mul_sub, Matrix.mul_one, trace_sub, hit, sub_self]

theorem intertwine (A : a → Matrix n n ℂ) (T H : Matrix n n ℂ)
    (tt : T * T = T) (th : Tᴴ = T) (hh : H * H = H) (he : Hᴴ = H)
    (width : trace T = trace H) (unital : run A 1 = 1) (tp : back A 1 = 1)
    (hit : trace (H * run A T) = trace H) :
    ∀ i, H*A i = A i*T := by
  have out := outside A T H tt th (by rw [he, hh]) unital hit
  have miss : trace ((1-H) * run A T) = 0 := by
    rw [Matrix.sub_mul, trace_sub, hit, adjoint, tp, Matrix.one_mul, width, sub_self]
  have keep (i : a) : H * A i = A i * T := by
    have no := discard A (1-H) T (by
      rw [conjTranspose_sub, conjTranspose_one, he]
      simpa only [conjTranspose_sub, conjTranspose_one, he] using complement H he hh)
      (by rw [th, tt]) miss i
    have nil := out i
    rw [Matrix.mul_sub, Matrix.mul_one, sub_eq_zero] at nil
    rw [Matrix.sub_mul, Matrix.one_mul, Matrix.sub_mul, sub_eq_zero] at no
    exact nil.trans no.symm
  exact keep

/-- The first deadline determines the adjoint effect of the old
port as a whole, including its action on all untested inputs. -/
theorem first (A : a → Matrix n n ℂ) (T H : Matrix n n ℂ)
    (tt : T * T = T) (th : Tᴴ = T) (hh : H * H = H) (he : Hᴴ = H)
    (width : trace T = trace H) (unital : run A 1 = 1) (tp : back A 1 = 1)
    (hit : trace (H * run A T) = trace H) :
    back A H = T := by
  have keep := intertwine A T H tt th hh he width unital tp hit
  calc
    _ = back A 1 * T := by
      rw [back, back, Matrix.sum_mul]
      apply Finset.sum_congr rfl
      intro i _
      rw [Matrix.mul_assoc, keep, Matrix.mul_one, Matrix.mul_assoc]
    _ = T := by rw [tp, Matrix.one_mul]

end

section
variable {n a b : Type*} [Fintype n] [Fintype a] [Fintype b] [DecidableEq n]

/-- At the later time the receiver only reports H. Summing the two
different f trials gives the density S. No rank-one assumption on S
or purity assumption on the output of the long interval. -/
theorem second (A : a → Matrix n n ℂ) (B : b → Matrix n n ℂ)
    (T H S K : Matrix n n ℂ) (p q : ℂ) (pos : p ≠ 0)
    (ss : S * S = S) (sh : Sᴴ = S) (kk : Kᴴ * K = K)
    (unital : run A 1 = 1)
    (once : back A H = T) (split : back B T = q • H + p • K)
    (other : T * S = 0)
    (twice : trace (H * run A (run B (run A S))) = p * trace K) (i : a) :
    K * A i * (1-S) = 0 := by
  have miss : trace (H * run A S) = 0 := by
    rw [adjoint, once, other, trace_zero]
  have sat : trace (K * run A S) = trace K := by
    rw [adjoint, once, adjoint, split, Matrix.add_mul, Matrix.smul_mul, Matrix.smul_mul,
        trace_add, trace_smul, trace_smul, miss, smul_zero, zero_add, smul_eq_mul] at twice
    exact mul_left_cancel₀ pos twice
  exact outside A S K ss sh kk unital sat i

/-- A sum over the histories with one chosen outcome at a specified
place reconstructs its transported projector. This is a linear sum for
the proof, not a new physical recombination of the histories. -/
theorem sum_at (C : a → Matrix n n ℂ) (D : b → Matrix n n ℂ)
    (X : Matrix n n ℂ) (hc : ∑ i, C i = (1 : Matrix n n ℂ))
    (hd : ∑ j, D j = (1 : Matrix n n ℂ)) :
    ∑ i, ∑ j, C i * X * D j = X := by
  simp_rw [← Matrix.mul_sum, hd, Matrix.mul_one]
  rw [← Matrix.sum_mul, hc, Matrix.one_mul]

omit [Fintype a] in
theorem local_support (A : a → Matrix n n ℂ)
    (S K R U : Matrix n n ℂ) (J : Finset a)
    (ks : Kᴴ = K) (ss : Sᴴ = S)
    (no : ∀ i, K * A i * (1-S) = 0)
    (paths : ∑ i ∈ J, A i = U * R) :
    S * (Rᴴ * (Uᴴ * K)) = Rᴴ * (Uᴴ * K) := by
  have z : K * (∑ i ∈ J, A i) * (1-S) = 0 := by
    rw [Matrix.mul_sum, Matrix.sum_mul]
    exact Finset.sum_eq_zero fun i _ => no i
  rw [paths] at z
  have v := congrArg conjTranspose z
  rw [conjTranspose_mul, conjTranspose_mul, conjTranspose_mul, conjTranspose_sub,
      conjTranspose_one, ks, ss, conjTranspose_zero, Matrix.mul_assoc Rᴴ, Matrix.sub_mul,
      Matrix.one_mul, sub_eq_zero] at v
  exact v.symm

omit [DecidableEq n] in
/-- A returning component in W rules out the spare Y part of S = L+Y. -/
theorem remove_spare (R L Y W J : Matrix n n ℂ)
    (support : (L+Y) * (R*L) = R*L)
    (orth : W*L = 0) (stable : W*R = R*W) (left : J*(W*Y) = Y) :
    R*L = L*(R*L) := by
  have z : W*(R*L) = 0 := by
    rw [← Matrix.mul_assoc, stable, Matrix.mul_assoc, orth, Matrix.mul_zero]
  have q : Y*(R*L) = 0 := by
    have h := congrArg (fun x => J*(W*x)) support
    dsimp only at h
    rw [z, Matrix.mul_zero, ← Matrix.mul_assoc W, Matrix.mul_add, orth, zero_add,
        ← Matrix.mul_assoc, left] at h
    exact h
  rw [Matrix.add_mul, q, add_zero] at support
  exact support.symm

omit [DecidableEq n] in
/-- On an invariant subspace it is enough to reject an old direction
whose compression has a right inverse. -/
theorem remove_axis (R L Y J : Matrix n n ℂ)
    (invariant : R*L = L*(R*L)) (rs : Rᴴ = R) (ls : Lᴴ = L)
    (old : R*Y = 0) (right : L*Y*J = L) : R*L = 0 := by
  have inv := congrArg conjTranspose invariant
  rw [conjTranspose_mul, conjTranspose_mul, conjTranspose_mul, rs, ls,
      Matrix.mul_assoc, ← invariant] at inv
  have nil : R*(L*Y*J) = 0 := by
    rw [← Matrix.mul_assoc, ← Matrix.mul_assoc, ← inv, Matrix.mul_assoc L,
        old, Matrix.mul_zero, Matrix.zero_mul]
  rwa [right] at nil

theorem cover {ι : Type*} [Fintype ι] (P E W : Matrix n n ℂ) (L : ι → Matrix n n ℂ)
    (work : P*W = E) (full : W+∑ i, L i = 1) (quiet : ∀ i, P*L i = 0) :
    P = E := by
  have h := congrArg (fun x => P*x) full
  dsimp only at h
  simp only [Matrix.mul_add, Matrix.mul_sum, work, quiet, Finset.sum_const_zero, add_zero,
    Matrix.mul_one] at h
  exact h.symm

end

section
variable {n k : Type*} [Fintype n] [Fintype k]

omit [Fintype n] in
/-- The two resolved outputs are kept separately. Adding their
conditional densities removes the unequal probability of f. -/
theorem recorded (L Y : Matrix n k ℂ) (a b : ℝ) (norm : a^2+b^2 = 1) :
    ((a : ℂ) • L - (b : ℂ) • Y) * ((a : ℂ) • L - (b : ℂ) • Y)ᴴ +
    ((b : ℂ) • L + (a : ℂ) • Y) * ((b : ℂ) • L + (a : ℂ) • Y)ᴴ =
      L*Lᴴ + Y*Yᴴ := by
  have eq : (a : ℂ)*(a : ℂ)+(b : ℂ)*(b : ℂ) = 1 := by
    have e : a*a+b*b = 1 := by simpa only [sq] using norm
    exact_mod_cast e
  simp only [conjTranspose_add, conjTranspose_sub, conjTranspose_smul, Complex.star_def,
    Complex.conj_ofReal, Matrix.mul_add, Matrix.mul_sub, Matrix.sub_mul, Matrix.add_mul,
    Matrix.smul_mul, Matrix.mul_smul, smul_add, smul_sub, smul_smul, mul_comm (b : ℂ) (a : ℂ)]
  have h (M : Matrix n n ℂ) :
      ((a : ℂ)*(a : ℂ)) • M + ((b : ℂ)*(b : ℂ)) • M = M := by
    rw [← add_smul, eq, one_smul]
  exact (show _ = (((a : ℂ)*(a : ℂ)) • (L*Lᴴ)+((b : ℂ)*(b : ℂ)) • (L*Lᴴ)) +
      (((a : ℂ)*(a : ℂ)) • (Y*Yᴴ)+((b : ℂ)*(b : ℂ)) • (Y*Yᴴ)) from by abel).trans
      (congrArg₂ (·+·) (h _) (h _))

/-- Revealing the old sharp f at the end of the hidden segment forces
the hidden aperture to reject the extra column. -/
theorem old_name (P L Y : Matrix n n ℂ) (a b : ℂ)
    (ha : a ≠ 0) (hb : b ≠ 0) (done : P*L = 0)
    (different : (P*(a • L-b • Y))ᴴ * (P*(b • L+a • Y)) = 0) :
    P*Y = 0 := by
  rw [Matrix.mul_sub, Matrix.mul_add, Matrix.mul_smul, Matrix.mul_smul, Matrix.mul_smul,
      Matrix.mul_smul, done, smul_zero, smul_zero, zero_add, zero_sub, conjTranspose_neg,
      conjTranspose_smul, Matrix.neg_mul, Matrix.smul_mul, Matrix.mul_smul,
      neg_eq_zero] at different
  have q := (smul_eq_zero.mp different).resolve_left (star_ne_zero.mpr hb)
  exact trace_conjTranspose_mul_self_eq_zero_iff.mp (by
    rw [(smul_eq_zero.mp q).resolve_left ha, trace_zero])

theorem one_tag (P x l y : Matrix n n ℂ) (a b c : ℂ) (hc : c ≠ 0)
    (px : P*x = x) (pl : P*l = l)
    (tag : P*(a • x + b • l + c • y) = a • x + b • l) :
    P*y = 0 := by
  rw [Matrix.mul_add, Matrix.mul_add, Matrix.mul_smul, Matrix.mul_smul, Matrix.mul_smul,
      px, pl, add_eq_left] at tag
  exact (smul_eq_zero.mp tag).resolve_left hc

end

/-- The last exposure of y through the root has a nontrivial angle.
The inequality is the trace of the two diagonal blocks after that read. -/
theorem old_split (k v w l spare : ℝ) (hk : 0 < k) (vdef : v = 1-l)
    (total : w = 1-(l+spare)) (split : spare ≤ (1-k)*(1-l)) :
    k*v ≤ w ∧ (w = 0 → 0 ≤ v → v = 0) := by
  have z : k*v ≤ w := by rw [vdef, total]; linarith
  exact ⟨z, fun h hv => le_antisymm
    (le_of_mul_le_mul_left (by rw [mul_zero]; exact z.trans_eq h) hk) hv⟩

/-- The mixed term must vanish when both deadline errors vanish. -/
theorem second_bound (gamma q u w e d : ℝ) (pos : 0 < gamma) (hu : 0 ≤ u) (hw : 0 ≤ w)
    (ineq : gamma*w ≤ e+(1+q)*u+2*d) (hs : d^2 ≤ u*w) :
    w ≤ (2/gamma)*(e+(1+q+2/gamma)*u) := by
  have young : 4*gamma*d ≤ gamma^2*w+4*u := by
    rcases hw.eq_or_lt with z | z
    · subst w
      have q0 : d = 0 := by nlinarith only [hs, sq_nonneg d]
      rw [q0]
      linarith only [hu]
    apply le_of_mul_le_mul_right _ z
    nlinarith only [hs, sq_nonneg (gamma*w-2*d)]
  field_simp
  linarith only [mul_le_mul_of_nonneg_left ineq pos.le, young]

theorem no_rank (r : ℕ) (c u v k : ℝ) (hk : 0 < k)
    (size : k*r ≤ c*(u+v)) (small : c*(u+v) < k) : r = 0 := by
  by_contra h
  have e : 1 ≤ (r : ℝ) := by exact_mod_cast Nat.one_le_iff_ne_zero.mpr h
  linarith only [size, small, mul_le_mul_of_nonneg_left e hk.le]

section
variable {n a b : Type*} [Fintype n] [Fintype a] [Fintype b] [DecidableEq n]

/-- The whole complement of a proposed certificate has zero mass
exactly when the claimed inputs exhaust the capacity. -/
theorem honest (A : a → Matrix n n ℂ) (T H : Matrix n n ℂ)
    (unital : run A 1 = 1) :
    trace (H * run A (1-T)) = 0 ↔ trace (H * run A T) = trace H := by
  have diff : run A (1-T) = run A 1 - run A T := by
    simp only [run, Matrix.mul_sub, Matrix.sub_mul, Finset.sum_sub_distrib]
  rw [diff, unital, Matrix.mul_sub, Matrix.mul_one, trace_sub, sub_eq_zero, eq_comm]

omit [DecidableEq n] in
theorem run_add {ι : Type*} [Fintype ι] (F : ι → Matrix n n ℂ) (x y : Matrix n n ℂ) :
      run F (x+y) = run F x + run F y := by
    simp only [run, Matrix.mul_add, Matrix.add_mul, Finset.sum_add_distrib]

omit [DecidableEq n] in
theorem run_sub {ι : Type*} [Fintype ι] (F : ι → Matrix n n ℂ) (x y : Matrix n n ℂ) :
      run F (x-y) = run F x - run F y := by
    simp only [run, Matrix.mul_sub, Matrix.sub_mul, Finset.sum_sub_distrib]

/-- No late false receipt outside the three old histories. The
right side is computed solely on those histories. -/
theorem honest_twice (A : a → Matrix n n ℂ) (B : b → Matrix n n ℂ)
    (H T S K : Matrix n n ℂ) (p q : ℂ) (unit : q+p = 1)
    (unital : run A 1 = 1) (next : run B 1 = 1)
    (once : back A H = T) (filled : run A T = H)
    (split : back B T = q • H + p • K) (hh : H*H = H) (kh : K*H = 0) :
    trace (H * run A (run B (run A (1-(T+S))))) =
    p * trace H - trace (H * run A (run B (run A S))) := by
  have val : trace (H * run A (run B H)) = q * trace H := by
    rw [adjoint, once, adjoint, split, Matrix.add_mul, Matrix.smul_mul, Matrix.smul_mul,
        hh, kh, smul_zero, add_zero, trace_smul, smul_eq_mul]
  rw [run_sub A, unital, run_add A, filled, run_sub B, next, run_add B, run_sub A, unital, run_add A,
      Matrix.mul_sub, Matrix.mul_one, Matrix.mul_add, trace_sub, trace_add, val]
  rw [show q = 1-p from eq_sub_of_add_eq unit]
  ring

omit [Fintype b] in
theorem fills (A : a → Matrix n n ℂ) (T H : Matrix n n ℂ)
    (tt : T*T = T) (th : Tᴴ = T) (hh : Hᴴ*H = H)
    (unital : run A 1 = 1) (hit : trace (H * run A T) = trace H)
    (tp : back A 1 = 1) (width : trace T = trace H) (he : Hᴴ = H) :
    run A T = H := by
  have hsq : H*H = H := by rwa [he] at hh
  have keep := intertwine A T H tt th hsq he width unital tp hit
  calc
    _ = H * run A 1 := by
      rw [run, run, Matrix.mul_sum]
      apply Finset.sum_congr rfl
      intro i _
      rw [Matrix.mul_one, ← Matrix.mul_assoc, keep]
    _ = H := by rw [unital, Matrix.mul_one]

end

section
variable {n a b : Type*} [Fintype n] [Fintype a] [Fintype b] [DecidableEq n]

/-- Absolute absence of false confirmations on actual incoming
histories extends to every input if the histories span the port. -/
theorem honest_from_span (A : a → Matrix n n ℂ)
    (H N : Matrix n n ℂ) (x d : b → Matrix n n ℂ) (hh : Hᴴ*H = H)
    (covering : ∑ j, x j * d j = 1)
    (test : ∀ j, trace (H * run A ((N*x j)*(N*x j)ᴴ)) = 0) (i : a) :
    H*A i*N = 0 := by
  have off (j : b) : H*A i*(N*x j) = 0 := by
    exact discard_amplitude A H (N*x j) hh (test j) i
  have eq : (H*A i*N)*(∑ j, x j*d j) = 0 := by
    rw [Matrix.mul_sum]
    apply Finset.sum_eq_zero
    intro j _
    rw [← Matrix.mul_assoc, Matrix.mul_assoc (H*A i), off, Matrix.zero_mul]
  rwa [covering, Matrix.mul_one] at eq

/-- The same single equation as at the first time can be tested
on the three old names, without preparing their complement. -/
theorem later (A : a → Matrix n n ℂ) (B : b → Matrix n n ℂ)
    (G H : Matrix n n ℂ) (one : run A 1 = 1) (other : run B 1 = 1) :
    trace (H * run A (run B (run A (1-G)))) =
      trace H - trace (H * run A (run B (run A G))) := by
  rw [run_sub A, one, run_sub B, other, run_sub A, one, Matrix.mul_sub, Matrix.mul_one,
      trace_sub]

end

theorem total_bound (u v w e c a q : ℝ)
    (he : 0 ≤ e) (hc : 0 < c) (ha : 0 < a) (hq : 0 < q)
    (gap : c*(w-u) ≤ 2*e+4*u) (separate : a*v ≤ w) :
    q*(u+v) ≤ q*(1+(1+4/c)/a)*(u+e) := by
  have h : c*(w-(u+e)) ≤ 4*(u+e) := by
    linarith only [gap, he, mul_nonneg hc.le he]
  have f : a*v ≤ (1+4/c)*(u+e) := by
    refine separate.trans ?_
    field_simp
    linarith only [h]
  have k : v ≤ ((1+4/c)/a)*(u+e) := by
    rw [div_mul_eq_mul_div]
    exact (le_div_iff₀ ha).mpr (by linarith only [f])
  rw [mul_assoc]
  apply mul_le_mul_of_nonneg_left _ hq.le
  linarith only [k, he]

end D0TwoDeadlines
