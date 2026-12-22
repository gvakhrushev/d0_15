# Wave searches and archived scores

[Book 09](../../01_BOOKS/BOOK_09_GRAVITATIONAL_WAVES_AND_QUANTUM_INTERFEROMETRY.md) separates two proposed wave searches from the historical score tables. The [catalog mass-loss comparison](../GWOSC/README.md) uses different observations.

## What can be reproduced

| Input | Reproduction | Boundary |
|---|---|---|
| [V10 score table](MERS_V10/mers_v10_population_alpha_sweep_raw.csv) | [Recompute](../../04_CERTIFICATES/vp_ligo_discovery_negative_control.py) both summaries, six omitted-event scores, the maximizing exponent and the rank of one | The input begins at the scores. The strain, cleaning and scoring pipeline are unavailable here. |
| [Delay](protocols/ECHO_PRE_REGISTRATION.json) and [controls](protocols/ECHO_NEGATIVE_CONTROL_MATRIX.csv) | Verify the stated reflecting radius calculation, search centre, two prohibitions on fitting and six named controls | Additional choices include the time window, reflectivity, waveform and detectable amplitude. |
| [Log spacing](protocols/HORIZON_HUM_PRE_REGISTRATION.json) and [controls](protocols/HORIZON_HUM_NEGATIVE_CONTROL_MATRIX.csv) | Verify the dimensionless target, three restrictions and six named controls | A transfer model, residual statistic and numerical time-frequency window are missing. |

Run offline at the repository root.

```sh
python3 -B 04_CERTIFICATES/vp_ligo_discovery_negative_control.py
python3 -B 04_CERTIFICATES/vp_echo_passport_negative_controls.py
```

The second command checks both specifications and deliberately changes each target, flag and control list to verify rejection. It executes no detector controls. The files name trials correction and injection recovery without defining the numerical threshold, background procedure or required sensitivity. A null result could constrain only signals the experiment could have recovered.

## Provenance

The four files under `protocols/` retain the exact Git contents of the two [June echo inputs](https://github.com/gvakhrushev/d0_15/tree/899565d79f12b8a635e25667fa02acd6677d640f/04_VERIFICATION) and the two [June spacing inputs](https://github.com/gvakhrushev/d0_15/tree/6d9c5807a5cd2da99570924eb48731f1c06674d1/04_VERIFICATION). They left the active tree in the September layout change. Read their status strings as historical declarations. For the delay use $R/M=8/3$ as an independent final-surface assumption. The initial bound in Book 07 cannot supply that radius.

See the [two historical protocols](https://github.com/gvakhrushev/d0_15/tree/c3b5c1697ce1579ad1240ab3d69fdeef88f6e779/04_VERIFICATION) and [V3–V12 discussion](https://github.com/gvakhrushev/d0_15/tree/c3b5c1697ce1579ad1240ab3d69fdeef88f6e779/03_THEORY_MAP) at the last revision before the move. Search for `ECHO_PASSPORT_PROTOCOL.md`, `HORIZON_HUM_PASSPORT_PROTOCOL.md` and `D0_LIGO_DISCOVERY_NEGATIVE_CONTROL_AND_TRANSFER_MAP.md`. The V10 score table reproduces the V10 summaries only. The remaining scan reports are historical context.
