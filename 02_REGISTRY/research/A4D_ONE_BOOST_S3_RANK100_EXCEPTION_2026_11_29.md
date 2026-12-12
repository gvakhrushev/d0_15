# One-boost S3 lower frames: a rank-100 exception

This exact control uses the pinned naked one-boost `S_star` owner and the
same periodic `L=2` lattice as the [nodewise SL2 control](A4D_ONE_BOOST_NODEWISE_SL2_CONTROL_2026_11_28.md).
It studies a second explicit member of the seven-parameter S3-equivariant
lower-frame subfamily described in the [rank-104 example](A4D_ONE_BOOST_S3_PLANE_EXCEPTION_2026_11_29.md).
No registry status, claim owner, action or physical GR conclusion is changed.

The [standard-library checker](certificates/a4d_one_boost_s3_rank100_exception_check.py)
specifies the 16 rational frames `C_x=[e_0; b_x]`, pins the original owner
and reconstructs its 384 connection-Euler rows. All lower frames have rank two,
are spatially S3-equivariant, and satisfy `E_v=0` and the `boost(0,1)`
channel. The 256-by-128 mixed matrix `M` and the 64 containment equations `L`
satisfy

`rank M = 100`, `dim ker M = 28`, `rank [M;L] = 112`.

The lower-wedge reduction has rank 48. Thus this is an additional rank drop
inside the same S3 ansatz; it is not a classification of the full family.
With lexicographic site indices `0,...,15`, exact quadratic polarization over
the entire mixed kernel shows that the coframe determinant vanishes
identically at **each** of sites `0,1,2,4,8,9,10,12`. The checker tests all
`8*(28+28*27/2)=3248` coefficients. At each of the other eight sites it
constructs a mixed-kernel vector with nonzero determinant. In particular,
this disproves the statement that every determinant must vanish at every
site on the mixed kernel for every admissible `C`.

The explicit mixed witness at site 3 fails the remaining `rot(2,3)` channel
in 26 of its 64 components. Therefore it is **not** a solution of the full
stationary system. For this fixed lower frame, the eight identically singular
sites already exclude a coframe nondegenerate at every site in the mixed
kernel. This does not settle simultaneous exceptional SL2 frame changes,
other admissible lower-frame fields or the full-affine physical problem.
`GR_closed=false` remains in force.

Replay:

```sh
python3 -B -O 02_REGISTRY/research/certificates/a4d_one_boost_s3_rank100_exception_check.py
```
