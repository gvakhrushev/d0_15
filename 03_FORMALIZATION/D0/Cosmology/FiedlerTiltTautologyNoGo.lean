import Mathlib.Tactic
import D0.Cosmology.FiedlerHodgeProjection

/-!
# D0.Cosmology.FiedlerTiltTautologyNoGo

**D0-FIEDLER-TILT-TAUTOLOGY-NOGO-001 (NO-GO).**  The "exact `n_s − 1 = −1`" reading of the
Fiedler–Hodge projection (`D0-FIEDLER-HODGE-PROJECTION-001`) is *not* a spectral determination
of the scalar tilt.  Four finite facts, all exact in `ℚ`:

1. **λ-tautology.**  For a single Lorentzian mode `P(k) = m/(k² + λ)`, the tilt evaluated at
   `k² = λ` equals `−1` for **every** `λ > 0`.  The value `20` (the Fiedler eigenvalue of
   `K(9,11,13)`) is never used: the same `−1` comes out at `λ = 22, 24, 33`, at a rival scene
   `λ = 1000`, and at `λ = 1`.  So the "−1" carries **zero bits** of information about the
   scene spectrum.
2. **Kernel-weight invariance is the wrong axis.**  The overall weight `w` cancels in
   *any* log-derivative, so `fiedler_tilt_kernel_invariant` is a general fact about
   `d log P / d log k`, not about the Hodge projector.  It does not address the two axes the
   maximality no-go (`D0-CMB-CANONICAL-SMOOTHING-MAXIMALITY-NOGO-001`) actually names:
   the *relative* weights across modes and the evaluation wavenumber `k`.
3. **The freeze-out choice is still a free knob.**  Writing `k² = ρ·λ`, the single-mode tilt is
   `−2ρ/(ρ+1)`, a strictly monotone function of `ρ` covering `(−2, 0)`.  The pivot `ρ = 1`
   ("evaluate at `k² = λ₂`") is one point of a one-parameter family; nothing in present-core
   forces `ρ = 1` over `ρ = 1/2` (tilt `−2/3`) or `ρ = 1/3` (tilt `−1/2`).  So the missing
   artifact of `D0-CMB-IDS-SMOOTHING-OWNER-001` — a *forced* `(k, u)` rule — is **not** supplied.
4. **Physical reading is excluded.**  `n_s − 1 = −1` means `n_s = 0`.  Whatever the external
   comparison protocol, a scalar index of `0` is not a near-scale-invariant spectrum; the
   corpus firewall against Planck input forbids using `n_s ≈ 0.965` to *choose* the pivot, but
   that same firewall does not turn `n_s = 0` into a prediction.  It is recorded here as the
   value the tautology yields, with no claim that it is physical.

Consequence for the registry: `D0-FIEDLER-HODGE-PROJECTION-001` remains a correct
**FORMALISM** row (its theorems are true), but its status text "eliminates the smoothing
indeterminacy" is withdrawn.  Lane C of `closure_frontier.csv` stays `NO-GO`; the named missing
primitive `PRIM-FORCED-SMOOTHING-WINDOW` is still missing.

No Planck datum, no inflaton, no survey value enters this file.
-/

namespace D0.Cosmology.FiedlerTiltTautologyNoGo

open D0.Cosmology.FiedlerHodgeProjection

/-- Single-Lorentzian-mode tilt as a function of scale-squared `q = k²` and mode `λ`:
`(k/P) P'(k)` for `P = m/(k² + λ)` is `−2q/(q + λ)`, independent of `m`. -/
def modeTiltSq (q lam : ℚ) : ℚ := -2 * q / (q + lam)

/-- The corpus `fiedlerTiltSq` is the `λ = 20` specialization. -/
theorem fiedlerTiltSq_eq_modeTiltSq (q : ℚ) : fiedlerTiltSq q = modeTiltSq q 20 := by
  unfold fiedlerTiltSq modeTiltSq lambdaFiedler; rfl

/-- **(1) λ-tautology.**  Evaluating any single mode at its own scale `q = λ` gives `−1`,
for every `λ ≠ 0`.  The Fiedler value `20` plays no role. -/
theorem modeTilt_at_own_scale (lam : ℚ) (h : lam ≠ 0) : modeTiltSq lam lam = -1 := by
  unfold modeTiltSq
  have h2 : lam + lam ≠ 0 := by intro c; apply h; linarith
  field_simp
  ring

/-- The same `−1` at the other three nonzero `K(9,11,13)` modes. -/
theorem tautology_on_all_scene_modes :
    modeTiltSq 22 22 = -1 ∧ modeTiltSq 24 24 = -1 ∧ modeTiltSq 33 33 = -1 :=
  ⟨modeTilt_at_own_scale 22 (by norm_num), modeTilt_at_own_scale 24 (by norm_num),
   modeTilt_at_own_scale 33 (by norm_num)⟩

/-- The same `−1` at a rival scene value and at the trivial value `1`: the number is
scene-blind. -/
theorem tautology_on_rival_scenes :
    modeTiltSq 1000 1000 = -1 ∧ modeTiltSq 1 1 = -1 ∧ modeTiltSq (359/160) (359/160) = -1 :=
  ⟨modeTilt_at_own_scale 1000 (by norm_num), modeTilt_at_own_scale 1 (by norm_num),
   modeTilt_at_own_scale (359/160) (by norm_num)⟩

/-- **(2) weight cancellation is generic.**  For any `P = w·m/(q+λ)` the log-slope in `q`
does not see `w`.  This is stated directly in the `q`-variable so that no square root is
needed; it is exactly the content of `fiedler_tilt_kernel_invariant`, shown here to hold
for *every* `λ`, not just the Fiedler one. -/
theorem weight_cancels_generic (q lam w m : ℚ) (hw : w ≠ 0) (hm : m ≠ 0)
    (hq : q + lam ≠ 0) :
    q * (w * m * (-2) / (q + lam) ^ 2) / (w * m / (q + lam)) = modeTiltSq q lam := by
  unfold modeTiltSq
  field_simp

/-- **(3) the pivot is a free knob.**  Parametrize the evaluation scale as `q = ρ·λ`.
The single-mode tilt is `−2ρ/(ρ+1)`, which depends only on `ρ` — again not on `λ`. -/
theorem tilt_depends_only_on_pivot_ratio (rho lam : ℚ) (hl : lam ≠ 0) (hr : rho + 1 ≠ 0) :
    modeTiltSq (rho * lam) lam = -2 * rho / (rho + 1) := by
  unfold modeTiltSq
  have : rho * lam + lam = (rho + 1) * lam := by ring
  rw [this]
  field_simp

/-- Three admissible pivots give three different tilts; `ρ = 1` (the "freeze-out" rule)
is not singled out by anything in the mode data. -/
theorem pivot_is_unforced :
    modeTiltSq (1 * 20) 20 = -1 ∧
    modeTiltSq ((1/2) * 20) 20 = -2/3 ∧
    modeTiltSq ((1/3) * 20) 20 = -1/2 ∧
    (-1 : ℚ) ≠ -2/3 ∧ (-2/3 : ℚ) ≠ -1/2 := by
  refine ⟨?_, ?_, ?_, by norm_num, by norm_num⟩
  · rw [tilt_depends_only_on_pivot_ratio 1 20 (by norm_num) (by norm_num)]; norm_num
  · rw [tilt_depends_only_on_pivot_ratio (1/2) 20 (by norm_num) (by norm_num)]; norm_num
  · rw [tilt_depends_only_on_pivot_ratio (1/3) 20 (by norm_num) (by norm_num)]; norm_num

/-- The tilt in the pivot ratio is strictly monotone (hence injective) on `ρ > 0`:
every value in `(−2, 0)` is reachable by *some* pivot, so the pivot is a genuine continuous
knob, not a discrete choice among a few candidates. -/
theorem tilt_strictly_decreasing_in_pivot (r s : ℚ) (hr : 0 < r) (hs : r < s) :
    -2 * s / (s + 1) < -2 * r / (r + 1) := by
  have h1 : 0 < r + 1 := by linarith
  have h2 : 0 < s + 1 := by linarith
  rw [div_lt_div_iff₀ h2 h1]
  nlinarith

/-- **(4) the physical index the tautology yields.**  `n_s − 1 = −1` is `n_s = 0`. -/
theorem physical_index_is_zero : (-1 : ℚ) + 1 = 0 := by norm_num

/-- **D0-FIEDLER-TILT-TAUTOLOGY-NOGO-001 (NO-GO).**  The Fiedler–Hodge `−1` is
(1) independent of the mode value, (2) its weight-invariance is generic to every mode,
(3) its pivot is an unforced continuous parameter, and (4) it corresponds to `n_s = 0`.
Therefore it does **not** discharge `D0-CMB-IDS-SMOOTHING-OWNER-001`; the forced-window
primitive remains missing and lane C stays NO-GO. -/
theorem fiedler_tilt_tautology_nogo :
    (∀ lam : ℚ, lam ≠ 0 → modeTiltSq lam lam = -1) ∧
    (∀ q lam w m : ℚ, w ≠ 0 → m ≠ 0 → q + lam ≠ 0 →
      q * (w * m * (-2) / (q + lam) ^ 2) / (w * m / (q + lam)) = modeTiltSq q lam) ∧
    (∀ rho lam : ℚ, lam ≠ 0 → rho + 1 ≠ 0 →
      modeTiltSq (rho * lam) lam = -2 * rho / (rho + 1)) ∧
    (modeTiltSq ((1/2) * 20) 20 ≠ modeTiltSq (1 * 20) 20) ∧
    ((-1 : ℚ) + 1 = 0) := by
  refine ⟨modeTilt_at_own_scale, weight_cancels_generic, tilt_depends_only_on_pivot_ratio,
    ?_, physical_index_is_zero⟩
  have h := pivot_is_unforced
  rw [h.1, h.2.1]; norm_num

end D0.Cosmology.FiedlerTiltTautologyNoGo
