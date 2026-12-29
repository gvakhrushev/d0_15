# D0 Core Paper · Finite comparisons and conditional transport

> **Research draft.** `GR_closed=false`. This reading guide grants no scientific acceptance.

This revision of the [proposed paper](https://github.com/gvakhrushev/d0_15/blob/3b162c2f9b1b9a0f0543385dbc21a6a36104d020/00_CORE_PAPER/D0_CORE_PAPER.md)
asks which comparisons survive a change of apparatus. The key estimate
weights the error in the measured price by the cost of lifting a variation.
The supporting examples show how a small unweighted error, a repeated
reading or a bound with the wrong sign can miss a physical requirement.

The [status board](../02_REGISTRY/STATUS_BOARD.md) records the decision
for one family of paid histories. All 16 accepted obligations belong to
that family. The internal AI reviews, the conditional theorem in
[GRFinish.lean](../02_REGISTRY/gr_assembly/GRFinish.lean) and external
scientific review have different roles. External review is still open.
The [supporting modules](../03_FORMALIZATION/D0/GRClosure/README.md)
use their own types and hypotheses.

## 1. Which information survives a step?

An independent observer must be able to repeat the required comparison
from the preparation, permitted operations and retained record. In
[M1RealizationBoundary](../03_FORMALIZATION/D0/GRClosure/M1RealizationBoundary.lean)
the two readers can use the same function. The finite step in
`finite_step_erases_reading` erases a distinction visible before the
step. Agreement of the readers alone thus leaves a concrete test for an
application. Which record lets the second observer recover that distinction?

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
source, clock and work on the same history. Compare all 42 equations,
all 74 coordinates, both signs and both limits with the
[reviewed composition](../02_REGISTRY/gr_assembly/reviews/one-history-gr-composition.md).
The [42-component example](../03_FORMALIZATION/D0/GRClosure/Curved4DRealization.lean)
repeats a convergence predicate across probe indices. Matching the index
counts alone cannot supply the physical comparisons.

## 3. Algebra and the missing applications

* [Q8EYMBianchi](../03_FORMALIZATION/D0/GRClosure/Q8EYMBianchi.lean)
  computes $[i,j]=2k$ and its cyclic analogues. For the trace expression
  $(1-D/4)F^2$, vanishing forces $D=4$ when $F^2\ne0$. For $F^2=0$
  any dimension passes this test. The divergence identity for a linear
  combination takes the two vanishing divergences as inputs.
* [CliffordSpinLorentz](../03_FORMALIZATION/D0/GRClosure/CliffordSpinLorentz.lean)
  checks a determinant, the kernel $\{\pm I\}$ and Clifford relations.
  Surjectivity onto the intended Lorentz group needs a separate argument.
  Match the signature $(+---)$ to the opposite convention in the
  [coframe construction](../03_FORMALIZATION/D0/Condensed/CoframeCovarianceTower.lean).
* [R5CliffordFockDichotomy](../03_FORMALIZATION/D0/GRClosure/R5CliffordFockDichotomy.lean)
  separates the calculation with a fixed factor $1/5$ from the freedom
  to rescale a rational factor. An arithmetic identity alone leaves the
  selection of that normalization open.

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
gives another useful control. A residual equal to $-1$ satisfies an upper
bound of zero. The lemma `glued_nonnegative_residual_tendsto` adds
nonnegativity to obtain pointwise convergence. Chart compatibility is
itself an input. An application must establish the bound for the
residual actually used in the physical equations.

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

[GoldenRGFlow](../03_FORMALIZATION/D0/Condensed/GoldenRGFlow.lean)
fixes a continuous positive scale given its multiplicative law and unit
step. Couplings sampled at integers admit an ambiguity. The functions
$a+cs$ and $a+cs+A\sin(2\pi s)$ agree at each integer. Their derivatives
there differ by $2\pi A$. A claim about a continuous derivative must
therefore specify the interpolation law.

## 6. How to review this draft

From the repository root, run the finite examples and the Lean checks
separately. Keep assertions enabled.

~~~sh
python3 -B -W error 04_CERTIFICATES/vp_run_all_core_tracks.py
python3 -B tools/lean_task_build.py final
python3 -B tools/gr_assembly.py finish --lean --base origin/main
~~~

The [source inventory](../02_REGISTRY/LEAN_DEPTH_CLASSIFICATION.md) locates
modules. The [assumption index](../02_REGISTRY/ASSUMPTIONS_STRATIFICATION.md)
and [proof targets](../02_REGISTRY/OPEN_PROOF_TARGETS_AUDIT.md) connect
the hypotheses to the current registers. The
[earlier catalogue](https://github.com/gvakhrushev/d0_15/blob/3b162c2f9b1b9a0f0543385dbc21a6a36104d020/02_REGISTRY/INTERNAL_CATALOG_AUDIT.md)
describes a different source tree. For a release decision use the
[claims ledger](../02_REGISTRY/claims.csv) and the
[review tests](../02_REGISTRY/REVIEW_TESTS.md).
