# BOOK 08 — Cosmology, Archive, and Observable Transfer

> **Cosmological comparisons.** Keep the model, survey window, calibration and covariance fixed when comparing predictions. A parameter estimated from a survey needs an independent test before the same fit can count as evidence for an earlier derivation. See [the scope of these comparisons](../02_REGISTRY/STATUS_BOARD.md).

**What is fixed?** For the complete tripartite graph $K(9,11,13)$, the normalized graph Laplacian has a distinguished two-dimensional invariant sector. The roots used in the proposed $S_{DE}$ window are its eigenvalues. A pressure, redshift or survey prediction needs further data. The [expanding solution with a wrong energy](#0852-the-extra-expanding-solution) tests the field equations before any survey fit.

**Standard-language guide.** A projection separates subspaces. A partial trace discards a tensor factor. A measurement returns a statistic. A phason here starts as a transverse shift of a cut-and-project window. Its dynamics and couplings require a model. See the [vocabulary](../02_REGISTRY/VOCABULARY.md).

## 08.0 Reading order

* For the finite result, start with the [two-mode sector](#08122-the-two-roots), its [exact change of basis](#08125-exact-normalized-conjugacy) and its [Hodge origin](#08126-reconstruction-from-top-hodge-data).
* For observations, follow the [detector diagnostic](#0845-icecube), [open microwave-background transfer](#0846-cosmic-microwave-background), [galaxy test](#0847-sparc-rotation-curves) and [distance comparison](#0848-desi-baryon-acoustic-oscillations). The [redshift tests](#08511-two-tests-of-the-redshift-proposal) use different statistics. Check the [protocol](#0840-the-observing-protocol) before interpreting the numbers.
* [Book 07](BOOK_07_GRAVITY_LIMIT_AND_FINITE_GEOMETRY.md#070-from-verification-to-the-field-equations) derives a local Einstein system under specified conditions. Identifying a cosmological history for our universe requires further evidence beyond a survey comparison and the [local equations](../02_REGISTRY/research/D0_GR_CLOSURE_CONTRACT_RU.md#77ж-все-уравнения-необходимость-и-восстановление).

## 08.1 What an archive denotes

On $K(9,11,13)$ the adjacency matrix $A$ has a [30-dimensional kernel](#087-counting-visible-modes). This is the **scene archive**. In a measurement model the archive can instead denote the [complement of a readable subspace](BOOK_06_EVOLUTION_FORGETTING_AND_TIME.md#064-activearchive-decomposition). Identify the two only after naming the projection and the map between the spaces. The integer graph Laplacian, a compressed time evolution and a feedback determinant act differently even on equally sized spaces.

## 08.2 What cosmology adds

A transfer needs an initial state, dynamics, a clock, a map to a redshift or length scale and an observing protocol. The same finite spectrum can be used with several transfer rules. To tell them apart, vary the proposed rule while holding fixed every input said to determine it.

## 08.3 Finite response and survey comparison

First specify the support, probe and window. Next fix the response function and all parameter choices that the theory claims to predict. Record external calibrations separately. A [comparison](BOOK_05_VERIFICATION_STATUS_AND_CERTIFICATE_DISCIPLINE.md#053-standard-language-audit-rule) needs a release, selection, uncertainty model, baseline, statistic and an account of every fitted quantity.

### 08.3.1 What the formal split establishes

[SurveyReproducibilitySplit](../03_FORMALIZATION/D0/Cosmology/SurveyReproducibilitySplit.lean#L12-L53) stores core parameters, a three-entry window and a three-entry shape. The evaluator returns the stored shape, ignoring the empirical argument. Independence follows by definition. A survey record additionally carries external inputs and an equality for the reported score. Its projection preserves the shape.

Check the [definitions behind that equality](../03_FORMALIZATION/D0/Cosmology/CoreShapePassportBoundary.lean#L15-L61). For a supplied shape $s_i$ the quantity called `ExternalLikelihood` is $\sum_{i=1}^3 [A_{\rm amp}(s_i z_{\rm pivot}+\gamma)-d_i]^2$. The covariance field, $H_0$ and $\Omega_m$ do not enter this sum. For example changing the covariance from $I$ to $4I$ leaves it unchanged, while a quadratic form with the inverse covariance would divide by four. The separate theorem `D0-COSMO-CORE-SHAPE-PASSPORT-BOUNDARY-001` rules out dependence on core parameters alone **if** one exhibits two empirical choices giving different answers at fixed core inputs and data.

The [Lean manifest test](../03_FORMALIZATION/D0/Cosmology/SurveyReproducibilitySplit.lean#L55-L78) accepts even `[""]` because the list is nonempty. The promotion predicate is defined to be false. To reproduce a survey comparison inspect the selection, file contents and covariance used by the [numerical calculation](#0841-reproduction). A manifest alone cannot check those inputs.

## 08.4 Complement versus environment

For an orthogonal projector $P$ set $Q=I-P$. Then $\mathcal H=P\mathcal H\oplus Q\mathcal H$. At $\rho=I/33$ the compression to the three zone constants has $\operatorname{Tr}(P\rho P)=3/33=1/11$. Keeping [both diagonal blocks](BOOK_06_EVOLUTION_FORGETTING_AND_TIME.md#065-forgetting-maps-as-typed-quotients) preserves the trace. A partial trace over an environment needs a tensor decomposition $\mathcal H=\mathcal H_S\otimes\mathcal H_E$. Summing its diagonal entries sums the joint diagonal once, giving trace one for any normalized input. Neither construction alone defines backreaction.

## 08.5 From a positive operator to a distribution

Let $R_N=D_N^\dagger D_N$ have finite positive trace at a [finite stage](BOOK_01_CONDENSED_FOUNDATIONS_AND_GRAPH_BIRTH.md#015-finite-hilbert-stage-response-and-halt). With effects $\Pi_a\ge0$ summing to the identity,

$$
p_N(a)=\frac{\operatorname{Tr}(\Pi_a R_N)}{\operatorname{Tr}R_N}
$$

is nonnegative since the numerator is $\operatorname{Tr}(D_N\Pi_a D_N^\dagger)\ge0$. Summing over $a$ gives one. If only detected outcomes are listed and $\sum_a\Pi_a\le I$, add the residual effect $I-\sum_a\Pi_a$ or condition on detection by dividing by its **positive** total probability. A zero trace of $R_N$ supplies no distribution.

## 08.6 Three different pressure quantities

**A proposed coefficient.** Take $\varphi=(1+\sqrt5)/2$ and $\delta_0=(\sqrt5-2)/2=1/(2\varphi^3)$. For a [projector](BOOK_07_GRAVITY_LIMIT_AND_FINITE_GEOMETRY.md#0714-cosmology-and-the-archive-pressure) $\Pi$ on the scene,

$$
\mathsf P_{\rm arch}=-\frac{\delta_0^8}{30}\Pi,\qquad
\operatorname{Tr}\mathsf P_{\rm arch}=-\frac{\operatorname{rank}\Pi}{30}\delta_0^8 .
$$

The ordinary trace equals $-\delta_0^8$ on the rank-30 projector and $-\delta_0^8/10$ on the rank-three projector. A trace normalized by the ambient dimension divides these values by 33. The sign and power eight are choices in this proposal. Even an observed total $\rho+p$ would leave the ratio $w=p/\rho$ undetermined. The [positive splits](../03_FORMALIZATION/D0/Integration/V15/Feshbach.lean#L157-L167) $(3,1)$ and $(1,3)$ both give four but yield $1/3$ and $3$ respectively (`D0-P1-PHYSICAL-EOS`).

### 08.6.1 Relative and absolute changes

Take $A_0>0$ and the specific partition

$$
A_n=A_0\varphi^{-n},\quad B_n=A_0(1-\varphi^{-n}),\quad R_n=B_n/A_n=\varphi^n-1 .
$$

With $\Delta f_n=f_{n+1}-f_n$ the increments $\Delta B_n=A_0\varphi^{-n}(1-\varphi^{-1})$ are positive and decrease to zero. [The second difference](../03_FORMALIZATION/D0/Cosmology/ArchiveConvexity.lean#L22-L39) is $\Delta^2 R_n=\varphi^n(\varphi-1)^2>0$. A relative quantity can accelerate while the absolute amount saturates. [Multiplying by a fixed positive coefficient](../03_FORMALIZATION/D0/IM/ArchivePressureCoupling.lean#L26-L52) gives $\Delta(c_R\Delta R_n)>0$. [Changing the sign or adding an offset](../04_CERTIFICATES/vp_archive_pressure_coupling_from_relative_acceleration.py#L11-L28) tests which choices matter to that conclusion. The index $n$ still needs a physical clock.

[M1](BOOK_00_ENTRY_CONTRACT_AND_ADMISSIBILITY.md#two-uses-of-m1) requires the distinctions needed by the specified independent tests to remain readable. An implementation may discard redundant addresses. The increase of $B_n$ requires the chosen partition. Even if $\Lambda$ is nondecreasing in a growing archive size, one obtains nonnegative **increments**. On any finite interval replacing $\Lambda$ by $\Lambda-C$ preserves every increment and can make the mean negative. See [the pressure ratio](#what-fixes-a-pressure-ratio) for the role of that offset.

### 08.6.2 Logarithmic derivative of a loop

For $\kappa>0$, $V\ge0$, $0<z<1$ and multiplicity $d>0$, set $r=1-e^{-\kappa V}$, $h=1-zr$ and $L=-d\log h$. Here $z$ weights loops. It is separate from the observed redshift. Since $h=1-z+z e^{-\kappa V}>0$, differentiation at fixed $z$ gives

$$
L'=\frac{d z\kappa e^{-\kappa V}}{h}>0,\qquad
L''=-\frac{d z(1-z)\kappa^2 e^{-\kappa V}}{h^2}<0 .
$$

The limit as $V\to\infty$ is $-d\log(1-z)$ and $L'$ tends to zero. The [symbolic check](../04_CERTIFICATES/vp_logdet_second_response_and_stability.py#L17-L56) differentiates and takes both limits. Lean checks [positivity and the zero-coupling control](../03_FORMALIZATION/D0/IM/StrongLogdetPressure.lean#L25-L56) and [both signs](../03_FORMALIZATION/D0/IM/LogdetSecondResponse.lean#L25-L57) for the stated expressions. The calculation uses the same scalar dependence of each mode on $V$. For a differentiable finite matrix family the derivative of $-\log\det(I-zF)$ is $z\operatorname{Tr}[(I-zF)^{-1}F']$ on a regular log branch, by Jacobi's determinant identity. Its sign depends on $F'$.

At fixed inverse temperature $\beta>0$ and fixed $z$, let $\Delta(V)$ be self-adjoint on a nonempty finite space and take $\det(I-zF(V))>0$. Use the [partition convention](BOOK_07_GRAVITY_LIMIT_AND_FINITE_GEOMETRY.md#three-sums-that-must-be-distinguished)

$$
Z=\operatorname{Tr}(e^{-\beta\Delta(V)})\det(I-zF(V))^{-1},
\qquad \mathsf P_{\rm fb}=\beta^{-1}\partial_V\log Z .
$$

For smooth variations the trace cyclically combines all insertions of $\Delta'$ in the exponential series. Thus

$$
\mathsf P_{\rm fb}= -\frac{\operatorname{Tr}(e^{-\beta\Delta}\Delta')}{\operatorname{Tr}(e^{-\beta\Delta})}+\frac z\beta\operatorname{Tr}[(I-zF)^{-1}F'].
$$

Here $\beta^{-1}$ multiplies **both** logarithms. In [Book 03 §03.25](BOOK_03_FINITE_ACTION_OPERATORS_AND_SCENE_DYNAMICS.md#0325-cvft-master-bootstrap-action) the loop logarithm has coefficient one. For a single mode take $\Delta=3V/8$, $F=1-e^{-V}$, $z=1/2$, $\beta=2$. At $V=0$ the right derivative in this section is $-3/8+1/4=-1/8$. The other convention gives $-3/8+1/2=1/8$. Matching a physical stress therefore requires the operator family, units and coefficient as well as the loop sign.

## 08.7 Counting visible modes

For a profile $v$, let $s_i$ sum the entries in zone $i$. Each output of $Av$ in that zone equals $y_i=\sum_{j\ne i}s_j$. Conversely $s_i=(\sum_j y_j)/2-y_i$. Hence the three zone indicators span the range of $A$, and its kernel consists exactly of profiles summing to zero in each zone. The [dimension ratio](../03_FORMALIZATION/D0/Cosmology/DarkArchiveTransfer.lean#L20-L37) is $30/3=10$ and the equally weighted shares are $1/11$ and $10/11$ (`D0-DARK-RATIO-TRANSFER-OWNER-001`).

### 08.7.0 What weighting changes

With positive weights $a$ per active mode and $b$ per archive mode the active share is $3a/(3a+30b)$. Cross multiplication shows it is at most $1/11$ exactly when $a\le b$, with equality only at equal weights. Starting with equal weights, [doubling](../04_CERTIFICATES/vp_dark_archive_transfer_owner.py#L11-L23) $`a`$ or doubling $`b`$ gives $1/6$ or $1/21$, respectively. [Heat weights](#the-full-heat-average) vary with the eigenvalue. The dimensions alone give no cosmic mass fractions.

### 08.7.1 A conditional attenuation kernel

Write the scalar attenuation as $A(c)=1/(1+\delta_0/c)$ for $c>0$, distinct from the adjacency matrix. With the supplied $\lambda_{B,\rm act}=0.012763468417239953$ the [calculation](../04_CERTIFICATES/vp_boundary_dark_survey_driver_kernel.py#L6-L28) reports $\lambda_{B,\rm act}A(13)\simeq0.01264862475325325$ (`D0-COSMO-003`). For $\chi_B=-\log A(\varphi)>0$ the proposed $K_B(W)=\exp(-\chi_B W)$ decreases from 1 to $A(\varphi)\simeq0.9320107332894405$ over $0\le W\le1$. At $W=1/2$ its square equals $A(\varphi)$. The test uses these three points. A survey must still supply $W$, the source distribution and the detector response.

### 08.7a Local archive strain

Let $D=\operatorname{diag}(d_i)$ be the degree matrix, $L=D-A$ and $E(v)=v^\top L v$. For $Av=0$ the energy is $\sum_i d_i v_i^2$, positive unless $v=0$. Take $v=e_i-e_j$ at distinct sites in the same zone. [Every zone-constant probe](../03_FORMALIZATION/D0/Cosmology/DarkArchiveTransfer.lean#L87-L107) reads zero by dot product and a probe at $i$ reads one. The energy equals twice the zone degree, hence 48, 44 or 40 in the zones of size 9, 11 or 13. These graph measurements leave electromagnetic and metric couplings open (`D0-ARCHIVE-PHASON-METRIC-TRANSFER-OWNER-001`).

### 08.7b What must survive the first observation?

Zero and the same-zone difference above give identical $Av$ and different energies. [No subsequent processing](../03_FORMALIZATION/D0/Cosmology/DarkArchiveTransfer.lean#L109-L120) of $`Av`$ can recover $E$ on all profiles. Adding **linear** readings $Bv$ over $\mathbb Q$ works exactly when $`\ker A\cap\ker B=\{0\}`$. A nonzero joint null vector has positive energy, whereas injectivity permits recovery of $v$ itself. Thus $B$ must be injective on a 30-dimensional space. [Lean](../03_FORMALIZATION/D0/Cosmology/DarkArchiveTransfer.lean#L122-L144) allows any decoder (`D0-COSMOLOGY-INTERNAL-TRANSFER-COMPOSITION-001`).

The [finite check](../04_CERTIFICATES/vp_dark_archive_transfer_owner.py#L24-L45) reads all sites except the first in each zone. Recover the omitted entry by subtracting the other entries from $s_i$. These 30 additional coordinates suffice. Omit one more and a difference of two unread sites in that zone disappears. A nonlinear instrument that measures $E$ directly falls outside this bound. Reheating, pressure, branch choice, redshift and the cosmic microwave background (CMB) still need compatible physical maps.

## 08.8 Calibration

The [electron calibration](BOOK_03_FINITE_ACTION_OPERATORS_AND_SCENE_DYNAMICS.md#03191-from-the-electron-slot-to-si-units) gives $\Lambda_{\rm act}=38m_ec^2$ and $\ell_0=h/(38m_ec)\simeq6.38503\cdot10^{-14}$ m. Here $h$ is Planck's constant and $\ell_0$ a length. The local gravity fields of [§07.0](BOOK_07_GRAVITY_LIMIT_AND_FINITE_GEOMETRY.md#070-from-verification-to-the-field-equations) use the same symbols for the mesh and a variable scale. [Book 07 §07.7](BOOK_07_GRAVITY_LIMIT_AND_FINITE_GEOMETRY.md#077-a-depth-proposal-and-its-newton-comparison) follows the proposed depth to a length and a value of $G$. A cosmological fit cannot repair a discrepancy in that calibration. State the background expansion rate $H(z)$, sound horizon $r_d$ and matter density used in each external test.

## 08.9 A proposed scalar amplitude

With the [gap](#08122-the-two-roots) $\Delta\lambda=\sqrt{10}/20$, the proposed seed is $I_B=(\Delta\lambda)^2\delta_0^3/24=\delta_0^3/960$. The numerator $(1+\delta_0/4)I_B$ is about $1.76352\times10^{-6}$. The proposed normalization gives

$$
A_s=\frac{(1+\delta_0/4)I_B}{2\cdot33\cdot13}\simeq2.05538\times10^{-9}.
$$

The [numerical check](../04_CERTIFICATES/vp_final_survey_likelihood_and_baryon_form_factor_closure_20260522.py#L9-L38) takes $2\cdot33\cdot13=858$ from twice the number of vertices times the size of the largest zone (`D0-COSMO-002`). It checks a range for the amplitude and positivity and nonincrease of six supplied form-factor values. It evaluates no survey likelihood. The exponent $n_s=29/30$ and the equation-of-state parameters $w_0=-1$, $w_a=-\delta_0^8$ are assigned values. The [spectral test](#why-the-mode-list-leaves-the-tilt-open) explains why the tilt needs its own argument.

## 08.10 Coefficients and observables

A static coefficient is a function of a finite set of inputs. A dynamic prediction must specify how perturbations evolve, which modes the detector sees and how selection changes their weights. The equality of two constants is insufficient to transfer a prediction between operators.

## 08.11 The window and the derivative

For a differentiable function $D(u)$ of $u>0$, define $S_{DE}(u)=dD/d\log u=uD'(u)$. The particular $D$, its normalization and its relation to [the pressure](#086-three-different-pressure-quantities) are additional inputs. This definition alone gives no map from $u$ to observed redshift.

The [earlier proposal](https://github.com/gvakhrushev/d0_15/blob/5992a8cb3a75ca1789feede4f0875129675cc0a4/01_BOOKS/BOOK_08_COSMOLOGY_ARCHIVE_AND_SDE_TRANSFER.md#L1246-L1255) uses $F_N=P_N U_N^\dagger Q_N U_N P_N$ with $Q_N=I-P_N$ and an expression $F^{(2)}_N+\eta_N\partial_V F_N$. An application has to supply the first term on the same space and specify the deformation and units of $V$. The superscript $(2)$ in that proposal does not define an operator here. For a smooth deformation at fixed dimension, cyclicity gives

```math
\eta_N=\frac{\partial_V\operatorname{Tr}(F_N^2)}{\partial_V\operatorname{Tr} F_N}=\frac{2\operatorname{Tr}(F_N\,\partial_V F_N)}{\operatorname{Tr}(\partial_V F_N)},\qquad \operatorname{Tr}(\partial_V F_N)\ne0 .
```

For a finite change $H$ of $F_N$ the numerator of the difference ratio contains the additional term $\operatorname{Tr}(H^2)$. Fix the step before comparison.

At $F_N=\operatorname{diag}(1/4,3/4)$ the diagonal tangents $(1,0)$ and $(0,1)$ give $1/2$ and $3/2$. The tangent $(1,-1)$ makes the denominator zero with numerator $-1$. All three straight deformations stay within the positive contractions for step magnitude below $1/4$. Rescaling $V$ changes the correction through $\partial_V F_N$ even when $\eta_N$ stays fixed. [The derivative test](../04_CERTIFICATES/vp_sde_feedback_reduction.py#L10-L31) therefore needs more than the static spectrum.

The [Lean diagnosis](../03_FORMALIZATION/D0/Cosmology/SDEFeedbackReduction.lean#L19-L73) assumes seven flags, including failure of both proposed survey tests, a nonzero trace derivative and rejection of an arbitrary kernel (`D0-CVFT-NOGO-001`). It then follows the stipulated decision rule. A failed comparison alone cannot select this correction. See [the galaxy data](#0847-sparc-rotation-curves) and [the distance data](#0848-desi-baryon-acoustic-oscillations) for the different models actually tested.

## 08.12 From two eigenvalues to a BAO hypothesis

Given a positive reference expansion rate, write $H(z)=H_{\rm ref}(z)e^{\Theta(z)}$. The roots in the next sections are exact finite invariants. The [rule for using them](BOOK_02_MATHEMATICAL_PROOF_SPINE_AND_INVARIANT_CALCULUS.md#02162-s_de-finite-window-archive-transfer-shape) in $\Theta$ is a hypothesis for comparing baryon acoustic oscillation (BAO) distances. Use $z,s>-1$ and $\sigma>0$.

### 08.12.1 A log-Gaussian comparison

$$
\begin{aligned}G(z;s,\sigma)&=\exp\left[-\frac{(\log(1+z)-\log(1+s))^2}{2\sigma^2}\right],\\
\Theta(z)&=A_c G(z;z_c,\sigma_c)-A_r G(z;z_r,\sigma_r)-\theta_0 e^{-(z/\xi_5)^2}.
\end{aligned}
$$

Use $z_i=\varphi(\lambda_i-1)$, $\sigma_c=\delta_0$, $\sigma_r=\delta_0/\sqrt\varphi$, $A_c=\sigma_c/\sqrt5$ and $A_r=A_c(\lambda_r-1)$. The [implementation](../04_CERTIFICATES/vp_desi_bao_sde_real_data.py#L25-L48) sets $\xi_5=\varphi^{-5}$ and $\theta_0=A_cG(0;z_c,\sigma_c)-A_rG(0;z_r,\sigma_r)\simeq3.28814\cdot10^{-6}$. Thus $\Theta(0)=0$ (the quantity stored as `theta_origin`) and $H(0)=H_{\rm ref}(0)$. The [distance comparison](#0848-desi-baryon-acoustic-oscillations) keeps the background and this convention fixed.

The two centres are $z_c\simeq0.681100$ and $z_r\simeq0.936934$. Their ratio is $(20-\sqrt{10})/(20+\sqrt{10})\simeq0.726946$. The ratio $\lambda_c/\lambda_r=(60-\sqrt{10})/(60+\sqrt{10})\simeq0.899868$ instead compares [spectral scales](#08124-why-the-unnormalized-cubic-cannot-supply-the-same-operator). The translation by one matters even though the factor $\varphi$ cancels. Neither ratio locates the extrema of the sum of overlapping windows.

### 08.12.2 The two roots

For the [degree-normalized scene Laplacian](BOOK_02_MATHEMATICAL_PROOF_SPINE_AND_INVARIANT_CALCULUS.md#02184-the-zone-matrix-m-and-its-active-spectrum) restricted to the [active plane](#08125-exact-normalized-conjugacy), the characteristic **equation** is

$$
x^2-3x+\frac{359}{160}=0,\qquad
\lambda_c=\frac32-\frac{\sqrt{10}}{40},\qquad \lambda_r=\frac32+\frac{\sqrt{10}}{40}.
$$

Here 359 counts edges. The divisor $160=24\cdot22\cdot20/(2\cdot33)$ follows from the [zone degrees](#08126-reconstruction-from-top-hodge-data). Its factorization $2\cdot8\cdot10$ needs no additional physical interpretation. Both roots lie in $\mathbb Q(\sqrt{10})$. Writing $\sqrt{10}=a+b\sqrt5$ with rational $a,b$ would require $2ab=0$ and $a^2+5b^2=10$. Neither 10 nor 2 is a rational square, since an integer with a rational square root has an integer square root.

For zones of sizes $m,m+2,m+4$ with **positive integer** $m$, substitution in [§08.12.6](#08126-reconstruction-from-top-hodge-data) gives

$$
(\lambda_r-\lambda_c)^2=
9-4\frac{9m^2+36m+24}{4(m+1)(m+3)}
=\frac{3}{(m+1)(m+3)} .
$$

It is positive throughout this family, so its sign cannot encode two orientations. At $m=9$ it is $1/40$. At $m=5$ the gap is $1/4$ and at $m=29$ it is $\sqrt5/40$. See [the numerator identity and sign](../03_FORMALIZATION/D0/VNext2/WindowScaleDiscriminant.lean#L38-L78) and [the rational samples](../04_CERTIFICATES/vp_window_scale_discriminant_forced.py#L62-L91) under the historical label `D0-WINDOW-SCALE-DISCRIMINANT-FORCED-001`. The size progression is an input to this calculation.

A different, skew-coupled model
$`M(\eta)=\left(\begin{smallmatrix}\lambda_c&\eta\\-\eta&\lambda_r\end{smallmatrix}\right)`$
has characteristic equation $(x-3/2)^2=1/160-\eta^2$. For real $\eta$, coalescence occurs at $|\eta|=\sqrt{10}/40$. The matrix $M(\eta)-(3/2)I$ then has zero determinant and a nonzero entry, hence rank one. Reversing the lower off-diagonal sign would give $1/160+\eta^2$ and no real coalescence. In `D0-CVFT-F8` the [half-gap test](../04_CERTIFICATES/vp_sde_feedback_reduction.py#L10-L23) leaves the physical coupling open. This $\eta$ is independent of the derivative ratio $\eta_N$ in [§08.11](#0811-the-window-and-the-derivative) unless a map is supplied.

### 08.12.3 What a gap label would require

The [finite matrix check](../04_CERTIFICATES/vp_phason_flip_entropy_sde.py#L7-L30) verifies trace and determinant for `D0-QUASI008-PHASON-FLIP-ENTROPY-SDE-001`. In [Lean](../03_FORMALIZATION/D0/Cosmology/PhasonFlipEntropy.lean#L13-L73) the entropy proxy counts flips and the pressure proxy is the same count by definition. The identity $160\det(xI-T_2)=160x^2-480x+359$ is checked for rational $x$. The subsequent implication assumes a rational root. There is none. The real eigenvalues follow from the quadratic formula. An interpretation as relaxation rates needs an evolution law and a clock.

A $K_0$ label also needs an operator family over a specified hull, a persistent gap and a projection with a computed class or trace. The [finite ring test](BOOK_06_EVOLUTION_FORGETTING_AND_TIME.md#0631a-gap-labeled-rg-bands) concerns a different operator. `D0-SDE-K0-001` remains open.

### 08.12.4 Why the unnormalized cubic cannot supply the same operator

The matrices

```math
T_2=\begin{pmatrix}3/2&1/16\\1/10&3/2\end{pmatrix},\qquad
T_3=\begin{pmatrix}0&11&13\\9&0&13\\9&11&0\end{pmatrix}
```

have characteristic polynomials $P(x)/160$ and $Q(x)$ with $P(x)=160x^2-480x+359$ and $Q(x)=x^3-359x-2574$. The latter is the [adjacency calculation](BOOK_07_GRAVITY_LIMIT_AND_FINITE_GEOMETRY.md#where-359-is-reused). By Cayley–Hamilton, $P(T_2)=Q(T_3)=0$ on their respective spaces. Their exact Bézout identity is

$$
\begin{aligned}
&(-9017440 x^2+66066720 x+3455694001)P(x)\\
&\quad +(1442790400 x-14899046400)Q(x)
=39590739579959 .
\end{aligned}
$$

If $FT_2=T_3F$, multiply the identity at $T_2$ by $F$ on the left. The first term vanishes by $P(T_2)=0$ and the second by $FQ(T_2)=Q(T_3)F=0$. Thus $F=0$ over $\mathbb Q$. See [the general obstruction](../03_FORMALIZATION/D0/Synthesis/SDECubicSpectralDisjointness.lean#L121-L174) and [the two matrices](../03_FORMALIZATION/D0/Synthesis/SDECubicSpectralDisjointness.lean#L181-L230) in `D0-SDE-CUBIC-SPECTRAL-DISJOINTNESS-001`.

The [numerical comparison](../04_CERTIFICATES/vp_vacuum_cubic_window.py#L50-L100) in `D0-VACUUM-CUBIC-WINDOW-001` gives $0.80787$ from the absolute values of the two negative roots of $Q$, against $0.89987$ for the two roots of $P$. Applying $z=\varphi(\lambda-1)$ directly to either negative root gives $z<-1$, outside the log window. A comparison of two cosmological models needs an independently specified transfer for each, with uncertainties and a statistic. The script tests no survey. The obstruction above concerns an exact linear intertwiner.

### 08.12.5 Exact normalized conjugacy

Let $A_W=T_3$, $D_W=\operatorname{diag}(24,22,20)$ and $M=D_W^{-1}A_W$, distinct from the skew model $M(\eta)$. Write $C_{vi}=1$ when vertex $v$ belongs to zone $i$ and zero otherwise. Counting neighbours gives $AC=CA_W$ and $D_{\rm deg}C=CD_W$. Thus $D_{\rm deg}^{-1}AC=CM$. This fixes the [stochastic operator on zone values](../03_FORMALIZATION/D0/Synthesis/SceneNormalizedQuotientDescent.lean#L168-L236) because the columns of $C$ are independent (`D0-SCENE-NORMALIZED-QUOTIENT-DESCENT-001`). The two roots belong to $L=I-M$.

The unnormalized stationary row is $\pi=(9\cdot24,11\cdot22,13\cdot20)=(216,242,260)$. Its sum is $718$ and $\pi M=\pi$ by detailed balance, $\pi_i M_{ij}=n_i n_j=\pi_j M_{ji}$ for $i\ne j$ with zone sizes $n_i$. Thus $\ker\pi$ is invariant under $L$. Use the [rational maps](../03_FORMALIZATION/D0/Synthesis/PhasonActiveSceneConjugacy.lean#L38-L111)

```math
X=\begin{pmatrix}-132&55\\-24&-120\\132&66\end{pmatrix},
\qquad
Y=\begin{pmatrix}-31/7898&1/4308&175/47388
\\13/3949&-2/359&9/3949\end{pmatrix}.
```

Multiplication gives $LX=XT_2$, $YX=I_2$, $XT_2Y=L$ and $YLX=T_2$. Since $\pi X=0$ and $X$ has rank two, $\operatorname{im}X=\ker\pi$. The [projector](../03_FORMALIZATION/D0/Synthesis/PhasonActiveSceneConjugacy.lean#L114-L155) is

$$
XY=I-\frac1{718}\mathbf1\pi
=I-\frac{160M^2+160M+39I}{359}.
$$

For example, $(1,1,1)X=(-24,1)$, so imposing an unweighted zero sum would change the plane. $XY$ is orthogonal for the inner product weighted by $\pi$, since its kernel is the constant line. The active plane, its projector and the similarity class are intrinsic (`D0-PHASON-ACTIVE-SCENE-CONJUGACY-001`). [Replacing](../03_FORMALIZATION/D0/Synthesis/PhasonActiveSceneConjugacy.lean#L269-L317) $`X`$ by $`2X`$ and $Y$ by $Y/2$ leaves the projector unchanged. A general change of basis also conjugates $T_2$.

Lift back to the vertices. [Distinct degrees](../03_FORMALIZATION/D0/Synthesis/IntrinsicQuotientReconstruction.lean#L98-L209) identify the zones. Set $R=\operatorname{diag}(9,11,13)^{-1}C^\top$. Averaging within each zone gives $RC=I_3$ and $CR=P_{\rm Reynolds}$ (`D0-INTRINSIC-QUOTIENT-RECONSTRUCTION-001`). Since $D_{\rm deg}^{-1}A$ vanishes on $\ker R$, it equals $CMR$. The [three pairwise annihilating projectors](../03_FORMALIZATION/D0/Synthesis/AutomorphismHodgeSDEDecomposition.lean#L227-L329) $I-CR$, $C(I-XY)R$ and $CXYR$ have traces 30, 1 and 2. Hence

$$
I-D_{\rm deg}^{-1}A=I-CR+CXT_2YR
\ \sim\ I_{30}\oplus0\oplus T_2 .
$$

The symmetric normalization is similar via $D_{\rm deg}^{1/2}$. The normalized archive block is the identity. On the same within-zone differences the integer Laplacian $D_{\rm deg}-A$ has eigenvalues $24,22,20$ with multiplicities $8,10,12$. The two other nonconstant modes belong to the active plane. See [the factorization](../03_FORMALIZATION/D0/Synthesis/AutomorphismHodgeSDEDecomposition.lean#L481-L518) in `D0-AUTOMORPHISM-HODGE-SDE-DECOMPOSITION-001` and [the exact matrix replay](../04_CERTIFICATES/vp_logdet_window_scale_owner.py#L12-L48). Deriving these two modes from the [loop pressure](#0862-logarithmic-derivative-of-a-loop) remains open in `D0-PHASON-WZ-LOGDET-WINDOW-OWNER-001`. The [associated test](../04_CERTIFICATES/vp_phason_wz_logdet_window_owner.py#L8-L18) checks five samples of a *chosen* two-level heat sum and reports the missing map.

### 08.12.6 Reconstruction from top Hodge data

For $K(a,b,c)$ with positive integer parts, put $V=a+b+c$, $E=ab+ac+bc$, $T=abc$ and $d_a=b+c$, with cyclic definitions for $d_b,d_c$. Here $V$ counts vertices. In row $a$ the two off-diagonal entries of $L$ are $-b/d_a$ and $-c/d_a$, with the same rule in the other rows. The [normalized quotient](../03_FORMALIZATION/D0/Synthesis/TopHodgeNormalizedQuotientSpectrum.lean#L137-L175) satisfies

$$
\det(xI-L)=x(x^2-3x+\delta),\qquad
\delta=\frac{2VE}{VE-T},\qquad VE-T=d_a d_b d_c .
$$

Indeed $L\mathbf1=0$, $\operatorname{Tr}L=3$, and the sum of its principal two-by-two minors is $3-ab/(d_a d_b)-bc/(d_b d_c)-ca/(d_c d_a)=\delta$.

For the [Hodge Laplacian](BOOK_02_MATHEMATICAL_PROOF_SPINE_AND_INVARIANT_CALCULUS.md#finite-cochain-complex-and-hodge-laplacian) on triangles take unit weights and orient each triangle in zone order. Put $D=\dim C_2$, $H=\dim\ker\Delta_2$ and $M_2=\operatorname{Tr}(\Delta_2^2)$. There are $T$ triangles. Each row has a diagonal entry 3 and $V-3$ off-diagonal entries of magnitude one, one for each way to change a single vertex. By symmetry $M_2=D(9+V-3)$.

For each edge the boundary of a triangle array sums along the missing index, up to an overall sign. Thus $\ker\Delta_2=\ker\partial_2$ consists of arrays summing to zero along each of the three indices. Splitting each factor into constants and zero-sum vectors leaves exactly the tensor product of the three zero-sum spaces. This gives [dimension](../03_FORMALIZATION/D0/Synthesis/TopHodgeSpectralSceneReconstruction.lean#L79-L112) $`(a-1)(b-1)(c-1)`$. Expanding this product recovers

$$
T=D,\qquad V=M_2/D-6,\qquad E=T+V-1-H.
$$

For $(9,11,13)$ the triple $(D,H,M_2)=(1287,960,50193)$ gives $E=359$ and [constant coefficient](../03_FORMALIZATION/D0/Synthesis/TopHodgeNormalizedQuotientSpectrum.lean#L241-L300) $`359/160`$ (`D0-TOP-HODGE-NORMALIZED-QUOTIENT-SPECTRUM-001`). [Without the harmonic multiplicity](../03_FORMALIZATION/D0/Synthesis/TopHodgeNormalizedQuotientSpectrum.lean#L335-L354) $`H`$, $(2,6,6)$ and $(3,3,8)$ agree at $(D,M_2)=(72,1440)$ but have $H=25,28$ and coefficients $35/16,266/121$ respectively.

There is also a degree product. For $S=ad_a+bd_b+cd_c=2E$,

```math
K_{\rm high}=Vd_a^{a-1}d_b^{b-1}d_c^{c-1}
=\delta\,\frac{d_a^a d_b^b d_c^c}{S}.
```

For a triangle array, $\Delta_2$ adds the three operators that sum along one index and repeat that sum at every position of that index. A constant factor contributes its zone size and a zero-sum factor contributes zero. Thus the all-constant sector contributes the eigenvalue $V$, and variation in only the first factor gives $d_a$ with multiplicity $a-1$, with two cyclic counterparts. Their product is $K_{\rm high}$. In the [full product of positive eigenvalues](../03_FORMALIZATION/D0/Synthesis/TopHodgeKirchhoffStationaryBridge.lean#L87-L134) the sectors with two varying factors supply the remaining multiplier $a^{(b-1)(c-1)} b^{(a-1)(c-1)} c^{(a-1)(b-1)}$ (`D0-TOP-HODGE-KIRCHHOFF-STATIONARY-BRIDGE-001`). The normalized coefficient alone loses scale. Both $`(1,1,1)`$ and $`(2,2,2)`$ ([scale test](../03_FORMALIZATION/D0/Synthesis/TopHodgeKirchhoffStationaryBridge.lean#L365-L378)) give $\delta=9/4$ while $K_{\rm high}$ changes from 3 to 384.

Delete the first vertex of the first zone from the **integer** graph Laplacian, removing its row and column. The [determinant of this minor](../03_FORMALIZATION/D0/Synthesis/CompleteTripartiteMatrixTreeBridge.lean#L439-L463) equals $K_{\rm high}$ (`D0-COMPLETE-TRIPARTITE-LAPLACIAN-COFACTOR-BRIDGE-001`). Lean uses parameters $(a-1,b-1,c-1)$ and stops at the determinant. Counting spanning trees additionally invokes the matrix-tree theorem.

## 08.13 Expansion and the equation of state

[Convexity in the index](#0861-relative-and-absolute-changes) is [formalized](../03_FORMALIZATION/D0/Cosmology/ArchiveConvexity.lean#L22-L39) in `D0-PHASON-THAWING-001`. For $0\le n\le11$ the [finite check](../04_CERTIFICATES/vp_phason_thawing.py#L10-L28) compares second differences $\varphi^{n-2}$ and $-\varphi^{-n-4}$ in exact arithmetic. Neither sequence fixes a density as a function of the cosmological scale factor $a$.

For example, **assume** separate fluid conservation, $d\rho/d\log a=-3(\rho+p)$, with $a,\rho>0$ and units $c=1$. Then $`w=p/\rho=-1-\frac13\,d\log\rho/d\log a`$. Use the continuous extension $R(V)=e^{\kappa V}-1$ with $\kappa>0$. It agrees with $R_n$ at $\kappa V=n\log\varphi$. For $s=\log a$ put $\rho=\rho_0(1+R(V))$ with $\rho_0>0$. On $|s|<V_0$, choosing $V=V_0+s$ or $V=V_0-s$ gives $-1-\kappa/3$ or $-1+\kappa/3$. Even at fixed increasing $V$, choosing $\rho_0/(1+R(V))$ reverses the sign of the deviation. These are controls on the inference. They identify no particular physical fluid.

The joint interpretation of an inferred $H_0$ trend, late expansion and structure growth (`D0-H0-EVOLVING-W-001`) remains open. The [check](../04_CERTIFICATES/vp_h0_evolving_w.py#L5-L12) stops after the convexity test. $H(z)$ and an estimate of today's $H_0$ from a redshift subset are different quantities. State the fitted model and the other data sets when using [DESI DR2 constraints](https://arxiv.org/abs/2503.14738). The [distance comparison](#0848-desi-baryon-acoustic-oscillations) removes the common scale separately for each shape.

## 08.14 Matter and collapse

The [QCD scale](BOOK_04_SPECTRUM_MATTER_AND_FINITE_SELECTOR_THEORY.md#0412-qcd-runtime-and-confinement-grammar) supplies no conversion to a cosmological density. The [discrete self-similarity](BOOK_07_GRAVITY_LIMIT_AND_FINITE_GEOMETRY.md#0749-critical-collapse-and-discrete-self-similarity) and [capacity calculations](BOOK_07_GRAVITY_LIMIT_AND_FINITE_GEOMETRY.md#0750-capacity-rank-and-unitarity) require a collapse solution, an abundance model and an external clock before they can support a statement about primordial black holes.

## 08.15 Boundary conditions

A given covariance, heat trace and length calibration constrain the comparison. They leave the preparation, matter variation and boundary terms of the physical gravitational action to be justified. [Book 07 §07.34](BOOK_07_GRAVITY_LIMIT_AND_FINITE_GEOMETRY.md#0734-what-book-08-can-use) summarizes what cosmology may use.

## 08.16 Interpreting a failed comparison

A failed comparison constrains the whole tested combination of operator, transfer, calibration and data treatment. To attribute the failure to one link, hold the others fixed and exhibit the alternatives. A missing file prevents a replay. A missing map prevents a prediction even with complete files.

## 08.31.1 From a finite covariance to smooth geometry

The numbering retains historical cross-references. A finite covariance matrix and an irrational phase increment $\varphi^{-2}$ specify neither a smooth metric nor a cosmological likelihood. In [Book 07 §07.23](BOOK_07_GRAVITY_LIMIT_AND_FINITE_GEOMETRY.md#0723-return-windows-and-residue-counts), 44 and 710 are **numerators** in $44/7$ and $710/113$ and moduli for residue counts. The [irrational rotation](BOOK_07_GRAVITY_LIMIT_AND_FINITE_GEOMETRY.md#0725-irrational-rotation-and-finite-return) has no positive exact period. A [continuum interpretation](BOOK_07_GRAVITY_LIMIT_AND_FINITE_GEOMETRY.md#0726-graph-distance-signature-and-the-smooth-limit) needs a sequence of compatible coarse measurements and convergence in a specified norm.

## 08.32 Choosing a Laplacian

For example, the [unit cycle](BOOK_07_GRAVITY_LIMIT_AND_FINITE_GEOMETRY.md#0727-three-different-laplacians) on 33 sites has first trace 66. The integer scene Laplacian has trace 718 and its [degree normalization](#08125-exact-normalized-conjugacy) has trace 33. Their heat traces already have different slopes at zero, since $\partial_u\operatorname{Tr}(e^{-uL})|_{u=0}=-\operatorname{Tr}L$. Multiplying every edge weight of the cycle by two preserves translation invariance and doubles the slope in magnitude.

Two other operators indexed here act on matrices. For real skew matrices $D,A$, the [vector operator](../03_FORMALIZATION/D0/Matter/VectorOperatorOrigin.lean#L16-L56) $-[D,[D,A]]$ is skew. If its difference from a skew source $J$ pairs to zero with **all** skew tests in the Frobenius pairing, use the difference itself to get equality (`D0-OPERATOR-VECTOR-LAPLACIAN-ORIGIN-001`).

For symmetric $H$ with zero diagonal, let $S$ take the symmetric part and erase the diagonal. The [edge operator](../03_FORMALIZATION/D0/Geometry/EdgeStiffnessOrigin.lean#L14-L20) $E(H)$ is $S(HP+PH)/2$, with capacity choice $P=BB^\top$ (`D0-OPERATOR-EDGE-STIFFNESS-ORIGIN-001`). Against such $H$, $\operatorname{Tr}(H S(M))=\operatorname{Tr}(HM)$ because the diagonal and skew terms vanish in [the trace decomposition](../03_FORMALIZATION/D0/Matter/TraceDecompositionSigns.lean#L19-L110). The [earlier lemma](https://github.com/gvakhrushev/d0_15/blob/bd83e142ca3928c913b78b53a0de05d2f6215c72/03_FORMALIZATION/D0/Geometry/EdgeStiffnessOrigin.lean#L47-L74) takes this identity as an input and tests $\lVert S(HP+PH)\rVert_F^2$, four times the squared norm of the output. The [audit proof](https://github.com/gvakhrushev/d0_15/blob/bd83e142ca3928c913b78b53a0de05d2f6215c72/02_REGISTRY/audit_2026_12_29/inputs/TraceRepair.lean#L9-L43) moves $S$ across the trace pairing. The [identity](../03_FORMALIZATION/D0/Geometry/EdgeStiffnessOrigin.lean#L60-L101) holds for every $M$ exactly when $S(H)=H$. For such $H$ and $P=BB^\top$, [cyclicity](https://github.com/gvakhrushev/d0_15/blob/bd83e142ca3928c913b78b53a0de05d2f6215c72/02_REGISTRY/audit_2026_12_29/inputs/TraceRepair.lean#L45-L68) gives the energy $\operatorname{Tr}(H S(HP+PH)/2)=\lVert HB\rVert_F^2$. It vanishes exactly when $HB=0$. For a second symmetric matrix $K$ with zero diagonal, the [pairing](../03_FORMALIZATION/D0/Geometry/EdgeStiffnessOrigin.lean#L130-L172) is $\langle K,E(H)\rangle_F=\langle KB,HB\rangle_F$. For a symmetric load $T$ with zero diagonal, the [weak equation](../03_FORMALIZATION/D0/Geometry/EdgeStiffnessOrigin.lean#L185-L208) is equivalent to $E(H)=T$. A [solution exists](../03_FORMALIZATION/D0/Geometry/EdgeStiffnessOrigin.lean#L354-L409) exactly when every such $K$ with $KB=0$ is orthogonal to $T$.

The [two-site control](https://github.com/gvakhrushev/d0_15/blob/bd83e142ca3928c913b78b53a0de05d2f6215c72/03_FORMALIZATION/D0/Geometry/EdgeStiffnessOrigin.lean#L76-L84) uses $`H=P=\left(\begin{smallmatrix}0&1\\1&0\end{smallmatrix}\right)`$ and gives $HP+PH=2I$ (`D0-NO-GO-EDGE-STIFFNESS-SCALAR-LEAKAGE-001`). This $P$ has a negative eigenvalue. Keep the same $H$ and take instead $`B=\left(\begin{smallmatrix}1&0\\1&0\end{smallmatrix}\right)`$. Now $P=BB^\top$ is the all-ones matrix and $HP+PH=2P$ still has a nonzero diagonal. The projection therefore matters even for positive semidefinite capacity. Here $S(HP+PH)=2H$. The [earlier squared norm](../03_FORMALIZATION/D0/Geometry/EdgeStiffnessOrigin.lean#L565-L607) is $8$ and the energy is $2$. For a solvable load, a symmetric zero-diagonal probe $R$ gives the same $\langle R,H\rangle_F$ for all solutions exactly when $E(Y)=R$ [has a solution](../03_FORMALIZATION/D0/Geometry/EdgeStiffnessOrigin.lean#L439-L487) in the same space. Then the reading is $\langle Y,T\rangle_F$. Otherwise it ranges over all real values. On [three sites](../03_FORMALIZATION/D0/Geometry/EdgeStiffnessOrigin.lean#L633-L710), let $F_{ij}$ have ones at $(i,j)$ and $(j,i)$ and zeros elsewhere. With $B=\operatorname{diag}(1,0,0)$, the load $F_{01}/2$ has precisely the solutions $F_{01}+rF_{12}$ for $r\in\mathbb R$. The entry $H_{12}$ is free. The load $F_{12}$ has no solution.

## 08.33 Projection across scales

For an injective real lift $B$ into a Euclidean space the coarse quadratic form is $B^\top L_{n+1}B$ and the induced metric is $G=B^\top B$. The operator in this metric is $G^{-1}B^\top L_{n+1}B$. For the [simple cycle lift](BOOK_07_GRAVITY_LIMIT_AND_FINITE_GEOMETRY.md#0728-compatibility-of-quadratic-forms) repeating the first entry, $G=\operatorname{diag}(2,1,\ldots,1)$. From three to four sites the quadratic form stays $L_3$ while the induced operator halves its first row.

## 08.34 The seam commutator

For this lift from $N$ to $N+1$ sites the [difference of the two compositions](BOOK_07_GRAVITY_LIMIT_AND_FINITE_GEOMETRY.md#0729-the-seam-in-one-and-four-dimensions) $C=L_{N+1}B-BL_N$ is rectangular. For $N\ge3$ its rank is two and its squared Frobenius norm is four, even when the forms agree. For a single undirected edge at $N=2$ the values are one and two. Interpreting a norm as a curvature density needs a map to fields and a scale.

## 08.35 Variations

At fixed $B$ and $L_{N+1}$, varying $L_N$ by $\epsilon D$ gives [derivative](BOOK_07_GRAVITY_LIMIT_AND_FINITE_GEOMETRY.md#0730-variation-of-one-seam-and-of-the-total-action) $-2\langle C,BD\rangle$ for $`\|C\|_{\rm F}^2`$. A [symmetric test](BOOK_07_GRAVITY_LIMIT_AND_FINITE_GEOMETRY.md#0731-which-stress-is-visible-to-a-variation) cannot distinguish stress representatives differing by a skew matrix. The variation of the full action must include every term and the independent internal variables.

## 08.36 The Poisson compatibility condition

On the connected undirected cycle with unit weights, $\ker L$ consists of constants since the energy sums squared differences. Symmetry gives $\operatorname{im}L=(\ker L)^\perp$. Hence $Lu=f$ has a solution exactly when $\sum_i f_i=0$. A zero-mean gauge then selects one solution. A point pair with opposite strengths is admissible. For $f=e_0$ [stationarity at fixed mean](BOOK_07_GRAVITY_LIMIT_AND_FINITE_GEOMETRY.md#0732-the-missing-mode-in-the-poisson-equation) gives $Lu=e_0-\mathbf1/N$. Solving for an isolated charge requires changing the source or the boundary.

## 08.37 Results available for a transfer

| Result | Hypotheses and conclusion |
|---|---|
| [Homogeneous fixed point](../03_FORMALIZATION/D0/Cosmology/ArchiveHomogeneousState.lean#L17-L39) | On $N>0$ sites a map preserving mass and homogeneity fixes every homogeneous input since its value must be mass divided by $N$. The identity map obeys both assumptions without homogenizing an inhomogeneous input (`D0-COSMO-HOMOGENEOUS-FIXED-POINT-001`). |
| [Zero-mean mode](../03_FORMALIZATION/D0/Cosmology/ZeroMeanModes.lean#L11-L46) | A nonzero finite real vector with zero sum has **both** signs. Its time dependence is unspecified. See [the density test](#08514-local-pressure-capacity-and-density). |
| [Transient acceleration](../03_FORMALIZATION/D0/Cosmology/TransientAcceleration.lean#L12-L81) | With $v<0$, $\lambda>1$ and $c+v\lambda>0$, all three $d_j=c+v\lambda^j$ for $j=-1,0,1$ are positive. The second difference of $1/d_j$ is $(-v)(c-v)(\lambda-1)^2/(\lambda d_{-1}d_0d_1)>0$. No expansion history follows from these three samples. |
| [Normalized update](../03_FORMALIZATION/D0/Cosmology/ConcreteEntropyArchiveFlow.lean#L12-L73) | On $N>0$ sites fix $\rho_i>0$, $M=\sum_i\rho_i$ and $\bar\rho=M/N$. For scores $s_i=\eta G(\rho-\bar\rho\mathbf1)_i$ put $Z=\sum_i\rho_i e^{s_i}$ and $x_i=M\rho_i e^{s_i}/Z$. This preserves mass and positivity. Two outputs coincide iff the scores differ by one common constant. [Retaining](../03_FORMALIZATION/D0/Cosmology/ConcreteEntropyArchiveFlow.lean#L76-L103) $`Z`$ then fixes each $s_i=\log(x_i Z/(M\rho_i))$. A homogeneous input is fixed if $G(0)=0$ (`D0-COSMO-CONCRETE-FLOW-001`). |
| [Nearest density](../03_FORMALIZATION/D0/Cosmology/FloorMassProjection.lean#L18-L59) | On $N>0$ sites prescribe mass $M$ and floor $b$. The [equation](../03_FORMALIZATION/D0/Probability/ArchiveFloorWaterFilling.lean#L29-L82) $\sum_i\max(\rho_i-\nu,b)=M$ has a solution iff $M\ge Nb$. The shifted and clipped vector uniquely minimizes squared distance to $\rho$ and fixes every feasible input (`D0-COSMO-FLOOR-PROJECTION-001`, `D0-COSMO-WATER-FILLING-001`). At $M=Nb$ every $\nu\ge\max_i\rho_i-b$ gives the same vector. Below threshold the code's constant fallback violates the floor. |
| [Spectral moments](../03_FORMALIZATION/D0/Geometry/SpectralActionLadder.lean#L16-L41) | For [the weighted operator](../03_FORMALIZATION/D0/Geometry/ConformalLaplacianTrace.lean#L14-L37) $A_{ij}=L_{ij}/\sqrt{\rho_i\rho_j}$ with $\rho_i>0$, $\operatorname{Tr}A=\sum_i L_{ii}/\rho_i$. For real symmetric $L$, $\operatorname{Tr}(A^2)=\sum_i A_{ii}^2+2\sum_{i<j} A_{ij}^2$. On $N>0$ sites with $\rho_i\ge\rho_{\min}>0$ and entries of $L$ bounded in magnitude by $B$, [the $`k`$th trace](../03_FORMALIZATION/D0/Geometry/SpectralActionLadder.lean#L136-L150) is bounded in magnitude by $N^{k+1}(B/\rho_{\min})^k$ for $k\ge3$. |

Recovering the scores at one input leaves the rule undetermined. For example $(\eta,G)$ and $(2\eta,G/2)$ give the same scores. The normalized update assumes an exponential law. The projection assumes squared distance. Neither supplies a geometric time profile or a uniform limit as $N$ grows.

## 08.38 What the executable examples test

* The [three-cycle calculation](../04_CERTIFICATES/vp_cosmology_entropy_flow_likelihood.py#L13-L60) is **synthetic**. For $\rho=(1.1,0.9,1)$ and $\eta=1$ it applies the pseudoinverse $L/9$ of $L=3I-\mathbf1\mathbf1^\top$ to the centred density. The result after normalization is approximately $(1.134343,0.868243,0.997414)$. The code checks the floor on this output. It does not apply the floor projection. It tries five calibration triples against $(1.5,1.2,1.35)$ with covariance $0.1I$ and rejects extra keys for six internal fields. In the [score model](#0831-what-the-formal-split-establishes), $(z_{\rm pivot},\gamma,A_{\rm amp})=(1,0.2,1)$ and $(0.5,0.1,2)$ give identical predictions for every shape. Accepting the three inputs cannot establish separate estimates of all three.
* For $\rho=(1,5/4,3/2)$ on the same cycle, the [trace calculation](../04_CERTIFICATES/vp_spectral_action_eh_coefficient.py#L66-L123) gives $\operatorname{Tr}A=74/15$, $\sum_{i<j}A_{ij}^2=2$ and $\operatorname{Tr}(A^2)=2776/225$. The last quantity is called `a2_proxy` here. The [expansion test](../04_CERTIFICATES/vp_spectral_action_expansion_stability.py#L28-L86) fits a different finite heat curve at side 128 and checks seam and field variations at [level](../04_CERTIFICATES/vp_archive_seam_curvature_action.py#L29-L41) $`n=13`$, with 15 and 16 sites. See [§07.6](BOOK_07_GRAVITY_LIMIT_AND_FINITE_GEOMETRY.md#076-geometric-heat-trace-and-einstein-interface) and [the conserved matrix](BOOK_07_GRAVITY_LIMIT_AND_FINITE_GEOMETRY.md#the-edge-derivative-and-the-conserved-matrix) before interpreting either calculation as gravity.
* The [legacy file test](../04_CERTIFICATES/vp_v1133_bao_sde_reproducible_passport.py#L7-L34) looks for a separate v11.33 bundle. With no bundle manifest it prints `SKIP_V11_33_BAO_SDE_EXTERNAL_DATA_REQUIRED` even when the [current DR2 inputs](#0848-desi-baryon-acoustic-oscillations) are available. With the manifest it checks filenames, hashes and dimensions. It computes no likelihood. `D0-COSMO-004` and `D0-COSMO-005` are [historical labels](../02_REGISTRY/aliases.csv).

## 08.39 SI calibration

The [calibration interface](../03_FORMALIZATION/D0/Bridge/SICalibrationBoundary.lean#L18-L56) maps $(a_0,a_2)$ to $(c_0a_0,c_2a_2)$ and retains the original pair. The [numerical check](../04_CERTIFICATES/vp_si_calibration_boundary.py#L65-L73) changes the multipliers from $(1,1)$ to $(5/2,1/8)$, giving $(37/3,347/225)$ on the preceding example (`D0-BRIDGE-SI-CALIBRATION-BOUNDARY-001`).

The [original SI readout](https://github.com/gvakhrushev/d0_15/blob/bd83e142ca3928c913b78b53a0de05d2f6215c72/03_FORMALIZATION/D0/Bridge/SICalibrationClosure.lean#L5-L62) adds the scaled terms and copies $H_0,G_N,\Lambda$ from the calibration (`D0-BRIDGE-SI-CALIBRATION-CLOSURE-001`). `CoreProducesSIConstants` was defined as false. The field `units_declared` held a proposition with no proof required. With this field set to `True`, [two calibrations](https://github.com/gvakhrushev/d0_15/blob/bd83e142ca3928c913b78b53a0de05d2f6215c72/02_REGISTRY/audit_2026_12_29/inputs/InterfaceControl.lean#L11-L38) give $(1,1,1)$ and $(2,2,2)$ for the same core and coefficients. The [revised test](https://github.com/gvakhrushev/d0_15/blob/2819a8bf7a25a041824e70d61b8855458182a49c/03_FORMALIZATION/D0/Bridge/SICalibrationClosure.lean#L64-L124) fixes the core, both coefficients, both terms, their sum and one proved declaration of units. Every positive triple remains possible, so a single function of that record cannot recover the constants. Even with a fixed interpretation package and two values supplied, the [third can vary](https://github.com/gvakhrushev/d0_15/blob/2819a8bf7a25a041824e70d61b8855458182a49c/03_FORMALIZATION/D0/Bridge/InterpretationSpine.lean#L301-L344). State the units and their source in the [comparison](#0840-the-observing-protocol).

## 08.40 The observing protocol

Declare the time, frequency or distance coordinate on which an instrument reports. If a latent quantity is measured indirectly, specify the response and its uncertainty. State which parameters were estimated using the test rows, which were calibrated elsewhere and which were fixed before data access. Compare all models on the same selection with the same covariance and report the baseline.

## 08.41 Reproduction

Start at the repository root with the [certificate dependencies](../requirements.txt). Run each command with the indicated inputs. Check the file hashes, row count and reported decision as well as the exit code. Successful arithmetic can coexist with a failed model criterion or a missing physical comparison. The [superseded outputs](../90_ARCHIVE/withdrawn_comparisons_2026_12_21/README.md) preserve the previous comparisons and their replacements.

## 08.42 Global pressure and local propagation

The [scalar loop signs](#0862-logarithmic-derivative-of-a-loop) concern derivatives in a specified family. The proposed [propagation law](../03_FORMALIZATION/D0/Matter/NeutrinoPhasonWaves.lean#L85-L118) uses proxies $x,z$ and $u=x/\varphi^2$. With $g=(1+100|u-\operatorname{round}(u)|)^{-1}$ the damping is $D=(1+z)^{-\delta_0^2 g}$. Integer and half-integer $u$ attain $g=1$ and $g=1/51$ respectively. Thus for $z\ge0$,

$$
(1+z)^{-\delta_0^2}\le D\le(1+z)^{-\delta_0^2/51}.
$$

At zero depth $D=1$ and at positive depth $0<D<1$. The determinant sign does not select this law or supply the [detector response](#0845-icecube).

## 08.43 Matter comparisons

The [charged-lepton masses](BOOK_04_SPECTRUM_MATTER_AND_FINITE_SELECTOR_THEORY.md#048-charged-leptons-as-a-concrete-finite-variational-selector-family) and [nuclear short-range correlations](BOOK_04_SPECTRUM_MATTER_AND_FINITE_SELECTOR_THEORY.md#04v-nuclear-shell-contact-src-operator) have their own measured quantities and data releases. They do not constrain the normalization of a primordial spectrum without a separate transfer.

## 08.44 Local strain and lensing

[Book 07 §07.42](BOOK_07_GRAVITY_LIMIT_AND_FINITE_GEOMETRY.md#0742-a-model-with-an-invisible-archive-coordinate) gives a model in which one coordinate is invisible to an assigned projection while its norm enters a positive quadratic form. This does not predict a galactic velocity, lensing shear or a common origin for local strain and accelerated expansion.

## 08.45 IceCube

For nonnegative incident intensities $w_i$, detector responses $R_{bi}$ and depths $z_i$, [damping](#0842-global-pressure-and-local-propagation) changes the expected signal $\sum_i R_{bi}w_i$ to $\sum_i R_{bi}D_iw_i$. Row $b$ decreases strictly if it has at least one term with $R_{bi}w_i>0$ and $z_i>0$. If the incident spectrum is free, the **same** replacement $w_i\mapsto w_i/D_i$ restores every row, since $D_i>0$. For a constrained spectrum check whether this replacement is admissible ([proof](../03_FORMALIZATION/D0/Passport/IceCubePhasonDecoherence.lean#L27-L64), `D0-ICECUBE-001`). This is a separate question from the [mass assignment](BOOK_04_SPECTRUM_MATTER_AND_FINITE_SELECTOR_THEORY.md#0492-distinct-inputs-to-the-comparison).

The [12-year HESE release, V2](https://datasetcatalog.nlm.nih.gov/dataset?q=0000113453) reports visible energy. [The replay](../05_EXPERIMENTS/IceCube/README_DATA_REQUIREMENTS.md) reads the numerical `energy` column $x$ in the [pinned table](../05_EXPERIMENTS/IceCube/icecube_manifest.json) without conversion, with $u=x/\varphi^2$ and $z=x/10^6$. This sets a numerical phase scale and supplies no independent source distance. The 109 showers and 55 tracks refer to reconstruction methods.

[Bin the sample](../04_CERTIFICATES/vp_icecube_hese_baseline_comparison.py#L17-L48) between $x_{\min}=19719.76$ (event 8) and $x_{\max}=4802843$ (event 135) with internal cuts $x_{\min}(x_{\max}/x_{\min})^{j/3}$ for $j=1,2$. Count both endpoints, assigning equality at a cut to the higher bin. The counts are 127, 33 and 4. The previous rounding of the lower endpoint lost event 8. A geometric extrapolation from the first two bins gives $33^2/127\simeq8.57480$. The [damped value](../05_EXPERIMENTS/IceCube/icecube_hese_baseline_summary.json) $8.56911$ uses the mean factor $0.99933634$ **estimated on the same four events** 14, 20, 35 and 135.

As a check of units, divide $x$ by 1000 only in the phase while keeping the sample and $z$ fixed. The high-bin mean changes to $0.99915286$. Changing units requires transforming the phase scale too. The [baseline protocol](../05_EXPERIMENTS/IceCube/icecube_baseline_protocol.md#L14-L40) still requires an independent flux and exposure comparison. A successful `--check` verifies the arithmetic while `D0-PASSPORT-ICECUBE-HESE-001` reports `SKIP_NEUTRINO_PHASON_DECOHERENCE_BASELINE_REQUIRED`.

## 08.46 Cosmic microwave background

A prediction needs an initial covariance, an evolution law and a map to multipoles. The proposed two-mode spectrum has [no established $`K_0`$ labels](#08123-what-a-gap-label-would-require). Check the choices of [scale](#a-scale-choice-and-a-transfer-obstruction) and [smoothing](#why-the-mode-list-leaves-the-tilt-open) before fitting a tilt. A later comparison needs a fixed map release, sky mask, foreground treatment, multipole range, covariance and statistic. There is no CMB likelihood result here.

## 08.47 SPARC rotation curves

The [mass models](../05_EXPERIMENTS/SPARC/sparc_manifest.json) give 3,391 measurements in 175 galaxies. Requiring five points leaves 3,375 rows in 171 galaxies. Take unit disk and bulge mass-to-light ratios in solar units at $`3.6\,\mu{\rm m}`$. For gas, disk and bulge take $v_{ij}$ in km/s and the radius $r_i$ in kpc. In increasing radius order use the [signed convention of Eq. 2](https://arxiv.org/pdf/1606.09251#page=5) with

$$
b_i=\frac{\sum_j v_{ij}|v_{ij}|}{r_i},\qquad y_i=\max\left(\frac{v_{{\rm obs},i}^2}{r_i}-b_i,0\right).
$$

This retains 361 negative gas contributions. Both negative totals occur in UGC01281. At $r=0.08$, $b=(-5.85^2+1.50^2)/0.08=-399.65625$. At $r=0.23$ the disk term uses $3.55$ and $b=-94$. The [radial model](../04_CERTIFICATES/vp_sparc_hull_boundary_response_kernel.py#L48-L91) sums positive increments, starting each galaxy with $x_0=b_0=r_0=0$,

$$
x_i=e^{-(r_i-r_{i-1})\varphi/r_{\max}}x_{i-1}+\max(b_i-b_{i-1},0).
$$

Eight galaxies have $y$ identically zero. These rows enter the global fit but supply no within-curve correlation. Of the 163 defined Pearson correlations, 66 are positive with median $-0.310425$. The [original SPARC criteria](../90_ARCHIVE/withdrawn_comparisons_2026_12_21/README.md#model-sources) (lines 119–158 of the linked SPARC script) require a positive median and a positive majority.

The [replay](../05_EXPERIMENTS/SPARC/README.md) fits $\gamma=(x^\top y)/(x^\top x)\simeq0.012512$ using **all** retained rows with equal weights. The RMS error relative to $y$ goes from $10727.96$ at zero to $10698.69$ at $\gamma x$, in $(\mathrm{km/s})^2/\mathrm{kpc}$. This is a $`0.273\%`$ reduction. The second criterion requires an RMS ratio strictly below 0.98. [Squaring every component](../05_EXPERIMENTS/SPARC/sparc_radial_comparison.json) also fails both tests. As an additional sensitivity check, estimating $\gamma$ without each galaxy in turn and pooling only its omitted residuals gives $10713.90$ in the signed case, a $`0.131\%`$ reduction.

For the commands and independent sum see [the replay notes](../02_REGISTRY/research/sources/d0_books_maintenance/REVIEW_RU.md#повтор-hese-sparc-и-desi-dr2). Neither score uses observational uncertainties. A physical transfer from a hull boundary to velocities or lensing remains open (`D0-PASSPORT-SPARC-001`).

The [seven-flag classifier](#0811-the-window-and-the-derivative) takes two survey failures as inputs. The radial model fails, but the [distance comparison](#0848-desi-baryon-acoustic-oscillations) below supplies no corresponding rejection of the two windows. These observations cannot select a unique feedback correction.

## 08.48 DESI baryon acoustic oscillations

The [old three-row diagnostic](../90_ARCHIVE/withdrawn_comparisons_2026_12_21/DESI/desi_bao_sde_real_data_summary.md) used [the observations themselves](https://github.com/gvakhrushev/d0_15/blob/5992a8cb3a75ca1789feede4f0875129675cc0a4/04_CERTIFICATES/vp_desi_bao_sde_real_data.py#L105-L117) as its reference. Its reference residual was therefore identically zero. Its rejection is withdrawn. The [current replay](../05_EXPERIMENTS/DESI/desi_bao_sde_real_data_summary.md) uses the [DR2 release](https://data.desi.lbl.gov/public/papers/y3/bao-cosmo-params/README.html#bao-likelihoods). The [manifest](../05_EXPERIMENTS/DESI/phi_step_h_desi_dr2_manifest.json) pins both the mean vector and covariance $C$ by SHA-256. Check the [order](../04_CERTIFICATES/vp_desi_bao_sde_real_data.py#L29-L33) of all 13 dimensionless distances in units of the sound horizon at the drag epoch $r_d$. One $D_V$ at $z=0.295$ precedes five pairs $(D_M,D_H)$ at $0.510,0.706,0.934,1.321,1.484$. At $2.33$ the final pair is **reversed**.

The [historical D0-COSMO-004 matter fraction](../90_ARCHIVE/withdrawn_comparisons_2026_12_21/README.md#model-sources) $\Omega_m=0.31559480312316$ is fixed in this calculation. Neglect radiation and curvature, with $H_{\rm ref}(z)/H_0=\sqrt{1+\Omega_m[(1+z)^3-1]}$. For each [specified correction](#08121-a-log-gaussian-comparison) form

```math
g_H=\frac{H_0 e^{-\Theta(z)}}{H_{\rm ref}(z)},\qquad
g_M=\int_0^z g_H(t)\,dt,\qquad g_V=(z g_M^2 g_H)^{1/3}.
```

Use $\Theta=0$ for the flat reference. The controls shift both centres by $\pm\varphi\sqrt{10}/40$ in redshift, recomputing $\theta_0$ while retaining both amplitudes and widths. Stack $g$ in data order. For data $y$ minimize $(y-ag)^\top C^{-1}(y-ag)$, with $a=c/(H_0 r_d)$, using consistent length units and $c$ in the same velocity units as $H_0$ times length. The [weighted projection](../04_CERTIFICATES/vp_desi_bao_sde_real_data.py#L51-L85) gives

$$
\hat a=\frac{g^\top C^{-1}y}{g^\top C^{-1}g}>0
$$

for each of these shapes. Despite the shared manifest's `no_refit` field, the calculation estimates **one scale for each shape on the same 13 rows**. It cannot separate $H_0$ and $r_d$.

| Shape | Fitted scale $\hat a$ | $\chi^2$ for 12 residual degrees of freedom |
|---|---:|---:|
| Flat reference | 29.933961 | 14.413197 |
| Log-Gaussian pair | 30.236240 | 4.254112 |
| Both centres down by one half-gap in $\lambda$ | 30.226024 | 9.806712 |
| Both centres up by one half-gap in $\lambda$ | 30.243425 | 10.560010 |

The [stored scores](../05_EXPERIMENTS/DESI/desi_bao_sde_real_data_summary.json) give upper-tail probabilities 0.2751 and 0.9784 for the first two rows, conditional on the fixed shapes and a Gaussian model. The difference $-10.159085$ compares non-nested shapes chosen retrospectively. It has no assigned discovery significance.

A [sensitivity test](https://github.com/gvakhrushev/d0_15/blob/7d529b70bf5b4827c243f81144e829e5815d850c/02_REGISTRY/audit_2026_12_29/inputs/bao_control.py#L35-L77) refits on six of the seven redshift groups and scores the omitted group using its covariance block. Cross-group covariances vanish in the supplied matrix. With fixed $\Omega_m$ the seven held-out scores sum to 17.291 for the reference and 5.044 for the pair. If each model also fits $\Omega_m$ in $[0.05,0.65]$ on each training set, these sums become 12.967 and 5.856. [Six groups favour the pair](https://github.com/gvakhrushev/d0_15/blob/7d529b70bf5b4827c243f81144e829e5815d850c/02_REGISTRY/audit_2026_12_29/inputs/bao.json#L203-L230). The exception is $z=0.295$. At $z=0.706$ the gain is 5.055 of the total 7.111 with the fitted background. Subtraction leaves 2.056 because this group still enters the other training sets. [Removing it and repeating all six fits per model](../05_EXPERIMENTS/DESI/bao_validation/README.md#почему-недостаточно-вычесть-одну-ошибку) leaves a gain of 0.468, with three wins for each model. The training sets overlap. Both the choice of models and the choice of group to remove used this release.

For `D0-PASSPORT-DESI-BAO-001`, see the [scope of the numerical check](../04_CERTIFICATES/vp_desi_bao_sde_failure_diagnostics.py#L17-L43) and the [release contract](../05_EXPERIMENTS/BAO_SDE_REPRODUCIBILITY_CONTRACT/D0_V11_34_BAO_SDE_REPRODUCIBILITY_CONTRACT.md). Physical validation of the map remains open. The [step test](#08511-two-tests-of-the-redshift-proposal) makes a different prediction on six radial distances from this same vector.

## 08.49 Rank, heat and the CMB proxy

If $V_N=\operatorname{rank}P_N$, a change of rank is an integer. To subtract $F_{N+1}$ and $F_N$, first transport them to one space. The difference quotient needs division by $\Delta V_N$ unless the step is one. A constant rank gives no such quotient. For a smooth interpolation avoiding poles with a continuous log branch, the finite change of $-\log\det(I-zF)$ is the integral of the [derivative](#0862-logarithmic-derivative-of-a-loop). For example, if $z=1/2$ and one eigenvalue moves from 0 to $1/2$, its contribution changes by $\log(4/3)$. The derivative at zero times the step gives only $1/4$.

### Two graphs

Compare 33 isolated vertices with $K(9,11,13)$. [Counting components](../04_CERTIFICATES/vp_connectivity_threshold_owner.py#L15-L45) gives 33 and 1. Isolating one vertex in the second graph gives two. The graph Laplacian has a constant null vector per component, by the same energy test as in [§08.36](#0836-the-poisson-compatibility-condition). Disconnected stages still have well-defined projectors and ranks. Diffusion under this Laplacian cannot transfer a signal between components because every power is block diagonal.

The [formal transition](../03_FORMALIZATION/D0/Cosmology/ReheatingPercolationOwner.lean#L39-L63) takes the two connectivity flags as assumptions or assigns them directly (`D0-COSMOLOGY-CONNECTIVITY-THRESHOLD-OWNER-001`, `D0-REHEATING-PERCOLATION-OWNER-001`). The comparison supplies no transition rate or cosmological onset and excludes no spacetime singularity. A physical energy balance and clock [remain open](../04_CERTIFICATES/vp_inflationless_early_universe_owner.py#L2-L10) (`D0-INFLATIONLESS-EARLY-UNIVERSE-OWNER-001`).

### The full heat average

Use the [integer graph Laplacian](BOOK_07_GRAVITY_LIMIT_AND_FINITE_GEOMETRY.md#0741-from-heat-traces-to-a-finite-response). The [diagonal example](../03_FORMALIZATION/D0/Geometry/ArchiveLaplacianProperties.lean#L14-L50) `D0-ARCHIVE-LAPLACIAN-001` and the [normalized operator](#08125-exact-normalized-conjugacy) have other spectra. A [full eigenbasis](../04_CERTIFICATES/vp_reheating_heat_trace_jump.py#L17-L54) consists of the constant vector, within-zone differences and two independent zone-constant vectors of total vertex sum zero. The latter have eigenvalue 33. [Lean compares the supplied lists](../03_FORMALIZATION/D0/Cosmology/ReheatingHeatTraceJump.lean#L114-L126) (`D0-REHEATING-HEAT-TRACE-JUMP-001`). The zero multiplicity drops from 33 to 1 while total multiplicity stays 33. For the connected graph, with dimensionless heat parameter $u\ge0$,

$$
H(u)=1+12e^{-20u}+10e^{-22u}+8e^{-24u}+2e^{-33u},\qquad
E(u)=-\partial_u\log H(u).
$$

With probabilities $p_\lambda=m_\lambda e^{-u\lambda}/H$, $E=\sum_\lambda p_\lambda\lambda$ is the mean eigenvalue. Since $`p'_\lambda=p_\lambda(E-\lambda)`$, $E'=-\operatorname{Var}_u(\lambda)$. The variance is positive at finite $u$ because at least two distinct levels retain positive weight. Thus $E$ decreases strictly from $718/33$ toward zero. For the edgeless graph $H=33$ and $E=0$. Relating $u$ to a [clock](BOOK_06_EVOLUTION_FORGETTING_AND_TIME.md#0611-heat-trace-operator-and-the-ut-bridge) is an extra step.

[HeatTraceEnergyFunctional](../03_FORMALIZATION/D0/Cosmology/HeatTraceEnergyFunctional.lean#L38-L65) defines the ratio and evaluates it at the all-one and all-zero weight vectors for the positive modes. The constant mode keeps weight one. [ReheatingEnergyBudgetOwner](../03_FORMALIZATION/D0/Cosmology/ReheatingEnergyBudgetOwner.lean#L31-L66) gives $0<E<33$ for arbitrary positive weights on the four positive levels. See `D0-REHEATING-HEATTRACE-ENERGY-FUNCTIONAL-001` and `D0-REHEATING-ENERGY-BUDGET-OWNER-001`. The [shared check](../04_CERTIFICATES/vp_reheating_energy_budget_owner.py#L23-L52) tests centred differences of $\log H$ and $E$ at $u=0.1$ with step $10^{-6}$.

The [threshold calculation](../03_FORMALIZATION/D0/Cosmology/InflationlessThresholdEnergyOwner.lean#L19-L41) uses no inflaton parameter (`D0-INFLATIONLESS-THRESHOLD-ENERGY-OWNER-001`). The theorem registered under `D0-REHEATING-NO-INFLATON-NOGO-001` evaluates $718/33$. It establishes no physical exclusion of an inflaton.

### What changes when the zero mode is removed

Restricting to positive modes replaces $H$ by $H-1$. Thus

$$
\rho_\varphi=-\partial_u\log(H-1),\qquad
E=(1-1/H)\rho_\varphi,\qquad \rho_\varphi(0)=718/32 .
$$

This [choice of weights](../03_FORMALIZATION/D0/Cosmology/PhasonInitialCovariance.lean#L20-L38) gives a [normalized mean](../03_FORMALIZATION/D0/Cosmology/PhasonInitialCovariance.lean#L62-L76) in $[20,33]$ (`D0-REHEATING-PHASON-INITIAL-DATA-OWNER-001`, `D0-PHASON-INITIAL-COVARIANCE-OWNER-001`). Write $t=e^{-u}$. Cancel $t^{20}$ before taking the limit. The remaining denominator is $Z_+=12+10t^2+8t^4+2t^{13}$. The lowest positive level has share $12/Z_+$ and

$$
1-\frac{12}{Z_+}\le\frac{20t^2}{12},\qquad
0\le\rho_\varphi-20=\frac{20t^2+32t^4+26t^{13}}{Z_+}\le\frac{78t^2}{12}.
$$

These [bounds](../03_FORMALIZATION/D0/Cosmology/FiedlerRelaxationLimit.lean#L134-L171) use $0\le t\le1$ and $Z_+\ge12$ (`D0-FIEDLER-RELAXATION-LIMIT-001`). The conditional mean tends to 20 while the full mean tends to zero. Substituting zero for every positive-mode weight before cancellation gives the undefined ratio $0/0$.

### Why the mode list leaves the tilt open

At $\lambda=0,20,22,24,33$ the cumulative counts divided by 33 are $(1,13,23,31,33)/33$. For $k>0$ and positive weights held fixed when varying $k$, define the proxies

$$
P(k)=\sum_\lambda \frac{w_\lambda}{k^2+\lambda},\qquad T(k)=\frac{kP'(k)}{P(k)}.
$$

Using all modes with multiplicities gives the [exact checks](../04_CERTIFICATES/vp_cmb_ns_laplacian_ids.py#L9-L39) in [`D0-CMB-NS-LAPLACIAN-IDS-OWNER-001`](../03_FORMALIZATION/D0/Cosmology/CMBLaplacianIDS.lean#L170-L194). Here $P$ denotes a finite power proxy. A common positive rescaling of its weights cancels in $T$.

| $k$ | $P(k)$ | $T(k)$ |
|---:|---:|---:|
| 1 | $163196/68425$ | $-29795504237/33500058900$ |
| 2 | $19857/13468$ | $-119488232/200575557$ |

After dropping zero, the [three weightings](../03_FORMALIZATION/D0/Cosmology/CMBCanonicalSmoothingMaximalityNoGo.lean#L27-L44) $(12,10,8,2)$, $(12,5,2,1)$ and $(2,4,8,12)$ give slopes approximately $-0.08757,-0.09068,-0.07489$ at $k=1$ (`D0-CMB-NS-SMOOTHING-UNDETERMINED-NOGO-001` and `D0-CMB-CANONICAL-SMOOTHING-MAXIMALITY-NOGO-001`). These are positive weights. Only the first set has been used here as a heat weighting, at $u=0$. The proposed [smoothing coordinate](../03_FORMALIZATION/D0/Cosmology/SymTFTSmoothingNoGo.lean#L33-L78) $u_*=\log(\varphi^2/(1+\varphi^2))/20$ is negative, outside the chosen heat domain. Fixing weights also leaves $k$ to be fixed (`D0-SYMTFT-SMOOTHING-UNDERDETERMINATION-NOGO-001`).

Use the [heat family](../02_REGISTRY/research/sources/d0_cmb_heat_window_2026_11_26/RESULT_RU.md) $w_\lambda=m_\lambda e^{-u\lambda}$ on the **positive levels**. At fixed $q=k^2>0$, let $f_\lambda=1/(q+\lambda)$ and $p_\lambda=w_\lambda f_\lambda/P(k)$. Differentiating first in $k$ at fixed $u$ gives $T=-2q\sum p_\lambda f_\lambda$. Varying $u$ now gives

$$
\partial_u T=2q\operatorname{Cov}_p(f,\lambda)
=q\sum_{i,j}p_i p_j(f_i-f_j)(\lambda_i-\lambda_j)<0 .
$$

Each term is nonpositive and distinct levels give strict inequality at finite $u$. At $q=20$ every positive level has $-2q f_\lambda\ge-1$, with equality only at 20. Thus $T>-1$ for finite $u$ and $T\to-1$ as $u\to\infty$. At $u=\log 2$ cancel $2^{-20}$ to get relative weights $(12,5/2,1/2,1/4096)$. The [exact rational evaluations](../02_REGISTRY/research/sources/d0_cmb_heat_window_2026_11_26/CMBPivotExact.lean#L14-L34) at $\log 2$ and $2\log 2$ give $-0.9895693$ and $-0.9975500$ to seven decimals.

**Restore the constant mode.** The same derivative is negative. At $q=20$ the full value at $u=0$ is $-2459791592/2421187923<-1$. At $u=\log 2$ it is about $`-1.99999285`$ ([evaluation](https://github.com/gvakhrushev/d0_15/blob/7d529b70bf5b4827c243f81144e829e5815d850c/02_REGISTRY/audit_2026_12_29/inputs/signals.py#L6-L18)), and the limit is $-2$ because the zero mode keeps unit weight. This distinction matters even for the sign of $T+1$. None of these finite evaluations derives the [assigned primordial index](#089-a-proposed-scalar-amplitude).

### A scale choice and a transfer obstruction

The smallest positive eigenvalue is 20 with multiplicity 12. The [freeze-out definition](../03_FORMALIZATION/D0/Cosmology/CMBFiedlerFreezeout.lean#L19-L39) sets $`q_*=k_*^2=20`$ (`D0-CMB-FIEDLER-FREEZEOUT-OWNER-001`). For a [single level](../03_FORMALIZATION/D0/Cosmology/FiedlerHodgeProjection.lean#L49-L96) with nonzero constant prefactor, $P\propto1/(q+\lambda)$ gives $T=-2q/(q+\lambda)$. At $q=\lambda>0$ this is **always** $-1$. At $\lambda=20,q=40$ it is $-4/3$ ([proof](../03_FORMALIZATION/D0/Cosmology/FiedlerTiltTautologyNoGo.lean#L26-L77), [samples](../04_CERTIFICATES/vp_fiedler_tilt_tautology_nogo.py#L7-L23), `D0-FIEDLER-HODGE-PROJECTION-001`, `D0-FIEDLER-TILT-TAUTOLOGY-NOGO-001`). Matching $q$ with an eigenvalue selects the answer by construction.

There is a separate obstruction even with a fixed scale. Write $Q=CR$ for zone averaging as in [§08.12.5](#08125-exact-normalized-conjugacy). The [Fiedler projector](../03_FORMALIZATION/D0/Cosmology/FiedlerProjectorOperator.lean#L47-L101) $\Pi_F$ acts as $I_{13}-\mathbf1\mathbf1^\top/13$ on the largest zone and vanishes elsewhere. It has trace 12 and $L_{\rm integer}\Pi_F=20\Pi_F$ (`D0-FIEDLER-PROJECTOR-OPERATOR-001`). Each output has zero sum within every zone, hence [the identity](../03_FORMALIZATION/D0/Cosmology/FiedlerActiveSectorDisjointness.lean#L49-L64) $`Q\Pi_F=\Pi_FQ=0`$ (`D0-CMB-FIEDLER-ACTIVE-SECTOR-DISJOINTNESS-001`).

Here $T$ denotes a linear transfer, separate from the scalar slope. Let $T,P$ be rational scene matrices with $T$ commuting with [each within-zone swap](../03_FORMALIZATION/D0/Synthesis/EquivariantSeamNoGo.lean#L52-L54) and $P=PQ$. The swaps generate the zone permutation group. Averaging over that group gives $Q$, so $QT=TQ$ and $PT\Pi_F=PQT\Pi_F=PTQ\Pi_F=0$. The [proof](../03_FORMALIZATION/D0/Cosmology/EquivariantPhasonCurvatureTransferNoGo.lean#L86-L139) applies to the adjacency and integer Laplacian. The [combined statement](../03_FORMALIZATION/D0/Cosmology/PhasonTransferMaximalityNoGo.lean#L81-L92) also distinguishes two carrier dimensions. Dimension alone would not exclude a transfer (`D0-CMB-EQUIVARIANT-PHASON-CURVATURE-TRANSFER-NOGO-001`, `D0-CMB-PHASON-TRANSFER-MAXIMALITY-NOGO-001`).

Test the assumptions on $v=e_i-e_j$ for two distinct sites of the largest zone, so $\Pi_Fv=v$. With $P=T=I$ the signal survives, but $P\ne PQ$. With $P=Q$ and $T=\mathbf1 v^\top$, the signal becomes $2\mathbf1$, but $T$ distinguishes the two sites. Finally, averaging the **squares** of the components gives $2/13$ in that zone. The last rule respects permutations and is nonlinear. Each example changes a premise. None specifies how a detector measures a scalar perturbation.

### 08.COSMOLOGY-CLOSURE What is missing

The [cosmology register](../02_REGISTRY/frontier/cosmology_frontier.csv#L21-L32) tracks the proposal `D0-COSMOLOGY-REHEATING-TO-CMB-CLOSURE-001`. A physical prediction needs a source and clock, an independently justified transfer to observed scalar perturbations, and an evaluation and smoothing rule. `D0-CMB-IDS-SMOOTHING-OWNER-001` and `D0-CMB-PHASON-SPECTRUM-OWNER-001` remain open. The [test](../04_CERTIFICATES/vp_cmb_phason_spectrum_owner.py#L2-L10) reports the missing transfer after checking the finite spectrum. A selection rule must explain the choices before a [microwave-background comparison](#0846-cosmic-microwave-background).

## 08.50 Averaging over the terminal roles

For the [four roles](BOOK_03_FINITE_ACTION_OPERATORS_AND_SCENE_DYNAMICS.md#03231-four-roles-and-the-abcd-label) and two signs, let $`\Omega_8=\{A,B,C,D\}\times\{+,-\}`$. For eight endomorphisms $P_\omega$ on the same finite space as $F_N$ consider

$$
\mathcal E_\Omega=\frac18\sum_{\omega\in\Omega_8}P_\omega F_N P_\omega^\dagger .
$$

A symmetry permuting these summands leaves their sum unchanged. If all $P_\omega$ are unitary, cyclicity gives $\operatorname{Tr}\mathcal E_\Omega=\operatorname{Tr} F_N$. The symbols $P_\omega$ need not denote orthogonal projections. Eight copies of $\operatorname{diag}(1,0)$ with $F_N=I_2$ would give trace one instead of two. Spatial isotropy requires an action on physical directions.

For $s\ge0$ the profile $B(s)=B_0+A_0(1-e^{-s\log\varphi})$ extends the [chosen partition](#0861-relative-and-absolute-changes) with an initial offset. Its derivative $`A_0\log\varphi\,\varphi^{-s}`$ is positive and tends to zero when $A_0>0$. Assigning a time to $s$ remains separate from averaging over roles.

The [dusty-plasma comparison](BOOK_07_GRAVITY_LIMIT_AND_FINITE_GEOMETRY.md#0746-a-laboratory-comparison) illustrates dependence on the observing medium. A laboratory measurement needs its own frozen protocol and off-source controls. It cannot supply a cosmological source.

## 08.51 From a window to a measurement

### Displacing the cut

To specify the projection left open in [Book 01 §01.19a](BOOK_01_CONDENSED_FOUNDATIONS_AND_GRAPH_BIRTH.md#0119a-cut-and-project-origin-of-visible-branches), take $(j,m)\in\mathbb Z^2$, $\alpha=\varphi^{-2}$, physical coordinate $j+\alpha m$ and transverse coordinate $j\alpha-m$. Keep the points with $-r\le j\alpha-m<1-r$. A translation of this window along the transverse line is called a **phason shift**.[^b08-8] At each $j$ the unique retained height is $m_j=\lfloor j\alpha+r\rfloor$. The physical coordinate increases by $1$ or $1+\alpha$. Record which gap occurs by

$$
a_j(r)=\lfloor(j+1)\alpha+r\rfloor-\lfloor j\alpha+r\rfloor .
$$

Here $j\ge0$. Taking $r=\alpha$ gives the indicator of `b` at $k=j+1$ in [the rotation code](BOOK_01_CONDENSED_FOUNDATIONS_AND_GRAPH_BIRTH.md#0119a2-comparing-substitution-rotation-and-toral-return). Summing $N$ consecutive letters gives $m_{j+N}-m_j$. The discrepancy from $N\alpha$ is a difference of fractional parts and has magnitude less than one.

For a factor of length $k$, write $`t=\{j\alpha+r\}`$. Its first $i$ letters sum to $\lfloor i\alpha+t\rfloor$ for $1\le i\le k$. These prefix sums determine the factor by subtraction. The cuts $0$ and $`\{-i\alpha\}`$ are distinct. Moving right across an interior cut increases one prefix sum, so the $k+1$ half-open intervals give different factors, including the left endpoint of each. Every interval is visited. Indeed, pigeonholing the phases of $0,\alpha,\ldots,M\alpha$ gives a positive step count whose rotation is within $1/M$ of zero on the circle and nonzero. Repeat that count to cover a turn in the resulting direction with gaps at most $1/M$. Taking $M$ large enough proves that the infinite word has the same factors for every $r$.

The [finite test](../04_CERTIFICATES/vp_phason_forcing.py#L23-L49) at $r=0,31/100,67/100,1/2$ gives four 400-letter words. Their counts are $152,153,153,153$ and the values of $a_0$ are $0,0,1,0$. Their factor sets agree through length eight. With rational slope $2/5$ there are only five length-five factors, against six here. This delimits `D0-PHASON-FORCING-001`. Equal languages allow a cost depending on a tagged cell to change.

To infer a gapless excitation one needs a dynamics, a symmetry of its energy and a long-wavelength limit. To infer darkness one needs a coupling law. [Baggioli and Landry](https://arxiv.org/abs/2008.05339) obtain long-wavelength diffusion in a dissipative effective theory at finite temperature. Its transfer to this word remains open.

### What fixes a pressure ratio?

For $\rho\ne0$ define $w=p/\rho$. The [Lean example](../03_FORMALIZATION/D0/Cosmology/PhasonWZTransfer.lean#L25-L51) fixes a kernel record of dimension 30. No relation binds that record to the two rational inputs, so $(\rho,p)=(1,-1)$ and $(1,-1/2)$ are both allowed (`D0-PHASON-PRESSURE-EOS-SCAFFOLD-001`, `D0-PHASON-WZ-KERNEL-ONLY-NOGO-001`).

Take $R_n=\varphi^n-1$ and the forward difference of [§08.6.1](#0861-relative-and-absolute-changes) (`D0-IM-COSMO-001`). The [coupling](../03_FORMALIZATION/D0/IM/ArchivePressureCoupling.lean#L26-L52) in `D0-IM-COSMO-002` gives a positive increment if $\Delta p_n=c_R\Delta^2R_n$ with fixed $c_R>0$. Then $p_n-c_R\Delta R_n$ is constant, say $C$. For $\rho_n=R_n$ and $n\ge1$ this gives

$$
\frac{p_n}{\rho_n}=\frac{c_R}{\varphi}+\frac{C+c_R/\varphi}{\varphi^n-1}.
$$

In particular, $C=-c_R/\varphi$ makes the ratio constant even though pressure increases. Smaller offsets give an increasing ratio. For the specific choice $c_R=1$, $C=0$, use $\Delta R_n=\varphi^n(\varphi-1)=\varphi^{n-1}$ to obtain

$$
w_n=\frac{\varphi^{n-1}}{\varphi^n-1}=
\frac1\varphi+\frac1{\varphi(\varphi^n-1)} .
$$

All these $w_n$ lie in $\mathbb Q(\varphi)$. [Lean](../03_FORMALIZATION/D0/VNext2/PhasonWZSequence.lean#L48-L83) checks the excess over $\varphi^{-1}$ and strict decrease (`D0-PHASON-WZ-FINITE-SEQUENCE-SCAFFOLD-001`). Since $\varphi>1$, the denominator in the excess tends to infinity, proving the limit. In the [redshift file](../03_FORMALIZATION/D0/Cosmology/PhasonArchiveCapacityRedshift.lean#L84-L122) `wN n` is $w_{n+1}$ to avoid $R_0=0$. Thus `wN 0` equals $\varphi$ and `wN 1` equals one (`D0-PHASON-ARCHIVE-CAPACITY-REDSHIFT-001`).

To interpolate, suppose $g$ is positive and continuous on $[0,\infty)$, with $g(s+t)=g(s)g(t)$ and $g(1)=\varphi$. For integers $m\ge0$, $k>0$, we have $k\log g(m/k)=m\log\varphi$. Continuity extends this equality from rational inputs to give $g(s)=\exp(s\log\varphi)$. For $s>0$ put **internal** $1+z=g(s)$ and use the same forward increment of length one,

$$
w(s)=\frac{g(s+1)-g(s)}{g(s)-1}=\frac1{\varphi(1-e^{-s\log\varphi})}=\frac{1+z}{\varphi z}.
$$

The [continuum lemma](../03_FORMALIZATION/D0/Cosmology/PhasonContinuumEnvelope.lean#L48-L69) verifies restriction to the positive integers (`D0-PHASON-CONTINUUM-ENVELOPE-OWNER-001`). The [finite test](../04_CERTIFICATES/vp_phason_wz_explicit_function.py#L17-L56) compares exact ratios and floating-point values at integers, and checks intermediate values at half steps. The last expression decreases to $\varphi^{-1}$ at large $z$ and diverges at $z\downarrow0$. Differentiating instead of taking a unit step would give $g'(s)/(g(s)-1)=(\log\varphi)(1+z)/z$.

### Conjugation and the real limit

Let $\psi=1-\varphi=-1/\varphi$ and $\sigma(\varphi)=\psi$ under conjugation in $\mathbb Q(\varphi)$. The [defined retained reading](../03_FORMALIZATION/D0/Cosmology/PhasonWDESignNormalization.lean#L38-L88) is $\psi^{-1}=-\varphi$, distinct from $-\varphi^{-1}$ (`D0-PHASON-WDE-SIGN-NORMALIZATION-OWNER-001`). The order of operations matters.

```math
\sigma\!\left(\lim_{n\to\infty}w_n\right)=-\varphi,\qquad
\sigma(w_n)=\frac{\psi^{n-1}}{\psi^n-1},\qquad
\lim_{n\to\infty}\sigma(w_n)=0 .
```

The denominator has magnitude at least $1-\varphi^{-2}$ for even $n\ge2$ and at least one for odd $n$. The terms are positive for even $n$, negative for odd $n$, with magnitude bounded by $2\varphi^{1-n}$ ([first 64 terms](../04_CERTIFICATES/vp_phason_wde_sign_normalization_owner.py#L7-L21)). Thus $\sigma$ fails to be continuous in this real embedding. Interpreting the conjugate of the limit as a measured pressure ratio requires a physical choice of reading.

A separate hypothesis might assign a finite value $w_{\rm DE}(0)=-\varphi$ at observed redshift zero and require negativity on $z\ge0$. Both $-\varphi-z$ and $-\varphi-2z$ satisfy these conditions and [differ at one](../03_FORMALIZATION/D0/Cosmology/PhasonMagnitudeMaximalityNoGo.lean#L23-L50) ([check](../04_CERTIFICATES/vp_phason_wde_z_map_owner.py), `D0-PHASON-MAGNITUDE-MAXIMALITY-NOGO-001`, `D0-PHASON-WDE-Z-MAP-OWNER-001`). This anchor uses neither endpoint of the positive internal profile as a measured value. `D0-PHASON-WZ-EXPLICIT-FUNCTION-001` remains open.

### Operators and roles

* On the within-zone archive $\ker R$ of [§08.12.5](#08125-exact-normalized-conjugacy) the integer Laplacian $L$ has [eigenvalues 24, 22 and 20](../03_FORMALIZATION/D0/Cosmology/ArchiveContractionCriterion.lean#L34-L45). Its powers grow as $24^m$ on the first block (`D0-ARCHIVE-CONTRACTION-NOGO-001`). A compression $P_{\rm arch}UP_{\rm arch}$ of a separately specified evolution $U$ needs its own bound. On this graph $P_{\rm arch}=I-CR$, whereas [§08.49](#0849-rank-heat-and-the-cmb-proxy) uses $Q=CR$ for averaging.
* Write $h(x)=160x^2-480x+359$ for the scaled [window polynomial](#08122-the-two-roots). [Lean checks](../03_FORMALIZATION/D0/Extensions/ArchiveCommonSectorConstruction.lean#L33-L36) that $h$ is nonzero on all three archive levels (`D0-PHASON-WZ-TRANSFER-OWNER-001`). Suppose $SL=T_2S$ for a linear map from this archive to the active plane. Then $Sh(L)=h(T_2)S=0$ by the characteristic equation. As $h(L)$ is invertible there, $S=0$. The **normalized** operator already realizes $T_2$ on another subspace. Its identification with a [loop derivative](#0862-logarithmic-derivative-of-a-loop) on the same physical process remains open.
* Swapping the roles of the two positive roots preserves their product $359/160$. The [two ratios](../04_CERTIFICATES/vp_phason_wz_transfer_owner.py#L8-L21) are $(361\mp12\sqrt{10})/359$ and are reciprocal. [`archive_common_sector_P1C`](../03_FORMALIZATION/D0/Extensions/ArchiveCommonSectorConstruction.lean#L21-L23) proves the product. Neither the product nor the argument about $SL=T_2S$ excludes arbitrary dilations or response maps (`D0-PHASON-PRESSURE-ENERGY-MAXIMALITY-NOGO-001`).
* An internal coordinate needs a law and a normalization. The [extension](../03_FORMALIZATION/D0/Extensions/ArchiveCoordinateExtension.lean#L25-L43) checks the product and $\varphi-1\ne1$ (`D0-POSTCORE-PHASON-EXTENSION-MAXIMALITY-NOGO-001`). Taking $z(s)=s$ gives $1+z(2)=3$ while $(1+z(1))^2=4$. Taking $1+z=2^s$ restores multiplicativity but changes $z(1)$ from $\varphi-1$ to 1. The [one-step inequality](../03_FORMALIZATION/D0/Extensions/PhasonCoordinateFunctorConstruction.lean#L20) leaves the observed coordinate open (`D0-PHASON-COORDINATE-FUNCTOR-OWNER-001`).

The [pressure contract](../03_FORMALIZATION/D0/Extensions/X5/Phason.lean#L20-L46) `D0-X5-PHASON-PE-CONTRACT-001` registers `PRIM-PHASON-PRESSURE-ENERGY-ROLE-ASSIGNMENT`. The [coordinate contract](../03_FORMALIZATION/D0/Extensions/X5/Coordinate.lean#L18-L39) `D0-X5-PHASON-COORDINATE-CONTRACT-001` registers `PRIM-PHASON-COORDINATE-FUNCTOR`. Inspect the [record definitions](../03_FORMALIZATION/D0/Extensions/X5/PrimitiveContract.lean#L22-L46). The models store dimension, law count and a flag, respectively $(2,5,\mathrm{true})$ and $(1,4,\mathrm{true})$. Each deletion record reports two survivors, meeting the threshold `lawNecessary`. To establish necessity one would still have to construct the alternatives and verify all retained laws. The physical assignments remain hypotheses.

### Two discrete models

Assign each whole block of size $8,10,12$ to one of two roles. The size $s$ in the first role is zero, one of the three sizes, the complement of one size in 30, or 30 itself. Thus $`s\in\{0,8,10,12,18,20,22,30\}`$. The two readings of `D0-DARK-EOS-DISCRETE-SET-001` have different hypotheses.

| Reading | Consequence within the model |
|---|---|
| [Mean](../03_FORMALIZATION/D0/Synthesis/DarkEOSDiscreteSet.lean#L73-L105) of $-\varphi^{-1}$ on $s$ and $-\varphi$ on $30-s$ | Since $\varphi-\varphi^{-1}=1$, $w=-\varphi+s/30$. This is [irrational](../03_FORMALIZATION/D0/Synthesis/LambdaCDMExcluded.lean#L48-L61). The nearest value to $-1$ is $3/5-\varphi$ at $s=18$. |
| [Normalized ratio](../03_FORMALIZATION/D0/Synthesis/DarkEOSMagnitudeFree.lean#L76-L98) $w=-s/(30-s)$, $0<s<30$ | Equality to $-1$ requires $s=15$, absent from the list. The nearest value is $-2/3$ at $s=12$, at distance $1/3$. |

For the mean, minimize the distance of $s/30$ from $\varphi-1$. We have $3/5<\varphi-1<3/5+1/30$, with the upper bound halfway to $20/30$ ([lower bound](../03_FORMALIZATION/D0/Synthesis/LambdaCDMExcluded.lean#L74-L89), [upper bound](../03_FORMALIZATION/D0/Synthesis/RoleModelDiscrimination.lean#L84-L91)). This compares the eight values with a specified target. It supplies no choice of physical roles.

For the ratio, the [reciprocity lemma](../03_FORMALIZATION/D0/Synthesis/DarkEOSMagnitudeFree.lean#L67-L73) proves $w(s)w(30-s)=1$. Weight the numerator by $v>0$ and denominator by $1/v$. The ratio becomes $-v^2s/(30-s)$. At $s=10$ it equals $-1/2$ for $v=1$ and $-1$ for the real weight $v=\sqrt2$. Even at $v=1$ a split block could allow $s=15$. The exclusions depend on the model. Neither excludes a physical cosmological constant.

The [synthetic comparison](../04_CERTIFICATES/vp_phason_wz_cpl_passport.py#L6-L22) changes the CPL curve $w_0+w_a z/(1+z)$ while keeping $w_2=1$ (`D0-PHASON-WZ-CPL-PASSPORT-001`). The [survey](../04_CERTIFICATES/vp_phason_wz_no_survey_tuning.py) and [parameter](../04_CERTIFICATES/vp_phason_wz_passport_boundary.py) checks scan for selected phrases. The [pressure check](../04_CERTIFICATES/vp_phason_energy_pressure_compatibility.py#L21-L37) adds one to pressure, changing $w_n$ by $1/R_n$ while preserving every pressure increment. None of these evaluates a likelihood.

### A detector protocol

Fix the emission record at depth $e$ and observe at depths $o\ge e$ and $o+1$. With $1+z(o,e)=\varphi^{o-e}$ the second observation gives $\Delta z=(\varphi-1)(1+z)$. At $e=0$ this is [the increment](../03_FORMALIZATION/D0/Cosmology/SelfUnfoldingObservableRelations.lean#L157-L177) of $`R_o`$ (`D0-SELF-UNFOLDING-OBSERVABLE-RELATIONS-001`). For the split starting at $B_0=0$ in [Book 06 §06.40](BOOK_06_EVOLUTION_FORGETTING_AND_TIME.md#0640-time-as-completed-trace-production), the [dynamic fraction](../03_FORMALIZATION/D0/Cosmology/SelfUnfoldingObservableRelations.lean#L179-L217) is

$$
f_{\rm arch}(o)=\frac{B_o}{A_o+B_o}=1-\varphi^{-o}=\frac{z(o,0)}{1+z(o,0)}.
$$

This gives $\varphi^{-2}$ at the first step, distinct from the dimension fraction $30/33$ (`D0-DYNAMIC-ARCHIVE-MEASURE-REDSHIFT-RELATION-001`). Using $z(o,e)$ with $e>0$ gives the fraction for the **interval** of length $o-e$ starting with an empty archive.

A [preregistered protocol](../03_FORMALIZATION/D0/Cosmology/PhysicalRedshiftDetectionPassport.lean#L78-L93) imposes $\nu_{n+1}=p\nu_n$ with $\nu_0>0$ and a common $p>0$ satisfying $p+p^2=1$. Hence $p=\varphi^{-1}$ and $\nu_e/\nu_o=\varphi^{o-e}$. Its [application to a detector](../03_FORMALIZATION/D0/Bridge/PhysicalRedshiftDetection.lean#L16-L37) requires a representation of the apparatus by that protocol (`D0-PHYSICAL-REDSHIFT-DETECTION-PASSPORT-001`).

For example, a [quarter turn](../03_FORMALIZATION/D0/Cosmology/PhaseCycleFrequencyRealization.lean#L38-L78) has $J^4=I$ and $J^3\ne I$. Fix $N>0$ complete cycles and gate durations $W_n=W\varphi^n$ with $W>0$ in advance. Then $\nu_n=N/W_n$ [obeys the recurrence](../03_FORMALIZATION/D0/Cosmology/PhaseCycleFrequencyRealization.lean#L96-L123) by the chosen gate scaling (`D0-FINITE-PHASE-CYCLE-FREQUENCY-REALIZATION-001`, [check](../04_CERTIFICATES/vp_phase_cycle_frequency_realization.py)). Four turns alone fix no gate duration.

For arbitrary positive readings put $C_n=\nu_n\varphi^n$. For counts $N_n>0$ in gates $W_n>0$, set $\nu_n=N_n/W_n$ and $\bar W_n=W_n/\varphi^n$. Then

$$
\frac{\nu_e}{\nu_o}=\frac{C_e}{C_o}\varphi^{o-e}
=\frac{N_e}{N_o}\frac{\bar W_o}{\bar W_e}\varphi^{o-e}.
$$

For a pair, the internal prediction holds exactly when $C_e=C_o$. In the [count model](../03_FORMALIZATION/D0/Cosmology/PhaseCycleFrequencyRealization.lean#L197-L231) this is equivalent to $N_e/\bar W_e=N_o/\bar W_o$. Equal counts and equal normalized windows suffice. Doubling both at the observer also preserves the ratio.

Without a calibration law, even at $e=0,o=1$ any $r>0$ is possible. Take [readings](../03_FORMALIZATION/D0/Cosmology/PhysicalRedshiftDetectionPassport.lean#L238-L256) $(r,1)$ or [unit counts](../03_FORMALIZATION/D0/Cosmology/PhaseCycleFrequencyRealization.lean#L233-L263) with gate durations $(1,r)$ (`D0-RAW-DOUBLE-DETECTION-REDSHIFT-NOGO-001`, `D0-RAW-CYCLE-WINDOW-REDSHIFT-NOGO-001`). A telescope must independently realize the proposed protocol. [Book 06](BOOK_06_EVOLUTION_FORGETTING_AND_TIME.md#a-finite-cycle-counter-with-a-chosen-window) gives the counter and its finite checks. For several records with increasing pairs and one nondecreasing calibration, [Book 09 §09.05](BOOK_09_GRAVITATIONAL_WAVES_AND_QUANTUM_INTERFEROMETRY.md#0905-which-quantity-would-be-tested) gives the least relative error in a common step compatible with their order.

### 08.51.1 Two tests of the redshift proposal

**Object counts.** At the fixed levels $n=1,2,3$ of $x=\log_\varphi(1+z)$, compare $\lvert x-n\rvert\le0.01$ to $0.01<\lvert x-n\rvert\le0.02$. The regions have equal total widths in $x$. [PHI-P_DESI_01](../05_EXPERIMENTS/DESI/PHI_P_DESI_01_PROTOCOL.md#leg-a--desi-dr1-qso-level-excess-test) takes the conditional probability of falling in the core to be $1/2$ under its local null. With pooled core and adjacent counts $K,B$, the [one-sided tail](../04_CERTIFICATES/qso_levels.py#L22-L51) is

$$
p=2^{-(K+B)}\sum_{j=K}^{K+B}\binom{K+B}{j}.
$$

The [decision](../04_CERTIFICATES/qso_levels.py#L95-L103) requires $p<0.001$ **and** a positive excess at every level. Equal widths alone cannot correct for variations in selection or redshift density.

| Survey | Sample | Core | Adjacent | One-sided $p$ |
|---|---:|---:|---:|---:|
| [DESI DR1](https://data.desi.lbl.gov/doc/releases/dr1/) final `Z`, MAIN/DARK, unique targets | 1,497,382 | 29,083 | 28,549 | 0.0132016 |
| [SDSS DR16Q](https://www.sdss4.org/dr17/algorithms/qso_catalog/) finite positive redshifts | 750,404 | 14,662 | 14,629 | 0.4258404 |

Neither survey meets the criterion (`D0-PHI-QSO-LEVEL-EXCESS-DESI-001`, `D0-PHI-QSO-LEVEL-REPLICATION-SDSS-001`).

* The [DESI selection](../04_CERTIFICATES/vp_phi_qso_redshift_levels_desi_dr1.py#L36-L85) keeps finite positive `Z` with `ZWARN=0`, prioritizing minimum finite `ZERR` and then file order per `TARGETID`. Core minus adjacent counts are $(166,240,128)$. Doubling the width changes the pooled excess to a deficit. On the same spectra the [alternative `Z_QN` estimator](../05_EXPERIMENTS/reports/phi_redshift_real_data.md#redshift-estimator-control) gives $p\simeq0.00009245$ but differences $(-310,823,378)$. It fails the sign condition.
* [SDSS](../04_CERTIFICATES/vp_phi_qso_redshift_levels_sdss_dr16q.py#L18-L62) gives $(-46,12,67)$ after filtering 750,414 unique identifiers. The two surveys may share objects. The [VizieR mirror](https://vizier.cfa.harvard.edu/viz-bin/VizieR?-source=VII/289) check verifies sorted identifier and redshift rows, including missing values, against the [mirror digest](../05_EXPERIMENTS/DESI/phi_qso_sdss_dr16q_manifest.json). It leaves byte identity with the first response unverified.

**Timing.** The [record](../05_EXPERIMENTS/DESI/phi_p_desi_01_preregistration.json) dates the freeze to 31 August 2026 and states that it preceded access to QSO values. The catalogue was already public. The protocol, record and both catalogue verdicts enter the available history together in the [10 September commit](https://github.com/gvakhrushev/d0_15/commit/e57b8fb69cfd05c244184fe99e45bfb6fed40ba5). This history cannot establish the order of access.

**Radial distances.** Separately, the [retrospective step model](../05_EXPERIMENTS/DESI/PHI_P_DESI_01_PROTOCOL.md#leg-b--desi-dr2-bao-step-h-test) sets $H(z)=H_0\varphi^{-\lfloor x\rfloor}$. With $D_H=c/H(z)$ and a single sound horizon $r_d>0$ it predicts $D_H/r_d=C\varphi^{\lfloor x\rfloor}$. Take the six `DH_over_rs` entries $y$ and corresponding covariance submatrix $V$ from the [DR2 inputs](../05_EXPERIMENTS/DESI/phi_step_h_desi_dr2_manifest.json). For the step vector $(0,1,1,1,1,2)$ let $g_i=\varphi^{\lfloor x_i\rfloor}$. Minimizing the weighted squared residual over one scale gives

$$
\widehat C=\frac{g^\top V^{-1}y}{g^\top V^{-1}g},\qquad
\chi^2=(y-\widehat Cg)^\top V^{-1}(y-\widehat Cg).
$$

The [fit](../04_CERTIFICATES/vp_phi_step_h_desi_dr2.py#L87-L134) gives $\widehat C=4.66112$ and $\chi^2=7631.137391$ on five degrees of freedom. Refitting after dropping each bin and its covariance row and column gives a minimum of $988.47788$ on four degrees of freedom. This rejects the conventional Hubble-rate reading under the stated likelihood (`D0-PHI-STEP-H-DESI-DR2-001`). The internal frequency theorem and the smooth shape comparison in [§08.48](#0848-desi-baryon-acoustic-oscillations) have different hypotheses. [Replay all three comparisons](../05_EXPERIMENTS/reports/phi_redshift_real_data.md#scope-and-replay).

### 08.51.2 Repeated observations

The [retrospective D0-RD-01 comparison](../05_EXPERIMENTS/REDSHIFT_DRIFT/D0_RD_01_PROTOCOL.md) uses published measurements. The [table](../05_EXPERIMENTS/REDSHIFT_DRIFT/direct_redshift_drift_measurements.csv) combines ten GBT H I systems from [Darling, Table 1](https://arxiv.org/abs/1211.4585) with one ESPRESSO Lyman-$`\alpha`$ sightline from [Trost et al., §§2 and 4](https://arxiv.org/abs/2603.02318). The latter row uses $z=3.57$ for absorption, distinct from the quasar's emission redshift $3.962$. Count the pixel estimate once. The likelihood reduction of the same spectra is a correlated control. The [source manifest](../05_EXPERIMENTS/REDSHIFT_DRIFT/d0_rd_01_manifest.json) pins both articles.

**At least one forward tick.** Identify the same system across epochs and assume the internal jump law acts without compensation on its observed redshift. For a baseline $\Delta t$ in years the [test](../04_CERTIFICATES/vp_d0_redshift_drift_direct.py#L137-L157) compares the smallest jump with a five-error envelope,

$$
\frac{(\varphi-1)(1+z)}{(\lvert\dot z_{\rm obs}\rvert+5\sigma_{\dot z})\Delta t}.
$$

The smallest ratio is about 51,023 for B0218+357. For ESPRESSO the [exposure span](https://github.com/gvakhrushev/d0_15/blob/7d529b70bf5b4827c243f81144e829e5815d850c/02_REGISTRY/audit_2026_12_29/inputs/drift_control.py#L38-L46) from 1A to 3J is 792.79463464 days, 0.014688 s shorter than the CSV baseline. Trost et al. report 1.96 years between the first and third combined epochs. These two spans give ratios of $4.02\times10^6$ and $4.45\times10^6$, respectively. To check the timing, see [the source of Table 1](../05_EXPERIMENTS/REDSHIFT_DRIFT/source/2603.02318.tar), `ESPRESSO_DRIFT_3.tex`, lines 203–204 and 221–248. Weight each epoch’s starts by the listed signal-to-noise ratios and use 365.25 days per year. The UTC column gives 1.95752 years (reading `00:54.53` for 1E as `00:54:53`), consistent with the reported rounding. The modified Julian dates give 1.96580 years and a ratio of $4.44\times10^6$. The calendar dates for 1D and 1E each match the other row’s day number. Neither row sets an endpoint. The literal jump fails on every registered baseline. The comparison places no such requirement on an interval with zero completed ticks.

**Continuous alternative.** Let $t$ be in years and $\rho\ge0$ in ticks per year. The additional choice $1+z(t)=(1+z_0)\varphi^{\rho t}$ gives a common velocity drift $A=c\dot z/(1+z)=c\rho\log\varphi$. Using the published velocity-drift column, independent Gaussian errors and inverse-variance weights, the unrestricted estimate is $-4.9321\pm1.8889$ metres per second per year. The [fit](../04_CERTIFICATES/vp_d0_redshift_drift_direct.py#L159-L181) gives $\chi^2=11.0173$ on ten degrees of freedom. There is no detected positive drift. For testing $A\ge0$ against negative drift the boundary tail $\Phi(\widehat A/\sigma_A)=0.004513$ exceeds $0.001$, where $\Phi$ is the standard normal distribution function.

The [one-sided 99.9% upper limit](../05_EXPERIMENTS/reports/redshift_drift_direct.md#verdict) on the rate is $(\widehat A+\Phi^{-1}(0.999)\sigma_A)/(c\log\varphi)=6.2742\times10^{-9}$ tick per year (`D0-DIRECT-REDSHIFT-DRIFT-PASSPORT-001`). For positive rates the corresponding lower limit on duration is 159.38 million years.

**Sensitivity.** The absorber `0738+313_A` carries 57.09% of the weight. [Omitting it](https://github.com/gvakhrushev/d0_15/blob/7d529b70bf5b4827c243f81144e829e5815d850c/02_REGISTRY/audit_2026_12_29/inputs/drift_control.py#L47-L61) changes the estimate to $-0.4514\pm2.8836$, the boundary tail to $0.4378$ and the duration limit to 17.05 million years. All [eleven single omissions](https://github.com/gvakhrushev/d0_15/blob/7d529b70bf5b4827c243f81144e829e5815d850c/02_REGISTRY/audit_2026_12_29/inputs/drift_control.json) preserve the decision at $0.001$. The primary fit retains all eleven rows.

### 08.51.3 Drift and expansion together

For one observer clock impose both the constant-rate interpolation and the FLRW relation $\dot z=(1+z)H_0-H(z)$. [Book 06](BOOK_06_EVOLUTION_FORGETTING_AND_TIME.md#eliminating-the-si-rate-against-expansion) shows why the [equality of the two drifts](../03_FORMALIZATION/D0/Bridge/RedshiftExpansionArchiveCoupling.lean#L43-L70) is an input (`D0-REDSHIFT-DRIFT-EXPANSION-COUPLING-001`). On the observed range $z>0$ take $H(z)>0$ and a common sound horizon $r_d>0$. Then

$$
\frac{H(z)}{1+z}=H_0-\rho\log\varphi,\qquad
\frac{D_H}{r_d}=\frac{C}{1+z},\qquad C=\frac{c}{r_d(H_0-\rho\log\varphi)}.
$$

Thus $\varphi$ disappears from the shape fitted with free $C$. The Lean premise `sameDrift` ranges over every real $z$. It does not identify $H(0)$ with $H_0$. If the two laws apply at zero and $H(0)=H_0$, they give $0=\rho\log\varphi$, hence $\rho=0$. The six positive redshifts alone cannot test this normalization.

The [D0-RDEC-01 protocol](../05_EXPERIMENTS/COUPLED_REDSHIFT_EXPANSION/D0_RDEC_01_PROTOCOL.md#frozen-inputs-and-statistic) uses the drift verdict and the same six radial measurements as [§08.51.1](#08511-two-tests-of-the-redshift-proposal). Only the six distances enter this $\chi^2$. Replace the step vector by $g_i=1/(1+z_i)$ in the fit. [The result](../05_EXPERIMENTS/reports/redshift_drift_expansion_coupled.md#3-real-data-verdict) is $C=31.78441\pm0.19922$ and $\chi^2=132.01316$ on five degrees of freedom ($p\simeq8.90\times10^{-27}$). The first five measurements alone give $C=33.42512\pm0.24718$ and $p\simeq0.179$. The [held-out residual](../04_CERTIFICATES/vp_redshift_drift_expansion_coupled.py#L143-L172) at $z=2.33$ is $-11.21$ standard deviations, including calibration uncertainty. Rejection of this coupled model depends on the Lyman-$`\alpha`$ point in the same survey (`D0-REDSHIFT-DRIFT-EXPANSION-COUPLED-PASSPORT-001`).

**If the rate varies.** For the [variable-rate relation](../03_FORMALIZATION/D0/Bridge/RedshiftExpansionArchiveCoupling.lean#L115-L135), identify the two instantaneous drifts on the same clock, $\rho(z)\log\varphi=\dot z/(1+z)=H_0-H(z)/(1+z)$. Over an interval where this law holds with continuous rate, the exponent of $\varphi$ in the change factor for $1+z$ is $`\int_{t_1}^{t_2}\rho(z(t))\,dt`$. Set $D_H=c/H(z)$ and $X(z)=(1+z)D_H/r_d$. Then $`(r_d/c)\log\varphi\,\rho(z)=H_0r_d/c-1/X(z)`$. The [retrospective check](https://github.com/gvakhrushev/d0_15/blob/7d529b70bf5b4827c243f81144e829e5815d850c/02_REGISTRY/audit_2026_12_29/inputs/drift_control.py#L62-L88) uses a common $r_d$ and the diagonal radial covariance. For six Gaussian means the joint region with sum of squared standardized errors at most 25 has outside probability $e^{-25/2}(1+25/2+25^2/8)<0.000342$. Here all six means are being bounded without fitting $C$.

Write $x=X(0.934)$ and $y=X(2.33)$. The estimates and their errors are $34.11865\pm0.38882$ and $28.74305\pm0.33654$. Applying Cauchy–Schwarz to the deviations bounds the error in $x-y$ by $5\sqrt{\sigma_x^2+\sigma_y^2}$. With the [unrounded inputs](https://github.com/gvakhrushev/d0_15/blob/7d529b70bf5b4827c243f81144e829e5815d850c/02_REGISTRY/audit_2026_12_29/inputs/DriftBound.lean#L13-L68) this gives $x-y>2.79$ and the separate bounds $0<x<36.2$, $0<y<30.5$. Throughout the region

```math
\frac{r_d}{c}\log\varphi\,\big(\rho(0.934)-\rho(2.33)\big)=
\frac{x-y}{xy}>\frac1{400}.
```

To apply `signed_rate_test` above, take $p=\rho(0.934)$, $q=\rho(2.33)$ and $k=(r_d/c)\log\varphi$. The lemma’s parameter `C` stands for $H_0r_d/c$. The constant fitted to the six distances stands for $c/[r_d(H_0-\rho\log\varphi)]$ under the constant-rate hypothesis. The algebra does not calibrate $H_0r_d/c$ or fix the two signs separately. The Gaussian assumptions and observational inputs are external to the linked proof.

**Clock and response.** [Rescaling the duration](../03_FORMALIZATION/D0/Bridge/RedshiftSITickCalibrationNoGo.lean#L39-L87) preserves internal ratios (`D0-REDSHIFT-SI-TICK-CALIBRATION-NOGO-001`). For $\rho>0$ the primary duration limit in [§08.51.2](#08512-repeated-observations) exceeds $2.36\times10^{37}$ times the [electron time](BOOK_03_FINITE_ACTION_OPERATORS_AND_SCENE_DYNAMICS.md#03191-from-the-electron-slot-to-si-units) $h/(38m_ec^2)$. See [the conversion](BOOK_06_EVOLUTION_FORGETTING_AND_TIME.md#calibrating-the-tick-in-seconds). This rules out identifying those ticks under that interpolation. Finally $1-z/(1+z)=1/(1+z)$. Interpreting the substituted fraction as a measured dark response would require [`MeasuredDarkResponseRepresentation`](../03_FORMALIZATION/D0/Bridge/RedshiftExpansionArchiveCoupling.lean#L96-L113) (`D0-EXPANSION-DARK-RESPONSE-COUPLING-001`). The [manifest](../05_EXPERIMENTS/COUPLED_REDSHIFT_EXPANSION/d0_rdec_01_manifest.json) supplies no independent measurement of it.

### 08.51.4 Local pressure, capacity and density

Let $\theta_n(x)$ denote the local expansion rate at site $x$ and step $n$. For feedback and capacity pressures at that step, adopt the [unit-step update](../03_FORMALIZATION/D0/Gravity/LocalPressureCapacityDynamics.lean#L28-L51) with one $\kappa>0$,

$$
\theta_{n+1}(x)=\theta_n(x)+\kappa[P_{\rm fb}(x)-P_{\rm cap}(x)] .
$$

Balance preserves any current rate. For $\theta_n>0$ a capacity excess slows expansion. It stops expansion in one step at $P_{\rm cap}-P_{\rm fb}=\theta_n/\kappa$ and [reverses it](../03_FORMALIZATION/D0/Gravity/LocalPressureCapacityDynamics.lean#L61-L104) above that value. Two sites have equal increments exactly when their pressure differences agree (`D0-LOCAL-PRESSURE-CAPACITY-DYNAMICS-001`). The rule gives no map from a density to either pressure.

**A ceiling.** For $\rho_{\max}>0$, the pair $(\rho_{\max},\rho_{\max}/2)$ respects a common ceiling and is inhomogeneous. [Lean](../03_FORMALIZATION/D0/Gravity/LocalPressureCapacityDynamics.lean#L107-L137) uses $(0,1)$ under the ceiling 1 and proves homogeneity assuming saturation **everywhere** (`D0-PACKING-LIMIT-HOMOGENEITY-NOGO-001`). The [boundary comparison](../03_FORMALIZATION/D0/Dynamics/TraceHeatCapacityGravity.lean#L30-L49) underlying [black-hole saturation](../03_FORMALIZATION/D0/Dynamics/TraceHeatCapacityGravity.lean#L67-L77) compares one region's heat content with its boundary capacity. It supplies no pointwise density. See [§07.50](BOOK_07_GRAVITY_LIMIT_AND_FINITE_GEOMETRY.md#0750-capacity-rank-and-unitarity) for the normalization.

**How an inhomogeneity grows in one model.** On $N>0$ sites the [entropy flow](../03_FORMALIZATION/D0/Cosmology/EntropyArchiveFlow.lean#L18-L32) preserves mass and homogeneity. This fixes homogeneous inputs as in [§08.37](#0837-results-available-for-a-transfer) (`D0-COSMO-ENTROPY-FLOW-FIXED-POINT-001`). The fixed-point proof needs only the two preservation laws. To test stability one must specify an update.

For a nonzero [zero-sum mode](../03_FORMALIZATION/D0/Cosmology/ZeroMeanModes.lean#L14-L51) $v$ there is a negative component as well as a positive one (`D0-COSMO-ZERO-MEAN-UNDERDENSE-001`). If $Lv=\mu v$ and the linear step on that mode is $I+c\eta L$, then

$$
v+c\eta Lv=(1+c\eta\mu)v,\qquad \lambda=1+c\eta\mu>1\quad(c,\eta,\mu>0).
$$

The [eigenvector identity](../03_FORMALIZATION/D0/Cosmology/LinearizedEntropyFlow.lean#L6-L18) and the [chosen plus sign](../03_FORMALIZATION/D0/Cosmology/EntropyJacobianSign.lean#L6-L24) are the content of `D0-COSMO-JACOBIAN-INSTABILITY-001` and `D0-COSMO-JACOBIAN-SIGN-001`. To apply this to the exponential update of [§08.37](#0837-results-available-for-a-transfer) at density $c\mathbf1$, take a linear score operator $G$. For input $c\mathbf1+\epsilon v$, the weights $u_i=\rho_i e^{s_i}$ have derivative $v+c\eta Gv$. Differentiating $Mu/\sum_i u_i$ subtracts the mean of that derivative, giving $v+c\eta(Gv-\overline{Gv}\mathbf1)$. The displayed multiplier applies if $Gv=\mu v$. The choice of $G$ matters.

For a negative component $v_i$ the three linear densities $c+v_i\lambda^j$, $j=-1,0,1$, stay positive if $c+v_i\lambda>0$. Their reciprocals then have [positive second difference](../03_FORMALIZATION/D0/Cosmology/TransientAcceleration.lean#L52-L81) (`D0-COSMO-TRANSIENT-ACCELERATION-001`). Yet $c+v_i\lambda^k$ eventually falls below [any fixed real bound](../03_FORMALIZATION/D0/Cosmology/InstabilitySaturation.lean#L6-L53), since $\lambda^k\ge1+k(\lambda-1)$ (`D0-COSMO-INSTABILITY-SATURATION-001`). Thus a positive trajectory must depart from that exact geometric law. This argument leaves the subsequent mechanism open.

**Check the matrix.** The [cycle experiment](../04_CERTIFICATES/vp_archive_friedmann_instability.py#L57-L107) uses $I+0.1L$ with the cycle Laplacian. The [printed line mentioning](../04_CERTIFICATES/vp_archive_friedmann_instability.py#L258-L265) $`L^+`$ refers to a different operator. At level 8 there are ten sites. The alternating vector has eigenvalue 4 for $L$ and $1/4$ for its pseudoinverse. The multipliers are $1.4$ and $1.025$. With $c=1$ the code sets the initial underdensity to $1/(2\lambda)=5/14$. This gives the triple $(73/98,9/14,1/2)$ with reciprocal second difference $152/657$.

The [30 updates](../04_CERTIFICATES/vp_archive_friedmann_instability.py#L122-L168) on cycles of sizes $7,10,15,23$ use a floor of $0.1$ with mass correction. The reported `saturation_idx` is the first sampled index with an absolute gap above $0.01$ between corrected and linear density at one site. The test of [ten positive coefficients](../04_CERTIFICATES/vp_archive_friedmann_instability.py#L169-L175) uses only the linear multiplier. A gap does not establish return to homogeneity.

**Which lower bound?** The [flow record](../03_FORMALIZATION/D0/Cosmology/EntropyArchiveFlow.lean#L21-L25) allows the floor to depend on the input. For example, on two sites send $(x,y)$ to $(x/2,y+x/2)$ if $0<x<y$ and leave it unchanged otherwise. This preserves mass, homogeneity and positivity. From $(1,2)$ the smaller component tends to zero.

Now require a single $b>0$ with $\rho_{k,i}\ge b$ for every step and site. The [volume estimate](../03_FORMALIZATION/D0/Cosmology/ArchiveVolumeBounds.lean#L25-L87) gives

$$
V_k=\frac1N\sum_i\frac1{\rho_{k,i}}\le\frac1b.
$$

Hence $\Delta^2 V_k\ge\epsilon>0$ cannot hold forever. Summing twice would give $V_k\ge V_0+k\Delta V_0+\epsilon k(k-1)/2$ (`D0-COSMO-VOLUME-FLOOR-BOUND-001`). The second difference can still be positive at every step. At two sites take densities $1\pm(1+2^k)^{-1/2}$. The lower bound $1-1/\sqrt2$ holds for $k\ge0$ and $V_k=1+2^{-k}$ gives $\Delta^2 V_k=2^{-k-2}$.

For the weighted matrix $A$ of [§08.37](#0837-results-available-for-a-transfer), a constant diagonal $L_{ii}=d\ne0$ gives [the trace ratio](../03_FORMALIZATION/D0/Geometry/ConformalLaplacianTrace.lean#L39-L59) $`V_k=\operatorname{Tr}A/(Nd)`$ at that step (`D0-COSMO-CONFORMAL-TRACE-001`). The trace here is of $A$ itself. Converting this statistic to a physical volume or the acceleration of the local pressure model needs a separate measurement law.

### 08.51.5 What a second measurement adds

The [local representation](../03_FORMALIZATION/D0/Bridge/LocalRaychaudhuriRepresentation.lean#L76-L96) on a set of sites supplies $\kappa>0$, real fields and three pointwise equalities,

$$
\kappa P_{\rm cap}=\theta^2/3+\sigma^2+F_{\rm matter},\quad
\kappa P_{\rm fb}=\omega^2+D_{\rm archive},\quad
a_{\rm measured}=\kappa(P_{\rm fb}-P_{\rm cap}).
$$

Substitution gives $a_{\rm measured}=\omega^2+D_{\rm archive}-\theta^2/3-\sigma^2-F_{\rm matter}$ ([proof](../03_FORMALIZATION/D0/Bridge/LocalRaychaudhuriRepresentation.lean#L106-L114), `D0-LOCAL-RAYCHAUDHURI-REPRESENTATION-001`). Here $\sigma^2$ and $\omega^2$ denote the supplied shear and vorticity terms. The record types each as a real number. A physical realization must justify their values, all three equalities, the units and the time step.

Put $F=\theta^2/3+\sigma^2+F_{\rm matter}$ and $D=D_{\rm archive}$. With $\omega^2$ independently known, the net reading is $a_{\rm measured}-\omega^2=D-F$. For unrestricted fields it is unchanged under $(D,F)\mapsto(D+g,F+g)$. On any nonempty set, $(0,0)$ and $(1,1)$ as pairs of constant fields give the same net reading, so [no universal recovery](../03_FORMALIZATION/D0/Bridge/LocalRaychaudhuriRepresentation.lean#L183-L235) of $`D`$ from it is possible (`D0-NET-RESPONSE-DARK-DECOMPOSITION-NOGO-001`).

An independent measurement of $F$ fixes $D$ by [addition](../03_FORMALIZATION/D0/Bridge/LocalRaychaudhuriRepresentation.lean#L238-L251). Starting from acceleration alone, [the recovery formula](../03_FORMALIZATION/D0/Bridge/LocalRaychaudhuriRepresentation.lean#L162-L170) needs $F-\omega^2$ or enough independent data to compute it. Counting the same BAO residual twice supplies no second measurement.

## 08.V16-REMNANT-LIFETIME-GUARDRAIL

The [partition](#0861-relative-and-absolute-changes) has $\Delta B_n>0$, $\Delta^2B_n<0$ and $\Delta^2R_n>0$. The [scalar loop](#0862-logarithmic-derivative-of-a-loop) has $L'>0$ and $L''<0$ in its stated domain (`D0-IM-COSMO-003` and `D0-IM-COSMO-004`). These signs do not determine a stopping event. Prescribe a relative threshold $R_*\ge0$ and assign a time $h/\Lambda_{\rm act}$ per step with $\Lambda_{\rm act}>0$. Continuous interpolation gives

```math
n_*=\log(1+R_*)/\log\varphi,\qquad \tau_*=n_*h/\Lambda_{\rm act}.
```

The first integer step with $`R_n\ge R_*`$ is $`\lceil n_*\rceil`$. For $`R_*=1`$ it is 2, since $`R_1<1<R_2`$. [Book 07 §07.44](BOOK_07_GRAVITY_LIMIT_AND_FINITE_GEOMETRY.md#0744-from-a-fixed-split-to-a-history) explains the missing mass evolution and calibration to retarded time. Choosing $`R_*`$ from a desired lifetime would fit the answer. [`REMNANT-LIFETIME-PASSPORT-TARGET`](../02_REGISTRY/research/D0_V16_ARCHITECTURE_CHANNEL_DYNAMICS_SYNTHESIS.md#L133-L156) remains open.

## 08.52 The extra expanding solution

The **limiting** density can vanish at every loop origin while the energy equation fails. Use [Book 07 §07.53](BOOK_07_GRAVITY_LIMIT_AND_FINITE_GEOMETRY.md#0753-which-equation-is-missing) on a smooth connected region with signature $(+---)$ after the 32 internal and 24 common connection equations. Here $E$ is the metric residual, $`\lambda=\operatorname{tr}_g E/4`$, $`S=E-\lambda g`$, $`\Phi_a=\log\ell_a`$ for $`a=0,15`$, $`b_a=\Box_g\Phi_a`$ and $`b_\pm=b_0\pm b_{15}`$. Write $\Sigma=\Phi_0+\Phi_{15}$ and $D=\Phi_0-\Phi_{15}$. In this section $w$ denotes the origin density in the convention of $W$, so $-2w=4\lambda+3b_+$. It is separate from the pressure ratio of [§08.51](#0851-from-a-window-to-a-measurement). The restricted tests are $S=w=b_-=0$. The target requires $E=0$ and both $b_a=0$.

For $t>0$ use [spatially flat slices](../90_ARCHIVE/d0_closure_2026_12_22/D0_closure_strategy_RU.md#8-вселенная-которая-проходит-тест) with scale factor $a=t^{3/4}$ and $\Phi_0=\Phi_{15}=-\tfrac12\log t$. Thus $H=\dot a/a=3/(4t)$, $|\dot\Phi|^2=1/(2t^2)$ and $b_a=\ddot\Phi_a+3H\dot\Phi_a$. In an orthonormal frame all off-diagonal entries vanish and, without summing over $i$,

$$
 \begin{aligned}
 E_{00}&=3H^2-\tfrac32|\dot\Phi|^2=15/(16t^2),\\
 E_{ii}&=-2\dot H-3H^2-\tfrac32|\dot\Phi|^2=-15/(16t^2),\\
 b_0&=b_{15}=-5/(8t^2),\qquad e^{2\Sigma}=t^{-2}.
 \end{aligned}
$$

Therefore $E=\lambda g$, $b_-=0$ and $4\lambda+3b_+=0$. The [remaining constant](BOOK_07_GRAVITY_LIMIT_AND_FINITE_GEOMETRY.md#one-number-on-each-connected-component) is $C=e^{-2\Sigma}\lambda=15/16$. Already at $t=1$ the two sides of the energy equation are $27/16$ and $12/16$. There is no fitted dark-energy parameter.

**Two resolutions in the replay.** With $M=n^6$, $T=n^{12}$, the [integer comparison](../05_EXPERIMENTS/CausalIntervals/check_price.py#L174-L216) matches $5\cdot6\cdot74\cdot2=4440$ responses across five profiles, six grids, 74 original coordinates and two sides. The [origin density](../90_ARCHIVE/d0_closure_2026_12_22/D0_closure_strategy_RU.md#13-проверка-по-74-показаниям-d0) on the extra branch is about $-8.49\times10^{-7}$ at $n=256$. The finite value approaches zero.

The [first-return test](../05_EXPERIMENTS/CausalIntervals/check_price.py#L201-L237) takes $T=n^{12}\sqrt n$ on the three grids below, with tolerance $9/(8\sqrt n)$. At $n=256$, both sides give about $-0.937501$ on $e^0{}_0$ and $-1.875000$ on $\ell_0$ in the sign of $W$. For the full price divided by the positive gain, reverse the signs. Both magnitudes exceed $9/128$. At the [fixed old address](BOOK_03_FINITE_ACTION_OPERATORS_AND_SCENE_DYNAMICS.md#03274-which-old-address-would-fail-first), the unmatched suffix reaches the following numbers of interior marks on **each** side.

| $n$ | Time column | First scalar |
|---:|---:|---:|
| 16 | 3 | 6 |
| 64 | 6 | 13 |
| 256 | 13 | 26 |

The four diagonal frame entries and two scalar entries fail on these grids. Equalities between the two implementations at the earlier resolution do not establish a limit at the later one.

**Recovering the scalar response.** Apply the [field curve formula](BOOK_04_SPECTRUM_MATTER_AND_FINITE_SELECTOR_THEORY.md#proof-and-the-missing-parallel-component) with $E=\lambda g$ throughout the patch. At $t=1$ the field velocity is $V=(-1/2,-1/2)$, the bend vanishes and $\dot\lambda=-15/8$. Thus $3b=-\dot\lambda V/|V|^2=(-15/8,-15/8)$. The [pinned calculation](https://github.com/gvakhrushev/d0_15/blob/8b224f24bcc900be1c225366dca1ef5257d5f3db/05_EXPERIMENTS/CausalIntervals/check_fields.py#L141-L160) uses the two scales at three starts, recovering $\lambda$ at each from the temporal response and the spatial determinant. At $n=4096$ each side predicts $-1.87500077$ for each component before comparison with the scalar rows.

**Measuring the energy instead.** The [two-leg measurement](BOOK_03_FINITE_ACTION_OPERATORS_AND_SCENE_DYNAMICS.md#03275-read-the-field-equations-before-the-return) uses the unchanged deliveries. At $n=65536$ the [separate reconstructions](https://github.com/gvakhrushev/d0_15/blob/8b224f24bcc900be1c225366dca1ef5257d5f3db/05_EXPERIMENTS/CausalIntervals/check_delivery.py#L149-L174) give $E_{00}=0.937499999741$ to the displayed precision on either mark. The limiting temporal response of $W$ at the centre is $-E_{00}=-15/16$, whereas the first-return tolerance tends to zero. This explains the failure under the [full test](BOOK_07_GRAVITY_LIMIT_AND_FINITE_GEOMETRY.md#0757-a-worked-test-of-the-gravity-claim). The three restricted equations alone would keep this branch.

### Controls with identical stress or zero trace

At $a=t^{1/3}$ put $v=\log t$, $c=\sqrt2/3$. Compare the histories $c(1,v)$ and $c(\cos v,\sin v)$. Their values and first derivatives agree at $t=1$. For either history $|\dot\Phi|^2=c^2/t^2$ and spatial gradients vanish. Hence $3H^2=\tfrac32|\dot\Phi|^2=1/(3t^2)$ and the spatial residuals vanish too. Both solve the metric equations. On homogeneous fields $\Box_g=\partial_t^2+t^{-1}\partial_t=t^{-2}\partial_v^2$. The line solves both wave equations. The circle gives $b=-\Phi/t^2$, with $\Phi\cdot b=-2/9$ at the centre. The [fixed rotation](../90_ARCHIVE/d0_closure_2026_12_22/d0_closure_checks.py#L49-L89) preserves this scalar. Compare [the two field conventions](BOOK_04_SPECTRUM_MATTER_AND_FINITE_SELECTOR_THEORY.md#comparing-the-two-field-conventions) in logarithmic coordinates. [Identical circular readings along a clock](BOOK_09_GRAVITATIONAL_WAVES_AND_QUANTUM_INTERFEROMETRY.md#identical-fields-along-a-clock) can also occur with different spacetime gradients.

At $a=\sqrt t$ with constant fields, $b=0$ and $w=0$ while $E_{00}=3/(4t^2)$ and $E_{ii}=1/(4t^2)$. Three coordinate normals see no mixed defect. The [tilted section](BOOK_07_GRAVITY_LIMIT_AND_FINITE_GEOMETRY.md#nine-mixed-readings) detects $E_{00}+E_{ii}=1/t^2$.

For the [spatial test](../90_ARCHIVE/d0_closure_2026_12_22/d0_closure_checks.py#L49-L89) take $e=\operatorname{diag}(1,f,f,1)$ with $\log f=-3(x^2+y^2)/64$ and $\Phi=(x/4,y/4)$. The coordinate components $`\operatorname{Ric}_{xx}=\operatorname{Ric}_{yy}=-(\partial_x^2+\partial_y^2)\log f=3/16`$ match $3\partial_i\Phi\cdot\partial_i\Phi$ for $i=x,y$. The Gaussian curvature of the spatial two-metric is $3/(16 f^2)$. [Omitting the sign conversion](../05_EXPERIMENTS/CausalIntervals/check_price.py#L127-L135) for rotations changes at least one of the [48 connection rows](../05_EXPERIMENTS/CausalIntervals/check_price.py#L183-L200) at $`n=16`$.

### Why the relative current matters

With only $S=w=0$, the [divergence identity](BOOK_07_GRAVITY_LIMIT_AND_FINITE_GEOMETRY.md#one-number-on-each-connected-component) gives $`dq=-\tfrac32 e^{-2\Sigma}b_-\,dD`$ for $q=e^{-2\Sigma}\lambda$. Where $dD\ne0$, use $D$ as a coordinate. Derivatives along its level sets vanish, so $q=F(D)$ locally and $b_-=-\tfrac23 e^{2\Sigma}F'(D)$. The function need not be common to disconnected patches.

For [a local counterexample](../90_ARCHIVE/d0_closure_2026_12_22/D0_closure_strategy_RU.md#10-если-не-проверять-отношение-мерок) prescribe $\lambda=k e^{2\Sigma}D$ with $k\ne0$. On spatially flat homogeneous slices set $\dot\Sigma=u$, $\dot D=v$ and start with $H=1$, $\Sigma=D=v=0$, $u=2$. Here $dD=0$ initially. The following smooth system specifies the evolution directly, without dividing by $v$,

$$
 \dot H=-3(u^2+v^2)/4,\qquad
 \dot u=-3Hu-4\lambda/3,\qquad
 \dot v=-3Hv-2ke^{2\Sigma}/3 .
$$

The [symbolic check](../90_ARCHIVE/d0_closure_2026_12_22/d0_closure_checks.py#L286-L305) verifies propagation of the initial constraint. Indeed $\dot\lambda=2u\lambda+k e^{2\Sigma}v$, so

$$
\frac{d}{dt}\left(3H^2-\tfrac34(u^2+v^2)\right)
=6H\dot H-\tfrac32(u\dot u+v\dot v)=\dot\lambda .
$$

Thus $E_{00}=\lambda$ and $E_{ii}=-\lambda$ by the equation for $\dot H$. Also $b_+=\dot u+3Hu=-4\lambda/3$, so $S=w=0$ persists. Yet $b_-=\dot v+3Hv=-2ke^{2\Sigma}/3$. The initial energy is correct and $\ddot D=-2k/3$ already at that instant.

The extra expanding branch fails the energy equation. Bending the line into a circle preserves the stress and changes the wave equations. This last example passes the initial energy test but fails the relative current test. An expansion curve alone cannot choose among these equations.

## Sources and scope

The [compatibility entry](../04_CERTIFICATES/vp_cmb_ns_smoothing_undetermined_nogo.py) runs the [shared calculation](#0849-rank-heat-and-the-cmb-proxy) once per invocation. Count it once as evidence. In [§08.51](#what-fixes-a-pressure-ratio), the [coordinate check](../04_CERTIFICATES/vp_phason_archive_capacity_redshift.py#L8-L21) tests $\varphi z w=1+z$ for $n=1,\ldots,16$ and samples the small positive times $1/2,1/5,1/10,1/20$. The [large-time check](../04_CERTIFICATES/vp_phason_wz_explicit_function.py#L47-L54) uses $s=60$. Limits require the formula.

Continue to [Book 09](BOOK_09_GRAVITATIONAL_WAVES_AND_QUANTUM_INTERFEROMETRY.md#0900-three-kinds-of-evidence) for the distinction between a response, a detector and a comparison with data.

[^b08-8]: See [the wall model](BOOK_04_SPECTRUM_MATTER_AND_FINITE_SELECTOR_THEORY.md#0442-mesons-as-phason-domain-walls) (`D0-QUASI007-MESON-PHASON-DOMAIN-WALLS-001`), [the oriented loop](BOOK_04_SPECTRUM_MATTER_AND_FINITE_SELECTOR_THEORY.md#0445-ckm-k-class-and-oriented-cp-area) (`D0-QUASI009-CKM-PHASON-HOLONOMY-001`) and [the transfer matrix](#08123-what-a-gap-label-would-require). The three finite models do not compute the proposed topological labels.
