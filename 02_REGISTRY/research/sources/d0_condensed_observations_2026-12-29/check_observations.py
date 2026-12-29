#!/usr/bin/env python3
"""Exact, finite checks for OBSERVATIONS_RU.md. No proof by sampling."""
from dataclasses import dataclass
from functools import total_ordering
from itertools import combinations, product
from typing import List, Tuple


def check(condition, detail):
    if not condition:
        raise ArithmeticError(detail)


@total_ordering
@dataclass(frozen=True)
class Golden:
    """a + b*r, r = (sqrt(5)-1)/2. All decisions use integers."""
    a: int
    b: int = 0

    def __add__(self, y):
        return Golden(self.a + y.a, self.b + y.b)

    def __neg__(self):
        return Golden(-self.a, -self.b)

    def __sub__(self, y):
        return self + (-y)

    def __mul__(self, y):
        return Golden(self.a*y.a + self.b*y.b,
                      self.a*y.b + self.b*y.a - self.b*y.b)

    def __lt__(self, y):
        # Sign of twice (self - y) = u + v*sqrt(5).
        v = self.b - y.b
        u = 2*(self.a - y.a) - v
        if v > 0:
            return u < 0 and u*u > 5*v*v
        if v < 0:
            return u < 0 or u*u < 5*v*v
        return u < 0


ZERO, ONE, R = Golden(0), Golden(1), Golden(0, 1)
PHI = ONE + R
POWER = [ONE]
for _ in range(40):
    POWER.append(POWER[-1]*R)


def tape(word: str) -> str:
    return ''.join('0' if letter == 'A' else '10' for letter in word)


def pos(bits: str) -> Golden:
    return sum((POWER[j] for j, bit in enumerate(bits) if bit == '1'), ZERO)


def interval(word: str) -> Tuple[Golden, Golden]:
    code = tape(word)
    x = R * pos(code)
    return x, x + POWER[len(code)]


def labels(intervals, twice_error):
    """Closed error intervals. Count at the left endpoint of each new one."""
    first = 0
    budget = 0
    for j, (left, _) in enumerate(intervals):
        while intervals[first][1] + twice_error < left:
            first += 1
        budget = max(budget, j - first + 1)
    return budget


def check_cut(words: List[str], exponent: int):
    intervals = list(map(interval, words))
    check(intervals[0][0] == ZERO and intervals[-1][1] == ONE, 'endpoints')
    for (l, r), (a, b) in zip(intervals, intervals[1:]):
        check(l < r == a < b, 'gap, overlap or reversed cell')
    check(labels(intervals, ZERO) == 2, 'boundary pair')
    threshold = POWER[exponent]
    safe = R * threshold
    check(min(b-a for a, b in intervals[1:-1]) == threshold, 'interior width')
    check(labels(intervals, safe) == 2, 'safe bit')
    check(labels(intervals, threshold) == 3, 'first triple, closed endpoint')
    # Independently check the proposed rank mod K decoder at every cut.
    for error in (ZERO, safe, threshold, R, ONE):
        k = labels(intervals, error)
        check(all(intervals[j-k][1] + error < intervals[j][0]
                  for j in range(k, len(words))), ('ambiguous decoder', k))
        check(any(intervals[j-k+1][1] + error >= intervals[j][0]
                  for j in range(k-1, len(words))), ('missing lower bound', k))


def check_step(h, cuts, previous):
    """Check both endpoints of each affine branch, including shared ones."""
    for i, word in enumerate(cuts):
        code_length = 1 if word[0] == 'A' else 2
        remaining = max(0, h - code_length)
        suffix = word[1:]
        check(suffix in previous[remaining], ('residual cut', word))
        for endpoint, image in zip(interval(word), interval(suffix)):
            # Invert the appropriate branch using r^(-1) = 1+r.
            actual = PHI*endpoint if word[0] == 'A' else PHI*PHI*(endpoint-R)
            check(actual == image, ('affine step', word))
            # The label of a shorter horizon comes from the decoded suffix.
            possible = [j for j, v in enumerate(previous[remaining])
                        if interval(v)[0] <= actual <= interval(v)[1]]
            rank = previous[remaining].index(suffix)
            check([j for j in possible if j % 2 == rank % 2] == [rank],
                  ('successor label', h, i))


def check_tape():
    cuts = ['']
    previous = [cuts]
    raw = ['']
    a, b = 1, 2
    for h in range(1, 19):
        cuts = [z for w in cuts for z in
                ((w+'A', w+'B') if len(tape(w)) < h else (w,))]
        check(len(cuts) == b, ('Fibonacci', h))
        a, b = b, a + b
        blocks = [tape(w)[:h] for w in cuts]
        check(len(set(blocks)) == len(cuts) and blocks == sorted(blocks),
              ('pending zero', h))
        for i, (w, bits) in enumerate(zip(cuts, blocks)):
            check('11' not in bits and len(tape(w)) == h + int(bits[-1]), w)
            # Lexicographic rank in the golden language via suffix counts.
            x, y, parity = 1, 2, 0
            for bit in reversed(bits):
                if bit == '1':
                    parity ^= (x % 2)
                x, y = y, x+y
            check(parity == i % 2, ('rank', h, i))
        if h > 1:
            check_cut(cuts, h+1)
        if h <= 8:
            check_step(h, cuts, previous)
            previous.append(cuts)
        if h <= 10:
            raw = [w + c for w in raw for c in 'AB']
            if h > 1:
                check_cut(raw, 2*h-1)
    print('Cost cuts 1..18, last size', len(cuts),
          '| raw lengths 1..10 | actions 1..8 | closed noise thresholds OK')


def check_archive():
    def modes(n):
        return (n+2)**4

    check((81 % modes(1)) % modes(0) == 0 and 81 % modes(0) == 1,
          'a composite is not a single reduction')
    levels = [2]
    for _ in range(4):
        levels.append((levels[-1]+2)**2+2)
    for word in product('AB', repeat=4):
        value = 0
        for c, n, m in zip(word, levels, levels[1:]):
            bound = modes(m-1)
            lift = value + (bound if c == 'B' else 0)
            check(lift < modes(m) and (lift >= bound) == (c == 'B'), 'lift')
            # After the first reduction all intermediate moduli exceed value.
            check(lift % bound == value < modes(n), 'successor projection')
            value = lift
    print('Archive section | 16 raw words | non-composite modulo control OK')


def rect(bits):
    left = pos(bits)
    return (left, left + POWER[len(bits)-1 + int(bits[-1])],
            -ONE if bits[0] == '0' else -POWER[2], R)


def same_point_possible(first, second, shifts):
    a, b, c, d = first
    u, v, w, z = second
    return any(u <= b+x and a+x <= v and w <= d+y and c+y <= z for x, y in shifts)


def colour(h, i, bits):
    if h == 4:
        return (0, 1, 2, 3, 4, 5, 4, 5)[i]
    if h < 4:
        return i
    group = 0 if bits[:5] < '00101' else 1 if bits[0] == '0' else 2
    return 2*group + i % 2


def check_torus():
    # Inverse eigenbasis applied to ordinary integer translations, both signs.
    shifts = [(R*Golden(m)+Golden(n), PHI*Golden(m)-Golden(n))
              for m in range(-1, 2) for n in range(-2, 3)]
    shifts = [(x, y) for x, y in shifts if -PHI <= x <= PHI and -PHI <= y <= PHI]
    check(len(shifts) == 7, 'lattice translations')
    check(R == ONE-POWER[2] and POWER[2]+POWER[4]+POWER[5] == R, 'golden identities')
    words = ['']
    for h in range(1, 11):
        words = [s+c for s in words for c in '01' if not (c == '1' and s.endswith('1'))]
        boxes = list(map(rect, words))
        edges = {(i, j) for i, j in combinations(range(len(words)), 2)
                 if same_point_possible(boxes[i], boxes[j], shifts)}
        check(all((j-1, j) in edges for j in range(1, len(words))), 'broken chain')
        colours = [colour(h, i, s) for i, s in enumerate(words)]
        check(all(colours[i] != colours[j] for i, j in edges), ('collision', h))
        if h == 4:
            check(set(combinations(range(8), 2))-edges == {(4, 6), (5, 7)}, 'h=4 graph')
            check(set(combinations(range(6), 2)) <= edges, 'missing 6-clique')
            check((0, 2) in edges, 'parity alone must fail for the torus')
        if h >= 5:
            check(pos('00101') == POWER[2] + POWER[4], 'split')
            # Reject even a near-intersection of two equally labelled boxes.
            # A torus distance < r^(h+1) forces both strict inequalities.
            for i, j in combinations(range(len(words)), 2):
                if colours[i] != colours[j]:
                    continue
                a, b, c, d = boxes[i]
                u, v, w, z = boxes[j]
                for x, y in shifts:
                    check(u >= b+x+POWER[h] or a+x >= v+POWER[h]
                          or w >= d+y+POWER[h-1] or c+y >= z+POWER[h-1],
                          ('torus noise', h, i, j))
            check(all(q[1] == t[0] for q, t in zip(boxes, boxes[1:])), 'chain')
    print('Full two-sided torus | h=1..10 | 6-clique at h=4 and 6-label decoder OK')


def check_operators():
    # p=1 on a finite block. Two different obstructions on longer sections.
    for x, y in product(range(-7, 8), repeat=2):
        u, v = y, x+y
        check((v-u, u) == (x, y), 'inverse')
        check(abs(u)+abs(v) <= 2*(abs(x)+abs(y)), 'forward bound')
        check(abs(x)+abs(y) <= 2*(abs(u)+abs(v)), 'inverse bound')
    for j in range(33):
        e = [int(k == j) for k in range(33)]
        check(sum(e) == 1 and sum(e[:j]) == 0, 'escaping mass')
        check(sum((k+1)*v for k, v in enumerate(e)) == j+1, 'diagonal')
        for n in range(len(e)):
            row = e[:n] + [-sum(e[:n])]
            fine = e[:n+1] + [-sum(e[:n+1])]
            check(fine[:-2]+[sum(fine[-2:])] == row, 'pushforward')
            check(sum(row) == 0 and sum(map(abs, row)) == 2*int(n > j), 'mass or bound')
    # In units of 1/8, eta is diag(-8,8,8,8). Store a late +1 on axis 1.
    for j in range(1, 17):
        delta = [int(i == j) for i in range(17)]
        check(sum(delta[:j]) == 0 and sum(delta) == 1, 'delayed change')
        for n in range(18):
            g11 = 8 + sum(delta[:n])
            check((-8)*g11*8*8 < 0 and g11 >= 8, 'diagonal signature')
    print('Golden block and inverse | p=1 | zero mass, escaping mass and diagonal controls OK')


if __name__ == '__main__':
    check_archive()
    check_tape()
    check_torus()
    check_operators()
    print('Finite checks only. No physical admission or Lean proof inferred.')
