# One-boost lower frames without S3 symmetry

This exact control uses the same pinned naked one-boost owner and periodic
`L=2` carrier as the [nodewise SL2 analysis](A4D_ONE_BOOST_NODEWISE_SL2_CONTROL_2026_11_28.md).
It imposes the explicit gauge `C_x[2]=e_0` and `C_x[3][0]=0` at all sites,
but does **not** impose spatial S3 symmetry. It does not describe arbitrary
lower frames or change the owner or status of any claim.

In this gauge the 48 spatial entries of `C_x[3]` enter the solder equations
and `boost(0,1)` channel homogeneously and linearly. The
[standard-library checker](certificates/a4d_one_boost_constant_c2_family_check.py)
reconstructs the full 320-by-48 coefficient matrix from the pinned owner
and finds exact rank 33. Its solution space is therefore 15-dimensional.
The condition that every `C_x` have rank two removes an algebraic subset;
the explicit member below proves the remaining set is nonempty. The earlier
seven-dimensional S3-equivariant space is a restricted subfamily.

For one explicit nonsymmetric rational member, the 16 lower frames have rank
two, satisfy the 256 solder and 64 `boost(0,1)` equations, and give

`rank M = rank [M;L] = 116`, `dim ker M = 12`,

where `M` is the 256-by-128 mixed operator and `L` is the 64-row
plane-containment operator. Thus every mixed solution for this **one** field
has `row(A_x) ⊆ row(C_x)` at all sites.

For independent changes `g_x∈SL(2,C)` of this fixed lower-plane field, the
checker verifies the polynomial wedge identity and computes rank 52 for the
64-column plane-restricted operator. The lower-plane space is unchanged, so
`rank [M(g);L]=64+52=116` for the entire frame orbit. Since the identity frame
attains rank 116, plane containment and coframe degeneracy hold on a nonempty
Zariski-open dense subset of that orbit. Exceptional simultaneous frames and
other fields in the 15-dimensional family are **not** resolved by this
example. In particular, no universal stationary no-go or physical GR result
is asserted; `GR_closed=false` remains in force.

Replay:

```sh
python3 -B -O 02_REGISTRY/research/certificates/a4d_one_boost_constant_c2_family_check.py
```
