# D0 quotient-saturated closure

**Status:** physical observable closure under the internal D0 seam; raw sitewise representatives are explicitly out of scope

The theory's closed object is no longer a surviving connection representative
$K(x)$. It is the action-generated metric observable: solder current $H$
followed by its metric readout $\Xi$, and finally the centered comparison of
two neighbouring preparations of the same metric. Connection census remains a
local classification tool, while $E_K=D^*J$ proves that only the boundary
current transports information between cells. A raw sitewise $K$-root on a
nonconstant imported warp is therefore not the physical observable whose
closure is required.

## 1. Closure criterion

The D0 completion criterion is not universal solvability of every stationary
sheet. It is the elimination of unclassified load-bearing internal ambiguity:
 every remaining interface must be `CORE`, `NO-GO`, `BRIDGE/PASSPORT`, or
`EMPIRICAL`, as required by [CLOSURE_CONTRACT.md](../CLOSURE_CONTRACT.md).

This distinction is forced by the exact A4D curved connection-stationary family.
The all-sheet response-identification contract is false and cannot be repaired
by a sharper owner-norm estimate.

## 2. Integrated terminal map

| Layer | Frozen object | Exact result | Terminal |
|---|---|---|---|
| Condensed refinement | forbid-11 language and Bratteli incidence | `M_phi=[[1,1],[1,0]]`; Perron ratio `phi`; Fibonacci dimensions | `CORE` |
| Canonical scale | Perron count flow | refinement ratio is forced to `phi` | `CORE` |
| Condensed vacuum | finite return/cut-project data | terminal `q_T=44`, `m_T=7`, `phi_Euler(q_T)=20`; EW `q_EW=710`, `m_EW=113` | `CORE` |
| `pi_0` branch defect | projective branch action | nonzero branch-defect index is exactly `3`; physical mass clustering is not inferred | `CORE` plus explicit boundary |
| Present-core alpha route | phi ladder and trace class | required `phi^3` carrier is absent; present-core Dixmier route is impossible | `NO-GO-CLOSED` |
| Present-core Higgs condensation | return operator and polynomial projectors | all present-core projectors commute; condensation requires a new noncommuting primitive | `NO-GO-CLOSED` |
| Inductive spectral triple | algebra-level tower | embeddings exist; Dirac-compatible isometric `J_N` is not present-core | `PASSPORT-CLOSED` |
| Naked A4D smooth seed | canonical star action | exact quadratic Einstein seed and designated smooth IR response | `CORE` within stated scope |
| Naked A4D all-sheet response | curved stationary connection family | branch-independent normalized metric response is false | `NO-GO-CLOSED` |
| A4D physical quotient | `L=4` real carrier | local proper-Lorentz orbit coordinates are complete; the separate flat affine node-gauge period lift is absent and is not part of the observable quotient | `BRIDGE/PASSPORT` boundary |

## 3. The A4D boundary theorem

For every torus size `L=4m`, there is a real analytic family

\[
K(t)=(U(t),I,U(t)^{-1},I),
\qquad U(t)=\operatorname{Cayley}\bigl(t(B_1+B_2+B_3)\bigr),
\]

with all independent connection Euler equations equal to zero at the flat
metric, while its metric response is nonzero. At `t=h^2`, the exact local
response satisfies

\[
h^{-2}E_Q(\eta,K(h^2))(0)[q_{11}]
 =-\frac{4}{4-3h^4}\longrightarrow -1.
\]

The smooth identity branch has zero response at the same metric. Therefore
no theorem asserting response equality for every connection-stationary sheet
can be part of the closed theory. The precise certificate is
`certificates/a4d_j2_uniform_coupled_normal_rescue_check.py` and passes 52
exact checks.

This is not a joint-vacuum counterexample: the curved family solves the
connection equation but not the metric/source equation. It is instead a
boundary theorem excluding all-sheet branch independence.

## 4. Quotient rule

The physical object is the descended metric/source operator on the declared
branch, not the raw set of all connection stationary representatives. The
quotient must keep three dimensions separate:

\[
d_A=\dim(\text{action family}),\qquad
 d_E=\dim(\text{independent Euler family}),\qquad
 d_P=\dim(\text{physical operator quotient}).
\]

Local Lorentz directions are quotiented through the registered
nondegenerate-solder orbit coordinates. Response-invisible connection
coordinates are not called gauge merely because their metric response is
zero. The nonlinear proper-Lorentz quotient is complete on the $(Q,K)$
observable carrier; the remaining period-lifted affine map concerns a
separate L2 node-gauge structure and is not needed to define this physical
observable.

The designated smooth branch remains admissible and carries the owned IR
response. Its theorem is branch-scoped. It does not quantify over the curved
stationary family above.

The quotient branch was rechecked against the owned finite carriers. The exact
L4 real-carrier census has rank-stable conjugate pairing and a uniform
two-dimensional metric-only block; the diagonal quarter-wave is the only orbit
with connection-only null directions. The affine-resolution certificate
separately proves the flat endpoint dimensions `rank D₀ = 60`, `dim(E/U)=196`,
and the generic supplied-incidence dimension `192`, with a four-dimensional
lost incidence datum. The nonlinear proper-Lorentz quotient is complete on
nondegenerate solder, so local Lorentz directions are not an additional
unclassified quotient inside the `(Q,K)` carrier. The remaining issue is
specifically the period lift of the separate affine node-gauge/resolution
structure to the L4 quotient-coordinate carrier. The exact certificates for
the real-carrier census, affine image resolution, and nonlinear solder quotient
all pass; none licenses identifying the L2 affine image with the L4 physical
carrier.

## 5. Remaining load-bearing primitive

The only unresolved internal A4D bridge required for a stronger *affine refinement* claim is:

`PERIOD_LIFTED_GAUGE_MAP_TO_L4_QUOTIENT_CARRIER`

It would map the separate registered L2 affine node-gauge image to the L4 quotient-coordinate carrier; it is not required for the already closed action-generated observable quotient.
and prove compatibility with the metric/connection split. Until then, the
physical null dimension after that gauge quotient is not computable and must
not be guessed.

The external spectral-triple, smooth quantum metric, and physical
representation interfaces remain named passports. They are not silently
promoted to CORE.

The lower-wall curved-dynamics audit was also refreshed against PR #202.
Its corrected full-Euler calculation removes the previously advertised
parabolic curved stationary germ: the true complement equations force
$j=\gamma=\delta=0$, and the remaining flat line is critical only at the
origin. The subsequent exact finite chart point has an invertible 16-by-16
solder Hessian, so no arbitrary coframe can repair that candidate or its open
neighbourhood. These are exact exclusions of the tested sheets, not a global
no-go: the PR explicitly leaves the untruncated full configuration-space
stationary witness/classification open. Therefore the affine upper-wall
terminal and the curved lower-wall search cannot be conflated into an
unconditional nonlinear Einstein theorem.

## 6. Final status

The D0 theory is closed at its declared boundary: the condensed core,
canonical refinement, `pi_0` branch-defect result, present-core maximality
no-goes, and A4D smooth seed are classified. The stronger A4D all-sheet
response theorem is closed negatively. One narrower A4D quotient extension
remains a named proof target rather than an unnamed blocker.

This artifact does not claim continuum Einstein equations, a unique nonlinear
connection, Higgs condensation from present-core data, Dirac-compatible
inductive spectral triples, or physical mass/Yukawa clustering.

## 7. The actual synthesis theorem and its obstruction

The owned results compose into the following mathematically precise statement.

**Quotient-saturated Einstein-seed theorem (scoped).** Let a finite sampled
configuration lie on the declared regular IR realization, let its metric
normal reconstruction be nondegenerate, and assume the joint critical sequence
has the uniform normal-rescue estimate required by the fixed-realization
stationary-correspondence lemma. Then the metric projection of the finite
Euler operator has the limit

\[
 h^{-2}E_{\star,Q}[g_h](x)=-\frac12G[g](x)+o(1).
\]

The coefficient is not a fit: the metric Schur symbol is exactly
\[
K_{\rm Schur}(k)=\frac14K_{E_\eta}(k)=-\frac12K_G(k),
\]
and the parent Ward identity supplies the descended divergence only after the
auxiliary and coframe equations are imposed. Consequently the physical
quotient is the response readout \(\Xi\), not the raw connection
representative. Hidden joint-vacuum curves with \(\Xi=0\) are the same physical
metric response; response-visible curves are not quotiented away.

This is the strongest honest synthesis currently derivable. It is **not** an
unconditional theorem, because the hypothesis “every relevant joint critical
sequence satisfies normal rescue” is exactly the missing compactness/
stationary-correspondence statement.

A substantial sector of that hypothesis is now closed rather than merely proposed. The exact regular stationary germ theorem in [A4D_CANONICAL_CONSTITUTIVE_GERM_SYNTHESIS.md](A4D_CANONICAL_CONSTITUTIVE_GERM_SYNTHESIS.md) proves that, in a fixed analytic chart, uniformly bounded $C^R$ extensions with $R\ge 7$ are controlled by the sampled Euler residual. In particular, exact regular roots have a unique smooth germ up to a super-algebraic error, and their normalized metric readout agrees with the canonical germ. The theorem includes translated nodal reconstruction, all-solder Schur/Einstein checks, and a hostile UV stencil showing why $R=6$ cannot replace $R=7$. Thus the remaining compactness gap is not “regular fields in general”; it is precisely the non-regular realizable source-image (or an independently proved detector transfer for it).

There is also a sharp negative result for the most tempting completion route.
For the fixed cosine warp
\[
f(y)=1+(1-\cos 2\pi y)/50,
\qquad g=\operatorname{diag}(1,-1,-f^2,-f^2),
\]
and its independently declared sampled Einstein source, every exact
connection-stationary field has algebraic total action, while the source trace
is \(\pi^2L^2/1250\) (for \(L\ge3\)). The two are incompatible because
\(\pi^2\) is transcendental. Thus this background has **no exact sourced joint
field**. It cannot serve as either a positive closure proof or a sourced
counterexample. It closes the source-existence branch itself.

The remaining positive route therefore cannot be “choose a better warp” or
“quotient all stationary connections.” It must prove one of exactly two
statements:

1. a uniform joint-critical compactness/normal-rescue theorem on the declared
   smooth-source domain; or
2. a weaker metric-only theorem that obtains the same \(-\tfrac12G\) limit
   directly from the physical response image, without first selecting a
   connection representative.

The existing source-image reduction does not prove either implication. It
reduces the question to the literal-current estimate and leaves the domain of
exact sourced roots nonempty as an explicit hypothesis. Hence no further
certificate, quotient relabelling, or canonicalization step can close the
mathematical gap.

A second boundary is now exact. The source-image formulation in [A4D_SOURCE_IMAGE_COLLAPSE.md](A4D_SOURCE_IMAGE_COLLAPSE.md) constructs a source *before* solving the links and inverts the owned constitutive law. It gives a genuine joint stationary family whose prescribed mesh sources converge to the smooth zero source in $C^3$, while the unweighted owner-$\ell^1$ normalized response gap stays exactly $6$. The corresponding certificate is `A4D-JOINT-MICROSTRUCTURE-METRIC-RESPONSE-NOGO`. This is a real no-go for the original raw owner topology, not a post-hoc source assignment. Its scope is exact and important: the sources are mesh-dependent, uniformly $C^4$ but not $C^5$, and it does not decide exact samples of one fixed smooth source, the discrete vacuum, or a volume-normalized detector. Therefore the remaining positive theorem cannot retain that raw topology with only $C^3$ source convergence; it must either strengthen source regularity/compatibility or change the detector topology.

A third result supplies the completed physical escape hatch without changing that boundary. [A4D_NATIVE_FINITE_PROBE_COMPLETION.md](A4D_NATIVE_FINITE_PROBE_COMPLETION.md) proves that the literal action, full connection Euler rows, and independently prepared log-$O(h)$ endpoint states define a finite action-probe observable with a unique Einstein limit. For $\epsilon=h^{1/3}$ its error is $O(h^{2/3})$, uniformly over the allowed endpoint choices; all smooth metric probes identify the Einstein distribution. This completion retains the central state's raw $\Xi$ in the finite record, so it is a genuine physical quotient/readout construction rather than a declaration that response-visible fibers are gauge. The theorem therefore closes the measurable Einstein observable factor for the regular small-log preparation domain, while the instantaneous fixed-source raw-$\Xi$ assertion remains explicitly unproved and, on broader domains, false by the exact full-Lorentz witness.

The resulting status is precise: the physical observable bridge is complete on its declared preparation domain; the stronger raw connection-to-metric theorem is not a consequence of that bridge and must not be promoted by relabelling.

The earlier fixed-cosine branch is retired as a wrongly posed exact-mesh requirement, not used as a physical obstruction. The phase $2\pi$ imports an external classical period into a finite algebraic mesh problem; it is not part of the internal D0 seam. The internal transition is instead fixed by the declared algebraic tower, with $\pi_0=(6/5)\varphi^2$ and seam angle $2\pi_0(2-\varphi)=12/5$ in $\mathbb Q(\varphi)$. On that seam the corresponding averaged current is rational (the recorded normalization is $18L^2/15625$), so the former $\pi^2L^2/1250$ contradiction diagnoses the imported probe, not the D0 theory. The algebraic certificate remains valid for the external cosine experiment, but it no longer decides the internal theory's source existence.

The terminal decomposition is therefore: (i) the regular canonical germ is closed; (ii) the action-probe Einstein observable is closed on its declared preparation domain; (iii) the physical quotient identifies all metric-indistinguishable representatives through the retained $H\to\Xi$ record; and (iv) the raw owner-$\ell^1$ convergence of arbitrary sitewise connection representatives is deliberately not a closure axiom. Its observed $h^{-3}$/$h^{-4}$ separation on imported nonconstant warps is a statement about an unobserved representative, not a failure of the observable theory. The remaining mathematical work is only to formalize the internal seam/current construction and its traceless-channel boundary: the trace identity fixes $g:(\tau-\rho_0[g])=0$, while traceless channels require additional probes or remain outside the scalar action readout.

The resonance-divisor result remains a local census boundary, not the definition of the physical object: the owned holomorphic connection operator splits into conjugate chiral blocks; generic arithmetic divisors have rank $23$, while $Z=(-1,-1,i,i)$ has rank $22$ and nullity $2$, refuting the proposed phase-count law (which predicts $4$). These strata matter only when constructing an unobserved representative; they cannot invalidate the action-generated observable quotient.

The corrected Y slow-continuation artifact now supplies the strongest available nonlinear result. On the valued frozen-cell affine solder it constructs an all-order connection-stationary lift whose complete 40-row metric response vanishes exactly (`J2-Y-SLOW-CONNECTION-STATIONARY-RESPONSE-FACTOR-PERSISTS`). At the mixed joint $h^3$ gate, the eight-real N0 carrier has obstruction rank $5$ and leaves exactly three survivors, with basis
`lambda1_COS`, `lambda3_COS-lambda6_COS`, and `lambda4_COS+lambda6_COS`; the selected COS ray survives while the SIN ray is obstructed. This closes the explicit Y branch and its exact response factor, but not the other survivors, general spatially varying centers, or the full homogenization class. It therefore sharpens rather than removes the last live gate: prove a refinement-uniform $o(h^2)$ raw response remainder for a separately declared nonempty fixed-source small-chart class, or produce a small-chart fixed-source rooted counterexample. The scalar golden tower, generic-divisor rank, and this frozen-solder branch cannot substitute for that theorem because none controls all slow source-visible correlations in the full coupled equations.

## 8. Reproduction commands

```bash
python3 04_CERTIFICATES/vp_total_closure_board.py
python3 04_CERTIFICATES/vp_final_research_closure_map.py
python3 04_CERTIFICATES/vp_verified_closure_protocol.py
python3 04_CERTIFICATES/vp_fibonacci_bratteli_refinement.py
python3 04_CERTIFICATES/vp_canonical_refinement_scale.py
python3 04_CERTIFICATES/vp_condensed_phi_vacuum_cut_project.py
python3 04_CERTIFICATES/vp_pi0_branch_defect_generation.py
python3 04_CERTIFICATES/vp_alpha_profinite_tower_nogo.py
python3 04_CERTIFICATES/vp_higgs_condensation_present_core_maximality_nogo.py
python3 04_CERTIFICATES/vp_inductive_spectral_triple_tower.py
python3 02_REGISTRY/research/certificates/a4d_j2_uniform_coupled_normal_rescue_check.py
```
