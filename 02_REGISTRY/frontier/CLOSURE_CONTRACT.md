# D0 Theory Closure Contract

This file fixes the **definition of done** for the research programme.  Its purpose is
to prevent frontier inflation: decomposing one vague obstruction into several precise
lemmas must not be counted as making the theory less complete.

## 1. Completion is classification, not absence of possible questions

A D0 question is terminal when it is in one of four states:

1. **CORE** — internally derived and machine-owned.
2. **NO-GO** — internally proved not derivable from the frozen present core.
3. **BRIDGE / PASSPORT** — the exact external mathematical or physical input is named,
   typed, and separated from the core.
4. **EMPIRICAL TEST** — the internal observable is frozen and only comparison with data
   remains.

A terminal NO-GO or passport is **not an open core debt**.

The theory is not required to eliminate every conceivable external bridge, derive every
Standard-Model/cosmological number, or formalize every mathematical framework that can
be connected to D0.

## 2. What counts as a load-bearing blocker

A new target may enter the active closure frontier only if at least one is true:

- it can change a frozen internal observable/readout;
- it is needed to type or prove an existing CORE claim;
- it reveals status inflation: the registry says CORE/CERT but the implementation proves
  materially less;
- without it an existing residual cannot be classified as CORE, NO-GO, bridge/passport,
  or empirical.

Interesting extensions that do not satisfy these conditions are parked as **OPTIONAL
EXTENSIONS**, not counted against closure.

## 3. Progress metric: independent blocking entropy

Do **not** count:
- theorem count;
- issue count;
- named proof-target count;
- downstream consumers of one missing primitive.

Count instead the number of **independent unclassified choices** that can alter a core
result.

When one broad question is decomposed into five precise consequences of the same missing
map, blocker count remains one.  When a NO-GO proves that a whole family of candidates
cannot work, blocker count decreases even if the registry gains several explanatory
theorems.

## 4. Representation / neutral-current frontier — terminal classification

The finite-generation grading frontier now illustrates an actual blocker reduction.

The graph-derived degree operator is `diag(24,22,20)`.  Every compatible rational
involution has been exhaustively classified into exactly eight diagonal sign patterns.
The two scalar cases `±I` give the scalar `nc = 12` branch; every one of the six
non-scalar cases gives `nc = 8`.  Once the owned terminal Fourier sign pattern
`(+,-,+)` is admitted as the grading source, every one of the six sector-to-fibre
bijections produces an actual compatible non-scalar grading operator and the same
readout `nc = 8`; the placement choice is therefore observable-gauge.

The obvious attempts to derive that non-scalar action from the present core are now
closed rather than left as new targets:

- direct scene/address parity is scalar `-I` and gives `nc = 12`;
- the canonical RawZone active/neutral `2+1` split is an involution but does not commute
  with the intrinsic degree operator;
- the verifier line-swap has abstract eigensigns `(+,-,+)` but likewise fails degree
  compatibility;
- the ordinary pointwise `Omega8` orientation action extends canonically through
  `V9/V11/V13`, but it preserves every zone tag, so its induced action on the
  three-zone generation quotient is exactly `+I` and again gives `nc = 12`.

Therefore the present core does **not** contain a derivation of a non-scalar generation
grading.  The exact missing datum is representation provenance: a semantic
Fourier-sector → intrinsic-degree-fibre representation bridge.  This is already the
registered `PRIM-GRADING-NEUTRAL-CURRENT-OPERATOR` component of
`PRIM-FINITE-SPECTRAL-TRIPLE-REP`.

Under this closure contract that residual is now **terminally classified as
NO-GO / explicit BRIDGE**, not an active core blocker.  Further finite-spectral-triple
work is an optional extension unless the project explicitly promotes a stronger
representation output into the definition of done.

## 5. Delegated integrity audits — terminal classification

**Active independent blocker count from #11/#12/#13: 0.**  The audits have terminal
outcomes; the existence of sharper continuation targets does not reopen them.

- Sedenion audit (#11): **terminal algebra split; final representation typing re-opened.** A genuine recursive Cayley–Dickson carrier,
  Brown scalar-extension S3 automorphism, Cl(0,8) left-action and Witt CAR layer are formalized.
  The old three-label “three generations” owner remains deprecated. The later PR #28 supplied substantial
  algebraic support and executable rank evidence, but its own scope explicitly states that it does not construct
  a typed map into the D0 generation carrier. The subsequent Lean owner for “three independent families” proves
  declared dimension arithmetic and one nonzero projector, not a direct-sum theorem for three explicit ideals;
  the “single gauge sector” owner proves only 8+3+1=12 plus reflexivity, not Lie brackets or S3 commutation.
  Therefore D0-SEDENION-D0-REPRESENTATION-FUNCTOR-001,
  D0-CLIFFORD-THREE-INDEPENDENT-FAMILIES-001, and
  D0-CLIFFORD-SINGLE-GAUGE-SECTOR-001 are PROOF-TARGETS again. This does not reopen the Brown/Cl(0,8)/CAR
  algebraic core; it isolates the exact remaining representation-theoretic work.
- Quantum propinquity audit (#12): **terminal downgrade.**  The owned theorem is the
  generic golden pseudometric Cauchy theorem.  Genuine Rieffel/Latremoliere stage
  structure and propinquity convergence are explicitly typed bridge targets/passports,
  not claimed CORE.
- Alpha critical-carrier normalization audit (#13): **terminal split.**  The phi^3
  critical-line asymptotic is CORE.  The exact mu2 value from
  `c2 := mu2 * log(alpha)` is explicitly a calibration identity; independent origin
  of the level constant is a continuation target/passport, not an unclassified core
  ambiguity.
- SymTFT smoothing (#15): remains an **optional extension**.  The proposed formula now
  has an exact no-go check: its `u*` is negative and fixing smoothing still leaves the
  independent `k` choice.  This does not enter the active blocker count.

## 5.1 Level-II gravity/matter carrier — current closure boundary

The A1/C1 research passes reduce one broad Level-II ambiguity into typed pieces:

- the A1 compensator construction gives a genuine finite variational Ward identity on the
  unsigned endpoint-sum carrier;
- C1 gives an explicit Euclidean H-equivariant isometric embedding from its 326-dimensional
  kernel into the 327-dimensional signed-current/Hodge kernel, with one canonical matter-only
  complement mode;
- these two statements do **not** identify the unsigned Ward operator with the signed Hodge
  divergence.

A subsequent ownership audit closes the previously listed rho/metric sub-blocker for the
currently owned scene action: `D0-SCENE-SPECTRAL-ACTION-001` is literally instantiated with
the unit conformal weight `ρ1≡1`. Hence its A1 edge weight is `W=I`, exactly the Euclidean
metric used by C1. The Perron profile remains a compatible optional weighted extension, not a
required ownership bridge for this lane.

Accordingly, the former blocker "no common matter/gravity carrier map exists" and the later
"prove A1 uses Perron rho" formulation are both no longer the correct frontier description.

The active residual is now:

1. formalize the explicit C1 map and projector in Lean;
2. prove typed source/action coupling across U and classify the one-dimensional signed-current
   complement omega;
3. determine whether the completed A1 action derives any nontrivial Poisson/TT kinetic operator
   (separate A-X research).

This remains one coupled Level-II assembly blocker, not three independent theory failures.
A future decision to replace the owned unit-weight scene action by an inhomogeneously weighted
scene action would create a new extension obligation; it must not be retroactively counted as
an unresolved blocker of the present lane.

## 6. Stop rule

Research on a lane stops when its load-bearing ambiguity is terminally classified.
Further mathematics may continue as an extension, but it must not silently move the
definition of a completed D0 theory.

The global closure target is therefore:

> **zero unclassified load-bearing internal ambiguities, with every remaining interface
> explicitly CORE, NO-GO, BRIDGE/PASSPORT, or EMPIRICAL.**

This target is intended to decrease monotonically even while the explanatory theorem
graph grows.
