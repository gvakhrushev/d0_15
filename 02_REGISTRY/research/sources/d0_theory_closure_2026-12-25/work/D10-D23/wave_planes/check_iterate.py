"""Exact local checks for ITERATE_RU.md. No imports from other worktrees."""

from fractions import Fraction as Q
from itertools import combinations, product
from pathlib import Path
import re

from sympy import Matrix, expand, eye, factor, symbols


def angular_terms():
    """Second term of item 3 of C2 SYMBOL, in every skew direction."""
    g = Matrix(4, 4, lambda i, j: symbols(f"g{min(i,j)}{max(i,j)}"))
    z = Matrix(symbols("z0:4"))
    s = Matrix([*symbols("s0:3"), 0])
    count = 0
    e = [eye(4)[:, i] for i in range(4)]
    for k in range(3):
        i, j = [l for l in range(3) if l != k]
        for a, b in combinations(range(4), 2):
            D = (e[a]*e[b].T - e[b]*e[a].T)*g
            value = -D[k,k]*s.dot(z) + z[k]*s.dot(D[:, k])
            reduced = sum(s[l]*(z[k]*D[l,k] - z[l]*D[k,k]) for l in (i, j))
            assert expand(value - reduced) == 0
            count += 1
    print("cyclic axes and six independent angular tests:", count)


def recovery():
    """Type of a coordinate, 0 for zero, 1 for pi, 2 for all others."""
    def children(k):
        return product(*[(0, 1) if c == 0 else (2, 2) for c in k])

    def depth(k):
        assert k != (0, 0, 0)
        if 1 not in k:
            return 0
        for q in children(k):
            if 1 in q:
                assert q.count(0) < k.count(0)
        return 1 + max(depth(q) for q in children(k))

    levels = [depth(k) for k in product(range(3), repeat=3) if any(k)]
    assert max(levels) == 3
    print("recovery from W, no zero leaf:", [levels.count(i) for i in range(4)])


def bounds():
    # Read the displayed choices, so typos in the admissible schedule fail.
    body = Path(__file__).with_name("ITERATE_RU.md").read_text(encoding="utf8")
    rows = [[Q(value.strip().replace(",", ".")) for value in line.split("|")[1:-1]]
            for line in body.splitlines() if re.match(r"^\| 0,\d+ \|", line)]
    assert len(rows) == 4 and all(len(row) == 4 for row in rows)
    a, tau = Q(239, 500), Q(1, 2)
    previous = 2*a
    for b, gamma, lam, d in rows:
        assert b < min(1, previous)
        assert a < lam < gamma < min(b, 2*a)
        # Powers of the last three terms in (7), without using formula (5).
        r = gamma/a - 1
        exponents = (b-r*(2-b), a+b-r*(3-b), 1+tau-r*(2-tau))
        margins = [e-gamma for e in exponents]
        margins.append(gamma - (lam/a-1)*(2-gamma) - lam)
        assert min(margins) > 0
        assert d == a + lam and d < min(a+b, 2*b, 1+tau)
        previous = d
        print("b", b, "min strict margin", min(margins), "result", d)
    assert previous - 1 == Q(1, 100000)
    assert 10*a - 3*a*a - a**3 - 4 < 0  # First bound of D4 CURL (1).
    assert max(row[-1] for row in rows[:3]) < 1  # Last pass matters here.


def threshold():
    x, t = symbols("x t")
    q = 2+x-2*x/(1-x)
    first = factor((2*x/(1+x)-q)*(1-x)*(1+x))
    second = factor((3*x/(2+x-t)-q)*(1-x)*(2+x-t))
    assert expand(first) == x**3+2*x**2+3*x-2
    assert expand(second-x**3-2*x**2-7*x+4-t*(2-3*x-x*x)) == 0
    assert first.subs(x, Q("0.4779672")) < 0 < first.subs(x, Q("0.4779673"))
    a = Q(239, 500)
    limit = 2+a-3*a/(2+a-2*a/(1-a))
    assert limit == Q(10977081, 42189500)
    assert first.subs(x, a) > 0 and second.subs({x:a, t:limit}) == 0
    assert second.subs({x:Q(48713, 100000), t:0}) > 0
    print("first root between 0.4779672 and 0.4779673, tau at 239/500:", limit)


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Use Python without -O")
    angular_terms()
    recovery()
    bounds()
    threshold()
