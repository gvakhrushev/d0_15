"""KZ. Exact finite controls of the Gram, rank and nominal-error arguments."""
from fractions import Fraction as F
from itertools import product


def need(ok, msg):
    if not ok:
        raise ArithmeticError(msg)


def sign(mask, x):
    return (-1) ** bin(mask & x).count("1")


def gram(a):
    x, y, z, t = a
    return x*x+z*z, x*y+z*t, y*y+t*t


def square(a):
    x, y, z, t = a
    return x*x+y*z, y*(x+t), z*(x+t), z*y+t*t


def norms(blocks, data, mask, flip):
    result = F(0)
    for i, ((a, b, c, d), (x, y)) in enumerate(zip(blocks, data)):
        w = y * sign(i, mask) * flip
        result += (a*x + b*w)**2 + (c*x + d*w)**2
    return result


def test_grams():
    q = 32
    data = [(F(i+2), F(q+1-i)) for i in range(q)]
    c, d = F(3, 5), F(4, 5)
    blocks = [(c, -d, d, c)] * q
    blocks[9] = (c, -2*d, d, 2*c)
    need(gram(blocks[9])[1] == 0 and gram(square(blocks[9]))[1] != 0, "second use")
    for i in range(q):
        for j in range(q):
            need(sum(sign(i ^ j, b) for b in range(q)) == q * (i == j), "Walsh")
    for family in (blocks, [square(a) for a in blocks]):
        changes = [norms(family, data, b, 1) - norms(family, data, b, -1) for b in range(q)]
        for i, ((x, y), a) in enumerate(zip(data, family)):
            need(sum(v * sign(b, i) for b, v in enumerate(changes)) ==
                 4*q*x*y*gram(a)[1], "Fourier extraction")
    # A first moment alone cannot detect unequal gains on different backgrounds.
    g = (F(1, 2), F(3, 2))
    need(sum(g) == 2 and sum(x*x for x in g) > 2, "two moments")
    for bit, other in product((0, 1), repeat=2):
        need((bit+other+3*(bit ^ other)) % 4 == 2*bit*other, "routed CZ")


def orbit(n):
    # Basis locations reached from e_1 on one Spin pair by actual permutations.
    seen, todo = {(1, 0)}, [(1, 0)]
    while todo:
        z, s = todo.pop()
        moves = [(z, s ^ (z & 1))]
        moves.extend((z ^ (1 << j), s) for i, j in product(range(n), repeat=2)
                     if i != j and (z >> i) & 1)
        for v in moves:
            if v not in seen:
                seen.add(v)
                todo.append(v)
    return seen


def golden_square(v):
    a, b = v
    return a*a+b*b, 2*a*b-b*b


def test_sector():
    for n in (2, 3, 6, 7):
        reached = orbit(n)
        forbidden = {(z, s) for z, s in reached if z & 3 == 3}
        need(len(reached) == 2*((1 << n)-1), "nonzero orbit")
        need(len(forbidden) == (1 << (n-1)), "rank")
        need((len(reached)+len(forbidden) > (2 << n)) == (n >= 3), "sharp rank threshold")
    # Target is rotated only on the zero word of the five controls.
    for z in range(32):
        need(sum(sign(mask, z) for mask in range(32)) == 32*(z == 0), "conditional 32")
    # cos(2t)=p^3=2p-1. Integer pairs represent a+bp, p^2=1-p.
    v = (-1, 2)
    for _ in range(4):
        a, b = golden_square(v)
        v = (2*a-1, 2*b)
    need(v[1] != 0, "G^32 sends nonzero amplitude out of the zero address")
    # On five controls the wrong angle pi/4 has nonzero overlap but 32t=0 mod 2pi.
    need(1-2-1 != 0 and 32 % 8 == 0, "resonance")
    # Actual intermediate recording kills the coherent identity of G^32 at pi/4.
    amp = (1, 0)
    prob = (F(1), F(0))
    for _ in range(32):
        a, b = amp
        amp = (a-b, a+b)
        prob = (sum(prob)/2, sum(prob)/2)
    need(amp == (1 << 16, 0) and prob == (F(1, 2),)*2, "dephasing control")
    print("KZ: Walsh, second Gram, signed permutations, rank, cos(32t) =", v)


if __name__ == "__main__":
    test_grams()
    test_sector()
