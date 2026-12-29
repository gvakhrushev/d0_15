# Does the ranking survive a change of mass estimate?

On the **same 315 events**, using the sum of component masses gives a lower RMSE for
$1/\varphi$ than for $k=0$. Using the separate total-mass estimate reverses
that comparison. Each of the four pairwise rankings reverses. With the second
estimate, $1/2$ beats $1/\varphi$ in each of the five releases, both with and
without the cut on observed loss.

This is a retrospective sensitivity check of [Book 07 §07.48](../../../01_BOOKS/BOOK_07_GRAVITY_LIMIT_AND_FINITE_GEOMETRY.md#0748-merger-mass-loss-in-a-fixed-catalog).
The rivals were chosen after examining the data. The exercise cannot identify a
physical coefficient. `D0-PASSPORT-LIGO-CATALOG-001` remains open.

## Offline replay

Use Python 3.9 or newer from the repository root. The checker uses the standard
library, never fetches data and never writes reports. The [existing passport](../README.md)
documents how to obtain the pinned file separately. The optional `--catalog PATH`
accepts another local copy with the same SHA-256.

```sh
D=05_EXPERIMENTS/GWOSC/sensitivity
python3 -B "$D/check.py" --check
python3 -B "$D/test_sensitivity.py" -v
```

For all per-release values, positive margins and 16 complete witness lists, run
`python3 -B "$D/check.py"`. Both modes recompute and verify the same report.
The short form prints the table and a final status. The default prints JSON.

| Exit | Meaning |
|---:|---|
| 0 | `PASS_GWOSC_SENSITIVITY`. The calculated report matches [reference.json](reference.json). |
| 2 | `MISSING_DATA`. The external table was unavailable. |
| 3 | `INPUT_MISMATCH`. Check the manifest, file digest, source fields or published selection. |
| 4 | `RESULT_MISMATCH`. A bound was inconclusive, a scored prediction was undefined or the reference check failed. |

These codes describe valid invocations of the checker. The test suite also works
without the cache. It explicitly skips the two source-data tests in that case.
Running the remaining tests alone cannot verify the external input.

## Matched samples and the only changing variable

[GWOSC v25](../gwosc_manifest.json) is pinned to member SHA-256
`781bb3c1811dddc342f093c9f8ee803a78e7f21e894410d6ac328907fa28371a`.
All four masses are source-frame estimates in solar masses. Spin is dimensionless.
The [original implementation](../../../04_CERTIFICATES/vp_ligo_merger_mass_defect_current_catalog.py),
the catalog manifest, the three published tables and the claim row agree between
[the audit base](https://github.com/gvakhrushev/d0_15/tree/1cc7a6992de75eafaacb1e1072604421b3f9aca2)
and [the worker base](https://github.com/gvakhrushev/d0_15/tree/a368fc49ce6c36883ea0278fa32dea7e7d6846f4).
Only a space before the final period changed in the displayed formula of §07.48.

1. Of 492 events, 145 lack a required component or final mass, 13 next lack
   spin and 10 next lack both search fields. Zero counts as present. On the
   324 complete events, the published coefficient fails its domain for
   `GW190814_211039-v3`, `GW191219_163120-v1` and `GW200210_092254-v1`.
   We do not score a reduced sample obtained by discarding undefined predictions.
2. Requiring $m_1,m_2\ge3$ excludes seven records, including `GW170817-v3`,
   whose separate total is absent. All 317 remaining rows have both mass
   estimates. The calculation retains negative losses.
3. The common 315 use the original cut $m_f\le m_1+m_2$ for **both** comparisons.
   We match the [published rows](../ligo_current_mass_defect_results.csv) by
   versioned ID, common name, release, both component masses, final mass and spin.
   An event key can include a timestamp omitted from its common name.
   Dropping this last cut restores exactly the two rows below.

| Event | $m_1+m_2$ | $m_f$ | Separate total | Loss A | Loss B |
|---|---:|---:|---:|---:|---:|
| GW200308_173609-v1 | 84 | 88 | 92 | −4/84 | 4/92 |
| GW241116_151753-v1 | 94 | 95 | 99 | −1/94 | 4/99 |

The five release counts in order GWTC-2.1-confident, GWTC-3-confident,
GWTC-4.1, GWTC-5.0 and GWTC-6.0 are 41, 31, 84, 96, 63 for 315 and
41, 32, 84, 97, 63 for 317. The two masses differ on 248 and 250 events
respectively. The same source record supplies all variables for each event.

$$
\eta=\frac{m_1m_2}{(m_1+m_2)^2},\qquad
\xi=\eta\left(\frac38+\frac{\chi_{\rm eff}}8+\frac{\chi_{\rm eff}^2}3+k(4\eta-1)\right),
\qquad p_k=1-\sqrt{1-\xi},\quad 0\le\xi<1.
$$

Only $M$ in $y=1-m_f/M$ changes. A uses $m_1+m_2$ and B uses
`total_mass_source`. In particular the denominator of $\eta$ stays fixed.
There is no fitting or clipping. Each event gets equal weight.

| $k$ | 315 A | 315 B | 317 A | 317 B |
|---|---:|---:|---:|---:|
| $1/\varphi$ | 0.007445924072 | 0.004370481614 | 0.008875512846 | 0.004478038302 |
| 0 | 0.009421300449 | 0.004211437195 | 0.011064897144 | 0.004200319552 |
| 1/2 | 0.007572375295 | 0.003794520181 | 0.009082518832 | 0.003873803785 |
| 5/8 | 0.007442769250 | 0.004409470765 | 0.008866944994 | 0.004518576349 |
| 2/3 | 0.007434037249 | 0.004652021837 | 0.008824384385 | 0.004770130257 |

**Correction to the [audit table](../../../02_REGISTRY/audit_2026_12_29/data.md).**
For 315 B the values for $1/\varphi$ and $5/8$ round to **0.004370** and
**0.004409** at six places. The table printed 0.004371 and 0.004410.
The [archived numeric output](../../../02_REGISTRY/audit_2026_12_29/inputs/gw_sensitivity.json)
agrees with all 120 rounded values here. The rankings are unchanged.

## Smallest number of changes on the common 315

A switch changes the response for selected IDs in both models. A removal deletes
the same IDs in both models. Rows are never reselected. Mixed conventions are a
diagnostic of influence. They would be an outcome-dependent choice of estimator.

| Rival | Winner A | Winner B | A→B | B→A | Remove in A | Remove in B |
|---|---|---|---:|---:|---:|---:|
| 0 | $1/\varphi$ | 0 | 52 | 1 | 68 | 2 |
| 1/2 | $1/\varphi$ | 1/2 | 5 | 24 | 11 | 59 |
| 5/8 | 5/8 | $1/\varphi$ | 2 | 41 | 3 | 74 |
| 2/3 | 2/3 | $1/\varphi$ | 1 | 48 | 2 | 79 |

For example, switching only `GW230712_090405-v2` changes the winner against
$2/3$ from $2/3$ to $1/\varphi$. Against 0, every set of at most 51 changes
preserves the initial winner and the reported 52 IDs reverse it.

**Proof of minimality.** For an event form the difference of squared errors
$d_i=(p_{1/\varphi}-y_i)^2-(p_k-y_i)^2$. Comparing the sums suffices because
both RMSEs use the same positive divisor, also after a paired removal. Orient
both configurations by one sign so the original sum $S$ is positive. Write
$a_i$ for the oriented original contribution and $b_i$ for the alternative
(zero for removal). Changing a set $J$ gives $S-\sum_{i\in J}g_i$ with
$g_i=a_i-b_i$. For $|J|\le m-1$ its lower bound is

$$
S_{\rm lo}-\sum_{j=1}^{m-1}\max(0,g^{\downarrow}_{{\rm hi},j}),
$$

where the upper endpoints are sorted in decreasing order. The certificate
requires this bound to be strictly positive. Separately, take the $m$ largest
**lower** endpoints of the gains and directly sum the new contributions on
those IDs and the old ones elsewhere. The upper bound must be strictly
negative. These two signs prove the minimum over all subsets. A tie or
inconclusive enclosure cannot pass. The fields `prior_e18` and `crossed_e18`
are positive lower bounds on the two margins in units of $10^{-18}$,
rounded down. The operations `replace_A` and `drop_A` start at A, and the
other two start at B.

**Arithmetic and independent checks.** [bounds.py](bounds.py) treats JSON
decimals as exact reported numbers. Integer square roots enclose $\sqrt5$
and $\sqrt{1-\xi}$ on a $10^{-50}$ grid. The code directly squares enclosed
residuals, allowing zero inside the interval. It sums the bounds in units of
$10^{-100}$ and requires identical rounding of the two RMSE endpoints at 12
places. For each nonnegative endpoint $x$ of the mean square, the rounded
integer is $\lfloor(\lfloor 2\cdot10^{12}\sqrt{x}\rfloor+1)/2\rfloor$.
The [audit](../../../02_REGISTRY/audit_2026_12_29/inputs/gw_switch.py) instead
bounds the product of a difference and a sum. The tests check containment of
2,520 new bounds in those archived intervals, compare all witnesses with the
[original lists](../../../02_REGISTRY/audit_2026_12_29/inputs/gw-switch.json),
and exhaust all subsets in 251 small strict cases. They also check the
published 315 predictions and residuals within half of the last decimal place.

The 6 KB reference was frozen from the published selection and audit outputs,
with a separate 95-digit Decimal calculation of RMSE. The CLI only reads it.
Identity digests cover sorted `[event_id, release]` pairs. The witness digest
covers the JSON object of sorted ID lists keyed by competitor and operation.
Both use SHA-256 of compact JSON with sorted keys and no spaces.

Catalog summaries can differ for the sum and its components. Arithmetic bounds
do not measure sampling error. A physical test still needs paired posterior
draws, a justified final-mass estimator and an independent sample with the
coefficient, selection, domain failures and loss fixed in advance.

Event IDs, releases and catalog estimates are from LIGO Scientific Collaboration,
Virgo Collaboration and KAGRA Collaboration, [GWOSC Event Portal Snapshots v25](https://doi.org/10.5281/zenodo.25386521),
[CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). The selections,
comparisons, interval proofs and sensitivity calculations are derived here.
