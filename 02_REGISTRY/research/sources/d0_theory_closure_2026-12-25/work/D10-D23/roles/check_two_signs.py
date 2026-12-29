"""Finite checks for both signs of one old question; all arithmetic exact."""
from fractions import Fraction as Q
from itertools import combinations, permutations, product

from check_one_order import H, J, P, R, W, actions, compose, inverse, inversion


def presentation(m, square):
    # a^i b^j; b a b^-1 = a^-1, a^m = 1, b^2 = a^square.
    g = range(2*m)

    def mul(x, y):
        j, i = divmod(x, m)
        l, k = divmod(y, m)
        return (j ^ l)*m + (i + (-1)**j*k + j*l*square) % m

    table = [[mul(x, y) for y in g] for x in g]
    assert all(table[x][table[y][z]] == table[table[x][y]][z] for x, y, z in product(g, repeat=3))
    return table, [row.index(0) for row in table], table[m//2]


class Register:
    def __init__(self, group, reps):
        self.mul, self.inv, self.neg = group
        self.g = range(len(self.neg))
        self.reps = tuple(reps)
        self.n = len(reps)
        self.S = {y for x in reps for y in (x, self.neg[x])}
        assert len(self.S) == 2*self.n
        assert self.neg[0] and all(self.neg[self.neg[x]] == x for x in self.g)
        assert all(self.neg[self.mul[x][y]] == self.mul[self.neg[x]][y] ==
                   self.mul[x][self.neg[y]] for x in self.g for y in self.g)

    def loss(self, a, c, d):
        forward = self.mul[self.mul[c][self.inv[a]]][d]
        reverse = self.mul[self.mul[d][self.inv[a]]][c]
        return forward if forward != reverse else None

    def rotate(self, v, r, q):
        if r in (q, self.neg[q]):
            return v
        change = {r: q, self.neg[r]: self.neg[q], q: self.neg[r], self.neg[q]: r}
        return tuple(change.get(t, t) for t in v)

    def count(self, triple, question):
        sums = []
        for r in triple:
            for q in self.reps:
                issued = self.rotate(triple, r, q)
                f = self.loss(*issued)
                row = []
                for d in (q, self.neg[q]):
                    changed = set()
                    for b in (0, 1):
                        out = b ^ (question == d) ^ (question == f)
                        assert (b == (question == d)) == (out == (question == f))
                        changed.add(int(b != out))
                    row.append(changed.pop())
                    assert not changed
                sums.append(sum(row))
                assert (sums[-1] == 1) == (question in (q, self.neg[q]))
        return sums


    def identities(self, triple):
        a, c, d = triple
        x, y = self.mul[self.inv[a]][c], self.mul[self.inv[a]][d]
        return (self.mul[x][x] == self.neg[0], self.mul[y][y] == self.neg[0],
                self.mul[y][x] == self.neg[self.mul[x][y]])

    def audit(self, triple, question, early=False):
        scores = self.count(triple, question)
        p = Q(sum(scores), 6*self.n)
        hit = self.loss(*triple) == question
        used = question in self.S
        good = hit and used and self.n == 4 and all(self.identities(triple))
        if hit:
            s = sum(self.identities(triple))
            assert sum(scores) == 6+4*s+3*int(used)
            if early and used:
                assert s in (1, 3)
        else:
            assert p <= (Q(7, 10) if used else Q(3, 4))
        assert (set(scores) == {1, 2}) == good
        assert (Q(7, 9) < p < 1) == good == (p == Q(7, 8))
        if used:
            assert (p > Q(17, 24)) == good
            if early:
                assert (p > Q(7, 10)) == good
        if good:
            assert self.normalized(triple[0]) == self.H(triple)
        return p

    def normalized(self, a):
        return {self.mul[self.inv[a]][x] for x in self.S}

    def H(self, triple):
        a, c, d = triple
        x, y = self.mul[self.inv[a]][c], self.mul[self.inv[a]][d]
        return {w for u in (0, x, y, self.mul[x][y]) for w in (u, self.neg[u])}


def small():
    for m, square, trip in [(4, 2, (0, 1, 4)), (4, 0, (0, 1, 4)),
                            (4, 0, (0, 4, 1)), (6, 3, (0, 6, 7))]:
        group = presentation(m, square)
        three = Register(group, trip)
        target = three.loss(*trip)
        four = Register(group, (*trip, target))
        v3 = three.audit(trip, target)
        v4 = four.audit(trip, target)
        assert (v3, v4) == ((1, Q(7, 8)) if (m, square) == (4, 2)
                            else (Q(7, 9), Q(17, 24)))
        print("triple", trip, "squares and order", tuple(map(int, three.identities(trip))),
              "outside", v3, "inside", v4)
        if (m, square) == (4, 2):
            # Full tensor with its actual signs, including repetitions.
            for i in range(4):
                seen = set()
                for args in product(range(4), repeat=4):
                    a, c, d, b = (four.reps[j] for j in args)
                    f = four.loss(a, c, d)
                    tensor = int(f == b) - int(f == four.neg[b])
                    if len(set(args)) == 4:
                        seen.add(args[i])
                        assert tensor == (-1)**sum(p > q for p, q in combinations(args, 2))
                    else:
                        assert tensor == 0
                assert seen == set(range(4))
            print("signed tensor: determinant and rank four on every slot")
        if trip == (0, 4, 1):
            continue
        checks = 0
        for k in range(1, 5):
            for sub in combinations(four.reps, k):
                register = Register(group, sub)
                for abc in product(register.S, repeat=3):
                    for question in register.g:
                        register.audit(abc, question)
                        checks += 1
        print("all subsets and issued signs for presentation", m, square, "checks", checks)


def examples():
    t = bytes(inversion(i) for i in range(32))
    h = compose(P, inverse(t))
    data = [("four", H, [], Q(7, 8)), ("five", H, J[1:2], Q(7, 10)),
            ("seven", H, J[1:], Q(1, 2)),
            ("split", [h, compose(h, W)], [P, compose(P, R)], Q(13, 24))]
    for name, flip, keep, expected in data:
        _, mul, inv, neg, calls, *_ = actions(flip, keep)
        register = Register((mul, inv, neg), calls)
        values = set()
        for abc in permutations(calls, 3):
            target = register.loss(*abc)
            if target in register.S:
                values.add(register.audit(abc, target, early=True))
        assert values == {expected}, values
        print(name, "early actions, all occupied hits:", expected)


if __name__ == "__main__":
    small()
    examples()
