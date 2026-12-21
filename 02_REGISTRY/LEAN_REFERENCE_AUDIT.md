# Lean reference and statement audit

## Current checks

`python3 -B tools/audit_lean_claim_references.py` looks for each short name in
the modules listed on its own row, ignoring comments and strings. There are no
permitted missing names. The generated claim map is checked against the built
modules from `03_FORMALIZATION` using `lake env lean tools/CheckClaimReferences.lean`
after the `D0.All` build. Each reference must match exactly one exported name
by complete namespace suffix. This catches both missing and ambiguous names.

The same command resolves every assumption by its full Lean name and
defining module. For each theorem named by `used_by_theorem` it follows
references in elaborated types and bodies through the `D0` namespace to
the registered assumption. A claim ID in that column denotes scope only.
For every `LEAN_PROVED_WITH_BRIDGE_ASSUMPTIONS` row, at least one listed
declaration must reach each declared assumption. Two examples illustrate
why these checks are separate.

- [HST](../03_FORMALIZATION/D0/Probability/HSTExternalInterface.lean)
  occurs in the archive kernel existence theorem. The entropy uniqueness
  proof for a given kernel can be used independently.
- The [Smith record](../03_FORMALIZATION/D0/Bridge/Assumptions/SmithOnePositive.lean)
  has a lemma that returns its input. The [multipartite quotient
  calculation](../03_FORMALIZATION/D0/Combinatorics/MultipartiteLorentzian.lean)
  uses no converse characterization.

The check establishes a syntactic path only. An argument can receive
the conclusion as a hypothesis. Read the statement, its proof and the
application before treating any assumption as necessary or discharged.

The [cubical differential](../03_FORMALIZATION/D0/Geometry/ArchiveCubicalDifferential.lean)
defines `dForward` and proves degree raising and nilpotency. The
[weighted proof](../03_FORMALIZATION/D0/Geometry/ArchiveWeightedExterior.lean)
now supplies the registered `archive_naive_weighted_degree_leakage_nogo_owner`.
At every depth and for any strictly positive nonconstant site weight, a
scalar unit probe gives a nonzero two-form entry of the square. Its
`#print axioms` lists `propext`, `Classical.choice` and `Quot.sound`.
The older scalar example remains available to replay its historical
diagnostic. The obstruction concerns multiplication on the left by the
site factor only. It does not single out a unique Hodge modification.

## Findings at the November snapshot

The table records the sources at `e96eb6a732f86203b4a921239334de82f99197a1`
on 26 November 2026 and the first corrections. Use the
[current registry](claims.csv) for the owning modules and precise scope.

| Claim | Finding on checked source |
|---|---|
| `D0-ARCHIVE-1D-COCHAIN-REFINEMENT-001` | `b1_isometry` and `intertwining_d_b0_eq_b1_d` are absent from the owning module. `mass_trace_ne_edge_trace` and `archive_1d_cochain_refinement_owner` prove properties of two declared numeric trace constants. |
| `D0-ARCHIVE-REFINEMENT-HODGE-WEIGHTS-001` | `hodge_mass_trace_sum` is absent. `total_hodge_gram_trace_sum_eq` proves the numerical sum for a defined constant, while the owner packages selected numeric values and a cardinality. |
| `D0-SEDENION-BRANCH-THREESET-SCAFFOLD-001` | The recorded `sedenion_branch_threeset_scaffold_owner` was not found in the declared module. It has been replaced by `branch_label_s3_scaffold`, with the scope of its finite label theorem stated in the registry. |
| `D0-TRIALITY-SEDENION-S3-DISJOINTNESS-GUARD-001` | The recorded `triality_sedenion_s3_disjointness_guard` was not found in the declared module. `bare_threeset_insufficient_for_sedenion_realization` proves a specific finite ambiguity. Its relationship to a triality intertwiner requires separate verification. |
| `D0-ARCHIVE-CUBICAL-COCHAIN-CARRIER-001` | `card_cubical_cochain_carrier` and `cubical_betti_sum_eq_sixteen` were not found in the declared module. The registry now names `total_betti_sum` and `archive_cubical_cochain_carrier_owner`, with the limits of their statements recorded. |
| `D0-ARCHIVE-CUBICAL-COBOUNDARY-001` | `d_squared_eq_zero` was not found in the declared module and was removed from the references. The retained owner proves a count, a cardinality and a proposition applied to `true`; its statement does not construct the differential in the module prose. |
| `D0-ARCHIVE-METRIC-MEASURE-HODGE-LIFT-001` | `metric_measure_hodge_lift_owner` was not found in the declared module. The registry now names `archive_metric_measure_hodge_lift_owner`, consistent with the previously recorded scope. |
| `D0-ARCHIVE-NAIVE-WEIGHTED-CAR-DEGREE-LEAKAGE-NOGO-001` | `archive_naive_weighted_degree_leakage_nogo_owner` was not found. The module contains `archive_naive_weighted_car_degree_leakage_nogo_owner`; its statement must be checked before inferring the full prose claim. |
| `D0-MATTER-LOCALIZATION-OBSERVABLE-CANONICITY-001` | `matter_neutrality_m1_forced` was not found and was removed from the references. The retained owner proves a constant total readout on a class whose definition already assumes a zero source sum. |

The [archive certificate review](ARCHIVE_CERTIFICATE_REVIEW.md) records
the original finite controls. The [four-point example](research/sources/d0_weighted_leakage_2026_11_27/RESULT_RU.md)
and the [first-level CAR witness](research/sources/d0_weighted_leakage_2026_11_27/RESULT_STRUCTURAL_RU.md)
are independently replayable special cases.

The named `triality_sedenion_s3_disjointness_guard` now exists in its registered
module. It constructs two actions of the same six-element permutation group,
proves the natural action has a bijective self-intertwiner and that there is no
injective intertwiner from that action to the trivial one. This establishes
the originally stated logical boundary that equal group order alone does not
identify actions. The proof does not construct Spin(8) triality or the Brown
sedenion action and does not decide whether those particular actions admit an
intertwiner. The [independent finite comparison](research/sources/d0_s3_action_comparison_2026_11_27/RESULT_RU.md)
is consistent with this scope.
