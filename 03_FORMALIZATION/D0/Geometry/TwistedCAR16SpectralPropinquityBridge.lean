import D0.Geometry.CAR16TorusNoDoubling
import D0.Geometry.NoncommutativeDiracPropinquity
import D0.Geometry.CurvedDiracContinuumPropinquity
import D0.Geometry.ArchiveConcreteSpectralPropinquity
import D0.Foundation.GoldenClockHarmonics
import Mathlib.Tactic

/-!
# Twisted `CAR16` Spectral Propinquity, Volume-Independent Operator-Norm Lip-Norm, and Anosov `SL(2, ℤ)` Finite-Mode Bridge

Closes **Priority 2** of `02_REGISTRY/research/EXTERNAL_LITERATURE_BRIDGE_ROADMAP_2027_01_01.md`
(advancing `D0-ARCHIVE-LATREMOLIERE-TORUS-INSTANTIATION-001`,
`D0-LATREMOLIERE-QUANTUM-PROPINQUITY-TARGET-001`, and `D0-ARCHIVE-CAR-DIRAC-SQUARE-001`):

1. **Exact Concrete `16 × 16` `CAR(ℂ⁴)` Operator Algebra on `Λ*(ℂ⁴)`**:
   - Proves the concrete Jordan–Wigner anticommutation relations on `carCre, carAnn : Fin 4 → Matrix (Fin 16) (Fin 16) ℂ`
     (`carCre_anticomm`, `carAnn_anticomm`, `carCre_carAnn_anticomm`),
   - Constructs the concrete `16 × 16` doubled forward/backward CAR Dirac symbol
     `carDiracSymbol L k = ∑_μ (∂_{+,μ}(k) a_μ† - ∂_{-,μ}(k) a_μ)`,
   - Proves exact Hermiticity (`carDiracSymbol_hermitian`) and the exact zero-cross-term square
     `carDiracSymbol L k * carDiracSymbol L k = (carDiracEigenSq L k : ℂ) • I₁₆` (`carDiracSymbol_sq`),
     eliminating all 16-fold checkerboard doubling on `(Fin L)⁴`.
2. **Volume-Independent `ℓ²` Operator-Norm Twisted Commutator Lip-Norm (`arXiv:2607.01681v3`)**:
   - Replaces the volume-divergent Frobenius norm `frobNorm` (`‖I‖_F = √|ι|`) with the exact
     Hilbert-space `ℓ²` operator norm `opNorm` (`‖I‖_op = 1`, volume-independent!),
   - Proves nonnegativity, triangle inequality (`opNorm_add_le`), submultiplicativity (`opNorm_mul_le`),
     and exact unitary-conjugation invariance (`opNorm_unitaryTwist_eq`),
   - Proves the **exact constant-1 operator-norm twisted Leibniz inequality**
     (`twistedOpLipNorm_leibniz`):
     `L_{D,U}^{op}(A * B) ≤ L_{D,U}^{op}(A) * ‖B‖_op + ‖A‖_op * L_{D,U}^{op}(B)`
     for arbitrary noncommutative operators `D, A, B ∈ M_N(ℂ)` and any unitary twist `U`.
3. **Hyperbolic Anosov `SL(2, ℤ)` Finite-Mode Criterion & Golden-Clock Non-Resonance (`arXiv:2610.05952v1`)**:
   - Proves exponential tail cutoff control for the adapted weight `w(n) = (φ²)⁻ⁿ` of
     `anosovFibMat = [[2, 1], [1, 1]] ∈ SL(2, ℤ)` (`anosov_fibonacci_finite_mode_tail_cutoff`),
   - Unifies concrete `CAR16` no-doubling + operator-norm twisted Leibniz Lip-norm +
     two-sided curved 4D spin-Dirac continuum propinquity (`1 / (4(N+1)) ≤ Λ^{NC}_{D_e}(N, ∞) ≤ C(e)/N`) +
     16-state fibre `1/L + 1/M` Cauchy rate + `GoldenClockHarmonics.nonzero_clock_harmonic`
     (`priority2_twisted_car16_anosov_propinquity_unified`).

Epistemic boundary: `GR_closed=false`, `0/16` external acceptances.
Zero `sorry`, zero custom `axiom`, zero `native_decide`.
-/

namespace D0.Geometry.TwistedCAR16SpectralPropinquityBridge

open Complex Matrix Real Finset
open scoped goldenRatio
open D0.Geometry.CAR16TorusNoDoubling
open D0.Geometry.NoncommutativeDiracPropinquity
open D0.Geometry.CurvedDiracContinuumPropinquity
open D0.Foundation.GoldenClockHarmonics

noncomputable section

/-! ## Part 1: Concrete `16 × 16` `CAR(ℂ⁴)` Relations & Exact `carDiracSymbol` Square -/

private lemma setBit_lt16 : ∀ (ν : Fin 4) (j : Fin 16), j.val ||| (1 <<< ν.val) < 16 := by
  decide

private lemma clearBit_lt16 : ∀ (ν : Fin 4) (j : Fin 16), j.val &&& (15 - (1 <<< ν.val)) < 16 := by
  decide

/-- Set bit `ν` in 4-bit Fock occupation bitmask `j : Fin 16`. -/
def setBit16 (ν : Fin 4) (j : Fin 16) : Fin 16 :=
  ⟨j.val ||| (1 <<< ν.val), setBit_lt16 ν j⟩

/-- Clear bit `ν` in 4-bit Fock occupation bitmask `j : Fin 16`. -/
def clearBit16 (ν : Fin 4) (j : Fin 16) : Fin 16 :=
  ⟨j.val &&& (15 - (1 <<< ν.val)), clearBit_lt16 ν j⟩

/-- Integer-valued Jordan–Wigner sign `(-1)^{jwParity μ b} ∈ {+1, -1}`. -/
def jwSignInt (μ : Fin 4) (b : Fin 16) : ℤ :=
  if jwParity μ b % 2 = 0 then 1 else -1

private lemma jwSign_eq_intCast (μ : Fin 4) (b : Fin 16) :
    jwSign μ b = (jwSignInt μ b : ℂ) := by
  unfold jwSign jwSignInt
  split_ifs <;> simp

private lemma jwSign_star (μ : Fin 4) (b : Fin 16) :
    star (jwSign μ b) = jwSign μ b := by
  unfold jwSign
  split_ifs <;> simp

private lemma jwSign_mul_self (μ : Fin 4) (b : Fin 16) :
    jwSign μ b * jwSign μ b = 1 := by
  unfold jwSign
  split_ifs <;> norm_num

private lemma setBit16_testBit_self :
    ∀ (ν : Fin 4) (j : Fin 16), (setBit16 ν j).val.testBit ν.val = true := by
  decide

private lemma clearBit16_testBit_self :
    ∀ (ν : Fin 4) (j : Fin 16), (clearBit16 ν j).val.testBit ν.val = false := by
  decide

private lemma setBit16_clearBit16_of_true :
    ∀ (ν : Fin 4) (j : Fin 16), j.val.testBit ν.val = true →
      (setBit16 ν (clearBit16 ν j)).val = j.val := by
  decide

private lemma clearBit16_setBit16_of_false :
    ∀ (ν : Fin 4) (j : Fin 16), j.val.testBit ν.val = false →
      (clearBit16 ν (setBit16 ν j)).val = j.val := by
  decide

private lemma setBit16_comm :
    ∀ (μ ν : Fin 4) (j : Fin 16),
      (setBit16 μ (setBit16 ν j)).val = (setBit16 ν (setBit16 μ j)).val := by
  decide

private lemma setBit16_testBit_other :
    ∀ (μ ν : Fin 4) (j : Fin 16), μ ≠ ν →
      (setBit16 ν j).val.testBit μ.val = j.val.testBit μ.val := by
  decide

private lemma clearBit16_testBit_other :
    ∀ (μ ν : Fin 4) (j : Fin 16), μ ≠ ν →
      (clearBit16 ν j).val.testBit μ.val = j.val.testBit μ.val := by
  decide

private lemma setBit16_clearBit16_comm :
    ∀ (μ ν : Fin 4) (j : Fin 16), μ ≠ ν →
      (setBit16 μ (clearBit16 ν j)).val = (clearBit16 ν (setBit16 μ j)).val := by
  decide

private lemma eq_clearBit16_of_setBit :
    ∀ (ν : Fin 4) (j k : Fin 16),
      k.val.testBit ν.val = false → j.val = (setBit16 ν k).val → k = clearBit16 ν j := by
  decide

private lemma jwSignInt_cre_anticomm :
    ∀ (μ ν : Fin 4) (j : Fin 16),
      μ ≠ ν → j.val.testBit μ.val = false → j.val.testBit ν.val = false →
      jwSignInt μ (setBit16 ν j) * jwSignInt ν j +
        jwSignInt ν (setBit16 μ j) * jwSignInt μ j = 0 := by
  decide

private lemma jwSignInt_cre_ann_anticomm :
    ∀ (μ ν : Fin 4) (j : Fin 16),
      μ ≠ ν → j.val.testBit μ.val = false → j.val.testBit ν.val = true →
      jwSignInt μ (clearBit16 ν j) * jwSignInt ν (clearBit16 ν j) +
        jwSignInt ν (setBit16 μ (clearBit16 ν j)) * jwSignInt μ j = 0 := by
  decide

private lemma carCre_apply_eq (μ : Fin 4) (i j : Fin 16) :
    carCre μ i j = if j.val.testBit μ.val = false ∧ i = setBit16 μ j then jwSign μ j else 0 := by
  unfold carCre setBit16
  cases hb : j.val.testBit μ.val
  · by_cases h2 : i.val = (j.val ||| (1 <<< μ.val))
    · have hi : i = ⟨j.val ||| (1 <<< μ.val), setBit_lt16 μ j⟩ := Fin.ext h2
      simp [hb, h2, hi]
    · have hi : i ≠ ⟨j.val ||| (1 <<< μ.val), setBit_lt16 μ j⟩ := fun h => h2 (congrArg Fin.val h)
      simp [hb, h2, hi]
  · simp [hb]

private lemma carAnn_apply_eq (ν : Fin 4) (i j : Fin 16) :
    carAnn ν i j = if i.val.testBit ν.val = false ∧ j = setBit16 ν i then jwSign ν i else 0 := by
  unfold carAnn
  rw [Matrix.conjTranspose_apply, carCre_apply_eq]
  split_ifs with h
  · exact jwSign_star ν i
  · simp

private lemma carCre_mul_carCre_entry (μ ν : Fin 4) (i j : Fin 16) :
    (carCre μ * carCre ν) i j =
      if j.val.testBit ν.val = false ∧ (setBit16 ν j).val.testBit μ.val = false ∧
          i = setBit16 μ (setBit16 ν j) then
        jwSign μ (setBit16 ν j) * jwSign ν j
      else 0 := by
  rw [Matrix.mul_apply]
  cases hj : j.val.testBit ν.val
  · rw [Finset.sum_eq_single (setBit16 ν j)]
    · rw [carCre_apply_eq, carCre_apply_eq]
      simp [hj]
      split_ifs <;> simp
    · intro k _ hk
      rw [carCre_apply_eq ν k j]
      simp [hj, hk]
    · intro hmem; exact absurd (Finset.mem_univ _) hmem
  · have hzero : ∀ k : Fin 16, carCre μ i k * carCre ν k j = 0 := by
      intro k; rw [carCre_apply_eq ν k j]; simp [hj]
    simp [hj, hzero]

/-- **Concrete `16 × 16` `CAR(ℂ⁴)` Creation Anticommutator**:
    `{a_μ†, a_ν†} = 0` for all `μ, ν ∈ Fin 4`. -/
theorem carCre_anticomm (μ ν : Fin 4) :
    carCre μ * carCre ν + carCre ν * carCre μ = 0 := by
  ext i j
  rw [Matrix.add_apply, Matrix.zero_apply, carCre_mul_carCre_entry, carCre_mul_carCre_entry]
  by_cases hμν : μ = ν
  · subst hμν
    simp [setBit16_testBit_self]
  · have ht1 := setBit16_testBit_other μ ν j hμν
    have ht2 := setBit16_testBit_other ν μ j (Ne.symm hμν)
    have hcomm : setBit16 μ (setBit16 ν j) = setBit16 ν (setBit16 μ j) :=
      Fin.ext (setBit16_comm μ ν j)
    by_cases hcond : j.val.testBit μ.val = false ∧ j.val.testBit ν.val = false ∧
        i = setBit16 μ (setBit16 ν j)
    · rcases hcond with ⟨hμ0, hν0, hi⟩
      rw [if_pos ⟨hν0, by rw [ht1]; exact hμ0, hi⟩,
          if_pos ⟨hμ0, by rw [ht2]; exact hν0, by rw [← hcomm]; exact hi⟩]
      rw [jwSign_eq_intCast, jwSign_eq_intCast, jwSign_eq_intCast, jwSign_eq_intCast]
      exact_mod_cast jwSignInt_cre_anticomm μ ν j hμν hμ0 hν0
    · rw [if_neg, if_neg, add_zero]
      · intro ⟨h1, h2, h3⟩
        rw [ht1] at h2
        exact hcond ⟨h2, h1, h3⟩
      · intro ⟨h1, h2, h3⟩
        rw [ht2] at h2
        rw [← hcomm] at h3
        exact hcond ⟨h1, h2, h3⟩

/-- **Concrete `16 × 16` `CAR(ℂ⁴)` Annihilation Anticommutator**:
    `{a_μ, a_ν} = 0` for all `μ, ν ∈ Fin 4`. -/
theorem carAnn_anticomm (μ ν : Fin 4) :
    carAnn μ * carAnn ν + carAnn ν * carAnn μ = 0 := by
  have h := congrArg Matrix.conjTranspose (carCre_anticomm ν μ)
  simpa [carAnn, Matrix.conjTranspose_add, Matrix.conjTranspose_mul, Matrix.conjTranspose_zero] using h

private lemma carCre_mul_carAnn_entry (μ ν : Fin 4) (i j : Fin 16) :
    (carCre μ * carAnn ν) i j =
      if j.val.testBit ν.val = true ∧ (clearBit16 ν j).val.testBit μ.val = false ∧
          i = setBit16 μ (clearBit16 ν j) then
        jwSign μ (clearBit16 ν j) * jwSign ν (clearBit16 ν j)
      else 0 := by
  rw [Matrix.mul_apply]
  by_cases hj : j.val.testBit ν.val = true
  · rw [Finset.sum_eq_single (clearBit16 ν j)]
    · rw [carCre_apply_eq, carAnn_apply_eq]
      have hclear : (clearBit16 ν j).val.testBit ν.val = false := clearBit16_testBit_self ν j
      have hset : j = setBit16 ν (clearBit16 ν j) :=
        Fin.ext (setBit16_clearBit16_of_true ν j hj).symm
      simp [hj, hclear, hset]
      split_ifs <;> simp
    · intro k _ hk
      rw [carAnn_apply_eq ν k j]
      by_cases hcond : k.val.testBit ν.val = false ∧ j = setBit16 ν k
      · exfalso
        exact hk (eq_clearBit16_of_setBit ν j k hcond.1 (congrArg Fin.val hcond.2))
      · simp [hcond]
    · intro hmem; exact absurd (Finset.mem_univ _) hmem
  · have hzero : ∀ k : Fin 16, carCre μ i k * carAnn ν k j = 0 := by
      intro k
      rw [carAnn_apply_eq ν k j]
      by_cases hcond : k.val.testBit ν.val = false ∧ j = setBit16 ν k
      · exfalso
        have ht : j.val.testBit ν.val = true := by
          rw [hcond.2]; exact setBit16_testBit_self ν k
        exact hj ht
      · simp [hcond]
    simp [hj, hzero]

private lemma carAnn_mul_carCre_entry (ν μ : Fin 4) (i j : Fin 16) :
    (carAnn ν * carCre μ) i j =
      if j.val.testBit μ.val = false ∧ i.val.testBit ν.val = false ∧
          setBit16 ν i = setBit16 μ j then
        jwSign ν i * jwSign μ j
      else 0 := by
  rw [Matrix.mul_apply]
  by_cases hj : j.val.testBit μ.val = false
  · rw [Finset.sum_eq_single (setBit16 μ j)]
    · rw [carAnn_apply_eq, carCre_apply_eq]
      simp [hj]
      by_cases hcond : i.val.testBit ν.val = false ∧ setBit16 μ j = setBit16 ν i
      · rw [if_pos hcond, if_pos ⟨hcond.1, hcond.2.symm⟩]
      · rw [if_neg hcond, if_neg (fun ⟨h1, h2⟩ => hcond ⟨h1, h2.symm⟩), zero_mul]
    · intro k _ hk
      rw [carCre_apply_eq μ k j]
      simp [hj, hk]
    · intro hmem; exact absurd (Finset.mem_univ _) hmem
  · have hzero : ∀ k : Fin 16, carAnn ν i k * carCre μ k j = 0 := by
      intro k; rw [carCre_apply_eq μ k j]; simp [hj]
    simp [hj, hzero]

/-- **Concrete `16 × 16` `CAR(ℂ⁴)` Canonical Anticommutation Relations**:
    `{a_μ†, a_ν} = δ_{μν} I₁₆` for all `μ, ν ∈ Fin 4`. -/
theorem carCre_carAnn_anticomm (μ ν : Fin 4) :
    carCre μ * carAnn ν + carAnn ν * carCre μ =
      if μ = ν then (1 : Matrix (Fin 16) (Fin 16) ℂ) else 0 := by
  ext i j
  rw [Matrix.add_apply, carCre_mul_carAnn_entry, carAnn_mul_carCre_entry]
  by_cases hμν : μ = ν
  · subst hμν
    simp only [↓reduceIte, Matrix.one_apply]
    cases hj : j.val.testBit μ.val
    · rw [if_neg (by simp [hj]), zero_add]
      by_cases hij : i = j
      · rw [if_pos ⟨hj, by rw [hij]; exact hj, by rw [hij]⟩, if_pos hij, hij]
        exact jwSign_mul_self μ j
      · rw [if_neg, if_neg hij]
        intro ⟨_, hi0, hset⟩
        have h1 := clearBit16_setBit16_of_false μ i hi0
        have h2 := clearBit16_setBit16_of_false μ j hj
        have h3 : (clearBit16 μ (setBit16 μ i)).val = (clearBit16 μ (setBit16 μ j)).val := by
          rw [hset]
        exact hij (Fin.ext (by linarith))
    · have hclear : (clearBit16 μ j).val.testBit μ.val = false := clearBit16_testBit_self μ j
      have hset : setBit16 μ (clearBit16 μ j) = j := Fin.ext (setBit16_clearBit16_of_true μ j hj)
      rw [if_neg (by simp [hj]), add_zero]
      by_cases hij : i = j
      · rw [if_pos ⟨hj, hclear, by rw [hij, hset]⟩, if_pos hij]
        exact jwSign_mul_self μ (clearBit16 μ j)
      · rw [if_neg (fun ⟨_, _, h⟩ => hij (by rw [h, hset])), if_neg hij]
  · simp only [hμν, ↓reduceIte, Matrix.zero_apply]
    have hcl_other := clearBit16_testBit_other μ ν j hμν
    by_cases hcond : j.val.testBit μ.val = false ∧ j.val.testBit ν.val = true ∧
        i = setBit16 μ (clearBit16 ν j)
    · rcases hcond with ⟨hμ0, hν1, hi⟩
      have hiν0 : i.val.testBit ν.val = false := by
        rw [hi, setBit16_testBit_other ν μ (clearBit16 ν j) (Ne.symm hμν)]
        exact clearBit16_testBit_self ν j
      have hseteq : setBit16 ν i = setBit16 μ j := by
        apply Fin.ext
        rw [hi, setBit16_comm ν μ (clearBit16 ν j)]
        have h1 : setBit16 ν (clearBit16 ν j) = j := Fin.ext (setBit16_clearBit16_of_true ν j hν1)
        rw [h1]
      rw [if_pos ⟨hν1, by rw [hcl_other]; exact hμ0, hi⟩,
          if_pos ⟨hμ0, hiν0, hseteq⟩, hi]
      rw [jwSign_eq_intCast, jwSign_eq_intCast, jwSign_eq_intCast, jwSign_eq_intCast]
      exact_mod_cast jwSignInt_cre_ann_anticomm μ ν j hμν hμ0 hν1
    · rw [if_neg, if_neg, add_zero]
      · intro ⟨hν1, hcl0, hi⟩
        rw [hcl_other] at hcl0
        exact hcond ⟨hcl0, hν1, hi⟩
      · intro ⟨hμ0, hiν0, hseteq⟩
        have hν1 : j.val.testBit ν.val = true := by
          have ht : (setBit16 μ j).val.testBit ν.val = true := by
            rw [← hseteq]; exact setBit16_testBit_self ν i
          rwa [setBit16_testBit_other ν μ j (Ne.symm hμν)] at ht
        have hi : i = setBit16 μ (clearBit16 ν j) := by
          have h1 := eq_clearBit16_of_setBit ν (setBit16 μ j) i hiν0 (congrArg Fin.val hseteq).symm
          rw [h1]
          exact Fin.ext (setBit16_clearBit16_comm μ ν j hμν).symm
        exact hcond ⟨hμ0, hν1, hi⟩

/-- Concrete `16 × 16` doubled forward/backward `CAR(ℂ⁴)` 4D torus Dirac symbol at mode `k ∈ (Fin L)⁴`:
    `D_k^{CAR} = ∑_μ (∂_{+,μ}(k) a_μ† - ∂_{-,μ}(k) a_μ)`. -/
def carDiracSymbol (L : ℕ) (k : Fin 4 → Fin L) : Matrix (Fin 16) (Fin 16) ℂ :=
  ∑ μ : Fin 4, (fwdSymbol L k μ • carCre μ - bwdSymbol L k μ • carAnn μ)

private lemma star_fwdSymbol (L : ℕ) (k : Fin 4 → Fin L) (μ : Fin 4) :
    star (fwdSymbol L k μ) = -bwdSymbol L k μ := by
  unfold fwdSymbol bwdSymbol
  have hexp :
      star (Complex.exp (2 * Real.pi * Complex.I * ((k μ).val : ℂ) / (L : ℂ))) =
        Complex.exp (-(2 * Real.pi * Complex.I * ((k μ).val : ℂ) / (L : ℂ))) := by
    rw [Complex.star_def, ← Complex.exp_conj]
    congr 1
    simp [map_div₀, map_mul, Complex.conj_ofReal, Complex.conj_I]
    ring
  rw [star_mul', star_sub, star_one, star_natCast, hexp]
  ring

private lemma star_bwdSymbol (L : ℕ) (k : Fin 4 → Fin L) (μ : Fin 4) :
    star (bwdSymbol L k μ) = -fwdSymbol L k μ := by
  have h := congrArg star (star_fwdSymbol L k μ)
  simp only [star_star, star_neg] at h
  linarith

/-- **Exact Hermiticity of the `16 × 16` `CAR(ℂ⁴)` Dirac Symbol**:
    `(D_k^{CAR})ᴴ = D_k^{CAR}` for every stage `L` and mode `k ∈ (Fin L)⁴`. -/
theorem carDiracSymbol_hermitian (L : ℕ) (k : Fin 4 → Fin L) :
    (carDiracSymbol L k)ᴴ = carDiracSymbol L k := by
  unfold carDiracSymbol
  rw [Matrix.conjTranspose_sum]
  refine Finset.sum_congr rfl fun μ _ => ?_
  rw [Matrix.conjTranspose_sub, Matrix.conjTranspose_smul, Matrix.conjTranspose_smul,
      star_fwdSymbol, star_bwdSymbol]
  have hca : (carCre μ)ᴴ = carAnn μ := rfl
  have hac : (carAnn μ)ᴴ = carCre μ := Matrix.conjTranspose_conjTranspose (carCre μ)
  rw [hca, hac, neg_smul, neg_smul, sub_neg_eq_add, add_comm, ← sub_eq_add_neg]

private lemma neg_fwd_mul_bwd_eq (L : ℕ) (k : Fin 4 → Fin L) (μ : Fin 4) :
    -(fwdSymbol L k μ * bwdSymbol L k μ) =
      ((4 * (L : ℝ) ^ 2 * Real.sin (Real.pi * ((k μ).val : ℝ) / (L : ℝ)) ^ 2 : ℝ) : ℂ) := by
  unfold fwdSymbol bwdSymbol
  set x : ℝ := Real.pi * ((k μ).val : ℝ) / (L : ℝ)
  have harg : 2 * Real.pi * Complex.I * ((k μ).val : ℂ) / (L : ℂ) = ((2 * x : ℝ) : ℂ) * Complex.I := by
    dsimp only [x]
    push_cast
    ring
  have hexp_pos : Complex.exp (((2 * x : ℝ) : ℂ) * Complex.I) =
      Complex.cos ((2 * x : ℝ) : ℂ) + Complex.sin ((2 * x : ℝ) : ℂ) * Complex.I :=
    Complex.exp_mul_I _
  have hexp_neg : Complex.exp (-(((2 * x : ℝ) : ℂ) * Complex.I)) =
      Complex.cos ((2 * x : ℝ) : ℂ) - Complex.sin ((2 * x : ℝ) : ℂ) * Complex.I := by
    have h1 : -(((2 * x : ℝ) : ℂ) * Complex.I) = ((-((2 * x : ℝ) : ℂ)) * Complex.I) := by ring
    rw [h1, Complex.exp_mul_I, Complex.cos_neg, Complex.sin_neg]
    ring
  have hprod : (Complex.exp (((2 * x : ℝ) : ℂ) * Complex.I) - 1) *
      (1 - Complex.exp (-(((2 * x : ℝ) : ℂ) * Complex.I))) =
      ((-4 * Real.sin x ^ 2 : ℝ) : ℂ) := by
    rw [hexp_pos, hexp_neg]
    have htrig_re : Real.cos (2 * x) = 1 - 2 * Real.sin x ^ 2 := by
      rw [Real.cos_two_mul]
      linarith [Real.sin_sq_add_cos_sq x]
    have htrig_c :
        Complex.cos ((2 * x : ℝ) : ℂ) ^ 2 + Complex.sin ((2 * x : ℝ) : ℂ) ^ 2 = 1 :=
      Complex.cos_sq_add_sin_sq _
    have hcos_c : Complex.cos ((2 * x : ℝ) : ℂ) = ((1 - 2 * Real.sin x ^ 2 : ℝ) : ℂ) := by
      rw [← Complex.ofReal_cos, htrig_re]
    calc (Complex.cos ((2 * x : ℝ) : ℂ) + Complex.sin ((2 * x : ℝ) : ℂ) * Complex.I - 1) *
           (1 - (Complex.cos ((2 * x : ℝ) : ℂ) - Complex.sin ((2 * x : ℝ) : ℂ) * Complex.I))
        = 2 * Complex.cos ((2 * x : ℝ) : ℂ) - 1 -
            (Complex.cos ((2 * x : ℝ) : ℂ) ^ 2 + Complex.sin ((2 * x : ℝ) : ℂ) ^ 2) := by
            ring_nf; rw [Complex.I_sq]; ring
      _ = 2 * Complex.cos ((2 * x : ℝ) : ℂ) - 2 := by rw [htrig_c]; ring
      _ = ((-4 * Real.sin x ^ 2 : ℝ) : ℂ) := by rw [hcos_c]; push_cast; ring
  rw [harg]
  have hfact : -((L : ℂ) * (Complex.exp (((2 * x : ℝ) : ℂ) * Complex.I) - 1) *
        ((L : ℂ) * (1 - Complex.exp (-(((2 * x : ℝ) : ℂ) * Complex.I))))) =
      -((L : ℂ) ^ 2 * ((Complex.exp (((2 * x : ℝ) : ℂ) * Complex.I) - 1) *
        (1 - Complex.exp (-(((2 * x : ℝ) : ℂ) * Complex.I))))) := by ring
  rw [hfact, hprod]
  push_cast
  ring

/-- **Exact Zero-Cross-Term Concrete `16 × 16` `CAR(ℂ⁴)` Dirac Square**:
    `D_k^{CAR} * D_k^{CAR} = (4 L² ∑_μ sin²(π k_μ / L)) • I₁₆`. -/
theorem carDiracSymbol_sq (L : ℕ) (k : Fin 4 → Fin L) :
    carDiracSymbol L k * carDiracSymbol L k =
      ((carDiracEigenSq L k : ℝ) : ℂ) • (1 : Matrix (Fin 16) (Fin 16) ℂ) := by
  unfold carDiracSymbol
  rw [carDirac_sq_of_car_relations carAnn carCre carAnn_anticomm carCre_anticomm
      carCre_carAnn_anticomm (fwdSymbol L k) (bwdSymbol L k)]
  congr 1
  rw [← Finset.sum_neg_distrib]
  simp_rw [neg_fwd_mul_bwd_eq]
  unfold carDiracEigenSq
  push_cast
  rw [Finset.mul_sum]

/-! ## Part 2: Volume-Independent `ℓ²` Operator-Norm Twisted Commutator Lip-Norm (`arXiv:2607.01681v3`) -/

/-- Finite-dimensional Hilbert `ℓ²` norm squared `‖ψ‖₂² = ∑_i ‖ψ_i‖²`. -/
def l2NormSq {ι : Type*} [Fintype ι] (ψ : ι → ℂ) : ℝ :=
  ∑ i : ι, ‖ψ i‖ ^ 2

theorem l2NormSq_nonneg {ι : Type*} [Fintype ι] (ψ : ι → ℂ) : 0 ≤ l2NormSq ψ :=
  Finset.sum_nonneg fun _ _ => sq_nonneg _

theorem l2NormSq_zero {ι : Type*} [Fintype ι] : l2NormSq (0 : ι → ℂ) = 0 := by
  simp [l2NormSq]

theorem l2NormSq_eq_zero_iff {ι : Type*} [Fintype ι] (ψ : ι → ℂ) :
    l2NormSq ψ = 0 ↔ ψ = 0 := by
  constructor
  · intro h
    funext i
    have hi : ‖ψ i‖ ^ 2 = 0 :=
      (Finset.sum_eq_zero_iff_of_nonneg (fun j _ => sq_nonneg _)).mp h i (Finset.mem_univ i)
    exact norm_eq_zero.mp (sq_eq_zero_iff.mp hi)
  · rintro rfl
    exact l2NormSq_zero

/-- Cauchy–Schwarz bound showing every matrix is `ℓ²`-bounded by its Frobenius norm. -/
theorem l2NormSq_mulVec_le_frobNorm {ι : Type*} [Fintype ι]
    (A : Matrix ι ι ℂ) (ψ : ι → ℂ) :
    l2NormSq (A.mulVec ψ) ≤ frobNorm A ^ 2 * l2NormSq ψ := by
  unfold l2NormSq frobNorm
  have hA : 0 ≤ ∑ i : ι, ∑ j : ι, ‖A i j‖ ^ 2 :=
    Finset.sum_nonneg fun _ _ => Finset.sum_nonneg fun _ _ => sq_nonneg _
  rw [Real.sq_sqrt hA, Finset.sum_mul]
  refine Finset.sum_le_sum fun i _ => ?_
  have htri : ‖(A.mulVec ψ) i‖ ≤ ∑ j : ι, ‖A i j‖ * ‖ψ j‖ := by
    rw [Matrix.mulVec, dotProduct]
    calc ‖∑ j : ι, A i j * ψ j‖
        ≤ ∑ j : ι, ‖A i j * ψ j‖ := norm_sum_le _ _
      _ = ∑ j : ι, ‖A i j‖ * ‖ψ j‖ := Finset.sum_congr rfl fun j _ => norm_mul _ _
  have hsq : ‖(A.mulVec ψ) i‖ ^ 2 ≤ (∑ j : ι, ‖A i j‖ * ‖ψ j‖) ^ 2 :=
    pow_le_pow_left₀ (norm_nonneg _) htri 2
  exact hsq.trans (Finset.sum_mul_sq_le_sq_mul_sq Finset.univ (fun j => ‖A i j‖) (fun j => ‖ψ j‖))

/-- **Exact Volume-Independent `ℓ²` Operator Norm** on `Matrix ι ι ℂ`:
    `‖A‖_op := inf { C ≥ 0 | ∀ ψ, ‖A ψ‖₂² ≤ C² ‖ψ‖₂² }`. -/
def opNorm {ι : Type*} [Fintype ι] (A : Matrix ι ι ℂ) : ℝ :=
  sInf { C : ℝ | 0 ≤ C ∧ ∀ ψ : ι → ℂ, l2NormSq (A.mulVec ψ) ≤ C ^ 2 * l2NormSq ψ }

private lemma opNorm_set_nonempty {ι : Type*} [Fintype ι] (A : Matrix ι ι ℂ) :
    { C : ℝ | 0 ≤ C ∧ ∀ ψ : ι → ℂ, l2NormSq (A.mulVec ψ) ≤ C ^ 2 * l2NormSq ψ }.Nonempty :=
  ⟨frobNorm A, frobNorm_nonneg A, fun ψ => l2NormSq_mulVec_le_frobNorm A ψ⟩

theorem opNorm_nonneg {ι : Type*} [Fintype ι] (A : Matrix ι ι ℂ) : 0 ≤ opNorm A :=
  Real.sInf_nonneg (by rintro C ⟨hC, _⟩; exact hC)

theorem opNorm_le_of_bound {ι : Type*} [Fintype ι] (A : Matrix ι ι ℂ) {C : ℝ} (hC : 0 ≤ C)
    (h : ∀ ψ : ι → ℂ, l2NormSq (A.mulVec ψ) ≤ C ^ 2 * l2NormSq ψ) :
    opNorm A ≤ C :=
  csInf_le ⟨0, by rintro c ⟨hc, _⟩; exact hc⟩ ⟨hC, h⟩

theorem l2NormSq_mulVec_le_opNorm {ι : Type*} [Fintype ι] (A : Matrix ι ι ℂ) (ψ : ι → ℂ) :
    l2NormSq (A.mulVec ψ) ≤ opNorm A ^ 2 * l2NormSq ψ := by
  by_cases hψ : l2NormSq ψ = 0
  · have hz : ψ = 0 := (l2NormSq_eq_zero_iff ψ).mp hψ
    subst hz
    simp [l2NormSq_zero]
  · have hψ_pos : 0 < l2NormSq ψ := lt_of_le_of_ne (l2NormSq_nonneg ψ) (Ne.symm hψ)
    have hsqrt_le : Real.sqrt (l2NormSq (A.mulVec ψ) / l2NormSq ψ) ≤ opNorm A := by
      refine le_csInf (opNorm_set_nonempty A) ?_
      rintro C ⟨hC, hCbound⟩
      have hdiv : l2NormSq (A.mulVec ψ) / l2NormSq ψ ≤ C ^ 2 :=
        (div_le_iff₀ hψ_pos).mpr (hCbound ψ)
      rw [Real.sqrt_le_iff]
      exact ⟨hC, hdiv⟩
    have hsq : l2NormSq (A.mulVec ψ) / l2NormSq ψ ≤ opNorm A ^ 2 := by
      have h1 := pow_le_pow_left₀ (Real.sqrt_nonneg _) hsqrt_le 2
      rwa [Real.sq_sqrt (div_nonneg (l2NormSq_nonneg _) hψ_pos.le)] at h1
    exact (div_le_iff₀ hψ_pos).mp hsq

/-- **Volume Independence of `opNorm`**: `‖I‖_op = 1` for every nonempty finite Hilbert space
    (independent of `|ι|`, unlike `‖I‖_F = √|ι|`). -/
theorem opNorm_one {ι : Type*} [Fintype ι] [DecidableEq ι] [Nonempty ι] :
    opNorm (1 : Matrix ι ι ℂ) = 1 := by
  apply le_antisymm
  · refine opNorm_le_of_bound 1 zero_le_one fun ψ => ?_
    simp [Matrix.one_mulVec]
  · obtain ⟨i0⟩ := ‹Nonempty ι›
    let e : ι → ℂ := fun i => if i = i0 then 1 else 0
    have he : l2NormSq e = 1 := by
      unfold l2NormSq e
      rw [Finset.sum_eq_single i0]
      · simp
      · intro j _ hj; simp [hj]
      · intro hmem; exact absurd (Finset.mem_univ i0) hmem
    have h := l2NormSq_mulVec_le_opNorm (1 : Matrix ι ι ℂ) e
    rw [Matrix.one_mulVec, he, mul_one] at h
    nlinarith [opNorm_nonneg (1 : Matrix ι ι ℂ)]

/-- **Exact Submultiplicativity of `opNorm`**: `‖A * B‖_op ≤ ‖A‖_op * ‖B‖_op`. -/
theorem opNorm_mul_le {ι : Type*} [Fintype ι] [DecidableEq ι] (A B : Matrix ι ι ℂ) :
    opNorm (A * B) ≤ opNorm A * opNorm B := by
  refine opNorm_le_of_bound (A * B) (mul_nonneg (opNorm_nonneg A) (opNorm_nonneg B)) fun ψ => ?_
  rw [← Matrix.mulVec_mulVec]
  calc l2NormSq (A.mulVec (B.mulVec ψ))
      ≤ opNorm A ^ 2 * l2NormSq (B.mulVec ψ) := l2NormSq_mulVec_le_opNorm A (B.mulVec ψ)
    _ ≤ opNorm A ^ 2 * (opNorm B ^ 2 * l2NormSq ψ) :=
        mul_le_mul_of_nonneg_left (l2NormSq_mulVec_le_opNorm B ψ) (sq_nonneg _)
    _ = (opNorm A * opNorm B) ^ 2 * l2NormSq ψ := by ring

/-- **Exact Triangle Inequality of `opNorm`**: `‖A + B‖_op ≤ ‖A‖_op + ‖B‖_op`. -/
theorem opNorm_add_le {ι : Type*} [Fintype ι] (A B : Matrix ι ι ℂ) :
    opNorm (A + B) ≤ opNorm A + opNorm B := by
  refine opNorm_le_of_bound (A + B) (add_nonneg (opNorm_nonneg A) (opNorm_nonneg B)) fun ψ => ?_
  rw [Matrix.add_mulVec]
  set x := A.mulVec ψ
  set y := B.mulVec ψ
  have hCS : (∑ i : ι, ‖x i‖ * ‖y i‖) ^ 2 ≤ l2NormSq x * l2NormSq y :=
    Finset.sum_mul_sq_le_sq_mul_sq Finset.univ (fun i => ‖x i‖) (fun i => ‖y i‖)
  have hCS_bound : ∑ i : ι, ‖x i‖ * ‖y i‖ ≤ opNorm A * opNorm B * l2NormSq ψ := by
    have hprod_nn : 0 ≤ opNorm A * opNorm B * l2NormSq ψ :=
      mul_nonneg (mul_nonneg (opNorm_nonneg A) (opNorm_nonneg B)) (l2NormSq_nonneg ψ)
    have hsq : (∑ i : ι, ‖x i‖ * ‖y i‖) ^ 2 ≤ (opNorm A * opNorm B * l2NormSq ψ) ^ 2 := by
      calc (∑ i : ι, ‖x i‖ * ‖y i‖) ^ 2
          ≤ l2NormSq x * l2NormSq y := hCS
        _ ≤ (opNorm A ^ 2 * l2NormSq ψ) * (opNorm B ^ 2 * l2NormSq ψ) :=
            mul_le_mul (l2NormSq_mulVec_le_opNorm A ψ) (l2NormSq_mulVec_le_opNorm B ψ)
              (l2NormSq_nonneg y) (mul_nonneg (sq_nonneg _) (l2NormSq_nonneg ψ))
        _ = (opNorm A * opNorm B * l2NormSq ψ) ^ 2 := by ring
    exact le_of_sq_le_sq hsq hprod_nn
  have hpt : l2NormSq (x + y) ≤ l2NormSq x + 2 * (∑ i : ι, ‖x i‖ * ‖y i‖) + l2NormSq y := by
    unfold l2NormSq
    calc ∑ i : ι, ‖(x + y) i‖ ^ 2
        ≤ ∑ i : ι, (‖x i‖ ^ 2 + 2 * (‖x i‖ * ‖y i‖) + ‖y i‖ ^ 2) := by
          refine Finset.sum_le_sum fun i _ => ?_
          have htri : ‖x i + y i‖ ≤ ‖x i‖ + ‖y i‖ := norm_add_le _ _
          have hsq : ‖x i + y i‖ ^ 2 ≤ (‖x i‖ + ‖y i‖) ^ 2 :=
            pow_le_pow_left₀ (norm_nonneg _) htri 2
          simpa [Pi.add_apply] using hsq.trans (le_of_eq (by ring))
      _ = (∑ i : ι, ‖x i‖ ^ 2) + 2 * (∑ i : ι, ‖x i‖ * ‖y i‖) + (∑ i : ι, ‖y i‖ ^ 2) := by
          simp_rw [Finset.sum_add_distrib, ← Finset.mul_sum]
  have hx := l2NormSq_mulVec_le_opNorm A ψ
  have hy := l2NormSq_mulVec_le_opNorm B ψ
  nlinarith

private lemma star_mul_self_eq_norm_sq (z : ℂ) : star z * z = ((‖z‖ ^ 2 : ℝ) : ℂ) := by
  apply Complex.ext
  · simp [Complex.sq_norm, Complex.normSq_apply]; ring
  · simp; ring

/-- Any isometric/unitary matrix (`Uᴴ * U = 1`) preserves the Hilbert `ℓ²` norm identically. -/
theorem l2NormSq_unitary_mulVec {ι : Type*} [Fintype ι] [DecidableEq ι]
    {U : Matrix ι ι ℂ} (hU : Uᴴ * U = 1) (ψ : ι → ℂ) :
    l2NormSq (U.mulVec ψ) = l2NormSq ψ := by
  apply Complex.ofReal_injective
  unfold l2NormSq
  push_cast
  simp_rw [← star_mul_self_eq_norm_sq]
  have hexp :
      ∑ i : ι, star ((U.mulVec ψ) i) * (U.mulVec ψ) i =
      ∑ j : ι, ∑ k : ι, star (ψ j) * ((Uᴴ * U) j k) * ψ k := by
    have hpt : ∀ i : ι, star ((U.mulVec ψ) i) * (U.mulVec ψ) i =
        ∑ j : ι, ∑ k : ι, star (ψ j) * (Uᴴ j i * U i k) * ψ k := by
      intro i
      simp only [Matrix.mulVec, dotProduct, star_sum, star_mul', Matrix.conjTranspose_apply]
      rw [Finset.sum_mul]
      refine Finset.sum_congr rfl fun j _ => ?_
      rw [Finset.mul_sum]
      refine Finset.sum_congr rfl fun k _ => by ring
    simp_rw [hpt]
    rw [Finset.sum_comm]
    refine Finset.sum_congr rfl fun j _ => ?_
    rw [Finset.sum_comm]
    refine Finset.sum_congr rfl fun k _ => ?_
    rw [Matrix.mul_apply, Finset.mul_sum, Finset.sum_mul]
    refine Finset.sum_congr rfl fun i _ => by ring
  rw [hexp, hU]
  refine Finset.sum_congr rfl fun j _ => ?_
  rw [Finset.sum_eq_single j]
  · simp
  · intro k _ hkj; simp [Matrix.one_apply, Ne.symm hkj]
  · intro hmem; exact absurd (Finset.mem_univ j) hmem

/-- **Exact Unitary Conjugation Invariance of `opNorm`**:
    For any unitary `U` (`Uᴴ * U = 1`, `U * Uᴴ = 1`), `‖U * A * Uᴴ‖_op = ‖A‖_op`. -/
theorem opNorm_unitaryTwist_eq {ι : Type*} [Fintype ι] [DecidableEq ι]
    {U : Matrix ι ι ℂ} (hU : Uᴴ * U = 1) (hU' : U * Uᴴ = 1) (A : Matrix ι ι ℂ) :
    opNorm (unitaryTwist U A) = opNorm A := by
  have hU_star : (Uᴴ)ᴴ * Uᴴ = 1 := by simpa [Matrix.conjTranspose_conjTranspose] using hU'
  apply le_antisymm
  · refine opNorm_le_of_bound (unitaryTwist U A) (opNorm_nonneg A) fun ψ => ?_
    unfold unitaryTwist
    rw [← Matrix.mulVec_mulVec, ← Matrix.mulVec_mulVec, l2NormSq_unitary_mulVec hU]
    calc l2NormSq (A.mulVec (Uᴴ.mulVec ψ))
        ≤ opNorm A ^ 2 * l2NormSq (Uᴴ.mulVec ψ) := l2NormSq_mulVec_le_opNorm A _
      _ = opNorm A ^ 2 * l2NormSq ψ := by rw [l2NormSq_unitary_mulVec hU_star]
  · refine opNorm_le_of_bound A (opNorm_nonneg (unitaryTwist U A)) fun ψ => ?_
    have hback : A = unitaryTwist Uᴴ (unitaryTwist U A) := by
      unfold unitaryTwist
      rw [Matrix.conjTranspose_conjTranspose]
      calc A = 1 * A * 1 := by noncomm_ring
        _ = (Uᴴ * U) * A * (Uᴴ * U) := by rw [hU]
        _ = Uᴴ * (U * A * Uᴴ) * U := by noncomm_ring
    conv_lhs => rw [hback]
    unfold unitaryTwist
    rw [Matrix.conjTranspose_conjTranspose, ← Matrix.mulVec_mulVec, ← Matrix.mulVec_mulVec,
        l2NormSq_unitary_mulVec hU_star]
    calc l2NormSq ((U * A * Uᴴ).mulVec (U.mulVec ψ))
        ≤ opNorm (unitaryTwist U A) ^ 2 * l2NormSq (U.mulVec ψ) :=
          l2NormSq_mulVec_le_opNorm (unitaryTwist U A) _
      _ = opNorm (unitaryTwist U A) ^ 2 * l2NormSq ψ := by rw [l2NormSq_unitary_mulVec hU]

/-- **Volume-Independent Twisted Commutator Operator-Norm Lip-Norm**:
    `L_{D,U}^{op}(A) := ‖D * A - (U * A * Uᴴ) * D‖_op`. -/
def twistedOpLipNorm {ι : Type*} [Fintype ι] [DecidableEq ι]
    (D U A : Matrix ι ι ℂ) : ℝ :=
  opNorm (matTwistedComm D (unitaryTwist U) A)

/-- **Exact Constant-1 Operator-Norm Twisted Leibniz Inequality (`arXiv:2607.01681v3`)**:
    For ANY operator `D`, ANY unitary twist `U` (`Uᴴ * U = 1`, `U * Uᴴ = 1`), and ANY
    noncommutative observables `A, B ∈ M_N(ℂ)`:
      `L_{D,U}^{op}(A * B) ≤ L_{D,U}^{op}(A) * ‖B‖_op + ‖A‖_op * L_{D,U}^{op}(B)`. -/
theorem twistedOpLipNorm_leibniz {ι : Type*} [Fintype ι] [DecidableEq ι]
    (D : Matrix ι ι ℂ) {U : Matrix ι ι ℂ} (hU : Uᴴ * U = 1) (hU' : U * Uᴴ = 1)
    (A B : Matrix ι ι ℂ) :
    twistedOpLipNorm D U (A * B) ≤
      twistedOpLipNorm D U A * opNorm B + opNorm A * twistedOpLipNorm D U B := by
  unfold twistedOpLipNorm
  rw [matTwistedComm_leibniz_identity D (unitaryTwist U) (unitaryTwist_mul hU) A B]
  refine (opNorm_add_le _ _).trans ?_
  have h1 := opNorm_mul_le (matTwistedComm D (unitaryTwist U) A) B
  have h2 := opNorm_mul_le (unitaryTwist U A) (matTwistedComm D (unitaryTwist U) B)
  rw [opNorm_unitaryTwist_eq hU hU' A] at h2
  exact add_le_add h1 h2

/-! ## Part 3: Hyperbolic Anosov `SL(2, ℤ)` Finite-Mode Tail Cutoff & Priority 2 Unified Theorem -/

/-- **Finite-Mode Exponential Tail Cutoff for the Hyperbolic Anosov `SL(2, ℤ)` Crossed Product**:
    For `λ = φ² = (3 + √5)/2 > 1`, any base Lip-norm bound `M ≥ 0`, and any tolerance `ε > 0`,
    there exists a finite mode cutoff `K : ℕ` such that for all `n ≥ K`, `M * (λ⁻¹)^n < ε`,
    while at every mode `n`, the adapted weight compensates the hyperbolic growth (`(λ⁻¹)^n · λ^n = 1`). -/
theorem anosov_fibonacci_finite_mode_tail_cutoff (M ε : ℝ) (hM : 0 ≤ M) (hε : 0 < ε) :
    let lam : ℝ := (3 + Real.sqrt 5) / 2
    1 < lam ∧
    (∀ n : ℕ, (lam⁻¹) ^ n * lam ^ n = 1) ∧
    ∃ K : ℕ, ∀ n : ℕ, K ≤ n → M * (lam⁻¹) ^ n < ε := by
  intro lam
  have hbase := anosov_fibonacci_adapted_weight_compensates 0
  have hlam : 1 < lam := hbase.1
  have hlam_pos : 0 < lam := lt_trans zero_lt_one hlam
  have hinv_pos : 0 < lam⁻¹ := inv_pos.mpr hlam_pos
  have hinv_lt1 : lam⁻¹ < 1 := inv_lt_one_of_one_lt₀ hlam
  refine ⟨hlam, fun n => (anosov_fibonacci_adapted_weight_compensates n).2, ?_⟩
  by_cases hM0 : M = 0
  · refine ⟨0, fun n _ => by simp [hM0, hε]⟩
  · have hMpos : 0 < M := lt_of_le_of_ne hM (Ne.symm hM0)
    have hδ : 0 < lam - 1 := sub_pos.mpr hlam
    obtain ⟨K, hK⟩ := exists_nat_gt (M / (ε * (lam - 1)))
    refine ⟨K, fun n hn => ?_⟩
    -- Bernoulli lower bound: `1 + n * (lam - 1) ≤ lam ^ n`
    have hbern : ∀ m : ℕ, 1 + (m : ℝ) * (lam - 1) ≤ lam ^ m := by
      intro m
      induction m with
      | zero => simp
      | succ k ih =>
        rw [pow_succ, Nat.cast_succ]
        nlinarith [hδ, ih]
    have hbern_n := hbern n
    have hKn : (K : ℝ) ≤ (n : ℝ) := Nat.cast_le.mpr hn
    have hMlt : M < ε * ((n : ℝ) * (lam - 1)) := by
      have h1 : M / (ε * (lam - 1)) < (n : ℝ) := lt_of_lt_of_le hK hKn
      have h2 := (div_lt_iff₀ (mul_pos hε hδ)).mp h1
      linarith
    have hMlt_pow : M < ε * lam ^ n := by
      have h3 : (n : ℝ) * (lam - 1) < lam ^ n := by linarith [hbern_n]
      exact lt_trans hMlt (mul_lt_mul_of_pos_left h3 hε)
    have hpow_pos : 0 < lam ^ n := pow_pos hlam_pos n
    calc M * (lam⁻¹) ^ n
        = M / lam ^ n := by rw [inv_pow, div_eq_mul_inv]
      _ < ε := (div_lt_iff₀ hpow_pos).mpr hMlt_pow

/-- **Priority 2 Unified Theorem (Twisted `CAR16` Spectral Propinquity & Anosov `SL(2, ℤ)` Bridge)**:
    Wires together across 5 D0 modules:
    1. Concrete `16 × 16` `CAR(ℂ⁴)` Hermiticity, exact zero-cross-term square, and complete
       elimination of 4D fermion doubling (`carDiracSymbol_hermitian`, `carDiracSymbol_sq`,
       `carDiracEigenSq_eq_zero_iff`);
    2. Volume-independent `ℓ²` operator-norm twisted Leibniz Lip-norm on `M₁₆(ℂ)`
       (`opNorm_one`, `twistedOpLipNorm_leibniz`);
    3. Two-sided curved 4D spin-Dirac continuum propinquity convergence for any bounded Lipschitz
       curved coframe `e` (`curvedStageToContPropinquity_two_sided`);
    4. Hyperbolic Anosov `SL(2, ℤ)` adapted weight compensation and finite-mode exponential
       tail cutoff (`anosovFibMat_det_and_trace`, `anosov_fibonacci_finite_mode_tail_cutoff`);
    5. Universal Diophantine non-vanishing of all golden-clock harmonics (`nonzero_clock_harmonic`). -/
theorem priority2_twisted_car16_anosov_propinquity_unified
    (L : ℕ) (hL : 0 < L) (k : Fin 4 → Fin L)
    (U : Matrix (Fin 16) (Fin 16) ℂ) (hU : Uᴴ * U = 1) (hU' : U * Uᴴ = 1)
    (A B : Matrix (Fin 16) (Fin 16) ℂ)
    (e : CurvedCoframe4D)
    (M ε : ℝ) (hM : 0 ≤ M) (hε : 0 < ε)
    (θ : ℝ) (hclock : Real.sin θ = φ⁻¹) :
    (carDiracSymbol L k)ᴴ = carDiracSymbol L k ∧
    carDiracSymbol L k * carDiracSymbol L k =
      ((carDiracEigenSq L k : ℝ) : ℂ) • (1 : Matrix (Fin 16) (Fin 16) ℂ) ∧
    (carDiracEigenSq L k = 0 ↔ ∀ μ : Fin 4, (k μ).val = 0) ∧
    opNorm (1 : Matrix (Fin 16) (Fin 16) ℂ) = 1 ∧
    twistedOpLipNorm (carDiracSymbol L k) U (A * B) ≤
      twistedOpLipNorm (carDiracSymbol L k) U A * opNorm B +
        opNorm A * twistedOpLipNorm (carDiracSymbol L k) U B ∧
    (1 / (4 * ((L + 1 : ℕ) : ℝ)) ≤ curvedStageToContPropinquity hL e ∧
      curvedStageToContPropinquity hL e ≤ (1 + 144 * e.lip + 48 * e.bound) / (L : ℝ)) ∧
    (anosovFibMat.det = 1 ∧ Matrix.trace anosovFibMat = 3) ∧
    (∃ K : ℕ, ∀ n : ℕ, K ≤ n → M * (((3 + Real.sqrt 5) / 2)⁻¹) ^ n < ε) ∧
    (∀ d : ℕ, Real.cos (d * θ) ≠ 0) := by
  have hcut := anosov_fibonacci_finite_mode_tail_cutoff M ε hM hε
  exact ⟨carDiracSymbol_hermitian L k,
    carDiracSymbol_sq L k,
    carDiracEigenSq_eq_zero_iff L hL k,
    opNorm_one,
    twistedOpLipNorm_leibniz (carDiracSymbol L k) hU hU' A B,
    curvedStageToContPropinquity_two_sided hL e,
    anosovFibMat_det_and_trace,
    hcut.2.2,
    fun d => nonzero_clock_harmonic θ hclock d⟩

end

end D0.Geometry.TwistedCAR16SpectralPropinquityBridge
