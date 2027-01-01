# Joint Verification of Event Order and Operational Price

This package independently tests the field-equation residual at a single spacetime point from two sides: (1) causal event order coupled to the two scalar fields, and (2) the clock response of issued numbers across all 74 rows in both signs. The [exact derivation](../../01_BOOKS/BOOK_07_GRAVITY_LIMIT_AND_FINITE_GEOMETRY.md#compare-a-pair-count-directly-to-the-price) links the two measurements; the [two archived studies](../../90_ARCHIVE/d0_closure_2026_12_22/README.md) preserve the original scripts.

## Reproduce

From the repository root:

```sh
python3 -B -W error 05_EXPERIMENTS/CausalIntervals/check_interval.py
python3 -B -W error 05_EXPERIMENTS/CausalIntervals/check_price.py
```

The first command uses SymPy; the second additionally uses NumPy, SciPy, and `mpmath`. Both read local repository files only.

| At the center ($t=1$) | $E_{00}$ | $\lambda$ | $B=3E_{00}-10\lambda$ | Max discrepancy at $1/256$ |
|---|---:|---:|---:|---:|
| Flat line | 0 | 0 | 0 | 0.00000314 |
| Circle | 0 | 0 | 0 | 0.00000837 |
| Expansion $a=\sqrt{t}$ without scalar fields | $3/4$ | 0 | $9/4$ | 0.0000166 |
| Spurious expanding branch ($C=15/16$) | $15/16$ | $15/16$ | $-105/16$ | 0.000130 |

In [check_interval.py](check_interval.py), quadratic profiles in conformal time are integrated analytically, verifying 26 triple-order integrals on inhomogeneous backgrounds and all ten symmetric basis tensors. In [check_price.py](check_price.py), $\lambda, S_{00}, b_0, b_{15}$ and $E_{00}$ are reconstructed from pairs, the temporal column, scale change, and relative current, decreasing by at least a factor of $10$ at each refinement step $16 \to 64 \to 256$.

## Relationship Between the Two Price Tables

- The [archived calculation](../../90_ARCHIVE/d0_closure_2026_12_22/d0_closure_checks.py) orders the 74 components as 16 coframe entries, 2 scales, 8 internal origin coordinates, and 48 connection components, whereas the [clock check](../../02_REGISTRY/research/sources/d0_gr_2026-11-18/followups/2026-12-18/check_gr_execution.py) places connections second at edge midpoints and flips sign/side on the three spatial rotations.
- At $M = n^6, T = n^{12}$, all 4,440 normalized exact fractions across 5 profiles, 6 resolutions ($8..256$), 74 rows, and 2 signs match identically.
- Under one pending receipt ($N_D = 256, T = n^{12}$), the Sk43g bound $147456 N_D / n^4$ passes the spurious branch at $n = 64$ and rejects it at $n = 128$.
- Under the [unit-step order check](../../01_BOOKS/BOOK_03_FINITE_ACTION_OPERATORS_AND_SCENE_DYNAMICS.md#03274-which-old-address-would-fail-first) with $N_D = (n/16)^4, T = n^{12}\sqrt{n}$, the threshold $9 / (8\sqrt{n})$ fails in both signs on the spurious branch at exactly the four diagonal coframe rows and two scale rows (`{0, 5, 10, 15, 16, 17}`).

## Evaluate a Custom Causal Interval

[interval.py](interval.py) uses only the Python 3.9+ standard library and exact rational `Fraction` arithmetic:

```json
{"samples":[{"duration":"1/2","events":[[2,0],[2,1],[2,2],[2,3],[2,4]],
             "edges":[[0,1],[0,2],[1,3],[2,3],[3,4]]}]}
```

Save as `interval.json` (each row of `events` gives $(\Phi_0, \Phi_{15})$; `edges` lists directed causal pairs early $\to$ late) and run:

```sh
python3 -B 05_EXPERIMENTS/CausalIntervals/interval.py --input interval.json
python3 -B 05_EXPERIMENTS/CausalIntervals/interval.py --directions
```

Physical application still requires geodesic endpoints, proper duration, a shared frame, a verified sampling measure, and $o(\tau^2)$ counting errors; see [Book 06 §06.41](../../01_BOOKS/BOOK_06_EVOLUTION_FORGETTING_AND_TIME.md#0641-which-clock-events-can-count-as-points).
