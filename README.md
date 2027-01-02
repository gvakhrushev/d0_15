# D0 — Finite Verification Theory

> **External Referee Entry**: Start with [00_CORE_PAPER/REFEREE_PACKAGE.md](00_CORE_PAPER/REFEREE_PACKAGE.md) for the self-contained Tier-1 Lean 4.30 verification spine (`D0.Spine`) and 66/66 exact finite certificates (`0 sorry`, `0 custom axiom`, `0 native_decide`).

**[Scientific status · `GR_closed=false` (0/16 externally accepted obligations)](02_REGISTRY/STATUS_BOARD.md)** · [Core Paper](00_CORE_PAPER/D0_CORE_PAPER.md) · [Architecture Map](00_CORE_PAPER/ARCHITECTURE_MAP.md) · [Monograph](02_REGISTRY/frontier/D0_RESEARCH_MONOGRAPH.md) · [Literature Bridge Roadmap](02_REGISTRY/research/EXTERNAL_LITERATURE_BRIDGE_ROADMAP_2027_01_01.md) · [Common Proof Method](02_REGISTRY/research/MEMO_A4D_RESOLVED_AFFINE_PROGRAM.md#necessity-from-m1-and-independent-verification) · [Agent Contract](AGENTS.md)

Two observers inside one physical system want to verify the same fact without relying on an unverified external catalogue. Which distinctions must the system retain so that either observer can independently repeat the check, and how far do those operational constraints determine spacetime geometry and field equations?

## Scope Separation: Tier 1 Core vs. Tier 2 Phenomenology

| Tier | Scope | Location | Epistemic Rule |
|---|---|---|---|
| **Tier 1 · Core Mathematical & Operational Spine** | Finite verification necessity (`VerificationCore`, `ComparisonExchange`, `PhysicalExchangeNecessity`), condensed `[EffectiveEpi]` two-verifier descent, curved Spin-Dirac / noncommutative propinquity, synthetic Lorentzian Gromov / causal-diamond limits, and conditional 4D Einstein–Hilbert / `74 → 42` closure interfaces. | [REFEREE_PACKAGE.md](00_CORE_PAPER/REFEREE_PACKAGE.md), `03_FORMALIZATION/D0/{Foundation,Condensed,GRClosure,Geometry,Gauge}/` | Machine-checked in Lean 4.30 (`0 sorry`, `0 custom axiom`). Conditional physical hypotheses (`Limits`, `Admission`, `Work`) remain visibly open until externally accepted. |
| **Tier 2 · Exploratory Phenomenology (Quarantined)** | Empirical/numerical proposals in Books 04, 08, and 09 (cosmology/BAO, LIGO/GWOSC, PMNS/CKM targets, fixed-depth Newton $G$ ansatz currently at $-28.46\sigma$ vs. CODATA 2022, 27D Albert embeddings). | `01_BOOKS/BOOK_{04,08,09}_*.md`, `05_EXPERIMENTS/` | Strictly quarantined from Tier 1. Refuting or discarding any Tier 2 proposal does not invalidate any Tier 1 theorem. |

## Fourfold Operational Core & Active Frontier

D0 is not bare M1 in isolation (`M1QuadraticReadout.trace_not_forced` proves catalogue-independence alone admits arbitrary rational residuals). Its operational minimum couples **four requirements**:

1. **No external catalogue (M1):** no unverified outside dictionary or fixed background may decide a verdict.
2. **Two independent verifiers ($V_1, V_2$):** a single reader cannot separate verification from private invention (`TwoVerifierReproducibilityDescent.lean`). On light profinite execution spaces $\pi : S \twoheadrightarrow T$, two-verifier agreement is exact condensed **`[EffectiveEpi]` descent**.
3. **Two independent measurements ($E_1, E_2$):** separates signal from noise and calibration drift (`CondensedTwoVerifierGRMasterBridge.paired_frame_forces_zero`).
4. **Minimal four-role tuple ($\{A, B, C, D\}$):** preparation, transfer, objection/cut, and registration (`DirectedObjections.lean`, deriving $Q_8$ and Lorentzian signature $\operatorname{diag}(+1,-1,-1,-1)$).

Current mathematical work targets four open bridges between the finite operational model and continuum 4D GR (tracked in [EXTERNAL_LITERATURE_BRIDGE_ROADMAP_2027_01_01.md](02_REGISTRY/research/EXTERNAL_LITERATURE_BRIDGE_ROADMAP_2027_01_01.md) and [OPEN_PROOF_TARGETS_AUDIT.md](02_REGISTRY/OPEN_PROOF_TARGETS_AUDIT.md)):

- **Synthetic Lorentzian continuum limit:** bypassing general simplicial Regge instability via operational point distinction (`LorentzianGromovSyntheticEinstein.lean`), causal-diamond $\varepsilon$-nets (`CausalDiamondNetBridge.lean`), and entropic Ricci pinning ($\mathrm{TCD}_p(K,4)$).
- **Noncommutative spectral propinquity:** moving from Frobenius norm to volume-independent $\ell^2$ operator-norm bounds, twisted commutators $[D_L, A]_\sigma$, and adapted weights for hyperbolic $\mathrm{SL}(2,\mathbb{Z})$ Fibonacci dynamics (`D0.Geometry.NoncommutativeDiracPropinquity`, `SpectralTruncationPropinquity.lean`).
- **Lorentzian Spin-Dirac $a_2(x)$ without Wick rotation:** linking operational causal convexity (`FiniteClockTypeIIAndCausalAction.lean`) and curved 4D heat-kernel asymptotics (`Curved4DHeatKernelAsymptotics.lean`) to Lorentzian spectral zeta residues.
- **Condensed & light-solid foundations:** Mathlib4 `LightProfinite` / `LightCondensed` alignment (`LightSolidMModules.lean`, `LiquidMeasureContraction.lean`) with explicit uniform `bounded_lift` sections.

## Repository Map

| Directory | Contents |
|---|---|
| `00_CORE_PAPER/` | [Core Paper](00_CORE_PAPER/D0_CORE_PAPER.md), [Architecture Map](00_CORE_PAPER/ARCHITECTURE_MAP.md), and the 17-file [Referee Entry Package](00_CORE_PAPER/REFEREE_PACKAGE.md). |
| `01_BOOKS/` | 10-book derivation chain from admissibility (Book 00) to gravity (Book 07) and empirical tests (Books 08–09) ([directory index](01_BOOKS/README.md)). |
| `02_REGISTRY/` | Machine-checked registries (`claims.csv`, `assumptions.csv`, `formal_support.csv`), [directory index](02_REGISTRY/README.md), [STATUS_BOARD.md](02_REGISTRY/STATUS_BOARD.md), [GR Assembly](02_REGISTRY/gr_assembly/VIEW.md), and research roadmaps. |
| `03_FORMALIZATION/` | Lean 4.30 formalization (`D0.*`), pinned [toolchain](03_FORMALIZATION/lean-toolchain), and [build guide](03_FORMALIZATION/README.md). |
| `04_CERTIFICATES/` | Exact Python stdlib finite certificates (`vp_run_all_core_tracks.py` runs all core tracks). |
| `05_EXPERIMENTS/` | Causal-interval checks, Newton $G$ anomaly audit, and Tier 2 empirical comparisons ([README](05_EXPERIMENTS/README.md), [External Data Manifest](05_EXPERIMENTS/EXTERNAL_DATA_MANIFEST.md)). |
| `00_WORK/` | Task queue manifest, [validation budget](00_WORK/README.md#validation-budget), and [repository governance](GOVERNANCE.md). |
| `90_ARCHIVE/` | Frozen historical snapshots, superseded drafts, and withdrawn comparisons ([directory index](90_ARCHIVE/README.md)). |
| `tools/` | Validation, claim-strength linting, architecture audit (`repo_health_audit.py`), Lean build helpers, and `gr_assembly.py` CLI ([directory index](tools/README.md)). |

<a name="9-local-verification--reproducibility"></a>
## Reproduce a result

Use Python 3.11+ ([requirements.txt](requirements.txt)) and the pinned Lean 4.30 toolchain ([03_FORMALIZATION/lean-toolchain](03_FORMALIZATION/lean-toolchain)). Run from the repository root with Python assertions enabled:

```sh
# 1. Replay all exact finite core certificates (~10s, pure Python stdlib)
python3 -B -W error 04_CERTIFICATES/vp_run_all_core_tracks.py

# 2. Verify repository integrity, claim-strength lint, links, and GR assembly
python3 -B tools/validate_repo.py
python3 -B tools/check_status_board.py
python3 -B tools/gr_assembly.py finish

# 3. Build the full Tier-1 spine + 2026 bridge target (or a single narrow module)
lake --dir=03_FORMALIZATION build D0.Spine
python3 -B tools/lean_task_build.py narrow D0.Foundation.ComparisonExchange
```

Until external scientific acceptance is recorded across the 16 mandatory obligations in [02_REGISTRY/gr_assembly/VIEW.md](02_REGISTRY/gr_assembly/VIEW.md), `python3 -B tools/gr_assembly.py finish --require-closed` intentionally fails (`GR_closed=false`). After editing Lean sources, books, or registries, refresh derived views with `python3 -B tools/validate_repo.py --refresh`.

For full integration checks on final inputs:

```sh
python3 -B tools/lean_task_build.py final
(cd 03_FORMALIZATION && lake env lean tools/CheckClaimReferences.lean)
python3 -B tools/run_registered_certs.py --workers 6 --timeout 90
```

<a name="3-the-10-book-derivation-chain-from-admissibility-to-interferometry"></a>
## Books

For the shortest route to the local field equations, read **00 → 01 → 02 → 03 → 07** (add 06 when the clock or memory changes). Books 04, 08, and 09 belong to Tier 2 empirical/selector studies.

| Book | Question to take to the evidence |
|---|---|
| [00 · Admissibility](01_BOOKS/BOOK_00_ENTRY_CONTRACT_AND_ADMISSIBILITY.md) | Which alternatives must a claim exclude, and with which tests? |
| [01 · From records to a graph](01_BOOKS/BOOK_01_CONDENSED_FOUNDATIONS_AND_GRAPH_BIRTH.md) | What counting and return conditions select a finite scene? |
| [02 · Invariants and transfer](01_BOOKS/BOOK_02_MATHEMATICAL_PROOF_SPINE_AND_INVARIANT_CALCULUS.md) | Which statements survive a change of representation? |
| [03 · Operators and action](01_BOOKS/BOOK_03_FINITE_ACTION_OPERATORS_AND_SCENE_DYNAMICS.md) | Which variables enter the full price and which ones can vary? |
| [04 · Matter and selectors](01_BOOKS/BOOK_04_SPECTRUM_MATTER_AND_FINITE_SELECTOR_THEORY.md) | When does a finite spectrum identify a physical observable? |
| [05 · Evidence](01_BOOKS/BOOK_05_VERIFICATION_STATUS_AND_CERTIFICATE_DISCIPLINE.md) | What does each proof, certificate, or data record establish? |
| [06 · Memory and time](01_BOOKS/BOOK_06_EVOLUTION_FORGETTING_AND_TIME.md) | What is lost on forgetting, and when can a clock be identified? |
| [07 · Geometry and gravity](01_BOOKS/BOOK_07_GRAVITY_LIMIT_AND_FINITE_GEOMETRY.md) | Which field equations, sources, norms, and limits have been obtained? |
| [08 · Cosmology](01_BOOKS/BOOK_08_COSMOLOGY_ARCHIVE_AND_SDE_TRANSFER.md) | Which predictions survive comparison on original measurements? |
| [09 · Waves and interferometry](01_BOOKS/BOOK_09_GRAVITATIONAL_WAVES_AND_QUANTUM_INTERFEROMETRY.md) | Which detector tests can be reproduced from retained data? |

## Find a result

```sh
python3 -B tools/research_find.py --claim 'M1 predicate'
python3 -B tools/research_find.py '§07.53' --limit 1
python3 -B tools/research_find.py --imports D0.Foundation.VerificationCore --depth 2
python3 -B tools/gr_assembly.py why positive_gr
python3 -B tools/gr_assembly.py progress --base origin/main --require-increase
```

See [CLOSURE_CONTRACT.md](02_REGISTRY/CLOSURE_CONTRACT.md) for registry fields, [ASSUMPTIONS_STRATIFICATION.md](02_REGISTRY/ASSUMPTIONS_STRATIFICATION.md) for premise scope, and [CERTIFICATE_INVENTORY.md](02_REGISTRY/CERTIFICATE_INVENTORY.md) for certificate coverage.

### Checking for extra conditions

Before keeping a hypothesis as necessary, drop or weaken one condition at a time and test for counterexamples. For finite decision tables, verify irredundancy with [tools/check_criteria.py](tools/check_criteria.py):

```sh
python3 -B tools/check_criteria.py <<'CSV'
case,goal,A,B
phi-psi,1,1,1
"(1,-1)",0,0,1
"(0,1)",0,1,0
CSV
```

## Work and provenance

Use [open pull requests](https://github.com/gvakhrushev/d0_15/pulls) for live assignments and [GOVERNANCE.md](GOVERNANCE.md) for execution rules.

<!-- D0-WORK-STATUS:BEGIN -->
### Work Queue & Control Plane

- **Tracked Queue/Control Tasks**: CONTROL: 2, EXPENSIVE: 3, WORKER: 1 (Total: 6)
- **Runtime Execution**: see open GitHub pull requests; PR number = execution ID
- **WIP Utilization**: CONTROL: 1/2, EXPENSIVE: 0/3, WORKER: 0/10
- **Legacy Scaffolds Remaining**: 0
- **Detailed Status Report**: [00_WORK/STATUS.md](00_WORK/STATUS.md)
<!-- D0-WORK-STATUS:END -->

[Withdrawn comparisons](90_ARCHIVE/withdrawn_comparisons_2026_12_21/README.md) · [Contact](mailto:g.vakhrushev1993@gmail.com)
