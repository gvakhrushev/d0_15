# HESE events and the missing exposure comparison

The [12-year IceCube HESE release, V2](https://doi.org/10.7910/DVN/PZNO2T) supplies the event and license files in the [manifest](icecube_manifest.json). Run from the repository root.

```sh
python3 -B 04_CERTIFICATES/vp_neutrino_phason_decoherence_passport.py --mode hese12 --fetch
python3 -B 04_CERTIFICATES/vp_icecube_hese_baseline_comparison.py --check
```

Both file hashes, the count and distinct event identifiers are checked. The first command writes 164 rows to `.build/cert_outputs/vp_neutrino_phason_decoherence_passport/`. The second recomputes the [diagnostic](icecube_hese_baseline_summary.json) directly from the pinned files. There are 109 showers and 55 tracks. These are reconstruction classes.

For the numerical `energy` field $x$ in table units, set $z=x/10^6$, $u=x/\varphi^2$ and $D=\exp[-\delta_0^2\log(1+z)/(1+100|u-\mathrm{round}(u)|)]$. The formula is sensitive to the unit convention. The proxy $z$ supplies no independent source distance.

Three equal log-width intervals span the sample with both extreme events included. The earlier exponentiated lower endpoint rounded above the minimum. The corrected counts are 127, 33 and 4. Extrapolating the first two counts gives $33^2/127=8.57480$ in the third bin. The mean damping of its four observed events is 0.99933634, giving 8.56911. These four events enter the attenuation estimate itself.

**Why an independent baseline matters.** With fixed nonnegative flux $w_i$ and response $R_{bi}$, any positive contribution at positive depth makes $\sum_i R_{bi}D_iw_i$ strictly smaller than $\sum_i R_{bi}w_i$. If the incident spectrum is free in every bin, set $w'_i=w_i/D_i$. This one nonnegative spectrum restores the undamped counts for every response row. [The proof](../../03_FORMALIZATION/D0/Passport/IceCubePhasonDecoherence.lean) uses $0<D_i\leq1$. It does not apply to a constrained family unless $w'$ belongs to that family.

The [baseline protocol](icecube_baseline_protocol.md) requires a flux and exposure prediction independent of the putative effect. A detector response, an effective exposure or an admissible exposure-corrected null is missing. The physical verdict remains `SKIP_NEUTRINO_PHASON_DECOHERENCE_BASELINE_REQUIRED`. A successful `--check` verifies the arithmetic only.
