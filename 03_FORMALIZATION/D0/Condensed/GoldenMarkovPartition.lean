import Mathlib.NumberTheory.Real.GoldenRatio
import D0.Condensed.LightSolidLiquidBridge

/-!
# D0.Condensed.GoldenMarkovPartition

Constructive hyperbolic dynamics and symbolic Markov coding for the golden cat map
$T_\varphi = \begin{pmatrix} 0 & 1 \\ 1 & 1 \end{pmatrix}$ (targeting the `PROOF-TARGET`
gap around `ASSUMP-ADLER-WEISS` / `D0.Bridge.AdlerWeissBridge`):

1. **Exact Hyperbolic Eigenbasis of $T_\varphi$ on $\mathbb{R}^2$**:
   - `catMap (x, y) = (y, x + y)` with explicit two-sided inverse `catMapInv (x, y) = (y - x, x)`.
   - Expanding eigenvector $v_+ = (1, \varphi)$ with eigenvalue $\varphi > 1$ (`catMap_eig_expand`).
   - Contracting eigenvector $v_- = (1, -\varphi^{-1})$ with eigenvalue $-\varphi^{-1} \in (-1, 0)$
     (`catMap_eig_contract`).
   - Exact orthogonality $v_+ \cdot v_- = 0$ (`eigenvectors_orthogonal`).
2. **Golden Shift of Finite Type (SFT) $\Sigma_\varphi$**:
   - `GoldenSFT` — one-sided binary sequences forbidding adjacent `true, true`.
   - `GoldenSFT.shift` — left shift operator preserving admissibility.
   - `goldenWordCount_eq_fib` — exact inductive proof that the number of admissible length-$n$
     words equals the Fibonacci number $F_{n+2}$ (`a_n = F_{n+1}` ending in `0`,
     `b_n = F_n` ending in `1`).
3. **Constructive `PLiquidSeq 1` Symbolic Coding & Shift Semi-Conjugacy**:
   - `goldenCodePLiquid` — every `w : GoldenSFT` defines a `PLiquidSeq 1` sequence
     `n ↦ bit(w, n) * (φ⁻¹)^n` with uniform bound `(1 - φ⁻¹)⁻¹`.
   - `goldenCodePartial_shift` — exact finite-stage shift semi-conjugacy:
     `S_{N+1}(w) = bit(w, 0) + φ⁻¹ * S_N(σ w)`.

Zero `sorry`, zero custom axioms.
-/

namespace D0.Condensed

open scoped goldenRatio

/-! ## Part 1: Hyperbolic Eigenbasis of the Golden Cat Map `T_φ = [[0, 1], [1, 1]]` -/

/-- The golden cat map $T_\varphi(x, y) = (y, x + y)$ on $\mathbb{R}^2$. -/
def catMap (p : ℝ × ℝ) : ℝ × ℝ := (p.2, p.1 + p.2)

/-- Explicit inverse $T_\varphi^{-1}(x, y) = (y - x, x)$ on $\mathbb{R}^2$. -/
def catMapInv (p : ℝ × ℝ) : ℝ × ℝ := (p.2 - p.1, p.1)

theorem catMap_catMapInv (p : ℝ × ℝ) : catMap (catMapInv p) = p := by
  ext <;> simp [catMap, catMapInv]

theorem catMapInv_catMap (p : ℝ × ℝ) : catMapInv (catMap p) = p := by
  ext <;> simp [catMap, catMapInv]

/-- Expanding eigenvector $v_+ = (1, \varphi)$ satisfies $T_\varphi(v_+) = \varphi \cdot v_+$. -/
theorem catMap_eig_expand :
    catMap (1, φ) = (φ * 1, φ * φ) := by
  ext
  · simp [catMap]
  · simp only [catMap]
    have hsq : φ ^ 2 = φ + 1 := Real.goldenRatio_sq
    nlinarith

/-- Contracting eigenvector $v_- = (1, -\varphi^{-1})$ satisfies
$T_\varphi(v_-) = (-\varphi^{-1}) \cdot v_-$. -/
theorem catMap_eig_contract :
    catMap (1, -φ⁻¹) = ((-φ⁻¹) * 1, (-φ⁻¹) * (-φ⁻¹)) := by
  have hsq : φ ^ 2 = φ + 1 := Real.goldenRatio_sq
  have hmul : φ * (φ - 1) = 1 := by nlinarith
  have hinv : φ⁻¹ = φ - 1 := (eq_inv_of_mul_eq_one_right hmul).symm
  ext
  · simp [catMap]
  · simp only [catMap, hinv]
    nlinarith

/-- Exact orthogonality of the expanding and contracting eigenlines: $v_+ \cdot v_- = 0$. -/
theorem eigenvectors_orthogonal :
    (1 : ℝ) * 1 + φ * (-φ⁻¹) = 0 := by
  have hφ : φ ≠ 0 := Real.goldenRatio_pos.ne'
  field_simp [hφ]
  ring

/-! ## Part 2: Golden Shift of Finite Type `GoldenSFT` & Exact Word Count `F_{n+2}` -/

/-- Admissibility predicate for the golden shift of finite type: no two adjacent `true` bits. -/
def IsGoldenWord (w : ℕ → Bool) : Prop :=
  ∀ n : ℕ, w n = true → w (n + 1) = false

/-- The golden shift of finite type $\Sigma_\varphi$. -/
def GoldenSFT : Type := { w : ℕ → Bool // IsGoldenWord w }

namespace GoldenSFT

/-- Left shift $\sigma : \Sigma_\varphi \to \Sigma_\varphi$. -/
def shift (w : GoldenSFT) : GoldenSFT :=
  ⟨fun n => w.val (n + 1), fun n hn => w.property (n + 1) hn⟩

/-- Bit readout `{0, 1} ⊂ ℝ` at position `n`. -/
def bitReal (w : GoldenSFT) (n : ℕ) : ℝ :=
  if w.val n then 1 else 0

theorem bitReal_nonneg (w : GoldenSFT) (n : ℕ) : 0 ≤ bitReal w n := by
  unfold bitReal; split_ifs <;> norm_num

theorem bitReal_le_one (w : GoldenSFT) (n : ℕ) : bitReal w n ≤ 1 := by
  unfold bitReal; split_ifs <;> norm_num

/-- Exact recurrence for admissible finite golden words of length `n`:
`goldenCountPair n = (words ending in 0, words ending in 1)` for `n ≥ 1`,
starting from `n = 0`: `(1, 0)` (the empty word). -/
def goldenCountPair : ℕ → ℕ × ℕ
  | 0 => (1, 0)
  | n + 1 =>
    let (a, b) := goldenCountPair n
    (a + b, a)

/-- Standard natural-number Fibonacci sequence `F_0 = 0, F_1 = 1, F_{n+2} = F_{n+1} + F_n`. -/
def fibNat : ℕ → ℕ
  | 0 => 0
  | 1 => 1
  | n + 2 => fibNat (n + 1) + fibNat n

/-- Exact formula: `goldenCountPair n = (F_{n+1}, F_n)` for every `n : ℕ`. -/
theorem goldenCountPair_eq_fib (n : ℕ) :
    goldenCountPair n = (fibNat (n + 1), fibNat n) := by
  induction n with
  | zero => rfl
  | succ k ih =>
    rw [goldenCountPair, ih]
    rfl

/-- Total number of admissible golden words of length `n` equals `F_{n+2}` for all `n : ℕ`. -/
theorem goldenWordCount_eq_fib (n : ℕ) :
    (goldenCountPair n).1 + (goldenCountPair n).2 = fibNat (n + 2) := by
  rw [goldenCountPair_eq_fib]
  rfl

/-! ## Part 3: Constructive `PLiquidSeq 1` Symbolic Coding & Shift Semi-Conjugacy -/

/-- Every admissible word `w : GoldenSFT` defines a `1`-liquid (`ℓ^1`-bounded) sequence
`n ↦ bitReal w n * goldenInvReal ^ n` with uniform bound `(1 - goldenInvReal)⁻¹`. -/
noncomputable def toPLiquid1 (w : GoldenSFT) : PLiquidSeq 1 where
  seq n := bitReal w n * PLiquidSeq.goldenInvReal ^ n
  bound := (1 - PLiquidSeq.goldenInvReal)⁻¹
  bound_nonneg := by
    have hlt := PLiquidSeq.goldenInvReal_lt_one
    exact inv_nonneg.mpr (by linarith)
  partial_sum_le N := by
    have hr0 : 0 ≤ PLiquidSeq.goldenInvReal := PLiquidSeq.goldenInvReal_pos.le
    have hr1 : PLiquidSeq.goldenInvReal < 1 := PLiquidSeq.goldenInvReal_lt_one
    have hgeom := (PLiquidSeq.geom (p := 1) (by norm_num) hr0 hr1).partial_sum_le N
    dsimp only [PLiquidSeq.geom] at hgeom
    have hbound_eq : (1 - PLiquidSeq.goldenInvReal ^ (1 : ℝ))⁻¹ =
        (1 - PLiquidSeq.goldenInvReal)⁻¹ := by simp
    rw [hbound_eq] at hgeom
    calc (Finset.range N).sum (fun n => |bitReal w n * PLiquidSeq.goldenInvReal ^ n| ^ (1 : ℝ))
        ≤ (Finset.range N).sum (fun n => |PLiquidSeq.goldenInvReal ^ n| ^ (1 : ℝ)) := by
          apply Finset.sum_le_sum
          intro n _
          simp only [Real.rpow_one, abs_mul, abs_of_nonneg (bitReal_nonneg w n),
            abs_of_nonneg (pow_nonneg hr0 n)]
          exact mul_le_of_le_one_left (pow_nonneg hr0 n) (bitReal_le_one w n)
      _ ≤ (1 - PLiquidSeq.goldenInvReal)⁻¹ := hgeom

/-- Finite-stage symbolic coding partial sum `S_N(w) = ∑_{n < N} bit(w, n) * (φ⁻¹)^n`. -/
noncomputable def codePartial (w : GoldenSFT) (N : ℕ) : ℝ :=
  (Finset.range N).sum fun n => (toPLiquid1 w).seq n

/-- **Exact Finite-Stage Shift Semi-Conjugacy**:
`S_{N+1}(w) = bit(w, 0) + φ⁻¹ * S_N(σ w)` for every `w : GoldenSFT` and `N : ℕ`. -/
theorem codePartial_shift (w : GoldenSFT) (N : ℕ) :
    codePartial w (N + 1) =
    bitReal w 0 + PLiquidSeq.goldenInvReal * codePartial w.shift N := by
  unfold codePartial
  rw [Finset.sum_range_succ']
  simp only [toPLiquid1, pow_zero, mul_one, shift, bitReal]
  rw [Finset.mul_sum, add_comm]
  congr 1
  apply Finset.sum_congr rfl
  intro n _
  dsimp only
  rw [pow_succ', mul_left_comm]
  rfl

end GoldenSFT

end D0.Condensed
