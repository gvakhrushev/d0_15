# Two different questions called Hurwitz

## Which ranks survive integer doubling?

Start at $\mathbb Z$ and iterate the [Cayley–Dickson product](../Algebra/CayleyDickson.lean).
At depth $k$ the additive lattice has rank $2^k$. In this tower the following
three conditions are [equivalent](../Algebra/D0InternalDimensionSelector.lean).

* The sum of squared coordinates is multiplicative.
* Two nonzero elements always have nonzero product.
* $k\le 3$.

Expand the octonion identity once. It restricts along $x\mapsto(x,0)$ to
the earlier levels. Positivity excludes zero divisors there. The
[explicit zero product at depth four](../Algebra/SedenionTower.lean)
persists under the same inclusions. This proves both implications for
every depth.

[The external question](../Algebra/HurwitzLocalBoundary.lean) ranges over
all unital bilinear maps on nonzero real Euclidean spaces that compose the
squared norm. `remaining_hurwitz_open_is_single_precise_statement`
rewrites the conclusion using the set of four ranks. Proving it for all such
maps would require a separate classification theorem.

## Which phase maximizes the period-one expression?

[HurwitzMinimaxPhi](HurwitzMinimaxPhi.lean) studies the response phase
$\varphi^{-2}$ and the specified expression $1/\sqrt{a^2+4}$ at integers
$a\ge 1$. Its maximum is $1/\sqrt5$ at $a=1$. This comparison concerns a
family of continued-fraction tails. It supplies no hypothesis about real
algebras, and the dimension proof does not use it.
