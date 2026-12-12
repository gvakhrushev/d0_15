"""Section 7hq. Exact six-wire word in Z[a], a^4 = 1-a^2.

No numerical tolerance, third-party package or cached inputs. Bits 0..4
form the address. Bit 5 is the conditional rotation target. Each matrix
entry carries the derivative under a common *formal* angle variation.
"""
from itertools import product


def check(value, what):
    if not value:
        raise ArithmeticError(what)


def plus(x, y):
    return tuple(i+j for i, j in zip(x, y))


def neg(x):
    return tuple(-c for c in x)


def mul(x, y):
    c = [0]*7
    for i, u in enumerate(x):
        for j, v in enumerate(y):
            c[i+j] += u*v
    for k in (6, 5, 4):
        c[k-4] += c[k]
        c[k-2] -= c[k]
    return tuple(c[:4])


Z = (0, 0, 0, 0)
ONE = (1, 0, 0, 0)
A = (0, 1, 0, 0)
P = mul(A, A)
check(plus(P, mul(P, P)) == ONE, "golden equation")
# Each factor is a pair (value, formal angle derivative).
C = A, neg(P)
S = P, A
unit = ONE, Z
zero = Z, Z


def add(x, y):
    return plus(x[0], y[0]), plus(x[1], y[1])


def times(x, y):
    return mul(x[0], y[0]), plus(mul(x[0], y[1]), mul(x[1], y[0]))


def opposite(x):
    return neg(x[0]), neg(x[1])


def angle_word():
    # A CX from the rotating wire to each extra target before and
    # after G implements the indicated signed xor generator.
    for bit, mask in [(0, 1), (1, 2), (2, 4), (2, 7), (3, 8), (4, 16), (4, 31)]:
        fan = [('CX', bit, j) for j in range(5) if j != bit and mask >> j & 1]
        yield from fan
        yield 'G', bit
        yield from reversed(fan)


def conditional_word():
    for mask in range(32):
        fan = [('CX', j, 5) for j in range(5) if mask >> j & 1]
        yield from fan
        yield 'G', 5
        yield from reversed(fan)


def act(word, vec):
    v = list(vec)
    for op, *bits in word:
        if op == 'CX':
            i, j = bits
            v = [v[k ^ (((k >> i) & 1) << j)] for k in range(len(v))]
        else:
            check(op == 'G', op)
            bit, = bits
            for j in range(len(v)):
                k = j | (1 << bit)
                if j == k or v[j] == v[k] == zero:
                    continue
                x, y = v[j], v[k]
                v[j] = add(times(C, x), opposite(times(S, y)))
                v[k] = add(times(S, x), times(C, y))
    return v


def basis(n, i):
    return [unit if j == i else zero for j in range(n)]


def rank_one(v):
    return [[times(x, y) for y in v] for x in v]


def verify():
    w = list(angle_word())
    d = list(conditional_word())
    psi = act(w, basis(32, 0))
    beta = psi[0]
    power = [ONE]
    for _ in range(10):
        power.append(mul(power[-1], A))
    slope = tuple(-8*x-6*y for x, y in zip(power[8], power[10]))
    check(beta == (Z, slope) and slope != Z, "simple golden zero")
    norm = zero
    for v in psi:
        norm = add(norm, times(v, v))
    check(norm == unit, "norm and derivative")
    r = [act([('G', 0)]*32, basis(2, i)) for i in range(2)]
    # R is stored by columns. Verify the literal controlled operator
    # and its derivative on every input column, including unused columns.
    for k in range(64):
        expected = basis(64, k)
        if k % 32 == 0:
            expected[0], expected[32] = r[k//32]
        check(act(d, basis(64, k)) == expected, ("conditional", k))
    # E = W D W^t by exact orthogonality. D-I=P0 tensor H,
    # E-I=Q tensor H. Multiply both orders on all 64 columns.
    h = [[add(r[j][i], opposite(unit) if i == j else zero)
          for j in range(2)] for i in range(2)]
    h2 = [[add(times(h[i][0], h[0][j]), times(h[i][1], h[1][j]))
           for j in range(2)] for i in range(2)]
    q = rank_one(psi)
    nonzero = 0
    for i, j, k, l in product(range(32), range(32), range(2), range(2)):
        de = times(q[0][j], h2[k][l]) if i == 0 else zero
        ed = times(q[i][0], h2[k][l]) if j == 0 else zero
        diff, derivative = add(de, opposite(ed))
        check(diff == Z, ("order", i, j, k, l))
        nonzero += int(derivative != Z)
    check(nonzero > 0, "angle obstruction")
    print("Exact equality on all 64 columns. Nonzero derivative entries:", nonzero)
    print("beta' in basis 1,a,a^2,a^3:", slope)
    print("G/CX stages in W and D:", len(w), len(d))


if __name__ == "__main__":
    verify()
