# One-boost stationary control under transverse frame changes

For a wider gauge-fixed family without S3 symmetry and an additional explicit nonsymmetric lower field, see the [15-dimensional family control](A4D_ONE_BOOST_CONSTANT_C2_FAMILY_2026_11_29.md).

For a second, S3-equivariant lower-plane field, see the
[exceptional-rank control](A4D_ONE_BOOST_S3_PLANE_EXCEPTION_2026_11_29.md).
It identifies an actual failure of mixed-kernel plane containment while
verifying determinant degeneracy for that whole exceptional kernel. The
results below concern the original explicit lower-plane field.

This is an exact **partial** result for the pinned naked `S_star` one-boost
background on the periodic `L=2` lattice. It does not close the selected
four-channel full-affine task, classify the full E(2) carrier, or establish a
physical GR result. The source is
[`a4d_curved_stationary_sector_check.py`](certificates/a4d_curved_stationary_sector_check.py)
(SHA-256 `a2f8e9aa1b70654dc7d42850c06091bbafef542520da76eb0283501988d9cdfd`).

[`a4d_one_boost_nodewise_sl2_control.py`](certificates/a4d_one_boost_nodewise_sl2_control.py)
uses only Python's standard library and exact fractions. It reconstructs all
384 connection-Euler rows from the original curvature and variation formula;
these rows were also compared entry by entry against the original SymPy owner.
It pins the owner and a digest of the full rational row matrix. The explicit
16 site frames in the checker have `C_x = [e_0; b_x]`, each of rank two;
`E_v=0` and the `boost(0,1)` channel vanish.

For this one rational `C` the 256 mixed equations form a matrix `M` with
128 unknown upper-row entries. A 64-row matrix `L` tests
`row(A_x) ⊆ row(C_x)` at every site. Initially `rank M=rank [M;L]=116`.
The same is exactly true for a nonconstant 16-site shear and for a second
explicit 16-site SL(2,Q) frame made from lower-triangular, diagonal and
upper-triangular factors. Thus all solutions of these *three* mixed systems
have degenerate 4×4 coframes. This is not a statement for all frame changes.

The equality of ranks does not mean that changing only `C` preserves the
mixed Euler equations at fixed `A`: stacking the initial matrix with the
sheared matrix gives rank 122, while stacking it with the other SL(2,Q) frame
gives rank 128. The latter two 12-dimensional mixed kernels intersect only in
zero. The certificate also constructs an `A` in the initial kernel which
fails the sheared equations. Accordingly, invariance of the lower 2-plane or
of `C_2 ∧ C_3` alone does not prove the desired general no-go.

## A global reduction for all 16 independent frames

For this same fixed lower-frame field, the
[`a4d_one_boost_all_node_sl2_rank_reduction.py`](certificates/a4d_one_boost_all_node_sl2_rank_reduction.py)
proves a result for **all** simultaneous, independent `g_x ∈ SL(2,C)`. Write
`A_x[a]=u_x[a,2] C_x[2]+u_x[a,3] C_x[3]` on the plane-containment subspace.
Then `A_x[a] ∧ C_x[2]=−u_x[a,3] W_x` and
`A_x[a] ∧ C_x[3]=u_x[a,2] W_x`, where `W_x=C_x[2]∧C_x[3]` is unchanged
by every `g_x`. The resulting 256×64 mixed operator has exact rank 52;
the 64 independent rows of `L` define the containment subspace. Consequently

`rank [M(g);L] = 64+52 = 116` for every `(g_x) ∈ SL(2,C)^16`.

It follows that containment holds **if and only if** `rank M(g)=116`.
The exact rank at the identity is 116, so a 116×116 minor is a nonzero
polynomial on `SL(2,C)^16`. The desired degeneracy therefore holds on a
nonempty Zariski-open set, including the identity; the product group is
irreducible, so this set is dense. This is a generic all-node result, not a
proof for its exceptional algebraic complement. The smallest remaining
obligation on this frame orbit is to exclude a simultaneous-node rank drop
`rank M(g)<116`, or exhibit one. `E_v=0` and `boost(0,1)=0` are preserved
on the orbit by the local linearity and transverse-wedge invariance.

Run `python3 -B -O 02_REGISTRY/research/certificates/a4d_one_boost_all_node_sl2_rank_reduction.py`.

## Every SL(2,C) frame change at one node

For this same `C`, fix the other 15 sites and allow **every**
`g_0=[[a,b],[c,d]] ∈ SL(2,C)` at the origin. The separate standard-library
[`a4d_one_boost_origin_sl2_theorem.py`](certificates/a4d_one_boost_origin_sl2_theorem.py)
proves `rank M(g_0)=rank [M(g_0);L]=116`. Consequently every mixed solution
has `row(A_x) ⊆ row(C_x)` at all 16 sites. The conclusion includes all
exceptional algebraic frames, not just rational frames or a generic set.

The checker first eliminates the 120 columns away from the origin with
constant pivots of rank 112. The remaining augmented pencil has eight columns
and entries affine in `a,b,c,d`. Every 5×5 minor has total degree at most
five. Exact rank checks on the 126 integer points of the four-dimensional
simplex with coordinate sum at most five prove all these minors vanish
identically, because that simplex is unisolvent for polynomials of total
degree at most five. Thus `rank [M;L]≤116` for every complex frame matrix.

For the lower bound, the checker verifies a 4×4 residual minor proportional
to `b^4` and another proportional to
`(a+5b−2d)(a+7b−2d)(3a+11b−2d)(3a+13b−2d)`. If both vanish on `SL(2,C)`,
then `b=0`, `ad=1` and, after scaling `d` to 1, either `a=2` or `a=2/3`.
On each of these two branches the checker computes two further 4×4 minors
as polynomials in `c` and verifies their exact greatest common divisor is 1.
Thus at least one minor is nonzero at every frame in `SL(2,C)` and
`rank M≥116`. This establishes the containment for the whole group.

Run `python3 -B -O 02_REGISTRY/research/certificates/a4d_one_boost_origin_sl2_theorem.py`.
An independent symbolic calculation over `Q(a,b,c,d)` also returned the
augmented residual rank 4 and confirmed both exceptional-branch gcds.

## Any one node, for rational frames with good reduction

The exact standard-library
[`a4d_one_boost_single_node_good_reduction.py`](certificates/a4d_one_boost_single_node_good_reduction.py)
extends the original-field one-node control to **each** of the 16 sites,
with the other 15 frames fixed, for rational `g ∈ SL(2,Q)` whose entries
have denominators not divisible by 11. It proves `rank M(g)=116`, and hence
plane containment and coframe degeneracy, for this entire arithmetic class.

The checker reduces the same pinned mixed equations modulo 11. After an
invertible plane/complement change of basis, it eliminates the 52-dimensional
plane operator and obtains a 204-by-64 quotient. The change of one node's
frame affects only four columns. Six independently selected quotient minors
reduce the coverage test to 4-by-4 determinants and cover all `16*1320=21120`
one-node frames in `SL(2,F_11)`. The basis change is also invertible modulo 11,
so a nonzero mod-11 minor lifts to a nonzero rational minor for every such
good-reduction frame. The previously proved rank-116 upper bound completes
the equality. The two zero/nonzero determinant controls are also checked.

This arithmetic result does not cover rational matrices with a denominator
divisible by 11, other complex matrices, or simultaneous changes at multiple
sites. At the origin the stronger all-`SL(2,C)` theorem above already applies.

Run `python3 -B -O 02_REGISTRY/research/certificates/a4d_one_boost_single_node_good_reduction.py`.

## Independent all-parameter shear subcase

Fix all sites except the origin and let its frame change by
`g_0(t)=[[1,t],[0,1]]`, for **every** `t ∈ C`. The checker proves that
`rank M(t) = rank [M(t);L] = 116`, so the containment and coframe degeneracy
hold throughout this one-parameter family. `E_v=0` remains true by linearity
and the verified curvature support; `boost(0,1)=0` remains true because the
transverse wedge is unchanged.

The proof is not a finite-sample inference. `M(t)` is affine in `t` and only
the origin's eight unknown columns vary, so every 117×117 minor of `[M(t);L]`
has degree at most eight. The exact augmented rank is 116 at nine distinct
rational parameters, hence every such minor is identically zero. A selected
116×116 minor is its nonzero value at zero times
`(5t−1)(7t−1)(11t+1)(13t+1)`; its identity is checked at nine points using
the same degree bound. At its four roots `1/5`, `1/7`, `−1/11`, `−1/13`,
separate exact rank checks still give 116. This proves the statement over the
complex field, including those exceptional values.

Run `python3 -B -O 02_REGISTRY/research/certificates/a4d_one_boost_nodewise_sl2_control.py`.
The next missing step is a uniform argument for simultaneous arbitrary
`g_x ∈ SL(2)` at all 16 sites and the other admissible `C_x` families. The
local control neither supplies that argument nor excludes a nondegenerate
stationary solution on another background or action. No claim status or owner
is changed.
