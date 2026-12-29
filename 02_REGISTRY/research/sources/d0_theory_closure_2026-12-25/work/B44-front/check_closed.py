"""Recognition of the no-storage hypotheses by 15 old matrices per meter.

The inverse below has no access to frame, edge, scale or initial value. All
threshold calls are rounded before inversion. Intermediate approximations
are rounded separately to avoid unbounded denominators in the Gram systems.
"""
from functools import lru_cache
from itertools import combinations, product
from math import isqrt

import sympy as s

from check_anti import GEN, I, R, SIGNS, WORDS
from check_one_grid import observed
from check_versions import E, Q, axis, eta, norm

O = (0,)*4
pairs = list(combinations(R, 2))


def step(x, i):
    return tuple(a+int(i == j) for j, a in enumerate(x))


def quantize(A, width):
    return A.applyfunc(lambda x: s.floor(width*x+Q(1, 2))/width)


def least(A, b):
    return (A.T*A).inv()*A.T*b


def rotation(Cs, v=None):
    """D9 TWO_CLOSED §§2–3. B_j has left kernel containing row 3."""
    def bivector(C):
        if v is not None:
            w = C*v
            if norm(w):
                p = w*w.T/(w.T*w)[0]
                middle = (C+C.T)/2
                C = C-2*p*middle+p*middle*p
        return eta*C*eta

    a, b = map(bivector, Cs)
    dual = s.zeros(4)
    prod = s.Matrix.vstack(a.T, b.T, I[3, :])
    dual[3, :] = least(prod, s.Matrix([0]*8+[1])).T
    for j, other in ((1, b), (2, a)):
        prod = s.Matrix.vstack(other.T, I[j, :], I[3, :])
        row = least(prod, s.Matrix([0]*4+[1, -dual[3, j]]))
        dual[j, :], dual[0, j] = row.T, row[0]
    dual[0, 0], dual[0, 3] = 1, dual[3, 0]
    return 2*dual.inv()-I


def loop(Ri, x, i):
    j = (i+1) % 4
    return Ri(x, i)*Ri(step(x, i), j)*(Ri(x, j)*Ri(step(x, j), i)).inv()


class Issuer:
    def __init__(self, n):
        self.n = n
        self.width = n**12*isqrt(n)

    def e(self, x):
        return E+s.diag(*[Q(x[k], 4*self.n) for k in R])

    def length(self, x):
        # One unsuppressed non-uniform parity mode. No small b assumed.
        return 1+Q((-1)**(x[0]+x[3]), 8)

    def y(self, x):
        return s.Matrix([Q(1, 8), Q(-1, 4), 0, Q(1, 4)])

    @lru_cache(None)
    def edge(self, x, i, change=-1):
        y = step(x, i)
        K = (GEN[i]+GEN[(i+2) % 6]/2)/self.n
        if change >= 0:
            K -= GEN[change]/self.n**6  # X_j = -GEN[j-1] in the original table
        R0 = (I-K/2).inv()*(I+K/2)
        linear = self.length(y)*R0/self.length(x)
        translation = (self.e(x)[:, i]+linear*self.e(y)[:, i])/(2*self.n)
        return linear.row_join(translation).col_join(s.Matrix([[0, 0, 0, 0, 1]]))

    def truth(self, x, i):
        return self.edge(x, i)[:4, :4]*self.length(x)/self.length(step(x, i))

    @lru_cache(None)
    def path(self, x, i, change=-1):
        j = (i+1) % 4
        return (self.edge(x, i, change)*self.edge(step(x, i), j)
                *(self.edge(x, j)*self.edge(step(x, j), i)).inv())

    def display(self, x, i, kind):
        assert kind in ("base", "01", "02", "y") and not (kind == "y" and i == 3)
        change = {"01": 0, "02": 1}.get(kind, -1)
        y = self.y(x)
        if kind == "y":
            y += axis[0]/self.n**6
        V = (self.path(x, i, change)*eta.col_join(y.T)*self.e(x).inv().T)[:4, :]
        assert norm(V) < 8
        # Use a coarser read than the true output even for single changes.
        return quantize(quantize(V, self.width), self.n**8)


class Reader:
    def __init__(self, n, display):
        self.n = n
        self.read = lru_cache(None)(display)

    def q(self, A):
        return quantize(A, self.n**5)

    def cayley(self, P):
        raw = self.q(P)
        K = 2*(raw-I)*(raw+I).inv()
        skew = self.q((eta*K-K.T*eta)/2)
        K = eta*s.Matrix(4, 4, lambda i, j: skew[i, j] if i < j else -skew[j, i])
        answer = (I-K/2).inv()*(I+K/2)
        assert answer.T*eta*answer == eta
        return answer

    @lru_cache(None)
    def pair(self, x, i):
        V = self.read(x, i, "base")
        return [self.q(self.n**6*eta*(self.read(x, i, name)-V)*V.inv())
                for name in ("01", "02")]

    @lru_cache(None)
    def first(self, x, i):
        return self.q(rotation(self.pair(x, i)))

    @lru_cache(None)
    def frame0(self, x):
        return self.q((eta*loop(self.first, x, 0).inv()*self.read(x, 0, "base")).inv().T)

    @lru_cache(None)
    def second(self, x, i):
        return self.cayley(rotation(self.pair(x, i), self.frame0(x)[:, i]))

    @lru_cache(None)
    def frame(self, x):
        pilot = self.frame0(x)
        rows = s.zeros(4)
        for i in (0, 2):
            j = 2-i
            M = pilot.inv()*loop(self.second, x, i).inv()*self.read(x, i, "base")
            rows[j:j+2, :] = M[j:j+2, :]
        return self.q((eta*pilot*rows).inv().T)

    def b(self, x, i):
        e = self.frame0(x)
        Z = self.n**6*(self.read(x, i, "y")-self.read(x, i, "base"))
        return 2*self.n*e.inv()*Z*e.T*axis[0]


def test_reader(n):
    old = Issuer(n)
    reader = Reader(n, old.display)
    h = Q(1, n)
    a, b = reader.frame0(O), reader.frame(O)
    assert norm(a-E) < 8*h and norm(b-E) < 128*h*h
    estimate = [reader.second(O, i) for i in R]
    assert all(norm(estimate[i]-old.truth(O, i)) < 32*h*h for i in R)
    for i in range(3):
        assert norm(reader.b(O, i)-2*n*E.inv()*old.path(O, i)[:4, 4]) < 48*h
    N = [b.inv()*estimate[i]*reader.frame(step(O, i)) for i in R]
    truth = [E.inv()*old.truth(O, i)*old.e(step(O, i)) for i in R]
    assert max(norm(x-y) for x, y in zip(N, truth)) <= 256*h*h
    assert norm(a-E) > h/256
    return f"n={n}, frame0 > h/256, frame <= 128h^2, edge <= 32h^2, N <= 256h^2, b <= 48h"


def witness(n, selected, phase):
    m = n**6

    def read(x):
        parity = (sum(x[i]//2 for i in selected)+phase) % 2
        e = tuple(int(i == j)*m for i in R for j in R)
        return e+(0,)*48+(m, m+(m//4)*parity)+(0,)*8
    return read


def test_missing():
    n = 256
    # Every two-edge forest and all disconnected choices of measured pairs.
    cuts = [(0,)+tail for k in range(3) for tail in combinations((1, 2, 3), k)]
    base, _ = observed(n, witness(n, (), 0), True)
    missed = set()
    for selected in cuts:
        yes = {(i, j) for i, j in pairs if (i in selected) == (j in selected)}
        for phase in range(2):
            data, _ = observed(n, witness(n, selected, phase), True)
            assert data.keys() == base.keys()
            changed = set()
            for key, value in data.items():
                if value != base[key]:
                    k, sign, (x, i, a, j, b, meter) = key
                    assert k in range(70, 74) and sign in SIGNS and meter == 1 and x == O
                    changed.add((i, a, j, b))
            assert changed == {(i, a, j, b) for i, a, j, b in WORDS
                               if (i in selected) != (j in selected)}
        for k in range(len(yes)+1):
            missed.update(frozenset(cols) for cols in combinations(yes, k))
    assert len(missed) == 26
    assert all(frozenset(cols) in missed for cols in combinations(pairs, 2))
    for omitted in R:
        tree = frozenset(tuple(sorted((i, (i+1) % 4))) for i in R if i != omitted)
        assert tree not in missed
    print(f"Disconnected supports = {len(missed)}, all 7 cuts x 2 phases pass 148 exact zero changes")
    print(f"Per case: {len(base)} original column arrays, changed y responses precisely on crossing pairs")


if __name__ == "__main__":
    for n in (64, 256, 1024):
        print(test_reader(n))
    test_missing()
