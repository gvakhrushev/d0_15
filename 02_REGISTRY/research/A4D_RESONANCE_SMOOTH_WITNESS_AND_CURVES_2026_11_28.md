# Resonance divisor: smooth rational witness and curve controls

This is a partial exact checkpoint for the owned holomorphic 24×24 symbol
`A(z)` on `(C*)^4`. The full higher-codimension rank stratification remains
open. No physical response, selected action, continuum result, claim status or
Lean owner is added.

The executable
[`a4d_resonance_absolute_irreducibility_and_strata_check.py`](certificates/a4d_resonance_absolute_irreducibility_and_strata_check.py)
uses standard-library exact arithmetic over `Q(i)` and `Q(i)(t)`. Its inputs
are pinned by SHA-256, including the earlier
[`a4d_resonance_divisor_slice_check.py`](certificates/a4d_resonance_divisor_slice_check.py)
and its exact 671-term numerator. The smooth-point proof below **consumes**
the previous owner's irreducibility of `P_+` over `Q(i)`; the new program
checks the source pin and smooth witness but does not re-prove that premise.

At `p=(1,i,1,-i)` the new checker verifies `P_+(p)=P_-(p)=0`,
`grad P_+=(-65536,-65536,-65536,-65536)` and
`grad P_-=(65536,-65536,65536,-65536)`. Both gradients are nonzero and
linearly independent; the intersection is transverse there and `rank A(p)=22`.
The previously owned point `(-1,-1,i,i)` is singular on `V(P_+)` and has
rank 22, so its singularity is no obstacle to the new smooth witness.

Given the prior irreducibility over `K=Q(i)`, the smooth `K`-rational point
proves absolute irreducibility: in characteristic zero the distinct geometric
factors form a transitive Galois orbit; if one factor vanished at a rational
point, all conjugates would vanish there, forcing the gradient of their
product to vanish if there were more than one. Consequently `P_+` and its
conjugate are geometrically irreducible. Together with the pinned factorization
and multiplicities, there are exactly two geometric hypersurface components,
each of generic matrix rank 23. This supporting proof does not alter the
review status of earlier candidate work in the task owner.

For `C_{ab;ε}={z_a=z_b=ε i, z_c z_d=-1}`, the checker proves rank 20 over
`Q(i)(t)` for each of the 12 labeled curves. For the 12 curves
`D_{ab;ε}={z_a=z_b=ε i, z_c=z_d=t}`, it proves generic rank 22 when the
free pair contains coordinate 0, and generic rank 24 when the fixed pair
contains coordinate 0: six cases of each kind. These are **function-field
generic** ranks; at exceptional parameter values a rank can decrease.
Permuting labels preserves the set of the 12 C-rank results; it does not by
itself prove an `S_4` symmetry of the full Lorentz-signature matrix.

The two rank-16 points `(i,i,i,i)` and `(-i,-i,-i,-i)` each lie on the six
curves of the corresponding **same** sign. Curves of opposite signs meet
instead at mixed points such as `(i,i,-i,-i)`. The exact 256-point fourth-root
grid has ranks `24:200`, `22:24`, `20:30`, `16:2`, and all 30 grid points of
rank 20 lie on the 12 stated C-curves. This is an exhaustive *finite-grid*
statement, not a completeness result for the complex rank-20 locus.

Run `python3 -B -O 02_REGISTRY/research/certificates/a4d_resonance_absolute_irreducibility_and_strata_check.py --check`
to compare the recorded output without writing it.
The input supplied in the pilot workspace was preserved; this copy corrects
its introductory description of the D-curves and same-sign intersections,
renames the misleading JSON key for all 12 D-ranks, and adds pin and incidence
checks. The original numerical rank distribution is unchanged. The next
algebraic blocker is the residual intersection/Fitting-ideal analysis: decide
whether further complex rank-at-most-20 components or lower ranks exist. A
finite grid cannot settle that question.
