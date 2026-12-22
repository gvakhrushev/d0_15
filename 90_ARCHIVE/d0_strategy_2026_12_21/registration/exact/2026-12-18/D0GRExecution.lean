import Mathlib.Analysis.Calculus.Deriv.MeanValue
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
  rw [hd, mul_eq_zero,or_iff_right (by positivity : 2*k ≠ 0),sub_eq_zero]
  constructor
  · intro eq
    have same : m=n := by
      rcases lt_trichotomy m n with h|h|h
      · have opp : (b:ℤ) ∣ (n:ℤ) - m := by
          rw [← neg_sub]
          exact dvd_neg.mpr step
        exact (arm_integer_gap n m b k _ _ h opp bn y1 x2).ne eq |>.elim
      · exact h
      · exact (arm_integer_gap m n b k _ _ h step bm x1 y2).ne eq.symm |>.elim
    refine ⟨same,?_⟩
    subst n
    by_cases z : m=0
    · exact Or.inl z
    right
    have h0 : (m:ℝ) ≠ 0 := by exact_mod_cast z
    have hh := mul_left_cancel₀ h0 eq
    unfold armRate at hh
    have h := (div_eq_div_iff p0.ne' q0.ne').mp hh
    unfold armFactor at h
    have f : k*(2*t-1)*(k^2*t^2-k^2*t+5*k-1) = 0 := by
      linarith only [h]
    have neg : k^2*t^2-k^2*t+5*k-1 < 0 := by
      nlinarith only [small,mul_nonneg (sq_nonneg k) (mul_nonneg lo (sub_nonneg.mpr hi))]
    rcases mul_eq_zero.mp ((mul_eq_zero.mp f).resolve_right neg.ne) with h1|h1
    · exact (hk.ne' h1).elim
    · linarith only [h1]
  · rintro ⟨rfl,z|rfl⟩
    · simp [z]
    · rw [show (1:ℝ)-1/2 = 1/2 by norm_num]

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

section TimedSource

/-- Exhaustion of the diagonal gates that can recover both old names after
a truthful reply. The two negative fibres must be graphs both ways.
No causal access to a holder before using the gate is assumed. -/
theorem negative_matching {E : Type*} [DecidableEq E] (u : E → E → Prop) :
    (∃ l r : E → Bool → E, ∀ a b, u a b →
      l a (decide (a ≠ b)) = b ∧ r b (decide (a ≠ b)) = a) ↔
    (∀ a b c, u a b → u a c → a ≠ b → a ≠ c → b = c) ∧
    (∀ a b c, u b a → u c a → b ≠ a → c ≠ a → b = c) := by
  constructor
  · rintro ⟨l,r,h⟩
    constructor
    · intro a b c hab hac e f
      have hb := (h a b hab).1
      have hc := (h a c hac).1
      simp only [decide_eq_true e,decide_eq_true f] at hb hc
      exact hb.symm.trans hc
    · intro a b c hba hca e f
      have hb := (h b a hba).2
      have hc := (h c a hca).2
      simp only [decide_eq_true e,decide_eq_true f] at hb hc
      exact hb.symm.trans hc
  · rintro ⟨outward,inward⟩
    classical
    let l (a : E) (t : Bool) :=
      if t then (if h : ∃ b, u a b ∧ a ≠ b then h.choose else a) else a
    let r (b : E) (t : Bool) :=
      if t then (if h : ∃ a, u a b ∧ a ≠ b then h.choose else b) else b
    refine ⟨l,r,?_⟩
    intro a b hab
    by_cases e : a = b
    · subst b
      simp [l,r]
    · have hl : ∃ c, u a c ∧ a ≠ c := ⟨b,hab,e⟩
      have hr : ∃ c, u c b ∧ c ≠ b := ⟨a,hab,e⟩
      simp only [l,r,decide_eq_true e,if_true,dif_pos hl,dif_pos hr]
      exact ⟨outward a _ _ hl.choose_spec.1 hab hl.choose_spec.2 e,
        inward b _ _ hr.choose_spec.1 hab hr.choose_spec.2 e⟩

/-- The holder may know its own name and the truthful bit, but not a
joint reason for making an exception. With three distinct names this
prohibits every negative edge of the matching. -/
theorem active_iff_diagonal {E : Type*} [DecidableEq E]
    (third : ∀ x y : E, ∃ z, z ≠ x ∧ z ≠ y)
    (u : E → E → Prop) (coverage : ∀ x, ∃ y, u x y)
    (restore : ∃ l r : E → Bool → E, ∀ a b, u a b →
      l a (decide (a ≠ b)) = b ∧ r b (decide (a ≠ b)) = a) :
    (∀ x y z, x ≠ y → x ≠ z → u x y → u x z) ↔
    (∀ x y, u x y ↔ x = y) := by
  constructor
  · intro independent
    have sound : ∀ x y, u x y → x = y := by
      intro x y hit
      by_contra ne
      obtain ⟨z,hx,hy⟩ := third x y
      have hz := independent x y z ne hx.symm hit
      exact hy (((negative_matching u).mp restore).1 x z y hz hit hx.symm ne)
    intro x y
    refine ⟨sound x y,?_⟩
    intro eq
    obtain ⟨z,hz⟩ := coverage x
    exact ((sound x z hz).symm.trans eq) ▸ hz
  · intro rule x y z h _ hit
    exact (h ((rule x y).mp hit)).elim

/-- A common change of the first occupied bit can change the weights
ONLY through this signed joint effect. The four entries are the two
values of the second mask, for H = 0 and H = 1 respectively. -/
theorem mask_difference (p q a b c d : ℝ) :
    ((1+p)*(1+a)+(1+q)*(1+b)+(1+p)*(1+c)+(1+q)*(1+d))/4 -
    ((1+p)*(1+a)+(1+q)*(1+b)+(1+p)*(1+d)+(1+q)*(1+c))/4 =
    (p-q)*(c-d)/4 := by ring

/-- The measured sector rows for source weight x give the exact
Einstein residual for any actual gains g and k on the same record. -/
theorem paid_source (x g k C : ℝ) (hx : 0 < x) (hg : 0 < g+k) :
    -(2/(g+k))*(g*(C*(2-x)/(8*x))+k*(-C/8)) =
      C/4 - 3*(2*g/(g+k))*(C/(12*x)) := by
  have hn := ne_of_gt hx
  have hk := ne_of_gt hg
  field_simp
  ring

theorem exact_source_zero (x u C : ℝ) (hx : 0 < x) (hc : 0 < C) :
    C/4 - 3*u*(C/(12*x)) = 0 ↔ u = x := by
  have hn := ne_of_gt hx
  have hp := ne_of_gt hc
  field_simp
  simp only [mul_zero,mul_eq_zero,hp,false_or]
  constructor <;> intro h <;> linarith

/-- The same actual thresholds preserve EVERY requested integral linear
identity, including nonzero values and midpoint identities at neighbouring
centres. The ideal and actually submitted endpoints may differ. -/
theorem paid_integer_rows {I J : Type*} [Fintype J] (A : I → J → ℤ)
    (goal : I → ℤ) (x y : J → ℝ) (label : J → ℤ)
    (ideal : ∀ i, ∑ j, (A i j : ℝ)*x j = (goal i : ℝ))
    (small : ∀ i, ∑ j, |(A i j : ℝ)| * |(label j : ℝ) - x j| < 1)
    (applied : ∀ j, |y j - (label j : ℝ)| < 1/2) :
    ∀ i, ∑ j, A i j * ⌊y j + 1/2⌋ = goal i := by
  intro i
  have issue : ∀ j, ⌊y j + 1/2⌋ = label j :=
    fun j => signed_threshold (y j) (label j) (applied j)
  simp_rw [issue]
  apply locked_integer
  rw [Int.cast_sum,← ideal i,← Finset.sum_sub_distrib]
  simp only [Int.cast_mul]
  refine lt_of_le_of_lt (Finset.abs_sum_le_sum_abs _ _) ?_
  simpa only [← mul_sub, abs_mul] using small i

/-- Changing a previous sign moves every comparison. At the balanced
orientation the same finite charge responds to their total shift. -/
theorem shifted_pairs {I : Type*} [Fintype I] (u v u' v' w : I → ℝ)
    (a b : ℝ) (old : ∀ i, u i + v i = 2*a)
    (next : ∀ i, u' i + v' i = 2*b) :
    ∑ i, w i * ((u' i + v' i) - (u i + v i)) =
      2 * (∑ i, w i) * (b-a) := by
  simp_rw [next,old]
  rw [← Finset.sum_mul]
  ring

/-- For quarter-unit gains, one unit of the previous count has
to be replaced by a quarter. The same width still suffices. -/
theorem fourfold_angles (k s m b : ℝ) (hk : 0 < k) (hb : 0 < b)
    (margin : 96*k*s^2 < 1) (hm : m ≤ 4*b*s^2) : 6*k*m < b/4 := by
  have u := mul_lt_mul_of_pos_right margin hb
  have v := mul_le_mul_of_nonneg_left hm hk.le
  linarith only [u,v]

end TimedSource

section PaidWitness

/-- A single asymmetric presentation cannot lose its gap through
the two signed determinants. Each of the latter moves by at most
one eighth of the number of full addresses. -/
theorem slot_gap (W g a b u v p q : ℝ) (hw : 0 ≤ W)
    (h₁ : |u-v| ≤ W/8) (h₂ : |p-q| ≤ W/8) (hq : 7*W ≤ q)
    (hg : |g| ≤ 3) (ha : |a| ≤ 3) (sep : 1/8 ≤ |a-b|) :
    W/8 ≤ |(g*u+a*p)-(g*v+b*q)| := by
  have h₃ := mul_le_mul hg h₁ (abs_nonneg _) (by norm_num)
  have h₄ := mul_le_mul ha h₂ (abs_nonneg _) (by norm_num)
  have h₅ := mul_le_mul sep hq (by positivity) (abs_nonneg _)
  have q0 : 0 ≤ q := by linarith
  rw [← abs_mul] at h₃ h₄
  rw [← abs_of_nonneg q0, ← abs_mul] at h₅
  have hu := (abs_le.mp h₃)
  have hv := (abs_le.mp h₄)
  by_cases h : 0 ≤ (a-b)*q
  · rw [abs_of_nonneg h] at h₅
    apply le_trans _ (le_abs_self _)
    linarith only [hu.1,hv.1,h₅]
  · rw [abs_of_nonpos (le_of_not_ge h)] at h₅
    apply le_trans _ (neg_le_abs _)
    linarith only [hu.2,hv.2,h₅]

/-- The squared column mass of the two mobile copies, plus the
two stationary invalid formats, including the mixed blocks. -/
theorem four_mark_mass (e m r : ℝ) :
    2*(e+m) + 2*(e+((1+r)/2)^2*m+((1-r)/2)^2*m)
      = 4*e + (3+r^2)*m := by ring

/-- Use the curvature estimate along the affine segment of compressed
matrices. f is the derivative of its log determinant. The contrast r
may be taken positive by interchange of the two moving summands. -/
theorem measured_derivative (f h : ℝ → ℝ) (r w a b : ℝ)
    (hr : 0 < r) (h0 : f 0 = 0) (hc : ContinuousOn f (Set.Icc 0 r))
    (hf : ∀ t ∈ Set.Ioo 0 r, HasDerivAt f (h t) t)
    (bound : ∀ t ∈ Set.Ioo 0 r, a*w ≤ h t ∧ h t ≤ b*w) :
    a*w ≤ f r/r ∧ f r/r ≤ b*w := by
  obtain ⟨x,hx,eq⟩ := exists_hasDerivAt_eq_slope f h hr hc hf
  rw [h0,sub_zero,sub_zero] at eq
  rw [← eq]
  exact bound x hx

/-- Any finite collection of complex matrix entries over all the
paid edges can be indexed by I, including multiplicities. -/
theorem one_read_zero {I : Type*} [Fintype I] (w : I → ℂ)
    (v a b : ℝ) (ha : 0 < a)
    (lower : a*(∑ i, ‖w i‖^2) ≤ v) (upper : v ≤ b*(∑ i, ‖w i‖^2)) :
    v = 0 ↔ ∀ i, w i = 0 := by
  constructor
  · intro hv
    have hn : 0 ≤ ∑ i, ‖w i‖^2 := Finset.sum_nonneg fun i _ => sq_nonneg _
    have hz : (∑ i, ‖w i‖^2) = 0 := by
      by_contra h
      exact (not_lt.mpr (lower.trans hv.le)) (mul_pos ha (lt_of_le_of_ne hn (Ne.symm h)))
    intro i
    have hi := (Finset.sum_eq_zero_iff_of_nonneg (fun j _ => sq_nonneg ‖w j‖)).mp hz
      i (Finset.mem_univ i)
    simpa using hi
  · intro h
    simp [h] at lower upper
    exact le_antisymm upper lower

/-- If each successful old name must still be read without ambiguity,
then the sharp effect on the complete incoming basis is diagonal. -/
theorem old_columns {I : Type*} [Fintype I] (P : Matrix I I ℂ)
    (project : Pᴴ * P = P)
    (read : ∀ i j, i ≠ j → ∑ k, star (P k i)*P k j = 0) :
    ∀ i j, i ≠ j → P i j = 0 := by
  intro i j h
  have eq := congrArg (fun A : Matrix I I ℂ => A i j) project
  change (Pᴴ * P) i j = P i j at eq
  rw [← eq, Matrix.mul_apply]
  exact read i j h

/-- Two finite signs need the actual error at BOTH inputs. -/
theorem endpoint_remainder (e f x y c : ℝ)
    (eu : 0 ≤ e) (fu : 0 ≤ f) (e' : e ≤ c*x) (f' : f ≤ c*y) (hc : 0 ≤ c) :
    |e-f| ≤ c*max x y := by
  apply abs_le.mpr
  have a := mul_le_mul_of_nonneg_left (le_max_left x y) hc
  have b := mul_le_mul_of_nonneg_left (le_max_right x y) hc
  constructor <;> linarith

end PaidWitness

section WholeList

/-- One verdict for a product of two independently occupied
parts rules out a simultaneous negative option in both. -/
theorem one_verdict_product {E F : Type*} [DecidableEq E] [DecidableEq F]
    (u : E → E → Prop) (v : F → F → Prop)
    (ud : ∀ x, u x x) (vd : ∀ y, v y y)
    (decode : E × F → Bool → E × F)
    (ok : ∀ a b : E × F, u a.1 b.1 → v a.2 b.2 →
      decode a (decide (a ≠ b)) = b) :
    (∀ x y, u x y → x = y) ∨ (∀ x y, v x y → x = y) := by
  by_cases hu : ∀ x y, u x y → x = y
  · exact Or.inl hu
  push Not at hu
  obtain ⟨a,b,h,e⟩ := hu
  right
  intro x y hxy
  by_contra d
  have h₀ := ok (a,x) (b,x) h (vd x)
  have h₁ := ok (a,x) (a,y) (ud a) hxy
  have n₀ : (a,x) ≠ (b,x) := fun u => e (congrArg Prod.fst u)
  have n₁ : (a,x) ≠ (a,y) := fun u => d (congrArg Prod.snd u)
  rw [decide_eq_true n₀] at h₀
  rw [decide_eq_true n₁] at h₁
  exact d (congrArg Prod.snd (h₀.symm.trans h₁))

/-- Conversely a single admitted partner needs only the actual
distinction bit and the holder's old name, in either direction. -/
theorem one_verdict_decode {E : Type*} [DecidableEq E] (f : E → E)
    (inv : Function.Involutive f) (x y : E) (can : y = x ∨ y = f x) :
    (if decide (x ≠ y) then f x else x) = y ∧
    (if decide (x ≠ y) then f y else y) = x := by
  by_cases eq : x = y
  · subst y
    simp
  · have h : y = f x := can.resolve_left (Ne.symm eq)
    rw [decide_eq_true eq,if_pos rfl,if_pos rfl,h,inv]
    exact ⟨rfl,rfl⟩

/-- Old name x and full-circuit result W x must be able to use
the SAME stationary signature. Compute this overlap without requiring
W x = x. The term W x = f x is indispensable. -/
theorem two_open_count {E : Type*} [DecidableEq E] [Fintype E]
    (f W : E → E) (inv : Function.Involutive f)
    (nf : ∀ x, f x ≠ x)
    (P : E → E → ℕ)
    (rows : ∀ x y, P x y = (if x = y then 1 else 0) +
      (if f x = y then 1 else 0)) :
    (∑ x, ∑ y, P x y * P (W x) y) =
    2 * ((∑ x, if W x = x then 1 else 0) +
         (∑ x, if W x = f x then 1 else 0)) := by
  have point : ∀ x, (∑ y, P x y * P (W x) y) =
      2 * ((if W x = x then 1 else 0) + (if W x = f x then 1 else 0)) := by
    intro x
    calc
      _ = P (W x) x + P (W x) (f x) := by
        simp only [rows x,add_mul,ite_mul,one_mul,zero_mul,Finset.sum_add_distrib]
        simp
      _ = _ := by
        have i₁ : f (W x) = x ↔ W x = f x :=
          ⟨fun h => (inv (W x)).symm.trans (congrArg f h),
           fun h => (congrArg f h).trans (inv x)⟩
        have i₂ : f (W x) = f x ↔ W x = x := inv.injective.eq_iff
        by_cases h : W x = x
        · rw [h,rows,rows]
          simp [nf x,Ne.symm (nf x)]
        · rw [rows,rows,if_neg h,if_neg (mt i₂.mp h)]
          simp only [i₁]
          ring
  simp_rw [point]
  rw [← Finset.mul_sum,Finset.sum_add_distrib]

/-- The measured coefficient is exactly twice the fraction of
partners which do not absorb the b correction. Constant terms in
the total count still occur, including in the zero-gain case. -/
theorem b_overlap_source (a c x y u v k j : ℝ) :
    (2*(a*x+(1-a)*k) - 2*(a*y+(1-a)*k)) +
    (2*(c*u+(1-c)*j) - 2*(c*v+(1-c)*j)) =
    2*a*(x-y) + 2*c*(u-v) := by ring

theorem whole_angle_margin (k s m b : ℝ) (hk : 0 < k) (hb : 0 < b)
    (margin : 192*k*s^2 < 1) (hm : m ≤ 2*b*s^2) : 6*k*m < b/16 := by
  have u := mul_lt_mul_of_pos_right margin hb
  have v := mul_le_mul_of_nonneg_left hm hk.le
  linarith only [u,v]

/-- Three passes address the same stationary name. With one bit
a length-three orbit segment must repeat at least one value. -/
theorem three_pass_orbit {E : Type*} [DecidableEq E] (U : E → E)
    (inj : Function.Injective U) (x y : E) (restore : E → Bool → E)
    (a : restore y (decide (x ≠ y)) = x)
    (b : restore y (decide (U x ≠ y)) = U x)
    (c : restore y (decide (U (U x) ≠ y)) = U (U x)) :
    U x = x ∨ U (U x) = x := by
  let d : Bool → E := restore y
  have two : ∀ i j k : Bool, d j = d i ∨ d k = d i ∨ d k = d j := by
    intro i j k
    cases i <;> cases j <;> cases k <;> simp
  have e := two (decide (x ≠ y)) (decide (U x ≠ y)) (decide (U (U x) ≠ y))
  unfold d at e
  rw [a,b,c] at e
  exact e.elim Or.inl (fun h => h.elim Or.inr (fun t => Or.inl (inj t)))

/-- On a single isolated exceptional site the image of every
discrepancy is read without ambiguity at its actual successor. -/
theorem next_contact {E I : Type*} (U : E → E)
    (slot successor : E → I) (send : I → I) (inj : Function.Injective send)
    (moves : ∀ x, successor (U x) = send (slot x))
    (x : E) (first : successor x = successor (U x))
    (next : successor (U x) = successor (U (U x)))
    (rest : slot x = slot (U x) → successor x = successor (U x) → U x = x) :
    U x = x := by
  simp only [moves] at next
  exact rest (inj next) first

/-- First and second loss terms on the active subspace sum
to the loss after two consecutive transfers. The Book price
uses only the first operator for this edge. -/
theorem next_loss {I : Type*} [DecidableEq I] [Fintype I]
    (P T : Matrix I I ℂ) (PT : P*T=T) :
    (P - Tᴴ*T) + Tᴴ*(P - Tᴴ*T)*T = P - (T*T)ᴴ*(T*T) := by
  rw [Matrix.conjTranspose_mul,Matrix.mul_assoc Tᴴ (P - Tᴴ*T) T,
      Matrix.sub_mul,PT,Matrix.mul_sub]
  simp only [Matrix.mul_assoc]
  abel

end WholeList

section FixedContact

/-- Explicit equality of two Boolean expressions. Both sides of
the equality are grouped before the Boolean coercion. -/
theorem occupied_formula_eq (h k f g t : Bool) :
    (t ^^ (h && k) ^^ ((h ^^ f) && k) ^^ ((h ^^ f) && (k ^^ g)) ^^
      (h && (k ^^ g))) = (t ^^ (f && g)) := by
  cases h <;> cases k <;> cases f <;> cases g <;> cases t <;> decide

/-- An actual claim in the old register. The corner computation
borrows the old answer and either occupied sign. Even when the
answer has already changed it restores the scratch register. -/
theorem compiled_claim (s b l f g j : Bool) :
    let box := fun (u w : Bool) =>
      w ^^ (u && l) ^^ ((u ^^ f) && l) ^^ ((u ^^ f) && (l ^^ g)) ^^ (u && (l ^^ g))
    let t := box b s
    let b' := b ^^ (t && j)
    let r := box b' t
    (r, b' ^^ (r && j)) = (s, b ^^ (f && g && j)) := by
  dsimp only
  simp only [occupied_formula_eq]
  have h := borrowed_gate (f && g) j s b
  have r : ((s ^^ (f && g)) ^^ (f && g)) = s := congrArg Prod.fst h
  rw [r] at h
  rw [r]
  exact h

/-- A fixed physical port has the same partner for every paid order.
The bit at the port is preserved, or the observed correction flips
it together with the borrowed component. -/
theorem after_first_corner (b s l change : Bool) :
    (b ^^ change, (s ^^ (b && l)) ^^ ((b ^^ change) && l)) =
       (b ^^ change, s ^^ (change && l)) := by
  cases b <;> cases s <;> cases l <;> cases change <;> decide

theorem first_corner_loss (b s l t change : Bool) :
    let w := (b ^^ change, s ^^ (change && l))
    (w ≠ (b,s) ∧ w ≠ (!b, s ^^ t)) ↔ (change = true ∧ l ≠ t) := by
  cases b <;> cases s <;> cases l <;> cases t <;> cases change <;> decide

/-- On a corrected name the two late-order gains add to two
pointwise. There is no independence assumption on the control t. -/
theorem fixed_complements (a t : Bool) :
    (if a = t then 0 else 2 : ℕ) + (if (!a) = t then 0 else 2) = 2 := by
  cases a <;> cases t <;> decide

/-- In the neutral order a separate old sign runs through both
values at each fixed control t, including the occupied extreme cases. -/
theorem fixed_neutral (t : Bool) :
    (if false = t then 0 else 2 : ℕ) + (if true = t then 0 else 2) = 2 := by
  exact fixed_complements false t

/-- Mismatched gains are invisible at equal *absolute* correction
counts. The identical spectra can have different variations. -/
theorem fixed_absolute_price (c d gain x y : ℝ) :
    (4*c - gain*(d-x) - (2-gain)*(d-y)) - (4*c - 2*d) =
      gain*x + (2-gain)*y := by ring

/-- The two derivative tests on the same physical map enforce
equality of the two components if the gains differ. -/
theorem two_orders_common (e p q u v : ℝ) (ne : u ≠ v)
    (one : e = u*p + (2-u)*q) (two : e = v*p + (2-v)*q) :
    p = q ∧ e = p+q := by
  have h : (u-v)*(p-q) = 0 := by
    calc
      _ = (u*p+(2-u)*q) - (v*p+(2-v)*q) := by ring
      _ = 0 := by rw [← one,← two,sub_self]
  have eq := sub_eq_zero.mp ((mul_eq_zero.mp h).resolve_left (sub_ne_zero.mpr ne))
  exact ⟨eq, by rw [one,eq]; ring⟩

/-- After the metric trace removes the common scalar, equality of
outer products gives a single sign, including null covectors. -/
theorem one_gradient_sign {I : Type*} (p q : I → ℝ)
    (same : ∀ i j, p i * p j = q i * q j) :
    p = q ∨ p = -q := by
  by_cases zero : ∀ i, q i = 0
  · left
    funext i
    have h := same i i
    rw [zero i,zero_mul] at h
    rw [zero i]
    exact (mul_eq_zero.mp h).elim id id
  push Not at zero
  obtain ⟨i,hi⟩ := zero
  have s : (p i-q i)*(p i+q i) = 0 := by
    calc
      _ = p i*p i - q i*q i := by ring
      _ = 0 := sub_eq_zero.mpr (same i i)
  rcases mul_eq_zero.mp s with pos | neg
  · left
    funext j
    exact mul_left_cancel₀ hi (by rw [← sub_eq_zero.mp pos, same i j, sub_eq_zero.mp pos])
  · right
    funext j
    change p j = -q j
    have h := same i j
    rw [eq_neg_of_add_eq_zero_left neg,neg_mul] at h
    apply mul_left_cancel₀ hi
    rw [mul_neg,← h,neg_neg]

end FixedContact


section CompleteHistory

/-- On wrong versions use one changing z component. It restores
the intertwining relation even for an unequal timing label. -/
theorem wrong_version_shift (s z q r : Bool) :
    ((s ^^ q) ^^ ((!z) && (q ^^ r))) = ((s ^^ (z && (q ^^ r))) ^^ r) := by
  cases s <;> cases z <;> cases q <;> cases r <;> decide

theorem matched_port {E : Type*} (f : E → E) (k : E ≃ E)
    (comm : ∀ x, k (f x) = f (k x)) (x y : E) :
    (y = x ∨ y = f x) ↔ (k y = k x ∨ k y = f (k x)) := by
  rw [← comm, k.injective.eq_iff, k.injective.eq_iff]

def observedWord {E A O : Type*} (step : A → E → E) (readout : E → O) :
    List A → E → List O
  | [], x => [readout x]
  | a::w, x => readout x :: observedWord step readout w (step a x)

/-- All real-valued statistics of a finite observation history,
before any normalisation. The alphabet can contain both directions.
This statement does not identify records named by an extra label. -/
theorem history_statistics {E A O : Type*} [Fintype E] (k : E ≃ E)
    (step next : A → E → E) (readout : E → O) (mass : E → ℝ)
    (moves : ∀ a x, k (step a x) = next a (k x))
    (port : ∀ x, readout (k x) = readout x)
    (weight : ∀ x, mass (k x) = mass x)
    (word : List A) (test : List O → ℝ) :
    ∑ x, mass x * test (observedWord step readout word x) =
    ∑ x, mass x * test (observedWord next readout word x) := by
  have hist : ∀ (w : List A) (x : E),
      observedWord next readout w (k x) = observedWord step readout w x := by
    intro w
    induction w with
    | nil => intro x; simp only [observedWord,port]
    | cons a w ih =>
      intro x
      simp only [observedWord,port,← moves,ih]
  rw [← Equiv.sum_comp k (fun x => mass x * test (observedWord next readout word x))]
  exact Finset.sum_congr rfl (fun x _ => by rw [weight,hist])

/-- Recover a normalised coefficient from the raw masses of two
successes followed by an exit, in the equal-correction class. -/
theorem labelled_third_exit (u d : ℝ) (pos : 0 < d) :
    let h₀ := (2-u)*d
    let h₁ := u*d
    0 < h₀+h₁ ∧ 2*h₁/(h₀+h₁) = u ∧ (h₀ = h₁ ↔ u = 1) := by
  dsimp only
  have s : (2-u)*d + u*d = 2*d := by ring
  have hp : 0 < 2*d := by positivity
  rw [s]
  refine ⟨hp, (div_eq_iff hp.ne').mpr (by ring), ?_⟩
  rw [mul_right_cancel_iff_of_pos pos]
  constructor <;> intro h <;> linarith

end CompleteHistory


end D0GRExecution
