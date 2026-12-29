# Assumptions Registry Stratification (`02_REGISTRY/assumptions.csv`, 31 entries)

This document partitions all 31 explicit assumptions in [`assumptions.csv`](assumptions.csv) into three disjoint classes so an external reviewer can inspect the exact axiomatic weight of the D0 core. Completeness and disjointness are verified automatically by `04_CERTIFICATES/vp_assumptions_stratification_audit.py`; the companion audit of open proof targets is in [`OPEN_PROOF_TARGETS_AUDIT.md`](OPEN_PROOF_TARGETS_AUDIT.md).

## Class Summary

| Class | Count | Nature of assumptions | Impact on the D0 mathematical core |
|---|---:|---|---|
| **M — Classical mathematics outside Mathlib 4.30** | 8 | Proved 20th-century theorems (Lindemann–Weierstrass, Mordell, Frobenius, Jones, Smith, Bellissard, Adler–Weiss, Cartan–Killing) | Safe; not physical postulates |
| **A — Continuum analytic bridges** | 7 | Continuum limit theorems to smooth manifolds and QFT (Connes, Rieffel–GHP, smooth covariances, heat trace, Lorentz macro-limit, smooth RG, Dixmier trace) | Define the boundary between the finite core and continuum GR (`GR_closed=false`) |
| **P — Physics-dictionary identifications & hypotheses** | 16 | Operational dictionaries (Tomita–Takesaki, complex QM, Verlinde, cosmological passports, legacy Hodge/Riemann/P≠NP analogies) | External to the minimal core; falsifying them does not break the core |

## Class M: Classical Mathematics Outside Mathlib 4.30 (8 entries)

1. `ASSUMP-LINDEMANN-LNPHI` — transcendence of $\ln\varphi$ (Lindemann–Weierstrass).
2. `ASSUMP-MORDELL-E8` — uniqueness of the even unimodular lattice $E_8$ of rank 8 (Mordell, 1938).
3. `ASSUMP-FROBENIUS-1877` — classification of finite-dimensional associative real division algebras (Frobenius, 1877).
4. `ASSUMP-JONES-INDEX` — subfactor index quantization below $4$: $4\cos^2(\pi/n)$ (Jones, 1983).
5. `ASSUMP-SMITH-ONE-POSITIVE` — spectral characterization of graphs with exactly one positive eigenvalue (Smith, 1970).
6. `ASSUMP-BELLISSARD-GAP-LABEL` — $K$-theoretic gap-labelling theorem for the Fibonacci Hamiltonian (Bellissard).
7. `ASSUMP-ADLER-WEISS` — Markov partitions and conjugacy of two-sided shifts of finite type (Adler–Weiss, 1967; Williams, 1973). For the golden toral map $T_\varphi$, Tracks 11/13/14/15 formally close the SFT, surjectivity, 2D Lebesgue measure zero of the boundary union, interior uniqueness, and Parry–Haar measure stationarity in `GoldenMarkovPartition.lean`, `GoldenTorusCoding.lean`, `GoldenTorusSurjectivity.lean`, and `TorusMeasureUniqueness.lean`.
8. `ASSUMP-COMPACT-LIE-KILLING-NEGATIVE` — negative semi-definiteness of the Killing form for compact Lie algebras (not required for $\mathfrak{su}(2)$ in `D0.GRClosure.Q8EYMBianchi`).

## Class A: Continuum Analytic Bridges (7 entries)

> **Track 21A Typed-Interface Hardening (`D0.GRClosure.TypedBridgeInterfaces`):** All 7 legacy `D0/Bridge/*` records were formally audited (6 are trivially inhabited by `True`; `SmoothInterpolationAssumptions` is vacuously `IsEmpty` due to auto-bound `ℤ`/`ℝ`) and replaced by 7 genuinely typed analytic interfaces (`TypedConnesSpectralTriple`, `TypedLatremolierePropinquity`, `TypedCovarianceTower`, `TypedCurvedHeatTrace`, `TypedLorentzSpinCover`, `TypedGoldenRGFlow`, `TypedDixmierBoundary`), all constructively instantiated from Tracks 11–20 with sharp negative controls (`all_seven_classA_typed_interfaces_closed`), while keeping `GR_closed=false` for general smooth 4D Lorentzian manifolds.

1. `ASSUMP-CONNES-RECONSTRUCTION` — Connes reconstruction theorem for a commutative spectral triple. The 4D torus chirality grading $\gamma_5$, exact first-order condition $[[D,a],b]=0$ on `DiffAlg4`, Frobenius regularity bound, constructive `D0.Bridge.ConnesReconstruction` witness, and second-order negative control are formalized in `ConnesSpectralTripleTorus.lean`; full curved-manifold Connes reconstruction remains open.
2. `ASSUMP-RIEFFEL-GHP` — quantum Gromov–Hausdorff–Propinquity convergence (Rieffel, 2004). Quantitative 4D torus covering reach $\le \pi/L$, Rieffel Lip-norm Leibniz inequality, and Cauchy convergence $\pi(1/L + 1/M) \to 0$ are formalized in `TorusSpectralPropinquity.lean`; the noncommutative 16-state CAR/Clifford fiber algebra $C(\mathbb{T}^4, M_{16}(\mathbb{C}))$ composite Rieffel Lip-norm Leibniz bound, exact kernel characterization, 4D grid approximation $\le L_{\rm NC}\pi/L$, and non-abelian negative control are formalized in `FiberSpectralPropinquity.lean`; and Latrémolière `QuantumBridge` reach/Cauchy bounds on curved/deformed 16-state CAR fiber bundles along $L_k=10^k$ (with degenerate-metric blow-up negative control) are formalized in `LatremoliereBridgePropinquity.lean`; general curved-manifold noncommutative spectral triple propinquity remains open.
3. `ASSUMP-SMOOTH-COVARIANCE` — existence of compatible nondegenerate covariances in the smooth limit. Discrete and functorial towers are closed via Mittag–Leffler $\lim^1 = 0$ and uniform Lorentzian limit preservation (`lorentzian_limit_det_le_neg_sq`) in `MittagLefflerCovariance.lean`, `LightLiquidFunctor.lean`, and `CoframeCovarianceTower.lean`; the smooth continuum limit remains open.
4. `ASSUMP-SMOOTH-HEATTRACE` — heat-trace convergence, 4D Weyl asymptotics, and Lorentzian signature. Nonlinear 4D curved Kantorovich closure and multi-chart Lorentzian atlas gluing are formalized in `NonlinearCurved4DGR.lean`; coupled dynamic 4D FLRW Einstein–Friedmann perfect-fluid cosmology ($\dot\rho+3H(\rho+p)=0$, Raychaudhuri acceleration dichotomy $w<-1/3$, exact radiation/matter power-law eras), spatially inhomogeneous static spherically symmetric 4D Lorentzian radial Bianchi/TOV identity, exact 4D Schwarzschild vacuum ($G^\mu_\nu=0$, $K=48M^2/r^6>0$), and coupled 4D Reissner–Nordström Einstein–Maxwell electrovacuum ($G^\mu_\nu=T^\mu_\nu$, $T^\mu_\mu=0$, $\nabla^\mu T_{\mu\nu}=0$, $R=0$, $K>0$) are formalized in `EinsteinFriedmannCosmology.lean`, `InhomogeneousLorentzianBianchi.lean`, and `EinsteinMaxwellCoupling.lean`; 4D torus heat-trace factorization, 16-state CAR zero-mode persistence (vs. 0 negative control), unique $D=4$ Weyl scaling, finite truncation tail domination, and constructive `HeatTraceWeylAssumptions` instantiation are formalized in `HeatTraceWeylAsymptotics.lean`; and the exact curved round 4-sphere $S^4_r$ Dirac heat-trace Seeley–DeWitt coefficients $a_2(S^4_r) = -\frac{32\pi^2}{3} r^2 = -\frac{1}{3} R(S^4_r)\mathrm{Vol}(S^4_r) \ne 0$ and $a_4(S^4_r) = \frac{88\pi^2}{45} = \frac{11}{360}\cdot 32\pi^2\chi(S^4_r)$ (via 3rd- and 5th-order Euler–Maclaurin Peano bounds, with flat-limit negative control $a_2/\mathrm{Vol} = -4/r^2 \to 0$) tied to 4D Gilkey–Vassilevich curvature invariants, Chern–Gauss–Bonnet $\chi(S^4_r)=2$, Yang–Mills $+\frac{1}{12}F^2$ gauge curvature, unique $D=4$ conformal scale invariance, plus the almost-commutative $S^4_r \times F_{16}$ spectral action decomposition ($a_0^{\mathrm{tot}} = 64\,\mathrm{Vol}(S^4_r)$, $a_2^{\mathrm{tot}} = 16\,a_2(S^4_r) - a_0(S^4_r)\,\mathrm{Tr}(D_F^2)$, $a_4^{\mathrm{tot}} = 16\,a_4(S^4_r) - a_2(S^4_r)\,\mathrm{Tr}(D_F^2) + \frac{1}{2}a_0(S^4_r)\,\mathrm{Tr}(D_F^4)$, flat-limit Higgs-vs-gravity separation, and Chamseddine–Connes Mexican-hat Higgs potential dichotomy) are formalized in `SeeleyDeWittCurvature.lean`, `CurvedSpectralAction.lean`, `CurvedSpectralActionA4.lean`, and `SpectralActionGaugeCurvature.lean`; general inhomogeneous curved-manifold Seeley–DeWitt heat-kernel expansions remain open.
5. `ASSUMP-LORENTZ-MACRO` — macroscopic limit and integration of the Clifford algebra to the spin cover. The algebraic-Lie core $\mathrm{Cl}(1,3)$ and the exact 2-to-1 orthochronous double cover $\mathrm{SL}(2,\mathbb{C}) \xrightarrow{2:1} \mathrm{SO}^+(1,3)$ with kernel $\{\pm I\}$ are formalized in `CliffordSpinLorentz.lean`; global spin structure on a curved macroscopic manifold remains open.
6. `ASSUMP-RG-SMOOTH-INTERP` — smooth interpolation of the discrete golden RG law into a continuous $\beta$-function. Multiplicative semigroup uniqueness and the sharp periodic-aliasing no-go `A sin(2πs)` are formalized in `GoldenRGFlow.lean`; physical selection of an analytic interpolant remains open.
7. `ASSUMP-DIXMIER-TRACE` — Dixmier-trace identification for the residue $\Delta_\alpha$ (structurally bounded by the Track 7B dichotomy and `r5_v7_fiber_scale_invariance` / `r5_v7_selection_nogo` in `R5CliffordFockDichotomy.lean`).

## Class P: Physics-Dictionary Identifications & External Hypotheses (16 entries)

1. `ASSUMP-HURWITZ-GOLDEN` — extension of period comparison across all irrational numbers.
2. `ASSUMP-HST-EXTERNAL` — external comparison of the Markov archive with a standard Gaussian (Hua–Song–Tudose).
3. `ASSUMP-TOMITA-TAKESAKI` — identification of discrete D0 evolution with the Tomita–Takesaki modular flow.
4. `ASSUMP-COMPLEX-QM` — transfer of the real-QM network no-go (Renou et al.) to D0 composition.
5. `ASSUMP-M1-INFO-RECONSTRUCTION` — realization of the 5 Masanes–Müller postulates on M1 carriers.
6. `ASSUMP-VERLINDE-ENTROPIC` — Verlinde entropic gravity as a dark-sector dictionary.
7. `ASSUMP-WILSON-LATTICE-1974` — exclusivity of finite lattices as a physical postulate.
8. `ASSUMP-HODGE-ALGEBRAIC-FORCING` — external selection of an algebraic cycle in the legacy Hodge analogy.
9. `ASSUMP-PACKAGING-REFLECTION-SYMMETRY` — spectral interpretation of the $\sigma \mapsto 1 - \sigma$ fixed point for the critical line.
10. `ASSUMP-GLOBAL-LYAPUNOV-POTENTIAL` — construction of a global Lyapunov potential for complexity navigation.
11. `ASSUMP-KERNEL-CHARGE-LOCALIZATION` — fixing 6 rational states in the $(Y, B-L)$ plane for hypercharge (`BOOK_04`, frozen).
12. `ASSUMP-CLASS-RECORD-IS-ADDRESSABLE` — unique address selection on the orbital average (9th slot).
13. `ASSUMP-PREREGISTERED-SELF-RETURN-FREQUENCY-REPRESENTATION` — laboratory redshift passport (`BOOK_08`, frozen).
14. `ASSUMP-CONSTANT-RATE-FLRW-REDSHIFT-DRIFT` — identification of redshift drift with FLRW (`BOOK_08`, frozen).
15. `ASSUMP-MEASURED-DARK-RESPONSE-REPRESENTATION` — identification of the dynamic archive with observed dark response (`BOOK_08`, frozen).
16. `ASSUMP-LOCAL-RAYCHAUDHURI-REPRESENTATION` — local identification of capacity pressure with the Raychaudhuri equation (`BOOK_08`, frozen).
