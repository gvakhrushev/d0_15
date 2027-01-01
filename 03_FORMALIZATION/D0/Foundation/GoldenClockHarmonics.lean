import Mathlib.Analysis.Matrix.Order
import Mathlib.Analysis.Matrix.PosDef
import Mathlib.Analysis.SpecialFunctions.Trigonometric.Basic
import Mathlib.NumberTheory.Real.GoldenRatio
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.Positivity
import Mathlib.Tactic.Ring

/-!
# Golden-Clock Harmonics and Diophantine Non-Resonance (`D0.Foundation`)

Formalizes the algebraic and Diophantine non-resonance core of the D0 golden clock
over `ℚ(√5)` (promoted and cleaned from the standalone research proof `D0GRExecution.lean`).

## Main Proved Results (0 `sorry`, 0 custom `axiom`)
1. **Faithful Positive-Definite Matrix Detection (`no_loss`)**:
   - For `0 ≤ A` and positive-definite `B`, `trace (A * B) = 0 → A = 0`.
2. **Non-Freezing & Non-Terminating Golden Fork (`cannot_freeze`, `no_terminal_mass`)**:
   - Injective dynamics never freezes a moving state; a golden partition `p + p² = 1`
     leaves zero killing/stopping mass (`stop = 0`) on any live normalized branch.
3. **Galois Conjugation Pairing over `ℚ(√5)` (`paired`, `turns_paired`)**:
   - Pairs `x = a + b ψ` and `y = a + b φ` across the two embeddings of `ℚ(√5)` in `ℝ`
     and transports the pairing through the Chebyshev polynomial recursion `turns`.
4. **Universal Non-Vanishing of Golden-Clock Harmonics (`nonzero_clock_harmonic`)**:
   - Whenever `sin θ = φ⁻¹`, **no harmonic `cos (d · θ)` can vanish for any `d : ℕ`**,
     ruling out resonant zeros of the leading clock derivative at every refinement depth.
-/

namespace D0.Foundation.GoldenClockHarmonics

open Matrix
open scoped MatrixOrder goldenRatio

section MatrixSupport
variable {ι : Type*} [Fintype ι] [DecidableEq ι]

/-- Positive-semidefinite matrix pairing against a positive-definite observable has trivial kernel. -/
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

/-- Projector response identity on a retained subspace without commutativity assumptions. -/
theorem old_name (P E : Matrix ι ι ℝ) (c : ℝ)
    (pp : P * P = P) (ee : E * E = E) (hit : P * E * P = c • P) :
    (P + E - 1) * (P + E - 1) * P = c • P := by
  have a : (P + E - 1) * P = E * P := by
    rw [Matrix.sub_mul, Matrix.add_mul, Matrix.one_mul, pp, add_sub_cancel_left]
  rw [Matrix.mul_assoc, a, ← Matrix.mul_assoc, Matrix.sub_mul, Matrix.add_mul,
    Matrix.one_mul, ee, add_sub_cancel_right, hit]

end MatrixSupport

/-- An injective step that moves `x` moves every future iterate `T^[k] x`. -/
theorem cannot_freeze {X : Type*} (T : X → X) (inj : Function.Injective T)
    (x : X) (begun : T x ≠ x) (k : ℕ) : T^[k + 1] x ≠ T^[k] x := by
  rw [Function.iterate_succ_apply]
  exact (inj.iterate k).ne begun

/-- Counting lower bound for `m` normalized branch weights bounded individually by `b ^ n`. -/
theorem growth (b : ℝ) (n m : ℕ) (w : Fin m → ℝ)
    (mass : ∑ j, w j = 1) (bound : ∀ j, w j ≤ b ^ n) :
    1 ≤ (m : ℝ) * b ^ n := by
  have h := Finset.sum_le_sum (s := Finset.univ) (fun j _ => bound j)
  simpa [mass] using h

/-- Multiplicative trace weight along a single binary execution word without re-preparation. -/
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

/-- If a projection splits every fibre, no readout factoring through it separates all refined states. -/
theorem no_final_level {W V Y : Type*} (forget : V → W) (read : W → Y)
    (two : ∀ w, ∃ a b, forget a = w ∧ forget b = w ∧ a ≠ b) (w : W) :
    ∃ a b, forget a = w ∧ forget b = w ∧ a ≠ b ∧ (read ∘ forget) a = (read ∘ forget) b := by
  obtain ⟨a, b, ha, hb, hn⟩ := two w
  exact ⟨a, b, ha, hb, hn, by simp [ha, hb]⟩

/-- On a golden fork `p + p² = 1` (`p > 0`), any normalized split forces zero stopping mass. -/
theorem no_terminal_mass (p w stop : ℝ) (split : p + p ^ 2 = 1) (hp : 0 < p) (hw : 0 < w)
    (all : stop + w * p + w * p ^ 2 = w) : stop = 0 ∧ 0 < w * p ∧ 0 < w * p ^ 2 := by
  refine ⟨?_, by positivity, by positivity⟩
  rw [add_assoc, ← mul_add, split, mul_one] at all
  linarith

/-! ## Galois Conjugation over `ℚ(√5)` and Chebyshev Harmonic Recursion -/

/-- `paired x y` holds iff `x` and `y` represent the same element of `ℚ(√5)` under the
    conjugate embeddings `ψ = (1 - √5)/2` and `φ = (1 + √5)/2`. -/
def paired (x y : ℝ) : Prop :=
  ∃ a b : ℚ, x = a + (b : ℝ) * ψ ∧ y = a + (b : ℝ) * φ

theorem pair_rat (a : ℚ) : paired a a :=
  ⟨a, 0, by simp, by simp⟩

theorem pair_add {x y a b : ℝ} (p : paired x y) (q : paired a b) :
    paired (x + a) (y + b) := by
  obtain ⟨c, d, rfl, rfl⟩ := p
  obtain ⟨r, s, rfl, rfl⟩ := q
  refine ⟨c + r, d + s, ?_, ?_⟩ <;> push_cast <;> ring

theorem pair_mul {x y a b : ℝ} (p : paired x y) (q : paired a b) :
    paired (x * a) (y * b) := by
  obtain ⟨c, d, rfl, rfl⟩ := p
  obtain ⟨r, s, rfl, rfl⟩ := q
  have mul (u : ℝ) (hu : u ^ 2 = u + 1) :
      (c + (d : ℝ) * u) * (r + (s : ℝ) * u) =
      ((c * r + d * s : ℚ) : ℝ) + ((c * s + d * r + d * s : ℚ) : ℝ) * u := by
    push_cast
    calc
      _ = c * r + (c * (s : ℝ) + d * (r : ℝ)) * u + d * (s : ℝ) * u ^ 2 := by ring
      _ = _ := by rw [hu]; ring
  exact ⟨_, _, mul ψ Real.goldenConj_sq, mul φ Real.goldenRatio_sq⟩

/-- Irrationality of `ψ` forces any conjugate pair with `x = 1` to satisfy `y = 1`. -/
theorem pair_one {y : ℝ} (p : paired 1 y) : y = 1 := by
  obtain ⟨a, b, hx, rfl⟩ := p
  by_cases h : b = 0
  · simp [h] at hx ⊢
    exact hx.symm
  have b0 : (b : ℝ) ≠ 0 := by exact_mod_cast h
  exfalso
  apply Real.goldenConj_irrational
  refine ⟨(1 - a) / b, ?_⟩
  push_cast
  apply (div_eq_iff b0).mpr
  linarith

/-- Chebyshev polynomial of the first kind `T_n(x)` defined recursively. -/
noncomputable def turns (x : ℝ) : ℕ → ℝ
  | 0 => 1
  | 1 => x
  | n + 2 => 2 * turns x (n + 1) * x - turns x n

theorem turns_paired {x y : ℝ} (h : paired x y) (n : ℕ) :
    paired (turns x n) (turns y n) := by
  have aux (m : ℕ) : paired (turns x m) (turns y m) ∧
      paired (turns x (m + 1)) (turns y (m + 1)) := by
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

theorem turns_cos (x : ℝ) (n : ℕ) : turns (Real.cos x) n = Real.cos (n * x) := by
  have aux (m : ℕ) : turns (Real.cos x) m = Real.cos (m * x) ∧
      turns (Real.cos x) (m + 1) = Real.cos (((m : ℝ) + 1) * x) := by
    induction m with
    | zero => simp [turns]
    | succ m ih =>
      constructor
      · simpa using ih.2
      rw [turns, ih.2, ih.1]
      push_cast
      have e := Real.cos_add_cos (((m : ℝ) + 1 + 1) * x) (m * x)
      rw [show (((m : ℝ) + 1 + 1) * x + m * x) / 2 = (m + 1) * x by ring,
        show (((m : ℝ) + 1 + 1) * x - m * x) / 2 = x by ring] at e
      linarith
  exact (aux n).1

theorem turns_large (y : ℝ) (hy : 1 < y) (n : ℕ) : 1 < turns y (n + 1) := by
  have aux (m : ℕ) : 1 ≤ turns y m ∧ turns y m < turns y (m + 1) := by
    induction m with
    | zero => simp [turns, hy]
    | succ m ih =>
      refine ⟨ih.1.trans ih.2.le, ?_⟩
      rw [turns]
      nlinarith [ih.1, ih.2, mul_pos (show 0 < turns y (m + 1) by linarith [ih.1, ih.2])
        (sub_pos.mpr hy)]
  exact (aux n).1.trans_lt (aux n).2

/-- **Universal Non-Vanishing of Golden-Clock Harmonics**:
    Whenever `sin θ = φ⁻¹`, `cos (d * θ) ≠ 0` for every natural harmonic index `d : ℕ`.
    Proof by contradiction over `ℚ(√5)`: if `cos ((n + 1) θ) = 0`, then `cos (4 (n + 1) θ) = 1`,
    whose Galois conjugate `T_{n+1}(2 (1 - 2 φ²)² - 1)` is strictly greater than `1`,
    contradicting `pair_one`. -/
theorem nonzero_clock_harmonic (θ : ℝ)
    (clock : Real.sin θ = φ⁻¹) (d : ℕ) : Real.cos (d * θ) ≠ 0 := by
  cases d with
  | zero => simp
  | succ n =>
    have y : 1 < 2 * (1 - 2 * φ ^ 2) ^ 2 - 1 := by
      have g := Real.one_lt_goldenRatio
      nlinarith [sq_nonneg (φ ^ 2 - 1), Real.goldenRatio_sq]
    have sq : paired (ψ ^ 2) (φ ^ 2) := by
      have s : paired ψ φ := ⟨0, 1, by simp, by simp⟩
      simpa only [pow_two] using pair_mul s s
    have cos2 : paired (Real.cos (2 * θ)) (1 - 2 * φ ^ 2) := by
      rw [Real.cos_two_mul_eq_one_sub, clock, Real.inv_goldenRatio, neg_sq]
      simpa [sub_eq_add_neg] using pair_add (pair_rat 1) (pair_mul (pair_rat (-2)) sq)
    have cos4 : paired (Real.cos (2 * (2 * θ))) (2 * (1 - 2 * φ ^ 2) ^ 2 - 1) := by
      rw [Real.cos_two_mul]
      simpa [sub_eq_add_neg, pow_two] using
        pair_add (pair_mul (pair_rat 2) (pair_mul cos2 cos2)) (pair_rat (-1))
    intro bad
    have h := turns_paired cos4 (n + 1)
    rw [turns_cos, show ((↑(n + 1) : ℝ) * (2 * (2 * θ))) = 2 * (2 * ((↑(n + 1) : ℝ) * θ)) by ring,
        Real.cos_two_mul, Real.cos_two_mul, bad] at h
    rw [show 2 * (2 * (0 : ℝ) ^ 2 - 1) ^ 2 - 1 = 1 by norm_num] at h
    exact (turns_large _ y n).ne (pair_one h).symm

end D0.Foundation.GoldenClockHarmonics
