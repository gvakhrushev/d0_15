# Lorentzian Krein Feynman Resolvent (`arXiv:2610.05528v1`) and Root-Leaf Audit (`verification_core`, `probe_law`)

**Date:** 2027-01-01  
**Branch:** `pr/wave6-resonance-mobius-lean-kernel`  
**Epistemic status:** `GR_closed=false` (`0/16` externally accepted obligations; `review_policy: external`, `scientific_promotion: false`). New Lean module pending local `lake build` verification.

## 1. New Lean 4.30 Module: `D0/Geometry/LorentzianFeynmanResolvent.lean`

Extends `D0.Geometry.LorentzianKreinKahlerDirac` (`5f2bffa15`) directly to the Wick-rotation-free **Feynman resolvent** framework of Ashkan Sadat Kyaee (`arXiv:2610.05528v1`, Oct 4, 2026, *The pseudo-Riemannian spectral zeta function density on scattering manifolds*, Theorems 1.1, 1.3, 3.6, 3.26, and 4.8).

### Proved Theorems (Pending Local `lake build`)
1. **Sesquilinear Krein Resolvent Symmetry & Optical Identity (arbitrary curved indefinite `η : ι → ℝ`, `∀ i, η i ≠ 0`)**:
   - `kreinAdjC_mul`: `(A * B)♯_η = B♯_η * A♯_η`.
   - `krein_resolvent_adjoint`: for `P♯_η = P` and two-sided inverse `G` of `P - z I`, `G♯_η` is a two-sided inverse of `P - z̄ I`.
   - `krein_optical_identity`: for `z = iε` (`ε : ℝ`), `G - G♯_η = 2iε (G♯_η G)`.
   - **Key geometric observation (verified numerically on the curved indefinite tetrahedron, 14 cochains)**: `P = K_η²` is Krein self-adjoint (not Hermitian) and exhibits genuinely **complex eigenvalues** (`min/max Re = -1.696 / 1.430`, `max |Im| = 3.12`), yet the Krein adjointness (`err = 1.93e-14`), optical identity (`err = 3.97e-14`), and resolvent inverse (`err = 1.05e-14`) all hold to machine precision. This explains on a concrete finite model why Kyaee's Theorem 3.6 deforms the complex-power contour `γ_ε = γ̃_ε + iε` around isolated non-real spectrum inside `{|Im λ| ≤ R}` rather than assuming `σ(P) ⊂ ℝ`.
2. **4D Discrete Torus Feynman Propagator (`□_L(k) - iε`)**:
   - `feynmanProp_denom_ne_zero`: invertible for all `ε > 0`, including on exact light-cone null modes.
   - `feynmanProp_im_eq_poisson` & `feynmanProp_im_pos`: `Im((□_L(k) - iε)⁻¹) = ε / (□_L(k)² + ε²) > 0`.
   - `feynmanProp_normSq_le` & `feynmanProp_null_cone_normSq`: uniform bound `|·|² ≤ ε⁻²` on all of `(Fin L)⁴`, with exact saturation `= ε⁻²` on light-cone null modes (`k₀ = k₁, k₂ = k₃ = 0`). Numerically checked at `L=4` (`256` modes, `28` null modes including `k=0`, `max|Feynman| = 4.000000 = 1/0.25`, `min Im = 6.78e-06`).
3. **Exact Finite-`ε` Einstein–Hilbert Separation (`n = 4, κ = 1, k = 1`)**:
   - From Kyaee Theorem 3.26, at `α₁ = 4/2 - 1 = 1` and `κ = 1`:
     `res_{α=1}(P - iε)^{-α} = (i / (16 π²)) (i ε u₀ + u₁)`.
   - `kyaee_4d_lorentz_residue_im_exact`: proves identically **for all `ε : ℝ`** that `Im(res_{α=1}) = u₁ / (16 π²)` (completely independent of `ε`) and `Re(res_{α=1}) = -ε u₀ / (16 π²)` (the cosmological divergence `u₀` is purely real and cancels identically in `Im`).
   - `kyaee_4d_dirac_eh_coeff`: for `u₁ = rk(E) R_g / 12` (Theorem 4.8, `tr_E(F^E) = 0`), yields `Im(res_{α=1} tr_E((-D̸² - iε)^{-α})) = rk(E) R_g / (192 π²)` **at every finite `ε > 0`**.

---

## 2. Hostile Referee Audit of the Two Zero-Dependency `gr_assembly` Leaf Obligations

Per `python3 -B tools/gr_assembly.py finish`, `progress` is `0/16` with `frontier` containing two `next: review` zero-dependency leaves (`verification_core`, `probe_law`) and one blocked bind (`constitutive`, missing `verification_core`).

### 2.1 `verification_core` (`lean-verification-core-to-foundation`)
- **Primary Lean files**: `03_FORMALIZATION/D0/Foundation/VerificationCore.lean` and `03_FORMALIZATION/D0/Foundation/TheoryTransfer.lean`.
- **What is genuinely proved (zero GR premise)**:
  - `FutureExecution.futureClassEquivEmpirical`: exact bijection between `F.FutureClass` and `EmpiricalState F.futureEmpiricalTheory`.
  - `verification_core`: composes `FunctionalTuple E.protocol`, `¬ CatalogueOutsourced E.protocol`, record kernel = complete future-profile equality (`representedRecord_eq_iff`), all-word execution commutation (`representedRun_state`), and catalogue-independent comparison (`representedComparison_iff`).
  - `SigmaWitness.coded_verification_core`: realizes Book 01 `dmin`, `archiveCode`, `historyFrame`, and computable `query`.
  - `TheoryTransfer.Interpretation`: derives all-word commutation, common-sector faithfulness, and semantic assertion transport; explicitly proves via counterexample (`extra_native_test_prevents_coverage`) that extra native tests break full-native coverage without a `NativeContextCoverage` witness.
- **Exact hypothesis boundary for external review**:
  - `execution_interface`, `verification_representation`, `coded_representation` are explicit **inputs**, not inferred from raw M1. In particular, `finiteSigmaWitness` uses a noncomputable `Fintype.equivFin` enumeration on finite carriers; it does **not** supply a computable encoder for arbitrary infinite raw physical states.
- **Audit verdict**: **Technically ready for external review as a generic conditional kernel theorem.** It does not overclaim physical admission or GR.

### 2.2 `probe_law` (`endpoint-probe-to-geometric-law`)
- **Primary source**: `02_REGISTRY/gr_assembly/sources/finite_probe_completion.md` (Draft PR #310 intake).
- **What is proved analytically (NOT in Lean)**:
  - On a fixed smooth periodic oriented time-oriented nondegenerate metric `g` on `𝕋⁴` with pencil `g_s = g + sV`, explicit LC preparations `B_h(s) = h ω_LC[g_s]` inhabit `P_h(g_s; R, M) = {A : ‖A‖_∞ ≤ Rh, ‖E_K(g_s, exp A)‖_∞ ≤ Mh²}`.
  - Centered finite action contrast `T_{h,ε} = (I_h(g_{+ε}, A_+) - I_h(g_{-ε}, A_-)) / (2ε)` satisfies `|T_{h,ε} - DI(g)[V]| ≤ C (h/ε + ε²)`, hence `O(h^{2/3})` at `ε = h^{1/3}`, uniformly over **all** unrestricted central states `L_h(g)` and rough endpoint pairs in `P_h(g_{±ε}; R, M)`.
  - Fixed-width exact example (eq. 32) achieves `T_h = π²/625 + O(h)` on the affine coframe warp path; conformal forward-source bridge (eq. 50–51) recovers the scalar trace of the retained root's original `Ξ`.
- **Exact gap / honest boundary for external review**:
  1. **Zero Lean formalization**: all estimates in `finite_probe_completion.md` are analytic prose proofs (explicitly stated in §7: *"No claim is made that the numerical gravitational operator or the present estimates have been formalized in those generic Lean modules"*).
  2. **Coarser than raw `Ξ`**: does **not** prove `h⁻² ‖Ξ(K) - Ξ(K^sm)‖_{owner,1} → 0` for exact joint roots with a fixed source (the fixed cosine-source incompatibility remains open, §9 & §15).
  3. **No full `h^{2/3}` uniformity under shrinking localization**: constants `C_m` depend on each bump scale `ρ_m` (§8).
  4. **Native physical Role/action-gate identification still missing**: §14 explicitly notes the weighted archive realization has not been identified with the physical Role-field gate, action, and calibration.
- **Audit verdict**: **Analytically scoped and honest, but requires external mathematical referee review** of the rough-field Taylor bounds (eqs. 14–16), global Riemann sum (eqs. 18–20), and all-solder recurrence (eqs. 10–13) — and **must not** be conflated with closing `raw_response_terminal` or `positive_gr`.

## 3. Recommended Local Verification & Push
```sh
cd /Users/grigorijvahrusev/Downloads/d0_15 && \
lake --dir=03_FORMALIZATION build D0.Geometry.CAR16TorusNoDoubling D0.Geometry.CurvedKahlerDiracMetricStability D0.Geometry.LorentzianKreinKahlerDirac D0.Geometry.LorentzianFeynmanResolvent && \
git push origin pr/wave6-resonance-mobius-lean-kernel
```
