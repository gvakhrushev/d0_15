# AGENTS.md — D0 Cold-Start Contract

Repository: `gvakhrushev/d0_15` · Base: `main` · Epistemic status: `GR_closed=false` (`0/16` externally accepted obligations).

This file is the compact cold-start contract for any AI agent or researcher entering the repository. For full task-queue, `gr_assembly`, PR `#334` firewall, and `CONTROL`/`WORKER`/`EXPENSIVE` governance, read [00_WORK/GOVERNANCE.md](00_WORK/GOVERNANCE.md).

## Start a D0 proof from M1 and independent verification

For any necessity claim, apply the [common proof method](02_REGISTRY/research/MEMO_A4D_RESOLVED_AFFINE_PROGRAM.md#necessity-from-m1-and-independent-verification) before searching for candidates:

1. Name the missing premise `X` that changes the parent proof and an admissible execution without `X`.
2. State in advance what refutes `X` and how a second observer independently repeats the test from retained evidence.
3. Assume `¬X`. Show which required comparison fails or which compulsory external catalogue enters **every** alternative. Test our own rule just as strictly.
4. One admissible counterexample defeats necessity. If exclusion is incomplete, state the gap and stop local work if neither outcome changes the parent argument.

**Check for extra conditions** before adding a premise and at handoff: drop or weaken one hypothesis at a time; for finite decision tables, verify irredundancy with [the criteria check](README.md#checking-for-extra-conditions).

## Fourfold operational core & genuine reductio

Never restrict D0 proofs to **bare M1 alone** (`M1QuadraticReadout.trace_not_forced` proves catalogue-independence alone admits every rational residual). The operational minimum couples **four pillars**:

1. **No external catalogue (M1):** no exogenous constant, fixed background, or dictionary decides a verdict (`M1ClassAdmissibility`).
2. **Two independent verifiers (`V₁, V₂`):** a single observer cannot separate fact from private fabrication (`TwoVerifierReproducibilityDescent`). On light profinite execution spaces `π : S ⟶ T`, two-verifier agreement is exact condensed **`[EffectiveEpi π]` descent**.
3. **Two independent measurements / passes (`E₁, E₂`):** separates law from calibration drift (`CondensedTwoVerifierGRMasterBridge.paired_frame_forces_zero`).
4. **Minimal four-role tuple (`{A, B, C, D}`):** preparation, transfer, cut/objection, registration (`DirectedObjections.lean`, deriving `Q₈` and Lorentzian signature `diag(+1,-1,-1,-1)`).

**Reductio discipline:**
- **Forbidden:** hiding the desired conclusion (`D = 4`, `Bool` flags, hardcoded trace coefficients) inside an `Admissible` record and calling projection a "reductio".
- **Required:** start from the fourfold core, assume `¬X`, and constructively break `[EffectiveEpi]` descent, two-experiment reproducibility, or M1.

## Active theoretical frontier (2026–2027)

Keep **Tier 1 (Core Operational & Mathematical Spine)** strictly quarantined from **Tier 2 (Exploratory Phenomenology: Books 04/08/09, DESI/LIGO, Newton $G$ ansatz)** — see [REFEREE_PACKAGE.md](00_CORE_PAPER/REFEREE_PACKAGE.md).

The highest-leverage open mathematical bridges (mapped in [EXTERNAL_LITERATURE_BRIDGE_ROADMAP_2027_01_01.md](02_REGISTRY/research/EXTERNAL_LITERATURE_BRIDGE_ROADMAP_2027_01_01.md)):

1. **Synthetic Lorentzian continuum limit (Primary GR route, bypassing Regge instability):** Christiansen (2024) flags fundamental instability of Lorentzian Regge calculus on general 4D simplicial meshes (`ReggeHomotopyBridge.lean` `h_lorentz_extension` is high-risk). Prioritize the synthetic route (`LorentzianGromovSyntheticEinstein.lean`, `CausalDiamondNetBridge.lean`): operational `VerificationCore` ↔ point distinction (`arXiv:2506.10852v1`) + `KLEarlyReceiptRigidity` / `Cost - Info` ↔ entropic convexity $\mathrm{TCD}_p(K,4)$ (`arXiv:2507.06836`, `arXiv:2612.06249`).
2. **Noncommutative spectral propinquity beyond Frobenius norm:** on finite lattices, Frobenius norm diverges with volume and standard finite differences break operator-norm Leibniz. Use the twisted commutator `[D_L, A]_σ` on doubled CAR lattices (`arXiv:2607.01681v3`) and finite-mode convergence for hyperbolic `SL(2, ℤ)` Fibonacci dynamics (`arXiv:2610.05952v1`) in `D0.Geometry.NoncommutativeDiracPropinquity` / `SpectralTruncationPropinquity.lean`.
3. **Lorentzian Spin-Dirac `a₂(x)` without Wick rotation:** link operational no-hidden-signal-return (causal convexity, `FiniteClockTypeIIAndCausalAction.lean`) to Hadamard parametrix localization (`arXiv:2610.05528`) and curved 4D heat-kernel asymptotics (`Curved4DHeatKernelAsymptotics.lean`).
4. **Condensed / Light-Solid foundations:** align light-profinite execution spaces with Mathlib4 `LightProfinite`/`LightCondensed` (`LightSolidMModules.lean`, `LiquidMeasureContraction.lean`), preserving explicit uniform `bounded_lift` per Wärn's slice obstruction (`arXiv:2409.12835`).

## Research & Lean workflow

### KILL-FIRST research gates
Prefer a class-level proof over a sequence of examples. Stop as soon as a candidate dies:

```text
TYPE → REPRESENTATION / Hom-space → SYMMETRY → MODULI DIMENSION → FLAT LIMIT
  → VARIATION → GAUGE / CONSTRAINT QUOTIENT → EXACT FINITE SPECTRUM → PHYSICAL INTERPRETATION
```

Track separately $d_A = \dim(\text{action family})$, $d_E = \dim(\text{independent Euler–Lagrange family})$, and $d_P = \dim(\text{physical operator family after quotient})$. Reverse-engineering a target structure is allowed; importing a physical equation as an axiom is not.

### Lean strategy: classify once, specialize late
Lean is a boundary checker, not the primary search engine:
1. Manual / representation-theoretic classification.
2. Exact rational Python certificate (`04_CERTIFICATES/`) for finite rank/nullity/witnesses.
3. Hostile negative controls.
4. One generic Lean 4.30 theorem (`0 sorry`, `0 custom axiom`, `0 native_decide`).
5. Named physical cases only as corollaries.

### Scientific status discipline
Never promote a passing calculation or research memo to a public/CORE claim without external review. Keep explicit distinctions among: *owned/formalized theorem*, *exact finite certificate*, *research classification*, *conditional physical interpretation*, and *missing selector/principle*.

## Essential commands (from repository root)

```sh
# Lookup claims, book sections, Lean import graphs, and GR assembly obligations
python3 -B tools/research_find.py --claim 'M1 predicate'
python3 -B tools/research_find.py --imports D0.Foundation.VerificationCore --depth 2
python3 -B tools/gr_assembly.py finish

# Fast narrow Lean build while iterating; full repo & certificate verification at handoff
python3 -B tools/lean_task_build.py narrow D0.Foundation.ComparisonExchange
python3 -B -W error 04_CERTIFICATES/vp_run_all_core_tracks.py
python3 -B tools/validate_repo.py && python3 -B tools/check_status_board.py && python3 -B tools/gr_assembly.py check
```

Follow the [validation budget](00_WORK/README.md#validation-budget): prose/process edits do not require full mathematical replays; run narrow checks while iterating and full affected gates once on final inputs. For task IDs (`EXP-*`, `WRK-*`, `CTRL-*`), PR lifecycle, `#334` firewall, and `gr_assembly` bindings, see [00_WORK/GOVERNANCE.md](00_WORK/GOVERNANCE.md): dispatch via `python3 tools/task_dispatch.py TASK-ID`, and tag assembly briefs with `Assembly-Slot: OBLIGATION-ID` and `Assembly-Carrier: INTERFACE-ID`.
