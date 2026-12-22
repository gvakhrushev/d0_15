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

section Registration

variable {ι κ : Type*} [Fintype ι] [Fintype κ]

/-- The first trace left by an arbitrary extension on all occupied cells.
Only the actual prepared columns of the recorder are used. -/
theorem registered_trace [DecidableEq ι] [DecidableEq κ]
    (A : Matrix (ι × κ) (ι × κ) ℝ) (N : Matrix ι ι ℝ)
    (B : Matrix κ κ ℝ) (empty : κ) (write : ι → κ)
    (agree : ∀ i b j, A (i,b) (j,empty) =
      if i = j then (if b = write j then 1 else 0) else 0) :
    trace (A * Matrix.of (fun i j : ι × κ =>
      if i.2 = empty then N i.1 j.1 * B empty j.2 else 0)) =
      ∑ i, N i i * B empty (write i) := by
  simp [Matrix.trace, Matrix.diag_apply, Matrix.mul_apply, Fintype.sum_prod_type,
    ite_mul, mul_ite, agree]

variable [DecidableEq ι]

/-- A finite correction on the orthogonal complement of the blank input.
N, R include trivial cell factors. Their actions preserve the split P+Q. -/
theorem blank_transport (A N R P Q : Matrix ι ι ℝ)
    (a : Aᴴ*A = 1) (n : Nᴴ*N = 1)
    (r : Rᴴ*R = 1) (rr : R*Rᴴ = 1)
    (pp : P*P = P) (qp : Q*P = 0) (pq : P*Q = 0)
    (qq : Q*Q = Q) (hp : Pᴴ = P) (hq : Qᴴ = Q)
    (sum : P + Q = 1) (pn : P*N = N*P)
    (pr : P*R = R*P) (qr : Q*R = R*Q) :
    let C := A * (P + N*Rᴴ*Q)
    Cᴴ * C = 1 ∧ C * P = A * P ∧ C * R = A * (R * P + N * Q) := by
  have pr' : P * Rᴴ = Rᴴ * P := by
    have u := congrArg Matrix.conjTranspose pr.symm
    simpa only [conjTranspose_mul, hp] using u
  have z : P * (N * Rᴴ * Q) = 0 := by
    rw [← Matrix.mul_assoc, ← Matrix.mul_assoc, pn, Matrix.mul_assoc N P,
        pr', Matrix.mul_assoc, Matrix.mul_assoc, pq, Matrix.mul_zero, Matrix.mul_zero]
  have z' : (N * Rᴴ * Q)ᴴ * P = 0 := by
    simpa only [conjTranspose_mul, hp, conjTranspose_zero] using congrArg Matrix.conjTranspose z
  have q' : (N * Rᴴ * Q)ᴴ * (N * Rᴴ * Q) = Q := by
    rw [conjTranspose_mul, conjTranspose_mul, hq, conjTranspose_conjTranspose,
        Matrix.mul_assoc Q, Matrix.mul_assoc R Nᴴ, ← Matrix.mul_assoc Nᴴ,
        ← Matrix.mul_assoc Nᴴ, n, Matrix.one_mul, ← Matrix.mul_assoc R, rr,
        Matrix.one_mul, qq]
  dsimp only
  refine ⟨?_, ?_, ?_⟩
  · rw [conjTranspose_mul, ← Matrix.mul_assoc _ A, Matrix.mul_assoc _ Aᴴ A,
        a, Matrix.mul_one, conjTranspose_add, hp, Matrix.add_mul, Matrix.mul_add,
        pp, z, Matrix.mul_add, z', q', add_zero, zero_add, sum]
  · rw [Matrix.mul_assoc, Matrix.add_mul, pp, Matrix.mul_assoc, qp, Matrix.mul_zero,
        add_zero]
  · rw [Matrix.mul_assoc, Matrix.add_mul, pr, Matrix.mul_assoc, qr,
        ← Matrix.mul_assoc _ R, Matrix.mul_assoc N, r, Matrix.mul_one]

omit [DecidableEq ι] in
/-- A field tangent splits into an orientation of the work and the
derivative at fixed orientation. No stationarity is assumed in this identity. -/
theorem recording_covector (F H : Matrix ι ι ℝ →ₗ[ℝ] ℝ)
    (N A dA Nq K T : Matrix ι ι ℝ) (u : ℝ)
    (joint : F (K*N-N*K) + H (K*A-A*K) = 0) :
    F (u • Nq + (K*N-N*K)) + H dA =
      u*(F Nq + H T) + H (dA - (K*A-A*K) - u • T) := by
  simp only [map_add, map_smul, map_sub, smul_eq_mul] at joint ⊢
  linarith

omit [DecidableEq ι] in
/-- Simultaneous conjugation is invisible separately in each full harmonic. -/
theorem orbit_trace (W L K : Matrix ι ι ℝ) (comm : W * L = L * W) :
    trace (L * (K * W - W * K)) = 0 := by
  rw [Matrix.mul_sub, trace_sub, ← Matrix.mul_assoc, trace_mul_comm _ W,
    ← Matrix.mul_assoc W, comm, Matrix.mul_assoc, sub_self]

end Registration

/-- Exact common question, different full derivatives in the frozen
recording implementation. p^3 is a ratio in the old calibrated units. -/
theorem paper_ratio (p : ℝ) (hp : p^2+p=1) (low : 1/2 < p) (hi : p < 1) :
    let g0 := 2*p^2*(6+16*p^2-20*p)
    let g1 := 2*p^2*(4*p-2)
    let x := 8*p^6*(g0+g1)
    let y := 16*p^6*g1
    x = p^3*y ∧ 0 < x ∧ x < y := by
  dsimp only
  have zero : p^2+p-1=0 := by linarith
  have e : 2*p^2*(6+16*p^2-20*p) + 2*p^2*(4*p-2) =
      2*p^3*(2*p^2*(4*p-2)) := by
    calc
      _ = 2*p^3*(2*p^2*(4*p-2)) +
          (-16*p^4+24*p^3-8*p^2)*(p^2+p-1) := by ring
      _ = _ := by rw [zero]; ring
  rw [e]
  have pos : 0 < p := by linarith
  have pos' : 0 < 4*p-2 := by linarith
  have eq : 8*p^6*(2*p^3*(2*p^2*(4*p-2))) = p^3*(16*p^6*(2*p^2*(4*p-2))) := by ring
  rw [eq]
  refine ⟨rfl, by positivity, ?_⟩
  exact mul_lt_of_lt_one_left (by positivity) (pow_lt_one₀ pos.le hi (by decide))

/-- The two calibrated solutions separate the resulting Einstein equations. -/
theorem field_pair_separation (p : ℝ) (hp : p^2+p=1) (hpos : 0 < p) :
    1/3 - 3/2 * (p^2 * (1/225) + (1+p) * (49/225)) = -8*p/25 ∧
    1/3 - 3/2 * (5*(1+p^3)/(9*(4+p^3))) = p^5 ∧
    1/3 - 3/2 * ((p^2 + 4*(1+p))*(1+p^3)/(9*(4+p^3))) = 0 := by
  have z : p^2+p-1=0 := by linarith
  refine ⟨by linarith, ?_, ?_⟩
  · field_simp
    ring_nf
    grind
  · field_simp
    ring_nf
    grind


section PaidReturn

variable {m n : Type*} [Fintype m] [Fintype n] [DecidableEq m] [DecidableEq n]

omit [DecidableEq m] [Fintype n] in
/-- A norm-preserving receipt on the entire embedded old input fixes
the return row, with no choice of its orthogonal completion. -/
theorem exact_return_row (J : Matrix m n ℝ) (R : Matrix n m ℝ)
    (hJ : Jᴴ * J = 1) (hR : R * Rᴴ = 1) (receipt : R * J = 1) : R = Jᴴ := by
  have e : Jᴴ * Rᴴ = 1 := by
    rw [← Matrix.conjTranspose_mul, receipt, conjTranspose_one]
  apply sub_eq_zero.mp
  apply Matrix.self_mul_conjTranspose_eq_zero.mp
  rw [conjTranspose_sub, conjTranspose_conjTranspose, Matrix.sub_mul,
    Matrix.mul_sub, Matrix.mul_sub, receipt, hJ, hR, e, sub_self]

/-- Factorization across a real return. T includes all stages, W the
propagation of old names through all its actual stages. No conclusion
about the trace of the complement is inferred from a correct receipt. -/
theorem complete_return_powers (T : Matrix m m ℝ) (J : Matrix m n ℝ)
    (W : Matrix n n ℝ) (ready : Jᴴ * J = 1)
    (step : T * J = J * W) (t : Tᴴ * T = 1) (w : W * Wᴴ = 1) (k : ℕ) :
    T^k * J = J * W^k ∧ Jᴴ * T^k = W^k * Jᴴ ∧
    trace (T^k) = trace (W^k) + trace (T^k * (1-J*Jᴴ)) := by
  have reverse : Jᴴ * T = W * Jᴴ := by
    have b : Tᴴ * J = J * Wᴴ := by
      calc
        _ = Tᴴ * (J * (W * Wᴴ)) := by rw [w, Matrix.mul_one]
        _ = _ := by rw [← Matrix.mul_assoc J, ← step, ← Matrix.mul_assoc,
                          ← Matrix.mul_assoc, t, Matrix.one_mul]
    simpa only [conjTranspose_mul, conjTranspose_conjTranspose] using
      congrArg Matrix.conjTranspose b
  have lobes : T^k * J = J * W^k ∧ Jᴴ * T^k = W^k * Jᴴ := by
    induction k with
    | zero => simp
    | succ r ih =>
      constructor
      · rw [pow_succ, Matrix.mul_assoc, step, ← Matrix.mul_assoc,
          ih.1, Matrix.mul_assoc, pow_succ]
      · rw [pow_succ, ← Matrix.mul_assoc, ih.2, Matrix.mul_assoc,
          reverse, ← Matrix.mul_assoc, pow_succ]
  refine ⟨lobes.1, lobes.2, ?_⟩
  have h : trace (T^k * (J * Jᴴ)) = trace (W^k) := by
    rw [← Matrix.mul_assoc, lobes.1, trace_mul_comm, ← Matrix.mul_assoc, ready, Matrix.one_mul]
  rw [Matrix.mul_sub, Matrix.mul_one, trace_sub, h]
  ring

/-- The linear insertion for every heat harmonic splits even if
an infinitesimal movement mixes the whole paid space. -/
theorem complete_return_variation (T : Matrix m m ℝ) (J : Matrix m n ℝ)
    (W : Matrix n n ℝ) (H : Matrix m m ℝ) (ready : Jᴴ * J = 1)
    (step : T * J = J * W) (t : Tᴴ * T = 1) (w : W * Wᴴ = 1) (k : ℕ) :
    let Q := 1-J*Jᴴ
    trace (T^k * H) = trace (W^k * (Jᴴ * H * J)) +
        trace (T^k * (Q * H * Q)) := by
  let Q := 1-J*Jᴴ
  have h := complete_return_powers T J W ready step t w k
  have comm : Q * T^k = T^k * Q := by
    unfold Q
    rw [Matrix.sub_mul, Matrix.one_mul, Matrix.mul_sub, Matrix.mul_one,
        Matrix.mul_assoc J, h.2.1, ← Matrix.mul_assoc J, ← h.1, Matrix.mul_assoc]
  have sq : Q * Q = Q := by
    unfold Q
    rw [Matrix.sub_mul, Matrix.one_mul, Matrix.mul_sub, Matrix.mul_one,
        ← Matrix.mul_assoc, Matrix.mul_assoc J Jᴴ, ready, Matrix.mul_one, sub_self, sub_zero]
  have inside : trace (T^k * (Q * H * Q)) = trace (T^k * (Q * H)) := by
    rw [← Matrix.mul_assoc, trace_mul_comm _ Q, ← Matrix.mul_assoc, comm,
        Matrix.mul_assoc, ← Matrix.mul_assoc Q, sq]
  have live : trace (T^k * (J * Jᴴ * H)) = trace (W^k * (Jᴴ * H * J)) := by
    rw [← Matrix.mul_assoc, ← Matrix.mul_assoc, h.1, Matrix.mul_assoc J,
        Matrix.mul_assoc J, trace_mul_comm J]
    simp only [Matrix.mul_assoc]
  change _ = _ + trace (T^k * (Q * H * Q))
  rw [inside, ← live, ← trace_add, ← Matrix.mul_add, ← Matrix.add_mul]
  unfold Q
  rw [add_sub_cancel, Matrix.one_mul]

end PaidReturn

/-- Chronological binary transfer and receipt. All variables are the
actual bits of the paid apparatus, including the unused two labels. -/
def relay (plain z e r s : Bool) : Bool × Bool × Bool × Bool :=
  let r := !r
  let s := !s
  let e := e ^^ z
  let r := r ^^ e
  let e := e ^^ (if plain then s else true)
  let s := s ^^ z
  let e := e ^^ s
  let r := r ^^ e
  let r := r ^^ s
  let s := s ^^ z
  let z := z ^^ s
  (!z, e, r, !s)

theorem relay_all_occupied (plain z e r s : Bool) :
    relay plain z e r s =
       (z ^^ s, if plain then e else e ^^ s, if plain then r ^^ s else r, s) := by
  cases plain <;> cases z <;> cases e <;> cases r <;> cases s <;> rfl

theorem relay_all_old (plain z e r : Bool) :
    relay plain z e r false = (z,e,r,false) := by
  cases plain <;> cases z <;> cases e <;> cases r <;> rfl

/-- The exact mean is nonzero and one normalized matter coefficient
has the opposite sign. No hypothesis about how the apparatus is selected. -/
theorem early_relative_weights (p : ℝ) (hp : p^2+p=1) (pos : 0 < p) :
    let U := 32*p^8 - (2176*p-1344)
    let V := 32*p^8 - (1968*p-1216)
    let η := (19+12*p)/11
    0 < U+V ∧ 1 < η ∧ 2*U = (1-η)*(U+V) ∧ 2*V = (1+η)*(U+V) := by
  dsimp only
  have hi : p < 618035/1000000 := by
    by_contra! bad
    nlinarith
  have hp' : p^2+p-1=0 := by linarith
  have e :
      (32*p^8-(2176*p-1344))+(32*p^8-(1968*p-1216)) = 3392-5488*p := by
    calc
      _ = 3392-5488*p+(64*p^6-64*p^5+128*p^4-192*p^3+320*p^2-512*p+832)*
          (p^2+p-1) := by ring
      _ = _ := by rw [hp']; ring
  rw [e]
  have reduce : 32*p^8 = 416-672*p := by linarith
  rw [reduce]
  exact ⟨by linarith, by linarith, by linarith, by linarith⟩

theorem early_equations_separate (η : ℝ) (pos : 1 < η) :
    1/3-3/2*((1-η)*(1/225)+(1+η)*(49/225)) = -8*η/25 ∧
    1/3-3/2*((1-η)+4*(1+η))*(2/(9*(5+3*η))) = 0 := by
  constructor
  · ring
  · have hp : 0 < 5 + 3*η := by linarith
    field_simp
    ring


section Growing

/-- (Бш2) on the whole paid space. J is the passive inclusion and V is
the actual isometry adding a record. Every extension U of the old columns
has the same squared operator error with respect to this inclusion. -/
theorem growth_gap_certificate {m n : Type*} [Fintype m] [Fintype n] [DecidableEq n]
    (J V : Matrix m n ℝ) (U P : Matrix n n ℝ)
    (j : Jᴴ*J=1) (v : Vᴴ*V=1) (u : Uᴴ*U=1) (p : Pᴴ=P)
    (columns : Jᴴ*V=U*P) :
    (V-J*U)ᴴ*(V-J*U) = 1-P+(1-P) := by
  have one : (J*U)ᴴ*(J*U)=1 := by
    rw [conjTranspose_mul, Matrix.mul_assoc, ← Matrix.mul_assoc Jᴴ,
        j, Matrix.one_mul, u]
  have first : (J*U)ᴴ*V=P := by
    rw [conjTranspose_mul, Matrix.mul_assoc, columns, ← Matrix.mul_assoc,
        u, Matrix.one_mul]
  have second : Vᴴ*(J*U)=P := by
    simpa only [conjTranspose_mul, conjTranspose_conjTranspose, p] using
      congrArg Matrix.conjTranspose first
  rw [conjTranspose_sub, Matrix.sub_mul, Matrix.mul_sub, Matrix.mul_sub,
      v, one, first, second, sub_sub_eq_add_sub, add_sub_assoc]

/-- The physical output can be wider than the old input. Compressing
BEFORE taking the squared norm loses the whole displayed defect. -/
theorem open_edge_defect {m n : Type*} [Fintype m] [Fintype n]
    [DecidableEq m] [DecidableEq n] (J V : Matrix m n ℝ) (j : Jᴴ*J = 1) :
    (J-V)ᴴ*(J-V) = (1-Jᴴ*V)ᴴ*(1-Jᴴ*V) + Vᴴ*(1-J*Jᴴ)*V := by
  rw [conjTranspose_sub, conjTranspose_sub, conjTranspose_one,
      conjTranspose_mul, conjTranspose_conjTranspose, Matrix.sub_mul, Matrix.mul_sub,
      j, Matrix.mul_sub, Matrix.sub_mul, Matrix.one_mul, Matrix.mul_sub, Matrix.mul_one,
      Matrix.mul_sub Vᴴ, Matrix.mul_one, Matrix.sub_mul]
  simp only [Matrix.mul_assoc]
  abel

/-- (Вз14) with any nonnegative determinant cost per unit of paid volume.
x is the number of temporal coordinates removed in the later schedule.
The two remainders come from the full heat (every power of the clock). -/
theorem late_price_strict (b x k c el ee β t : ℝ)
    (hk : 0 < k) (hx : k ≤ x) (hc : 718 ≤ c)
    (hl : el ≤ 51*k) (he : -51*k ≤ ee)
    (pos : 0 < c*b+el) (temp : 0 < β) (pay : 0 ≤ t) :
    Real.log (c*b+el)/β+t*b < Real.log (c*(b+x)+ee)/β+t*(b+x) := by
  have edge : c*b+el < c*(b+x)+ee := by
    nlinarith [mul_nonneg (sub_nonneg.mpr hc) (le_trans hk.le hx)]
  have hlog := div_lt_div_of_pos_right (Real.log_lt_log pos edge) temp
  exact add_lt_add_of_lt_of_le hlog
    (mul_le_mul_of_nonneg_left (le_add_of_nonneg_right (le_trans hk.le hx)) pay)

end Growing

section Mixture

variable {ι : Type*} [Fintype ι] [DecidableEq ι]

/-- The zero replica statistic compresses a projection to a projection.
R is the next refusal in the current input frame. -/
theorem zero_defect_projector (X R : Matrix ι ι ℝ)
    (x : X*X=X) (xh : Xᴴ=X) (r : R*R=R) (rh : Rᴴ=R)
    (eps : trace (X*R*X - X*R*X*(X*R*X))=0) :
    X*R*X*(X*R*X)=X*R*X := by
  have ident : ((1-X)*R*X)ᴴ*((1-X)*R*X) = X*R*X-X*R*X*(X*R*X) := by
    have cp : (1-X)*(1-X) = 1-X := by
      rw [Matrix.sub_mul, Matrix.one_mul, Matrix.mul_sub, Matrix.mul_one, x,
          sub_self, sub_zero]
    rw [conjTranspose_mul, conjTranspose_mul, conjTranspose_sub,
        conjTranspose_one, xh, rh, ← Matrix.mul_assoc, ← Matrix.mul_assoc,
        ← Matrix.mul_assoc, ← Matrix.mul_assoc, Matrix.mul_assoc _ (1-X) (1-X),
        cp, Matrix.mul_sub, Matrix.mul_one, Matrix.sub_mul, Matrix.sub_mul]
    simp only [Matrix.mul_assoc, ← Matrix.mul_assoc X X R, r, x]
  have zero : (1-X)*R*X=0 :=
    trace_conjTranspose_mul_self_eq_zero_iff.mp (by rw [ident, eps])
  have hh : ((1-X)*R*X)ᴴ*((1-X)*R*X)=0 := by rw [zero, Matrix.mul_zero]
  exact (sub_eq_zero.mp (ident.symm.trans hh)).symm

theorem natural_trace (A : Matrix ι ι ℝ) (id : A*A=A) :
    ∃ n : ℕ, trace A = n := by
  have h : IsIdempotentElem A.toLin' := by
    change A.toLin'.comp A.toLin' = A.toLin'
    rw [← Matrix.toLin'_mul, id]
  exact ⟨_, A.trace_toLin'_eq.symm.trans (LinearMap.isProj_range_iff_isIdempotentElem _ |>.mpr h).trace⟩

/-- The conditional refusal on the whole active mixture and the
registered mixture has the same golden value. The excess trace is thus
an irrational multiple of rank, yet a natural number at zero defect. -/
theorem calibrated_defect_no_extra (X R : Matrix ι ι ℝ)
    (x : X*X=X) (xh : Xᴴ=X) (r : R*R=R) (rh : Rᴴ=R)
    (eps : trace (X*R*X - X*R*X*(X*R*X))=0)
    (rate : trace (X*R*X)=ψ^2*trace X) : X=0 := by
  obtain ⟨m,hm⟩ := natural_trace _ (zero_defect_projector X R x xh r rh eps)
  obtain ⟨s,hs⟩ := natural_trace _ x
  rw [hm, hs, Real.goldenConj_sq] at rate
  have h : s=0 := by
    by_contra bad
    have h0 : (s : ℝ) ≠ 0 := by exact_mod_cast bad
    apply Real.goldenConj_irrational
    refine ⟨((m : ℚ)-s)/s, ?_⟩
    push_cast
    exact (div_eq_iff h0).mpr (by linarith)
  apply trace_conjTranspose_mul_self_eq_zero_iff.mp
  rw [xh,x,hs,h,Nat.cast_zero]

omit [DecidableEq ι] in
/-- The cost of a hidden summand at the golden split on the whole
apparatus. This statement does not assume that the old input generates it. -/
theorem split_defect (p : ℝ) (hp : p^2+p=1) (X : Matrix ι ι ℝ) (x : X*X=X) :
    trace (p^2 • X - (p^2 • X)*(p^2 • X)) = p^3 * trace X := by
  rw [Matrix.smul_mul, Matrix.mul_smul, x, trace_sub, trace_smul, trace_smul,
      trace_smul, smul_eq_mul, smul_eq_mul]
  have z : (p^2+p-1)*(p^2*trace X)=0 := by rw [hp, sub_self, zero_mul]
  linarith

end Mixture

/-- If all unused active directions disappear, a unitary reducing
remainder could persist only in the archive. Its covariance would be
constant under the archive dynamics; decay of the latter forbids it. -/
theorem calibrated_no_hidden_cycles {ι : Type*} [Fintype ι] [DecidableEq ι]
    (U P D X R : Matrix ι ι ℝ)
    (full : U*Uᴴ=1) (red : D*U=U*D)
    (active : P*D=X) (other : D*P=X) (p : Pᴴ=P)
    (x : X*X=X) (xh : Xᴴ=X) (r : R*R=R) (rh : Rᴴ=R)
    (eps : trace (X*R*X - X*R*X*(X*R*X))=0)
    (rate : trace (X*R*X)=ψ^2*trace X)
    (decay : Filter.Tendsto (fun j : ℕ => ((1-P)*U*(1-P))^j)
        Filter.atTop (nhds 0)) : D=0 := by
  have zero := calibrated_defect_no_extra X R x xh r rh eps rate
  let A := (1-P)*U*(1-P)
  have left : (1-P)*D=D := by rw [Matrix.sub_mul, Matrix.one_mul, active, zero, sub_zero]
  have right : D*(1-P)=D := by rw [Matrix.mul_sub, Matrix.mul_one, other, zero, sub_zero]
  have ad : A*D = D*U := by
    unfold A
    rw [Matrix.mul_assoc _ (1-P) D, left, Matrix.mul_assoc (1-P) U D,
        ← red, ← Matrix.mul_assoc, left]
  have hq : D*U*(1-P)=D*U := by rw [red, Matrix.mul_assoc, right]
  have step : A*D*Aᴴ=D := by
    rw [ad]
    unfold A
    rw [conjTranspose_mul, conjTranspose_mul, conjTranspose_sub, conjTranspose_one,
        p, ← Matrix.mul_assoc, hq, ← Matrix.mul_assoc, Matrix.mul_assoc D U Uᴴ,
        full, Matrix.mul_one, right]
  have every (j : ℕ) : A^j*D*(A^j)ᴴ=D := by
    induction j with
    | zero => simp
    | succ j ih =>
      rw [pow_succ, conjTranspose_mul, ← Matrix.mul_assoc, Matrix.mul_assoc (A^j) A D,
          Matrix.mul_assoc (A^j) (A*D) Aᴴ, step, ih]
  have use : Filter.Tendsto (fun j : ℕ => A^j*D*(A^j)ᴴ) Filter.atTop (nhds 0) := by
    change Filter.Tendsto (fun j : ℕ => A^j) Filter.atTop (nhds 0) at decay
    have aux := (decay.mul (tendsto_const_nhds (x := D))).mul decay.star
    simpa only [Matrix.star_eq_conjTranspose, Matrix.zero_mul] using aux
  simp_rw [every] at use
  exact tendsto_nhds_unique tendsto_const_nhds use

section Readout

/-- The phase exponent from one and three controlled pulses, followed
by the seven receipt operations. Input is z, e, r0, s0 after B and N.
The two last outputs are exponents for the comparison and for the
additional correction at the actual s port, in chronological order. -/
def signedReceipt (long z e r s : Bool) : Bool × Bool × Bool × Bool × ℕ × Bool :=
  let b := !z
  let r := r ^^ b
  let s := (s ^^ b) ^^ r
  let e := e ^^ s
  let first := e.toNat
  let middle := if long then e else e ^^ s
  let e := e ^^ s
  let exp := (first + middle.toNat + middle.toNat + s.toNat + e.toNat) % 4
  let s := s ^^ r
  let r := r ^^ s
  let s := s ^^ b
  let extra := s
  let r := r ^^ b
  let z := b ^^ s
  let s := s ^^ z
  (!z,e,r,s,exp,extra)

theorem signed_receipt_full (long z e r s : Bool) :
    signedReceipt long z e r s =
      (z ^^ s, e, (!z) ^^ r ^^ s, !z, 2*((r ^^ s) && (e == long)).toNat, s) := by
  cases long <;> cases z <;> cases e <;> cases r <;> cases s <;> rfl

theorem signed_receipt_fresh (long z e : Bool) :
    signedReceipt long z e false false = (z,e,!z,!z,0,false) := by
  cases long <;> cases z <;> cases e <;> rfl

/-- Comparing the full retained output with a copy of the input reads
the outer product of all entries of a real Kraus matrix. Its only
ambiguity is a common sign on the entire recorded sector. -/
theorem real_instrument_iff {m n : Type*} (A B : Matrix m n ℝ) :
    (∀ i j s t, A i s * A j t = B i s * B j t) ↔ A=B ∨ A= -B := by
  constructor
  · intro h
    by_cases all : ∀ i s, B i s=0
    · left
      ext i s
      have u := h i i s s
      rw [all, zero_mul] at u
      simpa only [all] using (mul_self_eq_zero.mp u)
    push Not at all
    obtain ⟨i,s,hb⟩ := all
    have both : (A i s-B i s)*(A i s+B i s)=0 := by
      linarith [h i i s s]
    rcases mul_eq_zero.mp both with ha | ha
    · left
      ext j t
      have u := h i j s t
      rw [sub_eq_zero.mp ha] at u
      exact mul_left_cancel₀ hb u
    · right
      ext j t
      have u := h i j s t
      rw [show A i s = - B i s by linarith, neg_mul] at u
      rw [neg_apply]
      apply mul_left_cancel₀ hb
      rw [mul_neg]
      linarith
  · rintro (rfl | h) i j s t
    · rfl
    · simp only [h, neg_apply, neg_mul_neg]

/-- The channel after retaining this outcome is identical for every
density matrix, even when the two complete amplitudes have opposite signs. -/
theorem registered_instrument {m n : Type*} [Fintype n]
    (A B : Matrix m n ℝ) (h : A=B ∨ A= -B) (ρ : Matrix n n ℝ) :
    A * ρ * Aᴴ = B * ρ * Bᴴ := by
  rcases h with rfl | h
  · rfl
  · rw [h, conjTranspose_neg, Matrix.neg_mul, Matrix.neg_mul, Matrix.mul_neg, neg_neg]

/-- The difference survives every pair of independent real signs on
the two unequal outputs, regardless of any contribution common to both. -/
theorem signed_slope_gap (p u v B : ℝ) (low : 0 < p) (high : p < 1)
    (sign : u^2=1) (sign' : v^2=1) :
    let d := p^2*u-p^4*v
    (p^2-p^4)^2 ≤ d^2 ∧ 64*p^6*B ≠ 64*p^6*(B-d) := by
  intro d
  have e : d^2-(p^2-p^4)^2 = p^6*(u-v)^2 := by
    dsimp [d]
    calc
      _ = p^6*(u-v)^2 + (p^4-p^6)*(u^2-1) + (p^8-p^6)*(v^2-1) := by ring
      _ = _ := by rw [sign, sign']; ring
  have bound : (p^2-p^4)^2 ≤ d^2 :=
    sub_nonneg.mp (e.symm ▸ (by positivity : 0 ≤ p^6*(u-v)^2))
  have pd : p^4 < p^2 := by
    have hu : p^2 < 1 := pow_lt_one₀ low.le high (by decide)
    calc
      p^4 = p^2 * p^2 := by ring
      _ < p^2 := mul_lt_of_lt_one_left (by positivity) hu
  have dd : d ≠ 0 := by
    intro zero
    rw [zero, zero_pow (by decide)] at bound
    exact (lt_irrefl 0) (lt_of_lt_of_le (sq_pos_of_ne_zero (sub_ne_zero.mpr pd.ne')) bound)
  refine ⟨bound, fun bad => dd ?_⟩
  have u0 := mul_left_cancel₀ (by positivity : 64*p^6 ≠ 0) bad
  linarith

/-- The calibrated expanding scalar solution separates every surviving
nonzero weight contrast, in both directions. -/
theorem signed_flrw (c : ℝ) (h : 0 < 5 - 3*c) :
    1/3 - 3/2*((1+c)/225 + (1-c)*49/225) = 8*c/25 ∧
    1/3 - 3/2*((1+c+4*(1-c))*2/(9*(5-3*c))) = 0 ∧
    1/3 - 3/2*(10/(9*(5-3*c))) = -c/(5-3*c) := by
  refine ⟨by ring, ?_, ?_⟩ <;> field_simp <;> ring

end Readout

section PhysicalReturn

/-- Both naturality equations of Book I on the same old detector force
the old image to remain invariant. Thus an operation with a component
outside it is a new operation, even if the coarse reading is retained. -/
theorem natural_refinement_no_write {m n : Type*} [Fintype m] [Fintype n] [DecidableEq m]
    (J : Matrix n m ℝ) (D : Matrix m m ℝ) (E : Matrix n n ℝ)
    (iso : Jᴴ*J=1)
    (old : Jᴴ*E=D*Jᴴ)
    (mass : Jᴴ*(Eᴴ*E)=(Dᴴ*D)*Jᴴ) :
    E*J=J*D := by
  have comp : Jᴴ*(E*J)=D := by
    rw [← Matrix.mul_assoc, old, Matrix.mul_assoc, iso, Matrix.mul_one]
  have tr : (E*J)ᴴ*J=Dᴴ := by
    simpa only [conjTranspose_mul,conjTranspose_conjTranspose] using
      congrArg Matrix.conjTranspose comp
  have norm : (E*J)ᴴ*(E*J)=Dᴴ*D := by
    rw [conjTranspose_mul, ← Matrix.mul_assoc, Matrix.mul_assoc Jᴴ Eᴴ,
        mass, Matrix.mul_assoc, iso, Matrix.mul_one]
  apply sub_eq_zero.mp
  apply trace_conjTranspose_mul_self_eq_zero_iff.mp
  rw [conjTranspose_sub, Matrix.sub_mul, Matrix.mul_sub, Matrix.mul_sub, norm,
      ← Matrix.mul_assoc (E*J)ᴴ J, tr, conjTranspose_mul, Matrix.mul_assoc Dᴴ Jᴴ,
      comp, Matrix.mul_assoc Dᴴ Jᴴ, ← Matrix.mul_assoc Jᴴ J, iso, Matrix.one_mul,
      sub_self, trace_zero]

/-- A single unchanged old detector on a coherent lift meeting every
control name fixes the operator on every block. A zero coordinate does
not meet this hypothesis. -/
theorem natural_control_full_support {ι κ : Type*}
    (A : κ → Matrix ι ι ℝ) (D : Matrix ι ι ℝ) (v : κ → ℝ)
    (natural : ∀ r i j, v r * A r i j = v r * D i j)
    (full : ∀ r, v r ≠ 0) : ∀ r, A r=D := by
  intro r
  ext i j
  exact mul_left_cancel₀ (full r) (natural r i j)

/-- The four returned bits plus the actual value on the cleared wire. -/
def physicalReceipt (z r s : Bool) : Bool × Bool × Bool × Bool × Bool :=
  let z := !z
  let r := r ^^ z
  let s := s ^^ z
  let z := z ^^ r
  let cleared := z
  let z := z ^^ s
  let z := !z
  let s := s ^^ r
  let pulse := s
  let s := s ^^ r
  (z,r,s,pulse,cleared)

theorem physical_receipt_complete (z r s : Bool) :
    physicalReceipt z r s = (z ^^ (r ^^ s), r ^^ (!z), s ^^ (!z),r ^^ s,r) := by
  cases z <;> cases r <;> cases s <;> rfl

def recoverReceipt (t : Bool × Bool × Bool × Bool × Bool) : Bool × Bool × Bool :=
  let z := t.1 ^^ (t.2.1 ^^ t.2.2.1)
  (z,t.2.1 ^^ (!z),t.2.2.1 ^^ (!z))

theorem physical_receipt_recover (z r s : Bool) :
    recoverReceipt (physicalReceipt z r s) = (z,r,s) := by
  cases z <;> cases r <;> cases s <;> rfl

/-- No harmonic can tell apart the two swapped old questions if S
intertwines the *whole* one-turn operators, including their records. -/
theorem exchanged_harmonics {ι : Type*} [Fintype ι] [DecidableEq ι]
    (U V S : Matrix ι ι ℝ) (left : Sᴴ*S=1) (right : S*Sᴴ=1)
    (swap : U*S=S*V) (j : ℕ) : trace (U^j)=trace (V^j) := by
  have commute : U^j*S=S*V^j := by
    induction j with
    | zero => simp
    | succ n ih =>
      rw [pow_succ, pow_succ, Matrix.mul_assoc, swap, ← Matrix.mul_assoc, ih,
        Matrix.mul_assoc]
  calc
    trace (U^j) = trace (U^j*(S*Sᴴ)) := by rw [right, Matrix.mul_one]
    _ = trace (Sᴴ*(U^j*S)) := by rw [← Matrix.mul_assoc, trace_mul_comm]
    _ = trace (V^j) := by rw [commute, ← Matrix.mul_assoc, left, Matrix.one_mul]

/-- The differential at a common center. The total derivative on a
matched variation fixes each partial derivative exactly. -/
theorem paired_derivative {E : Type*} [AddCommGroup E] [Module ℝ E]
    (D : (E × E) →ₗ[ℝ] ℝ)
    (swap : ∀ x y, D (x,y)=D (y,x)) (x y : E) :
    2*D (x,y)=D (x+y,x+y) ∧ D (x,-x)=0 := by
  have t : ∀ a b, 2*D (a,b)=D (a+b,a+b) := by
    intro a b
    calc
      _ = D (a,b)+D (b,a) := by rw [← swap a b]; ring
      _ = D ((a,b)+(b,a)) := (D.map_add _ _).symm
      _ = _ := by simp [Prod.mk_add_mk,add_comm b a]
  have z := t x (-x)
  rw [add_neg_cancel] at z
  change 2*D (x,-x)=D 0 at z
  rw [map_zero] at z
  exact ⟨t x y, by linarith⟩

/-- Homogeneous version of the two-mass reconstruction. No division by
the possible zero second source. -/
theorem delayed_reading_formula (k S m d₀ d₁ g P₀ P₁ d : ℝ)
    (zero : P₀=k*S*d₀) (one : P₁=k*((S-m)*d₀+m*d₁))
    (price : 2*d=g*(d₀+d₁)) :
    2*k*S*m*d = g*(2*m*P₀+S*(P₁-P₀)) := by
  rw [zero, one]
  calc
    _ = k*S*m*(2*d) := by ring
    _ = _ := by rw [price]; ring

/-- Equal control-resolved change frequency on two real histories
with distinct angular weights forces both the response and the plane. -/
theorem two_history_selection (c A B l₀ l₁ : ℝ)
    (h₀ : A - B*l₀ = 1-c) (h₁ : A - B*l₁ = 1-c) (sep : l₀ ≠ l₁) :
    A=1-c ∧ B=0 := by
  have h : B*(l₀-l₁)=0 := by rw [mul_sub]; linarith
  have z := (mul_eq_zero.mp h).resolve_right (sub_ne_zero.mpr sep)
  rw [z, zero_mul, sub_zero] at h₀
  exact ⟨h₀,z⟩

theorem half_weight_and_suppression (g : ℝ) (hg : g ≠ 0) :
    2*(g+g)/(g+g+g)=4/3 ∧ 2*g/(g+g+g)=2/3 ∧
    g+(-g)=0 ∧ g+g ≠ 0 := by
  have h : g+g+g ≠ 0 := by intro eq; apply hg; linarith
  exact ⟨(div_eq_iff h).mpr (by ring), (div_eq_iff h).mpr (by ring),
    add_neg_cancel g, by intro eq; apply hg; linarith⟩

end PhysicalReturn


section SameRecord

variable {E H : Type*} [AddCommGroup E] [Module ℝ E] [AddCommGroup H] [Module ℝ H]

/-- D is the actual scalar differential on the two control sectors,
T the old work differential and T' the work on the occupied name.
Independent physical coordinates in E have not been eliminated. -/
theorem full_source_equal_iff (D : (H × H) →ₗ[ℝ] ℝ)
    (ex : ∀ x y, D (x,y)=D (y,x)) (T T' : E →ₗ[ℝ] H) :
    (∀ v, D (T v,T' v)=D (T v,T v)) ↔
    (∀ v, D (T' v-T v,T' v-T v)=0) := by
  have id : ∀ v, D (T' v-T v,T' v-T v)=
      2*(D (T v,T' v)-D (T v,T v)) := by
    intro v
    have h := (paired_derivative D ex (T v) (T' v)).1
    have diag : D (T v+T' v,T v+T' v)=D (T v,T v)+D (T' v,T' v) :=
      D.map_add (T v,T v) (T' v,T' v)
    have diff : D (T' v-T v,T' v-T v)=D (T' v,T' v)-D (T v,T v) :=
      D.map_sub (T' v,T' v) (T v,T v)
    linarith
  constructor
  · intro h v
    rw [id,h,sub_self,mul_zero]
  · intro h v
    linarith [id v, h v]

/-- When an old field direction changes sign at the second port,
the entire antisymmetric equation disappears from the paid covector.
The control swap itself is a matrix conjugacy, not a free control cost. -/
theorem exchanged_field_projection (D : (H × H) →ₗ[ℝ] ℝ)
    (ex : ∀ x y, D (x,y)=D (y,x))
    (T : E →ₗ[ℝ] H) (s : E →ₗ[ℝ] E) (v : E) :
    2*D (T v,T (s v)) = D (T (v+s v),T (v+s v)) ∧
    (s v = -v → D (T v,T (s v))=0) := by
  constructor
  · rw [map_add]; exact (paired_derivative D ex _ _).1
  · intro neg
    rw [neg, map_neg]
    exact (paired_derivative D ex (T v) 0).2

/-- If the registered leg has a nonzero common source there is no
insensitivity to all independent changes of the other, uncalled leg. -/
theorem nonzero_forbids_free_omission (D : (H × H) →ₗ[ℝ] ℝ)
    (ex : ∀ x y, D (x,y)=D (y,x)) (x : H) (active : D (x,x) ≠ 0) :
    D (0,x) ≠ 0 := by
  have h := (paired_derivative D ex 0 x).1
  rw [zero_add] at h
  exact fun bad => active (by linarith)

/-- The endpoint average removes the relative scalar before eliminating
the internal variables. No metric signature is assumed. -/
theorem mean_affine_reduction (B : E →ₗ[ℝ] E →ₗ[ℝ] ℝ) (v w r : E) :
    (B (v+(w+r)) (v+(w+r)) - B (w+r) (w+r)) +
    (B (v+(w-r)) (v+(w-r)) - B (w-r) (w-r)) =
    2*(B (v+w) (v+w)-B w w) := by
  simp only [map_add, map_sub, LinearMap.add_apply, LinearMap.sub_apply]
  ring

theorem missing_relative_stress (u v : ℝ) :
    3/2*((u+v)^2+(u-v)^2) - 3*u^2 = 3*v^2 := by ring

end SameRecord


section PaidSchedule

/-- The two positions in (Св4) exchange a j-independent comparison
of r and s with exactly one of the three i pulses on r. The returned
tuple keeps the address argument, the physical outputs, the exponent
of H modulo four and the actual content just after clearing z. -/
def paidOrder (early z r s : Bool) : Bool × Bool × Bool × Bool × ℕ × Bool :=
  let e := s.toNat
  let t := if early then r ^^ s else s
  let e := if early then e else e+r.toNat
  let t' := if early then t else r ^^ t
  let e := if early then e+r.toNat else e
  let e := (e+r.toNat+r.toNat)%4
  let z := !z
  let r := r ^^ z
  let s := t' ^^ r
  let z := z ^^ r
  let cleared := z
  let z := z ^^ s
  (t,!z,r,s,e,cleared)

theorem actual_order (early z r s : Bool) :
    paidOrder early z r s =
      (if early then r ^^ s else s, z ^^ (r ^^ s),r ^^ (!z),s ^^ (!z),
       (s.toNat + 3*r.toNat)%4,r) := by
  cases early <;> cases z <;> cases r <;> cases s <;> rfl

theorem same_paid_record (z r s : Bool) :
    (paidOrder true z r s).2 = (paidOrder false z r s).2 ∧
    ((paidOrder true z r s).1=(paidOrder false z r s).1 ↔ r=false) := by
  cases z <;> cases r <;> cases s <;> decide

/-- Equality of the scalar time series on matched open paths. The
endpoint name and the product of oriented amplitudes are not inputs
of this scalar identity. -/
theorem same_scalar_charges (d e : ℕ → Bool) (k : ℕ → ℕ) (c b : ℕ → ℝ)
    (initial : d 0=e 0)
    (step : ∀ i, d (i+1)=(d i ^^ decide (k i % 2=1)))
    (other : ∀ i, e (i+1)=(e i ^^ decide (k i % 2=1)))
    (charge : ∀ i, 2*c i=(k i : ℝ)+4+(d i).toNat+(d (i+1)).toNat)
    (cost : ∀ i, 2*b i=(k i : ℝ)+4+(e i).toNat+(e (i+1)).toNat) :
    d=e ∧ c=b := by
  have same : d=e := by
    funext n
    induction n with
    | zero => exact initial
    | succ n ih => rw [step, other, ih]
  subst e
  refine ⟨rfl,?_⟩
  funext i
  exact mul_left_cancel₀ (by norm_num : (2:ℝ)≠0) ((charge i).trans (cost i).symm)

theorem measured_assignment (m₀ m₁ d K q₀ q₁ : ℝ) (gain : K*d ≠ 0)
    (m : m₁ ≠ 0) (s : ℝ) (first : q₀=K*(m₀+m₁)*d)
    (last : q₁=K*(m₀+m₁*s)*d) :
    q₀=q₁ ↔ s=1 := by
  rw [first,last]
  constructor
  · intro e
    have zero : (K*d)*m₁*(s-1)=0 := by linarith
    exact sub_eq_zero.mp ((mul_eq_zero.mp zero).resolve_left (mul_ne_zero gain m))
  · rintro rfl
    rw [mul_one]

end PaidSchedule


section ThroughPair

/-- The work is arbitrary between these two maps. In the input triple the
first position is the old status wire, in the middle it is the second old
name. The third wire carries the actual status during work. -/
def routeIn (z r s : Bool) : Bool × Bool × Bool :=
  let r := r ^^ s
  let z := z ^^ s
  let s := s ^^ z
  let z := z ^^ s
  (z,r,s)

def routeOut (z r s : Bool) : Bool × Bool × Bool :=
  let s := s ^^ z
  let z := z ^^ s
  let s := !s
  let r := r ^^ s
  (z,r,s)

theorem actual_two_wire_passage (zin zout r s : Bool) :
    let w := routeIn zin r s
    w = (s,r ^^ s,zin) ∧
    routeOut w.1 w.2.1 zout = (zout,r ^^ (!zout),s ^^ (!zout)) ∧
    (routeOut w.1 w.2.1 (!zout)).1 ≠ zout := by
  cases zin <;> cases zout <;> cases r <;> cases s <;> decide

/-- The response of a relative terminal probe uses both old names,
while the common probe sees their sum. The two control wires agree
on the fresh pair. -/
theorem two_wire_weights (p : ℝ) (hp : p^2 + p = 1) (pos : 0 < p) :
    let g := p^2+p^4
    let h := p^3
    2*g+2*h = 4*p^2 ∧
    (2*g-2*h)/(4*p^2) = p^2 ∧
    ((g+h)-(g+h))/(4*p^2) = (0:ℝ) := by
  have cancel : p^4 + p^3 = p^2 := by
    calc
      _ = p^2 * (p^2+p) := by ring
      _ = p^2 := by rw [hp,mul_one]
  dsimp only
  refine ⟨by linarith, (div_eq_iff (by positivity)).mpr ?_, by rw [sub_self,zero_div]⟩
  linarith

/-- Applied on each of the four real components, including their
independent variations. Only the internal terminal pair is rescaled. -/
noncomputable def mixTerminals (c : ℝ) (p : ℝ × ℝ) : ℝ × ℝ :=
  ((p.1+p.2 + c*(p.1-p.2))/2, (p.1+p.2 - c*(p.1-p.2))/2)

theorem liftTerminals (c : ℝ) (hc : c ≠ 0) :
    Function.LeftInverse (mixTerminals c⁻¹) (mixTerminals c) ∧
    Function.RightInverse (mixTerminals c⁻¹) (mixTerminals c) := by
  have compose (a b : ℝ) (h : a*b=1) (x : ℝ × ℝ) :
      mixTerminals a (mixTerminals b x) = x := by
    have k := congrArg (fun r => r * (x.1-x.2)) h
    dsimp only at k
    apply Prod.ext <;> simp only [mixTerminals] <;> linarith
  exact ⟨compose _ _ (inv_mul_cancel₀ hc), compose _ _ (mul_inv_cancel₀ hc)⟩

theorem null_relative_terminals (x z : ℝ) :
    mixTerminals 0 (x+z,x-z) = (x,x) := by
  apply Prod.ext <;> simp only [mixTerminals] <;> ring

end ThroughPair

section CompulsoryFlip

/-- After X,G on both fresh letters, the represented names are !r,!s.
The three CX operations exchange the old status with !s. -/
def enableWork (z r s : Bool) : Bool × Bool × Bool :=
  let r := !r
  let s := !s
  let z := z ^^ s
  let s := s ^^ z
  let z := z ^^ s
  (z,r,s)

def returnWork (z r s : Bool) : Bool × Bool × Bool :=
  let r := r ^^ s
  let s := s ^^ z
  let z := z ^^ s
  (z,r,s)

theorem passage_on_every_name (zin zout r s : Bool) :
    let w := enableWork zin r s
    w = (!s,!r,zin) ∧
    returnWork w.1 w.2.1 zout = (zout,r ^^ (!zout),s ^^ (!zout)) ∧
    (returnWork w.1 w.2.1 (!zout)).1 ≠ zout := by
  cases zin <;> cases zout <;> cases r <;> cases s <;> decide

/-- The two address rows are (p,a) versus (-p,a). -/
theorem old_slot_amplitudes (p a b c : ℝ) :
    (p*(a*b)+a*(p*c) = (a*p)*(b+c)) ∧
    ((-p)*(a*b)+a*(p*c) = (a*p)*(-b+c)) := by
  constructor <;> ring

/-- The old question now has a completely determined mixed Gram entry. -/
theorem angle_pair (p : ℝ) (hp : p^2+p=1) :
    (1-2*p)^2+4*p^3*(p-p^2) = 5*p^6 := by
  calc
    _ = (p-p^2)^2 + 4*p^3*(p-p^2) := by rw [show 1-2*p = -(p-p^2) by linarith]; ring
    _ = _ := by
      rw [show p-p^2 = p^3 by linarith [congrArg (fun x => x*p) hp]]
      ring

theorem same_slot_trace (p x y : ℝ) :
    8*p^2*((p^6+2*(y-x))^2-(p^6+2*(y+x))^2)
      = -64*p^2*x*(p^6+2*y) := by ring

/-- Given a nonzero first scale and a strict, symmetric error budget,
the two opposed terminal inputs cannot select the same minimum. -/
theorem opposite_price_preference (g h plus minus : ℝ)
    (large : 0 < |g|) (budget : h < |g|)
    (left : |plus+g| ≤ h) (right : |minus-g| ≤ h) :
    (0 < g ∧ plus < 0 ∧ 0 < minus) ∨ (g < 0 ∧ minus < 0 ∧ 0 < plus) := by
  obtain ⟨a,b⟩ := abs_le.mp left
  obtain ⟨c,d⟩ := abs_le.mp right
  rcases lt_or_ge g 0 with neg | pos
  · rw [abs_of_neg neg] at budget
    exact Or.inr ⟨neg,by linarith,by linarith⟩
  · rw [abs_of_nonneg pos] at large budget
    exact Or.inl ⟨large,by linarith,by linarith⟩

end CompulsoryFlip

section ConsecutiveAnswers

/-- The exact loss of the component orthogonal to the older input
is visible from the compressed final yes-projector alone. -/
theorem old_answer_leakage {m n : Type*} [Fintype m] [Fintype n] [DecidableEq m]
    (J : Matrix n m ℝ) (R : Matrix n n ℝ)
    (iso : Jᴴ * J = 1) (self : Rᴴ=R) (sq : R*R=R) :
    let A := Jᴴ * (R*J)
    (R*J-J*A)ᴴ * (R*J-J*A) = A-A*A := by
  let A := Jᴴ * (R*J)
  have a : Aᴴ = A := by
    dsimp [A]
    rw [conjTranspose_mul, conjTranspose_mul, self, conjTranspose_conjTranspose,
        Matrix.mul_assoc]
  have b : (R*J)ᴴ * (R*J) = A := by
    rw [conjTranspose_mul, self, Matrix.mul_assoc, ← Matrix.mul_assoc R R J, sq]
  have c : (R*J)ᴴ * J = A := by
    rw [conjTranspose_mul, self, Matrix.mul_assoc]
  change (R*J-J*A)ᴴ * (R*J-J*A) = A-A*A
  rw [conjTranspose_sub, Matrix.sub_mul, Matrix.mul_sub, Matrix.mul_sub, b,
      ← Matrix.mul_assoc (R*J)ᴴ J A, c, conjTranspose_mul J A, a,
      Matrix.mul_assoc A Jᴴ (R*J), Matrix.mul_assoc A Jᴴ (J*A),
      ← Matrix.mul_assoc Jᴴ J, iso, Matrix.one_mul]
  change A - A*A - (A*A-A*A) = _
  rw [sub_self, sub_zero]

/-- This is an obstruction on the effect itself. No intertwining
of the complete step, no assertion about a terminal price. -/
theorem incompatible_retained_response {m n : Type*}
    [Fintype m] [Fintype n] [DecidableEq m]
    (J : Matrix n m ℝ) (R : Matrix n n ℝ) (A : Matrix m m ℝ)
    (iso : Jᴴ * J = 1) (sq : R*R=R) (comp : Jᴴ * (R*J) = A)
    (nonproj : A*A ≠ A) : ¬ ∃ E, Jᴴ*R = E*Jᴴ := by
  rintro ⟨E,h⟩
  have e : E=A := by
    rw [← Matrix.mul_assoc, h, Matrix.mul_assoc, iso, Matrix.mul_one] at comp
    exact comp
  subst E
  exact nonproj (calc
    A*A = A*(Jᴴ*(R*J)) := by rw [comp]
    _ = Jᴴ*(R*J) := by rw [← Matrix.mul_assoc A Jᴴ, ← h,
      Matrix.mul_assoc, ← Matrix.mul_assoc R R J, sq]
    _ = A := comp)

/-- On the invariant work plane the two diagonal entries before
undoing the first comparison are d and 1-d. -/
theorem two_status_defect (d : ℝ) (lo : 0 < d) (hi : d < 1) :
    0 < d*(1-d) ∧ (1-d)-(1-d)^2=d*(1-d) ∧ d-d^2=d*(1-d) := by
  exact ⟨mul_pos lo (by linarith), by ring, by ring⟩

/-- If a single old word is used, trace preservation of the relative
product forces equality of both reduced writers at any two points
with positive row overlaps. -/
theorem frozen_both_writers (a b m x y : ℝ)
    (pa : 0 < a) (pb : 0 < b) (sx : x ≤ m) (sy : y ≤ m)
    (one_use : m*(a+b) = a*x+b*y) : x=m ∧ y=m := by
  have u := mul_nonneg pa.le (sub_nonneg.mpr sx)
  have v := mul_nonneg pb.le (sub_nonneg.mpr sy)
  have ux : a*(m-x)=0 := by linarith
  have vy : b*(m-y)=0 := by linarith
  exact ⟨(sub_eq_zero.mp ((mul_eq_zero.mp ux).resolve_left pa.ne')).symm,
         (sub_eq_zero.mp ((mul_eq_zero.mp vy).resolve_left pb.ne')).symm⟩

theorem full_trace_attainment {ι : Type*} [Fintype ι] [DecidableEq ι]
    (A B : Matrix ι ι ℝ) (a : Aᴴ*A=1) (b : Bᴴ*B=1)
    (eq : trace (Aᴴ*B) = trace (1 : Matrix ι ι ℝ)) : A = B := by
  have e : trace (Bᴴ*A) = trace (1 : Matrix ι ι ℝ) := by
    calc
      _ = trace ((Aᴴ*B)ᴴ) := by rw [conjTranspose_mul,conjTranspose_conjTranspose]
      _ = _ := by rw [trace_conjTranspose, star_trivial, eq]
  apply sub_eq_zero.mp
  apply trace_conjTranspose_mul_self_eq_zero_iff.mp
  rw [conjTranspose_sub, Matrix.sub_mul, Matrix.mul_sub, Matrix.mul_sub,
      a,b,trace_sub,trace_sub,trace_sub,e,eq,sub_self]

end ConsecutiveAnswers

section FreshAndRead

/-- Chronological receipt. The second wire restores the status even when
the original input on the wire was not the expected 1. -/
def readParity (z r s : Bool) : Bool × Bool × Bool × Bool :=
  let output := s ^^ z
  let current := z ^^ output
  let first := r ^^ output
  let next := first ^^ current
  (current,current ^^ output,!next,output)

theorem parity_on_all_names (z r s : Bool) :
    readParity z r s = (s,z,r ^^ (!z),s ^^ z) ∧
    ((r ^^ (!z)) ^^ (s ^^ z)) = !(r ^^ s) ∧
    readParity z (r ^^ (!z)) (s ^^ z) = (s ^^ z,z,r,s) ∧
    readParity z false true = (true,z,!z,!z) := by
  cases z <;> cases r <;> cases s <;> exact ⟨rfl,rfl,rfl,rfl⟩

/-- Orthogonality of the legitimate two outputs to the initial blank
after its two actual rotations. -/
theorem both_ready_coordinates (p a : ℝ) (norm : a*a+p*p=1) :
    (a*a+p*p, -p*a+a*p) = (1,0) ∧
    (a*p-p*a,p*p+a*a) = (0,1) := by
  constructor <;> apply Prod.ext <;> dsimp <;> linarith

variable {m n : Type*} [Fintype m] [Fintype n] [DecidableEq m] [DecidableEq n]

omit [Fintype n] [DecidableEq m] [DecidableEq n] in
/-- The other half of a readout can be changed without affecting any
fresh column, even if the two blocks are not individually invertible. -/
theorem identical_new_reads (F K L R : Matrix m m ℝ) (J : Matrix m n ℝ)
    (P : Matrix m m ℝ) (hit : P * (K * (F*J)) = K * (F*J))
    (same : L*P=R*P) : (L*K*F)*J = (R*K*F)*J := by
  simp only [Matrix.mul_assoc]
  calc
    _ = (L*P)*(K*(F*J)) := by rw [Matrix.mul_assoc, hit]
    _ = _ := by rw [same, Matrix.mul_assoc, hit]

/-- A complete paid reflection, including all inputs that were not
prepared. This uses only one oriented return on the actual columns. -/
theorem full_involutive_read (F K : Matrix m m ℝ) (left : Fᴴ*F=1)
    (right : F*Fᴴ=1) (sym : Kᴴ=K) (sq : K*K=1) :
    let U := Fᴴ*K*F
    Uᴴ=U ∧ U*U=1 := by
  dsimp
  constructor
  · rw [conjTranspose_mul, conjTranspose_mul, conjTranspose_conjTranspose, sym,
        Matrix.mul_assoc]
  · rw [Matrix.mul_assoc (Fᴴ*K) F, ← Matrix.mul_assoc F, ← Matrix.mul_assoc F,
        right, Matrix.one_mul, ← Matrix.mul_assoc, Matrix.mul_assoc Fᴴ K K,
        sq, Matrix.mul_one, left]

/-- At a symmetric final work matrix every trace insertion vanishes,
even with an arbitrary full-space infinitesimal skew change. -/
theorem all_full_harmonics (U K : Matrix m m ℝ) (sym : Uᴴ=U)
    (skew : Kᴴ = -K) (r : ℕ) : trace (U^r * K) = 0 := by
  have e : trace (U^r*K) = -trace (U^r*K) := by
    calc
      _ = trace ((U^r*K)ᴴ) := by rw [trace_conjTranspose, star_trivial]
      _ = _ := by rw [conjTranspose_mul, skew, conjTranspose_pow, sym,
                         Matrix.neg_mul, trace_neg, trace_mul_comm]
  linarith

/-- A change in a prescribed execution on a blank register can be
realized by conjugation if completed records never lie in the blank.
All retained work is present in J. -/
theorem rotate_initial_space (U : Matrix m m ℝ) (J : Matrix m n ℝ)
    (R : Matrix n n ℝ) (iso : Jᴴ*J=1) (right : R*Rᴴ=1)
    (gap : Jᴴ*(U*J)=0) :
    let L := 1 - J*Jᴴ + J*Rᴴ*Jᴴ
    Lᴴ*L=1 ∧ L*(U*J)=U*J ∧ (L*U*Lᴴ)*J=(U*J)*R := by
  let P := 1 - J*Jᴴ
  have pj : P*J=0 := by
    dsimp [P]
    rw [Matrix.sub_mul, Matrix.one_mul, Matrix.mul_assoc, iso, Matrix.mul_one, sub_self]
  have hp : Pᴴ=P := by simp [P]
  have jp : Jᴴ*P=0 := by
    simpa only [conjTranspose_mul,hp,conjTranspose_zero] using congrArg Matrix.conjTranspose pj
  have pp : P*P=P := by
    change P * (1-J*Jᴴ) = P
    rw [Matrix.mul_sub, Matrix.mul_one, ← Matrix.mul_assoc, pj, Matrix.zero_mul, sub_zero]
  let L := P+J*Rᴴ*Jᴴ
  have hl : Lᴴ = P+J*R*Jᴴ := by
    dsimp [L]
    rw [conjTranspose_add,hp,conjTranspose_mul,conjTranspose_mul,conjTranspose_conjTranspose,
      conjTranspose_conjTranspose,Matrix.mul_assoc]
  have rj : Lᴴ*J = J*R := by
    rw [hl, Matrix.add_mul, pj, zero_add, Matrix.mul_assoc, iso, Matrix.mul_one]
  have fixed : L*(U*J) = U*J := by
    dsimp [L,P]
    rw [Matrix.add_mul,Matrix.sub_mul,Matrix.one_mul,Matrix.mul_assoc, gap,
      Matrix.mul_zero,sub_zero,Matrix.mul_assoc,gap,Matrix.mul_zero,add_zero]
  refine ⟨?_, fixed, ?_⟩
  · change Lᴴ*L=1
    have q : Lᴴ*P = P := by
      rw [hl, Matrix.add_mul, pp, Matrix.mul_assoc, jp, Matrix.mul_zero, add_zero]
    change Lᴴ*(P+J*Rᴴ*Jᴴ)=1
    rw [Matrix.mul_add, q, ← Matrix.mul_assoc, ← Matrix.mul_assoc, rj,
        Matrix.mul_assoc J R, right, Matrix.mul_one]
    exact sub_add_cancel 1 (J*Jᴴ)
  · change L*U*Lᴴ*J = (U*J)*R
    rw [Matrix.mul_assoc, rj, ← Matrix.mul_assoc, Matrix.mul_assoc L U J, fixed]

/-- No law with a nonzero linear response can be stationary on every
completion of an orthogonal blank if the field enters by its old operator.
Only commutators and variations annihilating the prescribed columns are used. -/
theorem orthogonal_blank_zero_source (J : Matrix m n ℝ) (U dU : Matrix m m ℝ)
    (X : Matrix n n ℝ) (iso : Jᴴ*J = 1) (orth : Uᴴ*U = 1)
    (gap : Jᴴ*(U*J) = 0) (skew : Xᴴ = -X)
    (tangent : dUᴴ*U+Uᴴ*dU = 0) (field : dU*J = (U*J)*X)
    (L : Matrix m m ℝ →ₗ[ℝ] ℝ)
    (orbit : ∀ K : Matrix m m ℝ, Kᴴ= -K → L (K*U-U*K)=0)
    (internal : ∀ R : Matrix m m ℝ, Rᴴ*U+Uᴴ*R=0 → R*J=0 → L R=0) :
    L dU = 0 := by
  let K := -(J*X*Jᴴ)
  have hk : Kᴴ= -K := by
    dsimp [K]
    rw [conjTranspose_neg,conjTranspose_mul,conjTranspose_mul,
        conjTranspose_conjTranspose,skew,Matrix.neg_mul,Matrix.mul_neg,neg_neg,neg_neg,
        Matrix.mul_assoc]
  have kj : K * J = -(J*X) := by
    dsimp [K]
    rw [Matrix.neg_mul,Matrix.mul_assoc,iso,Matrix.mul_one]
  have ku : K * (U*J) = 0 := by
    dsimp [K]
    rw [Matrix.neg_mul, Matrix.mul_assoc, gap, Matrix.mul_zero, neg_zero]
  have kj' : (K*U-U*K)*J = dU*J := by
    rw [Matrix.sub_mul, Matrix.mul_assoc K U, ku, Matrix.mul_assoc U K, kj,
        Matrix.mul_neg, zero_sub, neg_neg, ← Matrix.mul_assoc, field]
  have step : (K*U-U*K)ᴴ*U+Uᴴ*(K*U-U*K)=0 := by
    rw [conjTranspose_sub,conjTranspose_mul,conjTranspose_mul,hk,Matrix.sub_mul,
        Matrix.mul_sub, Matrix.mul_assoc (-K), orth, Matrix.mul_one,
        ← Matrix.mul_assoc Uᴴ U,orth,Matrix.one_mul,Matrix.mul_neg,
        Matrix.neg_mul,Matrix.mul_assoc]
    abel
  have r : L (dU-(K*U-U*K))=0 := by
    apply internal
    · rw [conjTranspose_sub, Matrix.sub_mul, Matrix.mul_sub, sub_add_sub_comm,
           tangent, step, sub_self]
    · rw [Matrix.sub_mul, kj', sub_self]
  rwa [map_sub, orbit K hk, sub_zero] at r

/-- A finite cyclic price on the whole increasing tower would assign
unit mass to each of four mutually complementary images. -/
theorem no_finite_cyclic_measure {R : Type*} [Ring R] (f : R →+ ℝ)
    (v : Fin 4 → R) (r : Fin 4 → R) (iso : ∀ i, r i * v i = 1)
    (cover : ∑ i, v i * r i = 1)
    (cyclic : ∀ x y, f (x*y) = f (y*x)) : f 1 = 0 := by
  have h : f 1 = ∑ _i : Fin 4, f 1 := by
    calc
      _ = f (∑ i, v i * r i) := congrArg f cover.symm
      _ = _ := by simp only [map_sum, cyclic (v _) (r _), iso]
  rw [Fin.sum_univ_four] at h
  linarith

end FreshAndRead

section OldClock

variable {m n : Type*} [Fintype m] [Fintype n] [DecidableEq m] [DecidableEq n]
variable (T H : Matrix m m ℝ)

omit [Fintype n] [DecidableEq n] in
/-- Agreement at every return time if the two clocks act identically
on the reached part. No assumption on their orthogonal complements. -/
theorem all_old_returns (S P : Matrix m m ℝ) (J : Matrix m n ℝ)
    (root : P*J=J) (reduce : P*T=T*P) (equal : S*P=T*P) (k : ℕ) :
    T^k*J=S^k*J := by
  have e : T^k*P = S^k*P := by
    induction k with
    | zero => simp
    | succ k ih =>
      rw [pow_succ, Matrix.mul_assoc, ← reduce, ← Matrix.mul_assoc,
          ih, Matrix.mul_assoc, reduce, ← equal, ← Matrix.mul_assoc, ← pow_succ]
  rw [← root, ← Matrix.mul_assoc, e, Matrix.mul_assoc]

omit [Fintype n] [DecidableEq n] in
/-- Exact unmarked recovery of the same old work after two turns makes
the single-turn compression self-adjoint. -/
theorem two_turn_obstruction (J : Matrix m n ℝ)
    (unit : Tᴴ*T=1) (back : T*(T*J)=J) :
    (Jᴴ*T*J)ᴴ=Jᴴ*T*J := by
  have a : Tᴴ*J=T*J := by
    calc
      _ = Tᴴ*(T*(T*J)) := by rw [back]
      _ = _ := by rw [← Matrix.mul_assoc,unit,Matrix.one_mul]
  rw [conjTranspose_mul,conjTranspose_mul,conjTranspose_conjTranspose,
      ← Matrix.mul_assoc, Matrix.mul_assoc, a, ← Matrix.mul_assoc]

/-- Two different positive overlaps with an initial blank forbid
mixing its two status eigenspaces under exact two-turn recovery. -/
theorem overlap_commutation (A N : Matrix m m ℝ) (sym : Aᴴ=A)
    (right : N*Nᴴ=1)
    (cap : (A*N)ᴴ=A*N) : N*(A*A)=(A*A)*N := by
  have e : (A*N)ᴴ*(A*N) = (A*N)*(A*N)ᴴ := by rw [cap]
  rw [conjTranspose_mul,sym,Matrix.mul_assoc A N (Nᴴ*A), ← Matrix.mul_assoc N Nᴴ A,
      right, Matrix.one_mul] at e
  have w := congrArg (fun M => N*M) e
  dsimp at w
  rw [← Matrix.mul_assoc, ← Matrix.mul_assoc N Nᴴ A, right, Matrix.one_mul,
      ← Matrix.mul_assoc] at w
  exact w.symm

/-- Linear term of (T + t H)^k, with no smoothness axiom. -/
def oldPowerTerm : ℕ → Matrix m m ℝ
  | 0 => 0
  | j+1 => H*T^j+T*oldPowerTerm j

theorem oldPower_move (k : ℕ) :
    oldPowerTerm T H k*T-T*oldPowerTerm T H k=H*T^k-T^k*H := by
  induction k with
  | zero => simp [oldPowerTerm]
  | succ j ih =>
    rw [oldPowerTerm,Matrix.add_mul,Matrix.mul_add,Matrix.mul_assoc H,
        ← pow_succ,Matrix.mul_assoc T, ← sub_add_sub_comm]
    rw [← Matrix.mul_sub, ih, Matrix.mul_sub, ← Matrix.mul_assoc T H,
        ← Matrix.mul_assoc T (T^j), ← pow_succ']
    abel

theorem oldPower_trace (k : ℕ) (B : Matrix m m ℝ) (comm : B*T=T*B) :
    trace (B*oldPowerTerm T H (k+1)) =
    ((k:ℝ)+1)*trace (B*T^k*H) := by
  induction k generalizing B with
  | zero => simp [oldPowerTerm]
  | succ j ih =>
    have c : (B*T)*T=T*(B*T) := by rw [← Matrix.mul_assoc T B T,comm]
    have b : (T^(j+1))*B=B*(T^(j+1)) :=
      ((show Commute B T from comm).pow_right (j+1)).symm.eq
    rw [oldPowerTerm,Matrix.mul_add,trace_add,← Matrix.mul_assoc B T,
        ih (B*T) c, Matrix.mul_assoc B T (T^j), ← pow_succ',
        ← Matrix.mul_assoc B H, trace_mul_comm (B*H), ← Matrix.mul_assoc,b]
    push_cast
    ring

omit [DecidableEq n] in
/-- If the old record returns exactly at a fixed period along the
physical variations, every central trace differential on its entire
reachable space vanishes. The reachability equation merely expands the
columns of P using old inputs propagated by powers of T. -/
theorem periodic_old_trace (P : Matrix m m ℝ) (J : Matrix m n ℝ) (k d : ℕ)
    (C : ℕ → Matrix n m ℝ)
    (reach : P = ∑ i ∈ Finset.range d, T^i*J*C i)
    (start : P*J=J) (reduce : P*T=T*P) (proj : P*P=P)
    (period : T^(k+1)*J=J) (back : oldPowerTerm T H (k+1)*J=0) (s : ℕ) :
    trace (P*T^s*H)=0 := by
  have comm : Commute P T := reduce
  have fixes : T^(k+1)*P=P := by
    rw [reach, Finset.mul_sum]
    apply Finset.sum_congr rfl
    intro i _
    rw [← Matrix.mul_assoc, ← Matrix.mul_assoc, (Commute.pow_pow_self T (k+1) i).eq,
        Matrix.mul_assoc (T^i), period]
  have fixes' : P*T^(k+1)=P := (comm.pow_right _).eq.trans fixes
  let D := oldPowerTerm T H (k+1)
  have e : (P*D*P)*T=T*(P*D*P) := by
    have a := congrArg (fun M => P*M*P) (oldPower_move T H (k+1))
    dsimp at a
    rw [Matrix.mul_sub,Matrix.sub_mul,Matrix.mul_sub,Matrix.sub_mul, Matrix.mul_assoc P (H*_),
        Matrix.mul_assoc H, fixes, ← Matrix.mul_assoc P (T^(k+1)), fixes',
        Matrix.mul_assoc P H P, sub_self, sub_eq_zero] at a
    change P*(D*T)*P=P*(T*D)*P at a
    rw [← Matrix.mul_assoc P T D,reduce, Matrix.mul_assoc T P D,Matrix.mul_assoc T (P*D)] at a
    rw [Matrix.mul_assoc (P*D),reduce,← Matrix.mul_assoc (P*D),Matrix.mul_assoc P D T,a]
  have z : P*D*P=0 := by
    have atRoot : P*D*P*J=0 := by
      rw [Matrix.mul_assoc,start,Matrix.mul_assoc,show D*J=0 from back,Matrix.mul_zero]
    have r : P*D*P*P=P*D*P := by rw [Matrix.mul_assoc,proj]
    calc
      _ = P*D*P*P := r.symm
      _ = (P*D*P)*(∑ i ∈ Finset.range d, T^i*J*C i) := by rw [← reach]
      _ = 0 := by
        rw [Finset.mul_sum]
        apply Finset.sum_eq_zero
        intro i _
        rw [← Matrix.mul_assoc, ← Matrix.mul_assoc,
            (show Commute (P*D*P) T from e).pow_right i |>.eq,
            Matrix.mul_assoc (T^i),atRoot,Matrix.mul_zero, Matrix.zero_mul]
  let B := T^(s+1)*P
  have bc : B*T=T*B := by
    dsimp [B]
    rw [Matrix.mul_assoc,reduce, ← Matrix.mul_assoc, ← Matrix.mul_assoc T,
        ← pow_succ,← pow_succ']
  have w := oldPower_trace T H k B bc
  have zero : trace (B*D)=0 := by
    have r : P*B=B := by
      dsimp [B]
      rw [← Matrix.mul_assoc,(comm.pow_right _).eq, Matrix.mul_assoc,proj]
    calc
      _ = trace (P*(B*D)) := by rw [← Matrix.mul_assoc,r]
      _ = trace (T^(s+1)*(P*D*P)) := by
        rw [trace_mul_comm P]
        simp only [B,Matrix.mul_assoc]
      _ = _ := by rw [z,Matrix.mul_zero,trace_zero]
  have right : B*T^k=P*T^s := by
    dsimp [B]
    rw [Matrix.mul_assoc,(comm.pow_right _).eq,← Matrix.mul_assoc,← pow_add,
        show s+1+k=s+(k+1) by omega, pow_add,Matrix.mul_assoc,fixes,(comm.pow_right _).eq]
  change trace (B*D)=_ at w
  rw [zero,right] at w
  exact (mul_eq_zero.mp w.symm).resolve_left (by positivity)

/-- Whole infinitesimal cost, on any harmonic, is exactly the
contribution of the complementary variation once the visible term
has vanished. No division by an apparatus gain. -/
theorem price_on_hidden_part (P : Matrix m m ℝ)
    (reduce : P*T=T*P) (proj : P*P=P) (s : ℕ)
    (vanish : trace (P*T^s*H)=0) :
    trace (T^s*H) = trace (T^s*((1-P)*H*(1-P))) := by
  have c : (1-P)*T^s=T^s*(1-P) := by
    rw [Matrix.sub_mul,Matrix.mul_sub,Matrix.one_mul,Matrix.mul_one,
        (show Commute P T from reduce).pow_right s |>.eq]
  have q : (1-P)*(1-P)=1-P := by
    rw [Matrix.sub_mul, Matrix.one_mul, Matrix.mul_sub,Matrix.mul_one,proj,sub_self,sub_zero]
  rw [← Matrix.mul_assoc,trace_mul_comm _ (1-P), ← Matrix.mul_assoc, c,
      ← Matrix.mul_assoc,Matrix.mul_assoc (T^s) (1-P), q, ← c,
      Matrix.sub_mul,Matrix.one_mul, Matrix.sub_mul,trace_sub,vanish,sub_zero]

omit [Fintype n] [DecidableEq n] in
/-- Compress a tangent to the orthogonal complement of the reached
record. It is still tangent and changes no actual future old input.
Access to it in a physical program is a separate requirement. -/
theorem hidden_old_variation (Q : Matrix m m ℝ) (J : Matrix m n ℝ)
    (tang : Hᴴ*T+Tᴴ*H=0) (sym : Qᴴ=Q) (comm : Q*T=T*Q) (empty : Q*J=0) :
    let R := Q*H*Q
    Rᴴ*T+Tᴴ*R=0 ∧ ∀ i : ℕ, oldPowerTerm T R i * J=0 := by
  have cq : Tᴴ*Q=Q*Tᴴ := by
    simpa only [conjTranspose_mul,sym] using congrArg Matrix.conjTranspose comm
  dsimp
  constructor
  · calc
      _ = Q*(Hᴴ*T+Tᴴ*H)*Q := by
        rw [conjTranspose_mul,conjTranspose_mul,sym, Matrix.mul_add,Matrix.add_mul]
        simp only [Matrix.mul_assoc]
        rw [comm, ← Matrix.mul_assoc Tᴴ Q, cq]
        simp only [Matrix.mul_assoc]
      _ = 0 := by rw [tang,Matrix.mul_zero,Matrix.zero_mul]
  · intro i
    induction i with
    | zero => simp [oldPowerTerm]
    | succ i ih =>
      rw [oldPowerTerm,Matrix.add_mul,Matrix.mul_assoc T _ J,ih,Matrix.mul_zero,add_zero,
          Matrix.mul_assoc (Q*H), (show Commute Q T from comm).pow_right i |>.eq,
          Matrix.mul_assoc, Matrix.mul_assoc,Matrix.mul_assoc,empty,Matrix.mul_zero,
          Matrix.mul_zero, Matrix.mul_zero]

end OldClock

section OneRecord

variable {m n : Type*} [Fintype m] [Fintype n] [DecidableEq m] [DecidableEq n]

/-- Compression in the basis of successive images of one old record.
K and L are synthesis and the moving left inverse on the reached space.
The field is allowed to move both the comparison and this basis. -/
theorem visible_price_transfer (T dT : Matrix m m ℝ)
    (K dK : Matrix m n ℝ) (L dL : Matrix n m ℝ) (A dA : Matrix n n ℝ)
    (source : T*K=K*A) (target : L*T=A*L)
    (back : dL*K+L*dK=0)
    (motion : dA=dL*T*K+L*dT*K+L*T*dK) (j : ℕ) :
    trace (A^j*dA)=trace ((K*L)*T^j*dT) := by
  have lift : L*T^j=A^j*L := by
    induction j with
    | zero => simp
    | succ i ih =>
      rw [pow_succ, ← Matrix.mul_assoc,ih, Matrix.mul_assoc,target,← Matrix.mul_assoc,
          ← pow_succ]
  have moving : dL*T*K+L*T*dK=A*(L*dK)-(L*dK)*A := by
    rw [Matrix.mul_assoc dL,source, ← Matrix.mul_assoc dL,eq_neg_of_add_eq_zero_left back,
        target,Matrix.mul_assoc A L,Matrix.neg_mul,sub_eq_add_neg,add_comm]
  have commute : trace (A^j*(dL*T*K+L*T*dK))=0 := by
    rw [moving,Matrix.mul_sub,trace_sub,← Matrix.mul_assoc,
        ← Matrix.mul_assoc (A^j) (L*dK),trace_mul_comm _ A, ← Matrix.mul_assoc A (A^j),
        ← pow_succ,← pow_succ', sub_self]
  rw [motion, add_right_comm,Matrix.mul_add,trace_add,commute,zero_add]
  rw [Matrix.mul_assoc K L, lift, Matrix.mul_assoc K, trace_mul_comm K]
  simp only [Matrix.mul_assoc]

omit [Fintype n] [DecidableEq n] in
/-- Two physical implementations with a single local change. All
powers have the same old action, including intermediate prefixes if
the corresponding prefix maps agree on the fixed space. -/
theorem fixed_pair_powers (A S : Matrix m m ℝ) (J : Matrix m n ℝ)
    (commute : A*S=S*A) (pair : S*J=J)
    (k : ℕ) : S*(A^k*J)=A^k*J ∧ (A*S)^k*J=A^k*J := by
  have c : Commute A S := commute
  have r : S^k*J=J := by
    induction k with
    | zero => simp
    | succ i ih => rw [pow_succ, Matrix.mul_assoc,pair,ih]
  constructor
  · rw [← Matrix.mul_assoc, (c.pow_left k).symm.eq, Matrix.mul_assoc,pair]
  · rw [c.mul_pow,Matrix.mul_assoc,r]

/-- Local exchange changes only the sign on the antisymmetric space.
It changes neither the even harmonics nor any symmetric test. -/
theorem signed_pair_price (A S : Matrix m m ℝ) (s : S*S=1)
    (commute : A*S=S*A) (j : ℕ) :
    (A*S)^(2*j)=A^(2*j) ∧
    trace (A^(2*j+1)) - trace ((A*S)^(2*j+1)) =
    trace (A^(2*j+1)*(1-S)) := by
  have c : Commute A S := commute
  have e : (A*S)^(2*j)=A^(2*j) := by
    rw [c.mul_pow,pow_mul S, pow_two,s,one_pow,Matrix.mul_one]
  refine ⟨e,?_⟩
  rw [pow_succ (A*S),e, ← Matrix.mul_assoc, ← pow_succ,
      Matrix.mul_sub, Matrix.mul_one,trace_sub]

/-- On the fresh slot the two stored copies agree; at a disagreement
the two actual gates differ by interchange of the original labels. -/
def changedSlot (self : Bool) (bits : Bool × Bool) :=
  let status := bits.2
  let agree := (!bits.1) ^^ status
  (status ^^ (if self then true else agree),!agree)

theorem slot_is_exchange (r s : Bool) :
    changedSlot false (r,s) = changedSlot true (s,r) ∧
    changedSlot true (r,r) = changedSlot false (r,r) ∧
    changedSlot true (r,s) = (!s,r ^^ s) := by
  cases r <;> cases s <;> exact ⟨rfl,rfl,rfl⟩

/-- Conditional on the common comparison of Sk8 and the old ruler
address, a sign switch gives two different actual weight ratios. -/
noncomputable def pairCoeffs (p : ℝ) (sign : ℝ) :=
  let w := p^3
  let s := 4*p^2-w
  let g₀ := s+sign*(4*w^3-3*w)
  let g₁ := s+sign*w
  (g₀-g₁,g₀+3*g₁)

theorem pair_ratio_identity (p : ℝ) (rel : p^2+p=1) :
    (pairCoeffs p 1).1 = ((1-3*p)/5)*(pairCoeffs p 1).2 ∧
    (pairCoeffs p (-1)).1 = ((10-8*p)/29)*(pairCoeffs p (-1)).2 := by
  constructor <;> simp only [pairCoeffs]
  · linear_combination (12*p^8/5 + 4*p^7/5 + 8*p^6/5 - 4*p^5/5 + 12*p^4/5 - 16*p^3/5 + 16*p^2/5) * rel
  · linear_combination (-32*p^8/29 - 44*p^7/29 + 12*p^6/29 - 56*p^5/29 + 68*p^4/29 - 124*p^3/29 + 160*p^2/29) * rel

end OneRecord

section TwoTimes

/- One-bit joint probabilities after an earlier recording and ordinary
   probabilities of a later observation must not be confused. This
   argument is for their images under reduction to characteristic two. -/
variable {k : Type*} [Field k]

theorem square_no_cross (two : (2 : k) = 0) (x y : k) :
    (x+y)^2=x^2+y^2 := by
  calc
    _ = x^2+2*x*y+y^2 := by ring
    _ = _ := by rw [two]; ring

theorem binary_twist (two : (2 : k) = 0) (alpha : k)
    (gold : alpha^2+alpha=1) (x y : k) :
    (alpha^2*x + alpha*y)^2 = y^2 + alpha*(x^2+y^2) ∧
      alpha-alpha^2=1 := by
  have fourth : alpha^4=alpha := by
    have h := square_no_cross two (alpha^2) alpha
    rw [gold,one_pow] at h
    linear_combination -h - gold
  constructor
  · rw [square_no_cross two, mul_pow, mul_pow, ← pow_mul, show 2*2=4 by rfl, fourth]
    linear_combination y^2*gold - alpha*y^2*two
  · linear_combination gold - alpha^2*two

variable {i m : Type*} [Fintype i] [Fintype m]
variable (A : Matrix i i k) (b x : Matrix i Unit k)
    (J : Matrix i m k) (w : Matrix Unit m k)

omit [Fintype m] in
/-- Remove the marked total weight once. A column of J is a joint
    probability for two different times. No conditioning on nonzero
    amplitudes and no diagonal-state approximation is needed. -/
theorem retained_increment :
    (A*J+b*w)-(A*x+b)*w=A*(J-x*w) := by
  rw [Matrix.add_mul,Matrix.mul_sub,Matrix.mul_assoc]
  abel

variable [DecidableEq i]

/-- Every full-rank collection of old one-bit events recovers the
    linear part and offset of the next literal gate. -/
theorem identify_paid_layer (R : Matrix m i k) (onto : (J-x*w)*R=1)
    (x' : Matrix i Unit k) (J' : Matrix i m k)
    (fresh : x'=A*x+b) (record : J'=A*J+b*w) :
    (J'-x'*w)*R=A ∧ x'-(J'-x'*w)*R*x=b := by
  have eq : (J'-x'*w)*R=A := by
    rw [record,fresh,retained_increment,Matrix.mul_assoc,onto,Matrix.mul_one]
  exact ⟨eq, by rw [eq,fresh]; abel⟩

/-- Once two proposed layers agree on the actual one-bit data and
    these earlier marks span, there is no free extra control wire. -/
theorem same_paid_layer (R : Matrix m i k) (onto : (J-x*w)*R=1)
    (A' : Matrix i i k) (b' : Matrix i Unit k)
    (fresh : A*x+b=A'*x+b') (record : A*J+b*w=A'*J+b'*w) :
    A=A' ∧ b=b' := by
  have h := identify_paid_layer A b x J w R onto _ _ rfl rfl
  have h' := identify_paid_layer A' b' x J w R onto _ _ fresh record
  exact ⟨h.1.symm.trans h'.1,h.2.symm.trans h'.2⟩

omit [DecidableEq i] in
/-- Difference of the two earlier marks around the golden letter.
    The later propagation B can include any number of swaps. -/
theorem marking_a_gold_step (B C : Matrix i i k)
    (u : Matrix i Unit k) (col : uᵀ*u=1) :
    (B*(C+u*uᵀ))*u - (B*C)*u = B*u := by
  rw [Matrix.mul_add, Matrix.add_mul, Matrix.mul_assoc B (u*_),
      Matrix.mul_assoc u, col, Matrix.mul_one]
  abel

end TwoTimes

section ObservedReturns
variable {m r : Type*} [Fintype m] [Fintype r]

/-- W contains only responses to issued histories. The existence of C
is the rank test, not a right inverse on the full work space. -/
theorem returned_range [DecidableEq r] (W : Matrix m r ℝ) (S : Matrix r r ℝ)
    (Q : Matrix m m ℝ) (C : Matrix r m ℝ) (span : W*C=Q)
    (gram : S*(Wᵀ*W)=1) :
    W*(S*Wᵀ*Q)=Q := by
  have left : S*Wᵀ*W=1 := by rw [Matrix.mul_assoc,gram]
  rw [← span,← Matrix.mul_assoc (S*Wᵀ),left,Matrix.one_mul]

/-- Forward measured differences at the old outputs. Variable H accounts
for each reference return. No change of the physical time step. -/
noncomputable def oldTrace [DecidableEq m] (U Y : Matrix m m ℝ) (W : Matrix m r ℝ)
    (R : Matrix r m ℝ) : ℕ → Matrix m m ℝ → ℝ
  | 0, _ => 0
  | n+1, H => trace (R*(H*U^n)*W) + oldTrace U Y W R n (Y*H)

variable (U Y : Matrix m m ℝ) (W : Matrix m r ℝ) (R : Matrix r m ℝ)

theorem full_relative_trace [DecidableEq m] (cover : W*R=U-Y) (n : ℕ) (H : Matrix m m ℝ) :
    trace (H*(U^n - Y^n))=oldTrace U Y W R n H := by
  induction n generalizing H with
  | zero => simp [oldTrace]
  | succ n h =>
    have split : U^(n+1)-Y^(n+1) = U^n*(U-Y)+(U^n-Y^n)*Y := by
      rw [pow_succ,pow_succ,Matrix.mul_sub, Matrix.sub_mul]; abel
    rw [split,Matrix.mul_add,trace_add,oldTrace,← Matrix.mul_assoc H (U^n-Y^n),
        trace_mul_comm _ Y,← Matrix.mul_assoc Y H,h, ← Matrix.mul_assoc H (U^n),
        trace_mul_comm,← cover,Matrix.mul_assoc W, ← trace_mul_comm W]

theorem first_actual_return (cover : W*R=U-Y) :
    trace U-trace Y=trace (R*W) := by
  rw [← trace_sub, ← cover,trace_mul_comm]

theorem ordered_deficit (p mass pair : ℝ) (hp : 0 < p)
    (f : r → ℝ) (h : p^3*mass-pair=p^3*∑ j, (f j)^2) :
    pair=p^3*mass ↔ ∀ j, f j=0 := by
  constructor
  · intro full
    rw [full,sub_self] at h
    have empty : (∑ j, (f j)^2)=0 := by
      exact (mul_eq_zero.mp h.symm).resolve_left (by positivity)
    have zero := (Finset.sum_eq_zero_iff_of_nonneg (fun i _ => sq_nonneg (f i))).mp empty
    intro i
    exact sq_eq_zero_iff.mp (zero i (Finset.mem_univ i))
  · intro exactValue
    simp [exactValue] at h
    linarith

end ObservedReturns

section FixedInvocation
variable {X : Type*} [AddCommGroup X] [Module ℝ X] [FiniteDimensional ℝ X]
variable {ι K : Type*} [Fintype ι]

/-- A common list of eigenvectors can be separated even if the slice
maps do not commute on the rest of the paid work space. -/
theorem old_eigenpair (T : K → Module.End ℝ X)
    (u : ι → X) (v : ι → K → ℝ)
    (ne : ∀ i, u i ≠ 0) (acts : ∀ i k, T k (u i)=v i k • u i)
    (many : Module.finrank ℝ X < Fintype.card ι) :
    ∃ i j, i≠j ∧ v i=v j := by
  classical
  by_contra noPair
  have li : LinearIndependent ℝ u := by
    rw [Fintype.linearIndependent_iff]
    intro c eq i
    have isolate (s : Finset ι) (hi : i ∉ s) :
        ∃ L : Module.End ℝ X, L (u i) ≠ 0 ∧ ∀ j ∈ s, L (u j) = 0 := by
      induction s using Finset.induction_on with
      | empty => exact ⟨LinearMap.id, ne i, by simp⟩
      | @insert j s _ hs =>
        simp only [Finset.mem_insert,not_or] at hi
        obtain ⟨L,survive,kill⟩ := hs hi.2
        have diff : ∃ k, v i k ≠ v j k := by
          by_contra h
          push Not at h
          exact noPair ⟨i,j,hi.1,funext h⟩
        obtain ⟨k,hk⟩ := diff
        let D : Module.End ℝ X := T k - (v j k) • LinearMap.id
        have action (a : ι) : L (D (u a)) = (v a k-v j k) • L (u a) := by
          simp [D,acts,sub_smul]
        refine ⟨L.comp D, ?_, ?_⟩
        · rw [LinearMap.comp_apply,action]
          exact smul_ne_zero (sub_ne_zero.mpr hk) survive
        · intro a ha
          rw [LinearMap.comp_apply,action]
          rcases Finset.mem_insert.mp ha with h|h
          · simp [h]
          · simp [kill a h]
    obtain ⟨L,survive,kill⟩ := isolate (Finset.univ.erase i) (by simp)
    have h := congrArg L eq
    rw [map_sum,map_zero,Finset.sum_eq_single_of_mem i (Finset.mem_univ i)] at h
    · rw [map_smul] at h
      exact (smul_eq_zero.mp h).resolve_right survive
    · intro j hj hji
      rw [map_smul,kill j (Finset.mem_erase.mpr ⟨hji,hj⟩),smul_zero]
  exact (not_le.mpr many) li.fintype_card_le_finrank

/-- The two squared norms are measured on one column and a difference
of two columns on a level. Neither their eigenvalues nor a priori
uniformity of the apparatus are supplied. -/
theorem old_levels_zero (T : K → Module.End ℝ X) (F : ι → K → Module.End ℝ X)
    (u : ι → ι → X) (l c : ι → ι → K → ℝ) (big : Module.finrank ℝ X < Fintype.card ι)
    (ne : ∀ i j, u i j ≠ 0)
    (mean : ∀ i j k, T k (u i j)=l i j k • u i j)
    (change : ∀ i j k, F i k (u i j)=c i j k • u i j)
    (levels : ι → ℝ) (diff : Function.Injective levels)
    (b : ℝ) (speed size : (K → ℝ) → ℝ)
    (one : ∀ i j, b=levels i * speed (l i j) + size (c i j))
    (two : ∀ i j k, j ≠ k → l i j=l i k → c i j=c i k →
      levels i * speed (l i j)=size (c i j)) : b=0 := by
  classical
  have twins (i : ι) : ∃ j k, j ≠ k ∧ l i j=l i k ∧ c i j=c i k := by
    obtain ⟨j,k,neq,h⟩ := old_eigenpair
      (Sum.elim T (F i)) (u i) (fun j => Sum.elim (l i j) (c i j)) (ne i)
      (by intro j a; cases a with
          | inl z => exact mean i j z
          | inr z => exact change i j z) big
    exact ⟨j,k,neq,funext (fun a => congrFun h (.inl a)),
          funext (fun a => congrFun h (.inr a))⟩
  choose j k neq both using twins
  have twice (i : ι) : b=2*levels i * speed (l i (j i)) := by
    linarith [one i (j i),two i (j i) (k i) (neq i) (both i).1 (both i).2]
  obtain ⟨r,s,nrs,h⟩ := old_eigenpair T (fun i => u i (j i)) (fun i => l i (j i))
    (fun i => ne i (j i)) (fun i => mean i (j i)) big
  have eq := twice r
  rw [h] at eq
  have cancel : (levels r-levels s)*speed (l s (j s))=0 := by linarith [twice s]
  have z := (mul_eq_zero.mp cancel).resolve_left (sub_ne_zero.mpr (diff.ne nrs))
  rw [twice s,z,mul_zero]

end FixedInvocation

section IssuedMeasurements

/-- Binary readout. Omission sums amplitudes before squaring. -/
def probSigns {A I : Type*} [Neg A] (test : A → I → ℝ) : Prop :=
  ∀ x y, (∀ i, test x i ^ 2 = test y i ^ 2) → x = y ∨ x = -y

theorem probSigns_root : probSigns (fun x : ℝ => fun _ : Unit => x) := by
  intro x y seen
  exact sq_eq_sq_iff_eq_or_eq_neg.mp (seen ())

def oneMoreReading {A I : Type*} [Add A] (test : A → I → ℝ) (v : A × A) :
    Option Bool × I → ℝ
  | (none,i) => test (v.1 + v.2) i
  | (some false,i) => test v.1 i
  | (some true,i) => test v.2 i

/-- Signs from one more recorded yes/no or no inspection, even
when the unmarked return vanishes. Iterate from probSigns_root. -/
theorem probSigns_step {A I : Type*} [AddCommGroup A] [Module ℝ A]
    (test : A → I → ℝ) (h : probSigns test) : probSigns (oneMoreReading test) := by
  have negfix (x : A) (hx : x = -x) : x = 0 := by
    have hz : (2 : ℝ) • x = 0 := by rw [two_smul,← eq_neg_iff_add_eq_zero]; exact hx
    exact (smul_eq_zero.mp hz).resolve_left (by norm_num)
  rintro ⟨a,b⟩ ⟨u,v⟩ obs
  have f := h a u (fun i => obs (some false,i))
  have g := h b v (fun i => obs (some true,i))
  have both := h (a+b) (u+v) (fun i => obs (none,i))
  rcases f with rfl | rfl <;> rcases g with rfl | rfl
  · exact Or.inl rfl
  · rcases both with e | e
    · have ev := negfix v (add_left_cancel e.symm)
      subst v
      simp
    · rw [neg_add] at e
      have eu := negfix a (add_right_cancel e)
      subst a
      simp
  · rcases both with e | e
    · have eu := negfix u (add_right_cancel e.symm)
      subst u
      simp
    · rw [neg_add] at e
      have ev := negfix b (add_left_cancel e)
      subst b
      simp
  · exact Or.inr rfl

theorem joint_mass_split (a b c d : ℝ) :
    a^2 + b^2 - (a-b)^2 + (c^2+d^2-(c-d)^2) -
      ((a-c)^2 + (b-d)^2 - ((a-c)-(b-d))^2) = 2*(a*d+b*c) := by
  ring

theorem fixed_old_sign (a b m : ℝ) (old : m ≠ 0)
    (same : a^2=b^2) (miss : (m-a)^2=(m-b)^2) : a=b := by
  have term : m*(a-b)=0 := by linarith
  exact sub_eq_zero.mp ((mul_eq_zero.mp term).resolve_left old)

variable {m r : Type*} [Fintype m] [Fintype r] [DecidableEq r]

/-- No assumption that all addresses are directly preparable.
Both X and L can be obtained from actual history words. -/
theorem issued_rank_recovery (Q : Matrix m m ℝ)
    (X : Matrix m r ℝ) (L : Matrix r m ℝ) (J : Matrix r r ℝ)
    (cap : Q.rank ≤ Fintype.card r)
    (sample : J * (L * (Q * X)) = 1) :
    Q * X * (J * (L * Q)) = Q := by
  have lower : Fintype.card r ≤ (Q * X).rank := by
    have z := (Matrix.rank_mul_le_right J (L*(Q*X))).trans
      (Matrix.rank_mul_le_right L (Q*X))
    rwa [sample, Matrix.rank_one] at z
  have sub : LinearMap.range (Q*X).mulVecLin ≤ LinearMap.range Q.mulVecLin := by
    rw [Matrix.mulVecLin_mul]
    exact LinearMap.range_comp_le_range _ _
  have eq := Submodule.eq_of_le_of_finrank_le sub (cap.trans lower)
  apply Matrix.mulVec_injective
  funext w
  have mem : Q.mulVecLin w ∈ LinearMap.range (Q*X).mulVecLin := by
    rw [eq]
    exact ⟨w,rfl⟩
  obtain ⟨y,hy⟩ := mem
  change (Q * X) *ᵥ y = Q *ᵥ w at hy
  rw [← Matrix.mulVec_mulVec w (Q*X),← Matrix.mulVec_mulVec w J,
      ← Matrix.mulVec_mulVec w L,← hy,Matrix.mulVec_mulVec y L,Matrix.mulVec_mulVec y J,sample,one_mulVec]

theorem issued_first_moment (U Y : Matrix m m ℝ)
    (X : Matrix m r ℝ) (L : Matrix r m ℝ) (J : Matrix r r ℝ)
    (cap : (U-Y).rank ≤ Fintype.card r)
    (sample : J * (L * ((U-Y)*X)) = 1) :
    trace U - trace Y = trace (J * (L * ((U*U - U*Y - Y*U + Y*Y) * X))) := by
  have res := first_actual_return U Y _ _ (issued_rank_recovery (U-Y) X L J cap sample)
  have h : U*U-U*Y-Y*U+Y*Y=(U-Y)*(U-Y) := by
    rw [Matrix.sub_mul,Matrix.mul_sub,Matrix.mul_sub]
    abel
  rw [h,res]
  simp only [Matrix.mul_assoc]

theorem issued_all_moments [DecidableEq m] (U Y : Matrix m m ℝ)
    (X : Matrix m r ℝ) (L : Matrix r m ℝ) (J : Matrix r r ℝ)
    (cap : (U-Y).rank ≤ Fintype.card r)
    (sample : J * (L * ((U-Y)*X)) = 1) (n : ℕ) :
    trace (U^n) - trace (Y^n) =
      oldTrace U Y ((U-Y)*X) (J*(L*(U-Y))) n 1 := by
  have res := full_relative_trace U Y _ _ (issued_rank_recovery (U-Y) X L J cap sample) n 1
  rwa [Matrix.one_mul,trace_sub] at res

end IssuedMeasurements


section ActualAddress

variable {m r : Type*} [Fintype m] [Fintype r]

/-- The common prefix and suffix may mix every wire. The changed
comparison occupies a single block of width card r in each setting. -/
theorem common_query_rank (A B C : Matrix m m ℝ)
    (P Q : Matrix m r ℝ) (H K : Matrix r m ℝ) :
    (A*(C+P*H)*B - A*(C+Q*K)*B).rank ≤ 2*Fintype.card r := by
  let L : Matrix m (r ⊕ r) ℝ := Matrix.of fun i j => Sum.elim (P i) (Q i) j
  let R : Matrix (r ⊕ r) m ℝ := Matrix.of fun i j =>
    Sum.elim (fun k => H k j) (fun k => -K k j) i
  have fact : L*R=P*H-Q*K := by
    ext i j
    simp [L,R,Matrix.mul_apply,Fintype.sum_sum_type,sub_eq_add_neg]
  have split : A*(C+P*H)*B-A*(C+Q*K)*B=A*(L*R)*B := by
    rw [fact,Matrix.mul_sub,Matrix.sub_mul,Matrix.mul_add,Matrix.mul_add,
        Matrix.add_mul,Matrix.add_mul]
    abel
  rw [split]
  have h := (rank_mul_le_left (A*(L*R)) B).trans ((rank_mul_le_right A (L*R)).trans
    ((rank_mul_le_left L R).trans (rank_le_card_width L)))
  simpa [two_mul] using h

omit [Fintype m] in
/-- Each pair of names uses the SAME nonzero old reference.
The common sign is the only ambiguity of the full real matrix. -/
theorem all_addresses_same_sign {A I : Type*} [AddCommGroup A] [Module ℝ A]
    (test : A → I → ℝ) (separates : probSigns test)
    (origin cell : A →ₗ[ℝ] ℝ)
    (x y : m → m → A) (U V : Matrix m m ℝ) (s t : ℝ)
    (old : s ≠ 0) (scale : m → m → ℝ) (nz : ∀ i j, scale i j ≠ 0)
    (sx : ∀ i j, origin (x i j)=s) (sy : ∀ i j, origin (y i j)=t)
    (here : ∀ i j, cell (x i j) = scale i j * U i j)
    (there : ∀ i j, cell (y i j) = scale i j * V i j)
    (same : ∀ i j k, test (x i j) k ^ 2 = test (y i j) k ^ 2) :
    U=V ∨ U= -V := by
  by_cases eq : s=t
  · left
    ext i j
    rcases separates _ _ (same i j) with e | e
    · apply mul_left_cancel₀ (nz i j)
      rw [← here,← there,e]
    · have bad := sx i j
      rw [e,map_neg,sy] at bad
      exfalso
      apply old
      linarith
  · right
    ext i j
    rcases separates _ _ (same i j) with e | e
    · have bad := sx i j
      rw [e,sy] at bad
      exact (eq bad.symm).elim
    · apply mul_left_cancel₀ (nz i j)
      rw [Matrix.neg_apply,mul_neg,← here,← there,e,map_neg]

theorem gold_diagonal (U : Matrix m m ℝ) (b g : m → ℝ)
    (a c : ℝ) (flat : ∀ i, b i * g i=c) :
    (∑ i, a*b i*g i*U i i)=a*c*U.trace := by
  simp only [mul_assoc,flat,← Finset.mul_sum]
  simp [trace,Matrix.diag_apply,Finset.mul_sum,← mul_assoc]

end ActualAddress


section MatchedPrice

theorem three_joint_masses (c mu t : ℝ) :
    (c*t)^2+(c*mu)^2-(c*(t-mu))^2 = 2*c^2*mu*t := by
  ring

theorem three_joint_masses_unique (c mu t u : ℝ) (live : c ≠ 0) (old : mu ≠ 0)
    (agree : (c*t)^2=(c*u)^2) (reject : (c*(t-mu))^2=(c*(u-mu))^2) : t=u := by
  have eq := three_joint_masses c mu t
  rw [agree,reject,three_joint_masses] at eq
  exact (mul_left_cancel₀ (by simp [live,old] : (2:ℝ)*c^2*mu ≠ 0) eq).symm

theorem two_new_letters (p : ℝ) (gold : p+p^2=1) (live : 0<p) :
    p^2+p^4<1 := by
  have k : p^2+p^4 + 2*p^3=1 := by
    calc
      _ = (p+p^2)^2 := by ring
      _ = 1 := by rw [gold,one_pow]
  linarith [show 0<2*p^3 by positivity]

variable {m r : Type*} [Fintype m] [Fintype r] [DecidableEq r]

/-- A minor of the signed history matrix gives the lower bound
on every real amplitude realization, regardless of its coordinates. -/
theorem history_minimum (X : Matrix m r ℝ) (L : Matrix r m ℝ) (J : Matrix r r ℝ)
    (seen : J*(L*X)=1) : Fintype.card r ≤ Fintype.card m := by
  have h := (Matrix.rank_mul_le_right J (L*X)).trans
    ((Matrix.rank_mul_le_right L X).trans (Matrix.rank_le_card_height X))
  rwa [seen,Matrix.rank_one] at h

/-- All entries here are measured between the same two families of
histories. Stability is needed only on their linear span. -/
theorem measured_turn (X : Matrix m r ℝ) (L : Matrix r m ℝ) (J : Matrix r r ℝ)
    (U : Matrix m m ℝ)
    (seen : J*(L*X)=1) (stable : ∃ A, U*X=X*A) :
    U*X = X*(J*(L*(U*X))) := by
  obtain ⟨A,h⟩ := stable
  rw [h,← Matrix.mul_assoc L,← Matrix.mul_assoc J,seen,Matrix.one_mul]

variable [DecidableEq m]

/-- When the measured minor fills the apparatus no unobserved trace,
not even a constant one, is left. -/
theorem measured_price_whole (X : Matrix m r ℝ) (L : Matrix r m ℝ) (J : Matrix r r ℝ)
    (U : Matrix m m ℝ) (n : ℕ)
    (seen : J*(L*X)=1) (full : Fintype.card m ≤ Fintype.card r) :
    trace (U^n)=trace ((J*(L*(U*X)))^n) := by
  have cap : (1 : Matrix m m ℝ).rank ≤ Fintype.card r := by
    rwa [Matrix.rank_one]
  have both : X*(J*L)=1 := by
    have e := issued_rank_recovery (1 : Matrix m m ℝ) X L J cap (by simpa using seen)
    simpa using e
  let A := J*(L*(U*X))
  have one : U*X=X*A := by
    dsimp [A]
    rw [← Matrix.mul_assoc J,← Matrix.mul_assoc X,both,Matrix.one_mul]
  have powers : U^n*X=X*A^n := by
    induction n with
    | zero => simp
    | succ j ih =>
      rw [pow_succ',pow_succ' A,Matrix.mul_assoc,ih,← Matrix.mul_assoc,one,Matrix.mul_assoc]
  change trace (U^n)=trace (A^n)
  calc
    _ = trace ((U^n*X)*(J*L)) := by rw [Matrix.mul_assoc,both,Matrix.mul_one]
    _ = trace (A^n) := by
      rw [powers, trace_mul_comm, ← Matrix.mul_assoc,Matrix.mul_assoc J L,seen,Matrix.one_mul]

/-- No bound on the rank of the field substitution. The entire change
must take values in the common reported span. The complementary heat
term is paid and is constant across the compared settings. -/
theorem measured_price_change (X : Matrix m r ℝ) (L : Matrix r m ℝ) (J : Matrix r r ℝ)
    (U V : Matrix m m ℝ) (n : ℕ)
    (seen : J*(L*X)=1) (stable : ∃ A, U*X=X*A) (stable' : ∃ B, V*X=X*B)
    (change : ∃ R, U-V=X*R) :
    trace (U^n) - trace (V^n) =
      trace ((J*(L*(U*X)))^n) - trace ((J*(L*(V*X)))^n) := by
  let A := J*(L*(U*X))
  let B := J*(L*(V*X))
  have e : U*X=X*A := measured_turn X L J U seen stable
  have f : V*X=X*B := measured_turn X L J V seen stable'
  obtain ⟨R,u⟩ := change
  have cov : ∃ C, U^n-V^n=X*C := by
    induction n with
    | zero => exact ⟨0,by simp⟩
    | succ j ih =>
      obtain ⟨C,h⟩ := ih
      refine ⟨A*C+R*V^j,?_⟩
      rw [Matrix.mul_add,← Matrix.mul_assoc,← e,Matrix.mul_assoc,← h,← Matrix.mul_assoc X,
        ← u, Matrix.mul_sub,Matrix.sub_mul,pow_succ',pow_succ' V]
      abel
  have po : U^n*X=X*A^n ∧ V^n*X=X*B^n := by
    clear cov
    induction n with
    | zero => simp
    | succ j ih =>
      constructor
      · rw [pow_succ',pow_succ' A,Matrix.mul_assoc,ih.1,← Matrix.mul_assoc,e,Matrix.mul_assoc]
      · rw [pow_succ',pow_succ' B,Matrix.mul_assoc,ih.2,← Matrix.mul_assoc,f,Matrix.mul_assoc]
  obtain ⟨C,h⟩ := cov
  have t := congrArg (fun Y => J*(L*(Y*X))) h
  change J*(L*((U^n-V^n)*X))=J*(L*(X*C*X)) at t
  rw [Matrix.sub_mul,po.1,po.2,← Matrix.mul_sub, ← Matrix.mul_assoc L X,
      ← Matrix.mul_assoc J,seen,Matrix.one_mul,Matrix.mul_assoc X,
      ← Matrix.mul_assoc L X,← Matrix.mul_assoc J,seen,Matrix.one_mul] at t
  change trace (U^n)-trace (V^n)=trace (A^n)-trace (B^n)
  rw [← trace_sub,← trace_sub,h,t,trace_mul_comm]

end MatchedPrice

section RetainedVerdict
open scoped MatrixOrder
variable {m r : Type*} [Fintype m] [DecidableEq m] [Fintype r]

/-- A positive subevent cannot detect a vector excluded by the entire
old outcome. F is the sum of all other outcomes with this same report. -/
theorem retained_subevent (E F : Matrix m m ℝ) (X : Matrix m r ℝ)
    (he : 0 ≤ E) (hf : 0 ≤ F) (h : (E + F) * X = 0) :
    E * X = 0 ∧ Xᴴ * E = 0 := by
  obtain ⟨A,rfl⟩ := CStarAlgebra.nonneg_iff_eq_star_mul_self.mp he
  obtain ⟨B,rfl⟩ := CStarAlgebra.nonneg_iff_eq_star_mul_self.mp hf
  change (Aᴴ * A + Bᴴ * B) * X = 0 at h
  have v : (A * X)ᴴ * (A * X) + (B * X)ᴴ * (B * X) = 0 := by
    have u := congrArg (fun Y => Xᴴ * Y) h
    change Xᴴ * ((Aᴴ * A + Bᴴ * B) * X) = Xᴴ * 0 at u
    simp only [Matrix.add_mul, Matrix.mul_add, Matrix.mul_assoc, Matrix.mul_zero] at u
    simpa only [conjTranspose_mul, Matrix.mul_assoc] using u
  have q : (A * X)ᴴ * (A * X) ≤ 0 :=
    (le_add_of_nonneg_right (Matrix.posSemidef_conjTranspose_mul_self (B * X)).nonneg).trans_eq v
  have s := Matrix.conjTranspose_mul_self_eq_zero.mp
    (le_antisymm q (Matrix.posSemidef_conjTranspose_mul_self (A * X)).nonneg)
  change Aᴴ * A * X = 0 ∧ Xᴴ * (Aᴴ * A) = 0
  constructor
  · rw [Matrix.mul_assoc,s,Matrix.mul_zero]
  · rw [← Matrix.mul_assoc,← conjTranspose_mul,s,conjTranspose_zero,Matrix.zero_mul]

/-- An arbitrary final observation, including rejects, with an exact
old binary marginal. Neither a reference nor the input is restricted.
E and D occur with the selected final result. F and K are the rest. -/
theorem compatible_reading (E F D K : Matrix m m ℝ) (X Y : Matrix m r ℝ)
    (he : 0 ≤ E) (hf : 0 ≤ F) (hd : 0 ≤ D) (hk : 0 ≤ K)
    (noY : (E + F) * Y = 0) (noX : (D + K) * X = 0) :
    (X + Y)ᴴ * (E + D) * (X + Y) = (X - Y)ᴴ * (E + D) * (X - Y) := by
  obtain ⟨e,f⟩ := retained_subevent E F Y he hf noY
  obtain ⟨d,k⟩ := retained_subevent D K X hd hk noX
  simp only [conjTranspose_add, conjTranspose_sub, Matrix.mul_add, Matrix.add_mul,
    Matrix.sub_mul, Matrix.mul_sub, f,k,Matrix.zero_mul,add_zero,sub_zero,
    zero_add,Matrix.mul_assoc,e,d,Matrix.mul_zero]
  abel

/-- Tight scalar bound after the two positive Schwarz inequalities.
The loss here counts BOTH ways to misreport the retained verdict. -/
theorem retained_error_bound (u v a b : ℝ) :
    (2 * (u*b + a*v))^2 ≤ 4 * ((u^2 + v^2) * (a^2 + b^2)) := by
  nlinarith [sq_nonneg (2 * (u*a - v*b))]

end RetainedVerdict

section GoldenSum
/- A column of a finite word in G, X and CX. Coefficients are stored
in the integral basis 1, a, a^2, a^3 with a^4 = 1 - a^2. -/
abbrev GoldCell := ℤ × ℤ × ℤ × ℤ

def timesRoot : GoldCell →+ GoldCell where
  toFun v := (v.2.2.2, v.1, v.2.1 - v.2.2.2, v.2.2.1)
  map_zero' := by simp
  map_add' := by
    intro a b
    simp
    abel

def timesSquare := timesRoot.comp timesRoot

def goldMass (a : ℝ) (v : GoldCell) : ℝ :=
  v.1 + a * v.2.1 + a^2 * v.2.2.1 + a^3 * v.2.2.2

theorem root_letter (a : ℝ) (ha : a^4 + a^2 = 1) (w : GoldCell) :
    goldMass a (timesRoot w) = a * goldMass a w := by
  simp [timesRoot, goldMass]
  linear_combination -(w.2.2.2 : ℝ) * ha

theorem square_letter (a : ℝ) (ha : a^4 + a^2 = 1) (w : GoldCell) :
    goldMass a (timesSquare w) = a^2 * goldMass a w := by
  change goldMass a (timesRoot (timesRoot w)) = _
  rw [root_letter a ha, root_letter a ha]
  ring

def totalResidue (odd : Bool) (v : GoldCell) : Prop :=
  if odd then
    v.1 % 2 = 0 ∧ v.2.1 % 2 = 1 ∧ v.2.2.1 % 2 = 1 ∧
      v.2.2.2 % 2 = 0 ∧ (v.1 + v.2.1) % 4 = 1
  else
    v.1 % 2 = 1 ∧ v.2.1 % 2 = 0 ∧ v.2.2.1 % 2 = 0 ∧
      v.2.2.2 % 2 = 0 ∧ (v.1 + v.2.2.1) % 4 = 1

def partResidue (odd : Bool) (v : GoldCell) : Prop :=
  if odd then v.1 % 2 = 0 else (v.2.2.1 + v.2.2.2) % 2 = 0

theorem sum_gold_step (odd : Bool) (T K : GoldCell)
    (h : totalResidue odd T) (k : partResidue odd K) :
    totalResidue (!odd) (timesRoot T + timesSquare (T - (K+K))) := by
  cases odd <;> simp [totalResidue,partResidue,timesSquare,timesRoot] at * <;> omega

theorem part_gold_step (odd : Bool) (T A B E : GoldCell)
    (h : totalResidue odd T) (k : partResidue odd A)
    (flip : B = A ∨ B + A = T) :
    partResidue (!odd) (timesRoot A + timesSquare (B - (E+E))) := by
  cases odd <;> simp [totalResidue,partResidue,timesSquare,timesRoot, Prod.ext_iff] at * <;> omega

variable {I : Type*} [Fintype I]

def maskMass (f : I → GoldCell) (b : I → Bool) : GoldCell :=
  ∑ i, if b i then f i else 0

def goldTurn (v : I → GoldCell) (e : I ≃ I) (z : I → Bool) (y : I) : GoldCell :=
  timesRoot (v y) + timesSquare (if z (e.symm y) then -v (e.symm y) else v (e.symm y))

theorem gold_total_turn (v : I → GoldCell) (e : I ≃ I) (z : I → Bool) :
    (∑ i, goldTurn v e z i) =
      timesRoot (∑ i, v i) + timesSquare ((∑ i, v i) - (maskMass v z + maskMass v z)) := by
  unfold goldTurn maskMass
  rw [Finset.sum_add_distrib,← map_sum,← map_sum,← Finset.sum_add_distrib,← Finset.sum_sub_distrib]
  congr 2
  rw [← e.sum_comp]
  apply Finset.sum_congr rfl
  intro i _
  cases h : z i <;> simp [h]

theorem gold_part_turn (v : I → GoldCell) (e : I ≃ I) (z b : I → Bool) :
    maskMass (goldTurn v e z) b = timesRoot (maskMass v b) +
      timesSquare (maskMass v (b ∘ e) -
        (maskMass v (fun i => b (e i) && z i) + maskMass v (fun i => b (e i) && z i))) := by
  unfold maskMass goldTurn
  have split (y : I) : (if b y then (timesRoot (v y) + timesSquare
        (if z (e.symm y) then -v (e.symm y) else v (e.symm y))) else 0) =
      timesRoot (if b y then v y else 0) +
      timesSquare (if b y then (if z (e.symm y) then -v (e.symm y) else v (e.symm y)) else 0) := by
    cases b y <;> simp
  simp only [split]
  rw [Finset.sum_add_distrib,← map_sum,← map_sum,← Finset.sum_add_distrib,← Finset.sum_sub_distrib]
  congr 2
  rw [← e.sum_comp]
  apply Finset.sum_congr rfl
  intro i _
  simp only [Function.comp_apply, Equiv.symm_apply_apply]
  rcases Bool.eq_false_or_eq_true (b (e i)) with hb|hb <;>
    rcases Bool.eq_false_or_eq_true (z i) with hz|hz <;> simp [hb,hz]



variable [DecidableEq I]

/-- The family of masks need only contain each tested bit and be
stable under the affine permutation gates. For a G its direction
flips each affine mask everywhere or nowhere. -/
inductive GoldWord (A : Set (I → Bool)) : Bool → (I → GoldCell) → Prop where
  | start (x : I) : GoldWord A false (fun i => if i = x then (1,0,0,0) else 0)
  | affine {odd f} (e : I ≃ I) (perm : ∀ b ∈ A, b ∘ e ∈ A)
      (prev : GoldWord A odd f) : GoldWord A odd (f ∘ e.symm)
  | gold {odd f} (e : I ≃ I) (z : I → Bool) (hz : z ∈ A)
      (dir : ∀ b ∈ A, b ∘ e = b ∨ b ∘ e = (fun i => !(b i)))
      (prev : GoldWord A odd f) : GoldWord A (!odd) (goldTurn f e z)

theorem golden_word_sum {A : Set (I → Bool)} {odd : Bool} {f : I → GoldCell}
    (exec : GoldWord A odd f) :
    totalResidue odd (∑ i, f i) ∧ ∀ b ∈ A, partResidue odd (maskMass f b) := by
  induction exec with
  | start x =>
    constructor
    · simp [totalResidue]
    · intro b _
      have t : maskMass (fun i => if i = x then (1,0,0,0) else 0) b =
          (if b x then (1,0,0,0) else 0) := by
        unfold maskMass
        rw [Finset.sum_eq_single x]
        · simp
        · intro i _ ne
          simp [ne]
        · simp
      rw [t]
      cases b x <;> simp [partResidue]
  | @affine odd f e perm _ ih =>
    constructor
    · rw [← e.sum_comp]
      simpa only [Function.comp_apply,Equiv.symm_apply_apply] using ih.1
    · intro b hb
      have t : maskMass (f ∘ e.symm) b = maskMass f (b ∘ e) := by
        unfold maskMass
        rw [← e.sum_comp]
        apply Finset.sum_congr rfl
        intro i _
        rcases Bool.eq_false_or_eq_true (b (e i)) with hb|hb <;> simp [hb]
      rw [t]
      exact ih.2 _ (perm b hb)
  | @gold odd f e z hz dir _ ih =>
    constructor
    · rw [gold_total_turn]
      exact sum_gold_step odd _ _ ih.1 (ih.2 z hz)
    · intro b hb
      rw [gold_part_turn]
      refine part_gold_step odd _ _ _ _ ih.1 (ih.2 b hb) ?_
      rcases dir b hb with h | h
      · exact Or.inl (congrArg (maskMass f) h)
      · right
        rw [h]
        unfold maskMass
        rw [← Finset.sum_add_distrib]
        apply Finset.sum_congr rfl
        intro i _
        rcases Bool.eq_false_or_eq_true (b i) with hb|hb <;> simp [hb]

/-- Signs can be read from the total of ONE column. The two programs
need neither the same length nor the same gate counts. -/
theorem golden_no_opposite {A B : Set (I → Bool)} {p q : Bool} {f g : I → GoldCell}
    (exec : GoldWord A p f) (other : GoldWord B q g) :
    (∑ i, f i) ≠ -(∑ i, g i) := by
  have h := (golden_word_sum exec).1
  have k := (golden_word_sum other).1
  intro e
  rw [e] at h
  cases p <;> cases q <;> simp [totalResidue] at h k <;> omega

theorem golden_no_negative {A : Set (I → Bool)} {p : Bool} {f : I → GoldCell}
    (exec : GoldWord A p f) :
    (∑ i, f i) ≠ (-1,0,0,0) := by
  have h := (golden_word_sum exec).1
  intro e
  rw [e] at h
  cases p <;> simp [totalResidue] at h

end GoldenSum

section GoldenReal
open scoped goldenRatio

theorem conjugate_pair_zero (v w : ℤ) (h : (v:ℝ) - φ * w = 0) : v = 0 ∧ w = 0 := by
  by_cases hw : w = 0
  · simp [hw] at h
    exact ⟨h,hw⟩
  exfalso
  have hw' : (w:ℝ) ≠ 0 := by exact_mod_cast hw
  apply Real.goldenRatio_irrational
  refine ⟨(v:ℚ)/w, ?_⟩
  push_cast
  apply (div_eq_iff hw').mpr
  linarith

/-- Injectivity of the coefficient coordinates at the real physical
root. Conjugate the squared relation through the existing paired field. -/
theorem cell_coordinates (a : ℝ) (ha : a^2 = -ψ) (t : GoldCell)
    (h : goldMass a t = 0) : t = 0 := by
  rcases t with ⟨u,v,w,x⟩
  have linear (i j : ℤ) : paired ((i:ℝ)-ψ*j) ((i:ℝ)-φ*j) := by
    refine ⟨i,-(j:ℚ), ?_, ?_⟩ <;> push_cast <;> ring
  have s : paired ψ φ := ⟨0,1, by simp, by simp⟩
  have hu := linear u w
  have hv := linear v x
  have mass := pair_add (pair_rat 1)
    (pair_add (pair_mul hu hu) (pair_mul s (pair_mul hv hv)))
  have factor : (u:ℝ)-ψ*w+a*((v:ℝ)-ψ*x) = 0 := by
    simp only [goldMass] at h
    rw [show ψ = -a^2 by linarith]
    linarith
  have vanish : ((u:ℝ)-ψ*w)*((u:ℝ)-ψ*w) + ψ*(((v:ℝ)-ψ*x)*((v:ℝ)-ψ*x)) = 0 := by
    rw [show ψ = -a^2 by linarith]
    rw [show ψ = -a^2 by linarith] at factor
    linear_combination ((u:ℝ) - -a^2*w - a*((v:ℝ) - -a^2*x)) * factor
  rw [vanish,add_zero,Rat.cast_one] at mass
  have z := pair_one mass
  have pos := Real.goldenRatio_pos
  have t : 0 ≤ φ * (((v:ℝ)-φ*x)*((v:ℝ)-φ*x)) := mul_nonneg pos.le (mul_self_nonneg _)
  have l : (u:ℝ)-φ*w=0 := by nlinarith [sq_nonneg ((u:ℝ)-φ*w)]
  rw [l,zero_mul] at z
  have j : (v:ℝ)-φ*x=0 := by
    have c : φ * (((v:ℝ)-φ*x)*((v:ℝ)-φ*x))=0 := by linarith
    exact mul_self_eq_zero.mp ((mul_eq_zero.mp c).resolve_left pos.ne')
  obtain ⟨rfl,rfl⟩ := conjugate_pair_zero _ _ l
  obtain ⟨rfl,rfl⟩ := conjugate_pair_zero _ _ j
  rfl

def evalCell (a : ℝ) : GoldCell →+ ℝ where
  toFun := goldMass a
  map_zero' := by simp [goldMass]
  map_add' := by
    intro u v
    simp [goldMass]
    ring

variable {I : Type*} [Fintype I] [DecidableEq I]

theorem golden_absolute_column (a : ℝ) (ha : a^2 = -ψ)
    {A B : Set (I → Bool)} {p q : Bool} {f g : I → GoldCell}
    (exec : GoldWord A p f) (other : GoldWord B q g) :
    (∑ i, goldMass a (f i)) ≠ -(∑ i, goldMass a (g i)) := by
  change (∑ i, evalCell a (f i)) ≠ -(∑ i, evalCell a (g i))
  rw [← map_sum,← map_sum]
  intro h
  apply golden_no_opposite exec other
  apply eq_neg_iff_add_eq_zero.mpr
  apply cell_coordinates a ha
  change evalCell a _ = _
  rw [map_add,h,neg_add_cancel]

theorem golden_signed_row (a : ℝ) (ha : a^2 = -ψ)
    {A B : Set (I → Bool)} {p q : Bool} {f g : I → GoldCell}
    (exec : GoldWord A p f) (other : GoldWord B q g)
    (read : goldMass a ∘ f = goldMass a ∘ g ∨ goldMass a ∘ f = -(goldMass a ∘ g)) :
    goldMass a ∘ f = goldMass a ∘ g := by
  refine read.resolve_right ?_
  intro neg
  apply golden_absolute_column a ha exec other
  simp_rw [← Finset.sum_neg_distrib]
  apply Finset.sum_congr rfl
  intro i _
  exact congrFun neg i

end GoldenReal

section RegisteredRow
open scoped goldenRatio
variable {I J : Type*} [Fintype I] [Fintype J]

/-- Abstract interpolation boundary used for the golden product settings.
Every nonzero row must be visible at D of the 2D-1 inputs. -/
def rowCoverage (T : (I → ℝ) →ₗ[ℝ] (J → ℝ)) : Prop :=
  ∀ w, w ≠ 0 → Fintype.card I ≤ (Finset.univ.filter (fun j => T w j ≠ 0)).card

theorem joint_nonzero_rows (T : (I → ℝ) →ₗ[ℝ] (J → ℝ))
    (size : Fintype.card J < 2 * Fintype.card I) (seen : rowCoverage T)
    (x y : I → ℝ) (all : ∀ j, T x j * T y j = 0) : x = 0 ∨ y = 0 := by
  classical
  by_contra! h
  let A := Finset.univ.filter (fun j => T x j ≠ 0)
  let B := Finset.univ.filter (fun j => T y j ≠ 0)
  have dis : Disjoint A B := by
    apply Finset.disjoint_left.mpr
    intro j hj hk
    exact mul_ne_zero (Finset.mem_filter.mp hj).2 (Finset.mem_filter.mp hk).2 (all j)
  have bound := Finset.card_le_univ (A ∪ B)
  rw [Finset.card_union_of_disjoint dis] at bound
  have h1 : Fintype.card I ≤ A.card := seen x h.1
  have h2 : Fintype.card I ≤ B.card := seen y h.2
  omega

theorem measured_row_tangent (T : (I → ℝ) →ₗ[ℝ] (J → ℝ))
    (size : Fintype.card J < 2 * Fintype.card I) (seen : rowCoverage T)
    (x v w : I → ℝ) (nz : x ≠ 0)
    (all : ∀ j, 2 * T x j * T v j = 2 * T x j * T w j) : v = w := by
  apply sub_eq_zero.mp
  refine (joint_nonzero_rows T size seen x (v - w) ?_).resolve_left nz
  intro j
  rw [map_sub,Pi.sub_apply]
  linarith [all j]

variable [DecidableEq I]

theorem oriented_golden_row (a : ℝ) (ha : a^2 = -ψ)
    {A B : Set (I → Bool)} {p q : Bool} {f g : I → GoldCell}
    (exec : GoldWord A p f) (other : GoldWord B q g)
    (T : (I → ℝ) →ₗ[ℝ] (J → ℝ))
    (size : Fintype.card J < 2 * Fintype.card I) (seen : rowCoverage T)
    (obs : ∀ j, T (goldMass a ∘ f) j ^ 2 = T (goldMass a ∘ g) j ^ 2) :
    goldMass a ∘ f = goldMass a ∘ g := by
  let x := goldMass a ∘ f
  let y := goldMass a ∘ g
  have test : ∀ j, T (x-y) j * T (x+y) j = 0 := by
    intro j
    rw [map_add,map_sub,Pi.add_apply,Pi.sub_apply]
    have h : T x j ^ 2 = T y j ^ 2 := obs j
    linarith
  apply golden_signed_row a ha exec other
  rcases joint_nonzero_rows T size seen (x-y) (x+y) test with h | h
  · exact Or.inl (sub_eq_zero.mp h)
  · exact Or.inr (eq_neg_iff_add_eq_zero.mpr h)

end RegisteredRow

section RepeatedReading

def fourBitLines (a p x y : ℝ) (v : Bool × Bool) : ℝ :=
  match v with
  | (false,false) => x
  | (false,true) => y
  | (true,false) => a*x+p*y
  | (true,true) => -p*x+a*y

theorem one_dead_bit (a p : ℝ) (ha : 0 < a) (hp : 0 < p) (norm : a^2+p^2=1)
    (x y : ℝ) (live : x ≠ 0 ∨ y ≠ 0) :
    (Finset.univ.filter (fun v => fourBitLines a p x y v = 0)).card ≤ 1 := by
  have d1 (t : x=0) : y≠0 := live.resolve_left (not_not.mpr t)
  have d2 (t : y=0) : x≠0 := live.resolve_right (not_not.mpr t)
  have notBoth (f : a*x+p*y=0) (g : -p*x+a*y=0) : False := by
    have fx : x=0 := by linear_combination a*f - p*g - x*norm
    have fy : y=0 := by linear_combination p*f + a*g - y*norm
    exact d1 fx fy
  apply Finset.card_le_one.mpr
  rintro ⟨i,j⟩ h ⟨k,l⟩ t
  replace h := (Finset.mem_filter.mp h).2
  replace t := (Finset.mem_filter.mp t).2
  cases i <;> cases j <;> cases k <;> cases l <;> try rfl
  all_goals simp only [fourBitLines] at h t
  all_goals exfalso
  all_goals first
    | exact notBoth h t
    | exact notBoth t h
    | have w := d1 h; simp [h,hp.ne',ha.ne',w] at t
    | have w := d2 h; simp [h,hp.ne',ha.ne',w] at t
    | have w := d1 t; simp [t,hp.ne',ha.ne',w] at h
    | have w := d2 t; simp [t,hp.ne',ha.ne',w] at h

theorem common_live_bit (a p : ℝ) (ha : 0 < a) (hp : 0 < p) (norm : a^2+p^2=1)
    (x y u v b c : ℝ) (l : x ≠ 0 ∨ y ≠ 0) (k : u ≠ 0 ∨ v ≠ 0)
    (j : b ≠ 0 ∨ c ≠ 0) :
    ∃ i, fourBitLines a p x y i ≠ 0 ∧ fourBitLines a p u v i ≠ 0 ∧
      fourBitLines a p b c i ≠ 0 := by
  let bad (x y : ℝ) := Finset.univ.filter (fun i => fourBitLines a p x y i = 0)
  have h1 : (bad x y).card ≤ 1 := one_dead_bit _ _ ha hp norm _ _ l
  have h2 : (bad u v).card ≤ 1 := one_dead_bit _ _ ha hp norm _ _ k
  have h3 : (bad b c).card ≤ 1 := one_dead_bit _ _ ha hp norm _ _ j
  have h4 := Finset.card_union_le (bad x y) (bad u v)
  have h5 := Finset.card_union_le (bad x y ∪ bad u v) (bad b c)
  by_contra! fail
  have sub : Finset.univ ⊆ bad x y ∪ bad u v ∪ bad b c := by
    intro i _
    simp only [bad, Finset.mem_union, Finset.mem_filter,Finset.mem_univ,true_and]
    by_cases X : fourBitLines a p x y i = 0
    · exact Or.inl (Or.inl X)
    by_cases U : fourBitLines a p u v i = 0
    · exact Or.inl (Or.inr U)
    exact Or.inr (fail i X U)
  have too := Finset.card_le_card sub
  rw [Finset.card_univ,Fintype.card_prod,Fintype.card_bool] at too
  omega

variable {V J : Type*} [AddCommGroup V]

def seesThree (T : V → J → ℝ) : Prop :=
  ∀ u v w, u ≠ 0 → v ≠ 0 → w ≠ 0 → ∃ i, T u i ≠ 0 ∧ T v i ≠ 0 ∧ T w i ≠ 0

theorem seesThree_start : seesThree (fun x : ℝ => fun _ : Unit => x) := by
  intro x y z h k t
  exact ⟨(),h,k,t⟩

def nextBitReading (a p : ℝ) (T : V → J → ℝ) (s : V × V) (j : J × (Bool × Bool)) :=
  fourBitLines a p (T s.1 j.1) (T s.2 j.1) j.2

theorem seesThree_step (a p : ℝ) (ha : 0 < a) (hp : 0 < p) (norm : a^2+p^2=1)
    {T : V → J → ℝ} (h : seesThree T) : seesThree (nextBitReading a p T) := by
  have pick (v : V × V) (hv : v ≠ 0) :
      ∃ x, x ≠ 0 ∧ ∀ i, T x i ≠ 0 → T v.1 i ≠ 0 ∨ T v.2 i ≠ 0 := by
    by_cases l : v.1=0
    · have k : v.2 ≠ 0 := by
        intro t
        exact hv (Prod.ext l t)
      exact ⟨v.2,k,fun _ => Or.inr⟩
    exact ⟨v.1,l,fun _ => Or.inl⟩
  intro x y z hx hy hz
  obtain ⟨r,rr,rl⟩ := pick _ hx
  obtain ⟨s,ss,sl⟩ := pick _ hy
  obtain ⟨t,tt,tl⟩ := pick _ hz
  obtain ⟨i,ri,si,ti⟩ := h r s t rr ss tt
  obtain ⟨v,ok⟩ := common_live_bit a p ha hp norm _ _ _ _ _ _ (rl i ri) (sl i si) (tl i ti)
  exact ⟨(i,v),ok⟩

theorem two_reading_sign (T : V →+ (J → ℝ)) (live : seesThree T)
    (u x y : V) (hu : u ≠ 0)
    (joint : ∀ i, (T u i)^2 * (T x i)^2 = (T u i)^2 * (T y i)^2) :
    x = y ∨ x = -y := by
  by_contra! fail
  have h1 : x-y ≠ 0 := sub_ne_zero.mpr fail.1
  have h2 : x+y ≠ 0 := mt eq_neg_iff_add_eq_zero.mpr fail.2
  obtain ⟨i,hi,si,ti⟩ := live u (x-y) (x+y) hu h1 h2
  have e := mul_left_cancel₀ (pow_ne_zero 2 hi) (joint i)
  rcases sq_eq_sq_iff_eq_or_eq_neg.mp e with p | p
  · rw [map_sub,Pi.sub_apply,p,sub_self] at si
    exact si rfl
  · rw [map_add,Pi.add_apply,p,neg_add_cancel] at ti
    exact ti rfl

theorem two_reading_source (T : V →+ (J → ℝ)) (live : seesThree T)
    (u x v w : V) (hu : u ≠ 0) (hx : x ≠ 0)
    (joint : ∀ i, (T u i)^2*T x i*T v i = (T u i)^2*T x i*T w i) : v = w := by
  by_contra fail
  obtain ⟨i,hi,si,ti⟩ := live u x (v-w) hu hx (sub_ne_zero.mpr fail)
  have e := mul_left_cancel₀ (mul_ne_zero (pow_ne_zero 2 hi) si) (joint i)
  rw [map_sub,Pi.sub_apply,e,sub_self] at ti
  exact ti rfl

end RepeatedReading

section SharpRecord
/- Calculations modulo four, in any matrix ring. Q is twice a matrix,
and each of the indicated commutators is twice a matrix. Their products
therefore vanish. X and Y are translations of the read names. -/
theorem sharp_conjugation {R : Type*} [Ring R] (X Y Q : R)
    (hx : X*X=1) (zero : Q*X*Q=0)
    (rel : Y*((1+Q)*X*(1-Q)*X) = (1+Q)*X*(1-Q)*X*Y) :
    Y*(Q-X*Q*X) = (Q-X*Q*X)*Y := by
  have e : (1+Q)*X*(1-Q)*X = 1+(Q-X*Q*X) := by
    rw [mul_sub, mul_one, add_mul, one_mul, add_mul, zero, add_zero, sub_mul,
        add_mul, mul_assoc Q X X, hx, mul_one]
    abel
  rw [e, mul_add, mul_one, add_mul, one_mul] at rel
  exact add_left_cancel rel

theorem sharp_transfer {R : Type*} [Ring R] (X Y Q U V : R)
    (hx : X*X=1) (zero : Q*X*Q=0)
    (wt : V-U=Q*U) (sx : Q*(X*U-U*X)=0)
    (sy : (Q-X*Q*X)*(Y*U-U*Y)=0)
    (rel : Y*((1+Q)*X*(1-Q)*X) = (1+Q)*X*(1-Q)*X*Y) :
    Y*(V-U-X*(V-U)*X) = (V-U-X*(V-U)*X)*Y := by
  have step := sharp_conjugation X Y Q hx zero rel
  rw [mul_sub, sub_eq_zero] at sx sy
  have move : V-U-X*(V-U)*X = (Q-X*Q*X)*U := by
    rw [wt, sub_mul, mul_assoc X (Q*U), mul_assoc Q U X, ← sx, ← mul_assoc X Q, ← mul_assoc]
  rw [move, ← mul_assoc, step, mul_assoc, sy, ← mul_assoc]

/- At the fresh column the two single flips cancel in each rejected
row. The shared sign of each adjacent pair transfers those two
relations to the double flip. -/
theorem sharp_zero_diagonal (d e f g i j k : ℝ)
    (row1 : e+f=0) (row2 : g+i=0) (last : j+k-f-i=0) (lead : d=j) :
    d+e+g+k=0 := by
  linarith

theorem sharp_second_gap (p b c : ℝ) (lo : 1/2 < p) (hi : p < 2/3)
    (hb : 0 < b) (hc : 0 < c) :
    (8-16*p)*b+(24*p-16)*c < 0 := by
  exact add_neg (mul_neg_of_neg_of_pos (by linarith) hb)
    (mul_neg_of_neg_of_pos (by linarith) hc)

end SharpRecord

section OccupiedRecord
open scoped goldenRatio

variable {m r : Type*} [Fintype m] [Fintype r] [DecidableEq m] [DecidableEq r]

omit [DecidableEq r] in
/-- The successful branch is fixed as an operator, before normalizing.
The second equality also applies to any later interrogation inside it. -/
theorem occupied_joint_range (U : Matrix m m ℝ) (J Y : Matrix m r ℝ)
    (orth : Uᵀ * U = 1) (fresh : U * J = Y) (A : Matrix r r ℝ) :
    Y * Yᵀ * U = Y * Jᵀ ∧
      Uᵀ * (Y * A * Yᵀ) * U = J * A * Jᵀ := by
  have left : Uᵀ * Y = J := by
    rw [← fresh, ← Matrix.mul_assoc, orth, Matrix.one_mul]
  have right : Yᵀ * U = Jᵀ := by
    simpa only [Matrix.transpose_mul, Matrix.transpose_transpose] using congrArg transpose left
  constructor
  · rw [Matrix.mul_assoc, right]
  · rw [← Matrix.mul_assoc Uᵀ, ← Matrix.mul_assoc Uᵀ, left,
        Matrix.mul_assoc (J * A), right]

/-- A physical same-name projection cannot be both the transported
proper blank projection and certain on every input. -/
theorem occupied_not_fresh (U : Matrix m m ℝ) (J Y : Matrix m r ℝ)
    (orth : Uᵀ * U = 1) (fresh : U * J = Y) (proper : J * Jᵀ ≠ 1) :
    Uᵀ * (Y * Yᵀ) * U ≠ 1 := by
  have h := (occupied_joint_range U J Y orth fresh 1).2
  rw [Matrix.mul_one, Matrix.mul_one] at h
  rwa [h]

/-- The rank argument for ONE line, without probabilities on any
occupied input. J contains both old letters of the other line. -/
theorem occupied_private_line (U Q : Matrix m m ℝ) (J : Matrix m r ℝ)
    (orth : Uᵀ * U = 1) (symm : Qᵀ = Q) (iso : Jᵀ * J = 1)
    (width : Q.rank ≤ Fintype.card r) (correct : Q * (U * J) = U * J) :
    Uᵀ * Q * U = J * Jᵀ := by
  let E := Uᵀ * Q * U
  have rankE : E.rank ≤ Fintype.card r :=
    (rank_mul_le_left _ _).trans ((rank_mul_le_right _ _).trans width)
  have onJ : E * J = J := by
    dsimp [E]
    rw [Matrix.mul_assoc, Matrix.mul_assoc, correct, ← Matrix.mul_assoc, orth, Matrix.one_mul]
  have right : Jᵀ * E = Jᵀ := by
    have symmE : Eᵀ = E := by
      simp only [E, Matrix.transpose_mul, Matrix.transpose_transpose, symm, Matrix.mul_assoc]
    simpa only [Matrix.transpose_mul, symmE] using congrArg transpose onJ
  have sample : (1 : Matrix r r ℝ) * (Jᵀ * (E * J)) = 1 := by
    rw [onJ, iso, Matrix.one_mul]
  have h := issued_rank_recovery E J Jᵀ 1 rankE sample
  rw [onJ, right, Matrix.one_mul] at h
  exact h.symm

def chooseSide {A : Type*} [One A] [Sub A] (b : Bool) (P : A) :=
  if b then 1-P else P

/-- All four effects on an arbitrary entangled input. -/
theorem occupied_two_errors (U Q S P R : Matrix m m ℝ)
    (l : Uᵀ * U = 1) (rgt : U * Uᵀ = 1)
    (one : Uᵀ * Q * U = P) (other : Uᵀ * S * U = R) (i k : Bool) :
    Uᵀ * (chooseSide i Q * chooseSide k S) * U =
          chooseSide i P * chooseSide k R := by
  have e (X Y : Matrix m m ℝ) (h : Uᵀ * X * U = Y) (j : Bool) :
      Uᵀ * chooseSide j X * U = chooseSide j Y := by
    cases j <;> simp [chooseSide, Matrix.mul_sub, Matrix.sub_mul, l, h]
  rw [← e Q P one i, ← e S R other k, ← Matrix.mul_assoc, ← Matrix.mul_assoc, ← Matrix.mul_assoc,
      Matrix.mul_assoc (Uᵀ * chooseSide i Q) U Uᵀ, rgt, Matrix.mul_one]

/-- Realizing the conjugated translation as a literal word removes
the putative negative sign of its one remaining column. -/
theorem occupied_column_sign (a : ℝ) (ha : a^2 = -ψ)
    {A : Set (m → Bool)} {odd : Bool} {f : m → GoldCell}
    (exec : GoldWord A odd f) (x : m)
    (signed : goldMass a ∘ f = (fun i => if i = x then (1:ℝ) else 0) ∨
      goldMass a ∘ f = -(fun i => if i = x then (1:ℝ) else 0)) :
    goldMass a ∘ f = (fun i => if i = x then (1:ℝ) else 0) := by
  let g : m → GoldCell := fun i => if i = x then (1,0,0,0) else 0
  have base : GoldWord A false g := GoldWord.start x
  have read : goldMass a ∘ g = (fun i => if i = x then (1:ℝ) else 0) := by
    funext i
    by_cases hx : i = x <;> simp [Function.comp, g, hx, goldMass]
  rw [← read] at signed ⊢
  exact golden_signed_row a ha exec base signed

/-- Exchange of two records is unobservable through any number of
commuting branch readings. This is an identity of operators. -/
theorem occupied_exchange_path {A : Type*} [Monoid A] (S : A)
    (X Y : ℕ → A) (init : X 0 = Y 0) (step : ℕ → A)
    (right : ∀ n, X (n+1) = step n * X n)
    (left : ∀ n, Y (n+1) = (S * step n) * Y n)
    (comm : ∀ n, Commute S (step n)) (n : ℕ) :
    Y n = S^n * X n := by
  induction n with
  | zero => simp [init]
  | succ n ih =>
    rw [left, right, ih, pow_succ', mul_assoc, ← mul_assoc (step n),
        ((comm n).pow_left n).eq.symm, mul_assoc, mul_assoc]

/-- A nontrivial rotation splits the two derivatives on the same clock. -/
theorem occupied_slope_gap (p b k d x y : ℝ) (pos : 0 < p)
    (rot : 0 < d) (diff : y < x) :
    16*k*b+2*p*d*y < 16*k*b+2*p*d*x := by
  exact add_lt_add_right (mul_lt_mul_of_pos_left diff (by positivity)) _

omit [Fintype m] [DecidableEq m] in
/-- A difference of rank one with a definite sign aligns both rows
with its range, even if only the sum of their output masses is tested. -/
theorem occupied_row_parallel (v x y : m → ℝ) (c : ℝ) (nonzero : c ≠ 0)
    (effect : ∀ i j, y i*y j = x i*x j+c*v i*v j) (i j : m) :
    x i*v j = x j*v i ∧ y i*v j = y j*v i := by
  have parallel (u t : m → ℝ) (k : ℝ) (nk : k ≠ 0)
      (h : ∀ i j, t i*t j = u i*u j+k*v i*v j) :
      u i*v j = u j*v i := by
    have e : k*(u i*v j-u j*v i)^2 = 0 := by
      calc
        _ = (u i*u i+k*v i*v i)*(u j*u j+k*v j*v j) -
               (u i*u j+k*v i*v j)^2 := by ring
        _ = 0 := by rw [← h i i, ← h j j, ← h i j]; ring
    exact sub_eq_zero.mp (sq_eq_zero_iff.mp ((mul_eq_zero.mp e).resolve_left nk))
  exact ⟨parallel x y c nonzero effect, parallel y x (-c) (neg_ne_zero.mpr nonzero)
    (by intro k l; rw [effect]; ring)⟩

def occupiedElimination (A B C D : ℝ) :=
  ((A+B-C-D)^2-4*(A*B+C*D))^2-64*A*B*C*D

theorem occupied_row_elimination (a b c d : ℝ) (orth : a+b+c+d=0) :
    occupiedElimination (a^2) (b^2) (c^2) (d^2) = 0 := by
  have e : a^2+b^2-c^2-d^2 = 2*(c*d-a*b) := by
    linear_combination (a+b-c-d)*orth
  unfold occupiedElimination
  rw [e]
  ring

theorem occupied_row_factor (p x : ℝ) (h : p^2+p-1=0) :
    occupiedElimination (p^2*(x-p^2)) (p^3*(x-p^3))
      (p^3*(1-x-p^3)) (p^4*(1-x-p^4)) = p^12*(x-p)^3*(17*x-8-p) := by
  have A : p^2*(x-p^2)=p*(3-x)+x-2 := by
    linear_combination (-p^2+p+x-2)*h
  have B : p^3*(x-p^3)=p*(2*x+8)-x-5 := by
    linear_combination (-p^4+p^3-2*p^2+p*(x+3)-x-5)*h
  have C : p^3*(1-x-p^3)=p*(10-2*x)+x-6 := by
    linear_combination (-p^4+p^3-2*p^2+p*(4-x)+x-6)*h
  have D : p^4*(1-x-p^4)=p*(3*x+18)-2*x-11 := by
    linear_combination (-p^6+p^5-2*p^4+3*p^3+p^2*(-x-4)+p*(x+7)-2*x-11)*h
  have E : p^12=89-144*p := by
    linear_combination (p^10-p^9+2*p^8-3*p^7+5*p^6-8*p^5+13*p^4-21*p^3+
      34*p^2-55*p+89)*h
  rw [A,B,C,D,E]
  unfold occupiedElimination
  linear_combination (144*p^3+p^2*(256*x^4+512*x^3-1216*x^2-4352*x+2168)
    +p*(-768*x^4-2688*x^3+6352*x^2+2224*x-2192)
    +1472*x^4-1120*x^3-1176*x^2-608*x+624)*h

/-- There are two algebraic roots. Only one is a golden integer.
The integrality comes from the total squared norm of an entire row block. -/
theorem occupied_rate (a p x : ℝ) (ha : a^2 = -ψ)
    (hp : a^2=p) (pos : 0<p) (unit : p^2+p-1=0)
    (addr : GoldCell) (literal : x = goldMass a addr)
    (i j k l : ℝ) (orth : i+j+k+l=0)
    (A : i^2=p^2*(x-p^2)) (B : j^2=p^3*(x-p^3))
    (C : k^2=p^3*(1-x-p^3)) (D : l^2=p^4*(1-x-p^4)) : x=p := by
  have eq := occupied_row_elimination i j k l orth
  rw [A,B,C,D,occupied_row_factor p x unit] at eq
  have bad : 17*x-8-p ≠ 0 := by
    intro h
    rcases addr with ⟨v,w,r,s⟩
    let t : GoldCell := (17*v-8,17*w,17*r-1,17*s)
    have hz : goldMass a t = 0 := by
      simp only [t,goldMass]
      push_cast
      simp only [goldMass] at literal
      rw [literal,← hp] at h
      linear_combination h
    have ht := cell_coordinates a ha t hz
    have impossible : 17*r-1=0 := congrArg (fun b : GoldCell => b.2.2.1) ht
    omega
  have yz := (mul_eq_zero.mp eq).resolve_right bad
  exact sub_eq_zero.mp (eq_zero_of_pow_eq_zero ((mul_eq_zero.mp yz).resolve_left (by positivity)))


/-- Repeated return on the same recorded input. The second tape
state before compression and its compression may be different. -/
theorem occupied_return_identity {E F : Type*}
    [NormedAddCommGroup E] [InnerProductSpace ℝ E]
    [NormedAddCommGroup F] [InnerProductSpace ℝ F]
    (A B : ℝ) (v y : E) (u w : F)
    (hv : ‖v‖=1) (hu : ‖u‖=1) (hw : ‖w‖=1)
    (coh : inner ℝ v y = inner ℝ u w) :
    ‖A • v - B • y‖^2 - (A-B)^2 =
      (A-B)*B*‖u-w‖^2 + B^2*‖v-y‖^2 := by
  rw [norm_sub_sq_real, norm_sub_sq_real, norm_sub_sq_real,
      real_inner_smul_left, real_inner_smul_right, norm_smul, norm_smul,
      Real.norm_eq_abs, Real.norm_eq_abs, mul_pow, mul_pow, sq_abs, sq_abs,
      hv, hu, hw, coh]
  ring

theorem occupied_return_zero {E F : Type*}
    [NormedAddCommGroup E] [InnerProductSpace ℝ E]
    [NormedAddCommGroup F] [InnerProductSpace ℝ F]
    (A B : ℝ) (v y : E) (u w : F)
    (hv : ‖v‖=1) (hu : ‖u‖=1) (hw : ‖w‖=1)
    (coh : inner ℝ v y = inner ℝ u w)
    (hb : 0 < B) (h : B < A)
    (test : ‖A • v - B • y‖^2 = (A-B)^2) :
    u=w ∧ v=y := by
  have l := occupied_return_identity A B v y u w hv hu hw coh
  rw [test, sub_self] at l
  have h' := sub_pos.mpr h
  have first := mul_pos h' hb
  have other := pow_pos hb 2
  constructor
  · by_contra contra
    have e := mul_pos first (pow_pos (norm_pos_iff.mpr (sub_ne_zero.mpr contra)) 2)
    linarith [mul_nonneg other.le (sq_nonneg ‖v-y‖)]
  · by_contra contra
    have e := mul_pos other (pow_pos (norm_pos_iff.mpr (sub_ne_zero.mpr contra)) 2)
    linarith [mul_nonneg first.le (sq_nonneg ‖u-w‖)]

/-- An individual ordinary probability suffices to recover the sign
inside one common residue class with a non-even element. -/
theorem occupied_even_sign (a : ℝ) (ha : a^2 = -ψ)
    (x y : GoldCell) (diff : ∃ r : GoldCell, x-y=r+r+r+r)
    (odd : ¬ ∃ k : GoldCell, x=k+k)
    (same : (evalCell a x)^2 = (evalCell a y)^2) : x=y := by
  have inj : Function.Injective (evalCell a) := by
    intro v w e
    apply sub_eq_zero.mp
    apply cell_coordinates a ha
    change evalCell a _ = 0
    rw [map_sub, e, sub_self]
  rcases sq_eq_sq_iff_eq_or_eq_neg.mp same with h|h
  · exact inj h
  · obtain ⟨r,hr⟩ := diff
    have l := congrArg (evalCell a) hr
    simp only [map_add,map_sub] at l
    apply False.elim
    apply odd
    refine ⟨r,inj ?_⟩
    simp only [map_add]
    rw [← neg_eq_iff_eq_neg.mpr h] at l
    linear_combination (1/2:ℝ)*l

/-- A difference of the two estimated frequencies at fixed total
mass is the complete defect of two binary outcomes. -/
theorem occupied_binary_defect (u p q : ℝ) :
    let r := u*p+(1-u)*q
    (u*p-u*r)^2+((1-u)*q-(1-u)*r)^2+
      (u*(1-p)-u*(1-r))^2+((1-u)*(1-q)-(1-u)*(1-r))^2 =
        4*(u*(1-u))^2*(p-q)^2 := by
  dsimp
  ring

/-- Only the interference of the forward and reversed work words
on the already occupied bit differentiates the two populations. -/
theorem occupied_tag_mass (p v : ℝ) (hp : p^2+p=1) :
    8*p^8*(1-v)+4*p^5*(p^4+p^2+2*p^3*v) = 4*p^5 := by
  linear_combination (4*p^7+4*p^6+4*p^5)*hp

theorem occupied_tag_source (p k l base : ℝ) (pos : 0 < p) (lt : p < 1) :
    base+8*p^5*(k-l)=base+8*p^6*(k-l) ↔ k=l := by
  constructor
  · intro h
    have e : 8*p^5*(1-p)*(k-l) = 0 := by linear_combination h
    have hp := sub_pos.mpr lt
    exact sub_eq_zero.mp ((mul_eq_zero.mp e).resolve_left (by positivity))
  · intro h
    rw [h,sub_self,mul_zero,mul_zero]

/-- At a stable optimum the sole exceptional old diagonal entry
contributes the same derivative for both field questions. -/
theorem occupied_stable_gain (p c x a s : ℝ) (hp : p^2+p=1) :
    -4*(x*a+2*s)*(1-c)-4*s*(1-2*p*(1-c)) =
      -4*(x*a+2*s*p^2)*(1-c)-4*s := by
  linear_combination (8*s*(1-c))*hp

/-- Three comparable paid continuations, with the balanced one
strictly interior. Multiplying by a negative common gain reverses both signs. -/
theorem occupied_middle_charge (d x y l r : ℝ)
    (hd : 16 ≤ d) (hx : d/4-0.45 ≤ x) (hy : d/4-0.45 ≤ y)
    (u : y ≤ d/4) (hl : l < -2.56)
    (hr : -0.726 < r) (hr' : r < -0.725) :
    l*x+d/10 < r*(x+y) ∧ r*(x+y)+d/10 < r*y := by
  have h : 0 < x := by linarith
  have t : 0 < x+y := by linarith
  constructor
  · linarith [mul_lt_mul_of_pos_right hl h,mul_lt_mul_of_pos_right hr t]
  · linarith [mul_lt_mul_of_pos_right hr' h]


/-- If agreement can pass a positive fraction of a deficit through
one call, equality on the last call excludes any earlier deficit. -/
theorem occupied_last_rate (gap : ℕ → ℝ) (c : ℝ) (pos : 0 < c)
    (positive : ∀ k, 0 ≤ gap k) (T : ℕ)
    (step : ∀ k, k < T → c*gap k ≤ gap (k+1)) (last : gap T = 0) :
    ∀ k, k ≤ T → gap k = 0 := by
  intro k hk
  induction T, hk using Nat.le_induction with
  | base => exact last
  | succ t _ ih =>
    have prev : gap t = 0 := by
      apply le_antisymm _ (positive t)
      have h := step t (Nat.lt_succ_self _)
      rw [last] at h
      exact nonpos_of_mul_nonpos_right h pos
    exact ih (fun i hi => step i (Nat.lt_succ_of_lt hi)) prev

omit [DecidableEq r] in
/-- F is the matrix of actual unnormalised incoming histories for
each archive name. A right factor Y certifies that the histories
span the active work plane. No basis preparations are used. -/
theorem occupied_rate_recovers_work {A : Type*} [Fintype A]
    (P : Matrix m m ℝ) (R : A → Matrix m m ℝ)
    (F : A → Matrix m r ℝ) (Y : A → Matrix r m ℝ)
    (active : ∀ i, P * F i = F i)
    (spans : ∀ i, F i * Y i = P)
    (p q : ℝ) (hp : 0 < p)
    (experiment : p - q = p * ∑ t : A × m × r,
      (((1-P)*R t.1*F t.1 : Matrix m r ℝ) t.2.1 t.2.2)^2) :
    q = p ↔ ∀ i, (1-P)*R i*P=0 := by
  let z (t : A × m × r) := ((1-P)*R t.1*F t.1 : Matrix m r ℝ) t.2.1 t.2.2
  change p - q = p * ∑ t, (z t)^2 at experiment
  constructor
  · intro he
    rw [he, sub_self] at experiment
    have h := (mul_eq_zero.mp experiment.symm).resolve_left hp.ne'
    have all := (Finset.sum_eq_zero_iff_of_nonneg (fun t _ => sq_nonneg (z t))).mp h
    intro i
    have v : (1-P)*R i*F i=0 := by
      ext j k
      exact sq_eq_zero_iff.mp (all (i,j,k) (Finset.mem_univ _))
    calc
      _ = (1-P)*R i*(F i*Y i) := by rw [spans]
      _ = 0 := by rw [← Matrix.mul_assoc, v, Matrix.zero_mul]
  · intro onPlane
    have h (i : A) : (1-P)*R i*F i=0 := by
      calc
        _ = (1-P)*R i*(P*F i) := by rw [active]
        _ = 0 := by rw [← Matrix.mul_assoc, onPlane, Matrix.zero_mul]
    have hz (t : A × m × r) : z t = 0 := by simp [z,h]
    simp [hz] at experiment
    exact (sub_eq_zero.mp experiment).symm

omit [DecidableEq m] in
/-- In the absolute experiment the whole first-trace derivative
from mismatches pairs with a difference of the two status actions.
The work on a mismatch is allowed to be nonidentity. -/
theorem occupied_absolute_mismatch (p : ℝ) (A B V : Matrix m m ℝ) :
    p*trace (A*(p^2 • V))-p^2*trace (B*(p • V)) =
    p^3 * trace ((A-B)*V) := by
  rw [Matrix.mul_smul, Matrix.mul_smul, Matrix.sub_mul,
      trace_sub, trace_smul, trace_smul, smul_eq_mul, smul_eq_mul]
  ring

/-- Cancellation at the first harmonic does not omit the other
harmonics. The coefficient below is for the normalized first trace. -/
theorem occupied_fixed_scale (p g : ℝ) (hp : p^2+p=1) :
    -32*g*(p^2+p^4) = -32*g*(1-p)*(2-p) := by
  linear_combination (-32*g*(p^2-p+2))*hp

/-- Uniform bound for every orthogonal extension in the relative
experiment when the status can be moved within a mismatch. -/
theorem occupied_relative_gap (p r s : ℝ) (h : 0 < p) (hr : 0 < r)
    (small : 8*p^3 < 3*r) (bound : -8 ≤ s) :
    1 < 4+p^3*s/r := by
  have e := mul_le_mul_of_nonneg_left bound (pow_pos h 3).le
  have low : -3 < p^3*s/r := (lt_div_iff₀ hr).mpr (by linarith)
  linarith

/-- A lower bound on the unnormalised mass of a history before
a later test. The observer can miss earlier losses only at the
cost of the positive mass of a sequence of agreements. -/
theorem occupied_gap_propagation (D : ℕ → ℝ) (r : ℝ) (pos : 0 < r)
    (step : ∀ k, (2*r)*D k ≤ D (k+1)) (k n : ℕ) (m u : ℝ)
    (initial : m*u ≤ D k) : 2^n*r^n*m*u ≤ D (k+n) := by
  induction n with
  | zero => simpa using initial
  | succ n ih =>
    rw [pow_succ, pow_succ, ← Nat.add_assoc]
    exact le_trans (le_of_eq (show 2^n*2*(r^n*r)*m*u=2*r*(2^n*r^n*m*u) by ring))
        ((mul_le_mul_of_nonneg_left ih (by positivity : 0 ≤ 2*r)).trans (step (k+n)))

/-- The discrepancy has to be compared with the mass of the
two constant split histories. The coefficient three has no
dependence on tape length or work dimension. -/
theorem occupied_block_bound (L M u v d : ℝ) (hu : u^2 ≤ d)
    (hv : v^2 ≤ d/2) (transfer : M*L^2 ≤ (u+v)^2) :
    M*L^2 ≤ 3*d := by
  nlinarith [sq_nonneg (u-2*v)]

/-- Both signs of the kinetic form from the same phase interval.
The raw scale 16 p^6 is removed from each direction. -/
theorem occupied_tower_signature (p b : ℝ) (gold : p^2+p=1)
    (pos : 0 < p) (separate : 2*(p+p^3)<b) (upper : b ≤ 2) :
    let v := 2*(p^2+p^4)
    (v-p*b < 0 ∧ 0 < v-p^2*b ∧ 0 < (v-p*b)+(v-p^2*b)) ∧
    (0 < v+p*b ∧ 0 < v+p^2*b) := by
  dsimp
  have bpos : 0 < b := lt_trans (by positivity) separate
  have gap : p^2+p^4-2*p^3=p^6 := by
    linear_combination (-p^4+p^3-p^2)*gold
  have bound : 2*(p^2+p^4)-1=p^6 := by
    linear_combination (-p^4+p^3+p+1)*gold
  exact ⟨⟨by linarith [mul_lt_mul_of_pos_left separate pos],
    by linarith [mul_le_mul_of_nonneg_left upper (sq_nonneg p), pow_pos pos 4],
    by linarith [congrArg (· * b) gold, pow_pos pos 6]⟩,by positivity,by positivity⟩

/-- Factorization through any one finite retention depth is impossible
for a binary verdict separating a pair at arbitrarily large depths.
The data may include the entire distribution at that depth. -/
theorem occupied_no_finite_test {Data : ℕ → Type*}
    (read : ∀ k, ℕ → Bool → Data k) (D : ℕ → Bool → Prop)
    (past : ∀ k n, k ≤ n → read k n false = read k n true)
    (changes : ∀ k, ∃ n, k ≤ n ∧ D n false ≠ D n true) :
    ¬ ∃ k, ∃ f : ℕ → Data k → Prop, ∀ n i, D n i = f n (read k n i) := by
  rintro ⟨k,f,h⟩
  obtain ⟨n,hkn,ne⟩ := changes k
  exact ne ((h n false).trans ((congrArg (f n) (past k n hkn)).trans (h n true).symm))

/-- A scalar action on a retained sector has only one active axis
there. Every compression of a power has the form below. Its trace
derivative vanishes for all internal rotations, at any harmonic. -/
theorem occupied_sector_harmonic (K T P : Matrix m m ℝ) (x y : ℝ)
    (skew : Kᵀ = -K) (axis : Pᵀ=P)
    (compression : T=x • (1 : Matrix m m ℝ)+y • P) :
    trace (K*T)=0 := by
  have sym : Tᵀ=T := by
    rw [compression, Matrix.transpose_add, Matrix.transpose_smul,
        Matrix.transpose_smul, Matrix.transpose_one, axis]
  have a := Matrix.trace_transpose (K*T)
  rw [Matrix.transpose_mul, skew, sym, Matrix.mul_neg, trace_neg, trace_mul_comm] at a
  linarith

/-- Flipping a sector individually is enough to test the necessity
of equal derivatives. Conversely equal derivatives suffice against
arbitrary weighted mixtures, not just the sign choices. -/
theorem occupied_sector_iff {A : Type*} [Fintype A] [DecidableEq A]
    (d e : A → ℝ) (p b : ℝ) (pos : 0 < p) :
    (∀ a, b+8*p^3*d a = b+8*p^3*e a) ↔
      (∀ w : A → ℝ, ∑ a, w a * d a = ∑ a, w a * e a) := by
  constructor
  · intro h w
    have eq : d = e := by
      funext i
      exact mul_left_cancel₀ (by positivity : 8*p^3≠0) (add_left_cancel (h i))
    rw [eq]
  · intro h a
    have ha := h fun i => if i = a then 1 else 0
    have eq : d a = e a := by simpa using ha
    rw [eq]

/-- In a sector orthogonal to the old name, I-2l[Qu] has one
exceptional eigenvalue t. The off-diagonal row and column of a
real orthogonal matrix have the same Euclidean norm. No inverse of
the compression is needed, even if t vanishes. -/
theorem occupied_sector_skew (t b e : ℝ) (lower : -(1:ℝ)/4 ≤ t)
    (nonneg : 0 ≤ b) (error : 0 ≤ e) (row : b ≤ |t| * b+e) :
    (1-t)*b ≤ 2*e := by
  by_cases h : 0 ≤ t
  · rw [abs_of_nonneg h] at row
    linarith
  · rw [abs_of_neg (lt_of_not_ge h)] at row
    nlinarith [mul_le_mul_of_nonneg_right lower nonneg]

/-- A symmetric orthogonal block congruent to I modulo 4 across a
literal word is exactly I. Reduction can use any nonzero residue
ring of characteristic two. No eigenvectors in that ring are needed. -/
theorem occupied_literal_involution {O F : Type*} [CommRing O] [IsDomain O]
    [CharZero O] [CommRing F] [Nontrivial F] [CharP F 2] (red : O →+* F)
    (U A : Matrix m m O) (ortho : Uᵀ*U=1) (sym : Uᵀ=U)
    (cong : U=1+(4:O) • A) : U=1 := by
  let D : Matrix m m O := 1+(2:O) • A
  have r : red.mapMatrix D=1 := by
    have h : red.mapMatrix ((2:O) • A)=0 := by
      ext i j
      simp only [RingHom.mapMatrix_apply, Matrix.map_apply, Matrix.smul_apply,
                 smul_eq_mul, map_mul, map_ofNat, CharTwo.two_eq_zero,
                 zero_mul, Matrix.zero_apply]
    rw [show D = 1+(2:O) • A from rfl, map_add, h, map_one, add_zero]
  have nd : D.det ≠ 0 := by
    intro h
    have z := red.map_det D
    rw [h, map_zero, r, Matrix.det_one] at z
    exact zero_ne_one z
  have factor : (2:O) • D=U+1 := by
    ext i j
    rw [cong]
    simp only [D, Matrix.smul_apply, smul_eq_mul, Matrix.add_apply]
    ring
  rw [sym] at ortho
  have z : ((2:O) • D) * (U-1) = 0 := by
    rw [factor, Matrix.add_mul, Matrix.mul_sub, ortho, Matrix.mul_one, Matrix.one_mul]
    abel
  rw [Matrix.smul_mul] at z
  have v : D * (U-1) = 0 := by
    ext i j
    have a := congrArg (fun M : Matrix m m O => M i j) z
    simp only [Matrix.smul_apply, smul_eq_mul, Matrix.zero_apply] at a
    exact (mul_eq_zero.mp a).resolve_left (by norm_num)
  have w : D.adjugate * (D * (U-1)) = 0 := by rw [v, Matrix.mul_zero]
  rw [← Matrix.mul_assoc, Matrix.adjugate_mul, Matrix.smul_mul, Matrix.one_mul] at w
  apply sub_eq_zero.mp
  ext i j
  have a := congrArg (fun M : Matrix m m O => M i j) w
  simp only [Matrix.smul_apply, smul_eq_mul, Matrix.zero_apply] at a
  exact (mul_eq_zero.mp a).resolve_left nd

/-- The noncommuting seven letters read two existing wires differing
by the discrepancy. A quarter-turn between them negates only the
second exponent. Four common turns give no final offset. -/
theorem occupied_order_exponent (a d b : Bool) :
    let x := if b then a ^^ d else a
    let y := if b then a else a ^^ d
    (x.toNat+3*y.toNat+d.toNat)%4 = 2*(d && (a ^^ b)).toNat := by
  cases a <;> cases d <;> cases b <;> rfl

/-- On the observed split the correction to the first trace is the
sum of two compressions determined by a one-name return test. -/
theorem occupied_return_inverts (c e v y : ℝ) (small : c < 1/2)
    (pos : 0 < c) (cases : e = 0 ∨ e = 1) (lo : 0 ≤ v) (hi : v ≤ 1)
    (observed : y = (1-c)*e + c*v) :
    (1/2 < y ↔ e = 1) ∧ v = (y-(1-c)*e)/c := by
  constructor
  · rcases cases with h|h
    · have hy : y < 1/2 := by
        rw [observed,h,mul_zero,zero_add]
        nlinarith [mul_le_mul_of_nonneg_left hi pos.le]
      exact iff_of_false (not_lt.mpr hy.le) (by linarith)
    · exact iff_of_true (by nlinarith [mul_nonneg pos.le lo]) h
  · apply (eq_div_iff pos.ne').mpr
    rw [observed]
    ring

/-- A bare orientation is a perfect verifier exactly when the active
work does not reach the second parity. This is the conditional
error in the calibrated two-label case. -/
theorem occupied_order_error (p l c r : ℝ) (hl : 0 < l)
    (gold : p^3 + l^2 = l) (live : 0 < c) (small : c < 1) :
    let e := 4*p^3*(1-c)*c*r + 4*l^2*c*(1-c)*r
    e = 4*l*c*(1-c)*r ∧ (e = 0 ↔ r = 0) := by
  dsimp
  have ar : 4*p^3*(1-c)*c*r + 4*l^2*c*(1-c)*r = 4*l*c*(1-c)*r := by
    linear_combination 4*(1-c)*c*r*gold
  rw [ar]
  have ne : 4*l*c*(1-c) ≠ 0 := by
    exact (mul_pos (mul_pos (by positivity) live) (sub_pos.mpr small)).ne'
  simp only [mul_eq_zero,ne,false_or,and_self]

/-- A sharp old bit that is used in the order comparison can also
predict a later result. It need not be a redundant inscription. -/
theorem occupied_predictive_gap (η c r : ℝ) (pos : 0 < η) (small : 2*c*r<1)
    (split : r<1) :
    let x := η*((1-c)+c*(1-r)^2)/(1-c*r)
    let y := η*r
    (1-c*r)*(x-y) = η*(1-r)*(1-2*c*r) ∧ y < x := by
  dsimp
  have lt : 0 < 1-c*r := by linarith
  have h : (1-c*r)*(η*((1-c)+c*(1-r)^2)/(1-c*r)-η*r) =
      η*(1-r)*(1-2*c*r) := by
    rw [mul_sub,mul_div_cancel₀ _ lt.ne']
    ring
  have hp : 0 < η*(1-r)*(1-2*c*r) :=
    mul_pos (mul_pos pos (sub_pos.mpr split)) (sub_pos.mpr small)
  rw [← h] at hp
  exact ⟨h,sub_pos.mp (pos_of_mul_pos_right hp lt.le)⟩

/-- No lower bound on the frequencies of long constant archives is
required for the common-parity control. -/
theorem occupied_single_parity (D p η M r : ℝ)
    (p0 : 0 < p) (signal : 0 < η) (incoming : 0 < M)
    (rates : D = 4*p^3*η*M*r*(1-r)) :
    D = 0 ↔ r = 0 ∨ r = 1 := by
  rw [rates]
  simp only [mul_eq_zero, pow_eq_zero_iff (by decide : 3 ≠ 0),
    p0.ne', signal.ne',incoming.ne', show (4:ℝ) ≠ 0 by norm_num,
    false_or,sub_eq_zero,eq_comm (a:=(1:ℝ))]

/-- A response direction independent of the central relabelling
is necessarily diagonal, even allowing two different nonzero
physical gains. This proves necessity of balance for descent. -/
theorem occupied_order_descent (A x y s t : ℝ)
    (base : A ≠ 0) (a : s ≠ 0) (b : t ≠ 0) :
    (s*(A+x)*(t*(A-y)) = s*(A+y)*(t*(A-x))) ↔ x = y := by
  constructor
  · intro h
    have hx : 2*s*t*A*(x-y)=0 := by
      linear_combination h
    have ne : 2*s*t*A ≠ 0 := mul_ne_zero (mul_ne_zero
      (mul_ne_zero (by norm_num) a) b) base
    exact sub_eq_zero.mp ((mul_eq_zero.mp hx).resolve_left ne)
  · intro h
    rw [h]

/-- The negative component cannot be removed by the common price
scale. The mean here is divided by 32 p^6 in both entries. -/
theorem occupied_order_weights (p : ℝ) (pos : 0 < p) (gold : p^2+p=1) :
    let x := p^2+p^4-p
    let y := p^2+p^4-p^2
    x = -(p^5) ∧ x+y=p^6 ∧
    2*x/(x+y) = -2/p ∧ 2*y/(x+y) = 2/p^2 := by
  dsimp
  have ex : p^2+p^4-p = -(p^5) := by
    linear_combination (p^3+p)*gold
  have es : p^2+p^4-p+(p^2+p^4-p^2) = p^6 := by
    rw [ex]
    linear_combination -p^4*gold
  refine ⟨ex,es,?_,?_⟩
  · rw [es,ex,div_eq_div_iff (by positivity : p^6≠0) pos.ne']
    ring
  · rw [es,div_eq_div_iff (by positivity : p^6≠0) (by positivity : p^2≠0)]
    ring

omit [DecidableEq m] in
/-- Between two consecutive issues let A be the span of the retained
P histories and B the span of their Q siblings.  J,K are the next
and previous off-diagonal isometries (rescaled).  The hidden equation
is tested only on rotations annihilating every actually issued name.
It rules out *any* return of B. No equality of port ranks is used. -/
theorem occupied_hidden_return_blocked
    (J K : Matrix m r ℝ) (A : Matrix r r ℝ) (B : Matrix m m ℝ)
    (bj : Bᵀ = B) (next : Jᵀ * J = 1) (prev : Kᵀ * K = 1)
    (siblings : B * K * (1-A) = 0) (record : B * J * A = 0)
    (hidden : (J-K) * (1-A) = B * ((J-K) * (1-A))) :
    B * J = 0 := by
  have eqn : J * (1-A) = K * (1-A) + B * J := by
    rw [Matrix.sub_mul, Matrix.mul_sub B, ← Matrix.mul_assoc B K, siblings,
        sub_zero, ← Matrix.mul_assoc B J, Matrix.mul_sub (B*J), Matrix.mul_one,
        record, sub_zero] at hidden
    exact sub_eq_iff_eq_add'.mp hidden
  have cross : (B * J)ᵀ * (K * (1-A)) = 0 := by
    rw [Matrix.transpose_mul, bj, Matrix.mul_assoc, ← Matrix.mul_assoc B,
        siblings, Matrix.mul_zero]
  have flip : (K * (1-A))ᵀ * (B * J) = 0 := by
    simpa only [Matrix.transpose_mul, Matrix.transpose_transpose, Matrix.transpose_zero]
      using congrArg transpose cross
  have norm : (J * (1-A))ᵀ * (J * (1-A)) = (K * (1-A))ᵀ * (K * (1-A)) := by
    rw [Matrix.transpose_mul, Matrix.transpose_mul K, Matrix.mul_assoc,
        Matrix.mul_assoc (1-A)ᵀ Kᵀ, ← Matrix.mul_assoc Jᵀ J,
        ← Matrix.mul_assoc Kᵀ K, next, prev]
  rw [eqn, Matrix.transpose_add, Matrix.add_mul, Matrix.mul_add, Matrix.mul_add,
      cross, flip, add_zero, zero_add] at norm
  have h : (B * J)ᴴ * (B * J) = 0 := by
    rw [Matrix.conjTranspose_eq_transpose_of_trivial]
    exact (add_eq_left.mp norm)
  exact Matrix.conjTranspose_mul_self_eq_zero.mp h


omit [DecidableEq m] in
/-- Two adjacent stages of the calibrated splitter, with full
prefix spans but possibly different sizes of the P and Q ports.
The old Q histories have the form Y L + Z T. Their P siblings
have the forms V L and X T (rescaled). The next P outputs of
A and B distinguish the old record. Only the unissued subspaces
are tested for stationarity. -/
theorem occupied_calibrated_no_return
    (V X Y Z W R A B L T)
    (vp : (V : Matrix r r ℝ) * Vᵀ = 1)
    (wp : (W : Matrix r r ℝ) * Wᵀ = 1)
    (wp' : Wᵀ * W = 1)
    (y : (Y : Matrix m r ℝ)ᵀ * Y = 1)
    (rr : (R : Matrix r m ℝ) * Rᵀ = 1)
    (mixed : V * (Yᵀ * (Z : Matrix m m ℝ)) = (X : Matrix r m ℝ))
    (ah : (A : Matrix r r ℝ)ᵀ = A) (bh : (B : Matrix m m ℝ)ᵀ = B)
    (spanQ : B = Y * (L : Matrix r m ℝ) + Z * (T : Matrix m m ℝ))
    (spanP : (1-A) * (V * L) = 0)
    (spanX : (1-A) * (X * T) = 0)
    (retained : (W * A)ᵀ * (R * B) = 0)
    (vertical : (Rᵀ * W-Y * Vᵀ) * (1-A) =
      B * ((Rᵀ * W-Y * Vᵀ) * (1-A))) : R * B = 0 := by
  have jk : (Rᵀ * W)ᵀ * (Rᵀ * W) = 1 := by
    rw [Matrix.transpose_mul, Matrix.transpose_transpose, Matrix.mul_assoc,
        ← Matrix.mul_assoc R, rr, Matrix.one_mul, wp']
  have kk : (Y * Vᵀ)ᵀ * (Y * Vᵀ) = 1 := by
    rw [Matrix.transpose_mul, Matrix.transpose_transpose, Matrix.mul_assoc,
        ← Matrix.mul_assoc Yᵀ, y, Matrix.one_mul, vp]
  have span : (Y * Vᵀ)ᵀ * B = V * L + X * T := by
    rw [spanQ, Matrix.transpose_mul, Matrix.transpose_transpose, Matrix.mul_add,
        Matrix.mul_assoc V Yᵀ, ← Matrix.mul_assoc Yᵀ Y, y, Matrix.one_mul,
        ← Matrix.mul_assoc (V * Yᵀ), Matrix.mul_assoc V Yᵀ, mixed]
  have sib : B * (Y * Vᵀ) * (1-A) = 0 := by
    apply Matrix.transpose_injective
    rw [Matrix.transpose_mul, Matrix.transpose_sub, Matrix.transpose_one, ah,
        Matrix.transpose_mul B, bh, span, Matrix.mul_add, spanP, spanX,
        add_zero, Matrix.transpose_zero]
  have recd : B * (Rᵀ * W) * A = 0 := by
    have h := congrArg transpose retained
    simpa only [Matrix.transpose_mul, Matrix.transpose_transpose, bh,
      Matrix.transpose_zero, Matrix.mul_assoc] using h
  have done := occupied_hidden_return_blocked (Rᵀ * W) (Y * Vᵀ) A B bh jk kk sib recd vertical
  have b0 : B * Rᵀ = 0 := by
    simpa only [Matrix.mul_assoc, wp, Matrix.mul_one, Matrix.zero_mul]
      using congrArg (fun M => M * Wᵀ) done
  simpa only [Matrix.transpose_mul, Matrix.transpose_transpose, bh,
    Matrix.transpose_zero] using congrArg transpose b0


omit [Fintype m] [DecidableEq m] [Fintype r] [DecidableEq r] in
/-- A tested rank-one blank with no zero component and the four
sharp first names leave no off-diagonal ambiguity in the projection
onto histories. The other indices are arbitrary. -/
theorem occupied_full_head (f : r → ℝ) (live : ∀ h, f h ≠ 0)
    (P : r → Matrix m m ℝ)
    (matchRow : ∀ h k, (f h*f k) • P h = (f h*f k) • P k) :
    ∀ h k, P h = P k := by
  intro h k
  exact (smul_right_injective _ (mul_ne_zero (live h) (live k))) (matchRow h k)

omit [DecidableEq m] [DecidableEq r] in
/-- A fresh shift copies all previous tests on the next slot.
Compressed invariance propagates from the first pair to the next. -/
theorem occupied_next_slot (P U C : Matrix m m ℝ) (J : Matrix m r ℝ)
    (D : Matrix r r ℝ) (invariant : Uᵀ * P * U = P)
    (known : P * C = C * P)
    (fresh : C * (U * J) = U * J * D)
    (back : Cᵀ * (U * J) = U * J * Dᵀ) :
    (Jᵀ * P * J) * D = D * (Jᵀ * P * J) := by
  have left : (U*J)ᵀ * C = D * (U*J)ᵀ := by
    simpa only [Matrix.transpose_mul, Matrix.transpose_transpose] using congrArg transpose back
  have same : (U*J)ᵀ * P * (U*J) = Jᵀ * P * J := by
    rw [Matrix.transpose_mul, Matrix.mul_assoc Jᵀ Uᵀ,
      Matrix.mul_assoc Jᵀ, ← Matrix.mul_assoc (Uᵀ*P), invariant, Matrix.mul_assoc]
  rw [← same, Matrix.mul_assoc, ← fresh, ← Matrix.mul_assoc, Matrix.mul_assoc _ P C,
    known, ← Matrix.mul_assoc _ C P, left, Matrix.mul_assoc D, Matrix.mul_assoc D]

omit [DecidableEq m] [DecidableEq r] in
/-- Two normalized local decoders on an actually attained input.
Squaring the successful row and summing over the other line forces
the two individual probabilities. -/
theorem occupied_local_decoder (v l : m → ℝ) (w k : r → ℝ)
    (vl : ∑ i, v i ^ 2 = 1) (ll : ∑ i, l i ^ 2 = 1)
    (wl : ∑ i, w i ^ 2 = 1) (kl : ∑ i, k i ^ 2 = 1)
    (hit : ∀ i j, l i * k j = v i * w j) :
    (∀ i, l i ^ 2 = v i ^ 2) ∧ (∀ j, k j ^ 2 = w j ^ 2) := by
  constructor
  · intro i
    have h := Finset.sum_congr (rfl : (Finset.univ : Finset r) = Finset.univ)
      (fun j _ => congrArg (fun x : ℝ => x^2) (hit i j))
    simpa only [mul_pow, ← Finset.mul_sum, kl, wl, mul_one] using h
  · intro j
    have h := Finset.sum_congr (rfl : (Finset.univ : Finset m) = Finset.univ)
      (fun i _ => congrArg (fun x : ℝ => x^2) (hit i j))
    simpa only [mul_pow, ← Finset.sum_mul, ll, vl, one_mul] using h

/-- Finiteness of the matrices M_u in (Ох10). L carries each memory
matrix through the embedding, as for J_u t = e ⊗ u ⊗ t. -/
theorem occupied_finite_actions {α : Type*}
    (J : α → Matrix m r ℝ) (M : α → Matrix r r ℝ)
    (L : Matrix r r ℝ → Matrix m m ℝ) (S : Matrix m m ℝ)
    (iso : ∀ u, (J u)ᵀ * J u = 1)
    (tensor : ∀ u T, L T * J u = J u * T)
    (eigen : ∀ u, S * J u = J u * M u) :
    (Set.range M).Finite := by
  let A (i j : r) := L (Matrix.single j i 1) * S
  have spec (u : α) (i j : r) : M u i j ∈ spectrum ℝ (A i j) := by
    let w : r → ℝ := Pi.single j 1
    have nz : J u *ᵥ w ≠ 0 := by
      intro h
      have hh := congrArg (fun z => (J u)ᵀ *ᵥ z) h
      simp only [Matrix.mulVec_mulVec, iso, Matrix.one_mulVec, Matrix.mulVec_zero] at hh
      have hj := congrFun hh j
      simp [w] at hj
    have cell : Matrix.single j i (1 : ℝ) *ᵥ M u *ᵥ w = M u i j • w := by
      ext k
      by_cases t : k = j
      · subst k
        simp [w,Matrix.mulVec, dotProduct,Matrix.single_apply,Pi.single_apply]
      · simp [Matrix.single_mulVec,t,w]
    have av : A i j *ᵥ J u *ᵥ w = M u i j • J u *ᵥ w := by
      dsimp [A]
      rw [Matrix.mulVec_mulVec w, Matrix.mul_assoc, eigen,
        ← Matrix.mul_assoc, tensor, Matrix.mul_assoc, ← Matrix.mulVec_mulVec,
        ← Matrix.mulVec_mulVec, cell, Matrix.mulVec_smul]
    rw [spectrum.mem_iff]
    intro bad
    apply nz
    apply Matrix.mulVec_injective_of_isUnit bad
    rw [Matrix.sub_mulVec, Algebra.algebraMap_eq_smul_one, Matrix.smul_mulVec,
        Matrix.one_mulVec, av, sub_self, Matrix.mulVec_zero]
  let F := (i j : r) → ↥(spectrum ℝ (A i j))
  haveI (i j : r) : Finite ↥(spectrum ℝ (A i j)) :=
    Set.finite_coe_iff.mpr (Matrix.finite_spectrum _)
  apply (Set.finite_range (fun f : F => Matrix.of (fun i j => (f i j).val))).subset
  rintro _ ⟨u,rfl⟩
  exact ⟨fun i j => ⟨_,spec u i j⟩,rfl⟩


/-- Hilbert--Schmidt product in fixed physical coordinates. -/
def occupiedFrob {i k : Type*} [Fintype i] [Fintype k]
    (A B : Matrix i k ℝ) := trace (Aᵀ * B)

omit [DecidableEq m] [DecidableEq r] in
theorem occupied_frob_pos (A : Matrix m r ℝ) :
    0 ≤ occupiedFrob A A := by
  unfold occupiedFrob
  rw [← Matrix.conjTranspose_eq_transpose_of_trivial]
  exact (Matrix.posSemidef_conjTranspose_mul_self A).trace_nonneg

omit [DecidableEq m] [DecidableEq r] in
theorem occupied_frob_swap (A B : Matrix m r ℝ) :
    occupiedFrob B A = occupiedFrob A B := by
  unfold occupiedFrob
  rw [← Matrix.trace_transpose (Bᵀ*A), Matrix.transpose_mul, Matrix.transpose_transpose]

omit [DecidableEq m] [DecidableEq r] in
theorem occupied_frob_difference (A B : Matrix m r ℝ) :
    2 * occupiedFrob A B ≤ occupiedFrob A A + occupiedFrob B B := by
  have h := occupied_frob_pos (A-B)
  simp only [occupiedFrob, Matrix.transpose_sub, Matrix.sub_mul, Matrix.mul_sub,
    Matrix.trace_sub] at h
  have t := occupied_frob_swap A B
  unfold occupiedFrob at *
  linarith only [h,t]

omit [DecidableEq m] in
theorem occupied_frob_cross (J K : Matrix m r ℝ) (A B : Matrix r r ℝ) (t : ℝ)
    (sep : Jᵀ*K=t • (1 : Matrix r r ℝ)) :
    occupiedFrob (J*A) (K*B) = t*occupiedFrob A B := by
  unfold occupiedFrob
  rw [Matrix.transpose_mul,Matrix.mul_assoc,← Matrix.mul_assoc Jᵀ,sep,Matrix.smul_mul,
    Matrix.one_mul,Matrix.mul_smul,Matrix.trace_smul,smul_eq_mul]

/-- The three-pair inequality uses nonpositive overlaps. -/
theorem occupied_frob_split (S D : Matrix m m ℝ) (J K : Matrix m r ℝ)
    (T V : Matrix r r ℝ) (t : ℝ) (total : Sᵀ*S+Dᵀ*D=1)
    (ST : S*J=J*T) (SV : S*K=K*V)
    (sep : Jᵀ*K=t • (1 : Matrix r r ℝ)) :
    occupiedFrob (D*J) (D*K) = t * (trace (1 : Matrix r r ℝ) - occupiedFrob T V) := by
  have h : (S*J)ᵀ*(S*K)+(D*J)ᵀ*(D*K)=Jᵀ*K := by
    rw [Matrix.transpose_mul, Matrix.transpose_mul, Matrix.mul_assoc,
        Matrix.mul_assoc Jᵀ Dᵀ, ← Matrix.mul_assoc Sᵀ, ← Matrix.mul_assoc Dᵀ,
        ← Matrix.mul_add, ← Matrix.add_mul, total, Matrix.one_mul]
  have tr : occupiedFrob (S*J) (S*K)+occupiedFrob (D*J) (D*K)=trace (Jᵀ*K) := by
    simpa only [occupiedFrob,Matrix.trace_add] using congrArg trace h
  rw [ST,SV,occupied_frob_cross J K T V t sep,sep,Matrix.trace_smul,smul_eq_mul] at tr
  linarith


theorem occupied_frob_contract (S D : Matrix m m ℝ) (J : Matrix m r ℝ)
    (T : Matrix r r ℝ) (total : Sᵀ*S+Dᵀ*D=1)
    (ST : S*J=J*T) (iso : Jᵀ*J=1) :
    occupiedFrob T T ≤ trace (1 : Matrix r r ℝ) := by
  have h := occupied_frob_split S D J J T T 1 total ST ST (by rw [one_smul,iso])
  linarith only [h,occupied_frob_pos (D*J)]

omit [DecidableEq m] in
theorem occupied_frob_head (J C : Matrix m r ℝ)
    (iso : Jᵀ*J=1) :
    occupiedFrob C (J*(Jᵀ*C))=occupiedFrob (Jᵀ*C) (Jᵀ*C) ∧
    occupiedFrob (J*(Jᵀ*C)) (J*(Jᵀ*C))=occupiedFrob (Jᵀ*C) (Jᵀ*C) := by
  unfold occupiedFrob
  simp only [Matrix.transpose_mul, Matrix.transpose_transpose,
    Matrix.mul_assoc, ← Matrix.mul_assoc Jᵀ J, iso, Matrix.one_mul]
  constructor <;> first | rfl | trivial

set_option maxHeartbeats 1000000 in
/-- The same two probes give a bound on the projected cross term
and a sign test on the rejected cross term. -/
theorem occupied_pair_sign (S D : Matrix m m ℝ) (C J K : Matrix m r ℝ)
    (T V : Matrix r r ℝ) (t b c : ℝ) (total : Sᵀ*S+Dᵀ*D=1)
    (iso : Jᵀ*J=1) (iso' : Kᵀ*K=1) (ST : S*J=J*T) (SV : S*K=K*V)
    (one : b • (D*J) = C-J*(Jᵀ*C)) (two : c • (D*K) = C-K*(Kᵀ*C))
    (sep : Jᵀ*K=t • (1 : Matrix r r ℝ))
    (neg : -(1:ℝ)/8 ≤ t ∧ t ≤ 0) (sign : 0 ≤ b*c) :
    let X := J*(Jᵀ*C)
    let Y := K*(Kᵀ*C)
    2*occupiedFrob X Y ≤ (occupiedFrob X X + occupiedFrob Y Y)/8 ∧
    occupiedFrob C C ≤ (17/16)*(occupiedFrob X X + occupiedFrob Y Y) := by
  let X := J*(Jᵀ*C)
  let Y := K*(Kᵀ*C)
  have r1 := occupied_frob_head J C iso
  have r2 := occupied_frob_head K C iso'
  have x : occupiedFrob X X = occupiedFrob (Jᵀ*C) (Jᵀ*C) := r1.2
  have y : occupiedFrob Y Y = occupiedFrob (Kᵀ*C) (Kᵀ*C) := r2.2
  have xy : occupiedFrob X Y = t * occupiedFrob (Jᵀ*C) (Kᵀ*C) :=
    occupied_frob_cross _ _ _ _ _ sep
  have mid : 0 ≤ trace (1 : Matrix r r ℝ) - occupiedFrob T V := by
    linarith only [occupied_frob_difference T V, occupied_frob_contract S D J T total ST iso,
      occupied_frob_contract S D K V total SV iso']
  have z : occupiedFrob (C-X) (C-Y) ≤ 0 := by
    have q : occupiedFrob (b • (D*J)) (c • (D*K)) = (b*c)*occupiedFrob (D*J) (D*K) := by
      unfold occupiedFrob
      rw [Matrix.transpose_smul, Matrix.smul_mul, Matrix.mul_smul, Matrix.trace_smul,
         Matrix.trace_smul, smul_eq_mul, smul_eq_mul, mul_assoc]
    change occupiedFrob (C-J*(Jᵀ*C)) (C-K*(Kᵀ*C)) ≤ 0
    rw [← one,← two,q,occupied_frob_split S D J K T V t total ST SV sep]
    exact mul_nonpos_of_nonneg_of_nonpos sign (mul_nonpos_of_nonpos_of_nonneg neg.2 mid)
  have pos := add_nonneg (occupied_frob_pos X) (occupied_frob_pos Y)
  have h1 : 2*occupiedFrob X Y ≤ (occupiedFrob X X + occupiedFrob Y Y)/8 := by
    have k := occupied_frob_difference (Jᵀ*C) (-(Kᵀ*C))
    rw [← x] at k
    have w : -2*occupiedFrob (Jᵀ*C) (Kᵀ*C) ≤ occupiedFrob X X + occupiedFrob Y Y := by
      unfold occupiedFrob at k y ⊢
      simp only [Matrix.transpose_neg, Matrix.neg_mul, Matrix.mul_neg, neg_neg,
        Matrix.trace_neg] at k
      linarith only [k,y]
    linarith only [xy,mul_le_mul_of_nonpos_left w neg.2,
      mul_le_mul_of_nonneg_right neg.1 pos]
  have h2 : -2*occupiedFrob X Y ≤ (occupiedFrob X X + occupiedFrob Y Y)/8 := by
    have w := occupied_frob_difference (Jᵀ*C) (Kᵀ*C)
    rw [← x,← y] at w
    linarith only [xy,mul_le_mul_of_nonpos_left w neg.2,
      mul_le_mul_of_nonneg_right neg.1 pos]
  have cx : occupiedFrob X C = occupiedFrob X X := (occupied_frob_swap C X).trans (r1.1.trans x.symm)
  have cy : occupiedFrob C Y = occupiedFrob Y Y := r2.1.trans y.symm
  have bound : occupiedFrob C C ≤ (17/16)*(occupiedFrob X X + occupiedFrob Y Y) := by
    unfold occupiedFrob at z cx cy h2 ⊢
    simp only [Matrix.transpose_sub, Matrix.sub_mul, Matrix.mul_sub, Matrix.trace_sub] at z
    linarith only [z,cx,cy,h2]
  exact ⟨h1,bound⟩


omit [DecidableEq m] [DecidableEq r] in
theorem occupied_frob_three (C X Y Z : Matrix m r ℝ)
    (cx : occupiedFrob C X = occupiedFrob X X)
    (cy : occupiedFrob C Y = occupiedFrob Y Y)
    (cz : occupiedFrob C Z = occupiedFrob Z Z)
    (xy : 2*occupiedFrob X Y ≤ (occupiedFrob X X + occupiedFrob Y Y)/8 ∧
      occupiedFrob C C ≤ (17/16)*(occupiedFrob X X + occupiedFrob Y Y))
    (xz : 2*occupiedFrob X Z ≤ (occupiedFrob X X + occupiedFrob Z Z)/8 ∧
      occupiedFrob C C ≤ (17/16)*(occupiedFrob X X + occupiedFrob Z Z))
    (yz : 2*occupiedFrob Y Z ≤ (occupiedFrob Y Y + occupiedFrob Z Z)/8 ∧
      occupiedFrob C C ≤ (17/16)*(occupiedFrob Y Y + occupiedFrob Z Z)) :
    C = 0 := by
  have b := occupied_frob_pos ((5/4 : ℝ) • C - (X+Y+Z))
  have e1 := occupied_frob_swap C X
  have e2 := occupied_frob_swap C Y
  have e3 := occupied_frob_swap C Z
  have e4 := occupied_frob_swap X Y
  have e5 := occupied_frob_swap X Z
  have e6 := occupied_frob_swap Y Z
  have h : occupiedFrob C C=0 := by
    have c := occupied_frob_pos C
    unfold occupiedFrob at *
    simp only [Matrix.transpose_add, Matrix.transpose_sub, Matrix.transpose_smul,
      Matrix.sub_mul, Matrix.add_mul, Matrix.smul_mul, Matrix.mul_sub, Matrix.mul_add,
      Matrix.mul_smul, Matrix.trace_sub, Matrix.trace_add, Matrix.trace_smul, smul_eq_mul] at b
    linarith
  apply Matrix.trace_conjTranspose_mul_self_eq_zero_iff.mp
  rw [Matrix.conjTranspose_eq_transpose_of_trivial]
  exact h

set_option maxHeartbeats 1000000 in
/-- Three physical probes suffice. Use the actual overlap matrices,
without restricting the cardinality of the archive or of the work space. -/
theorem occupied_three_probes (S D : Matrix m m ℝ) (C : Matrix m r ℝ)
    (J : Fin 3 → Matrix m r ℝ) (T : Fin 3 → Matrix r r ℝ)
    (g : Fin 3 → ℝ) (t : Fin 3 → Fin 3 → ℝ)
    (total : Sᵀ*S+Dᵀ*D=1)
    (iso : ∀ i, (J i)ᵀ * J i=1)
    (act : ∀ i, S*J i=J i*T i)
    (diff : ∀ i, g i • (D*J i)=C-J i*((J i)ᵀ*C))
    (sep : ∀ i j, i<j → (J i)ᵀ*J j=t i j • (1 : Matrix r r ℝ))
    (neg : ∀ i j, i<j → -(1:ℝ)/8 ≤ t i j ∧ t i j ≤ 0)
    (sign : ∀ i, g i ≤ 0) : C=0 := by
  have h (i j : Fin 3) (ij : i < j) :=
    occupied_pair_sign S D C (J i) (J j) (T i) (T j) (t i j) (g i) (g j)
      total (iso i) (iso j) (act i) (act j) (diff i) (diff j)
      (sep i j ij) (neg i j ij) (mul_nonneg_of_nonpos_of_nonpos (sign i) (sign j))
  have spot (i : Fin 3) := occupied_frob_head (J i) C (iso i)
  exact occupied_frob_three C _ _ _ ((spot 0).1.trans (spot 0).2.symm)
      ((spot 1).1.trans (spot 1).2.symm) ((spot 2).1.trans (spot 2).2.symm)
      (h 0 1 (by decide)) (h 0 2 (by decide)) (h 1 2 (by decide))


noncomputable def occupiedMean {n : Type*} (A B : Matrix n n ℝ) := (1/2 : ℝ) • (A+B)
noncomputable def occupiedSkew {n : Type*} (A B : Matrix n n ℝ) := (1/2 : ℝ) • (B-A)

theorem occupied_balance (A B : Matrix m m ℝ) (h : Aᵀ*A=1) (k : Bᵀ*B=1) :
    (occupiedMean A B)ᵀ * occupiedMean A B +
      (occupiedSkew A B)ᵀ * occupiedSkew A B = 1 := by
  simp only [occupiedMean,occupiedSkew,Matrix.transpose_smul,Matrix.transpose_add,
    Matrix.transpose_sub, Matrix.smul_mul, Matrix.mul_smul, Matrix.add_mul,
    Matrix.sub_mul, Matrix.mul_add, Matrix.mul_sub,h,k]
  ext i j
  simp only [Matrix.add_apply, Matrix.smul_apply, Matrix.sub_apply, smul_eq_mul]
  ring

omit [DecidableEq r] in
/-- From one forward and one transpose column at the same comparison,
derive both split equations. A is the transpose of the left frame. -/
theorem occupied_column_split (A B : Matrix m m ℝ) (X J : Matrix m r ℝ) (g : ℝ)
    (aa : A*Aᵀ=1) (bb : B*Bᵀ=1) (nz : g ≠ 0)
    (forward : (Aᵀ * (1-(2:ℝ) • (J*Jᵀ)) * B) * X = X-(2*g) • J)
    (back : (Bᵀ * (1-(2:ℝ) • (J*Jᵀ)) * A) * X = X-(2*g) • J) :
    let S := occupiedMean A B
    let D := occupiedSkew A B
    S*J = J*(g⁻¹ • (Jᵀ*(S*X))) ∧
      g • (D*J) = D*X-J*(Jᵀ*(D*X)) := by
  have lift (A B : Matrix m m ℝ) (a : A*Aᵀ=1)
      (h : (Aᵀ * (1-(2:ℝ) • (J*Jᵀ)) * B) * X = X-(2*g) • J) :
      B*X-(2:ℝ) • (J*(Jᵀ*(B*X))) = A*X-(2*g) • (A*J) := by
    have w := congrArg (fun y => A*y) h
    simp only [← Matrix.mul_assoc, a, Matrix.one_mul, Matrix.sub_mul, Matrix.smul_mul,
      Matrix.mul_sub, Matrix.mul_smul] at w
    simpa only [Matrix.mul_assoc] using w
  have l := lift A B aa forward
  have k := lift B A bb back
  constructor
  · rw [Matrix.mul_smul]
    apply smul_right_injective _ nz
    dsimp only
    rw [smul_inv_smul₀ nz]
    ext i j
    have u := congrArg (fun P : Matrix m r ℝ => P i j) l
    have v := congrArg (fun P : Matrix m r ℝ => P i j) k
    simp only [occupiedMean, Matrix.smul_mul, Matrix.mul_smul, Matrix.add_mul, Matrix.mul_add,
      Matrix.add_apply, Matrix.sub_apply, Matrix.smul_apply, smul_eq_mul] at u v ⊢
    linarith
  · ext i j
    have u := congrArg (fun P : Matrix m r ℝ => P i j) l
    have v := congrArg (fun P : Matrix m r ℝ => P i j) k
    simp only [occupiedSkew, Matrix.smul_mul, Matrix.mul_smul, Matrix.sub_mul, Matrix.mul_sub,
      Matrix.sub_apply, Matrix.smul_apply, smul_eq_mul] at u v ⊢
    linarith


/-- A common correction, fully independent of the physical query.
This is the operator identity, before tracing any power. -/
theorem occupied_constant_difference (A B : Matrix m m ℝ) (J : Matrix m r ℝ)
    (g : ℝ) (nz : g ≠ 0)
    (aa : Aᵀ*A=1) (bb : Bᵀ*B=1) (iso : Jᵀ*J=1)
    (M : Matrix r r ℝ)
    (act : occupiedMean A B * J=J*M)
    (gone : g • (occupiedSkew A B * J)=0) :
    Aᵀ * (1-(2:ℝ) • (J*Jᵀ)) * B - (1-(2:ℝ) • (J*Jᵀ)) = Aᵀ*B-1 := by
  have z := (smul_eq_zero.mp gone).resolve_left nz
  rw [occupiedSkew, Matrix.smul_mul] at z
  have k := (smul_eq_zero.mp z).resolve_left (by norm_num)
  rw [Matrix.sub_mul,sub_eq_zero] at k
  have f : A*J=J*M := by
    rw [occupiedMean,Matrix.smul_mul,Matrix.add_mul,k,← two_smul ℝ,
      smul_smul] at act
    simpa using act
  have u : Mᵀ*M=1 := by
    have y : (A*J)ᵀ*(A*J)=1 := by
      rw [Matrix.transpose_mul, Matrix.mul_assoc,← Matrix.mul_assoc Aᵀ,aa,
        Matrix.one_mul,iso]
    rw [f,Matrix.transpose_mul,Matrix.mul_assoc,← Matrix.mul_assoc Jᵀ,
        iso,Matrix.one_mul] at y
    exact y
  have q : J*Mᵀ=Aᵀ*J := by
    have h := congrArg (fun N => Aᵀ*N*Mᵀ) f
    simpa only [← Matrix.mul_assoc,aa,Matrix.one_mul,Matrix.mul_assoc (Aᵀ*J),
      mul_eq_one_comm.mp u,Matrix.mul_one] using h
  have b : Jᵀ*B=M*Jᵀ := by
    have w : Bᵀ*J=J*Mᵀ := by
      have v : B*J=J*M := k.trans f
      have y := congrArg (fun N => N*Mᵀ) v
      dsimp only at y
      rw [Matrix.mul_assoc J,mul_eq_one_comm.mp u,Matrix.mul_one] at y
      nth_rw 1 [← y]
      rw [← Matrix.mul_assoc Bᵀ,← Matrix.mul_assoc Bᵀ,bb,Matrix.one_mul]
    simpa only [Matrix.transpose_mul,Matrix.transpose_transpose] using congrArg transpose w
  have erase : Aᵀ*(J*Jᵀ)*B=J*Jᵀ := by
    rw [← Matrix.mul_assoc,← q, Matrix.mul_assoc (J*Mᵀ),b,
      Matrix.mul_assoc J,← Matrix.mul_assoc Mᵀ,u,Matrix.one_mul]
  rw [Matrix.mul_sub,Matrix.mul_one,Matrix.mul_smul,Matrix.sub_mul,Matrix.smul_mul,
    erase]
  abel


set_option maxHeartbeats 1000000 in
/-- Two absolute actions on a single column (one of them the
transpose), three calibrations, and one occurrence of the variable
reflection. No global agreement on unprepared work is a premise. -/
theorem occupied_one_call (A B : Matrix m m ℝ) (X : Matrix m r ℝ)
    (J : Fin 3 → Matrix m r ℝ) (g : Fin 3 → ℝ) (t : Fin 3 → Fin 3 → ℝ)
    (aa : Aᵀ*A=1) (bb : Bᵀ*B=1)
    (iso : ∀ i, (J i)ᵀ * J i=1)
    (sep : ∀ i j, i<j → (J i)ᵀ*J j=t i j • (1 : Matrix r r ℝ))
    (neg : ∀ i j, i<j → -(1:ℝ)/8 ≤ t i j ∧ t i j ≤ 0)
    (sign : ∀ i, g i < 0)
    (sample : ∀ i, (Aᵀ * (1-(2:ℝ) • (J i*(J i)ᵀ)) * B) * X = X-(2*g i) • J i)
    (reverse : ∀ i, (Bᵀ * (1-(2:ℝ) • (J i*(J i)ᵀ)) * A) * X = X-(2*g i) • J i)
    (K : Matrix m r ℝ) (b : ℝ) (nz : b ≠ 0) (kk : Kᵀ*K=1)
    (forward : (Aᵀ * (1-(2:ℝ) • (K*Kᵀ)) * B) * X = X-(2*b) • K)
    (back : (Bᵀ * (1-(2:ℝ) • (K*Kᵀ)) * A) * X = X-(2*b) • K) :
    Aᵀ * (1-(2:ℝ) • (K*Kᵀ)) * B - (1-(2:ℝ) • (K*Kᵀ)) = Aᵀ*B-1 := by
  have r (i : Fin 3) := occupied_column_split A B X (J i) (g i)
      (mul_eq_one_comm.mp aa) (mul_eq_one_comm.mp bb) (sign i).ne (sample i) (reverse i)
  have c : occupiedSkew A B*X=0 :=
    occupied_three_probes _ _ _ J
      (fun i => (g i)⁻¹ • ((J i)ᵀ*(occupiedMean A B*X))) g t
      (occupied_balance A B aa bb) iso (fun i => (r i).1) (fun i => (r i).2)
      sep neg (fun i => (sign i).le)
  have q := occupied_column_split A B X K b
      (mul_eq_one_comm.mp aa) (mul_eq_one_comm.mp bb) nz forward back
  exact occupied_constant_difference A B K b nz aa bb kk _ q.1
    (by simpa only [c,Matrix.mul_zero,sub_zero] using q.2)

end OccupiedRecord

end D0GRExecution
