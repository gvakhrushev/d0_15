"""Фазы GOLDEN. Возвраты проверяются целыми, схемы с i и √p точно."""
from itertools import product


def arcs(n):
    # Любая инъекция внутри пакета. Все циклы одного полного действия
    # имеют одинаковую длину, наличие 2-цикла делает его инволюцией.
    for f in product(range(-1, n), repeat=n):
        if not 0 <= f[0] <= 2:
            continue
        image = [t for t in f if t >= 0]
        if len(set(image)) != len(image):
            continue
        if f[0] == 0:
            if f == tuple(range(n)):
                yield f
            continue
        if any(i == t for i, t in enumerate(f)):
            continue
        rev = [f[t] == i for i, t in enumerate(f) if t >= 0]
        if any(rev) and not all(rev):
            continue
        yield f


def order(f):
    e = [i for i, t in enumerate(f) if t >= 0]
    p = list(f)
    if f[0] == 0:
        p = list(range(1, len(f)))+[0]
    elif len(e) == 4 and f[f[0]] == 0:  # квадратный корень двух обменов
        a, b = 0, f[0]
        c = next(i for i in e if i not in (a, b))
        d = f[c]
        p[a], p[c], p[b], p[d] = c, b, d, a
    elif len(e) == 2 and not set(e).intersection(f):
        a, b = e
        p[a], p[b], p[f[a]], p[f[b]] = b, a, f[b], f[a]
    else:
        rest = iter(i for i in range(len(f)) if i not in f)
        for i in range(len(f)):
            if p[i] < 0:
                p[i] = next(rest)
    assert sorted(p) == list(range(len(f)))
    # Единственное слово T=p. Сравнение VT и TV на совпавших выходах.
    reached = {0}
    for _ in e:
        for i in e:
            if f[p[i]] == p[f[i]] and (i in reached or p[i] in reached):
                reached.update((i, p[i]))
    assert reached == set(e)


def local():
    s, p, a = 10**9, 618033989, 485868272
    r, t = 10**12, 618033988749
    assert t*(r+t) < r*r < (t+1)*(r+t+1)
    assert (p-1)*r < t*s < (t+1)*s < (p+1)*r
    assert (a-1)**2*r < (2*t-r)*s*s < (2*t+2-r)*s*s < (a+1)**2*r
    for w, bound in (((p, -p, a), 810), ((a, -a, p, p-s), 137)):
        n = len(w)
        for f in arcs(n):
            order(f)
            terms = [w[i]*w[j] if j >= 0 else 0 for i, j in enumerate(f)]
            if f[0] != 2 or f[2] != 1:
                assert abs(sum(terms))*10000 > bound*s*s
            if f[0] == 0:
                least = min(abs(sum(x*y for x, y in zip(terms, signs)))
                            for signs in product((1, -1), repeat=n))
                assert least*10000 > bound*s*s
            if f[0] != 2:
                continue
            for signs in product((1, -1), repeat=n):
                permitted = (f[1] != 0 and
                             ((f[2] == 0 and signs[0] != signs[2]) or
                              (f[2] == 1 and signs[0] == signs[2])))
                if not permitted:
                    assert abs(sum(x*y for x, y in zip(terms, signs)))*10000 > bound*s*s
        print("slots", n, "one affine order connects returns, signed gap >", bound, "/10000 before rounding")


def zero_overlap(v, rel, size):
    # t=√p, t⁴=1−t². У каждой амплитуды вид ±t^j.
    def compute(amps):
        terms = [[0]*9 for _ in range(2)]
        for x, exponent in zip(v, amps):
            y, phase = rel[x]
            if y not in v[:len(amps)]:
                continue
            other = amps[v.index(y)]
            sign = (-1)**(phase//2 + int(exponent*other < 0))
            terms[phase % 2][abs(exponent)+abs(other)] += sign
        for row in terms:
            for j in range(8, 3, -1):
                row[j-4] += row[j]
                row[j-2] -= row[j]
            if row[:4] != [0]*4:
                return False
        return True
    return compute((2, -2, 3) if size == 3 else (3, -3, 2, -4))

def model(kind):
    n = 16 if kind in ("R", "C") else 8
    names = range(n)
    slots = range(2*n)
    # Младший бит элемента хранит z. Фаза кодируется показателем i.
    def b(x, y):
        ans = (x >> 1)*y
        if kind != "D":
            ans += x*y + (x >> 1)*(y >> 1)
        return ans & 1

    def mul(q, g):
        return q ^ g ^ b(q >> 1, g >> 1)

    def k(x, y):
        u = [(x >> j) & 1 for j in range(3)]
        v = [(y >> j) & 1 for j in range(3)]
        linear = sum(u[i]*v[j] for j in range(3) for i in range(j+1))
        cubic = sum(u[(j+1) % 3]*u[(j+2) % 3]*v[j] for j in range(3))
        return (linear+cubic+b(x, y)) & 1

    def phase(g):
        return int(g >> 1 == 4)

    def command(q, slot):
        side, g = divmod(slot, n)
        x, y = q >> 1, g >> 1
        tau = {"Q": b(x, x), "D": int(x == 0), "S": int(x < 2)}.get(kind, 1 ^ b(x, x))
        target = mul(q ^ (side*tau), g)
        if kind == "Q":
            theta = 2*side
        elif kind == "S":
            theta = 2*side*int(x == 1)
        elif kind == "D":
            theta = 2*((x*y+(x >> 1)*(y >> 1)) & 1)
        elif kind == "R":
            theta = 2*(k(x, y) ^ (side*k(x, x)))
        else:
            theta = phase(target)-phase(g)+(2*side-1)*phase(q)
        return (1-side)*n+target, theta % 4

    def append(q, slot):
        side, g = divmod(slot, n)
        target = mul(g, q)
        theta = 0
        if kind == "D":
            theta = 2*(((q >> 1)*(g >> 1)+(q >> 2)*(g >> 2)) & 1)
        if kind == "C":
            theta = phase(target)-phase(g)
        return side*n+target, theta % 4

    def compose(a, d):
        return tuple((a[u][0], (a[u][1]+t) % 4) for u, t in d)

    def inverse(a):
        out = [None]*len(a)
        for i, (j, t) in enumerate(a):
            out[j] = i, (-t) % 4
        assert None not in out
        return tuple(out)

    unit = tuple((i, 0) for i in slots)
    z = tuple((i ^ 1, 0) for i in slots)
    u = [tuple(command(q, i) for i in slots) for q in names]
    r = [tuple(append(q, i) for i in slots) for q in names]
    assert mul(2, 4) == (mul(4, 2) ^ 1)
    checked, commute, product_law, opposite = 0, True, True, True
    for q, h in product(names, repeat=2):
        assert mul(0, q) == q and u[q][0] == (n+q, 0)
        assert all(mul(q, mul(h, g)) == mul(mul(q, h), g) for g in names)
        assert compose(u[q], z) == compose(z, u[q]) == u[q ^ 1]
        assert (compose(u[q], u[q]) == z) == (
            kind in ("R", "C") or (kind == "S" and q >> 1 != 1)
            or (kind == "D" and q >> 1 in (0, 3)))
        product_law &= compose(r[h], r[q]) == r[mul(q, h)]
        left = compose(u[q], r[h])
        right = compose(r[h], u[q])
        diff = {(t-v) % 4 for (a, t), (c, v) in zip(left, right) if a == c}
        assert all(a == c for (a, _), (c, _) in zip(left, right))
        assert len(diff) == 1
        commute &= diff == {0}
        if q >> 1 != h >> 1:
            opposite &= compose(u[q], u[h]) == compose(z, compose(u[h], u[q]))
    for j, a in enumerate(u+[unit]):
        for l, d in enumerate(u):
            if j < n and (j >> 1) == (l >> 1):
                continue
            rel = compose(inverse(a), d)
            y = rel[0][0]
            assert y not in (0, 1)
            assert all(zero_overlap([0, 1, y, y ^ 1], rel, size) for size in (3, 4))
            checked += 1
    assert commute == (kind != "R")
    assert product_law == (kind != "D")
    assert opposite == (kind in ("Q", "D"))
    assert (compose(u[0], u[1])[0][0] == compose(u[1], u[0])[0][0] == 0) == (kind != "Q")
    print(kind, "pairs", n//2, "both packets exact", checked, "UR=RU", commute,
          "right law", product_law, "all opposite", opposite)

    # Другие старые пары и диагональная калибровка при Q8.
    if kind != "Q":
        return
    def bar(g):
        return (g & 8) + (1, 0, 4, 5, 2, 3, 7, 6)[g & 7]

    def gauge(p):
        return tuple((i, (k+2*int(i % 8 == 7)+2*int(t % 8 == 7)) % 4)
                     for t, (i, k) in enumerate(p))

    f = [gauge(tuple(((1-i)*8+mul(q ^ (i*int(q < 2)), g), 2*int(q == 7))
                     for i, g in product(range(2), range(8)))) for q in names]
    h = [gauge(p) for p in r]
    bad = 0
    for q, g in product(names, repeat=2):
        assert compose(h[q], f[g]) == compose(f[g], h[q])
        assert compose(h[q], h[g]) == h[mul(g, q)]
    for j, left in enumerate(f+[unit]):
        for l in names:
            if j < 8 and l in (j, bar(j)):
                continue
            rel = compose(inverse(left), f[l])
            y = rel[0][0]
            assert y != 0
            if y == 1:
                assert not zero_overlap([0, 1, j, bar(j)], rel, 4)
                assert not zero_overlap([0, 1, 6, bar(6)], rel, 3)
                y = 6
                bad += 1
            assert zero_overlap([0, 1, y, bar(y)], rel, 4)
    assert bad == 4
    print("F four slots: fixed fallback passes, targeted fallback and three slots reject")


def traces():
    # Состояние — перестановка слова и чётности четырёх ролей.
    # Замкнутость по восьми буквам проверяет произвольную длину.
    def mul(q, g):
        x, y = q >> 1, g >> 1
        return q ^ g ^ (((x >> 1)*y+x*y+(x >> 1)*(y >> 1)) & 1)

    def times(a, b):
        return tuple(a[g] for g in b)

    def old(i, j, w):
        left = times(u[j ^ 1], times(w, u[i]))
        right = times(u[i ^ 1], times(w, u[j]))
        return sum(int(left[g] == g)-int(right[g] == g) for g in unit)

    unit = tuple(range(16))
    for side in (1, 0):
        u = []
        for q in range(8):
            flip, twist = (1, 1) if q < 2 else (side, 1-side)
            u.append(tuple(8*(i ^ flip)+mul(q ^ (twist*i), g)
                           for i, g in product((0, 1), range(8))))
        seen, todo = set(), [(unit, 0)]
        while todo:
            w, mask = todo.pop()
            if (w, mask) in seen:
                continue
            seen.add((w, mask))
            for i, j in product(range(0, 8, 2), repeat=2):
                if old(i, j, w):
                    assert mask == ((1 << (i//2)) ^ (1 << (j//2)))
            for q in range(8):
                todo.append((times(u[q], w), mask ^ (1 << (q//2))))
        for i in range(0, 8, 2):
            j = i ^ 2
            assert old(i, j, times(u[i], u[j])) == 16
            assert old(i, j, times(u[i ^ 1], u[j])) == -16
    print("Kv8 all words: only even multiplicities survive, each inverse sign tested")


if __name__ == "__main__":
    local()
    for case in ("Q", "D", "S", "R", "C"):
        model(case)
    traces()
