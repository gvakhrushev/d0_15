"""Д10. Две стороны на неполном наборе вызовов и буквальная цена."""
from fractions import Fraction as Q
from itertools import permutations, product
from pathlib import Path
import sys

SOURCE = Path(__file__).resolve().parents[4] / "d0_gr_2026-11-18/followups/2026-12-18"
sys.path.insert(0, str(SOURCE))
import check_gr_execution as old  # noqa: E402


def fifth():
    """Формальные знаки произведений. Центральные соотношения дополнительно не налагаем."""
    for bits in product((0, 1), repeat=5):
        keep = [i for i in range(5) if not bits[i]]
        swap = [i for i in range(5) if bits[i]]
        rel = swap[1:]
        basis = keep + rel

        def multiply(a, b):
            u, x = a
            v, y = b
            pairs = sum((u >> i & 1)*(v >> k & 1) for i, k in product(basis, repeat=2)
                        if i >= k and bits[i] == bits[k])
            return u ^ v, (x+y+pairs) % 2

        def word(*indices):
            out = (0, 0)
            for i in indices:
                out = multiply(out, (1 << i, 0))
            return out

        if keep and rel:
            x = word(keep[0], rel[0])
            c = word((keep[1:] + rel[1:])[0])
        else:
            x, c = word(*basis[:3]), word(basis[3])
        assert multiply(x, x) == (0, 0) and multiply(c, c) == (0, 1)
        d = multiply((c[0], 1), x)
        assert multiply(c, d) == x
        assert multiply(d, c) == (x[0], 1-x[1])
    print("Five calls: every side assignment forces a noncentral involution.")


# x = p^a q^b z^s t^d with p^2=q^2=t^2=z, qp=zpq and t central.
def mul(x, y):
    a, b, s, d = (x >> i & 1 for i in range(4))
    u, v, r, e = (y >> i & 1 for i in range(4))
    return (x ^ y) ^ (4*((a*u+b*v+b*u+d*e) % 2))


def inverse(x):
    assert mul(x, x) in (0, 4)
    return x ^ mul(x, x)


def early(labels, flipped, group):
    # Нулевая буква в этой кодировке есть единица. Z меняет бит 4.
    def call(i, state):
        side, x = state
        g, flip = labels[i], flipped[i]
        if side:
            g = 4 ^ (inverse(g) if flip else g)
        return side ^ flip, mul(g, x)

    def neg(state):
        return state[0], state[1] ^ 4

    indices = range(len(labels))
    for state in product((0, 1), group):
        for i in indices:
            assert call(i, call(i, state)) == neg(state)
        for i, j, k in product(indices, repeat=3):
            a = call(i, call(j, call(k, state)))
            b = call(k, call(i, call(j, state)))
            if i == j or k not in (i, j):
                assert a == b
            else:
                expected = call(j, state) if k == i else neg(call(i, state))
                assert a == expected == neg(b)


def response(a, c, d):
    t = mul(c, mul(inverse(a), d))
    return t if t != mul(d, mul(inverse(a), c)) else None


def paid():
    for flip in ((1, 1, 1, 1), (1, 0, 0, 0)):
        early((0, 1, 2, 3), flip, range(8))
    questions = (None, *range(8))
    for a, c, d, b in product(range(8), repeat=4):
        f = response(a, c, d)
        for lost in (b, None):
            changed = sum((k == f) ^ (k == lost) for k in questions)
            assert changed == 2*(f != lost)
        axes = [u & 3 for u in (a, c, d, b)]
        count = (f == b) + (f == (4 ^ b))
        sign = (f == b) - (f == (4 ^ b))
        inversions = sum(x > y for i, x in enumerate(axes) for y in axes[i+1:])
        assert count == int(len(set(axes)) == 4)
        assert sign == count*(-1)**(inversions + ((a ^ c ^ d ^ b) >> 2))
    print("Both early actions and all signed quadruples give the original cost.")


def no_reverse():
    # Пятая ось t за пределами принятой восьмёрки.
    labels = (0, 1, 2, 3, 8)
    early(labels, (1, 0, 0, 0, 1), range(16))
    assert all(mul(mul(x, y), z) == mul(x, mul(y, z))
               for x, y, z in product(range(16), repeat=3))
    assert all(mul(x, x) == 4 for x in labels[1:])
    assert all(mul(x, y) not in (0, 4) for x, y in permutations(labels, 2))
    assert response(0, 1, 2) == 3
    assert all(mul(x, y) in (mul(y, x), 4 ^ mul(y, x))
               for x, y in product(range(16), repeat=2))
    x, c = mul(1, 8), 2
    d = mul(inverse(c), x)
    assert response(0, c, d) == x == response(0, inverse(d), inverse(c))
    assert all(response(a, c, d) not in (b, b ^ 4)
               for a, c, d, b in permutations(labels, 4) if 8 in (a, c, d, b))
    print("Without reversal: five calls pass the early tests, the fifth is silent in the signed cost.")


def actual():
    n = 64
    m, t = n**6, 8*n**12

    def read(x):
        row = [0]*74
        for i in range(4):
            row[i*5] = m
        row[64] = m + m*x[0]//(8*n)
        row[65] = m - m*x[0]//(16*n)
        return tuple(row)

    # Путь (3,1), нулевые номера на четырёх осях, утрата 3, J_w u_3=u_1.
    assert all(read((0, 0, 0, 0))[i] == m for i in (0, 5, 10, 15, 64, 65))
    names = [i ^ (4 if 1-16*t > 2*t*value else 0)
             for i, value in enumerate((1, 1, 1, 0))]
    a, c, d, lost = names
    assert lost == 3 == response(a, c, d)
    rows = old.issued_differences(n, read, old.late_marker_table(), widths=(m, t))
    assert len(rows) == 74 and all(len(r) == 2 for r in rows)
    gain = 32*(2*t)**4//n**8
    cutoff = 16*2*288*(16*t)**3*(n//16)**4
    assert Q(cutoff, gain) == Q(9, 64)
    result = {i: (Q(x, gain), Q(y, gain)) for i, (x, y) in enumerate(rows) if x or y}
    assert result == {66: (Q(3, 16), -Q(3, 16)), 70: (-Q(3, 32), Q(3, 32))}
    assert [i for i, row in enumerate(rows) if any(abs(x) > cutoff for x in row)] == [66]
    print("n=64, 148 sides, normalized rows 66=(3/16,-3/16), 70=(-3/32,3/32), all others zero.")


if __name__ == "__main__":
    fifth()
    paid()
    no_reverse()
    actual()
