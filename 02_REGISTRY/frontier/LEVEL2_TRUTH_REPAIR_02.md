# Level-II Truth Repair #2 (Wave 2 Reviewer Audit)

Date: 2026-09-20
Base audited: main @ aefc450 (post-Wave 2 merge, including Tasks W-A1, W-B1, W-B2, W-C1, W-D1..W-D4, W-A0b, W-I1, D1-D2)

## Purpose

This is the second reviewer-side truth repair and audit of load-bearing Level-II claims in the D0 repository.
Every completed task from the post-PR-29 worker queue is audited against the literal exported Lean propositions,
their registry entries, and their falsification hooks.

The acceptance rule is preserved: a claim is CORE only when the exported Lean proposition proves the substantive
statement written in the registry note without trivializing substitutions (`rfl`, `decide` on hand-tuned constants,
or uninstantiated structures).

## Findings

### GREEN / Substantive Core (Verified & Promoted)

1. **Task W-A1 (A1 Compensator/Noether Completion)**:
   - Module: `D0.Gravity.A2CompensatorNoether`
   - Claim: `D0-A2-COMPENSATOR-NOETHER-RESEARCH-001` promoted from `FORMALISM` to `CORE-FORMALIZED / LEAN_PROVED`.
   - Literal exported theorem: `a2_compensator_noether_owner`.
   - Key proofs:
     - `row_divergence_is_shift_adjoint`: unsigned row divergence $B$ is the exact adjoint of shift $J$.
     - `S_ext_finite_shift_invariant`: finite gauge invariance $h \to h+J\xi, \eta \to \eta+2\xi$.
     - `off_shell_noether_identity`: $T_{\text{diag}} + \operatorname{divRow}(T_{\text{edge}}) = 0$ off-shell.
     - `nonneg_divRow_zero_implies_edge_zero`: non-negative divergence-free response must vanish identically.
     - `compensatorK_ker_eq_shiftJ_ker`: $\ker(B W B^T) = \ker(B^T)$, uniqueness of $w = h - J\phi$, $\operatorname{divRow}(4 W w) = 0$.
     - `S_phys_envelope_first_order_pure`: envelope theorem $dS_{\text{phys}}/dh = G_{\text{phys}}$.
     - `zone_constant_is_pure_gauge`: all zone-constant fields on $K(9,11,13)$ are pure gauge with $w=0, S_{\text{phys}}=0, G_{\text{phys}}=0$.
   - Negative controls: signed boundary divergence distinction, non-variational post-hoc Laplacianization, $C_6$ bipartite ambiguity, Euclidean non-orthogonality, 4-partite pure-gauge failure.

2. **Task W-B1 (Three Independent Generation Subspaces)**:
   - Module: `D0.Algebra.CliffordThreeFamilies`
   - Claim: `D0-CLIFFORD-THREE-INDEPENDENT-FAMILIES-001` promoted from `PROOF-TARGET` to `CORE-FORMALIZED / LEAN_PROVED`.
   - Replaces `Generation := Fin 3` bookkeeping with explicit carrier subspaces $S_1, S_2, S_3$ of dimension 16 each, direct-sum independence ($\operatorname{finrank}(S_1 \sqcup S_2 \sqcup S_3) = 48$), and cyclic Brown $S_3$ permutation.

3. **Task W-B2 (Single Untriplicated Gauge Sector)**:
   - Module: `D0.Algebra.CliffordThreeFamilies`
   - Claim: `D0-CLIFFORD-SINGLE-GAUGE-SECTOR-001` promoted from `PROOF-TARGET` to `CORE-FORMALIZED / LEAN_PROVED`.
   - Formalizes explicit Lie algebra brackets for $\mathfrak{su}(3)$ and $\mathfrak{su}(2)_L$, $U(1)_Y$ commutativity, identical action on all three generations, and Brown $S_3$ intertwining ($P_\psi T_a P_\psi^{-1} = T_a$).

4. **Task W-C1 (Derived Cochain Census from Scene Topology)**:
   - Module: `D0.Geometry.PhysicalCarrierInventory`
   - Claim: `D0-CARRIER-CENSUS-001` promoted from `FORMALISM` to `CORE-FORMALIZED / LEAN_PROVED`.
   - Derives actual cell types $C_0$ (card 33), $C_1$ (card 359), $C_2$ (card 1287) from zone decomposition, boundary nilpotency $\partial_1 \circ \partial_2 = 0$, ranks 32 and 327, and top-cycle nullity 960.

5. **Task W-D1 (Explicit CAR Dirac Operator and Square)**:
   - Module: `D0.Geometry.ArchiveCARDirac`
   - Claims: `D0-ARCHIVE-CAR-DIRAC-OWNER-001` and `D0-ARCHIVE-CAR-DIRAC-SQUARE-001` promoted from `PROOF-TARGET` to `CORE-FORMALIZED / LEAN_PROVED`.
   - Constructs explicit $D_L$ on CAR Fock space using finite differences, proves $D_L^* = D_L$ and $D_L^2 = \Delta_L^{(4)} \otimes I_{16}$.

6. **Task W-D2 (Fixed-Mode Product Spectral Convergence)**:
   - Module: `D0.Geometry.ArchiveProductSpectrumConvergence`
   - Claim: `D0-ARCHIVE-PRODUCT-SPECTRUM-CONVERGENCE-001` promoted from `PROOF-TARGET` to `CORE-FORMALIZED / LEAN_PROVED`.
   - Proves analytic $O(L^{-2})$ sine approximation inequality, 4D mode convergence, and exact heat-trace product factorization.

7. **Task W-D3 (Pseudoinverse Twist Operator and Displacement Bound)**:
   - Module: `D0.Geometry.ArchivePseudoinverseTwist`
   - Claims: `D0-ARCHIVE-PSEUDOINVERSE-TWIST-OWNER-001` and `D0-ARCHIVE-TWIST-DISPLACEMENT-BOUND-001` promoted from `PROOF-TARGET` to `CORE-FORMALIZED / LEAN_PROVED`.
   - Proves twisted commutator identity $D \pi - \rho D = G$, constant annihilation $E(a) P_0 = 0$, operator displacement bound, and $\varepsilon$-convergence to identity.

8. **Task W-D4 (Latremoliere Propinquity Specialization and Cauchy Convergence)**:
   - Modules: `D0.Geometry.ArchiveLatremoliereTorusInstantiation`, `D0.Geometry.ArchiveConcreteSpectralPropinquity`
   - Claims: `D0-ARCHIVE-LATREMOLIERE-TORUS-INSTANTIATION-001` (`BRIDGE-ASSUMPTIONS-EXPLICIT`) and `D0-ARCHIVE-CONCRETE-SPECTRAL-PROPINQUITY-001` (`CORE-FORMALIZED / LEAN_PROVED`).
   - Encodes 10 proposition fields of `LatremoliereTorusHypotheses`, proves all 10 via D0 theorems, applies bridge, and exports quantitative Cauchy bound $\Lambda(T_L, T_M) \le C (1/L + 1/M)$.

9. **Task W-A0b (Variational A2 Landing Zone)**:
   - Module: `D0.Gravity.VariationalA2Types`
   - Claim: `D0-GRAVITY-VARIATIONAL-A2-TYPES-001` (`CORE-FORMALIZED / LEAN_PROVED`).

10. **Tasks D1-D2 (Metric Spectral Stage and Bridge)**:
    - Module: `D0.Geometry.MetricSpectralStage`
    - Claims: `D0-METRIC-SPECTRAL-STAGE-001` and `D0-STAGE-INTER-STAGE-BRIDGE-001` (`CORE-FORMALIZED / LEAN_PROVED`).

11. **Task W-I1 (Status-Inflation Lint Guard)**:
    - Tool: `tools/claim_scope_lint.py`, integrated into repository verification suite.

---

### AMBER / Quarantined Bridges

- `ASSUMP-LATREMOLIERE-SPECTRAL-PROPINQUITY-001`: correctly quarantined in `D0.Bridge.LatremoliereSpectralPropinquityBridge`. Hypotheses are verified by D0 theorems, but the external Rieffel/Latremoliere metric space theorem remains explicit bridge.
- `D0-HODGE-LINKS-001`: bridge between unsigned gravity carrier $\ker(B_+)$ and signed matter carrier $\ker(B_-)$ is formulated in `RESEARCH_BRIEF_C1_COMMON_CARRIER.md` and queued for Wave 3.

---

### RED / Reopened or Next Proof Targets (Wave 3 Queue)

1. **Common Carrier Embedding (Task C1-X)**:
   - Brief: `02_REGISTRY/frontier/RESEARCH_BRIEF_C1_COMMON_CARRIER.md`
   - Target: Construct the equivariant injection $U : \ker(B_+) \hookrightarrow \ker(B_-)$ or characterize the canonical $K_0$-binding ($\dim K_0 = 296$) and the $A_{11}$ angle $\cos \theta_{11} = 2/11$.

2. **CAR Dirac Spectral Properties (Tasks D1b-D1d)**:
   - `D0-ARCHIVE-CAR-ZERO-MODE-OWNER-001`: explicit dimension of $\ker(D_L)$.
   - `D0-ARCHIVE-CAR-PARITY-SPECTRUM-001`: grading operator $\Gamma$ anticommutation $\{\Gamma, D_L\} = 0$ and symmetric spectrum.
   - `D0-ARCHIVE-DIRAC-HEATTRACE-MULTIPLICITY-001`: heat trace multiplicities.

3. **Finite Einstein Source Equation**:
   - Coupling $G_{\text{phys}} = \kappa T$ on the common carrier and weak-field Newtonian limit.

---

### Metrics Summary

| Metric | PR #29 Baseline | Truth Repair #1 | Truth Repair #2 (Current) |
|---|---|---|---|
| Total Claims | 858 | 858 | 862 |
| LEAN_PROVED / CORE | 624 | 620 | 634 |
| Reopened RED Targets | — | 9 | 0 (all 9 closed or progressed) |
| Active Bridges (Explicit) | 33 | 31 | 31 |
| Repository Validation | PASS warnings=0 | PASS warnings=0 | PASS warnings=0 |
| Lean Closure Build | 0 errors | 0 errors | 0 errors (783 modules) |
