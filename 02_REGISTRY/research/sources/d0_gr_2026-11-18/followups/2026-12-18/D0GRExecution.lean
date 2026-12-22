import Mathlib.Analysis.SpecialFunctions.Log.Deriv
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

/-- One mean log bound suffices on all occupied names. -/
theorem price_of_log_bound {T X : Type*} [Fintype T] [Fintype X]
    (μ : X → ℝ) (r s : T → X → ℝ)
    (positive : ∀ x, 0 < μ x) (total : ∑ x, μ x = 1)
    (gross : ∀ t x, 0 < r t x) (prefixCode : ∀ t, ∑ x, r t x ≤ 1)
    (info : ∀ t x, μ x ≤ s t x)
    (bound : 0 ≤ ∑ x, μ x * Real.log (∏ t, r t x / s t x)) :
    ∀ t x, r t x = μ x ∧ s t x = μ x := by
  let d (t : T) (x : X) := r t x - μ x - μ x * Real.log (r t x / s t x)
  have pos : ∀ t x, 0 ≤ d t x :=
    fun t x => (code_gap _ _ _ (positive x) (gross t x) (info t x)).1
  have acc : ∑ t, ∑ x, d t x ≤ 0 := by
    simp only [d, Finset.sum_sub_distrib]
    rw [Finset.sum_comm (f := fun t x => μ x * Real.log (r t x / s t x))]
    have good : 0 ≤ ∑ x, ∑ t, μ x * Real.log (r t x / s t x) := by
      refine bound.trans_eq (Finset.sum_congr rfl ?_)
      intro x _
      have nz : ∀ t ∈ (univ : Finset T), r t x / s t x ≠ 0 :=
        fun t _ => (div_pos (gross t x) (lt_of_lt_of_le (positive x) (info t x))).ne'
      rw [← Finset.mul_sum, ← Real.log_prod nz]
    rw [← Finset.sum_sub_distrib]
    exact sub_nonpos.mpr ((Finset.sum_nonpos
      (fun t _ => by rw [total]; exact sub_nonpos.mpr (prefixCode t))).trans good)
  have curve : ∀ t ∈ univ, 0 ≤ ∑ x, d t x :=
    fun t _ => Finset.sum_nonneg (fun x _ => pos t x)
  have h := (Finset.sum_eq_zero_iff_of_nonneg curve).mp
    (le_antisymm acc (Finset.sum_nonneg curve))
  intro t x
  have h' := (Finset.sum_eq_zero_iff_of_nonneg (s := (univ : Finset X))
    (fun y _ => pos t y)).mp (h t (mem_univ t)) x (mem_univ x)
  exact (code_gap _ _ _ (positive x) (gross t x) (info t x)).2 h'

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
  apply price_of_log_bound μ r s positive total gross prefixCode info
  simp [returned]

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

/-- Ratios at two consecutive recorded prefixes. Both comparisons
may have an unknown overall scale. Equality at the end alone does not suffice. -/
theorem prefix_charge (μ a b k Z W : ℝ) (pos : 0 < μ)
    (ha : μ*a/Z=μ) (hb : μ*b/W=μ)
    (step : b=a*k) : k=W/Z := by
  have hZ : Z ≠ 0 := fun e => by
    rw [e,div_zero] at ha
    exact pos.ne ha
  have hW : W ≠ 0 := fun e => by
    rw [e,div_zero] at hb
    exact pos.ne hb
  have r := mul_left_cancel₀ pos.ne' ((div_eq_iff hZ).mp ha)
  have s := mul_left_cancel₀ pos.ne' ((div_eq_iff hW).mp hb)
  exact (eq_div_iff hZ).mpr (by rw [mul_comm,← r,← step,s])

/-- At an occupied address the temporal column compares against the
same local value. A single closed, nonzero signal fixes the product of
the paid moduli, even with different unknown local units. -/
theorem receipt_cycle {T : Type*} [Fintype T]
    (next : Equiv.Perm T) (c x : T → ℝ)
    (nonzero : ∀ i, x i ≠ 0) (same : ∀ i, x (next i) = c i * x i) :
    (∏ i, c i) = 1 := by
  have h : (∏ i, c i) * ∏ i, x i = ∏ i, x i := by
    simp only [← Finset.prod_mul_distrib, ← same, Equiv.prod_comp next x]
  exact (mul_right_cancel₀ (Finset.prod_ne_zero_iff.mpr (fun i _ => nonzero i))
    (h.trans (one_mul _).symm))

/-- One mixed stopping time on the previously named record. A is read
at entry, every other name only after the paid final transfer. They are
one trial. No second invocation of the A service is used. -/
theorem early_receipt {T X : Type*} [Fintype T] [Fintype X]
    (μ : X → ℝ) (r s u power : T → X → ℝ) (old : X)
    (positive : ∀ x, 0 < μ x) (total : ∑ x, μ x = 1)
    (more : μ old < 1) (gross : ∀ t x, 0 < r t x)
    (prefixCode : ∀ t, ∑ x, r t x ≤ 1) (letter : ∀ t, r t old ≤ μ old)
    (start : ∀ t x, μ x ≤ s t x) (finish : ∀ t x, μ x ≤ u t x)
    (joint : ∀ t x, power t x = r t x ^ 2 / (s t x * u t x))
    (Z : ℝ) (normalized : ∀ x, μ x * (∏ t, power t x) / Z = μ x)
    (early : μ old / (μ old + (1-μ old)*Z) ≤ μ old) :
    Z = 1 ∧ ∀ t x, r t x = μ x ∧ s t x = μ x ∧ u t x = μ x := by
  classical
  have hp := positive old
  have unit (t) : 0 < power t old ∧ power t old ≤ 1 := by
    have h := gross t old
    have l := start t old
    have w := finish t old
    have hs := hp.trans_le l
    have hu := hp.trans_le w
    rw [joint]
    refine ⟨by positivity, (div_le_one (by positivity)).mpr ?_⟩
    rw [sq]
    exact mul_le_mul ((letter t).trans l) ((letter t).trans w) h.le hs.le
  have zn : Z ≠ 0 := by
    intro hz
    have h := normalized old
    rw [hz, div_zero] at h
    exact hp.ne h
  have scale := mul_left_cancel₀ hp.ne' ((div_eq_iff zn).mp (normalized old))
  have zp : 0 < Z := scale ▸ Finset.prod_pos (s := Finset.univ)
    (f := fun t => power t old) (fun t _ => (unit t).1)
  have h₁ : 1 ≤ Z := by
    have b := sub_pos.mpr more
    have h := (div_le_iff₀ (show 0 < μ old + (1-μ old)*Z by positivity)).mp early
    apply le_of_mul_le_mul_left _ b
    have h' := le_of_mul_le_mul_left (show μ old * 1 ≤ μ old * (μ old + (1-μ old)*Z)
      by rwa [mul_one]) hp
    linarith
  have each (t) : Z ≤ power t old := by
    have b : (∏ i ∈ Finset.univ.erase t, power i old) ≤ 1 :=
      Finset.prod_le_one (fun i _ => (unit i).1.le) (fun i _ => (unit i).2)
    rw [← scale, ← Finset.prod_erase_mul _ _ (Finset.mem_univ t)]
    simpa using mul_le_mul_of_nonneg_right b (unit t).1.le
  have exactUnit (t) := le_antisymm (unit t).2 (h₁.trans (each t))
  exact ⟨scale.symm.trans (Finset.prod_eq_one fun t _ => exactUnit t),
    growing_return μ r s u power positive total gross prefixCode start finish joint
      old exactUnit Z normalized⟩

/-- The first answer may itself have unknown cost. The other headers
contain two disjoint invocations of that same entire verification. Only
their conditional prefix bound is needed. No isometry is used. -/
theorem two_paid_headers {T X : Type*} [Fintype T] [Fintype X]
    (μ : X → ℝ) (r s u power : T → X → ℝ) (a : T → ℝ) (old : X)
    (positive : ∀ x, 0 < μ x) (total : ∑ x, μ x = 1)
    (more : μ old < 1)
    (rate : ∀ t, 0 < a t) (cap : ∀ t, a t ≤ 1)
    (header : ∀ t, r t old = μ old * a t ∧ s t old = μ old ∧ u t old = μ old)
    (twice : ∀ t, (∑ x, r t x) - r t old ≤ (1 - μ old) * a t ^ 2)
    (gross : ∀ t x, 0 < r t x)
    (start : ∀ t x, μ x ≤ s t x) (finish : ∀ t x, μ x ≤ u t x)
    (joint : ∀ t x, power t x = r t x ^ 2 / (s t x * u t x))
    (Z : ℝ) (normalized : ∀ x, μ x * (∏ t, power t x) / Z = μ x) :
    ∀ t x, r t x = μ x ∧ s t x = μ x ∧ u t x = μ x := by
  have bound (t) : (∑ x, r t x / a t) ≤ μ old + (1-μ old) * a t := by
    rw [← Finset.sum_div, div_le_iff₀ (rate t)]
    linarith [(header t).1, twice t]
  have code (t) : (∑ x, r t x / a t) ≤ 1 :=
    (bound t).trans (by nlinarith [more, cap t])
  have test (t) : power t old / a t ^ 2 = 1 := by
    obtain ⟨grossA, startA, endA⟩ := header t
    rw [joint, grossA, startA, endA]
    have h := positive old
    have k := rate t
    field_simp
  let W := ∏ t, a t ^ 2
  have w : W ≠ 0 := (Finset.prod_pos fun t _ => pow_pos (rate t) 2).ne'
  have ret (x) : μ x * (∏ t, power t x / a t ^ 2) / (Z/W) = μ x := by
    rw [Finset.prod_div_distrib, ← mul_div_assoc, div_div_div_cancel_right₀ w]
    exact normalized x
  have all := growing_return μ (fun t x => r t x / a t) s u
    (fun t x => power t x / a t ^ 2) positive total
    (fun t x => div_pos (gross t x) (rate t)) code start finish
    (fun t x => by dsimp only; rw [joint, div_pow, div_right_comm]) old test (Z/W) ret
  intro t x
  have exactSum : (∑ y, r t y / a t) = 1 :=
    (Finset.sum_congr rfl (fun y _ => (all t y).1)).trans total
  have paid : a t = 1 := by
    have h := bound t
    rw [exactSum] at h
    by_contra ne
    nlinarith [mul_pos (sub_pos.mpr more) (sub_pos.mpr (lt_of_le_of_ne (cap t) ne))]
  simpa only [paid, div_one] using all t x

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

/-- The temporary pair may actually be AA or BB. The two subroutines
can be disabled by additional unchanged validity checks. No auxiliary
pair has to be initialized. -/
theorem guarded_borrow (h t f g vh vt left right : Bool) :
    let x := (vh && f && left)
    let y := (vt && vh && g && right)
    ((h ^^ x) ^^ x, t ^^ ((h ^^ x) && y) ^^ (h && y)) =
      (h, t ^^ (vt && vh && left && right && f && g)) := by
  dsimp only
  rw [borrowed_gate]
  cases vh <;> simp [Bool.and_left_comm, Bool.and_comm]

/-- Four evaluations at the corners of a square add the product to the
output even if both auxiliary bits start with arbitrary occupied values. -/
theorem occupied_formula (h k f g t : Bool) :
    t ^^ (h && k) ^^ ((h ^^ f) && k) ^^ ((h ^^ f) && (k ^^ g)) ^^
      (h && (k ^^ g)) = t ^^ (f && g) := by
  cases h <;> cases k <;> cases f <;> cases g <;> cases t <;> decide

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

section EarlyContact

open scoped ComplexOrder
variable {𝕜 X Y : Type*} [RCLike 𝕜] [Fintype X]
  [Fintype Y] [DecidableEq Y]

/-- After arrival the caller can still choose a separating yes/no test.
No common eigenbasis or classical encoding is assumed at the contact. -/
def canTell (x y : Y → 𝕜) : Prop :=
  ∃ D : Matrix Y Y 𝕜, D.PosSemidef ∧ (1 - D).PosSemidef ∧
    star x ⬝ᵥ (1 - D) *ᵥ x = 0 ∧ star y ⬝ᵥ D *ᵥ y = 0

theorem separate_arrivals {x y : Y → 𝕜} (test : canTell x y) :
    star x ⬝ᵥ y = 0 := by
  obtain ⟨D, yes, no, hx, hy⟩ := test
  have equal := (no.dotProduct_mulVec_zero_iff x).mp hx
  rw [sub_mulVec, one_mulVec, sub_eq_zero] at equal
  calc
    star x ⬝ᵥ y = star (D *ᵥ x) ⬝ᵥ y := congrArg (fun z => star z ⬝ᵥ y) equal
    _ = 0 := by
      rw [star_mulVec, yes.isHermitian.eq, ← dotProduct_mulVec,
        (yes.dotProduct_mulVec_zero_iff y).mp hy, dotProduct_zero]

/-- A single list of capacity at most |X| suffices for each list separately
only on the graph of a bijection. Even the bijection need not be known. -/
theorem supported_pairs (R : X × X → Prop) [DecidablePred R]
    (room : Fintype.card {p // R p} ≤ Fintype.card X)
    (left : ∀ a, ∃ b, R (a,b)) (right : ∀ b, ∃ a, R (a,b)) :
    ∃ σ : Equiv.Perm X, ∀ a b, R (a,b) ↔ σ a = b := by
  let first : {p // R p} → X := fun p => p.val.1
  let second : {p // R p} → X := fun p => p.val.2
  have onto : Function.Surjective first := by
    intro a
    obtain ⟨b, h⟩ := left a
    exact ⟨⟨(a,b), h⟩, rfl⟩
  have other : Function.Surjective second := by
    intro b
    obtain ⟨a, h⟩ := right b
    exact ⟨⟨(a,b), h⟩, rfl⟩
  have same := le_antisymm room (Fintype.card_le_of_surjective first onto)
  let f := Equiv.ofBijective first ((Fintype.bijective_iff_surjective_and_card first).mpr ⟨onto,same⟩)
  let g := Equiv.ofBijective second ((Fintype.bijective_iff_surjective_and_card second).mpr ⟨other,same⟩)
  refine ⟨f.symm.trans g, fun a b => ?_⟩
  constructor
  · intro hab
    let p : {p // R p} := ⟨(a,b),hab⟩
    change g (f.symm (f p)) = g p
    rw [f.symm_apply_apply]
  · intro eq
    let p := f.symm a
    have h : p.val = (a,b) := Prod.ext (f.apply_symm_apply a) eq
    exact h ▸ p.property

variable {T : Type*}

/-- Successful outputs must separate distinct old pairs across *all*
uses. The representative of each pair is chosen only in this proof. -/
theorem joint_room (C : T → Matrix Y (X × X) 𝕜)
    (read : ∀ t s i j, i ≠ j → canTell ((C t).col i) ((C s).col j))
    (R : X × X → Prop) [DecidablePred R]
    (seen : ∀ i, R i → ∃ t, (C t).col i ≠ 0) :
    Fintype.card {i // R i} ≤ Fintype.card Y := by
  classical
  choose time good using fun i : {p // R p} => seen i.val i.property
  let W : Matrix Y {p // R p} 𝕜 := Matrix.of fun y i => C (time i) y i.val
  let d (i) := (Wᴴ * W) i i
  have nz (i) : d i ≠ 0 := by
    change star ((C (time i)).col i.val) ⬝ᵥ ((C (time i)).col i.val) ≠ 0
    simpa only [Ne, dotProduct_star_self_eq_zero] using good i
  have diag : Wᴴ * W = diagonal d := by
    ext i j
    by_cases h : i = j
    · subst j
      exact (diagonal_apply_eq d i).symm
    · rw [diagonal_apply_ne d h]
      exact separate_arrivals (read (time i) (time j) i.val j.val (mt Subtype.ext h))
  have orig : Fintype.card {i // R i} ≤ Fintype.card {i // d i ≠ 0} :=
    Fintype.card_le_of_injective (fun i => ⟨i,nz i⟩)
      (fun _ _ e => congrArg Subtype.val e)
  rw [← rank_diagonal, ← diag] at orig
  exact orig.trans ((rank_mul_le_right _ _).trans W.rank_le_card_height)

/-- A successful old name on both sides may use an unknown common
matching. Neither a fixed contact nor a shared encoding basis is given. -/
theorem common_projection [DecidableEq X] (C : T → Matrix Y (X × X) 𝕜)
    (room : Fintype.card Y ≤ Fintype.card X)
    (read : ∀ t s i j, i ≠ j → canTell ((C t).col i) ((C s).col j))
    (left : ∀ t a, ∃ b, (C t).col (a,b) ≠ 0)
    (right : ∀ b, ∃ t a, (C t).col (a,b) ≠ 0)
    [Nonempty T]
    (sharp : ∀ t, ((C t)ᴴ * C t) * ((C t)ᴴ * C t) = (C t)ᴴ * C t) :
    ∃ σ : Equiv.Perm X, ∀ t, (C t)ᴴ * C t =
      diagonal (fun p : X × X => if σ p.1 = p.2 then 1 else 0) := by
  classical
  let R (i : X × X) := ∃ t, (C t).col i ≠ 0
  have cover (a : X) : ∃ b, R (a,b) := by
    let t := Classical.arbitrary T
    obtain ⟨b,hb⟩ := left t a
    exact ⟨b,t,hb⟩
  have other (b : X) : ∃ a, R (a,b) := by
    obtain ⟨t,a,ha⟩ := right b
    exact ⟨a,t,ha⟩
  obtain ⟨σ, hs⟩ := supported_pairs R
    ((joint_room C read R (fun _ h => h)).trans room) cover other
  refine ⟨σ, fun t => ?_⟩
  let d (i : X × X) := ((C t)ᴴ * C t) i i
  have nz (a b) : d (a,b) ≠ 0 ↔ σ a = b := by
    change star ((C t).col (a,b)) ⬝ᵥ ((C t).col (a,b)) ≠ 0 ↔ _
    simp only [Ne, dotProduct_star_self_eq_zero]
    constructor
    · exact fun h => (hs a b).mp ⟨t,h⟩
    · intro h
      obtain ⟨c,hc⟩ := left t a
      have eq : c = b := ((hs a c).mp ⟨t,hc⟩).symm.trans h
      exact eq ▸ hc
  have diag : (C t)ᴴ * C t = diagonal d := by
    ext i j
    by_cases h : i = j
    · subst j
      exact (diagonal_apply_eq d i).symm
    · rw [diagonal_apply_ne d h]
      exact separate_arrivals (read t t i j h)
  refine diag.trans (congrArg diagonal ?_)
  funext i
  have sq : d i * d i = d i := by
    have idemp := sharp t
    rw [diag] at idemp
    simpa only [diagonal_mul, diagonal_apply_eq] using congrArg (fun P => P i i) idemp
  split
  · next h => exact mul_left_cancel₀ ((nz _ _).mpr h) (sq.trans (mul_one _).symm)
  · next h => exact not_ne_iff.mp (mt (nz _ _).mp h)

end EarlyContact

section OneReceipt

open scoped ComplexOrder
variable {𝕜 X Y : Type*} [RCLike 𝕜] [DecidableEq X]
  [Fintype Y] [DecidableEq Y]

/-- One answer already issued. The auditor can still be either holder.
For distinct names a test demanding opposite answers from the same
delivery forces its success vector to vanish. -/
theorem one_receipt (C : Matrix Y (X × X) 𝕜)
    (audit : ∀ a b, a ≠ b → canTell (C.col (a,b)) (C.col (a,b)))
    (old : ∀ a b, a ≠ b → canTell (C.col (a,a)) (C.col (b,b))) :
    ∃ d : X → 𝕜, Cᴴ * C =
      diagonal (fun p : X × X => if p.1 = p.2 then d p.1 else 0) := by
  have zero (a b) (h : a ≠ b) : C.col (a,b) = 0 :=
    dotProduct_star_self_eq_zero.mp (separate_arrivals (audit a b h))
  refine ⟨fun a => (Cᴴ * C) (a,a) (a,a), ?_⟩
  ext ⟨a,b⟩ ⟨c,e⟩
  change star (C.col (a,b)) ⬝ᵥ C.col (c,e) = _
  by_cases ab : a = b
  · subst b
    by_cases ce : c = e
    · subst e
      by_cases ac : a = c
      · subst c
        rw [diagonal_apply_eq, if_pos rfl]
        rfl
      · rw [diagonal_apply_ne _ (by simp [ac])]
        exact separate_arrivals (old a c ac)
    · rw [zero c e ce, dotProduct_zero, diagonal_apply_ne _ (by rintro h; cases h; contradiction)]
  · rw [zero a b ab, star_zero, zero_dotProduct]
    by_cases h : (a,b) = (c,e)
    · cases h
      simp [ab]
    · rw [diagonal_apply_ne _ h]

/-- The right to re-use each old first name somewhere suffices for a
projective cut. No place, second name, rank or clock basis is specified. -/
theorem demanded_receipt [Fintype X] (C : Matrix Y (X × X) 𝕜)
    (audit : ∀ a b, a ≠ b → canTell (C.col (a,b)) (C.col (a,b)))
    (old : ∀ a b, a ≠ b → canTell (C.col (a,a)) (C.col (b,b)))
    (live : ∀ a, ∃ b, C.col (a,b) ≠ 0)
    (sharp : (Cᴴ * C) * (Cᴴ * C) = Cᴴ * C) :
    Cᴴ * C = diagonal (fun p : X × X => if p.1 = p.2 then 1 else 0) := by
  obtain ⟨d, diag⟩ := one_receipt C audit old
  have full (a : X) : d a = 1 := by
    obtain ⟨b,hb⟩ := live a
    have eq : a = b := by
      by_contra h
      exact hb (dotProduct_star_self_eq_zero.mp (separate_arrivals (audit a b h)))
    subst b
    have nonzero : (Cᴴ * C) (a,a) (a,a) ≠ 0 := by
      change star (C.col (a,a)) ⬝ᵥ C.col (a,a) ≠ 0
      simpa only [Ne, dotProduct_star_self_eq_zero] using hb
    rw [diag, diagonal_apply_eq, if_pos rfl] at nonzero
    rw [diag] at sharp
    apply mul_left_cancel₀ nonzero
    simpa only [diagonal_mul, diagonal_apply_eq, if_true, mul_one]
      using congrArg (fun P => P (a,a) (a,a)) sharp
  simp only [diag, full]

/-- A single absolute rate measured on the unfiltered occupied state
suffices. There is no extra projection of the input to equal names. -/
theorem occupied_rate [Fintype X] (C : Matrix Y (X × X) 𝕜) (u : X × X → 𝕜)
    (audit : ∀ a b, a ≠ b → canTell (C.col (a,b)) (C.col (a,b)))
    (old : ∀ a b, a ≠ b → canTell (C.col (a,a)) (C.col (b,b)))
    (contract : (1 - Cᴴ * C).PosSemidef)
    (present : ∀ a, u (a,a) ≠ 0)
    (rate : star u ⬝ᵥ (Cᴴ * C) *ᵥ u = ∑ a, star (u (a,a)) * u (a,a)) :
    Cᴴ * C = diagonal (fun p : X × X => if p.1 = p.2 then 1 else 0) := by
  classical
  obtain ⟨d, diag⟩ := one_receipt C audit old
  let P : Matrix (X × X) (X × X) 𝕜 :=
    diagonal (fun p : X × X => if p.1 = p.2 then 1 else 0)
  have delta : (P - Cᴴ * C).PosSemidef := by
    rw [diag]
    unfold P
    rw [diagonal_sub]
    apply PosSemidef.diagonal
    rintro ⟨a,b⟩
    by_cases h : a = b
    · subst b
      have bound := contract.diag_nonneg (i := (a,a))
      rw [diag] at bound
      simpa using bound
    · simp [h]
  have eq : star u ⬝ᵥ (P - Cᴴ * C) *ᵥ u = 0 := by
    rw [sub_mulVec, dotProduct_sub, rate, sub_eq_zero]
    unfold P
    simp [dotProduct, Fintype.sum_prod_type, mulVec_diagonal]
  have delivered := (delta.dotProduct_mulVec_zero_iff u).mp eq
  rw [sub_mulVec, sub_eq_zero, diag] at delivered
  have full (a : X) : d a = 1 := by
    apply mul_right_cancel₀ (present a)
    simpa [P, mulVec_diagonal] using (congrFun delivered (a,a)).symm
  simp only [diag, full]

end OneReceipt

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

/-- No calibration of the intermediate pairing is needed. A signature of the
second list is unchanged and belongs to the same match on both readings. -/
theorem paired_exit_count [Fintype E] [DecidableEq E] (g : ℕ → E → E) (n : ℕ)
    (σ : Equiv.Perm (Fin (n+1) → E)) :
    Fintype.card {p : (Fin (n+1) → E) × (Fin (n+1) → E) //
      σ p.1 = p.2 ∧ σ (advance g n p.1) ≠ p.2} +
    Fintype.card {x : E // send g x (n+1) = x} =
    Fintype.card E ^ (n+1) := by
  let X := Fin (n+1) → E
  let eqv : {p : X × X // σ p.1 = p.2 ∧ σ (advance g n p.1) ≠ p.2} ≃
      {w : X // advance g n w ≠ w} :=
    { toFun := fun p => ⟨p.val.1, fun h => p.property.2 ((congrArg σ h).trans p.property.1)⟩
      invFun := fun w => ⟨(w.val, σ w.val), rfl, fun h => w.property (σ.injective h)⟩
      left_inv := fun p => Subtype.ext (Prod.ext rfl p.property.1)
      right_inv := fun _ => rfl }
  rw [Fintype.card_congr eqv, ← Fintype.card_congr (closedCirculation g n)]
  have h := Fintype.card_subtype_compl (fun w : X => advance g n w = w)
  have le := Fintype.card_subtype_le (fun w : X => advance g n w = w)
  rw [h, Nat.sub_add_cancel le, Fintype.card_fun, Fintype.card_fin]

/-- Entries into the archive from two consecutive rights to compare
the complete packet. Every possible receiving-side receipt is represented. -/
theorem first_exit_count [Fintype E] [DecidableEq E] (g : ℕ → E → E) (n : ℕ) :
    Fintype.card {p : (Fin (n+1) → E) × (Fin (n+1) → E) //
      p.1 = p.2 ∧ advance g n p.1 ≠ p.2} +
    Fintype.card {x : E // send g x (n+1) = x} =
    Fintype.card E ^ (n+1) := by
  exact paired_exit_count g n (Equiv.refl _)

/-- Change the comparison at the first station, leaving the paid step
itself intact. This implements the timed negative control, not a change of
the stated old rights. -/
def changeFirst (χ : E → E) (n : ℕ) (w : Fin (n+1) → E) : Fin (n+1) → E :=
  Fin.cases (χ (w 0)) (fun i => w i.succ)

theorem changed_match_count [Fintype E] [DecidableEq E]
    (g : ℕ → E → E) (n : ℕ) (χ : E → E) (issued : E → Bool)
    (valid : E → Prop) [DecidablePred valid]
    (before : ∀ x, valid x → issued (send g x (n+1)) = issued x)
    (changes : ∀ x, valid x →
      issued (χ (send g x (n+1))) ≠ issued (send g x (n+1)))
    (unused : ∀ x, ¬valid x → χ (send g x (n+1)) = x) :
    Fintype.card {w // changeFirst χ n (advance g n w) = w} =
      Fintype.card {x // ¬valid x} := by
  let h (i : ℕ) (x : E) := if i = n then χ (g i x) else g i x
  have turn (k : ℕ) (le : k ≤ n) (x : E) : send h x k = send g x k := by
    induction k with
    | zero => rfl
    | succ i ih =>
      have lt : i < n := le
      rw [send, send, ih lt.le]
      exact if_neg lt.ne
  have newstep : (fun w => changeFirst χ n (advance g n w)) = advance h n := by
    funext w i
    cases i using Fin.cases with
    | zero => simp [changeFirst, advance, h]
    | succ j => simp [changeFirst, advance, h, j.isLt.ne]
  have final : (fun x => send h x (n+1) = x) = (fun x => ¬valid x) := by
    funext x
    have once : send h x (n+1) = χ (send g x (n+1)) := by
      rw [send, send, turn n le_rfl x]
      exact if_pos rfl
    rw [once]
    apply propext
    constructor
    · intro equal hx
      exact changes x hx ((congrArg issued equal).trans (before x hx).symm)
    · exact unused x
  have eq : (fun w => changeFirst χ n (advance g n w) = w) =
      (fun w => advance h n w = w) := by
    funext w
    exact congrArg (fun a => a = w) (congrFun newstep w)
  exact (Fintype.card_congr (Equiv.subtypeEquivRight (fun w => iff_of_eq (congrFun eq w)))).trans
    ((Fintype.card_congr (closedCirculation h n)).trans
      (Fintype.card_congr (Equiv.subtypeEquivRight (fun x => iff_of_eq (congrFun final x)))))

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

section MixedWave

/-- On an incident v-link the opposite-u comparison transports v by the
gradient and an arbitrary multiple of the null vector. The two transverse
base changes cancel it, including the null-square term. -/
theorem mixed_three_faces {V : Type*} [AddCommGroup V] [Module ℝ V]
    (B : V →ₗ[ℝ] V →ₗ[ℝ] ℝ) (n v x y : V) (s px py d : ℝ) :
    let W := fun a b => B a b - B b a
    W (v - (s*px) • x - (s*py) • y + d • n) n +
      W (v - (s*px) • n) x + W (v - (s*py) • n) y =
      W v n + W v x + W v y := by
  simp only [map_add, map_sub, map_smul, LinearMap.add_apply,
    LinearMap.sub_apply, LinearMap.smul_apply, smul_eq_mul]
  ring

/-- An incoming or outgoing null rotation can add a different multiple of
n on either side. The first response on a u-transverse face is unchanged. -/
theorem mixed_null_face {V : Type*} [AddCommGroup V] [Module ℝ V]
    (B : V →ₗ[ℝ] V →ₗ[ℝ] ℝ) (n x : V) (a b : ℝ) (skew : B n n = 0) :
    B n (x + a • n) - B (x + b • n) n = B n x - B x n := by
  simp [skew]

/-- Exact half-up rounding of the time or second longitudinal entry.
The sign of the tested generator is included in p. -/
theorem mixed_round_up (p q t : ℝ) (small : |p| ≤ 1/8)
    (other : |q| ≤ 1/8) (step : 0 < t) (fine : t ≤ 1/8) :
    ⌊(1/2 + (p^2+q^2+t*p)/4) / (1-t^2/4) + 1/2⌋ = (1 : ℤ) := by
  rw [abs_le] at small other
  have ht : 0 < 1-t^2/4 := by nlinarith
  have ht' : t^2 ≤ 1/64 := by nlinarith
  have hp : p^2 ≤ 1/64 := by nlinarith
  have hq : q^2 ≤ 1/64 := by nlinarith
  rw [Int.floor_eq_iff]
  norm_num
  constructor
  · rw [← sub_le_iff_le_add, le_div_iff₀ ht]
    nlinarith [sq_nonneg (p+t/2), sq_nonneg q]
  · rw [← lt_sub_iff_add_lt, div_lt_iff₀ ht]
    nlinarith [sq_nonneg (p-t)]

theorem mixed_round_zero (p q t : ℝ) (small : |p| ≤ 1/8)
    (other : |q| ≤ 1/8) (step : 0 < t) (fine : t ≤ 1/8) :
    ⌊(-1/2 + (p^2+q^2+t*p)/4) / (1+t^2/4) + 1/2⌋ = (0 : ℤ) := by
  rw [abs_le] at small other
  have ht : 0 < 1+t^2/4 := by positivity
  have ht' : t^2 ≤ 1/64 := by nlinarith
  have hp : p^2 ≤ 1/64 := by nlinarith
  have hq : q^2 ≤ 1/64 := by nlinarith
  rw [Int.floor_eq_iff]
  norm_num
  constructor
  · rw [← sub_le_iff_le_add, le_div_iff₀ ht]
    nlinarith [sq_nonneg (p+t/2), sq_nonneg q]
  · rw [← lt_sub_iff_add_lt, div_lt_iff₀ ht]
    nlinarith [sq_nonneg (p-t)]

end MixedWave

open Matrix

section TwoColumns

variable {ι : Type*} [Fintype ι] [DecidableEq ι]

theorem one_replaced (E : Matrix ι ι ℝ) (i : ι) (U : ι → ℝ) :
    (E.updateCol i (E *ᵥ U)).det = U i * E.det := by
  have eq : E *ᵥ U = fun k => ∑ t, U t • E k t := by
    funext k
    simp only [mulVec, dotProduct, smul_eq_mul, mul_comm]
  rw [eq,det_updateCol_sum,smul_eq_mul]

/-- Antisymmetry removes both inverse frames without assuming a field equation. -/
theorem two_replaced (E : Matrix ι ι ℝ) (i j : ι) (hne : i ≠ j) (U V : ι → ℝ) :
    ((E.updateCol j (E *ᵥ V)).updateCol i (E *ᵥ U)).det =
      (U i * V j - U j * V i) * E.det := by
  let C := fun k => E k j
  let Y := E *ᵥ V
  have zero (v : ι → ℝ) : ((E.updateCol i v).updateCol j v).det = 0 := by
    apply det_zero_of_column_eq hne
    intro k
    rw [updateCol_ne hne, updateCol_self, updateCol_self]
  have swap : ((E.updateCol j Y).updateCol i C).det = -(V i * E.det) := by
    have a := zero (C+Y)
    rw [det_updateCol_add,updateCol_comm _ hne,updateCol_comm _ hne,det_updateCol_add,
      det_updateCol_add] at a
    have z (v : ι → ℝ) : ((E.updateCol j v).updateCol i v).det = 0 := by
      rw [updateCol_comm _ hne.symm,zero]
    have own : E.updateCol j C = E := updateCol_eq_self _ _
    rw [z C,z Y,own] at a
    have k : (E.updateCol i Y).det = V i * E.det := one_replaced _ _ _
    linarith
  let W := U - U j • Pi.single j (1 : ℝ)
  have wj : W j = 0 := by simp [W]
  have wi : W i = U i := by simp [W,hne]
  have delta : (E.updateCol j Y) *ᵥ W = E *ᵥ W := by
    funext k
    apply Finset.sum_congr rfl
    intro t _
    by_cases h : t = j
    · rw [h,wj,mul_zero,mul_zero]
    · simp only [updateCol_ne h]
  have split : E *ᵥ U = (E.updateCol j Y) *ᵥ W + U j • C := by
    have g : U = W + U j • Pi.single j (1 : ℝ) := by simp [W]
    rw [delta]
    calc
      E *ᵥ U = E *ᵥ (W + U j • Pi.single j (1:ℝ)) := congrArg (E *ᵥ ·) g
      _ = E *ᵥ W + U j • C := by rw [mulVec_add,mulVec_smul,mulVec_single_one]; rfl
  change ((E.updateCol j Y).updateCol i (E *ᵥ U)).det = _
  rw [split,det_updateCol_add,det_updateCol_smul,swap,one_replaced,wi,
    show (E.updateCol j Y).det = V j * E.det from one_replaced _ _ _]
  ring

end TwoColumns

section SignedColumns

/-- One resolution works at every site, in both rulers, and for each column.
Apply to multiples of the common denominator. The multiplier is positive. -/
theorem same_resolution {ι : Type*} [Fintype ι] (x : ι → ℝ)
    {ε : ℝ} (small : 0 < ε) :
    ∃ n : ℕ, 0 < n ∧ ∀ i, ∃ a : ℤ, |(n:ℝ)*x i - a| < ε := by
  classical
  obtain ⟨q,hq⟩ := exists_nat_one_div_lt small
  let Q := q+1
  have pos : 0 < (Q : ℝ) := by dsimp [Q]; positivity
  have limit : 1 < (Q:ℝ) * ε := by
    have h : 1 / (Q:ℝ) < ε := by simpa [Q] using hq
    rw [mul_comm]
    exact (div_lt_iff₀ pos).mp h
  let y (k : ℕ) (i : ι) := Int.fract ((k:ℝ)*x i)
  have hn (k i) : 0 ≤ (Q:ℝ)*y k i :=
    mul_nonneg pos.le (Int.fract_nonneg _)
  let cell (k : ℕ) (i : ι) : Fin Q :=
    ⟨⌊(Q:ℝ)*y k i⌋₊, (Nat.floor_lt (hn k i)).mpr (by
      simpa using (mul_lt_mul_of_pos_left (Int.fract_lt_one ((k:ℝ)*x i)) pos))⟩
  have ordered : ∃ a b : ℕ, a < b ∧ cell a = cell b := by
    obtain ⟨a,b,d,h⟩ := Finite.exists_ne_map_eq_of_infinite cell
    rcases d.lt_or_gt with l|l
    · exact ⟨a,b,l,h⟩
    · exact ⟨b,a,l,h.symm⟩
  obtain ⟨a,b,lt,h⟩ := ordered
  refine ⟨b-a,Nat.sub_pos_of_lt lt,fun i => ?_⟩
  refine ⟨⌊(b:ℝ)*x i⌋-⌊(a:ℝ)*x i⌋,?_⟩
  have e : ⌊(Q:ℝ)*y a i⌋₊ = ⌊(Q:ℝ)*y b i⌋₊ := congrArg Fin.val (congrFun h i)
  have lo := Nat.floor_le (hn a i)
  have hi := Nat.lt_floor_add_one ((Q:ℝ)*y a i)
  rw [e] at lo hi
  have lo' := Nat.floor_le (hn b i)
  have hi' := Nat.lt_floor_add_one ((Q:ℝ)*y b i)
  rw [Nat.cast_sub lt.le,Int.cast_sub,sub_mul,
      show (b:ℝ)*x i-a*x i-(↑⌊(b:ℝ)*x i⌋-↑⌊(a:ℝ)*x i⌋) =
        y b i - y a i by unfold y Int.fract; ring]
  apply abs_lt.mpr
  constructor <;> apply (mul_lt_mul_iff_right₀ pos).mp <;> linarith

theorem locked_integer (i j : ℤ) (h : |(i:ℝ)-j| < 1) : i = j := by
  have h' : |i-j| < 1 := by
    rw [← Int.cast_lt (R := ℝ),Int.cast_abs,Int.cast_sub,Int.cast_one]
    exact h
  exact sub_eq_zero.mp (Int.abs_lt_one_iff.mp h')

/-- Apply to one concatenated signed list of the centre and the displaced
readings, or to the list for a derivative. No bound on the width is needed. -/
theorem occupied_round_sum {ι : Type*} [Fintype ι] (A I : ι → ℤ) (x : ι → ℝ)
    (zero : ∑ i, (A i : ℝ) * x i = 0)
    (small : ∑ i, |(A i : ℝ)| * |(I i : ℝ) - x i| < 1) :
    ∑ i, A i * I i = 0 := by
  apply locked_integer
  rw [Int.cast_zero,Int.cast_sum]
  simp only [Int.cast_mul]
  rw [← zero,← Finset.sum_sub_distrib]
  refine lt_of_le_of_lt (Finset.abs_sum_le_sum_abs _ _) ?_
  simpa only [← mul_sub,abs_mul] using small

theorem signed_threshold (x : ℝ) (i : ℤ) (h : |x-i| < 1/2) :
    ⌊x+1/2⌋ = i := by
  rw [abs_lt] at h
  exact Int.floor_eq_iff.mpr (by constructor <;> linarith)

/-- After the linear terms cancel, the same mixed term survives at
both ends. A central comparison alone does not test this term. -/
theorem paired_columns {ι : Type*} [Fintype ι]
    (C R B L : ι → ℝ) (M : ℝ)
    (balance : M * ∑ i, C i * L i = -∑ i, R i * B i)
    (s : ℝ) (hs : s^2 = 1) :
    (∑ i, (M*C i + s*R i)*(B i + s*L i)) -
    (∑ i, M*C i*B i) = ∑ i, R i*L i := by
  have expand (i : ι) :
      (M*C i+s*R i)*(B i+s*L i) =
        M*C i*B i+s*(M*(C i*L i)+R i*B i)+R i*L i := by
    linear_combination R i * L i * hs
  simp_rw [expand, Finset.sum_add_distrib, ← Finset.mul_sum]
  rw [Finset.sum_add_distrib, ← Finset.mul_sum, balance]
  ring

end SignedColumns

section OccupiedLoop
variable {X : Type*} [Fintype X] [DecidableEq X]
variable {K : Type*} [CommRing K] [StarRing K]

/-- On a joint contact the input pair is (x,x). Preserve all other
outcomes. The second list has not moved. -/
def lateList (U : Matrix X X K) : Matrix (X × X) X K :=
  Matrix.of fun y x => if y.2 = x ∧ y.1 ≠ x then U y.1 x else 0

theorem exact_late_list (U : Matrix X X K) (paid : Uᴴ * U = 1) :
    (lateList U)ᴴ * lateList U =
      diagonal (fun x => 1 - star (U x x) * U x x) := by
  ext i j
  rw [Matrix.mul_apply,Fintype.sum_prod_type]
  by_cases e : i = j
  · subst j
    rw [diagonal_apply_eq]
    have id (x : X) :
        ∑ y, (lateList U)ᴴ i (x,y) * lateList U (x,y) i =
          star (U x i) * U x i - (if x=i then star (U x i) * U x i else 0) := by
      by_cases h : x = i
      · simp [h,lateList]
      · simp [h,lateList]
    simp_rw [id, Finset.sum_sub_distrib]
    have base := congrArg (fun A : Matrix X X K => A i i) paid
    simpa [Matrix.mul_apply] using congrArg (fun b => b - star (U i i) * U i i) base
  · rw [diagonal_apply_ne _ e]
    apply Finset.sum_eq_zero
    intro x _
    apply Finset.sum_eq_zero
    intro y _
    by_cases h : y = i
    · simp [lateList,h,e]
    · simp [lateList,h]

/-- The charge difference of one two-point orbit of the old correction
has a sign, including in the presence of unobserved occupied memory. -/
theorem old_pair_gain (a b t : ℝ) :
    (1+t*a^2)*(1+t*b^2) - (1+t*a*b)^2 = t*(a-b)^2 := by ring

theorem no_signed_contrast {Y : Type*} [Fintype Y] (A B : Y → ℝ) (ha : ∀ x, 0 ≤ A x) (hb : ∀ x, 0 ≤ B x)
    {t : ℝ} (ht : 0 < t) :
    (∑ x, Real.log (1+t*(A x-B x)^2/(1+t*A x*B x)^2)) = 0 ↔ A = B := by
  have denom (x : Y) : 0 < (1+t*A x*B x)^2 := by
    have h := ha x
    have k := hb x
    positivity
  have nn (x : Y) : 0 ≤ Real.log (1+t*(A x-B x)^2/(1+t*A x*B x)^2) :=
    Real.log_nonneg (le_add_of_nonneg_right (by positivity))
  constructor
  · intro zero
    funext x
    by_contra h
    have sq := sq_pos_of_ne_zero (sub_ne_zero.mpr h)
    have pos := Real.log_pos (lt_add_of_pos_right (1:ℝ)
      (div_pos (mul_pos ht sq) (denom x)))
    have upper := Finset.single_le_sum
      (fun i (_ : i ∈ Finset.univ) => nn i) (Finset.mem_univ x)
    exact not_lt_of_ge (upper.trans_eq zero) pos
  · rintro rfl
    simp

theorem occupied_gain (a t : ℝ) :
    (1+t*a^2)*(1+t*(1-a)^2) - (1+t*a*(1-a))^2 =
      t*(1-2*a)^2 := by ring

theorem only_balanced_loses (a t : ℝ) (positive : 0 < t) :
    (1+t*a^2)*(1+t*(1-a)^2) = (1+t*a*(1-a))^2 ↔ a = 1/2 := by
  rw [← sub_eq_zero, occupied_gain, mul_eq_zero, or_iff_right positive.ne',
    sq_eq_zero_iff]
  constructor <;> intro h <;> linarith

/-- Replace one transition at a time. The other side of the loop
supplies nonnegative weights summing to one for every row. -/
theorem single_loop_error (f : X → X) (B W : X → X → ℝ)
    (pos : ∀ y x, 0 ≤ B y x) (cols : ∀ x, ∑ y, B y x = 1)
    (weight : ∀ x y, 0 ≤ W x y) (rows : ∀ x, ∑ y, W x y = 1) :
    ∑ x, ∑ y, |B y x - (if y=f x then 1 else 0)| * W x y ≤
      ∑ x, (1-B (f x) x) := by
  apply Finset.sum_le_sum
  intro x _
  have le : B (f x) x ≤ 1 := by
    rw [← cols x]
    exact Finset.single_le_sum (fun i (_ : i ∈ Finset.univ) => pos i x) (Finset.mem_univ _)
  have total : (∑ y, (1-B (f x) x)*W x y) = 1-B (f x) x := by
    rw [← Finset.mul_sum, rows x, mul_one]
  rw [← total]
  apply Finset.sum_le_sum
  intro y _
  apply mul_le_mul_of_nonneg_right _ (weight x y)
  by_cases e : y=f x
  · rw [if_pos e,e,abs_of_nonpos (sub_nonpos.mpr le)]
    exact le_of_eq (by ring)
  · rw [if_neg e,sub_zero,abs_of_nonneg (pos y x),le_sub_iff_add_le]
    have pair : ({y,f x} : Finset X) ⊆ Finset.univ := Finset.subset_univ _
    have h := Finset.sum_le_sum_of_subset_of_nonneg pair
      (fun i _ _ => pos i x)
    simpa [Finset.sum_pair e,cols] using h

end OccupiedLoop

section FiniteRegularity
variable {ι : Type*} [Fintype ι]

/-- The three inputs are unscaled forward differences on a single
staggered lattice. There is no smooth-field argument in this definition. -/
noncomputable def recordPolynomial (x : ℝ) (d : ι → ℝ) (H : Matrix ι ι ℝ) (u : ι → ℝ) : ℝ :=
  x + u ⬝ᵥ d + (u ⬝ᵥ H *ᵥ u - u ⬝ᵥ H.diag)/2

/-- Moving the origin by one step changes this polynomial by a pure
third difference, including all mixed directions and arbitrary offsets. -/
theorem move_record_origin [DecidableEq ι] (x : ℝ) (d : ι → ℝ)
    (H T : Matrix ι ι ℝ) (symm : H.IsSymm) (r : ι) (u : ι → ℝ) :
    recordPolynomial (x+d r) (d+H.col r) (H+T) u -
      recordPolynomial x d H (u+Pi.single r 1) =
      (u ⬝ᵥ T *ᵥ u - u ⬝ᵥ T.diag)/2 := by
  have cross : (H *ᵥ u) r = u ⬝ᵥ H.col r := by
    change H.row r ⬝ᵥ u = _
    rw [dotProduct_comm]
    have hc : H.row r = H.col r := funext fun i => symm.apply i r
    rw [hc]
  simp only [recordPolynomial, mulVec_add, mulVec_single_one, diag_add,
    add_mulVec, dotProduct_add, add_dotProduct, single_dotProduct, cross,
    col_apply, diag_apply]
  ring

theorem alternating_record (h : ℝ) (fine : 0 < h) :
    ((1+h^2)-(1-h^2))/(4*h^2) = 1/2 ∧
    ((1-h^2)-3*1+3*(1+h^2)-1)/h^3 = 2/h := by
  constructor <;> field_simp <;> ring

end FiniteRegularity

section ContinuedDetector
variable {X Y : Type*} [Fintype X] [Fintype Y] [DecidableEq X] [DecidableEq Y]

/-- The physical old input and the literal old time position can differ
at the last open stage. They coincide on every delayed name. Use the
same projection for the detector and its positive effect. -/
theorem continued_detector
    (u p q : Matrix X X ℝ) (U P Q : Matrix Y Y ℝ) (T W : Matrix Y X ℝ)
    (step : U*T = W*u) (left : Uᴴ*U = 1) (right : u*uᴴ = 1)
    (sp : pᴴ=p) (sq : qᴴ=q) (sP : Pᴴ=P) (sQ : Qᴴ=Q)
    (seen : P*T=T*p) (old : Q*W=W*q)
    (before : Q*T=W*q) (after : T*q=W*q) :
    let D := Q*U*P
    let d := q*u*p
    Tᴴ * D = d*Tᴴ ∧ Tᴴ * (Dᴴ*D) = (dᴴ*d)*Tᴴ := by
  have adj : Uᴴ*W=T*uᴴ := by
    calc
      Uᴴ*W = Uᴴ*(W*(u*uᴴ)) := by rw [right,Matrix.mul_one]
      _ = T*uᴴ := by
        rw [← Matrix.mul_assoc W,← step,← Matrix.mul_assoc,
          ← Matrix.mul_assoc,left,Matrix.one_mul]
  have link : (Q*U*P)*T=T*(q*u*p) := by
    rw [Matrix.mul_assoc,seen,← Matrix.mul_assoc,Matrix.mul_assoc Q,
      step,← Matrix.mul_assoc,old,← after]
    simp only [Matrix.mul_assoc]
  have back : (Q*U*P)ᴴ*T=T*(q*u*p)ᴴ := by
    simp only [Matrix.conjTranspose_mul,sP,sQ,sq,sp]
    rw [Matrix.mul_assoc,Matrix.mul_assoc Uᴴ,before,
      ← Matrix.mul_assoc Uᴴ,adj,← Matrix.mul_assoc,← Matrix.mul_assoc P,seen]
    simp only [Matrix.mul_assoc]
  have anchor := congrArg Matrix.conjTranspose back
  have transport := congrArg Matrix.conjTranspose link
  rw [Matrix.conjTranspose_mul _ T,Matrix.conjTranspose_mul T _,
      Matrix.conjTranspose_conjTranspose,Matrix.conjTranspose_conjTranspose] at anchor
  rw [Matrix.conjTranspose_mul,Matrix.conjTranspose_mul T] at transport
  dsimp only
  constructor
  · exact anchor
  · rw [← Matrix.mul_assoc,show Tᴴ * (Q*U*P)ᴴ = (q*u*p)ᴴ*Tᴴ from transport,
        Matrix.mul_assoc,anchor,← Matrix.mul_assoc]

end ContinuedDetector

section FirstUse

variable {X : Type*} [Fintype X] [DecidableEq X]

theorem first_product_nonneg {A B : Matrix X X ℝ} (ha : 0 ≤ A) (hb : 0 ≤ B) :
    0 ≤ trace (A * B) := by
  obtain ⟨C,rfl⟩ := CStarAlgebra.nonneg_iff_eq_star_mul_self.mp ha
  rw [Matrix.star_eq_conjTranspose, Matrix.mul_assoc, trace_mul_comm]
  exact ((Matrix.nonneg_iff_posSemidef.mp hb).mul_mul_conjTranspose_same C).trace_nonneg

/-- Reuse the actual returns or launch one copy of each old word.
Never put an unanswered active output back into the waiting space. -/
theorem renewal_gap (P Q D G S R U : Matrix X X ℝ)
    (unit : Uᴴ * U = 1) (full : U * Uᴴ = 1)
    (split : Q = 1 - P) (sharp : Q * Q = Q) (adj : Qᴴ = Q)
    (old : D ≤ P) (report : S ≤ D) (eligible : 0 ≤ S)
    (returns : 0 ≤ R) (fresh : R ≤ D) (reuse : trace (S * G) ≤ trace R)
    (input : 0 ≤ G) (bound : G ≤ 1) :
    let H := U * (R + Q * G * Q) * Uᴴ
    let a := trace R - trace (S * G)
    0 ≤ H ∧ H ≤ 1 ∧ 0 ≤ trace ((P-S) * G) ∧ 0 ≤ a ∧
    trace (P - D) + trace (D - S) ≤ trace (1 - H) + a ∧
    trace (1 - H) + a = trace (1 - G) + trace ((P-S) * G) := by
  have transported (A V : Matrix X X ℝ) (ha : 0 ≤ A) : 0 ≤ V * A * Vᴴ :=
    ((Matrix.nonneg_iff_posSemidef.mp ha).mul_mul_conjTranspose_same V).nonneg
  have upper : 0 ≤ Q * (1 - G) * Q := by
    simpa only [adj] using transported (1-G) Q (sub_nonneg.mpr bound)
  have hq : Q * (1 - G) * Q = Q - Q * G * Q := by
    rw [Matrix.mul_sub,Matrix.mul_one,Matrix.sub_mul,sharp]
  rw [hq] at upper
  have nonneg : 0 ≤ P - R := sub_nonneg.mpr (fresh.trans old)
  have eq : 1 - (R + Q * G * Q) = (P-R) + (Q - Q * G * Q) := by
    rw [split]
    abel
  have tr : trace (1 - U * (R + Q * G * Q) * Uᴴ) =
      trace (P-R) + trace (Q - Q * G * Q) := by
    rw [trace_sub, trace_mul_cycle, unit, Matrix.one_mul, ← trace_sub, eq, trace_add]
  dsimp only
  refine ⟨?_,?_,first_product_nonneg (sub_nonneg.mpr (report.trans old)) input,
    sub_nonneg.mpr reuse,?_,?_⟩
  · apply transported
    have good := transported G Q input
    rw [adj] at good
    exact add_nonneg returns good
  · rw [← sub_nonneg]
    have good := transported (1-(R + Q * G * Q)) U (eq.symm ▸ add_nonneg nonneg upper)
    rw [Matrix.mul_sub U,Matrix.mul_one, Matrix.sub_mul,full] at good
    exact good
  · have aux := first_product_nonneg eligible (sub_nonneg.mpr bound)
    rw [Matrix.mul_sub, Matrix.mul_one, trace_sub] at aux
    rw [tr,trace_sub P D, trace_sub D,trace_sub P R]
    linarith only [aux,(Matrix.nonneg_iff_posSemidef.mp upper).trace_nonneg]
  · have rt : trace (Q * G * Q) = trace (Q * G) := by rw [trace_mul_cycle,sharp]
    rw [tr,trace_sub Q,rt,trace_sub P,trace_sub,Matrix.sub_mul,trace_sub]
    rw [split,trace_sub,Matrix.sub_mul,Matrix.one_mul,trace_sub]
    ring

theorem renewal_budget (n : ℕ) (d e r a : ℕ → ℝ) (start : d 0 = 0)
    (loss : ∀ i < n, 0 ≤ e i) (gap : ∀ i ≤ n, 0 ≤ d i)
    (clip : ∀ i < n, 0 ≤ a i) (rank : ∀ i < n, r i ≤ d (i+1) + a i)
    (step : ∀ i < n, d (i+1) + a i ≤ d i + e i) :
    (∑ i ∈ Finset.range n, a i) ≤ ∑ i ∈ Finset.range n, e i ∧
      ∀ i < n, r i ≤ ∑ j ∈ Finset.range n, e j := by
  have h (k : ℕ) (hk : k ≤ n) :
      d k + (∑ i ∈ Finset.range k, a i) ≤ ∑ i ∈ Finset.range k, e i := by
    induction k with
    | zero => simp [start]
    | succ k ih =>
      rw [Finset.sum_range_succ,Finset.sum_range_succ]
      linarith only [step k hk, ih ((Nat.le_succ _).trans hk)]
  refine ⟨?_,?_⟩
  · linarith only [gap n le_rfl, h n le_rfl]
  intro i hi
  have s : 0 ≤ ∑ j ∈ Finset.range i, a j :=
    Finset.sum_nonneg fun j hj => clip j ((Finset.mem_range.mp hj).trans hi)
  have t : (∑ j ∈ Finset.range (i+1), e j) ≤ ∑ j ∈ Finset.range n, e j :=
    Finset.sum_le_sum_of_subset_of_nonneg (Finset.range_mono hi)
      fun j hj _ => loss j (Finset.mem_range.mp hj)
  have u := h (i+1) hi
  rw [Finset.sum_range_succ _ i] at u
  linarith only [rank i hi, u,s,t]

theorem no_hidden_use (P D : Matrix X X ℝ)
    (proj : (P-D) * (P-D) = P-D) (small : trace (P-D) < 1) : P = D := by
  have h : IsIdempotentElem ((P-D).toLin' : Module.End ℝ (X → ℝ)) := by
    change (P-D).toLin'.comp (P-D).toLin' = _
    rw [← Matrix.toLin'_mul,proj]
  have hp := (LinearMap.isProj_range_iff_isIdempotentElem (P-D).toLin').mpr h
  rw [← Matrix.trace_toLin'_eq, hp.trace] at small
  have ho : Module.finrank ℝ (LinearMap.range (P-D).toLin') < 1 := by
    exact_mod_cast small
  have zero : LinearMap.trace ℝ (X → ℝ) (P-D).toLin' = 0 := by
    rw [hp.trace, Nat.eq_zero_of_le_zero (Nat.le_of_lt_succ ho), Nat.cast_zero]
  apply sub_eq_zero.mp
  apply Matrix.toLin'.injective
  rw [map_zero]
  exact LinearMap.IsIdempotentElem.trace_eq_zero_iff h |>.mp zero

end FirstUse


section MovingLayers

/-- On the auxiliary cycle the lost alternating mode is genuine at
even length. For odd length twice the inverse is this finite polynomial. -/
theorem odd_layers {R : Type*} [NormedRing R] [NormOneClass R]
    (n : ℕ) (odd : Odd n) (T : R) (cycle : T^n = 1) (shift : ‖T‖ ≤ 1) :
    let B := ∑ j ∈ Finset.range n, (-T)^j
    B * (1+T) = 1+1 ∧ ‖B‖ ≤ n := by
  dsimp only
  constructor
  · rw [← sub_neg_eq_add, geom_sum_mul_neg, odd.neg_pow, cycle,sub_neg_eq_add]
  · apply (norm_sum_le _ _).trans
    have point (j : ℕ) : ‖(-T)^j‖ ≤ 1 := by
      apply (norm_pow_le _ _).trans
      rw [norm_neg]
      exact pow_le_one₀ (norm_nonneg _) shift
    have agg := Finset.sum_le_card_nsmul (Finset.range n) (fun i => ‖(-T)^i‖)
      1 (fun i _ => point i)
    simpa only [Finset.card_range,nsmul_eq_mul,mul_one] using agg

/-- In the maximum norm the square of the remaining error operator
contracts even when its one-step stencil has norm one. -/
theorem layer_bound {R : Type*} [NormedRing R] [NormOneClass R]
    (T Z : R) (unit : ‖T‖ ≤ 1) (short : ‖T^2‖ ≤ 1/2) :
    ‖Z‖ ≤ 4*‖(1+T)*Z‖ := by
  have estimate : ‖T^2*Z‖ ≤ 1/2*‖Z‖ :=
    (norm_mul_le _ _).trans (mul_le_mul_of_nonneg_right short (norm_nonneg _))
  have left : ‖1-T‖ ≤ 2 := by
    have h := norm_sub_le (1 : R) T
    rw [norm_one] at h
    linarith
  have right : ‖(1-T)*((1+T)*Z)‖ ≤ 2*‖(1+T)*Z‖ :=
    (norm_mul_le _ _).trans (mul_le_mul_of_nonneg_right left (norm_nonneg _))
  have eq : (1-T)*((1+T)*Z)+T^2*Z=Z := by
    rw [← mul_assoc,sub_mul,one_mul,mul_add T,mul_one,add_comm T (T*T),
      add_sub_add_right_eq_sub,
      ← sq,sub_mul,one_mul,sub_add_cancel]
  have h := norm_add_le ((1-T)*((1+T)*Z)) (T^2*Z)
  rw [eq] at h
  linarith only [h,estimate,right]

/-- The same sum and difference of the two fields control the two
remaining inverses at every frequency. -/
theorem layer_symbols (x : ℝ) :
    let d := 1+x^2-x/2
    d - (1-x)^2/2 = (1+x+x^2)/2 ∧ 15/16 ≤ d ∧ 3/8 ≤ (1+x+x^2)/2 := by
  dsimp only
  constructor
  · ring
  constructor
  · nlinarith [sq_nonneg (x-1/4)]
  · nlinarith [sq_nonneg (x+1/2)]

end MovingLayers

section TwoArms

noncomputable def armFactor (k t : ℝ) := 1+2*k*(1+t)+k^2*(1-t)^2

noncomputable def armRate (k t : ℝ) := (1-k*(1-t))/armFactor k t

theorem arm_expansion (k x : ℝ) :
    (1+k*(1+x)^2)*(1+k*(1-x)^2)=armFactor k (x^2) := by
  unfold armFactor
  ring

theorem arm_bounds (k t : ℝ) (hk : 0 < k) (small : k < 1/8)
    (lo : 0 ≤ t) (hi : t ≤ 1) :
    1 ≤ armFactor k t ∧ 1-6*k ≤ armRate k t ∧ armRate k t ≤ 1 := by
  have h : 0 ≤ 1-t := sub_nonneg.mpr hi
  have b : k^2*(1-t)^2 ≤ k := by
    apply le_trans (mul_le_mul_of_nonneg_left (show (1-t)^2 ≤ 1 by nlinarith) (sq_nonneg k))
    nlinarith
  have left : 1 ≤ armFactor k t := by
    unfold armFactor
    exact le_add_of_le_of_nonneg (le_add_of_nonneg_right (by positivity)) (by positivity)
  have right : armFactor k t ≤ 1+5*k := by
    unfold armFactor
    nlinarith only [b,mul_le_mul_of_nonneg_left hi hk.le]
  have pos : 0 < armFactor k t := zero_lt_one.trans_le left
  unfold armRate
  refine ⟨left,(le_div_iff₀ pos).mpr ?_,(div_le_iff₀ pos).mpr ?_⟩
  · nlinarith only [right,mul_le_mul_of_nonneg_left left hk.le,mul_nonneg hk.le lo]
  · linarith only [left,mul_nonneg hk.le h]

theorem arm_derivative (k t : ℝ) (pos : 0 < armFactor k t) :
    HasDerivAt (fun x => Real.log (armFactor k x)) (2*k*armRate k t) t := by
  have h := hasDerivAt_id' t
  have v : HasDerivAt (armFactor k) (2*k*(1-k*(1-t))) t := by
    have result := (((h.const_add 1).const_mul (2*k)).const_add 1).add
      (((h.const_sub 1).fun_pow 2).const_mul (k^2))
    convert result using 1
    norm_num
    ring
  convert v.log pos.ne' using 1
  unfold armRate
  ring

/-- The three unaffected integer columns supply the common factor.
w is the ratio of the threshold and frame scales. -/
theorem comparison_quantum (E : Matrix (Fin 4) (Fin 4) ℤ) (v : Fin 4 → ℤ)
    (j : Fin 4) (w : ℤ) :
    (((2*w) • E).updateCol j ((2:ℤ) • v)).det =
    16*w^3*(E.updateCol j v).det := by
  rw [Matrix.det_updateCol_smul_left, Matrix.det_updateCol_smul]
  rw [Fintype.card_fin]
  norm_num
  ring

theorem arm_integer_gap (m n b : ℕ) (k x y : ℝ) (gap : n < m)
    (step : (b:ℤ) ∣ (m:ℤ) - n)
    (budget : 6*k*m < b) (left : 1-6*k ≤ x) (right : y ≤ 1) :
    n*y < m*x := by
  have d := Int.le_of_dvd (sub_pos.mpr (show (n:ℤ) < m by exact_mod_cast gap)) step
  have aux : (n:ℤ)+b ≤ m := by linarith only [d]
  have h : (n:ℝ)+b ≤ m := by exact_mod_cast aux
  linarith only [h,budget,mul_le_mul_of_nonneg_left left (Nat.cast_nonneg m),
    mul_le_mul_of_nonneg_left right (Nat.cast_nonneg n)]

/-- On a pair of complementary readings every positive admissible
tariff gives the same strict ordering. -/
theorem arm_late (k t : ℝ) (hk : 0 < k) (small : k < 1/8)
    (lo : 0 ≤ t) (lt : t < 1/2) :
    armRate k (1-t) < armRate k t := by
  have hi : t ≤ 1 := by linarith
  have p := zero_lt_one.trans_le (arm_bounds k t hk small lo hi).1
  have q := zero_lt_one.trans_le (arm_bounds k (1-t) hk small
    (by linarith) (by linarith)).1
  unfold armRate
  rw [div_lt_div_iff₀ q p]
  unfold armFactor
  have neg : k^2*t^2-k^2*t+5*k-1 < 0 := by
    nlinarith only [small,mul_nonneg (sq_nonneg k) (mul_nonneg lo (sub_nonneg.mpr hi))]
  have pos := mul_pos hk (mul_pos_of_neg_of_neg
    (show 2*t-1 < 0 by linarith) neg)
  linarith only [pos]

/-- The scale of each actual transfer is retained in the sum. No common
normalization is required between different times. -/
theorem charged_balance {T : Type*} [Fintype T] [Nonempty T]
    (m n b : ℕ) (k : T → ℝ) (t : ℝ)
    (hk : ∀ i, 0 < k i) (small : ∀ i, k i < 1/8)
    (step : (b:ℤ) ∣ (m:ℤ) - n)
    (bm : ∀ i, 6*k i*m < b) (bn : ∀ i, 6*k i*n < b) (lo : 0 ≤ t) (hi : t ≤ 1) :
    (∑ i, k i * ((m:ℝ)*armRate (k i) t-(n:ℝ)*armRate (k i) (1-t))) = 0 ↔
    m=n ∧ (m=0 ∨ t=1/2) := by
  have x i := arm_bounds (k i) t (hk i) (small i) lo hi
  have y i := arm_bounds (k i) (1-t) (hk i) (small i) (by linarith) (by linarith)
  have strict (f : T → ℝ) (neg : ∀ i, f i < 0) :
      (∑ i, k i * f i) ≠ 0 :=
    ne_of_lt (Finset.sum_neg (fun i _ => mul_neg_of_pos_of_neg (hk i) (neg i))
      Finset.univ_nonempty)
  have strict' (f : T → ℝ) (pos : ∀ i, 0 < f i) :
      (∑ i, k i * f i) ≠ 0 :=
    ne_of_gt (Finset.sum_pos (fun i _ => mul_pos (hk i) (pos i)) Finset.univ_nonempty)
  constructor
  · intro eq
    have same : m=n := by
      rcases lt_trichotomy m n with h|h|h
      · have opp : (b:ℤ) ∣ (n:ℤ) - m := by
          rw [← neg_sub]
          exact dvd_neg.mpr step
        exact (strict _ (fun i => sub_neg.mpr
          (arm_integer_gap n m b _ _ _ h opp (bn i) (y i).2.1 (x i).2.2)) eq).elim
      · exact h
      · exact (strict' _ (fun i => sub_pos.mpr
          (arm_integer_gap m n b _ _ _ h step (bm i) (x i).2.1 (y i).2.2)) eq).elim
    refine ⟨same,?_⟩
    subst n
    by_cases z : m=0
    · exact Or.inl z
    right
    have hm : 0 < (m:ℝ) := by exact_mod_cast (Nat.pos_of_ne_zero z)
    rcases lt_trichotomy t (1/2) with h|h|h
    · exact (strict' _ (fun i => sub_pos.mpr (mul_lt_mul_of_pos_left
        (arm_late _ _ (hk i) (small i) lo h) hm)) eq).elim
    · exact h
    · have rev i : armRate (k i) t < armRate (k i) (1-t) := by
        simpa only [sub_sub_cancel] using (arm_late _ (1-t) (hk i) (small i)
          (by linarith) (by linarith))
      exact (strict _ (fun i => sub_neg.mpr (mul_lt_mul_of_pos_left (rev i) hm)) eq).elim
  · rintro ⟨rfl,z|rfl⟩
    · simp [z]
    · rw [show (1:ℝ)-1/2 = 1/2 by norm_num]
      simp

/-- Equality of the actual smooth derivatives is equivalent to an
integer identity. The reference has its own equation, also retained. -/
theorem arm_balance (m n b : ℕ) (k t : ℝ) (hk : 0 < k) (small : k < 1/8)
    (step : (b:ℤ) ∣ (m:ℤ) - n)
    (bm : 6*k*m < b) (bn : 6*k*n < b) (lo : 0 ≤ t) (hi : t ≤ 1) :
    deriv (fun x => (m:ℝ)*Real.log (armFactor k x) +
      (n:ℝ)*Real.log (armFactor k (1-x))) t = 0 ↔
    m=n ∧ (m=0 ∨ t=1/2) := by
  obtain ⟨p,x1,x2⟩ := arm_bounds k t hk small lo hi
  obtain ⟨q,y1,y2⟩ := arm_bounds k (1-t) hk small (by linarith) (by linarith)
  have p0 := zero_lt_one.trans_le p
  have q0 := zero_lt_one.trans_le q
  have d := ((arm_derivative k t p0).const_mul (m:ℝ)).add
    (((arm_derivative k (1-t) q0).comp t ((hasDerivAt_id' t).const_sub 1)).const_mul (n:ℝ))
  have hd : deriv (fun x => (m:ℝ)*Real.log (armFactor k x) +
      (n:ℝ)*Real.log (armFactor k (1-x))) t =
      (2*k)*((m:ℝ)*armRate k t-(n:ℝ)*armRate k (1-t)) := by
    refine d.deriv.trans ?_
    ring
  rw [hd, show 2*k=k*2 by ring,mul_assoc,mul_left_comm k (2:ℝ),mul_eq_zero,
    or_iff_right (by norm_num : (2:ℝ) ≠ 0)]
  simpa only [Fintype.sum_unique] using
    (charged_balance m n b (fun _ : Unit => k) t (fun _ => hk) (fun _ => small)
      step (fun _ => bm) (fun _ => bn) lo hi)

end TwoArms

section MeasuredScale

/-- Repeating the smaller physical increment pays for the same change
of the mean as one copy of the larger increment. -/
theorem equalized_step (A M b : ℝ) (ha : 0 < A) (hm : 0 < M)
    (hb : b*A=M) : b/M=1/A := by
  exact (div_eq_div_iff hm.ne' ha.ne').mpr (by rw [hb,one_mul])

/-- A bound on the two independently measured contrasts gives a uniform
inverse response in angular units. -/
theorem angle_margin (t r : ℝ) (lo : r ≤ t) (hi : r ≤ 1-t) :
    4*r*(1-r) ≤ 4*t*(1-t) := by
  nlinarith only [mul_nonneg (sub_nonneg.mpr lo) (sub_nonneg.mpr hi)]

/-- Scaling the true sensor directions by a small common factor does not
suppress the transported error after the actual inverse has been applied. -/
theorem inverse_error (s m r e d : ℝ) (hs : 0 < s) (hm : 0 < m)
    (hr : 0 ≤ r) (bound : d ≤ s*e) :
    (1+r/(s*m))*d ≤ (s+r/m)*e := by
  calc
    _ ≤ (1+r/(s*m))*(s*e) := mul_le_mul_of_nonneg_left bound (by positivity)
    _ = _ := by field_simp

end MeasuredScale

section OldAddresses

variable {I J : Type} [Fintype I] [Fintype J] [DecidableEq I] [DecidableEq J]

/-- The physical question is the sum modulo two of occupied signs.
All the signs survive and are returned individually. -/
def question (x : I → J → ZMod 2) : I → ZMod 2 := fun i => ∑ j, x i j

/-- Pick one unread sign in each family from the *joint* early transcript.
The weight may be an arbitrary function of that transcript. No statistical
independence of the two successive decisions is assumed. -/
theorem early_count (slot : (I → J → ZMod 2) → I → J)
    (w : (I → J → ZMod 2) → ℝ)
    (early : ∀ x y, (∀ i j, j ≠ slot x i → y i j = x i j) →
       slot y = slot x ∧ w y = w x) (f : (I → ZMod 2) → ℝ) :
    (Fintype.card (I → ZMod 2) : ℝ) * ∑ x, w x * f (question x) =
    (∑ x, w x) * ∑ b, f b := by
  let shift (d : I → ZMod 2) (x : I → J → ZMod 2) :=
    fun i j => x i j + if j = slot x i then d i else 0
  have keep (d x) : slot (shift d x) = slot x ∧ w (shift d x) = w x :=
    early x _ (by intro i j hj; simp [shift, hj])
  have undo (d x) : shift (-d) (shift d x) = x := by
    funext i j
    change shift d x i j + (if j = slot (shift d x) i then (-d) i else 0) = _
    rw [(keep d x).1]
    by_cases h : j = slot x i
    · simp only [shift, if_pos h, Pi.neg_apply, add_neg_cancel_right]
    · simp only [shift, if_neg h, add_zero]
  have readout (d x) : question (shift d x) = question x + d := by
    funext i
    simp [question, shift, Finset.sum_add_distrib]
  have same (d : I → ZMod 2) :
      (∑ x, w x * f (question x + d)) = ∑ x, w x * f (question x) := by
    let e : Equiv.Perm (I → J → ZMod 2) :=
      ⟨shift d, shift (-d), undo d, by simpa using (undo (-d))⟩
    apply Fintype.sum_equiv e
    intro x
    change _ = w (shift d x) * f (question (shift d x))
    rw [(keep d x).2, readout]
  calc
    _ = ∑ d, ∑ x, w x * f (question x + d) := by
      simp_rw [same]
      simp [nsmul_eq_mul]
    _ = _ := by
      rw [Finset.sum_comm, Finset.sum_mul]
      refine Finset.sum_congr rfl ?_
      intro x _
      rw [← Finset.mul_sum]
      exact congrArg (w x * ·) (Equiv.sum_comp (Equiv.addLeft (question x)) f)

end OldAddresses

section Renewal
variable {X : Type*}

/-- The old witness goes through a whole turn. Inverting that turn
on the other address tests its own fixed names, with no choice of phase. -/
theorem reciprocal_turn (p : Equiv.Perm X) (a : X) :
    p.symm a = a ↔ p a = a := by
  constructor
  · intro h
    exact (congrArg p h).symm.trans (p.apply_symm_apply a)
  · intro h
    exact (congrArg p.symm h).symm.trans (p.symm_apply_apply a)

/-- Every compulsory request on either side must fit among *all* exact
replies of the other. An involutive service suffices in both directions,
including when the two compulsory sets have different sizes. -/
theorem local_receipts (L R A B : Finset X) (a : A ⊆ L) (b : B ⊆ R)
    (apart : Disjoint L R) :
    (∃ e : Equiv.Perm X, Function.Involutive e ∧
      (∀ x ∈ A, e x ∈ R) ∧ (∀ x ∈ B, e x ∈ L) ∧
      (∀ x, x ∉ L → x ∉ R → e x = x)) ↔
      A.card ≤ R.card ∧ B.card ≤ L.card := by
  classical
  constructor
  · rintro ⟨e,_,u,v,_⟩
    constructor
    · rw [← Finset.card_image_of_injective A e.injective]
      exact Finset.card_le_card (Finset.image_subset_iff.mpr u)
    · rw [← Finset.card_image_of_injective B e.injective]
      exact Finset.card_le_card (Finset.image_subset_iff.mpr v)
  rintro ⟨u,v⟩
  obtain ⟨S,as',sl,sc⟩ := Finset.exists_subsuperset_card_eq a
    (le_max_left A.card B.card) (max_le (Finset.card_le_card a) v)
  obtain ⟨T,bt,tr,tc⟩ := Finset.exists_subsuperset_card_eq b
    (le_max_right A.card B.card) (max_le u (Finset.card_le_card b))
  have d : ∀ x ∈ T, x ∉ S := fun _ hx hs ↦ Finset.disjoint_left.mp apart (sl hs) (tr hx)
  let g : S ≃ T := Fintype.equivOfCardEq (by simp only [Fintype.card_coe,sc,tc])
  let f (x : X) := if h : x ∈ S then (g ⟨x,h⟩).val
      else if k : x ∈ T then (g.symm ⟨x,k⟩).val else x
  have left (x : S) : f x = g x := by simp [f,x.property]
  have right (x : T) : f x = g.symm x := by simp [f,d x x.property,x.property]
  have inv : Function.Involutive f := by
    intro x
    by_cases hs : x ∈ S
    · let y : S := ⟨x,hs⟩
      rw [show f x = g y from left y,right,g.symm_apply_apply]
    by_cases ht : x ∈ T
    · let y : T := ⟨x,ht⟩
      rw [show f x = g.symm y from right y,left,g.apply_symm_apply]
    simp [f,hs,ht]
  refine ⟨⟨f,f,inv,inv⟩,inv,?_,?_,?_⟩
  · intro x hx
    change f x ∈ R
    rw [show f x = g ⟨x,as' hx⟩ from left ⟨x,as' hx⟩]
    exact tr (g ⟨x,as' hx⟩).property
  · intro x hx
    change f x ∈ L
    rw [show f x = g.symm ⟨x,bt hx⟩ from right ⟨x,bt hx⟩]
    exact sl (g.symm ⟨x,bt hx⟩).property
  · intro x hl hr
    change f x = x
    have hs : x ∉ S := fun h ↦ hl (sl h)
    have ht : x ∉ T := fun h ↦ hr (tr h)
    simp [f,hs,ht]

/-- Threshold addresses 0,...,L-1. The positive ones have k < cut.
Swapping to a neighbour changes the sign at exactly the two stated places. -/
theorem crossing_addresses (L cut k : ℕ) (lo : 0 < cut) (hi : cut < L) :
    ((∃ j < L, (j + 1 = k ∨ k + 1 = j) ∧ ¬ (j < cut ↔ k < cut)) ↔
      k = cut - 1 ∨ k = cut) := by
  constructor
  · rintro ⟨j,hj,near,change⟩
    omega
  · rintro (e | e)
    · exact ⟨cut,hi,by omega,by omega⟩
    · exact ⟨cut - 1,by omega,by omega,by omega⟩

/-- Actual scale in units per value of the old signs and one path.
No adjustable number of extra places. -/
theorem local_density (n sites e : ℝ) (hn : 0 < n) :
    128 * (2*n^12)^4 / n^8 * |e| ≤ 96 * 192 * sites * (16*n^12)^3 ↔
      |e| ≤ 36864 * sites / n^4 := by
  rw [le_div_iff₀ (by positivity)]
  have h : 0 < 2048*n^36 := by positivity
  refine Iff.trans ?_ (mul_le_mul_iff_right₀ h)
  rw [show 128 * (2*n^12)^4 / n^8 * |e| = 2048*n^36 * (|e| * n^4) by field_simp; ring,
      show 96 * 192 * sites * (16*n^12)^3 = 2048*n^36 * (36864*sites) by ring]

end Renewal

section RawWitness
open Filter

/-- On the actual cylinders each extra letter B contributes one more
power of p. The filter may depend arbitrarily on all the letters. -/
theorem bounded_tally (p : ℝ) (hp : 0 < p) (hp1 : p ≤ 1)
    {W : Type*} (n k : ℕ) (b : W → ℕ) (ok : Finset W)
    (size : ok.card ≤ 2^n)
    (balance : ∀ w ∈ ok, n ≤ 2*b w + k) :
    (∑ w ∈ ok, p^(n+b w))^2 * p^k ≤ (4*p^3)^n := by
  let t := Real.sqrt (p^(3*n)/p^k)
  have ht : t^2 = p^(3*n)/p^k := Real.sq_sqrt (by positivity)
  have h : (∑ w ∈ ok, p^(n+b w)) ≤ (2:ℝ)^n*t := by
    calc
      _ ≤ ∑ _w ∈ ok, t := by
        apply Finset.sum_le_sum
        intro w hw
        have s : (p^(n+b w))^2 ≤ t^2 := by
          rw [ht, le_div_iff₀ (by positivity), ← pow_mul,← pow_add]
          apply pow_le_pow_of_le_one hp.le hp1
          have := balance w hw
          omega
        exact (sq_le_sq₀ (by positivity) (Real.sqrt_nonneg _)).mp s
      _ = (ok.card:ℝ)*t := by simp [nsmul_eq_mul]
      _ ≤ _ := mul_le_mul_of_nonneg_right (by exact_mod_cast size) (Real.sqrt_nonneg _)
  calc
    _ ≤ ((2:ℝ)^n*t)^2 * p^k :=
      mul_le_mul_of_nonneg_right (pow_le_pow_left₀ (by positivity) h _) (by positivity)
    _ = _ := by
      rw [mul_pow,ht,mul_assoc,div_mul_cancel₀ _ (by positivity),mul_pow,
          ← pow_mul,← pow_mul, Nat.mul_comm n 2,pow_mul]
      norm_num

/-- Catalogue-free access to a single successful continuation is
weaker than a nonzero raw response through refinement. -/
theorem positive_raw_excludes_bound (p : ℝ) (hp : 0 < p) (gold : p+p^2=1)
    (k : ℕ) (response : ℕ → ℝ) (δ : ℝ) (hδ : 0 < δ)
    (live : ∀ᶠ n in atTop, δ ≤ response n) :
    ¬ (∀ᶠ n in atTop, (response n)^2 * p^k ≤ (4*p^3)^n) := by
  intro cap
  have hm : p ≠ p^2 := by
    intro e
    have e' : p = 1/2 := by linarith
    rw [e'] at gold
    norm_num at gold
  have gap : 4*p^3 < 1 := by
    have h : 0 < (p-p^2)^2 := sq_pos_of_ne_zero (sub_ne_zero.mpr hm)
    nlinarith [congrArg (fun a : ℝ ↦ a^2) gold]
  have h := tendsto_pow_atTop_nhds_zero_of_lt_one (by positivity : 0 ≤ 4*p^3) gap
  have small := h.eventually (gt_mem_nhds (by positivity : 0 < δ^2*p^k))
  obtain ⟨n, hn, he, hs⟩ := (live.and (cap.and small)).exists
  exact hs.not_ge ((mul_le_mul_of_nonneg_right (pow_le_pow_left₀ hδ.le hn 2)
      (by positivity : 0 ≤ p^k)).trans he)

/-- Changing the old reference sign itself must also be tested. One
orientation uses it reversed and the other does not. All other positions
see the usual derivative. -/
theorem reference_sign (j : ℝ) (hj : 0 < j) (d : ℝ) :
    (2*(j-1)*d+d-d)/(2*j) = (1-1/j)*d := by
  field_simp
  ring

/-- A last, unannounced letter is a genuine physical choice only if it
can still send one old contact to either holder. The installer may have
seen *all* earlier letters. -/
theorem unset_letters (X : Type*) (left right : X → X) (balance : X → ℤ)
    (free : ∀ x, (balance (left x) = balance x + 1 ∧
                    balance (right x) = balance x - 1) ∨
                 (balance (left x) = balance x - 1 ∧
                    balance (right x) = balance x + 1)) (steps : ℕ) (x : X) :
    ∃ w : List Bool, w.length = steps ∧
      |balance (w.foldl (fun a b ↦ if b then left a else right a) x)| =
        |balance x| + (steps : ℤ) := by
  induction steps generalizing x with
  | zero => exact ⟨[],rfl,by simp⟩
  | succ n ih =>
    have one : ∃ b : Bool, |balance (if b then left x else right x)| = |balance x| + 1 := by
      rcases free x with ⟨hl,hr⟩|⟨hl,hr⟩
      · by_cases h : 0 ≤ balance x
        · exact ⟨true,by simp [hl,abs_of_nonneg h,abs_of_nonneg (by omega : 0 ≤ balance x+1)]⟩
        · exact ⟨false,by simp only [Bool.false_eq_true,if_false,hr,
            abs_of_neg (by omega : balance x < 0),abs_of_neg (by omega : balance x-1 < 0)]; omega⟩
      · by_cases h : 0 ≤ balance x
        · exact ⟨false,by simp [hr,abs_of_nonneg h,abs_of_nonneg (by omega : 0 ≤ balance x+1)]⟩
        · exact ⟨true,by simp only [if_true,hl,
            abs_of_neg (by omega : balance x < 0),abs_of_neg (by omega : balance x-1 < 0)]; omega⟩
    obtain ⟨b,grow⟩ := one
    obtain ⟨w,l,h⟩ := ih (if b then left x else right x)
    refine ⟨b::w, by simp [l], ?_⟩
    rw [List.foldl_cons,h,grow,Int.natCast_succ]
    ring

end RawWitness


section StableAnswer

variable {X Y : Type*} [Fintype X] [Fintype Y]

/-- The new and old indicators are only the two *active* reports.
Nothing is assumed about a word on which the device did not fire.
No diagonal assumption is imposed on the proposed common answer. -/
theorem report_conflict (h : Matrix X X ℝ) (H : Matrix Y Y ℝ)
    (T : Matrix Y X ℝ) (old : Matrix X X ℝ) (fresh : Matrix Y Y ℝ)
    (off : h * old = 0) (on : fresh * H = fresh) :
    fresh * (H*T - T*h) * old = fresh * T * old := by
  rw [Matrix.mul_sub, Matrix.sub_mul, ← Matrix.mul_assoc fresh H, on]
  simp [Matrix.mul_assoc, off]

variable [DecidableEq X] [DecidableEq Y]

/-- A negative report at any old name has at least one affirmative
descendant. A single positive effect transported by the actual projection
rules this out even if a cylinder has arbitrarily small weight. -/
theorem balanced_child (h : Matrix X X ℝ) (H : Matrix Y Y ℝ)
    (T : Matrix Y X ℝ) (f : X → ℝ) (b : Y → ℝ)
    (sh : hᴴ=h) (sH : Hᴴ=H) (same : Tᴴ * H = h * Tᴴ)
    (off : h * diagonal f = 0) (on : diagonal b * H = diagonal b)
    (issued : ∀ x, f x ≠ 0 → ∃ y, b y ≠ 0 ∧ T y x ≠ 0) : f = 0 := by
  have tr := congrArg Matrix.conjTranspose same
  rw [Matrix.conjTranspose_mul, Matrix.conjTranspose_mul,
      Matrix.conjTranspose_conjTranspose, sH, sh] at tr
  have no := report_conflict h H T (diagonal f) (diagonal b) off on
  rw [tr,sub_self,Matrix.mul_zero,Matrix.zero_mul] at no
  ext x
  by_contra fail
  obtain ⟨y,hy,ht⟩ := issued x fail
  have hit := congrArg (fun M : Matrix Y X ℝ ↦ M y x) no
  simp only [Matrix.zero_apply,Matrix.mul_diagonal,Matrix.diagonal_mul] at hit
  exact mul_ne_zero (mul_ne_zero hy ht) fail hit.symm

/-- On the diagonal service tests the extreme word bounds the original
unit probe. The loss and transport errors are included in the gap. -/
theorem extreme_service (D t e B r : ℝ) (ht : 0 < t)
    (mark : |D - t * e| ≤ r) (serves : |D| ≤ B) :
    |e| ≤ (B + r)/t := by
  rw [le_div_iff₀ ht,mul_comm,← abs_of_pos ht,← abs_mul]
  have a := abs_add_le D (-(D - t * e))
  rw [abs_neg,show D + -(D-t*e)=t*e by ring] at a
  exact a.trans (add_le_add serves mark)

end StableAnswer

section OneReply

/-- One reply, reversible decoding on either line, exact agreement at
every name for which the adjacent reading makes no difference.
There is no restriction on the reply at an undecided reading. -/
theorem later_choice {X : Type*} [Fintype X] [DecidableEq X]
    (L U M V : Finset X)
    (left : L ⊆ U) (right : M ⊆ V) :
    (∃ (s : Equiv.Perm X) (A : Finset X),
        L ⊆ A ∧ A ⊆ U ∧ M ⊆ A.image s ∧ A.image s ⊆ V) ↔
      L.card ≤ V.card ∧ M.card ≤ U.card := by
  classical
  constructor
  · rintro ⟨s,A,l,u,m,v⟩
    have h := Finset.card_image_of_injective A s.injective
    exact ⟨(Finset.card_le_card l).trans (h ▸ Finset.card_le_card v),
      (Finset.card_le_card m).trans (by rw [h]; exact Finset.card_le_card u)⟩
  rintro ⟨lv,mu⟩
  obtain ⟨A,l,u,a⟩ := Finset.exists_subsuperset_card_eq left
    (le_max_left L.card M.card) (max_le (Finset.card_le_card left) mu)
  obtain ⟨B,m,v,b⟩ := Finset.exists_subsuperset_card_eq right
    (le_max_right L.card M.card) (max_le lv (Finset.card_le_card right))
  let e : A ≃ B := Fintype.equivOfCardEq (by simp only [Fintype.card_coe,a,b])
  have eq : A.image e.extendSubtype = B := by
    have sub : A.image e.extendSubtype ⊆ B :=
      Finset.image_subset_iff.mpr (fun x hx ↦ e.extendSubtype_mem x hx)
    apply Finset.eq_of_subset_of_card_le sub
    rw [Finset.card_image_of_injective A e.extendSubtype.injective,a,b]
  exact ⟨e.extendSubtype,A,l,u,by rwa [eq],by rwa [eq]⟩

/-- Each marked loss allows two assignments of c per old axis.
The intervals on the two sides can both use this freedom. -/
theorem one_bit_bound (n sites d : ℝ) (hn : 0 < n) :
    64 * (2*n^12)^4 / n^8 * |d| ≤ 2*512*192*sites*(16*n^12)^3 ↔
      |d| ≤ 786432 * sites / n^4 := by
  rw [le_div_iff₀ (by positivity)]
  have h : 0 < 1024*n^36 := by positivity
  refine Iff.trans ?_ (mul_le_mul_iff_right₀ h)
  rw [show 64 * (2*n^12)^4 / n^8 * |d| = 1024*n^36 * (|d| * n^4) by field_simp; ring,
      show 2*512*192*sites*(16*n^12)^3 = 1024*n^36 * (786432*sites) by ring]


/-- One registered sign crosses the cut. The observer may use any retained
memory. The unannounced exchange acts only on the two sign outcomes.
The sum of the two unnormalised memory states cannot carry the new message. -/
theorem hidden_flip {V : Type*} [AddCommMonoid V] (D E : V →+ ℝ)
    (a b c d : V) (prior : a + b = c + d) :
    let x := (D c + E d) - (D a + E b)
    let y := (D d + E c) - (D b + E a)
    x + y = 0 ∧ ¬ (0 < x ∧ 0 < y) := by
  have hd := congrArg D prior
  have he := congrArg E prior
  simp only [map_add] at hd he
  dsimp only
  constructor
  · linarith
  · rintro ⟨h,k⟩
    linarith

/-- After the real amendment the ordinary comparator can undo the
dependence on the new signature if the two recipients may see different
pairs. Matching the former signature alone then suffices. -/
theorem visible_other_pair (m oldSeen newSeen : Bool) :
    (((m ^^ oldSeen) ^^ oldSeen) ^^ newSeen) ^^ newSeen = m := by
  cases m <;> cases oldSeen <;> cases newSeen <;> rfl

/-- With the same nonzero target c the central count difference is one
sixteenth of the total. Exactly 24 triples per eight origins can use each
margin. Keep the factor of two for the two sides. -/
theorem calibrated_sign_bound (n sites d : ℝ) (hn : 0 < n) :
    64 * (2*n^12)^4 / n^8 * |d| / 16 ≤ 2*(24/8)*192*sites*(16*n^12)^3 ↔
      |d| ≤ 73728 * sites / n^4 := by
  rw [le_div_iff₀ (by positivity)]
  have h : 0 < 64*n^36 := by positivity
  refine Iff.trans ?_ (mul_le_mul_iff_right₀ h)
  rw [show 64 * (2*n^12)^4 / n^8 * |d| / 16 = 64*n^36 * (|d| * n^4) by field_simp; ring,
      show 2*(24/8)*192*sites*(16*n^12)^3 = 64*n^36 * (73728*sites) by ring]

/-- Even if the encoding can mix the message with the occupied address,
a fixed value of the one presented sign has exactly N slots. Opposite
certified answers must decode into different old message sectors. -/
theorem filled_sign {𝕜 K W : Type*} [Field 𝕜]
    [AddCommGroup K] [Module 𝕜 K] [FiniteDimensional 𝕜 K]
    [AddCommGroup W] [Module 𝕜 W]
    (j : K →ₗ[𝕜] W) (inj : Function.Injective j)
    (p : W →ₗ[𝕜] W) (A B : Submodule 𝕜 K)
    (old : ∀ x ∈ A, p (j x) = j x)
    (other : ∀ x ∈ B, p (j x) = 0) (a u : ℕ)
    (ha : Module.finrank 𝕜 A = a)
    (hu : Module.finrank 𝕜 B + u = Module.finrank 𝕜 K) :
    a ≤ u := by
  have hd : Disjoint A B := by
    rw [Submodule.disjoint_def]
    intro x hx hy
    apply inj
    rw [map_zero,← old x hx,other x hy]
  have := Submodule.finrank_add_finrank_le_of_disjoint hd
  omega

/-- Before the final comparison either fine address is possible. The two
crossings are the cut and the return from the last number to the first. -/
theorem more_precise (L cut k : ℕ) (lo : 0 < cut) (hi : cut < L) (hk : k < L) :
    (¬ (k < cut ↔ (if k+1=L then 0 else k+1) < cut)) ↔
      k+1 = cut ∨ k+1 = L := by
  split <;> omega

/-- The same established verdict in the old and new versions. No access to
the eventual choice of version at the time of registering the polarity. -/
theorem old_verdict (old c b d : Bool) :
    ((b == d) = (old == c)) ↔ (b ^^ d ^^ c) = old := by
  cases old <;> cases c <;> cases b <;> cases d <;> decide

/-- Two possible values of one actual encounter differ by 1/M. -/
theorem pending_price (n sites d : ℝ) (hn : 0 < n) :
    32 * (2*n^12)^4 / n^8 * |d| / 16 ≤ 2*(24/8)*192*sites*(16*n^12)^3 ↔
      |d| ≤ 147456 * sites / n^4 := by
  have he := calibrated_sign_bound n sites (d/2) hn
  rw [abs_div, abs_of_pos (show (0:ℝ) < 2 by norm_num)] at he
  rw [show 32 * (2*n^12)^4 / n^8 * |d| / 16 =
      64 * (2*n^12)^4 / n^8 * (|d|/2) / 16 by ring, he]
  rw [div_le_iff₀ (by norm_num)]
  rw [show 73728 * sites / n^4 * 2 = 147456 * sites / n^4 by ring]

/-- One site on each release. No convergence rate or control on the other
sites is needed once the continuum residual is continuous. -/
theorem dense_pending {X : Type*} [TopologicalSpace X]
    (E : X → ℝ) (p : ℕ → X) (b : ℕ → ℝ)
    (cont : Continuous E)
    (visit : ∀ U : Set X, IsOpen U → U.Nonempty → ∀ k : ℕ, ∃ j ≥ k, p j ∈ U)
    (test : ∀ j, |E (p j)| ≤ b j)
    (small : ∀ d : ℝ, 0 < d → ∃ k, ∀ j ≥ k, b j < d) :
    ∀ x, E x = 0 := by
  intro x
  by_contra h
  have pos : 0 < |E x| := abs_pos.mpr h
  obtain ⟨k,hk⟩ := small (|E x|/2) (by positivity)
  have op : IsOpen {y | |E x|/2 < |E y|} :=
    isOpen_lt continuous_const cont.abs
  obtain ⟨j,hj,hs⟩ := visit _ op ⟨x,show |E x|/2 < |E x| by linarith⟩ k
  exact (not_lt_of_ge (test j)) (lt_trans (hk j hj) hs)

/-- The same two occupied words, with either of the last two letters omitted.
The selected fine number is chosen by a permutation of the late request bit.
A wrong last claim is among the inputs to the first comparison. -/
theorem omit_one {J : Type} (v t z : J → Bool) (u x w old e : Bool)
    (delivered : Bool → Bool) :
    (∃ flip : Bool, ∀ q : Bool,
      ((v,if q then u else old) = (t,if q then x else e) ↔
      ((fun j => z j ^^ t j ^^ v j),
       if q then w ^^ x ^^ u else delivered (q ^^ flip)) =
      (z,if q then w else e))) ↔
    (v = t → ∃ s, delivered s = old) := by
  have is_match : (fun j => z j ^^ t j ^^ v j) = z ↔ v = t := by
    simpa using checked_displacement v t z false false false
  have same (a b c : Bool) : ((a = c ↔ b = c) ↔ b = a) := by
    cases a <;> cases b <;> cases c <;> decide
  constructor
  · rintro ⟨flip,h⟩ ok
    have h0 := h false
    simp only [Bool.false_eq_true, ↓reduceIte, Bool.false_xor, Prod.mk.injEq,
      is_match] at h0
    simp only [ok, true_and] at h0
    exact ⟨flip,(same _ _ _).mp h0⟩
  · intro h
    by_cases ok : v = t
    · obtain ⟨s,hs⟩ := h ok
      refine ⟨s,?_⟩
      intro q
      cases q
      · simp only [Bool.false_eq_true, ↓reduceIte, Bool.false_xor, Prod.mk.injEq,
          is_match, hs]
      · have ht : (w ^^ x ^^ u) = w ↔ u = x := by
          cases w <;> cases x <;> cases u <;> decide
        simp only [↓reduceIte, Prod.mk.injEq, is_match, ht]
    · exact ⟨false,fun q => by simp only [Prod.mk.injEq,is_match,ok,false_and]⟩

end OneReply

section FirstReceipt

open Filter

/-- The actually measured prefix belongs to the same (possibly discounted)
old receipt. A single resolved debit costs at least the factor r. A late
plateau holds on an open dense set of inputs. A finite certificate of a
strict lower estimate gives a uniform plateau on the whole compact space. -/
theorem late_debit {X : Type*} [TopologicalSpace X] [BaireSpace X] [CompactSpace X]
    (Z : ℕ → X → ℝ) (W : X → ℝ) (r : ℝ)
    (hr : 0 ≤ r) (less : r < 1)
    (ct : ∀ i, Continuous (Z i)) (dec : ∀ x, Antitone fun i => Z i x)
    (unit : ∀ i x, Z (i+1) x = Z i x ∨ Z (i+1) x ≤ r*Z i x)
    (settle : ∀ x, Tendsto (fun i => Z i x) atTop (nhds (W x)))
    (pos : ∀ x, 0 < W x) :
    Dense (⋃ n : ℕ, interior (⋂ i ≥ n, {x | Z (i+1) x = Z i x})) ∧
    ((∀ x, ∃ d : ℝ, r*W x < d ∧ ∃ U : Set X,
       IsOpen U ∧ x ∈ U ∧ ∀ y ∈ U, d ≤ W y) →
     ∃ n : ℕ, ∀ i ≥ n, ∀ x, Z (i+1) x = Z i x) := by
  have hold (x : X) (i : ℕ) (he : r*Z i x < W x) : Z (i+1) x = Z i x := by
    rcases unit i x with done | bad
    · exact done
    · have h : W x ≤ Z (i+1) x :=
        le_of_tendsto (settle x) (eventually_atTop.2 ⟨i+1,fun j hj => dec x hj⟩)
      exact (not_lt_of_ge (h.trans bad) he).elim
  have below (x : X) (d : ℝ) (hd : r*W x < d) :
      ∃ n, ∀ i ≥ n, r*Z i x < d :=
    eventually_atTop.1 ((tendsto_const_nhds.mul (settle x)).eventually_lt_const hd)
  constructor
  · apply dense_iUnion_interior_of_closed
    · intro n
      exact isClosed_iInter fun i => isClosed_iInter fun _ =>
        isClosed_eq (ct (i+1)) (ct i)
    rw [Set.iUnion_eq_univ_iff]
    intro x
    obtain ⟨n,h⟩ := below x (W x) (by simpa using mul_lt_mul_of_pos_right less (pos x))
    exact ⟨n,Set.mem_iInter.2 fun i => Set.mem_iInter.2 fun hi => hold x i (h i hi)⟩
  intro read
  let good := fun n : ℕ => interior {x | r*Z n x < W x}
  have covers : Set.univ ⊆ ⋃ n, good n := by
    intro x _
    obtain ⟨d,hd,V,vo,vx,vl⟩ := read x
    obtain ⟨n,h⟩ := below x d hd
    apply Set.mem_iUnion.mpr
    refine ⟨n,mem_interior.mpr ?_⟩
    refine ⟨V ∩ {y | r*Z n y < d},fun y hy => lt_of_lt_of_le hy.2 (vl y hy.1),
      vo.inter (isOpen_lt (continuous_const.mul (ct n)) continuous_const),vx,h n le_rfl⟩
  obtain ⟨f,hf⟩ := isCompact_univ.elim_finite_subcover good (fun _ => isOpen_interior) covers
  refine ⟨f.sup id,?_⟩
  intro i hi x
  obtain ⟨n,hn⟩ := Set.mem_iUnion.1 (hf (Set.mem_univ x))
  obtain ⟨nf,hx⟩ := Set.mem_iUnion.1 hn
  have ni : n ≤ i := le_trans (Finset.le_sup (f:=id) nf) hi
  apply hold x i
  have h : r*Z n x < W x := (show x ∈ {y | r*Z n y < W y} from interior_subset hx)
  exact lt_of_le_of_lt (mul_le_mul_of_nonneg_left (dec x ni) hr) h

end FirstReceipt

section OldPatch

open Filter

/-- A binary prediction has to be served at either of two neighbouring
positions of the later answer. The measured score has already been
rescaled. One rounding and two endpoint units suffice. -/
theorem neighbour_score (a y q B t : ℝ) (hb : 0 < B)
    (filled : |a - y| ≤ 2*t) (quant : |B*y - q| ≤ B*t) :
    |B*a-q| ≤ 3*B*t := by
  obtain ⟨hl,hu⟩ := abs_le.mp filled
  obtain ⟨kl,ku⟩ := abs_le.mp quant
  rw [abs_le]
  constructor
  · linarith [mul_le_mul_of_nonneg_left hl hb.le]
  · linarith [mul_le_mul_of_nonneg_left hu hb.le]

/-- A finite relation in the earlier records is preserved by the later
answers even when no sequence of individual coefficients converges.
P is the prediction on each item divided by the requested order. -/
theorem early_relation {I : Type*} [Fintype I]
    (w Q : I → ℝ) (P : ℕ → I → ℝ)
    (served : ∀ i, Tendsto (fun k => P k i) atTop (nhds (Q i)))
    (old : Tendsto (fun k => ∑ i, w i * P k i) atTop (nhds 0)) :
    (∑ i, w i * Q i) = 0 := by
  have h : Tendsto (fun k => ∑ i, w i * P k i) atTop
      (nhds (∑ i, w i * Q i)) :=
    tendsto_finsetSum _ (fun i _ => tendsto_const_nhds.mul (served i))
  exact tendsto_nhds_unique h old

/-- Five old mixed rows determine the two matter couplings, the cross
coupling and both Hessian coefficients on the explicit initial patch. -/
theorem five_fluxes (u v w a b : ℝ)
    (x : 4*u - 3*a + b = 12) (y : 4*v - 3*b = 0)
    (z : a = 0) (p : v = 0) (q : w = 3) :
    u = 3 ∧ v = 0 ∧ w = 3 ∧ a = 0 ∧ b = 0 :=
  ⟨by linarith,p,q,z,by linarith⟩

/-- After the contracted Bianchi identity, use only the restriction to
the old initial surface. W sends two source coefficients to the three
spatial derivatives. G sends the scalar coefficients of a wave response
to its spatial differential. Both are read before any future response. -/
theorem old_wave_control {A I C : Type*}
    (W : (A → ℝ) →ₗ[ℝ] (I → ℝ)) (G : C → I → ℝ)
    (hw : Function.Injective W)
    (c₀ : C) (hg : Function.Injective G) (gz : G c₀ = 0)
    (u z : A → ℝ) (coeff : A → C) (dZ : I → A → ℝ)
    (value : C → ℝ) (zero : value c₀ = 0)
    (first : W z = 0) (second : z = 0 → ∀ i, W (dZ i) = 0)
    (response : ∀ a, z a = u a + value (coeff a))
    (deriv : ∀ a i, dZ i a = G (coeff a) i) :
    z = 0 ∧ u = 0 ∧ ∀ a, coeff a = c₀ := by
  have hz : z = 0 := hw (first.trans (map_zero W).symm)
  have hd (i) : dZ i = 0 := hw ((second hz i).trans (map_zero W).symm)
  have cc (a) : coeff a = c₀ := by
    apply hg
    funext i
    rw [gz, ← deriv, hd]
    rfl
  refine ⟨hz,?_,cc⟩
  ext a
  have h := response a
  rw [cc,zero,hz,add_zero] at h
  exact h.symm

end OldPatch

section NoSpare

/-- The actual receiver may encode differently on every old address.
If the old label must be read from a saturated alphabet at the time of
delivery, even its other binary reading cannot carry a later choice. -/
theorem no_spare {M F X : Type*} [Fintype M] [Fintype F] [Fintype X]
    (same : Fintype.card F = Fintype.card M)
    (old : X → M) (every : Function.Surjective old)
    (send : Bool → X → F) (recover : F → M)
    (read : ∀ s x, recover (send s x) = old x)
    (early : X → Bool) (late : F → Bool) :
    Fintype.card {x // late (send false x) = early x} =
      Fintype.card {x // late (send true x) = early x} := by
  have surj : Function.Surjective recover := by
    intro m
    obtain ⟨x,rfl⟩ := every m
    exact ⟨send false x,read _ _⟩
  have inj := (Fintype.bijective_iff_surjective_and_card recover).2 ⟨surj,same⟩
  have e : send false = send true := by
    funext x
    apply inj.injective
    rw [read, read]
  rw [e]

/-- For two timings and no spare position, the counts must coincide.
An attaining readdressing is supplied also on all complementary places. -/
theorem exact_same_ranks {X : Type*} [Fintype X] [DecidableEq X] (A B : Finset X) :
    (∃ p : Equiv.Perm X, A.image p = B) ↔ A.card = B.card := by
  constructor
  · rintro ⟨p,rfl⟩
    exact (Finset.card_image_of_injective A p.injective).symm
  intro h
  obtain ⟨p,S,h₁,h₂,h₃,h₄⟩ :=
    (later_choice A A B B (by rfl) (by rfl)).2 ⟨h.le,h.ge⟩
  rw [Finset.Subset.antisymm h₂ h₁] at h₃ h₄
  exact ⟨p,Finset.Subset.antisymm h₄ h₃⟩

end NoSpare

section FourPairs

def polarityHit (a b : Bool) : ℤ := if a = b then 1 else 0

/-- Every one of the four old/new pairs is required at least half
the price gap times. The last choice is not an input to b or m. -/
theorem each_pair_forced {X : Type*} [Fintype X]
    (m b c d : X → Bool) (i j : Bool)
    (balance : (∑ x, (polarityHit (c x) j + polarityHit (d x) j)) =
                ∑ x, 2 * (1-polarityHit (m x) i)) :
    |(∑ x, polarityHit (b x) (c x)) - (∑ x, polarityHit (b x) (d x))| ≤
       2 * ∑ x, polarityHit (m x) i * (polarityHit (c x) j + polarityHit (d x) j) := by
  have single (a b u v i j : Bool) :
      |polarityHit b u - polarityHit b v| ≤ 2*(polarityHit a i * (polarityHit u j + polarityHit v j))
          + (2*(1-polarityHit a i) - (polarityHit u j + polarityHit v j)) := by
    cases a <;> cases b <;> cases u <;> cases v <;> cases i <;> cases j <;> decide
  rw [← Finset.sum_sub_distrib]
  apply le_trans (Finset.abs_sum_le_sum_abs _ _)
  apply le_trans (Finset.sum_le_sum (fun x _ => single (m x) (b x) (c x) (d x) i j))
  rw [Finset.sum_add_distrib, Finset.sum_sub_distrib, balance,
      sub_self,add_zero,← Finset.mul_sum]

end FourPairs

section UnaryCorrection

/-- Repetitions hold the named input fixed. Each submission may have its
own last letter. Only the verdict about keeping the polarity is observed. -/
def canReport {X : Type*} (r : Bool → X → Bool) (x : X) {n : ℕ}
    (word : Fin n → Bool) : Prop :=
  ∃ s : Fin n → Bool, ∀ i, r (s i) x = word i

def canRefute {X : Type*} (r : Bool → X → Bool) (x : X) : Prop :=
  ∃ (n : ℕ) (y : X) (w : Fin n → Bool), canReport r y w ∧ ¬ canReport r x w

/-- An arbitrary finite hostile transcript can be replaced by a single
admitted answer. Neither a decoding rule nor a deadline is assumed. -/
theorem refute_single {X : Type*} (r : Bool → X → Bool) (x : X) :
    canRefute r x ↔ ∃ (y : X) (s : Bool), ∀ t : Bool, r s y ≠ r t x := by
  classical
  constructor
  · rintro ⟨n,y,w,⟨s,hs⟩,imp⟩
    by_contra! h
    choose t ht using h
    exact imp ⟨fun i => t y (s i),fun i => (ht y (s i)).symm.trans (hs i)⟩
  rintro ⟨y,s,h⟩
  refine ⟨1,y,fun _ => r s y,⟨fun _ => s,fun _ => rfl⟩,?_⟩
  rintro ⟨t,e⟩
  exact h (t 0) (e 0).symm

theorem blind_exact {X : Type*} (r : Bool → X → Bool) (x : X)
    (both : ∀ b : Bool, ∃ (y : X) (s : Bool), r s y = b) :
    ¬ canRefute r x ↔ r false x ≠ r true x := by
  rw [refute_single]
  constructor
  · intro blind e
    obtain ⟨y,s,hs⟩ := both (!(r false x))
    apply blind
    refine ⟨y,s,?_⟩
    intro t
    cases t <;> rw [hs] <;> simp [← e]
  · rintro ne ⟨y,s,h⟩
    have h₀ := h false
    have h₁ := h true
    revert ne h₀ h₁
    generalize r false x = a
    generalize r true x = b
    generalize r s y = c
    cases a <;> cases b <;> cases c <;> decide

/-- Exact minimum number of names compatible with every word, when
both replies occur. Any readdressing is allowed on the second side. -/
theorem blind_minimum {X : Type*} [Fintype X] [DecidableEq X] (A B : Finset X) :
    let loss := fun p : Equiv.Perm X =>
      (A.image p \ B).card + (B \ A.image p).card
    let gap := (A.card - B.card) + (B.card - A.card)
    (∀ p, gap ≤ loss p) ∧ ∃ p, loss p = gap := by
  dsimp only
  have num (p : Equiv.Perm X) := Finset.card_image_of_injective A p.injective
  constructor
  · intro p
    have h := Finset.card_sdiff_add_card_inter (A.image p) B
    have e := Finset.card_sdiff_add_card_inter B (A.image p)
    rw [Finset.inter_comm] at e
    have n := num p
    omega
  rcases le_total A.card B.card with ab | ba
  · obtain ⟨C,_,h,c⟩ := Finset.exists_subsuperset_card_eq
      (Finset.empty_subset B) (Nat.zero_le A.card) ab
    obtain ⟨p,e⟩ := (exact_same_ranks A C).2 c.symm
    refine ⟨p,?_⟩
    rw [e,Finset.sdiff_eq_empty_iff_subset.mpr h,Finset.card_empty,
        Finset.card_sdiff_of_subset h,c,Nat.sub_eq_zero_of_le ab]
  · have bound : A.card ≤ (Finset.univ : Finset X).card :=
      Finset.card_le_card (Finset.subset_univ A)
    obtain ⟨C,h,_,c⟩ := Finset.exists_subsuperset_card_eq
      (Finset.subset_univ B) ba bound
    obtain ⟨p,e⟩ := (exact_same_ranks A C).2 c.symm
    refine ⟨p,?_⟩
    rw [e,Finset.sdiff_eq_empty_iff_subset.mpr h,Finset.card_empty,
        Finset.card_sdiff_of_subset h,c,Nat.sub_eq_zero_of_le ba]

end UnaryCorrection

section OrderedReadings

/-- The same row can be read on two independent lines. A positive
answer higher up requires both answers below it to be positive. -/
def inOrder {l g : ℕ} (A B : Finset (Fin l × Fin g)) : Prop :=
  ∀ x y : Fin l × Fin g, x.2 = y.2 → x.1 < y.1 →
    y ∈ A ∪ B → x ∈ A ∩ B

/-- Even leaving the direction of the comparison open, two ambiguous
positions in one row are enough to permit every binary answer pair. -/
theorem row_budget {l g : ℕ} (A B : Finset (Fin l × Fin g))
    (h : Set.InjOn (@Prod.snd (Fin l) (Fin g)) ↑((A ∪ B) \ (A ∩ B))) :
    A.card ≤ B.card + g ∧ B.card ≤ A.card + g := by
  have h₁ : ((A ∪ B) \ (A ∩ B)).card ≤ g := by
    rw [← Finset.card_image_of_injOn h]
    simpa using (Finset.card_le_univ (((A ∪ B) \ (A ∩ B)).image Prod.snd))
  have h₂ : A ∩ B ⊆ A ∪ B := fun x hx =>
    Finset.mem_union_left _ (Finset.mem_inter.mp hx).1
  rw [Finset.card_sdiff_of_subset h₂] at h₁
  have a := Finset.card_le_card (Finset.subset_union_left (s₁:=A) (s₂:=B))
  have b := Finset.card_le_card (Finset.subset_union_right (s₁:=A) (s₂:=B))
  have c := Finset.card_le_card (Finset.inter_subset_left (s₁:=A) (s₂:=B))
  have d := Finset.card_le_card (Finset.inter_subset_right (s₁:=A) (s₂:=B))
  omega

theorem ordered_budget {l g : ℕ} (A B : Finset (Fin l × Fin g)) (h : inOrder A B) :
    A.card ≤ B.card + g ∧ B.card ≤ A.card + g := by
  apply row_budget
  intro x hx y hy he
  obtain ⟨x₁,x₂⟩ := Finset.mem_sdiff.mp hx
  obtain ⟨y₁,y₂⟩ := Finset.mem_sdiff.mp hy
  rcases lt_trichotomy x.1 y.1 with lt | eq | gt
  · exact (x₂ (h x y he lt y₁)).elim
  · exact Prod.ext eq he
  · exact (y₂ (h y x he.symm gt x₁)).elim


/-- An assignment meeting the bound can be implemented by a permutation
of the entire occupied input for each of the two submitted versions. -/
theorem ordered_iff {l g : ℕ} (A B : Finset (Fin l × Fin g)) :
    (∃ p q : Equiv.Perm (Fin l × Fin g), inOrder (A.image p) (B.image q)) ↔
      A.card ≤ B.card + g ∧ B.card ≤ A.card + g := by
  constructor
  · rintro ⟨p,q,h⟩
    have b := ordered_budget _ _ h
    rwa [Finset.card_image_of_injective A p.injective,
         Finset.card_image_of_injective B q.injective] at b
  rintro ⟨ab,ba⟩
  let places (C : Finset (Fin l × Fin g)) :=
    Finset.univ.filter fun x : Fin l × Fin g => (finProdFinEquiv x).val < C.card
  have count (C : Finset (Fin l × Fin g)) : (places C).card = C.card := by
    have hc : C.card ≤ l*g := by simpa using Finset.card_le_univ C
    refine (Finset.card_bij (fun x _ => (finProdFinEquiv x).val)
      (t := Finset.range C.card) ?_ ?_ ?_).trans (Finset.card_range _)
    · exact fun x hx => Finset.mem_range.mpr (Finset.mem_filter.mp hx).2
    · exact fun x _ y _ h => finProdFinEquiv.injective (Fin.ext h)
    intro i hi
    have hi' := Finset.mem_range.mp hi
    refine ⟨finProdFinEquiv.symm ⟨i,hi'.trans_le hc⟩,?_,?_⟩
    · simp only [places,Finset.mem_filter,Finset.mem_univ,Equiv.apply_symm_apply,and_self,hi']
    · exact congrArg Fin.val (finProdFinEquiv.apply_symm_apply ⟨i,hi'.trans_le hc⟩)
  obtain ⟨p,hp⟩ := (exact_same_ranks A (places A)).2 (count A).symm
  obtain ⟨q,hq⟩ := (exact_same_ranks B (places B)).2 (count B).symm
  refine ⟨p,q,?_⟩
  rw [hp,hq]
  intro x y hrow lt
  have step := Nat.mul_le_mul_left g (show x.1.val+1 ≤ y.1.val from lt)
  rw [Nat.mul_add,Nat.mul_one] at step
  simp only [places,Finset.mem_union,Finset.mem_inter,Finset.mem_filter,Finset.mem_univ,
             true_and,finProdFinEquiv_apply_val,hrow]
  omega

end OrderedReadings

section FirstReading

/-- Whichever label a receiver uses, a bit already distinguishing two
possibilities cannot also distinguish the two later submissions. -/
theorem old_bit_frozen (f g read : Bool → Bool)
    (correct : ∀ m, read (f m) = m ∧ read (g m) = m) :
    f = g := by
  have onto : Function.Surjective read := fun m => ⟨f m,(correct m).1⟩
  have one := (Fintype.bijective_iff_surjective_and_card read).2 ⟨onto,rfl⟩
  exact funext fun m => one.injective ((correct m).1.trans (correct m).2.symm)

variable {X : Type*} [DecidableEq X]

/-- A is the set of old positions at which the presented bit survives. -/
def delivered (A : Finset X) (x : X) (b : Bool) : Bool :=
  if x ∈ A then b else !b

/-- The earlier bit must reach its reader for either submission. Terminal
places Z still belong to both complete permutations. The reader may have a
separate decoding for each mark, but does not know the later submission. -/
def registersBefore (A B Z : Finset X) : Prop :=
  ∃ (p q : Equiv.Perm X) (write : X → Equiv.Perm Bool) (read : X → Bool → Bool),
    ∀ x ∉ Z, ∀ m : Bool,
      read x (delivered (A.image p) x (write x m)) = m ∧
      read x (delivered (B.image q) x (write x m)) = m

/-- The bound also applies to arbitrary encoders on the full set of
addresses, including the two polarities and every occupied workspace. -/
theorem kept_count_bound (A B Z : Finset X)
    (agreement : ∀ x ∉ Z, x ∈ A ↔ x ∈ B) :
    A.card ≤ B.card + Z.card ∧ B.card ≤ A.card + Z.card := by
  constructor
  · refine le_trans (Finset.card_le_card ?_) (Finset.card_union_le B Z)
    intro x hx
    by_cases hz : x ∈ Z
    · exact Finset.mem_union_right _ hz
    · exact Finset.mem_union_left _ ((agreement x hz).mp hx)
  · refine le_trans (Finset.card_le_card ?_) (Finset.card_union_le A Z)
    intro x hx
    by_cases hz : x ∈ Z
    · exact Finset.mem_union_right _ hz
    · exact Finset.mem_union_left _ ((agreement x hz).mpr hx)


/-- Marks are finite positions. The physical hop can wrap. The test of a
unit increment compares ordinary integer labels, not their residues. -/
def nextMark (l u : ℕ) (m : Bool) : ℕ :=
  if m then (if u+1 < l then u+1 else 0) else u

theorem unit_observation_iff (l u : ℕ) (m out : Bool)
    (claim returned : Prop) (rest : claim ↔ returned) :
    ((claim ∧ nextMark l u m = u+1) ↔ (returned ∧ u+1 < l ∧ out = true)) ↔
      (claim → u+1 < l → out = m) := by
  rw [← rest]
  by_cases h : u+1 < l <;> cases m <;> cases out <;>
    simp [nextMark,h]

/-- No choice of an early presentation bit, even a non-injective one,
can compensate for excess changes on the complete occupied input.
All other public information at the cut can be included in x. -/
theorem full_unit_bound [Fintype X] (Z : Finset X)
    (written : X → Bool → Bool) (late : Bool → X → Bool → Bool)
    (reader : X → Bool → Bool)
    (correct : ∀ x ∉ Z, ∀ s m, reader x (late s x m) = m) :
    let kept := fun s => (Finset.univ : Finset (X × Bool)).filter
        (fun t => late s t.1 t.2 = written t.1 t.2)
    (kept false).card ≤ (kept true).card + 2*Z.card ∧
      (kept true).card ≤ (kept false).card + 2*Z.card := by
  intro kept
  let E := Z ×ˢ (Finset.univ : Finset Bool)
  have size : E.card = 2*Z.card := by simp [E,Nat.mul_comm]
  rw [← size]
  apply kept_count_bound
  rintro ⟨x,m⟩ h
  have hx : x ∉ Z := by simpa [E] using h
  have eq := old_bit_frozen (late false x) (late true x) (reader x)
    (fun i => ⟨correct x hx false i,correct x hx true i⟩)
  simp [kept,eq]

/-- Two already occupied marks. At the turn flip the one opposite
the issued bit. Neither original orientation needs to be known. -/
def marked (h : Bool → Bool) (b issued : Bool) : Bool → Bool :=
  fun i => if issued && (i != b) then !(h i) else h i

def pass_pair (k : Bool) (x : Bool × Bool) := if k then x.swap else x

theorem paired_switch (a c m b enter issued : Bool) (h : Bool → Bool) :
    pass_pair (enter && marked h b issued m)
      (pass_pair (enter && h m) (a,c)) =
    pass_pair (enter && issued && (m != b)) (a,c) := by
  cases enter <;> cases issued <;> cases m <;> cases b <;>
    simp [marked, pass_pair] <;> split <;> simp_all

/-- The output of the *second* physical switch at the old position, on
the checked interior inputs. The incoming labels are arbitrary. -/
def returnsLetter (m b : Bool) : Prop :=
  ∀ (a c : Bool) (h : Bool → Bool),
    (pass_pair (true && marked h b true m)
      (pass_pair (true && h m) (a,c))).1 = a

theorem returnsLetter_iff (m b : Bool) : returnsLetter m b ↔ b = m := by
  constructor
  · intro h
    have test := h false true (fun _ => false)
    rw [paired_switch] at test
    cases b <;> cases m <;> simp_all [pass_pair]
  · rintro rfl a c h
    rw [paired_switch]
    simp [pass_pair]

/-- At a given rank choose one polarity before either late submission.
There is no decoding input from the omitted slot. -/
def oldComparison (A B Z : Finset X) : Prop :=
  ∃ (p q : Equiv.Perm X) (write : X → Equiv.Perm Bool),
    ∀ x ∉ Z, ∀ m : Bool,
      returnsLetter m (delivered (A.image p) x (write x m)) ∧
      returnsLetter m (delivered (B.image q) x (write x m))

/-- Any early decoder can be replaced by a choice of orientation made
before the last submission. Conversely a returned letter gives a decoder. -/
theorem early_iff_old (A B Z : Finset X) :
    registersBefore A B Z ↔ oldComparison A B Z := by
  simp only [oldComparison, returnsLetter_iff]
  constructor
  · rintro ⟨p,q,w,r,h⟩
    let flipBit : Equiv.Perm Bool := ⟨Bool.not,Bool.not,by decide,by decide⟩
    refine ⟨p,q,(fun x => if x ∈ A.image p then Equiv.refl Bool else flipBit),?_⟩
    intro x hx m
    have same := old_bit_frozen
      (fun i => delivered (A.image p) x (w x i))
      (fun i => delivered (B.image q) x (w x i)) (r x) (h x hx)
    have t := congrFun same false
    by_cases ha : x ∈ A.image p <;> by_cases hb : x ∈ B.image q <;>
      simp [delivered,ha,hb,flipBit] at t ⊢
  · rintro ⟨p,q,w,h⟩
    exact ⟨p,q,w,fun _ => id,h⟩

/-- Exact capacity of the early measurement. In the reverse direction
each permutation works for both polarities, and decoding is the identity.
There is no assumption about order or monotonicity of the submitted answers. -/
theorem old_comparison_iff [Fintype X] (A B Z : Finset X) :
    oldComparison A B Z ↔
      A.card ≤ B.card + Z.card ∧ B.card ≤ A.card + Z.card := by
  constructor
  · rintro ⟨p,q,w,h⟩
    have eq : ∀ x ∉ Z, x ∈ A.image p ↔ x ∈ B.image q := by
      intro x hx
      obtain ⟨ha,hb⟩ := h x hx false
      have t := ((returnsLetter_iff _ _).mp ha).trans ((returnsLetter_iff _ _).mp hb).symm
      by_cases ha : x ∈ A.image p <;> by_cases hb : x ∈ B.image q <;>
        simp [delivered,ha,hb] at t ⊢
    have k := kept_count_bound _ _ _ eq
    rwa [Finset.card_image_of_injective A p.injective,
         Finset.card_image_of_injective B q.injective] at k
  rintro ⟨ab,ba⟩
  obtain ⟨p,hp⟩ := (blind_minimum A B).2
  dsimp only at hp
  let H := (A.image p \ B) ∪ (B \ A.image p)
  have cap : H.card ≤ Z.card := by
    have h := Finset.card_union_le (A.image p \ B) (B \ A.image p)
    dsimp only [H]
    omega
  obtain ⟨D,dz,dc⟩ := Finset.exists_subset_card_eq cap
  obtain ⟨r,hr⟩ := (exact_same_ranks H D).2 dc.symm
  let u := p.trans r
  have fixed : ∀ x ∉ Z, x ∈ A.image u ↔ x ∈ B.image r := by
    intro x hx
    obtain ⟨y,rfl⟩ := r.surjective x
    have notin : y ∉ H := by
      intro hit
      apply hx
      apply dz
      rw [← hr]
      exact Finset.mem_image_of_mem r hit
    change r y ∈ A.image (p.trans r) ↔ r y ∈ B.image r
    have image : A.image (p.trans r) = (A.image p).image r := by
      rw [Finset.image_image]
      rfl
    simp only [image,Finset.mem_image,r.injective.eq_iff,exists_eq_right]
    simp only [H,Finset.mem_union,Finset.mem_sdiff,Finset.mem_image] at notin
    constructor
    · intro h
      by_contra e
      exact notin (Or.inl ⟨h,e⟩)
    · intro h
      by_contra e
      exact notin (Or.inr ⟨h,e⟩)
  let flipBit : Equiv.Perm Bool := ⟨Bool.not,Bool.not,by decide,by decide⟩
  refine ⟨u,r,(fun x => if x ∈ A.image u then Equiv.refl Bool else flipBit),?_⟩
  intro x hx m
  by_cases h : x ∈ A.image u <;> simp [returnsLetter_iff,delivered,← fixed x hx,h,flipBit]

theorem first_reading_iff [Fintype X] (A B Z : Finset X) :
    registersBefore A B Z ↔
      A.card ≤ B.card + Z.card ∧ B.card ≤ A.card + Z.card :=
  (early_iff_old A B Z).trans (old_comparison_iff A B Z)

end FirstReading

section PaidCalls

/-- The ordinal after the old prefix lands at the first disclosure on
the delayed name. The higher ordinal cannot be reached before the deadline.
There can be arbitrarily many fully open preparation stages. -/
theorem two_duties (a c m u v n : ℕ)
    (prior : c ≤ a) (delayed : 0 < a → c < a)
    (spacing : v ≤ u+m) (missed : n+m < v) :
    (a = 0 → c+1 = 1) ∧ (0 < a → 0 < c+1 ∧ c+1 ≤ a) ∧
    n < u := by omega

/-- Normalizers need not be known. One shared outgoing name with
unmodified positive mass determines their ratio. -/
theorem one_common_name {mass w z z' : ℝ} (occupied : 0 < mass)
    (here : w / z = mass) (there : w / z' = mass) : z = z' := by
  have nz {a : ℝ} (h : w / a = mass) : a ≠ 0 := fun e => by
    rw [e, div_zero] at h
    exact occupied.ne h
  exact mul_left_cancel₀ occupied.ne' (((div_eq_iff (nz here)).mp here).symm.trans
    ((div_eq_iff (nz there)).mp there))

/-- Three overlaps on one launch. Intermediate readings may have
different normalizers, and the two appearances of the delayed
cylinder need not have the same raw weight. -/
theorem two_paid_calls {μ ν w b v z o r f : ℝ} (delay : 0 < μ) (early : 0 < ν)
    (next : w/z = μ) (openB : w/o = μ)
    (openA : b/o = ν) (againA : b/r = ν)
    (againB : v/r = μ) (last : v/f = μ) :
    z = o ∧ o = r ∧ r = f ∧ z = f := by
  have a := one_common_name delay next openB
  have h := one_common_name early openA againA
  have g := one_common_name delay againB last
  exact ⟨a,h,g,a.trans (h.trans g)⟩

/-- A fully paid isometry at the last stage already occupies the
perpendicular direction. Test real linear combinations of the two
input columns. No reading of the waiting child is needed. -/
theorem hidden_child (x y s p d : ℝ)
    (contractive : ∀ t : ℝ, d + 2*t*(-p*x+s*y) + t^2 ≤ 1+t^2) :
    s*y = p*x := by
  by_contra ne
  have nz : -p*x+s*y ≠ 0 := by intro h; apply ne; linarith
  have h := contractive ((2-d)/(-p*x+s*y)/2)
  rw [show 2*((2-d)/(-p*x+s*y)/2) = (2-d)/(-p*x+s*y) by ring,
    div_mul_cancel₀ _ nz] at h
  linarith

open scoped ComplexOrder

/-- A is the paid map on the active inputs. B and C are the active
and waiting columns of the reference clock. The waiting inputs of the
paid map are not used. Orthogonality to C follows by predecessor and
by the passive identification on the last exchange. -/
theorem active_range {X 𝕜 : Type*} [Fintype X] [DecidableEq X] [RCLike 𝕜]
    (A B C : Matrix X X 𝕜)
    (full : B * Bᴴ + C * Cᴴ = 1) (orth : Cᴴ * B = 0)
    (names : Cᴴ * A = 0) (passive : (1 - Aᴴ * A).PosSemidef) :
    (B * Bᴴ - A * Aᴴ).PosSemidef := by
  have psd : (1 - A * Aᴴ).PosSemidef := by
    have h := (Matrix.posSemidef_self_mul_conjTranspose (1 - A * Aᴴ)).add
      (passive.mul_mul_conjTranspose_same A)
    simpa only [Matrix.conjTranspose_sub, Matrix.conjTranspose_one,
      Matrix.conjTranspose_mul, Matrix.conjTranspose_conjTranspose,
      Matrix.sub_mul, Matrix.mul_sub, Matrix.one_mul, Matrix.mul_one,
      Matrix.mul_assoc, sub_add_cancel] using h
  let K := B * Bᴴ
  have fix (V : Matrix X X 𝕜) (hv : Cᴴ * V = 0) : K * V = V := by
    calc
      _ = (B * Bᴴ + C * Cᴴ) * V := by
        rw [Matrix.add_mul, Matrix.mul_assoc C, hv, Matrix.mul_zero, add_zero]
      _ = V := by rw [full, Matrix.one_mul]
  have hK : Kᴴ = K := by simp [K]
  have h : K * K = B * Bᴴ := by
    rw [show K * K = K * (B * Bᴴ) from rfl, ← Matrix.mul_assoc, fix B orth]
  have ha : Aᴴ * K = Aᴴ := by
    simpa only [Matrix.conjTranspose_mul, hK] using
      congrArg Matrix.conjTranspose (fix A names)
  have hh := psd.mul_mul_conjTranspose_same K
  rw [hK, Matrix.mul_sub, Matrix.mul_one, Matrix.sub_mul, h,
      ← Matrix.mul_assoc K, fix A names, Matrix.mul_assoc A, ha] at hh
  exact hh

/-- The measured feedback loss is bounded by the total lost
    probability on active inputs, without a width factor. -/
theorem active_deficit {X : Type*} [Fintype X] [DecidableEq X]
    (A B Q : Matrix X X ℝ)
    (leak : (B * Bᴴ - A * Aᴴ).PosSemidef)
    (sharp : Qᴴ = Q) (once : Q * Q = Q) :
    let E := Q * B * (Q * B)ᴴ - Q * A * (Q * A)ᴴ
    E.PosSemidef ∧ trace E ≤ trace (Bᴴ * B) - trace (Aᴴ * A) := by
  have id : Q * B * (Q * B)ᴴ - Q * A * (Q * A)ᴴ =
      Q * (B * Bᴴ - A * Aᴴ) * Qᴴ := by
    simp only [Matrix.conjTranspose_mul, Matrix.mul_sub, Matrix.sub_mul, Matrix.mul_assoc]
  dsimp only
  rw [id]
  refine ⟨leak.mul_mul_conjTranspose_same Q,?_⟩
  have pq : 0 ≤ 1 - Q := by
    have nn := (Matrix.posSemidef_self_mul_conjTranspose (1 - Q)).nonneg
    rw [Matrix.conjTranspose_sub, Matrix.conjTranspose_one, sharp, Matrix.sub_mul,
         Matrix.one_mul, Matrix.mul_sub, Matrix.mul_one, once, sub_self, sub_zero] at nn
    exact nn
  have n := first_product_nonneg pq leak.nonneg
  rw [Matrix.sub_mul, Matrix.one_mul, trace_sub, trace_sub, trace_mul_comm B,
    trace_mul_comm A] at n
  rw [trace_mul_comm _ Qᴴ, sharp, ← Matrix.mul_assoc, once]
  exact sub_nonneg.mp n

/-- A single registration of all active inputs. If no old name is
    filtered, the unknown power is common, including the first payment. -/
theorem unchanged_entries {X : Type*} (prior power : X → ℝ)
    (b : ℝ) (pos : ∀ i, 0 < prior i) (live : 0 < b)
    (same : ∀ i, prior i * power i / b = prior i) :
    ∀ i, power i = b :=
  fun i => mul_left_cancel₀ (pos i).ne' ((div_eq_iff live.ne').mp (same i))

/-- Exact delivery can have an unknown overall multiplier. After division
    by its square root the active columns span the entire reference range. -/
theorem full_active_range {X : Type*} [Fintype X] [DecidableEq X]
    (A B C P : Matrix X X ℝ)
    (full : B * Bᴴ + C * Cᴴ = 1) (orth : Cᴴ * B = 0)
    (names : Cᴴ * A = 0) (old : Bᴴ * B = P) (actual : Aᴴ * A = P)
    (bound : P ≤ 1) : A * Aᴴ = B * Bᴴ := by
  have h := active_range A B C full orth names
    (Matrix.nonneg_iff_posSemidef.mp (sub_nonneg.mpr (actual.le.trans bound)))
  have v := h.trace_eq_zero_iff.mp (by
    rw [trace_sub, trace_mul_comm B, trace_mul_comm A, old, actual, sub_self])
  exact (sub_eq_zero.mp v).symm

/-- D is the marked delay, H the probability of reaching its
    coarser block. The probability of H may change. One additional
    filling off the common ratio supplies an event with a nonzero
    cross term, without a second phase preparation. -/
theorem retained_pair {I : Type*} [Fintype I] (D H : I → Bool)
    (u v cross : I → ℝ) (a b r : ℝ)
    (left : (∑ i, if D i then u i else 0) = r * ∑ i, if H i then u i else 0)
    (right : (∑ i, if D i then v i else 0) = r * ∑ i, if H i then v i else 0)
    (joint : (∑ i, if D i then a*u i + b*v i + cross i else 0) ≠
      r * ∑ i, if H i then a*u i + b*v i + cross i else 0) :
    (∑ i, if D i then cross i else 0) ≠ 0 ∨
      (∑ i, if H i then cross i else 0) ≠ 0 := by
  have split (f : I → Bool) :
      (∑ i, if f i then a*u i + b*v i + cross i else 0) =
      a*(∑ i, if f i then u i else 0) + b*(∑ i, if f i then v i else 0) +
        ∑ i, if f i then cross i else 0 := by
    rw [Finset.mul_sum, Finset.mul_sum, ← Finset.sum_add_distrib, ← Finset.sum_add_distrib]
    exact Finset.sum_congr rfl fun i _ => by cases f i <;> simp
  by_cases h : (∑ i, if D i then cross i else 0) = 0
  · refine Or.inr fun z => joint ?_
    rw [split D, split H, left, right, h, z]
    ring
  · exact Or.inl h

/-- A single upper bound for raw input power and the total
    joined bill suffice. a is the weighted reference power on one
    arrow, e its excess exponent. No per-column bound is used. -/
theorem aggregate_power {E : Type*} [Fintype E] (a e b : E → ℝ) (k : ℝ)
    (pos : ∀ i, 0 < a i) (hb : ∀ i, 0 < b i) (hk : 0 < k)
    (charge : ∀ i, Real.log (b i / a i) = -k * e i)
    (noGain : ∑ i, b i ≤ ∑ i, a i)
    (budget : ∑ i, a i * e i ≤ 0) :
    ∀ i, b i = a i ∧ e i = 0 := by
  let gap (i : E) := b i - a i - a i * Real.log (b i / a i)
  have nn (i : E) (_ : i ∈ Finset.univ) : 0 ≤ gap i :=
    (code_gap _ _ _ (pos i) (hb i) le_rfl).1
  have h : ∑ i, a i * Real.log (b i / a i) = -k * ∑ i, a i * e i := by
    rw [Finset.mul_sum]
    exact Finset.sum_congr rfl fun i _ => by rw [charge, mul_left_comm]
  have hz : ∑ i, gap i = 0 := by
    refine le_antisymm ?_ (Finset.sum_nonneg nn)
    simp only [gap, Finset.sum_sub_distrib, h]
    exact sub_nonpos.mpr ((sub_nonpos.mpr noGain).trans
      (mul_nonneg_of_nonpos_of_nonpos (neg_nonpos.mpr hk.le) budget))
  intro i
  have zero := (Finset.sum_eq_zero_iff_of_nonneg nn).mp hz i (Finset.mem_univ _)
  have eq := ((code_gap _ _ _ (pos i) (hb i) le_rfl).2 zero).1
  have he := charge i
  rw [eq, div_self (pos i).ne', Real.log_one] at he
  exact ⟨eq,(mul_eq_zero.mp he.symm).resolve_left (neg_ne_zero.mpr hk.ne')⟩

/-- Rows index input columns and delayed birth outputs. K is their
reference power on each arrow, w the weight of the reading. -/
theorem power_account {E I : Type*} [Fintype E] [Fintype I]
    (w : I → ℝ) (K : I → E → ℝ) (x : E → ℝ)
    (arrow : ∀ e, ∑ i, w i * K i e = 1) :
    (∑ i, w i * ∑ e, K i e * (1 - x e)) = ∑ e, (1 - x e) := by
  simp only [Finset.mul_sum, ← mul_assoc]
  rw [Finset.sum_comm]
  exact Finset.sum_congr rfl fun e _ => by rw [← Finset.sum_mul, arrow, one_mul]

/-- A bound on one total work bill. No assumption on how work is
apportioned between the two children of any input. -/
theorem one_total {E I : Type*} [Fintype E] [Fintype I]
    (w : I → ℝ) (K : I → E → ℝ) (x e : E → ℝ)
    (arrow : ∀ a, ∑ i, w i * K i a = 1)
    (hx : ∀ a, 0 < x a) {k : ℝ} (hk : 0 < k)
    (charge : ∀ a, Real.log (x a) = -k * e a)
    (noGain : 0 ≤ ∑ i, w i * ∑ a, K i a * (1 - x a))
    (budget : ∑ a, e a ≤ 0) :
    ∀ a, x a = 1 ∧ e a = 0 := by
  rw [power_account w K x arrow, Finset.sum_sub_distrib] at noGain
  exact aggregate_power (fun _ => 1) e x k (fun _ => one_pos) hx hk
    (by simpa only [div_one] using charge)
    (sub_nonneg.mp noGain) (by simpa only [one_mul] using budget)

/-- In particular, actual passivity bounds the sum of all column
losses. The second half of this estimate is the strict log bound. -/
theorem one_total_bound {E I : Type*} [Fintype E] [Fintype I]
    (w : I → ℝ) (K : I → E → ℝ) (x e : E → ℝ)
    (arrow : ∀ a, ∑ i, w i * K i a = 1)
    (hx : ∀ a, 0 < x a) {k : ℝ}
    (charge : ∀ a, Real.log (x a) = -k * e a)
    (loss : ∀ i, 0 ≤ ∑ a, K i a * (1 - x a))
    {b : ℝ} (floor : ∀ i, b ≤ w i) :
    b * (∑ i, ∑ a, K i a * (1 - x a)) ≤ k * ∑ a, e a := by
  refine le_trans ?_ (b := ∑ i, w i * ∑ a, K i a * (1 - x a)) ?_
  · rw [Finset.mul_sum]
    exact Finset.sum_le_sum fun i _ => mul_le_mul_of_nonneg_right (floor i) (loss i)
  rw [power_account w K x arrow, Finset.mul_sum]
  refine Finset.sum_le_sum fun a _ => ?_
  linarith only [charge a, Real.log_le_sub_one_of_pos (hx a)]

/-- Testing the two old readings on old inputs already suffices.
The difference lies in the new detail space and has zero Gram matrix. -/
theorem old_input_no_detail {X Y 𝕜 : Type*} [Fintype X] [Fintype Y]
    [DecidableEq X] [RCLike 𝕜] [PartialOrder 𝕜] [StarOrderedRing 𝕜]
    (L : Matrix X X 𝕜) (D : Matrix Y Y 𝕜) (W : Matrix Y X 𝕜)
    (iso : Wᴴ * W = 1) (old : Wᴴ * (D * W) = L)
    (weight : Wᴴ * ((Dᴴ * D) * W) = Lᴴ * L) : D * W = W * L := by
  have proj : Wᴴ * (D * W - W * L) = 0 := by
    rw [Matrix.mul_sub, old, ← Matrix.mul_assoc, iso, Matrix.one_mul, sub_self]
  apply sub_eq_zero.mp
  apply Matrix.conjTranspose_mul_self_eq_zero.mp
  have cross := congrArg Matrix.conjTranspose proj
  simp only [Matrix.conjTranspose_mul, Matrix.conjTranspose_conjTranspose,
    Matrix.conjTranspose_zero] at cross
  rw [Matrix.mul_sub, ← Matrix.mul_assoc _ W, cross, Matrix.zero_mul, sub_zero,
    Matrix.conjTranspose_sub, Matrix.sub_mul, Matrix.conjTranspose_mul,
    Matrix.conjTranspose_mul, Matrix.mul_assoc Lᴴ, old, Matrix.mul_assoc, ← Matrix.mul_assoc Dᴴ,
    weight, sub_self]

/-- The same final sensor accepts three starts. The first uses
    the two roots, the second uses the last full handover, and
    the third uses A at that handover and B at its root.
    All normalizers and all final efficiencies are unknown. -/
theorem paid_power {b h R c d f w : ℝ} (hb : 0 < b) (hh : 0 < h)
    (hr : 0 < R) (hc : 0 < c) (hd : 0 < d) (hf : 0 < f)
    {q qA rA rB L LB : ℝ}
    (late : q = h/c) (lateA : qA = b/c)
    (mixA : rA = b/d) (mixB : rB = R/d)
    (whole : L = w*h/f) (wholeB : LB = R/f) :
    L * qA * rB / (q * LB * rA) = w := by
  rw [late, lateA, mixA, mixB, whole, wholeB]
  field_simp

section UniformCharge
variable {I X : Type*} [Fintype I] [AddCommGroup X]

/-- The old address u indexes copies already in the trace. Its first
word gives the translation and the others act on occupied signs t. -/
def old_read (t : I → Bool) (u : X × (I → X)) : X :=
  u.1 + ∑ i, if t i then u.2 i else 0

/-- For different fillings of the working signs, a shift of the earlier
record translates the first reading freely while fixing the second. -/
theorem old_pair_shift {t s : I → Bool} (different : t ≠ s) (d : X) :
    ∃ v : X × (I → X), ∀ u, old_read t (u+v) = old_read t u + d ∧
                                old_read s (u+v) = old_read s u := by
  classical
  obtain ⟨i, ne⟩ : ∃ i, t i ≠ s i := Function.ne_iff.mp different
  have add (q : I → Bool) (z b : X) (u : X × (I → X)) :
      old_read q (u+(b, fun j => if j=i then z else 0)) =
        old_read q u + (b + if q i then z else 0) := by
    simp only [old_read, Prod.fst_add, Prod.snd_add, Pi.add_apply]
    have sep (j : I) :
        (if q j then u.2 j + (if j=i then z else 0) else 0) =
          (if q j then u.2 j else 0) + (if j=i then (if q i then z else 0) else 0) := by
      by_cases a : j = i <;> by_cases r : q j <;> simp_all
    simp only [sep, Finset.sum_add_distrib, Finset.sum_ite_eq', Finset.mem_univ, if_true]
    abel
  by_cases h : t i
  · have h' : s i = false := by simpa [h] using ne
    exact ⟨(0,fun j => if j=i then d else 0),fun u => by simp [add, h, h']⟩
  · have h' : s i = true := by simpa [h] using ne
    exact ⟨(d,fun j => if j=i then -d else 0),fun u => by simp [add, h, h']⟩

variable [Fintype X]

variable {A J : Type*} [Fintype A] [Fintype J]

/-- A term represents one leaf of one reading, centred in its current
address. For two leaves it suffices to change the old assignment while
keeping just these two terms, even if other readings change. -/
theorem old_pair_cross (U : A → X × (I → X)) (F : J → A → (I → Bool) → X → ℝ)
    (centred : ∀ i a t, ∑ y, F i a t y = 0)
    (shift : ∀ i j v, ∃ e : A ≃ A, ∀ a, U (e a) = U a + v ∧
        F i (e a) = F i a ∧ F j (e a) = F j a)
    (x : X) {t s : I → Bool} (different : t ≠ s) :
    ∑ a, (∑ i, F i a t (x + old_read t (U a))) *
        (∑ j, F j a s (x + old_read s (U a))) = 0 := by
  classical
  simp only [Finset.sum_mul, Finset.mul_sum]
  rw [Finset.sum_comm]
  refine Finset.sum_eq_zero fun j _ => ?_
  rw [Finset.sum_comm]
  refine Finset.sum_eq_zero fun i _ => ?_
  have eq (d : X) :
      (∑ a, F i a t (x + old_read t (U a) + d) * F j a s (x + old_read s (U a))) =
      ∑ a, F i a t (x + old_read t (U a)) * F j a s (x + old_read s (U a)) := by
    obtain ⟨v, hv⟩ := old_pair_shift different d
    obtain ⟨e, he⟩ := shift i j v
    apply Fintype.sum_equiv e
    intro a
    rcases he a with ⟨hu, hi, hj⟩
    simp only [hu, hi, hj, (hv (U a)).1, (hv (U a)).2, add_assoc]
  have hz : (∑ d : X, ∑ a, F i a t (x + old_read t (U a) + d) *
      F j a s (x + old_read s (U a))) = 0 := by
    rw [Finset.sum_comm]
    refine Finset.sum_eq_zero fun a _ => ?_
    have h : (∑ d, F i a t (x + old_read t (U a) + d)) = ∑ d, F i a t d :=
      Fintype.sum_equiv (Equiv.addLeft _) _ _ (fun _ => rfl)
    rw [← Finset.sum_mul, h, centred, zero_mul]
  simpa [eq, nsmul_eq_mul, Fintype.card_ne_zero] using hz

variable [DecidableEq I]

/-- The sum over *all* earlier names controls the sum of the absolute
errors. The working set can be chosen separately on every earlier name. -/
theorem full_charge_bound (U : A → X × (I → X)) (F : J → A → (I → Bool) → X → ℝ)
    (centred : ∀ i a t, ∑ y, F i a t y = 0)
    (shift : ∀ i j v, ∃ e : A ≃ A, ∀ a, U (e a) = U a + v ∧
        F i (e a) = F i a ∧ F j (e a) = F j a)
    (C : ℝ) (nonneg : 0 ≤ C) (spread : ∀ a t y, |∑ i, F i a t y| ≤ C) (x : X) :
    ∑ a, |∑ t, ∑ i, F i a t (x + old_read t (U a))| ≤
      Fintype.card A * Real.sqrt (Fintype.card (I → Bool)) * C := by
  classical
  let f := fun (t : I → Bool) (a : A) => ∑ i, F i a t (x + old_read t (U a))
  let g := fun u => ∑ t, f t u
  have exact_sum : ∑ u, g u ^ 2 = ∑ t, ∑ u, f t u ^ 2 := by
    simp only [g, sq, Finset.sum_mul, Finset.mul_sum]
    rw [Finset.sum_comm]
    refine Finset.sum_congr rfl fun t _ => ?_
    rw [Finset.sum_comm, Finset.sum_eq_single t]
    · exact fun s _ ne => old_pair_cross U F centred shift x ne
    · simp
  have bound : ∑ u, g u ^ 2 ≤ (Fintype.card (I → Bool) : ℝ) *
      (Fintype.card A * C ^ 2) := by
    rw [exact_sum]
    calc
      _ ≤ ∑ _ : I → Bool, ∑ _ : A, C ^ 2 := by
        refine Finset.sum_le_sum fun t _ => Finset.sum_le_sum fun u _ => ?_
        rw [← sq_abs]
        exact pow_le_pow_left₀ (abs_nonneg _) (spread u t _) _
      _ = _ := by simp [nsmul_eq_mul]
  have cs := Finset.sum_mul_sq_le_sq_mul_sq Finset.univ (fun u => |g u|) (fun _ => (1:ℝ))
  simp only [mul_one, sq_abs, one_pow, Finset.sum_const, Finset.card_univ,
    nsmul_eq_mul] at cs
  refine (sq_le_sq₀ (by positivity) (by positivity)).mp ?_
  refine cs.trans ((mul_le_mul_of_nonneg_right bound (by positivity)).trans_eq ?_)
  rw [mul_pow, mul_pow, Real.sq_sqrt (by positivity)]
  ring

end UniformCharge

section PreviousLetter
variable {Y : Type*}

/-- After the final handover only c is missing. A changed old letter
has a rival with exactly the same visible answer and an equal pair.
The rival need not have the same new inputs. -/
theorem omitted_letter_iff (P : Equiv.Perm ((Bool × Y) × Bool))
    (diagonal : ∀ v, (P v).1.1 = (P v).2 → (P v).1.1 = v.1.1) :
    (∃ read : Bool × Y → Bool, ∀ v, read (P v).1 = v.1.1) ↔
    ∀ v, (P v).1.1 = v.1.1 := by
  refine ⟨?_,fun h => ⟨Prod.fst,h⟩⟩
  rintro ⟨read,h⟩ v
  let w := P.symm ((P v).1,(P v).1.1)
  have out : P w = ((P v).1,(P v).1.1) := P.apply_symm_apply _
  have fixed := diagonal w (by rw [out])
  have same : v.1.1 = w.1.1 := by rw [← h v, ← h w, out]
  exact (congrArg (fun r => r.1.1) out).symm.trans (fixed.trans same.symm)

/-- Supply the two actual submissions, once for every interior rank
and initial sign. The other submitted signs have already been tested
by comparing their old and returned z against the same zero word. -/
theorem loss_to_full_unit {X : Type*} [Fintype X] (Z : Finset X)
    (written : X → Bool → Bool) (late : Bool → X → Bool → Bool)
    (P : Equiv.Perm ((Bool × Y) × Bool))
    (diagonal : ∀ v, (P v).1.1 = (P v).2 → (P v).1.1 = v.1.1)
    (access : ∀ x ∉ Z, ∀ s m, ∃ v : (Bool × Y) × Bool, ∃ h : Bool → Bool,
      v.1.1 ≠ v.2 ∧ (P v).1.1 = (pass_pair (true && marked h (late s x m) true m)
        (pass_pair (true && h m) (v.1.1,v.2))).1)
    (read : Bool × Y → Bool) (correct : ∀ v, read (P v).1 = v.1.1) :
    let kept := fun s => (Finset.univ : Finset (X × Bool)).filter
        (fun t => late s t.1 t.2 = written t.1 t.2)
    (kept false).card ≤ (kept true).card + 2*Z.card ∧
      (kept true).card ≤ (kept false).card + 2*Z.card := by
  classical
  apply full_unit_bound Z written late (fun _ b => b)
  intro x hx s m
  obtain ⟨v,h,ne,at_v⟩ := access x hx s m
  have same := (omitted_letter_iff P diagonal).mp ⟨read,correct⟩ v
  rw [at_v, paired_switch] at same
  by_contra diff
  exact ne (by simpa [pass_pair,diff,Ne.symm diff] using same.symm)

/-- q is the mass of the opposite letter. All later amplitudes use
the same unmeasured product of new letters at the last handover. -/
theorem previous_delay (p q a r : ℝ) (pos : 0 < p) (opp : 0 < q)
    (range : 0 ≤ r) (cap : r ≤ q) (before : a^2 = p*q) :
    let loss := a^2-(a*(1-r/q))^2
    loss = p*r*(2-r/q) ∧ p*r ≤ loss ∧ (loss = 0 ↔ r = 0) := by
  intro loss
  have exact_loss : loss = p*r*(2-r/q) := by
    dsimp [loss]
    rw [mul_pow, before]
    field_simp
    ring
  have small : r/q ≤ 1 := (div_le_one opp).mpr cap
  have low : p*r ≤ loss := by
    rw [exact_loss]
    exact le_mul_of_one_le_right (by positivity) (by linarith)
  exact ⟨exact_loss,low,by
    constructor
    · intro z
      by_contra ne
      have : 0 < p*r := mul_pos pos (lt_of_le_of_ne range (Ne.symm ne))
      linarith
    · intro z
      rw [exact_loss,z]
      ring⟩

end PreviousLetter

section JointOrigin

/-- The two W calls act on a,c. 'sent' belongs to the holder
after the first W. The other controls can disable the swap. -/
def secondOrigin (a c m sent enter issued : Bool) (h : Bool → Bool) : Bool :=
  (pass_pair (enter && marked h sent issued m)
    (pass_pair (enter && h m) (a,c))).1

/-- An active joint contact between two full openings, seen through
one of the old questions. A delay is a result. Its two possible times
are encoded by a bit. The decoder may depend on the old reference,
and its label convention is not prescribed. -/
def delayAnswer (r m sent : Bool) : Prop :=
  ∃ read : Bool → Bool, ∀ a c enter issued (h : Bool → Bool),
    read (r ^^ secondOrigin a c m sent enter issued h) = (r ^^ a)

/-- One physical opposite pair versus one diagonal input. The holder,
issued bit, validity flags and occupied marks on the diagonal input are
arbitrary. A side record can repair this pair precisely when it separates
the two histories. No agreement between their controllers is needed. -/
theorem contact_pair_iff {Y : Type*} (x y : Y) (r a m sent m' sent' enter issued : Bool)
    (h : Bool → Bool) :
    (∃ read : Bool → Y → Bool,
      read (r ^^ secondOrigin a (!a) m sent true true (fun _ => false)) x = (r ^^ a) ∧
      read (r ^^ secondOrigin (!a) (!a) m' sent' enter issued h) y = (r ^^ !a)) ↔
      sent = m ∨ x ≠ y := by
  classical
  have diag : secondOrigin (!a) (!a) m' sent' enter issued h = !a := by
    unfold secondOrigin
    rw [paired_switch]
    simp [pass_pair]
  rw [diag]
  unfold secondOrigin
  rw [paired_switch]
  constructor
  · rintro ⟨read,probe,twin⟩
    by_cases ne : x = y
    · subst y
      left
      by_contra wrong
      have swap : (pass_pair (true && true && (m != sent)) (a,!a)).1 = !a := by
        simp [pass_pair, Ne.symm wrong]
      rw [swap, twin] at probe
      cases r <;> cases a <;> contradiction
    · exact Or.inr ne
  · rintro (rfl | ne)
    · exact ⟨fun time _ => time, by simp [pass_pair], rfl⟩
    · refine ⟨fun _ z => if z = x then (r ^^ a) else (r ^^ !a), ?_, ?_⟩
      · simp
      · simp [Ne.symm ne]

/-- On a=c there is no loss for any controller or order, so a
decoder is already calibrated on both times. For necessity we only
use one actual physical holder, with both h initially clear. -/
theorem delay_answer_iff (r m sent : Bool) :
    delayAnswer r m sent ↔ sent = m := by
  constructor
  · rintro ⟨read,correct⟩
    have pair := (contact_pair_iff () () r false m sent m sent true true
      (fun _ => false)).mp ⟨fun time _ => read time,
        correct false true true true (fun _ => false),
        correct true true true true (fun _ => false)⟩
    exact pair.resolve_right (fun ne => ne rfl)
  · rintro rfl
    refine ⟨id,?_⟩
    intro a c enter issued h
    unfold secondOrigin
    rw [paired_switch]
    simp [pass_pair]

/-- A wrong issue always has an actual complementary input.
No assumption of pre-cleared memory is made about any verifier. -/
theorem joint_origin (m sent : Bool) :
    (∀ r, delayAnswer r m sent) ↔ sent = m :=
  ⟨fun h => (delay_answer_iff false m sent).mp (h false),
   fun e r => (delay_answer_iff r m sent).mpr e⟩

variable {X : Type*} [DecidableEq X]

/-- The old two letters are tested after V and before the next
complete delivery. A single earlier encoder covers both lists.
Nothing is required of positions in Z. -/
def contactReading (A B Z : Finset X) : Prop :=
  ∃ (p q : Equiv.Perm X) (write : X → Equiv.Perm Bool),
    ∀ x ∉ Z, ∀ (s m r : Bool),
      delayAnswer r m (delivered (if s then B.image q else A.image p) x (write x m))

theorem register_contact (A B Z : Finset X) :
    registersBefore A B Z ↔ contactReading A B Z := by
  constructor
  · rintro ⟨p,q,w,r,agree⟩
    have onto (x) (hx : x ∉ Z) : Function.Surjective (r x) :=
      fun m => ⟨_, (agree x hx m).1⟩
    let f (x) : Equiv.Perm Bool := if hx : x ∉ Z then
      Equiv.ofBijective (r x) ((Fintype.bijective_iff_surjective_and_card _).2
        ⟨onto x hx,rfl⟩) else Equiv.refl _
    refine ⟨p,q,fun x => (f x).trans (w x),?_⟩
    intro x hx s m
    apply (joint_origin m _).mpr
    have rf (v) : f x v = r x v := by simp [f,hx]
    apply (f x).injective
    rw [rf, Equiv.trans_apply]
    cases s
    · exact (agree x hx (f x m)).1
    · exact (agree x hx (f x m)).2
  · rintro ⟨p,q,w,h⟩
    refine ⟨p,q,w,fun _ => id,fun x hx m => ?_⟩
    exact ⟨(joint_origin m _).mp (h x hx false m), (joint_origin m _).mp (h x hx true m)⟩

/-- One actual complementary input for each issue suffices for the
upper bound. Correctness of a late inverse would give no such step. -/
theorem contact_bound (A B Z : Finset X) (possible : contactReading A B Z) :
    A.card ≤ B.card + Z.card ∧ B.card ≤ A.card + Z.card := by
  obtain ⟨p,q,w,h⟩ := possible
  have eq : ∀ x ∉ Z, x ∈ A.image p ↔ x ∈ B.image q := by
    intro x hx
    have e := ((joint_origin false _).mp (h x hx false false)).trans
      ((joint_origin false _).mp (h x hx true false)).symm
    by_cases a : x ∈ A.image p <;> by_cases b : x ∈ B.image q <;>
      simp [delivered,a,b] at e ⊢
  have k := kept_count_bound _ _ _ eq
  rwa [Finset.card_image_of_injective A p.injective,
       Finset.card_image_of_injective B q.injective] at k

end JointOrigin

/-- Absolute delivery can lose power on each complete path. The
    detector efficiencies are already removed from 'received'.
    No contractivity hypothesis on the whole closed clock. -/
theorem passive_bill {T X : Type*} [Fintype T] [Fintype X]
    (μ : X → ℝ) (r s u power : T → X → ℝ)
    (positive : ∀ x, 0 < μ x) (total : ∑ x, μ x = 1)
    (gross : ∀ t x, 0 < r t x) (prefixCode : ∀ t, ∑ x, r t x ≤ 1)
    (start : ∀ t x, μ x ≤ s t x) (finish : ∀ t x, μ x ≤ u t x)
    (joint : ∀ t x, power t x = r t x ^ 2 / (s t x * u t x))
    (received : X → ℝ) (pos : ∀ x, 0 < received x)
    (passive : ∀ x, received x ≤ ∏ t, power t x)
    (observed : 0 ≤ ∑ x, μ x * Real.log (received x)) :
    ∀ t x, r t x = μ x ∧ s t x = μ x ∧ u t x = μ x := by
  let R (w : T × Bool) := r w.1
  let S (w : T × Bool) := if w.2 then s w.1 else u w.1
  have bill : ∀ w x, R w x = μ x ∧ S w x = μ x := by
    apply price_of_log_bound μ R S positive total
    · exact fun w x => gross w.1 x
    · exact fun w => prefixCode w.1
    · rintro ⟨t,_|_⟩
      · exact finish t
      · exact start t
    · refine observed.trans (Finset.sum_le_sum fun x _ => ?_)
      rw [Fintype.prod_prod_type]
      simp only [Fintype.prod_bool, R, S, if_true, Bool.false_eq_true, if_false,
        div_mul_div_comm, ← pow_two, ← joint]
      exact mul_le_mul_of_nonneg_left
        (Real.log_le_log (pos x) (passive x)) (positive x).le
  exact fun t x => ⟨(bill (t,true) x).1, (bill (t,true) x).2, (bill (t,false) x).2⟩

/-- Equality at the receiver is tested on matched offers. The common
    outgoing law can be arbitrarily biased. Only A versus B is needed
    for the mixed start. A retained refusal counts just like any answer. -/
theorem price_from_same_receiver {T X : Type*} [Fintype T] [Fintype X]
    (μ : X → ℝ) (r s u power : T → X → ℝ)
    (positive : ∀ x, 0 < μ x) (total : ∑ x, μ x = 1)
    (gross : ∀ t x, 0 < r t x) (prefixCode : ∀ t, ∑ x, r t x ≤ 1)
    (start : ∀ t x, μ x ≤ s t x) (finish : ∀ t x, μ x ≤ u t x)
    (joint : ∀ t x, power t x = r t x ^ 2 / (s t x * u t x))
    (A : X) (w h q L : X → ℝ) (R c d f rA rB LB : ℝ)
    (visible : ∀ x, 0 < h x) (present : 0 < R)
    (hc : 0 < c) (hd : 0 < d) (hf : 0 < f)
    (late : ∀ x, q x = h x/c)
    (mixA : rA = h A/d) (mixB : rB = R/d)
    (whole : ∀ x, L x = w x*h x/f) (wholeB : LB = R/f)
    (same : ∀ x, L x = q x) (sameA : rA = q A) (sameB : rB = LB)
    (passive : ∀ x, w x ≤ ∏ t, power t x) :
    ∀ t x, r t x = μ x ∧ s t x = μ x ∧ u t x = μ x := by
  have unit (x) : w x = 1 := by
    rw [← paid_power (visible A) (visible x) present hc hd hf
      (late x) (late A) mixA mixB (whole x) wholeB, same, sameA, sameB]
    rw [late, late, wholeB]
    have ha := visible A
    have hx := visible x
    field_simp
  apply passive_bill μ r s u power positive total gross prefixCode start finish joint w
  · exact fun x => zero_lt_one.trans_eq (unit x).symm
  · exact passive
  · simp [unit]

/-- At the old stopping cut there is at least unit power on the active
word, without any hypothesis on the cost of the later clock movement.
Either the final comparison has no unresolved detail or the visits
are literal. Both cases force the same bill, including the first call. -/
theorem paid_whole {T X : Type*} [Fintype T] [Fintype X]
    (μ : X → ℝ) (r s u power : T → X → ℝ)
    (positive : ∀ x, 0 < μ x) (total : ∑ x, μ x = 1)
    (gross : ∀ t x, 0 < r t x) (prefixCode : ∀ t, ∑ x, r t x ≤ 1)
    (start : ∀ t x, μ x ≤ s t x) (finish : ∀ t x, μ x ≤ u t x)
    (joint : ∀ t x, power t x = r t x ^ 2 / (s t x * u t x))
    (amplitude : X → ℝ) (paths : ∀ x, amplitude x ^ 2 = ∏ t, power t x)
    (early : 1 ≤ ∑ x, μ x * amplitude x ^ 2)
    (test : (∑ x, μ x * amplitude x ^ 2) ≤ (∑ x, μ x * amplitude x)^2 ∨
      ∀ t x, r t x ≤ μ x) :
    ∀ t x, r t x = μ x ∧ s t x = μ x ∧ u t x = μ x := by
  have sat (d : X → ℝ) (hd : ∀ x, 0 ≤ d x) (h : (∑ x, μ x * d x) ≤ 0) (x : X) :
      d x = 0 := by
    have nonneg (i) (_ : i ∈ Finset.univ) := mul_nonneg (positive i).le (hd i)
    have eq := le_antisymm h (Finset.sum_nonneg nonneg)
    exact (mul_eq_zero.mp ((Finset.sum_eq_zero_iff_of_nonneg nonneg).mp eq
      x (Finset.mem_univ x))).resolve_left (positive x).ne'
  apply passive_bill μ r s u power positive total gross prefixCode start finish joint
    (fun _ => 1) (fun _ => zero_lt_one) _ (by simp)
  intro x
  rw [← paths]
  rcases test with h | visits
  · let q := ∑ i, μ i * amplitude i
    have variance : (∑ i, μ i * (amplitude i - q)^2) ≤ 0 := by
      have e (z : ℝ) : ∑ i, μ i * (amplitude i - z)^2 =
          (∑ i, μ i * amplitude i ^ 2) - 2 * z * (∑ i, μ i * amplitude i) +
          z^2 * (∑ i, μ i) := by
        rw [Finset.mul_sum, Finset.mul_sum, ← Finset.sum_sub_distrib, ← Finset.sum_add_distrib]
        exact Finset.sum_congr rfl fun i _ => by ring
      rw [e q, total]
      unfold q
      linarith
    have eq := sat (fun i => (amplitude i - q)^2) (fun i => sq_nonneg _) variance x
    rw [sub_eq_zero.mp (sq_eq_zero_iff.mp eq)]
    exact early.trans h
  · have upper (i) : 0 ≤ 1 - amplitude i ^ 2 := by
      rw [sub_nonneg, paths]
      apply Finset.prod_le_one
      · intro t _
        rw [joint]
        exact div_nonneg (sq_nonneg _) (mul_nonneg ((positive i).le.trans (start t i))
          ((positive i).le.trans (finish t i)))
      intro t _
      have hs := (visits t i).trans (start t i)
      have hu := (visits t i).trans (finish t i)
      rw [joint, div_le_one (mul_pos ((gross t i).trans_le hs) ((gross t i).trans_le hu)), sq]
      exact mul_le_mul hs hu (gross t i).le ((gross t i).le.trans hs)
    have zero : (∑ i, μ i * (1 - amplitude i ^ 2)) ≤ 0 := by
      simp only [mul_sub, mul_one, Finset.sum_sub_distrib, total, sub_nonpos]
      exact early
    exact (sub_eq_zero.mp (sat _ upper zero x)).le

/-- Equality of the paid prefix and delivery factors forces both
endpoint credits and the gross code, at *every* intervening address.
No hypotheses on the unobserved internal stage normalizers. -/
theorem paid_interval {T X : Type*} [Fintype T] [Fintype X]
    (μ : X → ℝ) (r s u power : T → X → ℝ)
    (positive : ∀ x, 0 < μ x) (total : ∑ x, μ x = 1)
    (gross : ∀ t x, 0 < r t x) (prefixCode : ∀ t, ∑ x, r t x ≤ 1)
    (start : ∀ t x, μ x ≤ s t x) (finish : ∀ t x, μ x ≤ u t x)
    (joint : ∀ t x, power t x = r t x ^ 2 / (s t x * u t x))
    {z f : ℝ} (pos : 0 < z) (tie : z = f)
    (normalized : ∀ x, μ x * (z * ∏ t, power t x) / f = μ x) :
    ∀ t x, r t x = μ x ∧ s t x = μ x ∧ u t x = μ x := by
  subst f
  let a (x : X) := Real.sqrt (∏ t, power t x)
  have paid (x) : ∏ t, power t x = 1 := by
    have h := mul_left_cancel₀ (positive x).ne' ((div_eq_iff pos.ne').mp (normalized x))
    exact mul_left_cancel₀ pos.ne' (h.trans (mul_one _).symm)
  have unit (x) : a x = 1 := by simp [a,paid]
  refine paid_whole μ r s u power positive total gross prefixCode start finish joint a
    ?_ ?_ ?_
  · intro x
    simp [unit, paid]
  · simp [unit, total]
  · exact Or.inl (by simp [unit, total])

end PaidCalls

end D0GRExecution
