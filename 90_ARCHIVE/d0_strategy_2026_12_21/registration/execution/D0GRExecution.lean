import Mathlib.Algebra.CharP.Lemmas
import Mathlib.Data.ZMod.Basic
import Mathlib.LinearAlgebra.Matrix.SchurComplement
import Mathlib.Analysis.Matrix.Order
import Mathlib.Analysis.Matrix.PosDef
import Mathlib.NumberTheory.Real.GoldenRatio
import Mathlib.Analysis.SpecialFunctions.Trigonometric.Basic
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.LinearCombination
import Mathlib.Tactic.Positivity
import Mathlib.LinearAlgebra.Matrix.Kronecker
import Mathlib.Analysis.Normed.Algebra.MatrixExponential
import Mathlib.Tactic.Module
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

section
variable {ι : Type*} [Fintype ι] [DecidableEq ι]

/-- Half the sum of the identity and the two-sign comparison. The expression also applies to
noncommuting projectors. One trace counts all the input columns. -/
theorem order_harmonic (P E : Matrix ι ι ℝ) (pp : P * P = P) :
    trace (E * P + (1-E) * (1-P)) =
      (Fintype.card ι : ℝ) - trace P - trace E + 2 * trace (P * E * P) := by
  have h : trace (P * E * P) = trace (E * P) := by
    rw [Matrix.mul_assoc, trace_mul_comm, Matrix.mul_assoc, pp]
  rw [h, Matrix.mul_sub, Matrix.mul_one, Matrix.sub_mul, Matrix.one_mul,
    trace_add, trace_sub, trace_sub, trace_sub, trace_one]
  ring

/-- A sign invisible to arbitrary histories of sharp readout kills
the whole first derivative. No assumption of equal ranks. -/
theorem hidden_record_trace (P E : Matrix ι ι ℝ) (pp : P * P = P) :
    trace ((P - (1-P)) * (E * P + (1-E) * (1-P))) =
      trace E + trace P - (Fintype.card ι : ℝ) := by
  have x : P * (P - (1-P)) = P := by
    rw [Matrix.mul_sub, Matrix.mul_sub, pp, Matrix.mul_one, sub_self, sub_zero]
  have y : (1-P) * (P - (1-P)) = -(1-P) := by
    rw [Matrix.sub_mul, Matrix.one_mul, x, sub_right_comm, sub_self, zero_sub]
  rw [trace_mul_comm, Matrix.add_mul, Matrix.mul_assoc, x,
      Matrix.mul_assoc _ (1-P), y, Matrix.mul_neg, trace_add, trace_neg,
      Matrix.mul_sub, Matrix.mul_one, Matrix.sub_mul, Matrix.one_mul,
      trace_sub, trace_sub, trace_sub, trace_one]
  ring

/-- At every length, even with previous state correlations, the sharp
history determines the product of effects when those effects commute with
each branch. This applies to both circuits with the *same* F. -/
theorem recorded_history {σ : Type*}
    (M F : σ → Matrix ι ι ℝ)
    (effect : ∀ i, (M i)ᴴ * M i = F i)
    (central : ∀ i j, M i * F j = F j * M i)
    (w : List σ) :
    (w.map M).prodᴴ * (w.map M).prod = (w.map F).prod := by
  induction w with
  | nil => simp
  | cons i t ih =>
    have commute : (t.map M).prod * F i = F i * (t.map M).prod := by
      clear ih
      induction t with
      | nil => simp
      | cons j t ht =>
        simp only [List.map_cons, List.prod_cons]
        rw [Matrix.mul_assoc, ht, ← Matrix.mul_assoc, central j i,
          Matrix.mul_assoc]
    simp only [List.map_cons, List.prod_cons, conjTranspose_mul]
    rw [Matrix.mul_assoc, ← Matrix.mul_assoc (M i)ᴴ, effect, ← commute,
      ← Matrix.mul_assoc, ih]
    have h := congrArg Matrix.conjTranspose commute
    have self : (F i)ᴴ = F i := by
      rw [← effect, conjTranspose_mul, conjTranspose_conjTranspose]
    rw [conjTranspose_mul, conjTranspose_mul, self] at h
    rw [← ih, Matrix.mul_assoc, commute, ← Matrix.mul_assoc, ← h, Matrix.mul_assoc]

/-- Decomposing the two real port entries, an unambiguous certificate
on each definite class leaves one real sign throughout that class. -/
theorem unique_real_mark {E : Type*} [NormedAddCommGroup E] [NormedSpace ℝ E]
    {x y : E} (hx : ‖x‖ = 1) (hy : ‖y‖ = 1)
    {a b : ℝ} (hb : b ≠ 0) (miss : a • x + b • y = 0) :
    ∃ r : ℝ, (r = 1 ∨ r = -1) ∧ a + b*r = 0 ∧ y = r • x := by
  let r := b⁻¹ * -a
  have eq : y = r • x := by
    have h : b • y = -(a • x) := eq_neg_of_add_eq_zero_left ((add_comm _ _).trans miss)
    have same := congrArg (fun v : E => b⁻¹ • v) h
    simpa only [inv_smul_smul₀ hb, r, mul_smul, neg_smul, smul_neg] using same
  have valid : |r| = 1 := by
    rw [eq, norm_smul, Real.norm_eq_abs, hx, mul_one] at hy
    exact hy
  refine ⟨r, ?_, ?_, eq⟩
  · exact (abs_eq (by norm_num : (0:ℝ) ≤ 1)).mp valid
  · rw [show r = b⁻¹ * -a by rfl, ← mul_assoc, mul_inv_cancel₀ hb, one_mul,
        add_neg_cancel]

/-- A sharp obstruction on the first unused component of a real recording
cell. Y is the same addressed spin move in both words, and the total
counts of X, W and Y agree. Word products are in reverse chronological order. -/
theorem ordered_spin_words (X W Y : Matrix ι ι ℝ)
    (xx : X * X = -1) (ww : W * W = -1) (yy : Y * Y = -1)
    (good : W * Y = Y * W) (bad : X * Y = -(Y * X)) :
    (Y*Y)*Y*(X*X)*(W*Y)*W = 1 ∧
    (Y*Y)*Y*(W*W)*(X*Y)*X = -1 := by
  constructor
  · rw [xx, yy, good, Matrix.neg_mul, Matrix.one_mul, Matrix.mul_neg,
      Matrix.mul_one, neg_neg, ← Matrix.mul_assoc, yy,
      Matrix.neg_mul, Matrix.one_mul, Matrix.neg_mul, ww, neg_neg]
  · rw [ww, yy, Matrix.neg_mul, Matrix.one_mul, Matrix.mul_neg,
      Matrix.mul_one, neg_neg, bad, Matrix.mul_neg, ← Matrix.mul_assoc, yy]
    simp only [Matrix.neg_mul, Matrix.one_mul, neg_neg, xx]

omit [DecidableEq ι] in
/-- Extending old inputs along the golden letter erases the orientation
choice exactly, even if the input has a reference. -/
theorem unused_column {κ : Type*} [Fintype κ]
    (G V : Matrix ι ι ℝ) (J : Matrix ι κ ℝ)
    (same : V * J = J) (back : Vᴴ * J = J) :
    (G * V) * J = G * J ∧ Jᴴ * V = Jᴴ := by
  have h := congrArg Matrix.conjTranspose back
  rw [conjTranspose_mul, conjTranspose_conjTranspose] at h
  exact ⟨by rw [Matrix.mul_assoc, same], h⟩

/-- The field derivative of the common weight has no regular zero.
For H C = M the tensor that would need to vanish is tr(M) I - 2 M. -/
theorem frame_obstruction (M : Matrix (Fin 4) (Fin 4) ℝ)
    (h : (trace M) • (1 : Matrix (Fin 4) (Fin 4) ℝ) = (2:ℝ) • M) : M = 0 := by
  have t := congrArg trace h
  rw [trace_smul, trace_smul, trace_one, smul_eq_mul, smul_eq_mul] at t
  norm_num at t
  have z : trace M = 0 := by linarith
  rw [z, zero_smul] at h
  exact (smul_eq_zero.mp h.symm).resolve_left (by norm_num)

end


section

/-- The next readable result together with all the retained labels is
the minimal refinement. Here 'same' is the equality of the retained
profiles at this step, including the prescribed comparison. -/
theorem minimal_birth {Ω Y B S : Type*} (q : Ω → Y) (answer : Ω → B)
    (record : Ω → S) (reached : Function.Surjective record)
    (same : ∀ x y, record x = record y ↔ q x = q y ∧ answer x = answer y) :
    ∃ e : S ≃ Set.range (fun w => (q w, answer w)),
      ∀ w, (e (record w)).val = (q w, answer w) := by
  choose start spec using reached
  let f : S → Set.range (fun w => (q w, answer w)) :=
    fun s => ⟨(q (start s), answer (start s)), start s, rfl⟩
  have h (w : Ω) : (f (record w)).val = (q w, answer w) :=
    Prod.ext ((same _ _).mp (spec (record w))).1 ((same _ _).mp (spec (record w))).2
  have inj : Function.Injective f := by
    intro s t st
    have eq : (q (start s), answer (start s)) = (q (start t), answer (start t)) :=
      congrArg Subtype.val st
    rw [← spec s, ← spec t]
    exact (same _ _).mpr (Prod.mk.inj eq)
  have surj : Function.Surjective f := by
    rintro ⟨_, w, rfl⟩
    exact ⟨record w, Subtype.ext (h w)⟩
  exact ⟨Equiv.ofBijective f ⟨inj, surj⟩, h⟩

variable {ι κ : Type*} [Fintype ι] [DecidableEq ι] [Fintype κ] [DecidableEq κ]

omit [DecidableEq κ] in
/-- A full orthogonal clock has a coisometric first row. Retracting
the original embedding forces this row on all columns, including
those which only occur after the first record. -/
theorem birth_row (C : Matrix ι κ ℝ) (J : Matrix κ ι ℝ)
    (back : C * J = 1) (embed : Jᴴ * J = 1) (onto : C * Cᴴ = 1) :
    C = Jᴴ := by
  have h := congrArg Matrix.conjTranspose back
  rw [conjTranspose_mul, conjTranspose_one] at h
  have z : (Cᴴ-J)ᴴ * (Cᴴ-J) = 0 := by
    rw [conjTranspose_sub, conjTranspose_conjTranspose, Matrix.sub_mul,
      Matrix.mul_sub, Matrix.mul_sub, back, embed, onto, h, sub_self]
  have t := trace_conjTranspose_mul_self_eq_zero_iff.mp
    (by rw [z, trace_zero] : trace ((Cᴴ-J)ᴴ * (Cᴴ-J)) = 0)
  have eq := congrArg Matrix.conjTranspose (sub_eq_zero.mp t)
  rwa [conjTranspose_conjTranspose] at eq

omit [DecidableEq κ] in
/-- The trace with a variation at one occupied port is a return from
that port. No cyclicity or minimality assumption is needed. -/
theorem return_moment (V : Matrix ι ι ℝ) (J : Matrix ι κ ℝ)
    (A : Matrix κ κ ℝ) (n : ℕ) :
    trace (V^n * (V * (J * A * Jᴴ))) = trace ((Jᴴ * V^(n+1) * J) * A) := by
  rw [← Matrix.mul_assoc, ← pow_succ, ← Matrix.mul_assoc, trace_mul_comm,
    Matrix.mul_assoc, Matrix.mul_assoc]

omit [DecidableEq κ] in
/-- Equality of the derivatives of the transmitted real densities
at consecutive instants leaves no free insertion on a spanning family.
This is applied once for each incoming status. The dual rows express
the reachability test, with no assumption of orthonormal visits. -/
theorem reached_source (V A : Matrix ι ι ℝ)
    (x : κ → Matrix ι Unit ℝ) (d : κ → Matrix Unit ι ℝ)
    (full : ∑ i, x i * d i = 1)
    (normal : ∀ i, (V * x i)ᴴ * (V * x i) = 1)
    (tan : ∀ i, (A * x i)ᴴ * (V * x i) = 0)
    (readout : ∀ i, A * x i * (V * x i)ᴴ + V * x i * (A * x i)ᴴ = 0) :
    A = 0 := by
  have killed (i : κ) : A * x i = 0 := by
    have h := reference_response (V * x i) (A * x i) (normal i) (tan i)
    rw [readout, Matrix.zero_mul] at h
    exact h.symm
  calc
    _ = A * 1 := (Matrix.mul_one _).symm
    _ = 0 := by
      rw [← full, Matrix.mul_sum]
      exact Finset.sum_eq_zero (fun i _ => by rw [← Matrix.mul_assoc, killed, Matrix.zero_mul])

omit [DecidableEq ι] [DecidableEq κ] [Fintype κ] in
/-- Two windows with a nonzero common overlap cannot carry
different signs of one and the same isometric comparison. -/
theorem overlap_sign (X Y : Matrix ι κ ℝ) (s t : ℝ)
    (ns : s*s = 1) (hit : Xᴴ * Y ≠ 0)
    (conserve : (s • X)ᴴ * (t • Y) = Xᴴ * Y) : s = t := by
  rw [conjTranspose_smul, star_trivial, Matrix.smul_mul, Matrix.mul_smul,
    smul_smul] at conserve
  have zz : (s*t-1) • (Xᴴ * Y) = 0 := by rw [sub_smul, one_smul, conserve, sub_self]
  have st := sub_eq_zero.mp ((smul_eq_zero.mp zz).resolve_right hit)
  calc
    s = s * (s*t) := by rw [st, mul_one]
    _ = t := by rw [← mul_assoc, ns, one_mul]

/-- Consecutive return lengths remove the finite sign ambiguity. -/
theorem consecutive_returns {α : Type*} (r : ℕ → α) (n m : ℕ)
    (one : ∀ i < n, r (i+1) = r (i+1+m))
    (two : ∀ i < n, r i = r (i+(m+1))) :
    ∀ i ≤ n, r i = r 0 := by
  intro i hi
  induction i with
  | zero => rfl
  | succ i ih =>
    have valid : i < n := hi
    rw [one i valid, show i+1+m = i+(m+1) by omega, ← two i valid]
    exact ih valid.le

end

section

variable {ι κ : Type*} [Fintype ι] [DecidableEq ι] [Fintype κ] [DecidableEq κ]

/-- Pull the actual second reflection out of the clock. For an individual
parameter s, X = (I-sV)^{-1} sVJ is characterized by the linear equation
below. No commutation or completeness assumption on the other states. -/
theorem occupied_contact (V : Matrix ι ι ℝ) (J X : Matrix ι κ ℝ) (s : ℝ)
    (power : (1 - s • V) * X = s • (V * J)) :
    det (1 - s • (V * (1 - (2:ℝ) • (J * Jᴴ)))) =
      det (1 - s • V) * det (1 + (2:ℝ) • (Jᴴ * X)) := by
  have split : 1 - s • (V * (1 - (2:ℝ) • (J * Jᴴ))) =
      (1 - s • V) * (1 + ((2:ℝ) • X) * Jᴴ) := by
    rw [Matrix.mul_sub, Matrix.mul_one, Matrix.mul_smul, smul_sub,
      Matrix.mul_add, Matrix.mul_one, ← Matrix.mul_assoc (1 - s • V),
      Matrix.mul_smul, power, Matrix.smul_mul, Matrix.smul_mul, Matrix.mul_assoc V,
      smul_comm (2:ℝ) s, sub_sub_eq_add_sub, add_sub_right_comm]
  rw [split, det_mul, det_one_add_mul_comm, Matrix.mul_smul]

omit [DecidableEq κ] in
/-- An old label is recovered with certainty. Allow an arbitrary
orthogonal change of coordinates on the old *output*. -/
theorem old_membership (F : Matrix ι κ ℝ) (J : Matrix κ ι ℝ) (R : Matrix ι ι ℝ)
    (same : F * J = R) (embed : Jᴴ * J = 1) (onto : F * Fᴴ = 1)
    (faithful : Rᴴ * R = 1) :
    Fᴴ * F = J * Jᴴ := by
  have row : Rᴴ * F = Jᴴ := birth_row _ _ (by rw [Matrix.mul_assoc, same, faithful])
    embed (by rw [conjTranspose_mul, conjTranspose_conjTranspose, Matrix.mul_assoc,
      ← Matrix.mul_assoc F, onto, Matrix.one_mul, faithful])
  have rr : R * Rᴴ = 1 := mul_eq_one_comm.mp faithful
  calc
    _ = (Rᴴ * F)ᴴ * (Rᴴ * F) := by
      rw [conjTranspose_mul, conjTranspose_conjTranspose, Matrix.mul_assoc,
        ← Matrix.mul_assoc R, rr, Matrix.one_mul]
    _ = J * Jᴴ := by rw [row, conjTranspose_conjTranspose]

/-- A normalized old transfer through an isometric carrier cannot
store another answer in a hidden line if its compression is already
the old orthogonal action. -/
theorem old_relay (J : Matrix κ ι ℝ) (B : Matrix κ κ ℝ) (A : Matrix ι ι ℝ)
    (input : Jᴴ * J = 1) (physical : Bᴴ * B = 1) (old : Aᴴ * A = 1)
    (test : Jᴴ * B * J = A) : B * J = J * A := by
  have h : Aᴴ * Jᴴ = (B * J)ᴴ := by
    apply birth_row
    · rw [Matrix.mul_assoc, ← Matrix.mul_assoc Jᴴ, test, old]
    · rw [conjTranspose_mul, Matrix.mul_assoc, ← Matrix.mul_assoc Bᴴ, physical,
          Matrix.one_mul, input]
    · rw [conjTranspose_mul, conjTranspose_conjTranspose, conjTranspose_conjTranspose,
          Matrix.mul_assoc, ← Matrix.mul_assoc Jᴴ, input, Matrix.one_mul, old]
  rw [← conjTranspose_mul] at h
  exact Matrix.conjTranspose_injective h.symm

omit [DecidableEq κ] in
/-- On the backward part the product is read in reverse. One ordered
prefix then annihilates the entire central-odd sector. No dimension
bound on the internal memory appears in the hypotheses. -/
theorem old_prefix (R : Matrix κ ι ℝ) (X Y Z : Matrix ι ι ℝ)
    (x y : Matrix κ κ ℝ)
    (first : x * R = R * X) (second : y * R = R * Y)
    (pair : y * x * R = R * (X * Y))
    (order : Y * X = Z * (X * Y))
    (unit : X * Y * (X * Y)ᴴ = 1) : R * Z = R := by
  have matchXY : R * Z * (X * Y) = R * (X * Y) := by
    rw [Matrix.mul_assoc, ← order, ← Matrix.mul_assoc R Y, ← second,
      Matrix.mul_assoc, ← first, ← Matrix.mul_assoc, pair]
  have h := congrArg (fun T => T * (X * Y)ᴴ) matchXY
  simpa only [Matrix.mul_assoc (R * Z), Matrix.mul_assoc R (X * Y), unit, Matrix.mul_one] using h

/-- For a positive transfer with the root filtered out, P is the
missing row sum. Every finite sum of tails is bounded by the identity.
This also applies if other outcomes are measured and pooled. -/
theorem return_tails (F : Matrix ι ι ℝ →ₗ[ℝ] Matrix ι ι ℝ)
    (P ρ : Matrix ι ι ℝ) (bound : ρ ≤ P)
    (preserve : Monotone F) (root : F 1 = 1 - P) (n : ℕ) :
    (∑ j ∈ Finset.range n, (F^[j]) ρ) ≤ 1 := by
  have telescope (m : ℕ) :
      (∑ j ∈ Finset.range m, (F^[j]) P) = 1 - (F^[m]) 1 := by
    induction m with
    | zero => simp
    | succ m ih =>
      rw [Finset.sum_range_succ']
      simp only [Function.iterate_succ_apply', Function.iterate_zero_apply]
      rw [← map_sum, ih, map_sub, root]
      abel
  have z : F^[n] 0 = 0 := by
    induction n with
    | zero => rfl
    | succ n ih => rw [Function.iterate_succ_apply', ih, map_zero]
  have good : (0 : Matrix ι ι ℝ) ≤ F^[n] 1 := by
    have h := (preserve.iterate n) (show (0 : Matrix ι ι ℝ) ≤ 1 from zero_le_one)
    rwa [z] at h
  exact (Finset.sum_le_sum (s := Finset.range n)
    (fun j _ => (preserve.iterate j) bound)).trans
      ((telescope n).le.trans (sub_le_self _ good))

/-- Separation of the two eight-step orders on the first short
return. No restriction on the working matrix beyond the bound on
the recorded flip probability. -/
theorem early_separation (p f : ℝ) (hp : 0 < p) (split : p+p^2=1)
    (upper : f ≤ 4*p^3) :
    80*p^23 ≤ 4*p^7*((p+16*p^8)*(1-f)+(p^13-4*p^12)*f-p^7) := by
  have ps : p < 1 := by nlinarith [sq_pos_of_pos hp]
  have id : (p+16*p^8)*(1-f)+(p^13-4*p^12)*f-p^7 =
      20*p^16 + (p+16*p^8+(4-p)*p^12)*(4*p^3-f) := by
    linear_combination (-16*p^14 - 16*p^12 + 16*p^11 - 32*p^10 - 16*p^9 -
      16*p^8 - p^5 + p^4 - 2*p^3 - p^2 - p) * split
  rw [id, mul_add, show 4*p^7*(20*p^16) = 80*p^23 by ring]
  have lp : 0 < 4-p := by linarith
  have gap := sub_nonneg.mpr upper
  exact le_add_of_nonneg_right (by positivity)

/-- Only P is initially presented. The masses of the recorded flip
are p^3 times the squared output norms below. With the two opposed
claims their sum is the complement of the signed full trace. -/
theorem terminal_bit (P E H : Matrix ι ι ℝ)
    (pp : P * P = P) (ps : Pᴴ = P)
    (ee : E * E = E) (es : Eᴴ = E)
    (hh : H * H = H) (hs : Hᴴ = H)
    (rank : trace E = trace H) :
    let D := fun F : Matrix ι ι ℝ => (1 - (2:ℝ) • F) * (1 - (2:ℝ) • P)
    let X := (1-D E)*P
    let Y := (1+D H)*P
    trace (Xᴴ*X) + trace (Yᴴ*Y) = 4*trace P - (trace (D E) - trace (D H)) := by
  have hP : (1 - (2:ℝ) • P) * P = -P := by
    rw [Matrix.sub_mul, Matrix.one_mul, Matrix.smul_mul, pp, two_smul, sub_add_eq_sub_sub,
      sub_self, zero_sub]
  have start (F : Matrix ι ι ℝ) :
      (1 - (2:ℝ) • F) * (1 - (2:ℝ) • P) * P = (2:ℝ) • (F * P) - P := by
    rw [Matrix.mul_assoc, hP, Matrix.mul_neg, Matrix.sub_mul, Matrix.one_mul,
      Matrix.smul_mul, neg_sub]
  have tr (F : Matrix ι ι ℝ) : trace (P * (F * P)) = trace (F * P) := by
    rw [trace_mul_comm, Matrix.mul_assoc, pp]
  dsimp only
  rw [Matrix.sub_mul, Matrix.add_mul, start E, start H, Matrix.one_mul, add_sub_cancel]
  simp only [conjTranspose_sub, conjTranspose_smul, star_trivial, conjTranspose_mul, es, hs, ps,
    Matrix.sub_mul, Matrix.mul_sub, Matrix.smul_mul, Matrix.mul_smul,
    Matrix.one_mul, Matrix.mul_one, Matrix.mul_assoc, pp, trace_sub, trace_smul,
    trace_one, smul_eq_mul]
  rw [← Matrix.mul_assoc E E P, ee, ← Matrix.mul_assoc H H P, hh, tr E, tr H, rank]
  ring

/-- Interchanging the same two names costs no change to the quadratic
part. The coefficient of the actual oriented trace is determined. -/
theorem paired_return (U W K : Matrix ι ι ℝ)
    (u : U * Uᴴ = 1) (w : W * Wᴴ = 1) (a b : ℝ) :
    let A := Uᴴ * K * W
    let B := Wᴴ * K * U
    let f := fun X : Matrix ι ι ℝ => a • (1 : Matrix ι ι ℝ) + b • X
    trace ((f A)ᴴ * f A) - trace ((f B)ᴴ * f B) = 2*a*b*trace (A-B) := by
  have norm (C D : Matrix ι ι ℝ) (c : C * Cᴴ = 1) (d : D * Dᴴ = 1) :
      trace ((Cᴴ * K * D)ᴴ * (Cᴴ * K * D)) = trace (Kᴴ * K) := by
    rw [conjTranspose_mul, conjTranspose_mul, conjTranspose_conjTranspose,
      Matrix.mul_assoc Dᴴ, trace_mul_comm Dᴴ]
    simp only [Matrix.mul_assoc]
    rw [d, Matrix.mul_one, ← Matrix.mul_assoc C, c, Matrix.one_mul]
  have expand (A : Matrix ι ι ℝ) :
      trace ((a • (1 : Matrix ι ι ℝ) + b • A)ᴴ * (a • (1 : Matrix ι ι ℝ) + b • A)) =
      a^2*trace (1 : Matrix ι ι ℝ) + 2*a*b*trace A + b^2*trace (Aᴴ*A) := by
    simp only [conjTranspose_add, conjTranspose_smul, conjTranspose_one, star_trivial,
      Matrix.add_mul, Matrix.mul_add, Matrix.smul_mul, Matrix.mul_smul, Matrix.one_mul,
      Matrix.mul_one, trace_add, trace_smul, smul_eq_mul, trace_conjTranspose]
    ring
  dsimp only
  rw [expand, expand, norm U W u w, norm W U w u, trace_sub]
  ring

end

/-- Local scale and two independent relay variations. The last premise is
supplied by the frame equation if the measured stress tensors differ. -/
theorem selected_pair (m n u v A B : ℝ)
    (scale : m*A+n*B = 0) (visible : m*A ≠ 0 ∨ n*B ≠ 0)
    (first : u*A = 0) (second : v*B = 0)
    (arc₁ : u^2 = 4*(1-m^2)) (arc₂ : v^2 = 4*(1-n^2))
    (distinct : m+n = 0 → False) :
    (m = 1 ∧ n = 1) ∨ (m = -1 ∧ n = -1) := by
  have live₁ : m*A ≠ 0 := by
    intro h
    rcases visible with h₁ | h₂
    · exact h₁ h
    · exact h₂ (by linarith)
  have live₂ : n*B ≠ 0 := by
    intro h
    exact live₁ (by linarith)
  have extreme (x dx y : ℝ) (nz : x*y ≠ 0)
      (stat : dx*y = 0) (arc : dx^2 = 4*(1-x^2)) : x = 1 ∨ x = -1 := by
    have d : dx = 0 := (mul_eq_zero.mp stat).resolve_right (fun h => nz (by rw [h, mul_zero]))
    rw [d] at arc
    have h : (x-1)*(x- -1) = 0 := by linarith
    exact (mul_eq_zero.mp h).imp sub_eq_zero.mp sub_eq_zero.mp
  rcases extreme m u A live₁ first arc₁ with hm | hm <;>
    rcases extreme n v B live₂ second arc₂ with hn | hn
  · exact Or.inl ⟨hm, hn⟩
  · exact False.elim (distinct (by linarith))
  · exact False.elim (distinct (by linarith))
  · exact Or.inr ⟨hm, hn⟩

/-- The same old profile must remain sufficient after the next action.
There is no assertion about an unobserved price in this premise. -/
theorem old_quotient {ι κ : Type*} [Fintype ι] [Fintype κ] [DecidableEq κ]
    (A : Matrix κ ι ℝ) (M : Matrix ι ι ℝ) (section_A : A * Aᴴ = 1)
    (future : ∀ x y, A *ᵥ x = A *ᵥ y → A *ᵥ (M *ᵥ x) = A *ᵥ (M *ᵥ y)) :
    A * M = (A * M * Aᴴ) * A := by
  classical
  apply Matrix.ext_of_mulVec_single
  intro i
  simp only [← Matrix.mulVec_mulVec]
  apply future
  rw [Matrix.mulVec_mulVec, section_A, Matrix.one_mulVec]

/-- A branch that was read several times need not have been sampled
several times. Consistency of its final amplitude under one retained
split suffices to determine the midpoint. -/
theorem retained_midpoint (p : ℝ) (pos : 0 < p) (small : p < 1)
    (f : ℝ → ℝ) (refine : ∀ x y, f (p*x + (1-p)*y) = p*f x + (1-p)*f y)
    (x y : ℝ) : 2*f ((x+y)/2) = f x+f y := by
  let m := (x+y)/2
  have id : p*(p*m+(1-p)*x)+(1-p)*(p*y+(1-p)*m) = m := by
    unfold m
    ring
  have h := refine (p*m+(1-p)*x) (p*y+(1-p)*m)
  rw [id, refine, refine] at h
  have nz : p*(1-p) ≠ 0 := ne_of_gt (mul_pos pos (sub_pos.mpr small))
  change 2*f m = _
  apply mul_left_cancel₀ nz
  linear_combination h

/-- Any scalar curvature term is alternating in its two indices, even
when the inserted scalar one-form has nonzero curl. -/
theorem scalar_curvature_zero {ι : Type*} [Fintype ι]
    (C F : ι → ι → ℝ) (symm : ∀ i j, C i j = C j i)
    (skew : ∀ i j, F i j = -F j i) :
    (∑ i, ∑ j, C i j * F i j) = 0 := by
  have h : (∑ i, ∑ j, C i j * F i j) = -(∑ i, ∑ j, C i j * F i j) := by
    conv_lhs => rw [Finset.sum_comm]
    simp only [← Finset.sum_neg_distrib]
    refine Finset.sum_congr rfl (fun j _ => Finset.sum_congr rfl (fun i _ => ?_))
    rw [symm i j, skew i j, mul_neg]
  linarith

/-- The empty column and a sharp, common reading of the retained
letter determine the whole operation. H may also be the difference
of two tangent maps when the old frames have been aligned. -/
theorem retained_column {ι κ σ : Type*} [Fintype ι] [DecidableEq ι] [Fintype κ]
    [Fintype σ] (H : Matrix σ ι ℝ) (J T : Matrix ι κ ℝ)
    (D : Matrix ι ι ℝ) (R : Matrix σ σ ℝ)
    (basis : J * Jᴴ + T * Tᴴ = 1)
    (contrast : D * J = T) (old : H * J = 0) (readout : H * D = R * H) :
    H = 0 := by
  have ht : H * T = 0 := by
    rw [← contrast, ← Matrix.mul_assoc, readout, Matrix.mul_assoc, old, Matrix.mul_zero]
  calc
    H = H * (J * Jᴴ + T * Tᴴ) := by rw [basis, Matrix.mul_one]
    _ = 0 := by rw [Matrix.mul_add, ← Matrix.mul_assoc, ← Matrix.mul_assoc,
                       old, ht, Matrix.zero_mul, Matrix.zero_mul, zero_add]

/-- A live compression equal to p times the identity cannot at the
same time be the restriction of a commuting sharp observation. -/
theorem incompatible_record {ι : Type*} [Fintype ι]
    (C Q : Matrix ι ι ℝ) (p : ℝ) (hp : 0 < p) (small : p < 1) (live : C ≠ 0)
    (cc : C * C = C) (qq : Q * Q = Q) (saturated : C * Q * C = p • C) :
    C * Q ≠ Q * C := by
  intro h
  have eq : Q * C = p • C := by
    rw [h, Matrix.mul_assoc, cc] at saturated
    exact saturated
  have hh : p • C = (p * p) • C := by
    calc
      p • C = Q * (Q * C) := by rw [← Matrix.mul_assoc, qq, eq]
      _ = (p * p) • C := by rw [eq, Matrix.mul_smul, eq, mul_smul]
  have z : (p - p * p) • C = 0 := by rw [sub_smul, hh.symm, sub_self]
  have pos : 0 < p - p*p := by nlinarith
  exact (smul_ne_zero (ne_of_gt pos) live) z

/-- Two ordinary probabilities with a fixed golden reference determine
the next ratio, including its sign. The denominator can be used on the
whole interval whose overlap is certified independently. -/
theorem old_probability_ratio (p a x y : ℝ)
    (h : a^2 = p) (pos : 0 < p) (live : y ≠ 0) :
    ((a*x + p*y)^2 - p*x^2 - p^2*y^2) / (2*a*p*y^2) = x/y := by
  have ha : a ≠ 0 := by
    intro h0
    rw [h0, zero_pow (by decide : (2:ℕ) ≠ 0)] at h
    exact (ne_of_gt pos) h.symm
  rw [div_eq_div_iff (by positivity) live]
  linear_combination x^2*y*h

/-- Only the recovered ratios of consecutive amplitudes enter the
two matrices. Their common normalization and its first change cancel. -/
theorem old_response_change {ι : Type*} [Fintype ι] [DecidableEq ι]
    (S T F L dS dT dF : Matrix ι ι ℝ)
    (inv : L * S = 1) (data : T = S * F)
    (change : dT = dS * F + S * dF) (r : ℝ) :
    L * ((dT + r • T) - (dS + r • S) * F) = dF := by
  rw [data, change, Matrix.add_mul, Matrix.smul_mul, add_sub_add_right_eq_sub,
      add_sub_cancel_left, ← Matrix.mul_assoc, inv, Matrix.one_mul]

/-- The last new direction selects the two old orientations with equal
unnormalized masses. The observation includes the stage in the event. -/
theorem active_reentry (a p f g : ℝ) (aa : a^2 = p) :
    (a*(-p))^2 = p^3 ∧ (p*a)^2 = p^3 ∧
    (a*(-p))^2*f + (p*a)^2*g = p^3*(f+g) := by
  rw [mul_pow, mul_pow, neg_sq, aa]
  exact ⟨by ring, by ring, by ring⟩

/-- A saturated literal old sign forces the whole odd response.
No nonzero gravitational response is assumed in the test. -/
theorem signed_old_answer (p z : ℝ) (hp : 0 < p) (split : p+p^2 = 1)
    (low : -1 ≤ z) (test : (1+(p+p^2*z)^2)/2 = 1) : z = 1 := by
  have lt : p < 1 := by nlinarith [sq_pos_of_pos hp]
  have pos : 0 < p+p^2*z := by
    nlinarith [mul_nonneg (sq_nonneg p) (sub_nonneg.mpr low)]
  have unit : p+p^2*z = 1 := by nlinarith [sq_nonneg (p+p^2*z-1)]
  apply mul_left_cancel₀ (sq_pos_of_pos hp).ne'
  linarith

/-- At the two endpoints only one relative correction is necessary.
The intervening matrix need not commute with the central involution. -/
theorem single_reference {ι : Type*} [Fintype ι] [DecidableEq ι]
    (A B K : Matrix ι ι ℝ) (hb : B * Bᴴ = 1) :
    (Aᴴ * B) * (Bᴴ * K * A) * (Bᴴ * A) =
      (Aᴴ * K * B) * ((Bᴴ * A) * (Bᴴ * A)) := by
  have cancel (X Y : Matrix ι ι ℝ) : X * B * (Bᴴ * Y) = X * Y := by
    rw [Matrix.mul_assoc X, ← Matrix.mul_assoc B, hb, Matrix.one_mul]
  rw [Matrix.mul_assoc Bᴴ K A, cancel, ← Matrix.mul_assoc (Aᴴ * K * B),
    cancel, Matrix.mul_assoc Aᴴ K A]

/-- When the conjugacy extends to the actual closed clock, all its
harmonics agree. The assumptions include the short returns. -/
theorem all_turns {ι : Type*} [Fintype ι] [DecidableEq ι]
    (V W J : Matrix ι ι ℝ) (isom : Jᴴ * J = 1) (onto : J * Jᴴ = 1)
    (step : V * J = J * W) (k : ℕ) : trace (V^k) = trace (W^k) := by
  have lift (n : ℕ) : V^n * J = J * W^n := by
    induction n with
    | zero => simp
    | succ n prev =>
      rw [pow_succ, pow_succ, Matrix.mul_assoc, step,
          ← Matrix.mul_assoc, prev, Matrix.mul_assoc]
  calc
    trace (V^k) = trace (V^k * J * Jᴴ) := by
      rw [Matrix.mul_assoc, onto, Matrix.mul_one]
    _ = trace (W^k) := by
      rw [lift, trace_mul_comm, ← Matrix.mul_assoc, isom, Matrix.one_mul]

/-- A single occupied two-port suffices. The hypothesis is a bound
on the actual joint map, not the separate norms of its four entries. -/
theorem golden_joint {E F : Type*} [NormedAddCommGroup E] [NormedSpace ℝ E]
    [NormedAddCommGroup F] [NormedSpace ℝ F] (X : E →ₗ[ℝ] E)
    (Y D : E →ₗ[ℝ] F) (a p : ℝ) (ha : a ≠ 0) (hp : p ≠ 0)
    (split : a^2+p^2=1) (old : ∀ x, ‖X x‖ = ‖x‖)
    (joint : ∀ u v, ‖a • u - p • X v‖^2 + ‖p • Y u + a • D v‖^2 ≤
         ‖u‖^2 + ‖v‖^2) : D = Y.comp X := by
  ext x
  have h := joint (a • X x) ((-p) • x)
  have top : a • a • X x - p • X ((-p) • x) = X x := by
    rw [map_smul, smul_smul, smul_smul, ← sub_smul,
        show a * a - p * -p = 1 by nlinarith, one_smul]
  have bot : p • Y (a • X x) + a • D ((-p) • x) =
      (p*a) • (Y (X x) - D x) := by
    rw [map_smul, map_smul, smul_smul, smul_smul,
        show a*(-p)=-(p*a) by ring, neg_smul, smul_sub, sub_eq_add_neg]
  rw [top, bot, norm_smul a, norm_smul (-p), old, Real.norm_eq_abs, Real.norm_eq_abs,
      abs_neg, mul_pow, mul_pow, sq_abs, sq_abs, ← add_mul, split, one_mul] at h
  have zero : ‖(p*a) • (Y (X x) - D x)‖ = 0 := by nlinarith
  have kill := (smul_eq_zero.mp (norm_eq_zero.mp zero)).resolve_left (mul_ne_zero hp ha)
  exact (sub_eq_zero.mp kill).symm

/-- The hidden quadratic term is conjugated on the five payload
coordinates. The row is unchanged and the column moves with its origin. -/
theorem hidden_origin {ι κ σ : Type*} [Fintype ι] [DecidableEq ι]
    [Fintype κ] [Fintype σ]
    (X Y H J : Matrix ι ι ℝ) (A : Matrix κ ι ℝ) (B : Matrix ι σ ℝ)
    (hj : H * J = 1) (fixed_row : A * J = A) (s : ℝ) :
    A * ((s • (J * X * H)) * (s • (J * Y * H)) -
         (s • (J * Y * H)) * (s • (J * X * H))) * B =
      (s*s) • (A * (X*Y-Y*X) * (H*B)) := by
  have pair (U V : Matrix ι ι ℝ) :
      A * ((J * U * H) * (J * V * H)) * B = A * (U * V) * (H * B) := by
    simp only [Matrix.mul_assoc]
    rw [← Matrix.mul_assoc H J, hj, Matrix.one_mul, ← Matrix.mul_assoc A J, fixed_row]
  simp only [Matrix.smul_mul, Matrix.mul_smul, Matrix.mul_sub, Matrix.sub_mul,
    smul_smul, pair, smul_sub]

/-- If only the occupied columns are protected, their moving span
must be varied too. No claim is made on its unused complement. -/
theorem occupied_commutator {ι κ : Type*} [Fintype ι]
    (X Y dX dY : Matrix ι ι ℝ) (Z dZ : Matrix ι κ ℝ)
    (hx : X * Z = 0) (hy : Y * Z = 0)
    (dx : dX * Z + X * dZ = 0) (dy : dY * Z + Y * dZ = 0) :
    (X*Y - Y*X)*Z = 0 ∧
      ((dX*Y + X*dY) - (dY*X + Y*dX))*Z + (X*Y - Y*X)*dZ = 0 := by
  constructor
  · rw [Matrix.sub_mul, Matrix.mul_assoc, hy, Matrix.mul_zero,
      Matrix.mul_assoc, hx, Matrix.mul_zero, sub_zero]
  · simp only [Matrix.sub_mul, Matrix.add_mul, Matrix.mul_assoc, hx, hy,
      Matrix.mul_zero, zero_add, eq_neg_of_add_eq_zero_left dx,
      eq_neg_of_add_eq_zero_left dy, Matrix.mul_neg]
    rw [neg_sub_neg, sub_add_sub_cancel, sub_self]

/-- With no recorded starting point, a closed comparison cannot
discriminate conjugates. It may still read the two central signs. -/
theorem old_cyclic {H B : Type*} [Group H] (q : H → B)
    (cyclic : ∀ u v, q (u*v) = q (v*u)) (z w d : H)
    (change : d*w*d⁻¹ = z*w) : q (z*w) = q w := by
  rw [← change, cyclic, ← mul_assoc, inv_mul_cancel, one_mul]

/-- Every noncentral answer is immaterial to the difference, yet a
single old bit with possible continuations can distinguish all inputs. -/
theorem old_future {H B : Type*} [Group H] (q : H → B) (z : H)
    (sign : q 1 ≠ q z)
    (pair : ∀ u, u ≠ 1 → u ≠ z → q (z*u) = q u) (x y : H) :
    x = y ↔ ∀ u, q (u*x) = q (u*y) := by
  constructor
  · intro eq u
    rw [eq]
  · intro h
    by_contra xy
    have first := h x⁻¹
    rw [inv_mul_cancel] at first
    have second := h (z*x⁻¹)
    rw [mul_assoc, inv_mul_cancel, mul_one, mul_assoc] at second
    have ne : x⁻¹*y ≠ 1 := by
      intro e
      apply xy
      calc
        x = x * 1 := (mul_one x).symm
        _ = x * (x⁻¹*y) := by rw [e]
        _ = y := by rw [← mul_assoc, mul_inv_cancel, one_mul]
    have nz : x⁻¹*y ≠ z := by
      intro e
      exact sign (first.trans (congrArg q e))
    exact sign (first.trans ((pair _ ne nz).symm.trans second.symm))

/-- These two readings determine the two-dimensional moving part of
the return polynomial even at coalescing eigenvalues. -/
theorem one_ready_spectrum (p t k s q m : ℝ)
    (hq : q = (p+p^2*k)^2) (pos : 0 < q) (hm : m = q * p^4*s^2) :
    Matrix.det (!![t-(p+p^2*k)^2, -(p+p^2*k)*p^2*s;
                   -(p+p^2*k)*p^2*s, t-(p^2+p^4*s^2)] : Matrix (Fin 2) (Fin 2) ℝ)
      = (t-q)*(t-p^2) - (m/q)*t := by
  have split : m/q = p^4*s^2 := by
    apply (div_eq_iff pos.ne').2
    rw [hm]
    ring
  rw [split, hq, Matrix.det_fin_two]
  change (t-(p+p^2*k)^2)*(t-(p^2+p^4*s^2)) -
    (-(p+p^2*k)*p^2*s)*(-(p+p^2*k)*p^2*s) = _
  ring

/-- The last short return is separated from the first thirteen
old commands. Interference, not its isolated mass, reads the sign. -/
theorem last_serial_order (p a : ℝ) (aa : a^2=p) (split : p+p^2=1) :
    p*(a*(-a*p^4)+p*p^3)^2 = p^13 ∧
    p*(a*( a*p^4)+p*p^3)^2 = p^7 := by
  have low : a*(-a*p^4)+p*p^3=p^6 := by
    linear_combination -p^4 * aa - p^4 * split
  have high : a*(a*p^4)+p*p^3=p^3 := by
    linear_combination p^4 * aa + p^3 * split
  rw [low,high]
  constructor <;> ring

/-- The two observations of an old transition may have different labels.
Right equivariance transports each one only along its own side. -/
theorem two_times {G : Type} [Group G]
    (F H : Bool × G → Bool × G)
    (r : Bool × G → G → Bool × G)
    (right : ∀ b g h, r (b,g) h = (b,g*h))
    (ef : ∀ x h, F (r x h) = r (F x) h)
    (eh : ∀ x h, H (r x h) = r (H x) h)
    (tag : Bool → G)
    (known : ∀ b, F (b,tag b) = H (b,tag b)) : F = H := by
  funext x
  rcases x with ⟨b,g⟩
  have old : r (b,tag b) ((tag b)⁻¹*g) = (b,g) := by
    rw [right, ← mul_assoc, mul_inv_cancel, one_mul]
  rw [← old, ef, eh, known]

/-- A non-null difference, preserving the old scalar, fixes the point
of evaluation of an alternating change along the joining line. -/
theorem fixed_midpoint (b t s : ℝ)
    (between : b + t * s = 0) (same : 2 * b + s = 0)
    (nonzero : s ≠ 0) : t = 1/2 := by
  have hz : (t - 1/2)*s = 0 := by linear_combination between - same/2
  exact sub_eq_zero.mp ((mul_eq_zero.mp hz).resolve_right nonzero)

/-- A signed insertion into an observed paired-frequency array.
The two older one-point laws do not change. -/
theorem pair_direction {ι : Type} [Fintype ι]
    (a b : ι → ℝ) (p : ι → ι → ℝ)
    (za : ∑ i, a i = 0) (zb : ∑ j, b j = 0) (t : ℝ) :
    (∀ i, (∑ j, (p i j+t*a i*b j)) = ∑ j, p i j) ∧
    (∀ j, (∑ i, (p i j+t*a i*b j)) = ∑ i, p i j) := by
  constructor
  · intro i
    rw [Finset.sum_add_distrib, ← Finset.mul_sum, zb, mul_zero, add_zero]
  · intro j
    rw [Finset.sum_add_distrib, ← Finset.sum_mul, ← Finset.mul_sum, za,
        mul_zero, zero_mul, add_zero]

/-- The same interpreter is used on the whole work space. The
history changes the real forward prefix, which must be undone. -/
theorem actual_strokes {ι κ : Type} [Fintype ι]
    (A T : Matrix ι ι ℝ) (J H : Matrix ι κ ℝ)
    (actual : A * J = H) :
    Jᴴ * (Aᴴ * T * A) * J = Hᴴ * T * H := by
  rw [← actual, Matrix.conjTranspose_mul]
  simp only [Matrix.mul_assoc]

/-- Composition of two sections gives a right inverse.
Extra history coordinates are not assumed independent of the fields. -/
theorem full_history_lift {X Y Z : Type}
    (F : X → Y) (S : Y → X) (A : Y → Z) (R : Z → Y)
    (key : Function.RightInverse S F)
    (lift : Function.RightInverse R A) :
    Function.RightInverse (S ∘ R) (A ∘ F) := by
  intro z
  exact (congrArg A (key (R z))).trans (lift z)

/-- On an addressed old sign wire the two chronological eight-letter
orders differ exactly by the bit already present on the control. -/
def signOrder (b : Bool) (neg : Bool) (u : Bool × Bool × Bool) :
    Bool × Bool × Bool :=
  let X := fun w : Bool × Bool × Bool => (w.1 ^^ b, w.2.1, w.2.2)
  let W := fun w : Bool × Bool × Bool => (w.1, w.2.1 ^^ b, w.2.2)
  let Y := fun w : Bool × Bool × Bool => (w.1, w.2.1, w.2.2 ^^ w.1)
  if neg then Y (Y (Y (W (W (X (Y (X u)))))))
  else Y (Y (Y (X (X (W (Y (W u)))))))

theorem sign_eight (b x y t : Bool) :
    signOrder b false (x,y,t) = (x,y,t) ∧
    signOrder b true (x,y,t) = (x,y,t ^^ b) := by
  cases b <;> cases x <;> cases y <;> cases t <;> decide

theorem two_address_orders (r s g h x y t : Bool) :
    signOrder (r ^^ s) h (signOrder (!(r ^^ s)) g (x,y,t)) =
      (x,y,t ^^ (if r = s then g else h)) := by
  cases r <;> cases s <;> cases g <;> cases h <;>
    cases x <;> cases y <;> cases t <;> decide

/-- The two extra spare visits at each end preserve a relative ordered
count. The numbers a,b are the two original reference masses. -/
theorem bridge_ratio (n a b : ℝ) : (n/4)/((a/2)*(b/2)) = n/(a*b) := by
  rw [div_mul_div_comm, div_div_div_comm]
  norm_num

/-- Project all table tests onto reorderings of the signs while retaining
the measured differential. A is averaging over pairs of central signs. -/
theorem sign_projection {E F : Type*}
    [AddCommGroup E] [Module ℝ E] [AddCommGroup F] [Module ℝ F]
    (A : E →ₗ[ℝ] E) (D : E →ₗ[ℝ] F) (S : F →ₗ[ℝ] E)
    (avg : ∀ x, A (A x) = A x)
    (same : ∀ y, D (S y) = y) (fixed : ∀ y, A (S y) = 0)
    (x : E) :
    let Q := fun z => z - A z + S (D (A z))
    A (Q x) = 0 ∧ D (Q x) = D x ∧ Q (Q x) = Q x := by
  intro Q
  have hz : A (Q x) = 0 := by
    simp only [Q, map_add, map_sub, avg, fixed, sub_self, add_zero]
  refine ⟨hz, ?_, ?_⟩
  · simp only [Q, map_add, map_sub, same, sub_add_cancel]
  · change Q x - A (Q x) + S (D (A (Q x))) = Q x
    rw [hz, map_zero, map_zero, sub_zero, add_zero]

/-- Fixed, unobserved heat is still paid in the full denominator.
Exponentiating the two differences uses the very same centre. -/
theorem hidden_partition (a b k Z : ℝ)
    (ha : 0 < a + k) (hb : 0 < b + k) (hZ : 0 < Z) :
    Real.exp (Real.log (a+k) - Real.log Z) -
    Real.exp (Real.log (b+k) - Real.log Z) = (a-b)/Z := by
  rw [Real.exp_sub, Real.exp_sub, Real.exp_log ha, Real.exp_log hb, Real.exp_log hZ,
      ← sub_div, add_sub_add_right_eq_sub]

/-- Transfer from the measured variations to the *whole* covector.
The cost of a remaining vertical equation is explicit. The lift need
not vary the data in any of the unreachable components. -/
theorem complete_covector {E F Y : Type*}
    [NormedAddCommGroup E] [NormedSpace ℝ E]
    [NormedAddCommGroup F] [NormedSpace ℝ F]
    [NormedAddCommGroup Y] [NormedSpace ℝ Y]
    (T : E →L[ℝ] F) (S : F →L[ℝ] E) (D : E →L[ℝ] Y)
    (cost : E →L[ℝ] ℝ) (field : Y →L[ℝ] ℝ)
    (agrees : ∀ v, D (S (T v)) = D v)
    {ε δ : ℝ} (he : 0 ≤ ε) (hd : 0 ≤ δ)
    (known : ∀ b, ‖cost (S b) - field (D (S b))‖ ≤ ε * ‖b‖)
    (internal : ∀ w, D w = 0 → ‖cost w‖ ≤ δ * ‖w‖) (v : E) :
    ‖cost v - field (D v)‖ ≤ (ε * ‖T‖ + δ * (1 + ‖S‖ * ‖T‖)) * ‖v‖ := by
  have hz : D (v - S (T v)) = 0 := by rw [map_sub, agrees, sub_self]
  have hb : ‖v - S (T v)‖ ≤ ‖v‖ + ‖S‖ * (‖T‖ * ‖v‖) := by
    exact (norm_sub_le _ _).trans
      (add_le_add_right ((S.le_opNorm _).trans
        (mul_le_mul_of_nonneg_left (T.le_opNorm _) (norm_nonneg S))) _)
  have split : cost v - field (D v) =
      cost (v - S (T v)) + (cost (S (T v)) - field (D (S (T v)))) := by
    rw [map_sub, agrees]
    ring
  rw [split]
  calc
    _ ≤ ‖cost (v - S (T v))‖ + ‖cost (S (T v)) - field (D (S (T v)))‖ :=
      norm_add_le _ _
    _ ≤ δ * (‖v‖ + ‖S‖ * (‖T‖ * ‖v‖)) + ε * (‖T‖ * ‖v‖) :=
      add_le_add ((internal _ hz).trans (mul_le_mul_of_nonneg_left hb hd))
        ((known _).trans (mul_le_mul_of_nonneg_left (T.le_opNorm _) he))
    _ = _ := by ring

/-- If a separately lifted physical test keeps the entire hidden
motion fixed, agreement of the total responses detects the live one.
The hidden responses need not agree at any nonzero argument. -/
theorem detect_response {E X Y : Type*} [Zero Y]
    (T : E → X) (H : E → Y) (R : X → E)
    (project : ∀ x, T (R x) = x) (spare : ∀ x, H (R x) = 0)
    (f g : X → ℝ) (u v : Y → ℝ)
    (hu : u 0 = 0) (hv : v 0 = 0)
    (common : ∀ b, f (T b) + u (H b) = g (T b) + v (H b)) : f = g := by
  funext x
  simpa only [project, spare, hu, hv, add_zero] using common (R x)

/-- A single unsuppressed old probe separates two multiplicities.
Both oriented equations are taken at the same field value. -/
theorem hidden_weight (a b m : ℝ) :
    |1 - m| * |b| ≤ |a + b| + |a + m*b| := by
  rw [← abs_mul]
  have h : (1-m)*b = (a+b)-(a+m*b) := by ring
  rw [h]
  exact abs_sub _ _

/-- A saturated trace leaves no orthogonal action on a spectator.
This proof keeps the complete hidden space, even in dimension zero. -/
theorem trace_at_identity {ι : Type*} [Fintype ι] [DecidableEq ι]
    (U : Matrix ι ι ℝ) (unit : Uᵀ * U = 1)
    (same : trace U = trace (1 : Matrix ι ι ℝ)) : U = 1 := by
  have ht : trace ((U-1)ᵀ * (U-1)) = 0 := by
    rw [transpose_sub, transpose_one, sub_mul, mul_sub, unit, mul_one, one_mul,
      trace_sub, trace_sub, trace_sub, trace_transpose, same]
    ring
  have hz : (U-1)ᴴ * (U-1) = 0 := by
    have hp := posSemidef_conjTranspose_mul_self (U-1)
    apply (hp.trace_eq_zero_iff).mp
    simpa only [conjTranspose_eq_transpose_of_trivial] using ht
  exact sub_eq_zero.mp (conjTranspose_mul_self_eq_zero.mp hz)


/-- X,Y are executed in chronological order. With carry=false we
implement X by a single controlled bit addition. With carry=true
we include the sign carry of left multiplication by i. -/
def oldEight (carry onArm minus : Bool) (u : Bool × Bool × Bool) (e : Bool) :
    (Bool × Bool × Bool) × Bool :=
  let X := fun a : Bool × Bool × Bool =>
    (a.1 ^^ onArm, a.2.1, a.2.2 ^^ (carry && onArm && a.1))
  let Y := fun a : Bool × Bool × Bool =>
    (a.1, !a.2.1, (a.2.2 ^^ a.1) ^^ a.2.1)
  let two := if minus then Y (X u) else X (X u)
  let last := if minus then Y (Y (Y (X (X (X two)))))
              else Y (Y (Y (Y (X (X two)))))
  (last, (e ^^ u.2.1) ^^ two.2.1)

theorem read_actual_eight (c b m i j t e : Bool) :
    oldEight c b m (i,j,t) e = ((i,j,t ^^ (m && b)),e ^^ m) := by
  cases c <;> cases b <;> cases m <;> cases i <;>
    cases j <;> cases t <;> cases e <;> decide

abbrev TwoOrders := Bool × Bool

def together (u v : TwoOrders) : TwoOrders := (u.1 ^^ v.1,u.2 ^^ v.2)

theorem undo_together (u v : TwoOrders) : together u (together u v) = v := by
  obtain ⟨a,b⟩ := u
  obtain ⟨c,d⟩ := v
  cases a <;> cases b <;> cases c <;> cases d <;> decide

theorem together_solve (u v w : TwoOrders) :
    together u v = w ↔ u = together w v := by
  obtain ⟨a,b⟩ := u
  obtain ⟨c,d⟩ := v
  obtain ⟨e,f⟩ := w
  cases a <;> cases b <;> cases c <;> cases d <;> cases e <;> cases f <;> decide

/-- Two different symbols outside an injective three-symbol code
would place five distinct elements in a four-element set. -/
theorem two_sets_meet (a : Fin 3 → TwoOrders) (b : Bool → TwoOrders)
    (ha : Function.Injective a) (hb : Function.Injective b) :
    ∃ i j, a i = b j := by
  by_contra bad
  have disjoint : ∀ i j, a i ≠ b j := fun i j h => bad ⟨i,j,h⟩
  have hh : Function.Injective (Sum.elim a b) := by
    intro x y h
    cases x with
    | inl i =>
      cases y with
      | inl j => exact congrArg Sum.inl (ha h)
      | inr j => exact False.elim (disjoint i j h)
    | inr i =>
      cases y with
      | inl j => exact False.elim (disjoint j i h.symm)
      | inr j => exact congrArg Sum.inr (hb h)
  have small := Fintype.card_le_of_injective _ hh
  simp [TwoOrders] at small

/-- The second encoder may depend on the first answer. Only its
decoder must work without seeing that earlier answer. The first
encoder acts before the second query is selected. -/
theorem three_signed_answers (a : Fin 3 → TwoOrders)
    (b : Fin 3 → Fin 3 → TwoOrders) (read₁ read₂ : TwoOrders → Fin 3)
    (first : ∀ i, read₁ (a i) = i)
    (second : ∀ i j, read₂ (b i j) = j) (goal : TwoOrders) :
    ∃ i j, together (a i) (b i j) = goal := by
  have hin : Function.Injective a := Function.LeftInverse.injective first
  have bin : Function.Injective (b 0) := Function.LeftInverse.injective (second 0)
  by_contra miss
  have avoid : ∀ i j, a i ≠ together goal (b i j) :=
    fun i j e => miss ⟨i,j,(together_solve _ _ _).mpr e⟩
  let t := together goal (a 0)
  have skip : ∀ j, b 0 j ≠ t := by
    intro j hj
    apply avoid 0 j
    rw [hj]
    exact (undo_together _ _).symm
  have stable : ∀ i j, j ≠ read₂ t → b i j = b 0 j := by
    intro i j fresh
    have diff : t ≠ b i j := by
      intro eq
      exact fresh ((second i j).symm.trans (congrArg read₂ eq.symm))
    let two := fun k : Bool => if k then b i j else t
    have inj : Function.Injective two := by
      intro x y eq
      cases x <;> cases y
      · rfl
      · exact False.elim (diff eq)
      · exact False.elim (diff eq.symm)
      · rfl
    obtain ⟨k,hk,eq⟩ := two_sets_meet _ two bin inj
    cases hk
    · exact False.elim (skip k eq)
    · change b 0 k = b i j at eq
      have iden : k = j := (second 0 k).symm.trans
        ((congrArg read₂ eq).trans (second i j))
      exact eq.symm.trans (congrArg (b 0) iden)
  have fig : ∀ x : Fin 3, ∃ u v : Fin 3, u ≠ x ∧ v ≠ x ∧ u ≠ v := by decide
  obtain ⟨u,v,hu,hv,df⟩ := fig (read₂ t)
  let tags := fun k : Bool => if k then v else u
  have inj : Function.Injective tags := by
    intro x y eq
    cases x <;> cases y
    · rfl
    · exact False.elim (df eq)
    · exact False.elim (df eq.symm)
    · rfl
  let two := fun k : Bool => together goal (b 0 (tags k))
  have ti : Function.Injective two := by
    intro i j eq
    apply inj
    apply bin
    exact (undo_together _ _).symm.trans
      ((congrArg (together goal) eq).trans (undo_together _ _))
  obtain ⟨i,j,hit⟩ := two_sets_meet _ two hin ti
  have other : tags j ≠ read₂ t := by cases j <;> [exact hu; exact hv]
  exact avoid i (tags j) (hit.trans (congrArg (together goal) (stable i _ other).symm))

/-- If the raw queries remain readable by a separate route, both
controllers can report them for every finite continuation. Only one
controller can change the two physical signs separately. -/
def relayOrders (linked : Bool) (cmd : TwoOrders) : TwoOrders :=
  if linked then (cmd.1,cmd.1) else cmd

def accumulated (linked : Bool) (w : List TwoOrders) (x : TwoOrders) : TwoOrders :=
  w.foldl (fun y c => together y (relayOrders linked c)) x

theorem same_live_sign (w : List TwoOrders) (x y : TwoOrders) (e : x.1 = y.1) :
    (accumulated true w x).1 = (accumulated false w y).1 := by
  induction w generalizing x y with
  | nil => exact e
  | cons u w ih =>
    apply ih (together x (relayOrders true u)) (together y (relayOrders false u))
    exact congrArg (fun v => v ^^ u.1) e

theorem linked_for_all_words (w : List TwoOrders) (x : TwoOrders) (e : x.1 = x.2) :
    (accumulated true w x).1 = (accumulated true w x).2 := by
  induction w generalizing x with
  | nil => exact e
  | cons u w ih =>
    apply ih (together x (relayOrders true u))
    exact congrArg (fun v => v ^^ u.1) e

theorem different_order_access :
    accumulated false [(true,false)] (false,false) = (true,false) ∧
      ∀ w, accumulated true w (false,false) ≠ (true,false) := by
  refine ⟨rfl,fun w bad => ?_⟩
  have eq := linked_for_all_words w (false,false) rfl
  rw [bad] at eq
  contradiction

/-- The ambient names of reference and both readings are changed by
the same bit. The two recorded differences and the entire controller
output are invariant, including the action actually performed. -/
def readRelative (linked k r a b : Bool) : TwoOrders × TwoOrders :=
  let answers := ((r ^^ k) ^^ (a ^^ k),(r ^^ k) ^^ (b ^^ k))
  (answers,relayOrders linked answers)

theorem internal_orders (linked k l : Bool) :
    readRelative linked k = readRelative linked l := by
  funext r a b
  cases k <;> cases l <;> cases r <;> cases a <;> cases b <;> rfl

/-- Even with a common decoder, prior access to the next question
would permit a two-use protocol to conceal one effective order. -/
def earlyOrder (a b : Fin 3) : TwoOrders :=
  if a = 1 then (true,false) else if a = 2 then (false,true)
  else if b = 2 then (true,true) else (false,false)

def differenceOfOrders (u : TwoOrders) : Fin 3 :=
  if u.1 = u.2 then 0 else if u.1 then 1 else 2

theorem future_leak : ∀ i j : Fin 3,
    differenceOfOrders (earlyOrder i j) = i ∧
    differenceOfOrders (earlyOrder j i) = j ∧
    together (earlyOrder i j) (earlyOrder j i) ≠ (false,true) := by
  decide

/-- A prefix is stored newest bit first. We keep the full history
required by the old queries, with no additional control register. -/
def orderLog (a : List Bool → Bool → Bool) : List Bool → List Bool
  | [] => []
  | b :: w => a w b :: orderLog a w

/-- The full command log recovers all records exactly when every
nontrivial binary birth also separates the two actual commands. -/
theorem log_criterion (a : List Bool → Bool → Bool) :
    Function.Injective (orderLog a) ↔ ∀ w, a w false ≠ a w true := by
  constructor
  · intro inj w same
    have he : orderLog a (false :: w) = orderLog a (true :: w) := by
      simp only [orderLog, same]
    have bad := inj he
    cases bad
  · intro sep u
    induction u with
    | nil =>
      intro v e
      cases v <;> simp [orderLog] at *
    | cons x u ih =>
      intro v e
      cases v with
      | nil => simp [orderLog] at e
      | cons y v =>
        simp only [orderLog, List.cons.injEq] at e
        have uv := ih e.2
        subst v
        have xy : x = y := by
          cases x <;> cases y
          · rfl
          · exact False.elim (sep u e.1)
          · exact False.elim (sep u e.1.symm)
          · rfl
        rw [xy]

/-- Any genuine split through a deterministic update of the same
prior state separates commands. There is no independent input slot. -/
theorem log_from_update {S : Type*} (r : List Bool → S)
    (a : List Bool → Bool → Bool) (step : S → Bool → S)
    (birth : ∀ w, r (false :: w) ≠ r (true :: w))
    (via : ∀ w b, r (b :: w) = step (r w) (a w b)) :
    Function.Injective (orderLog a) := by
  apply (log_criterion a).2
  intro w eq
  apply birth w
  rw [via,via,eq]

/-- At equal finite capacity a recoverable history exhausts the
states of the cut. Any other label on the cut factors through it. -/
theorem exhausted_record {W S Z : Type*} [Fintype W] [Fintype S]
    (r : W → S) (read : S → W) (ok : Function.LeftInverse read r)
    (cap : Fintype.card S ≤ Fintype.card W) (tag : S → Z) :
    Function.Surjective r ∧ ∀ s, tag s = tag (r (read s)) := by
  have same := le_antisymm (Fintype.card_le_of_injective r ok.injective) cap
  have onto := (Fintype.bijective_iff_injective_and_card r).mpr ⟨ok.injective,same⟩
  refine ⟨onto.2, fun s => ?_⟩
  obtain ⟨w,rfl⟩ := onto.2 s
  rw [ok w]

/-- The paid space has exactly the basis of the registered histories.
Positive weights detect any discrepancy of complex or real columns. -/
theorem no_paid_spare {ι : Type*} [Fintype ι] {E : Type*} [NormedAddCommGroup E]
    (μ : ι → ℝ) (live : ∀ i, 0 < μ i) (f g : ι → E)
    (test : ∑ i, μ i * ‖f i - g i‖^2 = 0) : f = g := by
  have nn : ∀ i ∈ Finset.univ, 0 ≤ μ i * ‖f i - g i‖^2 :=
    fun i _ => mul_nonneg (live i).le (sq_nonneg _)
  funext i
  have hi := (Finset.sum_eq_zero_iff_of_nonneg nn).mp test i (Finset.mem_univ i)
  have v := (mul_eq_zero.mp hi).resolve_left (live i).ne'
  exact sub_eq_zero.mp (norm_eq_zero.mp (sq_eq_zero_iff.mp v))

/-- Two old letters f,h and three old bits of a signed name. No
extra pointer. The endpoint is independent of the second order. -/
def inPlaceOrders (linked : Bool) (f h i j t : Bool) : Bool × Bool × Bool :=
  let q := (oldEight true true f (i,j,t) false).1
  (oldEight true false ((relayOrders linked (f,h)).2) q false).1

theorem first_five (linked f h i j t : Bool) :
    inPlaceOrders linked f h i j t = (i,j,t ^^ f) ∧
    inPlaceOrders linked f h i j (t ^^ f) = (i,j,t) := by
  simp only [inPlaceOrders, read_actual_eight]
  cases t <;> cases f <;> cases linked <;> cases h <;> constructor <;> rfl


/-- Difference of two realizations of the SAME old operation at every
refinement. The output may have arbitrary additional coordinates.
No operator on the complementary column is supplied as input. -/
theorem tower_no_hidden (I O : ℕ → Type) [∀ n, Fintype (I n)]
    [∀ n, DecidableEq (I n)] [∀ n, Fintype (O n)]
    (H : ∀ n, Matrix (O n) (I n) ℝ)
    (J T : ∀ n, Matrix (I (n+1)) (I n) ℝ)
    (L : ∀ n, Matrix (O (n+1)) (O n) ℝ)
    (D : ∀ n, Matrix (I (n+1)) (I (n+1)) ℝ)
    (R : ∀ n, Matrix (O (n+1)) (O (n+1)) ℝ)
    (root : H 0 = 0)
    (full : ∀ n, J n * (J n)ᴴ + T n * (T n)ᴴ = 1)
    (born : ∀ n, D n * J n = T n)
    (natural : ∀ n, H (n+1) * J n = L n * H n)
    (registered : ∀ n, H (n+1) * D n = R n * H (n+1)) :
    ∀ n, H n = 0 := by
  intro n
  induction n with
  | zero => exact root
  | succ n ih =>
    exact retained_column (H (n+1)) (J n) (T n) (D n) (R n)
      (full n) (born n) (by rw [natural, ih, Matrix.mul_zero]) (registered n)

/-- The return with two visits to the fourth slot uses the same signed
operation twice.  The first three outputs and the last projection are
included. -/
theorem double_short (a p l d e η : ℝ) (ha : a^2 = p)
    (cross : d*e = -(a*p)) (hs : η^2 = 1) :
    (a*p*l) * d * η * e * η * l = -(p^3*l^2) := by
  calc
    _ = a*p*l^2*(d*e)*η^2 := by ring
    _ = -(a^2*p^2*l^2) := by rw [cross, hs]; ring
    _ = _ := by rw [ha]; ring

/-- For either lift of the long operation the cross term has a definite
sign. The first old arm has strictly more than half the weight. -/
theorem turn_polarity (a b p t : ℝ) (ha : 0 < a) (hb : b < 0)
    (hp : 0 < p) (split : p+p^2 = 1) (ht : -1 ≤ t) :
    a^2+b^2+2*a*b*(p+p^2*t) < a^2+b^2 ∧
    a^2+b^2 < a^2+b^2+2*a*(-b)*(p+p^2*t) := by
  have lt : p < 1 := by nlinarith [sq_pos_of_pos hp]
  have pos : 0 < p+p^2*t := by
    nlinarith [mul_nonneg (sq_nonneg p) (sub_nonneg.mpr ht)]
  have h := mul_pos (mul_pos (show 0 < 2*a by positivity) (neg_pos.mpr hb)) pos
  constructor <;> linarith

/-- The two masses at the same tick determine both real moments. -/
theorem two_masses (a b p x y X Y : ℝ)
    (ha : a ≠ 0) (hb : b ≠ 0) (hp : p ≠ 0) (h : a+b ≠ 0)
    (total : a^2+b^2+2*a*b*(p+p^2*x) = a^2+b^2+2*a*b*(p+p^2*X))
    (zero : (p*(a+b))^2 + p^4*(a^2+b^2+2*a*b*x) + 2*p^3*(a+b)*(a*y+b*x) =
            (p*(a+b))^2 + p^4*(a^2+b^2+2*a*b*X) + 2*p^3*(a+b)*(a*Y+b*X)) :
    x = X ∧ y = Y := by
  have h1 : 2*a*b*p^2*(x-X) = 0 := by linear_combination total
  have h2 := (mul_eq_zero.mp h1).resolve_left (by simp [ha,hb,hp])
  have hx := sub_eq_zero.mp h2
  subst X
  have h3 : 2*p^3*(a+b)*a*(y-Y) = 0 := by linear_combination zero
  exact ⟨rfl, sub_eq_zero.mp ((mul_eq_zero.mp h3).resolve_left (by simp [ha,hp,h]))⟩

/-- The undetected reflected component is determined without an extra
measurement on the work register. -/
theorem return_variance (q m d e : ℝ) (h1 : d = 2*q-1)
    (h2 : e = 2*((2*q-1)^2+4*m)-1) :
    m = (e+1-2*d^2)/8 := by rw [h1,h2]; ring

/-- A purported insertion preserving the whole live mass has zero duration. -/
theorem no_silent_ticks (p A : ℝ) (hp : 0 < p) (hlt : p < 1) (live : 0 < A)
    (n : ℕ) (same : p^n * A = A) : n = 0 := by
  by_contra hn
  have lt := pow_lt_one₀ hp.le hlt hn
  exact (ne_of_lt (mul_lt_of_lt_one_left live lt)) same

/-- Two distinguishable earlier outcomes with the same final status.
The free-cut residual has squared length two on the entire old inlet. -/
theorem retained_bit_gap {ι κ : Type*} [Fintype ι] [DecidableEq ι]
    [Fintype κ] [DecidableEq κ] (U V : Matrix ι ι ℝ) (J : Matrix ι κ ℝ)
    (u : U * Uᴴ = 1) (v : Vᴴ * V = 1) (j : Jᴴ * J = 1)
    (kept : (U * J)ᴴ * (V * J) = 0) :
    ((1-Uᴴ*V)*J)ᴴ * ((1-Uᴴ*V)*J) = 1 + 1 := by
  have cross : Jᴴ * (Uᴴ * V * J) = 0 := by
    rw [conjTranspose_mul, Matrix.mul_assoc] at kept
    rw [Matrix.mul_assoc Uᴴ, kept]
  have back := congrArg Matrix.conjTranspose cross
  rw [conjTranspose_mul, conjTranspose_conjTranspose, conjTranspose_zero] at back
  have diag : (Uᴴ*V*J)ᴴ * (Uᴴ*V*J) = 1 := by
    rw [conjTranspose_mul, conjTranspose_mul, conjTranspose_conjTranspose,
        Matrix.mul_assoc, Matrix.mul_assoc, Matrix.mul_assoc Uᴴ,
        ← Matrix.mul_assoc U, u, Matrix.one_mul, ← Matrix.mul_assoc Vᴴ,
        v, Matrix.one_mul, j]
  rw [Matrix.sub_mul, Matrix.one_mul, conjTranspose_sub, Matrix.sub_mul,
      Matrix.mul_sub, Matrix.mul_sub, j, cross, back, diag, sub_zero, zero_sub, sub_neg_eq_add]

/-- Once the first result is kept, the probability of the pair 00
determines the transverse work term. -/
theorem recorded_twice (p x m n : ℝ) (hp : p ≠ 0)
    (q : (p^2+p^4+2*p^3*x)^2 + 16*p^6*m =
         (p^2+p^4+2*p^3*x)^2 + 16*p^6*n) : m = n := by
  exact mul_left_cancel₀ (by simp [hp] : 16*p^6 ≠ 0) (add_left_cancel q)

section
variable {δ : Type*} [Fintype δ] [DecidableEq δ]

omit [Fintype δ] [DecidableEq δ] in
/-- The fixed golden compression and its moving projection have the
same first variation of the leakage operator. -/
theorem constrained_feedback (P dP B dB : Matrix δ δ ℝ) (p : ℝ)
    (unit : p+p^2 = 1) (bound : B = p • P) (tangent : dB = p • dP) :
    P - B = p^2 • P ∧ dP - dB = p^2 • dP := by
  have w : p^2 = 1-p := by linarith
  rw [bound, tangent, w, sub_smul, sub_smul, one_smul, one_smul]
  exact ⟨rfl,rfl⟩

/-- A flip which interchanges occupied and empty cells preserves each
full moment and halves its contribution on either cell. -/
theorem tape_half (C R S Q : Matrix δ δ ℝ) (n : ℕ) (back : S*R = 1)
    (comm : Commute C R) (swap : R*Q*S = 1-Q) :
    2 * trace (C^n * Q) = trace (C^n) := by
  have h : trace (C^n * (1-Q)) = trace (C^n * Q) := by
    rw [← swap, ← Matrix.mul_assoc, ← Matrix.mul_assoc, (comm.pow_left n).eq,
      Matrix.mul_assoc R, trace_mul_comm _ S, ← Matrix.mul_assoc S, back, Matrix.one_mul]
  rw [Matrix.mul_sub, Matrix.mul_one, trace_sub] at h
  linarith

/-- An odd number of signed visits gives zero after the full trace. -/
theorem odd_visit (A R S : Matrix δ δ ℝ) (back : S*R = 1)
    (anti : R*A*S = -A) : trace A = 0 := by
  have h := congrArg Matrix.trace anti
  rw [trace_mul_comm _ S, ← Matrix.mul_assoc, back, Matrix.one_mul, trace_neg] at h
  linarith

/-- In the writer frame a full passive input and undisturbed names
force the action on every column. -/
theorem passive_names {α : Type*} [Fintype α]
    {β : Type*} [Fintype β] (D : Matrix δ δ ℝ) (J : Matrix δ α ℝ) (P : β → Matrix δ δ ℝ)
    (dead : D * J = 0) (fixed : ∀ i, D * P i = P i * D)
    (span : ∀ i, ∃ B : Matrix α δ ℝ, P i * J * B = P i)
    (all : ∑ i, P i = 1) : D = 0 := by
  have h (i : β) : D * P i = 0 := by
    obtain ⟨B, e⟩ := span i
    calc
      _ = D * (P i * J * B) := by rw [e]
      _ = 0 := by rw [← Matrix.mul_assoc, ← Matrix.mul_assoc, fixed,
        Matrix.mul_assoc (P i), dead, Matrix.mul_zero, Matrix.zero_mul]
  calc
    D = D * (∑ i, P i) := by rw [all, Matrix.mul_one]
    _ = 0 := by simp [Matrix.mul_sum, h]
end

/-- A diagonal trace supported on a paired subset cancels even when the
sign is changed on just one half of that subset. -/
theorem sparse_paired_trace {ι : Type*} [Fintype ι] (flip : ι ≃ ι)
    (d sign : ι → ℝ) (same : ∀ i, d (flip i) = d i)
    (opp : ∀ i, d i ≠ 0 → sign (flip i) = -sign i) :
    ∑ i, d i * sign i = 0 := by
  let f := fun i => d i * sign i
  have h : ∑ i, f (flip i) = -∑ i, f i := by
    rw [← Finset.sum_neg_distrib]
    apply Finset.sum_congr rfl
    intro i _
    dsimp [f]
    rw [same]
    by_cases hi : d i = 0
    · simp [hi]
    · rw [opp i hi, mul_neg]
  rw [Equiv.sum_comp] at h
  change ∑ i, f i = 0
  linarith

/-- Loss of the compressed norm on the controlled subspace.
It rules out *every* orthogonal coarse operator. -/
theorem compressed_sign_loss (q : ℝ) (pos : 0 < q) (small : q < 1) :
    1 - (1 - 2*q)^2 = 4*q*(1-q) ∧ 0 < 1 - (1 - 2*q)^2 := by
  have e : 1 - (1 - 2*q)^2 = 4*q*(1-q) := by ring
  exact ⟨e, by rw [e]; exact mul_pos (by positivity) (sub_pos.mpr small)⟩

/-- A register whose reading is intertwined at every cut cannot
create orthogonal records from two nonorthogonal old branches. -/
theorem registered_pair_obstruction {E F : Type*} [NormedAddCommGroup E]
    [InnerProductSpace ℝ E] [NormedAddCommGroup F] [InnerProductSpace ℝ F]
    (J : E → F) (iso : ∀ u v, inner ℝ (J u) (J v) = inner ℝ u v)
    (x y : E) (h : inner ℝ x y ≠ 0) (u v : F)
    (record : inner ℝ u v = 0) : ¬ (u = J x ∧ v = J y) := by
  rintro ⟨rfl,rfl⟩
  exact h ((iso x y).symm.trans record)

/-- Two consecutive copies of the same port turn. Matching the
opposite port twice changes the relative sign without a signed gate. -/
theorem port_pair_sign {ι : Type*} [Fintype ι] [DecidableEq ι]
    (Y : Matrix ι ι ℝ) (sq : Y * Y = -1) (c b : Bool) :
    let f := fun t : Bool => if t then Y else (1 : Matrix ι ι ℝ)
    f (c ^^ b) * f (c ^^ b) =
      if b then -(f c * f c) else f c * f c := by
  cases b <;> cases c <;> simp [sq]

/-- Closing the same tape with a spin-blind rotation or with its
single-port version. The inactive block has zero spin trace. -/
theorem port_half_trace {ι : Type*} [Fintype ι] (flip : ι ≃ ι)
    (d : ι → ℝ) (b : ι → Bool) (same : ∀ i, d (flip i) = d i)
    (opp : ∀ i, b (flip i) = !(b i)) :
    2 * (∑ i, if b i then (0 : ℝ) else d i) = ∑ i, d i := by
  let f := fun i => if b i then (0 : ℝ) else d i
  have h : ∑ i, (f (flip i) + f i) = ∑ i, d i := by
    apply Finset.sum_congr rfl
    intro i _
    dsimp [f]
    rw [same, opp]
    cases b i <;> simp
  rw [Finset.sum_add_distrib, Equiv.sum_comp, ← two_mul] at h
  exact h

/-- On the two scalar lines the transposition acts by its two
characters. Commuting with it cannot identify the diagonal blocks. -/
theorem exchange_commutant (a b c d : ℝ) :
    (∀ x y : ℝ, (a*x+b*(-y), c*x+d*(-y)) = (a*x+b*y, -(c*x+d*y))) ↔
      b = 0 ∧ c = 0 := by
  constructor
  · intro h
    have h₁ := congrArg Prod.fst (h 0 1)
    have h₂ := congrArg Prod.snd (h 1 0)
    dsimp at h₁ h₂
    constructor <;> linarith
  · rintro ⟨rfl,rfl⟩ x y
    simp

/-- The 28-step closure contains a factor a from the second cell
and a*p from the last two. The 23-step closure is orthogonal. -/
theorem early_spin_trace (a p r : ℝ) (gold : a^2 = p) :
    (-p*a + a*p = 0) ∧
    (28 * (r/2) * (-32 * a * (a*p)) = -448 * p^2 * r) := by
  constructor
  · ring
  · linear_combination -448*p*r * gold

/-- A single comparison against the identity suffices, provided it
is a permissible replacement and the actual apparatus is stable. -/
theorem early_port_choice {T : Type*} (unit : T) (q cost : T → ℝ)
    (x : T) (C e : ℝ) (pos : 0 ≤ C) (gap : e < C) (table : x ≠ unit → q x ≤ 0)
    (remBound : C*(1-q x) - e ≤ cost x - cost unit)
    (stable : cost x ≤ cost unit) : x = unit := by
  by_contra h
  have hq := mul_nonpos_of_nonneg_of_nonpos pos (table h)
  linarith

/-- Diagonal response to changing a single connection on the
flat boosted test. The four signs are the metric signature. -/
theorem flat_diagonal_sum (p r s t : ℝ) :
    let u := fun sign : ℝ => -2*p^3*r*sign*s - 2*p^4*r^2*t
    u 1 + 3*u (-1) = 4*p^3*r*(s-2*p*r*t) := by
  dsimp
  ring

/-- The quadratic term cannot undo the direct return through the
identity address. -/
theorem flat_loss_lower (p r s t : ℝ) (hp : 0 < p) (hr : 0 < r)
    (hs : 0 < s) (small : 2*p*r ≤ 1/50) (mass : t ≤ 6*s) :
    0 < s - 2*p*r*t := by
  have h := mul_le_mul_of_nonneg_left mass (show 0 ≤ 2*p*r by positivity)
  have i := mul_le_mul_of_nonneg_right small (show 0 ≤ 6*s by positivity)
  linarith

/-- A probe acting in just one of the two sectors kills a common
response after summation only if the two contact weights balance. -/
theorem separate_contact_balance (a b s : ℝ) (hs : 0 < s)
    (stationary : a*s+b*s=0) : a = -b := by
  rw [← add_mul] at stationary
  exact eq_neg_of_add_eq_zero_left ((mul_eq_zero.mp stationary).resolve_right hs.ne')

/-- A correction restoring every missed assignment decreases full heat
if the per-row gain dominates the sum of all higher powers. -/
theorem filled_repair (m d gap err heat : ℝ)
    (hm : 0 < m) (hd : 0 < d) (good : err < gap)
    (bound : heat ≤ -m*d*gap + m*d*err) : heat < 0 := by
  have h := mul_lt_mul_of_pos_left good (mul_pos hm hd)
  linarith

/-- The work trace, divided by the work dimension, lies in [3/4,1].
    This bound uses the rank of the two projectors, not their angles. -/
theorem work_fraction (d r q : ℝ) (hd : 0 < d) (hr : 16*r ≤ d)
    (h0 : 0 ≤ q) (h1 : q ≤ r) :
    3/4 ≤ (d - 4*r + 4*q)/d ∧ (d - 4*r + 4*q)/d ≤ 1 := by
  constructor
  · apply (le_div_iff₀ hd).mpr
    linarith
  · apply (div_le_iff₀ hd).mpr
    linarith

/-- The sign choice reverses in exactly one joint block.
    p^3, the recorded overlap, is bounded below separately. -/
theorem joint_signs (p x : ℝ) (lo : (618:ℝ)/1000 ≤ p)
    (hi : p ≤ (619:ℝ)/1000) (hx : 3/4 ≤ x) (hh : x ≤ 1) :
    8/100 ≤ p - p^2*x ∧ 8/100 ≤ p*x - p^2 ∧
    8/100 ≤ p + p^2*x ∧ 8/100 ≤ p^2+p*x := by
  have hp : 0 ≤ p := by linarith
  have hxx := mul_le_mul_of_nonneg_left hh (sq_nonneg p)
  have hpx := mul_le_mul_of_nonneg_left hx hp
  have hpp := mul_le_mul hi hi hp (by norm_num)
  have h0 := mul_nonneg (sq_nonneg p) (show 0 ≤ x by linarith)
  have h1 := sq_nonneg p
  refine ⟨?_, ?_, ?_, ?_⟩ <;> linarith

/-- Independent signs on u=0 and u=1 turn the second contact
    from +1 to -p^3; the first remains -1. -/
theorem filled_weights (p : ℝ) (gold : p^2 + p = 1) :
    -(p^2+p) = -1 ∧ p^2+p = 1 ∧ p^2-p = -p^3 := by
  refine ⟨by linarith, gold, ?_⟩
  linear_combination p * gold

/-- The reverse entry t cannot cancel both components
    of a rotation on the two-projector plane. -/
theorem seam_variation (x y t b : ℝ) (hx : b ≤ x) (hy : b ≤ y)
    (hm : -1 ≤ t) (hp : t ≤ 1) :
    b ≤ (x+y-t*(x-y))/2 := by
  have h := mul_le_mul_of_nonneg_left hx (sub_nonneg.mpr hp)
  have j := mul_le_mul_of_nonneg_left hy (show 0 ≤ 1+t by linarith)
  linarith

/-- If conjugation of every bit flip is a translation modulo two,
    a signed permutation has a label displacement independent of the
    lower coordinates on the filled half, once the other half is fixed. -/
theorem filled_translation {V : Type*} [AddCommGroup V] (f : V → V)
    (e : V) (vac : Set V) (hz : (0 : V) ∈ vac)
    (fixed : ∀ v ∈ vac, f v = v)
    (trans : ∀ u v, f (u + v) - f v = f u - f 0) :
    ∀ v ∈ vac, f (e + v) = f e + v := by
  intro v hv
  have h := trans e v
  rw [fixed v hv, fixed 0 hz, sub_zero] at h
  exact sub_eq_iff_eq_add.mp h

/-- If the sign derivative in the direction of the filled bit
    is affine, it cannot isolate the joint value (1,1). -/
theorem sign_rectangle (a b c : Bool) :
    (a ^^ (a ^^ b) ^^ (a ^^ c) ^^ (a ^^ b ^^ c)) = false := by
  cases a <;> cases b <;> cases c <;> decide

/-- The extra central sign of Y X Y X Y X X Y after temporarily
    changing the first two X controls from u to u xor b. -/
theorem tapped_crossing (u b c : Bool) :
    (((u ^^ b) ^^ u) ^^ (((u ^^ b) && c) ^^ (u && c))) = (b && !c) := by
  cases u <;> cases b <;> cases c <;> decide

/-- At the last slot the old bit must be read before it is overwritten. -/
theorem tap_inverse (u b s : Bool) :
    ((u ^^ b) ^^ (b ^^ s) ^^ s, (b ^^ s) ^^ s) = (u,b) := by
  cases u <;> cases b <;> cases s <;> decide

/-- A fixed discrete signed matrix has zero first-order displacement
    once all its entries differ from the original by less than one. -/
theorem signed_entry_rigid (x y : ℝ)
    (hx : x = -1 ∨ x = 0 ∨ x = 1) (hy : y = -1 ∨ y = 0 ∨ y = 1)
    (near : -1 < x-y ∧ x-y < 1) : x = y := by
  rcases hx with h|h|h <;> rcases hy with k|k|k <;> linarith

/-- On the actual record s, ordering the two CX updates matters
    precisely on the branch s=1. -/
theorem update_order_iff (u b s : Bool) :
    ((u ^^ b, b ^^ s, s) = (u ^^ (b ^^ s), b ^^ s, s)) ↔ s = false := by
  cases u <;> cases b <;> cases s <;> decide

/-- The inverse image of a final flip of s flips every input,
    including the remote u. This is a support statement on basis names. -/
theorem flip_all_inputs (u b s : Bool) :
    ((!u) ^^ (!b), (!b) ^^ (!s), !s) = (u ^^ b, b ^^ s, !s) := by
  cases u <;> cases b <;> cases s <;> decide

/-- X^(1-u), X^(1-b), Y^c, X^(1-b), X^(1-u), X^u, X^u, Y^(3c).
    The square phase is b and the commutation phase is (u xor b)c. -/
theorem separate_controls (u b c : Bool) :
    ((((!u) ^^ (!b) ^^ u) ^^ (((!u) ^^ (!b)) && c))) =
      ((u && c) ^^ (b && (!c))) := by
  cases u <;> cases b <;> cases c <;> decide

/-- Direct column and isolated contact identity for the old prepared
    answer: the second order is visible with positive probability. -/
theorem distinct_order_mass (p : ℝ) (hp : 0 < p) (h : p < 1) :
    0 < 4*p^3*(1-p^6) := by
  have h6 : p^6 < 1 := pow_lt_one₀ hp.le h (by decide)
  have hd := sub_pos.mpr h6
  positivity

/-- A full embedding of a closed step and all of its branch maps
would keep all future branch outputs in the old image. -/
theorem branch_image {A B ι : Type*} (J : A → B) (u : ι → A → A)
    (v : ι → B → B) (h : ∀ i x, v i (J x) = J (u i x))
    (w : List ι) (x : A) :
    w.foldl (fun y i => v i y) (J x) =
    J (w.foldl (fun y i => u i y) x) := by
  induction w generalizing x with
  | nil => rfl
  | cons i w ih => simp only [List.foldl_cons, h, ih]

/-- There is no such whole intertwiner into a larger exact
history space when the old set of names is too small. -/
theorem growth_forbids_closed_embedding {A B ι W : Type*}
    [Fintype A] [Fintype W] (x : A) (J : A → B)
    (u : ι → A → A) (v : ι → B → B) (words : W → List ι)
    (large : Fintype.card A < Fintype.card W)
    (read : Function.Injective
      (fun w => (words w).foldl (fun y i => v i y) (J x))) :
    ¬ ∀ i y, v i (J y) = J (u i y) := by
  intro h
  have hinj : Function.Injective
      (fun w => (words w).foldl (fun y i => u i y) x) := by
    intro b c e
    apply read
    dsimp only
    rw [branch_image J u v h, branch_image J u v h]
    exact congrArg J e
  exact (not_le_of_gt large) (Fintype.card_le_of_injective _ hinj)

/-- The only fixed address of reflection cannot occur on a short
return: an odd digit range would have to have an integer midpoint. -/
theorem impossible_tree_midpoint (m d e q : ℤ)
    (size : 2*d+1 < m) (lo : 0 ≤ e) (hi : e ≤ 2*d+1)
    (eq : 2*e-(2*d+1) = m*q) : False := by
  rcases lt_trichotomy q 0 with h|h|h
  · have hn : q ≤ -1 := by omega
    have hm : 0 ≤ m := by omega
    have := mul_le_mul_of_nonneg_left hn hm
    nlinarith
  · subst q
    simp only [mul_zero] at eq
    omega
  · have hp : 1 ≤ q := by omega
    have hm : 0 ≤ m := by omega
    have := mul_le_mul_of_nonneg_left hp hm
    nlinarith

/-- The middle address can be left unpaired precisely because
its diagonal mass vanishes on the returns used for the source. -/
theorem tree_signed_trace {ι : Type*} [Fintype ι] (f : ι ≃ ι)
    (d s : ι → ℝ) (sym : ∀ i, d (f i) = d i)
    (pair : ∀ i, d i = 0 ∨ s (f i) = -s i) :
    (∑ i, s i * d i) = 0 := by
  let b := fun i => s i * d i
  have h : ∑ i, b (f i) = ∑ i, -b i := by
    apply Finset.sum_congr rfl
    intro i _
    dsimp [b]
    rw [sym]
    rcases pair i with he|he <;> simp [he]
  rw [Equiv.sum_comp, Finset.sum_neg_distrib] at h
  change (∑ i, b i) = 0
  linarith

/-- The two append maps have disjoint ranges. A normalized positive
trace on an algebra containing both isometries is impossible.
The old cylinder algebras alone do not contain both maps. -/
theorem no_append_trace {R : Type*} [Ring R]
    (t : R →+ ℝ) (X Y Xr Yr : R)
    (tr : ∀ a b, t (a * b) = t (b * a)) (unit : t 1 = 1)
    (x : Xr * X = 1) (y : Yr * Y = 1)
    (pos : 0 ≤ t (1 - X * Xr - Y * Yr)) : False := by
  rw [map_sub, map_sub, tr X Xr, tr Y Yr, x, y, unit] at pos
  linarith

/-- Any path that leaves the old levels must reach the final
level before returning. A step can close only from that level. -/
theorem age_delay (n m : ℕ) (age : ℕ → ℕ) (start : age 0 = m)
    (step : ∀ i, age i + 1 < n → age (i+1) = age i + 1)
    (k : ℕ) (early : m + k < n) : age k = m + k := by
  induction k with
  | zero => simpa using start
  | succ k ih =>
    have h := ih (by omega)
    rw [step k (by omega), h]
    omega

/-- The square of the component that cannot return to the active
status. No coherent phase can improve the Cauchy bound. -/
theorem reset_deficit (a p u v : ℝ)
    (g : a^2 + p^2 = 1) (m : u^2 + v^2 = 1) :
    1 - (a*u+p*v)^2 = (a*v-p*u)^2 := by
  linear_combination -(u^2+v^2) * g - m

/-- The active return after a single refusal fixes the missing
unitary on the whole paid space, if the return is given there. -/
theorem signed_return_unique {R : Type*} [Monoid R]
    (X Xi Y Z : R) (inv : X * Xi = 1) (same : Y * X = Z * X) :
    Y = Z := by
  have h := congrArg (fun a => a * Xi) same
  simpa only [mul_assoc, inv, mul_one] using h

/-- The resolvent at one, composed with the inverse direct step,
also determines that unitary. The scalar a commutes with R. -/
theorem recover_from_schur {S : Type*} [Ring S] (a R Y L : S)
    (cent : R*a = a*R) (resp : R * (1-a*Y) = a-Y)
    (inv : L*(1-a*R) = 1) : L*(a-R) = Y := by
  rw [mul_sub, mul_one, ← mul_assoc, cent] at resp
  have h : a-R = (1-a*R)*Y := by
    rw [sub_mul, one_mul]
    apply sub_eq_iff_eq_add.mpr
    have e := (sub_eq_iff_eq_add.mp resp)
    rw [← sub_eq_iff_eq_add] at e
    calc
      a = a - Y + Y := by rw [sub_add_cancel]
      _ = (R - a*R*Y) + Y := by rw [e]
      _ = (Y - a*R*Y) + R := by
        rw [sub_add_eq_add_sub, sub_add_eq_add_sub, add_comm R]
  rw [h, ← mul_assoc, inv, one_mul]

/-- The changed work is a change of frames on every interior
transition, including noncommuting words. -/
theorem tree_frame_step {G : Type*} [Group G] (V Y : G) (j : ℕ) :
    (Y^(j+1)*(V^(j+1))⁻¹)*V = Y*(Y^j*(V^j)⁻¹) := by
  rw [pow_succ' Y, pow_succ' V, _root_.mul_inv_rev]
  simp only [mul_assoc, inv_mul_cancel, mul_one]

/-- Reinstating the exact prepared input uses only a change at
the terminal layer. The repaired output is the new actual work. -/
theorem tree_preparation_repair {G : Type*} [Group G] (V Y : G) (j : ℕ) :
    V^(j+1)*(Y^j)⁻¹*(Y^j*(V^(j+1))⁻¹*Y) = Y := by
  rw [mul_assoc _ _ Y, ← mul_assoc _ (Y^j) _, ← mul_assoc,
      inv_mul_cancel_right, mul_inv_cancel, one_mul]

/-- If the projected columns have the full golden Gram matrix,
the images of the interior and final layers remain orthogonal
even AFTER selecting a single output port. -/
theorem terminal_gram_zero {ι : Type*} [Fintype ι] [DecidableEq ι]
    (A E T : Matrix ι ι ℝ) (r : ℝ) (gram : Aᴴ * A = r • 1)
    (split : Eᴴ * T = 0) : (A * E)ᴴ * (A * T) = 0 := by
  rw [conjTranspose_mul, ← Matrix.mul_assoc, Matrix.mul_assoc Eᴴ, gram,
      Matrix.mul_smul, Matrix.mul_one, Matrix.smul_mul, split, smul_zero]

/-- An onto description of the already filled output subspace
turns orthogonality into a prohibition on its whole projector. -/
theorem no_last_letter {ι : Type*} [Fintype ι] [DecidableEq ι]
    (A E T B : Matrix ι ι ℝ) (r : ℝ) (gram : Aᴴ * A = r • 1)
    (split : Eᴴ * T = 0) : (A * E * B)ᴴ * (A * T) = 0 := by
  rw [conjTranspose_mul, Matrix.mul_assoc, terminal_gram_zero A E T r gram split,
      Matrix.mul_zero]

/-- The frame at one level extends across the next actual isometry.
D and E are bases of the newly born orthogonal complements. -/
theorem open_extend_frame {ι κ μ : Type*}
    [Fintype ι] [Fintype κ] [Fintype μ]
    [DecidableEq ι] [DecidableEq κ] [DecidableEq μ]
    (U V : Matrix κ ι ℝ) (D E : Matrix κ μ ℝ) (G : Matrix ι ι ℝ)
    (u : Uᴴ * U = 1) (v : Vᴴ * V = 1)
    (d : Dᴴ * U = 0) (e : Eᴴ * V = 0)
    (h : Eᴴ * E = 1) (g : Gᴴ * G = 1)
    (span : U * Uᴴ + D * Dᴴ = 1) :
    let L := V * G * Uᴴ + E * Dᴴ
    L * U = V * G ∧ Lᴴ * L = 1 := by
  have f := congrArg Matrix.conjTranspose e
  rw [conjTranspose_mul, conjTranspose_conjTranspose, conjTranspose_zero] at f
  dsimp only
  constructor
  · rw [Matrix.add_mul, Matrix.mul_assoc, u, Matrix.mul_one,
        Matrix.mul_assoc E, d, Matrix.mul_zero, add_zero]
  · simp only [conjTranspose_add, conjTranspose_mul, conjTranspose_conjTranspose,
      Matrix.add_mul, Matrix.mul_add, Matrix.mul_assoc]
    simp only [← Matrix.mul_assoc Vᴴ V, ← Matrix.mul_assoc Eᴴ E,
      ← Matrix.mul_assoc Eᴴ V, ← Matrix.mul_assoc Vᴴ E, v, h, e, f,
      Matrix.one_mul, Matrix.zero_mul, Matrix.mul_zero, zero_add, add_zero,
      ← Matrix.mul_assoc Gᴴ G, g, span]

/-- First return with m available transitions. A refusal is eventually
followed by an active output or is still present at the deadline. -/
theorem open_return_mass (p : ℝ) (gold : p+p^2=1) (m : ℕ) :
    p + (∑ k ∈ Finset.range m, p^(k+4)) + p^(m+2) = 1 := by
  induction m with
  | zero => simpa using gold
  | succ m ih =>
    rw [Finset.sum_range_succ]
    have key : p^(m+4)+p^(m+3) = p^(m+2) := by
      rw [show m+4=m+2+2 by omega, show m+3=m+2+1 by omega,
          pow_add p (m+2) 2, pow_add p (m+2) 1, pow_one]
      linear_combination p^(m+2)*gold
    linear_combination ih + key

/-- Orthogonal relative changes of record names at the input of
one command preserve the local Gram spectrum for a commuting cut. -/
theorem open_gram_phase {ι κ : Type*} [Fintype ι] [Fintype κ]
    (W : Matrix κ ι ℝ) (P D : Matrix ι ι ℝ) (Q : Matrix κ κ ℝ)
    (c : D * P = P * D) :
    (W * D * P)ᴴ * Q * (W * D * P) =
      Dᴴ * ((W * P)ᴴ * Q * (W * P)) * D := by
  rw [Matrix.mul_assoc W D, c, ← Matrix.mul_assoc W P]
  simp only [conjTranspose_mul, Matrix.mul_assoc]

/-- A frame intertwines the open incidence, including its terminal
defect. No assumption of a unitary time shift is made. -/
theorem open_laplacian_frame {ι : Type*} [Fintype ι] [DecidableEq ι]
    (S T G : Matrix ι ι ℝ) (g : Gᴴ * G = 1) (rel : T * G = G * S) :
    Gᴴ * ((1-T)ᴴ * (1-T)) * G = (1-S)ᴴ * (1-S) := by
  have he : (1-T)*G = G*(1-S) := by
    rw [Matrix.sub_mul, Matrix.one_mul, rel, Matrix.mul_sub, Matrix.mul_one]
  calc
    _ = ((1-T)*G)ᴴ * ((1-T)*G) := by
        rw [conjTranspose_mul]; simp only [Matrix.mul_assoc]
    _ = _ := by
        rw [he, conjTranspose_mul, Matrix.mul_assoc, ← Matrix.mul_assoc Gᴴ G,
            g, Matrix.one_mul]

/-- The equation at a free terminal cut propagates backwards. -/
theorem open_free_endpoint (n : ℕ) (current : ℕ → ℝ) (last : current n = 0)
    (pull : ∀ i, i < n → current (i+1) = 0 → current i = 0) :
    ∀ i ≤ n, current i = 0 := by
  intro i h
  induction h using Nat.decreasingInduction with
  | self => exact last
  | of_succ j hj ih => exact pull j hj ih

/-- Intertwining both frames and cuts intertwines the whole loss effect.
The frame on the output is isometric. -/
theorem marked_loss_frame {ι κ : Type*} [Fintype ι] [Fintype κ] [DecidableEq κ]
    (U V : Matrix κ ι ℝ) (P P' R : Matrix ι ι ℝ) (Q Q' T : Matrix κ κ ℝ)
    (u : V * R = T * U) (v : P' * R = R * P) (w : Q' * T = T * Q)
    (iso : Tᴴ * T = 1) :
    Rᴴ * ((V * P')ᴴ * Q' * (V * P')) * R = (U * P)ᴴ * Q * (U * P) := by
  have h : V * P' * R = T * (U * P) := by
    rw [Matrix.mul_assoc, v, ← Matrix.mul_assoc V R, u, Matrix.mul_assoc]
  calc
    _ = (V * P' * R)ᴴ * Q' * (V * P' * R) := by
      simp only [conjTranspose_mul, Matrix.mul_assoc]
    _ = _ := by
      rw [h, conjTranspose_mul]
      simp only [Matrix.mul_assoc]
      rw [← Matrix.mul_assoc Q' T, w, Matrix.mul_assoc T Q]
      rw [← Matrix.mul_assoc Tᴴ T, iso, Matrix.one_mul]

/-- The marked readout on a fixed preparation is the data lost by
forgetting the preparation when passing to a similarity class. -/
theorem marked_pullback {ι κ μ : Type*} [Fintype ι] [Fintype κ]
    (U V : Matrix κ ι ℝ) (R : Matrix ι ι ℝ) (M T : Matrix κ κ ℝ)
    (X : Matrix ι μ ℝ) (u : V * R = T * U) (m : Tᴴ * M * T = M) :
    (V * (R * X))ᴴ * M * (V * (R * X)) = (U * X)ᴴ * M * (U * X) := by
  have h : V * (R * X) = T * (U * X) := by
    rw [← Matrix.mul_assoc V, u, Matrix.mul_assoc]
  rw [h, conjTranspose_mul]
  simp only [Matrix.mul_assoc]
  rw [← Matrix.mul_assoc Tᴴ M, ← Matrix.mul_assoc (Tᴴ * M) T, m]

theorem marked_gap (p : ℝ) (gold : p+p^2=1) (pos : 0 < p) :
    4*p^3*p - 4*p^3*p^2 = 4*p^6 ∧ 0 < 4*p^6 := by
  constructor
  · linear_combination -4*p^4*gold
  · positivity

/-- A terminal record can be an interior event. The only needed
output condition is agreement on the arriving columns. -/
theorem marked_event {ι κ : Type*} [Fintype ι] [Fintype κ]
    [DecidableEq ι] [DecidableEq κ] (E : Matrix κ ι ℝ)
    (B M : Matrix κ κ ℝ) (p : ℝ) (gold : p+p^2=1) (e : Eᴴ * E = 1)
    (h : B * E = (1-M) * E) :
    (1 : Matrix ι ι ℝ) - p • (Eᴴ * (B * E)) =
      p^2 • (1 : Matrix ι ι ℝ) + p • (Eᴴ * (M * E)) := by
  have g : (1 : Matrix ι ι ℝ) - p • (1 : Matrix ι ι ℝ) = p^2 • (1 : Matrix ι ι ℝ) := by
    rw [← show 1-p=p^2 by linarith, sub_smul, one_smul]
  rw [h, Matrix.sub_mul, Matrix.one_mul, Matrix.mul_sub, e, smul_sub,
      ← g, sub_sub_eq_add_sub, sub_add_eq_add_sub]

/-- The second coefficient lost by keeping only the first moment of
the event compression is the squared component leaving the cut. -/
theorem arm_compression {ι κ : Type*} [Fintype ι] [Fintype κ] [DecidableEq ι]
    (L : Matrix ι κ ℝ) (T : Matrix ι ι ℝ) (t : Tᴴ = T) (tt : T * T = T)
    (ll : L * Lᴴ * (L * Lᴴ) = L * Lᴴ) :
    ((1 - L * Lᴴ) * (T * L))ᴴ * ((1 - L * Lᴴ) * (T * L)) =
       Lᴴ * T * L - (Lᴴ * T * L) * (Lᴴ * T * L) := by
  have h : (1 - L * Lᴴ)ᴴ * (1 - L * Lᴴ) = 1 - L * Lᴴ := by
    rw [conjTranspose_sub, conjTranspose_one, conjTranspose_mul, conjTranspose_conjTranspose,
        Matrix.sub_mul, Matrix.one_mul, Matrix.mul_sub, Matrix.mul_one, ll, sub_self, sub_zero]
  rw [conjTranspose_mul, Matrix.mul_assoc, ← Matrix.mul_assoc (1 - L * Lᴴ)ᴴ, h,
      conjTranspose_mul, t, Matrix.sub_mul, Matrix.one_mul, Matrix.mul_sub]
  simp only [Matrix.mul_assoc]
  rw [← Matrix.mul_assoc T T, tt]

/-- A sharp test that is undisturbed on all inputs reduces the cut. -/
theorem arm_compatible {ι : Type*} [Fintype ι] [DecidableEq ι]
    (B T : Matrix ι ι ℝ) (bb : B * B = B)
    (keep : B * T * B + (1-B) * T * (1-B) = T) :
    B * T = T * B := by
  have r : B * (1-B) = 0 := by rw [Matrix.mul_sub, Matrix.mul_one, bb, sub_self]
  have l : (1-B) * B = 0 := by rw [Matrix.sub_mul, Matrix.one_mul, bb, sub_self]
  have x := congrArg (fun M => B * M) keep
  have y := congrArg (fun M => M * B) keep
  dsimp only at x y
  rw [Matrix.mul_add, ← Matrix.mul_assoc, ← Matrix.mul_assoc, bb,
      ← Matrix.mul_assoc B ((1-B) * T), ← Matrix.mul_assoc B (1-B), r,
      Matrix.zero_mul, Matrix.zero_mul, add_zero] at x
  rw [Matrix.add_mul, Matrix.mul_assoc, bb, Matrix.mul_assoc ((1-B)*T), l,
      Matrix.mul_zero, add_zero] at y
  exact x.symm.trans y

theorem arm_bounds (X Z h l d : ℝ) (circle : X^2+Z^2=1)
    (gram : 4*d=1-h^2-l^2) :
    (1-l^2)*(1-(h*X+l*Z)^2)-4*d*X^2 = ((1-l^2)*Z-h*l*X)^2 := by
  linear_combination -(1-l^2)*circle - X^2*gram

theorem arm_angular_equation (X Z h l : ℝ) (circle : X^2+Z^2=1) :
    4*X*Z*(1-(h*X+l*Z)^2)+4*X^2*(h*X+l*Z)*(h*Z-l*X) =
      4*X*((1-l^2)*Z-h*l*X) := by
  linear_combination -4*X*l*(h*X+l*Z)*circle

theorem arm_critical (d X Z h l : ℝ) (hd : 0 < d) :
    4*d*X*((1-l^2)*Z-h*l*X) = 0 ↔ X = 0 ∨ (1-l^2)*Z = h*l*X := by
  simp only [mul_eq_zero, sub_eq_zero, ne_of_gt hd, or_false, false_or,
             show (4 : ℝ) ≠ 0 by norm_num]

theorem arm_extra_direction (s b c r : ℝ) :
    (1-b*s)*(1-b*((1-s)*c+r))-b^2*s*(1-s)*c =
      (1-b*s)*(1-b*r)-b*(1-s)*c := by ring

theorem arm_slope_sign (s k ds : ℝ) (hs : 1 < 2*s) (hk : k ≤ 1)
    (hk' : 0 < k) (hd : ds < 0) :
    0 < (1-2*s/k)*ds ∧ 0 < (1-2*s)*ds := by
  exact ⟨mul_pos_of_neg_of_neg (sub_neg.mpr ((one_lt_div hk').mpr (lt_of_le_of_lt hk hs))) hd,
         mul_pos_of_neg_of_neg (sub_neg.mpr hs) hd⟩

/-- If a reader distinguishing the two recorded states factors through
the dephased algebra, the cross-compression of the cut must vanish. -/
theorem arm_reader {ι κ : Type*} [Fintype ι] [Fintype κ]
    (U V : Matrix ι κ ℝ) (B E : Matrix ι ι ℝ)
    (e : Eᴴ = E) (u : E * U = 0) (v : E * V = V) (read : B * E = E * B) :
    Uᴴ * B * V = 0 := by
  have h := congrArg (fun A => Aᴴ) u
  simp only [conjTranspose_mul, e, conjTranspose_zero] at h
  rw [← v, ← Matrix.mul_assoc, Matrix.mul_assoc Uᴴ B, read,
      ← Matrix.mul_assoc Uᴴ E, h, Matrix.zero_mul, Matrix.zero_mul]

theorem arm_record_gap (s u v n : ℝ) (major : 1 ≤ 2*s) (hs : 0 ≤ s)
    (hu : 0 ≤ u) (hv : u+v ≤ n) :
    (1-s)*u+s*v ≤ s*n := by
  nlinarith [mul_nonneg (sub_nonneg.mpr major) hu,
             mul_nonneg hs (sub_nonneg.mpr hv)]

theorem arm_extra_pair (x y a c : ℝ) (hc : 0 ≤ c) :
    (a-c/2)*(x+y) ≤ a*(x+y)-c*x+c*max (x-y) 0 := by
  rcases le_total (x-y) 0 with h|h
  · rw [max_eq_right h]
    nlinarith [mul_nonpos_of_nonneg_of_nonpos hc h]
  · rw [max_eq_left h]
    nlinarith [mul_nonneg hc h]

/-- Positive rank gap for a small positive fugacity. -/
theorem arm_rank_gap (x z : ℝ) (hx : 3/8 ≤ x) (hx' : x ≤ 1)
    (hz : 0 < z) (hz' : z ≤ 1/32) :
    (1-z*x)^3 < 1-z := by
  have h : 0 < z*x := mul_pos hz (by linarith)
  have h2 : z*x^2 ≤ 1/32 := by
    have hh : x^2 ≤ 1 := by nlinarith
    nlinarith
  have h3 : 0 < z*(3*x-1-3*z*x^2) := mul_pos hz (by linarith)
  nlinarith [pow_pos h 3]

/-- Integer coefficients in the golden basis obstruct exact cancellation
even for unequal multiplicities. No lower bound in the real limit follows. -/
theorem arm_no_cancellation (r t m D u v : ℤ) (hr : 0 < r) (ht : 0 < t) (hm : m = r+t)
    (a : m*u = r-(r-t)*D) (b : m*v = -(r-t)*(D-1)) : False := by
  have c : m*(u-v) = t := by linear_combination a - b
  have pos : 0 < m := by omega
  by_cases e : u-v ≤ 0
  · have := mul_nonpos_of_nonneg_of_nonpos (le_of_lt pos) e
    omega
  · have h : 1 ≤ u-v := by omega
    have := mul_le_mul_of_nonneg_left h (le_of_lt pos)
    omega

theorem arm_equilibrium (s w r t : ℝ) :
    r*(w-1+s)-t*(w-s) = (r+t)*s-(r-(r-t)*w) := by ring

/-- Full data can change inside the archive although its total
intensity is constant. The second equation includes a real return. -/
theorem arm_archive {ι κ μ : Type*} [Fintype ι] [Fintype κ] [Fintype μ]
    [DecidableEq ι] [DecidableEq κ] (K : Matrix κ ι ℝ) (M : Matrix κ κ ℝ)
    (R : Matrix μ κ ℝ) (p s : ℝ) (total : Kᴴ * K = p^2 • (1 : Matrix ι ι ℝ))
    (bit : Kᴴ * M * K = (p^2*s) • (1 : Matrix ι ι ℝ))
    (back : Rᴴ * R = p^2 • (1 : Matrix κ κ ℝ)) :
    Kᴴ * (1-M) * K = (p^2*(1-s)) • (1 : Matrix ι ι ℝ) ∧
    (R*K)ᴴ * (R*(M*K)) = (p^4*s) • (1 : Matrix ι ι ℝ) := by
  constructor
  · rw [Matrix.mul_sub, Matrix.mul_one, Matrix.sub_mul, total, bit, ← sub_smul]
    congr 1
    ring
  · rw [conjTranspose_mul, Matrix.mul_assoc, ← Matrix.mul_assoc Rᴴ R, back,
        Matrix.smul_mul, Matrix.one_mul, Matrix.mul_smul, ← Matrix.mul_assoc, bit, smul_smul]
    congr 1
    ring

/-- Saturated one-step survival and two readable outcomes require
survival equal to one for both working components. -/
theorem arm_full_continuation (s u v : ℝ) (hs : 0 < s) (ht : s < 1)
    (hu : u ≤ 1) (hv : v ≤ 1) (h : (1-s)*u+s*v=1) :
    u=1 ∧ v=1 := by
  have hu' := mul_nonneg (sub_nonneg.mpr ht.le) (sub_nonneg.mpr hu)
  have hv' := mul_nonneg hs.le (sub_nonneg.mpr hv)
  constructor
  · by_contra! h'
    have h'' := mul_pos (sub_pos.mpr ht) (sub_pos.mpr (lt_of_le_of_ne hu h'))
    linarith
  · by_contra! h'
    have h'' := mul_pos hs (sub_pos.mpr (lt_of_le_of_ne hv h'))
    linarith

/-- Holding the paired rank and the first trace fixed still leaves
two different prices. The derivative of the cheaper pair is nonzero
away from s = 1/2 on a varying input. -/
theorem arm_balanced (p s b : ℝ) (gold : p + p^2 = 1)
    (hs : 0 < s) (ht : s < 1) (hb : 0 < b) :
    p^2+p*s + (p^2+p*(1-s)) = p^2+1 ∧
    (p^2+p*s)^2 + (p^2+p*(1-s))^2 = p^4+1-2*p^2*s*(1-s) ∧
    1-b < (1-b*s)*(1-b*(1-s)) := by
  refine ⟨by linarith, ?_, ?_⟩
  · linear_combination (p+p^2+1)*gold
  · have h1 : 0 < 1-s := by linarith
    have h : 0 < b^2*s*(1-s) := by positivity
    linarith

/-- At a fixed vertex the stabilizer leaves two available coordinates.
Perfect transfer fixes the squared entries of the second column. -/
theorem receipt_column (a p u v : ℝ) (unit : a^2+p^2=1)
    (orth : a*u+p*v=0) (norm : u^2+v^2=1) :
    u^2=p^2 ∧ v^2=a^2 := by
  have h : u^2=p^2 := by
    linear_combination -u^2*unit + p^2*norm + (a*u-p*v)*orth
  exact ⟨h, by linarith⟩

/-- The two stored labels have identical support after splitting the
uniform input into its active and archived parts unless another record
retains their orthogonality. -/
theorem receipt_decoder (a p c : ℝ) (ha : 0 < a) (hp : 0 < p) :
    (-a*p*c=0) ↔ c=0 := by
  simp [ha.ne', hp.ne']

theorem receipt_effect (p a c u s : ℝ) (ha : a^2=p)
    (gap : p-p^2=p^3) (cross : u = -a*p*s) :
    p^2*(1-s)+p*s+a*p*c*u = p^2+(1-c)*p^3*s := by
  rw [cross]
  linear_combination s*gap - c*p^2*s*ha

theorem receipt_determinant (a p z c : ℝ) (ha : a^2=p)
    (hp : p+p^2=1) :
    (1-z*p^2)*(1-z*p)-z^2*(a*p*c)^2 =
      1-z+z^2*p^3*(1-c^2) := by
  linear_combination -z*hp - z^2*p^2*c^2*ha

/-- The universal scalar archive prescription applied to this transfer
would select the silent endpoint. -/
theorem receipt_scalar (s p c : ℝ) (hs : 0 < s) (hp : 0 < p) :
    p^2+(1-c)*p^3*s=p^2 ↔ c=1 := by
  constructor
  · intro h
    have z : (1-c)*(p^3*s)=0 := by linarith
    have pos : 0 < p^3*s := by positivity
    have := (mul_eq_zero.mp z).resolve_right pos.ne'
    linarith
  · rintro rfl
    ring

theorem receipt_occupancy (p r : ℝ) (hp : 0 < p) (hr : 0 < r) :
    p^2 < p^2+p^2*r := lt_add_of_pos_right _ (by positivity)

section
variable {ι κ : Type*} [Fintype ι] [DecidableEq ι] [DecidableEq κ]

/-- Acting on every old column, the incoming unmix followed by the
canonical handoff transmits the old unitary into the archive intact. -/
theorem receipt_unmix (a p : ℝ) (gold : a^2+p^2=1) (D : Matrix ι ι ℝ)
    (hD : Dᴴ * D = 1) :
    let U := a • (a • (1 : Matrix ι ι ℝ)) + p • (p • D)
    let V := (-p) • (a • (1 : Matrix ι ι ℝ)) + a • (p • D)
    (a • U - p • V = a • (1 : Matrix ι ι ℝ)) ∧
    (p • U + a • V)ᴴ * (p • U + a • V) = p^2 • (1 : Matrix ι ι ℝ) := by
  intro U V
  have h : p • U + a • V = p • D := by
    ext i j
    simp only [U, V, add_apply, smul_apply, smul_eq_mul]
    linear_combination p*D i j*gold
  constructor
  · ext i j
    simp only [U, V, sub_apply, add_apply, smul_apply, smul_eq_mul]
    linear_combination a*((1 : Matrix ι ι ℝ) i j)*gold
  · rw [h, conjTranspose_smul, star_trivial, Matrix.smul_mul, Matrix.mul_smul,
        hD, smul_smul, pow_two]

variable (H : Matrix ι ι ℝ)

/-- All encounters with the marked edge inside one excursion. -/
def receiptRun : List ℝ → Matrix ι ι ℝ
  | [] => 1
  | b :: bs => (1-H+b • H) * receiptRun bs

theorem receipt_run (idem : H*H=H) (xs : List ℝ) :
    receiptRun H xs = 1-H+xs.prod • H := by
  induction xs with
  | nil => simp [receiptRun]
  | cons x xs ih =>
    rw [receiptRun, ih, List.prod_cons]
    have a : (1-H)*H=0 := by rw [Matrix.sub_mul, one_mul, idem, sub_self]
    have b : H*(1-H)=0 := by rw [Matrix.mul_sub, mul_one, idem, sub_self]
    have e : (1-H)*(1-H)=1-H := by rw [Matrix.mul_sub, mul_one, a, sub_zero]
    rw [Matrix.add_mul, Matrix.mul_add, Matrix.mul_add, e, Matrix.mul_smul,
        a, smul_zero, add_zero, Matrix.smul_mul, b, smul_zero, zero_add,
        Matrix.smul_mul, Matrix.mul_smul, idem, smul_smul]

/-- No bound on the number of returns or the old work dimension. -/
theorem receipt_all_returns (idem : H*H=H) (Z : Matrix ι κ ℝ)
    (iso : Zᴴ*Z=1) (p : ℝ) (compress : Zᴴ*H*Z=p^2 • (1 : Matrix κ κ ℝ))
    (xs : List ℝ) :
    Zᴴ * receiptRun H xs * Z =
      (1 : Matrix κ κ ℝ) - p^2 • (1 : Matrix κ κ ℝ) +
      xs.prod • (p^2 • (1 : Matrix κ κ ℝ)) := by
  rw [receipt_run H idem, Matrix.mul_add, Matrix.mul_sub, Matrix.mul_one, Matrix.mul_smul,
      Matrix.add_mul, Matrix.sub_mul, Matrix.smul_mul, compress, iso]

end

/-- A second crossing of a negative Gram entry cannot drive a product
below the smallest one-step entry. -/
theorem receipt_product (x y : ℝ) (hx : -1/8 ≤ x) (ux : x ≤ 1)
    (hy : -1/8 ≤ y) (uy : y ≤ 1) : -1/8 ≤ x*y ∧ x*y ≤ 1 := by
  rcases le_total x 0 with h|h
  · constructor
    · nlinarith [mul_nonpos_of_nonpos_of_nonneg h (sub_nonneg.mpr uy)]
    · nlinarith [mul_nonpos_of_nonpos_of_nonneg h (sub_nonneg.mpr hy)]
  · constructor
    · nlinarith [mul_nonneg h (sub_nonneg.mpr hy)]
    · nlinarith [mul_nonneg h (sub_nonneg.mpr uy)]

theorem receipt_positive (x y : ℝ) (hx : -1/8 ≤ x)
    (hy : 0 ≤ y) (uy : y < 8/9) : 0 < 1-y+x*y := by
  nlinarith [mul_nonneg (sub_nonneg.mpr hx) hy]

theorem receipt_sign (p s' c g : ℝ) (hp : 0 < p)
    (hs : s' < 0) (hc : c < 1) (hg : g < 0) :
    0 < g*((1-c)*p^3*s') := by
  have h : 0 < 1-c := sub_pos.mpr hc
  exact mul_pos_of_neg_of_neg hg (mul_neg_of_pos_of_neg (by positivity) hs)

theorem receipt_free (p s g : ℝ) (hp : 0 < p)
    (hs : 0 < s) (hg : g < 0) : 0 < g * (-(p^3*s)) :=
  mul_pos_of_neg_of_neg hg (neg_neg_of_pos (by positivity))

/-- Compare the two complete feedback prices, prior to adding the heat. -/
theorem receipt_log (x y : ℝ) (hx : 0 ≤ x) (hxy : x ≤ y) (hy : y < 1) :
    y-x ≤ Real.log (1-x) - Real.log (1-y) := by
  have a : 0 < 1-x := by linarith
  have b : 0 < 1-y := by linarith
  have e := Real.log_le_sub_one_of_pos (div_pos b a)
  rw [Real.log_div b.ne' a.ne'] at e
  have h : (1-y)/(1-x) ≤ 1-(y-x) := by
    apply (div_le_iff₀ a).mpr
    nlinarith [mul_nonneg hx (sub_nonneg.mpr hxy)]
  linarith

theorem receipt_cost (h₀ h₁ r x y : ℝ) (hx : 0 ≤ x) (hxy : x ≤ y)
    (hy : y < 1) (hr : 0 ≤ r) (h : h₀-h₁ < r*(y-x)) :
    h₀-r*Real.log (1-x) < h₁-r*Real.log (1-y) := by
  linarith [mul_le_mul_of_nonneg_left (receipt_log x y hx hxy hy) hr]

/-- Apply the old readout test to arbitrary remaining work isometries.
No scalar-angle hypothesis on the work complement. -/
theorem receipt_independent {ι κ σ : Type*} [Fintype ι] [Fintype κ] [Fintype σ]
    (U V : Matrix ι κ ℝ) (B E : Matrix ι ι ℝ) (W₀ W₁ : Matrix σ κ ℝ)
    (a p : ℝ) (ha : 0 < a) (hp : 0 < p)
    (e : Eᴴ = E) (u : E * U = 0) (v : E * V = V) (read : B * E = E * B)
    (contact : Uᴴ * B * V = (-a*p) • (W₀ᴴ * W₁)) :
    W₀ᴴ * W₁ = 0 := by
  have z := arm_reader U V B E e u v read
  rw [contact] at z
  ext i j
  have h := congrArg (fun X : Matrix κ κ ℝ => X i j) z
  simp only [smul_apply, smul_eq_mul, zero_apply] at h
  exact (receipt_decoder a p _ ha hp).mp h

/-- The real one-column compression along all closed excursions depends
only on the two values of the overlap polynomial at the two eigenvalues. -/
theorem receipt_excursion (lo hi y f g : ℝ)
    (gap : lo < hi) (order : g ≤ f) (h : lo ≤ y) (k : y ≤ hi) :
    g ≤ ((hi-y)*f+(y-lo)*g)/(hi-lo) ∧
    ((hi-y)*f+(y-lo)*g)/(hi-lo) ≤ f := by
  have pos : 0 < hi-lo := by linarith
  constructor
  · apply (le_div_iff₀ pos).mpr
    nlinarith [mul_nonneg (sub_nonneg.mpr k) (sub_nonneg.mpr order)]
  · apply (div_le_iff₀ pos).mpr
    nlinarith [mul_nonneg (sub_nonneg.mpr h) (sub_nonneg.mpr order)]

/-- The full old workspace is retained. The first term is the off-flag
output, the second term the flagged one. No working row is discarded. -/
theorem receipt_flag {ι : Type*} [Fintype ι] [DecidableEq ι]
    (P W T : Matrix ι ι ℝ) (p : ℝ)
    (hp : Pᴴ = P) (hp2 : P*P=P) (hw : Wᴴ*W=1) :
    let A := W*(1-P)
    let D := W*P
    p^2 • (Aᴴ*A) + Dᴴ*(p^2 • (1 : Matrix ι ι ℝ) + p^3 • T)*D =
      p^2 • (1 : Matrix ι ι ℝ) + p^3 • (P*Wᴴ*T*W*P) := by
  intro A D
  have ac : Aᴴ*A = 1-P := by
    unfold A
    rw [conjTranspose_mul, conjTranspose_sub, conjTranspose_one, hp,
        Matrix.mul_assoc, ← Matrix.mul_assoc Wᴴ, hw, one_mul, Matrix.sub_mul,
        one_mul, Matrix.mul_sub, mul_one, hp2, sub_self, sub_zero]
  have dc : Dᴴ * D = P := by
    unfold D
    rw [conjTranspose_mul, hp, Matrix.mul_assoc, ← Matrix.mul_assoc Wᴴ, hw, one_mul, hp2]
  have tc : Dᴴ*T*D = P*Wᴴ*T*W*P := by
    unfold D
    rw [conjTranspose_mul, hp, ← Matrix.mul_assoc (P*Wᴴ*T)]
  rw [ac, Matrix.mul_add, Matrix.mul_smul, mul_one, Matrix.mul_smul, Matrix.add_mul,
      Matrix.smul_mul, Matrix.smul_mul, dc, tc, ← add_assoc, ← smul_add, sub_add_cancel]

/-- A common trace weight up to a small uniform tail suffices even
when the individual addresses have unrelated singular values. -/
theorem receipt_trace_error {ι : Type*} [Fintype ι] (v g : ι → ℝ)
    (b e : ℝ) (h : ∀ i, |g i - b| ≤ e) :
    |(∑ i, g i * v i) - b * ∑ i, v i| ≤ e * ∑ i, |v i| := by
  rw [Finset.mul_sum, ← Finset.sum_sub_distrib, Finset.mul_sum]
  apply le_trans (Finset.abs_sum_le_sum_abs _ _)
  apply Finset.sum_le_sum
  intro i _
  rw [← sub_mul, abs_mul]
  exact mul_le_mul_of_nonneg_right (h i) (abs_nonneg _)

/-- The exact two-input test retains both sharp labels with two outputs
in either convention, while its physical output coordinate moves. -/
theorem receipt_xor (b r : Bool) :
    (xor (xor b r) r, r) = (b,r) ∧ (b, xor b (xor b r)) = (b,r) := by
  cases b <;> cases r <;> decide

/-- With the verdict on the work position and a calibrated first row,
reversible transmission already fixes the other two sharp outputs. -/
theorem receipt_sharp (f : Bool → Bool → Bool)
    (old : ∀ r, f false r = r)
    (decode : Function.Injective (fun x : Bool × Bool => (xor x.1 x.2, f x.1 x.2))) :
    ∀ b r, f b r = r := by
  intro b r
  cases b with
  | false => exact old r
  | true =>
    by_contra bad
    have opp : f true r = !r := by
      cases r <;> cases e : f true _ <;> simp_all
    have h : (true, r) = (false, !r) := by
      apply decode
      simp only [opp, old]
      cases r <;> rfl
    cases h

/-- For arbitrary coherent old work, a whole occupied output leaves
no room for a component of an orthogonal second input. -/
theorem receipt_saturated {ι κ σ : Type*} [Fintype ι] [DecidableEq ι] [Fintype κ]
    (U : Matrix ι κ ℝ) (V : Matrix ι σ ℝ) (onto : U * Uᴴ = 1) (orth : Uᴴ * V = 0) :
    V = 0 := by
  calc
    V = (U*Uᴴ)*V := by rw [onto, Matrix.one_mul]
    _ = 0 := by rw [Matrix.mul_assoc, orth, Matrix.mul_zero]

/-- On the same zone the blank work fixes the remaining Gram on every
old direction, including ones never used in the measured preparation. -/
theorem receipt_gram {ι κ : Type*} [Fintype κ] [DecidableEq ι]
    (A B : Matrix κ ι ℝ) (p t : ℝ) (gold : p+p^2=1)
    (iso : Aᴴ*A+Bᴴ*B=1) (common : Aᴴ*A = p • (1 : Matrix ι ι ℝ)) :
    Aᴴ*A+t • (Bᴴ*B) = (p+t*p^2) • (1 : Matrix ι ι ℝ) := by
  have h : Bᴴ*B = p^2 • (1 : Matrix ι ι ℝ) := by
    apply add_left_cancel (a := Aᴴ*A)
    rw [iso, common, ← add_smul, gold, one_smul]
  rw [h, common, smul_smul, add_smul]

/-- A complete family of scalar cross Grams removes an arbitrary
intermediate excursion in any frame. -/
theorem receipt_remove {ι κ : Type*} [Fintype κ] [DecidableEq ι]
    (U V : Matrix κ ι ℝ) (c k : ℝ) (gram : Uᴴ * V = k • (1 : Matrix ι ι ℝ)) :
    Uᴴ * (c • V) = (c*k) • (1 : Matrix ι ι ℝ) := by
  rw [Matrix.mul_smul, gram, smul_smul]

/-- With the old prefix fixed, a verdict readable on the fresh bit
alone has just one code after calibration on b = 0. -/
theorem receipt_fresh (m : Bool → Bool → Bool) (read : Bool → Bool)
    (ref : ∀ r, m false r = r)
    (sharp : ∀ b r, read (m b r) = xor b r) :
    (∀ r, read r = r) ∧ (∀ b r, m b r = xor b r) := by
  have h (r : Bool) : read r = r := by
    have e := sharp false r
    rw [ref] at e
    simpa using e
  exact ⟨h, fun b r => (h (m b r)).symm.trans (sharp b r)⟩

/-- Exhaustive calibration on the blank and on the three nonempty
sectors proves uniqueness of the actual effect on the whole cell. -/
theorem receipt_fresh_effect {ι : Type*} [Fintype ι] [DecidableEq ι]
    (E P Q : Matrix ι ι ℝ) (cal : E * P = 0) (full : E * Q = Q) (span : P+Q=1) :
    E = Q := by
  calc
    E = E * (P+Q) := by rw [span, Matrix.mul_one]
    _ = Q := by rw [Matrix.mul_add, cal, full, zero_add]

/-- Joint decoding is exact, preserves the old prefix and leaves the
fresh symbol unchanged. No function of that symbol alone suffices. -/
theorem receipt_joint :
    (∀ b r : Bool, (b, xor b (xor b r)) = (b,r)) ∧
    ¬ (∃ read : Bool → Bool, ∀ b r, read r = xor b r) := by
  constructor
  · intro b r
    cases b <;> cases r <;> decide
  · rintro ⟨read, h⟩
    have e := (h false false).symm.trans (h true false)
    cases e

/-- Two swapped internal letters implement a sign without transferring
the value of the bit to either individual cell. -/
theorem receipt_orders {ι : Type*} [Fintype ι]
    (X Y Z : Matrix ι ι ℝ) (swap : Y * X = X * Y * Z)
    (central : Z * Y = Y * Z) :
    Y * (Y * X) * Y = (Y * (X * Y) * Y) * Z := by
  rw [swap]
  simp only [Matrix.mul_assoc, central]

/-- On the one-mark space the two signed exchanges read opposite
answers. Measuring the occupied location destroys this distinction. -/
theorem receipt_pair {ι : Type*} [Fintype ι] [DecidableEq ι]
    (U V Z : Matrix ι ι ℝ) (unit : Uᴴ * U = 1) (hv : V = U * Z) :
    Uᴴ * (U + V) = 1 + Z ∧ Uᴴ * (U - V) = 1 - Z := by
  rw [hv, Matrix.mul_add, Matrix.mul_sub, ← Matrix.mul_assoc, unit, Matrix.one_mul]
  exact ⟨rfl, rfl⟩

theorem receipt_sort (p a x : ℝ) (root : a^2=p) :
    (a*p*(1-1)*x)^2 = 0 ∧ (a*p*(-1-1)*x)^2 = 4*p^3*x^2 := by
  constructor
  · ring
  · rw [← root]
    ring

/-- First return after two internal positions, counting both orders. -/
theorem receipt_four (p d : ℝ) :
    p^2 * (2*p^3*(1-1/d)) * (p^2/d) = 2*p^7*(d-1)/d^2 := by
  by_cases hd : d=0
  · simp [hd]
  · field_simp

theorem receipt_mask (p d : ℝ) (hd : d ≠ 0) :
    p^15 * (2*p^7*(d-1)/d^2) * (4*d*(d-1)*p^34) = 8*p^56*(d-1)^2/d := by
  field_simp
  ring

/-- Modulo a divisor of the zone defect, only the full word survives.
We state this over any field receiving the reduced coefficients. -/
theorem receipt_full_word {K α : Type*} [Field K] [Fintype α] [DecidableEq α]
    (w : α) (k : α → ℕ) (f : α → K)
    (full : ∀ i, k i = 0 ↔ i = w) (unit : f w ≠ 0) :
    ∑ i, (0 : K)^(k i) * f i ≠ 0 := by
  rw [Finset.sum_eq_single w]
  · simpa [(full w).mpr rfl]
  · intro b _ h
    simp [zero_pow (mt (full b).mp h)]
  · simp

/-- The four translated clause weights agree on every valid input. -/
theorem receipt_clause (p : ℝ) (gold : p+p^2=1) :
    (p^9)^4*(1-p)*(1-p^2)^3 = p^41 := by
  rw [show 1-p=p^2 by linarith, show 1-p^2=p by linarith]
  ring

theorem receipt_confirmed (p a : ℝ) (root : a^2=p) :
    (a*p)*p^41*(a*p) = p^44 := by
  rw [← root]
  ring

/-- A uniform confirmed amplitude is squared on the physical event.
All field-independent rejected directions remain in the total trace. -/
theorem receipt_scale {ι κ σ : Type*} [Fintype κ] [Fintype σ]
    (U : Matrix σ ι ℝ) (V : Matrix κ ι ℝ) (T : Matrix κ σ ℝ)
    (r : ℝ) (accurate : T * U = r • V) :
    Uᴴ * (Tᴴ * T) * U = r^2 • (Vᴴ * V) := by
  calc
    _ = (T*U)ᴴ * (T*U) := by rw [conjTranspose_mul]; simp only [Matrix.mul_assoc]
    _ = _ := by
      rw [accurate, conjTranspose_smul, star_trivial, Matrix.smul_mul,
        Matrix.mul_smul, smul_smul, pow_two]

/-- The effect is written on an eigenbasis of the difference of two
normalized delivered records. Its diagonal is in [0,1]. -/
theorem receipt_tv {ι : Type*} [Fintype ι] (g e : ι → ℝ)
    (norm : ∑ i, g i = 0) (effect : ∀ i, 0 ≤ e i ∧ e i ≤ 1) :
    |∑ i, g i * e i| ≤ (∑ i, |g i|)/2 := by
  have h : (∑ i, g i * e i) = ∑ i, g i * (e i - 1/2) := by
    simp_rw [mul_sub]
    rw [Finset.sum_sub_distrib, ← Finset.sum_mul, norm, zero_mul, sub_zero]
  rw [h, Finset.sum_div]
  apply le_trans (Finset.abs_sum_le_sum_abs _ _)
  apply Finset.sum_le_sum
  intro i _
  have he := effect i
  have u : |e i-1/2| ≤ 1/2 := by rw [abs_le]; constructor <;> linarith
  rw [abs_mul, show |g i| / 2 = |g i| * (1/2) by ring]
  exact mul_le_mul_of_nonneg_left u (abs_nonneg _)

/-- One level of the variation-distance bound on a classical history.
Prefix probabilities may vanish. -/
theorem receipt_tree (x y q r : ℝ) (hx : 0 ≤ x) (hr : 0 ≤ r) (ur : r ≤ 1) :
    |x*q-y*r| + |x*(1-q)-y*(1-r)| ≤ |x-y|+2*x*|q-r| := by
  have e := abs_add_le ((x-y)*r) (x*(q-r))
  have f := abs_sub ((x-y)*(1-r)) (x*(q-r))
  rw [show (x-y)*r+x*(q-r) = x*q-y*r by ring,
      abs_mul, abs_mul, abs_of_nonneg hr, abs_of_nonneg hx] at e
  rw [show (x-y)*(1-r)-x*(q-r) = x*(1-q)-y*(1-r) by ring,
      abs_mul, abs_mul, abs_of_nonneg (sub_nonneg.mpr ur), abs_of_nonneg hx] at f
  linarith

/-- No three-step real cross term when the relative work map is skew. -/
theorem receipt_early {ι : Type*} [Fintype ι]
    (U V : Matrix ι ι ℝ) (x : Matrix ι Unit ℝ)
    (skew : Uᴴ * V + Vᴴ * U = 0) :
    ((U*x)ᴴ * (V*x)) () () = 0 := by
  have h : (U*x)ᴴ*(V*x)+(V*x)ᴴ*(U*x) = 0 := by
    rw [conjTranspose_mul, conjTranspose_mul, Matrix.mul_assoc, Matrix.mul_assoc,
        ← Matrix.mul_add, ← Matrix.mul_assoc Uᴴ, ← Matrix.mul_assoc Vᴴ,
        ← Matrix.add_mul, skew, Matrix.zero_mul, Matrix.mul_zero]
  have e : (V*x)ᴴ * (U*x) = ((U*x)ᴴ*(V*x))ᴴ := by
    simp only [conjTranspose_mul, conjTranspose_conjTranspose]
  rw [e] at h
  have hh := congrArg (fun M : Matrix Unit Unit ℝ => M () ()) h
  simp only [Matrix.add_apply, conjTranspose_apply, star_trivial, Matrix.zero_apply] at hh
  linarith

section
variable {ι : Type*} [Fintype ι] [DecidableEq ι]

/-- A sign which changes an anchored path can leave every complete moment
unchanged. The change of basis need not fix the physical preparation. -/
theorem phase_moments (A J : Matrix ι ι ℝ) (hj : Jᴴ * J = 1) (h : J * Jᴴ = 1)
    (n : ℕ) : trace ((J*A*Jᴴ)^n) = trace (A^n) := by
  have pw : (J*A*Jᴴ)^n = J*A^n*Jᴴ := by
    induction n with
    | zero => rw [pow_zero, pow_zero, Matrix.mul_one, h]
    | succ n ih =>
      rw [pow_succ, ih, pow_succ, ← Matrix.mul_assoc, ← Matrix.mul_assoc,
          Matrix.mul_assoc (J*A^n) Jᴴ, hj, Matrix.mul_one, Matrix.mul_assoc J]
  rw [pw, trace_mul_comm, ← Matrix.mul_assoc, hj, Matrix.one_mul]

/-- The flag is retained on the whole input. The complement is measured
by a second projector B on exactly the same work space. -/
theorem phase_trace (P W T B : Matrix ι ι ℝ)
    (pp : P*P=P) (hw : W*Wᴴ=1) :
    trace (P*(Wᴴ*T*W)*P + (1-P)*(Wᴴ*B*W)*(1-P)) =
      trace B + trace (P*(Wᴴ*T*W)*P) - trace (P*(Wᴴ*B*W)*P) := by
  let C := Wᴴ*B*W
  have a : trace (P*C*P) = trace (P*C) := by
    rw [trace_mul_comm, ← Matrix.mul_assoc, pp]
  have b : trace ((1-P)*C*(1-P)) = trace C-trace (P*C) := by
    have e : (1-P)*(1-P) = 1-P := by
      rw [Matrix.mul_sub, Matrix.mul_one, Matrix.sub_mul, Matrix.one_mul,
          pp, sub_self, sub_zero]
    rw [trace_mul_comm, ← Matrix.mul_assoc, e, Matrix.sub_mul, Matrix.one_mul, trace_sub]
  have c : trace C = trace B := by
    unfold C
    rw [trace_mul_comm, ← Matrix.mul_assoc, hw, Matrix.one_mul]
  rw [trace_add, b, a, c]
  ring

/-- A single real skew generator detects every unsaturated principal angle.
It acts only in the hidden flag block. -/
theorem phase_rotation (D B : Matrix ι ι ℝ)
    (hd : Dᴴ=D) (db : Bᴴ=B) (dd : D*D=D) :
    let K := D*B-B*D
    let M := (1-D)*B*D
    Kᴴ = -K ∧ D*(K*B-B*K)*D = Mᴴ*M + Mᴴ*M := by
  intro K M
  have h₁ : D*K = Mᴴ := by
    unfold M K
    rw [conjTranspose_mul, conjTranspose_mul, conjTranspose_sub,
        conjTranspose_one, hd, db, Matrix.mul_sub, ← Matrix.mul_assoc, dd,
        ← Matrix.mul_assoc D B, ← Matrix.mul_assoc D B, Matrix.mul_sub, Matrix.mul_one]
  have h₂ : K*D = -M := by
    unfold K M
    rw [Matrix.sub_mul, Matrix.mul_assoc B, dd, Matrix.sub_mul, Matrix.one_mul,
        Matrix.sub_mul, neg_sub]
  have h₃ : Mᴴ*M = Mᴴ*B*D := by
    have a : Mᴴ*(1-D) = Mᴴ := by
      unfold M
      have e : (1-D)*(1-D) = 1-D := by
        rw [Matrix.mul_sub, Matrix.mul_one, Matrix.sub_mul, Matrix.one_mul, dd,
          sub_self, sub_zero]
      rw [conjTranspose_mul, conjTranspose_mul, conjTranspose_sub, conjTranspose_one,
        hd, db, ← Matrix.mul_assoc D B, Matrix.mul_assoc, e]
    conv_lhs => rhs; unfold M
    rw [← Matrix.mul_assoc, ← Matrix.mul_assoc, a]
  constructor
  · unfold K
    rw [conjTranspose_sub, conjTranspose_mul, conjTranspose_mul, db, hd, neg_sub]
  · have s : Mᴴ*B*D = D*B*M := by
      conv_rhs => rhs; unfold M
      conv_lhs => lhs; lhs; unfold M
      rw [conjTranspose_mul, conjTranspose_mul, conjTranspose_sub,
          conjTranspose_one, db, hd]
      simp only [Matrix.mul_assoc]
    rw [Matrix.mul_sub, Matrix.sub_mul, ← Matrix.mul_assoc D K, h₁,
        ← Matrix.mul_assoc D B, Matrix.mul_assoc (D*B), h₂,
        Matrix.mul_neg, sub_neg_eq_add, ← s, h₃]

/-- At a definite full heat slope, stationarity of just this hidden turn
forces commutation without an assumption of a minimum. -/
theorem phase_stationary (D B G : Matrix ι ι ℝ)
    (hd : Dᴴ=D) (db : Bᴴ=B) (dd : D*D=D) (pos : G.PosDef)
    (zero : trace (D*((D*B-B*D)*B-B*(D*B-B*D))*D*G) = 0) :
    D*B=B*D := by
  let M := (1-D)*B*D
  have h : trace (Mᴴ*M*G) + trace (Mᴴ*M*G) = 0 := by
    rw [(phase_rotation D B hd db dd).2, Matrix.add_mul, trace_add] at zero
    exact zero
  have m : M = 0 := Matrix.conjTranspose_mul_self_eq_zero.mp
    (no_loss _ G (posSemidef_conjTranspose_mul_self M).nonneg pos (by linarith))
  unfold M at m
  rw [Matrix.sub_mul, Matrix.one_mul, Matrix.sub_mul] at m
  have z := congrArg Matrix.conjTranspose (sub_eq_zero.mp m)
  rw [conjTranspose_mul, conjTranspose_mul, conjTranspose_mul, hd, db,
      ← Matrix.mul_assoc] at z
  exact z.trans (sub_eq_zero.mp m).symm

/-- Algebraic lift for a vertexwise variation on a growing memory. -/
theorem phase_lift {η : Type*} [Fintype η] (V W : Matrix η ι ℝ)
    (h : Vᴴ * V = 1) (t : Wᴴ*V = -(Vᴴ*W)) :
    let K := W*Vᴴ - V*Wᴴ + V*(Wᴴ*V)*Vᴴ
    K*V=W ∧ Kᴴ = -K := by
  intro K
  constructor
  · unfold K
    rw [Matrix.add_mul, Matrix.sub_mul, Matrix.mul_assoc W, h, Matrix.mul_one,
        Matrix.mul_assoc V Wᴴ V, Matrix.mul_assoc _ Vᴴ V, h, Matrix.mul_one, sub_add_cancel]
  · unfold K
    rw [conjTranspose_add, conjTranspose_sub, conjTranspose_mul, conjTranspose_mul,
        conjTranspose_mul, conjTranspose_mul, conjTranspose_mul]
    simp only [conjTranspose_conjTranspose, ← neg_sub (W*Vᴴ) (V*Wᴴ)]
    rw [← Matrix.mul_assoc V (Vᴴ*W), t, Matrix.mul_neg, Matrix.neg_mul, neg_add_rev, add_comm, neg_neg]

end

section
variable {ι : Type*} [Fintype ι]

/-- The full off-flag price is stationary on all simultaneous variations
of the two projectors when the comparison has been aligned. -/
theorem phase_aligned (D B K H : Matrix ι ι ℝ) (h : D*B=B*D) :
    trace ((K*D-D*K)*B + D*(H*B-B*H)) = 0 := by
  rw [trace_add, Matrix.sub_mul, Matrix.mul_sub, trace_sub, trace_sub]
  have l : trace (K*D*B) = trace (D*K*B) := by
    rw [Matrix.mul_assoc, h, ← Matrix.mul_assoc, trace_mul_comm _ D, ← Matrix.mul_assoc]
  have r : trace (D*(H*B)) = trace (D*(B*H)) := by
    rw [← Matrix.mul_assoc, trace_mul_comm _ B, ← Matrix.mul_assoc, ← h, Matrix.mul_assoc]
  rw [l, r, sub_self, sub_self, add_zero]

/-- Two tagged tests of the same rank and an unmodified preparation.
The inner tag is constant on the entire ready subspace. -/
theorem phase_contacts (p q s d x y : ℝ)
    (ready : p + q = s) (out : x = d+p-q) (same : y = d+p-p) :
    x = d-s+2*p ∧ y=d := by
  constructor <;> linarith

/-- Multiplying the two independent affine contributions by different
constants changes the elimination map, including the mean connection. -/
theorem phase_weighted (x y c d : ℝ) (h : c+d=2) :
    (c*x^2+d*y^2)/2 = ((c*x+d*y)/2)^2+c*d*((x-y)/2)^2 := by
  rw [show d=2-c by linarith]
  ring

/-- Both matter fields satisfy the wave equation in the homogeneous
solution. At fixed physical scalar amplitudes its 00 equation detects
every unequal normalization. -/
theorem phase_field (t c d : ℝ) (ht : 0 < t) (h : c+d=2) :
    1/(3*t^2) = (3/2)*(c+49*d)/(225*t^2) ↔ c=d := by
  have z : t^2 ≠ 0 := by positivity
  rw [div_eq_div_iff (by positivity : (3:ℝ)*t^2 ≠ 0)
    (by positivity : (225:ℝ)*t^2 ≠ 0),
    show (3/2)*(c+49*d)*(3*t^2) = ((3/2)*(c+49*d)*3)*t^2 by ring,
    one_mul, mul_left_inj' z]
  constructor <;> intro e <;> linarith

/-- Equal magnitudes in a crossed direction and its old reference give
different registered masses before the complete trace. -/
theorem phase_read (p a sign : ℝ) (ha : a^2=p) (hs : sign^2=1) :
    (p*(p*a-a*p*sign))^2 = 2*p^5*(1-sign) := by
  linear_combination p^4*a^2*hs + 2*p^4*(1-sign)*ha

end

section
variable {ι κ ν : Type*} [Fintype ι] [Fintype κ] [DecidableEq ι] [DecidableEq κ]

theorem phase_push (A : Matrix ι κ ℝ) (B : Matrix κ ι ℝ) (n : ℕ) :
    (1-A*B)^n*A = A*(1-B*A)^n := by
  induction n with
  | zero => simp
  | succ n ih =>
    have h : (1-A*B)*A = A*(1-B*A) := by
      rw [Matrix.sub_mul, Matrix.one_mul, Matrix.mul_sub, Matrix.mul_one, Matrix.mul_assoc]
    rw [pow_succ, Matrix.mul_assoc, h, ← Matrix.mul_assoc, ih, Matrix.mul_assoc A, ← pow_succ]

/-- Matching all moments, with the two dimension constants still present. -/
theorem phase_match (A : Matrix ι κ ℝ) (B : Matrix κ ι ℝ) (n : ℕ) :
    trace ((1-A*B)^n) - (Fintype.card ι : ℝ) =
    trace ((1-B*A)^n) - (Fintype.card κ : ℝ) := by
  induction n with
  | zero => simp
  | succ n ih =>
    rw [pow_succ, pow_succ, Matrix.mul_sub, Matrix.mul_sub,
      Matrix.mul_one, Matrix.mul_one, trace_sub, trace_sub,
      ← Matrix.mul_assoc _ A B, phase_push, Matrix.mul_assoc A, trace_mul_comm A,
      Matrix.mul_assoc _ B A]
    linarith

/-- An orthogonal split into the physically prepared and complementary
columns. Uniformly includes every repeated visit to the detector. -/
theorem phase_complement [Fintype ν] [DecidableEq ν]
    (A : Matrix ι κ ℝ) (B : Matrix ι ν ℝ) (iso : A*Aᴴ+B*Bᴴ=1) (n : ℕ) :
    trace ((Bᴴ*B)^(n+1)) - (Fintype.card ι : ℝ) =
    trace ((1-Aᴴ*A)^(n+1)) - (Fintype.card κ : ℝ) := by
  have p : (Bᴴ*B)^(n+1) = Bᴴ*(B*Bᴴ)^n*B := by
    induction n with
    | zero => simp
    | succ n ih =>
      rw [pow_succ, ih, pow_succ (B*Bᴴ)]
      simp only [Matrix.mul_assoc]
  have z : B*Bᴴ = 1-A*Aᴴ := by rw [← iso, add_sub_cancel_left]
  rw [p, trace_mul_comm, ← Matrix.mul_assoc, ← pow_succ', z]
  exact phase_match A Aᴴ (n+1)

end

section
variable {ι κ : Type*} [Fintype ι] [Fintype κ] [DecidableEq ι]

/-- Testing an invariant collection of old inputs leaves a projective
compression even when the actual output probabilities are fractional. -/
theorem phase_ready (D B F : Matrix ι ι ℝ)
    (df : D*F=F*D) (db : D*B=B*D) (dd : D*D=D)
    (dh : Dᴴ=D) (bb : B*B=B) (full : F*Fᴴ=1) :
    D*(Fᴴ*B*F)*D = Fᴴ*(D*B)*F ∧
      (Fᴴ*(D*B)*F)*(Fᴴ*(D*B)*F) = Fᴴ*(D*B)*F := by
  have h := congrArg Matrix.conjTranspose df
  rw [conjTranspose_mul, conjTranspose_mul, dh] at h
  have p : D*B*D=D*B := by
    rw [Matrix.mul_assoc, ← db, ← Matrix.mul_assoc, dd]
  constructor
  · rw [← Matrix.mul_assoc D (Fᴴ*B), ← Matrix.mul_assoc D Fᴴ, ← h,
        Matrix.mul_assoc Fᴴ, Matrix.mul_assoc _ F D, ← df,
        ← Matrix.mul_assoc _ D F, Matrix.mul_assoc Fᴴ, p]
  · rw [← Matrix.mul_assoc, ← Matrix.mul_assoc, Matrix.mul_assoc _ F Fᴴ, full,
        Matrix.mul_one, Matrix.mul_assoc Fᴴ, ← Matrix.mul_assoc (D*B), p,
        Matrix.mul_assoc D B B, bb]

/-- If an entire compression is projective the ambient comparison
intertwines it. No readiness columns or rejected outcomes are dropped. -/
theorem phase_invariant (Z : Matrix κ ι ℝ) (T : Matrix κ κ ℝ)
    (zz : Zᴴ*Z=1) (tt : T*T=T) (th : Tᴴ=T)
    (proj : (Zᴴ*T*Z)*(Zᴴ*T*Z)=Zᴴ*T*Z) :
    T*Z=Z*(Zᴴ*T*Z) := by
  let Y := Zᴴ*T*Z
  have h : Yᴴ=Y := by
    unfold Y
    rw [conjTranspose_mul, conjTranspose_mul, conjTranspose_conjTranspose,
        th, ← Matrix.mul_assoc]
  have p : Y*Y=Y := proj
  have f : (T*Z)ᴴ*(T*Z)=Y := by
    rw [conjTranspose_mul, th, ← Matrix.mul_assoc, Matrix.mul_assoc Zᴴ,
        tt]
  have g : (T*Z)ᴴ*(Z*Y)=Y := by
    rw [conjTranspose_mul, th, ← Matrix.mul_assoc]
    exact p
  have k : (Z*Y)ᴴ*(T*Z)=Y := by
    rw [conjTranspose_mul, h, Matrix.mul_assoc, ← Matrix.mul_assoc Zᴴ]
    exact p
  have m : (Z*Y)ᴴ*(Z*Y)=Y := by
    rw [conjTranspose_mul, h, ← Matrix.mul_assoc, Matrix.mul_assoc Y,
        zz, Matrix.mul_one, p]
  apply sub_eq_zero.mp
  apply Matrix.conjTranspose_mul_self_eq_zero.mp
  rw [conjTranspose_sub, Matrix.sub_mul, Matrix.mul_sub, Matrix.mul_sub, f, g, k, m,
      sub_self]

end

/-- Multiplicity of a cell at every non-root level moves the first
possible correction beyond the protected coefficient. -/
theorem phase_degree (L j : ℕ) (hj : 1 ≤ j) (hL : j < L) :
    2*L+1 ≤ 2*(L-j)*31^j := by
  have a : 1+30*j ≤ 31^j := by
    clear hj hL
    induction j with
    | zero => simp
    | succ t ih =>
      rw [pow_succ]
      nlinarith
  have b := Nat.mul_le_mul_left (2*(L-j)) a
  have c : 1 ≤ L-j := by omega
  have d := Nat.mul_le_mul_right j c
  have e : L-j+j=L := Nat.sub_add_cancel (by omega)
  nlinarith

/-- The congruence is in the determinant, before taking logarithms.
In particular no division by the return length occurs. -/
theorem phase_upper {R : Type*} [CommRing R] [CharP R 31] (x A B : R)
    (L j : ℕ) (hj : 1 ≤ j) (hL : j < L)
    (h : x^(2*(L-j)) ∣ A-B) : x^(2*L+1) ∣ A^(31^j)-B^(31^j) := by
  letI : Fact (Nat.Prime 31) := ⟨by decide⟩
  rw [← sub_pow_char_pow (p := 31) A B j]
  have m := pow_dvd_pow_of_dvd h (31^j)
  rw [← pow_mul] at m
  exact (pow_dvd_pow x (phase_degree L j hj hL)).trans m

theorem phase_product {R : Type*} [CommRing R] {ι : Type*}
    (x : R) (A B : ι → R) (s : Finset ι) (h : ∀ i ∈ s, x ∣ A i-B i) :
    x ∣ (∏ i ∈ s, A i) - (∏ i ∈ s, B i) := by
  classical
  induction s using Finset.induction_on with
  | empty => simp
  | @insert i s hi ih =>
    rw [Finset.prod_insert hi, Finset.prod_insert hi]
    have a := h i (Finset.mem_insert_self i s)
    have b := ih (fun j hj => h j (Finset.mem_insert_of_mem hj))
    rw [show A i * (∏ j ∈ s, A j) - B i * (∏ j ∈ s, B j) =
        (A i-B i)*(∏ j ∈ s, A j) + B i*((∏ j ∈ s, A j)-(∏ j ∈ s, B j)) by ring]
    exact dvd_add (dvd_mul_of_dvd_left a _) (dvd_mul_of_dvd_right b _)

/-- One residue computation for every actual prefix length of the
two calibrated programs. -/
theorem phase_residues (k : ℕ) :
    19*(2 : ZMod 31)^k+20 ≠ 0 ∧ 28*(2 : ZMod 31)^k+21 ≠ 0 := by
  have v : (2 : ZMod 31)^5=1 := by decide
  have eq : (2 : ZMod 31)^k = (2 : ZMod 31)^(k%5) := by
    calc
      _ = (2 : ZMod 31)^(k%5+5*(k/5)) := by rw [Nat.mod_add_div]
      _ = _ := by rw [pow_add, pow_mul, v, one_pow, mul_one]
  rw [eq]
  have all : ∀ m : Fin 5, 19*(2 : ZMod 31)^(m : ℕ)+20 ≠ 0 ∧
      28*(2 : ZMod 31)^(m : ℕ)+21 ≠ 0 := by decide
  exact all ⟨k%5, Nat.mod_lt k (by decide)⟩

/-- The two events need not give the same partition of the scene.
A single ordered pair changes both nonconstant outcomes. -/
theorem phase_shared {X A B : Type*} (f : X → A) (g : X → B)
    (x y u v : X) (h : f x ≠ f y) (k : g u ≠ g v) :
    ∃ i j, f i ≠ f j ∧ g i ≠ g j := by
  by_contra no
  have e : ∀ i j, f i ≠ f j → g i = g j := by
    intro i j ne
    by_contra p
    exact no ⟨i, j, ne, p⟩
  have eq : ∀ i, g x = g i := by
    intro i
    by_cases p : f x = f i
    · exact (e x y h).trans (e y i (fun q => h (p.trans q.symm)))
    · exact e x i p
  exact k ((eq u).symm.trans (eq v))

/-- In every closed product on a principal plane the two off-diagonal
amplitudes occur in pairs. This recurrence bounds the derivative of
the corresponding Bernoulli average independently of the angle. -/
theorem phase_average (x a b da db K R : ℝ) (hx : 0 ≤ x) (hx' : x ≤ 1)
    (ha : |a| ≤ K) (hb : |b| ≤ K) (hda : |da| ≤ R) (hdb : |db| ≤ R) :
    |(1-x)*da + x*db + (b-a)| ≤ R + 2*K := by
  have h : |(1-x)*da + x*db| ≤ R := by
    apply (abs_add_le _ _).trans
    rw [abs_mul, abs_mul, abs_of_nonneg hx, abs_of_nonneg (sub_nonneg.mpr hx')]
    exact (add_le_add (mul_le_mul_of_nonneg_left hda (sub_nonneg.mpr hx'))
      (mul_le_mul_of_nonneg_left hdb hx)).trans_eq (by ring)
  exact (abs_add_le _ _).trans
    (add_le_add h ((abs_sub _ _).trans ((add_le_add hb ha).trans_eq (by ring))))

/-- Two calibrated readings on the prepared subspace fix the two
traces even if the intermediate work depends on the current bit. -/
theorem phase_reports (p r t u v : ℝ) (hp : 0 < p) (id : p+p^2=1)
    (old : p^2*u+p*v=t) (vote : p^2*u+p*(r-v)=p*r-p^3*t) :
    u = t ∧ v = t := by
  have scale : p^3 = p-p^2 := by linear_combination p*id
  rw [scale] at vote
  have a : p^2*u=p^2*t := by nlinarith [congrArg (fun z => z*t) id]
  have b : p*v=p*t := by nlinarith [congrArg (fun z => z*t) id]
  exact ⟨mul_left_cancel₀ (pow_ne_zero _ hp.ne') a, mul_left_cancel₀ hp.ne' b⟩

section
variable {ι : Type*} [Fintype ι] [DecidableEq ι]

/-- The full operator of two successive flips on one freshly created
golden bit. No commutation of the input and output events is assumed. -/
theorem phase_parity (P Q : Matrix ι ι ℝ) (a p : ℝ)
    (ha : a^2 = p) (hp : p+p^2=1) (pp : P*P=P) (qq : Q*Q=Q) :
    let U := a • (1-P) + p • P
    let V := p • (1-P) + a • P
    U*Q*U+V*(1-Q)*V = (p^2) • (1 : Matrix ι ι ℝ) + (p^3) • ((P-Q)*(P-Q)) := by
  intro U V
  have s : p^3 = p-p^2 := by linear_combination p*hp
  unfold U V
  simp only [Matrix.add_mul, Matrix.mul_add, Matrix.mul_smul, Matrix.smul_mul,
    Matrix.mul_sub, Matrix.sub_mul, Matrix.one_mul, Matrix.mul_one, Matrix.mul_assoc,
    pp, qq, s]
  match_scalars <;> linarith

/-- Commitment to the two physical events fixes the full linear
coefficient even when different middle operations are permitted. -/
theorem phase_control_trace (P Q R U V : Matrix ι ι ℝ) (p : ℝ)
    (h : p+p^2=1)
    (hu : U*U = p • (1-P)+(p^2) • P)
    (hv : V*V = (p^2) • (1-P)+p • P)
    (hr : trace Q = trace R) :
    trace (U*Q*U+V*(1-R)*V) =
    p^2*trace (1 : Matrix ι ι ℝ)+p^3*(trace P+trace Q-trace (P*Q)-trace (P*R)) := by
  have s : p^3 = p-p^2 := by linear_combination p*h
  rw [trace_add, trace_mul_comm _ U, trace_mul_comm _ V, ← Matrix.mul_assoc,
      ← Matrix.mul_assoc V V, hu, hv, s]
  simp only [Matrix.add_mul, Matrix.smul_mul, Matrix.mul_sub,
    Matrix.sub_mul, Matrix.one_mul, Matrix.mul_one, trace_smul, trace_add, trace_sub, smul_eq_mul, hr]
  ring

end

section
open scoped Kronecker
variable {ι κ μ ν : Type*} [Fintype ι] [DecidableEq ι]
  [Fintype κ] [DecidableEq κ] [Fintype μ] [DecidableEq μ]
  [Fintype ν] [DecidableEq ν]

/-- At an actual birth, use precisely the same fresh column in both
executions. The next frame is independent of the vertex and its cell.
A one-point fresh factor covers a slot without a new work bit. -/
theorem phase_growing_frame
    (J : Matrix ι ι ℝ) (X Y : Matrix (κ × ι) (κ × ι) ℝ)
    (j : Jᴴ*J=1) (j' : J*Jᴴ=1)
    (x : Xᴴ*X=1) (x' : X*Xᴴ=1)
    (y : Yᴴ*Y=1) (y' : Y*Yᴴ=1) :
    let D := Y*((1 : Matrix κ κ ℝ) ⊗ₖ J)*Xᴴ
    let R := (1 : Matrix μ μ ℝ) ⊗ₖ D
    Rᴴ*R=1 ∧ R*Rᴴ=1 ∧
    ∀ (h : Matrix μ ν ℝ) (v : Matrix κ ν ℝ),
      R*(h ⊗ₖ (X*(v ⊗ₖ (1 : Matrix ι ι ℝ)))) =
      (h ⊗ₖ (Y*(v ⊗ₖ (1 : Matrix ι ι ℝ))))*
        ((1 : Matrix ν ν ℝ) ⊗ₖ ((1 : Matrix ν ν ℝ) ⊗ₖ J)) := by
  intro D R
  let E := (1 : Matrix κ κ ℝ) ⊗ₖ J
  have e : Eᴴ*E=1 := by
    unfold E
    rw [conjTranspose_kronecker, conjTranspose_one, ← mul_kronecker_mul,
      Matrix.one_mul, j, one_kronecker_one]
  have e' : E*Eᴴ=1 := by
    unfold E
    rw [conjTranspose_kronecker, conjTranspose_one, ← mul_kronecker_mul,
      Matrix.one_mul, j', one_kronecker_one]
  have l : Dᴴ*D=1 := by
    change (Y*E*Xᴴ)ᴴ*(Y*E*Xᴴ)=1
    rw [conjTranspose_mul, conjTranspose_mul, conjTranspose_conjTranspose,
        Matrix.mul_assoc, Matrix.mul_assoc Eᴴ, ← Matrix.mul_assoc Yᴴ, ← Matrix.mul_assoc Yᴴ,
        y, Matrix.one_mul, ← Matrix.mul_assoc Eᴴ, e, Matrix.one_mul, x']
  have r : D*Dᴴ=1 := by
    change Y*E*Xᴴ*(Y*E*Xᴴ)ᴴ=1
    rw [conjTranspose_mul, conjTranspose_mul, conjTranspose_conjTranspose,
        Matrix.mul_assoc _ Xᴴ, ← Matrix.mul_assoc Xᴴ, x, Matrix.one_mul,
        Matrix.mul_assoc, ← Matrix.mul_assoc E, e', Matrix.one_mul, y']
  refine ⟨?_, ?_, ?_⟩
  · unfold R
    rw [conjTranspose_kronecker, conjTranspose_one, ← mul_kronecker_mul,
      Matrix.one_mul, l, one_kronecker_one]
  · unfold R
    rw [conjTranspose_kronecker, conjTranspose_one, ← mul_kronecker_mul,
      Matrix.one_mul, r, one_kronecker_one]
  · intro h v
    unfold R D
    rw [← mul_kronecker_mul, ← mul_kronecker_mul, Matrix.one_mul, Matrix.mul_one,
      Matrix.mul_assoc _ Xᴴ, ← Matrix.mul_assoc Xᴴ, x, Matrix.one_mul,
      Matrix.mul_assoc, Matrix.mul_assoc Y, ← mul_kronecker_mul, ← mul_kronecker_mul,
      Matrix.one_mul, Matrix.mul_one, Matrix.mul_one, Matrix.one_mul]

end

section
variable {τ : Type*} [DecidableEq τ] [Fintype τ]
  {ι : τ → Type*} [∀ t, Fintype (ι t)]

theorem phase_block_unit [∀ t, DecidableEq (ι t)] (J : ∀ t, Matrix (ι t) (ι t) ℝ)
    (h : ∀ t, (J t)ᴴ*J t=1) (k : ∀ t, J t*(J t)ᴴ=1) :
    (blockDiagonal' J)ᴴ*blockDiagonal' J=1 ∧
    blockDiagonal' J*(blockDiagonal' J)ᴴ=1 := by
  constructor
  · rw [blockDiagonal'_conjTranspose, ← blockDiagonal'_mul,
      show (fun t => (J t)ᴴ*J t) = 1 from funext h, blockDiagonal'_one]
  · rw [blockDiagonal'_conjTranspose, ← blockDiagonal'_mul,
      show (fun t => J t*(J t)ᴴ) = 1 from funext k, blockDiagonal'_one]

/-- The index can be (actual level, vertex). Widths are dependent.
No step maps a terminal slot back to the root. -/
theorem phase_block_transport (J : ∀ t, Matrix (ι t) (ι t) ℝ)
    (S T : Matrix (Sigma ι) (Sigma ι) ℝ)
    (step : ∀ i j, J i * S.submatrix (Sigma.mk i) (Sigma.mk j) =
       T.submatrix (Sigma.mk i) (Sigma.mk j) * J j) :
    blockDiagonal' J * S = T * blockDiagonal' J := by
  ext ⟨i, a⟩ ⟨j, b⟩
  rw [Matrix.mul_apply, Matrix.mul_apply, ← Finset.univ_sigma_univ, Finset.sum_sigma,
    Finset.sum_sigma, Fintype.sum_eq_single i, Fintype.sum_eq_single j]
  · simpa only [Matrix.mul_apply, submatrix_apply, blockDiagonal'_apply_eq] using
      congrArg (fun D => D a b) (step i j)
  · intro k h
    exact Finset.sum_eq_zero fun c _ => by rw [blockDiagonal'_apply_ne _ _ _ h, mul_zero]
  · intro k h
    exact Finset.sum_eq_zero fun c _ => by rw [blockDiagonal'_apply_ne _ _ _ h.symm, zero_mul]

end

section
variable {ι : Type*} [Fintype ι] [DecidableEq ι]

noncomputable def phaseBookPrice (A F : Matrix ι ι ℝ) (d β z : ℝ) : ℝ :=
    β⁻¹*Real.log (359*d+2*Real.exp (-β)*trace (NormedSpace.exp (β • A))) -
      Real.log (Matrix.det (1-z • F))

/-- Both terms of the price, for arbitrary heat scale, feedback fugacity
and full dimension term. No truncation of the exponential. -/
theorem phase_book_price (A F J : Matrix ι ι ℝ)
    (h : Jᴴ*J=1) (k : J*Jᴴ=1) (d β z : ℝ) :
    phaseBookPrice (J*A*Jᴴ) (J*F*Jᴴ) d β z = phaseBookPrice A F d β z := by
  let U : (Matrix ι ι ℝ)ˣ := ⟨J,Jᴴ,k,h⟩
  have ex : NormedSpace.exp (J*(β • A)*Jᴴ) =
      J*NormedSpace.exp (β • A)*Jᴴ := Matrix.exp_units_conj U (β • A)
  have heat : trace (NormedSpace.exp (β • (J*A*Jᴴ))) =
      trace (NormedSpace.exp (β • A)) := by
    rw [← Matrix.smul_mul, ← Matrix.mul_smul, ex, trace_mul_comm, ← Matrix.mul_assoc,
      h, Matrix.one_mul]
  have det : Matrix.det (1-z • (J*F*Jᴴ)) = Matrix.det (1-z • F) := by
    have eq : 1-z • (J*F*Jᴴ) = J*(1-z • F)*Jᴴ := by
      rw [Matrix.mul_sub, Matrix.mul_one, Matrix.sub_mul, k, Matrix.mul_smul, Matrix.smul_mul]
    have m := congrArg Matrix.det h
    rw [Matrix.det_mul, Matrix.det_one] at m
    rw [eq, Matrix.det_mul, Matrix.det_mul]
    calc
      _ = (Matrix.det Jᴴ*Matrix.det J)*Matrix.det (1-z • F) := by ring
      _ = _ := by rw [m, one_mul]
  unfold phaseBookPrice
  rw [heat, det]

/-- Common scene and cut. Only intertwining of the actual forward arrows
is required. This includes all hidden inputs and the terminal projection. -/
theorem phase_whole_law (J S T B C N P Q : Matrix ι ι ℝ)
    (h : Jᴴ*J=1) (k : J*Jᴴ=1) (step : J*S=T*J)
    (b : J*B=B*J) (c : J*C=C*J) (n : J*N=N*J)
    (p : J*P=P*J) (q : J*Q=Q*J) (d β z : ℝ) :
    phaseBookPrice (B+C*(T+Tᴴ+N)*C) ((Q*T*P)ᴴ*(Q*T*P)) d β z =
    phaseBookPrice (B+C*(S+Sᴴ+N)*C) ((Q*S*P)ᴴ*(Q*S*P)) d β z := by
  have adj (D E : Matrix ι ι ℝ) (e : J*D=E*J) : J*Dᴴ=Eᴴ*J := by
    have t := congrArg Matrix.conjTranspose e
    rw [conjTranspose_mul, conjTranspose_mul] at t
    calc
      _ = J*(Dᴴ*Jᴴ)*J := by rw [Matrix.mul_assoc, Matrix.mul_assoc, h, Matrix.mul_one]
      _ = _ := by rw [t, ← Matrix.mul_assoc, k, Matrix.one_mul]
  have mul (A X D E : Matrix ι ι ℝ) (l : J*A=X*J) (r : J*D=E*J) :
      J*(A*D)=(X*E)*J := by
    rw [← Matrix.mul_assoc, l, Matrix.mul_assoc, r, ← Matrix.mul_assoc]
  have sh : J*(S+Sᴴ+N)=(T+Tᴴ+N)*J := by
    rw [Matrix.mul_add, Matrix.mul_add, step, adj S T step, n, Matrix.add_mul, Matrix.add_mul]
  have arm := mul _ _ _ _ (mul _ _ _ _ q step) p
  have temp := mul _ _ _ _ (mul _ _ _ _ c sh) c
  have law := mul _ _ _ _ (adj _ _ arm) arm
  have a : J*(B+C*(S+Sᴴ+N)*C)=(B+C*(T+Tᴴ+N)*C)*J := by
    rw [Matrix.mul_add, b, temp, Matrix.add_mul]
  have cap (D E : Matrix ι ι ℝ) (e : J*D=E*J) : J*D*Jᴴ=E := by
    rw [e, Matrix.mul_assoc, k, Matrix.mul_one]
  have eq := phase_book_price (B+C*(S+Sᴴ+N)*C) ((Q*S*P)ᴴ*(Q*S*P)) J h k d β z
  rw [cap _ _ a, cap _ _ law] at eq
  exact eq

end


section

/-- The two chronological programs, with the first cell already available
at the first Y. Works both in Spin and on the full regular carrier. -/
theorem phase_eight_words {R : Type*} [Monoid R] (X Y C : R)
    (x : X^4=1) (y : Y^4=1) (cross : Y*X=X*Y*C) :
    Y^4*X^4=1 ∧ Y^3*(X^3*(Y*X))=C := by
  constructor
  · rw [x, y, one_mul]
  · rw [cross, ← mul_assoc (X^3), ← mul_assoc (X^3), ← pow_succ, x,
      one_mul, ← mul_assoc, ← pow_succ, y, one_mul]

variable {ι : Type*} [Fintype ι] [DecidableEq ι]

/-- A pair of histories (v,Vv) has its two entries exchanged by W.
The two paid output rows are kept together. No commutation of V,W
is needed for the expression. -/
theorem phase_record_effect (V W : Matrix ι ι ℝ)
    (v : Vᴴ=V) (w : Wᴴ=W) (v2 : V*V=1) (w2 : W*W=1) :
    (W*V-1)ᴴ*(W*V-1)+(W-V)ᴴ*(W-V) =
    (1+1-V*W-W*V)+(1+1-V*W-W*V) := by
  rw [conjTranspose_sub, conjTranspose_mul, conjTranspose_one,
    conjTranspose_sub, v, w, Matrix.sub_mul, Matrix.mul_sub, Matrix.one_mul,
    Matrix.mul_one, Matrix.mul_assoc V W, ← Matrix.mul_assoc W, w2, Matrix.one_mul,
    v2, Matrix.sub_mul, Matrix.mul_sub, Matrix.mul_sub, w2, v2]
  abel

/-- Both the one-occupation histories have the same mass. The
unambiguous confirmation has one additional factor (2ap)^2. -/
theorem phase_two_born (p a : ℝ) (ha : a^2=p) :
    (a*p)^2=p^3 ∧ (p*a)^2=p^3 ∧
    ((a*p)^2+(p*a)^2)*(2*a*p)^2=8*p^6 := by
  rw [← ha]
  constructor
  · ring
  constructor <;> ring

end


section

/-- A weighted trace functional of an operator vanishes on changes
of its frame. The second spectral term may use a different frame. -/
theorem phase_commutator_price {ι : Type*} [Fintype ι]
    (T H X K : Matrix ι ι ℝ) (spec : T*H=H*T) :
    trace (T*(X+(K*H-H*K))) = trace (T*X) := by
  have same : trace (T*(K*H))=trace (T*(H*K)) := by
    rw [← Matrix.mul_assoc, trace_mul_comm, ← Matrix.mul_assoc, ← spec,
      Matrix.mul_assoc]
  rw [Matrix.mul_add, Matrix.mul_sub, trace_add, trace_sub, same, sub_self, add_zero]

variable {X Y : Type*} [NormedAddCommGroup X] [NormedSpace ℝ X]
    [NormedAddCommGroup Y] [NormedSpace ℝ Y]

/-- One test already bounds the error of any source transfer. A change
of the physical lift by an internal direction w is allowed. Its actual
equation L w remains in the bound until it vanishes. -/
theorem phase_transfer_bound (A : X →L[ℝ] Y) (R : Y →L[ℝ] X)
    (L : X →L[ℝ] ℝ) (E : Y →L[ℝ] ℝ) (v : Y) (w : X)
    (right : A (R v) = v) (unit : ‖v‖ ≤ 1) (internal : A w = 0) :
    |E v| ≤ |L (R v+w)| + |L w| + ‖L - E.comp A‖*‖R‖ := by
  have hv : ‖R v‖ ≤ ‖R‖ := by
    calc
      _ ≤ ‖R‖*‖v‖ := R.le_opNorm v
      _ ≤ ‖R‖ := by simpa only [mul_one] using
        mul_le_mul_of_nonneg_left unit (norm_nonneg R)
  have h := (L - E.comp A).le_opNorm (R v)
  have k := h.trans (mul_le_mul_of_nonneg_left hv (norm_nonneg _))
  rw [ContinuousLinearMap.sub_apply, ContinuousLinearMap.comp_apply, right,
      Real.norm_eq_abs] at k
  have same : A (R v+w) = v := by rw [map_add, right, internal, add_zero]
  have base : E v = L (R v+w)-L w-(L (R v)-(E.comp A) (R v+w)) := by
    rw [ContinuousLinearMap.comp_apply, same, map_add]
    ring
  have err : |L (R v)-(E.comp A) (R v+w)| ≤ ‖L - E.comp A‖*‖R‖ := by
    rw [ContinuousLinearMap.comp_apply, same]
    exact k
  calc
    _ = |L (R v+w)-L w-(L (R v)-(E.comp A) (R v+w))| := congrArg abs base
    _ ≤ |L (R v+w)-L w| + |L (R v)-(E.comp A) (R v+w)| := abs_sub _ _
    _ ≤ _ := add_le_add (abs_sub _ _) err

open Filter Topology

/-- A positive off-shell test and vanishing physical and internal
responses exclude any sequence with vanishing error times lift norm.
No uniform lower bound on the unnormalized physical gain is used. -/
theorem phase_cannot_erase (b : ℝ) (pos : 0 < b)
    (target signal internal budget : ℕ → ℝ)
    (bound : ∀ n, target n ≤ signal n + internal n + budget n)
    (t : Tendsto target atTop (nhds b)) (s : Tendsto signal atTop (nhds 0))
    (i : Tendsto internal atTop (nhds 0)) :
    ¬ Tendsto budget atTop (nhds 0) := by
  intro e
  have u : Tendsto (fun n => signal n + internal n + budget n) atTop (nhds 0) := by
    simpa using (s.add i).add e
  exact (not_le.mpr pos) (le_of_tendsto_of_tendsto' t u bound)

end

section

/-- Every catalogue can use a different injective coding. One shift
and its reverse work on one register for all codes and both orders. -/
theorem record_comparison {S K A : Type*} [AddCommGroup A]
    (code : K → S → A) (inj : ∀ k, Function.Injective (code k))
    (k : K) (x y : S) (i r : A) :
    r+(code k x-i)-(code k y-i)=r+(code k x-code k y) ∧
    (r+(code k x-i)-(code k y-i)=r ↔ x=y) ∧
    (r+(code k y-i)-(code k x-i)=r ↔ x=y) := by
  have cut (x y : S) : r+(code k x-i)-(code k y-i)=r+(code k x-code k y) := by abel
  rw [cut, cut y x]
  simp [sub_eq_zero, (inj k).eq_iff, eq_comm]

/-- Two writes on the old role space. The relative central sign is
unchanged by arbitrary choices of the two lifts. -/
def rolePair (a b : Bool × Bool) : Bool :=
  (a.1 && b.2) != (a.2 && b.1)

theorem record_swap (a : Bool × Bool)
    (swap : rolePair a (true,false) = rolePair a (false,true))
    (nonzero : ∃ b, rolePair a b = true) :
    a = (true,true) ∧ ∀ b, rolePair a b = (b.1 != b.2) := by
  revert a
  decide

/-- Collision of a role with its changed report. Supplying just the
old bit gives a different question on precisely the changing pairs. -/
theorem record_verdict (m i c : Bool) :
    ((m != c) = (m != i) ↔ c=i) ∧ ((m != c) = false ↔ c=m) := by
  revert m i c
  decide

/-- With two occurrences of each instruction, the only nonlinear
order term turns the result into inequality of the two roles. -/
theorem record_four (a b : Bool × Bool) :
    (((a.1 || a.2) != (b.1 || b.2)) != rolePair a b) = (a != b) := by
  revert a b
  decide

/-- Remove the four row and column constants in the four-event table. -/
theorem record_cross (a b c d : Bool × Bool) :
    ((rolePair a c != rolePair a d) != (rolePair b c != rolePair b d)) =
      rolePair (a.1 != b.1,a.2 != b.2) (c.1 != d.1,c.2 != d.2) := by
  revert a b c d
  decide

end

section

variable {ι κ : Type*} [Fintype ι] [Fintype κ]

omit [Fintype κ] in
theorem record_gram (U : Matrix ι ι ℝ) (A B : Matrix ι κ ℝ)
    [DecidableEq ι] (h : Uᴴ*U=1) :
    (U*A)ᴴ*(U*B) = Aᴴ*B := by
  rw [conjTranspose_mul, Matrix.mul_assoc, ← Matrix.mul_assoc Uᴴ, h, Matrix.one_mul]

theorem record_store (K A : Matrix ι ι ℝ)
    (k : Kᴴ= -K) (a : Aᴴ=A) :
    Matrix.trace (K*A)=0 := by
  have e := Matrix.trace_conjTranspose (K*A)
  rw [conjTranspose_mul, k, a, Matrix.mul_neg, trace_neg, trace_mul_comm] at e
  simp only [star_trivial] at e
  linarith

theorem record_lift (V D : Matrix ι κ ℝ) [DecidableEq κ]
    (isom : Vᴴ*V=1) (speed : Dᴴ*V= -(Vᴴ*D)) :
    let K := D*Vᴴ-V*Dᴴ+V*(Dᴴ*V)*Vᴴ
    Kᴴ= -K ∧ K*V=D := by
  intro K
  unfold K
  constructor
  · rw [conjTranspose_add,conjTranspose_sub,conjTranspose_mul,conjTranspose_mul,
      conjTranspose_mul,conjTranspose_mul,conjTranspose_mul,conjTranspose_conjTranspose,
      conjTranspose_conjTranspose,Matrix.mul_assoc V (Dᴴ*V),speed]
    simp only [Matrix.neg_mul, Matrix.mul_neg, Matrix.mul_assoc]
    abel
  · rw [Matrix.add_mul, Matrix.sub_mul, Matrix.mul_assoc D, isom,
      Matrix.mul_one, Matrix.mul_assoc (V*(Dᴴ*V)), isom, Matrix.mul_one, Matrix.mul_assoc]
    abel

/-- On the ordinary block of the old names the central sign is the
identity. On the other block it is minus the identity. -/
theorem record_centre {ι : Type*} [Fintype ι] [DecidableEq ι]
    (Z : Matrix ι ι ℝ) (h : Z*Z=1) :
    Z*(1+Z)=1+Z ∧ Z*(1-Z)=-(1-Z) ∧ (1-Z)*(1+Z)=0 := by
  rw [Matrix.mul_add, Matrix.mul_one,h, Matrix.mul_sub, Matrix.mul_one,h,
    Matrix.sub_mul,Matrix.one_mul,Matrix.mul_add,Matrix.mul_one,h]
  simp [add_comm,sub_eq_add_neg]

variable [DecidableEq ι]

/-- Both price terms and the full count of harmonic modes are kept
when the class of completions is transported in both directions. -/
theorem record_price_set
    (J B C N P Q : Matrix ι ι ℝ)
    (h : Jᴴ*J=1) (k : J*Jᴴ=1)
    (b : J*B=B*J) (c : J*C=C*J) (n : J*N=N*J)
    (p : J*P=P*J) (q : J*Q=Q*J)
    (d β z : ℝ) (F G : Set (Matrix ι ι ℝ))
    (go : ∀ S ∈ F, ∃ T ∈ G, J*S=T*J)
    (back : ∀ T ∈ G, ∃ S ∈ F, J*S=T*J) :
    let cost := fun U : Matrix ι ι ℝ =>
      phaseBookPrice (B+C*(U+Uᴴ+N)*C) ((Q*U*P)ᴴ*(Q*U*P)) d β z
    cost '' F = cost '' G := by
  intro cost
  ext v
  constructor
  · rintro ⟨S,s,rfl⟩
    obtain ⟨T,t,r⟩ := go S s
    exact ⟨T,t,phase_whole_law J S T B C N P Q h k r b c n p q d β z⟩
  · rintro ⟨T,t,rfl⟩
    obtain ⟨S,s,r⟩ := back T t
    exact ⟨S,s,(phase_whole_law J S T B C N P Q h k r b c n p q d β z).symm⟩

end

section

/-- The derivative of an internal conjugation cancels the field part.
A nonzero test cannot be transferred through a stationary completion. -/
theorem record_field_zero {X : Type*} [NormedAddCommGroup X] [NormedSpace ℝ X]
    (ell : X →L[ℝ] ℝ) (u k : X) (joint : ell (u+k)=0) (internal : ell k=0) :
    ell u=0 := by
  simpa only [map_add,internal,add_zero] using joint


/-- An identity on all joint probes cannot be rescued by a hidden
row at its own stationarity when that identity kills the active test. -/
theorem record_residual {X Y : Type*}
    [NormedAddCommGroup X] [NormedSpace ℝ X]
    [NormedAddCommGroup Y] [NormedSpace ℝ Y]
    (A : X →L[ℝ] Y) (R : Y →L[ℝ] X) (ell : X →L[ℝ] ℝ) (E : Y →L[ℝ] ℝ)
    (v : Y) (k : X) (hv : ‖v‖ ≤ 1) (right : A (R v) = v)
    (joint : ell (R v+k)=0) (internal : ell k=0) :
    |E v| ≤ ‖R‖ * ‖ell - E.comp A‖ := by
  have zero := record_field_zero ell (R v) k joint internal
  have est := (ell - E.comp A).le_opNorm (R v)
  rw [ContinuousLinearMap.sub_apply,ContinuousLinearMap.comp_apply,zero,right,
      zero_sub,norm_neg,Real.norm_eq_abs] at est
  rw [mul_comm]
  exact est.trans (mul_le_mul_of_nonneg_left
    ((R.le_opNorm v).trans ((mul_le_of_le_one_right (norm_nonneg R) hv))) (norm_nonneg _))

end

section

/-- A single saved record, with every sector (including failure).
The value on each old sector is by hypothesis independent of a fresh
coordinate. The resulting whole operator is independent of it. -/
theorem record_only {α κ ι : Type*} [Fintype κ] [DecidableEq κ] [Fintype ι]
    (V : α → Matrix κ κ ℝ) (P : ι → Matrix κ κ ℝ)
    (whole : ∑ m, P m = 1)
    (read : ∀ x y m, V x * P m = V y * P m) :
    ∀ x y, V x = V y := by
  intro x y
  have s := Finset.sum_congr (s₁:=Finset.univ) (s₂:=Finset.univ)
    (f:=fun m => V x*P m) (g:=fun m => V y*P m) rfl (fun m _ => read x y m)
  rw [← Matrix.mul_sum, ← Matrix.mul_sum, whole, Matrix.mul_one, Matrix.mul_one] at s
  exact s

/-- Of two queries independent on all pairs, one reads the stored
answer and the other compares the sign with a fresh independent mask.
On the diagonal no test of this pair can tell them apart. -/
theorem record_diagonal {α : Type*} (u : α → Bool) (C : α → α → Bool)
    (on : ∀ m, C m m=u m)
    (test : ∀ m i, (u m != C m i) = (u m != u i)) :
    (∀ m i, C m i=u i) ∧ (∀ m, (u m != C m m)=false) := by
  exact ⟨fun m i => (record_verdict (u m) (u i) (C m i)).1.mp (test m i),
         fun m => (record_verdict (u m) (u m) (C m m)).2.mpr (on m)⟩

/-- The known nonvacuum solution tests the ratio of the two gains.
This does not need any lower bound on their common magnitude. -/
theorem record_calibration (x y : ℝ) (p : 0<x+y) :
    (2*x/(x+y)+49*(2*y/(x+y))=50) ↔ x=y := by
  have nz := ne_of_gt p
  constructor
  · intro h
    field_simp at h
    linarith
  · intro h
    field_simp
    linarith

end

section

/-- The same bit, written twice. Even when the calibration of each
record is arbitrary, the two calibrations must agree and the mixed
difference vanishes on every pair of live settings. -/
theorem record_exact_pair {ι : Type*} (f g : Bool → ι → Bool)
    (exactRead : ∀ i b t, (f b i != g t i) = (b != t)) :
    ∃ d : ι → Bool, ∀ i b, f b i = (b != d i) ∧ g b i = (b != d i) := by
  have step : ∀ x y z w : Bool, (x != z) = false → (x != w) = true →
      (y != z) = true → (y != w) = false →
      (x = (false != x) ∧ z = (false != x)) ∧
      (y = (true != x) ∧ w = (true != x)) := by decide
  refine ⟨f false, ?_⟩
  intro i b
  have e := step _ _ _ _ (exactRead i false false) (exactRead i false true)
    (exactRead i true false) (exactRead i true true)
  cases b
  · exact e.1
  · exact e.2

/-- The obstruction uses every possible pair of Y settings on the
same recorded sector. It does not depend on which calibration is used. -/
theorem record_no_mixed {ι : Type*} (d : ι → Bool) (b : Bool) (i j : ι) :
    ((b != d i) != (b != d j)) = (d i != d j) := by
  cases b <;> cases d i <;> cases d j <;> decide

/-- In a general group a relative Y pulse has the ratio of the two
commutators. In the two-valued centre this is the mixed comparison. -/
theorem record_relative {G : Type*} [Group G] (X Y V C D : G)
    (cy : ∀ a, C*a=a*C)
    (y : Y*X=X*Y*C) (v : V*X=X*V*D) :
    (Y⁻¹*V)*X = X*(Y⁻¹*V)*(C⁻¹*D) := by
  have e : Y⁻¹*X = X*Y⁻¹*C⁻¹ := by
    apply mul_left_cancel (a := Y)
    rw [← mul_assoc, mul_inv_cancel, one_mul, ← mul_assoc, ← mul_assoc,
      y, mul_assoc X Y C, ← cy Y]
    simp [mul_assoc]
  have w : C⁻¹*V = V*C⁻¹ := (show Commute C V from cy V).inv_left
  rw [mul_assoc, v, ← mul_assoc, ← mul_assoc, e, mul_assoc (X*Y⁻¹) C⁻¹ V, w]
  simp only [mul_assoc]

/-- For *any* neutral prefix the new spatial operation is independent
of the first bit. The proof moves the relative pulse through the word
without asking for commutation of the individual X and Y. -/
theorem record_prefix {G κ : Type*} [Group G] (D : G)
    (op : Bool → κ → G) (c : κ → G) (cent : ∀ i a, c i*a=a*c i)
    (pass : ∀ b i, D*op b i = op b i*(D*c i))
    (w : List κ) (b : Bool) :
    (w.map (op b)).prod⁻¹ * D * (w.map (op b)).prod =
      D * (w.map c).prod := by
  suffices eq : D*(w.map (op b)).prod =
      (w.map (op b)).prod*(D*(w.map c).prod) by
    rw [mul_assoc, eq, inv_mul_cancel_left]
  induction w with
  | nil => simp
  | cons i w ih =>
    simp only [List.map_cons, List.prod_cons]
    rw [← mul_assoc, pass, mul_assoc, mul_assoc, cent, ← mul_assoc D,
      ih, cent i (w.map c).prod]
    simp only [mul_assoc]

/-- A genuine difference in two orderings. No inverses outside the
charged commands, no waiting, and a neutral grouped reference. -/
theorem record_short_word {R : Type*} [Monoid R] (X Y Z T : R)
    (xx : X*X=Z) (yy : Y*Y=Z) (zz : Z*Z=1)
    (sw : X*Y=Y*X*T) (ct : T*X=X*T) :
    Y*Y*(X*X) = 1 ∧ Y*X*(Y*X) = T := by
  constructor
  · rw [xx, yy, zz]
  · rw [mul_assoc, ← mul_assoc X Y X, sw, mul_assoc (Y*X) T X, ct,
      ← mul_assoc (Y*X) X T, mul_assoc Y X X, xx, ← mul_assoc,
      ← mul_assoc Y Y Z, yy, zz, one_mul]

end

section

/-- Isolate one live setting in a comparison with a single earlier
Y. The later Y string H may depend arbitrarily on the setting, but
not on the work bit. All products here are on the full old register. -/
theorem record_crossing {G : Type*} [Group G] (A T B B' H H' z z' : G)
    (ref : H*T*B*A=z) (actual : H'*T*B'*A=z') (comm : ∀ u, Commute z u) :
    (B*A)⁻¹*B'*A = (H*H'⁻¹)*(z⁻¹*z') := by
  have e : (B*A)⁻¹*B'*A = z⁻¹*(H*H'⁻¹)*z' := by
    rw [← ref, ← actual]
    simp [mul_assoc]
  rw [e, (comm _).inv_left, mul_assoc]

/-- The case of arbitrary independently distinguished histories, with
any number of crossings. Only one letter has changed from B to B'. -/
theorem record_one_change {G : Type*} [Group G] (A B B' H z z' : G)
    (ref : H*B*A=z) (actual : H*B'*A=z') :
    (B*A)⁻¹*B'*A = z⁻¹*z' := by
  rw [← ref, ← actual]
  simp [mul_assoc]

/-- After the last X the neutral prefix can depend on b only through
the central result. No assumption about the individual late pulses. -/
theorem record_late {G : Type*} [Group G] (A B B' H z : G)
    (ref : H*B*A=z) (comm : ∀ u, Commute z u) :
    (B*A)⁻¹*B'*A = H*B'*B⁻¹*H⁻¹ := by
  have e : (B*A)⁻¹*B'*A = z⁻¹*(H*B'*B⁻¹*H⁻¹)*z := by
    rw [← ref]
    simp [mul_assoc]
  rw [e, (comm _).inv_left, mul_assoc, inv_mul_cancel, mul_one]

end

section

/-- Classify all binary profiles on three sharp questions, up to a
global sign. Scoring uses two different positive weights. -/
noncomputable def recordScore (u v : ℝ) (a b c : Bool) : ℝ :=
  (if a=c then v else 0)+(if b=c then u else 0)

theorem record_weight {u v : ℝ} (vpos : 0<v) (vu : v<u)
    (a b c d : Bool) :
    ((if a then v else 0)+(if b then u else 0) =
     (if c then v else 0)+(if d then u else 0)) ↔ (a=c ∧ b=d) := by
  cases a <;> cases b <;> cases c <;> cases d <;> simp <;> linarith

/-- The sign in one row may be complemented freely. Every other
change affects the spatial coefficient. -/
theorem record_score_iff {u v : ℝ} (vpos : 0<v) (vu : v<u)
    (a b c d e f : Bool) :
    recordScore u v a b c = recordScore u v d e f ↔
      ((a != d)=(c != f) ∧ (b != e)=(c != f)) := by
  have x : ∀ a b c d e f : Bool,
      ((a == c)=(d == f) ∧ (b == c)=(e == f)) ↔
        ((a != d)=(c != f) ∧ (b != e)=(c != f)) := by decide
  rw [← x, ← record_weight vpos vu]
  simp only [recordScore, beq_iff_eq]

/-- In the three-reference order test every row has exactly one zero.
A bit that changes the answer on the actual input has to change the role. -/
def hasOneZero (a b c : Bool) : Prop :=
    ((a=false ∧ b=true ∧ c=true) ∨ (b=false ∧ a=true ∧ c=true) ∨
     (c=false ∧ a=true ∧ b=true))

theorem record_changed_role {u v : ℝ} (vpos : 0<v) (vu : v<u)
    (a b c d e f : Bool) (x : hasOneZero a b c) (y : hasOneZero d e f)
    (h : (a,b,c) ≠ (d,e,f)) :
    recordScore u v a b c ≠ recordScore u v d e f := by
  have g : ∀ a b c d e f : Bool, hasOneZero a b c → hasOneZero d e f →
       ((a != d)=(c != f) ∧ (b != e)=(c != f)) → (a,b,c)=(d,e,f) := by
    unfold hasOneZero
    decide
  exact fun z => h (g _ _ _ _ _ _ x y ((record_score_iff vpos vu _ _ _ _ _ _).mp z))

/-- A repeated order test of three values determines the labels in
the projective plane. Both ends must lift the very same role. -/
theorem record_label (x y : Bool × Bool)
    (hx : x ≠ (false,false)) (hy : y ≠ (false,false)) :
    rolePair x y = false ↔ x=y := by
  revert x y
  decide

/-- The two independent choices of the other role need not be
permutations and need not agree. The real first record has all
eight, ten and twelve directions. -/
theorem record_no_cancellation {u v a b c d e f : ℝ} (vpos : 0<v) (vu : v<u)
    (h0 : a ≤ v) (h1 : d ≤ v) (h2 : b=0 ∨ b=u) (h3 : e=0 ∨ e=u)
    (h4 : v ≤ c) (h5 : v ≤ f) :
    0 < 8*(u-a)*(u-d)+10*(v-b)*(v-e)+12*c*f := by
  have lo : (u-v)*(u-v) ≤ (u-a)*(u-d) := by
    exact mul_le_mul (by linarith) (by linarith) (by linarith) (by linarith)
  have mid : -(u-v)*v ≤ (v-b)*(v-e) := by
    rcases h2 with rfl|rfl <;> rcases h3 with rfl|rfl <;> nlinarith
  have hi : v*v ≤ c*f := mul_le_mul h4 h5 vpos.le (by linarith)
  nlinarith [sq_nonneg (8*(u-v)-5*v),sq_pos_of_pos vpos]

theorem record_gain {a b c : ℝ} :
    0 < (8*a^2+10*b^2+12*c^2)/13 ↔ (a≠0 ∨ b≠0 ∨ c≠0) := by
  constructor
  · intro p
    by_contra! k
    rcases k with ⟨rfl,rfl,rfl⟩
    norm_num at p
  · rintro (h|h|h) <;> nlinarith [sq_pos_of_ne_zero h,sq_nonneg a,sq_nonneg b,sq_nonneg c]

/-- Two neutral and two active slots remain on the same clock. -/
theorem record_first_live {G : Type*} [Group G] (A B C D z : G)
    (actual : D*C*B*A=z) :
    A⁻¹*A=1 ∧ C*B*A=D⁻¹*z ∧ C*C⁻¹=1 := by
  rw [← actual]
  simp [mul_assoc]

end

section

/-- Central freedom on one row with an actual change of the bit.
There is exactly one way the two weighted answers can agree. -/
theorem record_flat_iff {u v : ℝ} (vpos : 0<v) (vu : v<u)
    (a b c d e f : Bool) (live : (a≠d ∨ b≠e ∨ c≠f)) :
    recordScore u v a b c = recordScore u v d e f ↔ (a≠d ∧ b≠e ∧ c≠f) := by
  have t : ∀ a b c d e f : Bool, (a≠d ∨ b≠e ∨ c≠f) →
      (((a != d)=(c != f) ∧ (b != e)=(c != f)) ↔ (a≠d ∧ b≠e ∧ c≠f)) := by decide
  exact (record_score_iff vpos vu _ _ _ _ _ _).trans (t _ _ _ _ _ _ live)

/-- A fixed univariate price rescales both probes by one factor.
Even with the common frame probe fulfilled, one wrong ratio cannot pass. -/
theorem record_both_weights (x y e j : ℝ) (p : 0<x+y) (ep : 0<e) (jp : 0<j) :
    (2*x/(x+y)*(6*e*j)=6*e*j ∧ 2*y/(x+y)*(6*e*j)=6*e*j) ↔ x=y := by
  have hv : 0<6*e*j := by positivity
  constructor
  · intro h
    have k : 2*x/(x+y)=1 := mul_right_cancel₀ hv.ne' (h.1.trans (one_mul _).symm)
    have a := (div_eq_iff p.ne').mp k
    linarith
  · rintro rfl
    have a : 2*x/(x+x)=1 := (div_eq_iff p.ne').mpr (by ring)
    simp [a]

end

section

set_option maxHeartbeats 2500000 in
set_option synthInstance.maxSize 4000 in
/-- Three distinct live references span the projective plane by
their pair differences. Thus the role, and only the role, matters
for whether a bit has a spatially varying effect. -/
theorem record_span (a b x y z : Bool × Bool)
    (xy : x ≠ y) (xz : x ≠ z) (yz : y ≠ z) :
    (((rolePair a x != rolePair b x) = (rolePair a y != rolePair b y)) ∧
     ((rolePair a x != rolePair b x) = (rolePair a z != rolePair b z))) ↔
       a=b := by
  revert a b x y z
  decide

end

section

/-- Eight actual actions. U,L are from the first side. P is the
first or the third query. Y is the second or the fourth, always live.
The central displacement depends on a product of three signs. -/
theorem record_eight {G : Type*} [Group G] (U L P Y R T : G)
    (first : U⁻¹*P*U=P*T) (second : L*P*L=P*R)
    (central : ∀ g, Commute R g) :
    Y*(L*P*L)*Y*(U⁻¹*P*U) = (Y*P)*(Y*P)*(R*T) := by
  rw [first, second, ← mul_assoc, ← mul_assoc, mul_assoc (Y*P) R Y,
      (central Y).eq, ← mul_assoc, mul_assoc (Y*P*Y) R P,
      (central P).eq]
  simp only [mul_assoc]

/-- If the first and third query are the same sharp action, the
calibrated truth table on a constant pair leaves exactly the two
projective choices for that query on every changed label. -/
theorem record_choice (m i p : Bool × Bool)
    (a : m ≠ (false,false)) (b : i ≠ (false,false))
    (c : p ≠ (false,false)) (h : m≠i) :
    ((rolePair m p != rolePair i p) = true ↔ p=m ∨ p=i) := by
  revert m i p
  decide

/-- Neither common orientation changes nor an unequal choice by a
ruler can turn one nonzero signed pair into a zero of this single row. -/
theorem record_signed {u v : ℝ} (vpos : 0<v) (vu : v<u) (x y : ℝ)
    (a : x=1 ∨ x= -1) (b : y=1 ∨ y= -1) :
    0 < |x*u+y*v| := by
  apply lt_of_lt_of_le (show 0 < u-v by linarith)
  rcases a with rfl | rfl <;> rcases b with rfl | rfl <;>
    first | exact le_trans (by linarith) (le_abs_self _) |
      exact le_trans (by linarith) (neg_le_abs _)

end

section

/-- The correctness field of VerificationContract, with arbitrary line
and catalogue. A single saved object cannot equal both other references.
No restriction on the size of the state or record type is needed. -/
theorem record_one_object {State Record Line Catalogue : Type*}
    [DecidableEq State] (write : State → Record)
    (compare : Line → Catalogue → Record → Record → Bool)
    (correct : ∀ l c x y, compare l c (write x) (write y) = decide (x ≠ y))
    (l : Line) (c : Catalogue) (m x i j : State)
    (changed : x ≠ m) (mi : m ≠ i) (mj : m ≠ j) (ij : i ≠ j) :
    let h := fun r => compare l c (write m) (write r) != compare l c (write x) (write r)
    h m = true ∧ (h i = false ∨ h j = false) := by
  dsimp
  by_cases e : x = i
  · subst x
    simp [correct, changed, mi, mj, ij]
  · simp [correct, changed, mi, e]

/-- The output of the eight movements is the true comparison with a
single subject. Both implementations have that property on every
constant pair of arguments. -/
theorem record_one_test (m i u t : Bool × Bool)
    (a : t=m ∨ t=i) :
    (rolePair (m.1 != i.1,m.2 != i.2) t !=
      rolePair (u.1 != m.1,u.2 != m.2) i) = rolePair u i := by
  revert m i u t
  decide

/-- Two probes of the same strength A in the target. The mismatch is
bounded from below independently of a common choice of units x. -/
theorem record_one_scale (A r x : ℝ) (p : 0 ≤ r) :
    (1-r)*A ≤ |r*x-A|+r*|x-A| := by
  have e := mul_le_mul_of_nonneg_left (le_abs_self (x-A)) p
  linarith [neg_le_abs (r*x-A)]

/-- The respective absolute contributions of the two other pairs
cannot change the preferred division of the three zones. -/
theorem record_one_min (u v w δ : ℝ) (p : 0<u)
    (a : u+δ<v) (b : u+δ<w) (d : 0<δ)
    (i j k : Bool)
    (cost : (if i=j then u else 0)+(if i=k then v else 0)+
      (if j=k then w else 0) ≤ u+δ) : i=j ∧ i≠k := by
  cases i <;> cases j <;> cases k <;> simp_all <;> linarith

/-- Once m is specified, the canonical upward signs give the negative
of the four-movement difference before squaring. -/
theorem record_one_lift (m l : Fin 3) (h : m ≠ l) (u v : ℝ) :
    let e := fun i : Fin 3 => if m.val < 2 ∧ i.val+m.val = 1 then (-1:ℝ) else 1
    let a := fun i : Fin 3 => if i=0 then u else if i=1 then v else 0
    let r := 3-m.val-l.val
    (if r=0 ∨ r=2 then e 0*v else 0)+(if r=1 ∨ r=2 then e 1*u else 0) =
      a l-a m := by
  fin_cases m <;> fin_cases l <;> first | exact (h rfl).elim | (norm_num <;> ring)

end

section

/-- A two-subject equality can recover a temporal bit for every
reference. This is exactly the obstruction that a third live value
removes, independently of which representation carries the bit. -/
theorem record_binary (m i s : Bool) :
    ((m != s) != i) = (s != (m != i)) := by
  cases m <;> cases i <;> cases s <;> decide

/-- A single, reversible comparison with three (or any number of)
actual subjects. The relative group element is the physical record.
Identity is tested at the receiving end in either order. -/
theorem record_displacement {S G : Type*} [Group G]
    (code : S → G) (inj : Function.Injective code) (x y : S) :
    ((code y)⁻¹ * code x = 1 ↔ x=y) ∧
    ((code x)⁻¹ * code y = 1 ↔ x=y) := by
  simp [inv_mul_eq_one,inj.eq_iff,eq_comm]

/-- The same true question is asked immediately on both sides of W.
The following frame works for all its values, including states of the
old work that were not used in the experiment. -/
theorem record_between {G : Type*} [Group G] (V W Y D : G)
    (a : Commute V Y) (b : Commute W Y) :
    (V*W⁻¹)*Y = Y*(V*W⁻¹) ∧
    (Y*W*Y⁻¹ = W) ∧ (D*(V*W⁻¹)*D⁻¹)*(D*W)=D*V := by
  refine ⟨(a.mul_left b.inv_left).eq, ?_, ?_⟩
  · rw [← b.eq, mul_assoc, mul_inv_cancel, mul_one]
  · simp [mul_assoc]

variable {ι : Type*} [Fintype ι] [DecidableEq ι]
/-- The reader sees the two ordinary births. Its click belongs entirely
to the opposite histories even when the old output label was hidden. -/
theorem record_coin (A X Y : Matrix ι ι ℝ) (h : Aᴴ*A=1) :
    let U := X+A*Y
    let D := X+Y-U
    Dᴴ*D = Yᴴ*(1+1-A-Aᴴ)*Y := by
  dsimp
  rw [add_sub_add_left_eq_sub, conjTranspose_sub, conjTranspose_mul,
      sub_mul, mul_sub, mul_sub]
  simp only [sub_mul, add_mul, mul_add, mul_sub, Matrix.one_mul,
    Matrix.mul_one, Matrix.mul_assoc, ← Matrix.mul_assoc Aᴴ A, h]
  abel

end

section

/-- A decoder that is correct for any common old name, without being
given that name, induces a symmetric test of the relative displacement. -/
theorem record_old_name {G S : Type*} [Group G] (u : S → G) (f : S → Bool)
    (read : G → G → Bool)
    (ok : ∀ g x y, read (g*u x) (g*u y) = (f x != f y)) (x y : S) :
    read 1 ((u x)⁻¹*u y) = (f x != f y) ∧
    read 1 (((u x)⁻¹*u y)⁻¹) = (f x != f y) := by
  have a := ok (u x)⁻¹ x y
  have b := ok (u y)⁻¹ y x
  rw [inv_mul_cancel] at a b
  rw [_root_.mul_inv_rev, inv_inv]
  refine ⟨a, ?_⟩
  rw [b]
  cases f x <;> cases f y <;> decide

/-- Each noncentral fibre of Q8 consists of a pair of inverses. The
unknown initial name therefore forbids using their orientation to
resolve two different relative verdicts. -/
theorem record_opposite {G V S : Type*} [Group G] [AddCommGroup V]
    (u : S → G) (f : S → Bool) (r : S → V) (π : G → V)
    (pair : ∀ x y, π ((u x)⁻¹*u y) = r y-r x)
    (lift : ∀ a b, π a = π b → π a ≠ 0 → b=a ∨ b=a⁻¹)
    (read : G → G → Bool)
    (ok : ∀ g x y, read (g*u x) (g*u y) = (f x != f y))
    (x y a b : S) (same : r y-r x=r b-r a)
    (nz : r y-r x ≠ 0) : (f x != f y) = (f a != f b) := by
  have h := record_old_name u f read ok x y
  have k := record_old_name u f read ok a b
  have j := lift ((u x)⁻¹*u y) ((u a)⁻¹*u b)
    (by rw [pair, pair, same]) (by rw [pair]; exact nz)
  rcases j with j|j
  · rw [← k.1, j, h.1]
  · rw [← k.1, j, h.2]

/-- The input is only a nonconstant change of the verdict over the
references. Every role then coincides, without a prescribed sign code
or a prescribed decoder. -/
theorem record_all_roles {I V : Type*} [AddCommGroup V]
    (f : Bool → I → Bool) (r : Bool → I → V)
    (diff : ∀ i j, r true i-r false i = r true j-r false j)
    (test : ∀ s i t j a k b l,
      r t j-r s i=r b l-r a k → r t j-r s i≠0 →
      (f s i != f t j)=(f a k != f b l))
    (mix : ∃ i j, (f false i != f true i) ≠ (f false j != f true j)) :
    ∀ s i j, r s i = r false j := by
  obtain ⟨x,y,e⟩ := mix
  have zero : r true x-r false x=0 := by
    by_contra h
    exact e (test false x true x false y true y (diff x y) h)
  have col (i : I) : r true i=r false i := sub_eq_zero.mp ((diff i x).trans zero)
  have cross (a b c d : Bool) : (a != b) = (c != d) → (a != c) = (b != d) := by
    cases a <;> cases b <;> cases c <;> cases d <;> decide
  have row (i j : I) (d : (f false i != f true i) ≠ (f false j != f true j)) :
      r false i = r false j := by
    by_contra n
    have h := test false i false j true i true j (by rw [col i,col j])
      (sub_ne_zero.mpr (Ne.symm n))
    exact d (cross _ _ _ _ h)
  have base (i : I) : r false i=r false x := by
    by_cases h : (f false i != f true i) = (f false x != f true x)
    · exact (row i y (by rw [h]; exact e)).trans (row x y e).symm
    · exact row i x h
  intro s i j
  cases s
  · exact (base i).trans (base j).symm
  · exact (col i).trans ((base i).trans (base j).symm)

end

section

/-- An effect with no false equality induces the same response on every
wrong shift. A single square with three wrong corners rules out a nontrivial
stabilizer of the two coherent components. No second readout is assumed. -/
theorem recheck_one_confirmation
    {G V I O : Type*} [Group G] [AddCommGroup V]
    (z : G) (π : G → V) (d : Bool → I → G) (bad : Bool → I → Bool)
    (r L : G → O)
    (powers : ∀ x : G, x ≠ 1 → x = z ∨ x*x = z)
    (lift : ∀ x y : G, π x = π y → x = y ∨ x = y*z)
    (corner : ∀ i j, π (d true i * (d true j)⁻¹ * d false j) = π (d false i))
    (diff : ∀ i j, π (d true i) - π (d false i) = π (d true j) - π (d false j))
    (zero : ∀ s i, bad s i = true → ∀ g, r (g * d s i) = L g)
    (hit : ∀ s i, bad s i = false → ∃ g, r (g * d s i) ≠ L g)
    (m l : I) (ok : bad false m = false) (flip : bad true m = true)
    (away : bad false l = true) (other : bad true l = true)
    (cover : ∀ i, bad false i = true ∨ bad true i = true) :
    ∃ u : G, ∀ s i, d s i = if bad s i then u else u*z := by
  have single (s t : Bool) (i j : I) (h : bad s i = true) (k : bad t j = true) :
      d s i = d t j := by
    by_contra n
    let q := (d s i)⁻¹ * d t j
    have nz : q ≠ 1 := fun e => n (inv_mul_eq_one.mp e)
    have stab (g : G) : r (g*q) = r g := by
      have a := (zero t j k (g * (d s i)⁻¹)).trans (zero s i h (g * (d s i)⁻¹)).symm
      simpa only [q, mul_assoc, inv_mul_cancel, mul_one] using a
    have central (g : G) : r (g*z) = r g := by
      rcases powers q nz with u|u
      · rw [← u, stab]
      · rw [← u, ← mul_assoc, stab, stab]
    obtain ⟨g,e⟩ := hit false m ok
    have a : r (g * (d true m * (d true l)⁻¹ * d false l)) = L g := by
      rw [← mul_assoc, zero false l away]
      rw [← zero true l other, mul_assoc, mul_assoc, inv_mul_cancel, mul_one]
      exact zero true m flip g
    rcases lift _ _ (corner m l) with v|v
    · exact e (v ▸ a)
    · rw [v, ← mul_assoc, central] at a
      exact e a
  let u := d true m
  have common : ∀ i, π (d true i) = π (d false i) := by
    intro i
    apply sub_eq_zero.mp
    rw [diff i l, single true false l l other away, sub_self]
  have roles (s i) : π (d s i) = π u := by
    have same (t : Bool) : π (d s i) = π (d t i) := by
      cases s <;> cases t <;> simp only [common]
    rcases cover i with h|h
    · rw [same false, single false true i m h flip]
    · rw [same true, single true true i m h flip]
  refine ⟨u, fun s i => ?_⟩
  cases b : bad s i with
  | true => exact single s true i m b flip
  | false =>
    obtain ⟨g,n⟩ := hit s i b
    rcases lift _ _ (roles s i) with h|h
    · rw [h] at n
      exact False.elim (n (zero true m flip g))
    · exact h

/-- The internal reference can itself travel. Cancellation of the
common factor leaves one sign on an arbitrary pair of verdicts. -/
theorem recheck_joint {G : Type*} [Group G] (z V U c : G)
    (sq : z*z = 1) (central : ∀ g, g*z = z*g)
    (x y : Bool) :
    (V*c*(if x then z else 1)) * (U*c*(if y then z else 1))⁻¹ =
    V*U⁻¹*(if x != y then z else 1) := by
  have inv : z⁻¹=z := inv_eq_of_mul_eq_one_right sq
  have cancel (v u d : G) : v*d*(u*d)⁻¹ = v*u⁻¹ := by
    rw [_root_.mul_inv_rev, ← mul_assoc, mul_inv_cancel_right]
  have step : V*c*z*(U*c)⁻¹ = V*U⁻¹*z := by
    rw [mul_assoc (V*c) z, ← central, ← mul_assoc, cancel]
  cases x <;> cases y
  · change V*c*1*(U*c*1)⁻¹ = V*U⁻¹*1
    rw [mul_one, mul_one, mul_one, cancel]
  · change V*c*1*(U*c*z)⁻¹ = V*U⁻¹*z
    rw [mul_one, _root_.mul_inv_rev, inv, ← mul_assoc, step]
  · change V*c*z*(U*c*1)⁻¹ = V*U⁻¹*z
    rw [mul_one, step]
  · change V*c*z*(U*c*z)⁻¹ = V*U⁻¹*1
    rw [cancel, cancel, mul_one]

end

section

/-- Two distinct nontrivial zone factors have zero joint support
at the input. Any intertwining history, including returns, has zero
projection on a sector which would require both of them. -/
theorem recheck_invisible {A B : Type*} [Semiring A] [Semiring B]
    {M : Type*} [AddCommMonoid M] [Module A M] [Module Bᵐᵒᵖ M]
    [SMulCommClass A Bᵐᵒᵖ M]
    (r s : Bᵐᵒᵖ) (u v : A) (X : M)
    (disjoint : s*r=0) (first : u • X = r • X) (second : v • X = s • X) :
    u • (v • X) = 0 := by
  rw [second, smul_comm u, first, ← mul_smul, disjoint, zero_smul]

end

section

/-- The commutator is the same, even when the order of these calls
is controlled by the state of earlier cells. The adjoint reads
backwards, so this is written chronologically in the name group. -/
theorem recheck_orders {G : Type*} [Group G] (x y z : G)
    (x4 : x^4 = 1) (y4 : y^4 = 1) (relation : y*x = x*y*z)
    (yy : y^2*x = x*y^2) (zy : z*y = y*z) :
    x^3*y*x*y^3 = z ∧ x^3*y^3*x*y = z := by
  have mid : x^3*y*x = y*z := by
    rw [mul_assoc, relation, ← mul_assoc, ← mul_assoc, ← pow_succ, x4, one_mul]
  have commute : Commute z y := zy
  constructor
  · rw [mid, mul_assoc, (commute.pow_right 3).eq, ← mul_assoc, ← pow_succ', y4, one_mul]
  · rw [show y^3 = y*y^2 from pow_succ' y 2, mul_assoc (x^3) (y*y^2) x,
        mul_assoc y, yy, ← mul_assoc y x, ← mul_assoc (x^3), ← mul_assoc, mid,
        mul_assoc y z, (commute.pow_right 2).eq, ← mul_assoc, ← pow_succ',
        mul_assoc, zy, ← mul_assoc, ← pow_succ, y4, one_mul]

/-- Both nondegenerate field equations can be separated on explicit
expanding solutions before making any choice of finite approximation. -/
theorem recheck_two_solutions (t : ℝ) (ht : 0 < t) :
    1/(3*t^2) = (3/2:ℝ)*(1+7^2)/(15^2*t^2) ∧
    1/(3*t^2) - (1+2*7^2)/(15^2*t^2) = -8/(75*t^2) ∧
    1/(3*t^2) = (1+2*11^2)/(27^2*t^2) ∧
    1/(3*t^2) - (3/2:ℝ)*(1+11^2)/(27^2*t^2) = 20/(243*t^2) ∧
    1/(3*t^2) - (4+5*7^2)/(3*15^2*t^2) = -8/(225*t^2) ∧
    1/(3*t^2) = (4+5*3^2)/(3*7^2*t^2) ∧
    1/(3*t^2) - (3/2:ℝ)*(1+3^2)/(7^2*t^2) = 4/(147*t^2) := by
  have ne : t ≠ 0 := ne_of_gt ht
  refine ⟨?_, ?_, ?_, ?_, ?_, ?_, ?_⟩ <;> field_simp <;> ring

end

section

/-- Correctness of the first comparison is expressed by a fixed match
representative per retained mark. Only the ordinary change at the same
mark is checked by the two readers. No other pair of verdicts is given. -/
theorem recheck_nominal {G V : Type*} [Group G] [AddCommGroup V]
    (z : G) (π : G → V)
    (τ : Fin 3 → Fin 3) (fixed : ∀ m, τ m ≠ m)
    (d : Bool → Fin 3 → Fin 3 → G) (w : Fin 3 → G)
    (A : Bool → Fin 3 → V) (B : Fin 3 → V)
    (sep : ∀ s m i, π (d s m i) = A s m + B i)
    (same : ∀ m, π (w m * z) = π (w m))
    (lift : ∀ x y : G, π x = π y → x = y ∨ x = y*z)
    (first : ∀ s m i, d s m i = w m ↔ (if s then τ m else m) = i)
    (ordinary : ∀ m, d true m m = w m*z) :
    ∀ s m i, d s m i = w m * (if (if s then τ m else m) = i then 1 else z) := by
  have edge (m : Fin 3) : B (τ m) = B m := by
    apply add_left_cancel (a := A true m)
    rw [← sep, ← sep, ordinary, same, (first true m (τ m)).mpr (by simp)]
  have common (i j : Fin 3) : B i = B j := by
    by_contra h
    have ij : i ≠ j := fun e => h (congrArg B e)
    have n : τ i ≠ j := fun e => h ((edge i).symm.trans (congrArg B e))
    have m : τ j ≠ i := fun e => h ((congrArg B e).symm.trans (edge j))
    have a := fixed i
    have b := fixed j
    have t : τ i = τ j := by omega
    exact h ((edge i).symm.trans ((congrArg B t).trans (edge j)))
  intro s m i
  let j := if s then τ m else m
  have e : d s m j = w m := (first s m j).mpr rfl
  have p : π (d s m i) = π (w m) := by
    rw [← e, sep, sep, common i j]
  by_cases h : (if s then τ m else m) = i
  · rw [if_pos h, mul_one, (first s m i).mpr h]
  · rw [if_neg h]
    exact (lift _ _ p).resolve_left (fun u => h ((first s m i).mp u))

end

section

/-- For fixed initial column and two fixed output indices on cells 2,3,
J a b d v is the entry of the controller with outgoing last index b
and incoming indices d,v. The tensor of cells 3,4 has the strictly
positive diagonal w. Both orders read the same pair of slots but
the last control input moves from cell 4 to cell 6. Each zone of
the new cell contains the common empty coordinate. -/
theorem recheck_cross
    {I R : Type*} [Fintype I] [DecidableEq I]
    (empty : I) (zone : I → R) (J : Bool → I → I → I → ℝ)
    (w : R → I → ℝ) (pos : ∀ r i, 0 < w r i)
    (test : ∀ (a : Bool) r d v b, v = empty ∨ zone v = r →
      (if b = v then ∑ c, w r c * J a d c c else 0) = w r d * J (!a) b d v) :
    ∃ K : I → ℝ, ∀ (a : Bool) b d v, J a b d v = if b = v then K d else 0 := by
  have shape (a : Bool) (b d v : I) :
      J a b d v = if b = v then J a empty d empty else 0 := by
    have onV := test (!a) (zone v) d v b (Or.inr rfl)
    have onE := test (!a) (zone v) d empty empty (Or.inl rfl)
    simp only [Bool.not_not, if_true] at onV onE
    apply mul_left_cancel₀ (ne_of_gt (pos (zone v) d))
    rw [← onV]
    split
    · exact onE
    · exact (mul_zero _).symm
  have agree (d : I) : J false empty d empty = J true empty d empty := by
    have row := test false (zone empty) d empty empty (Or.inl rfl)
    simp only [if_true, Bool.not_false] at row
    apply mul_left_cancel₀ (ne_of_gt (pos (zone empty) d))
    rw [← row]
    conv_rhs => arg 2; ext c; rw [shape false d c c]
    simp [mul_ite]
  refine ⟨fun d => J false empty d empty, ?_⟩
  intro a b d v
  cases a
  · exact shape false b d v
  · rw [shape true, ← agree]

end

section

/-- A central projection is stationary on its orbit for any invariant
differential. The average is only applied to a tangent of the actual
projection. No extremal value or comparison of different ranks is used. -/
theorem recheck_central_stationary
    {R : Type*} [Ring R] (P V : R)
    (avg : R →+ R) (d : R →+ ℝ)
    (proj : P * P = P)
    (tan : P * V + V * P = V)
    (left : avg (P * V) = P * avg V)
    (right : avg (V * P) = avg V * P)
    (central : P * avg V = avg V * P)
    (invariant : d (avg V) = d V) :
    d V = 0 := by
  have h := congrArg avg tan
  rw [map_add, left, right, ← central] at h
  have z := congrArg (fun x => P * x) h
  dsimp only at z
  rw [mul_add, ← mul_assoc, proj] at z
  have hv : avg V = 0 := by
    rw [← h, show P * avg V = 0 from add_left_cancel (z.trans (add_zero _).symm), add_zero]
  rw [← invariant, hv, map_zero]

end

section

/-- For a fixed paid set of cells, a confirmation experiment tests a
matrix of actual input columns L. P is the projection on their span,
certified by a right factor R. Every exact agreement then has the
same trace on the two controllers iff every paid direction is reached.
This includes arbitrary correlations and unequal numbers of probes. -/
theorem recheck_paid_support
    {ι η : Type*} [Fintype ι] [DecidableEq ι] [Fintype η] [DecidableEq η]
    (L : Matrix ι η ℝ) (R : Matrix η ι ℝ) (P : Matrix ι ι ℝ)
    (herm : Pᴴ = P) (proj : P*P=P) (holds : P*L=L) (covers : L*R=P) :
    (∀ A B : Matrix ι ι ℝ, Aᴴ=A → A*A=A → Bᴴ=B → B*B=B →
      trace ((A-B)ᴴ*(A-B)*(L*Lᴴ)) = 0 → trace A = trace B) ↔ P = 1 := by
  have vanishes (D : Matrix ι ι ℝ) :
      trace (Dᴴ*D*(L*Lᴴ)) = 0 ↔ D*L = 0 := by
    rw [← Matrix.mul_assoc, trace_mul_comm, ← Matrix.mul_assoc,
      ← Matrix.mul_assoc Lᴴ Dᴴ D, Matrix.mul_assoc (Lᴴ * Dᴴ),
      ← conjTranspose_mul]
    constructor
    · intro e
      exact Matrix.conjTranspose_mul_self_eq_zero.mp
        ((posSemidef_conjTranspose_mul_self (D*L)).trace_eq_zero_iff.mp e)
    · intro e
      rw [e, Matrix.mul_zero, trace_zero]
  constructor
  · intro h
    have eq : trace P = trace (1 : Matrix ι ι ℝ) := by
      apply h P 1 herm proj conjTranspose_one (one_mul _)
      apply (vanishes _).mpr
      rw [Matrix.sub_mul, holds, Matrix.one_mul, sub_self]
    have c : (P-1)ᴴ * (P-1) = 1-P := by
      rw [conjTranspose_sub, herm, conjTranspose_one, Matrix.sub_mul, Matrix.mul_sub,
        proj, Matrix.mul_one, Matrix.one_mul, sub_self, zero_sub, neg_sub]
    have z : trace ((P-1)ᴴ * (P-1)) = 0 := by
      rw [c, trace_sub, eq, sub_self]
    exact sub_eq_zero.mp (Matrix.conjTranspose_mul_self_eq_zero.mp
      ((posSemidef_conjTranspose_mul_self (P-1)).trace_eq_zero_iff.mp z))
  · intro all A B _ _ _ _ h
    have e := congrArg (fun X => X * R) ((vanishes _).mp h)
    dsimp only at e
    rw [Matrix.mul_assoc, covers, all, Matrix.mul_one, Matrix.zero_mul] at e
    exact congrArg trace (sub_eq_zero.mp e)

end

section

/-- A blank and the three measured sectors. The first disjunct tests a
live t=1 with unequal axes. The remaining three tests use the earlier
wire on the blank branch of the very same readout. -/
abbrev CoverageSlot := Option (ZMod 3)

def coverageContrast (u v w : CoverageSlot) : Prop :=
  (∃ i r : ZMod 3, (u = none ∨ u = some i) ∧
    (w = none ∨ w = some r) ∧ r ≠ i+1) ∨ v = none ∨ v = u ∨ v = w

def coverageCycle (u v w : CoverageSlot) : Prop :=
  ∃ i : ZMod 3, u = some i ∧ v = some (i-1) ∧ w = some (i+1)

theorem coverage_partition :
    ∀ u v w : CoverageSlot, coverageContrast u v w ↔ ¬ coverageCycle u v w := by
  intro u v w
  unfold coverageContrast coverageCycle
  cases u <;> cases v <;> cases w <;> decide +revert

theorem coverage_every_wire :
    ∀ u w : CoverageSlot, ∃ i r : ZMod 3,
      (u = none ∨ u = some i) ∧ (w = none ∨ w = some r) := by
  decide

theorem coverage_same_table {D : Type*} (A B : CoverageSlot → CoverageSlot → CoverageSlot → D)
    (tested : ∀ u v w, coverageContrast u v w → A u v w = B u v w) :
    A = B ↔ ∀ i : ZMod 3,
      A (some i) (some (i-1)) (some (i+1)) = B (some i) (some (i-1)) (some (i+1)) := by
  constructor
  · rintro rfl i
    rfl
  · intro e
    funext u v w
    by_cases q : coverageCycle u v w
    · obtain ⟨i, rfl, rfl, rfl⟩ := q
      exact e i
    exact tested u v w ((coverage_partition u v w).mpr q)

/-- The exposed part of a joint experiment can be smaller than its
marginal support even when the latter has a column on every wire. -/
theorem coverage_changed_call {D : Type*} (i j : ZMod 3)
    (u v w : CoverageSlot) (match₂ : u = none ∨ u = some i)
    (match₃ : w = none ∨ w = some j)
    (x y : D) (equal : j = i+1 → x = y) (mask : coverageCycle u v w) :
    x = y := by
  apply equal
  by_contra different
  exact (coverage_partition u v w).mp
    (Or.inl ⟨i, j, match₂, match₃, different⟩) mask

/-- The three orthogonal contributions to the incorrect confirmation.
Even on equal axes the blank component is tested. -/
theorem coverage_error (a b c : ℝ) (ha : 0 ≤ a) (hb : 0 ≤ b) (hc : 0 ≤ c)
    (t : Bool) :
    (if t then 2*a else a+b+c) = 0 ↔ a = 0 ∧ (t = false → b = 0 ∧ c = 0) := by
  cases t <;> simp
  constructor
  · intro h
    exact ⟨by linarith, by linarith, by linarith⟩
  · rintro ⟨rfl, rfl, rfl⟩
    ring

/-- In a zone, multiplying both kernels against the anchored simplex
contrast leaves a sum of three nonnegative terms. -/
theorem coverage_anchor (n x y z w : ℝ) :
    (x+(n-1)*y)*(z+(n-1)*w) - (x-y)*(z-w) =
      n*(x*w+z*y+(n-2)*y*w) := by ring

/-- The upper record is new. The upper term independent of the old
fourth slot drops from the full signed mixed response. -/
theorem coverage_variance {α : Type*} [Fintype α] (w q : α → ℝ)
    (bit : ∀ i, q i*q i = q i) (r h : ℝ) :
    (∑ i, ∑ j, w i*w j*(q i-q j)*(r*q i+h)) =
      r*(∑ i, w i*q i)*((∑ i, w i)-(∑ i, w i*q i)) := by
  have expand (i j : α) :
      w i*w j*(q i-q j)*(r*q i+h) =
        r*(w i*q i)*w j - r*(w i*q i)*(w j*q j) +
        h*(w i*q i)*w j - h*w i*(w j*q j) := by
    linear_combination r*w i*w j * bit i
  simp only [expand, Finset.sum_sub_distrib, Finset.sum_add_distrib,
    ← Finset.mul_sum, ← Finset.sum_mul]
  ring

/-- Smooth motions preserving the measurements agree on Z. At two
disjoint omitted subspaces their shared component must vanish. -/
theorem coverage_tangent {R : Type*} [Ring R] (P Q V W Z : R)
    (p : P*Z=0) (q : Q*Z=0) (disjoint : P*Q=0)
    (v : P*V+V*P=V) (w : Q*W+W*Q=W) (same : V*Z=W*Z) :
    V*Z=0 ∧ W*Z=0 := by
  have vp : P*(V*Z)=V*Z := by
    have e := congrArg (fun x => x*Z) v
    simpa [add_mul, mul_assoc, p] using e
  have wq : Q*(W*Z)=W*Z := by
    have e := congrArg (fun x => x*Z) w
    simpa [add_mul, mul_assoc, q] using e
  rw [same] at vp ⊢
  have zero : W*Z=0 := by
    calc
      W*Z = P*(W*Z) := vp.symm
      _ = P*(Q*(W*Z)) := by rw [wq]
      _ = 0 := by rw [← mul_assoc, disjoint, zero_mul]
  exact ⟨zero,zero⟩

def coverageCost (s d : ℤ) (a : Bool) : ℤ :=
  (s + if a then d else 0) * (31 - (s + if a then d else 0))

def coverageDiff (s d : ℤ) (a b : Bool) : ℤ :=
  ((if a then 1 else 0) - (if b then 1 else 0))*(31-d-2*s)

theorem coverage_one_row (s d : ℤ) (a b : Bool) :
    coverageCost s d a - coverageCost s d b = d*coverageDiff s d a b := by
  cases a <;> cases b <;> simp [coverageCost, coverageDiff] <;> ring

theorem coverage_parity (s d : ℤ) (a b : Bool) (even : d%2=0) :
    (coverageDiff s d a b = 0 ↔ a=b) ∧
    (coverageDiff s d a b = 0 ∨ coverageDiff s d a b % 2 = 1) := by
  cases a <;> cases b <;> simp [coverageDiff] <;> omega

theorem coverage_no_cancellation (x y z : ℤ)
    (hy : y=0 ∨ y%2=1) (hz : z=0 ∨ z%2=1) :
    8*x+10*y+12*z=0 ↔ x=0 ∧ y=0 ∧ z=0 := by omega

theorem coverage_gain (s t u : ℤ) (a b c A B C : Bool) :
    8*coverageDiff s 10 a A + 10*coverageDiff t 12 b B +
        12*coverageDiff u 8 c C = 0 ↔ a=A ∧ b=B ∧ c=C := by
  have x := coverage_parity s 10 a A (by decide)
  have y := coverage_parity t 12 b B (by decide)
  have z := coverage_parity u 8 c C (by decide)
  rw [coverage_no_cancellation _ _ _ y.2 z.2, x.1, y.1, z.1]

def coverageMask (i : ZMod 3) (u v w : CoverageSlot) : Bool :=
  decide (¬(u = some i ∧ v = some (i-1) ∧ w = some (i+1)))

theorem coverage_visible_equal (i j : ZMod 3) (u v w : CoverageSlot)
    (obs : coverageContrast u v w) :
    coverageMask i u v w = coverageMask j u v w := by
  have absent := (coverage_partition u v w).mp obs
  have no (k : ZMod 3) : ¬ (u = some k ∧ v = some (k-1) ∧ w = some (k+1)) :=
    fun e => absent ⟨k,e⟩
  simp [coverageMask, no i, no j]

theorem coverage_visible_distinct : coverageMask 0 ≠ coverageMask 2 := by
  intro h
  have e := congrArg (fun f => f (some 0) (some 2) (some 1)) h
  exact (by decide : coverageMask 0 (some 0) (some 2) (some 1) ≠
    coverageMask 2 (some 0) (some 2) (some 1)) e

/-- A catalogue-invariant inspector can see identical results on
all valid calls while the two uninspected rules differ. -/
theorem coverage_no_decoder {O : Type*}
    (price : (CoverageSlot → CoverageSlot → CoverageSlot → Bool) → O)
    (sep : price (coverageMask 0) ≠ price (coverageMask 2)) :
    ¬ (∀ a b : CoverageSlot → CoverageSlot → CoverageSlot → Bool,
        (∀ u v w, coverageContrast u v w → a u v w = b u v w) →
        price a = price b) := by
  exact fun h => sep (h _ _ (coverage_visible_equal 0 2))

/-- A physical extra mark on a pure letter raises the feedback unless
its squared mean is one. Only the scalar step is used here. -/
theorem coverage_feedback (p q m : ℝ) (phi : p+p^2=1) (gap : q < p)
    (same : 1-(p*m+q*(1-m))=p^2) : m = 1 := by
  have h : (p-q)*(m-1) = 0 := by linarith
  exact sub_eq_zero.mp ((mul_eq_zero.mp h).resolve_left (sub_pos.mpr gap).ne')

/-- When all correctly observed entries coincide, the signed integer
numerator computed by the two marginal variances vanishes exactly
for the same table. The three remaining row sums need not be fixed. -/
theorem coverage_law (A B : CoverageSlot → CoverageSlot → CoverageSlot → Bool)
    (tested : ∀ u v w, coverageContrast u v w → A u v w = B u v w)
    (s t u : ℤ) :
    let call := fun (J : CoverageSlot → CoverageSlot → CoverageSlot → Bool)
      (i : ZMod 3) => J (some i) (some (i-1)) (some (i+1))
    8*coverageDiff s 10 (call A 0) (call B 0) +
      10*coverageDiff t 12 (call A 1) (call B 1) +
      12*coverageDiff u 8 (call A 2) (call B 2) = 0 ↔ A = B := by
  dsimp only
  rw [coverage_gain, coverage_same_table A B tested]
  constructor
  · rintro ⟨a,b,c⟩ i
    have values : ∀ x : ZMod 3, x=0 ∨ x=1 ∨ x=2 := by decide
    rcases values i with rfl | rfl | rfl
    · exact a
    · exact b
    · exact c
  · intro e
    exact ⟨e 0, e 1, e 2⟩

theorem coverage_fields (t : ℝ) (ht : 0 < t) :
    (8:ℝ)*21/(12*23) = 14/23 ∧
    1/3/t^2 - (42+49*69)/(37*225)/t^2 = -72/925/t^2 ∧
    1/3/t^2 - (42+4*69)/37*(37/(9*(14+4*23)))/t^2 = 0 ∧
    1/3/t^2 - 15/2*(37/(9*(14+4*23)))/t^2 = 9/212/t^2 ∧
    (9:ℝ)/212/t^2 > 0 := by
  refine ⟨by norm_num, by ring, by ring, by ring, ?_⟩
  positivity

end

section

/-- The plane of the output has rank one. The next zero fixes the
image of the matching letter, hence also the image of the blank. -/
theorem coverage_return {E : Type*} [AddCommGroup E] [Module ℝ E]
    (p a : ℝ) (s t v : E)
    (plane : a • s - p • t = 0)
    (ready : a • s + p • t = (2*a*p) • v)
    (a0 : a ≠ 0) (p0 : p ≠ 0) :
    s = p • v ∧ t = a • v := by
  have h₁ : a • s = a • (p • v) := by
    have hh : (2:ℝ) • (a • s) = (2:ℝ) • (a • (p • v)) := by
      calc
        (2:ℝ) • (a • s) = (a • s - p • t) + (a • s + p • t) := by module
        _ = _ := by rw [plane,ready]; module
    exact (smul_right_injective E (by norm_num : (2:ℝ) ≠ 0)) hh
  have h₂ : p • t = p • (a • v) := by
    rw [← sub_eq_zero.mp plane,h₁,smul_comm a]
  exact ⟨(smul_right_injective E a0) h₁, (smul_right_injective E p0) h₂⟩

/-- A linear update retaining the old letter lies in the old zone.
The forced blank component of the same update lies in a different one. -/
theorem coverage_old_impossible {ι E F : Type*} [Fintype ι]
    [AddCommGroup E] [Module ℝ E] [AddCommGroup F] [Module ℝ F]
    (x : ι → E) (blank : E) (K : E →ₗ[ℝ] F) (L : F →ₗ[ℝ] ℝ)
    (b : ℝ) (hb : b ≠ 0) (avg : ∑ i, x i = b • blank)
    (old : ∀ i, L (K (x i)) = 0) (new : L (K blank) ≠ 0) : False := by
  have e := congrArg (fun v => L (K v)) avg
  simp only [map_sum, map_smul, old, Finset.sum_const_zero,smul_eq_mul] at e
  exact (mul_ne_zero hb new) e.symm

theorem coverage_return_spread (c s t : ℝ)
    (gain : 1 < c) (base : 0 < s) (larger : s ≤ t)
    (upper : c*t ≤ s) : False := by
  exact (not_lt_of_ge upper) (lt_of_le_of_lt larger (by nlinarith))

/-- The leading coefficient on a real character has four free
table values. A common fixed orientation at both calls is forced. -/
def coveragePhi (g h b c x y z : Bool) : Bool :=
  ((g ^^ h) && x) ^^ ((g ^^ b) && y) ^^ ((h ^^ c) && z)

theorem coverage_four_bits :
    ∀ g h b c : Bool, (∀ y z : Bool, coveragePhi g h b c true y z = false) ↔
      g = h ∧ g = b ∧ h = c := by decide

theorem coverage_one_handoff {ι : Type*} (A B : ι → ι → ι → Bool) :
    (∀ u v w y z, coveragePhi (B u v w) (A u v w) (B u v v) (A u v v)
       true y z = false) ↔
    ∃ K : ι → ι → Bool, ∀ u v w, A u v w = K u v ∧ B u v w = K u v := by
  constructor
  · intro h
    refine ⟨fun u v => A u v v, ?_⟩
    intro u v w
    obtain ⟨e,_,g⟩ := (coverage_four_bits ..).mp (h u v w)
    exact ⟨g,e.trans g⟩
  · rintro ⟨K,h⟩ u v w
    apply (coverage_four_bits ..).mpr
    rw [(h u v w).1,(h u v w).2,(h u v v).1,(h u v v).2]
    exact ⟨rfl,rfl,rfl⟩

theorem coverage_char_bound (x r : ℝ) (leading : 115/1000 < x)
    (tail : |r| ≤ 78/1000) : 37/1000 < x+r := by
  linarith [(abs_le.mp tail).1]

theorem coverage_double_click (a b p q r : ℝ) (ha : 0 ≤ a)
    (hb : b ≤ p) (hq : 0 ≤ q) (hr : 0 ≤ r) :
    0 ≤ a*((p*q+r)-b*q) := by
  apply mul_nonneg ha
  nlinarith

theorem coverage_pair_obstruction {ι E F : Type*} [Fintype ι]
    [AddCommMonoid E] [AddCommMonoid F]
    (x : ι → E) (A : E →+ F) (hz : ∑ i, x i = 0)
    (distinct : ∑ i, A (x i) ≠ 0) : False := by
  exact distinct (by rw [← map_sum,hz,map_zero])

end

section

variable {ι κ : Type*} [Fintype ι] [Fintype κ] [DecidableEq ι]

/-- For a single rectangular field edge only the block of heat at
the same two levels contributes. The orthogonal complement is kept. -/
theorem coverage_cut (E V : Matrix κ ι ℝ) (P : Matrix ι ι ℝ) (pp : P*P=P) :
    trace (Eᴴ*V) = trace (P*(Eᴴ*V)*P) + trace ((1-P)*(Eᴴ*V)*(1-P)) := by
  have left : trace (P*(Eᴴ*V)*P) = trace (P*(Eᴴ*V)) := by
    rw [trace_mul_comm, ← Matrix.mul_assoc, pp]
  have sq : (1-P)*(1-P) = 1-P := by
    rw [Matrix.mul_sub, Matrix.mul_one, Matrix.sub_mul, Matrix.one_mul, pp, sub_self,sub_zero]
  have right : trace ((1-P)*(Eᴴ*V)*(1-P)) = trace (Eᴴ*V) - trace (P*(Eᴴ*V)) := by
    rw [trace_mul_comm, ← Matrix.mul_assoc, sq, Matrix.sub_mul, Matrix.one_mul, trace_sub]
  rw [left,right]
  ring

/-- Common data on the initial subspace fix the visible contribution.
Any remaining difference must enter at the complementary cut. -/
theorem coverage_cut_difference (E F V : Matrix κ ι ℝ) (P : Matrix ι ι ℝ)
    (pp : P*P=P) (symm : Pᴴ=P) (seen : E*P=F*P) :
    trace (Eᴴ*V) - trace (Fᴴ*V) =
      trace ((1-P)*(Eᴴ*V)*(1-P)) - trace ((1-P)*(Fᴴ*V)*(1-P)) := by
  have h := congrArg Matrix.conjTranspose seen
  rw [conjTranspose_mul,conjTranspose_mul,symm] at h
  rw [coverage_cut E V P pp, coverage_cut F V P pp,
      ← Matrix.mul_assoc P Eᴴ, h, Matrix.mul_assoc P Fᴴ]
  ring

omit [DecidableEq ι] in
/-- Heat differentiated in a reducing block cannot see the part of
the field edge supported outside it. This also covers the frame term. -/
theorem coverage_dark (T H U K : Matrix ι ι ℝ)
    (spec : T*H=H*T) (left : T*U=0) (right : T*Uᴴ=0) :
    trace (T*(U+Uᴴ+(K*H-H*K)))=0 := by
  have same : trace (T*(K*H))=trace (T*(H*K)) := by
    rw [← Matrix.mul_assoc, trace_mul_comm, ← Matrix.mul_assoc, ← spec,
      Matrix.mul_assoc]
  rw [Matrix.mul_add, Matrix.mul_sub, trace_add, trace_sub, same, sub_self, add_zero,
      Matrix.mul_add,left,right,zero_add,trace_zero]

theorem coverage_hidden_fraction (a b : ℝ) (s : a ≠ 0) (loss : 29791*b=24031*a) :
    (a-b)/a = (5760:ℝ)/29791 := by
  apply (div_eq_iff s).mpr
  linarith

end

section

/-- A two-body operator is zero if it kills the empty-middle
inputs and the two pairs of equal neighbours. Fix one middle
output. Normalize the outer coordinates of h by h(0)=1.
The blank equation eliminates the term on the two outer slots. -/
theorem coverage_two_body {ι X : Type*} (o : ι)
    (h : X → ι → ℝ) (ho : ∀ x, h x o=1)
    (A B : X → X → ι → ℝ) (C : X → X → ι → ι → ℝ)
    (A' B' : X → ι → ℝ) (c : X → ℝ)
    (D : X → X → X → ι → ι → ℝ)
    (law : ∀ x y z i k, D x y z i k =
      A x y i * h z k + h x i * B y z k + c y * C x z i k)
    (blank : ∀ x z i k, A' x i * h z k + h x i * B' z k + C x z i k = 0)
    (left : ∀ y z i k, D y y z i k=0)
    (right : ∀ x y i k, D x y y i k=0) :
    ∀ x y z i k, D x y z i k = 0 := by
  have pair : ∀ x y z i k, D x y z i k =
      (A x y i - c y*A' x i)*h z k + h x i*(B y z k - c y*B' z k) := by
    intro x y z i k
    rw [law]
    linear_combination c y * blank x z i k
  intro x y z i k
  have R := right x y i o
  have L := left y z o k
  have M := left y y o o
  rw [pair,ho] at R L M
  rw [pair]
  linear_combination h z k * R + h x i * L - h x i * h z k * M

/-- A genuine three-slot dependence already occurs for equality
of two present endpoint records versus equality via the middle. -/
theorem coverage_two_checks {ι : Type*} (b u v w : ι) :
    (((u=w ∧ u≠b) ∧ v≠b) ↔ ((u=v ∧ u≠b) ∧ (v=w ∧ v≠b))) ↔
      ¬(u=w ∧ u≠b ∧ v≠b ∧ u≠v) := by
  constructor
  · rintro equiv ⟨e,ne,nv,diff⟩
    exact diff (equiv.mp ⟨⟨e,ne⟩,nv⟩).1.1
  · intro h
    constructor
    · rintro ⟨⟨e,ne⟩,nv⟩
      have eq : u=v := by
        by_contra d
        exact h ⟨e,ne,nv,d⟩
      exact ⟨⟨eq,ne⟩,eq.symm.trans e,nv⟩
    · rintro ⟨⟨f,ne⟩,e,nv⟩
      exact ⟨⟨f.trans e,ne⟩,nv⟩

/-- The disagreement in ranks cannot exceed the dimension of the
untested complement, including for noncommuting projectors. -/
theorem coverage_rank_gap {r s n l t r' s' : ℕ}
    (hr : r=t+r') (hs : s=t+s') (lr : r'+l≤n) (ls : s'+l≤n) :
    r+l≤s+n ∧ s+l≤r+n := by
  omega

theorem coverage_fixed_fields (t : ℝ) (ht : 0 < t) :
    1/3/t^2 - (3*(29791+49*2974)/(29791+2974))/225/t^2 =
      214536/819125/t^2 ∧
    1/3/t^2 - (15/2)*((29791+2974)/(9*(29791+4*2974)))/t^2 =
      -26817/83374/t^2 ∧ 214536/819125/t^2 > 0 := by
  exact ⟨by ring, by ring, by positivity⟩

end

section

/-- Test the actual image modulo the triples with all three factors in W.
Here X,Y,B are coordinates of an annihilating functional.
The middle-blank and all-occupied coordinates have already vanished. -/
theorem arity_projected_span {ι : Type*} (a p : ℝ) (ha : a ≠ 0) (hp : p ≠ 0)
    (X Y : ι → ι → ℝ) (B : ι → ℝ)
    (left : ∀ u v, a*p * X u v = 0)
    (right : ∀ u v, a*p * Y u v = 0)
    (mid : ∀ u, a*p * B u + p^2 * Y u u = 0) :
    (∀ u v, X u v = 0) ∧ (∀ u v, Y u v = 0) ∧ (∀ u, B u = 0) := by
  have e := mul_ne_zero ha hp
  have y := fun u v => (mul_eq_zero.mp (right u v)).resolve_left e
  refine ⟨fun u v => (mul_eq_zero.mp (left u v)).resolve_left e,y,?_⟩
  intro u
  have r := mid u
  rw [y,mul_zero,add_zero] at r
  exact (mul_eq_zero.mp r).resolve_left e

/-- On two different pairs, both operators have an overlapping slot.
After taking rows with both spectators empty, the common restriction
fixes all rows with a single empty spectator. -/
theorem arity_two_spectators {X : Type*} [DecidableEq X] (o : X)
    (A B : X → X → X → X → ℝ)
    (both : ∀ u v w j,
      (if w=o then A o j u v else 0) = (if u=o then B j o v w else 0))
    (left : ∀ u v w j k, (∀ s t, A o j s t = if s=o then A o j o t else 0) →
      (if w=k then A o j u v else 0) = (if o=u then B j k v w else 0))
    (right : ∀ u v w i j, (∀ s t, B j o s t = if t=o then B j o s o else 0) →
      (if u=i then B j o v w else 0) = (if o=w then A i j u v else 0)) :
    ∀ i j k u v w,
      (if w=k then A i j u v else 0) = (if u=i then B j k v w else 0) := by
  classical
  have a : ∀ j s t, A o j s t = if s=o then A o j o t else 0 := by
    intro j s t
    by_cases h : s=o
    · subst s
      simp
    · simpa [h] using both s t o j
  have b : ∀ j s t, B j o s t = if t=o then B j o s o else 0 := by
    intro j s t
    by_cases h : t=o
    · subst t
      simp
    · simpa [h] using (both o s t j).symm
  intro i j k u v w
  have h1 := right u v o i j (b j)
  have h2 := left o v w j k (a j)
  have h3 := both o v o j
  simp only [if_true] at h1 h2 h3
  rw [← h1,← h2,h3]
  by_cases h : u=i <;> simp [h]

/-- Alternating sum on an anchored cube annihilates any sum of pair
operators, here on their diagonal. No support assumption on a product. -/
theorem arity_third_difference {ι G : Type*} [AddCommGroup G]
    (o u v w : ι) (A B C : ι → ι → G)
    (D : ι → ι → ι → G)
    (spec : ∀ a b c, D a b c = A a b + B a c + C b c) :
    D u v w - D o v w - D u o w - D u v o +
      D o o w + D o v o + D u o o - D o o o = 0 := by
  simp only [spec]
  abel

/-- Difference between the decisions before and after exchanging the
smaller sectors. The order decision reads only the two extreme labels. -/
theorem arity_exchange {X : Type*} [DecidableEq X] (l m r : X)
    (lm : l ≠ m) (lr : l ≠ r) (mr : m ≠ r) (u v w : X) :
    let swap := (u=l ∧ v=m) ∨ (u=m ∧ v=l)
    let read := fun a : X => (a=l ∧ w=r) ∨ (a=r ∧ w=l)
    (¬ (read v ↔ read (if swap then u else v))) ↔ swap ∧ w=r := by
  dsimp only
  by_cases h : (u=l ∧ v=m) ∨ (u=m ∧ v=l)
  · rw [if_pos h]
    rcases h with (⟨rfl,rfl⟩|⟨rfl,rfl⟩) <;>
      simp [lm,lr,mr,Ne.symm lm]
  · simp [h]

/-- No nonzero trace-free real symmetric block on a pair can be the
two entries of a single golden splitter in the same orthonormal frame. -/
theorem arity_two_entries (a p : ℝ) (ha : 0 < a) (hp : 0 < p) (diff : a ≠ p)
    (x y : ℝ) (ax : |x| = a) (py : |y| = p) :
    x ≠ 0 ∧ y ≠ 0 ∧ x ≠ y ∧ x ≠ -y := by
  refine ⟨?_,?_,?_,?_⟩
  · rintro rfl
    simp at ax
    linarith
  · rintro rfl
    simp at py
    linarith
  · rintro rfl
    exact diff (ax.symm.trans py)
  · intro h
    rw [h,abs_neg,py] at ax
    exact diff ax.symm

end

section

variable {ι κ : Type*} [Fintype ι] [Fintype κ]

/-- The image after projection Q has a right inverse on Q. Neither
the input nor the projected input is assumed to fill the paid space. -/
theorem arity_low_zero (D Q : Matrix ι ι ℝ) (L : Matrix ι κ ℝ)
    (R : Matrix κ ι ℝ) (full : Q*L*R=Q)
    (agree : D*L=0) (preserve : D*Q=Q*D) : D*Q=0 := by
  calc
    D*Q = D*(Q*L*R) := congrArg (D*·) full.symm
    _ = 0 := by
      rw [← Matrix.mul_assoc, ← Matrix.mul_assoc, preserve, Matrix.mul_assoc Q,
        agree, Matrix.mul_zero, Matrix.zero_mul]

/-- The signed test is the identity on the highest occupation.
It kills the trace of an operation tensored with an idle cell. -/
theorem arity_trace_local {α : Type*} [Fintype α]
    (w : α → ℝ) (h : ∑ j, w j = 0) (f : ι → ℝ) :
    ∑ i, ∑ j, f i * w j = 0 := by
  simp [← Finset.mul_sum,h]

theorem arity_trace_transport (K U T : Matrix ι ι ℝ)
    (silent : trace (K*T)=0) :
    trace (Uᴴ*K*U*T) = trace (K*(U*T*Uᴴ-T)) := by
  rw [Matrix.mul_sub,trace_sub,silent,sub_zero,Matrix.mul_assoc,
      Matrix.mul_assoc, trace_mul_comm Uᴴ, Matrix.mul_assoc K]

variable [DecidableEq ι]

/-- Exact obstruction: a signed trace on the two *transported* tests.
In particular no individual equality of their kernels is postulated. -/
theorem arity_trace_defect (J K A B U V Q T : Matrix ι ι ℝ)
    (first : J=Uᴴ*A*U) (other : K=Vᴴ*B*V)
    (onLow : (J-K)*Q=0) (onTop : Q*(1-T)=1-T)
    (a : trace (A*T)=0) (b : trace (B*T)=0) :
    trace J - trace K = trace (A*(U*T*Uᴴ-T)) - trace (B*(V*T*Vᴴ-T)) := by
  have x : (J-K)*(1-T)=0 := by
    calc
      _ = (J-K)*(Q*(1-T)) := congrArg ((J-K)*·) onTop.symm
      _ = 0 := by rw [← Matrix.mul_assoc,onLow,Matrix.zero_mul]
  rw [Matrix.mul_sub, Matrix.mul_one, sub_eq_zero, Matrix.sub_mul] at x
  rw [← trace_sub, x, trace_sub, first,other,
      arity_trace_transport A U T a,arity_trace_transport B V T b]

theorem arity_trace_equal (J K A B U V Q T : Matrix ι ι ℝ)
    (first : J=Uᴴ*A*U) (other : K=Vᴴ*B*V)
    (onLow : (J-K)*Q=0) (onTop : Q*(1-T)=1-T)
    (a : trace (A*T)=0) (b : trace (B*T)=0)
    (u : U*T*Uᴴ=T) (v : V*T*Vᴴ=T) :
    trace J = trace K := by
  have h := arity_trace_defect J K A B U V Q T first other onLow onTop a b
  rw [u,v,sub_self,Matrix.mul_zero,Matrix.mul_zero,sub_self] at h
  exact sub_eq_zero.mp h

end

section
variable {ι : Type*} [Fintype ι]

/-- The certificate for a projector variation only needs the vanishing
of the two off-diagonal blocks of the derivative coefficient. -/
theorem arity_stationary (P V B : Matrix ι ι ℝ)
    (p : P*P=P) (t : P*V+V*P=V) (central : B*P=P*B) :
    trace (B*V)=0 := by
  have t' := congrArg (P*·) t
  change P*(P*V+V*P)=P*V at t'
  rw [Matrix.mul_add, ← Matrix.mul_assoc,p,← Matrix.mul_assoc] at t'
  have zero : P*V*P=0 := add_left_cancel (t'.trans (add_zero _).symm)
  have hv := congrArg (fun X => trace (B*X)) t
  change trace (B*(P*V+V*P)) = trace (B*V) at hv
  have h : trace (B*(P*V))=0 := by
    calc
      _ = trace (B*(P*P)*V) := by rw [p, Matrix.mul_assoc]
      _ = trace (P*(B*(P*V))) := by
        rw [← Matrix.mul_assoc B P P,central, Matrix.mul_assoc P B P, Matrix.mul_assoc,
            Matrix.mul_assoc B]
      _ = 0 := by rw [trace_mul_comm,Matrix.mul_assoc,
        zero, Matrix.mul_zero,trace_zero]
  have h' : trace (B*(V*P))=0 := by
    rw [← Matrix.mul_assoc,trace_mul_comm,← Matrix.mul_assoc,← central,
        Matrix.mul_assoc,h]
  rw [Matrix.mul_add,trace_add,h,h',add_zero] at hv
  exact hv.symm

end

section

/-- Independent test for the field normalization. The hypothesis about
the denominator is needed when the continuing reader has no short arm. -/
theorem arity_ratio {r s t x y : ℝ} (hp : 0 < s) (hs : t < s)
    (hx : |x-r| ≤ t) (hy : |y-s| ≤ t) :
    0 < y ∧ |s*x-r*y| ≤ (s+|r|)*t := by
  have h := (abs_le.mp hy).1
  refine ⟨by linarith,?_⟩
  calc
    _ = |s*(x-r)+r*(s-y)| := by congr 1; ring
    _ ≤ |s*(x-r)|+|r*(s-y)| := abs_add_le _ _
    _ ≤ (s+|r|)*t := by
      rw [abs_mul,abs_of_pos hp,abs_mul,abs_sub_comm s y,add_mul]
      exact add_le_add (mul_le_mul_of_nonneg_left hx hp.le)
        (mul_le_mul_of_nonneg_left hy (abs_nonneg r))

/-- Normalized 00 residual on the old and on the new exact profile. -/
theorem arity_fields (t : ℝ) (ht : 0 < t) :
    1/3/t^2 - (3*(769+49*961)/(769+961))/225/t^2 =
      -768/21625/t^2 ∧
    1/3/t^2 - (15/2)*((769+961)/(9*(769+4*961)))/t^2 =
      96/4613/t^2 ∧
    1/3/t^2 - (3*(123+49*155)/(123+155))/225/t^2 =
      -128/3475/t^2 ∧
    1/3/t^2 - (15/2)*((123+155)/(9*(123+4*155)))/t^2 =
      16/743/t^2 ∧ 0 < 16/743/t^2 := by
  exact ⟨by ring,by ring,by ring,by ring,by positivity⟩

end

section

/-- Matrix elements on a common diagonal suffice to refute the
operator decomposition, even when its summands may be dense. -/
theorem arity_no_pairs {X : Type*} (o x y z : X)
    (D : X → X → X → ℝ)
    (a : ∀ u v, D o u v = 0) (b : ∀ u v, D u o v = 0)
    (c : ∀ u v, D u v o = 0) (h : D x y z ≠ 0) :
    ¬ ∃ A B C : X → X → ℝ, ∀ u v w, D u v w = A u v + B u w + C v w := by
  rintro ⟨A,B,C,spec⟩
  have e := arity_third_difference o x y z A B C D spec
  rw [a,b,c,a,a,b,a] at e
  exact h (by linarith)

/-- Both raw old names factor through one shared port. The two
implementations can use completely different carrier permutations. -/
theorem arity_single_slot (x y k l : ℤ)
    (paid : x-y=961*k) (blocks : x-y=16*l)
    (bound : -11760 ≤ x-y ∧ x-y ≤ 11760) : x=y := by
  have h : x-y = 15376*(l-60*k) := by linarith
  omega

/-- A path through a minimum layer with a single vertex cannot
intertwine different occupied predecessor zones. -/
theorem arity_minimum {ι κ : Type*} [Fintype ι] [Fintype κ]
    (P Q : Matrix ι ι ℝ) (A B : Matrix κ ι ℝ)
    (a : A*P=A) (b : B*Q=B) (s : Qᴴ=Q) (different : P*Q=0) :
    A*Bᴴ=0 := by
  have e := congrArg Matrix.conjTranspose b
  rw [conjTranspose_mul,s] at e
  calc
    _ = (A*P)*(Q*Bᴴ) := by rw [a,e]
    _ = 0 := by rw [← Matrix.mul_assoc,Matrix.mul_assoc A P,different,
      Matrix.mul_zero,Matrix.zero_mul]

/-- Changing a signed weight on an empty spectator is ruled out by
the rank identity, regardless of the size of the external readout. -/
theorem arity_equal_source (r s t g : ℝ) (hg : 0 < g)
    (hr : 0 < r) (eq : r=s) (input : t = g*(r+s)) :
    0 < t ∧ 3*g*r/t = 3/2 ∧ 3*g*s/t = 3/2 := by
  subst s
  subst t
  have h : 0 < g*(r+r) := by positivity
  exact ⟨h,(div_eq_iff h.ne').mpr (by ring),(div_eq_iff h.ne').mpr (by ring)⟩

end

section

variable {ι κ : Type*} [Fintype ι] [Fintype κ]

/-- The tested line times the *old* input fills all complementary slots.
Zero missed weight on this branch fixes the whole transported projector.
There is no converse success assumption and no full-support assumption on L. -/
theorem arity_kept_line (E F : Matrix ι ι ℝ) (L : Matrix ι κ ℝ) (R : Matrix κ ι ℝ)
    (e : Eᴴ=E) (f : Fᴴ=F) (ee : E*E=E) (ff : F*F=F)
    (size : trace F=trace E) (full : E*L*R=E) (kept : F*(E*L)=E*L) : F=E := by
  have fe : F*E=E := by
    simpa only [Matrix.mul_assoc F,full] using congrArg (· * R) kept
  have ef : E*F=E := by
    simpa only [conjTranspose_mul,e,f] using congrArg Matrix.conjTranspose fe
  have h : trace ((F-E)ᴴ*(F-E))=0 := by
    rw [conjTranspose_sub,f,e,Matrix.sub_mul,Matrix.mul_sub,Matrix.mul_sub,
        ff,fe,ef,ee,sub_self,sub_zero,trace_sub,size,sub_self]
  exact sub_eq_zero.mp (trace_conjTranspose_mul_self_eq_zero_iff.mp h)

/-- On a rank-one free line the trace of either control is 1/31 of
its total trace. The controls themselves need not agree off the line. -/
theorem arity_one_line_price (J K E F G : Matrix ι ι ℝ)
    (L : Matrix ι κ ℝ) (R : Matrix κ ι ℝ) (full : E*L*R=E)
    (agree : (J-K)*L=0) (f : F=E) (g : G=E)
    (a : J*F=F*J) (b : K*G=G*K)
    (taxJ : trace J = 31*trace (J*F))
    (taxK : trace K = 31*trace (K*G)) : trace J = trace K := by
  subst F
  subst G
  have same : (J-K)*E=E*(J-K) := by rw [Matrix.sub_mul,a,b,Matrix.mul_sub]
  have z := arity_low_zero (J-K) E L R full agree same
  rw [Matrix.sub_mul,sub_eq_zero] at z
  rw [taxJ,taxK,z]

/-- Reading one slot before or after any of a spanning set of
nonorthogonal pure filters. Commutation extends to their products. -/
theorem arity_line_product (J A B C : Matrix ι ι ℝ) (x : ℝ) (hx : x ≠ 0)
    (a : J*A=A*J) (b : J*B=B*J) (prod : A*B=x • C) :
    J*C=C*J := by
  have t : J*(A*B)=(A*B)*J := by
    rw [← Matrix.mul_assoc, a, Matrix.mul_assoc, b, Matrix.mul_assoc]
  rw [prod,Matrix.mul_smul, Matrix.smul_mul] at t
  exact (smul_right_injective _ hx) t

end

section

/-- The two orthogonal factors on a single vertex transposition can
be made involutions. Their absolute traces are odd integers. -/
theorem arity_idle_trace (x y n : ℤ) (hx : 0 ≤ x ∧ x ≤ 31)
    (hy : y ≤ 961) (odd : x=2*n+1) (mul : x*y=29^3) : x=29 := by
  have lo : 26 ≤ x := by nlinarith [mul_le_mul_of_nonneg_left hy hx.1]
  have h : x=27 ∨ x=29 ∨ x=31 := by omega
  norm_num at mul
  rcases h with h|h|h <;> rw [h] at mul ⊢ <;> omega

theorem arity_short_multiple (u v : ℤ) (eq : u=29*v)
    (bd : -29 < u ∧ u < 29) : u=0 := by omega

set_option maxHeartbeats 800000 in
/-- The signed sector difference has one repeated-outer coefficient
for each ordered pair of zones and a total on the six distinct triples.
One transposition in each zone is enough. The three hypotheses are
the *unreduced* traces, not equations on the rank at the identity. -/
theorem arity_three_swaps (a b c d e f t x y z : ℤ)
    (ha : -1 ≤ a ∧ a ≤ 1) (hb : -1 ≤ b ∧ b ≤ 1) (hc : -1 ≤ c ∧ c ≤ 1)
    (hd : -1 ≤ d ∧ d ≤ 1) (he : -1 ≤ e ∧ e ≤ 1) (hf : -1 ≤ f ∧ f ≤ 1)
    (ht : -6 ≤ t ∧ t ≤ 6)
    (r0 : 360*a + 432*b + 600*c + 1200*d + 864*e + 1440*f + 720*t = 29*x)
    (r1 : 512*a + 768*b + 512*c + 768*d + 1152*e + 1152*f + 768*t = 29*y)
    (r2 : 640*a + 640*b + 800*c + 1000*d + 800*e + 1000*f + 800*t = 29*z) :
    a=0 ∧ b=0 ∧ c=0 ∧ d=0 ∧ e=0 ∧ f=0 ∧ t=0 := by
  have w0 : 3*a - 2*b + 6*c - e - 3*f = 0 := by
    apply arity_short_multiple _ (3*x - 8*y - 13*z + 391*a + 454*b + 438*c + 536*d + 587*e + 617*f + 496*t)
    · linear_combination 3*r0 - 8*r1 - 13*r2
    · constructor <;> linarith only [ha.1,ha.2,hb.1,hb.2,hc.1,hc.2,hd.1,hd.2,he.1,he.2,hf.1,hf.2]
  have w1 : -2*a + 4*b + 6*c - 6*d - f = 0 := by
    apply arity_short_multiple _ (7*x + y - 9*z + 94*a + 68*b + 86*c - 6*d - 77*f + 48*t)
    · linear_combination 7*r0 + r1 - 9*r2
    · constructor <;> linarith only [ha.1,ha.2,hb.1,hb.2,hc.1,hc.2,hd.1,hd.2,he.1,he.2,hf.1,hf.2]
  have w2 : -5*b + 3*c + 4*d - 6*e + 2*f = 0 := by
    apply arity_short_multiple _ (-6*x - 10*y - 14*z + 560*a + 663*b + 687*c + 996*d + 962*e + 1178*f + 800*t)
    · linear_combination -6*r0 - 10*r1 - 14*r2
    · constructor <;> linarith only [ha.1,ha.2,hb.1,hb.2,hc.1,hc.2,hd.1,hd.2,he.1,he.2,hf.1,hf.2]
  have w3 : -4*a - b + d - 5*e - 10*f = 0 := by
    apply arity_short_multiple _ (9*x + 13*y + 9*z - 540*a - 677*b - 664*c - 1027*d - 1033*e - 1274*f - 816*t)
    · linear_combination 9*r0 + 13*r1 + 9*r2
    · constructor <;> linarith only [ha.1,ha.2,hb.1,hb.2,hc.1,hc.2,hd.1,hd.2,he.1,he.2,hf.1,hf.2]
  have w4 : a + 9*b + 2*c - 10*e - f = 0 := by
    apply arity_short_multiple _ (x + 7*y - 14*z + 173*a + 109*b + 242*c + 256*d + 78*e + 155*f + 176*t)
    · linear_combination r0 + 7*r1 - 14*r2
    · constructor <;> linarith only [ha.1,ha.2,hb.1,hb.2,hc.1,hc.2,hd.1,hd.2,he.1,he.2,hf.1,hf.2]
  have w5 : 6*a - 2*c - 9*d - 3*e + 4*f = 0 := by
    apply arity_short_multiple _ (5*x - 8*y - 9*z + 278*a + 336*b + 286*c + 315*d + 417*e + 380*f + 336*t)
    · linear_combination 5*r0 - 8*r1 - 9*r2
    · constructor <;> linarith only [ha.1,ha.2,hb.1,hb.2,hc.1,hc.2,hd.1,hd.2,he.1,he.2,hf.1,hf.2]
  have result : a=0 ∧ b=0 ∧ c=0 ∧ d=0 ∧ e=0 ∧ f=0 := by
    refine ⟨?_,?_,?_,?_,?_,?_⟩ <;> linarith only [w0,w1,w2,w3,w4,w5]
  rcases result with ⟨rfl,rfl,rfl,rfl,rfl,rfl⟩
  have tv : 720*t=29*x := by simpa using r0
  have tz : t=0 := by
    apply arity_short_multiple _ (149*t-6*x)
    · linear_combination -6*tv
    · constructor <;> linarith only [ht.1,ht.2]
  exact ⟨rfl,rfl,rfl,rfl,rfl,rfl,tz⟩

theorem arity_broken_port : ¬ (29:ℤ) ∣ 10*(6+12)^2+6*(10^2+12^2) := by decide

end

/-! A common encoder, one transposition in the zone of size eleven.
The kernel of the difference of the two controls is the agreement space.
Only on this space is a separate action tested. The hypotheses about
which reader changes are physical do not follow from this arithmetic. -/
section

theorem relabel_trace_margin (a b c d e f t n : ℤ)
    (ha : 0 ≤ a ∧ a ≤ 1) (hb : 0 ≤ b ∧ b ≤ 1) (hc : 0 ≤ c ∧ c ≤ 1)
    (hd : 0 ≤ d ∧ d ≤ 1) (he : 0 ≤ e ∧ e ≤ 1) (hf : 0 ≤ f ∧ f ≤ 1)
    (ht : 0 ≤ t ∧ t ≤ 6)
    (size : 40*a + 48*b + 50*c + 75*d + 72*e + 90*f + 60*t = 31*n) :
    25*(961-16*n) <
      24389-128*(4*a + 6*b + 4*c + 6*d + 9*e + 9*f + 6*t) := by
  by_contra h
  have h' : 11284 + 128*a - 4608*b + 4128*c + 6192*d - 6912*e +
      288*f + 192*t ≤ 0 := by
    linarith only [size, h]
  have h1 : b ≥ 1 ∧ e ≥ 1 ∧ c ≤ 0 ∧ d ≤ 0 ∧ f ≤ 0 ∧ a + t ≤ 1 := by
    refine ⟨?_,?_,?_,?_,?_,?_⟩ <;> by_contra! bad <;>
      linarith only [h',ha.1,hb.2,hc.1,hd.1,he.2,hf.1,ht.1,bad]
  have h2 : b = 1 ∧ e = 1 ∧ c = 0 ∧ d = 0 ∧ f = 0 ∧ a + t ≤ 1 := by
    clear size h h'
    omega
  rcases h2 with ⟨rfl,rfl,rfl,rfl,rfl,hat⟩
  have low : n ≥ 4 := by linarith only [size,ha.1,ht.1]
  have high : n ≤ 5 := by linarith only [size,hat,ha.1]
  have b1 : n = 4 ∨ n = 5 := by omega
  have b2 : a = 0 ∨ a = 1 := by omega
  rcases b1 with rfl|rfl <;> rcases b2 with rfl|rfl <;> revert size <;> norm_num <;>
    intro eq <;> omega

theorem relabel_trace_divisors (n m x y : ℤ)
    (hm : 0 ≤ m ∧ m ≤ 74)
    (gap : 25*(961-16*n) < 24389-128*m)
    (hx : 0 ≤ x ∧ x ≤ 31) (hxodd : ∃ k : ℤ, x = 2*k + 1)
    (hy : 0 ≤ y ∧ y ≤ 961-16*n)
    (prod : 24389-128*m = x*y) :
    m = 0 ∨ m = 22 ∨ m = 29 ∨ m = 49 ∨ m = 58 ∨ m = 60 := by
  have big : 25 < x := by
    by_contra! bad
    have aux := mul_le_mul_of_nonneg_right bad hy.1
    linarith only [gap, prod, aux, hy.2]
  have h : x = 27 ∨ x = 29 ∨ x = 31 := by omega
  clear hx hxodd hy gap big
  rcases h with rfl | rfl | rfl
  · have eq : m = 22 + 27*(20775 - 109*m - 23*y) := by linarith only [prod]
    clear prod
    generalize 20775 - 109*m - 23*y = z at eq
    omega
  · have eq : m = 29*(841*17 - 75*m - 17*y) := by linarith only [prod]
    clear prod
    generalize 841*17 - 75*m - 17*y = z at eq
    omega
  · have eq : m = 29 + 31*(6293 - 33*m - 8*y) := by linarith only [prod]
    clear prod
    generalize 6293 - 33*m - 8*y = z at eq
    omega

theorem relabel_trace_residue (a b c d e f t n m : ℤ)
    (ha : 0 ≤ a ∧ a ≤ 1) (hb : 0 ≤ b ∧ b ≤ 1) (hc : 0 ≤ c ∧ c ≤ 1)
    (hd : 0 ≤ d ∧ d ≤ 1) (he : 0 ≤ e ∧ e ≤ 1) (hf : 0 ≤ f ∧ f ≤ 1)
    (ht : 0 ≤ t ∧ t ≤ 6)
    (size : 40*a + 48*b + 50*c + 75*d + 72*e + 90*f + 60*t = 31*n)
    (mass : 4*a + 6*b + 4*c + 6*d + 9*e + 9*f + 6*t = m)
    (hs : m = 0 ∨ m = 22 ∨ m = 29 ∨ m = 49 ∨ m = 58 ∨ m = 60) :
    m = 0 := by
  let z := 4*a + 5*b + 5*c + 7*d + 7*e + 9*f + 6*t - 3*n
  have rem : m = 31*z - 5*b - c + 14*d + 8*e := by
    dsimp [z]
    linarith only [size,mass]
  clear size
  generalize z = k at rem
  have small : -6 ≤ -5*b - c + 14*d + 8*e ∧ -5*b - c + 14*d + 8*e ≤ 22 := by omega
  have hh : m = 0 ∨ m = 22 := by
    clear mass
    have db : d = 0 ∨ d = 1 := by omega
    have eb : e = 0 ∨ e = 1 := by omega
    have bb : b = 0 ∨ b = 1 := by omega
    rcases db with rfl | rfl <;> rcases eb with rfl | rfl <;>
      rcases bb with rfl | rfl <;> omega
  rcases hh with h | h
  · exact h
  · have h1 : b = 0 ∧ c = 0 ∧ d = 1 ∧ e = 1 := by
      clear mass hs
      omega
    rcases h1 with ⟨rfl, rfl, rfl, rfl⟩
    clear hs rem small
    omega

/-- Dimension and character on the *agreement* block. The two integer
factors are the absolute traces of orthogonal involutions, bounded by
the actual dimensions on that block. No character of a product on the
disagreement block is assumed. -/
theorem relabel_agreement (a b c d e f t v x y : ℤ)
    (ha : 0 ≤ a ∧ a ≤ 1) (hb : 0 ≤ b ∧ b ≤ 1) (hc : 0 ≤ c ∧ c ≤ 1)
    (hd : 0 ≤ d ∧ d ≤ 1) (he : 0 ≤ e ∧ e ≤ 1) (hf : 0 ≤ f ∧ f ≤ 1)
    (ht : 0 ≤ t ∧ t ≤ 6)
    (dimEq : 31^3 - (640*a + 768*b + 800*c + 1200*d + 1152*e + 1440*f + 960*t) = 31*v)
    (hx : 0 ≤ x ∧ x ≤ 31) (hxodd : ∃ k : ℤ, x = 2*k + 1)
    (hy : 0 ≤ y ∧ y ≤ v)
    (traceEq : 29^3 - (512*a + 768*b + 512*c + 768*d + 1152*e + 1152*f + 768*t) = x*y) :
    v = 961 ∧ a = 0 ∧ b = 0 ∧ c = 0 ∧ d = 0 ∧ e = 0 ∧ f = 0 ∧ t = 0 := by
  let s := 40*a + 48*b + 50*c + 75*d + 72*e + 90*f + 60*t
  let m := 4*a + 6*b + 4*c + 6*d + 9*e + 9*f + 6*t
  let n := 2*(961-v) - s
  have size : 40*a + 48*b + 50*c + 75*d + 72*e + 90*f + 60*t = 31*n := by
    dsimp [n,s]
    linarith only [dimEq]
  have vd : 961-16*n = v := by
    dsimp [n,s]
    linarith only [dimEq]
  have bnd : 0 ≤ m ∧ m ≤ 74 := by
    dsimp [m]
    constructor <;> linarith only [ha,hb,hc,hd,he,hf,ht]
  have left := relabel_trace_margin a b c d e f t n ha hb hc hd he hf ht size
  have eqn : 24389-128*m = x*y := by
    dsimp [m]
    linarith only [traceEq]
  have hs := relabel_trace_divisors n m x y bnd left hx hxodd (by rw [vd]; exact hy) eqn
  have zero := relabel_trace_residue a b c d e f t n m ha hb hc hd he hf ht size rfl hs
  dsimp [m] at zero
  have z0 : a = 0 ∧ b = 0 ∧ c = 0 ∧ d = 0 ∧ e = 0 ∧ f = 0 ∧ t = 0 := by
    clear dimEq eqn bnd left hs size vd
    omega
  exact ⟨by linarith only [dimEq,z0],z0⟩

end

/-! Locality at a read cut is a statement about a family of operations.
The finite integer replay provides the wire matching and the isolation
of entries. These lemmas give the general algebraic implications. -/
section
variable {R V : Type*}

/-- A change of sign on the same two pair labels can be represented on
the pair alone only if it is independent of the spectator. -/
theorem relabel_signature (s : R → V → ℝ) (x y : V) (k l : ℝ)
    (entry : ∀ r, s r x * s r y * k = l) (nonzero : k ≠ 0) :
    ∀ r u, s r x * s r y = s u x * s u y := by
  intro r u
  exact mul_right_cancel₀ nonzero ((entry r).trans (entry u).symm)

/-- One exchange of vertices fixes the local member if proportional
signatures for the chosen exchanges are actually equal. -/
theorem relabel_fixed_entry {G : Type*} (s : G → R → V → ℝ)
    (x y : V) (k : ℝ) (l : G → ℝ)
    (entry : ∀ g r, s g r x * s g r y * k = l g)
    (same : (∀ g r u, s g r x * s g r y = s g u x * s g u y) →
       ∀ g r, s g r x * s g r y = 1) (o : R) :
    ∀ g, l g = k := by
  intro g
  rw [← entry g o]
  by_cases hk : k = 0
  · simp [hk]
  have eqn := same (fun h => relabel_signature (s h) x y k (l h) (entry h) hk)
  rw [eqn, one_mul]

/-- A generator fixing all translates of an operation also fixes it
after conjugation. Orbit locality, not pointwise symmetry, is the input. -/
theorem relabel_conjugate {G X : Type*} [Group G]
    (act : G → X → X) (unit : ∀ x, act 1 x = x)
    (comp : ∀ g h x, act (g*h) x = act g (act h x))
    (s g : G) (x : X) (fixed : ∀ h, act s (act h x) = act h x) :
    act (g*s*g⁻¹) x = x := by
  rw [comp, comp, fixed, ← comp, mul_inv_cancel, unit]

/-- Two input names cannot be related by a
turn on the pair alone if it has to give opposite answers on the same entry. -/
theorem relabel_opposite (k l : ℝ) (one : k = l) (other : -k = l) : k = 0 := by
  linarith

/-- All matrix units on the agreement space are generated by turns
across the two nonempty halves of an actual sharp control, and the
control itself. U i j denotes a matrix unit with any common spectator. -/
theorem relabel_turn_units {A : Type*} [Ring A]
    (U : V → V → A) (K : A) (yes : V → Prop) (localOp : A → Prop)
    (mul : ∀ x y, localOp x → localOp y → localOp (x*y))
    (sub : ∀ x y, localOp x → localOp y → localOp (x-y))
    (prod : ∀ i j k, U i j * U j k = U i k)
    (keep : ∀ i j, yes i → K * U i j = U i j)
    (kill : ∀ i j, ¬ yes i → K * U i j = 0)
    (control : localOp K)
    (turn : ∀ i j, yes i → ¬ yes j → localOp (U i j + U j i))
    (ia ib : V) (ya : yes ia) (nb : ¬ yes ib) :
    ∀ i j, localOp (U i j) := by
  have cross : ∀ i j, yes i → ¬ yes j → localOp (U i j) ∧ localOp (U j i) := by
    intro i j hi hj
    have h := turn i j hi hj
    have h1 := mul _ _ control h
    rw [mul_add, keep i j hi, kill j i hj, add_zero] at h1
    exact ⟨h1, by simpa only [add_sub_cancel_left] using sub _ _ h h1⟩
  intro i j
  by_cases hi : yes i
  · by_cases hj : yes j
    · rw [← prod i ib j]
      exact mul _ _ (cross i ib hi nb).1 (cross j ib hj nb).2
    · exact (cross i j hi hj).1
  · by_cases hj : yes j
    · exact (cross j i hj hi).2
    · rw [← prod i ia j]
      exact mul _ _ (cross ia i ya hi).2 (cross ia j ya hj).1

variable [Fintype V]

/-- In a spectator block of a commuting matrix the two relevant sums
contain no other possible contributions. -/
theorem relabel_isolate (S K : Matrix V V ℝ) (i j : V)
    (comm : S*K = K*S)
    (lhs : ∀ w, w ≠ i → S i w * K w j = 0)
    (rhs : ∀ w, w ≠ j → K i w * S w j = 0)
    (different : S i i ≠ S j j) : K i j = 0 := by
  have eqn := congrArg (fun A : Matrix V V ℝ => A i j) comm
  change (S*K) i j = (K*S) i j at eqn
  rw [Matrix.mul_apply, Matrix.mul_apply, Finset.sum_eq_single i (fun w _ h => lhs w h)
        (by simp), Finset.sum_eq_single j (fun w _ h => rhs w h) (by simp)] at eqn
  exact (mul_eq_zero.mp (show (S i i - S j j)*K i j = 0 by
    rw [sub_mul,eqn,mul_comm,sub_self])).resolve_left (sub_ne_zero.mpr different)

/-- The last step of entry elimination. Row b may be in a different
spectator block than the source index i. -/
theorem relabel_single_channel (S K : Matrix V V ℝ) (b i j : V)
    (comm : S*K = K*S)
    (lhs : ∀ w, w ≠ i → S b w * K w j = 0)
    (rhs : ∀ w, K b w * S w j = 0)
    (connected : S b i ≠ 0) : K i j = 0 := by
  have eqn := congrArg (fun A : Matrix V V ℝ => A b j) comm
  change (S*K) b j = (K*S) b j at eqn
  rw [Matrix.mul_apply, Matrix.mul_apply, Finset.sum_eq_single i (fun w _ h => lhs w h)
       (by simp), Finset.sum_eq_zero (fun w _ => rhs w)] at eqn
  exact (mul_eq_zero.mp eqn).resolve_left connected

end

/-! The five joint outcomes have pair dimensions 1,30,30,708,192.
Projection to the recorded four outcomes and preservation of the
full multiplicity give two different maps on the final two entries. -/
section

/-- Coarsening while preserving the paid multiplicity on the two
occupied inputs. -/
theorem relabel_trace_average (a h y : ℝ) :
    900*y = 708*a + 192*h ↔ y = a + (16:ℝ)/75*(h-a) := by
  constructor <;> intro he <;> linarith

/-- The same rooted response cannot determine both full trace weights.
This holds even if the proposed evaluation is nonlinear. -/
theorem relabel_no_descent (score : ℝ → ℝ) (v : ℝ)
    (dropH : score v = 708*v) (keep : score v = 708*v+192) : False := by
  linarith

/-- Only a *given* common positive lift of the visible occupations is
covered here. Positivity leaves no freedom on the last input if both
individual occupancy questions are lifted unchanged. -/
theorem relabel_lift (a b c d : ℝ) (ha : 0 ≤ a) (hb : 0 ≤ b) (hc : 0 ≤ c)
    (unit : a+b+c+d=1) (first : c+d=1) (last : b+d=1) :
    ∀ x y z w : ℝ, a*x+b*y+c*z+d*w = w := by
  have za : a=0 := by linarith
  have zb : b=0 := by linarith
  have zc : c=0 := by linarith
  have zd : d=1 := by linarith
  simp [za,zb,zc,zd]

/-- On the four visible entries with strictly positive masses, a vanishing
error forces equality of all four decisions. The fifth does not occur. -/
theorem relabel_four_outcomes (u v w z a b c d : ℝ)
    (hu : 0 < u) (hv : 0 < v) (hw : 0 < w) (hz : 0 < z)
    (zero : u*a^2+v*b^2+w*c^2+z*d^2=0) : a=0 ∧ b=0 ∧ c=0 ∧ d=0 := by
  have ha : 0 ≤ u*a^2 := by positivity
  have hb : 0 ≤ v*b^2 := by positivity
  have hc : 0 ≤ w*c^2 := by positivity
  have hd : 0 ≤ z*d^2 := by positivity
  refine ⟨?_,?_,?_,?_⟩ <;> by_contra bad
  · have h : 0 < u*a^2 := mul_pos hu (sq_pos_of_ne_zero bad)
    linarith
  · have h : 0 < v*b^2 := mul_pos hv (sq_pos_of_ne_zero bad)
    linarith
  · have h : 0 < w*c^2 := mul_pos hw (sq_pos_of_ne_zero bad)
    linarith
  · have h : 0 < z*d^2 := mul_pos hz (sq_pos_of_ne_zero bad)
    linarith

/-- All continuous projective velocities in a fixed diagonal algebra vanish. -/
theorem relabel_diagonal_tangent (a v : ℝ) (sharp : a*a=a)
    (tangent : a*v+v*a=v) : v=0 := by
  have h : a*(a-1)=0 := by linear_combination sharp
  rcases mul_eq_zero.mp h with h0|h1
  · simpa [h0] using tangent.symm
  · rw [sub_eq_zero.mp h1] at tangent
    linarith

/-- Agreement on the four atoms leaves exactly one possible relative
source defect. The weights are computed before the common factor 31. -/
theorem relabel_source (r a b : ℝ) (hr : 0 < r + 192*a) :
    (r+192*b)/(r+192*a)=1 ↔ b=a := by
  rw [div_eq_iff hr.ne']
  constructor <;> intro h <;> linarith

/-- The optional active transposition on the old slots leaves only
triples of three distinct nonblank zones as possible disagreements.
This numerical conclusion also applies to a signed excess of ranks. -/
theorem relabel_old_swap (t n : ℤ) (bounds : -6 ≤ t ∧ t ≤ 6)
    (size : 960*t=31*n) : t=0 := by
  have h : t = 31*(31*t-n) := by linarith
  generalize 31*t-n = z at h
  clear size
  omega

/-- When both calibrations of the first field use the same positive
second coefficient, their Einstein residuals on the fixed solution
coincide only at the common normalization. -/
theorem relabel_field_test (x y : ℝ) (h : 0 < x+y) :
    1/3 - 3*(x*(1/15)^2+y*(7/15)^2)/(x+y) = 8*(x-y)/(25*(x+y)) := by
  field_simp
  ring

theorem relabel_reverse_test (x y : ℝ) (h : 0 < x+4*y) :
    1/3 - (3/2)*5*((x+y)/(9*(x+4*y))) = (y-x)/(2*(x+4*y)) := by
  generalize he : x+4*y = s at *
  field_simp
  linarith

/-- A mismatch has a uniform gap, measured directly on both solutions
and independent of the choice of any of the four visible decisions. -/
theorem relabel_field_gap (x y r : ℝ) (small : 0 < r) (big : r ≤ 769)
    (gap : (x = r ∧ y = r+192) ∨ (x = r+192 ∧ y = r)) :
    768/21625 ≤ |8*(x-y)/(25*(x+y))| ∧
    96/4613 ≤ |(y-x)/(2*(x+4*y))| := by
  have xy : 0 < 25*(x+y) := by rcases gap with h|h <;> linarith
  have z : 0 < 2*(x+4*y) := by rcases gap with h|h <;> linarith
  rw [abs_div, abs_of_pos xy, abs_div, abs_of_pos z,
      le_div_iff₀ xy, le_div_iff₀ z]
  rcases gap with ⟨hx,hy⟩|⟨hx,hy⟩
  · rw [abs_of_neg (show 8*(x-y)<0 by linarith), abs_of_pos (show 0<y-x by linarith)]
    constructor <;> linarith
  · rw [abs_of_pos (show 0<8*(x-y) by linarith), abs_of_neg (show y-x<0 by linarith)]
    constructor <;> linarith

end

section
open scoped Kronecker


/-- Read two old matrix entries, one diagonal and one directed edge of a
four-cycle.  No old name or unused control column is discarded. -/
theorem execution_amplitude {ι κ μ : Type*} [Fintype μ] [Fintype κ] [DecidableEq ι]
    [DecidableEq κ] (A B : Matrix μ ι ℝ) (X Y : Matrix κ κ ℝ)
    (unit : ((A ⊗ₖ X)+(B ⊗ₖ Y))ᴴ * ((A ⊗ₖ X)+(B ⊗ₖ Y)) = 1)
    (ux : Xᴴ*X=1) (uy : Yᴴ*Y=1)
    (e f : κ) (ne : e≠f)
    (dx : (Xᴴ*Y) e e=0) (dy : (Yᴴ*X) e e=0)
    (xy : (Xᴴ*Y) e f=1) (yx : (Yᴴ*X) e f=0) :
    Aᴴ*A+Bᴴ*B=1 ∧ Aᴴ*B=0 := by
  simp only [conjTranspose_add,conjTranspose_kronecker,Matrix.add_mul,
    Matrix.mul_add,← mul_kronecker_mul,ux,uy] at unit
  constructor
  · ext i j
    have z := congrArg (fun M => M (i,e) (j,e)) unit
    simp only [Matrix.add_apply,kronecker_apply,dx,dy] at z
    simpa [one_apply] using z
  · ext i j
    have z := congrArg (fun M => M (i,e) (j,f)) unit
    simp only [Matrix.add_apply,kronecker_apply,xy,yx] at z
    simpa [one_apply,ne] using z

/-- With no new output port a coherent two-command pulse is exactly a
projective switch followed by a common change of the memory frame. -/
theorem execution_unitary_rule {ι : Type*} [Fintype ι] [DecidableEq ι]
    (A B : Matrix ι ι ℝ) (norm : Aᴴ*A+Bᴴ*B=1) (cross : Aᴴ*B=0) :
    let V := A+B
    let J := Bᴴ*B
    Vᴴ*V=1 ∧ V*Vᴴ=1 ∧ Jᴴ=J ∧ J*J=J ∧ V*(1-J)=A ∧ V*J=B := by
  intro V J
  have back : Bᴴ*A=0 := by
    have z := congrArg Matrix.conjTranspose cross
    rwa [conjTranspose_mul,conjTranspose_conjTranspose,conjTranspose_zero] at z
  have iso : Vᴴ*V=1 := by
    unfold V
    rw [conjTranspose_add,Matrix.add_mul,Matrix.mul_add,Matrix.mul_add,
        cross,back,add_zero,zero_add,norm]
  have onto : V*Vᴴ=1 := mul_eq_one_comm.mp iso
  have j : Vᴴ*B=J := by
    unfold V
    rw [conjTranspose_add,Matrix.add_mul,cross,zero_add]
  have vb : V*J=B := by rw [← j,← Matrix.mul_assoc,onto,Matrix.one_mul]
  refine ⟨iso,onto,?_,?_,?_,vb⟩
  · unfold J
    rw [conjTranspose_mul,conjTranspose_conjTranspose]
  · calc
      J*J = (Vᴴ*B)ᴴ*(Vᴴ*B) := by
        rw [j]
        unfold J
        rw [conjTranspose_mul,conjTranspose_conjTranspose]
      _ = J := by
        rw [conjTranspose_mul,conjTranspose_conjTranspose,Matrix.mul_assoc,
          ← Matrix.mul_assoc V,onto,Matrix.one_mul]
  · rw [Matrix.mul_sub,Matrix.mul_one,vb]
    exact add_sub_cancel_right A B

/-- The choice on different cells of a connected continuous family
cannot change its trace by jumping between natural-number ranks. -/
theorem execution_fixed_rank {T : Type*} [TopologicalSpace T] [PreconnectedSpace T]
    (r : T → ℕ) (h : Continuous r) (x y : T) : r x = r y := by
  exact (isPreconnected_range h).subsingleton (Set.mem_range_self x) (Set.mem_range_self y)

/-- A square with the same control at two different vertices.  The X
branch returns every old name and the Y branch has zero regular trace.
No relation to the projector of a different command is used. -/
theorem execution_square {ι κ : Type*} [Fintype ι] [DecidableEq ι] [Fintype κ]
    (J : Matrix ι ι ℝ) (X Y U : Matrix κ κ ℝ)
    (sharp : J*J=J) (symm : Jᴴ=J) (free : trace (Yᴴ*U)=0) :
    trace ((((1-J) ⊗ₖ X)+(J ⊗ₖ Y))ᴴ * (((1-J) ⊗ₖ X)+(J ⊗ₖ U))) =
      (trace (1 : Matrix ι ι ℝ)-trace J)*trace (Xᴴ*X) := by
  have ab : (1-J)*J=0 := by rw [Matrix.sub_mul,Matrix.one_mul,sharp,sub_self]
  have ba : J*(1-J)=0 := by rw [Matrix.mul_sub,Matrix.mul_one,sharp,sub_self]
  have aa : (1-J)*(1-J)=1-J := by rw [Matrix.mul_sub,Matrix.mul_one,ab,sub_zero]
  simp only [conjTranspose_add,conjTranspose_kronecker,conjTranspose_sub,conjTranspose_one,
    symm,Matrix.add_mul,Matrix.mul_add,← mul_kronecker_mul,aa,ab,ba,sharp,trace_add,
    trace_kronecker,trace_zero,trace_sub,free,mul_zero,zero_mul,add_zero]

/-- The difference of the two fourth moments tests the rank difference,
even though the role permutation alone only commutes with both blocks. -/
theorem execution_moment (u v a b base c : ℝ) (hc : 0<c) (h : 0<u+v) :
    (base-c*(u*a-v*b)=base-c*(u*b-v*a)) ↔ a=b := by
  constructor
  · intro eq
    have d : c*(u+v)*(a-b)=0 := by
      linear_combination -eq
    exact sub_eq_zero.mp ((mul_eq_zero.mp d).resolve_left (mul_pos hc h).ne')
  · rintro rfl
    rfl

theorem execution_slots (q t a b : ℝ) :
    ((1+q*t)*a-(q+t)*b)+((1+q*t)*b-(q+t)*a)=(1-q)*(1-t)*(a+b) ∧
    ((1+q*t)*a-(q+t)*b)-((1+q*t)*b-(q+t)*a)=(1+q)*(1+t)*(a-b) ∧
    (q*a-b)+(q*b-a)= -(1-q)*(a+b) := by
  constructor
  · ring
  constructor <;> ring

/-- A single unit of total rank is enough. The long part may depend
on every old direction regardless of the rank difference. -/
theorem execution_tail (d gain rem total : ℝ) (unit : 1 ≤ d)
    (short : 788/10000000 ≤ gain) (far : gain ≤ 2456/1000000)
    (tail : |rem| ≤ (15/10000000)*d + 18/1000000)
    (split : total=gain*d+rem) :
    (59/1000000)*d < total ∧ total < (25/10000)*d := by
  rw [abs_le] at tail
  have pos : 0 ≤ d := by linarith
  constructor
  · linarith [mul_le_mul_of_nonneg_right short pos]
  · linarith [mul_le_mul_of_nonneg_right far pos]

/-- On the complete clock one can repeat either of the two controls.
If a physical price bound holds for just these two alternatives, even
with a tolerance below one rank step, the weights must agree. -/
theorem execution_repeat {A : Type*} (r : A → ℕ) (B : A → A → ℝ)
    (a b : A) (gap tol : ℝ) (small : tol < gap)
    (step : ∀ i j k l, r i+r j < r k+r l → gap ≤ B i j-B k l)
    (aa : B a b ≤ B a a + tol) (bb : B a b ≤ B b b + tol) : r a = r b := by
  rcases lt_trichotomy (r a) (r b) with h|h|h
  · linarith [step a b b b (by omega)]
  · exact h
  · linarith [step a b a a (by omega)]

/-- Enlarging the rank sum favours opposite programs on the two
horizons. There cannot be a single simultaneous minimizer. -/
theorem execution_no_prefix_min {A : Type*} (r : A → ℕ)
    (early late : A → ℝ)
    (prior : ∀ i j, r i < r j → early i < early j)
    (whole : ∀ i j, r i < r j → late j < late i)
    (i j : A) (diff : r i < r j) :
    ¬ ∃ a, (∀ b, early a ≤ early b) ∧ (∀ b, late a ≤ late b) := by
  rintro ⟨a,h,k⟩
  rcases lt_or_ge (r i) (r a) with lt|ge
  · exact (prior _ _ lt).not_ge (h i)
  · exact (whole a j (lt_of_le_of_lt ge diff)).not_ge (k j)

/-- Reindexing the old right name preserves an open step. A closed
endpoint would require the residual right multiplier to be one. -/
theorem execution_open_lift {G : Type*} [Group G] (g r q t : G) :
    g*r*t = g*q*(q⁻¹*r*t) ∧ (g*r*t=g*q ↔ q⁻¹*r*t=1) := by
  have h : g*r*t = g*q*(q⁻¹*r*t) := by
    rw [← mul_assoc,← mul_assoc, mul_assoc g q q⁻¹,mul_inv_cancel,mul_one]
  refine ⟨h, ?_⟩
  rw [h]
  constructor
  · intro eq
    exact mul_left_cancel (eq.trans (mul_one (g*q)).symm)
  · intro eq
    rw [eq,mul_one]

/-- The normalized edge exponent fixes the endpoint correction in
the inclusive history cost. -/
theorem execution_path_cost {A : Type*} (C : A → A → ℝ) (I : A → ℝ)
    (v : ℕ → A) (n : ℕ) :
    2*((∑ i ∈ Finset.range n, C (v i) (v (i+1))) -
        (∑ i ∈ Finset.range (n+1), I (v i))) =
      (∑ i ∈ Finset.range n, (2*C (v i) (v (i+1))-I (v i)-I (v (i+1)))) -
      I (v 0)-I (v n) := by
  induction n with
  | zero => simp; ring
  | succ n ih =>
    rw [Finset.sum_range_succ,Finset.sum_range_succ (fun i => I (v i)) (n+1),
        Finset.sum_range_succ (fun i => 2*C (v i) (v (i+1))-I (v i)-I (v (i+1))) n]
    linarith


/-- In any compact permitted family every realized rank pair has its
own local minimum, even if all the smooth internal settings are free. -/
theorem execution_local_optimum {X : Type*} [TopologicalSpace X] [CompactSpace X]
    (r : X → ℕ × ℕ) (hr : Continuous r) (cost : X → ℝ) (hc : Continuous cost)
    (x : X) :
    ∃ y, r y = r x ∧ (∀ z, r z = r x → cost y ≤ cost z) ∧
      ∃ U : Set X, IsOpen U ∧ y ∈ U ∧ ∀ z ∈ U, cost y ≤ cost z := by
  let S := r ⁻¹' {r x}
  have closed : IsClosed S := isClosed_singleton.preimage hr
  have opened : IsOpen S := hr.isOpen_preimage _ (isOpen_discrete _)
  have nonempty : S.Nonempty := ⟨x,rfl⟩
  obtain ⟨y,hy,hm⟩ := closed.isCompact.exists_isMinOn nonempty hc.continuousOn
  exact ⟨y,hy,fun z hz => hm hz,S,opened,hy,fun z hz => hm hz⟩

/-- Even if the two right derivatives of the minimum are realized by
different optimizers, every common ratio interval is preserved. -/
theorem execution_envelope {A : Type*} (f g : A → ℝ) (i j : A)
    (a b : ℝ) (pos : 0 ≤ a)
    (bounds : ∀ t, a*g t < f t ∧ f t < b*g t)
    (mf : ∀ t, f i ≤ f t) (mg : ∀ t, g j ≤ g t) :
    a*g j < f i ∧ f i < b*g j := by
  exact ⟨lt_of_le_of_lt (mul_le_mul_of_nonneg_left (mg i) pos) (bounds i).1,
    lt_of_le_of_lt (mf j) (bounds j).2⟩

/-- Contrast with a GLOBAL comparison. If a maximal-rank pair is
admitted, no smaller total rank survives a sub-step price tolerance. -/
theorem execution_global_optimum {A : Type*} (r s : A → ℕ) (cost : A → ℝ)
    (D : ℕ) (size : ∀ u, r u ≤ D ∧ s u ≤ D)
    (x y : A) (whole : r y = D ∧ s y = D)
    (gap tol : ℝ) (small : tol < gap)
    (step : ∀ u v, r u+s u < r v+s v → gap ≤ cost u-cost v)
    (valid : cost x ≤ cost y + tol) : r x = D ∧ s x = D := by
  by_contra h
  have who := size x
  have d : r x+s x < r y+s y := by omega
  linarith [step x y d]

/-- If P and Q are close projections, the intertwiner below is close
to the identity. An actual inverse suffices for trace invariance. -/
theorem execution_trace_transport {ι : Type*} [Fintype ι] [DecidableEq ι]
    (P Q T : Matrix ι ι ℝ) (hp : P*P=P) (hq : Q*Q=Q)
    (inv : (Q*P+(1-Q)*(1-P))*T=1) :
    trace P=trace Q := by
  let V := Q*P+(1-Q)*(1-P)
  have alt : V*T=1 := inv
  have back : T*V=1 := mul_eq_one_comm.mp alt
  have a : (1-P)*P=0 := by rw [Matrix.sub_mul,Matrix.one_mul,hp,sub_self]
  have b : Q*(1-Q)=0 := by rw [Matrix.mul_sub,Matrix.mul_one,hq,sub_self]
  have link : V*P=Q*V := by
    unfold V
    rw [Matrix.add_mul,Matrix.mul_assoc, hp, Matrix.mul_assoc, a, Matrix.mul_zero,
      Matrix.mul_add, ← Matrix.mul_assoc, hq, ← Matrix.mul_assoc, b, Matrix.zero_mul]
  calc
    trace P = trace (T*V*P) := by rw [back,Matrix.one_mul]
    _ = trace Q := by
      rw [Matrix.mul_assoc,link,← Matrix.mul_assoc,trace_mul_comm,← Matrix.mul_assoc,
          alt,Matrix.one_mul]


/-- Pre- and post-processing on the paid control, with no access to
the old name, cannot change the total weight of the Y coefficient.
Even permutations mixing the meter labels obey this identity. -/
theorem execution_one_port {ι : Type*} [Fintype ι] [DecidableEq ι]
    (L R B : Matrix ι ι ℝ) (hl : Lᴴ*L=1) (hr : R*Rᴴ=1) :
    trace ((L*B*R)ᴴ * (L*B*R)) = trace (Bᴴ*B) := by
  rw [conjTranspose_mul,conjTranspose_mul]
  have e : (Rᴴ*(Bᴴ*Lᴴ))*(L*B*R) = Rᴴ*((Bᴴ*B)*R) := by
    simp only [Matrix.mul_assoc]
    rw [← Matrix.mul_assoc Lᴴ L,hl,Matrix.one_mul]
  rw [e,trace_mul_comm,Matrix.mul_assoc,hr,Matrix.mul_one]

/-- After a common pulse, the old name has two distinguishable
outputs. Exact programming by independent pure controls forces
orthogonality of programs for inequivalent unitary operations. -/
theorem execution_distinct_program {ι : Type*} [Fintype ι] [DecidableEq ι]
    (U V : Matrix ι ι ℝ) (h : U*Uᴴ=1) (s t : ℝ)
    (composition : s • (1 : Matrix ι ι ℝ) = t • (Uᴴ*V))
    (distinct : ∀ c : ℝ, V ≠ c • U) : s = 0 := by
  have step := congrArg (fun M => U*M) composition
  simp only [Matrix.mul_smul,Matrix.mul_one,← Matrix.mul_assoc,h,Matrix.one_mul] at step
  by_cases hzero : t = 0
  · rw [hzero,zero_smul] at composition
    have u0 : U ≠ 0 := by
      intro z
      rw [z,Matrix.zero_mul] at h
      have vz : V=0 := by rw [← Matrix.one_mul V,← h,Matrix.zero_mul]
      exact distinct 0 (by rw [zero_smul,vz])
    rw [hzero,zero_smul] at step
    exact (smul_eq_zero.mp step).resolve_right u0
  · exfalso
    apply distinct (t⁻¹ * s)
    rw [mul_smul,step,← mul_smul,inv_mul_cancel₀ hzero,one_smul]

/-- One fixed programmed apparatus pays all its controls. Equality
of the two aggregate weights requires equal multiplicities of the
two possible orientations of a mixed program. -/
theorem execution_full_program (a b n m k l : ℝ) (different : a ≠ b) :
    let r := n*a + m*b
    let u := r + k*a + l*b
    let v := r + k*b + l*a
    u-v = (k-l)*(a-b) ∧ (u=v ↔ k=l) := by
  intro r u v
  have e : u-v = (k-l)*(a-b) := by unfold u v; ring
  refine ⟨e,?_⟩
  rw [← sub_eq_zero,e,mul_eq_zero,sub_eq_zero,sub_eq_zero]
  simp [different]


/-- Reduce a difference of unconditioned golden responses to a product
over the two real roots, then take the remaining quadratic norm. -/
theorem execution_quartic (a p A B C D : ℝ) (root : a*a=p) (gold : p*p+p=1) :
    let u := A^2+C^2-2*B*D+D^2
    let v := 2*A*C-C^2-B^2+2*B*D-2*D^2
    ((A+C*p)+a*(B+D*p))*((A+C*p)-a*(B+D*p))=u+v*p ∧
      (u+v*p)*(u-v*(1+p))=u^2-u*v-v^2 := by
  intro u v
  constructor
  · unfold u v
    linear_combination -(B+D*p)^2 * root + (C^2-2*B*D+D^2-D^2*p) * gold
  · linear_combination -v^2 * gold

/-- The nonzero unit lower bound is on an integer norm. This step
makes no assumption about a relative error in the full clock price. -/
theorem execution_integer_norm (x y z M : ℝ) (n : ℤ) (nz : n ≠ 0)
    (value : x*y*z=n) (hy : |y| ≤ 1) (hz : |z| ≤ M) :
    1 ≤ |x| * M := by
  have h : (1 : ℤ) ≤ |n| := by
    have := abs_pos.mpr nz
    omega
  have h' : (1 : ℝ) ≤ |(n : ℝ)| := by exact_mod_cast h
  rw [← value,abs_mul,abs_mul] at h'
  calc
    1 ≤ |x| * |y| * |z| := h'
    _ ≤ |x| * 1*M :=
      mul_le_mul (mul_le_mul_of_nonneg_left hy (abs_nonneg _)) hz
        (abs_nonneg _) (by simp)
    _ = |x| * M := by rw [mul_one]

/-- A single calibration of a nonzero rank step and a nonzero
field step has to resolve their ratio, at any common gain. -/
theorem execution_common_scale (scale field rank M upper gap : ℝ)
    (hscale : 0 ≤ scale) (hm : 0 ≤ M) (hrank : |rank| ≤ 1)
    (big : gap ≤ |scale*rank|) (small : |scale*field| ≤ upper)
    (sep : 1 ≤ |field| * M) : gap ≤ upper * M := by
  rw [abs_mul,abs_of_nonneg hscale] at big small
  calc
    gap ≤ scale * |rank| := big
    _ ≤ scale*1 := mul_le_mul_of_nonneg_left hrank hscale
    _ ≤ scale * (|field| * M) := mul_le_mul_of_nonneg_left sep hscale
    _ = (scale * |field|)*M := (mul_assoc _ _ _).symm
    _ ≤ upper*M := mul_le_mul_of_nonneg_right small hm

/-- A field perturbation of either apparatus is uniformly smaller
than even one complete rank step. -/
theorem execution_rank_vs_field (chosen replacement perturbed gap tol : ℝ)
    (step : gap ≤ chosen - replacement)
    (bound : |perturbed-replacement| ≤ tol)
    (tiny : tol < gap) : perturbed < chosen := by
  linarith [(abs_le.mp bound).2]

/-- An additive price with the same contributions on the two schedules
cannot be calibrated, even with a common affine offset, to prices in
strict order. -/
theorem execution_no_affine (u v c d : ℝ) (h : u=v) (lt : c<d) :
    ¬ ∃ a b : ℝ, c=a*u+b ∧ d=a*v+b := by
  rintro ⟨a,b,x,y⟩
  rw [h] at x
  linarith

end

end D0GRExecution
