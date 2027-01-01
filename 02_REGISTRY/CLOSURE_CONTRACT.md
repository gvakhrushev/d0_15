# How to read and close a D0 claim

**Start with the exact statement.** A row can contain a proved lemma, a
conditional application and a still open physical question. Use only the part
whose hypotheses hold in your application.

```sh
python3 -B tools/research_find.py --claim D0-M1-UNIVERSALITY-001
python3 -B tools/research_find.py --claim '§07.31a' --limit 20
python3 -B tools/research_find.py --claim ASSUMP-HURWITZ-GOLDEN
python3 -B tools/research_find.py --claim D0-JONES-SLOT-SELECTOR-001
python3 -B tools/research_find.py --claim 'hodge' --limit 5
python3 -B tools/research_find.py --graph D0-SCENE-001 --to D0-Q8-DEDEKIND-MINIMALITY-001
```

## Find the evidence

| Question | Source | How to use it |
|---|---|---|
| What is asserted? | [Claims](claims.csv) | Read `section`, both status columns and `notes` together. Use the exact theorem statement or test domain to resolve scope. |
| Which assumptions travel with it? | [Assumptions](assumptions.csv) · [review](assumption_review.csv) | Compare the IDs declared by the claim with the rows naming it from the other direction. Tags are suggestions for review. Inspect hypotheses even if both lists are empty. |
| Do two arguments share a premise? | [Route review](forcing_routes.json) | The individual claim view lists linked arguments and counterexamples. Compare the conclusions, then withdraw the shared input. A new selection rule needs justification of its own. |
| Does a step use a particular input? | [Conceptual links](presupposition_edges.json) | `--graph` traces recorded uses, including conditional ones. It lists comparisons separately. For example the scene counts survive a change of multiplication. Follow the historical line reference to review the original rationale. |
| Where should I start reading? | [Book sections and ID mentions](book_claim_coverage.csv) · [older labels](aliases.csv) | Follow the explicit section and line to the relevant argument. The ID may occur elsewhere or only in the registry. An old label acquires a target only through an explicit mapping. |
| What can be checked? | [Lean locations](LEAN_REFERENCE_AUDIT.md) · [support modules](formal_support.csv) · [certificate inventory](CERTIFICATE_INVENTORY.md) | Check the quantified statement, exact inputs, execution mode and controls. Code under `04_CERTIFICATES` may also implement a negative example or an open test. |
| Has the result been applied? | [Research ledger](RESEARCH_LEDGER.md) · [GR assembly](gr_assembly/VIEW.md) | Historical dispositions and conceptual links locate prior work. Positive GR use requires an accepted application on the specified carrier or a proved transport. |
| Who is doing the work? | [Manifest](../00_WORK/manifest.json) · [open PRs](https://github.com/gvakhrushev/d0_15/pulls) | Some live drafts still have planning rows on main. Files in `frontier/` are topic records. |

Earlier arguments and corrections remain in [the registry before the book
review](https://github.com/gvakhrushev/d0_15/blob/be88bf4e895fbc15e12269d47662cc7f318efdf3/02_REGISTRY/claims.csv).
Follow a claim by its ID. A line in an earlier snapshot can refer to a
different statement today.

The [former certificate directory](https://github.com/gvakhrushev/d0_15/tree/8a2e9d97b2d5300210047c01ca745796a03329ad/05_CERTS)
preserves the four superseded CVFT F4 and F7 programs, the alpha residue
split and the five-primitive lepton test. Use the replacements named in
`python_cert`. In particular, the old feedback check confused eigenvalues
with singular values. The [earlier assumption list](https://github.com/gvakhrushev/d0_15/tree/8a2e9d97b2d5300210047c01ca745796a03329ad/04_VERIFICATION)
(`EXTERNAL_ASSUMPTION_REGISTRY.csv`, rows 25–27)
also discusses general real quantum composition, the absence of extra
fermions and lepton matching. These remain restrictions on the proposed
interpretations. The current [Lean assumption list](assumptions.csv) has
a narrower scope.

## Updating the registry

Edit the claim, assumption, book or manually maintained alias target.
For each claim choose one numbered heading in `section`, for example
`§07.31a`. Write the books in `book` as `BOOK_07` or `BOOK_03/07`.
Order in a list carries no priority. The section selects the starting
point for reading, even if the proof is entirely in code. Metrology and
Lean metadata keep their labels and have no primary book.
Use `python3 -B tools/research_find.py '§07.53'` to open a section even
when it has no registered claim. `--claim '§07.31a'` looks up the exact
section in the registry. A text match shown separately adds no status.
Local links refer to files in the checkout. The `pinned` list in JSON holds
citations to specific repository revisions. The search does not fetch them.
Use `--claim ID` to see the scope, actual ID occurrences and source locations
together.

Run `python3 -B tools/validate_repo.py --refresh` from the repository root and
review the diff. It updates the combined book index, assumption
review, alias line references, Lean import list, Lean claim map, work status
and the managed section of the root README. Without `--refresh` the same
command checks for drift without writing. The [GR assembly](gr_assembly/README.md)
has a separate acceptance procedure.

## Status and scope

`lean_status` records the kind of evidence or outstanding formal work.
`LEAN_PROVED_WITH_BRIDGE_ASSUMPTIONS` carries explicit premises. A
`PYTHON_CERTIFIED` row can concern a finite model, a comparison or a
procedural check. A named Lean file can also contain a definition relevant to
an open target. The independent `release_status` column describes scope.

| Release value | What can be used |
|---|---|
| `CORE-FORMALIZED` | The internal result with its exact quantified hypotheses. |
| `CERT-CLOSED` | The certified calculation on its specified domain. An infinite family requires a proof covering the family. |
| `NO-GO`, `NO_GO_PROVED` | The named obstruction in the tested class. Preserve the allowed alternatives and every fixed input. |
| `BRIDGE-ASSUMPTIONS-EXPLICIT`, `CORE_BRIDGE_SPLIT`, `BRIDGE-CALIBRATION` | Carry the unproved connection or calibration explicitly. Separate any unconditional part. |
| `EMPIRICAL-PASSPORT`, `PASSPORT-CLOSED` | Check which data, selection, error model, decision criterion and replay are actually available. A recorded protocol can report a failed comparison. |
| `EXTERNAL-BACKGROUND`, `FORMALISM` | External context or definitions. |
| `PROOF-TARGET`, `OPEN` | The stronger conclusion still needs the stated input, even when a supporting lemma is proved. |
| `DEPRECATED` | Follow the correction or successor named in the row. |

The [status model](../tools/d0_status_model.py) preserves these distinctions.
[Book 05](../01_BOOKS/BOOK_05_VERIFICATION_STATUS_AND_CERTIFICATE_DISCIPLINE.md) explains the evidence standard. A score, a successful build
or a count of closed rows cannot establish a new implication. Report skipped
checks, missing data, open targets and execution failures separately.

## Global stop rule

Classify each essential choice as an internal result, a scoped obstruction,
an explicit external interface or an empirical test. The classification
target is zero unclassified essential choices. A positive conclusion still
requires every one of its hypotheses. A named missing interface remains open.

Before repeating work, identify a changed input or the specific application
that an existing result cannot yet supply. Check whether distinct actions
give different physical equations after constraints and gauge reduction.
A proved equivalence of complete responses may suffice. A bound needs a
separate proof of attainment when the conclusion concerns the actual process.

## Foundation, interpretation and theorem transfer

[Verification and transfer](research/D0_GR_CLOSURE_ARCHITECTURE.md#from-m1-to-action)
are separate accepted steps. For an interpretation, exhibit the state map,
programs implementing operations, future tests and the map of outcomes.
Then prove the interpreted hypotheses on the actual objects. Encoding the
target equation as an admission condition would assume the conclusion.

## Native minimality and continuation

Compare executable alternatives with the same complete initial state, task
and constraints. Fix duration only when the task does. Replacing a retained
history must preserve its required readable distinctions. Account separately
for redundant representation, generated history and a new independent input.
Description length, memory size, executed steps and physical cost can differ.

In [ProspectiveExecution](../03_FORMALIZATION/D0/Foundation/ProspectiveExecution.lean#L147-L157),
optimality is assumed. To derive a law, establish why nontrivial continuation
is required or favoured and why the actual process pays the full proposed
price. Separate a weighted law, its limit, stationarity and strict minimization.

For [GR](research/D0_GR_CLOSURE_ARCHITECTURE.md#single-execution-from-first-distinction-to-field-equations),
compose `verification_core`, `theory_transfer`, `gr_operational_realization`
and `positive_gr` on one physical family. Preserve preparation, record,
clock, complete sources, independent variations, boundaries, gain, norm
and both directions of refinement. The raw-response problem has a separate
contract. `GR_closed=false` while the physical inputs remain open.

## Feedback operators

In [Book 03](../01_BOOKS/BOOK_03_FINITE_ACTION_OPERATORS_AND_SCENE_DYNAMICS.md#0325-cvft-master-bootstrap-action), $P_N$ is a projector,
$F_N=P_NU_N^\dagger Q_NU_NP_N$ measures transfer into the complement and
$R_N=D_N^\dagger D_N$ is a positive readout. A nonzero complement need not
be reached. Use the resolvent on its actual domain and the trace expansion
of $-\log\det(I-zF_N)$ on its convergence domain. A positive $F_N$ alone
does not supply complex mass or width poles. Feedback pressure is
$P_{\rm fb}=\beta^{-1}d_V\log Z_N$ in the stated convention.

Freeze the observable, roots, windows and calibration before an empirical
comparison. Declare fitted quantities including $H_0,\Omega_m,r_d$. A
changed kernel or a fit after looking at SPARC or DESI requires a separately
identified test. Preserve negative results and the original inputs.

## Interface stability and verification

Use stable imports and the [validation budget](../00_WORK/README.md#validation-budget).
When an input changes, check its consumers. The assembly's `impact` query
selects candidates for review. It neither runs the checks nor tracks every
dependency in the repository. Follow the [working contract](../AGENTS.md)
for proof changes, independent acceptance and publication.
