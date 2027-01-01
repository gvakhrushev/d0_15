# What the Accuracy Threshold Tests in the PDG Strict Passport

[Task WRK-D0-PDG-COVERAGE](https://github.com/gvakhrushev/d0_15/blob/a770ce058d77efc60a909856719687d672998095/00_WORK/tasks/WRK-D0-PDG-COVERAGE.md) · [Book 04, §04.21](../../../01_BOOKS/BOOK_04_SPECTRUM_MATTER_AND_FINITE_SELECTOR_THEORY.md#0421-falsification-rules) · [Book 05, §05.15.1](../../../01_BOOKS/BOOK_05_VERIFICATION_STATUS_AND_CERTIFICATE_DISCIPLINE.md#05151-pdg-strict-passport-protocol)

**Takeaway for consumers.** When the nearest logarithmic formula is chosen *after* reading each mass, the median relative error stays strictly below $5\%$ for **every** twelve real masses in $[0.5, \, 200{,}000]\text{ MeV}$. Pointwise across the full grid, the exact worst-case relative error is even smaller—approximately $0.924528\%$. Consequently, merely passing the $5\%$ threshold does not discriminate inside this mass band. The empirical median ($0.0903095\%$) is an order of magnitude smaller than the grid bound, so its origin and statistical significance require a separate pre-committed assignment test.

## Comparison Against the Executable Passport

The [executable passport](../../../04_CERTIFICATES/vp_pdg_strict_passport.py#L94-L114) enumerates $t = 2^n \varphi^k \kappa$ in MeV over $-16 \le n, k \le 16$ and the 11 distinct Fibonacci multipliers $\kappa \in \{1, 2, 3, 5, 8, 13, 21, 34, 55, 89, 144\}$ (without multiplying by $m_e$). GeV inputs are multiplied by $1000$, and for each target $m$ the search minimizes
$$
\bigl|\log_{10} m - (n \log_{10} 2 + k \log_{10} \varphi + \log_{10} \kappa)\bigr|,
$$
breaking ties by $(|n| + |k| + \mathrm{rank}(\kappa), |n|, |k|, \kappa, n, k)$ ($\mathrm{rank} \ge 1$). Separately, [lines 156–175](../../../04_CERTIFICATES/vp_pdg_strict_passport.py#L156-L175) evaluate $|t - m| / m$ and compare the 12-mass median against the $0.05$ threshold specified in [`pdg_strict_protocol.json`](../pdg_strict_protocol.json).

The [Lean bridge](Passport.lean) imports [`PDGCover.lean`](../../../02_REGISTRY/audit_2026_12_29/inputs/PDGCover.lean) unchanged: `includes` embeds the $\kappa = 1$ sub-rectangle ($-16 \le n \le 16$, $3 \le k \le 15$) into the full candidate set, `positive` and `full_cover` transfer coverage, `exists_best` and `as_log` establish logarithmic minimization, `any_best` proves $|t - m| / m < 3/100$ for every minimizer on $[0.5, \, 200{,}000]$, and `median_pair` bounds the two-element median average over $\mathbb{R}$ independently of any empirical table entries.

## Exact Boundary

The [exact finite-grid solver](exact_grid.py) scales every point by $2^{16}$ into $\mathbb{Z}[\varphi]$ ($a + b\varphi$ with $\varphi^2 = \varphi + 1$, $\varphi^{-1} = \varphi - 1$) and decides signs of $u + v\sqrt{5}$ using exact integer arithmetic, merging value collisions while preserving all representing formulas and tie-break priorities.

Between adjacent distinct grid values $a < b$, the logarithmic midpoint is $m = \sqrt{ab}$, where the multiplicative ratio $R = \sqrt{b/a}$ attains its local maximum (yielding relative error $1 - 1/R$ if the lower neighbor wins the tie, or $R - 1$ if the upper neighbor wins):

| Candidate set | Formulas | Distinct values | Interior midpoints | Exact worst-case ratio $R$ | Ties attaining $R$ |
|---|---:|---:|---:|---|---:|
| $\kappa = 1$ sub-rectangle | 429 | 429 | 242 | $\sqrt{\varphi^3 / 4}$ | 186 |
| Full grid | 11,979 | 9,900 | 5,058 | $\sqrt{8 / (3\varphi^2)}$ | 27 |

On all 186 worst-case ties of the $\kappa = 1$ sub-rectangle, the tie-breaker selects the lower neighbor, giving an exact supremum of $2.90855136\ldots\%$ (approached from the right). On the full grid, the tie-breaker selects the upper neighbor at all 27 worst-case midpoints (e.g., $(8, 4, 3)$ vs $(11, 2, 1)$), attaining $0.92452774\ldots\%$ exactly.

## Minimum Deletions Required to Violate a Threshold

[Deletion tests](test_coverage.py) determine the exact minimum number of distinct values or formulas that must be removed to create a gap $(m/c, \, c m)$ ($c = 1 + p/100$) inside $[0.5, \, 200{,}000]\text{ MeV}$:

| Strict threshold $p$ | Minimum deleted values | Minimum deleted formulas | Witness $m$ (MeV) | Surviving neighbors |
|---|---:|---:|---:|---|
| $3\%$ | 11 | 13 | 155,855 | $(1, 16, 34)$ and $(6, 14, 3)$ |
| $5\%$ | 21 | 25 | 149,440 | $(3, 15, 13)$ and $(8, 10, 5)$ |

In both rows a single witness simultaneously attains both lower bounds, verified in exact integer arithmetic.

## Transfer to Floating-Point Execution

Because machine logarithms can split mathematically equal grid values, [`runtime.py`](runtime.py) audits all 11,979 stored `binary64` logarithms $p$, machine powers $y = 10^p$, and exact algebraic values $t$:

- With $j = \lfloor 1000 p \rfloor$, outward-rounded rational bounds verify $10^{(j-1)/1000} < t, y < 10^{(j+2)/1000}$, proving $|\log_{10} t - p| < 0.002$ and $|\log_{10} y - p| < 0.002$.
- Combining the exact grid logarithmic radius ($< 0.004$, since $R < 1.00925$ and $1.00925^{250} < 10$) with input and selection tolerances ($0.001$) gives
  $$
  |\log_{10}(y / m)| < 0.004 + 0.002 + 2 \cdot 0.001 + 0.001 + 0.002 = 0.011,
  $$
  and exact integer exponentiation $10^{11} \cdot 100^{1000} < 103^{1000}$ proves $10^{0.011} < 1.03$ ($< 3\%$).
- In the CPython reference environment, the 11,979 formulas produce 10,496 distinct `binary64` logarithms; across both endpoints and all 5,058 rounded midpoints, the passport never steps outside the true adjacent pair (switching tie-break neighbor at 1,315 midpoints).

## What Remains to Be Tested on Empirical Data

The manifest pins the [2025 PDG table](../data/mass_width_2025.mcd) (317 distinct positive-mass absolute PDGIDs, partitioned by seed `20250101` into 262 exploratory and 55 held-out entries; 12 core PDGIDs form the median, of which only PDGID `3` lies in the 55-entry subset). Because the formula index $(n, k, \kappa)$ is chosen *after* reading each mass, `PASS_PDG_STRICT_PASSPORT` (`D0-PASSPORT-PDG-STRICT-001`, `PYTHON_CERTIFIED`) functions as an execution and grid-density check rather than an out-of-sample pre-assigned mass prediction. A genuine predictive test requires pre-committing the map $\mathrm{PDGID} \mapsto (n, k, \kappa)$, units, calibration, missing-data rule, and rejection threshold before reading held-out masses.

## Reproducibility and Input Provenance

Between the [audit snapshot](https://github.com/gvakhrushev/d0_15/commit/1cc7a6992de75eafaacb1e1072604421b3f9aca2) and execution base `a770ce058d77efc60a909856719687d672998095`, all pinned inputs match [initial audit control](../../../02_REGISTRY/audit_2026_12_29/inputs/pdg_control.py) and PR #560:

| Input | SHA-256 |
|---|---|
| `vp_pdg_strict_passport.py` | `3c297742e09cbb2d7a8f67a87f9f1a200b477844570f4b0dceab8617568fada3` |
| `pdg_strict_protocol.json` | `154b917196593827d5c7a00d89c6946cbd37a33bb816a7761e44af9bbc4ca903` |
| `pdg_dataset_manifest.json` | `1cbba36dcee8826101090b7a544c6cf8cb8a7313784adf8d3e53b49fdb597aba` |
| `mass_width_2025.mcd` | `7073c02222f08c19f5c40e422c5a54e9f9a75622b9e10b1b64096144e262d4b5` |
| `PDGCover.lean` | `299eeeb7e4dc28903e1eb1be33b51507b2b3e29f9b1e2f56aaf01ec8e48e2e4d` |

Note: `vp_pdg_strict_passport.py` above records the historical audit-snapshot digest; run from the repository root with Python 3.11 and Lean 4.30.0 + Mathlib:

```bash
P=05_EXPERIMENTS/PDG/coverage
python3 -B "$P/replay.py"
python3 -B "$P/check.py" --boundaries
python3 -B "$P/test_coverage.py"
python3 -BOO "$P/test_coverage.py"
python3 -B 04_CERTIFICATES/vp_pdg_strict_passport.py
```

[`replay.py`](replay.py) builds the Lean coverage modules in a clean temporary package and verifies that all nine declarations depend exclusively on standard Lean axioms (`propext`, `Classical.choice`, `Quot.sound`).
