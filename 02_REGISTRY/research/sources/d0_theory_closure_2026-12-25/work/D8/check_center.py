"""Exact finite checks for CENTER_RU.md and CENTER_ORDER_RU.md. Run python3 -B check_center.py."""

from collections import Counter
from itertools import permutations, product
from math import prod

V = range(4)
unit_name = (0, 0, 0)
Z = (0, 1, 0)


def parity(v):
    return sum(v[i] > v[j] for i in V for j in range(i + 1, 4)) % 2


class Group:
    """Normal form z^s u^t p^i r^j, v=i+2j, [r,p]=r^2=z.

    p^2 = z except that p^2 = u for twisted groups.
    The extra centre is C_m, or the elementary group with addition xor.
    """

    def __init__(self, m, twisted=False, xor=False):
        assert m in (1, 2, 4) and not (twisted and xor)
        self.m, self.twisted, self.xor = m, twisted, xor
        self.g = list(product(V, range(2), range(m)))
        self.c = [g for g in self.g if g[0] == 0]
        self.inv = {g: next(h for h in self.g if self.mul(g, h) == unit_name) for g in self.g}
        assert all(self.mul(self.inv[g], g) == unit_name for g in self.g)
        self.neg = {g: self.mul(Z, g) for g in self.g}

    def mul(self, x, y):
        v, s, t = x
        w, a, b = y
        i, j = v & 1, v >> 1
        k, last = w & 1, w >> 1
        c = s ^ a ^ (j * k) ^ (j * last) ^ (i * k * (not self.twisted))
        d = (t ^ b) if self.xor else (t + b + i * k * self.twisted) % self.m
        return v ^ w, c, d

    def T(self, A, C, D):
        return self.mul(self.mul(C, self.inv[A]), D)

    def output(self, A, C, D):
        x = self.T(A, C, D)
        return None if x == self.T(A, D, C) else x

    def phase(self, x, odd, k):
        """Exponent of phase with primitive root of order 4m, no floats."""
        v, s, t = x
        ct = 2 * self.m * bin(k & t).count("1") if self.xor else 4 * k * t
        root = (self.m * odd + 2 * k) * (v & 1) if self.twisted else 0
        return (2 * self.m * odd * s + ct + root) % (4 * self.m)

    def check_fourier(self):
        """Every transversal and every raw unsigned central assignment.

        z on any of the four entries adds 2m*odd to both exponents.
        """
        m = self.m
        for v in permutations(V):
            sign = parity(v)
            for t in product(range(m), repeat=4):
                A, C, D, B = [(x, 0, y) for x, y in zip(v, t)]
                F = self.output(A, C, D)
                assert F is not None
                rho = self.mul(F, self.inv[B])
                assert rho[0] == 0
                for odd in (0, 1):
                    exps = Counter()
                    for k in range(m):

                        def phase(g):
                            return self.phase(g, odd, k)

                        e = (-phase(A) + phase(C) + phase(D) - phase(B) + 2 * m * odd * sign) % (
                            4 * m
                        )
                        assert e == phase(rho)
                        exps[e] += 1
                    # Sum exactly in a basis 1,x,...,x^(2m-1), x^(2m)=-1.
                    coeffs = [exps[q] - exps[q + 2 * m] for q in range(2 * m)]
                    assert coeffs[0] == m * ((F == B) + (-1) ** odd * (F == self.neg[B]))
                    assert not any(coeffs[1:])
        for A, C, D in product(self.g, repeat=3):
            assert (self.output(A, C, D) is None) == (len({A[0], C[0], D[0]}) < 3)


def check_detector():
    """Four independent sign conventions, four choices of central slope."""
    G = Group(2)
    for kappa in product((1, -1), repeat=4):
        for slope in product((0, 1), repeat=4):

            def f(g):
                v, s, t = g
                return kappa[v] * (-1) ** (s + t * slope[v])

            one = len(set(slope)) == 1
            swap = True
            for v in (1, 2, 3):
                u = next(x for x in (1, 2, 3) if x != v)
                B, D = (v, 0, 0), (u ^ v, 0, 0)
                for A, c in product(G.c, repeat=2):
                    C = G.mul(c, (u, 0, 0))
                    swap &= f(G.T(A, C, D)) * f(B) == f(G.T(B, D, C)) * f(A)
            preserve = all(
                f(G.mul(c, x)) == f(x) for c in G.c if f(c) == f(unit_name) for x in G.g if x[0]
            )
            assert one == preserve == swap

    for detector in (0, 1):

        def f(g):
            v, s, t = g
            return (-1) ** (s + detector * t * (v == 0))

        stab = [a for a in G.g if all(f(G.mul(a, x)) == f(x) for x in G.g)]
        assert len(stab) == (2 if detector == 0 else 1)
        for A, C, D in product(G.g, repeat=3):
            F = G.output(A, C, D)
            if F is None:
                continue
            assert G.T(C, D, A) == G.T(D, A, C) == F
            assert f(G.T(C, A, D)) == f(G.T(A, D, C)) == -f(F)
        for x, y in product(V, repeat=2):
            old = (x, 0, 0), (y, 0, 0)
            new = (x, 0, int(x == 3)), (y, 0, int(y == 3))
            assert f(G.mul(*old)) == f(G.mul(*new))
            for pair in (old, new):
                p = G.mul(*pair)
                assert (p == unit_name) - (p == Z) == (1 if x == y == 0 else -int(x == y))


def check_mixed():
    """Nonlinear detector on E=C2^2. Row 0 has four Fourier components."""
    G = Group(4, xor=True)

    def f(v, s, t):
        return (-1) ** (s + int(v == 0 and t == 3) + int(v == 2 and t == 1))

    coeff = {
        (v, k): sum(f(v, 0, t) * (-1) ** bin(k & t).count("1") for t in V) for v in V for k in V
    }
    assert all(abs(coeff[0, k]) == 2 for k in V)
    for v in permutations(V):
        for t in product(V, repeat=4):
            A, C, D, B = [(x, 0, y) for x, y in zip(v, t)]
            total = sum(
                coeff[v[3], k]
                * f(*B)
                * (-1)
                ** (
                    parity(v)
                    + bin(k & t[0]).count("1")
                    + bin(k & t[1]).count("1")
                    + bin(k & t[2]).count("1")
                )
                for k in V
            )
            assert total == 4 * f(*G.T(A, C, D)) * f(*B)


def check_price():
    G = Group(2)
    T, L = 2, 32
    expected = {
        "coherent": (24 * L**4, (2 * T) ** 4),
        "shift": (0, 0),
        "one_colour": (12 * L**4, (2 * T) ** 4),
        "two_colours": (12 * L**4, 0),
        "uniform": (12 * L**4, (2 * T) ** 4 // 2),
    }
    for mode in expected:
        lists = [Counter() for _ in V]
        for j, v, k in product(V, V, range(L)):
            negative = int(k >= L // 2 + T * (j == v))
            if mode in ("one_colour", "two_colours"):
                t = ((k // (4 * T)) % 2) ^ int(mode == "two_colours" and j == v == 3)
            elif mode == "uniform":
                t = k % 2
            else:
                t = int(mode == "shift" and v == 3)
            lists[j][v, negative, t] += 1
        for v, j in product(V, repeat=2):
            assert sum((-1) ** s * w for (x, s, _t), w in lists[j].items() if x == v) == 2 * T * (
                v == j
            )
        pi = omega = rb = rbneg = r0 = 0
        for entries in product(*(col.items() for col in lists)):
            A, C, D, B = (g for g, _ in entries)
            n = prod(w for _, w in entries)
            F = G.output(A, C, D)
            pi += n * ((B == F) + (G.neg[B] == F))
            omega += n * ((B == F) - (G.neg[B] == F))
            rb += 2 * n * (B != F)
            rbneg += 2 * n * (G.neg[B] != F)
            r0 += 2 * n * (F is not None)
        assert (pi, omega) == expected[mode]
        assert rb == 512 * L**4 - pi - omega
        assert rbneg == 512 * L**4 - pi + omega
        assert r0 == 192 * L**4
        print(f"{mode:12}  Pi = {pi:8}  Omega = {omega:3}  R_B = {rb:9}  R_0 = {r0:9}")


def check_majority():
    for k in (4, 16, 64):
        for minus in (0, 1):

            def square(v):
                hyperbolic = sum(
                    (v >> i & 1) * (v >> (i + 1) & 1) for i in range(0, k.bit_length() - 1, 2)
                )
                return (hyperbolic + minus * ((v & 1) + (v >> 1 & 1))) % 2

            S = sum((-1) ** square(v) for v in range(k))
            pairs = [
                (x, y)
                for x, y in product(range(k), repeat=2)
                if square(x) ^ square(y) ^ square(x ^ y)
            ]
            hits = sum(square(x) and square(y) for x, y in pairs)
            correlation = sum((-1) ** square(x) for x, _ in pairs)
            assert S * S == k and len(pairs) * 2 == k * (k - 1)
            assert hits * 4 * k * (k - 1) == (k - S) * (k - 2 * S) * len(pairs)
            assert 4 * hits == len(pairs) - 3 * correlation
            assert (2 * hits > len(pairs)) == (k == 4 and minus == 1)


def check_trace_and_cycles():
    G = Group(2, True)
    A, C, D, B = [(v, 0, 0) for v in V]
    assert G.output(A, C, D) == G.output(D, A, C) == B
    assert G.output(C, D, A) == (3, 1, 1)
    G = Group(4, xor=True)
    for values in product((1, -1), repeat=3):
        h = (1,) + values
        coeff = [sum(h[t] * (-1) ** bin(k & t).count("1") for t in V) for k in V]

        def form(x, y):
            v, s, t = G.mul(x, y)
            return 0 if v else (-1) ** s * h[t]

        for x, y in product(G.g, repeat=2):
            u, s, t = x
            v, r, q = y
            if u == v:
                z = (-1) ** (s + r + int(u != 0))
                got = z * sum(coeff[k] * (-1) ** bin(k & (t ^ q)).count("1") for k in V)
            else:
                got = 0
            assert got == 4 * form(x, y)
        ok = True
        for c, d in product(G.c, repeat=2):
            a, b = form(unit_name, c), form(unit_name, d)
            test = [(1, unit_name), (-a, c), (-b, d)]
            square = sum(i * j * form(x, y) for i, x in test for j, y in test)
            assert square == -1 + 2 * a * b * form(c, d)
            ok &= square >= 0
        assert ok == (sum(x != 0 for x in coeff) == 1)


if __name__ == "__main__":
    check_trace_and_cycles()
    for group in (Group(1), Group(2), Group(2, True), Group(4), Group(4, True), Group(4, xor=True)):
        group.check_fourier()
    check_detector()
    check_mixed()
    check_price()
    check_majority()
    print("Exact checks passed.")
