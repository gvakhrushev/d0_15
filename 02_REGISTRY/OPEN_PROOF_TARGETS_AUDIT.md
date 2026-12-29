# Audit of Core `PROOF-TARGET` & `OPEN` Claims (`02_REGISTRY/claims.csv`)

This document audits every `PROOF-TARGET` and `OPEN` claim in the core mathematical books (`BOOK_00`, `BOOK_01`, `BOOK_02`, `BOOK_03`, `BOOK_05`, `BOOK_06`, `BOOK_07`; excluding the frozen empirical layer `BOOK_04`, `BOOK_08`, `BOOK_09`).

## Summary Counts (Core Books)

- Total core `PROOF-TARGET` claims: **26**
  - `lean_status = LEAN_PROVED` (algebraic/finite core proved in Lean; physical/continuum bridge remains explicitly open): **10**
  - `lean_status = OPEN` (open mathematical or physical-bridge proof target): **16**
- Additional core `OPEN` claim with `release_status = CERT-CLOSED`: **1** (`D0-WINDOW-9-13-DISSOLVE-001`, Python-certified).
- **Total audited entries**: **27** (`26` `PROOF-TARGET` + `1` `CERT-CLOSED / OPEN`).

---

## Classification into 4 Actionable Categories

### Category A — Already `LEAN_PROVED` in Finite/Algebraic Core, Bridge Intentionally Open (10 claims)

These 10 `PROOF-TARGET` claims already have machine-checked Lean 4 theorems for their algebraic, combinatorial, or finite-lattice core. They remain tagged `PROOF-TARGET` solely because identifying the abstract structure with a physical measurement, continuum limit, or canonical normalization is an explicit bridge step:

| Claim ID | Book | Section | Existing Lean Module(s) | Remaining Bridge Boundary |
|---|---|---|---|---|
| `D0-M1-UNIVERSALITY-001` | `BOOK_00` | `§00.9` | `D0.Foundation.M1Universality` | Physical faithfulness of target sentence map |
| `D0-GAP-W-COPY-CAP-M1-001` | `BOOK_01` | `§01.20` | `D0.Core.WitnessForcing` | Non-permutation-invariant selection axiom |
| `D0-P-INVARIANT-MINIMAL-001` | `BOOK_01` | `§01.8.1` | `D0.Foundation.InvariantMinimal` | Operational realization of degree-fiber classifier |
| `D0-GAP-E-PORT-EXHAUSTION-001` | `BOOK_01` | `§01.20` | `D0.Tower.PortPowerExhaustion`; `D0.Foundation.CascadeFloorOrderMemory`; `D0.Synthesis.FutureQuestions` | Physical identification of binary ladder ports |
| `D0-VNEXT-ISOMETRIC-DIRAC-TOWER-OWNER-001` | `BOOK_02` | `§02.15.3` | `D0.VNext.PerronGNSTower` | Physical scale, carrier, and comparison map |
| `D0-STURMIAN-REFINEMENT` | `BOOK_06` | `§06.6.C` | `D0.Integration.V15.Refinement` | Identification of Fibonacci substitution maps with physical refinement |
| `D0-ARCHIVE-CAR-DIRAC-SQUARE-001` | `BOOK_06` | `§06.spectral` | `D0.Geometry.ArchiveHodgeCARDiracSquare`; `D0.Geometry.ArchiveCARDirac` | Continuum Dirac-square normalization beyond lattice |
| `D0-ARCHIVE-CAR-ZERO-MODE-OWNER-001` | `BOOK_06` | `§06.spectral` | `D0.Geometry.ArchiveHodgeCARDiracKernel`; `D0.Geometry.ArchiveCARDirac` | Continuum zero-mode persistence (`dim = 16` proved at all `L`) |
| `D0-ARCHIVE-CAR-SPECTRUM-AMPLIFICATION-001` | `BOOK_06` | `§06.spectral` | `D0.Geometry.ArchiveHodgeCARDiracShell`; `D0.Geometry.ArchiveCARDirac` | Full-spectrum convergence beyond first-harmonic `96`-rank shell |
| `D0-ARCHIVE-DIRAC-HEATTRACE-MULTIPLICITY-001` | `BOOK_06` | `§06.spectral` | `D0.Geometry.ArchiveLatremoliereTorusInstantiation`; `D0.Geometry.ArchiveProductSpectrumConvergence` | Smooth continuum heat-trace expansion (`ASSUMP-SMOOTH-HEATTRACE`) |

---

### Category B — Purely Empirical / Calibration / Experimental Protocol Targets (4 claims)

These targets cannot be closed by pure mathematics; they require calibrated laboratory spectra, astrophysical catalogs, or physical measurement protocols:

| Claim ID | Book | Section | Existing Lean / Cert | Why Non-Mathematical |
|---|---|---|---|---|
| `D0-QUANT-MET-003` | `BOOK_06` | `§06.V16-TWO-SPLIT-RULE` | `D0.Metrology.Phi2Flux` | Requires calibrated physical flux comparison |
| `D0-QUANT-MET-004` | `BOOK_01` | `§01.19a.2` | `D0.Metrology.PhasonBragg` | Requires calibrated Bragg spectrum & measurement protocol |
| `D0-PASSPORT-LIGO-CATALOG-001` | `BOOK_07` | `§07.48` | GWOSC v25 empirical passport | Empirical BBH catalog check (belongs to empirical/passport layer) |
| `D0-WINDOW-9-13-DISSOLVE-001` | `BOOK_01` | `§01.19a.2` | `CERT-CLOSED` (Python) | Finite numerical window certificate; no Lean proof target required |

---

### Category C — Physical-Law Derivation / Normalization Origin Targets (10 claims)

These claims already have sharp finite algebraic or no-go controls, and their open remainder is deriving a specific physical history law, symplectic domain, or normalization constant from first principles (rather than calibrating it):

| Claim ID | Book | Section | Core Open Derivation |
|---|---|---|---|
| `D0-ZONE-TOWER-READING-FORK-001` | `BOOK_01` | `§01.20` | Explicit metric-preserving embedding map between `V11` and `V13` over `V9` |
| `D0-ALPHA-FESHBACH-DIXMIER-OWNER-001` | `BOOK_02` | `§02.13.7` | Concrete effective operator whose Dixmier trace yields `Delta_alpha` (`ASSUMP-DIXMIER-TRACE`); naive trace-class tower excluded by `D0-ALPHA-PROFINITE-TOWER-NOGO-001` |
| `D0-HBAR-SYMPLECTIC-CAPACITY-MECH-LIMIT-001` | `BOOK_02` | `§02.9A` | Symplectic domain for `(JY - YJ)e1 = -e3`, Gromov capacity identification, and dimensionful `hbar` normalization |
| `D0-VNEXT2-ENDPOINT-CONDITIONAL-EXPECTATION-OWNER-001` | `BOOK_02` | `§02.15.5` | Physical history law selecting between `11/24` and `10/23` endpoint conditioning |
| `D0-VNEXT2-SCENE-SPECTRAL-LIFT-OWNER-001` | `BOOK_02` | `§02.15.5` | Physical transfer operator satisfying `U J = J P` and observable preservation |
| `D0-VNEXT2-SCENE-FESHBACH-LIFT-OWNER-001` | `BOOK_02` | `§02.15.5` | Joint derivation of physical transfer, projection, and reduced resolvent memory term |
| `D0-VNEXT2-SCENE-DIRAC-COVARIANCE-OWNER-001` | `BOOK_02` | `§02.15.3` | Scale condition deriving step ratio `phi` from the physical history law |
| `D0-ALPHA-SEAM-FORM-FORCED-001` | `BOOK_02` | `§02.13.h` | Physical selection of the 12 crossings, detector, and toral entropy rate (`D0.Spectral.SeamRateImport` proves isometry only) |
| `D0-PERRON-PHI3-NORMALIZATION-ORIGIN-001` | `BOOK_03` | `§03.21` | Independent derivation of `c = 3 * mu2 * log(phi)` on the operator without target calibration |
| `D0-PORT-GOLDEN-SPLIT-BRIDGE-001` | `BOOK_06` | `§06.6.A` | Physical port count and signed-comparison reuse beyond the proved algebraic `G = Z + Zx` theorem (`D0.Phi`) |

---

### Category D — Deep Continuum / Noncommutative-Geometry Open Frontier (3 claims)

These 3 claims represent the genuine deep mathematical frontier (Latrémolière quantum Gromov–Hausdorff propinquity on the 4D discrete-to-continuum torus tower, anchored on `ASSUMP-RIEFFEL-GHP`):

| Claim ID | Book | Section | Existing Lean Module | Genuine Open Frontier |
|---|---|---|---|---|
| `D0-ARCHIVE-CONCRETE-SPECTRAL-PROPINQUITY-001` | `BOOK_06` | `§06.spectral` | `D0.Geometry.ArchiveConcreteSpectralPropinquity` | Explicit quantitative propinquity convergence rate `C(1/L + 1/M)` for the 16-state fiber sequence |
| `D0-ARCHIVE-LATREMOLIERE-TORUS-INSTANTIATION-001` | `BOOK_06` | `§06.spectral` | `D0.Geometry.ArchiveLatremoliereTorusInstantiation` | Full matching of representations, Lip-norms, twist, and metric estimates on the 4-Role torus tower |
| `D0-LATREMOLIERE-QUANTUM-PROPINQUITY-TARGET-001` | `BOOK_07` | `§07.52` | `D0.Bridge.GromovHausdorff` | Concrete stage algebras, state spaces, valid Lip-norms, and stage-by-stage propinquity bound |

---

## Audit Verdict

- **No silent inflation**: None of the 27 entries are misclassified as `CORE-FORMALIZED`; `02_REGISTRY/claims.csv` accurately distinguishes proved finite/algebraic cores from open physical-bridge or continuum-limit targets.
- **No registry mutation required**: Keeping all 26 `PROOF-TARGET` rows and `1` `CERT-CLOSED / OPEN` row intact preserves strict honesty while this audit maps each item to its exact mathematical vs. physical/empirical boundary.
- **Tracks 11–31 closure scope**: Tracks 11–31 formally closed the surrounding continuum/condensed infrastructure (`D0.Condensed.*`, 27 modules: 22 Track 11–31 + 5 pre-Track-11 foundational, including the quantitative 4D torus Hausdorff reach `≤ π/L`, Rieffel Lip-norm Leibniz bound, and Cauchy propinquity convergence in `TorusSpectralPropinquity.lean`, the noncommutative 16-state CAR fiber algebra $C(\mathbb{T}^4, M_{16}(\mathbb{C}))$ composite Rieffel Lip-norm Leibniz/kernel/grid-approximation theorem and non-abelian negative control in `FiberSpectralPropinquity.lean`, golden RG semigroup uniqueness and periodic-aliasing no-go in `GoldenRGFlow.lean`, Latrémolière `QuantumBridge` reach/Cauchy bounds on curved/deformed 16-state CAR fiber bundles along $L_k=10^k$ with degenerate-metric negative control in `LatremoliereBridgePropinquity.lean`, Clausen–Scholze $p$-liquid metric Cauchy completeness, golden-decay affine transfer Banach fixed point, and $p>1$/harmonic negative controls in `CondensedLiquidCompleteness.lean`, finite-stage state spaces `StageStateSpace L`, Monge–Kantorovich diameter bounds, non-vacuous `RieffelLeibnizAndKernel`/`LatremoliereBridgeMetric`, constructive inhabitation of `D0.Bridge.GromovHausdorff.LatremoliereQuantumPropinquityTarget` (`d0CurvedPropinquityTarget B`), and uniform `LightProfinite.{0}` condensed curved-fiber propinquity with unbounded-distortion negative control in `CondensedQuantumPropinquity.lean`, the direct Condensed-to-GR bridge: profinite `LightProfinite.{0}` uniform Lorentzian determinant floor, unique continuous $O(1,3)$-invariant `[EffectiveEpi π]` metric descent, and uniform condensed GR inf-sup/`CoreFamily` closure in `CondensedLorentzianDescent.lean`, and $p$-liquid 4D symmetric tensor completeness `PLiquidSym4 p` preserving Lorentzian signature, golden-transfer Banach fixed-point uniqueness, and `CondensedKottlerFamily T` 4D Einstein–Bianchi equations with automatic uniform Nariai staticity margin and sharp negative controls in `CondensedEinsteinBianchi.lean`, exact Jacobi/Einstein–Hilbert variational derivation $\delta\mathcal{L}_{\mathrm{EH}} = 0 \iff G + \Lambda g = \kappa T_{\mathrm{mat}}$, `[EffectiveEpi π]` variational descent, and Chamseddine–Connes spectral-action coupling in `CondensedSpectralActionGravity.lean`, 4D TT hyperbolic gravitational-wave energy conservation, finite-speed causal domain of dependence, `LightProfinite.{0}` uniform causal light cone, and $p$-liquid TT gauge completeness in `CondensedLorentzianCausalWave.lean`, exact 3+1 ADM 4×4 metric/Schur-complement inverse/determinant ($\det g = -N^2\det\gamma$), Lichnerowicz–York $\phi^{-12}$ conformal scaling, Bianchi I / Kasner vacuum Hamiltonian constraint & anisotropy, `LightProfinite.{0}` uniform lapse/volume floor, and `[EffectiveEpi π]` ADM constraint descent in `CondensedADMHamiltonianGR.lean`, and exact Raychaudhuri focusing, Penrose–Hawking finite-time focal-point / geodesic-incompleteness bound ($T < d/(-\theta_0)$), Hawking null area concavity, 4D Schwarzschild traceless Weyl tidal tensor, `LightProfinite.{0}` uniform focal-time ceiling & `[EffectiveEpi π]` descent, and $p$-liquid energy-condition preservation in `CondensedGeodesicRaychaudhuri.lean`) and curved 4D GR/EYM + `Cl(1,3)`/`SL(2,ℂ) → SO⁺(1,3)` spin-cover + M1 independence boundary + 4D CAR heat-trace Weyl scaling + 4D torus Connes spectral triple + curved 4D FLRW and spatially inhomogeneous static spherically symmetric differential Bianchi / TOV ($\nabla^\mu G_{\mu\nu}=0$) with coupled dynamic 4D Einstein–Friedmann perfect-fluid cosmology ($\dot\rho+3H(\rho+p)=0$, Raychaudhuri acceleration dichotomy $w<-1/3$, exact radiation/matter power-law eras, `EinsteinFriedmannCosmology.lean`) + exact 4D Schwarzschild vacuum ($G^\mu_\nu=0$, $K=48M^2/r^6>0$, `InhomogeneousLorentzianBianchi.lean`) and coupled 4D Reissner–Nordström Einstein–Maxwell electrovacuum ($G^\mu_\nu=T^\mu_\nu$, $T^\mu_\mu=0$, $\nabla^\mu T_{\mu\nu}=0$, $R=0$, $K>0$, `EinsteinMaxwellCoupling.lean`) + round 4-sphere $S^4_r$ Dirac Seeley–DeWitt $a_2 = -\frac{32\pi^2}{3}r^2 \ne 0$, $a_4 = \frac{88\pi^2}{45} = \frac{11}{360}\cdot 32\pi^2\chi(S^4_r)$ tied to 4D Gilkey–Vassilevich curvature invariants, Chern–Gauss–Bonnet $\chi(S^4_r)=2$, Yang–Mills $+\frac{1}{12}F^2$ gauge curvature, unique $D=4$ conformal scale invariance, almost-commutative $S^4_r \times F_{16}$ spectral action decomposition, and Chamseddine–Connes Mexican-hat Higgs potential dichotomy (`CurvedSpectralAction.lean`, `CurvedSpectralActionA4.lean`, `SpectralActionGaugeCurvature.lean`) + 7 genuinely typed analytic Class-A bridge interfaces (`TypedBridgeInterfaces.lean`) + concrete `GRFinish.Reading`-compatible `Finset` combinatorial wiring (`GRFinishWiring.lean`) plus 4D Schwarzschild–de Sitter (Kottler) spacetime, Nariai extremal limit, Schwarzschild black hole first law & Smarr formula (`DeSitterBlackHoleHorizons.lean`) and Chamseddine–Connes cutoff scaling hierarchy, exact GUT Weinberg angle $\sin^2\theta_W=3/8$, and one-loop Standard Model RG invariant/ratio $218/115$ (`SpectralActionRenormFlow.lean`) plus 4D Reissner–Nordström–de Sitter (RNdS) spacetime & lukewarm thermal equilibrium (`ReissnerNordstromDeSitterHorizons.lean`) and Higgs quartic SSB / one-loop top–Higgs stability RG flow (`HiggsQuarticStabilityRG.lean`) plus 4D Reissner–Nordström thermodynamics / Smarr / First Law / extremal limit (`RNdSThermodynamicsExtremal.lean`) and top Yukawa Pendleton–Ross / QCD asymptotic freedom / two-loop no-Banks–Zaks controls (`TwoLoopSMBetaInvariants.lean`) closure (`D0.GRClosure.*`, 33 modules; 60 constructive core modules total) without overclaiming closure of Category B (empirical), Category C (physical-law derivation), or general curved-manifold noncommutative spectral triple propinquity in Category D (`ASSUMP-RIEFFEL-GHP`).
