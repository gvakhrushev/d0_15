"""Book-03 controls on sixteen real components, in chronological order."""
from fractions import Fraction
from itertools import product
from math import comb
from pathlib import Path
import runpy

algebra = runpy.run_path(str(Path(__file__).with_name("controls.py")))
O, I, P, T, Port, C, S = (algebra[k] for k in "O I P T Port C S".split())
gate, phase, weights, total, require = (algebra[k] for k in "gate phase weights total require".split())
addresses = range(4)
# Each raw block is in the basis 1,i,j,k. No spin slice is discarded.


def basis(i, component):
    return tuple(tuple(I if (j, k) == (i, component) else O for k in addresses)
                 for j in addresses)


def local(i, s):
    a, b, c, d = s
    return (-b, a, -d, c) if i >= 2 else s


def common(i, s):
    a, b, c, d = s
    return -c, d, a, -b


def tick(z, letter):
    if letter == "M":
        return tuple(tuple(T*x + (P if i >= 2 else -P)*y
                           for x, y in zip(row, z[i ^ 2])) for i, row in enumerate(z))
    if letter == "W":
        return z[0], z[1], z[3], z[2]
    require(letter in ("X", "Y", "A", "B"), "unknown operation")
    return tuple((local if letter == "X" or (letter == "AB"[i % 2]) else common)(i, s)
                 for i, s in enumerate(z))


def play(z, word):
    for letter in word:
        z = tick(z, letter)
    return z


def script(i, j, imag):
    require(i < 2 <= j and i >= 0 and j < 4, "outside physical edges")
    route = "W" if i + 2 != j else ""
    first = ("ABXY", "XABY")[i]
    last = ("YAB", "ABY")[i] if imag else first
    return route + ("X" if imag else "") + "M" + first + "M" + last + route


def plane(z, a=0):
    return tuple(Port(x[a], x[a+1]) for x in z)


def target(z, i, j, imag):
    # One X on entry, then three on exit. The imaginary
    # part of the second plane is taken in physical (+k) order.
    if imag:
        z = phase(z, j)
    z = gate(gate(z, i, j), i, j)
    if imag:
        for _ in range(3):
            z = phase(z, j)
    return z


def flip(z):
    return z[1], z[0], z[3], z[2]


def blocks():
    gates = {script(i, j, a): (i, j, a)
             for i, j, a in product(range(2), range(2, 4), range(2))}
    require(len(gates) == 8, "controls must be distinct")
    for k in addresses:
        edges = {frozenset((i, j)) for i, j, a in gates.values() if k not in (i, j)}
        require(edges == {frozenset((k ^ 1, j)) for j in addresses if k//2 != j//2},
                "no two-arm star on the complement")
    vectors = [basis(i, c) for i, c in product(addresses, repeat=2)]
    for v in vectors:
        for letter in "MXWY":
            require(tick(flip(v), letter) == flip(tick(v, letter)), "lost old symmetry")
    for word, (i, j, a) in gates.items():
        require(len(word) in (10, 12), "letter count")
        require(word.count("A") == word.count("B") == 2, "two order decisions")
        fixed = word.replace("A", "X").replace("B", "Y")
        reversed_order = word.replace("AB", "BA")
        hits = [0, 0]
        for v in vectors:
            z = play(v, word)
            require(all(plane(z, d) == target(plane(v, d), i, j, a) for d in (0, 2)),
                    "wrong action on a spin coordinate")
            require(all(z[k] == v[k] for k in addresses if k not in (i, j)),
                    "changed spectator signal")
            hits[0] += play(v, fixed) != z
            hits[1] += play(v, reversed_order) != z
        require(min(hits) > 0, "accepted a changed program selector")
    one = basis(0, 0)
    require(flip(target(plane(one), 0, 2, 0)) != target(flip(plane(one)), 0, 2, 0),
            "claimed obstruction absent")
    print("8 blocks, 16 real basis columns each, 4 complements, 16 bad selectors rejected")


def law(x):
    # An internal polynomial rival. Agrees at both stops, is positive
    # on occupied labels, is normalized, and respects all ties.
    drift = (x[2]-x[3]).sq()
    purity = total(tuple(y.sq() for y in x))
    y = tuple(xi*(I+drift*(xi-purity)) for xi in x)
    require(total(y) == I and all(u.sign() >= 0 for u in y), "not a law")
    return y


def anchors():
    s = basis(0, 0)
    v = play(s, "MWM")
    require(plane(v) == (S, Port(-P.sq()), Port(P*T), Port(P*T)), "second stop")
    x = weights(plane(v))
    require(x[0] == x[1] + x[3] == P.sq(), "joint shift")
    require(2*x[0] + x[3] == I, "return length")
    require((x[0].sq()-x[1].sq()-x[3].sq()).sign() > 0, "fourth power must fail order")
    require(law(weights(plane(s))) == weights(plane(s)) and law(x) == x, "rival calibration")
    w = play(v, script(0, 2, False))
    y = weights(plane(w))
    require(v[3] == w[3] and x[3] == y[3] and law(x)[3] != law(y)[3],
            "two-stop rival would not transmit")
    # The same block also changes the fourth-power normalization.
    require(x[3] != O and total(tuple(u.sq() for u in x)) != total(tuple(u.sq() for u in y)),
            "fourth power failed to transmit")
    gap = law(x)[3] - law(y)[3]
    require(gap == -7023138816*I + 11363677312*P, "wrong witness")
    require((10**6*gap - 2043*I).sign() > 0 and (10**6*gap - 2044*I).sign() < 0,
            "change outside the displayed interval")
    print("Both calibrations survive the polynomial rival. Exact change at 11", gap.coeff())


def probability(n, p):
    return [comb(n, k) * p**k * (1-p)**(n-k) for k in range(n+1)]


def risk(n, p, q, bit):
    # Direct binomial sums instead of the recursion used in Lean.
    c = probability(n, q if bit else p)
    prefix = [Fraction(0)]
    for t in c:
        prefix.append(prefix[-1]+t)
    err = Fraction(0)
    for i, x in enumerate(probability(n, p)):
        for j, y in enumerate(probability(n, q)):
            # Strict preference for the second count. A tie means stop.
            yes = 1-prefix[(i+j)//2+1] if i < j else prefix[(i+j+1)//2] if j < i else 0
            err += x*y*(1-yes if bit else yes)
    return err


def tests():
    runs = 0
    for n in (0, 1, 4, 10, 24):
        for i, j in product(range(5), repeat=2):
            p, q = Fraction(i, 4), Fraction(j, 4)
            a, b = [risk(n, p, q, decision) for decision in (False, True)]
            require(0 <= min(a, b) <= max(a, b) <= 1, "invalid error")
            require(2*(n*(p-q))**2*max(a, b) <= 9*n, "error bound")
            require(p != q or a+b == 1, "phantom transmission")
            runs += 2
    require(risk(24, Fraction(1, 4), Fraction(3, 4), True) < Fraction(1, 50),
            "decoder has no power")
    require(risk(1, Fraction(1, 2), Fraction(1, 2), True) > Fraction(1, 2),
            "tie convention changed")
    print(runs, "exact error probabilities including ties, null and deterministic laws")


if __name__ == "__main__":
    blocks()
    anchors()
    tests()
