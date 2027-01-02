# D0 Tier-1 Architecture Map

This 1-page map shows the logical dependency spine of **Tier 1 (Core Operational & Mathematical Spine)** built by `lake --dir=03_FORMALIZATION build D0.Spine`, together with the explicit open hypotheses and the quarantine boundary separating **Tier 2 (Exploratory Phenomenology)**.

> **Epistemic boundary**: `GR_closed=false` (`0/16` externally accepted obligations in [02_REGISTRY/gr_assembly/VIEW.md](../02_REGISTRY/gr_assembly/VIEW.md)). All Tier-1 Lean 4.30 modules compile with `0 sorry`, `0 custom axiom`, `0 native_decide`; physical identification and continuum hypotheses remain explicitly parameterized.

## 1. Tier-1 Logical Spine

```mermaid
flowchart TD
  subgraph P0["1. Operational Kernel (D0.Foundation)"]
    VC["VerificationCore & TheoryTransfer"]
    Q8["QuaternionPriceDeterminant & GoldenClockHarmonics"]
    KL["KLEarlyReceiptRigidity & ProspectiveCostInfoAndTwoTickArrow"]
    PE["ForcedExchangeAndUnifiedPrice & PhysicalExchangeNecessity"]
    VC --> Q8 --> KL --> PE
  end

  subgraph P1["2. Condensed Descent & Clifford Bridge (D0.Condensed)"]
    M1B["M1CondensedGRBridge: Q8 -> Cl(1,3) & EffectiveEpi Descent"]
    N1["CurvedCoframePropinquity (Node 1)"]
    N2["TwoVerifierDeliveryBudgetReductio (Node 2)"]
    OW["OperationalWorkFromTwoTickPrice (CoreFamily.Work)"]
    PE --> M1B
    M1B --> N1
    M1B --> N2 --> OW
  end

  subgraph P2["3. Active 2026 Continuum Bridges (30-Module D0.Spine)"]
    TB["Track B (Primary GR): LorentzianGromovSyntheticEinstein, LorentzianSyntheticEinsteinTensor & CausalDiamondNetBridge"]
    TC["Track C (Spectral NC): D0.Geometry.NoncommutativeDiracPropinquity & SpectralTruncationPropinquity"]
    TD["Track C/D (Lorentzian a2 & Solid): FiniteClockTypeIIAndCausalAction, Curved4DHeatKernelAsymptotics, InhomogeneousHeatKernelParametrix, LightSolidMModules, LiquidMeasureContraction"]
    TA["Track A (High-Risk / Restricted): ReggeHomotopyBridge & RAW216ConcreteClosureBridge"]
    N1 --> TC
    VC --> TB
    KL --> TB
    M1B --> TD
    OW --> TA
  end

  subgraph P3["4. Field Equations & Conditional Assembly"]
    SD["CurvedSpinDiracLichnerowiczSeeleyDeWitt & SelfAdjointAndS3Spectrum"]
    ES["EinsteinSpectralClosureAndScalars (G_uv + Lambda g_uv = kappa T_uv)"]
    L74["Lattice74ToEinsteinCoreFamily & Full74RowSignAndKantorovichClosure"]
    SM["CommutingSMGaugeAndSpinDiracWard & AlbertSMGlobalGroupEmbedding"]
    GF["GRFinish.sameFamily (requires Limits, Admission, Work)"]
    TB --> ES
    TC --> SD --> ES
    TD --> SD
    TA --> L74 --> GF
    ES --> GF
    SM --> GF
  end
```

## 2. Explicit Open Hypotheses vs. Discharged Bridges

| Bridge / Interface | Machine-Checked Core Result | Remaining Open / External Hypothesis |
|---|---|---|
| **Operational → Condensed** | `two_verifier_reproducibility_iff_descent`, `constructive4xy_refutes_reproducibility` | Physical realization of single-port 1-bit enforcement and clock transducer |
| **Track B — Synthetic Lorentzian GR (Primary)** | `tauQuot_point_distinction` (`arXiv:2506.10852v1`), `synthetic_ricci_pinning_forces_4d_einstein_lambda`, `entanglement_equilibrium_iff_einstein_00` | Proving D0's finite verification poset / golden clock satisfies uniform chronological doubling and $\mathrm{TCD}_p(K,4)$ bounds |
| **Track C — Noncommutative Propinquity** | Volume-independent $\ell^2$ bound `dirac4D_comm_mulScalar_l2_opNorm_bound`, twisted Leibniz `[D, A]_σ` (`arXiv:2607.01681v3`), Anosov Fibonacci $\mathrm{SL}(2,\mathbb{Z})$ weight (`arXiv:2610.05952v1`) | Full operator-norm spectral propinquity $\Lambda_{\mathrm{spec}} \to 0$ on doubled CAR lattices to a curved 4D spin manifold |
| **Track C/D — Lorentzian $a_2(x)$ & Light-Solid** | Anisotropic $S^3 \times S^1$ heat kernel, `lorentzian_dirac_zeta_residue_matches_local_a2`, `causallyConvex_no_return` (`arXiv:2610.05528`), `ColumnFiniteIntMat` solid duality | General curved 4D Lorentzian heat-kernel / zeta-residue asymptotics beyond asymptotically Minkowski perturbations |
| **Track A — Regge / RAW-216 (High-Risk)** | Full non-diagonal 4×4 `HasDerivAt` Einstein–Hilbert variation, 4D $C^{10}$ PDE `RAW-216` closure | `h_lorentz_extension` flagged as potentially unstable on general 4D simplicial meshes (Christiansen 2024) |

## 3. Quarantine Boundary: Tier 2 (Exploratory Phenomenology)

Strictly excluded from `D0.Spine` dependencies:
- Books 04, 08, and 09 empirical/selector proposals (`01_BOOKS/BOOK_{04,08,09}_*.md`)
- External observational comparisons in `05_EXPERIMENTS/` (DESI BAO, GWOSC/LIGO, PMNS/CKM passports, fixed-depth Newton $G$ ansatz currently at $-28.46\sigma$ vs. CODATA 2022)
- Refuting or discarding any Tier-2 proposal has **zero** logical impact on Tier-1 theorems.
