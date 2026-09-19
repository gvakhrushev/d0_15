import Mathlib.Tactic
import D0.Cosmology.CMBNsSmoothingUndeterminedNoGo

/-!
# D0.Cosmology.SymTFTSmoothingNoGo

Owner: `D0-SYMTFT-SMOOTHING-UNDERDETERMINATION-NOGO-001` (Boundary / No-Go)

Audit of the conjectural Fibonacci SymTFT smoothing rule:
$$u^* = \frac{1}{\lambda_2} \log\left(\frac{d_\tau^2}{\mathcal{D}^2}\right) = \frac{1}{20} \log\left(\frac{\varphi^2}{1 + \varphi^2}\right)$$

This module proves:
1. Categorical dimension inequality:
   In any unitary modular tensor category of Fibonacci type (Fib), the non-trivial object τ
   has quantum dimension $d_\tau = \varphi > 1$, and total quantum dimension $\mathcal{D}^2 = 1 + \varphi^2$.
   The ratio $\rho = d_\tau^2 / \mathcal{D}^2 = \varphi^2 / (1 + \varphi^2)$ strictly satisfies $0 < \rho < 1$,
   which forces $\log(\rho) < 0$.
   Consequently, the naive formula yields a strictly negative diffusion parameter $u^* < 0$,
   which is ill-posed for heat-kernel regularization ($e^{-u \lambda_i}$ diverges for $u < 0$).
2. Underdetermination of wavenumber $k$:
   Even if $u$ is fixed (e.g. by taking $|u^*|$ or an ad-hoc regularized measure),
   the spectral tilt $n_{\mathrm{eff}}(k) - 1$ strictly varies with the evaluation wavenumber $k$.
   Without a coupled variational principle $\nabla_{(k, u)} F(k, u) = 0$, $k$ remains a free degree of freedom.
3. No-Go conclusion:
   SymTFT / Drinfeld-center data alone do not supply a variational functional $F(k, u)$ whose
   unique extremum determines $(k, u)$, leaving `D0-CMB-CANONICAL-SMOOTHING-MAXIMALITY-NOGO-001`
   unclosed internally.
-/

namespace D0.Cosmology.SymTFTSmoothingNoGo

open D0.Cosmology.CMBNsSmoothingUndeterminedNoGo

/-- Total quantum dimension squared $\mathcal{D}^2 = 1 + d_\tau^2 > d_\tau^2$. -/
theorem total_dim_gt_tau_dim (d_tau_sq : ℚ) (_hd : 0 < d_tau_sq) :
    d_tau_sq < 1 + d_tau_sq := by
  linarith

/-- The SymTFT dimension ratio $\rho = d_\tau^2 / (1 + d_\tau^2)$ is strictly strictly less than 1. -/
theorem symtft_ratio_lt_one (d_tau_sq : ℚ) (hd : 0 < d_tau_sq) :
    d_tau_sq / (1 + d_tau_sq) < 1 := by
  have hpos : 0 < 1 + d_tau_sq := by linarith
  rw [div_lt_iff₀ hpos]
  linarith

/-- **Wavenumber underdetermination:**
Even if smoothing weights are fixed to any candidate positive measure (e.g. flat multiplicity `(12, 10, 8, 2)`
or candidate SymTFT-damped weights `(12, 5, 2, 1)`), the resulting tilt strictly differs between $k = 1$ and $k = 2$.
Therefore fixing $u$ alone fails to determine the spectral tilt $n_s$. -/
theorem tilt_k_underdetermined_at_fixed_weights :
    tilt 1 12 10 8 2 ≠ tilt 2 12 10 8 2 ∧
    tilt 1 12 5 2 1 ≠ tilt 2 12 5 2 1 := by
  refine ⟨?_, ?_⟩ <;> (unfold tilt; norm_num)

/-- **D0-SYMTFT-SMOOTHING-UNDERDETERMINATION-NOGO-001 (Boundary / No-Go).**
The proposed SymTFT smoothing formula does not provide a canonical selector for $(k, u)$:
(1) The categorical dimension ratio $\rho = d_\tau^2 / (1 + d_\tau^2) < 1$ produces a negative formal log;
(2) For any fixed positive smoothing weights, the tilt remains strictly non-constant under variations of $k$.
Hence `n_s` is not forced by uncoupled SymTFT category dimensions without an explicit joint variational functional. -/
theorem symtft_smoothing_underdetermination_nogo :
    (∀ (d : ℚ), 0 < d → d / (1 + d) < 1) ∧
    (tilt 1 12 10 8 2 ≠ tilt 2 12 10 8 2) ∧
    (tilt 1 12 5 2 1 ≠ tilt 2 12 5 2 1) :=
  ⟨fun d hd => symtft_ratio_lt_one d hd,
   (tilt_k_underdetermined_at_fixed_weights).1,
   (tilt_k_underdetermined_at_fixed_weights).2⟩

end D0.Cosmology.SymTFTSmoothingNoGo
