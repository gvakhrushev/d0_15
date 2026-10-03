# D0 quotient-saturated closure

**Status:** integrated closure boundary; no new physical or continuum claim

## 1. Closure criterion

The D0 completion criterion is not universal solvability of every stationary
sheet. It is the elimination of unclassified load-bearing internal ambiguity:
 every remaining interface must be `CORE`, `NO-GO`, `BRIDGE/PASSPORT`, or
`EMPIRICAL`, as required by [CLOSURE_CONTRACT.md](../CLOSURE_CONTRACT.md).

This distinction is forced by the exact A4D curved connection-stationary family.
The all-sheet response-identification contract is false and cannot be repaired
by a sharper owner-norm estimate.

## 2. Integrated terminal map

| Layer | Frozen object | Exact result | Terminal |
|---|---|---|---|
| Condensed refinement | forbid-11 language and Bratteli incidence | `M_phi=[[1,1],[1,0]]`; Perron ratio `phi`; Fibonacci dimensions | `CORE` |
| Canonical scale | Perron count flow | refinement ratio is forced to `phi` | `CORE` |
| Condensed vacuum | finite return/cut-project data | terminal `q_T=44`, `m_T=7`, `phi_Euler(q_T)=20`; EW `q_EW=710`, `m_EW=113` | `CORE` |
| `pi_0` branch defect | projective branch action | nonzero branch-defect index is exactly `3`; physical mass clustering is not inferred | `CORE` plus explicit boundary |
| Present-core alpha route | phi ladder and trace class | required `phi^3` carrier is absent; present-core Dixmier route is impossible | `NO-GO-CLOSED` |
| Present-core Higgs condensation | return operator and polynomial projectors | all present-core projectors commute; condensation requires a new noncommuting primitive | `NO-GO-CLOSED` |
| Inductive spectral triple | algebra-level tower | embeddings exist; Dirac-compatible isometric `J_N` is not present-core | `PASSPORT-CLOSED` |
| Naked A4D smooth seed | canonical star action | exact quadratic Einstein seed and designated smooth IR response | `CORE` within stated scope |
| Naked A4D all-sheet response | curved stationary connection family | branch-independent normalized metric response is false | `NO-GO-CLOSED` |
| A4D physical quotient | `L=4` real carrier | ranks and pre-quotient split are exact; a period-lifted gauge map is absent | `PROOF-TARGET` with named primitive |

## 3. The A4D boundary theorem

For every torus size `L=4m`, there is a real analytic family

\[
K(t)=(U(t),I,U(t)^{-1},I),
\qquad U(t)=\operatorname{Cayley}\bigl(t(B_1+B_2+B_3)\bigr),
\]

with all independent connection Euler equations equal to zero at the flat
metric, while its metric response is nonzero. At `t=h^2`, the exact local
response satisfies

\[
h^{-2}E_Q(\eta,K(h^2))(0)[q_{11}]
 =-\frac{4}{4-3h^4}\longrightarrow -1.
\]

The smooth identity branch has zero response at the same metric. Therefore
no theorem asserting response equality for every connection-stationary sheet
can be part of the closed theory. The precise certificate is
`certificates/a4d_j2_uniform_coupled_normal_rescue_check.py` and passes 52
exact checks.

This is not a joint-vacuum counterexample: the curved family solves the
connection equation but not the metric/source equation. It is instead a
boundary theorem excluding all-sheet branch independence.

## 4. Quotient rule

The physical object is the descended metric/source operator on the declared
branch, not the raw set of all connection stationary representatives. The
quotient must keep three dimensions separate:

\[
d_A=\dim(\text{action family}),\qquad
 d_E=\dim(\text{independent Euler family}),\qquad
 d_P=\dim(\text{physical operator quotient}).
\]

Local Lorentz directions may be quotiented only through the registered
nondegenerate-solder orbit coordinates. Response-invisible connection
coordinates must not be called gauge merely because their metric response is
zero. The `L=4` carrier census therefore remains a finite exact
pre-quotient result until a registered period-lifted gauge map is supplied.

The designated smooth branch remains admissible and carries the owned IR
response. Its theorem is branch-scoped. It does not quantify over the curved
stationary family above.

## 5. Remaining load-bearing primitive

The only unresolved internal A4D primitive required for a stronger quotient
claim is:

`PERIOD_LIFTED_GAUGE_MAP_TO_L4_QUOTIENT_CARRIER`

It must map the registered gauge image to the `L=4` quotient-coordinate carrier
and prove compatibility with the metric/connection split. Until then, the
physical null dimension after that gauge quotient is not computable and must
not be guessed.

The external spectral-triple, smooth quantum metric, and physical
representation interfaces remain named passports. They are not silently
promoted to CORE.

## 6. Final status

The D0 theory is closed at its declared boundary: the condensed core,
canonical refinement, `pi_0` branch-defect result, present-core maximality
no-goes, and A4D smooth seed are classified. The stronger A4D all-sheet
response theorem is closed negatively. One narrower A4D quotient extension
remains a named proof target rather than an unnamed blocker.

This artifact does not claim continuum Einstein equations, a unique nonlinear
connection, Higgs condensation from present-core data, Dirac-compatible
inductive spectral triples, or physical mass/Yukawa clustering.

## 7. Reproduction commands

```bash
python3 04_CERTIFICATES/vp_total_closure_board.py
python3 04_CERTIFICATES/vp_final_research_closure_map.py
python3 04_CERTIFICATES/vp_verified_closure_protocol.py
python3 04_CERTIFICATES/vp_fibonacci_bratteli_refinement.py
python3 04_CERTIFICATES/vp_canonical_refinement_scale.py
python3 04_CERTIFICATES/vp_condensed_phi_vacuum_cut_project.py
python3 04_CERTIFICATES/vp_pi0_branch_defect_generation.py
python3 04_CERTIFICATES/vp_alpha_profinite_tower_nogo.py
python3 04_CERTIFICATES/vp_higgs_condensation_present_core_maximality_nogo.py
python3 04_CERTIFICATES/vp_inductive_spectral_triple_tower.py
python3 02_REGISTRY/research/certificates/a4d_j2_uniform_coupled_normal_rescue_check.py
```
