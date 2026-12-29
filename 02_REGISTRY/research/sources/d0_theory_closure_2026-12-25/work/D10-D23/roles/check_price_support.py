"""One local quaternionic quartet and the support of the signed bill. Python 3."""
from fractions import Fraction as Q
from itertools import permutations, product
from math import isqrt, prod
from pathlib import Path
import sys

from check_availability import base_mul, det
from check_origin import matmul, raw_count, rotation


# G = (H * J) x <u>, with the common sign z.
G = range(64)
U, Z, W, A, P, R = 32, 16, 1, 4, 8, 2


def mul(a, b):
    return base_mul(a & 31, b & 31) ^ ((a ^ b) & U)


M = [[mul(i, j) for j in G] for i in G]
INV = [row.index(0) for row in M]
H = [0, W, A, M[W][A]]
J = [0, P, R, M[P][R]]
LOCAL = [U ^ g for g in H]
BOTH = LOCAL + [U ^ g for g in J[1:]]
SINGLE = BOTH[:-1] + [J[-1]]
RIGHT = [[64*s + M[g][b] for s in (0, 1) for g in G] for b in G]
SIGN = RIGHT[Z]
AXES = range(4)
MINOR_PERMS = tuple(permutations(range(3)))


def closure(gens):
    seen, line = {0}, [0]
    for a in line:
        for b in gens:
            v = M[a][b]
            if v not in seen:
                line.append(v)
                seen.add(v)
    return seen


def centralizer(subgroup, domain=G):
    return [i for i in domain if all(M[i][j] == M[j][i] for j in subgroup)]


def contains_quaternion(subgroup):
    return any(M[i][i] == M[j][j] == Z and M[i][j] == M[j][i] ^ Z
               for i in subgroup for j in subgroup)


def early(labels):
    assert len(closure(labels)) == 64
    ops = []
    for i, g in enumerate(labels):
        other = (INV[g] if i < 4 else g) ^ Z
        ops.append([64*(s ^ (i < 4)) + M[other if s else g][v]
                    for s in (0, 1) for v in G])
    for v in range(128):
        for f in ops:
            assert f[f[v]] == SIGN[v]
            assert all(f[r[v]] == r[f[v]] for r in RIGHT)
        for f, g in permutations(ops, 2):
            assert f[g[f[v]]] == g[v]
            assert f[g[g[v]]] == SIGN[f[v]]
    for i, g in enumerate(labels):
        assert ops[i][64] % 64 in (g, g ^ Z)
        for j, k in enumerate(labels):
            b = (M[g][k] == 0) - (M[g][k] == Z)
            assert b == (int(i == 0)*2 - 1)*int(i == j)
    return ops


def order(a, c, d):
    return M[M[c][INV[a]]][d]


def loss(a, c, d):
    t, other = order(a, c, d), order(a, d, c)
    assert t in (other, other ^ Z)
    return t if t != other else None


def e(q, d, f):
    return (q == d) ^ (q == f)


def raw_prices():
    alphabet = [*G, None]
    price = {}
    for d, f in product(alphabet, repeat=2):
        amount = 0
        for q, b in product(alphabet, (0, 1)):
            new = b ^ e(q, d, f)
            assert (new == (q == f)) == (b == (q == d))
            assert new ^ e(q, d, f) == b
            amount += new != b
        assert amount == 4*(d != f)
        price[d, f] = amount//2
    return price


def signed(labels):
    return [v for g in labels for v in (g, g ^ Z)]


def same_experiment(price):
    assert early(BOTH)[:4] == early(SINGLE)[:4]
    assert len(closure(LOCAL)) == 16
    shared, a, d, c = LOCAL
    assert loss(a, c, d) == shared and loss(a, d, c) == shared ^ Z
    assert contains_quaternion(centralizer(LOCAL))
    assert not contains_quaternion(centralizer(LOCAL, closure(LOCAL)))
    left, right = signed(BOTH), signed(SINGLE)
    for i, j in product(range(14), repeat=2):
        f = loss(a, left[i], left[j])
        g = loss(a, right[i], right[j])
        for b, v in zip(left + [None], right + [None]):
            assert e(shared, b, f) == e(shared, v, g)
            assert price[b, f] == price[v, g]
    print('common: right=64, states=128, generated=64, local words identical, '
          'fixed A all correction counts identical')


def permuted(array, rows, cols):
    return [[array[i][j] for j in cols] for i in rows]


def permanent(array):
    return sum(prod(array[i][j] for i, j in enumerate(p))
               for p in permutations(range(len(array))))


def oriented(array):
    return det(array) if len(array) == 4 else sum(
        (-1)**sum(p[i] > p[j] for i in range(3) for j in range(i+1, 3))
        * prod(array[i][j] for i, j in enumerate(p)) for p in MINOR_PERMS)


def verify_prices(labels, lengths, data, price):
    count = {v: [(n + sign*x)//2 for n, x in zip(lengths[i], data[i])]
             for i, g in enumerate(labels) for v, sign in ((g, 1), (g ^ Z, -1))}
    assert all(n >= 0 for row in count.values() for n in row)
    blocks = ([0, 1, 2, 3], [0, 4, 5, 6]) if labels == BOTH else ([0, 1, 2, 3],)
    hits = set()
    total = empty = anchor = outside = 0
    ix = {v: i for i, g in enumerate(labels) for v in (g, g ^ Z)}
    for a, c, d in product(count, repeat=3):
        f = loss(a, c, d)
        n = count[a][0] * count[c][1] * count[d][2]
        if f in ix:
            hits.add(tuple(sorted(ix[v] for v in (a, c, d, f))))
        # b'=b on the signed question u and d=u.
        if not e(U, U, f):
            anchor += n
            outside += n*(ix[a] >= 4)
        for b in count:
            total += n * count[b][3] * price[b, f]
            empty += n * count[b][3] * price[None, f]
    assert hits == set(map(tuple, blocks))
    predicted = 2*prod(map(sum, zip(*lengths)))
    rest = []
    for block in blocks:
        predicted -= (permanent(permuted(lengths, block, AXES))
                      + oriented(permuted(data, block, AXES)))
        rest.append((permanent(permuted(lengths, block[1:], range(3)))
                     - oriented(permuted(data, block[1:], range(3))))//2)
    assert total == predicted and anchor == sum(rest) and outside == sum(rest[1:])
    assert (outside > 0) == (labels == BOTH)
    return total, empty, outside


def audit():
    price = raw_prices()
    same_experiment(price)
    d = [[4, 0, 0, 2], [2, 4, 0, 0], [0, 2, 4, 0], [0, 0, 2, 4],
         [2, 0, 0, 0], [0, 2, 2, 0], [2, 0, 2, 0]]
    lengths = [[4]*4 for _ in range(7)]
    for current, const in ((BOTH, 4754), (SINGLE, 4778)):
        total, empty, outside = verify_prices(current, lengths, d, price)
        assert total == const*4**4 - 240 + 16*(current == BOTH)
        assert empty == 2184*4**4
        uneven = [[1+(3*i+j*j+2*j)%7 for j in AXES] for i in range(7)]
        delta = [[n*(-1)**(i*j+j) for j, n in enumerate(row)]
                 for i, row in enumerate(uneven)]
        _, _, extra = verify_prices(current, uneven, delta, price)
        print(f'blocks={1+(current == BOTH)} full={total} inactive={empty} '
              f'outside={outside} unequal_single_sign={extra}')
    counts = []
    for signs in product((1, -1), repeat=9):
        x = [signs[3*i:3*i+3] for i in range(3)]
        counts.append((6-oriented(x))//2)
    assert min(counts) == 1 and max(counts) == 5
    print('all 512 assignments with one sign per position: minimum anchor hits=1')


def cayley(axis, step, start):
    if axis not in (start, 1 if start == 0 else 2):
        return rotation(0, step)
    if axis:
        return rotation(axis, step)
    r = rotation(0, step)
    r[0][0] = r[3][3] = (4+step*step)/(4-step*step)
    r[0][3] = r[3][0] = 4*step/(4-step*step)
    return r


def angular(n, start, decide=False):
    h, step = Q(1, n), Q(1, n**6)
    scale = n**12 * (isqrt(n) if n >= 64 else 1)
    signs = (-1, 1)
    scale_by_axis = [h]*4
    if decide:
        assert start == 0 and n % 16 == 0 and isqrt(n)**2 == n
        scale_by_axis = [Q(0), 5*h*h/(2*isqrt(n)), Q(0), Q(0)]
        assert all((x/step).denominator == 1 for x in scale_by_axis)

    def add(shift):
        local = extra = 0
        for (r, t), s, u in product(permutations(AXES, 2), signs, signs):
            edges = ((r, s), (t, u), (r, -s), (t, -u))
            # Each occurrence represents its unique translate through the marked edge.
            for mark, (axis, _) in enumerate(edges):
                if axis != start:
                    continue
                mat = rotation(0, h)
                for pos, (j, orientation) in enumerate(edges):
                    delta = shift if mark == pos else 0
                    mat = matmul(mat, cayley(j, orientation*(scale_by_axis[j]+delta), start))
                v = [[x if j == 0 else -x for j, x in enumerate(row)] for row in mat]
                for i, j, direction in ((r, t, s*u), (t, r, -s*u)):
                    # Directions 4..6 carry the same three fixed, untransported readings.
                    initial = [[2*scale*int((q if q < 4 else q-3) == k)
                                for k in AXES] for q in range(7)]
                    for q in range(7):
                        lifted = v[q][j] if q < 4 else int(q-3 == j)
                        initial[q][i] = direction*raw_count(lifted, scale)
                    # The old double transposition sends the lost position to B.
                    order_b = [k ^ i ^ 3 for k in AXES]
                    one = det(permuted(initial, range(4), order_b))
                    two = det(permuted(initial, (0, 4, 5, 6), order_b))
                    assert one == direction*raw_count(v[i][j], scale)*(2*scale)**3
                    assert two == one*(i == 0)
                    local += one
                    extra += two
        return tuple(h*h*x/(32*(2*scale)**4) for x in (local, extra))
    if decide:
        mid = add(Q(0))
        tol = Q(9, 8*isqrt(n))
        answers = []
        for side in signs:
            one, two = [(x-y)/(side*step*h**4)
                        for x, y in zip(add(side*step), mid)]
            assert abs(one+two)/2 <= tol < one
            assert abs(one*isqrt(n)-Q(5, 4)) < Q(1, 100)
            assert abs((one+two)*isqrt(n)-Q(15, 8)) < Q(1, 100)
            answers.append((one, two))
        return answers
    a, b = (h*(x-y)/(2*step*h**4) for x, y in zip(add(step), add(-step)))
    assert abs(a-Q(1, 2)) < 2*h*h
    if start == 0:
        assert abs(b-Q(1, 4)) < 2*h*h
    else:
        assert b == 0
    print(f'n={n} K{start}: first={a} second={b}')



def rank_groups(labels, blocks):
    # All starts g -> s g t, with one representative per sign pair on the left.
    left = [s for s in G if s < (s ^ Z)]
    assert len(left) == 32
    for g in G:
        to_one = [INV[M[s][g]] for s in left]
        for d in G:
            hits = [M[M[s][d]][t] for s, t in zip(left, to_one)]
            assert sum(x in (0, Z) for x in hits) == len(left)*int(d in (g, g ^ Z))
            assert hits.count(0) == len(left)*int(d == g)
    # The eligible triples of pairs are the same for all choices of signs.
    for pol in product((0, Z), repeat=3):
        live = 0
        for triple in product(labels, repeat=3):
            f = loss(*(u ^ p for u, p in zip(triple, pol)))
            if f is not None and f in signed(labels):
                assert sum(f in (x, x ^ Z) for x in labels) == 1
                live += 1
        assert live == 24*blocks
    return live


def issued_check(n, recorder, markers):
    m, scale = n**6, n**12*isqrt(n)
    raw = [int(i == j)*m for i, j in product(AXES, repeat=2)]
    raw += [0]*48+[m]*2+[0]*8
    assert recorder.scene.old.bases[4][1, 3] == -1
    raw[16+6+4] = -5*n**3*isqrt(n)//2
    assert Q(raw[16+6+4], m) == -Q(5, 2*n**2*isqrt(n))

    def source(_):
        return raw

    def read(table):
        return recorder.issued_differences(n, source, table, widths=(m, scale))

    rows = read(markers)
    # Exact contraction at e=I for angle probes. The three extra rows
    # are the constants e_1, e_2, e_3. For the other probes the projected
    # sums vanish by cancellation or by s^0=0 as proved in the text.
    projected = {key: (v[0], v[1]*int(key[2] == 0)) if v else None
                 for key, v in markers.items()}
    extra = read(projected)
    assert len(rows) == len(extra) == 74
    assert all(not any(row) for i, row in enumerate(extra) if not 16 <= i < 64)
    assert all(not any(row) for row in rows[:16]+rows[64:66])
    full = [[x+y for x, y in zip(row, part)] for row, part in zip(rows, extra)]
    unit = 32*(2*scale)**4//n**8
    limits = []
    for labels, count in ((SINGLE, 1), (BOTH, 2)):
        live = rank_groups(labels, count)
        places = 192*live*(16*scale)**3*(n//16)**4//len(G)
        limits.append(2*len(G)*places)
        assert Q(limits[-1], unit) == Q(count*9, 8*isqrt(n))
    witness = angular(n, 0, True)
    for j, side in enumerate((-1, 1)):
        assert rows[18][j] == side*witness[j][0]*unit
        assert extra[18][j] == side*witness[j][1]*unit
    for count, current in ((1, rows), (2, full)):
        assert all(len(pair) == 2 for pair in current)
        failed = [(i, sign) for i, pair in enumerate(current)
                  for sign, x in zip((-1, 1), pair) if abs(x) > limits[count-1]]
        peak = Q(max(abs(x) for pair in current for x in pair), unit)
        print(f'n={n} blocks={count} peak={peak} limit={Q(limits[count-1], unit)} '
              f'above={failed} sides={sum(map(len, current))}')
        assert ((18, 1) in failed) == (count == 1)
        assert count == 1 or not failed


if __name__ == '__main__':
    audit()
    for size in (4, 64):
        for first in (0, 1):
            angular(size, first)
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]/"loop"))
    from check_parity import issuer
    recorder = issuer()
    markers = recorder.late_marker_table()
    for size in (64, 256):
        issued_check(size, recorder, markers)
