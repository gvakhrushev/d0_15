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

For $T=\left(\begin{smallmatrix}0&1\\1&-1\end{smallmatrix}\right)$ the characteristic polynomial is $x^2+x-1$, the eigenvalues $\varphi^{-1},-\varphi$ and the spectral radius $\varphi$. The [algebraic result](../03_FORMALIZATION/D0/Claims/FibonacciIfBridge.lean#L35-L46) checks $(-\varphi)^2-\varphi-1=0$ and $|-\varphi|=\varphi$ (`D0-IF-KS-FORMULA-FIX-001`). The [Fibonacci fusion matrix](../03_FORMALIZATION/D0/Claims/FibonacciFusionRing.lean#L26-L50) uses the other polynomial $x^2-x-1$ (`D0-FIBONACCI-FUSION-RING-001`). [Book 01 §01.21.4](BOOK_01_CONDENSED_FOUNDATIONS_AND_GRAPH_BIRTH.md#01214-growth-rate-and-symbolic-coding) shows where reversal of the shift enters.

On $\mathbb R^2/\mathbb Z^2$ with Haar probability, $T$ is an automorphism since it has integer entries and determinant $-1$. [Petersen, §6.3.8](https://petersen.web.unc.edu/wp-content/uploads/sites/17054/2018/04/lecturespdf.pdf#page=22) sums $\log|\lambda|$ over expanding eigenvalues. Only $-\varphi$ expands, giving $\log\varphi$ nats per iterate. For the invariant point mass at the origin, each iterated partition has only one atom of positive probability and the entropy is zero. A matrix logarithm $L$ of $T$ cannot have real trace since $\exp(\operatorname{tr} L)=\det T=-1$. See the [spectrum and logarithm check](../04_CERTIFICATES/vp_if_kolmogorov_sinai.py#L8-L24).

The [*horizon hum* proposal](https://github.com/gvakhrushev/d0_15/blob/c3b5c1697ce1579ad1240ab3d69fdeef88f6e779/01_BOOKS/BOOK_09_GRAVITATIONAL_WAVES_AND_QUANTUM_INTERFEROMETRY/0004__09.03__horizon-hum-theorem-target.md#L1-L9) seeks a quadrupole residual of an isolated boundary. Equating its recorded log spacing or information rate to the Haar entropy requires a source model and an observing channel. The [spacing protocol](#0905-which-quantity-would-be-tested) fixes a search target.

## 09.04 A two-path interference test

For two coherent complex amplitudes, quadratic readout gives

$$
|A_1e^{i\omega_1t}+A_2e^{i\omega_2t}|^2
=|A_1|^2+|A_2|^2+2\Re\!\left(A_1\bar A_2 e^{i(\omega_1-\omega_2)t}\right).
$$

**If the path is recorded.** Replace each amplitude by $A_j e^{i\omega_j t} r_j$ with $\|r_j\|=1$ and take the squared norm of the sum. With $\langle u,v\rangle=u^\dagger v$ this inserts $\langle r_2,r_1\rangle$ inside the real part. Orthogonal records erase the beat when we ignore the record. Identical records recover the displayed formula. For $r_2=i r_1$ the factor is $-i$, so even unit overlap magnitude can shift the phase. Compare [Book 06 §06.24](BOOK_06_EVOLUTION_FORGETTING_AND_TIME.md#0624-forgetting-as-entropy-selected-coupling) on losing a distinction in the marginal.

**If the signal is sampled on a grid.** At $t_j=jh$ with $h>0$ and integer $j$, adding $2\pi/h$ to $\omega_1-\omega_2$ multiplies each sampled phase by $e^{2\pi i j}=1$. The [same ambiguity for action phases](../90_ARCHIVE/d0_closure_2026_12_22/D0_closure_strategy_RU.md#18-что-дают-другие-выводы-гравитации) lets $S(x)=2\pi\hbar x/h$ give unit phase at every $x=jh$ despite $S(x+h)-S(x)=2\pi\hbar$. Inferring a strain waveform from intensity still requires a detector model.

## 09.05 Which quantity would be tested?

The [two proposed numbers](https://github.com/gvakhrushev/d0_15/blob/c3b5c1697ce1579ad1240ab3d69fdeef88f6e779/01_BOOKS/BOOK_09_GRAVITATIONAL_WAVES_AND_QUANTUM_INTERFEROMETRY/0006__09.05__dimensionless-ligo-passport-targets.md#L3-L11) have different uses. The amplitude fraction $I_A=\varphi^{-1}$ requires a numerator and a reference amplitude. A ratio of squared magnitudes for the same pair would be $\varphi^{-2}$. For $I_f=\log\varphi$, [HorizonHumTransfer](../03_FORMALIZATION/D0/Gravity/HorizonHumTransfer.lean#L41-L68) gives $0<I_f<1$ and $2I_f=\log(\varphi+1)$ (`D0-HORIZON-HUM-TRANSFER-OBSERVABLE-OWNER-001`). Neither number has units of hertz.

The [saved search proposal](../05_EXPERIMENTS/GWOSC_LIGO/protocols/HORIZON_HUM_PRE_REGISTRATION.json) concerns log spacing of residuals after accounting for the source waveform and detector transfer (`D0-HORIZON-HUM-EMPIRICAL-PASSPORT-001`). The [checker](../04_CERTIFICATES/gw_protocols.py#L20-L49) verifies the target, three flags and [six named controls](../05_EXPERIMENTS/GWOSC_LIGO/protocols/HORIZON_HUM_NEGATIVE_CONTROL_MATRIX.csv). It does not execute the controls. The file calls the window frozen but gives no numerical bounds.

**One physical step or a change of scale?** For $x,x_0>0$ and $\lambda>1$, a discrete scale symmetry $S(\lambda x)=S(x)$ gives a period $\ln\lambda$ in $\ln(x/x_0)$, as in $\cos(2\pi\ln(x/x_0)/\ln\lambda)$. It need not be the shortest period. Fix the observable and decide which peaks are consecutive before testing a step of size $\ln\varphi$. For any observed ratio $r>1$, choosing $X(x)=(x/x_0)^{\ln\varphi/\ln r}$ afterwards gives $X(rx)/X(x)=\varphi$. Compare [the freedom in choosing a clock window](BOOK_08_COSMOLOGY_ARCHIVE_AND_SDE_TRANSFER.md#a-detector-protocol).

**A calibration example from magnetoresistance.** Divide the larger field magnitude by the smaller at successive peaks. A golden step in field would require $r=\varphi$. In inverse magnetic length, proportional to $\sqrt B$, it would require $r=\varphi^2$. [Wang et al. (2018), p. 4](https://doi.org/10.1126/sciadv.aau5096) report about $0.50$ **decades** in bulk ZrTe$_5$. Thus $r\simeq10^{0.50}=\sqrt{10}$ and the natural log spacing is about $1.15$.

The [replay](../04_CERTIFICATES/vp_dsi_experimental.py#L15-L29) (`D0-DSI-EXPERIMENTAL-001`) starts from rounded field ratios derived from full widths of Fourier peaks at half maximum.

| Source | Sample | Reported ranges for $r$ in the same order |
|---|---|---|
| [Wang et al., Fig. 2D and discussion](https://pmc.ncbi.nlm.nih.gov/articles/PMC6214643/) | Bulk ZrTe$_5$, s6, s7, s9 | $[2.30,4.00]$, $[2.38,5.80]$, $[2.4,5.30]$ |
| [Wang et al.](https://doi.org/10.1093/nsr/nwz110), [Fig. 2d, p. 916](https://ira.lib.polyu.edu.hk/bitstream/10397/82222/1/Wang_Magneto-Oscillations_Discrete-Scale_Topological.pdf#page=3) | HfTe$_5$, combined | $[2.5,5.9]$ |
| [Liu et al., Fig. 2d](https://www.nature.com/articles/s41535-020-00290-6#Fig2) and [Fig. 3b](https://www.nature.com/articles/s41535-020-00290-6#Fig3) | ZrTe$_5$ flakes s1, s2 | $[2.58,5.98]$, $[1.45,3.61]$ |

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

The [finite solver](../04_CERTIFICATES/vp_dsi_experimental.py#L35-L77) searches possible ratios using $q+f\le N$ for $N$ distinct readings. Only $q\ge f$ can improve on the initial bound $R\ge1$. For [pairs with different starting points](../04_CERTIFICATES/vp_dsi_experimental.py#L121-L124), the step from 1 to 5 contains both steps from 2 to 3 and 3 to 4, forcing $e\ge1/3$. Changing the last pair to $(4,6)$ permits $e=0$. This test permits ties and uses only order and shared readings. A physical detector still needs an independently specified calibration.

## 09.06 Replaying the score table

The [historical account](../05_EXPERIMENTS/GWOSC_LIGO/README.md#provenance) reports unsuccessful scans of raw frequencies, detector-frame features, modified ratios and a common exponent. The [surviving V10 table](../05_EXPERIMENTS/GWOSC_LIGO/MERS_V10/mers_v10_population_alpha_sweep_raw.csv) allows a narrower independent check (`D0-NOGO-LIGO-DISCOVERY-001`).

For six events and $\alpha=0.5,0.505,\ldots,1.8$ the table gives $q=\varphi^\alpha$ and one score $S_e(\alpha)$ per pair. The mean peaks at $0.605$. At $\alpha=1$ it is $1.23190676$, with 151 larger values. For each event $e$, select $\hat\alpha_{-e}$ on the other five events. The differences $S_e(\hat\alpha_{-e})-S_e(1)$ are positive twice and negative four times, with mean $-0.32346980$.

[vp_ligo_discovery_negative_control.py](../04_CERTIFICATES/vp_ligo_discovery_negative_control.py) reproduces the two stored summaries. The table gives no strain-to-score procedure or null distribution. The rank is descriptive. It supplies no significance level or independent catalogue test. See [Book 07 §07.48](BOOK_07_GRAVITY_LIMIT_AND_FINITE_GEOMETRY.md#0748-merger-mass-loss-in-a-fixed-catalog) for the separate mass-loss comparison.

## 09.07 A residual requires a sensitivity test

A proposed diagnostic subtracts the median along the candidate grid for one event and divides by its median absolute deviation. A constant or heavily tied curve can have zero deviation. In that case the normalized statistic is undefined. Even a finite value is a within-event contrast.

Before interpreting it, specify the waveform to subtract, instrument correction, event selection, time and frequency windows, background, trials correction and sensitivity to a stated signal family. Time shifts and off-source controls test contamination. Injection recovery tests what a null result could exclude. The [saved control list](../05_EXPERIMENTS/GWOSC_LIGO/protocols/HORIZON_HUM_NEGATIVE_CONTROL_MATRIX.csv) describes the checks. It reports no measured efficiency.

## 09.08 Which channel has a sign?

For a finite unitary on $P\oplus Q$, write $A=PUP$, $B=PUQ$, $C=QUP$. Row and column unitarity give

$$
\operatorname{Tr}(BB^\dagger)=\operatorname{rank}P-\operatorname{Tr}(AA^\dagger)
=\operatorname{rank}P-\operatorname{Tr}(A^\dagger A)=\operatorname{Tr}(C^\dagger C).
$$

The global one-step difference vanishes. A ratio of difference to sum also needs a nonzero denominator.

### 09.V16-WINDOWED-CHANNEL-SIGN

In [WRK-D0-V16-MOVING-SPLIT-CHANNEL-SIGN](../02_REGISTRY/research/D0_V16_MOVING_SPLIT_CHANNEL_SIGN.md) compare different times with equal-rank windows. Channel sums change from $9/25+25/169$ to $16/25+25/169$. The normalized difference is $1183/5475$ and reversing the comparison reverses the sign. The spectator cancels from the numerator. This is a history statistic. A claim about radiation at infinity would also require a physical flux and a clock.

## 09.09 A conditional echo delay

Suppose a nonrotating exterior is Schwarzschild, a final surface reflects at $x=R/M=8/3$, and the outer turning point is idealized as $3M$, in units $G=c=1$. An initial compactness bound cannot fix the final surface ([Book 07 §07.51](BOOK_07_GRAVITY_LIMIT_AND_FINITE_GEOMETRY.md#0751-initial-compactness-and-a-possible-reflector)).

For $2<x\le3$ set $s(x)=x+2\log(x/2-1)$. The corresponding radial light travel time is

$$
\frac{\tau}{M}=2[s(3)-s(8/3)]=\frac23+4\log(3/2)\simeq2.288527 .
$$

[Lean](../03_FORMALIZATION/D0/Gravity/HorizonlessEchoDelay.lean) proves the identity and $2<8/3<3$ (`D0-ECHO-DELAY-COMPACTNESS-OWNER-001`). The [numerical control](../04_CERTIFICATES/vp_gravastar_gw_falsifier.py) changes the mass and radius (`D0-GRAVASTAR-GW-FALSIFIER-001`). The delay vanishes at $3M$ and diverges as the assumed radius approaches $2M$.

An observable train needs nonzero reflectivity, a scattering response and separation from ordinary ringdown. The [wave treatment of Cardoso and Pani](https://arxiv.org/pdf/1904.05363#page=38) makes the role of reflectivity explicit. A travel time alone gives no detectable amplitude. A short residual would not uniquely identify a D0 boundary.

The [echo target](../05_EXPERIMENTS/GWOSC_LIGO/protocols/ECHO_PRE_REGISTRATION.json) and [control matrix](../05_EXPERIMENTS/GWOSC_LIGO/protocols/ECHO_NEGATIVE_CONTROL_MATRIX.csv) record what was proposed (`D0-HORIZONLESS-ECHO-PASSPORT-001`, `D0-ECHO-NEGATIVE-CONTROL-PROTOCOL-001`). The historical status string predates the present review. Without a numerical window, recovery threshold and statistical decision rule the comparison remains incomplete.

**Back to gravity.** A comparison with detector strain requires propagation, calibration and an observation model. The [local family accepted in A–D](../02_REGISTRY/gr_assembly/reviews/one-history-gr-composition.md) supplies a different test here. One can compare measured tidal curvature with the source on the very same history.

## 09.10 A scalar wave and a change in the metric source

On the [two-field null solution](../02_REGISTRY/research/D0_GR_CLOSURE_CONTRACT_RU.md#77и-две-волны-материи-и-общая-кривизна) let $\Phi_a=\alpha_a u$ for a null coordinate $u$. Both scalar traces vanish and the source in the $uu$ component is $3(\alpha_0^2+\alpha_{15}^2)$. If the two readings receive weights $1+r$ and $1-r$, the change in the required curvature is

$$
 3r(\alpha_0^2-\alpha_{15}^2)=\frac{72}{1225}r
 \quad\text{for}\quad(\alpha_0,\alpha_{15})=(1/5,-1/7).
$$

This changes a null component even though the source trace stays zero. A pure metric term $Lg$ has zero trace-free part. [Book 04](BOOK_04_SPECTRUM_MATTER_AND_FINITE_SELECTOR_THEORY.md#0425-distinguishing-a-matter-weight-from-a-volume-term) separates the two errors with a timelike measurement. Equal absolute slopes would hide the weight error. The metric can also carry a free harmonic transverse profile. The local source comparison makes no prediction of measured detector strain without propagation and a calibrated readout.

### Identical fields along a clock

A whole worldline of two scalar readings need not decide either wave equation. In the chart of §09.11 choose $t=1+u>0$ and

$$
 f=\frac{x^2+y^2}{6t^2}+2xy,\qquad
 \Phi=\frac{\sqrt{2}}3(\cos\log t,\sin\log t).
$$

The additional connection coefficient for this time-dependent profile is $\Gamma^v_{uu}=\partial_u f$. As $\partial_v f=0$, the only Ricci component is still $\operatorname{Ric}_{uu}=\Delta_{x,y} f=2/(3t^2)=3|\partial_u\Phi|^2$. Both fields solve their waves since $\sqrt{|\det g|}=1$ and $g^{\mu u}\partial_\mu=\partial_v$. This solves $E=0$ with $R=0$.

At $x=y=0$, $v=u/2$ is a unit timelike geodesic parametrized by $u$. The fields on it agree for every proper time with the [expanding circle](BOOK_08_COSMOLOGY_ARCHIVE_AND_SDE_TRANSFER.md#controls-with-identical-stress-or-zero-trace) at $t=1+u$. There $R=2/(3t^2)$ and $b=-\Phi/t^2$. Both clocks see the same [curvature vector of the field curve](BOOK_04_SPECTRUM_MATTER_AND_FINITE_SELECTOR_THEORY.md#0426-two-wave-equations-from-the-shape-of-a-curve), $K=-9\Phi/2$. The spacetime scalar curvature distinguishes the two predictions $3b=RK$.

At the sampled sites the [integer calculation](https://github.com/gvakhrushev/d0_15/blob/8b224f24bcc900be1c225366dca1ef5257d5f3db/05_EXPERIMENTS/CausalIntervals/check_fields.py) verifies identical pairs of scales and tests all 74 signed coordinates of the null example. The smooth solution gives a test for measurement. The exact grid theorem for the shifted vacuum below has a different profile.

## 09.11 Curvature with zero price response

Which wave could a measurement still see if all the field equations hold? In the [shifted vacuum grid](../02_REGISTRY/research/D0_GR_CLOSURE_CONTRACT_RU.md#полная-цена-и-оба-направления-вывода) use

$$
 g=2\,du\,dv+2f\,du^2-|dz|^2,\quad z=(x,y),\quad
 f=\tfrac12 z^\top H z,\quad H=H^\top .
$$

The factor two multiplying $f$ matters. The nonconstant connection terms come from $\Gamma^i_{uu}=\partial_i f$ and $\Gamma^v_{ui}=\partial_i f$ for transverse $i$, with symmetry of the lower indices. Thus $R_{uiuj}=-H_{ij}$, $\operatorname{Ric}_{uu}=\operatorname{tr}H$ and $R=0$. The coframe has $du=e^0-e^1$. Consequently $R_{0203}=-H_{xy}$ in this frame. For $f=4xy$ the trace vanishes and $R_{0203}=-4$. The exact zeros of the 148 signed comparisons are compatible with nonzero tidal curvature.

### Remove the finite error with eighteen signed readings

For this chart take constant scales, transverse unit columns and identity transports in the transverse and $v$ directions. The linear part of the $u$ transport is the null rotation $I+N+N^2/2$ from (Ск21). With $b=e_v=(1,1,0,0)^\top$ its generator satisfies $N e_u=w$, $N b=0$, $N e_i=w_i b$ for transverse $i$. Here $w$ denotes a transverse vector in the frame and $|w|^2$ its positive Euclidean square. Since $N^3=0$ the Cayley formula is exact.

Use just three [forward two-leg readings](BOOK_03_FINITE_ACTION_OPERATORS_AND_SCENE_DYNAMICS.md#03275-read-the-field-equations-before-the-return) at a start. Denote their signed squares divided by $h^2$ by $q_{uv},q_{ux},q_{uy}$. After the first leg the shift divided by $h$ is $e_u+w/2+|w|^2 b/4$. The second adds either $b$ or $e_i+w_i b$. Taking the signed squares gives

$$
 q_{uv}=2f+2+|w|^2/4,\quad q_{ui}=2f-1+|w|^2/4+w_i .
$$

Therefore $w_i=q_{ui}-q_{uv}+3$ and $2f=q_{uv}-2-|w|^2/4$. These equalities do not require the link to have the stationary value. Take the recovered heights at the centre, its four axial neighbours and the $+x,+y$ corner. For a quadratic $f$ the two centred second differences and the forward mixed difference give $H$ exactly. The independently extracted $w$ can now be checked against $h\nabla f$.

For $f=4xy+\delta x^2$ on the shifted grid, $n^2f$ and $n^2 w_i$ are integers at the specified link, where $w=h\nabla f$. The denominator $4n^4$ divides $M=n^6$ for even $n$. Storing these squares to the nearest $1/M$ loses nothing. The averaged formula of §03.27.5 without this special correction reads $f+|w|^2/8$ in place of $f$. Its transverse Hessian is $H+h^2H^2/4$. This explains the entire finite bias,

$$
 E_{uu}^{\rm averaged}=2\delta+(8+\delta^2)h^2,\qquad
 E_{uu}^{\rm corrected}=2\delta,\qquad R_{uxuy}^{\rm corrected}=-4 .
$$

[The same integer calculation](https://github.com/gvakhrushev/d0_15/blob/8b224f24bcc900be1c225366dca1ef5257d5f3db/05_EXPERIMENTS/CausalIntervals/check_delivery.py) checks $\delta=0,1$ on both marks. The eighteen numbers determine this quadratic geometry. They leave the independent internal equations and the full price comparison in force.

### Keep the same metric when testing the source

In §09.10 take $f=2xy+\tfrac34(\alpha_0^2+\alpha_{15}^2)(x^2+y^2)$. Then $\operatorname{Ric}_{uu}=222/1225$. Both log fields are linear in $u$ and solve the wave equation. With the fields, $E=0$. Removing both gradients at the same metric adds $(222/1225)\,du\otimes du$ to $E$. In the original coframe coordinates of $W$ the two nonzero limiting readings are $-222/1225$ and $+222/1225$, in positions 1 and 5 counted from zero. Adding them would miss the error.

**A direct geodesic check.** For a timelike chord use $u$ as parameter. Then $z''=-Hz$, so the squared proper time is

$$
 (\Delta s)^2=2\Delta u\,\Delta v-\Delta u\,[z^\top z']_{\rm start}^{\rm end}.
$$

Indeed the transverse integrand $z^\top H z-|z'|^2$ equals $-(z^\top z')'$. For an eigenvalue $k$ of $H$ set $S''=-kS$, $S(0)=0$, $S'(0)=1$, $C=S'$. For component endpoints $a,b$ the boundary difference is $(C(a^2+b^2)-2ab)/S$, with $C,S$ evaluated at $\Delta u$. This also covers negative $k$ via hyperbolic functions. The [calculation](https://github.com/gvakhrushev/d0_15/blob/8b224f24bcc900be1c225366dca1ef5257d5f3db/05_EXPERIMENTS/CausalIntervals/check_geodesics.py) reads the transverse quadratic coefficients from the issued coframes, solves these boundary problems, and feeds only the times and field values into [Book 07 §07.56](BOOK_07_GRAVITY_LIMIT_AND_FINITE_GEOMETRY.md#0756-five-geodesics-for-energy-seven-for-curvature).

This checks the two signs of every response against a metric prediction. For matter, the finite residuals can be nonzero. For vacuum the price differences vanish exactly while the reconstruction from chords still has a finite-radius error. Neither calculation is a detector observation.
