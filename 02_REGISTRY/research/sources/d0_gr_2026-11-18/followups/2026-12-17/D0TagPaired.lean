import Mathlib.Analysis.Matrix.PosDef
import Mathlib.Data.Real.StarOrdered
import Mathlib.Analysis.SpecialFunctions.Log.Deriv
import Mathlib.Tactic.FieldSimp
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.Positivity
import Mathlib.Tactic.Ring

/-!
Two registered branches share a physical port. Reflection of each
reference complement reverses every tangent to its Grassmannian.
One golden flag suffices for the verification of both admissions.
-/

namespace D0TagPaired

open Matrix

def signal (p a b t : ℝ) : ℝ :=
  2*p^3*(a^2-(a-2*t*b)^2)

theorem factor (p a b t : ℝ) :
    signal p a b t = 8*p^3*t*b*(a-t*b) := by
  unfold signal
  ring

theorem pressure (p a b t : ℝ) (hp : 0 < p) (ht : 0 < t)
    (hb : 0 ≤ b) (ba : b ≤ a) :
    8*p^3*t*(1-t)*a*b ≤ signal p a b t := by
  rw [factor]
  have v := mul_nonneg (show 0 ≤ 8*p^3*t^2*b by positivity) (sub_nonneg.mpr ba)
  linarith

theorem read_iff (p a b t : ℝ) (hp : 0 < p) (ht : 0 < t) (t1 : t < 1)
    (hb : 0 ≤ b) (ba : b ≤ a) :
    signal p a b t = 0 ↔ b = 0 := by
  constructor
  · intro h
    by_contra ne
    have pb := lt_of_le_of_ne hb (Ne.symm ne)
    have pa := lt_of_lt_of_le pb ba
    have one := sub_pos.mpr t1
    have m := pressure p a b t hp ht hb ba
    rw [h] at m
    exact (not_lt.mpr m) (by positivity)
  · intro h
    rw [factor, h, mul_zero, zero_mul]

theorem lower (p a b t μ L : ℝ) (hp : 0 < p) (ht : 0 < t) (t1 : t < 1)
    (hb : 0 ≤ b) (ba : b ≤ a) (pos : 0 < μ)
    (hL : 0 ≤ L) (mass : μ ≤ a) (det : μ*L ≤ b) :
    8*p^3*t*(1-t)*μ^2*L ≤ signal p a b t := by
  have q := mul_le_mul mass det (mul_nonneg pos.le hL) (le_trans hb ba)
  have f := mul_le_mul_of_nonneg_left q
    (show 0 ≤ 8*p^3*t*(1-t) by
      have := sub_pos.mpr t1
      positivity)
  exact le_trans (by linarith) (pressure p a b t hp ht hb ba)

theorem signal_diff (p a b t u : ℝ) :
    signal p a b u - signal p a b t = 8*p^3*(u-t)*b*(a-(u+t)*b) := by
  unfold signal
  ring

theorem signal_strict (p a b t u : ℝ) (hp : 0 < p) (hb : 0 < b)
    (ba : b ≤ a) (step : t < u) (small : t+u < 1) :
    signal p a b t < signal p a b u := by
  have x : 0 < a-(u+t)*b := by
    nlinarith [mul_lt_mul_of_pos_right small hb]
  have v := sub_pos.mpr step
  rw [← sub_pos, signal_diff]
  positivity

noncomputable def test (z p a b t : ℝ) :=
  -2*Real.log (1-z*(1-a^2+signal p a b t))

noncomputable def row (z p a b t : ℝ) :=
  16*z*p^3*b*(a-2*t*b)/(1-z*(1-a^2+signal p a b t))

theorem measured (z p a b t : ℝ)
    (dom : 0 < 1-z*(1-a^2+signal p a b t)) :
    HasDerivAt (test z p a b) (row z p a b t) t := by
  have ds : HasDerivAt (signal p a b) (8*p^3*b*(a-2*t*b)) t := by
    unfold signal
    have d := (((((hasDerivAt_id' t).const_mul 2).mul_const b).const_sub a).pow 2).const_sub (a^2)
    convert d.const_mul (2*p^3) using 1
    ring
  have d := (((ds.const_add (1-a^2)).const_mul z).const_sub 1)
  have h := (d.log (ne_of_gt dom)).const_mul (-2)
  unfold test row
  convert h using 1
  ring

theorem positive_row (z p a b t : ℝ) (hz : 0 < z) (hp : 0 < p)
    (hb : 0 < b) (ba : b ≤ a) (small : 2*t < 1)
    (dom : 0 < 1-z*(1-a^2+signal p a b t)) :
    0 < row z p a b t := by
  have x : 0 < a-2*t*b := by nlinarith [mul_lt_mul_of_pos_right small hb]
  unfold row
  positivity

/-- One shared flag. There is no cancellation between stations. -/
theorem one_knob {ι : Type*} [Fintype ι] (a b : ι → ℝ) (z p t : ℝ)
    (hz : 0 < z) (hp : 0 < p) (small : 2*t < 1)
    (hb : ∀ i, 0 ≤ b i) (ba : ∀ i, b i ≤ a i)
    (dom : ∀ i, 0 < 1-z*(1-(a i)^2+signal p (a i) (b i) t))
    (constant : ℝ)
    (stationary : deriv (fun u => constant + ∑ i, test z p (a i) (b i) u) t = 0) :
    ∀ i, b i = 0 := by
  have active := HasDerivAt.fun_sum (u := Finset.univ)
    (fun i _ => measured z p (a i) (b i) t (dom i))
  rw [(active.const_add constant).deriv] at stationary
  have nn (i : ι) : 0 ≤ row z p (a i) (b i) t := by
    rcases (hb i).eq_or_lt with h|h
    · simp [row, ← h]
    exact (positive_row z p _ _ t hz hp h (ba i) small (dom i)).le
  have every := (Finset.sum_eq_zero_iff_of_nonneg (fun i (_ : i ∈ Finset.univ) => nn i)).mp
    stationary
  intro i
  by_contra h
  have pos := positive_row z p _ _ t hz hp (lt_of_le_of_ne (hb i) (Ne.symm h))
    (ba i) small (dom i)
  exact (ne_of_gt pos) (every i (Finset.mem_univ _))

variable {n : Type*} [Fintype n] [DecidableEq n]

def sign (E : Matrix n n ℝ) := E-(1-E)

theorem involution (E : Matrix n n ℝ) (ee : E*E = E) :
    sign E * sign E = 1 := by
  have x : (1-E)*E = 0 := by rw [Matrix.sub_mul, Matrix.one_mul, ee, sub_self]
  have y : E*(1-E) = 0 := by rw [Matrix.mul_sub, Matrix.mul_one, ee, sub_self]
  unfold sign
  rw [Matrix.sub_mul, Matrix.mul_sub, ee, y, Matrix.mul_sub, x, Matrix.mul_sub,
    Matrix.mul_one, x]
  abel

theorem fixed (E : Matrix n n ℝ) (ee : E*E = E) :
    sign E * E * sign E = E := by
  unfold sign
  simp only [Matrix.sub_mul, Matrix.mul_sub, Matrix.mul_one, Matrix.one_mul, ee,
    sub_self, sub_zero]

theorem tangent_flip (E X : Matrix n n ℝ) (ee : E*E = E)
    (tangent : E*X+X*E = X) :
    sign E * X * sign E = -X := by
  have y := congrArg (fun T => E*T) tangent
  dsimp at y
  rw [Matrix.mul_add, ← Matrix.mul_assoc, ee, ← Matrix.mul_assoc] at y
  have zero : E*X*E = 0 := add_left_cancel (y.trans (add_zero _).symm)
  unfold sign
  simp only [Matrix.sub_mul, Matrix.mul_sub, Matrix.mul_one, Matrix.one_mul, zero]
  rw [show X*E = X-E*X by rw [eq_sub_iff_add_eq, add_comm, tangent]]
  abel

/-- The full differential on the normal arguments, including both
adjacent edges, is an arbitrary real linear map. -/
theorem paired (E X : Matrix n n ℝ) (ee : E*E = E)
    (tangent : E*X+X*E = X) (L : Matrix n n ℝ →ₗ[ℝ] ℝ)
    (core : ℝ) :
    core + L X + (core + L (sign E*X*sign E)) = 2*core := by
  rw [tangent_flip E X ee tangent, map_neg]
  ring

omit [Fintype n] [DecidableEq n] in
theorem tag_lock (u v : ℝ) (hu : u ≠ 0) (hv : v ≠ 0) (P Q : Matrix n n ℝ)
    (no_error : (u*v) • (Q-P) = 0) : Q = P := by
  exact sub_eq_zero.mp ((smul_eq_zero.mp no_error).resolve_left (mul_ne_zero hu hv))

/-- The sign acts on the complementary input labels. Both admissions
are made on the same Gram matrix. References of distinct labels are
kept orthogonal. -/
theorem flag_overlap {ι : Type*} [Fintype ι] (t : ℝ)
    (x : ι → ℝ) (s : ι → ℝ) :
    ∑ i, (x i * (1-2*t*s i)) = (∑ i, x i) - 2*t*∑ i, x i*s i := by
  simp_rw [mul_sub, mul_one]
  rw [Finset.sum_sub_distrib, Finset.mul_sum]
  congr 1
  exact Finset.sum_congr rfl fun i _ => by ring

theorem full_support {ι : Type*} [Fintype ι] (w x : ι → ℝ)
    (hw : ∀ i, 0 < w i) (hx : ∀ i, 0 ≤ x i)
    (h : ∑ i, w i*x i = 0) : ∀ i, x i = 0 := by
  have all := (Finset.sum_eq_zero_iff_of_nonneg (fun i (_ : i ∈ Finset.univ) =>
    mul_nonneg (hw i).le (hx i))).mp h
  exact fun i => (mul_eq_zero.mp (all i (Finset.mem_univ _))).resolve_left (ne_of_gt (hw i))

theorem test_selects (P E : Matrix n n ℝ) (w : n → ℝ) (a p t : ℝ)
    (hw : ∀ i, 0 < w i) (hp : 0 < p) (ht : 0 < t) (t1 : t < 1)
    (hP : Pᴴ = P) (pp : P*P = P) (hE : Eᴴ = E) (ee : E*E = E)
    (old : trace E ≤ trace P)
    (X : Matrix n n ℝ) (defX : X = (P*(1-E))ᴴ*(P*(1-E)))
    (cap : ∑ i, w i*X i i ≤ a)
    (perfect : signal p a (∑ i, w i*X i i) t = 0) :
    P = E := by
  have non (i : n) : 0 ≤ X i i := by
    rw [defX]
    exact (posSemidef_conjTranspose_mul_self _).diag_nonneg
  have v : 0 ≤ ∑ i, w i*X i i := Finset.sum_nonneg fun i _ =>
    mul_nonneg (hw i).le (non i)
  have all := full_support w (fun i => X i i) hw non
    ((read_iff p a _ t hp ht t1 v cap).mp perfect)
  have tr : trace X = 0 := Finset.sum_eq_zero fun i _ => all i
  rw [defX, conjTranspose_mul, hP, ← Matrix.mul_assoc, Matrix.mul_assoc _ P P, pp,
    conjTranspose_sub, conjTranspose_one, hE, trace_mul_cycle,
    show (1-E)*(1-E) = 1-E by
      rw [Matrix.sub_mul, Matrix.one_mul, Matrix.mul_sub, Matrix.mul_one, ee,
        sub_self, sub_zero],
    Matrix.sub_mul, Matrix.one_mul, trace_sub] at tr
  have g : trace ((P-E)ᴴ*(P-E)) ≤ 0 := by
    rw [conjTranspose_sub, hP, hE, Matrix.sub_mul, Matrix.mul_sub, Matrix.mul_sub, ee, pp,
      trace_sub, trace_sub, trace_sub, trace_mul_comm P E]
    linarith
  exact sub_eq_zero.mp (trace_conjTranspose_mul_self_eq_zero_iff.mp
    (le_antisymm g (posSemidef_conjTranspose_mul_self _).trace_nonneg))

theorem probe_budget (z q s f a err : ℝ) (hz : 0 ≤ z) (hs : 0 ≤ s)
    (term : |err| ≤ |f|+|a|) (two_edges : |f| ≤ 72*z*s)
    (contact : |a| ≤ 16*z*s) (extra : s ≤ q) :
    |err| ≤ 88*z*q := by
  have := mul_nonneg hz hs
  have := mul_le_mul_of_nonneg_left extra hz
  linarith

def mismatch (P E : Matrix n n ℝ) := (P*(1-E))ᴴ * (P*(1-E))

theorem two_distances (P E : Matrix n n ℝ) (hP : Pᴴ = P) (pp : P*P = P)
    (hE : Eᴴ = E) (ee : E*E = E) :
    trace (mismatch P E) + trace (mismatch (1-P) (1-E)) =
      trace ((P-E)ᴴ * (P-E)) := by
  have cp : (1-P) * (1-P) = 1-P := by
    rw [Matrix.sub_mul, Matrix.one_mul, Matrix.mul_sub, Matrix.mul_one, pp,
        sub_self, sub_zero]
  have ce : (1-E) * (1-E) = 1-E := by
    rw [Matrix.sub_mul, Matrix.one_mul, Matrix.mul_sub, Matrix.mul_one, ee,
        sub_self, sub_zero]
  have fst : trace (mismatch P E) = trace P - trace (P*E) := by
    unfold mismatch
    rw [conjTranspose_mul, hP, ← Matrix.mul_assoc, Matrix.mul_assoc _ P P, pp,
      conjTranspose_sub, conjTranspose_one, hE, trace_mul_cycle, ce,
      Matrix.sub_mul, Matrix.one_mul, trace_sub, trace_mul_comm E P]
  have snd : trace (mismatch (1-P) (1-E)) = trace E - trace (P*E) := by
    unfold mismatch
    rw [sub_sub_cancel, conjTranspose_mul, hE, conjTranspose_sub, conjTranspose_one, hP,
      ← Matrix.mul_assoc, Matrix.mul_assoc _ (1-P) (1-P), cp,
      trace_mul_cycle, ee, Matrix.mul_sub, Matrix.mul_one, trace_sub, trace_mul_comm E P]
  rw [fst, snd, conjTranspose_sub, hP, hE, Matrix.sub_mul, Matrix.mul_sub,
      Matrix.mul_sub, pp, ee, trace_sub, trace_sub, trace_sub, trace_mul_comm P E]
  ring

def weighted (w : n → ℝ) (P E : Matrix n n ℝ) :=
  ∑ i, w i * mismatch P E i i

theorem one_side (P E : Matrix n n ℝ) (w : n → ℝ) (a p t : ℝ)
    (hw : ∀ i, 0 < w i) (hp : 0 < p) (ht : 0 < t) (t1 : t < 1)
    (cap : weighted w P E ≤ a)
    (perfect : signal p a (weighted w P E) t = 0) :
    trace (mismatch P E) = 0 := by
  have non (i : n) : 0 ≤ mismatch P E i i :=
    (posSemidef_conjTranspose_mul_self _).diag_nonneg
  have v : 0 ≤ weighted w P E :=
    Finset.sum_nonneg fun i _ => mul_nonneg (hw i).le (non i)
  have all := full_support w (fun i => mismatch P E i i) hw non
    ((read_iff p a _ t hp ht t1 v cap).mp perfect)
  exact Finset.sum_eq_zero fun i _ => all i

/-- A second exposure of the other physical reply removes the
old rank hypothesis, even if one reply is never returned. -/
theorem both_replies (P E : Matrix n n ℝ) (w : n → ℝ) (a b p t : ℝ)
    (hw : ∀ i, 0 < w i) (hp : 0 < p) (ht : 0 < t) (t1 : t < 1)
    (hP : Pᴴ = P) (pp : P*P = P) (hE : Eᴴ = E) (ee : E*E = E)
    (cap : weighted w P E ≤ a) (anti : weighted w (1-P) (1-E) ≤ b)
    (yes : signal p a (weighted w P E) t = 0)
    (no : signal p b (weighted w (1-P) (1-E)) t = 0) :
    P = E := by
  have y := one_side P E w a p t hw hp ht t1 cap yes
  have x := one_side (1-P) (1-E) w b p t hw hp ht t1 anti no
  apply sub_eq_zero.mp
  apply trace_conjTranspose_mul_self_eq_zero_iff.mp
  rw [← two_distances P E hP pp hE ee, y, x, add_zero]

def marked_pair (p t a b u v : ℝ) :=
  2*p^3*a*b*(1-(1-2*t*u)*(1-2*t*v))

theorem pair_factor (p t r a b u v : ℝ) :
    marked_pair p r a b u v - marked_pair p t a b u v =
      4*p^3*(r-t)*a*b*(u+v-2*(t+r)*u*v) := by
  unfold marked_pair
  ring

theorem pair_slope (p t r a b u v : ℝ)
    (hp : 0 < p) (ht : 0 ≤ t) (step : t < r) (ha : 0 ≤ a) (hb : 0 ≤ b)
    (hu : 0 ≤ u) (hu' : u ≤ 1) (hv : 0 ≤ v) (hv' : v ≤ 1) :
    4*p^3*(r-t)*(1-t-r)*a*b*(u+v) ≤
    marked_pair p r a b u v - marked_pair p t a b u v := by
  rw [pair_factor]
  have x : 0 ≤ u+v-2*u*v := by
    linarith [mul_le_mul_of_nonneg_left hv' hu, mul_le_mul_of_nonneg_left hu' hv]
  have y : 0 ≤ r-t := sub_nonneg.mpr step.le
  have h : 0 ≤ r := le_trans ht step.le
  have g : 0 ≤ 4*p^3*(r-t)*a*b*(t+r)*(u+v-2*u*v) := by positivity
  linarith

theorem all_addresses {ι : Type*} [Fintype ι] (a b : ι → ℝ) :
    (∑ i, ∑ j, a i * a j * (b i + b j)) =
     2*(∑ i, a i)*(∑ i, a i*b i) := by
  have point (i j : ι) : a i*a j*(b i+b j) = a i*b i*a j + a i*(a j*b j) := by ring
  simp_rw [point, Finset.sum_add_distrib, ← Finset.mul_sum, ← Finset.sum_mul]
  ring

theorem two_ranks (d k n v w : ℝ) (half : d = 2*k) (diff : v-w = n-k) :
    n*v+(d-n)*w = d/2*(v+w)+(n-k)^2 := by
  rw [show n = v-w+k by linarith, half]
  ring

theorem centered (s t q : ℝ) (h : s + t = 0)
    (u : ℝ → ℝ) (mirror : ∀ x, u (-x) = u x) :
    q + u s = q + u t := by rw [show s = -t by linarith, mirror]

theorem response (F H A T z M S d K : ℝ) (hm : 0 ≤ M)
    (hd : 0 < d) (hk : 0 < K) (error : |F-H| ≤ 10*z*M*S)
    (paid : K*z*d*S ≤ T) (measured : |F| ≤ A) :
    |H| ≤ A + 10*M/(K*d)*T := by
  have budget : 10*z*M*S ≤ 10*M/(K*d)*T := by
    rw [div_mul_eq_mul_div, le_div_iff₀ (by positivity : 0 < K*d)]
    linarith [mul_le_mul_of_nonneg_left paid (show 0 ≤ 10*M by positivity)]
  have := abs_sub_abs_le_abs_sub H F
  rw [abs_sub_comm H F] at this
  linarith

end D0TagPaired
