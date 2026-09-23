# WRK-A4D-AFFINE-CARTAN-PATH-ALGEBRA-CLOSURE

## Class
WORKER

## Parent
`CTRL-GRAVITY-DYNAMICS-CLOSURE`

## State
PLANNED

## Scope
Own the finite affine Cartan group, its path transport and node-gauge law, the open and based curvature/torsion pair, the scalar Lie closure of nearest-neighbour generators on a strongly connected finite graph, the uniform-radius Lie no-go, the vanishing of pointwise derivations, the invertible local gate, and the crossed-product equivalence with the full endomorphism algebra. Keep syntactic path words unquotiented unless loop holonomy is trivial, and record path-expression cost.

## Boundaries
Retain `HODGE-CONSTITUTIVE-PRIMITIVE-REQUIRED`. The boundary that replaces the missing physical Cartan lift is `AFFINE-CARTAN-PATH-GEOMETRY-OWNED` together with `PHYSICAL-CONSTITUTIVE-ACTION-STILL-MISSING`. No physical Hodge selector, stress conservation, continuum Diff, scene bridge, or Fock-dimension multiple of the scalar site algebra. Existing chain, curvature, and Cartan no-go owners are not redefined. At period 2 the two oriented positive edge slots stay distinct. Open torsion is not a pure vector when curvature is nonzero. Based torsion differs from open torsion when the linear holonomy is not the identity. Factorized-local is not uniformly bounded compressed support.

## Affected Claims
- `D0-AFFINE-CARTAN-PATH-CLOSURE-001`

## Exit Condition
The three source modules pass narrow builds and `D0.All`, with repository, work, no-sorry, and generated-view checks. One PR against main. The manifest state stays PLANNED: origin/main already holds five worker slots in active states, including `WRK-A4D-PRIMAL-DUAL-FLUX-ENERGY-KERNEL`.

## Result
- `AFFINE-CARTAN-PATH-GEOMETRY-OWNED`
- `FINITE-CARTAN-SCALAR-LIE-CLOSURE-OWNED`
- `UNIFORM-BOUNDED-CARTAN-LIE-CLOSURE-NOGO`
- `FINITE-SCALAR-DERIVATION-NOGO`
- `SCALAR-CROSSED-PRODUCT-END-OWNED`
- `FACTORIZED-LOCALITY-RESOURCE-CLASSIFIED`
- `PHYSICAL-CONSTITUTIVE-ACTION-STILL-MISSING`
- `HODGE-CONSTITUTIVE-PRIMITIVE-REQUIRED` retained

Affine composition is `(U,a)(V,b)=(UV, a+Ub)`. The flat identity-linear gauge with shift `-L ξ` equals the existing forward coframe by a finite identity. Open torsion gauges by `T' = g_x T - F' b_y`. The scalar Lie closure of a strongly connected edge set is the constant annihilator, of dimension `n(n-1)`, and on the archive that dimension is `L^4(L^4-1)`. The associative crossed product has dimension `n^2`.

## Exact capstones
`affine_mul_assoc`, `affine_one_mul`, `affine_mul_one`, `affine_inv_mul`, `affine_mul_inv`, `affinePath_append`, `affinePath_reverse`, `affinePath_shift_eq_covariant_sum`, `affineGauge_lin`, `affineGauge_shift`, `affinePath_gauge`, `affineTranslation_flat_eq_forwardGaugeCoframe`, `affineOpenCurvature`, `affineOpenTorsion`, `affineOpen_eq_zero_iff_square_values_eq`, `affineOpenCurvature_gauge`, `affineOpenTorsion_gauge`, `affineBasedHolonomy`, `affineBasedHolonomy_gauge`, `open_based_curvature_relation`, `open_based_torsion_relation`, `edgeGenerator_bracket_of_pairwise_ne`, `nestedBracket_simplePath`, `edgeLieClosure_eq_annihilatesConstants`, `offDiagonalBasis`, `finrank_annihilatesConstants`, `archive_scalar_closure_finrank`, `no_uniform_radius_lie_closed`, `finite_scalar_derivation_eq_zero`, `localGate_inverse`, `localGate_fixes_constants`, `shift_mul_commute`, `crossed_monomial_mul`, `crossedEval`, `matrixUnit_eq_delta_shift`, `crossed_finrank`, `pathEval_append`, `pathEval_reverse`, `cost_add`, `cost_mul`, `cost_bracket`, `cost_reverse`.
