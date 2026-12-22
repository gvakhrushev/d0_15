import Mathlib.Analysis.SpecialFunctions.Log.Basic
import Mathlib.Algebra.Quaternion
import Mathlib.LinearAlgebra.Matrix.Determinant.Basic
import Mathlib.Analysis.Matrix.Order
import Mathlib.Analysis.Matrix.PosDef
import Mathlib.NumberTheory.Real.GoldenRatio
import Mathlib.Analysis.SpecialFunctions.Trigonometric.Basic
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.Positivity
import Mathlib.Tactic.Ring

/- The calibrated medium and the recorded comparison belong to the same
clock. The complete field transport and error bounds are analytical. -/

namespace D0GRExecution

open Matrix
open scoped MatrixOrder

section
variable {ι : Type*} [Fintype ι] [DecidableEq ι]

theorem no_loss (A B : Matrix ι ι ℝ) (ha : 0 ≤ A) (hb : B.PosDef)
    (h : trace (A * B) = 0) : A = 0 := by
  obtain ⟨C, rfl⟩ := CStarAlgebra.nonneg_iff_eq_star_mul_self.mp ha
  change trace (Cᴴ * C * B) = 0 at h
  rw [Matrix.mul_assoc, trace_mul_comm] at h
  have zero := (hb.posSemidef.mul_mul_conjTranspose_same C).trace_eq_zero_iff.mp h
  have first : C * B = 0 := by
    by_contra hn
    have zz : C * B * Cᴴ = 0 := zero
    obtain ⟨D, hd⟩ := CStarAlgebra.nonneg_iff_eq_star_mul_self.mp hb.posSemidef.nonneg
    change B = Dᴴ * D at hd
    have zz' : (D * Cᴴ)ᴴ * (D * Cᴴ) = 0 := by
      rw [conjTranspose_mul, conjTranspose_conjTranspose, ← Matrix.mul_assoc,
        Matrix.mul_assoc C, ← hd, zz]
    have z := trace_conjTranspose_mul_self_eq_zero_iff.mp (by rw [zz', trace_zero] :
      trace ((D * Cᴴ)ᴴ * (D * Cᴴ)) = 0)
    have w := congrArg Matrix.conjTranspose z
    rw [conjTranspose_mul, conjTranspose_conjTranspose, conjTranspose_zero] at w
    apply hn
    rw [hd, ← Matrix.mul_assoc, w, Matrix.zero_mul]
  have c : C = 0 := hb.isUnit.mul_left_inj.mp (by rw [first, Matrix.zero_mul])
  rw [c, star_zero, Matrix.zero_mul]

end

theorem cannot_freeze {X : Type*} (T : X → X) (inj : Function.Injective T)
    (x : X) (begun : T x ≠ x) (k : ℕ) : T^[k+1] x ≠ T^[k] x := by
  rw [Function.iterate_succ_apply]
  exact (inj.iterate k).ne begun

theorem growth (b : ℝ) (n m : ℕ) (w : Fin m → ℝ)
    (mass : ∑ j, w j = 1) (bound : ∀ j, w j ≤ b ^ n) :
    1 ≤ (m : ℝ) * b ^ n := by
  have h := Finset.sum_le_sum (s := Finset.univ) (fun j _ => bound j)
  simpa [mass] using h

section
variable {ι : Type*} [Fintype ι] [DecidableEq ι]

/-- The old named sector has a definite response even when the other
predicate has unknown rank. No commutation of the predicates is required. -/
theorem old_name (P E : Matrix ι ι ℝ) (c : ℝ)
    (pp : P*P = P) (ee : E*E = E) (hit : P*E*P = c • P) :
    (P+E-1)*(P+E-1)*P = c • P := by
  have a : (P+E-1)*P = E*P := by
    rw [Matrix.sub_mul, Matrix.add_mul, Matrix.one_mul, pp, add_sub_cancel_left]
  rw [Matrix.mul_assoc, a, ← Matrix.mul_assoc, Matrix.sub_mul, Matrix.add_mul,
    Matrix.one_mul, ee, add_sub_cancel_right, hit]

/-- No independent re-preparations. The trace weight on any prescribed
history is obtained by iterating its two linear branch maps. -/
theorem one_run {X : Type*} (mass : X → ℝ) (inSector : X → Prop)
    (step : Bool → X → X) (p : Bool → ℝ)
    (stable : ∀ b x, inSector x → inSector (step b x))
    (ratio : ∀ b x, inSector x → mass (step b x) = mass x * p b)
    (word : List Bool) (x : X) (hx : inSector x) :
    mass (word.foldl (fun y b => step b y) x) = mass x * (word.map p).prod := by
  induction word generalizing x with
  | nil => simp
  | cons b word ih =>
    rw [List.foldl_cons, ih (step b x) (stable b x hx), ratio b x hx,
        List.map_cons, List.prod_cons, mul_assoc]

end

/-- If every new finite level refines the old tests and splits every
fibre, an old readout factoring through the projection cannot be final. -/
theorem no_final_level {W V Y : Type*} (forget : V → W) (read : W → Y)
    (two : ∀ w, ∃ a b, forget a = w ∧ forget b = w ∧ a ≠ b) (w : W) :
    ∃ a b, forget a = w ∧ forget b = w ∧ a ≠ b ∧ (read ∘ forget) a = (read ∘ forget) b := by
  obtain ⟨a, b, ha, hb, hn⟩ := two w
  exact ⟨a, b, ha, hb, hn, by simp [ha, hb]⟩

/-- No killing weight can coexist with a normalized fork above a live
prefix on the same process. -/
theorem no_terminal_mass (p w stop : ℝ) (split : p + p^2 = 1) (hp : 0 < p) (hw : 0 < w)
    (all : stop + w*p + w*p^2 = w) : stop = 0 ∧ 0 < w*p ∧ 0 < w*p^2 := by
  refine ⟨?_, by positivity, by positivity⟩
  rw [add_assoc, ← mul_add, split, mul_one] at all
  linarith

open scoped goldenRatio

/-- The comparison lives over the two embeddings of the golden field. -/
def paired (x y : ℝ) : Prop :=
  ∃ a b : ℚ, x = a + (b : ℝ)*ψ ∧ y = a + (b : ℝ)*φ

theorem pair_rat (a : ℚ) : paired a a := by
  exact ⟨a, 0, by simp, by simp⟩

theorem pair_add {x y a b : ℝ} (p : paired x y) (q : paired a b) :
    paired (x+a) (y+b) := by
  obtain ⟨c, d, rfl, rfl⟩ := p
  obtain ⟨r, s, rfl, rfl⟩ := q
  refine ⟨c+r, d+s, ?_, ?_⟩ <;> push_cast <;> ring

theorem pair_mul {x y a b : ℝ} (p : paired x y) (q : paired a b) :
    paired (x*a) (y*b) := by
  obtain ⟨c, d, rfl, rfl⟩ := p
  obtain ⟨r, s, rfl, rfl⟩ := q
  have mul (u : ℝ) (hu : u^2 = u+1) :
      (c + (d : ℝ)*u)*(r + (s : ℝ)*u) =
      ((c*r+d*s : ℚ) : ℝ)+((c*s+d*r+d*s : ℚ) : ℝ)*u := by
    push_cast
    calc
      _ = c*r + (c*(s : ℝ)+d*(r : ℝ))*u + d*(s : ℝ)*u^2 := by ring
      _ = _ := by rw [hu]; ring
  exact ⟨_, _, mul ψ Real.goldenConj_sq, mul φ Real.goldenRatio_sq⟩

theorem pair_one {y : ℝ} (p : paired 1 y) : y = 1 := by
  obtain ⟨a, b, hx, rfl⟩ := p
  by_cases h : b = 0
  · simp [h] at hx ⊢
    exact hx.symm
  have b0 : (b : ℝ) ≠ 0 := by exact_mod_cast h
  exfalso
  apply Real.goldenConj_irrational
  refine ⟨(1-a)/b, ?_⟩
  push_cast
  apply (div_eq_iff b0).mpr
  linarith

noncomputable def turns (x : ℝ) : ℕ → ℝ
  | 0 => 1
  | 1 => x
  | n+2 => 2*turns x (n+1)*x-turns x n

theorem turns_paired {x y : ℝ} (h : paired x y) (n : ℕ) :
    paired (turns x n) (turns y n) := by
  have aux (m : ℕ) : paired (turns x m) (turns y m) ∧
      paired (turns x (m+1)) (turns y (m+1)) := by
    induction m with
    | zero =>
      exact ⟨by simpa [turns] using pair_rat 1, by simpa [turns] using h⟩
    | succ m ih =>
      have two : paired 2 2 := by simpa using pair_rat 2
      have neg : paired (-1) (-1) := by simpa using pair_rat (-1)
      refine ⟨ih.2, ?_⟩
      simpa [turns, sub_eq_add_neg] using
        pair_add (pair_mul (pair_mul two ih.2) h) (pair_mul neg ih.1)
  exact (aux n).1

theorem turns_cos (x : ℝ) (n : ℕ) : turns (Real.cos x) n = Real.cos (n*x) := by
  have aux (m : ℕ) : turns (Real.cos x) m = Real.cos (m*x) ∧
      turns (Real.cos x) (m+1) = Real.cos (((m : ℝ)+1)*x) := by
    induction m with
    | zero => simp [turns]
    | succ m ih =>
      constructor
      · simpa using ih.2
      rw [turns, ih.2, ih.1]
      push_cast
      have e := Real.cos_add_cos (((m : ℝ)+1+1)*x) (m*x)
      rw [show (((m : ℝ)+1+1)*x+m*x)/2 = (m+1)*x by ring,
        show (((m : ℝ)+1+1)*x-m*x)/2 = x by ring] at e
      linarith
  exact (aux n).1

theorem turns_large (y : ℝ) (hy : 1 < y) (n : ℕ) : 1 < turns y (n+1) := by
  have aux (m : ℕ) : 1 ≤ turns y m ∧ turns y m < turns y (m+1) := by
    induction m with
    | zero => simp [turns, hy]
    | succ m ih =>
      refine ⟨ih.1.trans ih.2.le, ?_⟩
      rw [turns]
      nlinarith [ih.1, ih.2, mul_pos (show 0 < turns y (m+1) by linarith [ih.1, ih.2])
        (sub_pos.mpr hy)]
  exact (aux n).1.trans_lt (aux n).2

/-- For the actual clock angle no harmonic can vanish. The double
angle is used twice to avoid choosing an orientation of the second root. -/
theorem nonzero_clock_harmonic (θ : ℝ)
    (clock : Real.sin θ = φ⁻¹) (d : ℕ) : Real.cos (d*θ) ≠ 0 := by
  cases d with
  | zero => simp
  | succ n =>
    have y : 1 < 2*(1-2*φ^2)^2-1 := by
      have g := Real.one_lt_goldenRatio
      nlinarith [sq_nonneg (φ^2 - 1), Real.goldenRatio_sq]
    have sq : paired (ψ^2) (φ^2) := by
      have s : paired ψ φ := ⟨0, 1, by simp, by simp⟩
      simpa only [pow_two] using pair_mul s s
    have cos2 : paired (Real.cos (2*θ)) (1-2*φ^2) := by
      rw [Real.cos_two_mul_eq_one_sub, clock, Real.inv_goldenRatio, neg_sq]
      simpa [sub_eq_add_neg] using pair_add (pair_rat 1) (pair_mul (pair_rat (-2)) sq)
    have cos4 : paired (Real.cos (2*(2*θ))) (2*(1-2*φ^2)^2-1) := by
      rw [Real.cos_two_mul]
      simpa [sub_eq_add_neg, pow_two] using
        pair_add (pair_mul (pair_rat 2) (pair_mul cos2 cos2)) (pair_rat (-1))
    intro bad
    have h := turns_paired cos4 (n+1)
    rw [turns_cos, show ((↑(n+1) : ℝ)*(2*(2*θ))) = 2*(2*((↑(n+1) : ℝ)*θ)) by ring,
        Real.cos_two_mul, Real.cos_two_mul, bad] at h
    rw [show 2*(2*(0:ℝ)^2-1)^2-1 = 1 by norm_num] at h
    exact (turns_large _ y n).ne (pair_one h).symm

section
variable {ι κ : Type*} [Fintype ι] [Fintype κ] [DecidableEq ι] [DecidableEq κ]

/-- The true clock has blocks aW, -pX, pY, aZ. Unitarity gives the
two cross equations. The free projection equation is used separately.
The archive may start with a different dimension. A matrix invisible
under every future return cannot have a nonzero invariant image. -/
theorem common_transfer (W : Matrix ι ι ℝ) (X : Matrix ι κ ℝ)
    (Y : Matrix κ ι ℝ) (Z : Matrix κ κ ℝ)
    (ww : W * Wᴴ = 1) (wi : Wᴴ * W = 1) (yy : Yᴴ * Y = 1)
    (cross₁ : Yᴴ * Z = Wᴴ * X) (cross₂ : Z * Xᴴ = Y * Wᴴ)
    (rotation : Wᴴ * X = W * Yᴴ)
    (visible : ∀ N : Matrix κ κ ℝ, X * N = 0 → Z * N = N * Z → N = 0) :
    ∃ E : Matrix κ ι ℝ, Eᴴ * E = 1 ∧ E * Eᴴ = 1 ∧
        Y = E * W ∧ X = W * Eᴴ ∧ Z = E * W * Eᴴ := by
  let E := Y * Wᴴ
  have iso : Eᴴ * E = 1 := by
    unfold E
    rw [conjTranspose_mul, conjTranspose_conjTranspose, Matrix.mul_assoc,
      ← Matrix.mul_assoc Yᴴ, yy, Matrix.one_mul, ww]
  have y : Y = E * W := by
    unfold E
    rw [Matrix.mul_assoc, wi, Matrix.mul_one]
  have x : X = W * Eᴴ := by
    unfold E
    rw [conjTranspose_mul, conjTranspose_conjTranspose, ← rotation,
        ← Matrix.mul_assoc, ww, Matrix.one_mul]
  have enter : Z * E = E * W := by
    rw [x, conjTranspose_mul, conjTranspose_conjTranspose, Matrix.mul_assoc] at cross₂
    have c := congrArg (fun A => A * W) cross₂
    simp only [Matrix.mul_assoc, wi, Matrix.mul_one] at c
    exact c.trans y
  have leave : Eᴴ * Z = W * Eᴴ := by
    calc
      _ = W * (Yᴴ * Z) := by
        unfold E
        rw [conjTranspose_mul, conjTranspose_conjTranspose, Matrix.mul_assoc]
      _ = X := by rw [cross₁, ← Matrix.mul_assoc, ww, Matrix.one_mul]
      _ = _ := x
  have coiso : E * Eᴴ = 1 := by
    apply sub_eq_zero.mp
    apply visible
    · rw [x, Matrix.mul_sub, Matrix.mul_one, ← Matrix.mul_assoc,
        Matrix.mul_assoc W, iso, Matrix.mul_one, sub_self]
    · rw [Matrix.mul_sub, Matrix.sub_mul, Matrix.mul_one, Matrix.one_mul,
        ← Matrix.mul_assoc Z, enter, Matrix.mul_assoc E Eᴴ, leave, Matrix.mul_assoc]
  refine ⟨E, iso, coiso, y, x, ?_⟩
  rw [← enter, Matrix.mul_assoc, coiso, Matrix.mul_one]

/-- A single faithful return with its reverse tests the entire scalar
calibration, with no choice of eigenbasis or uniform preparation. -/
theorem clock_moments (B ρ : Matrix ι ι ℝ) (p : ℝ)
    (hρ : ρ.PosDef) (tb : Bᴴ = B) (tr : trace ρ = 1)
    (one : trace (B * ρ) = p) (two : trace (B * B * ρ) = p^2) :
    B = p • (1 : Matrix ι ι ℝ) := by
  let T := B - p • (1 : Matrix ι ι ℝ)
  have positive := Matrix.posSemidef_conjTranspose_mul_self T
  have h : trace (Tᴴ * T * ρ) = 0 := by
    unfold T
    simp only [conjTranspose_sub, conjTranspose_smul, star_trivial, conjTranspose_one, tb,
      Matrix.sub_mul, Matrix.mul_sub, Matrix.smul_mul, Matrix.mul_smul, Matrix.mul_one,
      Matrix.one_mul, trace_sub, trace_smul, smul_eq_mul, one, two, tr]
    ring
  have zero := no_loss _ _ positive.nonneg hρ h
  exact sub_eq_zero.mp (Matrix.conjTranspose_mul_self_eq_zero.mp zero)

/-- The first heat harmonic is sensitive to the actual order comparison,
even though the return determinant of the calibrated clock is constant. -/
theorem order_trace (P E : Matrix ι ι ℝ) (c : ℝ) (tp : trace P = 1)
    (te : trace E = 1) (overlap : trace (P*E) = c) :
    trace ((1 - (2:ℝ) • P) * (1 - (2:ℝ) • E)) =
      (Fintype.card ι : ℝ) - 4*(1-c) := by
  simp only [Matrix.sub_mul, Matrix.mul_sub, Matrix.smul_mul, Matrix.mul_smul,
    Matrix.one_mul, Matrix.mul_one, trace_sub, trace_smul, trace_one, tp, te, overlap,
    smul_eq_mul]
  ring

omit [DecidableEq κ] in
/-- The active route and the route with one intervening rejection give
the same normalized transported name. This forces the equation for free
rotations over the entire space, without assuming equal port sizes. -/
theorem witnessed_return (W : Matrix ι ι ℝ) (X : Matrix ι κ ℝ) (Y : Matrix κ ι ℝ)
    (wi : Wᴴ * W = 1) (ww : W * Wᴴ = 1)
    (xx : X * Xᴴ = 1) (yy : Yᴴ * Y = 1)
    (return_eq : X * Y = W * W) : Wᴴ * X = W * Yᴴ := by
  let L := Wᴴ * X
  let R := W * Yᴴ
  have ll : L * Lᴴ = 1 := by
    unfold L
    rw [conjTranspose_mul, conjTranspose_conjTranspose, Matrix.mul_assoc,
      ← Matrix.mul_assoc X, xx, Matrix.one_mul, wi]
  have rr : R * Rᴴ = 1 := by
    unfold R
    rw [conjTranspose_mul, conjTranspose_conjTranspose, Matrix.mul_assoc,
      ← Matrix.mul_assoc Yᴴ, yy, Matrix.one_mul, ww]
  have lr : L * Rᴴ = 1 := by
    unfold L R
    rw [conjTranspose_mul, conjTranspose_conjTranspose, Matrix.mul_assoc,
      ← Matrix.mul_assoc X, return_eq, Matrix.mul_assoc W W, ww, Matrix.mul_one, wi]
  have rl := congrArg Matrix.conjTranspose lr
  rw [conjTranspose_mul, conjTranspose_conjTranspose, conjTranspose_one] at rl
  have h : (L-R) * (L-R)ᴴ = 0 := by
    rw [conjTranspose_sub, Matrix.sub_mul, Matrix.mul_sub, Matrix.mul_sub, ll, rr, lr, rl,
      sub_self]
  exact sub_eq_zero.mp (Matrix.self_mul_conjTranspose_eq_zero.mp h)

end


section
variable {ι σ : Type*} [Fintype σ]

/-- Expected insertion on one conditioned lap. The two matrices for
each stage already include the ordered prefix and suffix of the work. -/
def inserts (r : σ → ℝ) (A B : σ → Matrix ι ι ℝ) : Matrix ι ι ℝ :=
  ∑ i, (r i • A i + (1-r i) • B i)

/-- Complementing every medium status leaves each transition probability
unchanged. The two successive endpoint-conditioned laps use complementary
weights. No relation between the two command variations is needed. -/
theorem complementary_insertions (r : σ → ℝ) (A B : σ → Matrix ι ι ℝ) :
    inserts r A B + inserts (fun i => 1-r i) A B = ∑ i, (A i + B i) := by
  unfold inserts
  rw [← Finset.sum_add_distrib]
  apply Finset.sum_congr rfl
  intro i _
  rw [add_add_add_comm, ← add_smul, ← add_smul,
      add_sub_cancel, add_sub_cancel, one_smul, one_smul]

variable [Fintype ι]

/-- Each thermal harmonic of the full clock is determined by the
two-lap response. H is the power W to j-2, including the inverse for the
first harmonic. The statement allows noncommuting perturbations. -/
theorem paired_clock_covector (W H : Matrix ι ι ℝ) (comm : W * H = H * W)
    (r : σ → ℝ) (A B : σ → Matrix ι ι ℝ) :
    trace (H * (W * inserts r A B + inserts (fun i => 1-r i) A B * W)) =
      trace (H * W * (∑ i, (A i + B i))) := by
  rw [← complementary_insertions r A B, Matrix.mul_add, Matrix.mul_add,
      ← Matrix.mul_assoc H W, ← Matrix.mul_assoc H _ W,
      trace_add, trace_add, trace_mul_comm _ W, ← Matrix.mul_assoc W H, comm]

/-- A projection of the intermediate medium is unnecessary. Subtraction of
the two direct contributions exposes the same paired covector using only
the active output at one and two turns. The coefficient d is signed.
The scalar factors on the two cross blocks are included in B and C. -/
theorem active_output_covector (W H Y₁ Y₂ B C : Matrix ι ι ℝ)
    (u d : ℝ) (r : σ → ℝ) (A D : σ → Matrix ι ι ℝ) (comm : W * H = H * W)
    (step : Y₂ = u • (W * Y₁ + Y₁ * W) + (W * B + C * W))
    (bc : B + C = d • (inserts r A D + inserts (fun i => 1-r i) A D)) :
    trace (H * (Y₂ - u • (W * Y₁ + Y₁ * W))) =
      d * trace (H * W * (∑ i, (A i + D i))) := by
  rw [step, add_sub_cancel_left, Matrix.mul_add, trace_add,
      ← Matrix.mul_assoc H W, ← Matrix.mul_assoc H C W, trace_mul_comm _ W,
      ← Matrix.mul_assoc W H, comm, ← trace_add, ← Matrix.mul_add, bc,
      complementary_insertions, Matrix.mul_smul, trace_smul, smul_eq_mul]

/-- One real density response recovers the derivative on its reference.
Here column vectors have one column indexed by Unit. -/
theorem reference_response (v u : Matrix ι Unit ℝ)
    (normal : vᴴ * v = 1) (tangent : uᴴ * v = 0) :
    (u * vᴴ + v * uᴴ) * v = u := by
  rw [Matrix.add_mul, Matrix.mul_assoc, Matrix.mul_assoc v, normal,
      tangent, Matrix.mul_one, Matrix.mul_zero, add_zero]

end

section PaidReturn

open Finset

/-- Joint code weight r and information weight s on a full occupied name of
mass m. The difference is strictly positive unless both calibrations agree. -/
theorem code_gap (m r s : ℝ) (hm : 0 < m) (hr : 0 < r) (hs : m ≤ s) :
    0 ≤ r - m - m * Real.log (r/s) ∧
    (r - m - m * Real.log (r/s) = 0 → r = m ∧ s = m) := by
  have hp := lt_of_lt_of_le hm hs
  have h := Real.log_le_sub_one_of_pos (div_pos hr hm)
  have h₁ : m * Real.log (r/m) ≤ r - m := by
    have h₂ := mul_le_mul_of_nonneg_left h hm.le
    rwa [mul_sub, mul_div_cancel₀ _ hm.ne', mul_one] at h₂
  have h₂ : Real.log (r/s) ≤ Real.log (r/m) := by
    exact Real.strictMonoOn_log.monotoneOn (div_pos hr hp) (div_pos hr hm)
      (div_le_div_of_nonneg_left hr.le hm hs)
  have h₃ := mul_le_mul_of_nonneg_left h₂ hm.le
  constructor
  · linarith
  intro hz
  have eq : r = m := by
    by_contra ne
    have hlt := Real.log_lt_sub_one_of_pos (div_pos hr hm)
      (mt (div_eq_one_iff_eq hm.ne').mp ne)
    have h₄ := mul_lt_mul_of_pos_left hlt hm
    rw [mul_sub, mul_div_cancel₀ _ hm.ne', mul_one] at h₄
    linarith
  refine ⟨eq, ?_⟩
  by_contra ne
  have lt := lt_of_le_of_ne hs (Ne.symm ne)
  have h₄ := Real.strictMonoOn_log (div_pos hr hp) (div_pos hr hm)
    (div_lt_div_of_pos_left hr hm lt)
  have h₅ := mul_lt_mul_of_pos_left h₄ hm
  linarith

/-- One total absolute return on each name suffices. Neither pointwise
calibration nor synchronous intermediate normalization is assumed.
The indices at each stage have been pulled back along the actual bijections. -/
theorem every_occupied_price {T X : Type*} [Fintype T] [Fintype X]
    (μ : X → ℝ) (r s : T → X → ℝ)
    (positive : ∀ x, 0 < μ x) (total : ∑ x, μ x = 1)
    (gross : ∀ t x, 0 < r t x) (prefixCode : ∀ t, ∑ x, r t x ≤ 1)
    (info : ∀ t x, μ x ≤ s t x)
    (returned : ∀ x, (∏ t, r t x / s t x) = 1) :
    ∀ t x, r t x = μ x ∧ s t x = μ x := by
  let d (t : T) (x : X) := r t x - μ x - μ x * Real.log (r t x / s t x)
  have pos : ∀ t x, 0 ≤ d t x :=
    fun t x => (code_gap _ _ _ (positive x) (gross t x) (info t x)).1
  have acc : ∑ t, ∑ x, d t x ≤ 0 := by
    simp only [d, Finset.sum_sub_distrib]
    rw [Finset.sum_comm (f := fun t x => μ x * Real.log (r t x / s t x))]
    have zero : (∑ x, ∑ t, μ x * Real.log (r t x / s t x)) = 0 := by
      apply Finset.sum_eq_zero
      intro x _
      have nz : ∀ t ∈ (univ : Finset T), r t x / s t x ≠ 0 :=
        fun t _ => (div_pos (gross t x) (lt_of_lt_of_le (positive x) (info t x))).ne'
      rw [← Finset.mul_sum, ← Real.log_prod nz, returned, Real.log_one, mul_zero]
    rw [zero, sub_zero, ← Finset.sum_sub_distrib]
    exact Finset.sum_nonpos (fun t _ => by rw [total]; exact sub_nonpos.mpr (prefixCode t))
  have curve : ∀ t ∈ univ, 0 ≤ ∑ x, d t x :=
    fun t _ => Finset.sum_nonneg (fun x _ => pos t x)
  have h := (Finset.sum_eq_zero_iff_of_nonneg curve).mp
    (le_antisymm acc (Finset.sum_nonneg curve))
  intro t x
  have h' := (Finset.sum_eq_zero_iff_of_nonneg (s := (univ : Finset X))
    (fun y _ => pos t y)).mp (h t (mem_univ t)) x (mem_univ x)
  exact (code_gap _ _ _ (positive x) (gross t x) (info t x)).2 h'

end PaidReturn

/-- One permanently answered name pins the absolute scale of a *normalized*
audit. This uses the raw, joined amplitudes on the very same names. -/
theorem anchored_audit {T X : Type*} [Fintype T] [Fintype X]
    (μ : X → ℝ) (r s : T → X → ℝ) (power : T → X → ℝ)
    (positive : ∀ x, 0 < μ x) (total : ∑ x, μ x = 1)
    (gross : ∀ t x, 0 < r t x) (prefixCode : ∀ t, ∑ x, r t x ≤ 1)
    (info : ∀ t x, μ x ≤ s t x) (next : Equiv.Perm T)
    (joined : ∀ t x, power t x = r t x ^ 2 / (s t x * s (next t) x))
    (old : X) (timely : ∀ t, power t old = 1)
    (Z : ℝ) (normalized : ∀ x, μ x * (∏ t, power t x) / Z = μ x) :
    ∀ t x, r t x = μ x ∧ s t x = μ x := by
  have Zne : Z ≠ 0 := by
    intro hz
    have h := normalized old
    rw [hz, div_zero] at h
    exact (positive old).ne h
  have hz : Z = 1 := by
    have h := (div_eq_iff Zne).mp (normalized old)
    simp only [timely, Finset.prod_const_one] at h
    exact (mul_left_cancel₀ (positive old).ne' h.symm)
  apply every_occupied_price μ r s positive total gross prefixCode info
  intro x
  have h : ∏ t, power t x = 1 := by
    have eq := normalized x
    rw [hz, div_one] at eq
    exact mul_left_cancel₀ (positive x).ne' (by rwa [mul_one])
  have hp : 0 < ∏ t, r t x / s t x := by
    exact Finset.prod_pos fun t _ =>
      div_pos (gross t x) (lt_of_lt_of_le (positive x) (info t x))
  have sq : (∏ t, r t x / s t x)^2 = 1 := by
    simp only [joined, Finset.prod_div_distrib, Finset.prod_mul_distrib,
      Finset.prod_pow, Equiv.prod_comp next (fun t => s t x)] at h
    rw [Finset.prod_div_distrib, div_pow, pow_two (∏ t, s t x)]
    exact h
  nlinarith

/-- The two ends need not have the same width. At a birth, distribute
each code weight over its descendants in the original conditional measure.
The observed power here is relative to that conditional measure. -/
theorem growing_return {T X : Type*} [Fintype T] [Fintype X]
    (μ : X → ℝ) (r s u power : T → X → ℝ)
    (positive : ∀ x, 0 < μ x) (total : ∑ x, μ x = 1)
    (gross : ∀ t x, 0 < r t x) (prefixCode : ∀ t, ∑ x, r t x ≤ 1)
    (start : ∀ t x, μ x ≤ s t x) (finish : ∀ t x, μ x ≤ u t x)
    (joint : ∀ t x, power t x = r t x ^ 2 / (s t x * u t x))
    (old : X) (timely : ∀ t, power t old = 1)
    (Z : ℝ) (normalized : ∀ x, μ x * (∏ t, power t x) / Z = μ x) :
    ∀ t x, r t x = μ x ∧ s t x = μ x ∧ u t x = μ x := by
  let m (t : T) (x : X) := Real.sqrt (s t x * u t x)
  have square (t x) : m t x * m t x = s t x * u t x :=
    Real.mul_self_sqrt (mul_nonneg ((positive x).le.trans (start t x))
      ((positive x).le.trans (finish t x)))
  have le (t x) : μ x ≤ m t x := by
    have h := mul_le_mul (start t x) (finish t x)
      (positive x).le ((positive x).le.trans (start t x))
    rw [← square] at h
    have hn : 0 ≤ m t x := Real.sqrt_nonneg _
    nlinarith
  have all := anchored_audit μ r m power positive total gross prefixCode le
    (Equiv.refl T) (fun t x => by rw [joint, Equiv.refl_apply, square])
    old timely Z normalized
  intro t x
  obtain ⟨hr, hm⟩ := all t x
  have h := square t x
  rw [hm] at h
  have h₁ := start t x
  have h₂ := finish t x
  have h₃ := positive x
  refine ⟨hr, le_antisymm ?_ h₁, le_antisymm ?_ h₂⟩
  · exact le_of_mul_le_mul_right
      ((mul_le_mul_of_nonneg_left h₂ (h₃.le.trans h₁)).trans_eq h.symm) h₃
  · exact le_of_mul_le_mul_left
      ((mul_le_mul_of_nonneg_right h₁ (h₃.le.trans h₂)).trans_eq h.symm) h₃

/-- If each verified input goes wholly to one side of the next comparison,
the feedback operator is exactly the projector on the denied old inputs.
There is no isometry or dimension requirement on the hidden columns. -/
theorem forced_contact {X Y : Type*} [Fintype X] [Fintype Y]
    (P R : Matrix X X ℝ) (Q : Matrix Y Y ℝ) (U : Matrix Y X ℝ)
    (measured : (U * P)ᴴ * (U * P) = P)
    (contact : Q * (U * P) = U * P * R)
    (earlier : P * R = R) (self : Rᴴ = R) (once : R * R = R) :
    (Q * (U * P))ᴴ * (Q * (U * P)) = R := by
  rw [contact, Matrix.conjTranspose_mul, self, Matrix.mul_assoc,
    ← Matrix.mul_assoc (U * P)ᴴ, measured, earlier, once]

/-- The last issue has no delayed input. Even a different full completion
with the same delayed-to-delayed transfer has the same output Gram. -/
theorem delayed_gram {X : Type*} [Fintype X] [DecidableEq X]
    (P Q U : Matrix X X ℝ) (complete : U * Uᴴ = 1)
    (pp : P * Pᴴ = P) (qq : Q * Qᴴ = Q) (parts : P + Q = 1) :
    (Q * U * P) * (Q * U * P)ᴴ =
      Q - (Q * U * Q) * (Q * U * Q)ᴴ := by
  have part (A : Matrix X X ℝ) (h : A * Aᴴ = A) :
      (Q * U * A) * (Q * U * A)ᴴ = Q * U * A * (Q * U)ᴴ := by
    rw [Matrix.conjTranspose_mul, ← Matrix.mul_assoc,
      Matrix.mul_assoc (Q * U) A, h]
  rw [eq_sub_iff_add_eq, part P pp, part Q qq, ← Matrix.add_mul, ← Matrix.mul_add,
    parts, Matrix.mul_one, Matrix.conjTranspose_mul, ← Matrix.mul_assoc,
    Matrix.mul_assoc Q U, complete, Matrix.mul_one, qq]

section Complaint
variable {X : Type} [DecidableEq X]

/-- Both possible assertions use the same old equality socket. No restriction
to successful predictions, and the old location of the socket is unchanged. -/
theorem only_correction (old now : Bool) (reply : Bool → Bool)
    (both : ∀ b, (b = old ↔ reply b = now)) (b : Bool) :
    reply b = (b ^^ old ^^ now) := by
  specialize both b
  revert both
  generalize reply b = a
  cases old <;> cases now <;> cases b <;> cases a <;> decide

/-- The premise on each line is the correctness field of VerificationContract.
It may be used with different lines and different catalogues. -/
theorem renewed_claim {R : Type} (record : X → R)
    (left right : R → R → Bool)
    (L : ∀ x y, left (record x) (record y) = decide (x ≠ y))
    (R' : ∀ x y, right (record x) (record y) = decide (x ≠ y))
    (d e : X) (reply : X → Bool → Bool)
    (same : ∀ c b, b = !(left (record c) (record d)) ↔
                    reply c b = !(right (record c) (record e))) (c : X) (b : Bool) :
    reply c b = (b ^^ decide (c = d) ^^ decide (c = e)) := by
  apply only_correction
  simpa only [L, R', ne_eq, decide_not, Bool.not_not] using same c

theorem all_old_claims [Fintype X] (d e : X) (b : Bool) :
    (Finset.univ.filter (fun c : X => (b ^^ decide (c = d) ^^ decide (c = e)) ≠ b)).card =
      if d = e then 0 else 2 := by
  by_cases eq : d = e
  · subst e
    cases b <;> simp
  have both :
      Finset.univ.filter (fun c : X => (b ^^ decide (c = d) ^^ decide (c = e)) ≠ b)
        = {d, e} := by
    ext c
    by_cases h : c = d
    · subst c
      cases b <;> simp [eq]
    by_cases k : c = e
    · subst c
      cases b <;> simp [h]
    cases b <;> simp [h, k]
  rw [both, if_neg eq]
  simp [eq]

/-- An occupied extra bit suffices for an AND, without assuming its starting
value. Apply the first controlled change twice and restore the bit. -/
theorem borrowed_gate (x y u b : Bool) :
    (((u ^^ x) ^^ x), (b ^^ ((u ^^ x) && y) ^^ (u && y))) = (u, b ^^ (x && y)) := by
  cases x <;> cases y <;> cases u <;> cases b <;> decide

/-- The starting value z and the claimed corrections v are both arbitrary.
The measured changes t are used once. -/
theorem checked_displacement {J : Type} (v t z : J → Bool) (b old now : Bool) :
    ((fun j => z j ^^ t j ^^ v j), b ^^ old ^^ now) = (z, b) ↔
      v = t ∧ old = now := by
  have bit (a c d : Bool) : (a ^^ c ^^ d) = a ↔ c = d := by
    cases a <;> cases c <;> cases d <;> decide
  rw [Prod.mk.injEq, bit]
  refine and_congr ?_ Iff.rfl
  constructor
  · intro h
    exact funext fun j => ((bit _ _ _).mp (congrFun h j)).symm
  · rintro rfl
    exact funext fun j => (bit _ _ _).mpr rfl
end Complaint

section Circulation

variable {E : Type}

/-- One label arriving from the previous station. -/
def send (g : ℕ → E → E) (x : E) : ℕ → E
  | 0 => x
  | n + 1 => g n (send g x n)

def advance (g : ℕ → E → E) (n : ℕ) (w : Fin (n+1) → E) : Fin (n+1) → E :=
  Fin.cases (g n (w (Fin.last n))) (fun i => g i.val (w i.castSucc))

theorem whole_round (g : ℕ → E → E) (n : ℕ) (w : Fin (n+1) → E)
    (h : advance g n w = w) (j : Fin (n+1)) : w j = send g (w 0) j.val := by
  induction j using Fin.induction with
  | zero => rfl
  | succ i ih =>
    have step := congrFun h i.succ
    rw [advance, Fin.cases_succ] at step
    change w i.succ = g i.val (send g (w 0) i.val)
    exact step.symm.trans (congrArg (g i.val) ih)

def closedCirculation (g : ℕ → E → E) (n : ℕ) :
    {w : Fin (n+1) → E // advance g n w = w} ≃ {x : E // send g x (n+1) = x} where
  toFun w := ⟨w.val 0, by
    have h := congrFun w.property 0
    rw [advance, Fin.cases_zero, whole_round g n w.val w.property (Fin.last n)] at h
    exact h⟩
  invFun x := ⟨fun i => send g x.val i.val, by
    funext i
    cases i using Fin.cases with
    | zero =>
      rw [advance, Fin.cases_zero]
      exact x.property
    | succ j =>
      rw [advance, Fin.cases_succ]
      rfl⟩
  left_inv w := Subtype.ext (funext fun i => (whole_round g n _ w.property i).symm)
  right_inv x := rfl

/-- Entries into the archive from two consecutive rights to compare
the complete packet. Every possible receiving-side receipt is represented. -/
theorem first_exit_count [Fintype E] [DecidableEq E] (g : ℕ → E → E) (n : ℕ) :
    Fintype.card {p : (Fin (n+1) → E) × (Fin (n+1) → E) //
      p.1 = p.2 ∧ advance g n p.1 ≠ p.2} +
    Fintype.card {x : E // send g x (n+1) = x} =
    Fintype.card E ^ (n+1) := by
  let X := Fin (n+1) → E
  let eqv : {p : X × X // p.1 = p.2 ∧ advance g n p.1 ≠ p.2} ≃
      {w : X // advance g n w ≠ w} :=
    { toFun := fun p => ⟨p.val.1, fun h => p.property.2 (h.trans p.property.1)⟩
      invFun := fun w => ⟨(w.val, w.val), rfl, w.property⟩
      left_inv := fun p => Subtype.ext (Prod.ext rfl p.property.1)
      right_inv := fun _ => rfl }
  rw [Fintype.card_congr eqv, ← Fintype.card_congr (closedCirculation g n)]
  have h := Fintype.card_subtype_compl (fun w : X => advance g n w = w)
  have le := Fintype.card_subtype_le (fun w : X => advance g n w = w)
  rw [h, Nat.sub_add_cancel le, Fintype.card_fun, Fintype.card_fin]
end Circulation

section CountClaims
open Finset

variable {X H V : Type} [Fintype X] [DecidableEq X]
    [Fintype H] [DecidableEq H] [Fintype V] [DecidableEq V]

theorem same_old_claims (d e : X) (b : Bool) :
    (∑ c : X, if (b ^^ decide (c = d) ^^ decide (c = e)) = b then 1 else 0 : ℕ) =
      Fintype.card X - (if d = e then 0 else 2) := by
  have t := card_filter_add_card_filter_not (s := (univ : Finset X))
    (fun c => (b ^^ decide (c = d) ^^ decide (c = e)) = b)
  rw [sum_boole, Nat.cast_id, ← all_old_claims d e b, ← Finset.card_univ, ← t]
  exact (Nat.add_sub_cancel _ _).symm

/-- Cardinality on the *whole* set of claimed and measured changes.
No condition on the assertion returned on a wrong claim is needed. -/
theorem counted_claims (g : ℕ → (V × V × H × Bool × X) → (V × V × H × Bool × X))
    (n : ℕ) (τ : V) (d e : H → X)
    (wrong : ∀ v z h b c, v ≠ τ →
      (send g (v,z,h,b,c) (n+1)).2.1 ≠ z)
    (right : ∀ z h b c, send g (τ,z,h,b,c) (n+1) =
      (τ,z,h,b ^^ decide (c = d h) ^^ decide (c = e h),c)) :
    Fintype.card {x // send g x (n+1) = x} =
      Fintype.card V * (∑ h, 2 * (Fintype.card X - if d h = e h then 0 else 2)) := by
  have a : ∀ v z h b c, (if send g (v,z,h,b,c) (n+1) = (v,z,h,b,c) then 1 else 0 : ℕ) =
      if v = τ then (if (b ^^ decide (c = d h) ^^ decide (c = e h)) = b then 1 else 0) else 0 := by
    intro v z h b c
    by_cases hv : v = τ
    · subst v
      simp only [right, Prod.mk.injEq, and_true, true_and, if_true]
    · have hx : send g (v,z,h,b,c) (n+1) ≠ (v,z,h,b,c) :=
        fun eq => wrong v z h b c hv (congrArg (fun r => r.2.1) eq)
      rw [if_neg hv, if_neg hx]
  rw [Fintype.card_subtype]
  have hsum := Finset.sum_boole (R := ℕ) (fun x => send g x (n+1) = x) univ
  rw [Nat.cast_id] at hsum
  rw [← hsum]
  simp only [Fintype.sum_prod_type, a]
  rw [Finset.sum_eq_single τ]
  · simp only [if_true, same_old_claims, sum_const, card_univ, smul_eq_mul, Fintype.card_bool]
  · intro v _ ne
    simp [ne]
  · simp
end CountClaims

section LostOrders

/-- Twice the oriented result. Reversing the order of the two surviving
moves reverses this sign. All four arguments are old signed counts. -/
def orderDifference (a c d b : Quaternion ℤ) : ℤ :=
  (star b * (c * star a * d - d * star a * c)).re

def oldRows (a c d b : Quaternion ℤ) : Matrix (Fin 4) (Fin 4) ℤ :=
  !![a.re, a.imI, a.imJ, a.imK;
     c.re, c.imI, c.imJ, c.imK;
     d.re, d.imI, d.imJ, d.imK;
     b.re, b.imI, b.imJ, b.imK]

set_option maxHeartbeats 1000000 in
theorem two_old_orders (a c d b : Quaternion ℤ) :
    orderDifference a c d b = 2 * (oldRows a c d b).det := by
  rw [det_succ_row_zero, Fin.sum_univ_four]
  simp only [det_fin_three, submatrix_apply]
  simp [orderDifference, Quaternion.re_mul, Quaternion.imI_mul,
    Quaternion.imJ_mul, Quaternion.imK_mul, oldRows, Fin.succAbove]
  ring

variable {J : Type*}

theorem re_of_old_sum (s : Finset J) (w : J → Quaternion ℤ) :
    (∑ i ∈ s, w i).re = ∑ i ∈ s, (w i).re := by
  classical
  induction s using Finset.induction_on with
  | empty => rw [Finset.sum_empty, Finset.sum_empty]; rfl
  | insert i s h ih =>
    rw [Finset.sum_insert h, Finset.sum_insert h, Quaternion.re_add, ih]

/-- No frequencies or equal weights assumed. Each holder can have its
own address set. Multiplicities are represented by repeated values. -/
theorem all_issued_orders {I K L : Type*} [Fintype I] [Fintype J] [Fintype K] [Fintype L]
    (a : I → Quaternion ℤ) (c : J → Quaternion ℤ)
    (d : K → Quaternion ℤ) (b : L → Quaternion ℤ) :
    (∑ i, ∑ j, ∑ k, ∑ l, orderDifference (a i) (c j) (d k) (b l)) =
      2 * (oldRows (∑ i, a i) (∑ j, c j) (∑ k, d k) (∑ l, b l)).det := by
  have ha (u v w : Quaternion ℤ) :
      orderDifference (∑ i, a i) u v w = ∑ i, orderDifference (a i) u v w := by
    simp only [orderDifference, star_sum, Finset.mul_sum, Finset.sum_mul, mul_sub,
      Quaternion.re_sub, re_of_old_sum, Finset.sum_sub_distrib]
  have hc (u v w : Quaternion ℤ) :
      orderDifference u (∑ j, c j) v w = ∑ j, orderDifference u (c j) v w := by
    simp only [orderDifference, Finset.mul_sum, Finset.sum_mul, mul_sub,
      Quaternion.re_sub, re_of_old_sum, Finset.sum_sub_distrib]
  have hd (u v w : Quaternion ℤ) :
      orderDifference u v (∑ k, d k) w = ∑ k, orderDifference u v (d k) w := by
    simp only [orderDifference, Finset.mul_sum, Finset.sum_mul, mul_sub,
      Quaternion.re_sub, re_of_old_sum, Finset.sum_sub_distrib]
  have hb (u v w : Quaternion ℤ) :
      orderDifference u v w (∑ l, b l) = ∑ l, orderDifference u v w (b l) := by
    simp only [orderDifference, star_sum, Finset.sum_mul, re_of_old_sum]
  rw [← two_old_orders, ha]
  simp_rw [hc, hd, hb]

local instance : DecidableEq (Quaternion ℤ) := fun x y =>
  decidable_of_iff (x.re = y.re ∧ x.imI = y.imI ∧ x.imJ = y.imJ ∧ x.imK = y.imK)
    QuaternionAlgebra.ext_iff.symm

def issuedSign : Fin 8 → Quaternion ℤ :=
  ![⟨1,0,0,0⟩, ⟨0,0,1,0⟩, ⟨0,0,0,1⟩, ⟨0,1,0,0⟩,
    ⟨-1,0,0,0⟩, ⟨0,0,-1,0⟩, ⟨0,0,0,-1⟩, ⟨0,-1,0,0⟩]

set_option maxHeartbeats 900000 in
theorem on_old_pair : ∀ i j : Fin 8,
    (star (issuedSign i) * issuedSign j).re =
      (if issuedSign i = issuedSign j then 1 else 0) -
      (if -issuedSign i = issuedSign j then 1 else 0) := by decide

theorem old_inverse : ∀ i : Fin 8, (star (issuedSign i) * issuedSign i = 1) ∧
    ∃ j : Fin 8, star (issuedSign i) = issuedSign j := by decide

set_option maxHeartbeats 1500000 in
theorem old_product : ∀ i j : Fin 8,
    (∃ k : Fin 8, issuedSign i * issuedSign j = issuedSign k) ∧
    (issuedSign j * issuedSign i = issuedSign i * issuedSign j ∨
     issuedSign j * issuedSign i = -(issuedSign i * issuedSign j)) := by decide

theorem actual_pair (i j k : Fin 8) :
    ∃ r : Fin 8,
      issuedSign j * star (issuedSign i) * issuedSign k = issuedSign r ∧
        (issuedSign k * star (issuedSign i) * issuedSign j = issuedSign r ∨
         issuedSign k * star (issuedSign i) * issuedSign j = -issuedSign r) := by
  obtain ⟨unit, l, hl⟩ := old_inverse i
  obtain ⟨x, hx⟩ := (old_product j l).1
  obtain ⟨y, hy⟩ := (old_product k l).1
  rw [← hl] at hx hy
  obtain ⟨r, hr⟩ := (old_product x k).1
  have perm := (old_product x y).2
  rw [hx, hy, hr]
  refine ⟨r, rfl, ?_⟩
  have h₁ : issuedSign x * issuedSign i = issuedSign j := by
    rw [← hx, mul_assoc, unit, mul_one]
  have h₂ : issuedSign y * issuedSign i = issuedSign k := by
    rw [← hy, mul_assoc, unit, mul_one]
  rcases perm with p | p
  · exact Or.inl (by rw [← h₁, ← mul_assoc, p, mul_assoc, h₂, hr])
  · exact Or.inr (by rw [← h₁, ← mul_assoc, p, neg_mul, mul_assoc, h₂, hr])

def oldMatch (a c d b : Quaternion ℤ) : ℤ :=
  let u := c * star a * d
  let v := d * star a * c
  if u = v then 0 else (if b = u then 1 else 0) - (if -b = u then 1 else 0)

theorem match_is_order (i j k l : Fin 8) :
    orderDifference (issuedSign i) (issuedSign j) (issuedSign k) (issuedSign l) =
      2 * oldMatch (issuedSign i) (issuedSign j) (issuedSign k) (issuedSign l) := by
  obtain ⟨r, first, second⟩ := actual_pair i j k
  unfold orderDifference oldMatch
  dsimp only
  rw [first]
  by_cases heq : issuedSign r = issuedSign k * star (issuedSign i) * issuedSign j
  · rw [if_pos heq, heq, sub_self, mul_zero, mul_zero]
    rfl
  · have h := second.resolve_left (Ne.symm heq)
    rw [if_neg heq, h, sub_neg_eq_add, mul_add, Quaternion.re_add, on_old_pair, two_mul]

theorem price_determinant {I J K L : Type*} [Fintype I] [Fintype J] [Fintype K] [Fintype L]
    (a : I → Fin 8) (c : J → Fin 8) (d : K → Fin 8) (b : L → Fin 8) :
    (∑ i, ∑ j, ∑ k, ∑ l,
      oldMatch (issuedSign (a i)) (issuedSign (c j)) (issuedSign (d k)) (issuedSign (b l))) =
      (oldRows (∑ i, issuedSign (a i)) (∑ j, issuedSign (c j))
        (∑ k, issuedSign (d k)) (∑ l, issuedSign (b l))).det := by
  have h := all_issued_orders (fun i => issuedSign (a i)) (fun j => issuedSign (c j))
    (fun k => issuedSign (d k)) (fun l => issuedSign (b l))
  simp only [match_is_order, ← Finset.mul_sum] at h
  exact mul_left_cancel₀ (by decide : (2 : ℤ) ≠ 0) h

end LostOrders

section RegisteredComparison

open Finset

section Logical

variable {E J R : Type*} [DecidableEq J]

/-- Equality of an early record, seen through local coincidence bits.
Three old names suffice. A legal comparison of just two names would
also admit a parity quotient that detects every one-site change. -/
theorem one_slot_forces_all (recall : (J → E) → R)
    (locality : ∀ a b u v : J → E, (∀ i, a i = b i ↔ u i = v i) →
      (recall a = recall b ↔ recall u = recall v))
    (third : ∀ x y : E, ∃ z : E, z ≠ x ∧ z ≠ y)
    (seen : ∀ j : J, ∃ a b : J → E, recall a ≠ recall b ∧ ∀ k, k ≠ j → a k = b k) :
    Function.Injective recall := by
  intro a b hab
  funext j
  by_contra h
  obtain ⟨c,hca,hcb⟩ := third (a j) (b j)
  let w := Function.update b j c
  have wj : w j = c := Function.update_self _ _ _
  have wk : ∀ k, k ≠ j → w k = b k := fun _ hk => Function.update_of_ne hk _ _
  have haw : recall a = recall w := by
    apply (locality a b a w ?_).mp hab
    intro k
    by_cases hk : k = j
    · subst k
      simp [wj, h, Ne.symm hca]
    · rw [wk k hk]
  obtain ⟨u,v,huv,e⟩ := seen j
  have hne : u j ≠ v j := by
    intro hu
    apply huv
    congr 1
    funext k
    by_cases hk : k = j
    · rwa [hk]
    exact e k hk
  apply huv
  apply (locality w b u v ?_).mp (haw.symm.trans hab)
  intro k
  by_cases hk : k = j
  · subst k
    simp [wj,hcb,hne]
  · simp only [wk k hk, e k hk]

/-- Correct at a single independent full-support preparation implies
correct at every pair of occupied names. -/
theorem paid_floor {X : Type*} [Fintype X] (μ u v : X → ℝ)
    (pos : ∀ i, 0 < μ i) (higher : ∀ i, u i ≤ v i)
    (same : ∑ i, μ i * v i = ∑ i, μ i * u i) : u = v := by
  funext i
  by_contra hn
  have lt := Finset.sum_lt_sum
    (s := Finset.univ)
    (f := fun j => μ j * u j) (g := fun j => μ j * v j)
    (fun j _ => mul_le_mul_of_nonneg_left (higher j) (pos j).le)
    ⟨i, mem_univ i, mul_lt_mul_of_pos_left ((higher i).lt_of_ne hn) (pos i)⟩
  exact lt.ne same.symm

end Logical

section Cyclic

variable {E : Type*} [Fintype E] [DecidableEq E]

def oneName (g : Equiv.Perm E) : Matrix E E ℝ :=
  fun i j => if g i = j then 1 else 0

def hits (a : Bool) : Matrix E E ℝ :=
  if a then 1 else Matrix.of (fun _ _ => (1 : ℝ)) - 1

def sg (a : Bool) : ℝ := if a then 1 else -1

omit [Fintype E] in
theorem hit_entry (a : Bool) (i j : E) :
    hits a i j = if decide (i = j) = a then 1 else 0 := by
  cases a <;> by_cases eq : i = j <;> simp [hits,eq,Matrix.one_apply]

theorem send_left (g : Equiv.Perm E) (B : Matrix E E ℝ) (i j : E) :
    (oneName g * B) i j = B (g i) j := by
  simp [Matrix.mul_apply,oneName]

theorem send_right (g : Equiv.Perm E) (B : Matrix E E ℝ) (i j : E) :
    (B * oneName g) i j = B i (g.symm j) := by
  simp [Matrix.mul_apply,oneName,Equiv.apply_eq_iff_eq_symm_apply]

theorem send_seq (g h : Equiv.Perm E) :
    oneName g * oneName h = oneName (g.trans h) := by
  ext i j
  rw [send_left]
  rfl

theorem send_hit (g : Equiv.Perm E) (a : Bool) :
    oneName g * hits a = hits a * oneName g := by
  ext i j
  rw [send_left,send_right,hit_entry,hit_entry]
  simp only [Equiv.apply_eq_iff_eq_symm_apply]

theorem send_mass (d : E → ℝ) (g : Equiv.Perm E) (hg : ∀ i, d (g i) = d i) :
    oneName g * diagonal d = diagonal d * oneName g := by
  ext i j
  rw [send_left,send_right,Matrix.diagonal_apply,Matrix.diagonal_apply]
  simp only [Equiv.apply_eq_iff_eq_symm_apply,hg]

theorem hit_sub (g h : Equiv.Perm E) (a : Bool) :
    hits a * (oneName g - oneName h) = sg a • (oneName g - oneName h) := by
  cases a
  · simp only [hits,sg,Bool.false_eq_true,ite_false,Matrix.sub_mul,Matrix.one_mul,
       neg_smul,one_smul]
    rw [Matrix.mul_sub, show Matrix.of (fun _ _ : E => (1 : ℝ)) * oneName g =
      Matrix.of (fun _ _ : E => (1 : ℝ)) * oneName h from by
        ext i j; rw [send_right, send_right]; rfl]
    abel
  · simp [hits,sg]

theorem mass_sub (d : E → ℝ) (w : ℝ) (g h : Equiv.Perm E)
    (live : ∀ i, g i ≠ h i → d i = w) :
    diagonal d * (oneName g - oneName h) = w • (oneName g - oneName h) := by
  ext i j
  rw [diagonal_mul, Matrix.smul_apply, Matrix.sub_apply,smul_eq_mul]
  by_cases e : g i = h i
  · simp [oneName,e]
  · rw [live i e]


/-- In one lap the two comparisons in a slot share the old B name.
Each packet has its own permutation. -/
def turn (d : E → ℝ) (a b : Bool) : Matrix E E ℝ :=
  diagonal d * (hits a * (diagonal d * hits b))

theorem turn_comm (d : E → ℝ) (a b : Bool) (g : Equiv.Perm E)
    (hg : ∀ i, d (g i) = d i) :
    oneName g * turn d a b = turn d a b * oneName g := by
  unfold turn
  rw [← Matrix.mul_assoc, send_mass d g hg, Matrix.mul_assoc, ← Matrix.mul_assoc (oneName g),
      send_hit, Matrix.mul_assoc, ← Matrix.mul_assoc (oneName g), send_mass d g hg,
      Matrix.mul_assoc, send_hit]
  simp only [Matrix.mul_assoc]

theorem turn_sub (d : E → ℝ) (w : ℝ) (g h : Equiv.Perm E)
    (live : ∀ i, g i ≠ h i → d i = w) (a b : Bool) :
    turn d a b * (oneName g - oneName h) =
      (w * (sg a * (w * sg b))) • (oneName g - oneName h) := by
  simp only [turn,Matrix.mul_assoc,hit_sub,Matrix.mul_smul,mass_sub d w g h live,smul_smul]
  congr 1
  ring

abbrev Mark (Y : Type*) := Bool × Bool × Equiv.Perm Y

def group : List (Mark E) → Equiv.Perm E
  | [] => Equiv.refl E
  | u :: us => u.2.2.trans (group us)

def chron (d : E → ℝ) : List (Mark E) → Matrix E E ℝ
  | [] => 1
  | u :: us => turn d u.1 u.2.1 * (oneName u.2.2 * chron d us)

def paths (d : E → ℝ) : List (Bool × Bool) → Matrix E E ℝ
  | [] => 1
  | u :: us => turn d u.1 u.2 * paths d us

def signs (w : ℝ) : List (Bool × Bool) → ℝ
  | [] => 1
  | u :: us => (w * (sg u.1 * (w * sg u.2))) * signs w us

theorem send_paths (d : E → ℝ) (g : Equiv.Perm E) (hg : ∀ i, d (g i) = d i)
    (us : List (Bool × Bool)) : oneName g * paths d us = paths d us * oneName g := by
  induction us with
  | nil => simp [paths]
  | cons u us ih =>
    rw [paths, ← Matrix.mul_assoc, turn_comm d _ _ g hg, Matrix.mul_assoc, ih, Matrix.mul_assoc]

def pairs (us : List (Mark E)) := us.map (fun v => (v.1, v.2.1))

theorem separate (d : E → ℝ) (us : List (Mark E))
    (paid : ∀ u ∈ us, ∀ i, d (u.2.2 i) = d i) :
    chron d us = paths d (pairs us) * oneName (group us) := by
  induction us with
  | nil =>
    simp only [chron,pairs,List.map_nil,paths,group,Matrix.one_mul]
    ext i j
    simp [oneName, Matrix.one_apply]
  | cons u us ih =>
    have p : ∀ i, d (u.2.2 i) = d i := paid u (List.mem_cons_self ..)
    have r : ∀ v ∈ us, ∀ i, d (v.2.2 i) = d i :=
      fun v hv => paid v (List.mem_cons_of_mem _ hv)
    change turn d u.1 u.2.1 * (oneName u.2.2 * chron d us) =
      (turn d u.1 u.2.1 * paths d (pairs us)) * oneName (u.2.2.trans (group us))
    rw [ih r, ← Matrix.mul_assoc (oneName u.2.2), send_paths d _ p, ← send_seq]
    simp only [Matrix.mul_assoc]

theorem path_sub (d : E → ℝ) (w : ℝ) (g h : Equiv.Perm E)
    (live : ∀ i, g i ≠ h i → d i = w) (us : List (Bool × Bool)) :
    paths d us * (oneName g - oneName h) =
      signs w us • (oneName g - oneName h) := by
  induction us with
  | nil => simp [paths, signs]
  | cons u us ih =>
    rw [paths, signs, Matrix.mul_assoc, ih, Matrix.mul_smul, turn_sub d w g h live, smul_smul,
      mul_comm (signs w us)]

def fixed (g : Equiv.Perm E) : ℝ := ∑ i, if g i = i then (1 : ℝ) else 0

/-- Includes every inactive and malformed name with its own weight.
Use d = 1 for counts and d = the actual single-packet weights for masses. -/
theorem same_lap (d : E → ℝ) (w : ℝ) (us vs : List (Mark E))
    (paid : ∀ u ∈ us, ∀ i, d (u.2.2 i) = d i)
    (paid' : ∀ v ∈ vs, ∀ i, d (v.2.2 i) = d i)
    (questions : pairs us = pairs vs)
    (live : ∀ i, group us i ≠ group vs i → d i = w) :
    (chron d us).trace - (chron d vs).trace =
      signs w (pairs us) * (fixed (group us) - fixed (group vs)) := by
  rw [separate d us paid, separate d vs paid', ← questions,
    ← Matrix.trace_sub, ← Matrix.mul_sub, path_sub d w _ _ live, Matrix.trace_smul,
    Matrix.trace_sub,smul_eq_mul]
  simp [Matrix.trace, Matrix.diag,oneName, fixed]

theorem comparison_loss {X : Type*} [Fintype X] (f wt s : X → ℝ) (k : ℝ)
    (zero : ∑ x, s x = 0) :
    ∑ x, ∑ y, f x * (1 - f y) * (wt x * wt y + k * s x * s y) =
      (∑ x, f x * wt x) * ((∑ x, wt x) - (∑ x, f x * wt x)) -
      k * (∑ x, f x * s x)^2 := by
  calc
    _ = (∑ x, f x * wt x) * (∑ y, (1 - f y) * wt y) +
        k * (∑ x, f x * s x) * (∑ y, (1 - f y) * s y) := by
      rw [Finset.mul_sum (a := k), Finset.sum_mul, Finset.sum_mul]
      simp only [Finset.mul_sum, ← Finset.sum_add_distrib]
      apply Finset.sum_congr rfl
      intro x _
      apply Finset.sum_congr rfl
      intro y _
      ring
    _ = _ := by
      simp only [sub_mul,one_mul,Finset.sum_sub_distrib,zero]
      ring


end Cyclic

/-- One occupied slot is saturated by equal inputs, even if all separate
old labels are only inspected later. The decoding premise concerns the
whole available input to the late computation, including any side data. -/
theorem occupied_capacity {X Z : Type*} [Fintype X] [Fintype Z]
    (ok : X → X → Prop) (slot : X → X → Z)
    (refl : ∀ i, ok i i)
    (keep : ∀ i j k l, ok i j → ok k l → slot i j = slot k l → i = k ∧ j = l)
    (cap : Fintype.card Z ≤ Fintype.card X) :
    ∀ i j, ok i j ↔ i = j := by
  have inj : Function.Injective (fun i => slot i i) :=
    fun i j e => (keep i i j j (refl i) (refl j) e).1
  have card := le_antisymm (Fintype.card_le_of_injective _ inj) cap
  have sur := (Fintype.bijective_iff_injective_and_card
    (fun i => slot i i)).mpr ⟨inj,card⟩
  intro i j
  refine ⟨fun h => ?_, fun e => e ▸ refl i⟩
  obtain ⟨k,hk⟩ := sur.2 (slot i j)
  obtain ⟨hi,hj⟩ := keep k k i j (refl k) h hk
  exact hi.symm.trans hj

/-- If an actual later complete registration factors through the early
one alone, then literal early comparison follows, whatever its encoding. -/
theorem reusable_name {X Z Y : Type*} (name : X → Z) (step : Z → Y)
    (remember : Function.Injective (step ∘ name)) :
    ∀ a b, name a = name b ↔ a = b :=
  fun _ _ => ⟨fun h => remember (congrArg step h), congrArg name⟩

section Receipt

variable {E X : Type*} [Fintype E] [DecidableEq X]

def aliases (q : E → X) (i : E) : ℝ := ∑ j, if q i = q j then (1 : ℝ) else 0

def matching (q : E → X) : Matrix E E ℝ := fun i j => if q i = q j then 1 else 0

theorem matching_power [DecidableEq E] (q : E → X) (n : ℕ) (i j : E) :
    (matching q ^ (n+1)) i j = if q i = q j then (aliases q i)^n else 0 := by
  induction n generalizing j with
  | zero => simp [matching]
  | succ n ih =>
    rw [pow_succ, Matrix.mul_apply]
    simp only [ih]
    by_cases e : q i = q j
    · rw [if_pos e,pow_succ]
      unfold aliases
      rw [Finset.mul_sum]
      apply Finset.sum_congr rfl
      intro k _
      by_cases u : q i = q k
      · simp only [matching, if_pos u, if_pos (u.symm.trans e)]
      · simp [u]
    · rw [if_neg e]
      apply Finset.sum_eq_zero
      intro k _
      by_cases u : q i = q k
      · simp [matching,show q k ≠ q j by exact fun v => e (u.trans v)]
      · simp [u]

/-- After identifying the slots in the transported frame. The right
factor is the true return and the two adjacent tests each supply one
factor of the same relation. -/
theorem active_moment [DecidableEq E] (q : E → X) (g : Equiv.Perm E)
    (n : ℕ) :
    Matrix.trace ((matching q * (matching q)ᵀ)^(n+1) * oneName g) =
      ∑ i, if q (g i) = q i then (aliases q (g i))^(2*n+1) else 0 := by
  have tr : (matching q)ᵀ = matching q := by
    ext i j
    simp [matching,eq_comm]
  rw [tr,← pow_two,← pow_mul, show 2*(n+1)=2*n+1+1 by omega, Matrix.trace_mul_comm]
  unfold Matrix.trace
  apply Finset.sum_congr rfl
  intro i _
  simp only [Matrix.diag_apply,send_left,matching_power]

theorem active_moment_faithful [DecidableEq E] (q : E → X) (g : Equiv.Perm E)
    (n : ℕ) (faithful : ∀ i, q (g i) = q i → g i = i) :
    Matrix.trace ((matching q * (matching q)ᵀ)^(n+1) * oneName g) =
      ∑ i, if g i = i then (aliases q i)^(2*n+1) else 0 := by
  rw [active_moment]
  apply Finset.sum_congr rfl
  intro i _
  by_cases e : g i = i
  · simp [e]
  · simp [e, mt (faithful i) e]

/-- For fixed context, a permutation of the actual occupied packet
labels taking each equivalence to the other transports every multiplicity. -/
theorem aliases_exchange (q : E → X) (swap : Equiv.Perm E)
    (pairs : ∀ i j, q (swap i) = q (swap j) ↔ q i = q j) (i : E) :
    aliases q (swap i) = aliases q i := by
  unfold aliases
  rw [← Equiv.sum_comp swap (fun j => if q (swap i) = q j then (1 : ℝ) else 0)]
  simp only [pairs]

end Receipt

/-- Chronological implementation of two necessary terms on pre-filled bits.
The second and third components are returned scratch registers. -/
def serviceFour (a u v b h k s : Bool) : Bool × Bool × Bool × Bool :=
  let s1 := s ^^ (a && h)
  let b1 := b ^^ (a && k)
  let h1 := h ^^ v
  let k1 := k ^^ u
  (b1 ^^ (a && k1), h1 ^^ v, k1 ^^ u, s1 ^^ (a && h1))

theorem service_word_four :
    ∀ a u v b h k s, serviceFour a u v b h k s =
      (b ^^ (a && u), h, k, s ^^ (a && v)) := by decide

def directService (a base u v t b h k s : Bool) : Bool × Bool × Bool × Bool :=
  let (br,hr,kr,sr) := serviceFour a u v b h k s
  let bs := br ^^ (sr && t)
  let sr' := sr ^^ (a && hr)
  let hr' := hr ^^ v
  let sr'' := sr' ^^ (a && hr')
  let hr'' := hr' ^^ v
  ((bs ^^ (sr'' && t)) ^^ base, hr'', kr, sr'')

theorem service_word_all (a base u v t b h k s : Bool) :
    directService a base u v t b h k s =
      (b ^^ (base ^^ (a && (u ^^ (t && v)))), h, k, s) := by
  unfold directService
  rw [service_word_four]
  cases a <;> cases v <;> cases t <;> simp <;>
    cases b <;> cases h <;> cases u <;> cases base <;> cases s <;> rfl

/-- A disturbance of h and/or k at the first contact must be cancelled
at the second. Besides their return, check the actual s and b bits. -/
def surviveTwo (a vh vk loss : Bool) : ℤ :=
  4 * ∑ p : Bool, ∑ q : Bool,
    if p = q ∧ (a && (p && vh)) = false ∧ (a && (p && vk)) = loss then 1 else 0

theorem service_gain (a vh vk : Bool) :
    surviveTwo a vh vk false - surviveTwo a vh vk true =
      if a && vh then 4 else if a && vk then 0 else 8 := by
  cases a <;> cases vh <;> cases vk <;> decide


section Growing

variable {X Y : Type*} [Fintype X] [Fintype Y] [DecidableEq X] [DecidableEq Y]

/-- The open shift alone lacks precisely the incoming birth complement.
There is no need to choose an auxiliary rotation of those inputs. -/
theorem open_incoming (P Q : Matrix X X ℝ) (S : Matrix Y X ℝ) (W : Matrix Y Y ℝ)
    (pp : P * Pᴴ = P) (qq : Q * Qᴴ = Q) (ww : W * Wᴴ = W) (parts : P + Q = 1) :
    W - (W * S * Q) * (W * S * Q)ᴴ =
      (W * S * P) * (W * S * P)ᴴ + W * (1 - S * Sᴴ) * Wᴴ := by
  have part (A : Matrix X X ℝ) (h : A * Aᴴ = A) :
      (W * S * A) * (W * S * A)ᴴ = W * S * A * (W * S)ᴴ := by
    rw [Matrix.conjTranspose_mul, ← Matrix.mul_assoc,
      Matrix.mul_assoc (W * S) A, h]
  have joined : (W * S * P) * (W * S * P)ᴴ + (W * S * Q) * (W * S * Q)ᴴ =
      W * (S * Sᴴ) * Wᴴ := by
    rw [part P pp,part Q qq,← Matrix.add_mul,← Matrix.mul_add,parts,Matrix.mul_one,
      Matrix.conjTranspose_mul]
    simp only [Matrix.mul_assoc]
  rw [Matrix.mul_sub,Matrix.mul_one,Matrix.sub_mul,ww,← joined]
  abel

/-- The input and output maps at the handoff need not coincide on the
last active input. Each operator is compared in its own space. -/
theorem paid_handoff (p q u : Matrix X X ℝ) (P Q U : Matrix Y Y ℝ)
    (T I : Matrix Y X ℝ)
    (left : Uᴴ * U = 1) (right : u * uᴴ = 1)
    (p₀ : pᴴ = p) (p₁ : Pᴴ = P) (q₀ : qᴴ = q) (q₁ : Qᴴ = Q)
    (move : U * T = I * u) (active : P * T = T * p) (delayed : Q * I = I * q) :
    let c := q * u * p
    let C := Q * U * P
    C * T = I * c ∧ Cᴴ * I = T * cᴴ ∧
    (Cᴴ * C) * T = T * (cᴴ * c) ∧ (C * Cᴴ) * I = I * (c * cᴴ) := by
  have backward : Uᴴ * I = T * uᴴ := by
    calc
      _ = Uᴴ * (I * (u * uᴴ)) := by rw [right,Matrix.mul_one]
      _ = _ := by
        rw [← Matrix.mul_assoc I, ← move, ← Matrix.mul_assoc,
            ← Matrix.mul_assoc, left, Matrix.one_mul]
  have f : Q * U * P * T = I * (q * u * p) := by
    rw [Matrix.mul_assoc, active, ← Matrix.mul_assoc,
        Matrix.mul_assoc Q U, move, ← Matrix.mul_assoc Q I, delayed]
    simp only [Matrix.mul_assoc]
  have h : (Q * U * P)ᴴ * I = T * (q * u * p)ᴴ := by
    simp only [Matrix.conjTranspose_mul,p₀,p₁,q₀,q₁, Matrix.mul_assoc]
    rw [delayed, ← Matrix.mul_assoc Uᴴ,backward, ← Matrix.mul_assoc,
      ← Matrix.mul_assoc,active]
    simp only [Matrix.mul_assoc]
  refine ⟨f,h,?_,?_⟩
  · rw [Matrix.mul_assoc,f,← Matrix.mul_assoc,h,Matrix.mul_assoc]
  · rw [Matrix.mul_assoc,h,← Matrix.mul_assoc,f,Matrix.mul_assoc]

end Growing


section
/-- Valid pairs occupy at most four sevenths of even the largest
permitted one-slot readout on the full four-letter alphabet. -/
theorem valid_port_ratio (v e : ℝ) (hv : 4 ≤ v) (he : e ≤ v ^ 2 - v) :
    v + e ≤ 4 / 7 * (v ^ 2 + e) := by
  nlinarith [mul_nonneg (sub_nonneg.mpr hv) (show 0 ≤ v by linarith)]

/-- Gain in valid rank for nested product projections. All old invalid
labels remain present in the rank on the right hand side. -/
theorem valid_rank_gain (v : ℝ) (hv : 4 ≤ v) (l : List (ℝ × ℝ))
    (h : ∀ t ∈ l, 0 ≤ t.1 ∧ t.1 ≤ t.2 ∧ t.2 ≤ v^2 - v) :
    let C := fun a : ℝ × ℝ => v + a.1
    let D := fun a : ℝ × ℝ => v + a.2
    let A := fun a : ℝ × ℝ => v^2 + a.1
    let B := fun a : ℝ × ℝ => v^2 + a.2
    (l.map C).prod ≤ (4/7 : ℝ)^l.length * (l.map A).prod ∧
    (l.map A).prod ≤ (l.map B).prod ∧
    0 ≤ (l.map A).prod ∧
    ((4/7 : ℝ) * ((l.map D).prod - (l.map C).prod) ≤
      (4/7 : ℝ)^l.length * ((l.map B).prod - (l.map A).prod)) := by
  dsimp only
  induction l with
  | nil => simp
  | cons t l ih =>
    have ht := h t (List.mem_cons_self ..)
    obtain ⟨hc, hab, ha, hg⟩ := ih (fun u hu => h u (List.mem_cons_of_mem _ hu))
    have ca := valid_port_ratio v t.1 hv (ht.2.1.trans ht.2.2)
    have db := valid_port_ratio v t.2 hv ht.2.2
    have pn : 0 ≤ (4/7 : ℝ)^l.length := by positivity
    have cn : 0 ≤ v + t.1 := by linarith [ht.1]
    have dn : 0 ≤ v + t.2 := by linarith [ht.1, ht.2.1]
    have an : 0 ≤ v^2 + t.1 := add_nonneg (sq_nonneg _) ht.1
    have ab : v^2 + t.1 ≤ v^2 + t.2 := by linarith [ht.2.1]
    simp only [List.map_cons, List.prod_cons, List.length_cons, pow_succ (4/7 : ℝ) l.length]
    refine ⟨?_, mul_le_mul ab hab ha (an.trans ab),mul_nonneg an ha,?_⟩
    · have g := (mul_le_mul_of_nonneg_left hc cn).trans
        (mul_le_mul_of_nonneg_right ca (mul_nonneg pn ha))
      linarith only [g]
    · have h₁ := mul_le_mul_of_nonneg_left hg dn
      have h₂ := mul_le_mul_of_nonneg_right db (mul_nonneg pn (sub_nonneg.mpr hab))
      have h₃ := mul_le_mul_of_nonneg_left hc
        (mul_nonneg (show (0:ℝ) ≤ 4/7 by norm_num) (sub_nonneg.mpr ht.2.1))
      linarith only [h₁, h₂, h₃]

/-- The saving on the two ends already includes their whole logarithmic
feedback and the shorter initial loss. -/
theorem strict_full_gap (t R j H : ℝ) (ht : 4 ≤ t) (hr : 0 ≤ R)
    (hp : 0 ≤ j) (bound : 49*H ≤ 32*j*R) :
    (19/196 : ℝ)*t*j*R ≤ (t-1)*j*R-t*H := by
  linarith only [mul_le_mul_of_nonneg_left bound (show 0 ≤ t by linarith),
    mul_nonneg (sub_nonneg.mpr ht) (mul_nonneg hp hr)]

/-- A single rotation at a lost input can decrease the price even if
the adverse direction reappears in the following loss. -/
theorem strict_rotation (z s : ℝ) (hz : 0 < z) (hs : 0 < s) (hu : s < 1) :
    1-z < (1-z*s)*(1-z*(1-s)) := by
  have h := mul_pos (mul_pos (sq_pos_of_pos hz) hs) (sub_pos.mpr hu)
  linarith only [h]

end


section
variable {I E : Type*} [Fintype I]

/-- A visible refusal needs a refused local contact, and any local refusal
prevents joint use. Nothing here assumes a product distribution. -/
theorem isolated_to_joint
    (fail : (I → E) → (I → E) → ℝ)
    (part : I → (I → E) → (I → E) → ℝ)
    (locality : ∀ i a b c d, a i = c i → b i = d i → part i a b = part i c d)
    (mono : ∀ i a b, part i a b ≤ fail a b)
    (cover : ∀ a b, fail a b ≤ ∑ i, part i a b)
    (bounded : ∀ a b, fail a b ≤ 1)
    (same : ∀ a, fail a a = 0)
    (isolated : ∀ i a b, a i ≠ b i → (∀ j, j ≠ i → a j = b j) → fail a b = 1)
    (a b : I → E) :
    (a = b → fail a b = 0) ∧ (a ≠ b → fail a b = 1) := by
  refine ⟨fun h => h ▸ same _, ?_⟩
  intro h
  classical
  obtain ⟨i,hi⟩ : ∃ i, a i ≠ b i := by
    by_contra! hn
    exact h (funext hn)
  let c := Function.update a i (b i)
  have ci : c i = b i := by simp [c]
  have cj : ∀ j, j ≠ i → a j = c j := by
    intro j hj
    simp [c,hj]
  have one : fail a c = 1 := isolated i a c (ci.symm ▸ hi : a i ≠ c i) cj
  have u := cover a c
  have other : ∀ j ∈ Finset.univ.erase i, part j a c ≤ 0 := by
    intro j hj
    rw [locality j a c a a rfl (cj j (Finset.mem_erase.mp hj).1).symm,← same a]
    exact mono j a a
  have s := Finset.sum_nonpos other
  rw [← Finset.add_sum_erase _ _ (Finset.mem_univ i),
      locality i a c a b rfl ci,one] at u
  exact le_antisymm (bounded a b) (by linarith [mono i a b])

/-- If the lowest-weight-error sector is empty, a spare unread bit would
already contribute a strictly positive first-order coefficient. -/
theorem paid_read_width (s k e : ℕ)
    (degree_one : s = e + (k+s)) : k = 0 := by
  omega

omit [Fintype I] in
/-- The global verifier can pair old labels without erasing the physical
letters. A local witness suffices to exclude every proper sublist. -/
theorem whole_sublist {X : Type*} (inv : (I → X) → (I → X))
    (active : (I → X) → Prop)
    (all : ∀ x, active x → ∀ i, inv x i ≠ x i)
    (a b : I → X) (i : I) (h : a i = b i) :
    (a = b ∨ (active a ∧ inv a = b)) ↔ a = b := by
  refine ⟨?_, Or.inl⟩
  rintro (r | ⟨w,r⟩)
  · exact r
  · exact False.elim (all a w i ((congrFun r i).trans h.symm))

/-- Two continuations per orbit, counting both representatives of the
retained pair. Counts are taken on the same paid alphabet. -/
theorem whole_moment {X : Type*} [Fintype X] [DecidableEq X]
    (swap : X → X) (h : Function.Involutive swap) (free : ∀ u, swap u ≠ u)
    (step : X → X) :
    let entry := fun x y => if y = x ∨ y = swap x then (1 : ℕ) else 0
    ∑ x, ∑ y, entry x y * entry (step x) y =
       2 * ((∑ x, if step x = x then 1 else 0) +
            (∑ x, if step x = swap x then 1 else 0)) := by
  intro entry
  rw [← Finset.sum_add_distrib,Finset.mul_sum]
  refine Finset.sum_congr rfl (fun x _ => ?_)
  have row : ∀ y, entry x y = (if y = x then 1 else 0) +
          (if y = swap x then 1 else 0) := by
    intro y
    by_cases hy : y = x
    · simp [entry,hy,(free x).symm]
    · simp [entry,hy]
  simp_rw [row,add_mul,ite_mul,one_mul,zero_mul]
  rw [Finset.sum_add_distrib]
  simp only [Finset.sum_ite_eq',Finset.mem_univ,if_true]
  by_cases hs : step x = x
  · simp [hs,entry,(free x).symm,free x]
  by_cases ht : step x = swap x
  · simp [ht,entry,h x,free x]
  · have hh : x ≠ swap (step x) := fun hx => ht ((h _).symm.trans (congrArg swap hx.symm))
    have hg : swap x ≠ swap (step x) := fun e => hs (h.injective e.symm)
    simp [entry,hs,ht,hh,hg,Ne.symm hs,Ne.symm ht]

end


section
/-- Paid births at a fixed complete initial filling, with no extra input. -/
def Birth : ℕ → Type
  | 0 => Unit
  | n+1 => Birth n × Bool

/-- Only two distinct continuations in the issued record are used. Their
particular encodings and even their probabilities are not prescribed. -/
theorem registered_birth (Y : ℕ → Type) (read : ∀ n, Birth n → Y n)
    (prev : ∀ n, Y (n+1) → Y n)
    (retained : ∀ n x b, prev n (read (n+1) (x,b)) = read n x)
    (two : ∀ n x, ∃ u v : Birth (n+1),
        prev n (read (n+1) u) = read n x ∧
        prev n (read (n+1) v) = read n x ∧
        read (n+1) u ≠ read (n+1) v)
    (n : ℕ) : Function.Injective (read n) := by
  induction n with
  | zero =>
    change Function.Injective (read 0 : Unit → Y 0)
    exact fun x y _ => @Subsingleton.elim Unit inferInstance x y
  | succ n ih =>
    rintro ⟨x,b⟩ ⟨y,c⟩ h
    have eq : x = y := ih ((retained n x b).symm.trans
        ((congrArg (prev n) h).trans (retained n y c)))
    subst y
    obtain ⟨⟨u,d⟩,⟨v,e⟩,hu,hv,hne⟩ := two n x
    have hx := ih ((retained n u d).symm.trans hu)
    have hy := ih ((retained n v e).symm.trans hv)
    subst u; subst v
    cases b <;> cases c
    · rfl
    · exfalso
      apply hne
      cases d <;> cases e <;> first | rfl | exact h | exact h.symm
    · exfalso
      apply hne
      cases d <;> cases e <;> first | rfl | exact h | exact h.symm
    · rfl

variable {X : Type*} [Fintype X] [DecidableEq X]

/-- Forward and inverse transfers at the same addressed turn.
A symmetric difference costs one loss, charged on one of the legs. -/
def turnCost (j : ℝ) (arrived active : Finset X) : ℝ :=
  ∑ x : X, if x ∈ arrived ↔ x ∈ active then 0 else j

theorem add_turn_axis (j : ℝ) (a b : Finset X) (x : X) (old : x ∉ b) :
    turnCost j a (insert x b) - turnCost j a b =
    if x ∈ a then -j else j := by
  unfold turnCost
  rw [← Finset.sum_sub_distrib,Finset.sum_eq_single_of_mem x (Finset.mem_univ _)]
  · by_cases hx : x ∈ a <;> simp [old,hx]
  · intro y _ hy
    simp [hy]

/-- A free one-sided extension test at a reversible turn forces zero
working loss. It is inadmissible at a protected unequal pair. -/
theorem free_turn_no_loss (j : ℝ) (hj : 0 < j) (a b : Finset X)
    (same : a.card = b.card)
    (test : ∀ x ∈ a, x ∉ b → turnCost j a b ≤ turnCost j a (insert x b)) :
    a = b := by
  apply Finset.eq_of_subset_of_card_le _ same.ge
  intro x hx
  by_contra hw
  have h := add_turn_axis j a b x hw
  rw [if_pos hx] at h
  linarith [test x hx hw]

end


section
variable {X Y : Type*} [Fintype X] [Fintype Y]

/-- Compare only the measured mass of *two* successive prompt uses.
On every mandatory returning column K the transport is already certain.
A faithful incoming population excludes every additional survivor. -/
theorem double_use_from_mass (μ : X → ℝ) (K T : Matrix Y X ℝ)
    (pos : ∀ x, 0 < μ x)
    (sure : ∀ x, (∃ y, K y x ≠ 0) → ∀ y, T y x = K y x)
    (measured : ∑ x, μ x * ∑ y, T y x ^ 2 = ∑ x, μ x * ∑ y, K y x ^ 2) :
    T = K := by
  classical
  have smaller : ∀ x, ∑ y, K y x ^ 2 ≤ ∑ y, T y x ^ 2 := by
    intro x
    by_cases h : ∃ y, K y x ≠ 0
    · simp only [sure x h,le_refl]
    · push Not at h
      rw [show (∑ y, K y x ^ 2) = 0 by simp [h]]
      exact Finset.sum_nonneg fun i _ => sq_nonneg _
  have equal := paid_floor μ (fun x => ∑ y, K y x ^ 2) (fun x => ∑ y, T y x ^ 2)
      pos smaller measured
  ext y x
  by_cases h : ∃ y, K y x ≠ 0
  · exact sure x h y
  · push Not at h
    have hs : (∑ y, T y x ^ 2) = 0 := by simpa [h] using (congrFun equal x).symm
    have hle : T y x ^ 2 ≤ ∑ j, T j x ^ 2 :=
      Finset.single_le_sum (f:=fun j => T j x ^ 2) (fun j _ => sq_nonneg _) (mem_univ y)
    rw [h y]
    nlinarith

variable [DecidableEq Y]

/-- The loss on the same measured transfer is forced after the two-use
test, even with non-diagonal cuts. -/
theorem double_use_loss (μ : X → ℝ) (K V : Matrix Y X ℝ) (Q : Matrix Y Y ℝ)
    (P : Matrix X X ℝ) (isom : Vᴴ * V = P)
    (proj : Q * Q = Q) (self : Qᴴ = Q) (pos : ∀ x, 0 < μ x)
    (sure : ∀ x, (∃ y, K y x ≠ 0) → ∀ y, (Q * V) y x = K y x)
    (measured : ∑ x, μ x * ∑ y, (Q * V) y x ^ 2 = ∑ x, μ x * ∑ y, K y x ^ 2) :
    ((1-Q)*V)ᴴ * ((1-Q)*V) = P - Kᴴ*K := by
  have eq := double_use_from_mass μ K (Q*V) pos sure measured
  rw [← eq, Matrix.conjTranspose_mul, Matrix.conjTranspose_sub,
      Matrix.conjTranspose_one, self, Matrix.conjTranspose_mul, self]
  have id : (1-Q)*(1-Q) = 1-Q := by
    rw [Matrix.sub_mul,Matrix.one_mul,Matrix.mul_sub Q,Matrix.mul_one,proj,sub_self,sub_zero]
  rw [Matrix.mul_assoc, ← Matrix.mul_assoc (1-Q),id,Matrix.sub_mul,Matrix.one_mul,
    Matrix.mul_sub,isom,Matrix.mul_assoc, ← Matrix.mul_assoc Q,proj]

end


section

variable {I : Type*} [Fintype I]

/-- The variance here is the sum of the diagonal minus the square
of the Hilbert-Schmidt norm for real self-adjoint loss operators. -/
def lostVariance (C : Matrix I I ℝ) : ℝ :=
  ∑ i, (C i i - ∑ k, C i k ^ 2)

/-- The two physical branches must be descendants of the same still
unresolved event for this to be its measured parent variance. -/
theorem born_variance (q : ℝ) (C D : Matrix I I ℝ) :
    lostVariance (q • C + (1-q) • D) =
      q * lostVariance C + (1-q) * lostVariance D +
      q * (1-q) * ∑ i, ∑ k, (C i k - D i k)^2 := by
  unfold lostVariance
  simp only [Matrix.add_apply,Matrix.smul_apply,smul_eq_mul]
  rw [Finset.mul_sum,Finset.mul_sum,Finset.mul_sum,
      ← Finset.sum_add_distrib,← Finset.sum_add_distrib]
  refine Finset.sum_congr rfl (fun i _ => ?_)
  have h : (∑ k, (q * C i k + (1-q) * D i k)^2) =
       q * ∑ k, C i k ^ 2 + (1-q) * ∑ k, D i k ^ 2 -
          q * (1-q) * ∑ k, (C i k - D i k)^2 := by
    rw [Finset.mul_sum,Finset.mul_sum,Finset.mul_sum,← Finset.sum_add_distrib,
        ← Finset.sum_sub_distrib]
    refine Finset.sum_congr rfl (fun k _ => ?_)
    ring
  rw [h]
  ring

theorem parent_identity (q : ℝ) (C D : Matrix I I ℝ) (hq : 0 < q)
    (hu : q < 1) (hc : 0 ≤ lostVariance C) (hd : 0 ≤ lostVariance D)
    (parent : lostVariance (q • C + (1-q) • D) = 0) :
    C = D ∧ lostVariance C = 0 ∧ lostVariance D = 0 := by
  classical
  have hp := sub_pos.mpr hu
  have weight := mul_pos hq hp
  have lo := mul_nonneg hq.le hc
  have hi := mul_nonneg hp.le hd
  have sq : ∀ i, 0 ≤ ∑ k, (C i k - D i k)^2 :=
    fun i => Finset.sum_nonneg fun _ _ => sq_nonneg _
  rw [born_variance] at parent
  have sum := Finset.sum_nonneg (s:=Finset.univ) (fun i _ => sq i)
  have bound := mul_nonneg weight.le sum
  have e : ∑ i, ∑ k, (C i k - D i k)^2 = 0 :=
    (mul_eq_zero.mp (show q*(1-q) * (∑ i, ∑ k, (C i k - D i k)^2) = 0 by
      linarith only [parent,lo,hi,bound])).resolve_left weight.ne'
  refine ⟨?_,?_,?_⟩
  · ext i j
    have row := Finset.single_le_sum (s:=Finset.univ) (fun i _ => sq i) (mem_univ i)
    have entry := Finset.single_le_sum (s:=Finset.univ)
      (f:=fun k => (C i k-D i k)^2) (fun _ _ => sq_nonneg _) (mem_univ j)
    have he := entry.trans (row.trans e.le)
    exact sub_eq_zero.mp (sq_eq_zero_iff.mp (le_antisymm he (sq_nonneg _)))
  · exact (mul_eq_zero.mp (show q * lostVariance C = 0 by
      linarith only [parent,lo,hi,bound])).resolve_left hq.ne'
  · exact (mul_eq_zero.mp (show (1-q) * lostVariance D = 0 by
      linarith only [parent,lo,hi,bound])).resolve_left hp.ne'

/-- A controller that is just another fully occupied register cannot
select a scalar trace by naming a different initial address. -/
theorem all_settings (w : I → ℝ) (move : I ≃ I) :
    ∑ i, w (move i) = ∑ i, w i := by
  exact Fintype.sum_equiv move _ _ (fun _ => rfl)

end


end RegisteredComparison

section ImmediateAdmission

/-- A common decision, computed independently before the transfer from
each old name and the true difference bit. Only unequal pairs are at issue.
No invariance under renaming the old alphabet is postulated. -/
theorem same_negative {E Y : Type*}
    (third : ∀ x y : E, ∃ z, z ≠ x ∧ z ≠ y)
    (left right : E → Y) (agree : ∀ x y, x ≠ y → left x = right y) :
    ∀ a b, left a = left b := by
  intro a b
  obtain ⟨z,ha,hb⟩ := third a b
  exact (agree a z ha.symm).trans (agree b z hb.symm).symm

/-- No prescribed deadline for an individual name. Actual use with
some partner suffices when the truth bit is the only signal and the
previous second name must still be decodable on that very output. -/
theorem only_literal {E : Type*} [DecidableEq E]
    (third : ∀ x y : E, ∃ z, z ≠ x ∧ z ≠ y)
    (active : E → E → Prop) (act : E → Bool → Prop) (decode : E → Bool → E)
    (localUse : ∀ x y, active x y ↔ act x (decide (x ≠ y)))
    (truth : ∀ x y, active x y → decode x (decide (x ≠ y)) = y)
    (used : ∀ x, ∃ y, active x y) :
    ∀ x y, active x y ↔ x = y := by
  have sound : ∀ x y, active x y → x = y := by
    intro x y h
    by_contra ne
    obtain ⟨z,hx,hy⟩ := third x y
    have eq : decide (x ≠ z) = decide (x ≠ y) := by simp [ne,hx.symm]
    have hz : active x z := (localUse x z).mpr (by rw [eq]; exact (localUse x y).mp h)
    have he := truth x z hz
    rw [eq,truth x y h] at he
    exact hy he.symm
  intro x y
  refine ⟨sound x y,?_⟩
  rintro rfl
  obtain ⟨b,hb⟩ := used x
  exact (sound x b hb).symm ▸ hb

/-- Count the extra directions necessary for two settings when the
same device must still read the old name and the new decision. -/
theorem late_names {X Y V : Type*} [Fintype X] [Fintype Y] [DecidableEq V]
    (e f : X → Y) (read : Y → X) (test : Y → V)
    (he : ∀ x, read (e x) = x) (hf : ∀ x, read (f x) = x) :
    Fintype.card X + Fintype.card {x // test (e x) ≠ test (f x)} ≤ Fintype.card Y := by
  let Extra := {x // test (e x) ≠ test (f x)}
  let tag : X ⊕ Extra → Y := Sum.elim e (fun v => f v.val)
  have inj : Function.Injective tag := by
    rintro (x|⟨x,hx⟩) (y|⟨y,hy⟩) h
    · change e x = e y at h
      have t := congrArg read h
      rw [he,he] at t
      exact congrArg Sum.inl t
    · change e x = f y at h
      have t := congrArg read h
      rw [he,hf] at t
      rw [t] at h
      exact (hy (congrArg test h)).elim
    · change f x = e y at h
      have t := congrArg read h
      rw [hf,he] at t
      rw [← t] at h
      exact (hx (congrArg test h.symm)).elim
    · change f x = f y at h
      have t := congrArg read h
      rw [hf,hf] at t
      exact congrArg Sum.inr (Subtype.ext t)
  simpa only [Fintype.card_sum,Extra] using Fintype.card_le_of_injective tag inj

section

variable {I : Type*} [Fintype I] [DecidableEq I]

/-- At a transported old question every originally admitted
direction remains admitted. -/
theorem transported_silent (A B U : Matrix I I ℝ)
    (ha : A*A = A) (h : B*U = U*A) : (1-B)*U*A = 0 := by
  rw [Matrix.sub_mul,Matrix.one_mul,h,Matrix.sub_mul,Matrix.mul_assoc,ha,sub_self]

omit [DecidableEq I] in
theorem price_of_change (A B : Matrix I I ℝ) (ha : A*A = A) (hb : B*B = B) :
    A * ((A-B)*(A-B)) = A - A*B*A := by
  rw [← Matrix.mul_assoc,Matrix.mul_sub A A B,ha,Matrix.sub_mul,
      Matrix.mul_sub A A B,ha,Matrix.mul_sub (A*B) A B,Matrix.mul_assoc A B B,hb]
  exact sub_sub_sub_cancel_right _ _ _

/-- A real outward word followed by its inverse with an open turn.
The four prompt contacts are part of this branch. -/
theorem turn_amplitude (T V : Matrix I I ℝ) (hv : Vᴴ*V = 1) :
    (V*T)ᴴ * (V*T) = Tᴴ*T := by
  rw [conjTranspose_mul, Matrix.mul_assoc, ← Matrix.mul_assoc Vᴴ, hv, Matrix.one_mul]

/-- A faithful (possibly non-diagonal) preparation suffices. No fresh
preparation on the returning leg is used. -/
theorem return_excess (G D σ : Matrix I I ℝ) (hσ : σ.PosDef)
    (hg : Gᴴ = G) (hd : Dᴴ = D) (idD : D*D = D)
    (left : D*G = D) (right : G*D = D) :
    trace ((Gᴴ*G-D)*σ) = 0 ↔ G = D := by
  have eq : (G-D)ᴴ * (G-D) = Gᴴ*G-D := by
    rw [conjTranspose_sub,hg,hd,Matrix.sub_mul,Matrix.mul_sub,
        right,Matrix.mul_sub,left,idD,sub_self,sub_zero]
  rw [← eq]
  constructor
  · intro h
    have z := no_loss _ σ (star_mul_self_nonneg (G-D)) hσ h
    change (G-D)ᴴ * (G-D) = 0 at z
    exact sub_eq_zero.mp (trace_conjTranspose_mul_self_eq_zero_iff.mp
      (by rw [z,trace_zero]))
  · rintro rfl
    simp

/-- All positive moments of the same late receipt are fixed if the
old terminal is exhausted, even if the encoding is changed. -/
theorem exhausted_reader (E V : Matrix I I ℝ) (full : V * Vᴴ = 1) (k : ℕ) :
    trace ((Vᴴ * E * V)^(k+1)) = trace (E^(k+1)) := by
  have eq : ∀ m : ℕ, (Vᴴ * E * V)^(m+1) = Vᴴ * E^(m+1) * V := by
    intro m
    induction m with
    | zero => simp
    | succ m ih =>
      rw [pow_succ,ih,pow_succ E (m+1),Matrix.mul_assoc (Vᴴ * E^(m+1)),
          ← Matrix.mul_assoc V, ← Matrix.mul_assoc V,full,Matrix.one_mul,
          Matrix.mul_assoc,Matrix.mul_assoc,Matrix.mul_assoc]
  rw [eq,trace_mul_comm,← Matrix.mul_assoc,full,Matrix.one_mul]

end

end ImmediateAdmission

end D0GRExecution
