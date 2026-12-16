"""Finite exact checks of the three-dimensional frame sum argument.
Strict-height comparison and the triad law are hypotheses, never inferred here.
"""
from fractions import Fraction as F


def need(ok, msg):
    if not ok:
        raise ArithmeticError(msg)


def upper(t, m, n, control=None):
    """Sum n inequalities for n F(x) <= m. Keep X distinct from every Y_j."""
    slack = F(m, n)-t
    need(0 <= t < F(m, n) <= 1, "strict upper bound")
    gamma = min(slack/3, F(1, n))
    coeff = [0]*(n+2)  # Y_0,...,Y_(n-1), X, constant
    violations = []
    for j in range(n):
        carry, l = divmod(j+m, n)
        sign = 1-2*carry
        # Terms are (variable, height, meridional complement flag).
        terms = ((n, t, carry), (j, F(j, n), carry), (l, F(l, n), 1-carry))
        heights = [1-p if flip else p for _, p, flip in terms]
        need(sum(heights) == 1-sign*slack, "oriented slack")

        # A simplex point is a triad's squared first row by orthogonal completion.
        # With carry and l=0 keep the equator fixed. The first entry can absorb
        # all remaining slack, since both t+slack <= 1 and 1-t >= slack.
        last = 0 if carry and l == 0 else gamma
        shifts = (slack-gamma-last, gamma, last)
        frame = [p+sign*s for p, s in zip(heights, shifts)]
        need(sum(frame) == 1 and all(0 <= q <= 1 for q in frame), "frame")
        for p, q in zip(heights, frame):
            need(sign*(q-p) >= gamma or p == q == 0, "comparison gap")

        # sign*(sum F - 1) <= 0. Expand F(v') = 1-F(v) symbolically.
        coeff[-1] -= sign
        for i, _, flip in terms:
            coeff[i] += sign*(1-2*flip)
            coeff[-1] += sign*flip

        if control:
            h = control
            need(all(h(1-p) == 1-h(p) for p in heights), "complement")
            need(all(sign*(h(q)-h(p)) > 0 or p == q == 0
                     for p, q in zip(heights, frame)), "order")
            if sign*(sum(map(h, heights))-1) > 0:
                need(sum(map(h, frame)) != 1, "hostile triad")
                violations.append(j)
    need(coeff == [0]*n+[n, -m], "cyclic cancellation")
    return gamma, violations


def main():
    count = 0
    for n in range(1, 10):
        for t in {F(i, d) for d in range(1, 11) for i in range(d+1)}:
            for m in range(int(n*t)+1, n+1):
                upper(t, m, n)
                count += 1
            if 0 < t < 1:
                u, v = int(n*t)+1, int(n*(1-t))+1
                lo, hi = 1-F(v, n), F(u, n)
                need(t-F(1, n) <= lo < t < hi <= t+F(1, n), "bracket")
    # Increasing, complement-preserving, exact on 0, 1/2 and 1.
    def cubic(p):
        return p*p*(3-2*p)

    x = F(2, 3)
    gap, bad = upper(x, 5, 7, cubic)
    need(cubic(x) == F(20, 27) > F(5, 7) and bad == [3, 4, 5, 6], "control")
    print(count, "upper certificates. Cubic at 2/3:", cubic(x), "> 5/7, gap =", gap,
          "violating indices =", bad)


def shifted_output():
    # The first label is certain at its pole. Its equatorial zero is missing.
    c = F(1, 3)
    for n in range(1, 9):
        for i in range(n+1):
            for j in range(n-i+1):
                x, y, z = F(i, n), F(j, n), F(n-i-j, n)
                a, b, d = c+(1-c)*x, (1-c)*y, (1-c)*z
                need(a+b+d == 1 and (a == 1) == (x == 1), "shifted pole")
                need(a > 0 and (a == x) == (x == 1), "equatorial shift")



def first_read():
    def h(t):
        return t*t*(3-2*t)

    def read(x, y):
        a = h(x)
        b = (1-a)*h(y/(1-x)) if x < 1 else F(0)
        return a, b, 1-a-b

    for i in range(13):
        for j in range(13-i):
            x, y = F(i, 12), F(j, 12)
            row = read(x, y)
            need(sum(row) == 1 and row[0] == h(x), "first recorded mass")
            for u, v in zip(row, (x, y, 1-x-y)):
                need(0 <= u <= 1 and (u == 0) == (v == 0), "support")
    y = F(1, 3)
    need(read(y, y)[1] == F(10, 27) and read(2*y, y)[1] == F(7, 27),
         "dependence on the complement")


if __name__ == "__main__":
    first_read()
    shifted_output()
    main()
