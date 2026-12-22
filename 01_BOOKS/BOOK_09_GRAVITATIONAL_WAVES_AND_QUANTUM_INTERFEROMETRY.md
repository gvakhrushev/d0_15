# BOOK 09 — Gravitational Waves and Quantum Interferometry

**What reaches a detector?** The finite calculation supplies a projection and two candidate dimensionless numbers. A measured strain needs a source, propagation, detector response and a time calibration. The [two scalar waves](#0910-a-scalar-wave-and-a-change-in-the-metric-source) also test which physical coupling can affect the source.

## 09.00 Three kinds of evidence

| Question | What is available |
|---|---|
| Does an axial strain excite both transverse polarizations? | The [explicit projection](#0902-a-traceless-stretch) can vanish even for a nonzero deformation. |
| Do archived event scores prefer the golden ratio? | [V10](#0906-replaying-the-score-table) ranks it 152nd among 261 candidates. |
| Has a detector test established the proposed spacing or echo? | The [two specifications](../05_EXPERIMENTS/GWOSC_LIGO/README.md) name targets and controls. Neither contains a complete search or detection. |

**Standard-language guide.** A carrier is the space on which a model acts. A readout is a measured quantity or statistic. An archive is a designated complement. A comparison protocol is called a passport. For the full conventions see [Book 05 §05.6](BOOK_05_VERIFICATION_STATUS_AND_CERTIFICATE_DISCIPLINE.md#056-status-vocabulary) and the [vocabulary](../02_REGISTRY/VOCABULARY.md).

## 09.01 Choosing an axis

The older *spindle torus* picture labels an axis and an equatorial plane. The calculation needs only complementary orthogonal projectors $P$ and $I-P$ of ranks one and two in Euclidean three-space. Choosing this split does not specify a horizon topology, embedding or dynamics.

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

The first restriction is a pure transverse trace. The second has diagonal difference three. The [rational check](../04_CERTIFICATES/vp_finite_spin2_wave_operator_concrete.py) applies the same projector to both. A trace constraint alone cannot supply propagation or the viewing direction.

## 09.03 An entropy per step

For $T=\left(\begin{smallmatrix}0&1\\1&-1\end{smallmatrix}\right)$ the characteristic polynomial is $x^2+x-1$, the eigenvalues $\varphi^{-1},-\varphi$ and the spectral radius $\varphi$. The [algebraic result](../03_FORMALIZATION/D0/Claims/FibonacciIfBridge.lean) checks $(-\varphi)^2-\varphi-1=0$ and $|-\varphi|=\varphi$ (`D0-IF-KS-FORMULA-FIX-001`). The Fibonacci fusion relation uses the other polynomial $x^2-x-1$ (`D0-FIBONACCI-FUSION-RING-001`).

On the torus with Haar probability, the [entropy formula for automorphisms](https://petersen.web.unc.edu/wp-content/uploads/sites/17054/2018/04/lecturespdf.pdf#page=22) sums $\log|\lambda|$ over expanding eigenvalues. Here this gives $\log\varphi$ nats per iterate. The invariant point mass at the origin has entropy zero for the very same map. The measure matters. A trace of a matrix logarithm cannot produce the proposed real rate either, since exponentiating that trace gives $\det T=-1$ ([calculation](../04_CERTIFICATES/vp_if_kolmogorov_sinai.py)).

The name *horizon hum* denotes a proposed quadrupole residual of an isolated boundary. Equating its recorded log spacing or information rate to the Haar entropy requires a source model and an observing channel.

## 09.04 A two-path interference test

For two coherent complex amplitudes, quadratic readout gives

$$
|A_1e^{i\omega_1t}+A_2e^{i\omega_2t}|^2
=|A_1|^2+|A_2|^2+2\Re\!\left(A_1\bar A_2 e^{i(\omega_1-\omega_2)t}\right).
$$

If the paths leave normalized records $r_1,r_2$, summing over the unobserved record multiplies the cross term inside the real part by $\langle r_2,r_1\rangle$. Orthogonal records erase the beat. Identical records recover the displayed formula. Thus even the presence of a beat depends on what records survive the measurement. Inferring a strain waveform from a quadratic intensity would require a detector model.

## 09.05 Which quantity would be tested?

The candidate fraction is $I_A=\varphi^{-1}$. An experiment would need to specify which pair of amplitudes forms this fraction. For the proposed spacing $I_f=\log\varphi$, [HorizonHumTransfer](../03_FORMALIZATION/D0/Gravity/HorizonHumTransfer.lean) gives $0<I_f<1$ and $2I_f=\log(\varphi+1)$ (`D0-HORIZON-HUM-TRANSFER-OBSERVABLE-OWNER-001`). Neither number has units of hertz. The old spacing proposal concerns residuals after accounting for the source waveform and detector transfer (`D0-HORIZON-HUM-EMPIRICAL-PASSPORT-001`).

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

**Back to gravity.** Even a successful wave search would leave the physical source, the independent equations and both limit arguments in [the GR closure contract](../02_REGISTRY/research/D0_GR_CLOSURE_CONTRACT_RU.md#7-одно-исполнение-от-первого-различия-до-уравнений) to be justified.

## 09.10 A scalar wave and a change in the metric source

On the [two-field null solution](../02_REGISTRY/research/D0_GR_CLOSURE_CONTRACT_RU.md#77и-две-волны-материи-и-общая-кривизна) let $\Phi_a=\alpha_a u$ for a null coordinate $u$. Both scalar traces vanish and the source in the $uu$ component is $3(\alpha_0^2+\alpha_{15}^2)$. If the two readings receive weights $1+r$ and $1-r$, the change in the required curvature is

$$
 3r(\alpha_0^2-\alpha_{15}^2)=\frac{72}{1225}r
 \quad\text{for}\quad(\alpha_0,\alpha_{15})=(1/5,-1/7).
$$

This changes a null component even though the source trace stays zero. A pure metric term $Lg$ has zero trace-free part. [Book 04](BOOK_04_SPECTRUM_MATTER_AND_FINITE_SELECTOR_THEORY.md#0425-distinguishing-a-matter-weight-from-a-volume-term) separates the two errors with a timelike measurement. Equal absolute slopes would hide the weight error. The metric can also carry a free harmonic transverse profile. The local source comparison makes no prediction of measured detector strain without propagation and a calibrated readout.
