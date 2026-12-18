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

end D0GRExecution
