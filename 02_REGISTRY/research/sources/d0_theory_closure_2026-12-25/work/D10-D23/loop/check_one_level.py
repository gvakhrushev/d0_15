"""Д18. Одна сетка, 32 подписанных квадрата, 5 угловых версий на ребро."""
from collections import Counter, deque
from itertools import product, combinations, permutations
from math import isqrt
from sympy import Matrix, Rational as Q, eye, zeros

from check_edges import I, gens, matrix, cayley, inf, data, encode, positions
from check_loop import axis, eta, planes, norm


period = (4, 2, 2, 2)
nodes = list(product(*(range(i) for i in period)))
# ±1 ... ±4 обозначают оси ±r0 ... ±r3.
pairs = (
    (3,-4), (1,-2), (1,-2), (2,-4), (-2,4), (3,4), (-1,3), (1,2),
    (3,4), (1,4), (2,3), (1,4), (-1,2), (3,-4), (1,-4), (-2,3),
    (-2,3), (1,2), (3,4), (1,2), (-3,4), (-1,4), (1,-2), (2,-3),
    (-1,2), (3,-4), (1,3), (1,3), (2,-4), (1,-3), (-3,4), (2,4),
)
assert len(pairs) == len(nodes)
design = dict(zip(nodes, pairs))


def tile(x):
    return tuple(i % n for i, n in zip(x, period))


def step(x, *dirs):
    y = list(x)
    for d in dirs:
        y[abs(d)-1] += 1 if d > 0 else -1
    return tuple(y)


def coverage():
    counts = Counter()
    moves = {x: [] for x in nodes}
    for x, (d, f) in design.items():
        assert abs(d) != abs(f)
        y = x
        for r in (d, f, -d, -f):
            z = step(y, r)
            counts[tile(y if r > 0 else z), abs(r)-1] += 1
            y = z
        assert y == x
        for y, i, j in ((x, d, f), (step(x, d), -d, f),
                        (step(x, f), d, -f), (step(x, d, f), -d, -f)):
            moves[tile(y)].append((i, j))
    assert counts == Counter(product(nodes, axis))
    assert all(len(s) == 4 for s in moves.values())
    counts.clear()
    # Пути продолжаются на Z^4. В начале и в конце сравниваем полные номера.
    for x in nodes:
        targets = {tuple(a+b for a, b in zip(x, q))
                   for q in product(range(-2, 3), repeat=4) if sum(map(abs, q)) == 2}
        assert len(targets) == 32
        fifo = deque([x])
        dist = {x: 0}
        while fifo and targets:
            v = fifo.popleft()
            if dist[v] == 8:
                continue
            for i, j in moves[tile(v)]:
                p = step(v, i, j)
                if p not in dist:
                    dist[p] = dist[v]+1
                    fifo.append(p)
                    if p in targets:
                        counts[dist[p]] += 1
                        targets.remove(p)
        assert not targets
    print("32 squares, 128 positive edges once, 1024 diagonally reachable offsets",
          sorted(counts.items()))
    # Прежний выбор 01 / 23 сохраняет на каждом классе разность или сумму.
    for x in nodes:
        i, j = (0, 1) if sum(x) % 2 == 0 else (2, 3)
        y, z = step(x, i+1), step(x, j+1)
        invariant = lambda p: p[0]-p[1] if sum(p) % 2 == 0 else p[0]+p[1]
        assert invariant(x) == invariant(step(x, i+1, j+1))
        assert invariant(y) == invariant(z)


cross = [j for j, (a, b) in enumerate(planes) if a < 2 <= b]
assert cross == [1, 2, 3, 4]


def wedge(a, b):
    return norm(a*b.T-b*a.T)


def choose_fifth(w):
    # Сравниваются только уже выданные четыре разности.
    first = max(wedge(w[1], w[2]), wedge(w[3], w[4]))
    second = max(wedge(w[1], w[3]), wedge(w[2], w[4]))
    return 0 if first >= second else 5


def systems(w, sigma=1, dt=Q(0)):
    A = []
    rhs = []
    for j, col in w.items():
        A.append(Matrix.hstack(*(sigma*G*col/2 for G in gens), sigma*gens[j]))
        rhs.append((I-sigma*dt*gens[j]/2)*col)
    return Matrix.vstack(*A), Matrix.vstack(*rhs)


def limit():
    # В том числе все чистые и все световые двузнаковые векторы.
    distribution = Counter()
    for t in product((-1, 0, 1), repeat=4):
        if not any(t):
            continue
        a = Matrix(t)
        w = {j: gens[j]*a for j in cross}
        j = choose_fifth(w)
        w[j] = gens[j]*a
        assert systems(w)[0].rank() == 10
        distribution[j] += 1
    # Все четыре возможных чистых входа против любых четырёх строк.
    n = 0
    for k in axis:
        for choices in combinations(range(6), 4):
            w = {j: gens[j]*I[:, k] for j in choices}
            assert systems(w)[0].rank() < 10
            n += 1
    assert n == 60
    for omit, pair in enumerate(planes):
        w = {j: gens[j]*I[:, pair[0]] for j in range(6) if j != omit}
        assert systems(w)[0].rank() < 10
    print("adaptive ranks 10:", sorted(distribution.items()),
          "insufficient: four rows", n, "fixed choices of five", 6)


def decode(out, n):
    M, T = n**6, n**12*isqrt(n)
    p = I
    answer = []
    rows = []
    for e, (_, _, sig) in enumerate(positions):
        def column(j):
            return M*p.inv()*(out[1+6*e+j]-out[0])
        w = {j: column(j) for j in cross}
        extra = choose_fifth(w)
        w[extra] = column(extra)
        a, b = systems(w, sig, Q(1, M))
        if a.rank() != 10:
            return None
        H = ((a.T*a).inv(method="DM")*a.T)[:6, :]
        k = H*b
        gamma = inf(H)*inf(p.inv())*M/T
        if 3*gamma >= 2:
            return None
        bound = gamma*(1+(3*norm(k)+Q(1, M))/2)/(1-3*gamma/2)
        if 2*M*bound >= 1:
            return None
        K = matrix(k.applyfunc(lambda v: Q((M*v+Q(1, 2))//1, M)))
        answer.append(K)
        p = p*cayley(tuple(K), sig)
        rows.append(tuple(w))
    assert sum(map(len, rows))+1 == 21
    return answer, rows


def all_angles():
    n = 4096
    for label, args in data(n):
        out = encode(*args, n)
        ans, sections = decode(out, n)
        assert ans == args[1]
        print(label, "exact angles, 21 columns, last index per side",
              tuple(p[-1] for p in sections))
    assert decode([I[:, 1]]*25, n) is None
    fail = encode([I]*4, [zeros(4)]*4, [Q(1)]*4, -2*n*I[:, 1], 0, 1, n)
    assert decode(fail, n) is None
    print("rank control and cancelled last edge: rejected")


def reading(n, signed, amplitude):
    # Значения на звезде центра, включая поле с нулевым y.
    M, T = n**6, n**12*isqrt(n)
    h, t = Q(1, n), Q(1, M)
    eps = Q(M*n, T)
    O = (0,)*4
    E0 = I.copy()
    E0[1, 0] = 1
    y = E0*Matrix(amplitude)
    def f(x):
        return sum((i+2)*v for i, v in enumerate(x))
    def E(x):
        return E0+diag_small(x)
    def diag_small(x):
        return Matrix.diag(*(h*(x[i]+f(x))/16 for i in axis))
    def ell(x):
        return Q(5, 4)+h*(f(x)+int(sum(x) % 2))/4
    def edge(x, s, change=None):
        target = step(x, s)
        base = x if s > 0 else target
        K = matrix([h*Q(((f(base)+j+2*abs(s)) % 7)-3, 8) for j in range(6)])
        if change is not None:
            K += t*gens[change]
        return cayley(tuple(K), 1 if s > 0 else -1)
    used = set()

    def turn(a, b, key=()):
        H = eye(5)
        x = O
        K = None
        if key and key[0] == 'K':
            K = key[1]
        for j, d in enumerate((a, b, -a, -b)):
            end = step(x, d)
            def old(p):
                z, l = E(p), ell(p)
                if p == step(O, a):
                    if key == ("e",):
                        z[0, abs(a)-1] += t
                    if key == ("l",):
                        l += t
                return z, l
            e1, l1 = old(x)
            e2, l2 = old(end)
            R = edge(x, d, key[2] if j == K else None)
            U = R*l2/l1
            i = abs(d)-1
            tau = (e1[:, i]+U*e2[:, i])*(1 if d > 0 else -1)*h/2
            H = H*U.row_join(tau).col_join(eye(5)[4, :])
            x = end
        return H[:4, :4], H[:4, 4]

    def read(a, b, key=()):
        used.add((a, b, key))
        j = abs(b)-1
        z = eta*E0.inv().T[:, j]
        v = y.copy()
        if key and key[0] == 'y':
            v[key[1]] += t
        P, tau = turn(a, b, key)
        ans = P*z+tau*(E0.inv()*v)[j]
        assert norm(ans) < 8
        return ans.applyfunc(lambda q: Q((T*q+Q(1, 2))//1, T))

    def scalar(u, a):
        i = max(axis, key=lambda k: abs(a[k]))
        return u[i]/a[i]

    a, b = signed
    j = abs(b)-1
    # На четырёх поперечных версиях каждой из первых двух сторон.
    v0 = read(a, b)
    P, tau = turn(a, b)
    tail = []
    for r in (0, 1):
        D = []
        rhs = []
        for k in cross:
            key = ("K", r, k)
            D.append((turn(a, b, key)[0]-P)*P.inv()/t)
            rhs.append((read(a, b, key)-v0)/t)
        D = Matrix.vstack(*D)
        assert D.rank() == 4
        tail.append((D.T*D).inv()*D.T*Matrix.vstack(*rhs))
    U1 = edge(O, a)
    m = step(O, a)
    u, v = [I[:, abs(r)-1]*(1 if r > 0 else -1) for r in signed]
    rho = {}
    value = {}
    rho[j] = scalar(2*(v0-tail[0])/h, E0*u)
    value[j] = scalar(2*(tail[0]-tail[1])/h, U1*E(m)*(u+v))
    p = max(axis, key=lambda i: abs(E0.inv()[j, i]))
    approx = (read(a, b, ('y', p))-v0)/(t*E0.inv()[j, p])
    assert norm(approx-tau) <= 4*h*eps

    # Для остальных компонент ни одна из двух версий не является центром.
    items = {}
    for i in axis:
        if i == j:
            continue
        c, d = (i+1) % 4+1, i+1
        base = turn(c, d)[0]
        z = eta*E0.inv().T[:, i]
        c2 = edge(O, c)*I[:, 0]
        diff = [(turn(c, d, ("K", 3, k))[0]-base)/t for k in range(6)]
        cols = [mat*E0[:, i] for mat in diff]
        k = max(range(6), key=lambda k: wedge(cols[k], c2))
        H = cols[k].row_join(c2)
        rhs = -2*(read(c, d, ("K", 3, k))-read(c, d, ("e",))-t*diff[k]*z)/(h*t)
        rho[i], value[i] = (H.T*H).inv()*H.T*rhs
        items[i] = c, d
    assert len(used) == 1+8+1+6
    for i in axis:
        m1 = m if i == j else step(O, items[i][0])
        assert abs(rho[i]-amplitude[i]) < 64*eps
        assert abs(value[i]-amplitude[i]*ell(m1)/ell(O)) < 64*eps

    # Только один добавочный ответ по шкале всей мерки.
    k = max(axis, key=lambda i: abs(rho[i]))
    if k == j:
        got = scalar(2*(read(a, b, ("l",))-v0)/(h*t), U1*E(m)*(u+v))
    else:
        c, d = items[k]
        W = edge(O, c)
        col = W*E(step(O, c))*(I[:, c-1]+I[:, d-1])
        got = scalar(2*(read(c, d, ("l",))-read(c, d, ("e",)))/(h*t)
                     +W[:, 0]*value[k], col)
    assert abs(got-amplitude[k]/ell(O)) <= 128*eps
    # Были затребованы 8 из 20 угловых ответов. Ни одного второго центра.
    assert len(used)+12 == 29
    return j, k


def diagonal_identities():
    from sympy import symbols, expand
    u, v = I[:, 0], -I[:, 3]
    L = symbols("L0:4")
    # Здесь префиксы свободны. Симметрия g не требуется.
    A = [I]+[Matrix(4, 4, symbols(f"D{i}_0:16")) for i in (1, 2, 3, 4)]
    output = (u-A[4]*v)*L[0] + A[1]*(u+v)*L[1] + A[2]*(v-u)*L[2] - A[3]*(u+v)*L[3]
    rhs = (output+(A[4]-I)*v*L[0]-(A[1]-I)*(u+v)*L[1]
           -(A[2]-I)*(v-u)*L[2]+(A[3]-I)*(u+v)*L[3])
    assert expand((rhs.dot(v-u))/2) == L[2]-L[0]
    assert expand((rhs.dot(u+v))/2) == L[1]-L[3]
    # Проверяем нечётный остаток на изменённых осях.
    G = Matrix([[1, 1, 0, 1], [0, 1, 1, -1], [0, 0, 1, 0], [0, 0, 0, 1]])
    assert G.det() == 1
    nonzero = 0
    for i, j in permutations(axis, 2):
        total = zeros(4, 1)
        for a, b in product((-1, 1), repeat=2):
            u, v = a*G[:, i], b*G[:, j]
            d = (u+v)*((sum(u) % 2)-(sum(v) % 2))+(v-u)*(sum(u+v) % 2)
            total += a*b*d
            nonzero += int(d != zeros(4, 1))
        assert total == zeros(4, 1)
    assert nonzero > 0
    print("free prefixes: two exact differences, odd offset nonzero in",
          nonzero, "of 48 terms but zero after each four-sign sum")

    # Граничный пример. Формула счёта в угловой строке не используется.
    for n in (1024, 4096):
        M, T = n**6, n**12*isqrt(n)
        alpha = Q(256, n*isqrt(n))
        assert (M*alpha).is_integer
        control = 2*alpha
        q = Q(16*M, n*isqrt(n))
        assert T*q/(2*n*M**2) == 8*n**4
        assert control == Q(512, n*isqrt(n))
        assert Q(2, isqrt(n)) > Q(9, 8*isqrt(n))
    print("D3 increment boundary: invisible alternating amount at n=1024,4096")


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("checks require assertions")
    coverage()
    limit()
    all_angles()
    witnesses = [((1, 2), (0, -2, 1, 0)), ((-1, 4), (2, 0, -1, 1)),
                 ((3, -2), (1, 2, 3, 0)), ((-2, -1), (0, 0, 0, 0))]
    print("29 readings n=256: target and pivot", [reading(256, *p) for p in witnesses])
    diagonal_identities()
