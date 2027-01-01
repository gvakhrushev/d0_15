# Verification of Derivation Boundaries

## External Review

For the [derivation from M1](research/D0_GR_CLOSURE_ARCHITECTURE.md#necessity-from-m1), trace two operationally feasible pasts up to the first step at which the receiver distinguishes them. Where did the distinction originate, and through which channels did it arrive? Check whether a proposed alternative can execute the same transfer; recomputing static terminal readouts is not enough.

For the conditional construction, start with [Architecture §7](research/D0_GR_CLOSURE_ARCHITECTURE.md#two-exchanges-and-prior-start-verdict) and [Family.sameFamily](gr_assembly/GRFinish.lean). Trace where the preparation and permitted operations originate. Record the version, tested hypothesis, reproducible experiment, discrepancy, and affected conclusion. Preserve both signs of all 74 coordinates, preparation, access, timing, amplification, norm, and both limits.

| Application | How to search for a flaw | What blocks a naive counterexample |
|---|---|---|
| constitutive | Add a shared fee invisible in the final answer | Early readout bounds $Z$ from below and the paid code bounds it from above; both frequencies must be preserved. |
| native_sector | Hide discrepancies by permutation | A permutation preserves the count of ones; the difference of counts bounds mismatches from below. |
| contrast_refinement_transfer | Identify two measures before transfer | The old address carries the measure index; the full normalized response must match. |
| matter_source_ward | Compensate a change in the second wave using the first | Two scalar masks admit independent probes; verify both after eliminating interior rows. |
| on_shell_stationarity | Accumulate admissible small errors into a nonzero residual | For bounded $N_D h^4$, the sum over 74 rows of order $\sqrt{h}$ vanishes; older copies require separate estimation. |
| gauge_range | Hide a residual via a degenerate lift | Check the product of lift norm and error after dividing by gain, including $K = h\omega$. |
| joint_nonlinear_solve | Check only grid cell centers | Shifted edges and collar are also required; exact vacuum zeros do not replace recovery with matter. |
| soundness | Alternate between two different smooth centers | Violates the convergence hypothesis; look for a nonzero residual on a convergent sequence before eliminating 32 rows. |
| recovery | Demand an exact solution at every finite level | For matter, the $\kappa$-limit is tested; an $O(h)$ error is below the $O(\sqrt{h})$ threshold under a shared margin. |
| physical_constraints | Drop initial constraints after evolution | The propagation identity does not fix initial data; verify the six summed rows on the initial slice. |
| positive_gr | Combine forward and inverse limits on different widths | One shared set of widths, rulers, and boundary conditions is required for both checks. |
| gr_operational_realization | Swap holders while preserving the terminal answer | $V^2 J = J$ allows an error in $VJ$; the first return is checked separately. |
| gr_architectural_closure | Substitute another history with the same terminal profile | Match $U, P, R$, both feeds, old addresses, and both variations prior to the limit. |

The [Wave 1–3 certificates](../04_CERTIFICATES/vp_run_all_core_tracks.py) verify the finite execution core, 74-row Schur bridge, curved Spin-Dirac Lichnerowicz identity, prospective `Cost - Info` arrow, and commuting 12D Standard Model gauge representation. The proposal inventory is shown by `python3 -B tools/gr_assembly.py finish`.

## Book 04

Each row specifies the first test for the corresponding [registry](claims.csv) target. Stop at the first unresolved alternative. Downstream rows retain their own applicability conditions. All listed targets have status `PROOF-TARGET`.

| Target | Pre-data verification check |
|---|---|
| D0-EDGE-002 | [Dilation](../04_CERTIFICATES/vp_edge_alpha_trace_constructive.py) realizes a prescribed spectrum. Check whether physical dynamics generates the seven covering coordinates and selects the seam prior to fixing the spectrum. |
| D0-PMNS-DELTACP-PI0-001 | Fix the mass ordering, phase convention, and tolerance before comparing with data; three angles do not fix the CP phase. |
| D0-LEPTON-INDIRECT-COEFFICIENT-OWNER-001 | Permute branches at fixed resolvent; independent projector selection is required. |
| D0-LEPTON-PUISEUX-DECIMAL-SECTION-001 | Vary the coefficient at the same exponents and depth; a changing ratio rules out derivation from exponents alone. |
| D0-HYPERCHARGE-GRAPH-FLOW-OWNER-001 | Check all five charges on odd readout of cyclic currents; symmetry breaking requires justification. |
| D0-HIGGS-PHASON-CONDENSATION-OWNER-001 | Check stability of the macroscopic parameter under the same projector. |
| D0-LEPTON-YUKAWA-HIERARCHY-OWNER-001 | Preserve the overlap spectrum while changing the assignment of branches to masses. |
| D0-UNIFIED-EDGE-SPINE-001 | Separate chosen holonomy and feedback from intrinsic graph data. |
| D0-PRIM-HIGGS-SSB-SIGN-001 | Check both signs of potential curvature at the stationary point for the same $z$. |
| D0-PRIM-WINDING-METRIC-001 | Compare two distinct $a > 1$; the same order allows different gaps. |
| D0-INVARIANT-GENERATION-BRIDGE-001 | Compare permutation averaging against three-way partitioning before interpreting the trace as generation count. |
| D0-GRADING-MINIMAL-COMPLETION-SELECTION-001 | Both minima $(2,1)$ and $(1,2)$ give 8; check the physical basis for identification. |
| D0-COMPLETION-RESIDUAL-COLLAPSE-001 | Preserve counts while swapping signs; compare traces across ordered sectors. |
| D0-SEDENION-D0-REPRESENTATION-FUNCTOR-001 | Require preservation of action and conjugation beyond matching trace tables. |
| D0-CLIFFORD-THREE-INDEPENDENT-FAMILIES-001 | Check closure of the vacuum orbit under reflections before counting independent families. |
| D0-CLIFFORD-SINGLE-GAUGE-SECTOR-001 | Check the commutator of weak and off-diagonal color generators (resolved on $\mathcal{H}_{16} = \mathbb{C}^4 \otimes \mathbb{C}^4$ in `CommutingSMGaugeAndSpinDiracWard.lean`; verify physical embedding). |
