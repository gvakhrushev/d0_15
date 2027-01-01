# D0 to GR assembly

Use this layer to find the next missing transition, its current owner and the
results that can actually be substituted into the derivation. The
[architectural route](../research/MEMO_A4D_RESOLVED_AFFINE_PROGRAM.md#architectural-objective)
owns the argument. [VIEW.md](VIEW.md) is a generated composition overview.
Claims, proof owners, the work queue and live GitHub execution keep their
existing authorities. No graph label by itself promotes a scientific claim.

For the [current scientific gate](#current-scientific-gate) use the evidence for the same family.
The [evidence register](../research/sources/d0_gr_2026-11-18/FOLLOWUPS_RU.md) traces the earlier
questions and calculations. The [22 October notes](#research-notes-from-22-october) retain their dated scope.

## One family and the stop rule

[Scope A–D](../research/A4D_SCOPED_NATIVE_KAPPA_CONTRACT_2026_11_03.md) fixes
the question. The [Russian guide](../research/D0_RESEARCH_MAP_RU.md#когда-вывод-ото-закончен)
states the finish criteria. Use the same application and its existing hypothesis
map throughout. No separate progress table is kept.

```sh
python3 -B tools/gr_assembly.py finish
python3 -B tools/gr_assembly.py firewall --cached
python3 -B tools/gr_assembly.py finish --lean --base origin/main
python3 -B tools/gr_assembly.py finish --require-closed
```

1. Stop if `finish` returns `stop: true`. For a derivation, select an open key
   with `finish --target NAME`. Follow the author's remaining inputs in order.
   Quote the selected key's exact text returned by `--target` in the proof,
   derive it and change the end-to-end replay. Preserve the existing quotation
   for a removed §7 bullet when `first_author_quote` is present. After the last
   bullet, a new retained quote and derivation can still go to review.
2. A quote is a **request for review**. Do not quote it twice. In the existing
   hypothesis map bind the claim to published evidence with an excerpt containing
   the quote and derivation. A proposal retains its hypotheses until this step.
   For a reviewed change of route use an independently pinned exclusion for the
   same work and carrier. Keep the remaining physical inputs. A repeated negative
   question or a new label for the same result earns no step.
3. The Git comparison preserves the declared GR goal, methods and interfaces.
   It covers §7, its followups, D0_GR research notes and the active archives
   `d0_strategy_2026_12_21` and `d0_paid_existence_2026_12_21`. CI compares the
   PR merge tree to the base on every branch. The original #334 history also
   retains its per-commit check. Standalone work elsewhere keeps its own scope.
4. Once a step is accepted, use the next open consumer of that result. Stop when
   the existing assembly discharges GR. A reviewer must check physical necessity,
   exact units, the whole variational domain and the same carrier or proved
   transport. A successful command cannot sign the decision or change a claim.

[GRFinish.lean](GRFinish.lean) is a conditional consumer of the existing
`D0GRExecution.first_reading_iff`. It proves the count equivalence on all copies
and signs, transfers vanishing residuals through a right inverse and proves
both implications and existence of a curved history from `Limits`, `Admission`
and `Work`. Copies are nonempty. An off-shell limit supplied by `Limits`
provably has a nonvanishing weighted residual. On this route, the error
after division by the actual positive gain
is weighted by `1 + ‖lift‖`. The concrete fields, norm, projection, reading
obligation and analytic estimates require physical and mathematical review.

For the [paid interval in §7.7с.2](../research/D0_GR_CLOSURE_CONTRACT_RU.md#77с2-как-проверить-оплату-по-номеру-выдачи),
`Family.fromPaidCalls` applies that same theorem. The three overlaps give a
common normalization. `paid_interval` then fixes the charges from disclosure
to delivery. `hidden_child` uses the full contraction on both columns.
`PaidInterval.estimate` still needs the actual analytic estimate on that stage,
including the first charge. Its weighted decay is an explicit hypothesis.
A direct proof of `Work` remains sufficient.

[The Lean check](../../tools/CheckGRFinish.lean) traverses elaborated proof
dependencies. New disconnected consumer lemmas and changed disconnected §7
proofs fail. Older unused lemmas are left in place. A stronger application may
define `D0.GRFinish.selected : Family` and prove `D0.GRFinish.realization` with
the same conclusion for that family, removing at least one physical premise.
The checker prints `remaining_inputs` and accepts them only in their original
order. With `--base` an application cannot restore an input already eliminated.
Syntactic reachability does not establish the validity of the interpretation.

## GR progress

The transition from `331544d8a` removes internal decisions and reports
the full loss of credit. [The withdrawal check](../../tools/gr_withdrawal.py)
requires the same applications, hypotheses and evidence, deletion of all
internal decisions and only the stated citation changes in §7 and its index.
This change can be presented in Draft. It gives no new credit and cannot
pass the Ready or `--require-increase` checks.

[VIEW.md](VIEW.md) shows the current share of mandatory GR obligations
discharged by externally accepted applications. For a fixed goal take
the union of required steps within a method and the intersection across
alternative methods. Include the final composition itself. Each distinct
obligation counts once, including shared prerequisites. The denominator is
fixed for a comparison. Changing the goal, methods or interfaces invalidates
the comparison. The numerator uses the existing assembly's accepted
witnesses with all inputs discharged. A proposed result, retained assumption,
test count or reviewed exclusion contributes zero.

```sh
python3 -B tools/gr_assembly.py progress
python3 -B tools/gr_assembly.py progress --base origin/main --ref HEAD --require-increase
python3 -B tools/gr_assembly.py progress --cached
```

With the shift to external review all 18 applications and two exclusions
previously credited by internal decisions return to proposed status.
The score counts external decisions on 16 mandatory obligations. The change
in score measures withdrawn credit. It changes no physical hypothesis.
`finish --require-closed` fails while any obligation is outstanding.

The first command lists the open steps and the decision, reviewer and digest
for each accepted witness. The second compares two Git trees. The third
compares HEAD and the index. Use the cumulative PR comparison at Ready.
The decision uses strict set inclusion, so a gain cannot offset a loss.
A 100% score requires the accepted final GR composition. There is no estimate
of elapsed effort or automatic change to a public scientific claim.

Every PR gets a GitHub Actions summary with its base, checked tree, change
in percentage points and newly accepted steps. The GR research gate checks
both registered tasks and actual changes, including the shared §7 line,
GR research files, gravity and A4D proofs, active GR archives and applications.
It includes the pilot's `direct/` and `open/` results and research source
directories cited by the assembly, even for a new file with a neutral name.
The pilot's administrative tools and general books stay outside this rule.
A CONTROL label cannot exempt a research change. Put research in the
registered paths and declare its owning task. General programme policy,
CI and unrelated work receive the same summary without a growth condition.

Use a Draft to present the proof and obtain independent review. Pin the
published proof and review commits in the existing application there.
Only then mark it Ready. A GR research PR with no new accepted step fails
at Ready. A lost acceptance fails even in Draft. Reviewed exclusions remain
visible for the next attempt. The separate scope and Lean checks still apply.

### Recovery of the historical working copies in PR 488

On 29 December 2026 the owner authorised removing the 2,852 redundant
copies from the default checkout after checking their recovery. This
[one transfer](../../tools/gr_archive.py) requires PR 488 at
`256d3d715bcd45230117f159df82b8ba2faa845f`, the actual merge parents and
an exact fingerprint for the deletions and three recovery guides. The
tag `d0-recovery-20261224` must point to
[`a66b2e734`](https://github.com/gvakhrushev/d0_15/tree/a66b2e73421a3cf476c90e0e74a32f2bb21a8a1f/90_ARCHIVE).
The three original directories must match that tree before transfer.
A changed path, object, file mode or guide blocks the transfer.

Fetch the tag before running `python3 -B tools/test_archive_recovery.py`
in the reduced checkout. The original files and their instructions remain
available with `git worktree add --detach ../d0-recovered d0-recovery-20261224`.
This decision concerns storage only. Scientific decisions stay unchanged
and the progress measurement gains no credit.

### Verified draft material

A researcher can inspect supporting work on main without assigning it to an
accepted application. The repository owner authorised this publication route
on 29 December 2026. It applies only after the declared family is complete.
The receipt covers a particular collection of files. It carries no scientific
credit, changes no physical premise and leaves `GR_closed=false`.

1. CONTROL checks the sources, records the original revisions, inspects the
   scope, repeats the applicable tests and discloses any limits in a visible
   draft notice. Keep original observations, failed runs and expected outputs.
   Check the exact candidate against the current base. Independent scientific
   review remains necessary for any claim about the accepted proof.
2. Pin the reviewed file changes in this guide in a separate change **before**
   delivery. The fingerprint is SHA-256 over the entire unabridged, NUL-delimited
   raw Git diff, with renames disabled. It includes both object IDs and both
   modes. See [the implementation](../../tools/gr_drafts.py). An unrelated
   addition, a changed byte, a removal or a changed file type invalidates it.
3. Use a CONTROL-PLANE PR with a single line such as `Draft-Material: december-b`.
   Keep the scientific status visible in the files after merge. Before Ready run
   the standard progress comparison and the command below with the batch name.
   CI reads the receipt from the base of the comparison, checks the entire merge
   result and requires identical accepted witnesses. All normal structural checks,
   the size budget, the scientific firewall and the applicable replays still run.

```sh
python3 -B tools/gr_assembly.py progress --base origin/main
python3 -B tools/gr_drafts.py december-b --base origin/main --ref HEAD
```

**Clocks, order and retained comparisons in [#535](https://github.com/gvakhrushev/d0_15/pull/535).**

> **Research draft.** No external scientific acceptance. `GR_closed=false`.

The [second snapshot](https://github.com/gvakhrushev/d0_15/tree/b02037bd58afb75ab28657960ee69df6a6aa4667/02_REGISTRY/research/sources/d0_condensed_observations_2026-12-29)
uses the exact earlier files from [#598](https://github.com/gvakhrushev/d0_15/pull/598).
It checks how a common clock and separate clocks affect the cost of recording order.
The comparisons assume access to the chosen records. Deriving that access
from M1 and supplying a physical clock remain open.

The December batches add regular files in the study of 25 December. The first
also adds the two navigation links in the research map and the research guide.
The [source index](../../90_ARCHIVE/d0_consolidation_2026_12_23/README.md)
pins the original branches. These permissions exclude changes to §7, its
replays, the two active archives, the claims and the assembly. Neither a PR
label nor a digest supplied in a PR description grants permission. The command
`progress --require-increase` keeps its strict meaning and fails at zero gain.

| Batch | Reviewed change (SHA-256) | Contents |
| --- | --- | --- |
| `comparison-funding` | `b42027b491c65f67107526d861f6627b4fcc9a57a70eefbb6c73090c91a38607` | Late reading and funding windows in [PR 535](https://github.com/gvakhrushev/d0_15/pull/535) after [PR 611](https://github.com/gvakhrushev/d0_15/pull/611) |
| `comparison-reserve` | `3ab1cb62b72e15ade31cb14d7d8bbeeb6c64ee512c3bbc436a9893c375ad10b4` | Four revisions on late comparisons in [PR 535](https://github.com/gvakhrushev/d0_15/pull/535) following [PR 609](https://github.com/gvakhrushev/d0_15/pull/609) |
| `december-b` | `0b43411e51333bae73899e5faa390d2191b16b4becf41430c966b76bf7460fd6` | B1, B2, B4, B44-front and the original study (993 paths) |
| `december-c` | `f4d15c57a9dd42ddd7553604692ee8dbd79a0a116e7087270e36ab5668990561` | C1 through C12 (1370 paths) |
| `december-d` | `c6287c177b29da19b04abb97a4dfb760cea03589838b5d97739c98d3f8b2cc63` | D3, D4 and D8 through D23 (962 paths) |
| `core-fixed-grid-readout` | `335f07c430479d8af11520f9c218ee494c996a8ef52180bb5cc4e4aa64b7bb3f` | Fixed scalar readings and transfer errors between finite torus grids (7 paths) |
| `core-frame-response` | `1d704249e65481977a2d16e902c4a897988c994468559f79f3be9518f9100f04` | Paired counts, scalar currents, frame response and chord calibration (10 paths) |
| `core-local-evidence` | `0769659891583a521e6ab704259058f9328f33711712921fec91924faeab55e1` | Local access, adaptive readings and 42 coordinate limits (8 paths) |
| `core-comparison-boundaries` | `cbc9ac528b1f8631d4a65f5679ba4c13cf6459eb8387f74ebacc71ef41cf4a97` | Frequency, recoding, saturation and capacity examples (7 paths) |
| `core-agreement-and-row-error` | `22d07e79ebcbc1f0c1c33957b186610c1cf4b46add47eddf55820376309e37e4` | Report agreement, fibre descent and a four-coordinate error estimate (8 paths) |
| `core-variation-focusing-and-mass` | `85c2109519a40c617d4a09bd33c500cc82acbbd3ab1cc975a265a067bb51c01c` | Metric variation, waves, focusing, ADM and Kerr–Newman examples (14 paths) |
| `core-support` | `45d313b118f8eac0e8a384ea85f9a5847340fa3c934d67229c9e2b39c0684ac5` | Scoped Core Paper modules, finite tests and reading guide (37 paths) |
| `core-grid-heat` | `c534949265304a93bb158496179b03169522d081f6d00fc065c8a43c3f45206f` | Matrix observations, heat sums, commutators and grid estimates (11 paths) |
| `core-flrw-series` | `e897981d966e05ca60246e28db7bfb095d41d4619fd51344a9ddea4153ee8b6b` | Spatially flat FLRW calculations and a prescribed infinite heat series (8 paths) |
| `core-typed-readings` | `8b2e72953c0e57ef9ef6557f92a77e950449eccea991f8d89cf3c6ea0feda77e` | Seven separate examples and a repeated finite norm predicate (8 paths) |
| `core-radial-action` | `9dc8dbddac2c47e5fb82bf2aec3905ff72bbc52063dcc5e20b40e36798ab0162` | Radial component identities and a product of prescribed heat series (8 paths) |
| `core-charged-series` | `405648bad88c56c65ca76460a1f6ebe01a0d2c2639e64e69523735bcca1b43aa` | Charged profiles, a fourth heat coefficient and an exact quartic (8 paths) |
| `core-friedmann-scaling` | `b7d36fd8d7ac84312c8eaf881f09e63c9410b8052af4913816b0e646478f459b` | Fluid equations on FLRW and a prescribed scaling law (8 paths) |
| `core-kottler-flow` | `188a8cd34969cbf9949a8e7b28202fe4b592a3fe7118ecfd5ba574bf9a0c67fb` | Kottler profiles and affine running with assigned coefficients (8 paths) |
| `core-rnds-quartic` | `ecca7b33027e31344d686774f474c34e10a0ae93b04ece5109b39637c9faf6cb` | Two charged roots and a prescribed quartic trajectory (8 paths) |
| `core-charge-rates` | `68830db807acc9ddc7b5a5424be7d9e9a5d44aab2b26c9b89c1e52206be6a92d` | Charged entropy derivatives and prescribed running rates (8 paths) |
| `core-condensed-metrics` | `da552a30b753cf4b8ae588dd15a4996012b05737aebf4a063f415db649d6ffd0` | Sequence completeness and finite grid state comparisons (8 paths) |
| `core-descent-and-metrics` | `6166008e434d2ef0f7a4e6d984521c66458a4243305fefb8d66ff18cf2c59606` | Metric descent, symmetric perturbations and pointwise model identities (8 paths) |
| `december-m1-one-reading` | `275bedeaa3b0ed9df3a12e217bf97044f6cc64b006b31150bbcecb2be0661574` | A single bounded reading and the letter clock in [PR 674](https://github.com/gvakhrushev/d0_15/pull/674) (3 paths) |
| `december-m1-fixed-comparison` | `50920ff53a6105620a989e95d915b7d258e79c296f54d0e68992757446d7545f` | A fixed reference and the signed comparison in [PR 676](https://github.com/gvakhrushev/d0_15/pull/676) (2 paths) |
| `december-m1-handover` | `de713768f17d1832ebb5d813ecdab3a567e1911882f5c09d0d7471e4e294cfda` | First handover and one conclusive comparison in [PR 687](https://github.com/gvakhrushev/d0_15/pull/687) (2 paths) |
| `december-m1-first-event` | `5c6d44e384eac3f163686b8eb1f453a06eaadf8bc80cd064ca7725072bf3e8ff` | Input dependence and evidence of transmission on a particular trial in [PR 704](https://github.com/gvakhrushev/d0_15/pull/704) (2 paths) |
| `december-m1-amplitude` | `6992a53cc8b2cb4be7ead1a2bca931cc6361874dc816c6cee7705b6dd945ab26` | Occupied addresses, amplitude and finite counterexamples in [PR 633](https://github.com/gvakhrushev/d0_15/pull/633) (3 paths) |
| `december-additions` | `161119d6c92b622d349a3898bef1f9851bbc89f7bb8759b01fa82f9a2f36b377` | C3, D8 and D10 working files with a draft notice and separate replay (12 paths) |
| `comparison-receipts` | `4796612ea95dbb5988fa22ec9d32110cc83e92dc5c54531512f2432e3d435cee` | Two prior bills and delayed credit in [PR 535](https://github.com/gvakhrushev/d0_15/pull/535) after [PR 632](https://github.com/gvakhrushev/d0_15/pull/632) |
| `comparison-clocks` | `2f025a24fabc371b94795c292046f004c76a0becbf65382bcd76f9a3c34e968e` | Clock and order checks in [PR 535](https://github.com/gvakhrushev/d0_15/pull/535) after [PR 598](https://github.com/gvakhrushev/d0_15/pull/598), six additions and eight revisions |
| `december-d18-d19` | `5e2b766435acde52ca4e87b3df583933754ea16979dc7216e3e5f288f45a7b5c` | D18 and D19 [original history](https://github.com/gvakhrushev/d0_15/commit/7621042d20d584ad1a559f29506fade9b1ca5848) and [verified delivery](https://github.com/gvakhrushev/d0_15/pull/571) (11 notes, 9 checks, 9 records, runner and notice) |
| `experiment-references` | `0e12d9ae27193be0e37a076ff557ab6ac35794dbf96ba8dff3e8204c5b544980` | Historical sources and the scope of finite experiments in [PR 630](https://github.com/gvakhrushev/d0_15/pull/630) |
| `affine-replay` | `b6f0c6922484e2a1b95cc160918c9ce40c559e704514d08bba986b724eeb193d` | Repeat just the three exact computations in [#566](https://github.com/gvakhrushev/d0_15/pull/566) (3 existing programs) |
| `december-links` | `274e9cf6b1ba6419bbc55b69eccd5c5ec010a88d2c3ec6aa5812c3e6058d6573` | Pin twelve research links and correct five line ranges in existing draft text (16 paths) |
| `core-published-examples` | `d7dfccd6a067d258dd558f9ce07e5137084b47c728bf02804eaf23353c12a924` | Locate the six published source files of Tracks 23 and 24 in the guide (one file) |
| `core-prefix-arithmetic` | `e1c061de3e8b1577610148188f221b4c2a87e4b7d7c2e7eedf7c27d766531dc3` | Preserve coordinate differences and matrix rank in the finite examples of Tracks 28 and 29 (2 existing programs) |
| `core-regressions` | `a6b903819493366e8b46e2741555620e2f355251a03b235c532caa46bce45d15` | Exact R5 bounds and numerical checks for Tracks 10, 21, 22 and 23, with their guide and inventory (7 paths) |
| `comparison-archive` | `d88fea7b0e0c85552f2217abde4c3bccace38fb44ea4f8f831d79007f879b8a8` | Preparation, observation and comparison from [PR 535](https://github.com/gvakhrushev/d0_15/pull/535), first reviewed snapshot (40 additions) |
| `december-m1-repetition` | `776a0c3cfe71eb7beb65bf40d03deef6365eb16a16c1f6bba8161cf710578d06` | Calibration and loss on the first handover in [PR 646](https://github.com/gvakhrushev/d0_15/pull/646) (2 paths) |
| `december-m1-two-signs` | `ff0bb5b09e64650bb37b9ac58f530902772a92e1a079696fcb451a04f12d978a` | Two signs on a fixed path and the obstruction for all routes in [PR 686](https://github.com/gvakhrushev/d0_15/commit/5e86afc9945a2bd7f8fe1d5d357109fa5f9195be) |
| `december-m1-finite-trials` | `e6b16b5964c7ba9cbfe5fc3ba84e597f5b5da4738288c04cfa6ba0c615d47db1` | Sampling limits with a chosen address, a retained slot or fresh pairs in [PR 707](https://github.com/gvakhrushev/d0_15/commit/29bda0f205a6cdcc5abf6c9fa5e2171d9049eb0f) |
| `december-m1-carried` | `90da5b12985ef6eba729c75cf960082876e2f0d13d063a2d04221fe42728b9d5` | Comparison after a change of readings in [PR 656](https://github.com/gvakhrushev/d0_15/pull/656) (3 paths) |
| `december-m1-substitution` | `783305b832d45e9d4164c08705a66b96a8e7c1b2e36d0ea1b18a01546baf67e8` | Order comparisons under controlled swaps in [PR 644](https://github.com/gvakhrushev/d0_15/pull/644) (3 paths) |
| `december-m1-jump` | `e1d66f238bc31088b65baaf03d8d83c7439133f57700865568f52f07977fb7b8` | D8 §§32–40 and their replay in [PR 625](https://github.com/gvakhrushev/d0_15/pull/625) |
| `december-b10c` | `62186cc1a790adac9837937ed063c7b01fa7621f2aeaa2e395a7b42b3deec900` | Check the B10c continuation after SVD failure, close the B9 input file and test the solver. Preserve all original logs (4 paths) |
| `december-b42` | `ce174c48bc358f41a9e07c3635dbe9e93abb2c3f647ed55f14f11b2fef7baf66` | Distinguish the five separate margin runs from the failing joint sample. Preserve the operators and expected output (2 paths) |
| `december-checks` | `c54f45ae4f785074df60db56f86a2c7b59cfc9481db6096f7a1d9041e35fdc66` | Protect 13 assertions in ten programs and check the December runner, its tests and guide. Keep all 48 reference reports unchanged (13 paths) |
| `december-replay` | `cde75b05f9852f89e7e217de9834379c5c672c7365033bed23107a768f0fd494` | Clean table initialization, finite comparisons, regression tests and guide. No reference outputs (4 paths) |
| `comparison-carry` | `d474eef52cf9729acb057d348353bf5c7353c7d92e320cb4062d4bca733c687a` | Early charges and later comparisons in [PR 535](https://github.com/gvakhrushev/d0_15/pull/535) |
| `comparison-observers` | `ca44a193eca3a57899d0317e92fa10cdb4b51e5ade374fc567dbddf1563143ad` | Two observers and the cost of a joint check in [PR 535](https://github.com/gvakhrushev/d0_15/pull/535) |
| `book-review` | `f263970f347e82748c67afcad54b73d4917cd0f47536333da2b6f0f7454e8f66` | Reading journal for books 00–09 from [PR 532](https://github.com/gvakhrushev/d0_15/pull/532) (one addition) |
| `book-review-sources` | `f6cdf8cabc684f7a13c997dac4daebea9ce7e0078c732cc17af6df58640dc314` | Fix seven citations in the [PR 603 journal](https://github.com/gvakhrushev/d0_15/pull/603) to the cut, DSS, SI and trace sources on its [original base](https://github.com/gvakhrushev/d0_15/tree/2334bff6b450380ad65adf70dd99ecd00923af61). The review text and hypotheses stay unchanged. |
| `december-width` | `b9870f69e5c7683f3cb18d22d0c74bed660a1df4ee150aacb29c27699cbd21c4` | One archive guide and the exact merge retaining three historical inputs, including seven width files |
| `december-b409` | `b1967157b5e4003f6c6337c0dc1561ff61f90ebeabcc45f21324bf70420b8206` | B4-09 imports, finite Ricci checks and replay instructions (4 paths) |

**Two prior bills in [#535](https://github.com/gvakhrushev/d0_15/pull/535).**

> **Research draft.** No external scientific acceptance. `GR_closed=false`.

The [fifth snapshot](https://github.com/gvakhrushev/d0_15/tree/330f78b6f2df4d31f07c4684e6d78d3237650803/02_REGISTRY/research/sources/d0_condensed_observations_2026-12-29)
updates the four files of [#632](https://github.com/gvakhrushev/d0_15/pull/632).
Equations (133)–(145) assume access to earlier receipts, calibration on
the left word and a real opportunity to postpone credit until after a
reply. Automatic settlement still gives a counterexample. The initial
price difference in (144) is charged only once. Neither the physical
premise nor the parent task receives scientific acceptance here.

**Preparation and comparison in [#535](https://github.com/gvakhrushev/d0_15/pull/535).**

> **Research draft.** No external scientific acceptance. `GR_closed=false`.

The [source revision](https://github.com/gvakhrushev/d0_15/tree/1bcf95aa1681d1b32099f7d4fb59305328b68a82/02_REGISTRY/research/sources/d0_condensed_observations_2026-12-29)
preserves the two trial tables, the checks and the Lean arguments together.
The results depend on the available observations and the cost of retaining
and comparing records. The finite tests do not establish a physical clock
or a universal price. This snapshot leaves the four earlier inputs unchanged.
The parent programme and its working PR remain open.

**Experiment references in [#630](https://github.com/gvakhrushev/d0_15/pull/630).**

> **Research draft.** No external scientific acceptance. `GR_closed=false`.

The [reviewed revision](https://github.com/gvakhrushev/d0_15/tree/5005984ada2e80ff82f5fed859b7d4c43038b811/05_EXPERIMENTS)
corrects nine records and checks the source and scope of the DSS reference.
The archived Einstein response example printed five fixed success messages.
Its output cannot establish a variation or an identity. The cited external
notebook remains unevaluated. The accepted applications, registry, original
archive and formal proofs are unchanged.

**Three finite checks in [#566](https://github.com/gvakhrushev/d0_15/pull/566).**

> **Research draft.** No external scientific acceptance. `GR_closed=false`.

The [original programs](https://github.com/gvakhrushev/d0_15/tree/6b29629407edc18f62cb533cd6c3d237c77cd5c9/02_REGISTRY/research/certificates)
failed at the selector comparison, the Lorentz square and the second spatial
axis. The [reviewed corrections](https://github.com/gvakhrushev/d0_15/commit/133be90a70a2792ea2317b81f7ab28f1298b3fdd)
compare rational coefficients, retain the old pair with equal Lorentz
squares and choose the axis from the input signs. All sixteen entries
are checked separately in each of the three planes. This calculation leaves
cross-coupled completions and disconnected finite-amplitude branches open.
The programs retain their research status. No application or decision of
the proposed family changes.

**Two signs on the same route in [PR 686](https://github.com/gvakhrushev/d0_15/pull/686).**
The note tests whether a fixed receiver can preserve both signs on
every allowed route when each bit is read from a finite prefix of the
full archive. The obstruction uses that class of routes and that access
rule. The three additions are the argument, its finite check and the
recorded output. Earlier readings and their evidence stay unchanged.

**D8 readings and reference selection.**

> **Research draft.** No external scientific acceptance. `GR_closed=false`.

[PR 674](https://github.com/gvakhrushev/d0_15/blob/4a80b97147af1687198388ca2b7c317625faefcd/02_REGISTRY/research/sources/d0_theory_closure_2026-12-25/work/D8/M1/ONE_READING_RU.md)
tests whether one reading can separate the two cases when the proposed
routes are available. A clock that requires a decision on the first
letter can forbid an exchange allowed after a delay.
[PR 676](https://github.com/gvakhrushev/d0_15/blob/7d729ea11131de404f41e9ca1290bed3323cd27d/02_REGISTRY/research/sources/d0_theory_closure_2026-12-25/work/D8/M1/FIXED_COMPARISON_RU.md)
fixes the reference for a local comparison. An observer with access to
the whole record can have more information than the local holder.
[PR 687](https://github.com/gvakhrushev/d0_15/blob/e5297696b7644cc03471965d711becb76fda4b88/02_REGISTRY/research/sources/d0_theory_closure_2026-12-25/work/D8/M1/HANDOVER_RU.md)
allows the receiver to withhold a verdict. A single conclusive match
of two old lists excludes value changes for the binary receiver under
independent fillings. M1 alone does not require such a match to be
certifiable at that contact.
[PR 704](https://github.com/gvakhrushev/d0_15/blob/33c03e4864cf4816eadf0c01aabc105a4285baac/02_REGISTRY/research/sources/d0_theory_closure_2026-12-25/work/D8/M1/FIRST_EVENT_RU.md)
compares paired inputs at that receiver. Under the signed product
preparation a single output gives no evidence of whether the old
letter affected that trial. Repeating a shared input can provide
statistical evidence. M1 leaves the required observation time open.
The four receipts cover separate additions. None changes the ledger,
the calibration of the proposed family or the status of its proof.

**Address assignments and the response in [#633](https://github.com/gvakhrushev/d0_15/pull/633).**

> **Research draft.** No external scientific acceptance. `GR_closed=false`.

The [appendix](https://github.com/gvakhrushev/d0_15/tree/78b3e14bdc3eec4fa75c9df727642807fcc944b9/02_REGISTRY/research/sources/d0_theory_closure_2026-12-25/work/D8/M1)
examines condition (86) of the [D8 ledger](https://github.com/gvakhrushev/d0_15/blob/553b955cee3900f70f3114be12d154c07415ab8e/02_REGISTRY/research/sources/d0_theory_closure_2026-12-25/work/D8/M1/M1_LEDGER_RU.md#L1985-L2011).
The same length counts and rejection powers admit different assignments
to named cells. The lower bound in (10) assumes an integer address at
each transfer. Deriving a physical response and its calibration remains
open. This delivery preserves the existing ledger, the assembly and the
review decisions.

**Reading journal for books 00–09.**

> **Research draft.** No external scientific acceptance. `GR_closed=false`.

The [journal](https://github.com/gvakhrushev/d0_15/blob/d5f3d2f65a37bf00bce3bcc3b16206042046df13/02_REGISTRY/research/sources/d0_books_maintenance/REVIEW_RU.md)
records the checks and cites the scripts used in the shared GR argument.
Its reproduction steps refer to the [reviewed books](https://github.com/gvakhrushev/d0_15/tree/9d85f3e9546a9a8e4b007e080796cf6603119607/01_BOOKS).
The receipt covers only this journal. The books, coverage tables and task
retirement remain with the original worker in [#532](https://github.com/gvakhrushev/d0_15/pull/532).

**Carrying earlier work across comparisons in [#535](https://github.com/gvakhrushev/d0_15/pull/535).**

> **Research draft.** No external scientific acceptance. `GR_closed=false`.

The [sixth snapshot](https://github.com/gvakhrushev/d0_15/tree/a70560d47fb6321ac0bec30e0c8396db6688ac7e/02_REGISTRY/research/sources/d0_condensed_observations_2026-12-29)
updates the four files of [#640](https://github.com/gvakhrushev/d0_15/pull/640).
In §§6ya–6ya.1, the bound in (161) assumes two matching charges before the
answers diverge, the stated work on three intervals and an income bound
on the third continuation. An early signal changes the required reserve.
The value 953 at step 49 is a conditional threshold. The physical
application and the parent task remain open.

**Two observers in [#535](https://github.com/gvakhrushev/d0_15/pull/535).**

> **Research draft.** No external scientific acceptance. `GR_closed=false`.

The [seventh snapshot](https://github.com/gvakhrushev/d0_15/tree/1865f927f10e8a38718fc982930bb8fd6b65a4b7/02_REGISTRY/research/sources/d0_condensed_observations_2026-12-29)
updates the four files of [#642](https://github.com/gvakhrushev/d0_15/pull/642).
Section 6ts of `PRECISION_COST_RU.md` asks whether reading a change
affects the other observer's answer about the initial state. Bounds
(233)–(236) require one procedure for all four inputs. Physical access
to both checks on the same preparation remains open. The finite tests
and Lean results leave the limiting argument and physical application
for separate review. The parent task stays open.

The Core Paper delivery adapts [the proposed supporting modules](https://github.com/gvakhrushev/d0_15/tree/3f81a30f99e5fbe094bfe963397e977c035c966d/03_FORMALIZATION/D0/GRClosure)
on top of [the torus and coframe changes](https://github.com/gvakhrushev/d0_15/pull/523).
It adds 15 Lean files with a draft notice, 18 Python files and an inventory
of source declarations. The two existing files may only gain the matching
`EXPLICIT_SUPPORT` rows and generated imports. A change to the underlying
claims, Lean proof of the declared family or historical evidence is outside
this receipt. The draft has its own hypotheses for the family, the probes
and the dynamics. Check them before using any of its lemmas.

The next delivery uses [Track 18](https://github.com/gvakhrushev/d0_15/commit/d14a951819a725520564b857144cb695578c2fcd)
and [Track 19](https://github.com/gvakhrushev/d0_15/commit/fa242b43258aca8a15892f9dc6eca66c4f229102).
It adds four supporting modules and two finite checks. The five edits cover
their imports, support rows, inventory, draft guide and two entries in the
example runner. The original checks stay in place. The examples examine the
role of the cutoff, the supplied upper bounds and the derivations. Quantum
distance, spectral reconstruction and a physical Weyl law remain open.

Track 20 has a separate receipt for two modules, their common numerical
check and the same five index or guide files. It retains all earlier runner
entries. The FLRW metric and the coefficients of the heat series are inputs.
The time component detects the trace coefficient where the scalar derivative
is nonzero. A positive constant scalar alone leaves the coefficient free.
The large-radius density limit is distinct from the small-time expansion.

**Two distinct D8 comparisons.**

[PR 646](https://github.com/gvakhrushev/d0_15/pull/646) compares noisy readings
against a shared standard. The [first handover](https://github.com/gvakhrushev/d0_15/blob/0cdc2b8ce515f31b5e309a505bcffe2c5ae67597/02_REGISTRY/research/sources/d0_theory_closure_2026-12-25/work/D8/M1/REPEAT_ORIGIN_RU.md)
has its own test. A late comparison alone does not set the handover deadline.

[PR 656](https://github.com/gvakhrushev/d0_15/pull/656) studies
[transport of readings](https://github.com/gvakhrushev/d0_15/blob/fb4f507d069d71b60438e2510603813b5cc25a98/02_REGISTRY/research/sources/d0_theory_closure_2026-12-25/work/D8/M1/CARRIED_RU.md)
under the extended comparison protocol of the D8 studies. Its counterexample
shows why finite routes alone do not provide the required common comparison.
Each receipt admits only its own new files. Both results remain drafts.

**Controlled swaps in [#644](https://github.com/gvakhrushev/d0_15/pull/644).**

> **Research draft.** No external scientific acceptance. `GR_closed=false`.

The [D8 appendix](https://github.com/gvakhrushev/d0_15/blob/92573aa368c9d85cddeaeee322aa3c11b1614cdd/02_REGISTRY/research/sources/d0_theory_closure_2026-12-25/work/D8/M1/SUBSTITUTION_RU.md)
tests the question in [§7 of the amplitude study](https://github.com/gvakhrushev/d0_15/blob/78b3e14bdc3eec4fa75c9df727642807fcc944b9/02_REGISTRY/research/sources/d0_theory_closure_2026-12-25/work/D8/M1/AMPLITUDE_RU.md#L283-L307).
For bounded amplitudes and fixed signed jumps of magnitude 1/3, a change in
amplitude reverses a strict comparison on some pair of disjoint cylinders.
Using that comparison requires the ability to deliver the readings to the
same comparator by the deadline. The old record alone does not supply that
right. The ledger, earlier studies and assembly decisions stay unchanged.

**Two paid passes and the jump profile in [#625](https://github.com/gvakhrushev/d0_15/pull/625).**

> **Research draft.** No external scientific acceptance. `GR_closed=false`.

The [D8 snapshot](https://github.com/gvakhrushev/d0_15/tree/553b955cee3900f70f3114be12d154c07415ab8e/02_REGISTRY/research/sources/d0_theory_closure_2026-12-25/work/D8/M1)
adds two finite checks and extends the ledger, its runner and its transcript.
The first 46 lines of the transcript are unchanged. The additional ten
lines test finite examples. The radius in (84) assumes a common label
before the coordinate is requested. The two passes in §36 can agree for
different spans. The bound in (95) requires a nonnegative harmonic reading.
Applying (87) still requires a link to the actual transfer.

**Reserve for a late comparison in [#535](https://github.com/gvakhrushev/d0_15/pull/535).**

> **Research draft.** No external scientific acceptance. `GR_closed=false`.

The [third snapshot](https://github.com/gvakhrushev/d0_15/tree/92f93506ec6b2d574a1e2c94c0306b16a84ca183/02_REGISTRY/research/sources/d0_condensed_observations_2026-12-29)
updates two notes, one Lean file and one finite check from [#609](https://github.com/gvakhrushev/d0_15/pull/609).
In §6t, equations (102)–(109) assume the right to request a late comparison
and a common reserve that can be carried forward. Whether M1 supplies these
conditions remains open.

**Late reading and funding windows in [#535](https://github.com/gvakhrushev/d0_15/pull/535).**

> **Research draft.** No external scientific acceptance. `GR_closed=false`.

The [fourth snapshot](https://github.com/gvakhrushev/d0_15/tree/2902b82619799ee92bb96473c245cfd2f501ff25/02_REGISTRY/research/sources/d0_condensed_observations_2026-12-29)
updates the four files of [#611](https://github.com/gvakhrushev/d0_15/pull/611).
Equations (110)–(132) concern late readings, the cost of a new start and
the transfer of unused work. The criterion in (129) uses both bounds on
funding over time. The paired test in (132) assumes that the old comparison
can still be requested. The right to make these requests and the full
physical account remain open.

The B4-09 follow-up preserves [the original B snapshot](https://github.com/gvakhrushev/d0_15/pull/518)
and its expected outputs in Git. It restores three definitions from
[`268ee1a19`](https://github.com/gvakhrushev/d0_15/commit/268ee1a19356577373d4750893f2abdfebaf3009)
and checks all residuals for finiteness. Draw 167 has split signature and
must be rejected by the Lorentzian volume check. Draw 201 completes the
200 admissible samples. The other two comparisons retain every draw.
This separate fingerprint covers both scripts, the local replay guide and the
series B notice. Historical outputs and earlier caveats stay available.

<a id="which-physical-step-is-still-missing"></a>

## Check the physical application

Follow [one execution](../research/D0_GR_CLOSURE_CONTRACT_RU.md#77с6-два-обмена-и-прежний-ответ-о-начале)
from the first receipt to the full price. Check the old input and gain
on the same records and physical lift through the forward and reverse limits.
[Book 07](../../01_BOOKS/BOOK_07_GRAVITY_LIMIT_AND_FINITE_GEOMETRY.md#the-two-directions-of-the-limit)
summarizes the estimates. Compare the proposal with the [proposed applications](VIEW.md#obligations).
Run the following commands from the repository root.

```sh
python3 -B tools/gr_assembly.py firewall
python3 -B tools/gr_assembly.py why constitutive
python3 -B tools/gr_assembly.py finish
python3 -B -W error 02_REGISTRY/research/sources/d0_gr_2026-11-18/followups/2026-12-18/check_gr_execution.py
```

In the default `firewall` output, `remaining` and `first_unresolved` describe
the author's proof. `assembly.discharged` and `assembly.applications` come from
the same data as `why` for the owner's slot. Check each application's scope
separately. When the list is empty, use `next_check` and the
[ledger](../RESEARCH_LEDGER.md#current-gravity-closure-map) to test the proposed
physical substitution. This view reads the checkout and grants no acceptance.
For a claim in
[#334](https://github.com/gvakhrushev/d0_15/pull/334), compare the actual research head
with this snapshot before working on a premise. The last command replays the joint calculation
directly. The numerical checks use NumPy, SciPy and SymPy. For the separate
Lean check and the independent acceptance rule see
[One family and the stop rule](#one-family-and-the-stop-rule).

## Repeated inputs

`python3 -B tools/gr_assembly.py check` shows `repeated_inputs` across the
declared methods. `why positive_gr` shows that target only. Dispatch and the
default `firewall` show the check for the task's consumer.

For one method, a listed input is also required through a sibling if
**every** registered route through that sibling requires it. The check
takes unions within each method and intersections across alternatives.
For example, `positive_gr` uses `matter_source_ward` directly and through
`soundness` and `recovery`. Check the shared proof once and verify the maps
at each use. This calculation covers declared `requires` edges only.
It changes no proof input, review, launch permission or closure decision.

## Parallel helpers for one open premise

The plans below are historical examples for `constitutive` at
[the pre-review revision](https://github.com/gvakhrushev/d0_15/commit/b301c37378e324cb1cb22a3755c82dfe35cd6f3a).
Use the [joint calculation above](#which-physical-step-is-still-missing)
to check this family without opening a new assignment.

On that earlier revision the first command plans. The second replays the
[seventeen paired arguments and Python checks](examples/source_replay.json)
with up to five workers. Use a new filename for each run.
The KW calculation imports NumPy. Check that the interpreter used for replay
can load it with `python3 -E -B -c 'import numpy'`. A failed prerequisite
blocks dependent checks and leaves independent calculations running.

```sh
python3 -B tools/gr_team.py --jobs 5
python3 -B tools/gr_team.py --jobs 5 --replay --state /tmp/d0-source-run.json
```

The lead walks backwards from the existing task's consumer through the assembly.
It stops at open obligations with at least one method whose inputs are accepted.
For the earlier #334 scope this gave `constitutive`. The count of reachable
consumers describes graph impact only. It does not measure probability of a proof.
If the assembly changes, select an open owner again. Never add a graph edge to
make a helper eligible.

One lead owns the run. The optional JSON snapshot is atomically replaced after
each completion. It gives the Git revision, plan digest, questions, assignments,
blocked inputs, output digests and failure tails. Workers use separate temporary
directories extracted from that revision. A free worker takes the next eligible
check immediately. On failure independent checks continue, descendants remain
blocked and the command exits nonzero. The lead can give a new plan after
diagnosis. Record the argument, companion and corrective change in the existing
research PR. Keep transient assignments outside the repository.

For a different question pass a JSON file as the positional argument. Use the
example's existing task and owner or another matching pair. Each bounded brief
names one semantic key, a question, an existing argument linking its Lean or
Python companion, required accepted obligations (`needs`), local handoffs
(`depends`), reserved output paths, integer priority and positive cost. A local
handoff such as inspecting the KT fixture before KU has no effect on the proof
graph. The KX review follows KV and KW so that the reviewer can check the
transfer of the determinant and the counterexample to selection by rankings first.
KY also consumes the KV determinant calculation. Its checks can run even if the
ordinal comparison branch fails. KZ then checks which assumptions of KY can
be recovered from the existing detector. LA tests two independent ways to
handle history-dependent responses. LB-word checks the positive tree cost.
LB-stop then checks the one-call stopping rule. LB-zero uses the same ring
arithmetic to test the single-block selection argument and its failure when
visibility is free. Its independent mathematical argument uses no minimum
of path length.

A proof, map, falsification or integration role is a proposed assignment
for a human or agent. The lead still checks live ownership and applies the
repository's dispatch rules. Use the proposal's paths only after that check.

The scheduler maximizes simultaneous compatible assignments, then priority,
role coverage and finally minimizes cost. It supports 1–20 briefs and workers.
Only trusted read-only verification jobs in the named followup capsule can run
automatically. The runner uses Python with warnings as errors. Its archive also
includes the native execution domain. External dependencies require the normal
project environment. A temporary directory provides file separation, **no
security isolation**. Planning and certificate replay run locally.

### Replaying the terminal arguments

The [terminal plan](examples/terminal_replay.json) covers LB25–81. Run it from
a clean checkout with NumPy, SymPy and the locally built project dependencies.

~~~sh
python3 -B tools/gr_team.py 02_REGISTRY/gr_assembly/examples/terminal_replay.json --jobs 5 --replay --state /tmp/d0-terminal-report.json
~~~

The terminal plan covers eleven Python checks and five standalone Lean files.
The [history plan](examples/history_replay.json) covers the two rate signs,
order memory and late questions in LB82–101 and VA1–26. It checks three Python
files and audits the three standalone Lean companions.

~~~sh
python3 -B tools/gr_team.py 02_REGISTRY/gr_assembly/examples/history_replay.json --jobs 4 --replay --state /tmp/d0-history-report.json
~~~

The [archive proof](../research/D0_GR_VERIFIABLE_ARCHIVE_RU.md#9-воспроизведение-и-пределы-проверки)
also imports the project's VerificationCore. Use its separate command on the
same revision. The standalone runner intentionally excludes project imports.

For the physical price question, choose a plan by the premise you need to check.
Each row covers the listed arguments and their Python and Lean companions.

| Question | Plan | Scope |
| --- | --- | --- |
| Which physical comparison feeds the field equations? | [joint_argument](examples/joint_argument_replay.json) | [Full argument](../research/D0_GR_CLOSURE_CONTRACT_RU.md#7-одно-исполнение-от-первого-различия-до-уравнений), [Q₈ exchange](../research/D0_GR_Q8_EXCHANGE_RU.md), [CAR walks](../research/D0_GR_CAR_WALKS_RU.md), [two names](../research/D0_GR_TWO_NAMES_RU.md) and [complete return](../research/D0_GR_GOLDEN_COMPLETION_RU.md) |
| Do repeated records select the paid clock and the cut? | [clock_cut](examples/clock_cut_replay.json) | [Signed record](../research/D0_GR_SIGNED_REGISTER_RU.md), [two deadlines](../research/D0_GR_TWO_DEADLINES_RU.md), [one repeated answer](../research/D0_GR_REPEATED_ANSWER_RU.md) and [coherent return](../research/D0_GR_SCHUR_RECEIPT_RU.md) |
| Can the same name check supply both dual columns? | [four_reports](examples/four_reports_replay.json) · NumPy, SymPy and Lean with Mathlib | [No false names, exact gate, two contacts and 74 variations](../research/D0_GR_FOUR_REPORTS_RU.md) |
| How do the two rulers and independent angles enter? | [affine_columns](examples/affine_columns_replay.json) | [Vacuum](../research/D0_GR_AFFINE_VACUUM_RU.md), [exchange](../research/D0_GR_ROLE_EXCHANGE_RU.md) and [pulse amplitudes](../research/D0_GR_GOLDEN_BOOST_RU.md) |
| Which old claim is active now? | [active_records](examples/active_records_replay.json) | [Echo](../research/D0_GR_RECORD_ECHO_RU.md), [two probe scales](../research/D0_GR_TAG_STEPS_RU.md), [transfer](../research/D0_GR_RECORD_LINK_RU.md) and [current claims](../research/D0_GR_RECORD_WINDOW_RU.md) |
| Can the archive hide an extra direction? | [archive_cuts](examples/archive_cuts_replay.json) | [Duration](../research/D0_GR_ARCHIVE_INTERVAL_RU.md), [tick](../research/D0_GR_ARCHIVE_TICK_RU.md) and [two turns](../research/D0_GR_TWO_PULSES_RU.md) |
| Does the actual price respond when the field changes? | [cross_return](examples/cross_return_replay.json) · NumPy and Lean with Mathlib | [order anywhere on the clock](../research/D0_GR_CROSS_RETURN_RU.md), [M1 with separate Lean build](../research/D0_GR_M1_RETURN_RU.md#9-воспроизведение), [two recorded outcomes](../research/D0_GR_RECORD_PARITY_RU.md), [count](../research/D0_GR_TAG_COUNT_RU.md), [return](../research/D0_GR_TAG_RETURN_RU.md) |
| Which old questions survive a change in the timing of readout? | [delayed_reading](examples/delayed_reading_replay.json) · NumPy and Lean with Mathlib | [common attenuation](../research/D0_GR_WEAK_READ_RU.md), [two bits and the separate Lean check](../research/D0_GR_TWO_WITNESSES_RU.md#10-воспроизведение-и-область-проверки), [shared cut](../research/D0_GR_TAG_PAIRED_RU.md), [exchange](../research/D0_GR_TAG_EXCHANGE_RU.md) |
| Does retention fix the price when the cut itself varies? | [free_memory](examples/free_memory_replay.json) · NumPy and Lean with Mathlib | [arbitrary ranks](../research/D0_GR_FREE_PATH_RU.md), [lossless transfer](../research/D0_GR_OPEN_PORT_RU.md), [paid calibration](../research/D0_GR_TAG_REACTIONS_RU.md) |
| Which rule for choosing a ruler preserves both scalar fields? | [ruler_channel](examples/ruler_channel_replay.json) · NumPy, SymPy and Lean with Mathlib | [gain and free choice](../research/D0_GR_LOCAL_UNITS_RU.md), [old mark](../research/D0_GR_OLD_MARK_RU.md), [clock and cut](../research/D0_GR_TAG_COMPARE_RU.md) |
| Can retention give the full equations of two independent passes? | [two_pass](examples/two_pass_replay.json) | [LB266–276](../research/D0_GR_TWO_PASS_RU.md) |
| What controls the number of active inputs and the full clock weights? | [tag_clock](examples/tag_clock_replay.json) | [finite record](../research/D0_GR_TAG_JOURNAL_RU.md), [normalization](../research/D0_GR_TAG_RIGIDITY_RU.md), [mirrored pairs](../research/D0_GR_TAG_WEIGHTS_RU.md) |
| What changes when a question is named after the first preparation? | [root_verdict](examples/root_verdict_replay.json) | [LB261–265](../research/D0_GR_ROOT_VERDICT_RU.md) |
| What can compulsory records and optional readings determine from a single root? | [forward_price](examples/forward_price_replay.json) | [LB250–260](../research/D0_GR_FORWARD_PRICE_RU.md), [archive trace](../research/D0_GR_TAG_SELECTION_RU.md), [clock](../research/D0_GR_TAG_CLOCK_RU.md) |
| Can a shared record fix the price while the second witness waits? | [common_verdict](examples/common_verdict_replay.json) | [LB241–249](../research/D0_GR_COMMON_VERDICT_RU.md), [one local bit](../research/D0_GR_ONE_LOCAL_BIT_RU.md) |
| Does keeping a record imply a deadline or fix the price? | [history_deadline](examples/history_deadline_replay.json) | [LB233–240](../research/D0_GR_HISTORY_DEADLINE_RU.md), [return bit](../research/D0_GR_RETURN_BIT_RU.md), [replica](../research/D0_GR_REPLICA_TAG_RU.md), [two lines](../research/D0_GR_TWO_LINES_RU.md), [joint input](../research/D0_GR_JOINT_STATIONARITY_RU.md) |
| When does a preserved reference fix the working cut? | [one_column](examples/one_column_replay.json) | [One column, §§1–7](../research/D0_GR_ONE_COLUMN_RU.md) |
| Which distinction survives, and how accurately can its execution be priced? | [first_return](examples/first_return_replay.json) | [LB215–224](../research/D0_GR_FIRST_DISTINCTION_RU.md), [first record](../research/D0_GR_FIRST_RECORD_RU.md), [one preparation](../research/D0_GR_SINGLE_PREPARATION_RU.md), [LB225–232](../research/D0_GR_TWO_RETURNS_RU.md) |
| Which equations follow from recovering one hidden distinction? | [blind_balance](examples/blind_balance_replay.json) | [LB206–214](../research/D0_GR_BLIND_BALANCE_RU.md), [joint arithmetic](../research/D0_GR_ONE_BANK_RU.md), [two scales](../research/D0_GR_RULER_LOOP_RU.md) |
| Which work belongs to a retained sequence of answers? | [retained_history](examples/retained_history_replay.json) | [LB174–190](../research/D0_GR_BORN_RETEST_RU.md), [LB191–205](../research/D0_GR_LAST_RETURN_RU.md), [archive](../research/D0_GR_PAID_ARCHIVE_RETURN_RU.md) |
| Is there a minimum over fields? Can a nearby input calibrate a flat scale? | [field_saddle](examples/field_saddle_replay.json) | [LB161–173](../research/D0_GR_FIELD_SADDLE_RU.md) |
| Which retained inputs and completions affect the full source? | [active_source](examples/active_source_replay.json) | [LB102–132](../research/D0_GR_REACHED_PRICE_RU.md), [LB133–143](../research/D0_GR_LOCAL_COMPLETION_RU.md), [LB144–160](../research/D0_GR_WHOLE_CUT_RU.md) |
| How does a continuation transport earlier work? | [paid_prefix](examples/paid_prefix_replay.json) | [VR](../research/D0_GR_REGULAR_CLOCK_RU.md), [LW](../research/D0_GR_LOCAL_WORK_RU.md), [PE](../research/D0_GR_PREFIX_ENDPOINTS_RU.md), [AP](../research/D0_GR_ARCHIVE_PORT_RU.md), [ZD](../research/D0_GR_ZERO_RETURN_PROBE_RU.md) |

~~~sh
# The history and deadline checks use NumPy and SciPy.
python3 -E -B -c 'import numpy, scipy.sparse.csgraph'
python3 -B tools/gr_team.py 02_REGISTRY/gr_assembly/examples/root_verdict_replay.json --jobs 2 --replay --state /tmp/d0-root-report.json
python3 -B tools/gr_team.py 02_REGISTRY/gr_assembly/examples/forward_price_replay.json --jobs 4 --replay --state /tmp/d0-forward-report.json
python3 -B tools/gr_team.py 02_REGISTRY/gr_assembly/examples/common_verdict_replay.json --jobs 4 --replay --state /tmp/d0-verdict-report.json
# The local bit proof imports project modules. Run it separately on the same revision.
file="$PWD/02_REGISTRY/research/sources/d0_gr_2026-11-18/followups/2026-12-17/D0OneLocalBit.lean"
(cd 03_FORMALIZATION && lake env lean "$file")
python3 -B tools/gr_team.py 02_REGISTRY/gr_assembly/examples/history_deadline_replay.json --jobs 4 --replay --state /tmp/d0-deadline-report.json
python3 -B tools/gr_team.py 02_REGISTRY/gr_assembly/examples/one_column_replay.json --jobs 4 --replay --state /tmp/d0-column-report.json
python3 -B tools/gr_team.py 02_REGISTRY/gr_assembly/examples/first_return_replay.json --jobs 4 --replay --state /tmp/d0-first-return-report.json
python3 -B tools/gr_team.py 02_REGISTRY/gr_assembly/examples/blind_balance_replay.json --jobs 4 --replay --state /tmp/d0-blind-report.json
python3 -B tools/gr_team.py 02_REGISTRY/gr_assembly/examples/retained_history_replay.json --jobs 4 --replay --state /tmp/d0-retained-report.json
python3 -B tools/gr_team.py 02_REGISTRY/gr_assembly/examples/field_saddle_replay.json --jobs 4 --replay --state /tmp/d0-field-report.json
~~~

For the blind reader use Python 3.10 or later with mpmath available to the interpreter.
The runner includes the tracked chart, source inventories and pilot inputs
for the checks that import them. The other plans run the same way. Use a separate output path for each run.
The full physical price and its admissible variations still require a proof.

Each plan reads all of its arguments and checks from one revision.
For Lean, install the pinned toolchain and use the package revisions in the Lake
manifest. The runner reads the local cache or the primary checkout cache. It
does not fetch packages or rebuild them. It requires sandbox-exec on macOS or
bubblewrap on Linux. Use trusted sources and trusted build products only.

The supported files use ordinary one-line imports of Init, Std or Mathlib and
simple theorem or lemma names, with at most one namespace. The runner appends
an axiom query per declaration, checks its name and position in the Lean output
and records the full result under `axioms`. It allows only `propext`,
`Classical.choice` and `Quot.sound`. This check covers the named proofs.
The connection to the physical task still requires review of the linked arguments.

### Optional review of a mathematical question

Use a separate plan for independent proof, map or falsification questions.
Write each question so it stands alone. The argument and companion identify the
existing result being challenged. Keep `paths` and `depends` empty. Review the
outbound text in plan mode first. Copy the printed `plan_digest` into
`REVIEWED_DIGEST`. A changed plan fails before the key prompt. The user must have authorized sending the
questions to the intended service. The CLI accepts an HTTPS chat completions
endpoint and a model ID. No provider is selected by default.

```sh
python3 -B tools/gr_team.py /tmp/questions.json --jobs 3
python3 -B tools/gr_team.py /tmp/questions.json --jobs 3 --consult \
  --reviewed-digest "$REVIEWED_DIGEST" \
  --endpoint "$MODEL_CHAT_URL" --model "$MODEL_ID" --max-calls 3 --tokens 4096 \
  --state /tmp/d0-private-review.json
```

Enter the key at the hidden terminal prompt. The lead sends only the question
of each eligible brief as the user message, alongside the model ID and output
limit. It never uploads files, previous answers or Git history automatically.
The call cap covers one run, including failures. There are no automatic retries
or redirects. The state file can contain sensitive material. Keep it private.
The private report records the host, endpoint hash, sanitized model name and
finish reason. Model output stays untrusted. The lead checks the requested name and completion
status reported by the service and cannot authenticate the underlying model.
A truncated answer or a mismatched name returns failure. No answer can launch
a command, release a dependent check or count as scientific evidence. Test a
candidate separately against the named artifact and its assumptions.

A replay checks the cited calculation. Check the actual theorem hypotheses,
norm, gain, variations and parent application separately. For new library Lean
results run the targeted module, inspect theorem axioms, then use the existing
[final build](../../tools/lean_task_build.py) and an independent replay on
the pinned inputs. A standalone research file outside the library needs its
own Lean invocation even when the library passes. The assembly and reviewed
application remain the authorities for acceptance.

## Primary positive GR consumer, before the obligation DAG

Read the [main primary exact nonvacuum Einstein recovery case](../research/D0_GR_PRIMARY_POSITIVE_CASE.md),
its [proof](../research/A4D_EXACT_NONVACUUM_GR_MIDPOINT_C2_RECOVERY_2026_10_20.md)
and its [original 40→3→1 all-Euler owner](sources/d0_double_null_quadratic_cartan_2026-10-19/arbitrary_brinkmann_all40.md)
**before** expanding a GR obligation or proposing a new research execution.
The configured Golden-J2 source has an explicit infinite-dimensional
nonzero Ricci/Weyl + CAR matter solution family; 16 coframe, 24 link,
two matter interior Euler equations hold exactly on EVERY mesh.
The same fixed continuum metric is read at its natural midpoint;
material histories converge at O(h²).

Treat this as a **concrete research evidence carrier** for
`constitutive`, `native_sector`, `matter_source_ward`,
`joint_nonlinear_solve`, `recovery` and
`gr_operational_realization`. It does **not** discharge any of those
physical obligations just by providing a pointer; the compulsory
full D0/Book03 price/admission/clock and all-native source maps
remain unproved. The existing `#334` owns that scientific
application. Only a proved/independently accepted exact application
may change `VIEW.md` or `positive_gr` status.

For scientific synthesis, start with the short [working map](SYNTHESIS.md):

```bash
python3 tools/gr_assembly.py puzzle
python3 tools/gr_assembly.py puzzle verification-foundation
python3 tools/gr_assembly.py puzzle prospective-native-selection
python3 tools/gr_assembly.py puzzle gr-architectural-composition
python3 tools/gr_assembly.py puzzle vacuum
python3 tools/gr_assembly.py puzzle source
```

Each piece names reusable published inputs, its consuming steps and the next
mathematical question. An exact piece ID prints the full route card. A free-text
query searches the indexed statements and hypotheses, then prints only matching
result pointers and reading links with their consumers; use the exact ID to
open the complete route. `--json puzzle QUERY` includes matched hypotheses and
display aliases. The map reads local metadata only, so it works without fetching
historical branches, checking every receipt or running any calculation. It
proposes uses; it neither accepts a proof nor authorizes launch.

Synthesis is the working loop: use a result, write the next argument, run the
changed calculation or narrow tool test when it helps decide that argument.
Final affected replay and independent acceptance stay at the existing Ready
boundary. Reading and combining inputs requires no new task, receipt, status
row or scientific registration form.

The optional `synthesis` links live in the existing `contract.json`; add a link
when it helps a concrete consumer. `navigation_alias_of` groups explicitly
duplicated result entries for display, retaining both IDs, interfaces, evidence
and applications. Shared evidence alone never merges different theorems.
`render` regenerates both views; no long research owner needs to be moved or
rewritten to keep the short map current.

## Architectural closure plan

Read the [shared prospective-minimality focus and closure roadmap](../research/MEMO_A4D_RESOLVED_AFFINE_PROGRAM.md#prospective-minimality-and-physical-execution)
for the current goals, reusable inputs, structural proof tools and completion
conditions. Use `puzzle prospective-native-selection` to find the proposed application
to `constitutive` and the evidence on the same record.

The programme's common foundation is the necessary functional structure of
verification. GR is its first complete physical specialization. The plan
reuses existing theory proofs by establishing their premises and a faithful
interpretation into D0. The new composition obligations name the required
applications; they do not change the status of their existing proof owners.

| Obligation | Concrete output and next consumer |
|---|---|
| `verification_core` | One composed kernel contract: the existing verification contract forces its functional roles; the declared tests and finite continuations define empirical states; sufficient records retain those distinctions; actions descend to that factor. Explicit witness maps make this an input of `theory_transfer`. |
| `theory_transfer` | A general conditional transfer between two operational systems: state map, action-to-finite-program translation, test/outcome maps and commuting execution/readout/composition. State the common empirical sector, any additional native tests and the proof interface used to import a theorem. |
| `gr_operational_realization` | An instance on actual admitted native states and operations, binding complete histories, preparations, source, variations, physical quotient and clocks to the GR-facing readout, with the declared refinement estimates. |
| `gr_architectural_closure` | A common-witness composition of the preceding results with **unchanged `positive_gr`**, including its soundness, recovery, full source and physical constraints. |

The two generic applications are supplied by the
[composed foundation and transfer proof](../research/D0_FOUNDATION_THEORY_TRANSFER_COMPOSITION_2026_10_20.md).
`representedRecord_eq_iff` identifies the actual record kernel;
`verifiedRun_image` and `translate_future_observation` connect that foundation
to actual interpreted execution and readout. Their independent acceptance is
stored in this assembly. The next proof work instantiates the physical
realization and retains every representation/regime premise.

The kernel application names its representation witnesses. Required finite
coding, effective canonicalization and computable access are supplied by the
specific coded interface's premises or owned constructions; generic necessity
and a semantic quotient alone do not construct those algorithms.

For an imported result `A_T proves P`, the transfer obligation supplies a
proof-preserving interpretation `I_T` and proves `I_T(A_T)` from D0 plus the
explicit regime hypotheses `H_T`. Its conclusion is `D0 + H_T proves I_T(P)`.
This permits direct reuse of GR theorems. Constructing and verifying the
physical interpretation remains the responsibility of the GR application.

The final composition proves that the operational and physical results use
the **same witnesses**: carrier/family, complete action, independent source,
actual variations, preparation/history, clocks/readouts, normalization and
refinement. Different witnesses require a proved transport preserving those
structures. The existing interface name classifies a contract; it cannot by
itself identify two concrete realizations. The final accepted application owns
this compatibility proof even when every prerequisite has already been accepted.

### First complete argument and its open boundary

The integrator first writes the strongest complete conditional argument in the
existing scientific route/parent owner, keeping the original quantifiers and
all remaining premises visible. Work then contracts that finite premise
boundary:

1. **Reuse the composed kernel.** `VerificationCore.lean` consumes the original
   necessity, empirical and future-memory owners on the same protocol. Its
   exact record kernel, represented executions and coded Sigma witnesses
   supply the generic foundation application. Physical representation and
   effective coding hypotheses must still be met by the concrete realization.
2. **Reuse the general transfer theorem.** `TheoryTransfer.lean` compiles
   source actions to finite native words and derives execution, readout,
   composition and faithful common-image assertion transfer from primitive
   diagrams. It directly consumes the foundation carrier. Native tests outside
   the imported sector need explicit coverage for a full-native claim.
   Physical duration is bound by the concrete clock map.
3. **Instantiate on the current GR front.** Connect the complete paid native
   history/process to the already constructed geometric tester. This uses the
   existing `constitutive`, `native_sector`, `matter_source_ward`,
   `contrast_refinement_transfer` and `physical_constraints` outputs. The
   actual source and its variations, including preparation and clock terms,
   must travel through the map. The current physical questions and pins are
   maintained in [Current scientific gate](#current-scientific-gate).
4. **Compose on one family.** Complete the unchanged native nonlinear and
   refinement chain, then apply `gr_architectural_closure` to the common
   witnesses. Check the affected composition on its pinned inputs and accept
   the exact application.

This is a logical order of consumption. Conditional transfer work and the two
existing physical fronts may proceed in parallel with their assumptions
retained. It creates no additional queue, lifecycle or recurring corpus audit.
A proposed local result must specify its exact parent substitution or the
missing transport that keeps it supporting evidence. Repeat a closed attempt
only after a changed mathematical input or method addresses its recorded
obstacle; changing labels or collecting another fixture does not do so.

## Enter with one relevant query

```bash
# A named task: existing execution, exact interface, assumptions and consumer.
python3 tools/task_dispatch.py TASK-ID

# Select work: live owners, scoped intake and conditional readiness.
python3 tools/gr_assembly.py next

# Read only the relevant missing inputs and previous results.
python3 tools/gr_assembly.py why gr_architectural_closure
python3 tools/gr_assembly.py why theory_transfer
python3 tools/gr_assembly.py why positive_gr
python3 tools/gr_assembly.py search source
python3 tools/gr_assembly.py attempts volume
```

`next` and the dispatcher each obtain one live PR snapshot. Use the one that
answers the current question. A Draft is resumable only after its merge state
is known: `dirty` or `behind` requires base reconciliation first, and `unknown`
fails closed pending a fresh status check. A Ready PR awaits review. Offline
mode prints **unverified planning** and never authorizes a new execution. An
unavailable live lookup fails closed. These commands do not
reserve a task, create branches, message other agents or change statuses.
If several open PRs claim one task, `next` checks whether they form one direct,
same-repository branch stack. A stack is reported as
`reconcile-stacked-source`, with parent/child branches and the relevant head
SHAs, so CONTROL can compare the child-only delta and pin the exact child head
consumed by its parent. This relation is only GitHub branch structure; it does
not prove that the parent contains or accepts the child's result. Other
multiple-owner patterns remain `resolve-overlap` and require reconciliation to
one owner before dispatch. Both actions are ranked ahead of ordinary resume,
and neither authorizes another execution.

`next` also checks each registered live owner's exact same-repository branch
descendants, even when a child PR omits or uses different `Task` metadata. It
reports one linear chain as `reconcile-stacked-source`; separate child branches
are reported as `reconcile-source-fork` so CONTROL can compare their exact
questions and child-only deltas without calling them duplicates by default.
Related PRs appear under `related_prs`. Branch relations do not register a child
as an owner, accept its result, or authorize another execution.

After CONTROL records an exact source-fork comparison in `contract.json`,
`next` suppresses only that repeated comparison while the parent identity, base
SHA and Task metadata and the complete child PR set still match. If the parent
head advances, it checks only the recorded child-delta paths at that exact
commit through one bounded GraphQL query. Unchanged path blobs keep the source
comparison valid; a changed path, changed child pin, new descendant, or
unavailable path check reopens it. The current and comparison head SHAs remain
visible in `reconciled_source_forks`. Child results stay result-only and
unaccepted, regardless of whether their source files later appear in the
parent. This avoids repeating a full fork review for unrelated parent commits
without treating branch ancestry as scientific acceptance.

`next` also lists `ready_obligations`: open obligations whose declared logical
inputs are already accepted, the downstream obligations that would become
ready if each were proved, and the current registered task/PR action. An
unowned obligation points to CONTROL registration or reopening; a proposed
application points to independent scoped review. This readiness is only a
dependency calculation. It does not assert evidence, physical admission, proof
success or launch permission, and unlock counts do not estimate proof success.
The same output includes `registry_budget`, showing active result nodes, the
limit and remaining capacity. At capacity, reuse or strengthen a scoped node;
consolidation requires provenance, while raising the limit requires an explicit
contract change.

The goals have distinct conclusions: `D0-FOUNDATION` composes the necessary
kernel; `THEORY-TRANSFER` owns the generic conditional transfer; `GR` requires
their physical common-witness composition with unchanged positive native GR.
The original `RAW-216` contract and global `D0-CLOSURE` classification remain
separate. A classification or typed passport cannot discharge a positive
physical goal. The two scientific fronts can prove independent conditional
premises in parallel, with their assumptions retained.

## Data and ownership

| Data | Authoritative location and owner |
|---|---|
| Scientific statements and proof status | Existing claims, Lean, certificates, research owners and CONTROL ledger |
| Current obligations, interfaces and execution bindings | `contract.json`, maintained by the integrator through CONTROL |
| Typed result pointers, applications and scoped attempts | `applications.json`, with pinned independent acceptance for each use |
| Historical research | Immutable `sources/` with original full commit, path and SHA-256 |
| Queue and lifecycle | Existing `00_WORK/manifest.json` and briefs; no copied queue states here |
| Live execution | GitHub PRs resolved by the existing dispatcher |
| Composition overview | Generated `VIEW.md`; never edit it by hand |

In this schema, an obligation is the assembly slot; do not create a parallel
`slots.json`. Add a result node only when it changes an open slot's route,
readiness or a material substitution decision. New evidence should point to
the existing research owner by commit/path/SHA. Copy source bytes only when
they are otherwise unavailable at the pinned Git commit. The active result
limit has one source of truth in `contract.json` under
`registry_budget.max_active_results`; `next` prints the current count and
remaining capacity. Strengthen an existing node when new evidence supports
the same scoped result. Increase the limit only through an explicit contract
change tied to a concrete downstream consumer.

For the two-depth 143484-outcome problem the positive inverse and the
independent-filter counterexample keep separate entries. Two duplicate
index records from the [earlier intake](https://github.com/gvakhrushev/d0_15/blob/07f0b842e24f2b754d998f64ef781c137f7948de/02_REGISTRY/gr_assembly/applications.json)
now sit under their respective owners in `index_history`. Their original IDs,
hypotheses, interfaces and evidence remain searchable and checked. Only the
owner is an active result. An old index entry cannot support an application.

The [pilot synthesis snapshot](SYNTHESIS_PILOT_20261129.md) retains the
byte-identical manually extended synthesis from pilot commit
`56d097dbae19d5dd9798150f5dd1ba3715dd33f6` (SHA-256
`2c9d676d6f2e8f04d9ef34f7cf2485c316d6e1224ea53ee4f2daff87cc8e7ead`).
`SYNTHESIS.md` remains generated from the current assembly contract.

The frozen gravity graph preserves all 44 IDs and its complete source bytes.
`migration` maps each original ID to a searchable `legacy:ID`; unresolved
historical scope stays historical. Its old root pin, next-step prose and
reported statuses are not current launch instructions or accepted applications.
The current route's input is frozen separately. Source snapshots are read for
integrity and targeted lookup, not mandatory reading for every agent.

The typed main inputs and endpoint-probe candidate have exact statement/scope
boundaries. Their indexing introduces no scientific acceptance. An existing
proof can be reused in multiple applications; a new owner does not require
re-proving the mathematics.

A load-bearing result may be indexed before a compatible application is ready.
It remains searchable context only and closes no obligation until a typed,
independently accepted application records the exact substitution. Keep such a
result on its own interface when it does not yet transport to
`native-programme-v1`.

## Current scientific gate

The [M1 analysis](../research/D0_RESEARCH_MAP_RU.md#следует-ли-вакуумное-уравнение-из-одного-m1) derives the sign change that preserves an earlier verdict through any sequence of comparisons.
The [full lap](../../03_FORMALIZATION/D0/Foundation/ComparisonExchange.lean) bounds the distinctions another internal route must carry on the occupied clock.
For [one execution](../research/D0_GR_CLOSURE_CONTRACT_RU.md#77с6-два-обмена-и-прежний-ответ-о-начале) the two timed questions
and the price law supply extra conditions. The exact curved vacuum gives
a nonempty family. Recovery for each computable regular solution with two
scalar fields uses the κ limit. The Lean consumer remains conditional on
`Limits`, `Admission` and `Work`. The [assembly](VIEW.md#obligations)
tracks external acceptance separately.

The first receipt tests a common clock charge that the late answer can miss.
A differentiable test of exact names can [miss a response of 3/16](../../90_ARCHIVE/d0_paid_existence_2026_12_21/NECESSITY_RU.md).
Use both signed changes on the same record.

| What must be established | Decisive comparison |
|---|---|
| [Admission](../research/D0_GR_CLOSURE_CONTRACT_RU.md#77с5-одна-прежняя-буква-вместо-нового-измерения) | Withhold one new letter. Can the receiver still verify the old one? Follow the original input through VJg. A fresh preparation at Jg can conceal an incorrect reply. |
| [Work](../research/D0_GR_CLOSURE_CONTRACT_RU.md#77с4-оба-поля-при-неизвестной-оплате-ожидания) | Move a payment between the ends of a contact. What could the payer read before it was due? Include information received earlier, failures and both ends of every trial. |

With both inputs, check the actual gain and the error in the full dual norm.
Keep 74 rows until the 32 internal equations have been solved. Check recovery
on the declared regular class with both scalar readings.

[Equal price on a wave](../../90_ARCHIVE/d0_strategy_2026_12_21/M1_STATIONARITY_RU.md#matter-bill) and
[equal gain on all returns](../../90_ARCHIVE/d0_strategy_2026_12_21/M1_STATIONARITY_RU.md#no-factor)
test different premises of `constitutive`. The latter permits a local fee
with no field input. The change from 54 to 55 active results reserves one
entry for this second exclusion. Both counterexamples retain their original scope.

Run `python3 -B tools/gr_assembly.py firewall` for the ordered inputs and
`python3 -B tools/gr_assembly.py why constitutive` for the proposed application.
The full digest is available with `python3 -B tools/gr_assembly.py application-digest two-verdicts-to-constitutive`.
See [all obligations](VIEW.md#obligations) for the scope of further decisions.
The separate Brinkmann instrument, unrestricted exterior matter and RAW-216
retain their own hypotheses. Exact roots in one vacuum family do not imply
exact finite recovery for arbitrary matter.

A check on the scope of the metric and matter tests uses the
[extra cosmology from #473](https://github.com/gvakhrushev/d0_15/blob/fd8c232ab513d4b9170f75f1f1c709732de5c0e1/05_EXPERIMENTS/CausalIntervals/check_price.py#L206-L237).
The relative current vanishes. At $n=1024$ and $T=n^{12}\sqrt n$, both signed
responses exceed the bound $9/256$ in absolute value on precisely the clock
coordinates 0, 5, 10, 15, 64 and 65. These are the four diagonal coframe
components and both scalar readings. [Reproduction in #474](https://github.com/gvakhrushev/d0_15/pull/474)
uses the reduced price identity (Ск86я.5).

For earlier approaches see the [CAR16 event identity](https://github.com/gvakhrushev/d0_15/blob/d0db8544f1573a2a7502a1c704e0515a899cc0de/02_REGISTRY/research/A4D_OBSERVER_COMPLETE_CAR16_JULIA_CHOI_STAR_DENSITY_WELD_2026_10_20.md),
[P25 mixed-source test](https://github.com/gvakhrushev/d0_15/blob/37263957b5c3ea2477acbac8b86f4b69c87e8e02/02_REGISTRY/research/A4D_P25_NATIVE_COST_FLOOR_PSD_MIXED_PALATINI_VACUUM_NO_GO_2026_10_20.md) and [fixedRIGHT preparation](https://github.com/gvakhrushev/d0_15/blob/4873b3c245a91bd8c9cb25bceeb82662e9f62944/02_REGISTRY/research/A4D_EXACT_CURVED_NATIVE_DIRAC_FIXED_RIGHT_PREPARATION_AND_SOURCE_2026_10_20.md).
The [earlier argument and its remaining rows](https://github.com/gvakhrushev/d0_15/blob/07f0b842e24f2b754d998f64ef781c137f7948de/02_REGISTRY/gr_assembly/README.md#current-scientific-gate)
and the [previous synthesis](https://github.com/gvakhrushev/d0_15/blob/07f0b842e24f2b754d998f64ef781c137f7948de/02_REGISTRY/gr_assembly/SYNTHESIS.md)
retain the original details. See [the working map](SYNTHESIS.md) for the limits
of each application today.

## Register or revise an execution

CONTROL adds the semantic binding in `contract.json` while registering the
ordinary task. Add these exact lines to its brief:

```text
Assembly: `TASK-ID`
Assembly-Slot: `constitutive`
Assembly-Carrier: `native-programme-v1`
```

`Assembly-Slot` names the primary obligation; `Assembly-Carrier` names the
interface whose full carrier/action/source contract dispatch will print. These
must match the registered binding. A different carrier requires an explicit
`distinct-from` edge in `carrier_distinctions` and an
`Assembly-Distinct-From: edge-id` line in its brief; it remains separate until
a reviewed transport proves it can fill the slot. A slot already accepted on
the same carrier is blocked before a new branch starts.

The binding records its exact statement, interface version, scientific work
key, named consumer, disjoint write paths, `start_requires`, retained `assumes`
and `completion_requires`. These are scientific interface data, not task
states. Existing classes and WIP limits apply unchanged.

The dispatcher and lifecycle start reject a competing task with the same
scientific work key, even if its carrier or interface changes, an already
discharged objective, unresolved actual start inputs, a reviewed scoped no-go or
live WIP overflow. Changing a task name or interface does not make its question
independent. CONTROL assigns a new work key only when the exact question and
parent consumer are genuinely different. A different interface still needs
explicit transport maps and pinned proof before a result can be substituted. A
bounded independent verification uses explicit `mode: verification`; it still
needs registration, inputs and capacity.

Only `start_requires` gate an otherwise independent conditional lemma's start.
Logical method requirements gate acceptance. A negative existence result is
never a satisfied positive existence input. An obstruction is recorded with
its exact scope and reopening condition. A genuinely different question gets a
new scientific work key and named consumer. Reopening the same scoped question
requires `reopens.attempt` and the actual hypothesis/scope `delta`; changing a
task label or carrier/interface alone does not reopen the old question.

## Record a result and its actual use

```bash
python3 tools/gr_assembly.py template TASK-ID
python3 tools/gr_assembly.py check
python3 tools/gr_assembly.py application-digest APPLICATION-ID
```

Use the template in the existing result/intake workflow; fill it into
`applications.json`. It is a skeleton, not evidence. The result needs a full
published commit, source path, SHA-256, proof kind, scope level, exact statement
and every remaining named hypothesis. Read the pinned owner rather than a chat
summary. A frozen source copy may preserve bytes from a research branch; record
its real published origin and verify that origin at intake.

An application identifies its result, target obligation, proof method and exact
parent substitution location. Map every hypothesis by one of these means:

- `obligation`: an actual required result, which must be discharged;
- `evidence`: a pinned proof of this hypothesis;
- `target_hypothesis`: a named condition already quantified in the exact scoped
  conclusion, such as the endpoint theorem's declared smooth pencil;
- `assumption`: a still-open premise, which keeps the application conditional.

Target hypotheses describe the theorem's declared mathematical domain. They
must not smuggle in physical admission, a selected action, or the Einstein
equation. A universal physical conclusion cannot silently inherit a restricted
or conditional proof. The reviewer checks that distinction.

If interfaces differ, provide a pinned transport proof and explicit maps for
carrier, action, variations, source, normalization, refinement and scope. The
same carrier with a different action is not compatible automatically. A finite
certificate cannot fill a refinement-uniform family premise. A passport cannot
fill an internal premise. A classification target may consume a scoped no-go;
that does not discharge the positive GR goal.

The digest command prints the exact acceptance marker. An external reviewer
records it in the existing parent/intake artifact, on a published fixed commit.

```text
External-Reviewer: NAME
Assembly-Acceptance: APPLICATION-ID DIGEST
```

Place `External-Reviewer: NAME` immediately before each acceptance marker
on its own line. The name must match `review.by`. Verify independently that
the reviewer is external and human. The program checks the declaration and
rejects known automated signatures. It cannot establish identity.
Then set `review.external` to true and `review.state` to `accepted`, with that reviewer, digest and
the decision's full ref/path/SHA-256. The reviewer differs from the result owner.
The marker binds the statement, method, interfaces, maps, source evidence,
quantifiers, hypothesis map and exact consumed prerequisite contracts. Changing
any of these requires a new decision. An unrelated unused alternative method
does not invalidate the existing proof.
Rejected/proposed applications do not close anything. Ordinary prose changes
outside the bound contract do not manufacture a new scientific result.

All inputs of one method are required together; alternative methods are OR
branches. Multiple accepted proofs may supply the same obligation. Accepted
conditional applications retain their open assumptions. Machine validation
checks the declared contract and immutable evidence, while mathematical
applicability and the truth of a transport remain the reviewer's responsibility.

Retirement and Ready PR validation require a complete scoped terminal submission
for every original completion premise. Proposed applications can satisfy this
submission check, with all inputs supplied and no remaining extrinsic physical
assumption. This lets a review candidate reach Ready for final replay and
independent acceptance. Submission readiness never discharges a scientific
premise or goal. CONTROL checks the pinned acceptance before scientific delivery
and parent use. A useful reviewed slice may be consumed while its parent PR
remains open; the original raw terminal still prevents retiring that parent on
an intermediate positive construction.

## Prior attempts and input changes

`search` indexes result statements, hypotheses, owners and pinned evidence paths
without printing accumulated verification prose. `attempts` also searches the
exact typed question and its assumptions, alongside the reported scope; historical
entries require a typed intake before automatic enforcement. A new typed attempt
in `applications.json` names the exact work key/interface, negative result, scope
and reopening condition.
Its independent acceptance uses the same pinned marker/digest discipline.
The intake template supplies the readable scientific question and its digest;
include both in an attempt. A reviewed obstruction applies to that frozen
question. Use `application-digest ATTEMPT-ID` to obtain its acceptance marker.

If several accepted attempts share a work key and interface, use a list of
`{attempt, delta}` entries in `reopens`. Explain the changed input for each
obstruction once. A single object still works for one attempt. No explanation
reopens an unchanged question.

```bash
python3 tools/gr_assembly.py impact --base origin/main --ref HEAD
```

`impact` reuses `research_input_closure.select` for changed scientific files,
transitive inputs and unknown dependencies. It identifies applications whose
pinned result source or snapshot, acceptance decision, route input or named
parent consumer changed, so CONTROL can review compatibility and refresh any
affected provenance. Old pinned theorems do not become false because a new
version is proposed. Selection is not replay: the query never executes
certificates or rewrites receipts.

`potential_downstream` counts reachable obligations;
`newly_ready_if_proved` assumes the specified output and checks the actual AND
inputs/OR methods. Neither is a probability, a claim that proof will succeed,
or authorization to auto-dispatch. Prefer a ready intake or a decisive premise
with a named consumer; keep independent work moving.

## Verify a change

```bash
python3 tools/test_gr_assembly.py
python3 tools/gr_assembly.py check
python3 tools/gr_assembly.py render
python3 tools/gr_assembly.py render --check
python3 tools/validate_agent_protocol.py
```

The CI guard covers graph cycles, missing references, stale source/acceptance
hashes, all hypothesis bindings, outcome/scope mismatches and generated-view
drift. Fixture controls cover duplicate execution, WIP, live lookup failure,
independent conditional work, retirement bypass and read-only behavior.
Scientific certificates and Lean are replayed only under the existing
change-based validation budget.

Measure usefulness by bounded lookup cost, time from result publication to
actual substitution, avoided repeated attempts and the cost of maintaining an
intake. Node, document and PASS counts are not scientific progress. Do not add
a recurring audit or a second task scheduler to maintain this layer.


## Research notes from 22 October


### 22 October — original full128 Golden twin: irreducible classical record entropy grows LINEARLY even with complete quantum DR; source-carrying p³ port-price

[New native full128 exact fixed-n quantum-side-information and code-source theorem](../research/A4D_ORIGINAL_FULL128_GOLDEN_TWIN_IRREDUCIBLE_CONDITIONAL_INFORMATION_2026_10_22.md) joins the exact old coherent-vs-registered Choi hidden-information coefficient to the genuinely UNMODIFIED complete sequential original128 CAR instrument. Every REAL nonblank Walsh row has scalar port twins \(K_{2j}=pL_j,\ K_{2j+1}=\sqrt p L_j\), with original conditional \((p^2,p)\), so full recorded bits remain independent of all subsequent DATA, retained oldRIGHT and observed row words. The fixed true nonblank effect is \(4p^2\Delta(I-\Delta)\succeq \kappa I,\ \kappa>.019\) on the real original regular boost chart. Thus \(H(Z^n|DR_n)>.0126n\) nat even with FULL final quantum state; any exactly readable CLASSICAL archive must satisfy \(\ln M_n>.0126n\). The original Golden unpadded cost (1,2), reference \((p,p^2)\), creates a non-fitted \(p^3\) Golden Kraft excess PER nonblank row, exactly \(\mathbb EN_{\rm NB}p^3\) within the true complete row-conditioned path KL. Its stationary original genuine field source is \(D_r/n=-0.0007130815\ldots\) on r1/9 and is algebraically strict, while the previously owned full prepared-input paired-incidence Book \(H+J\) source is bounded by \(0.000229n\); typed native Ward discrepancy exceeds \(0.000471n\) at EVERY finite horizon.

[Actual pinned 128-source two-tick checker](../research/sources/d0_native_golden_twin_info_2026-10-22/check_native_twin_memory.py) and [transparent original formula local receipt](../research/sources/d0_native_golden_twin_info_2026-10-22/RESULT_LOCAL.json) preserve all 128² fine slots, true n2 reduced Choi DR and complete port KL. The theorem is for FIXED n no-feedback-control original repeated native instrument. For a physically PORT-sensitive stopped tree, the different [native first-match controller source](../research/A4D_NATIVE_STOPPING_CONTROLLER_AND_QUANTUM_SOURCE_REDUCTION_2026_10_22.md) has a necessary additional history-dependent information correction. Neither selected Book03 scene \(\Delta_N(V)\), physically compulsory branch-Info, same prepared full42 native Palatini/CA source equivalence nor uniform actual PF/raw216 GR is discharged; \`GR_closed=false\`.


### 22 October — full128 native POINTER LABELLING and same-run unique Kraft/Gibbs/Holevo source projection

[Actual Golden X code-orientation test](../research/A4D_ORIGINAL_FULL128_GOLDEN_POINTER_X_INVARIANT_BOOK_DIFFERENT_PRICE_2026_10_22.md) supplies a missing hard physical selector, not a new source/root. On EVERY original real CAR16 Walsh row j>0, TRUE Kraus port pair is (p L_j,sqrt(p)L_j); swapping that pair by an original row-controlled Golden X BEFORE registration preserves the complete DATA/oldRIGHT CPTP channel, the original K0, the entire 118272-dimensional pointer-support P_rec, the full one- and next-native-tick Book/paired-incidence Hodge spectra, and even full fine Shannon, yet changes honest 0/10 Cost–Info by EXACTLY p³ q_nonblank on the same original input. The native r1/9 source difference is −0.0007130815017834955 Golden units/tick, with the exact original stationary h,mu rationals. Such an X needs genuinely selected/paid controller/clock work. Original orientation wins the conditional price test iff an assumed extra per-nonblank control costs at least p³; M1/G0 admission/cost is NOT thereby proved. The different coarse N1 exterior rare OR output has original r<1e−5 and uniquely cheaper majority 0-label: a global output bit swap increases its code cost by 1−2r>0, so port task types must not be mixed.

[UNIQUE no-fit Kraft/Gibbs/Holevo projection on ONE original actual 128-outcome cq record](../research/A4D_ORIGINAL_FULL128_UNIQUE_KRAFT_GIBBS_HOLEVO_SAME_RUN_INFORMATION_PROJECTION_2026_10_22.md): given true code reference mu=(p,p²), true row q_J, actual initial oldRIGHT and DECLARED native Gibbs sigma_delta at beta=2p², minimizing D(actual cq history||eta_J × mu × sigma_D × true rho_R) over ALL eta produces exactly
\[
K_{B|J}+D(\bar\rho_D\Vert\sigma_\beta)+I(D:R)+I(JB:DR).
\]
No fitted coefficients, commuting-CAR assumption or frozen moving preparation; unique eta=q_J. Book03 Gibbs Hodge variational identity gives \(H_\beta(\Delta)=S(\rho_*)/\beta-h+D(\rho_*\Vert\sigma_\beta)/\beta\) if THAT native Delta is physically selected. At real r1/9 genuine 75-digit OUTWARD sources: full original PORT \(D_r[K_{B|J}/\ln\varphi]\in(0.00310562817431861,0.00310562817431862)\), Gibbs relative entropy source in nats \(\in(0.01504610155394310,0.01504610155394312)\). Numerically original entire 128 Kraus Holevo≈0.00016955914 nats and total projected score≈0.47288690714 nats. [Git-blob-pinned new checker](../research/sources/d0_original_full128_information_projection_2026-10-22/check_native_kraft_gibbs_holevo.py), [transparent original local replay and interval result](../research/sources/d0_original_full128_information_projection_2026-10-22/RESULT_LOCAL.json).

**Physical remaining gate:** conditional maxentropy over field-moving row priors is a TYPED FORGETTING, not the true fixed original complete fine row/archive code; a fixed row prior contains the previously exact 11-born-Walsh \(r²\ln r\) source. The above positive no-fit score is NOT itself original compulsory Book03 \(\operatorname{Info}\) or SCENE \(\Delta_N(V)\). Complete Book cut/heat/Info selection, both fine and OR actual recorded task, all independent full42 moving input/oldRIGHT/controller/clock Eulerians, and genuine source-preserving PF/raw216 remain unproved. The original unpadded h0 nonflat 42-root and Golden \(h²\)-aperture scale option are consumers, not proof of physical universal GR. GR_closed=false.


### 22 October — SAME original full128 nonreset harmonic Info now has a unique quantum transfer-LOG operator; iid Shannon fails by a nonzero native C1 source

[New actual original CAR16 quantum CP first-return spectral-entropy theorem](../research/A4D_ORIGINAL_FULL128_QUANTUM_TRANSFER_LOG_HARMONIC_RETURN_INFO_2026_10_22.md). Define ORIGINAL full128 two-port CP instruments \(\mathcal I_a\), killed complete nonmatch maps \(\mathcal T_a=\Phi-\mathcal I_a\) and actual moving stationary DATA \(\rho_*=\Delta^{-1}/\operatorname{Tr}\Delta^{-1}\). When the original full fine outcome is retained each tick and the PORT-only controller stops at the first later same bit **without** DATA reset, its physically recordable harmonic waiting observable obeys
\[
\mathbb E H_N=\sum_a\operatorname{Tr}[-\log(I-\mathcal T_a)]\mathcal I_a(\rho_*)
=\sum_a\operatorname{Tr}[-(I-\mathcal T_a)\log(I-\mathcal T_a)]\rho_*.
\]
Consequently the exact native normalized transfer-power functional \(\mathcal Z(s)=\sum_a\operatorname{Tr}[(I-\mathcal T_a)^s\rho_*]\) satisfies \(\mathcal Z(1)=1,\ -\mathcal Z'(1)=\mathbb EH_N\). For independent PAID iid native preparations it reduces to \(-\sum q_a\log q_a\); on the true CAR16 unreset channel the extra quantum history is NOT zero. The complete Lorentz source includes independent native \(\dot K,\dot T,\dot\rho_*\), with a genuine analytic first source, no fitted Info.

Actual same full128 r1/9: \(H(q)=0.069485331274536\), \(\mathbb EH_N=0.0694749093022153\), difference \(-1.042197232\times10^{-5}\) nats; real boost first-source difference \(-1.974065833\times10^{-4}\); the *separate true complete stopped-history* KL entropy deficit is only \(+1.55893328\times10^{-8}\) nats, and must NEVER be equated to \(-[\mathbb EH_N-H(q)]\). The complete native finite-K cap and C1 tails are controlled from ORIGINAL positive \(\mathcal I_a^\ast(I)\) effects (\(\eta_1>1/80,\eta_0>49/50\)); at K3900 value error <\(3\times10^{-23}\), first-source error <\(10^{-17}\). [Source-pinned original full128 replay/checker](../research/sources/d0_native_transfer_harmonic_2026-10-22/check_original_quantum_harmonic.py) consumes original K/DK, independently checks matrix log and true K3500 complete stopped-port KL. The old iid harmonic-Shannon theorem remains VALID on independently paid fresh-preparation tasks; importing it into the quantum noreset physical first-match is WRONG.

**Remaining physical Gate:** The mathematical CP state-weighted \(-\log(I-\mathcal T)\), Book03's Hilbert-space \(-\log\det(I-\zeta F)\), and actual stopped fine-record Cost−Shannon/KL are THREE different operators/rewards. Only one actually G0/M1-selected original future task and compulsory vertex Info/SCENE \(\Delta_N(V)\), paid oldRIGHT/preparer/controller/clock/field writer and all42 Euler can decide the complete action. True h0 unpadded 42-root and original all-order PF remain math consumers; NO promotion, \`GR_closed=false\`.


### 22 October — exact Golden code price is NOT YET a full 42-field C² source, regardless of grid values and finite secants

[Whole42 original Golden finite integer-code C¹/C² source-identifiability theorem](../research/A4D_FULL42_GOLDEN_CODE_GRID_C2_SOURCE_IDENTIFIABILITY_GATE_2026_10_22.md). Consume the positive concurrent exact ORIGINAL Golden Boolean predicate \(\,J_c=-\ln(1-\zeta4p^3)n(c)\,\), entire retained Golden Cost−Info \(S_c=B+\Gamma\kappa n(c)/D\) and genuine source-proportional code SECANTS, plus the conditional Palatini continuation/Ricci-flat vacuum theorem. For fixed finite address D, integer n(c) is locally constant in ANY continuously varied 42-dimensional field chart. Exact grid values and ALL finite differences do not select a C¹ or C² real original field source: a smooth O(h) period-h perturbation leaves every grid value/finite secant unchanged and shifts a true Euler source by \(3/7\), while an independently NONNEGATIVE O(h²) period-h perturbation leaves the stationary root/grid/first derivatives unchanged and shifts a genuine 42-Hessian component by 5. These are exact mathematical nonidentifiability counterexamples, NOT physically admissible new Golden gates. Their separate [exact stdlib/SymPy checker](../research/sources/d0_native_code_c2_identifiability_2026-10-22/check_native_code_grid_c2_selection.py) is in #334; six exact algebraic scale checks were also run independently locally.

The precise remaining POSITIVE physical selection criterion is either: original M1/G0 selects the specific smooth Bernstein/native controller and proves its entire paid Book03 \(\Delta_N,P_N,\operatorname{Info}\) source and independent 42-writer first/second jets; or the actual full source has honest uniform \(C²\) proximity, with original AF/PF/refinement and native gain, to the previously certified unpadded N1/PALATINI scalar. If only finite code counts or true Born/Bellman \(\operatorname{Info}\) are supplied, the old strict universal no-selectivity theorem still applies: no Einstein equations follow from those premises alone. No physical GR promotion; \`GR_closed=false\`.
