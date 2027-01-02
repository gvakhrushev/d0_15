import Mathlib.Data.Fintype.Basic
import Mathlib.Data.Fin.Basic
import Mathlib.Tactic
import D0.GRClosure.ProbeLawRoughStability

/-!
# Eliminating `h15a` and `h15b` from `probe_law` on the 4D Periodic Torus

Removes the two assumed lattice-norm bounds (`h15a`, `h15b`) from
`D0.GRClosure.ProbeLawRoughStability.probe_law_eq16_bound` by proving them
**directly from the combinatorics of the 4D periodic hypercubic torus** `(Fin L)⁴`:

1. **`torus4_plaquette_sum_eq_six_mul_links`**: exact incidence multiplicity `6`
   for every link `(x, μ)` in the set of all based plaquettes `(x, r, s)` (`r < s`).
2. **`plaquette_cubic_bound`**: for any 4-link plaquette variation `d : Fin 4 → ℝ`
   with `‖d‖_∞ ≤ δ`, the third variation is bounded by `16 * C_φ * δ² * ∑ a, |d a|`.
3. **`probe_law_eq15a_derived` & `probe_law_eq15b_derived`**: exact `h`-scaling
   first- and third-variation bounds derived with **zero derivative assumptions**
   on the rough fields `A`, `B`, `D`.
4. **`probe_law_eq16_no_h15`**: derives
   `|h² * (f 1 - f 0)| ≤ 4 * C₁ * R * ((eA + eB) / h) + 256 * C_φ * R³ * h`
   directly from `hermite_remainder_bound`, `probe_law_eq15a_derived`, and
   `probe_law_eq15b_derived`.

Status: Pending local `lake --dir=03_FORMALIZATION build D0.GRClosure.ProbeLawLatticeEq15`
verification (`GR_closed=false`, `0/16` external acceptances).
-/

namespace D0.GRClosure.ProbeLawLatticeEq15

open Finset
open D0.GRClosure.ProbeLawRoughStability

/-- Sites of the 4D periodic hypercubic torus `(ℤ / Lℤ)⁴`. -/
abbrev T4 (L : ℕ) := Fin 4 → Fin L

/-- Periodic unit shift `x ↦ x + e_μ` on `T4 L`. -/
def shiftPos (L : ℕ) [NeZero L] (μ : Fin 4) (x : T4 L) : T4 L :=
  fun ν => if ν = μ then x ν + 1 else x ν

/-- Inverse periodic shift `x ↦ x - e_μ` on `T4 L`. -/
def shiftNeg (L : ℕ) [NeZero L] (μ : Fin 4) (x : T4 L) : T4 L :=
  fun ν => if ν = μ then x ν - 1 else x ν

/-- `shiftPos L μ` is a bijection on `T4 L`. -/
def shiftPosEquiv (L : ℕ) [NeZero L] (μ : Fin 4) : T4 L ≃ T4 L where
  toFun := shiftPos L μ
  invFun := shiftNeg L μ
  left_inv x := by
    funext ν
    by_cases h : ν = μ <;> simp [shiftPos, shiftNeg, h]
  right_inv x := by
    funext ν
    by_cases h : ν = μ <;> simp [shiftPos, shiftNeg, h]

/-- Invariance of torus sums under periodic unit shifts. -/
theorem sum_shiftPos (L : ℕ) [NeZero L] (μ : Fin 4) (g : T4 L → ℝ) :
    ∑ x : T4 L, g (shiftPos L μ x) = ∑ x : T4 L, g x :=
  Equiv.sum_comp (shiftPosEquiv L μ) g

/-- The 6 ordered pairs `(r, s)` with `r < s ∈ Fin 4` indexing based 2-faces. -/
def pairs4 : Finset (Fin 4 × Fin 4) :=
  Finset.univ.filter fun p => p.1 < p.2

/-- **Exact 4D Periodic Torus Incidence Multiplicity = 6**:
    Every link `(x, μ)` appears in exactly 6 based plaquettes `(x, r, s)`. -/
theorem torus4_plaquette_sum_eq_six_mul_links (L : ℕ) [NeZero L]
    (w : T4 L → Fin 4 → ℝ) :
    ∑ x : T4 L, ∑ p ∈ pairs4,
      (w x p.1 + w (shiftPos L p.1 x) p.2 + w (shiftPos L p.2 x) p.1 + w x p.2) =
    6 * ∑ x : T4 L, ∑ μ : Fin 4, w x μ := by
  have hswap :
      ∑ x : T4 L, ∑ p ∈ pairs4,
        (w x p.1 + w (shiftPos L p.1 x) p.2 + w (shiftPos L p.2 x) p.1 + w x p.2) =
      ∑ p ∈ pairs4, ∑ x : T4 L,
        (w x p.1 + w (shiftPos L p.1 x) p.2 + w (shiftPos L p.2 x) p.1 + w x p.2) :=
    Finset.sum_comm
  rw [hswap]
  have hpair : ∀ p : Fin 4 × Fin 4,
      ∑ x : T4 L,
        (w x p.1 + w (shiftPos L p.1 x) p.2 + w (shiftPos L p.2 x) p.1 + w x p.2) =
      2 * (∑ x : T4 L, w x p.1) + 2 * (∑ x : T4 L, w x p.2) := by
    intro p
    simp_rw [Finset.sum_add_distrib]
    rw [sum_shiftPos L p.1 (fun y => w y p.2), sum_shiftPos L p.2 (fun y => w y p.1)]
    ring
  simp_rw [hpair]
  have hrhs : ∑ x : T4 L, ∑ μ : Fin 4, w x μ = ∑ μ : Fin 4, ∑ x : T4 L, w x μ :=
    Finset.sum_comm
  rw [hrhs]
  set S : Fin 4 → ℝ := fun μ => ∑ x : T4 L, w x μ
  have hp : pairs4 = {(0, 1), (0, 2), (0, 3), (1, 2), (1, 3), (2, 3)} := by decide
  rw [hp]
  simp [Fin.sum_univ_four]
  ring

/-- Total number of links on `T4 L` is `4 * L⁴`. -/
theorem card_torus4_links (L : ℕ) :
    (∑ _x : T4 L, ∑ _μ : Fin 4, (1 : ℝ)) = 4 * (L : ℝ) ^ 4 := by
  simp [T4, Fintype.card_fun, Fintype.card_fin]
  ring

/-- **Sharp 4-Link Plaquette Cubic Variation Bound**:
    If `|d a| ≤ δ` for all `a : Fin 4` and `|c a b k| ≤ C_φ`, then
    `|∑ a, ∑ b, ∑ k, c a b k * d a * d b * d k| ≤ 16 * C_φ * δ² * ∑ a, |d a|`. -/
theorem plaquette_cubic_bound (c : Fin 4 → Fin 4 → Fin 4 → ℝ) (d : Fin 4 → ℝ)
    {C_φ δ : ℝ} (hC : 0 ≤ C_φ) (hδ : 0 ≤ δ)
    (hc : ∀ a b k, |c a b k| ≤ C_φ)
    (hd : ∀ a, |d a| ≤ δ) :
    |∑ a : Fin 4, ∑ b : Fin 4, ∑ k : Fin 4, c a b k * d a * d b * d k| ≤
      16 * C_φ * δ ^ 2 * ∑ a : Fin 4, |d a| := by
  have h1 :
      |∑ a : Fin 4, ∑ b : Fin 4, ∑ k : Fin 4, c a b k * d a * d b * d k| ≤
      ∑ a : Fin 4, ∑ b : Fin 4, ∑ k : Fin 4, |c a b k * d a * d b * d k| := by
    refine le_trans (Finset.abs_sum_le_sum_abs _ _) (Finset.sum_le_sum fun a _ => ?_)
    exact le_trans (Finset.abs_sum_le_sum_abs _ _)
      (Finset.sum_le_sum fun b _ => Finset.abs_sum_le_sum_abs _ _)
  have h2 :
      ∑ a : Fin 4, ∑ b : Fin 4, ∑ k : Fin 4, |c a b k * d a * d b * d k| ≤
      ∑ a : Fin 4, ∑ b : Fin 4, ∑ k : Fin 4, C_φ * δ * δ * |d k| := by
    refine Finset.sum_le_sum fun a _ =>
      Finset.sum_le_sum fun b _ => Finset.sum_le_sum fun k _ => ?_
    simp only [abs_mul]
    have hcb : |c a b k| * |d a| ≤ C_φ * δ :=
      mul_le_mul (hc a b k) (hd a) (abs_nonneg _) hC
    have hcbd : |c a b k| * |d a| * |d b| ≤ C_φ * δ * δ :=
      mul_le_mul hcb (hd b) (abs_nonneg _) (mul_nonneg hC hδ)
    exact mul_le_mul_of_nonneg_right hcbd (abs_nonneg _)
  have h3 :
      ∑ a : Fin 4, ∑ b : Fin 4, ∑ k : Fin 4, C_φ * δ * δ * |d k| =
      16 * C_φ * δ ^ 2 * ∑ k : Fin 4, |d k| := by
    simp_rw [← Finset.mul_sum, Finset.sum_const, Finset.card_univ, Fintype.card_fin, nsmul_eq_mul]
    ring
  linarith

/-- **Derived Eq. (15a) (Zero Derivative Bounds on `D`)**:
    For any `g, D : T4 L → Fin 4 → ℝ` with `|g x μ| ≤ C₁ * e` and `|D x μ| ≤ 2 * R * h`
    (`h = 1 / L`), `|∑ x, ∑ μ, g x μ * D x μ| ≤ 8 * C₁ * R * e / h³`. -/
theorem probe_law_eq15a_derived (L : ℕ) [NeZero L]
    (g D : T4 L → Fin 4 → ℝ)
    {C₁ R e : ℝ} (hC₁ : 0 ≤ C₁) (hR : 0 ≤ R) (he : 0 ≤ e)
    (hg : ∀ x μ, |g x μ| ≤ C₁ * e)
    (hD : ∀ x μ, |D x μ| ≤ 2 * R * (1 / (L : ℝ))) :
    |∑ x : T4 L, ∑ μ : Fin 4, g x μ * D x μ| ≤
      8 * C₁ * R * e / (1 / (L : ℝ)) ^ 3 := by
  have hLpos : (0 : ℝ) < (L : ℝ) := Nat.cast_pos.mpr (NeZero.pos L)
  have hhpos : (0 : ℝ) < 1 / (L : ℝ) := by positivity
  calc |∑ x : T4 L, ∑ μ : Fin 4, g x μ * D x μ|
      ≤ ∑ x : T4 L, ∑ μ : Fin 4, |g x μ * D x μ| :=
        le_trans (Finset.abs_sum_le_sum_abs _ _)
          (Finset.sum_le_sum fun x _ => Finset.abs_sum_le_sum_abs _ _)
    _ ≤ ∑ _x : T4 L, ∑ _μ : Fin 4, (C₁ * e) * (2 * R * (1 / (L : ℝ))) := by
        refine Finset.sum_le_sum fun x _ => Finset.sum_le_sum fun μ _ => ?_
        rw [abs_mul]
        exact mul_le_mul (hg x μ) (hD x μ) (abs_nonneg _) (mul_nonneg hC₁ he)
    _ = (4 * (L : ℝ) ^ 4) * ((C₁ * e) * (2 * R * (1 / (L : ℝ)))) := by
        simp_rw [← Finset.sum_mul, card_torus4_links]
    _ = 8 * C₁ * R * e / (1 / (L : ℝ)) ^ 3 := by
        field_simp [ne_of_gt hLpos]
        ring

/-- **Derived Eq. (15b) (Zero Derivative Bounds on `D`, Exact Multiplicity 6)**:
    For any rough link difference `D : T4 L → Fin 4 → ℝ` with `|D x μ| ≤ 2 * R * h` (`h = 1 / L`),
    and any third-derivative tensors bounded by `C_φ`, the summed third variation satisfies
    `∑ x, ∑ p ∈ pairs4, |f_p''' x p| ≤ 3072 * C_φ * R³ / h`. -/
theorem probe_law_eq15b_derived (L : ℕ) [NeZero L]
    (D : T4 L → Fin 4 → ℝ)
    (c : T4 L → Fin 4 × Fin 4 → Fin 4 → Fin 4 → Fin 4 → ℝ)
    {C_φ R : ℝ} (hC : 0 ≤ C_φ) (hR : 0 ≤ R)
    (hc : ∀ x p a b k, |c x p a b k| ≤ C_φ)
    (hD : ∀ x μ, |D x μ| ≤ 2 * R * (1 / (L : ℝ))) :
    let dPlaq (x : T4 L) (p : Fin 4 × Fin 4) : Fin 4 → ℝ :=
      fun a => match a.val with
        | 0 => D x p.1
        | 1 => D (shiftPos L p.1 x) p.2
        | 2 => D (shiftPos L p.2 x) p.1
        | _ => D x p.2
    ∑ x : T4 L, ∑ p ∈ pairs4,
      |∑ a : Fin 4, ∑ b : Fin 4, ∑ k : Fin 4,
        c x p a b k * dPlaq x p a * dPlaq x p b * dPlaq x p k| ≤
      3072 * C_φ * R ^ 3 / (1 / (L : ℝ)) := by
  intro dPlaq
  have hLpos : (0 : ℝ) < (L : ℝ) := Nat.cast_pos.mpr (NeZero.pos L)
  set h : ℝ := 1 / (L : ℝ)
  set δ : ℝ := 2 * R * h
  have hδ : 0 ≤ δ := by positivity
  have hdP : ∀ x p a, |dPlaq x p a| ≤ δ := by
    intro x p a
    fin_cases a <;> exact hD _ _
  have hstep1 :
      ∑ x : T4 L, ∑ p ∈ pairs4,
        |∑ a : Fin 4, ∑ b : Fin 4, ∑ k : Fin 4,
          c x p a b k * dPlaq x p a * dPlaq x p b * dPlaq x p k| ≤
      ∑ x : T4 L, ∑ p ∈ pairs4, (16 * C_φ * δ ^ 2 * ∑ a : Fin 4, |dPlaq x p a|) := by
    refine Finset.sum_le_sum fun x _ => Finset.sum_le_sum fun p _ => ?_
    exact plaquette_cubic_bound (c x p) (dPlaq x p) hC hδ (hc x p) (hdP x p)
  have hsum4 : ∀ x p,
      ∑ a : Fin 4, |dPlaq x p a| =
        |D x p.1| + |D (shiftPos L p.1 x) p.2| + |D (shiftPos L p.2 x) p.1| + |D x p.2| := by
    intro x p
    simp [Fin.sum_univ_four, dPlaq]
  have hstep2 :
      ∑ x : T4 L, ∑ p ∈ pairs4, (16 * C_φ * δ ^ 2 * ∑ a : Fin 4, |dPlaq x p a|) =
      16 * C_φ * δ ^ 2 * (6 * ∑ x : T4 L, ∑ μ : Fin 4, |D x μ|) := by
    simp_rw [← Finset.mul_sum, hsum4]
    rw [torus4_plaquette_sum_eq_six_mul_links L (fun x μ => |D x μ|)]
  have hlink_sum : ∑ x : T4 L, ∑ μ : Fin 4, |D x μ| ≤ 4 * (L : ℝ) ^ 4 * δ := by
    calc ∑ x : T4 L, ∑ μ : Fin 4, |D x μ|
        ≤ ∑ _x : T4 L, ∑ _μ : Fin 4, δ :=
          Finset.sum_le_sum fun x _ => Finset.sum_le_sum fun μ _ => hD x μ
      _ = 4 * (L : ℝ) ^ 4 * δ := by
          simp_rw [← Finset.sum_mul, card_torus4_links]
  have hfinal : 16 * C_φ * δ ^ 2 * (6 * (4 * (L : ℝ) ^ 4 * δ)) = 3072 * C_φ * R ^ 3 / h := by
    simp only [δ, h]
    field_simp [ne_of_gt hLpos]
    ring
  calc ∑ x : T4 L, ∑ p ∈ pairs4,
          |∑ a : Fin 4, ∑ b : Fin 4, ∑ k : Fin 4,
            c x p a b k * dPlaq x p a * dPlaq x p b * dPlaq x p k|
      ≤ 16 * C_φ * δ ^ 2 * (6 * ∑ x : T4 L, ∑ μ : Fin 4, |D x μ|) := by
          linarith
    _ ≤ 16 * C_φ * δ ^ 2 * (6 * (4 * (L : ℝ) ^ 4 * δ)) := by
          apply mul_le_mul_of_nonneg_left _ (by positivity)
          exact mul_le_mul_of_nonneg_left hlink_sum (by norm_num)
    _ = 3072 * C_φ * R ^ 3 / h := hfinal

/-- **Main Theorem (Eliminates `h15a` and `h15b` on the 4D Periodic Torus)**:
    For any `C³` action path `f` with endpoint gradients bounded by `C₁ * eA`, `C₁ * eB`
    and third-derivative plaquette tensors bounded by `C_φ`, and any rough link field
    `D : T4 L → Fin 4 → ℝ` with `‖D‖_∞ ≤ 2 * R * h` (`h = 1 / L`),
    `|h² * (f 1 - f 0)| ≤ 4 * C₁ * R * ((eA + eB) / h) + 256 * C_φ * R³ * h`. -/
theorem probe_law_eq16_no_h15 (L : ℕ) [NeZero L]
    (f f' f'' f''' : ℝ → ℝ)
    (hf : ∀ t, HasDerivAt f (f' t) t)
    (hf' : ∀ t, HasDerivAt f' (f'' t) t)
    (hf'' : ∀ t, HasDerivAt f'' (f''' t) t)
    (hcont : Continuous f''')
    (D g0 g1 : T4 L → Fin 4 → ℝ)
    (c : ℝ → T4 L → Fin 4 × Fin 4 → Fin 4 → Fin 4 → Fin 4 → ℝ)
    {C₁ C_φ R eA eB : ℝ}
    (hC₁ : 0 ≤ C₁) (hC_φ : 0 ≤ C_φ) (hR : 0 ≤ R) (heA : 0 ≤ eA) (heB : 0 ≤ eB)
    (hD : ∀ x μ, |D x μ| ≤ 2 * R * (1 / (L : ℝ)))
    (hg0 : ∀ x μ, |g0 x μ| ≤ C₁ * eA)
    (hg1 : ∀ x μ, |g1 x μ| ≤ C₁ * eB)
    (hfp0 : f' 0 = ∑ x : T4 L, ∑ μ : Fin 4, g0 x μ * D x μ)
    (hfp1 : f' 1 = ∑ x : T4 L, ∑ μ : Fin 4, g1 x μ * D x μ)
    (hc : ∀ t ∈ Set.Icc (0 : ℝ) 1, ∀ x p a b k, |c t x p a b k| ≤ C_φ)
    (hf3 : ∀ t ∈ Set.Icc (0 : ℝ) 1,
      |f''' t| ≤
        ∑ x : T4 L, ∑ p ∈ pairs4,
          |∑ a : Fin 4, ∑ b : Fin 4, ∑ k : Fin 4,
            let dPlaq (a' : Fin 4) : ℝ := match a'.val with
              | 0 => D x p.1
              | 1 => D (shiftPos L p.1 x) p.2
              | 2 => D (shiftPos L p.2 x) p.1
              | _ => D x p.2
            c t x p a b k * dPlaq a * dPlaq b * dPlaq k|) :
    |(1 / (L : ℝ)) ^ 2 * (f 1 - f 0)| ≤
      4 * C₁ * R * ((eA + eB) / (1 / (L : ℝ))) + 256 * C_φ * R ^ 3 * (1 / (L : ℝ)) := by
  have hLpos : (0 : ℝ) < (L : ℝ) := Nat.cast_pos.mpr (NeZero.pos L)
  set h : ℝ := 1 / (L : ℝ)
  have hhpos : 0 < h := by positivity
  have h0 : |f' 0| ≤ 8 * C₁ * R * eA / h ^ 3 := by
    rw [hfp0]; exact probe_law_eq15a_derived L g0 D hC₁ hR heA hg0 hD
  have h1 : |f' 1| ≤ 8 * C₁ * R * eB / h ^ 3 := by
    rw [hfp1]; exact probe_law_eq15a_derived L g1 D hC₁ hR heB hg1 hD
  have hM3 : ∀ t ∈ Set.Icc (0 : ℝ) 1, |f''' t| ≤ 3072 * C_φ * R ^ 3 / h := by
    intro t ht
    exact le_trans (hf3 t ht) (probe_law_eq15b_derived L D (c t) hC_φ hR (hc t ht) hD)
  have hrem := hermite_remainder_bound f f' f'' f''' (3072 * C_φ * R ^ 3 / h)
    hf hf' hf'' hcont hM3
  have hh2 : 0 ≤ h ^ 2 := by positivity
  rw [abs_mul, abs_of_nonneg hh2]
  have halg : h ^ 2 * ((8 * C₁ * R * eA / h ^ 3 + 8 * C₁ * R * eB / h ^ 3) / 2 +
      (3072 * C_φ * R ^ 3 / h) / 12) =
      4 * C₁ * R * ((eA + eB) / h) + 256 * C_φ * R ^ 3 * h := by
    field_simp [ne_of_gt hhpos]
    ring
  calc h ^ 2 * |f 1 - f 0|
      ≤ h ^ 2 * ((|f' 0| + |f' 1|) / 2 + (3072 * C_φ * R ^ 3 / h) / 12) :=
        mul_le_mul_of_nonneg_left hrem hh2
    _ ≤ h ^ 2 * ((8 * C₁ * R * eA / h ^ 3 + 8 * C₁ * R * eB / h ^ 3) / 2 +
          (3072 * C_φ * R ^ 3 / h) / 12) := by
        apply mul_le_mul_of_nonneg_left _ hh2
        linarith
    _ = 4 * C₁ * R * ((eA + eB) / h) + 256 * C_φ * R ^ 3 * h := halg

end D0.GRClosure.ProbeLawLatticeEq15
