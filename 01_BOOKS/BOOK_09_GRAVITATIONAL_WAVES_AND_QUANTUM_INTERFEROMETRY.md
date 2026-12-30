# BOOK 09 — Gravitational Waves and Quantum Interferometry

> **Wave and interferometry comparisons.** Separate the propagation calculation, detector response and instrumental calibration. Matching a detector output by choosing the readout leaves the origin of that readout open. See [the scope of these comparisons](../02_REGISTRY/STATUS_BOARD.md).

**What reaches a detector?** First calculate which part of a strain survives [projection](#0902-a-traceless-stretch). Then ask how propagation, the viewing direction and the detector would convert it into a calibrated time series. Distinguish the [proposed amplitude fraction and log spacing](#0905-which-quantity-would-be-tested) from a [delay in units of mass](#0909-a-conditional-echo-delay). [Equal readings on a clock](#0910-a-scalar-wave-and-a-change-in-the-metric-source) can even hide a change in the source.

## 09.00 Three kinds of evidence

| Question | What is available |
|---|---|
| Does an axial strain excite both transverse polarizations? | The [projection](#0902-a-traceless-stretch) gives both coefficients in a chosen basis. Both vanish when the ray lies along the axis. |
| Do archived event scores prefer the golden ratio? | [V10](#0906-replaying-the-score-table) ranks it 152nd among 261 candidates. |
| Has a detector test established the proposed spacing or echo? | The [two specifications](../05_EXPERIMENTS/GWOSC_LIGO/README.md) name targets and controls. Neither contains a complete search or detection. |

**Standard-language guide.** A carrier is the space on which a model acts. A readout is a measured quantity or statistic. An archive is a designated complement. A comparison protocol is called a passport. For the full conventions see [Book 05 §05.6](BOOK_05_VERIFICATION_STATUS_AND_CERTIFICATE_DISCIPLINE.md#056-status-vocabulary) and the [vocabulary](../02_REGISTRY/VOCABULARY.md).

## 09.01 Choosing an axis

The [older *spindle torus* picture](https://github.com/gvakhrushev/d0_15/blob/c3b5c1697ce1579ad1240ab3d69fdeef88f6e779/01_BOOKS/BOOK_09_GRAVITATIONAL_WAVES_AND_QUANTUM_INTERFEROMETRY/0002__09.01__apple-torus-spindle-torus-geometry.md#L1-L5) labels an axis and an equatorial plane. In Euclidean three-space take a unit vector $a$ along the axis. Then $P=aa^\top$ and $I-P$ are orthogonal projectors of ranks one and two. Choosing this split does not specify a horizon topology, embedding or dynamics.

## 09.02 A traceless stretch

Let $Q=2P-(I-P)$. Its spectrum is $(2,-1,-1)$ and $\operatorname{tr}Q=0$. A finite linear increment gives

$$
\det(I+tQ)=(1+2t)(1-t)^2=1-3t^2+2t^3 .
$$

Volume is preserved to first order. The exponential $\exp(tQ)$ preserves it exactly.

For a ray along $x$, the two transverse-traceless (TT) matrices of [Book 07 §07.38](BOOK_07_GRAVITY_LIMIT_AND_FINITE_GEOMETRY.md#0738-the-explicit-four-role-projector) are supported on the $y,z$ plane. The plus matrix has diagonal $(1,-1)$ there, the cross matrix two unit off-diagonal entries. Each has squared norm two. With the time components zero,

$$
\Pi_{\rm TT}\operatorname{diag}(2,-1,-1)=0,\qquad
\Pi_{\rm TT}\operatorname{diag}(-1,2,-1)=\tfrac32 e_+ .
$$

The first restriction is a pure transverse trace. The second has diagonal difference three. The [rational check](../04_CERTIFICATES/vp_finite_spin2_wave_operator_concrete.py#L181-L191) applies the same projector to both.

For any such axis the [projection coefficients](../04_CERTIFICATES/vp_finite_spin2_wave_operator_concrete.py#L85-L99) are half the diagonal difference and the symmetric off-diagonal entry. Substitution of $Q=3aa^\top-I$ gives

$$
c_+=\tfrac32(a_y^2-a_z^2),\qquad c_\times=3a_y a_z,\qquad
c_+^2+c_\times^2=\tfrac94(1-a_x^2)^2.
$$

For $a=(0,3/5,4/5)$ the coefficients are $-21/50$ and $36/25$. Their individual values depend on the transverse basis. This calculation contains no propagation law or detector calibration.

## 09.03 An entropy per step

For $`T=\left(\begin{smallmatrix}0&1\\1&-1\end{smallmatrix}\right)`$ the characteristic polynomial is $x^2+x-1$, the eigenvalues $\varphi^{-1},-\varphi$ and the spectral radius $\varphi$. The [algebraic result](../03_FORMALIZATION/D0/Claims/FibonacciIfBridge.lean#L35-L46) checks $(-\varphi)^2-\varphi-1=0$ and $|-\varphi|=\varphi$ (`D0-IF-KS-FORMULA-FIX-001`). The [Fibonacci fusion matrix](../03_FORMALIZATION/D0/Claims/FibonacciFusionRing.lean#L26-L50) uses the other polynomial $x^2-x-1$ (`D0-FIBONACCI-FUSION-RING-001`). [Book 01 §01.21.4](BOOK_01_CONDENSED_FOUNDATIONS_AND_GRAPH_BIRTH.md#01214-growth-rate-and-symbolic-coding) shows where reversal of the shift enters.

On $\mathbb R^2/\mathbb Z^2$ with Haar probability, $T$ is an automorphism since it has integer entries and determinant $-1$. The [entropy formula in Katok, Katok and Schmidt, §2.1, p. 721](https://ems.press/content/serial-article-files/42943#page=4) sums $\log|\lambda|$ over expanding eigenvalues with multiplicity. See also [Petersen, §6.3.8](https://petersen.web.unc.edu/wp-content/uploads/sites/17054/2018/04/lecturespdf.pdf#page=22). Only $-\varphi$ expands, giving $\log\varphi$ nats per iterate. For the invariant point mass at the origin, each iterated partition has only one atom of positive probability and the entropy is zero. A matrix logarithm $L$ of $T$ cannot have real trace since $\exp(\operatorname{tr} L)=\det T=-1$. See the [spectrum and logarithm check](../04_CERTIFICATES/vp_if_kolmogorov_sinai.py#L8-L25).

The [*horizon hum* proposal](https://github.com/gvakhrushev/d0_15/blob/c3b5c1697ce1579ad1240ab3d69fdeef88f6e779/01_BOOKS/BOOK_09_GRAVITATIONAL_WAVES_AND_QUANTUM_INTERFEROMETRY/0004__09.03__horizon-hum-theorem-target.md#L1-L9) seeks a quadrupole residual of an isolated boundary. Equating its recorded log spacing or information rate to the Haar entropy requires a source model and an observing channel. The [spacing protocol](#0905-which-quantity-would-be-tested) fixes a search target.

## 09.04 A two-path interference test

For two coherent complex amplitudes, quadratic readout gives

```math
|A_1e^{i\omega_1t}+A_2e^{i\omega_2t}|^2
=|A_1|^2+|A_2|^2+2\Re\!\left(A_1\bar A_2 e^{i(\omega_1-\omega_2)t}\right).
```

**If the path is recorded.** Replace each amplitude by $A_j e^{i\omega_j t} r_j$ with $`\|r_j\|=1`$ and take the squared norm of the sum. With $\langle u,v\rangle=u^\dagger v$ this inserts $\langle r_2,r_1\rangle$ inside the real part. Orthogonal records erase the beat when we ignore the record. Identical records recover the displayed formula. For $r_2=i r_1$ the factor is $-i$, so even unit overlap magnitude can shift the phase. Compare [Book 06 §06.24](BOOK_06_EVOLUTION_FORGETTING_AND_TIME.md#0624-forgetting-as-entropy-selected-coupling) on losing a distinction in the marginal.

**If the signal is sampled on a grid.** At $t_j=jh$ with $h>0$ and integer $j$, adding $2\pi/h$ to $\omega_1-\omega_2$ multiplies each sampled phase by $e^{2\pi i j}=1$. The [same ambiguity for action phases](../90_ARCHIVE/d0_closure_2026_12_22/D0_closure_strategy_RU.md#18-что-дают-другие-выводы-гравитации) lets $S(x)=2\pi\hbar x/h$ give unit phase at every $x=jh$ despite $S(x+h)-S(x)=2\pi\hbar$. Inferring a strain waveform from intensity still requires a detector model.

## 09.05 Which quantity would be tested?

The [two proposed numbers](https://github.com/gvakhrushev/d0_15/blob/c3b5c1697ce1579ad1240ab3d69fdeef88f6e779/01_BOOKS/BOOK_09_GRAVITATIONAL_WAVES_AND_QUANTUM_INTERFEROMETRY/0006__09.05__dimensionless-ligo-passport-targets.md#L3-L11) have different uses. The amplitude fraction $I_A=\varphi^{-1}$ requires a numerator and a reference amplitude. A ratio of squared magnitudes for the same pair would be $\varphi^{-2}$. For $I_f=\log\varphi$, [HorizonHumTransfer](../03_FORMALIZATION/D0/Gravity/HorizonHumTransfer.lean#L41-L68) gives $0<I_f<1$ and $2I_f=\log(\varphi+1)$ (`D0-HORIZON-HUM-TRANSFER-OBSERVABLE-OWNER-001`). Neither number has units of hertz.

The [saved search proposal](../05_EXPERIMENTS/GWOSC_LIGO/protocols/HORIZON_HUM_PRE_REGISTRATION.json) concerns log spacing of residuals after accounting for the source waveform and detector transfer (`D0-HORIZON-HUM-EMPIRICAL-PASSPORT-001`). The [checker at `c5a7aa295`](https://github.com/gvakhrushev/d0_15/blob/c5a7aa29532170e0b7947e0fd78ecf67e1a3acc4/04_CERTIFICATES/gw_protocols.py#L81-L110) verifies the target, three flags and [six named controls](../05_EXPERIMENTS/GWOSC_LIGO/protocols/HORIZON_HUM_NEGATIVE_CONTROL_MATRIX.csv). It compares a digest of the plan with a stored value. It does not execute the controls. The file calls the window frozen but gives no numerical bounds.

**One physical step or a change of scale?** For $x,x_0>0$ and $\lambda>1$, a discrete scale symmetry $S(\lambda x)=S(x)$ gives a period $\ln\lambda$ in $\ln(x/x_0)$, as in $\cos(2\pi\ln(x/x_0)/\ln\lambda)$. It need not be the shortest period. Fix the observable and decide which peaks are consecutive before testing a step of size $\ln\varphi$. For any observed ratio $r>1$, choosing $X(x)=(x/x_0)^{\ln\varphi/\ln r}$ afterwards gives $X(rx)/X(x)=\varphi$. Compare [the freedom in choosing a clock window](BOOK_08_COSMOLOGY_ARCHIVE_AND_SDE_TRANSFER.md#a-detector-protocol).

**A calibration example from magnetoresistance.** Divide the larger field magnitude by the smaller at successive peaks. A golden step in field would require $r=\varphi$. In inverse magnetic length, proportional to $\sqrt B$, it would require $r=\varphi^2$. [Wang et al. (2018), p. 4](https://pmc.ncbi.nlm.nih.gov/articles/PMC6214643/#sec6) (DOI `10.1126/sciadv.aau5096`) report about $0.50$ **decades** in bulk ZrTe$`_5`$. Thus $r\simeq10^{0.50}=\sqrt{10}$ and the natural log spacing is about $1.15$.

The [replay](../04_CERTIFICATES/vp_dsi_experimental.py#L15-L29) (`D0-DSI-EXPERIMENTAL-001`) starts from rounded field ratios derived from full widths of Fourier peaks at half maximum.

| Source | Sample | Reported ranges for $r$ in the same order |
|---|---|---|
| [Wang et al., Fig. 2D and discussion](https://pmc.ncbi.nlm.nih.gov/articles/PMC6214643/#F2) | Bulk ZrTe$`_5`$, s6, s7, s9 | $[2.30,4.00]$, $[2.38,5.80]$, $[2.4,5.30]$ |
| Wang et al. (DOI `10.1093/nsr/nwz110`), [Fig. 2d, p. 916](https://ira.lib.polyu.edu.hk/bitstream/10397/82222/1/Wang_Magneto-Oscillations_Discrete-Scale_Topological.pdf#page=3) | HfTe$`_5`$, combined | $[2.5,5.9]$ |
| [Liu et al., Fig. 2d](https://www.nature.com/articles/s41535-020-00290-6#Fig2) and [Fig. 3b](https://www.nature.com/articles/s41535-020-00290-6#Fig3) | ZrTe$`_5`$ flakes s1, s2 | $[2.58,5.98]$, $[1.45,3.61]$ |

The largest lower endpoint comes from s1 and the smallest upper endpoint from s2. Their intersection with the other four ranges is $[2.58,3.61]$. It contains $\varphi^2$ and many other ratios. Only the thin flake s2 admits $\varphi$. These widths give no confidence level or test of universality.

**A sharp check on the same readings.** Suppose two lists start at one field and have exact ratios $a=3.38$ and $b=1.60$, using the flakes' reported central values as an illustration. Seek one nondecreasing calibration $y(B)$ in units of $\ln\varphi$, with each increment in $[1-e,1+e]$.

* One step against two. Since $b^2<a$, monotonicity requires $2(1-e)\le1+e$, hence $e\ge1/3$. Equality is attained on these four fields by giving the two smaller steps size $2/3$ and the larger one $4/3$.
* Two against five. Now $b^5<a^2$ gives $e\ge3/7$, attained with increments $10/7$ and $4/7$ since $b^2<a<b^3$.

**If both progressions continue indefinitely**, take $q=\lfloor n\ln a/\ln b\rfloor$. Since $b^q\le a^n$, the same comparison gives $q(1-e)\le n(1+e)$. Divide by $n$ and pass to the limit. The [sharp bound](https://github.com/gvakhrushev/d0_15/blob/7d529b70bf5b4827c243f81144e829e5815d850c/02_REGISTRY/audit_2026_12_29/sectors.md#насколько-свободна-подгонка-золотого-шага) is

$$
e\ge\frac{\ln a-\ln b}{\ln a+\ln b}\simeq0.4431.
$$

Indeed $y(B)=2\ln(B/B_0)/(\ln a+\ln b)$ gives increments $1+e$ and $1-e$ at equality. This bound uses the exact central ratios and a common start $B_0$. A common ratio in the reported overlap allows zero error. The summaries leave the actual matched readings undetermined.

**For any finite nonempty set of increasing pairs**, give equal readings one vertex. Rescale increments from $[1-e,1+e]$ to $[1,R]$ with $R=(1+e)/(1-e)$ for $0\le e<1$. Draw an edge $u\to v$ of weight $w$ for the bound $y(v)-y(u)\le w$ in these units. Each observed step has forward weight $R$ and reverse weight $-1$. Add a zero weight edge backwards between adjacent ordered vertices.

A cycle with $f$ forward and $q$ reverse step edges requires $fR\ge q$. Every cycle has $f>0$ because all other edges strictly decrease the reading. Each observed pair gives a two-edge cycle with $q/f=1$. The largest $q/f$ over simple cycles suffices. At this value all cycles have nonnegative weight, so shortest distances from a new vertex with zero weight edges to all readings satisfy every bound. Multiplying these distances by $2/(1+R)$ realizes the least $e=(R-1)/(R+1)$.

The [finite solver](../04_CERTIFICATES/vp_dsi_experimental.py#L35-L77) searches possible ratios using $q+f\le N$ for $N$ distinct readings. Only $q\ge f$ can improve on the initial bound $R\ge1$. For [pairs with different starting points](../04_CERTIFICATES/vp_dsi_experimental.py#L121-L125), the step from 1 to 5 contains both steps from 2 to 3 and 3 to 4, forcing $e\ge1/3$. Changing the last pair to $(4,6)$ permits $e=0$. This test permits ties and uses only order and shared readings. A physical detector still needs an independently specified calibration.

## 09.06 Replaying the score table

The [V3–V12 account](https://github.com/gvakhrushev/d0_15/blob/c3b5c1697ce1579ad1240ab3d69fdeef88f6e779/01_BOOKS/BOOK_09_GRAVITATIONAL_WAVES_AND_QUANTUM_INTERFEROMETRY/0007__09.06__negative-control-ledger-v3-v12.md#L1-L3) reports unsuccessful scans of raw frequencies, detector-frame features, modified ratios and a common exponent. The [surviving V10 table](../05_EXPERIMENTS/GWOSC_LIGO/MERS_V10/mers_v10_population_alpha_sweep_raw.csv) supports a narrower independent check (`D0-NOGO-LIGO-DISCOVERY-001`). [Provenance](../05_EXPERIMENTS/GWOSC_LIGO/README.md#provenance) distinguishes the reports from the available inputs.

For six events and $\alpha=0.5,0.505,\ldots,1.8$ the table gives $q=\varphi^\alpha$ and one score $S_e(\alpha)$ per pair. The mean over events peaks at $\alpha=0.605$ with score $1.66037511$. At $\alpha=1$ it is $1.23190676$, with 151 larger values. To check transfer, maximize the mean on the five events other than $e$. Compare the resulting score on $e$ with its score at one.

| Omitted event $e$ | Selected $\hat\alpha_{-e}$ | $S_e(\hat\alpha_{-e})-S_e(1)$ |
|---|---:|---:|
| GW150914 | 0.670 | +0.26961884 |
| GW170104 | 0.670 | −0.38197830 |
| GW170814 | 1.530 | −0.47626227 |
| GW190412 | 1.690 | +0.12773922 |
| GW190521 | 0.605 | −1.00572298 |
| GW190814 | 1.035 | −0.47421333 |

The differences are positive twice and negative four times. Their mean before rounding is about $-0.32346980$.

**Replay from the repository root.** Run `python3 -B 04_CERTIFICATES/vp_ligo_discovery_negative_control.py`. The [calculation](../04_CERTIFICATES/vp_ligo_discovery_negative_control.py#L31-L62) verifies the input digest, prints the omitted-event results and compares the aggregate with the [V10 report](../05_EXPERIMENTS/GWOSC_LIGO/MERS_V10/mers_v10_report.json) and the [population report](../05_EXPERIMENTS/GWOSC_LIGO/MERS_V10/mers_v10_population_alpha_report.json). Their contents are identical. There is one score table and no null distribution here. The rank supplies no significance level or independent catalogue test.

**Starting from strain requires more information.** For example, [GWOSC, GW170814-v4](https://gwosc.org/eventapi/html/GWTC-2.1-confident/GW170814/v4/) offers H1, L1 and V1 strain and describes the change of data release. The event label in V10 does not tell us which version, detector, sampling rate, time interval, preprocessing or scoring rule to use. The separate [GWOSC catalogue snapshot](../05_EXPERIMENTS/GWOSC/gwosc_manifest.json) and [mass-loss comparison in Book 07 §07.48](BOOK_07_GRAVITY_LIMIT_AND_FINITE_GEOMETRY.md#0748-merger-mass-loss-in-a-fixed-catalog) use event parameters. They cannot recover that procedure.

## 09.07 A residual requires a sensitivity test

A [proposed diagnostic](https://github.com/gvakhrushev/d0_15/blob/c3b5c1697ce1579ad1240ab3d69fdeef88f6e779/01_BOOKS/BOOK_09_GRAVITATIONAL_WAVES_AND_QUANTUM_INTERFEROMETRY/0008__09.07__residual-programme-after-fixed-alpha-failure.md#L3-L9) centres scores for one event at $`m_e=\operatorname{median}_\alpha S_e(\alpha)`$ and divides $`S_e(\alpha)-m_e`$ by $`\operatorname{median}_\alpha|S_e(\alpha)-m_e|`$. On the V10 grid the divisor ranges from about $0.337$ to $0.388$ across the six events. With 131 or more of the 261 scores tied at the median it would be zero and the statistic undefined. Even a finite value is a within-event contrast.

Before interpreting it, specify the waveform to subtract, instrument correction, event selection, time and frequency windows, background, trials correction and sensitivity to a stated signal family. Time shifts and off-source controls test contamination. Injection recovery tests what a null result could exclude. The [saved control list](../05_EXPERIMENTS/GWOSC_LIGO/protocols/HORIZON_HUM_NEGATIVE_CONTROL_MATRIX.csv) describes the checks. It reports no measured efficiency.

## 09.08 Which channel has a sign?

Let $P$ be an orthogonal projector and $Q=I-P$, independent of the spatial axis in [§09.01](#0901-choosing-an-axis). For a unitary $U$ on the finite space $\operatorname{ran}P\oplus\operatorname{ran}Q$, write $A=PUP$, $B=PUQ$, $C=QUP$. As in [Book 07 §07.43](BOOK_07_GRAVITY_LIMIT_AND_FINITE_GEOMETRY.md#0743-where-information-crosses-a-measurement-boundary), $AA^\dagger+BB^\dagger=A^\dagger A+C^\dagger C=P$. Taking traces gives

$$
\operatorname{Tr}(BB^\dagger)=\operatorname{rank}P-\operatorname{Tr}(AA^\dagger)
=\operatorname{rank}P-\operatorname{Tr}(A^\dagger A)=\operatorname{Tr}(C^\dagger C).
$$

The global one-step difference vanishes even for [unequal ranks](../02_REGISTRY/research/certificates/d0_v16_one_tick_balance_two_split_check.py). A ratio of difference to sum needs a nonzero denominator. For a sector-preserving $U$ both traces vanish. The [code below](../02_REGISTRY/research/certificates/d0_v16_moving_split_channel_sign_check.py#L72-L73) then assigns zero by convention.

### 09.V16-WINDOWED-CHANNEL-SIGN

In [WRK-D0-V16-MOVING-SPLIT-CHANNEL-SIGN](../02_REGISTRY/research/D0_V16_MOVING_SPLIT_CHANNEL_SIGN.md#2-frozen-carrier-and-windows) the two windows have rank two and cover their whole sectors. Compare the earlier $P\to Q$ trace $a=9/25+25/169$ with the later $Q\to P$ trace $b=16/25+25/169$. Then $(b-a)/(b+a)=1183/5475$. The spectator contributes twice to the denominator and cancels from the numerator. Dividing each trace by two gives the same ratio.

[Exchange sectors, windows and times together](../02_REGISTRY/research/D0_V16_MOVING_SPLIT_CHANNEL_SIGN.md#5-history-covariant-swap). The ordered pair becomes $(b,a)$ and the ratio becomes $-1183/5475$. The [test](../02_REGISTRY/research/certificates/d0_v16_moving_split_channel_sign_check.py#L84-L118) reuses the two opposite channel sums. Interpreting this history statistic as radiation at infinity would still require [a flux and a clock](BOOK_07_GRAVITY_LIMIT_AND_FINITE_GEOMETRY.md#0744-from-a-fixed-split-to-a-history).

## 09.09 A conditional echo delay

Suppose the exterior is Schwarzschild with $M>0$. Assume a final reflecting surface at $x=R/M=8/3$ and idealize the outer turning point as $3M$, in units $G=c=1$. The [initial compactness bound in Book 07 §07.51](BOOK_07_GRAVITY_LIMIT_AND_FINITE_GEOMETRY.md#0751-initial-compactness-and-a-possible-reflector) cannot fix the final surface.

For $2<x\le3$ put $s(x)=x+2\log(x/2-1)$. A radial null ray has $dt/dr=\pm(1-2M/r)^{-1}$ in Schwarzschild coordinates. Since $s'(x)=x/(x-2)$, its round trip takes coordinate time $\tau/M=2[s(3)-s(x)]=2(3-x)-4\log(x-2)$. Thus at the assumed radius

$$
\frac{\tau}{M}=2[s(3)-s(8/3)]=\frac23+4\log(3/2)\simeq2.288527 .
$$

[Lean](../03_FORMALIZATION/D0/Gravity/HorizonlessEchoDelay.lean#L25-L68) defines the radius directly and proves the identity and $2<8/3<3$ (`D0-ECHO-DELAY-COMPACTNESS-OWNER-001`). The [numerical control](../04_CERTIFICATES/vp_gravastar_gw_falsifier.py#L9-L37) varies the mass and radius (`D0-GRAVASTAR-GW-FALSIFIER-001`). The delay vanishes at $3M$ and diverges as the assumed radius approaches $2M$. The derivative of $\tau/M$ with respect to $x$ is $-2-4/(x-2)$, hence $-8$ at $8/3$. Increasing $x$ by $0.01$ reduces $\tau/M$ by about $0.07955$.

An observable train needs nonzero reflectivity, a scattering response and separation from ordinary ringdown. Cardoso and Pani use [the same radial coordinate, Eq. (28)](https://arxiv.org/pdf/1904.05363#page=32). Their [wave boundary condition (44)](https://arxiv.org/pdf/1904.05363#page=38) assumes a large negative surface coordinate. In our example $s(8/3)=8/3-2\log 3\simeq0.4694$. Their [transfer function (46)](https://arxiv.org/pdf/1904.05363#page=39) illustrates the role of reflectivity. Its use at this radius would require a separate wave calculation. A travel time alone gives no detectable amplitude. A short residual would not uniquely identify a D0 boundary.

The [echo target](../05_EXPERIMENTS/GWOSC_LIGO/protocols/ECHO_PRE_REGISTRATION.json) and [control matrix](../05_EXPERIMENTS/GWOSC_LIGO/protocols/ECHO_NEGATIVE_CONTROL_MATRIX.csv) record what was proposed (`D0-HORIZONLESS-ECHO-PASSPORT-001`, `D0-ECHO-NEGATIVE-CONTROL-PROTOCOL-001`). Read the stated connection between the compactness ceiling and the surface as an extra assumption. The status string is historical. The [negative tests](../04_CERTIFICATES/vp_echo_passport_negative_controls.py#L17-L31) change declared flags, change the target value or remove a control. They test rejection of an altered proposal. A search still needs a numerical window around the centre, a recovery threshold and a statistical decision rule.

**Back to gravity.** The [local family accepted in A–D](../02_REGISTRY/gr_assembly/reviews/one-history-gr-composition.md#6-точные-совместные-решения) offers a different comparison. At fixed physical inputs one can test a local tidal measurement and a source response on the same history. The following examples distinguish this question from a detector strain measurement.

## 09.10 A scalar wave and a change in the metric source

Use signature $(+---)$ and the chart $`g=2\,du\,dv+2f\,du^2-dx^2-dy^2`$. Write $\Phi_a=\log\ell_a$ for $a=0,15$. The [two-field null solution](../02_REGISTRY/research/D0_GR_CLOSURE_CONTRACT_RU.md#77и-две-волны-материи-и-общая-кривизна) has $\Phi_a=\alpha_a u$. Since $g^{uu}=0$, both gradient squares vanish. With $`T_a=3(d\Phi_a\otimes d\Phi_a-\tfrac12|d\Phi_a|_g^2 g)`$ only the $`uu`$ entry of $`T_0+T_{15}`$ survives, equal to $3(\alpha_0^2+\alpha_{15}^2)$.

**Test a change of weights.** At fixed field slopes, replacing the two unit weights by $1+r$ and $1-r$ changes the required $\operatorname{Ric}_{uu}$ by

$$
 3r(\alpha_0^2-\alpha_{15}^2)=\frac{72}{1225}r
 \quad\text{for}\quad(\alpha_0,\alpha_{15})=(1/5,-1/7).
$$

The source trace stays zero. A pure metric term $Lg$ has zero trace-free part. [Book 04 §04.25](BOOK_04_SPECTRUM_MATTER_AND_FINITE_SELECTOR_THEORY.md#0425-distinguishing-a-matter-weight-from-a-volume-term) separates these two errors with a timelike measurement and explains why the [reviewed clock](../02_REGISTRY/gr_assembly/reviews/old-signal-and-paid-returns.md#что-устанавливает-цену) does not leave the weights free. Equal absolute slopes would hide a weight error. A harmonic transverse addition to $f$ leaves $\Delta_{x,y}f$ fixed while its Hessian can change. Thus even a known local source leaves wave data to specify.

### Identical fields along a clock

Write $E=G-T_0-T_{15}$ for the metric residual, $b=\Box_g\Phi$ for the pair of scalar residuals and $R$ for the spacetime scalar curvature. The same two scalar histories along one clock can occur with $E=0$ and different $b$. Choose $t=1+u>0$ and

$$
 f=\frac{x^2+y^2}{6t^2}+2xy,\qquad
 \Phi=\frac{\sqrt{2}}3(\cos\log t,\sin\log t).
$$

The additional connection coefficient relative to the [time-independent profile](#0911-curvature-with-zero-price-response) is $\Gamma^v_{uu}=\partial_u f$. Its $v$ derivative vanishes, so the only nonzero Ricci component is still $`\operatorname{Ric}_{uu}=\Delta_{x,y} f=2/(3t^2)=3|\partial_u\Phi|^2`$. As $\sqrt{|\det g|}=1$ and $g^{\mu u}\partial_\mu=\partial_v$, each wave operator reduces to $\partial_v\partial_u\Phi_a=0$ on these fields. Hence $b=0$, $E=0$ and $R=0$.

At $x=y=0$ the function $f$ and its first derivatives vanish. The line $v=u/2$ there is a unit timelike geodesic with proper time $u$ up to an additive constant. Its two readings agree for every $t=1+u>0$ with those on a comoving clock in the [expanding circle example](BOOK_08_COSMOLOGY_ARCHIVE_AND_SDE_TRANSFER.md#controls-with-identical-stress-or-zero-trace). In that example $E=0$, $R=2/(3t^2)$ and $b=-\Phi/t^2$.

Both field curves have radius $\sqrt2/3$, so their [curvature vector](BOOK_04_SPECTRUM_MATTER_AND_FINITE_SELECTOR_THEORY.md#0426-two-wave-equations-from-the-shape-of-a-curve) is $K=-9\Phi/2$. The rank is one throughout each patch and $3b=RK$. Measuring $R$ distinguishes the predictions even though the clocks agree.

At $n=256,1024,4096$ the [integer calculation](https://github.com/gvakhrushev/d0_15/blob/8b224f24bcc900be1c225366dca1ef5257d5f3db/05_EXPERIMENTS/CausalIntervals/check_fields.py#L111-L138) checks the identical scale pairs at offsets $(-2,0,2)$ and $(-2,0,4)$ in units of $1/n$. It tests [both signs at all 74 coordinates](https://github.com/gvakhrushev/d0_15/blob/8b224f24bcc900be1c225366dca1ef5257d5f3db/05_EXPERIMENTS/CausalIntervals/check_fields.py#L185-L192) of the null example. On these samples the two scalar rows vanish. The tests of the frame and internal equations allow errors less than $1/n^2$ and $1/n$, respectively. The [exact vacuum result below](#0911-curvature-with-zero-price-response) uses a different profile.

## 09.11 Curvature with zero price response

How can a measurement see a wave when all the field equations hold? Keep the chart of [§09.10](#0910-a-scalar-wave-and-a-change-in-the-metric-source) with a constant symmetric transverse Hessian,

```math
 g=2\,du\,dv+2f\,du^2-|dz|^2,\quad z=(x,y),\quad
 f=\tfrac12 z^\top H z,\quad H=H^\top .
```

The factor two multiplying $f$ matters. The nonzero connection terms can only be $\Gamma^i_{uu}=\partial_i f$ and $\Gamma^v_{ui}=\Gamma^v_{iu}=\partial_i f$ for transverse $i$. Thus $R_{uiuj}=-H_{ij}$, $`\operatorname{Ric}_{uu}=\operatorname{tr}H`$ and $`R=0`$. Use the [coframe of (Ск44)](../02_REGISTRY/research/D0_GR_CLOSURE_CONTRACT_RU.md#77з-точный-конечный-нуль-на-искривлённой-записи). Its first two forms are $`e^0=dv+(f+1/2)du`$ and $`e^1=dv+(f-1/2)du`$. Since $`du=e^0-e^1`$, the frame component $`R_{0203}=-H_{xy}`$.

For the [shifted vacuum grid](../02_REGISTRY/research/D0_GR_CLOSURE_CONTRACT_RU.md#полная-цена-и-оба-направления-вывода) the profile is $f=4xy$. The trace vanishes and $R_{0203}=-4$. At $h=1/n$ with $n=4^j\ge1024$, storage denominator $M=n^6$ and price denominator $T=M^2\sqrt n$, the [reviewed result](../02_REGISTRY/gr_assembly/reviews/one-history-gr-composition.md#6-точные-совместные-решения) gives 148 zero comparisons at each interior site of each copy. These are separate signed tests of all 74 coordinates on the specified grid and collar. Nonzero tidal curvature is compatible with every one of them.

### Remove the finite error with eighteen signed readings

Keep this coframe, constant scales, transverse unit columns and identity transports in the transverse and $v$ directions. The linear part of the $u$ transport is the null rotation $I+N+N^2/2$ from [(Ск21)](../02_REGISTRY/research/D0_GR_CLOSURE_CONTRACT_RU.md#77б-что-именно-записано-у-четырёх-предъявителей). With $b=e_v=(1,1,0,0)^\top$ now denoting a frame column, its generator satisfies $N e_u=w$, $N b=0$, $N e_i=w_i b$ for transverse $i$. Here $w$ is transverse and $|w|^2$ is its positive Euclidean square. Since $N^3=0$, expanding $(I-N/2)^{-1}(I+N/2)$ gives the stated rotation exactly.

Use just three [forward two-leg readings](BOOK_03_FINITE_ACTION_OPERATORS_AND_SCENE_DYNAMICS.md#03275-read-the-field-equations-before-the-return) at a start. Denote their signed squares divided by $h^2$ by $q_{uv},q_{ux},q_{uy}$. The first shift divided by $h$ averages $e_u$ with its transport. It equals $e_u+w/2+|w|^2 b/4$. The second adds either $b$ or $e_i+w_i b$. With $e_u\cdot b=1$, $e_u^2=2f$, $b^2=0$ and $w\cdot e_i=-w_i$, taking the signed squares gives

$$
 q_{uv}=2f+2+|w|^2/4,\quad q_{ui}=2f-1+|w|^2/4+w_i .
$$

Therefore [the three numbers](https://github.com/gvakhrushev/d0_15/blob/8b224f24bcc900be1c225366dca1ef5257d5f3db/05_EXPERIMENTS/CausalIntervals/delivery.py#L65-L69) determine $w_i=q_{ui}-q_{uv}+3$ and $2f=q_{uv}-2-|w|^2/4$ without requiring $w=h\nabla f$. Use six starts in all. Take the centre, its four axial neighbours and the $+x,+y$ corner. Let $f_{ij}$ denote the height at transverse offset $(ih,jh)$. For a quadratic profile the centred second differences and the forward mixed difference give

$$
h^2H_{xx}=f_{10}-2f_{00}+f_{-1,0},\qquad
h^2H_{xy}=f_{11}-f_{10}-f_{01}+f_{00}.
$$

Exchange $x,y$ for $H_{yy}$. The recovered $w$ can now be tested against the centred height differences without using it as a gradient in the reconstruction.

**Why storage is exact here.** In [the shifted construction](https://github.com/gvakhrushev/d0_15/blob/8b224f24bcc900be1c225366dca1ef5257d5f3db/02_REGISTRY/research/sources/d0_gr_2026-11-18/followups/2026-12-18/check_gr_execution.py#L3240-L3261) take $x=X/(2n)$ and $y=Y/(2n)$ with odd $X,Y$. For $f=4xy+\delta x^2$, $`\delta\in\{0,1\}`$ and $w=h\nabla f$,

$$
4n^2 f=4XY+\delta X^2,\qquad n^2 w=(2Y+\delta X,2X).
$$

Both right-hand sides are integral. At $X=Y=\delta=1$ we have $n^2f=5/4$. Each of the three signed squares has denominator dividing $4n^4$, which divides $M=n^6$ for even $n$. Rounding to the nearest $1/M$ is exact. This [arithmetic correction](https://github.com/gvakhrushev/d0_15/blob/7d529b70bf5b4827c243f81144e829e5815d850c/02_REGISTRY/audit_2026_12_29/gravity.md#исправление-в-книге-09) covers the vacuum and the control with $\delta=1$. Only $\delta=0$ has zero transverse trace.

**Bias of averaging.** In [the averaged reconstruction](https://github.com/gvakhrushev/d0_15/blob/8b224f24bcc900be1c225366dca1ef5257d5f3db/05_EXPERIMENTS/CausalIntervals/delivery.py#L27-L38) the opposite direction cancels the term linear in $w_i$. The $uu$ entry retains $2f+|w|^2/4$. Thus the inferred height is $f+|w|^2/8$, whose Hessian for $w=hHz$ is $H+h^2H^2/4$. Since $H_{xx}=2\delta$, $H_{xy}=4$ and $H_{yy}=0$, this gives

$$
 E_{uu}^{\rm averaged}=2\delta+(8+\delta^2)h^2,\qquad
 E_{uu}^{\rm corrected}=2\delta,\qquad R_{uxuy}^{\rm corrected}=-4 .
$$

The mixed component before correction is $-4-2\delta h^2$. The [integer calculation](https://github.com/gvakhrushev/d0_15/blob/8b224f24bcc900be1c225366dca1ef5257d5f3db/05_EXPERIMENTS/CausalIntervals/check_delivery.py#L115-L131) checks both profiles [on each mark](https://github.com/gvakhrushev/d0_15/blob/8b224f24bcc900be1c225366dca1ef5257d5f3db/05_EXPERIMENTS/CausalIntervals/check_delivery.py#L149-L174). An [independent replay](https://github.com/gvakhrushev/d0_15/blob/7d529b70bf5b4827c243f81144e829e5815d850c/02_REGISTRY/audit_2026_12_29/inputs/rays.py#L61-L91) tests 2,592 six-point configurations, including the nonintegral value above. Eighteen readings suffice in this chart. The independent internal equations and full price tests still apply.

### Keep the same metric when testing the source

For the slopes $(1/5,-1/7)$ of [§09.10](#0910-a-scalar-wave-and-a-change-in-the-metric-source) take $f=2xy+\tfrac34(\alpha_0^2+\alpha_{15}^2)(x^2+y^2)$. Now $\operatorname{Ric}_{uu}=3(1/25+1/49)=222/1225$. Both linear log fields solve their wave equations. With the fields, $E=0$. Remove both gradients and [solve the internal equations again at the same coframe](https://github.com/gvakhrushev/d0_15/blob/8b224f24bcc900be1c225366dca1ef5257d5f3db/02_REGISTRY/research/sources/d0_gr_2026-11-18/followups/2026-12-18/check_gr_execution.py#L4582-L4628). The change in $E$ is $`(222/1225)\,du\otimes du`$.

**Why two entries matter.** In the frame $du$ has column of components $l=(1,-1,0,0)^\top$. Let $e$ be the coframe matrix with frame indices on the rows, and $\eta=\operatorname{diag}(1,-1,-1,-1)$. Here $\det e=1$ and $e^{-1}\eta l=(0,1,0,0)^\top$. The [coframe response](https://github.com/gvakhrushev/d0_15/blob/8b224f24bcc900be1c225366dca1ef5257d5f3db/05_EXPERIMENTS/CausalIntervals/check_geodesics.py#L133-L143) of $`W`$ therefore changes in the limit by

```math
-\frac{222}{1225}\,l l^\top\eta e^{-\top}
=-\frac{222}{1225}\,l(0,1,0,0).
```

The two nonzero entries are $-222/1225$ and $+222/1225$ in positions 1 and 5 counted from zero in row order. Adding them would miss the error.

**A direct geodesic check.** For a timelike geodesic in the quadratic chart, $u$ is affine and cannot be constant since $du=0$ would leave a nonpositive squared length. Use $u$ as parameter. Then $z''=-Hz$ and the squared speed is constant. Integrating it over the chord and multiplying by $\Delta u$ gives the squared proper time

```math
 (\Delta s)^2=2\Delta u\,\Delta v-\Delta u\,[z^\top z']_{\rm start}^{\rm end}.
```

Indeed the transverse integrand $z^\top H z-|z'|^2$ equals $-(z^\top z')'$. For an eigenvalue $k$ of $H$ set $S''=-kS$, $S(0)=0$, $S'(0)=1$, $C=S'$. For endpoints $a,b$ of one component write $b=Ca+S p$ with initial derivative $p$ and evaluate $C,S$ at $\Delta u$. If $S\ne0$, then $p=(b-Ca)/S$. The final derivative is $-kSa+Cp$, so $C^2+kS^2=1$ gives the boundary difference $(C(a^2+b^2)-2ab)/S$.

For $k<0$ use $`\sinh(\sqrt{-k}\,\Delta u)/\sqrt{-k}`$ for $S$. For $k=0$ use $\Delta u$. For $k>0$ orient the chord so $\Delta u>0$ and stay before the first positive zero at $\pi/\sqrt k$. At that zero the same endpoint data could admit many initial derivatives or none.

The [historical calculation](https://github.com/gvakhrushev/d0_15/blob/8b224f24bcc900be1c225366dca1ef5257d5f3db/05_EXPERIMENTS/CausalIntervals/check_geodesics.py#L70-L130) uses nine issued coframes to fit a nonsingular transverse Hessian and translate the origin. For the two shifted profiles the eigenvalues are $\delta\pm\sqrt{\delta^2+16}$. For the two matter comparisons the fitted diagonal lies between 0 and 1 with mixed entry 2. Thus on all four profiles each eigenvalue is nonzero with magnitude below 6. Each of the [seven unit directions](https://github.com/gvakhrushev/d0_15/blob/8b224f24bcc900be1c225366dca1ef5257d5f3db/05_EXPERIMENTS/CausalIntervals/geodesics.py#L14-L21) has $du$ between 1 and 3. At radius $2/n$ the full span in $u$ is at most $12/n$, well below $\pi/\sqrt6$ for $n\ge1024$.

The script passes only squared times and field values to the [reader](https://github.com/gvakhrushev/d0_15/blob/8b224f24bcc900be1c225366dca1ef5257d5f3db/05_EXPERIMENTS/CausalIntervals/geodesics.py#L64-L104) of [Book 07 §07.56](BOOK_07_GRAVITY_LIMIT_AND_FINITE_GEOMETRY.md#0756-five-geodesics-for-energy-seven-for-curvature). In that code `E_uu` is the contraction along the first **unit timelike** direction. For a residual proportional to $du\otimes du$ the value agrees with the coordinate $uu$ coefficient since $du$ on that direction is one.

On six levels the [four wave profiles](https://github.com/gvakhrushev/d0_15/blob/8b224f24bcc900be1c225366dca1ef5257d5f3db/05_EXPERIMENTS/CausalIntervals/check_geodesics.py#L159-L188) account for $4\cdot6\cdot74\cdot2=3552$ signed comparisons. With matter the finite residuals can be nonzero. In the vacuum the price differences vanish exactly while the estimate from chords still has a finite-radius error. At $n=1048576$ the vacuum estimate along the first timelike direction is about $1.18\cdot10^{-9}$.

**What can be concluded?** The local tidal reading distinguishes the curved vacuum from flat space. At fixed geometry, two separate source entries expose the missing gradients. Neither result gives a signal at a distant detector. That step needs the [transfer and sensitivity test](#0907-a-residual-requires-a-sensitivity-test). For the precise scope of the local result return to [Book 07 §07.57](BOOK_07_GRAVITY_LIMIT_AND_FINITE_GEOMETRY.md#0757-a-worked-test-of-the-gravity-claim) and the [conditions on independent comparison in Book 00 §00.19](BOOK_00_ENTRY_CONTRACT_AND_ADMISSIBILITY.md#0019-independent-verification).
