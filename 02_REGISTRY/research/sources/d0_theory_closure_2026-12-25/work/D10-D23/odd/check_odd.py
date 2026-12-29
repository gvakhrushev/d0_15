"""Exact controls for ordered increments and rare even subdivisions."""
from itertools import product, combinations
from fractions import Fraction
from math import gcd
import sympy as s


# Letters use signed one-based indices. Omitted columns are zero-based.
W = [(-1, 4, 0), (-1, -4, 1), (-2, 4, 1), (-2, -4, 2),
     (-3, 4, 3), (-3, -4, 3), (2, 3, 0), (3, 1, 2), (1, 2, 2)]
N = 8
ZERO = (0,)*4
NEG = (N//2,)*4


def step(i):
    return s.eye(4)[:, abs(i)-1] * (1 if i > 0 else -1)


def active_edges(k):
    # P_{-i} = -P_i/z_i. All phases stored as exponents modulo N.
    def phase(i):
        return (k[abs(i)-1]*(1 if i > 0 else -1)) % N

    def factor(i):
        return 0 if i > 0 else (N//2+phase(i)) % N

    for a, b, omit in W:
        if (phase(a)+phase(b)) % N:
            yield abs(a)-1, abs(b)-1, (factor(-a)-factor(b)) % N, omit


def free_components(edges):
    adj = [[] for i in range(4)]
    for i, j, shift, _ in edges:
        adj[i].append((j, shift))
        adj[j].append((i, -shift))
    left, free = set(range(4)), []
    while left:
        root = min(left)
        phase = {root: 0}
        stack, consistent = [root], True
        while stack:
            i = stack.pop()
            for j, shift in adj[i]:
                want = (phase[i]+shift) % N
                if j in phase:
                    if phase[j] != want:
                        consistent = False
                else:
                    phase[j] = want
                    stack.append(j)
        left -= phase.keys()
        if consistent:
            free.append(phase)
    return free


def symbol():
    indices = []
    for i, j in combinations(range(4), 2):
        cols = [step(a)+step(b) for a, b, omit in W[:8] if omit not in (i, j)]
        index = gcd(*(abs(int(s.Matrix.hstack(*c).det())) for c in combinations(cols, 4)))
        assert index == 2
        indices.append(index)
    print("displacement lattice indices:", *indices)
    clear = exceptional = surviving = 0
    for k in product(range(N), repeat=4):
        edges = tuple(active_edges(k))
        if k not in (ZERO, NEG):
            for i in range(4):
                for j in range(4):
                    assert any(edge[-1] not in (i, j) for edge in edges)
        if k == ZERO:
            continue
        free = free_components(edges)
        if k[3] != N//2:
            assert not free
            clear += 1
        else:
            exceptional += 1
            surviving += bool(free)
            for i in range(3):
                if k[i] != N//2:
                    assert (i, 3, 0) in [e[:3] for e in edges]
    print("no minus on 3:", clear, "minus on 3:", exceptional,
          "of which graph leaves a component:", surviving)


def zero_type(k):
    vanish = all(k[i] == N//2 or 2*k[l] % N == 0
                 for i, l in product(range(4), repeat=2) if i != l)
    minus = k.count(N//2)
    corner = all(2*t % N == 0 for t in k)
    kind = ("O" if k == ZERO else
            "L" if corner and minus == 1 else
            "H" if minus >= 3 or (corner and minus == 2) else "-")
    assert vanish == (kind != "-")
    return kind


def scalar():
    counts = dict.fromkeys("HLO", 0)
    for k in product(range(N), repeat=4):
        kind = zero_type(k)
        if kind == "-":
            continue
        counts[kind] += 1
        for m in range(2, 10):
            parent = tuple(t*m % N for t in k)
            output = zero_type(parent)
            if m % 2:
                assert output == kind
            else:
                assert sum(t != 0 for t in parent) <= 1
                assert output != "H"
                if kind != "H":
                    assert output == "O"
    print("scalar zero sets:", counts)
    for gap in (1, 9, 200):
        # m^(4/p-1) = 1/3 for m=9, p=8
        bound = Fraction(1)
        for j in range(gap):
            bound = 1+bound/3
        assert bound < Fraction(3, 2)
    for m in range(2, 32):
        assert sum((-1)**r for r in range(m)) == m % 2
    print("odd gaps 1 9 200: scaled bound < 3/2")


def counterexamples():
    e = -s.eye(3)[:, [0, 2, 1]]
    a = s.Matrix([[0, 0, -1], [-1, 0, 0], [0, 1, 0]])
    b = s.Matrix([[0, 0, -1], [1, 0, 0], [0, -1, 0]])
    for orientation in (1, -1):
        direct = e.T*a**(-orientation)*b**orientation*e
        reverse = e.T*b**(-orientation)*a**orientation*e
        value = direct+reverse-2*s.eye(3)
        assert direct == reverse and value[2, 2] == -4
        print("BLIND", orientation, *value.diagonal())
    ratios = s.symbols("p1:4", positive=True)
    back = s.symbols("m1:4", positive=True)
    for phase in range(3):
        rot = s.diag(*[1 if i == (phase-1) % 3 else -1 for i in range(3)])
        value = rot.T*s.diag(*ratios)+rot*s.diag(*back)-2*s.eye(3)
        failed = [i+1 for i in range(3) if (-2-value[i, i]).is_positive]
        assert len(failed) == 2 and (3 in failed) == (phase in (1, 2))
        print("STATIC phase", phase, "axes below -2", *failed)


if __name__ == "__main__":
    symbol()
    scalar()
    counterexamples()
