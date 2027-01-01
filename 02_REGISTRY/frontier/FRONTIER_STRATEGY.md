# Choosing the next calculation

For the physical argument, use [the closure architecture](../research/D0_GR_CLOSURE_ARCHITECTURE.md)
and [the single-execution spine](../research/D0_GR_CLOSURE_ARCHITECTURE.md#single-execution-from-first-distinction-to-field-equations).
For a particular result, start with a claim or an old label.

```sh
python3 -B tools/research_find.py --claim D0-LEPTON-SHELL-GREEN-RESOLVENT-001
python3 -B tools/research_find.py --claim D0-COSMOLOGY-REHEATING-TO-CMB-CLOSURE-001
python3 -B tools/gr_assembly.py firewall
```

The first query finds a finite resolvent. The second locates an open question
about a physical transfer. The last lists the inputs to the actual GR argument.
Only a demonstrated application to that argument can make a topic a GR prerequisite.

## Read the results

| Question | Reusable result | Still to establish |
|---|---|---|
| [Continuation](continuation_frontier.csv) | Finite calculations on particular carriers | Check whether the same preparations, readings and costs justify an application. |
| [Roles and operators](role_operator_frontier.csv) | Label symmetries and their obstructions | Specify the physical structure choosing the comparison or readout. |
| [Gauge and matter](gauge_matter_frontier.csv) | Finite resolvent and conditional charge row | Identify branches, matter representations and physical labels. |
| [Higgs and phason](higgs_phason_frontier.csv) | Polynomials in the return commute with it | Derive a physically required noncommuting projector before computing a nonconstant orbit. |
| [Alpha and the trace](alpha_dixmier_frontier.csv) | The summable tower has zero logarithmic coefficient | Establish a different operator and a justified trace if a nonzero coefficient is required. |
| [Symbolic dynamics](toral_markov_frontier.csv) | Periodic counts and matrix relations | Give the partition, coding map, boundary relation and measure on the same space. |
| [Cosmology](cosmology_frontier.csv) | Conditional transfer formulas and finite spectra | Derive a smoothing prescription and identify the observable with independently specified calibration and data. |

In these seven tables `claim_id` resolves to [claims.csv](../claims.csv).
A `local_label` preserves the original spelling even if several labels now
point to the same result. A blank `claim_id` denotes a local question with no
separate release. `depends_on` gives search terms for related inputs.
`exact_missing_artifact` describes an open step. The historical column
`is_global_blocker` marks a `PROOF-TARGET` **within that table**.
[Validation](../../tools/frontier_links.py) compares the status, Lean module,
certificate and identifiers with their sources.

## Test the smallest consequential difference

Keep the task and initial state fixed. Try an allowed alternative that preserves
what the current proof tests. If it changes the required observable, identify
the missing condition. If it does not, test the whole family or prove a
bound in the required norm. Distinguish action parameters, independent field
equations and the operators remaining after constraints and gauge reduction.

An example is [Book 02 §02.15.4](../../01_BOOKS/BOOK_02_MATHEMATICAL_PROOF_SPINE_AND_INVARIANT_CALCULUS.md#02154-afgns-tower-and-its-formal-boundary).
On the same directed edges two transition rules give the same averaged first
step. Their two-step return probabilities differ. This local test separates a
single matching statistic from equality of future response. The admissible
readings and full price in §7 require a separate physical proof.

The [ten topic summaries](closure_frontier.csv), [selected results and their
open applications](research_closure_map.csv) and [scoped exclusions](no_go_atlas.md)
give starting points. Before undertaking work check [active assignments](../../00_WORK/README.md),
the [closure contract](../CLOSURE_CONTRACT.md) and [verification procedure](verification_protocol.md).

The [previous proposals](https://github.com/gvakhrushev/d0_15/blob/be88bf4e895fbc15e12269d47662cc7f318efdf3/02_REGISTRY/frontier/FRONTIER_STRATEGY.md)
remain available for comparison. An AF trace alone supplies no residue
normalization. Memory capacity needs a unit calibration. Quantum metric
convergence and observation of a spectral tilt each require additional data.


## Reading the summary tables

The A–J status describes the first claim in that row. A related claim can have
a different status. The [five operator questions](root_operator_frontier.csv)
give the scope of each obstruction and the next required argument.
The [seventeen selected results](research_closure_map.csv) retain their
[original selection](https://github.com/gvakhrushev/d0_15/blob/be88bf4e895fbc15e12269d47662cc7f318efdf3/02_REGISTRY/frontier/research_closure_map.csv).
For the proposed spectral triple the reusable result is the trace isometry.
The proposed application remains a separate `open_target`.
`required_for_proposed_extension` applies only to the indicated route.

- [Core inventory](core_completion_inventory.csv) names six scoped exclusions,
  the finite resolvent and their summary. The status of a conjunction applies
  to its stated components.
- [Passports](passport_index.csv) specify requirements. The [external
  references](external_passports.csv) distinguish assumptions, conditional
  bridges and open claims. A related exclusion indicates scope. It need not
  prove the necessity of the external method.
- [Extension inputs](extension_primitives.csv) include combined requirements.
  The [earlier labels](external_primitives.csv) link to their catalogue entries
  where available. Two local labels have no entry in the larger catalogue.
  In the [matrix](extension_primitive_independence_matrix.csv) `independent`
  means no direction is recorded in the [relation](extension_primitive_derive_edges.csv).
  Its [pair annotations](extension_primitive_pair_justifications.csv) distinguish
  the proposed inputs. A mathematical independence claim needs a further proof.

`python3 -B tools/validate_repo.py` checks the summary references against the
registry. Use `python3 -B 04_CERTIFICATES/vp_total_extension_primitive_minimality.py`
to inspect the declared relation and its mutation tests.
