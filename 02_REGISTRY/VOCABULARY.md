# D0 vocabulary

Name the mathematical object, its domain and the operation being performed.
A local name can then serve as shorthand. When two readings require a map
between different spaces, state that map and the property it preserves.

[Admissibility](../01_BOOKS/BOOK_00_ENTRY_CONTRACT_AND_ADMISSIBILITY.md) · [Operators](../01_BOOKS/BOOK_03_FINITE_ACTION_OPERATORS_AND_SCENE_DYNAMICS.md) · [Status rules](CLOSURE_CONTRACT.md)
 · [Physical application](research/D0_RESEARCH_MAP_RU.md)

## Golden constants and recurring symbols

Book 03, Book 06 and Book 07 use these letters repeatedly. Their readings differ by context, so check the section before reusing a name.

| Symbol | Fixed value or object | Where it is defined |
|---|---|---|
| $\varphi$, $p$ | $\varphi=(1+\sqrt5)/2=1.6180339887\ldots$ and $p=\varphi^{-1}=(\sqrt5-1)/2=0.6180339887498948$. The defining identity is $p+p^2=1$. | Book 03 §03.3; Book 06 §06.6 |
| $p^2$ | $1-p=\varphi^{-2}=0.3819660112501051\ldots$, the archive share of one step | Book 06 §06.40 |
| $\delta_0$ | $(\sqrt5-2)/2=(p-p^2)/2=1/(2\varphi^3)=0.1180339887\ldots$; the cubic estimate $\delta_0^3\approx0.00164445$ | Book 03 §03.7; Book 06 §06.6 |
| $L$ | A word or schedule length, usually $L=n+2$ at depth $n$; also a linear operator in the spectral ladder | Book 06 §06.34; Book 03 §03.21 |
| $A_n$, $B_n$ | Active and archived amounts of one step, $A_{n+1}=pA_n$, $B_{n+1}=B_n+p^2A_n$; also $A$ as an amplitude | Book 06 §06.40 |
| $W$ | Work of a rule or a payment (§03.28), an exchange operator (§03.27), or a diagonal weight matrix (§03.21) | Book 03 §03.21, §03.27, §03.28 |

From $p^2=1-p$ we get $(p-p^2)/2=p-1/2=(\sqrt5-2)/2$. A local summation index named $p$ has no such constraint.

## Terms with more than one meaning

| Term | Reading in this corpus |
|---|---|
| **M1** | An admissibility requirement excluding an obligatory external catalogue. Name the allowed data, alternatives and future tests. |
| **forcing** | A necessity argument in the stated class, often by contradiction. [M1Forced](../03_FORMALIZATION/D0/Foundation/M1Predicate.lean#L30-L38) requires existence and uniqueness for the supplied predicate. Cohen forcing belongs to set theory. |
| **exogenous parameter** | A choice affecting a distinguishable outcome whose value cannot be recovered from the admitted data under the stated rule. Specify the competing realizations. |
| **LEM** | In a proof heading, a lemma. Some earlier status notes use it for a mechanism awaiting an external step or a limit (`MECH-LIMIT`). The Law of Excluded Middle is a distinct logical principle. |
| **DEF, THE, CHK, HYP** | Historical labels for definition, theorem, check and hypothesis. Look up the current evidence by ID. |
| **terminal** | May refer to the end of a protocol, an absorbing outcome, or a classified research question. Only the stated property follows. |
| **witness** | An explicit object verifying an existential statement. In geometric passages it can be a marked point or section. Specify which. |

## Records, operators and geometry

| Term | Object to specify | Distinction that matters |
|---|---|---|
| registration | Stored outcome of a finite experiment | Specify which later tests are allowed to read it. |
| carrier | Set, vector space, algebra or bundle on which the operations act | Equal dimensions leave the transport unspecified. |
| active sector, archive | Retained part and complement relative to a stated cut | In an orthogonal splitting $H=PH\oplus QH$, $Q=I-P$. A tensor factorization for a partial trace requires separate data. |
| forgetting | Quotient, coarse graining, conditional expectation or partial trace | Give the actual map. Check which distinctions survive for the admitted future. |
| scene | The complete tripartite graph $K(9,11,13)$ or a specified complex built from it | Its adjacency matrix has rank 3 and nullity 30. Edge incidence and clique boundaries have different domains. Calling a nullspace an archive requires identifying the cut. |
| detector, readout | An effect, an instrument, a measured value or a comparison functional | A positive effect determines a probability on a specified state. To predict a second reading one also needs the state update. |
| destructive readout | An operation that removes access to a specified distinction | Exhibit the two inputs it merges and the future question they answered differently. |
| ABCD, Ω8 | Four roles, or roles paired with two orientation labels | A bijection of labels alone transfers neither the group law nor the operation. |
| tick, runtime | One step and an ordered sequence of steps | Distinguish time order, number of commands, work and measured duration. |
| golden tick, toral time | A specified golden transfer or a torus automorphism | Identify the operator. A torus automorphism, a modular flow and a physical clock need distinct hypotheses. |
| feedback return | $F=PU^\dagger QUP=(QUP)^\dagger(QUP)$ | For a unitary step, $0\le F\le P$. The complement can exist while $QUP=0$. |
| response | A positive readout such as $D^\dagger D$, or the derivative of an action | State whether the result is a scalar, operator or covector on variations. |
| archive pressure | A proposed response attributed to eliminated variables | Give the action, independent variable, derivative and units. The projector $P$ is distinct from pressure. |
| selector, gate | A rule choosing among candidates, or a test deciding admissibility | State the class, criterion and ties. A circuit gate is an elementary operation. |
| capacity, stiffness | A rank or boundary count, or a response coefficient | Give the counting rule or the differentiated observable and perturbation. Spatial stiffness alone supplies no time evolution. |
| ladder, lift | An indexed family, or a map from a reduced space back to a larger one | For a right inverse $R$ to $A$, check $AR=I$ and the norm of $R$ in the actual limit. |
| refinement | Passage to a finer level with comparison maps | Specify which action, tests and errors are transported. A new level need not be one tick later. |
| single section | A declared calibration at one scale | Report every additional normalization. The identity $\delta_0=\varphi^{-1}-1/2=1/(2\varphi^3)$ alone gives no laboratory unit. |

## Models and comparisons

| Term | What is needed to use it |
|---|---|
| bridge | An explicit interpretation, matching map, external hypothesis or limiting argument. Check its assumptions on the D0 objects. |
| passport | A specified external comparison. Read the observable, calibration, selection, tolerance, controls, inputs and result separately. |
| phason | A degree of freedom in a specified quasicrystal model. An assignment to a gap label needs an actual spectral gap, projection and class. |
| phason glass, vacuum, dark sector | Model-dependent terms. State the configuration space, disorder or unresolved branch, then give the observable that could distinguish the model. |
| fluid, surface tension | Name the finite flow law or boundary variation. A continuum interpretation requires scaling and convergence. |
| physical source | The full response to allowed field variations on the admitted process. Include the work of preparation, storage, settings and reading. |
| gain | The normalization relating the response to the target equations. A gain tending to zero can amplify residual errors on division. |
| ambient Hom | All maps in a larger category. Restrict to the maps allowed by the chosen operations and future tests before claiming uniqueness. |
| `LightProfinite` and `LightCondSet` | [Finite-stage observations](../03_FORMALIZATION/D0/Condensed/LightVerificationSheaf.lean) use light profinite test spaces and sheaves on them. For an effective epimorphism, a readout agreeing on pairs in each fibre descends uniquely. Check both hypotheses for the chosen comparison. |
| `ColFinMat ZPhi` | [Column-finite matrices](../03_FORMALIZATION/D0/Condensed/ColumnFiniteSolidTower.lean) over $\mathbb Z[\varphi]$ have finite support in each column. To apply a matrix to infinite data, specify the domain and prove the required analytic bounds. |
| External SI calibration | [`derive_physical_observables`](../03_FORMALIZATION/D0/Bridge/SICalibrationClosure.lean) copies `H0`, `GN` and `Lambda` from the calibration. The coefficients of the action are also inputs. The definition of `CoreProducesSIConstants` is `False`, so its negation gives no independent test of whether those constants can be derived. |
| `EXPLICIT_SUPPORT` | A row in the [module index](formal_support.csv) links the source to a consumer. To use a result, inspect the declaration and its hypotheses. The [source inventory](LEAN_DEPTH_CLASSIFICATION.md) groups files by path and length. Scientific acceptance requires a separate decision. |

## What a comparison establishes

A recorded match supplies external validation only within its stated tests.
The existence of a bridge or passport is not proof that the physical inputs
satisfy its assumptions.

| Incomplete statement | What the reader needs instead |
|---|---|
| `archive pressure explains X` | Specify the derivative, the variation and its measured effect on $X$. |
| `passport confirms Z` | Report the statistic, threshold, exclusions and outcome on the declared data. |

For older terminology see the [previous crosswalk](https://github.com/gvakhrushev/d0_15/blob/be88bf4e895fbc15e12269d47662cc7f318efdf3/02_REGISTRY/VOCABULARY.md).
