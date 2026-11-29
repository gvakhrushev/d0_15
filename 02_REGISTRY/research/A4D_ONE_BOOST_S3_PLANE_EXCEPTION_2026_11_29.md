# One-boost S3 lower frames: an exceptional rank drop

For a second member of this S3 subfamily, including an exact rank-100 mixed kernel with eight individually nonzero determinant directions, see the [separate rank-100 control](A4D_ONE_BOOST_S3_RANK100_EXCEPTION_2026_11_29.md).

This is an exact control for the same naked one-boost, periodic `L=2`
background and pinned Euler owner used by the
[nodewise SL2 control](A4D_ONE_BOOST_NODEWISE_SL2_CONTROL_2026_11_28.md).
It concerns another explicit field of lower two-planes, not a general
classification of the full stationary system. No registry status or owner
is changed, and physical admission, the full-affine problem and GR remain
open.

## A seven-parameter subfamily and an exact exception

Fix `C_x[2]=e_0` and `C_x[3][0]=0`, and impose equivariance under spatial
permutations `S3`. The remaining spatial entries of `C_x[3]` have 12 orbit
coordinates `(x_0, |x_spatial|, x_j)`. On this ansatz the solder equations
and the boost(0,1) channel are a homogeneous linear map of rank 5. Its
solution space therefore has dimension 7. This is a subfamily with the stated
gauge and symmetry, not a parametrization of all admissible `C` fields.

The [exact standard-library checker](certificates/a4d_one_boost_s3_plane_exception_check.py)
specifies one rational member of this family; all 16 lower frames have rank
two and satisfy the solder and boost(0,1) equations. Let `M` be its 256-by-128
mixed-channel matrix and `L` the 64 independent equations expressing
`row(A_x) ⊆ row(C_x)` at all sites. Exact elimination gives

`rank M = 104`, `dim ker M = 24`, and `rank [M;L] = 112`.

Thus the mixed kernel is **not** contained in the lower-plane subspace. An
explicit kernel vector has, at `x=(0,0,0,1)`,
`C_x=[(1,0,0,0); (0,0,0,-3)]` and `A_x[0]=(0,8/3,8/3,0)`, outside
`row(C_x)`. Its other upper row vanishes everywhere. Hence the remaining
rot(2,3) channel also vanishes; together with the verified solder, boost and
mixed channels this gives an exact joint Euler-zero **degenerate** coframe.
At that site its rank is 3. Independently, the original symbolic Euler owner
was evaluated on this same witness: all 256 solder and 384 connection
components vanished.

This disproves the stronger assertion that every mixed solution for this
family must satisfy `row(A_x) ⊆ row(C_x)`. It does **not** provide a
nondegenerate stationary solution. In fact, for the entire 24-dimensional
mixed kernel at this explicit frame, each of the 16 determinant polynomials
is identically zero. The checker evaluates every diagonal and polarized
coefficient in a nullspace basis: `16*(24+24*23/2)=4800` exact tests, plus
negative controls.

## All independent frame changes on this orbit

For independent `g_x ∈ SL(2,C)` changing the lower frame at each site, the
plane-containment subspace is fixed. Writing upper rows in the lower frame
reduces the mixed matrix to a 256-by-64 operator depending only on the
wedges `C_x[2] ∧ C_x[3]`; its rank is 48. The 64 independent containment
equations therefore give, on this entire frame orbit,

`rank [M(g);L] = 64+48 = 112`,

and mixed-kernel containment holds exactly when `rank M(g)=112`. The checker
verifies the quadratic frame identity on a 15-point unisolvent simplex; each
output column depends only on the frame at its own site, so this gives the
polynomial identity for independent site frames as well. Explicit nonuniform
SL2 frames attain rank 112, proving that containment and determinant
degeneracy hold on a nonempty Zariski-open dense subset of this orbit.

The identity frame above lies on the exceptional set `rank M < 112` and
already shows that its analysis cannot consist merely of proving containment
everywhere. Its determinants still vanish identically. Whether a
**nondegenerate** mixed or full stationary solution exists at another
exceptional frame, or for another admissible lower-plane field, remains open.

Replay from the repository root:

```sh
python3 -B -O 02_REGISTRY/research/certificates/a4d_one_boost_s3_plane_exception_check.py
```
