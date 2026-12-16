"""Finite open simplex controls. All coordinates in Z[a], a=sqrt(p), a^4=1-a^2."""
from collections import Counter
from itertools import combinations


def need(ok, where):
    if not ok:
        raise ArithmeticError(where)


O, I = (0, 0, 0, 0), (1, 0, 0, 0)


def add(x, y, s=1):
    return tuple(i+s*j for i, j in zip(x, y))


def a(x):
    u, v, w, z = x
    return z, u, v-z, w


def mul(x, y):
    out = O
    for n in y:
        out, x = add(out, x, n), a(x)
    return out


def power(n):
    x = I
    for _ in range(n):
        x = a(x)
    return x


def total(xs):
    y = O
    for x in xs:
        y = add(y, x)
    return y


k, d = 3, 5
N = 1 << k
D, Y, SPIN = N, 2*N, 4*N  # live port and helper, then a real spin pair
group = [i if i <= d else 0 for i in range(N)]
born = [power(k+bin(i).count("1")) for i in range(N)]
mass = [mul(b, b) for b in born]
bits = [1 << i for i in range(k)]
edges = [(i, i+t) for t in bits for i in range(N) if not i & t]


def cx(u, v):
    return "CX", u, v


# KH8 identity on three live wires. Chronological notation throughout.
pad = [cx(1, 2), cx(2, 4)]*2 + [cx(1, 4)]


def word(i, j, s, side):
    t = i ^ j
    left, right = [u for u in bits if u != t]
    gray = [0, left, left ^ right, right]
    # HY2 gives I or Z_t without assuming anything about D,Y or Spin.
    S, B, C = [("SourceI", D, SPIN)]*2, [cx(t, D)], [cx(D, Y)]*2
    switch = S+B+C+B+S, S+B+S+B+C
    for g, h in zip(gray, gray[1:]+[0]):
        sign = side*(-1)**bin(i & g).count("1")
        for n in range(2*s):
            block = switch[sign < 0 if sign else n % 2]
            yield from pad + block + [("G", 0, t)] + block
        yield from pad + [cx(g ^ h, t)]


def inventory(program, M):
    # KH7 affine tag, SPIN here stores the affine constant only.
    tag = 0
    for bit in bits+[D, Y]:
        tag ^= bit | SPIN
    home = tag
    for time, (op, u, v) in enumerate(program, 1):
        if op == "G":
            need(tag & v and (len(program)-time) % 2 == 0, "KH tag and clock")
            tag ^= SPIN
        elif op == "CX" and tag & v:
            tag ^= u
    counts = Counter(op for op, _, _ in program)
    need(tag == home and counts == dict(G=M, CX=13*M+3*N, SourceI=8*M), "schedule")
    return counts


def run(program, vec):
    for op, u, v in program:
        if op == "G":
            out = {}
            for x, b in vec.items():
                out[x] = add(out.get(x, O), a(b))
                out[x ^ v] = add(out.get(x ^ v, O), a(a(b)), -1 if x & v else 1)
            vec = {x: b for x, b in out.items() if b != O}
        else:
            vec = {(x ^ v if x & u else x):
                   (add(O, b, -1) if op == "SourceI" and x & u and x & SPIN else b)
                   for x, b in vec.items()}
    return vec


def read(program, i, j, c, h):
    # Every computational column, with all helper and Spin values. No hidden sign.
    for x in range(2*SPIN):
        y = x % N
        want = {x: I}
        if y in (i, j):
            want = {x: c}
            if h != O:
                want[x ^ i ^ j] = h if y == i else add(O, h, -1)
        need(run(program, {x: I}) == want, "literal supported rotation")
    out = run(program, dict(enumerate(born)))
    row = [mul(out.get(x, O), out.get(x, O)) for x in range(N)]
    need(total(row) == I, "unit mass")
    return row


def lift(row):
    return [total(v for i, v in enumerate(row) if group[i] == g) for g in range(d+1)]


def rank(rows):
    # Integer incidence rows after removing their verified nonzero scalars.
    rows = rows[:]
    n = 0
    for j in range(len(rows[0])):
        pivot = next((i for i in range(n, len(rows)) if rows[i][j]), None)
        if pivot is None:
            continue
        rows[n], rows[pivot] = rows[pivot], rows[n]
        a = rows[n]
        for i in range(n+1, len(rows)):
            b = rows[i]
            rows[i] = [a[j]*v-b[j]*u for u, v in zip(a, b)]
        n += 1
    return n


def check(s):
    M = N*s
    c, h = I, O
    for _ in range(M):
        c, h = add(a(c), a(a(h)), -1), add(a(h), a(a(c)))
    sin2 = add(O, mul(c, h), 2)
    need(sin2 != O and add(mul(c, c), mul(h, h)) == I, "nonzero gain")
    rows = {}
    for i, j in edges:
        q = {}
        for side in (-1, 0, 1):
            program = list(word(i, j, s, side))
            counts = inventory(program, M)
            q[side] = read(program, i, j, c if side else I, add(O, h, side))
        need(q[0] == mass, "zero word")
        # Coefficientwise, hence for every real diagonal response, before grouping.
        delta = [add(u, v, -1) for u, v in zip(q[1], q[-1])]
        factor = mul(sin2, add(O, mul(born[i], born[j]), 2))
        need(factor != O and delta == [add(O, factor, (x == j)-(x == i))
                                      for x in range(N)], "signed secant")
        row = [(g == group[j])-(g == group[i]) for g in range(d+1)]
        need(lift(delta) == [add(O, factor, u) for u in row], "group response")
        rows[i, j] = row
        if (i, j) == (6, 7):
            # Geometry fixed: changing only q_7 from p^2 to p breaks a zero response.
            diff = add(power(2), power(4), -1)
            need(not any(row) and mul(delta[7], diff) != O and mul(mass[7], diff) != O,
                 "duplicate is a real input")
    return rows, counts


def main():
    need(total(mass) == I and all(v != O for v in lift(mass)), "all groups reached")
    rows, counts = check(1)
    need(check(2)[0] == rows, "common normalized rows")
    trees = 0
    for subset in combinations(edges, N-1):
        if rank([[(x == j)-(x == i) for x in range(N)] for i, j in subset]) == N-1:
            need(rank([rows[e] for e in subset]) == d, "simplex tangent rank")
            trees += 1
    need(trees == 384, "cube spanning trees")
    print("12 edges, M=8,16, all", trees, "trees have group rank", d,
          "and M=8 inventory", dict(counts))


if __name__ == "__main__":
    main()
