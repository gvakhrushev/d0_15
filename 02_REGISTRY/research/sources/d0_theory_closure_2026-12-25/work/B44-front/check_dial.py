"""Одна проверка старого y. Читаем имена во всех четырёхосных регистрах до выбора таблицы."""
from collections import Counter
from fractions import Fraction as Q
from itertools import combinations, product
from math import prod

from check_gain import recorder

N = 64
M = N**6
T = 8*N**12
L = 16*T
BUDGET = 16*192*3*L**3*(N//16)**4  # units q D2
A = Q(105, 1024)
ROLES = range(4)
SIGNS = (-1, 1)
STATES = tuple(product(range(2), ROLES, SIGNS))
ID = tuple(((j, 1),) for j in ROLES)
SHEAR = (((0, 1), (1, -1)), *ID[1:])
OPTIONS = {"X": (1, 1), "D": (0, -1), "I": (0, 1), "O": (1, -1)}


def group(a, b, c):
    # 1 and 2 stand for p and q. 3 stands for c*p*q. 0 is the unit.
    def sign(i, j):
        return ((-1)**((i >> 1)*(j & 1)) * a**((i & 1)*(j & 1))
                * b**((i >> 1)*(j >> 1)) * c**((i == 3)+(j == 3)+((i ^ j) == 3)))

    for i, j, k in product(ROLES, repeat=3):
        assert sign(i, j)*sign(i ^ j, k) == sign(j, k)*sign(i, j ^ k)
    return sign


def commands(sign, modes):
    def apply(i, state):
        side, name, polarity = state
        swap, beta = OPTIONS[modes[i]]
        return side ^ swap, name ^ i, polarity*sign(i, name)*beta**side

    def marked(r, t, i, state):
        left = apply(r, apply(t, apply(i, state)))
        right = apply(i, apply(r, apply(t, state)))
        if left == right:
            return None
        assert left[:2] == right[:2] and left[2] == -right[2]
        j = r ^ t ^ i
        ref = apply(j, state)
        assert left[1] == ref[1]
        return j, left[2]*ref[2], left[0] == ref[0]

    for i, state in product(ROLES, STATES):
        side, j, w = state
        assert apply(i, apply(i, state)) == (side, j, -w)
    return marked


def group_budget(sign):
    """Считаем старые c=f=1, d=±1, перебирая действительные правые начала."""
    total = 0
    for a, c, d in product(ROLES, repeat=3):
        active = sign(c ^ a, d ^ a) != sign(d ^ a, c ^ a)
        total += active
        f = (c ^ a ^ d, sign(a, a)*sign(c, a)*sign(c ^ a, d))
        for b, p in product(ROLES, SIGNS):
            changes = 0
            matched = 0
            for right, z in product(ROLES, SIGNS):
                if active and f[0] == right and z*f[1]*sign(f[0], right) == 1:
                    if b == right:
                        changes += 1
                        matched += z*p*sign(b, right)
            assert changes == int(active and b == f[0])
            assert matched == p*response(sign, 3, (a, c, d, b))
    assert total == 24
    return total


def response(sign, loss, axes):
    # Difference of the two raw matches for a single four-tuple, before averaging.
    a, c, d, b = [axes[k ^ 3 ^ loss] for k in ROLES]

    def order(i, j):
        return sign(a, a)*sign(i, a)*sign(i ^ a, j)

    x, y = order(c, d), order(d, c)
    if x == y or b != (a ^ c ^ d):
        return 0
    return int(x == 1)-int(x == -1)


def terms(sign, frame):
    # The actual four independent differences of counts divided by (2T)^4.
    F = {}
    for i, k in product(ROLES, repeat=2):
        F[i, k] = 0
        v = list(frame)
        v[i] = frame[k]
        for filled in product(*v):
            axes, factors = zip(*filled)
            F[i, k] += prod(factors)*response(sign, i, axes)
        if i == k:
            assert abs(F[i, k]) == 1
        elif (i, k) != (1, 0) or sign(1, 1) == -1:
            assert F[i, k] == 0
    return F


def read(sign, marked, shear, copies01=1):
    F = terms(sign, SHEAR if shear else ID)
    b = (1, int(shear), 0, 0)
    a = A if shear else Q(1, 4)
    weight = Q(8*(2*T)**4, BUDGET*N*N*M)*a
    assert weight == Q(16, 9)*a
    assert (T*a/(N*N*M)).denominator == 1
    delta = 0
    strict = True
    edges = set()
    losses = 0
    actual = 0
    for r, t, i in product(ROLES, repeat=3):
        active = [marked(r, t, i, state) for state in STATES]
        if active[0] is None:
            assert all(x is None for x in active)
            continue
        assert r != t
        losses += 1
        copies = copies01 if {r, t} == {0, 1} else 1
        actual += copies
        for j, w, ok in active:
            strict &= ok
            if i in (r, t):
                edges.add(tuple(sorted((r, t))))
                assert (j, w, ok) == ((t, 1, True) if i == r else (r, -1, True))
            delta += copies*w*b[j]*(b[r]*F[i, t]-b[t]*F[i, r])
    # One common factor 4 for the two signed steps. Both orders already counted.
    ratio = abs(delta)*weight/(2*len(STATES))
    bound = sum((b[j]**2+b[k]**2)*(copies01 if (j, k) == (0, 1) else 1)
                for j, k in edges)*weight
    assert ratio <= bound
    degrees = [sum(k in pair for pair in edges) for k in ROLES]
    assert losses == 2*sum(k*(4-k) for k in degrees)
    P = actual * 4 * 2  # both signs of each step and the two rulers
    assert P >= 192
    return ratio*192/P, edges, strict, P


def all_registers():
    counts = Counter()
    refusal = []
    mixed = set()
    defeats = []
    for a, b, c in product(SIGNS, repeat=3):
        sign = group(a, b, c)
        assert group_budget(sign) == 24
        for loss, axes in product(ROLES, product(ROLES, repeat=4)):
            val = response(sign, loss, axes)
            assert abs(val) == (len(set(axes)) == 4)
            if a == b == -1:
                inv = sum(axes[i] > axes[j] for i, j in combinations(ROLES, 2))
                assert val == (c*(-1)**inv if len(set(axes)) == 4 else 0)
        options = ["XDI" if sign(i, i) == -1 else "O" for i in ROLES]
        for triple in product(*options[1:]):
            modes = "O"+"".join(triple)
            marked = commands(sign, modes)
            test, edges, strict, P = read(sign, marked, True)
            old = read(sign, marked, False)[0]
            key = "Q8" if a == b == -1 else "D8"
            counts[key] += 1
            counts["строгая сторона"] += strict
            if old > 1 and strict:
                assert key == "Q8" and old == Q(4, 3)*192/P
                if len(set(triple)) != 1:
                    assert sorted(triple) == list("DDX")
                    alone = modes.index("X")
                    assert len(edges) == 4 and P == 224 and old == Q(8, 7)
                    for r, t, i in product(ROLES, repeat=3):
                        if i not in (r, t):
                            # The variable part cancels under equal side multiplicity.
                            assert not sum((marked(r, t, i, s) or (0, 0))[1] for s in STATES)
                    mixed.add(alone)
            if test > 1:
                assert key == "Q8" and len(edges) == 6 and strict
                assert test == Q(35, 32) and P == 192
                refusal.append((c, modes[1:]))
            else:
                defeats.append(test)
    assert counts["Q8"] == 54 and counts["D8"] == 18
    assert sorted(refusal) == list(product(SIGNS, ("DDD", "XXX")))
    assert mixed == {1, 2, 3}
    assert max(defeats) == Q(25, 32) < Q(175, 192)
    print("Восемь имён. 54 разметки Q8 и 18 диэдральных, включая обе ориентации.")
    print(f"Сдвиг. Отказ только у {sorted(refusal)}, 35/32. Другие не выше {max(defeats)}.")
    print("Ложная единица. При проверке выходной стороны остаются также DDX, DXD, XDD.")
    return mixed


def uneven():
    for b, modes in ((1, "OXOO"), (-1, "ODDX")):
        sign = group(-1, b, 1)
        mark = commands(sign, modes)
        assert read(sign, mark, True)[0] < 1
        ratio, edges, strict, _ = read(sign, mark, True, 5)
        assert ratio == Q(35, 32) and strict and len(edges) < 6
    print("Пятикратное предъявление 01. Диэдральная OXOO и ODDX дают те же 35/32.")


def large():
    # At the smallest admissible d >= 8 and minimal nonzero commutator rank.
    F = 8*(8-2)*4
    assert F == 192

    def pair(i, j):
        return (i & 1)*((j >> 1) & 1) ^ (j & 1)*((i >> 1) & 1)

    assert sum(pair(c ^ a, d ^ a) for a, c, d in product(range(8), repeat=3)) == F
    assert Q((2*T)**4, L**3) == Q(T, 256)
    bound = 3*A*T/(256*M*N*N)/(4*F*256)
    old = Q(1, 4)*T/(256*M*N*N)/(4*F*256)
    assert bound == Q(105, 128) < 1 and old == Q(2, 3)
    print(f"d ≥ 8. При ≥256 началах верхние границы {bound} и {old}.")


def address(x):
    v = [0]*74
    for i in (0, 5, 10, 15, 64, 65):
        v[i] = M
    v[4] = -M
    change = A*M*(x[0]+x[1])/(2*N)
    assert change.denominator == 1
    v[64] += int(change)
    return tuple(v)


def original(mixed):
    markers = recorder.late_marker_table()

    def run(field, table):
        changes = recorder.issued_differences(N, field, table, widths=(M, T))
        return [(k, *[Q(v, BUDGET) for v in p])
                for k, p in enumerate(changes) if max(map(abs, p)) > BUDGET]

    assert run(address, markers) == [(66, Q(35, 32), -Q(35, 32))]
    print("Исходный прибор. Все 148 сторон, отказы ровно в 66 на ±35/32.")
    wave = recorder.material_wave(N, [Q(1, 5), -Q(1, 7)], (0, 0, 0), False)
    assert not run(wave, markers)
    for alone in sorted(mixed):
        mask = {((r, s), (t, u), i): (j, 0 if r and t and alone in (r, t) else v)
                for ((r, s), (t, u), i), item in markers.items() if item for j, v in (item,)}
        bad = run(wave, mask)
        witness = next(p for k, *p in bad if k == 22)
        ratios = [abs(r)*192/224 for r in witness]
        assert min(ratios) > 39
        print(f"Свет, X у {alone}. Буква 22, обе стороны выше 39, "
              f"целые части {[int(r) for r in ratios]}.")


if __name__ == "__main__":
    large()
    original(all_registers())
    uneven()
