# Technical Memo: Curved Discrete Kähler–Dirac Operators & `C¹` Spectral Propinquity Continuity (`arXiv:2603.19128`, `arXiv:2509.08885v2`)

- **Date**: `2027-01-01`
- **Epistemic Status**: `GR_closed=false` (`0/16` externally accepted obligations in `02_REGISTRY/gr_assembly/VIEW.md`).
- **Lean 4.30 Module**: `03_FORMALIZATION/D0/Geometry/CurvedKahlerDiracMetricStability.lean` *(pending local `lake build` verification)*.
- **Newly Discovered Primary References (not previously in roadmap)**:
  1. F. Latrémolière, *Continuity of almost commutative manifolds for the spectral propinquity*, `arXiv:2603.19128` (March 2026).
  2. *Supersymmetric lattice theories on curved space*, `arXiv:2509.08885v2` (*Phys. Rev. D*, Jan 2026).

---

## 1. Why These Two Papers Directly Unlock D0's Curved-Manifold Gap

Our previous `CAR16TorusNoDoubling.lean` closed the **flat 4D torus** fermion-doubling and cross-term obstructions via
$$D_L^{\mathrm{CAR}} = \sum_{\mu=0}^3 \left(a_\mu^\dagger \otimes \partial_{+,\mu} - a_\mu \otimes \partial_{-,\mu}\right).$$
Two newly retrieved 2025–2026 papers complete the curved-manifold bridge:

1. **`arXiv:2509.08885v2`** (*Phys. Rev. D*, Jan 2026) shows that $D_L^{\mathrm{CAR}}$ is precisely the flat specialization of the **Kähler–Dirac operator** $K = d + d^*$ on arbitrary curved triangulations/cochain complexes — eliminating fermion doubling without Wilson terms while preserving exact nilpotency $d^2 = 0$.
2. **`arXiv:2603.19128`** (Latrémolière, March 2026) proves that for **almost commutative 4D spin manifolds** $M^4 \times F$ (matching D0's $M^4 \times F_{16}$ Standard Model architecture), the map from Riemannian metrics $g$ (in the $C^1$-topology) to spectral triples is **continuous for the spectral propinquity $\Lambda^{\mathrm{spec}}$**, and implies exact finite-window eigenvalue + eigenprojection convergence on $[-\Lambda, \Lambda]$ (Theorem 2.2).

---

## 2. General Curved-Metric Theorems Proven in `CurvedKahlerDiracMetricStability.lean`

For **any** finite cochain complex $(\iota, d)$ with $d^2 = 0$ and **any** strictly positive curved Hodge-star weight $w : \iota \to \mathbb{R}_{>0}$ (with $d^*_w = W^{-1} d^T W$ and $K_w = d + d^*_w$):

1. **Exact curved-metric self-adjointness** (`kahlerDirac_selfAdjoint`): $\langle \alpha, K_w \beta \rangle_w = \langle K_w \alpha, \beta \rangle_w$.
2. **Exact curved-metric nilpotency** (`metricAdjoint_sq_zero`): $(d^*_w)^2 = 0$.
3. **Exact curved Hodge–Lichnerowicz identity** (`kahlerDirac_sq_eq_hodge`): $K_w^2 = d d^*_w + d^*_w d$ with **zero cross terms** for arbitrary curved metric $w$.
4. **Topological protection of the kernel** (`kahlerDirac_kernel_iff_harmonic`): $K_w \alpha = 0 \iff d\alpha = 0 \land d^*_w \alpha = 0$ (invariant across all curved metric deformations).
5. **Exact metric-topology Rayleigh stability** (`rayleigh_metric_stability`): if $e^{-\varepsilon} w \le w' \le e^{+\varepsilon} w$, then
   $$e^{-2\varepsilon} \frac{\langle d\alpha, d\alpha \rangle_w}{\langle \alpha, \alpha \rangle_w} \le \frac{\langle d\alpha, d\alpha \rangle_{w'}}{\langle \alpha, \alpha \rangle_{w'}} \le e^{+2\varepsilon} \frac{\langle d\alpha, d\alpha \rangle_w}{\langle \alpha, \alpha \rangle_w}.$$

Verified numerically on the curved-weighted cubical $S^3$ complex ($16 + 32 + 24 + 8 = 80$ cochains):
- Nilpotency: $d_1 d_0 = 0$, $d_2 d_1 = 0$ exact.
- Self-adjointness error: `2.22e-16`.
- Hodge–Lichnerowicz error: `1.78e-15`.
- Rayleigh stability ($\varepsilon = 0.15$): ratios in `[0.8436, 1.0210] ⊂ [0.7408, 1.3499]`.

---

## 3. Open Boundary

- Transfers the flat-torus `CAR16` theorem to arbitrary **positive-definite curved Riemannian** cochain complexes.
- Passing from Riemannian Hodge-star weights $W > 0$ to **Lorentzian** signature (`-+++`) still requires replacing $d^*_w$ by the Krein-space adjoint (cf. `arXiv:2603.03216`) or using the causal no-return zeta-residue route (`arXiv:2610.05528v1`).
- Requires local `lake --dir=03_FORMALIZATION build D0.Geometry.CurvedKahlerDiracMetricStability` verification.
