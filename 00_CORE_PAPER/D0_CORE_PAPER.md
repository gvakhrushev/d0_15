# D0 Core Paper · Finite comparisons and conditional transport

> **Research draft.** `GR_closed=false`. This reading guide grants no scientific acceptance.

**Abstract.** Which comparisons survive a change of apparatus?
Given a verified representation, equality of represented records is
equivalent to agreement on all admitted future tests. For a family of
linearized measurements with a right inverse, a vanishing weighted norm
of the gain-normalized price implies a vanishing source if the error
between this normalized price and the pulled-back source also vanishes
at the scale of the lift.
We illustrate how to check that bound from a truncated series and why
an unweighted error can be misleading. The torus coding, the FLRW metric
and the sphere spectrum enter separate models. Their selection from the
same finite records remains open.

The [gravity argument](../02_REGISTRY/research/D0_GR_CLOSURE_ARCHITECTURE.md#two-exchanges-and-prior-start-verdict) uses one family of paid histories.
The conditional theorem in [GRFinish.lean](../02_REGISTRY/gr_assembly/GRFinish.lean#L134-L206)
combines the limit, admission and work hypotheses. Deriving these
from the verification process remains open. The proposed application awaits
[external scientific review](../02_REGISTRY/STATUS_BOARD.md).
The [supporting modules](../03_FORMALIZATION/D0/GRClosure/README.md)
use their own types and hypotheses. The table identifies what each
part of this revision of the [proposed paper](https://github.com/gvakhrushev/d0_15/blob/3b162c2f9b1b9a0f0543385dbc21a6a36104d020/00_CORE_PAPER/D0_CORE_PAPER.md) establishes.

| Result | Examples | Scope |
| --- | --- | --- |
| Verification and representation | §§1, 5–6. Future profiles, golden coding, KL prefix-code rigidity, prospective `Cost - Info` arrow | A specified protocol or a chosen symbolic system |
| Conditional transport | §§2, 4, 6. Price determinant, lift, $74 \to 32 + 42$ Schur bridge, mesh and chart estimates | The hypotheses include the comparison maps or the bounds needed to use them |
| Algebraic identities | §§3, 6. Quaternion brackets, 256-term Lichnerowicz Clifford contraction, commuting 12D SM gauge on $\mathcal{H}_{16}$, Albert $E_6$ $\mathbb{Z}_6$ kernel | Relations in specified rings, modules and differential algebras |
| Analysis and geometry | §§5–6. Non-flat curved Spin-Dirac $D_e$, local Seeley–DeWitt $a_2(x) = -\tfrac{1}{3}R(x)$, contracted Bianchi, Spin-Dirac matter Ward, Cassini PPN check | Proofs for the stated coding, metric family and spectral series |

## 1. Which information survives a step?

An independent observer must be able to repeat the required comparison
from the preparation, permitted operations and retained record. Fix a
preparation and let a question consist of a finite word of permitted
actions followed by a test. With a verification of this empirical theory
as input, `verified_answers_iff` in
[RecordProfile](../03_FORMALIZATION/D0/Condensed/RecordProfile.lean)
applies [VerificationCore](../03_FORMALIZATION/D0/Foundation/VerificationCore.lean).
Two represented records coincide exactly when every such question gives
the same answer. For a continuous surjection from a compact space to a
Hausdorff space, `continuous_readout_iff` gives a practical test. A
continuous answer has a unique continuous decoder precisely when it is
constant on each fibre of the retained data.

A concrete instance is [the archive reader](../03_FORMALIZATION/D0/Condensed/RecordTransfer.lean).
For a known budget $h\ge2$, put $r=1/\varphi$. Assume deletion of the first
letter agrees with the shift on the visible suffix. With closed coordinate
error $\varepsilon\ge0$ and one exact bit, the answers to all finite
programs can be recovered precisely when $2\varepsilon<r^{h+1}$ (`archive_sharp_bit`).
At equality three distinct cuts can share a noisy coordinate value.
A bit can distinguish only two. This result concerns the specified observations and
budget. It leaves open the cost of reading that bit.

The smaller record `M1VerificationSystem` in
[M1RealizationBoundary](../03_FORMALIZATION/D0/GRClosure/M1RealizationBoundary.lean)
allows the two readers to use the same function. Its involutive return
preserves that reading. Its separate forward step is unrestricted.
In `finite_step_erases_reading` two states give different readings and
then become identical. On the plane, `contractive_step_mulVec` identifies
a step with determinant $1/4$. Even the integer identity matrix of
determinant one fixes two distinct integer vectors. These examples limit
what follows from the smaller record. They leave the requirements of
independent preparation and retained comparison under full M1 open.
The torus, its integer automorphism and any fixed-point restriction need
their own justification.

The golden partition $\varphi^{-1}+\varphi^{-2}=1$ follows from
$\varphi^2=\varphi+1$. In
[M1InvolutiveReturn](../03_FORMALIZATION/D0/GRClosure/M1InvolutiveReturn.lean)
the ratio of two copies of the same positive step is one and reciprocal
scale factors cancel. A physical propagation speed would also require
a reason to use these scales for space and time. The return estimate has
explicit inputs. If $\lVert T_n^2-I\rVert\le C h_n^2$, $h_n\to0$ and
$0\le l_n\le M$, then $(1+l_n)\lVert T_n^2-I\rVert\to0$.

## 2. Recovering the full source

At one stage of [CoreFamily](../03_FORMALIZATION/D0/GRClosure/CoreFamily.lean)
let $P:V\to W$ project variations and let $L:W\to V$ satisfy $PL=I$.
Write $p$ for the paid covector on $V$, $s$ for the source on $W$ and
$g>0$ for the gain. Suppress the stage index in the definitions

$$
u=g^{-1}p,\qquad b=s\circ P,\qquad e=u-b,\qquad w=1+\lVert L\rVert .
$$

The work hypothesis gives $w_n\lVert e_n\rVert\to0$ along each history.
The triangle inequality gives
$w_n\lvert\lVert u_n\rVert-\lVert b_n\rVert\rvert\le w_n\lVert e_n\rVert$.
Thus the two weighted norms vanish together. Since $s=b\circ L$,
$\lVert s\rVert\le \lVert b\rVert\lVert L\rVert$. This is the step from
`transfer` to `recoverSource`. On the real line take $P_n=1/n$,
$L_n=n$, $s_n=1$ for $n\ge1$, interpreting each coefficient as a linear
map. The pullback goes to zero while the source stays fixed. The weight
detects this failure.

The theorem `CoreFamily.sameFamily` also needs a reading equivalence,
issuance rules, a curved solution, an off-shell history and a bound from
counting. The forward limit turns a vanishing source into a solution.
The reverse construction starts with a solution and supplies a candidate
history with the required readings. The proof uses both directions.

For a second apparatus, `FamilyMorphism` requires inverse maps on
histories and fields, preservation of issuance, convergence, curvature,
solutions and positivity of the gain, and two-sided bounds on the
weighted normalized price. These data transport the conclusion.
A physical application still has to identify the actual gain, norm, full
source, clock and work on the same history. Compare all 74 coordinates
in both signs, the 32 internal equations, the remaining 42 equations
and both limits with the
[two-pass construction](../02_REGISTRY/research/D0_GR_CLOSURE_ARCHITECTURE.md#complete-price-and-both-derivation-directions).
The [42-component example](../03_FORMALIZATION/D0/GRClosure/Curved4DRealization.lean)
repeats a convergence predicate across probe indices. Matching the index
counts alone cannot supply the physical comparisons.

### A sufficient estimate for a finite readout

The theorem [`D0.Condensed.SectionOperator.work_of_row_error`](../03_FORMALIZATION/D0/Condensed/SectionResidual.lean)
uses `row_error` from [SectionCriterion](../03_FORMALIZATION/D0/Condensed/SectionCriterion.lean)
to supply the `residual` field of `CoreFamily.Work`. Fix one history and
$0<\alpha\le1$.
Suppose that on **every** unit vector $v\in V_n$ the absolute error
$|e_n(v)|$ is at most the magnitude of the tail after $N_n$ terms of a series
$\sum_j a_{nj}x_{nj}(v)$. Assume $a_{nj}\to0$ as $j\to\infty$ at fixed $n$,
$|a_{nj}|\le d_n$ for $j\ge N_n$, and
$\sum_{j<m}|x_{nj}(v)|^\alpha\le B_n$ for every $m$ and every such $v$,
with $B_n,d_n\ge0$. The lemma `row_error` bounds each tail uniformly.
Taking the operator norm gives

$$
(1+\lVert L_n\rVert)\lVert e_n\rVert
\le (1+\lVert L_n\rVert)d_n B_n^{1/\alpha}.
$$

If the right side tends to zero for every history, this supplies the
residual estimate. Together with positive gains and the right-inverse
identities, this gives `Work`. The call to `CoreFamily.sameFamily` still
requires `Admission` and `Limits` for that same family. See
`sameFamily_of_row_error` for the full application.

For instance, with $\alpha=1$ and weights bounded by
$8/(j+1)$ as in [SectionChannels](../03_FORMALIZATION/D0/Condensed/SectionChannels.lean),
it suffices that $(1+\lVert L_n\rVert)B_n/(N_n+1)\to0$.

The scale matters even for one row. On the real line take $N_n=n$,
$x_{nj}(v)=v$ at $j=n$ and zero elsewhere, and $a_{nj}=8/(j+1)$.
For $|v|\le1$ we may take $B_n=1$. Set $P_n=1/(n+1)$, $L_n=n+1$,
$u_n=0$ and $s_n=-8$, again writing maps by their coefficients.
The tail equals $e_n(v)=8v/(n+1)$. It vanishes uniformly on the unit
ball, yet the weighted error tends to eight and the source stays
nonzero.

Why fix the readout independently? Take $\alpha=1$, $N_n=1$ and let the
only nonzero terms be $a_{n1}=1$ and $x_{n1}(v)=e_n(v)$. Taking $d_n=1$
and $B_n=\lVert e_n\rVert$ now turns the proposed rate into the very
residual estimate we wanted to prove. A physical application needs a
bound from the allowed observations and the cost of the cut on the same
preparation. That step remains open.

Row decay is a sufficient input to the section theorem used here. For
a scalar tail bound alone, bounded tail coefficients suffice by absolute
summability of the input. For example the constant row $a_j=1$ admits
that bound although its coefficients never decay.

### What can two reports establish?

For [reports on the same probes](../03_FORMALIZATION/D0/Condensed/TwoVerifierReproducibilityDescent.lean),
agreement means $v_i(a)=v_j(a)$ for every $i,j,a$. Disagreement is
possible exactly when there are at least two indices, at least one
probe and at least two available answers. Whenever an index exists,
comparing every report with that one suffices. If all reports repeat
the same incorrect answer, every equality still holds.

A specific choice of probes gives a stronger interpretation. Take an
effective epimorphism $\pi:S\to T$ of light profinite spaces and a
continuous $f:S\to Z$. On each pair $(s,s')$ with $\pi(s)=\pi(s')$,
return $f(s)$ and $f(s')$. Agreement on **all** pairs is equivalent
to a unique continuous factorization $f=g\circ\pi$. The two reports
here evaluate one function. The premise that the observer can compare
all such pairs requires its own justification.

The [four-coordinate example](../03_FORMALIZATION/D0/Condensed/CondensedGRFinishRealization.lean)
uses a different test. At stage $n$ it takes a supplied vector $z_n$
and sets a budget of one if $|z_{n,\mu}|\le 1/(n+1)$, zero otherwise.
For counts $1$ and $0$ the reading is possible precisely at budget one.
Thus the encoder has already decided the comparison. For $z_n=(1,0,0,0)$
the first two directions give different verdicts at $n\ge1$.
Both signs return the same verdict within each direction.

Use the maximum norm, project $(w,u)$ onto $w$ and lift $w$ to $(w,0)$.
At gain one the normalized functional is $z_n\cdot w+2^{-n}u$.
Its difference from the pullback vanishes on every lifted vector.
On $(0,1)$ it attains its norm $2^{-n}$. For the row estimate take
$\alpha=1/2$, $a_{nj}=2^{-j}$ and $x_{nj}(w,u)=u$ at $j=n$, zero
elsewhere. On unit vectors the budget is one and the tail from $n$
is $2^{-n}u$. The lift has norm one, so the weighted error is $2^{1-n}$.

Stationarity is equivalent to $z_n\to0$. Issuance requires every
stage to pass. Taking $z_0=(2,2,2,2)$ and $z_n=0$ for $n>0$ separates
the two. The [finite checks](../04_CERTIFICATES/vp_track33_two_verifier_condensed_gr_finish.py)
also test the radial identity $rf'+f-1+\Lambda r^2=0$ for the Kottler
profile. The same parameters allow both a zero and a nonzero vector.
To identify this example with the two-pass family one would need to
derive the vector from the physical equations and justify the allowed
comparisons before and after the cut on the same history.

### Which distinctions reach each reader?

The [comparison examples](../03_FORMALIZATION/D0/Condensed/TwoVerifierContradictionSeams.lean)
show why the available tests matter. A mode can grow without a uniform
bound as its frequency increases and still satisfy a bound on a fixed
frequency band. Invariance under every permutation within a fiber forces
constancy there by exchanging two points. Invariance under one permutation
can miss a pair. A saturating counter loses a periodic bit that a finite
cyclic counter can preserve.

Consider the [two late questions](../01_BOOKS/BOOK_01_CONDENSED_FOUNDATIONS_AND_GRAPH_BIRTH.md#how-much-do-local-records-save).
Each reader can choose the address after receiving the message.
The price reader must get the whole price word $Y$ right. The second
reader at site $i$ also knows the first sign and local old data.
Fix $Y$ and set all first signs to minus. Two old histories that look
the same locally but require opposite second signs must induce different
messages. Form a graph with one vertex per old observation available to
the sender and an edge for each such conflict. A loop makes the task
impossible. Otherwise [the exact minimum](../03_FORMALIZATION/D0/Condensed/ResourceClosedChannelBound.lean)
is $2^N\chi$, where $\chi$ is the chromatic number. The price questions
separate the $2^N$ words. Sending the word and one color suffices for
both choices of each first sign. At the binary budget the price decoder
must be a bijection. The derivation takes the rights of access as inputs.

### Can a bit stream determine stationarity?

In the [42-coordinate model](../03_FORMALIZATION/D0/Condensed/CondensedGRFinish42Realization.lean)
all 148 responses can agree at every stage while stationarity differs.
Set every coordinate except the first to zero. Use $2/(n+1)$ in the
first history and $2$ in the second. Both fail the same threshold checks
at every stage. Only the first converges to zero. Neither history passes
issuance. On issued histories the limit is already forced.

Even an adaptive detector with the entire public transcript cannot
classify every unrestricted history with a uniformly finite output
alphabet and bounded private memory. The [proof by contradiction](../03_FORMALIZATION/D0/GRClosure/README.md#can-a-future-choice-bypass-the-bound)
replaces selected small inputs with a fixed positive amplitude while
preserving every response. Conversely, a one-bit output works with
two counters whose ranges grow arbitrarily slowly. Accumulate nested
threshold tests of the current maximum norm over a block and report
the previous block one level at a time. Every fixed level eventually
passes on every later block exactly when the sequence tends to zero.
The criterion uses the infinite record. It gives no finite stopping time
and assumes access to the current magnitude and a known memory schedule.
The [finite replay](../04_CERTIFICATES/vp_track35_resource_closure_and_42_realization.py)
compares the register updates with direct block comparisons.

### Can the old letter test the missing energy?

On the [reduced equations](../01_BOOKS/BOOK_07_GRAVITY_LIMIT_AND_FINITE_GEOMETRY.md#one-number-on-each-connected-component)
the [contracted scalar balance](../03_FORMALIZATION/D0/Condensed/MissingEnergyBianchiClosure.lean)
leaves $\lambda=C e^{2\Sigma}$. The expanding example with $C=15/16$
passes that balance. The five statements in the original conjunction
have separate hypotheses. In particular, the curve argument takes
one exact zero as input.

Consider instead the [two crossed submissions](../01_BOOKS/BOOK_03_FINITE_ACTION_OPERATORS_AND_SCENE_DYNAMICS.md#03274-which-old-address-would-fail-first)
at the last interior address of a paired list. If the unmatched suffix
exceeds one block, the bit at the turn is identical on the two inputs
and the required old letters differ. Any reader with the same remaining
evidence must fail on one of them. At later issues the two exchanges
give a separate way to test the returned old letter.

Apply the bound to each of the two ordinary changes of one scale.
A [weighted sum of these changes](../01_BOOKS/BOOK_07_GRAVITY_LIMIT_AND_FINITE_GEOMETRY.md#testing-the-scalar-current-with-two-unit-changes)
recovers the exact logarithmic derivative before thresholds. With the
stated gain and rounding bounds the tested current has zero divergence
in the limit. The identification of this current uses the independent
internal equations on the regular lift. If either continuous scalar
residual were nonzero somewhere, a test supported where it has fixed
sign would contradict that limit. With the trace-free and scale
equations this forces the full tensor residual to vanish.

The [finite identities and bounds](../03_FORMALIZATION/D0/Condensed/CondensedTwoVerifierGRMasterBridge.lean)
and the [passage to the limiting current](../03_FORMALIZATION/D0/GRClosure/README.md#which-current-is-actually-checked)
are separate steps. The latter is an analytic argument. Transferring
the result to the separate 42-coordinate example still requires its
physical measurement map.

### Can chord readings distinguish curvature from clock errors?

With two uncalibrated devices, even the entire symmetric record can
agree for a flat geometry and a geometry of positive constant curvature.
The latter can label radial times by $S(t)=\sin(\sqrt k t)/\sqrt k$
and direct chords by $2S(D/2)$. Both clocks have unit initial rate.
For equal labelled radii every direct chord then has exactly the flat
reading. A reader restricted to these data would have to report both
zero and $12k$ for the scalar curvature.

The [finite identity](../03_FORMALIZATION/D0/Condensed/CausalIntervalAndGeodesicCurvatureClosure.lean)
also gives a separating observation for this pair of models.
[Unequal radii](../01_BOOKS/BOOK_07_GRAVITY_LIMIT_AND_FINITE_GEOMETRY.md#when-the-radial-and-chord-clocks-differ)
distinguish them. In the more general cubic error model, one clock
shared by both operations can instead be tested using an existing
relation among the 21 chords. A physical interpretation requires
independent evidence for the clock model and the available comparisons.

## 3. Algebraic identities and their limits

* [Q8EYMBianchi](../03_FORMALIZATION/D0/GRClosure/Q8EYMBianchi.lean)
  computes $[i,j]=2k$ and its cyclic analogues. For the trace expression
  $(1-D/4)F^2$, vanishing forces $D=4$ when $F^2\ne0$. For $F^2=0$
  any dimension passes this test. The divergence identity for a linear
  combination takes the two vanishing divergences as inputs.
  Specifically, `eym_bianchi_compatibility` uses linearity of a map
  $V\to V$. Constructing the curvature, the stress tensor and a conserved
  Yang–Mills source on the physical fields remains a separate task.
* [CliffordSpinLorentz](../03_FORMALIZATION/D0/GRClosure/CliffordSpinLorentz.lean)
  checks a determinant, the kernel $\lbrace\pm I\rbrace$ and Clifford relations.
  Surjectivity onto the intended Lorentz group needs a separate argument.
  Match the signature $(+---)$ to the opposite convention in the
  [coframe construction](../03_FORMALIZATION/D0/Condensed/CoframeCovarianceTower.lean).
* [R5CliffordFockDichotomy](../03_FORMALIZATION/D0/GRClosure/R5CliffordFockDichotomy.lean)
  separates the calculation with a fixed factor $1/5$ from the freedom
  to rescale a rational factor. An arithmetic identity alone leaves the
  selection of that normalization open.
* [ConnesSpectralTripleTorus](../03_FORMALIZATION/D0/GRClosure/ConnesSpectralTripleTorus.lean)
  checks $\gamma_5$ identities, a matrix norm estimate and the vanishing
  of a double commutator by the Leibniz rule. In
  `nonconstant_zero_commutator` all four derivations vanish, so even a
  function distinguishing two points has zero commutator. Recovering
  distance still requires an analytic construction, including a
  representation and a self-adjoint Dirac operator with compact
  resolvent on $L^2(\mathbb T^4,\mathbb C^4)$.

## 4. What a mesh estimate controls

[CompactCoframeInfSup](../03_FORMALIZATION/D0/GRClosure/CompactCoframeInfSup.lean)
uses a perturbation estimate to get local right inverses. A continuous
family on a compact parameter set with a right inverse at each point
admits a uniform bound. Applying that argument to a physical mesh requires
checking the pointwise hypothesis, including near degeneracy.

[RAW216StencilThreshold](../03_FORMALIZATION/D0/GRClosure/RAW216StencilThreshold.lean)
checks the following rational moments for a symmetric grid of half-width
four. The first row uses opposite weights at negative offsets. The second
uses equal weights.

| Derivative | Centre | Weights at offsets 1 through 4 | First displayed error moment |
| --- | ---: | --- | --- |
| First | 0 | $4/5,-1/5,4/105,-1/280$ | $-1/630$ on $x^9/9!$ |
| Second | $-205/72$ | $8/5,-1/5,8/315,-1/560$ | $-1/3150$ on $x^{10}/10!$ |

For a positive mesh tending to zero, $h^{2r}/h^6$ tends to zero exactly
when the integer half-width $r$ is at least four. At $r=4$, halving the
mesh divides this expression by four. At $r=3$ the expression is one.
An upper bound by one allows an error of zero. To exclude a method one
needs a lower bound or a failure on an admissible input. The original
RAW-216 question remains open.

[NonlinearCurved4DGR](../03_FORMALIZATION/D0/GRClosure/NonlinearCurved4DGR.lean)
combines three estimates in `nonlinear_curved_4d_kantorovich_closure`.
For a specified linear projection and a uniform right inverse bound
$K$, the source norm is at most $K$ times its pullback norm. Given
$L,\eta\ge0$ and $KL\eta<1/2$, the geometric sequence
$\eta(2KL\eta)^k$ tends to zero. The mesh factor above vanishes for
$r\ge4$. To apply this to an actual Newton iteration one would need
the nonlinear field operator, a bound on the variation of its Fréchet
derivative and an estimate connecting its iterates to this sequence.

A signed residual equal to $-1$ satisfies an upper bound of zero.
The lemma `glued_nonnegative_residual_tendsto` adds
nonnegativity to obtain pointwise convergence. Chart compatibility is
itself an input. An application must establish the bound for the
residual actually used in the physical equations.

### From recorded coframes to charts

There is a direct use of `D0.Condensed` inside `D0.GRClosure`.
For a given coframe $E$ and $|\det E|\ge c>0$,
[coframeMetric_det_le_neg_sq](../03_FORMALIZATION/D0/Condensed/CoframeCovarianceTower.lean)
gives $\det(E^\mathsf{T}\eta E)=-(\det E)^2\le-c^2$ with
$\eta=\operatorname{diag}(-1,1,1,1)$. The theorem
`global_lorentzian_metric_gluing` uses this estimate and symmetry to
glue a unique matrix field on a covered set, assuming the local metrics
agree on overlaps. Smooth coordinates and a law selecting the coframes
from the records remain additional inputs.

A tempting way to supply those coframes fails. At a single test point,
a compatible tower of metric entries with uniformly bounded unweighted
sums of positive powers has entries tending to zero. Its determinants
then tend to zero. The theorem `coframeCov_no_uniform_floor` excludes a
common $c>0$ for that tower. The stagewise result `coframeCov_stage_det`
avoids this incompatibility by using the realized metric at one stage
without summing over stages.

### When do local metric readings give one continuous field?

Let $\pi:S\to T$ be an effective epimorphism of light profinite spaces.
The [metric descent argument](../03_FORMALIZATION/D0/Condensed/CondensedLorentzianDescent.lean)
starts with a continuous invertible coframe $E$ on $S$. The readings
$g=E^\mathsf{T}\eta E$ descend uniquely when they agree at any two points
over the same point of $T$. This comparison concerns $g$ itself.
For instance $E$ and $-E$ give the same matrix. Since
$\det g=-(\det E)^2$, compactness gives a uniform gap from zero.

**Which operators enter the comparison?** The original hypothesis
`hmatch` in `condensed_lorentzian_core_family_closure` compares each lift
with a member of every bounded family $R$. Taking the zero family and
the bound zero forces the norm of each lift to vanish. A weaker
comparison suffices. Restrict the families to right inverses
$P_tR_t=I$. A uniform bound on those inverses then controls the lifts
and hence the lifted residual when the supplied residual vanishes in
the limit (`condensed_lorentzian_estimates_of_right_inverse_match`). One must still exhibit $P$, the right inverses and the
comparison for the physical data. The geometric decay estimate also
takes its own constants as inputs.

**Two indices matter.** In the [symmetric perturbation model](../03_FORMALIZATION/D0/Condensed/CondensedEinsteinBianchi.lean)
ten sequences specify the independent entries of a symmetric matrix.
Let $m$ index a Cauchy sequence of perturbations and fix a coordinate $n$.
If $g_0$ is symmetric and $\det(g_0+u_m(n))\le -c^2$ with the same $c>0$
for all $m$, continuity of the determinant preserves the bound at the
limit. A negative determinant at each finite step alone would allow a
singular limit. For instance $\operatorname{diag}(-1/(m+1),1,1,1)$
has determinant tending to zero.

Now fix a perturbation $u$ and let $n$ tend to infinity. All ten entries
of $u(n)$ tend to zero, so the determinant tends to $\det g_0$. There
exists a perturbation with $\det(g_0+u(n))\le -c^2$ at every $n$ exactly
when $\det g_0\le -c^2$. The zero perturbation proves sufficiency.
In particular a zero background cannot support such a gap. The fixed
point for the ten component
shifts solves a prescribed recurrence. Identifying that recurrence with
a field equation requires a separate derivation.

For a continuous family of Kottler parameters the model applies the
radial identities pointwise at nonzero radii where the profile is nonzero.
If $9M(t)^2\Lambda(t)<1$ everywhere, compactness makes the gap uniform.
For the separate FLRW time-component test, one sampled nonzero derivative
of the scalar curvature forces the trace coefficient to equal $-1/2$.
If every sampled derivative vanishes, every coefficient passes. The
earlier bounce at time one supplies a single decisive sample.

### What varies in the density?

In the [matrix calculation](../03_FORMALIZATION/D0/Condensed/CondensedSpectralActionGravity.lean)
the variable is $g+\varepsilon h$. The symmetric matrix $Q$ called `Ric`
and $\Lambda$ stay fixed. For a symmetric $4\times4$ matrix $g$ with $\det g<0$, define
$V=\sqrt{-\det g}$ and $R=\operatorname{tr}(g^{-1}Q)$. Differentiating
both factors of $V(R-2\Lambda)$ gives

$$
-V\operatorname{tr}\negthinspace\left(g^{-1}
  [Q+(\Lambda-R/2)g]g^{-1}h\right).
$$

With a prescribed symmetric source $T$, add
$\kappa V\operatorname{tr}(g^{-1}Tg^{-1}h)$. The result vanishes for
every symmetric $h$ exactly when $Q+(\Lambda-R/2)g=\kappa T$.
Indeed, take $h=g^{-1}[Q+(\Lambda-R/2)g-\kappa T]g^{-1}$. Symmetry makes
$\operatorname{tr}(h^2)$ a sum of squares. It suffices that this
combined coefficient be symmetric. Symmetric probes alone cannot see
a skew-symmetric coefficient.

For stationary data with common $\kappa$ in four dimensions, agreement of
$g,\Lambda,T$ on each fibre of the effective epimorphism suffices.
Tracing the equation against $g^{-1}$ gives
$R=4\Lambda-\kappa\operatorname{tr}(g^{-1}T)$. This determines
$Q=\kappa T+(R/2-\Lambda)g$ on the fibre as well
(`condensed_variational_descent_of_source`).

Two boundaries of the calculation are easy to check.

* Varying $Q$ adds $V\operatorname{tr}(g^{-1}\dot Q)$. With $g=\eta$,
  $h=0$, $\Lambda=0$ and $Q(\varepsilon)=\varepsilon\eta$ this adds four.
  A metric action with $Q=\operatorname{Ric}(g)$ needs its own treatment
  of curvature variation, integration and boundary terms.
* For the supplied density $V(c_0 L^4+c_2L^2R)$, factoring out
  $c_2L^2\ne0$ gives $\Lambda_{\rm eff}=-c_0L^2/(2c_2)$.
  The two coefficients and the choice of terms are inputs.

### Which waves have a domain of dependence?

The [wave calculation](../03_FORMALIZATION/D0/Condensed/CondensedLorentzianCausalWave.lean)
uses a transverse, trace-free matrix with two amplitudes. Its algebraic
constraints hold for every choice of those amplitudes. The converse
fails for these constraints alone. With $k=(1,0,0,1)^{\mathsf T}$,
$H=kk^{\mathsf T}$ is symmetric and satisfies both
$\operatorname{tr}(\eta H)=0$ and $H\eta k=0$ because $k^{\mathsf T}\eta k=0$.
Its time-time entry is one, whereas
the prescribed matrix has zero in that position. Counting physical
polarizations requires a gauge argument.

For a scalar profile $u(t,z)=f(z-ct)+g(z+ct)$ with twice differentiable $f,g$,
differentiation gives $u_{tt}=c^2u_{zz}$. Its characteristic roots
$\pm c\xi$ are distinct precisely when $c\xi\ne0$.
For the domain of dependence it suffices that both profiles be
differentiable on the initial interval. For $c>0$, zero displacement
and zero velocity on $[z_0-cT,z_0+cT]$ force this profile to vanish
for $0\le t\le T$ and $|z-z_0|\le c(T-t)$. A continuous positive speed
on a nonempty compact parameter space admits common bounds for these cones.
The common zero-data conclusion needs only $0\le c_i\le C$ for all
profiles, differentiability and both initial data vanishing on
$[z_0-CT,z_0+CT]$.

The growing harmonic mode $\sinh(kt)\sin(kz)$ with $k>0$ starts at zero
but has initial velocity $k$ at $z=\pi/(2k)$. It cannot test uniqueness
with both initial data zero. Deriving the two profiles and their speed
from a common evolution law for the metric remains a separate problem.

### What does the constraint on a slice determine?

In the [ADM matrix model](../03_FORMALIZATION/D0/Condensed/CondensedADMHamiltonianGR.lean),
the shift enters through a triangular change of basis with determinant
one when $\gamma$ is symmetric. The determinant calculation needs
even less. Subtracting the shift-weighted spatial columns from the
first column gives $\det g=-N^2\det\gamma$ for any spatial block.
The determinant is negative exactly when $N\ne0$ and $\det\gamma>0$.
On a compact base, continuity and strict positivity of $N$ and
$\det\gamma$ give a positive uniform lower bound on $\sqrt{-\det g}$
for arbitrary shifts.
Positive definiteness of the spatial block needs its own check. For example,
$\gamma=\operatorname{diag}(-1,-1,1)$ has positive determinant and
two negative directions.

The model supplies the scalar constraint
$R_3+K_{\rm tr}^2-K_{\rm sq}-2\Lambda-2\kappa\rho=0$.
Once it holds, agreement on the remaining scalar inputs over a fibre
fixes $R_3$ there. For continuous fields over an effective epimorphism,
suppose the lapse, shift and spatial block are also constant on each
fibre. Then `condensed_adm_data_descent` gives a unique continuous family
on the target space with all the specified values. A geometric application must
still identify $R_3$ with the curvature of the chosen spatial metric and the two
$K$ terms with contractions of its extrinsic curvature.

For the flat vacuum ansatz $K_i=p_i/t$ at $t\ne0$, the constraint gives
$(\sum_i p_i)^2=\sum_i p_i^2$. The triple $(2,0,0)$ satisfies it, yet
fails the proposed evolution $\dot K_i=-(\sum_j K_j)K_i$ in its first
component. For a nonzero triple the evolution
also forces $\sum_i p_i=1$. This example separates the scalar test from
evolution. The full initial value problem additionally needs the
momentum constraints and propagation of the constraints.

### How long can a negative expansion stay finite?

The [scalar argument](../03_FORMALIZATION/D0/Condensed/CondensedGeodesicRaychaudhuri.lean)
assumes $\theta'=-\theta^2/d-q$, with $d>0$ and $q$ the sum of the shear
and Ricci terms. The proof uses only $q\ge0$. Even in the presence
of vorticity the argument goes through when
$\sigma^2+\mathrm{Ric}_{UU}-\omega^2\ge0$. Starting from
$\theta(0)<0$, the expansion remains negative, so
$(1/\theta)'=-\theta'/\theta^2\ge1/d$. A finite solution on $[0,T]$
must therefore have $T<d/(-\theta(0))$.
The zero-source solution $\theta(t)=\theta(0)/(1+t\theta(0)/d)$
tends to $-\infty$ as $t\uparrow d/(-\theta(0))$.
Thus in the zero-source case the strict interval bound is also
sufficient. If $q=-dH^2$ with $H>0$,
the constant solution $\theta=-dH$ persists for all time.

Over a nonempty compact parameter space, a continuous strictly
negative initial expansion gives a common upper bound on these interval
lengths for the same $d$ and nonnegative source.

The [numerical check](../04_CERTIFICATES/vp_track31_condensed_adm_raychaudhuri.py)
uses $d=3$, $\theta(0)=-3/2$ and $q=3/4$. It compares each integration
step with $-\tfrac32\tan(\pi/4+t/2)$. This solution has its first
positive pole at $\pi/2$, earlier than the upper bound of two.

For $d=2$ the pointwise calculation uses two functions $A,v$ with
$A>0$, $A'=v$ at the chosen point and $\theta=2v/A$. It gives
$v'=-qA/2$ there. If $v=A'$ throughout a neighbourhood, this yields
$A''=-qA/2$. In the separate $\ell^p$ model for $0<p\le 1$, the
limit of a Cauchy sequence with nonnegative coordinates has
nonnegative coordinates. Passing differential equations to the
limit and establishing geodesic incompleteness require further arguments
about the geometry, evolution and global hypotheses.

### What does the radial flux determine?

For the [radial profile](../03_FORMALIZATION/D0/Condensed/CondensedPositiveEnergyADM.lean)
$\psi(r)=1+M/(2r)+c_2/r^2$ at $r>0$, direct differentiation gives
$-2r^2\psi'(r)=M+4c_2/r$. The flux tends to $M$ for either sign of
$M$. When $c_2=0$ and $M>0$, the areal radius satisfies

$$
r\psi(r)^2-2M=\frac{(2r-M)^2}{4r}.
$$

Its unique minimum is $2M$ at $r=M/2$, giving area $16\pi M^2$.
For $M<0$ the same profile vanishes at $-M/2$, so the negative flux
alone supplies no regular geometric example.

The family assumes $M>0$ and $0<A\le 16\pi M^2$. The area bound gives
$\sqrt{A/(16\pi)}\le |M|$ and leaves the sign free. For a uniform
positive lower bound on mass, it suffices to assume $M\ge 0$ and the
area bound with continuous positive $A$ on a compact base.

The Witten density calculation takes three scalars $g,R,u$.
If $g\ge0$ and $Ru\ge0$, then $g+Ru/4\ge0$. Equality forces $g=0$
and either $R=0$ or $u=0$. A geometric mass theorem would need a
spinor field, an integral identity and a proof that its boundary term
gives the mass of the same data.

### When do the radius formulas give real roots?

The [Kerr–Newman calculation](../03_FORMALIZATION/D0/Condensed/CondensedKerrNewmanBH.lean)
starts with $D=M^2-a^2-Q^2$ and $\Delta(r)=(r-M)^2-D$.
There are real roots $r_\pm=M\pm\sqrt D$ exactly when $D\ge0$.
In Lean the real square root of a negative number is zero. For $D<0$
the two formulas thus give the same value $M$, yet $\Delta(M)>0$.
This root test alone settles neither the existence of a causal horizon
nor cosmic censorship. The stationary limit radius
$M+\sqrt{M^2-Q^2}$ used here is the equatorial value.

For $M>0$ and $D\ge0$, put $J=Ma$, $B=r_+^2+a^2$, $S=\pi B$,
$T=(r_+-r_-)/(4\pi B)$, $\Omega=a/B$ and $\Phi=Qr_+/B$.
Then $M=2TS+2\Omega J+\Phi Q$. Replacing the second coefficient
by $b$ preserves equality exactly when $b=2$ or $a=0$.
Treating $S,J,Q$ as independent variables with $S>0$, define

$$
m(S,J,Q)=\sqrt{\frac{S}{4\pi}+\frac{Q^2}{2}
                 +\frac{\pi Q^4}{4S}+\frac{\pi J^2}{S}}.
$$

At the stated parameters $m=M$ and its partial derivatives are
$T,\Omega,\Phi$ in that order. Interpreting these variations as
physical processes requires further input.

The [numerical check](../04_CERTIFICATES/vp_track32_condensed_positive_energy_kerr_newman.py)
decides the sign of $D$ using exact fractions of the inputs.
For $(M,a,Q)=(1,2^{-27},1)$, rounding the intermediate difference
can hide $D=-2^{-54}$. The code evaluates the smaller root by
$(a^2+Q^2)/r_+$ to avoid cancellation. It rejects unresolved simple
roots, subnormal positive discriminants or area factors and nonzero
outputs too small for normal binary64 representation.

## 5. Coding, grids and interpolation

The [two-sided coding](../03_FORMALIZATION/D0/Condensed/GoldenTorusCoding.lean)
intertwines the shift and the torus map. The
[covering argument](../03_FORMALIZATION/D0/Condensed/GoldenTorusSurjectivity.lean)
supplies preimages. The [measure calculation](../03_FORMALIZATION/D0/Condensed/TorusMeasureUniqueness.lean)
gives null boundary sets, a test for equality of representatives in the
open unit square and a unique normalized stationary pair for a specified
transition law. Identifying the pushforward of a measure on words with
Haar measure requires an additional argument.

The [four-dimensional grids](../03_FORMALIZATION/D0/Condensed/TorusSpectralPropinquity.lean)
approximate the embedded torus within $\pi/L$ in Hausdorff distance for
$L>0$. A quantum metric comparison would require a construction for the
operator algebras and the specified seminorms.
In [FiberSpectralPropinquity](../03_FORMALIZATION/D0/Condensed/FiberSpectralPropinquity.lean)
one observable admits two records with bounds zero and one.
In [LatremoliereBridgePropinquity](../03_FORMALIZATION/D0/Condensed/LatremoliereBridgePropinquity.lean)
a matrix observable with the specified bound at most one admits a grid
approximation within $\pi c_{\max}/L$. For varying positive grid sizes
this upper bound vanishes exactly when $c_{\max}/L\to0$.

[GoldenRGFlow](../03_FORMALIZATION/D0/Condensed/GoldenRGFlow.lean)
fixes a continuous positive scale given its multiplicative law and unit
step. Couplings sampled at integers admit an ambiguity. The functions
$a+cs$ and $a+cs+A\sin(2\pi s)$ agree at each integer. Their derivatives
there differ by $2\pi A$. A claim about a continuous derivative must
therefore specify the interpolation law.

### What converges in the sequence and grid models?

**Sequences.** A [record](../03_FORMALIZATION/D0/Condensed/CondensedLiquidCompleteness.lean)
consists of a real sequence and an upper bound for every partial sum
of its absolute $p$-powers. For $0<p\le 1$ put

$$
d_p(u,v)=\sum_{k=0}^\infty |u_k-v_k|^p.
$$

Two records of the zero sequence with bounds zero and one are distinct
and have distance zero. Hence $d_p$ is a pseudometric on records and a
metric on the underlying sequences. In `pLiquid_cauchy_converges` each
coordinate of a Cauchy sequence converges in $\mathbb R$. Passing to the
limit first in finite sums keeps a common tail estimate for the distance
to the limit. The limit sequence is unique. For the right shift $S$
with zero first coordinate, $Tu=c+\varphi^{-1}Su$ scales this distance
by $\varphi^{-p}<1$ and has a unique fixed sequence. These statements
concern $\ell^p$. Extension along measures on general profinite spaces
requires a further argument.

**Grids.** The [finite comparison](../03_FORMALIZATION/D0/Condensed/CondensedQuantumPropinquity.lean)
averages a matrix observable with probability weights on a nonempty
grid. Two such averages on the same grid differ in norm by at most
$2c_{\max}$ times the supplied horizontal Lipschitz bound. To
transfer the weights to a grid of size $M>0$, choose one nearby target
point for each source point and add weights with the same image. The
same transported weights work for every observable with the specified
bound at most one. The error is at most $\pi c_{\max}/M$
(`stage_weights_match`).

A numerical model assigns a distance to the grid indices. It sets $d(m,m)=0$
and, for $m\ne n$, adds the two grid error bounds

$$
d(m,n)=\pi c_{\max}(10^{-m}+10^{-n}).
$$

If $c_{\max}\le C$ throughout a family, the tail with $m,n\ge N$ is
bounded by $2\pi C\thinspace 10^{-N}$ uniformly. This uses the common bound
alone. Conversely the uniform Cauchy property for this formula bounds
$c_{\max}$ throughout the family. Apply it with tolerance one at two
consecutive indices beyond the common threshold. No continuity in the
profinite parameter enters either direction.

The [target record](../03_FORMALIZATION/D0/Bridge/GromovHausdorff.lean)
lets its constructor choose two propositions. In the example every stage
uses the same type of observables. The chosen propositions check inequalities
on supplied bounds and a Cauchy estimate for the index distance. The
predicate on distances also accepts the identically zero function
(`latremoliereBridgeMetric_zero`). With a zero Dirac field, every
constant matrix admits a record of zero bound
(`looseScale_constant_kernel`). To deduce
a bound on quantum propinquity one must still specify the quantum metric
spaces, justify the Lip-norms and bound the extent of admissible tunnels.
[Book 07](../01_BOOKS/BOOK_07_GRAVITY_LIMIT_AND_FINITE_GEOMETRY.md#0752-which-limit-would-finish-the-argument)
records this open step.

**Which answers survive a change of grid?** On a separate
[scalar grid](../03_FORMALIZATION/D0/Condensed/GenuineLatremolierePropinquity.lean)
with $N^4$ sites, the Monge–Kantorovich metric on probability weights
controls each coordinate difference divided by $N$. It is bounded above
by half the sum of the absolute differences. For the declared product
comparisons, both projections admit exact Lipschitz lifts. Each state
transfer must work for all lifted tests. The infimum $D$ of the certified
errors is zero for equal grids. For unequal grids it satisfies

$$
\frac{1}{2\max(N,M)}≤D(N,M)≤\frac{1}{2\min(N,M)}.
$$

The upper bound follows by nearest-site transfer. The lower bound uses
one allowed test chosen after the transfer has been fixed. The
[argument](../03_FORMALIZATION/D0/GRClosure/README.md#what-track-38-checks)
uses the full set of scalar tests. The original comparison record
permits violations of subadditivity. Restricting it to seminorms with
one common scalar kernel preserves both bounds. With three and two
divisions per axis the exact error in either class is $1/6$. Identifying this comparison with
quantum propinquity and treating matrix fibres remain open.

## 6. Geometry and heat coefficients with prescribed inputs

**Differential identity.** [CurvedLorentzianBianchi](../03_FORMALIZATION/D0/GRClosure/CurvedLorentzianBianchi.lean)
takes a positive, three times differentiable scale factor $a(t)$ and
sets $g=\operatorname{diag}(-1,a^2,a^2,a^2)$. Spatial derivatives vanish
by definition. The module computes the connection and curvature and
proves $\nabla^\mu G_{\mu\nu}=0$ for this spatially flat FLRW family
(`einstein_covDiv_zero`). For $\mathrm{Ric}+cRg$ the time component
of the divergence is $(c+1/2)R'$. At $a=1+t^2$ and $t=1$ it vanishes
exactly at $c=-1/2$. For $a=e^{Ht}$ with $H>0$, one obtains
$G=-3H^2g$ and $R=12H^2$, so every $c$ passes the same test
(`deSitter_perturbed_time_zero`). Deriving the homogeneous metric and
its time coordinate from a preparation remains open.

### What changes when a source is specified?

For a [diagonal fluid](../03_FORMALIZATION/D0/GRClosure/EinsteinFriedmannCosmology.lean)
let $H=\dot a/a$ and write $\lambda$ for the cosmological constant.
With the normalization of `satisfiesFriedmann_iff` the component
equations at one time reduce to

$$
3H^2=\rho+\lambda,\qquad -2\ddot a/a-H^2=p-\lambda.
$$

At $\lambda=0$ and $\rho>0$, acceleration is equivalent to
$p/\rho<-1/3$. The continuity equation $\dot\rho+3H(\rho+p)=0$
uses the field equations at **all** times. Changing the slope of
$\rho$ while keeping its value fixed at a single time preserves both
displayed equations there. It changes the proposed continuity test.
The power-law examples simply insert values for $H$ and $\ddot a/a$
at positive times.

In the [static radial model](../03_FORMALIZATION/D0/GRClosure/InhomogeneousLorentzianBianchi.lean)
the mixed Ricci components and radial divergence are specified by
formulas. The proof differentiates one reduced component and checks
the cancellation. For the Schwarzschild profiles it obtains three
vanishing Einstein components and $K=48M^2/r^6$ for the prescribed
curvature expression. The limit $K\to0$ by itself leaves the
asymptotic conditions on the metric to be checked.

The [charged example](../03_FORMALIZATION/D0/GRClosure/EinsteinMaxwellCoupling.lean)
sets $A=1-2M/r+Q^2/r^2$ and $B=1/A$. At $r\ne0$ and $A\ne0$ the three
computed components agree with the supplied source entries
$(-Q^2,-Q^2,Q^2)/r^4$. With $Q\ne0$ this fixes the multiplier in the
time component $G^t{}_t=\kappa T^t{}_t$ to one. Doubling $T$ would
give $\kappa=1/2$. At $Q=0$ that component cannot determine the
multiplier. Deriving the source from an electromagnetic field and
checking Maxwell's equations remain separate steps.

### Which spectral information survives the limit?

**Small-time asymptotics.** At fixed finite cutoff the scaled heat sum
in [HeatTraceWeylAsymptotics](../03_FORMALIZATION/D0/GRClosure/HeatTraceWeylAsymptotics.lean)
tends to zero as $t\to0$. A different calculation in
[SeeleyDeWittCurvature](../03_FORMALIZATION/D0/GRClosure/SeeleyDeWittCurvature.lean)
starts with the infinite series

$$
H_r(t)=\frac43\sum_{n\ge0}(n^3-n)e^{-tn^2/r^2},\qquad r>0.
$$

The proof of `dirac_S4_seeley_dewitt_a2` uses Euler–Maclaurin estimates
on the cubic and linear terms to obtain

$$
\lim_{t\downarrow0}\frac{(4\pi t)^2H_r(t)-(32\pi^2/3)r^4}{t}
=-\frac{32\pi^2}{3}r^2.
$$

The coefficient per unit volume is $-4/r^2$ and tends to zero at large
radius. The eigenvalues and multiplicities enter the definition of the
series. Identifying them with a geometric spectrum and recovering that
spectrum from finite observations require separate arguments.

**A second subtraction.** Write $a_0=(32\pi^2/3)r^4$ and
$a_2=-(32\pi^2/3)r^2$. Keeping $r$ fixed, a
[fifth-order Euler–Maclaurin estimate](../03_FORMALIZATION/D0/GRClosure/CurvedSpectralActionA4.lean)
yields

$$
\lim_{t\downarrow0}
\frac{(4\pi t)^2H_r(t)-a_0-a_2t}{t^2}=a_4=\frac{88\pi^2}{45}.
$$

A [finite check](../04_CERTIFICATES/vp_track23_einstein_maxwell_spectral_a4.py)
illustrates the sensitivity to time and precision. At $r=1$ the
absolute error in this quotient is about $2.59\times10^{-3}$ at
$t=10^{-3}$ and $2.59\times10^{-7}$ at $t=10^{-7}$. The program uses
40 significant digits for the subtraction. The proof controls the
infinite series.

Multiply the sphere series by the [finite sum](../03_FORMALIZATION/D0/GRClosure/CurvedSpectralAction.lean)
$\sum_{j=1}^{16}\exp(-t\mu_j^2)$ and put $S_k=\sum_j\mu_j^k$.
The next two coefficients after $16a_0$ are

$$
16a_2-a_0 S_2,\qquad 16a_4-a_2 S_2+\tfrac12 a_0 S_4.
$$

For example, $(1,1)$ and $(\sqrt2,0)$ padded with zeros have the
same $S_2=2$ and different $S_4$ (two and four). The later coefficient
distinguishes them. The three-term action is defined using these
coefficients. On the line $\mu=\varphi\mu_0$ with $\mu_0\ne0$ and
$f_0>0$ the resulting quartic has a negative minimum precisely when
$f_2\Lambda^2>f_0/r^2$. At equality the only minimizer is zero.
This calculation leaves open an operator realization, a remainder
bound for a full action and a physical interpretation of $\varphi$.

**Polynomial checks.** The [curvature calculation](../03_FORMALIZATION/D0/GRClosure/SpectralActionGaugeCurvature.lean)
reproduces $a_4$ by inserting the prescribed invariants and volume of
the sphere. The decomposition into Euler and Weyl terms holds for
arbitrary scalar inputs (`gilkey_dirac_integrand_polynomial`).
No Einstein condition is needed for that algebra. Evaluating a
normalized density to two still requires a separate topological
argument to identify it with the Euler characteristic.

The same module adds $F^2/12$ by definition. For a nonzero term and
$q>0$, $q\ne1$, invariance under the chosen rescaling
by $q^{D-4}$ is equivalent to $D=4$. With a vanishing term or
unit scale every dimension passes. To use this as an argument about
physical dimension one would have to derive the term and its scaling
on the actual records.

### What can be evaluated at a zero of the radial profile?

The [Kottler calculation](../03_FORMALIZATION/D0/GRClosure/DeSitterBlackHoleHorizons.lean)
uses $A=1-2M/r-\Lambda r^2/3$ and $B=1/A$. Away from zero radius and
the zeros of $A$, the supplied expressions give $R=4\Lambda$ and
$K=48M^2/r^6+8\Lambda^2/3$. The limit of this scalar leaves the
asymptotic geometry open. At $9M^2\Lambda=1$ with $M>0$, evaluate
$A$ itself at $r=3M$. Both $A$ and $A'$ vanish and
$A''=-2/(9M^2)<0$. This test avoids dividing by the vanishing profile.

For [the charged profile](../03_FORMALIZATION/D0/GRClosure/ReissnerNordstromDeSitterHorizons.lean)
add $Q^2/r^2$ to $A$. Set $Q=M>0$, $\Lambda=3H^2$ with $H>0$ and
$4HM<1$. Two positive roots have the same $|A'|/2$,
namely $H\sqrt{1-4HM}$. This equality uses the specified time coordinate.
A global equilibrium interpretation needs more input. In the separate
Schwarzschild case $Q=\Lambda=0$, setting $S$ to one quarter of the
area at $2M$ and $T=|A'(2M)|/(4\pi)$ gives $T\thinspace dS/dM=1$ and $2TS=M$.

### Which conclusions depend on a common starting value?

The [scale calculation](../03_FORMALIZATION/D0/GRClosure/SpectralActionRenormFlow.lean)
keeps the heat coefficients fixed. The constant term cancels when
subtracting the polynomial at two cutoffs. The assigned relation
$g_Y^2=3g_2^2/5$ gives $g_Y^2/(g_Y^2+g_2^2)=3/8$ independently of
$g_3$. The first coupling in the affine model uses the normalization
$5g_Y^2/3$. For $a_i(t)=a_i(0)+b_it/(2\pi)$ the combination

$$
(b_2-b_3)a_1+(b_3-b_1)a_2+(b_1-b_2)a_3
$$

is constant for **any** initial values. A common initial value and the
chosen slopes $(41/10,-19/6,-7)$ give the ratio
$(a_1-a_2)/(a_2-a_3)=218/115$ at $t\ne0$. Constancy alone permits
different initial values that fail the ratio test.

The [quartic example](../03_FORMALIZATION/D0/GRClosure/HiggsQuarticStabilityRG.lean)
assumes a polynomial for the rate of change of $\lambda$ at a given
$y$. It vanishes at $\lambda=(\sqrt{5}-1)y^2/4$. Determining joint
evolution also requires a law for $y$. At $y=0$ the displayed scalar
solution satisfies its differential equation where its denominator is
nonzero. For positive $\lambda_0$ this denominator vanishes at
$2\pi^2/(3\lambda_0)$. These identities leave the physical choice of
couplings and their evolution on D0 records open.

### Where do the charge derivatives apply?

In [the charged profile](../03_FORMALIZATION/D0/GRClosure/RNdSThermodynamicsExtremal.lean) with $\Lambda=0$,
set $r_+=M+\sqrt{M^2-Q^2}$. The assigned quantities
$S=\pi r_+^2$, $T=|A'(r_+)|/(4\pi)$ and $\Phi=Q/r_+$ satisfy

$$
T\partial_M S=1,\qquad T\partial_Q S=-\Phi,\qquad 2TS+\Phi Q=M
$$

for $M>0$ and $Q^2<M^2$. The charge term is essential for $Q\ne0$.
At $Q^2=M^2$ the double root gives $T=0$. The last identity still
holds, while the argument for the partial derivatives no longer applies. For $Q^2>M^2$ the numerator
$(r-M)^2+Q^2-M^2$ is positive. The absence of a positive zero in this
profile leaves the dynamical question of cosmic censorship open.

### Does a zero rate give a fixed point?

In the [specified rate formulas](../03_FORMALIZATION/D0/GRClosure/TwoLoopSMBetaInvariants.lean),
$9y^2=16g^2$ makes the rate of $y$ vanish. For $g>0$ the supplied
two-loop polynomial for $g$ is strictly negative, so the pair is still
moving. Separately, the one-loop equation for $x=g^2$ uses
$t=\log(\mu/\mu_0)$. For $x_0>0$ its solution
$x_0/(1+7x_0t/(8\pi^2))$ is positive for $t\ge0$ and tends to zero.
At a time $t\ge0$ when $y^2=16x/9$ and the assigned rate gives $y'=0$,
the ratio $y^2/x$ has a strictly positive derivative because $x'<0$.
The coefficients and choice of scale variable enter as assumptions.

### What the seven examples have in common

[Typed interfaces](../03_FORMALIZATION/D0/GRClosure/TypedBridgeInterfaces.lean)
give seven separate witnesses. An estimate placed in a free proposition
field named `metricEqualsSpectrum` still proves just that estimate.
The [scale parameter](../03_FORMALIZATION/D0/Bridge/Assumptions/SmoothInterpolation.lean)
now has type $\mathbb Z\to\mathbb R$. The earlier, implicitly generalized
type would have supplied a function from the unit type to the empty type.
The corrected interface admits the affine example in
`typedGoldenRGFlow_affine_readout`.

[Finite readings](../03_FORMALIZATION/D0/GRClosure/GRFinishWiring.lean)
encode a norm comparison that has already been made. At a fixed stage
each of the 74 indices and both signs returns the same bit
(`stage_questions_identical`). A sequence with a single unit spike at
stage one converges to zero and is stationary, yet violates the new
bound $1/(n+1)$ at that stage (`finite_spike_separates_issuance`).
Replacing convergence by all the finite bounds therefore changes
which histories the example admits.

### Noncommutative Dirac-fiber propinquity and refactored GR library

Beyond the scalar torus grids in §5,
[NoncommutativeDiracPropinquity](../03_FORMALIZATION/D0/Condensed/NoncommutativeDiracPropinquity.lean)
and [ContinuumSpinDiracSpectralLimit](../03_FORMALIZATION/D0/Condensed/ContinuumSpinDiracSpectralLimit.lean)
extend the Latrémolière tunnel construction to $M_2(\mathbb{R})$-valued fields on
4D grids and their continuum Lipschitz algebra $A_\infty^{\mathrm{NC}}$:
`ucpLift_lip_eq` proves exact Lip-norm isometry of 4D periodic multilinear
interpolation, `stage_to_continuum_propinquity_le` proves
$\Lambda^{\mathrm{NC}}(A_N^{\mathrm{NC}}, A_\infty^{\mathrm{NC}}) \le W / N \to 0$,
and `heatTrace_superconvergence_O_inv_sq` proves $O(1/N^2)$ shell heat-trace
superconvergence (with a mismatched-mass negative control and condensed
`[EffectiveEpi]` descent). The metric weights in `curvedDist` are constant
anisotropic torus weights; position-dependent Riemannian propinquity remains open.

Four refactored differential-geometry and ODE library modules collect the
verified classical GR identities without wrapper assumptions:
- [PalatiniLovelock4D](../03_FORMALIZATION/D0/Condensed/PalatiniLovelock4D.lean):
  4D Palatini identity, boundary-divergence contraction, Einstein–Hilbert first
  variation, 4D vanishing and $D \ge 5$ non-vanishing of the 5-index generalized
  Kronecker delta, curved conformal metric witness ($\partial_1 R \neq 0$), and
  Hadamard elliptic Cauchy blow-up.
- [QuadraticMetricNullCone](../03_FORMALIZATION/D0/Condensed/QuadraticMetricNullCone.lean):
  signature-independent Jordan–von Neumann bi-additivity (with $\ell^1, \ell^\infty$
  counterexamples), pointwise $4 \times 4$ Minkowski null-cone conformal rigidity,
  and Hausdorff separation from separating continuous observables.
- [LeviCivitaGeodesicBianchi](../03_FORMALIZATION/D0/Condensed/LeviCivitaGeodesicBianchi.lean):
  4D Koszul Levi-Civita uniqueness, algebraic Euler–Lagrange $\iff$ geodesic
  equation, First/Second/Contracted Bianchi in normal coordinates forcing
  $c = -1/2$, static weak-field geodesic free-fall, and 4D TT wave basis.
- [NonlinearGRSolutionsODE](../03_FORMALIZATION/D0/Condensed/NonlinearGRSolutionsODE.lean):
  MVT Schwarzschild–Kottler radial ODE uniqueness, photon sphere $r = 3M$,
  Friedmann $\implies$ covariant continuity, and 4D Raychaudhuri focusing bound
  $T < 3 / (-\theta(0))$.
- [M1CondensedGRBridge](../03_FORMALIZATION/D0/Condensed/M1CondensedGRBridge.lean):
  direct formal bridge connecting `D0.Foundation` (`DirectedObjections.Point.form`,
  `M1QuadraticReadout.discrepancy_budget`, `M1QuadraticReadout.every_residual`)
  with `D0.Condensed` (`QuadraticMetricNullCone`, `LeviCivitaGeodesicBianchi`,
  `PalatiniLovelock4D`, `ContinuumSpinDiracSpectralLimit`). Proves exact
  sign-duality between the $Q_8$ objection-polarity metric and the 4D null-cone
  metric, simultaneous light-profinite `[EffectiveEpi]` descent of the
  retained-record discrepancy budget with $\Lambda^{\mathrm{NC}}(A_N^{\mathrm{NC}}, A_\infty^{\mathrm{NC}}) \le W/N \to 0$,
  and a sharp negative control showing that dropping the delivery budget admits
  every rational residual $r \in \mathbb{Q}$.
- [CurvedCoframePropinquity](../03_FORMALIZATION/D0/Condensed/CurvedCoframePropinquity.lean) (Node 1):
  lifts propinquity to genuinely position-dependent curved 4D coframes over
  `DirectedObjections.Point.form` ($\det g_e = -(\det e)^2$, non-translation-invariant
  witness $\Psi_1(u) = u + \frac{\sin(2\pi u)}{4\pi}$, $\Lambda^{\mathrm{NC}} \le c_{\max}/N \to 0$)
  and proves two constructive crumpled-phase reductios (coframe/determinant collapse
  and sawtooth/parity wrinkling breaking two-experiment Cauchy convergence and
  two-verifier `[EffectiveEpi]` descent).
- [TwoVerifierDeliveryBudgetReductio](../03_FORMALIZATION/D0/Condensed/TwoVerifierDeliveryBudgetReductio.lean) (Node 2):
  proves the exact constructive disagreement diameter $2\,\mathrm{excluded}/\mathrm{gain}$
  on identical verified records and derives $\mathrm{excluded}_N/\mathrm{gain}_N \to 0$
  by contradiction from asymptotic two-verifier / two-experiment reproducibility,
  directly discharging `hdecay` in `M1CondensedGRBridge` without `Admission`.
- [EinsteinSpectralClosureAndScalars](../03_FORMALIZATION/D0/Condensed/EinsteinSpectralClosureAndScalars.lean) (Node 3):
  classifies the two role-permutation-invariant masks $\{0, 15\}$ of $\Lambda^\bullet\mathbb{R}^4$,
  verifies the 4D trace $R = 3(|d\Phi_0|_g^2 + |d\Phi_{15}|_g^2)$ and stiff-fluid ($w=+1$)
  witness $a(t) = t^{1/3}$, proves by contradiction via `mismatched_fiber_mass_heat_trace_gap`
  that single-scale spin-Dirac heat-trace invariance forces $d\Phi_0 = d\Phi_{15} = 0$
  (collapsing $T^{(\Phi)}_{\mu\nu} = 0$ to pure 4D Einstein gravity), and composes
  Nodes 1–2, $O(1/N^2)$ heat-trace superconvergence, `paired_frame_forces_zero`,
  and Palatini–Levi-Civita–Bianchi–Lovelock rigidity in `einstein_spectral_palatini_bianchi_closure`.

### Unified Waves 1–3 Closure Chain (Foundation, Curved Spin-Dirac, and Gauge-Ward)

Three end-to-end formalization waves connect the promoted operational execution core directly to non-flat 4D Spin-Dirac geometry and Standard Model gauge-matter conservation (all verified with zero `sorry`, zero custom axioms, zero `native_decide`, and exact stdlib certificates in [vp_run_all_core_tracks.py](../04_CERTIFICATES/vp_run_all_core_tracks.py)):

1. **Wave 1 — Execution Core, $74 \to 32 + 42$ Schur Bridge, and PPN Falsifier** ([vp_wave1_foundation_execution_and_74_bridge.py](../04_CERTIFICATES/vp_wave1_foundation_execution_and_74_bridge.py)):
   - [QuaternionPriceDeterminant](../03_FORMALIZATION/D0/Foundation/QuaternionPriceDeterminant.lean), [GoldenClockHarmonics](../03_FORMALIZATION/D0/Foundation/GoldenClockHarmonics.lean), and [KLEarlyReceiptRigidity](../03_FORMALIZATION/D0/Foundation/KLEarlyReceiptRigidity.lean) promote the core analytical machinery (`price_determinant`, `nonzero_clock_harmonic`, KL prefix-code rigidity `code_gap`/`paid_interval`) into the main `D0.Foundation` build.
   - [Lattice74ToEinsteinCoreFamily](../03_FORMALIZATION/D0/GRClosure/Lattice74ToEinsteinCoreFamily.lean) formalizes the exact $74 \to 32 + 42$ interior-elimination bridge into `CoreFamily` and certifies the weak-field Cassini PPN falsifier ($|\gamma_{\mathrm{PPN}} - 1| = 0 < 2.3 \times 10^{-5}$).
2. **Wave 2 — Non-Flat Curved 4D Spin-Dirac, 256-Term Lichnerowicz, and Local Seeley–DeWitt $a_2$** ([vp_wave2_curved_spin_dirac_lichnerowicz.py](../04_CERTIFICATES/vp_wave2_curved_spin_dirac_lichnerowicz.py)):
   - [CurvedSpinDiracLichnerowiczSeeleyDeWitt](../03_FORMALIZATION/D0/Condensed/CurvedSpinDiracLichnerowiczSeeleyDeWitt.lean) constructs an irreducibly curved 4D coframe ($R \neq 0$), proves the exact 256-term Clifford contraction $D_e^2 = \nabla^*\nabla + \tfrac{1}{4}R$ (Lichnerowicz–Weitzenböck identity), extracts the local Seeley–DeWitt coefficient $a_2(x) = -\tfrac{1}{3}R(x)$ feeding the Einstein–Hilbert variational action, and establishes golden-ratio propinquity convergence.
3. **Wave 3 — Prospective `Cost - Info` Arrow, Commuting 12D SM Gauge, and Spin-Dirac Matter Ward** ([vp_wave3_prospective_dynamics_and_sm_ward.py](../04_CERTIFICATES/vp_wave3_prospective_dynamics_and_sm_ward.py)):
   - [ProspectiveCostInfoAndTwoTickArrow](../03_FORMALIZATION/D0/Foundation/ProspectiveCostInfoAndTwoTickArrow.lean) derives the prospective `Cost - Info` variational functional from KL prefix-code rigidity and proves non-commutative two-tick continuation irreversibility on $O(4, \mathbb{Q})$.
   - [CommutingSMGaugeAndSpinDiracWard](../03_FORMALIZATION/D0/Gauge/CommutingSMGaugeAndSpinDiracWard.lean) constructs the commuting 12D Standard Model gauge representation $\mathfrak{su}(3) \oplus \mathfrak{su}(2) \oplus \mathfrak{u}(1)$ on $\mathcal{H}_{16} = \mathbb{C}^4 \otimes \mathbb{C}^4$ discharging `CompactLieKillingNegative`, proves 3-generation intertwining and the 27D Albert $E_6$ $\mathbb{Z}_6$ central kernel, and proves condensed Spin-Dirac covariant matter Ward conservation ($\nabla_\mu T^{\mu\nu} = 0$) with $O(1/(N+1)^2)$ resolution of the fixed-$h=1$ degree-5 plaquette obstruction.

## 7. How to review this draft

For a 15-minute, 14-module linear audit of the M1 → Curved Spin-Dirac → 4D GR + SM Ward + PPN spine, start with the [Referee Entry Package](REFEREE_PACKAGE.md).

From the repository root, run the finite examples and the Lean checks
separately. Keep assertions enabled.

~~~sh
python3 -B -W error 04_CERTIFICATES/vp_run_all_core_tracks.py
python3 -B tools/lean_task_build.py final
python3 -B tools/gr_assembly.py finish --lean --base origin/main
python3 -B tools/gr_assembly.py finish
~~~

The [source inventory](../02_REGISTRY/LEAN_DEPTH_CLASSIFICATION.md) locates
modules. The [assumption index](../02_REGISTRY/ASSUMPTIONS_STRATIFICATION.md)
and [proof targets](../02_REGISTRY/OPEN_PROOF_TARGETS_AUDIT.md) connect
the hypotheses to the current registers. The
[earlier catalogue](https://github.com/gvakhrushev/d0_15/blob/3b162c2f9b1b9a0f0543385dbc21a6a36104d020/02_REGISTRY/INTERNAL_CATALOG_AUDIT.md)
describes a different source tree. For a release decision use the
[claims ledger](../02_REGISTRY/claims.csv) and the
[review tests](../02_REGISTRY/REVIEW_TESTS.md).

For the interval and geodesic tests in §2, check the scope of each reading.
The [pair identity](https://github.com/gvakhrushev/d0_15/blob/f39f86c8bf8ecc91dcb90a4dff55eb72314440ae/03_FORMALIZATION/D0/Condensed/CausalIntervalAndGeodesicCurvatureClosure.lean#L72-L83) gives $B=3S_{uu}-7λ$.
The [five directions](https://github.com/gvakhrushev/d0_15/blob/f39f86c8bf8ecc91dcb90a4dff55eb72314440ae/03_FORMALIZATION/D0/Condensed/CausalIntervalAndGeodesicCurvatureClosure.lean#L131-L168) recover the Lorentzian trace.
No choice of [four timelike directions](https://github.com/gvakhrushev/d0_15/blob/f39f86c8bf8ecc91dcb90a4dff55eb72314440ae/03_FORMALIZATION/D0/Condensed/CausalIntervalAndGeodesicCurvatureClosure.lean#L260-L288) works for every Hessian.
The [noise witness](https://github.com/gvakhrushev/d0_15/blob/f39f86c8bf8ecc91dcb90a4dff55eb72314440ae/03_FORMALIZATION/D0/Condensed/CausalIntervalAndGeodesicCurvatureClosure.lean#L200-L231) has trace six and absolute reading at most one
on every unit timelike direction with $|v^0|≤2$. These statements concern
the indicated measurements. Physical clock calibration remains a separate input.
