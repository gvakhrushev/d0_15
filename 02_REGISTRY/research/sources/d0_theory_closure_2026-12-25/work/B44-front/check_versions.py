"""Old individual columns, absolute scales and signed tests after a shear.

All inequalities use exact rationals. No external PR or unrounded output is
input to the inverse. Exact edge rotations are the output of D18 §3.
"""
from functools import lru_cache
from itertools import permutations, product
from math import isqrt

import sympy as sp

from check_anti import GEN, I, R, SIGNS, WORDS, issue, verdict

Q = sp.Rational
eta = sp.diag(1, -1, -1, -1)
E = sp.Matrix([[4, 1, 1, 0], [4, 5, 0, 1], [0, 0, 4, 1], [0, 1, 0, 4]])/4
D = E.inv()
assert E.det() > 0 and (E.T*eta*E)[0, 0] == 0
ZERO = sp.zeros(4, 1)
axis = [I[:, j] for j in R]


def norm(x):
    return max(map(abs, x))


def scalar(v, direction):
    i = max(R, key=lambda k: abs(direction[k]))
    return v[i]/direction[i]


def rounded(value, width):
    assert norm(value) < 8
    return value.applyfunc(lambda q: sp.sign(q)*sp.floor(abs(q)*width+Q(1, 2))/width)


class Record:
    """An inverse test with noncommuting rotations, a lightlike axis and two parities."""
    def __init__(self, n):
        self.n, self.m, self.width = n, n**6, n**12*isqrt(n)
        self.err = Q(self.m*n, self.width)
        self.rot = {}
        for i in R:
            k = (GEN[i]+GEN[(i+2) % 6]/2)/n
            self.rot[i, 1] = (I-k/2).inv()*(I+k/2)
            self.rot[i, -1] = self.rot[i, 1].inv()
        self.rho = sp.Matrix([Q(1, 2), Q(-1, 4), 0, Q(1, n)])
        self.y = E*self.rho
        assert all((a*self.m).is_integer for a in (*self.y, *E))

    def meter(self, x):
        u = Q(5, 4)+sp.Matrix([3, -1, 1, 2]).dot(x)/(8*self.n)
        u += Q(2, self.n*isqrt(self.n))*(sum(x) % 2)
        assert (u*self.m).is_integer
        return u

    @lru_cache(None)
    def prefixes(self, word):
        i, s, j, t = word
        m = [I]
        for step in ((i, s), (j, t), (i, -s), (j, -t)):
            m.append(m[-1]*self.rot[step])
        return m

    def loop(self, x, word, e0=E, e1=E, extra=0):
        # Direct product of affine edges in physical coordinates, with any edits.
        i, s, j, t = word
        u, v = s*axis[i], t*axis[j]
        frames = e0, e1, E, E, e0
        values = [self.meter(z) for z in (x, x+u, x+u+v, x+v, x)]
        values[1] += extra
        P = self.prefixes(word)
        shift = ZERO
        for a, step in enumerate((u, v, -u, -v)):
            for b in (a, a+1):
                shift = shift+P[b]*frames[b]*step*values[b]
        return P[4], shift/(2*self.n*values[0])

    def display(self, word, e0=E, e1=E, extra=0):
        p, shift = self.loop(ZERO, word, e0, e1, extra)
        return (p*eta+shift*self.y.T)*e0.inv().T*axis[word[2]]

    def three(self, j, ticks):
        i = (j+1) % 4
        word = (i, 1, j, 1)
        u = Q(1, self.m)

        def pick(a):
            return rounded(a, self.width) if ticks else a

        center = pick(self.display(word))
        rr = ZERO
        for p in R:
            for s in SIGNS:
                changed = pick(self.display(word, e0=E+s*u*axis[p]*axis[i].T))
                rr = rr+E[p, i]*(1+s*u*D[i, p])*(changed-center)/(2*s*u)
        a = 2*self.n*scalar(rr, E[:, i])
        dc = pick(self.display(word, e1=E+u*axis[2]*axis[i].T))-center
        dl = pick(self.display(word, extra=u))-center
        b = 2*self.n*scalar(dc, self.rot[i, 1][:, 2])/u
        c = 2*self.n*scalar(dl, self.rot[i, 1]*E*(axis[i]+axis[j]))/u
        out = sp.Matrix([a, b, c])
        real = self.rho[j]*sp.Matrix([1, self.meter(axis[i])/self.meter(ZERO),
                                     1/self.meter(ZERO)])
        assert norm(out-real) <= (32*self.err if ticks else 0)
        bc = b*c/a if abs(a) > 64*self.err else 0
        assert abs(bc-real[1]/self.meter(ZERO)) <= 256*self.err
        return out

    def transfer(self, x, word, ticks=True):
        # Only positive and negative y versions with the same raw column.
        i, s, j, t = word
        u, v = s*axis[i], t*axis[j]
        p, shift = self.loop(x, word)
        z = max(R, key=lambda k: abs(D[j, k]))

        def col(a):
            return (p*eta+shift*(self.y+a*axis[z]/self.m).T)*D[j, :].T

        plus, minus = col(1), col(-1)
        if ticks:
            plus, minus = [rounded(a, self.width) for a in (plus, minus)]
        b = self.n*self.m*D*(plus-minus)/D[j, z]
        assert norm(b-2*self.n*D*shift) <= 32*self.err
        p1, p2, p3, p4 = [D*q*E for q in self.prefixes(word)[1:]]
        cols = sp.Matrix.hstack(p2*(v-u), -p3*(u+v))
        rhs = sp.Matrix.hstack(b-u+p4*v, -p1*(u+v))
        test_in = sp.Matrix([self.meter(x), self.meter(x+u)])
        test_out = sp.Matrix([self.meter(x+u+v), self.meter(x+v)])
        assert norm(cols*test_out-rhs*test_in) <= (64*self.err if ticks else 0)
        transform = cols[[i, j], :].inv()*rhs[[i, j], :]
        assert norm(transform*test_in-test_out) <= (64*self.err if ticks else 0)
        assert norm(transform[:, 1]-sp.Matrix([0, 1])) <= Q(10, self.n)
        return transform


class Rough(Record):
    """Arbitrary large jumps. Only the two-dimensional transport estimate is tested."""
    def meter(self, x):
        return super().meter(x)+Q((3*x[0]-x[1]+2*x[3]) % 5, 8)


def box(rec):
    # Propagate from (0,e_1) in the direction e_0. Change the start on odd rows.
    a, b, c = rec.three(0, True)
    pair = sp.Matrix([a/c, b/c])
    assert rec.rho[0] != 0
    err = 0
    for r in range(rec.n//4):
        odd = r % 2
        x = r*axis[0]+odd*axis[1]
        word = (1, 1-2*odd, 0, 1)
        U = rec.transfer(x, word)
        f, g = rec.meter(x), rec.meter(x+word[1]*axis[1])
        f2, g2 = rec.meter((r+1)*axis[0]+(1-odd)*axis[1]), rec.meter(x+axis[0])
        C = sp.Matrix([[f, 0], [g, 1]])
        C2 = sp.Matrix([[f2, 0], [g2, 1]])
        assert norm(C2.inv()*U*C-sp.eye(2)) <= Q(32, rec.n)
        pair = U*pair
        err = max(err, norm(pair-sp.Matrix([f2, g2])))
    assert 0 < err <= 128*rec.n*rec.err
    print(f"{type(rec).__name__} n={rec.n} depth={rec.n//4}: "
          f"max absolute error <= {sp.ceiling(err/(rec.n*rec.err))} h^(9/2)")


def old_neighbor(n):
    rec = Record(n)
    child = Record(4*n)
    # Start with the child pair (1,1), then discard the first odd site.
    vals = child.transfer(ZERO, (0, 1, 1, 1))*sp.ones(2, 1)
    vals[1] = 1
    for r in (1, 2, 3):
        odd = r % 2
        vals = child.transfer(r*axis[0]+odd*axis[1], (1, 1-2*odd, 0, 1))*vals
    old = rec.meter(axis[0])/rec.meter(ZERO)
    d = vals[0]-old
    assert abs(d) <= Q(4, n*isqrt(n))
    for w in [w for w in WORDS if w[:2] == (0, 1)]:
        predicted = rec.transfer(ZERO, w)*sp.Matrix([1, vals[0]])
        v = w[3]*axis[w[2]]
        residual = predicted-sp.Matrix([rec.meter(axis[0]+v)/rec.meter(ZERO),
                                        rec.meter(v)/rec.meter(ZERO)+d])
        assert norm(residual) <= Q(64, n*n*isqrt(n))
    print(f"n={n} child recursion and signed pair: error after parity <= 64 h^(5/2)")


def signs():
    # All parity inputs to (9), with a shear and with the two orders exchanged.
    A = I+axis[1]*axis[2].T
    count = 0
    for i, j in permutations(R, 2):
        for a, b in product((0, 1), repeat=2):
            total = ZERO
            for s, t in product(SIGNS, repeat=2):
                u, v = s*A[:, i], t*A[:, j]
                total = total+s*t*((a-b)*(u+v)+(a ^ b)*(v-u))
            assert total == ZERO
            count += 1
    print(f"signed cancellations={count}")


def old_and_fixed(n):
    m = n**6
    amp = Q(256, n*isqrt(n))

    def sample(b):
        def read(x):
            w = m*(1+b*amp*(sum(a//2 for a in x) % 2))
            assert sp.sympify(w).is_integer
            return tuple(map(int, I*m))+(0,)*48+(m, int(w))+(0,)*8
        return read

    zero = [[0, 0] for _ in range(74)]
    for b in (0, 1):
        rows, _ = issue(n, sample(b))
        assert rows == zero
        for parity in (0, 1):
            l0 = 1+b*parity*amp
            l1 = 1+b*(1-parity)*amp
            for i, s, j, t in WORDS:
                u, v = s*axis[i], t*axis[j]
                ends = [l0, l1, l0, l1, l0]
                tau = sum(((ends[k]+ends[k+1])*w
                           for k, w in enumerate((u, v, -u, -v))), ZERO)
                assert tau == ZERO
        # In (12) only a y version can contain the displacement.
        c = 2*b*amp*axis[1]
        assert verdict(n, c, verify=True, k=5) == ([0] if b else [])
        assert verdict(n, c, verify=True, k=6) == []
    print(f"n={n} both 148 zero, shifts zero, k=5: pass/fail, k=6: pass/pass")


def main():
    for rec in (Record(64), Rough(64)):
        for ticks in (False, True):
            for j in R:
                rec.three(j, ticks)
            for w in WORDS:
                rec.transfer(ZERO, w, ticks)
        print(f"{type(rec).__name__} both signs, all {len(WORDS)} ordered squares, exact and rounded")
    for n in (64, 256, 1024):
        old_neighbor(n)
        box(Record(n))
        box(Rough(n))
    signs()
    old_and_fixed(1024)


if __name__ == "__main__":
    main()
