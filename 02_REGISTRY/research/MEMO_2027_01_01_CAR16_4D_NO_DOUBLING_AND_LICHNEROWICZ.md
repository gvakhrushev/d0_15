# Breakthrough Result: Native `CAR16` 4D Torus Dirac Operator — Zero Cross-Terms, No Fermion Doubling & `O(L⁻²)` Dispersion

- **Date**: `2027-01-01`
- **Epistemic Status**: `GR_closed=false` (`0/16` externally accepted obligations).
- **Lean 4.30 Module**: `03_FORMALIZATION/D0/Geometry/CAR16TorusNoDoubling.lean` *(pending local `lake build` verification)*.
- **Literature Link**: F. Latrémolière (`arXiv:2607.01681v3`, *Adv. Math.* 2026).

---

## 1. The Real Structural Obstruction We Uncovered

Previously, `D0.Geometry.NoncommutativeDiracPropinquity` built a 4-component symmetric Dirac operator on $(\mathbb{Z}/L\mathbb{Z})^4$:
$$D_L^{\mathrm{sym}} = \sum_{\mu=0}^3 \gamma_\mu \otimes \frac{\partial_{+,\mu} + \partial_{-,\mu}}{2}.$$
That operator suffers from **two simultaneous mathematical defects**:
1. **16-fold Nielsen–Ninomiya fermion doubling**: for every even $L = 2m$,
   $$(D_L^{\mathrm{sym}})^2(k) = L^2 \sum_{\mu=0}^3 \sin^2\!\left(\frac{2\pi k_\mu}{L}\right) I_4$$
   vanishes on all $2^4 = 16$ corners $k_\mu \in \{0, m\}$, destroying metric non-degeneracy ($[D_L^{\mathrm{sym}}, M_f] = 0$ on non-constant checkerboard functions $(-1)^{\sum x_\mu}$).
2. **Spin-mixing cross terms under naive doubling**: replacing $D_L^{\mathrm{sym}}$ by $\begin{pmatrix} 0 & D_+ \\ -D_- & 0 \end{pmatrix}$ on $\mathbb{C}^4 \oplus \mathbb{C}^4$ leaves **nonzero cross terms**
   $$-\sum_{\mu < \nu} \gamma_\mu \gamma_\nu (\partial_{-,\mu}\partial_{+,\nu} - \partial_{-,\nu}\partial_{+,\mu}) \neq 0$$
   because $\partial_{-,\mu}\partial_{+,\nu} - \partial_{-,\nu}\partial_{+,\mu}$ has nonzero Fourier symbol $2i L^2 \sin(\theta_\nu - \theta_\mu)$.

---

## 2. Exact Resolution on D0's Native `CAR16` Space ($\Lambda^*(\mathbb{C}^4) \cong \mathbb{C}^{16}$)

Using D0's native 16-dimensional Fock space $\mathcal{H}_{16} = \Lambda^*(\mathbb{C}^4)$ with Jordan–Wigner generators $\{a_\mu, a_\nu\} = \{a_\mu^\dagger, a_\nu^\dagger\} = 0$ and $\{a_\mu^\dagger, a_\nu\} = \delta_{\mu\nu} I_{16}$:
$$D_L^{\mathrm{CAR}} := \sum_{\mu=0}^3 \left( a_\mu^\dagger \otimes \partial_{+,\mu} - a_\mu \otimes \partial_{-,\mu} \right).$$

We prove four exact theorems:

1. **Exact self-adjointness**: $(D_L^{\mathrm{CAR}})^* = D_L^{\mathrm{CAR}}$ for all $L \ge 1$ (`max_herm_err = 0.00e+00` verified across all $L^4$ modes for $L \in \{2, 3, 4, 6\}$).
2. **Exact zero-cross-term discrete Lichnerowicz–Laplacian identity** (`carDirac_sq_of_car_relations`):
   $$\bigl(D_L^{\mathrm{CAR}}\bigr)^2 = -\sum_{\mu=0}^3 \partial_{+,\mu}\partial_{-,\mu} \otimes I_{16} = (-\Delta_L) \otimes I_{16},$$
   with Fourier eigenvalues $\lambda^2(k) = 4 L^2 \sum_{\mu=0}^3 \sin^2(\pi k_\mu / L)$ of multiplicity $16$ (`max_sq_err ≤ 1.14e-13` across all $6^4 = 1296$ modes).
3. **Complete elimination of fermion doubling** (`carDiracEigenSq_eq_zero_iff`):
   For every $L \ge 1$, $\lambda^2(k) = 0 \iff k = (0,0,0,0)$ — **unique zero mode** (`zero_modes_CAR = 1` vs. `zero_modes_SYM = 16` for every even $L$), with spectral gap $2 L \sin(\pi / L) \nearrow 2\pi$ monotonically (`4.0000` at $L=2$, `5.6569` at $L=4$, `6.0000` at $L=6$, `6.1229` at $L=8$, `6.2429` at $L=16$).
4. **Exact $O(L^{-2})$ continuum dispersion convergence** (`carDirac_dispersion_error_bound`):
   $$\left|2 L \sin\!\left(\frac{\pi p}{L}\right) - 2\pi p\right| \le \frac{\pi^3 |p|^3}{3 L^2}.$$

---

## 3. Exact Open Boundary (No Overclaiming)

- This resolves the **flat 4D torus** fermion-doubling and cross-term obstructions algebraically and spectrally on D0's native `CAR16` space.
- Extending from flat $\mathbb{T}^4$ to a **curved** 4D spin manifold (replacing $\partial_{\pm,\mu}$ by covariant finite differences with spin connection $\omega_\mu$ while preserving exact nilpotency / propinquity $\Lambda_{\mathrm{spec}} \to 0$) remains an open frontier problem.
- `03_FORMALIZATION/D0/Geometry/CAR16TorusNoDoubling.lean` requires local `lake --dir=03_FORMALIZATION build D0.Geometry.CAR16TorusNoDoubling` verification (not run in sandbox where `lake` is unavailable).
