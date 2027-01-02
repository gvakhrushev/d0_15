# Technical Memo: Doubled-CAR Twisted Leibniz, Anosov Finite-Mode Criterion, and Causal No-Return Localization (2026 Literature Integration)

- **Date**: `2027-01-01`
- **Epistemic Status**: `GR_closed=false` (`0/16` externally accepted obligations in `02_REGISTRY/gr_assembly/VIEW.md`).
- **Exact Finite Certificate**: `04_CERTIFICATES/vp_twisted_car_anosov_noreturn.py` (pure Python stdlib, exact `fractions.Fraction`).
- **Primary 2025–2026 References**:
  1. F. Latrémolière, *How to approximate the flat spectral triple of a quantum torus by fuzzy tori: a twisted tale*, `arXiv:2607.01681v3` (accepted in *Adv. Math.*, 2026).
  2. F. Latrémolière, *Metric Spectral Geometry of $\mathbb{Z}^d$-Crossed Products beyond Equicontinuity*, `arXiv:2610.05952v1` (Oct 2026).
  3. M. Braun & C. Sämann, *Gromov's reconstruction theorem and measured Gromov–Hausdorff convergence in Lorentzian geometry*, `arXiv:2506.10852v1` (Jun 2025).
  4. C. Ketterer, A. Metsch, A. Ohanyan & M. Zanardini, *Characterization of timelike curvature bounds via optimal transport*, `arXiv:2612.06249v1` (Dec 2026).
  5. Y. Xu, *Relational Quantum Causal Processes: Exact Models, Continuum Limits, and the Boundary of Emergent Gravity*, `arXiv:2607.26672v1` (Jul 2026).
  6. *The pseudo-Riemannian spectral zeta function density on scattering manifolds*, `arXiv:2610.05528v1` (Oct 2026).

---

## 1. Closing the Undoubled-Difference Obstruction in `NoncommutativeDiracPropinquity` (`arXiv:2607.01681v3`)

In `03_FORMALIZATION/D0/Geometry/NoncommutativeDiracPropinquity.lean`:
- Part 3 proved the noncommutative Leibniz rule in Frobenius norm $\|\cdot\|_F$, which diverges as $L^2$ on the 4-torus $(\mathbb{Z}/L\mathbb{Z})^4$.
- Part 5 introduced the abstract unitary-conjugation twisted commutator $[D, A]_\sigma = DA - \sigma(A)D$.

**Exact Resolution (Verified in `vp_twisted_car_anosov_noreturn.py`):**
On $\mathbb{Z}/L\mathbb{Z}$, the forward difference $(\partial_+ f)(x) = L(f(x+1)-f(x))$ and backward difference $(\partial_- f)(x) = L(f(x)-f(x-1))$ satisfy the exact adjointness $\partial_+^* = -\partial_-$.

1. **Self-adjoint doubled CAR Dirac operator**:
   $$D_\pm = \begin{pmatrix} 0 & \partial_+ \\ -\partial_- & 0 \end{pmatrix} \quad \text{on } \mathbb{C}^L \oplus \mathbb{C}^L, \qquad D_\pm^* = D_\pm.$$
2. **Block-diagonal shift twist**:
   $$\sigma(M_f) = \operatorname{diag}\!\left(M_{\tau_1 f},\, M_{\tau_{-1} f}\right), \qquad (\tau_{\pm 1} f)(x) = f(x \pm 1).$$
3. **Zero-remainder twisted commutator & Leibniz identity**:
   $$[D_\pm, M_f]_\sigma = D_\pm M_f - \sigma(M_f) D_\pm = \begin{pmatrix} 0 & \operatorname{diag}(\partial_+ f) \\ -\operatorname{diag}(\partial_- f) & 0 \end{pmatrix},$$
   $$[D_\pm, M_{fg}]_\sigma = [D_\pm, M_f]_\sigma M_g + \sigma(M_f) [D_\pm, M_g]_\sigma \quad \text{(exact remainder } 0\text{)}.$$
4. **Volume-independent $\ell^2$ operator norm & twist convergence**:
   $$\|[D_\pm, M_f]_\sigma\|_{\mathrm{op}} = \max_x \max\!\left(|\partial_+ f(x)|, |\partial_- f(x)|\right) \le \operatorname{Lip}(f),$$
   $$\|\sigma(M_f) - M_f\|_{\mathrm{op}} = \frac{\|[D_\pm, M_f]_\sigma\|_{\mathrm{op}}}{L} \xrightarrow{L \to \infty} 0.$$
5. **Sharp negative control**: The undoubled symmetric difference $\partial_s = \tfrac{1}{2}(\partial_+ + \partial_-)$ fails the ordinary Leibniz rule with exact nonzero defect $\frac{L}{2}\big[(f(x+1)-f(x))(g(x+1)-g(x)) - (f(x-1)-f(x))(g(x-1)-g(x))\big]$.

**Next Lean Step (requires local `lake build`)**: Add `doubledCAR_dirac_twistedComm_eq_diag` and `doubledCAR_twist_displacement_eq_div_L` to `D0/Geometry/NoncommutativeDiracPropinquity.lean` (or a new split module `D0/Geometry/DoubledCARTwistedDirac.lean`).

---

## 2. Exact Adapted Weight & Finite-Mode Tail for Anosov Fibonacci Dynamics (`arXiv:2610.05952v1`)

For the hyperbolic automorphism $A_\phi = F^2 = \begin{pmatrix} 2 & 1 \\ 1 & 1 \end{pmatrix} \in \mathrm{SL}(2, \mathbb{Z})$ with $\lambda = \phi^2 = (3+\sqrt{5})/2$ and orthogonal eigenbasis $v_+ = (\phi, 1), v_- = (1, -\phi)$:

1. **Uniform dual-lattice norm bound**: For every $n \in \mathbb{Z}$ and every $k \in \mathbb{Z}^2 \setminus \{0\}$,
   $$w(n) \frac{\|(A_\phi^T)^n k\|_2}{\|k\|_2} \le 1 \qquad \text{with } w(n) = \lambda^{-|n|} = \phi^{-2|n|}.$$
2. **Exact golden-ratio finite-mode truncation tail**: Because $1 - \lambda^{-1} = \phi^{-1}$, the discarded tail for mode cutoff $|n| > M$ obeys the exact closed form
   $$\sum_{|n| > M} \lambda^{-|n|} = \frac{2 \lambda^{-(M+1)}}{1 - \lambda^{-1}} = 2 \phi^{-(2M+1)} \xrightarrow{M \to \infty} 0.$$

This supplies the exact quantitative decay rate required by Latrémolière's finite-mode convergence criterion (`arXiv:2610.05952v1`) for crossed products of quantum 2-tori by hyperbolic $\mathrm{SL}(2,\mathbb{Z})$ actions.

---

## 3. Causal Convexity $\Rightarrow$ Phase-Space No-Return (`arXiv:2610.05528v1`)

`arXiv:2610.05528v1` shows that replacing Wick rotation in the pseudo-Riemannian spectral zeta residue formula requires only the geometric **no-return property** $R'_\chi \cap \Delta = \emptyset$ (no null bicharacteristic leaving the Hadamard cutoff region $\chi$ can return to the phase-space diagonal $\Delta$).

- **Positive control (Minkowski causal diamond)**: Once a future-directed causal curve exits $J(p,q)$ across $t + |x| > 2$, $|dx/dt| \le 1$ guarantees $t' + |x(t')| \ge t + |x(t)| > 2$ for all $t' > t$.
- **Negative control (compactified time $S^1$)**: Closed null/timelike curves hit the phase-space diagonal at period $T$, violating $R'_\chi \cap \Delta = \emptyset$ (matching D0's operational ban on hidden signal return in `FiniteClockTypeIIAndCausalAction.causallyConvex_no_return`).
- **Sharp trapping boundary (Schwarzschild null rays)**: $V_{\mathrm{eff}}(r) = (1 - 2M/r)/r^2$ has its unique global maximum $1/(27 M^2)$ at the unstable photon sphere $r = 3M$.

---

## 4. Strategic Benchmark: `arXiv:2607.26672v1` (RQCP-QG)

Xu (`arXiv:2607.26672v1`, July 2026) independently arrives at the same structural barrier as D0:
- Starting from finite operational contexts and central projections (Boolean algebra of jointly readable events), uniform strong-profile covering bounds yield a Lorentzian metric-measure subsequential limit **without assuming a manifold**.
- The exact remaining hard frontier shared by both programmes is proving that **one autonomous finite dynamics** simultaneously pins $D = 4$, the Einstein phase, and the nonlinear continuum limit.
- Together with `arXiv:2506.10852v1` (point distinction) and `arXiv:2612.06249v1` ($\mathrm{TCD}_p(K,N)$ via optimal transport), this confirms that D0's Track B synthetic Lorentzian route (`LorentzianGromovSyntheticEinstein.lean`, `LorentzianSyntheticEinsteinTensor.lean`) is mathematically stronger and lower-risk than forcing Lorentzian Regge calculus on arbitrary 4D simplicial meshes.
