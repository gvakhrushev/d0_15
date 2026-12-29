"""Д22. Независимая сверка петель, угловой строки и прав после сдвига."""
from functools import lru_cache
from itertools import combinations, permutations, product
from math import prod

import sympy as s

AX = range(4)
E = s.eye(4)
ETA = s.diag(1, -1, -1, -1)
ZERO = (0, 0, 0, 0)
UNIT = tuple(tuple(E[:, i]) for i in AX)
SIGNS = (-1, 1)


def plus(*args):
    return tuple(map(sum, zip(*args)))


def scale(b, x):
    return tuple(b*u for u in x)


def skew(a, b):
    return E[:, a]*E[:, b].T - E[:, b]*E[:, a].T


def word_sum(seq):
    return plus(ZERO, *(UNIT[i] for i in seq))


def frame(columns):
    return s.Matrix.hstack(*(s.Matrix(v) for v in columns))


@lru_cache(None)
def theta(x):
    a, b, c, d = x
    return s.Matrix([[5+a, d+2*b, a-b, c],
                     [0, 3+b, c+1, a+c],
                     [0, 0, 2+c, b-d],
                     [0, 0, 0, 1+d]])


@lru_cache(None)
def ell(x):
    return s.Integer(3)+sum(x)


@lru_cache(None)
def rotation(x, i):
    r = 1+(i+sum(x)) % 3
    v = skew(0, r)*ETA + (1+x[1])*skew(r, r % 3+1)*ETA
    R = (7*E-v).inv()*(7*E+v)
    assert R.T*ETA*R == ETA
    return R


@lru_cache(None)
def move(x, seq):
    R = E
    for i in seq:
        R = R*rotation(x, i)
        x = plus(x, UNIT[i])
    return R


def block(x, seq):
    # Непосредственное аффинное ребро (Ск21) с новым столбцом.
    v = word_sum(seq)
    y = plus(x, v)
    R = move(x, seq)
    G = s.eye(5)
    G[:4, :4] = R * (ell(y)/ell(x))
    G[:4, 4] = (theta(x)+R*theta(y))*s.Matrix(v)/(2*ell(x))
    return G


def path_change():
    words = bases = nonzero = bad_old = 0
    for a, b in permutations(AX, 2):
        for t in AX:
            c = next(i for i in AX if i not in (a, b, t))
            p = UNIT[t]
            U = move(ZERO, (t,))
            F = move(p, (a, b))*move(p, (b, a)).inv()
            for tail in [()] + [(i,) for i in AX]:
                seq = ((a, b, c)+tail, (b, a, c)+tail)
                w = word_sum((t,)+seq[0])
                old = word_sum((t, a, b)+tail)
                if all(old[i] % 2 == 0 for i in AX if i != t):
                    bad_old += 1
                missing = next(i for i in AX if i != t and w[i] == 1)
                A = list(UNIT)
                A[missing] = w
                for other in AX:
                    if other in (t, missing):
                        continue
                    for inc in (ZERO, w, p):
                        B = A[:]
                        B[other] = plus(B[other], inc)
                        assert frame(B).det() == 1
                        bases += 1
                straight = [block(ZERO, (t,)+q)*block(w, (t,)) for q in seq]
                crossed = [block(ZERO, (t,))*block(p, q+(t,)) for q in seq]
                D = s.zeros(4, 1)
                for i, j in product(range(2), repeat=2):
                    # Оба полных возврата. Измеряем только сдвиги.
                    H = straight[i]*crossed[j].inv()
                    K = crossed[j]*straight[i].inv()
                    assert H*K == s.eye(5)
                    D += (1 if i != j else -1)*(H[:4, 4]-K[:4, 4])
                r = s.Matrix(word_sum(seq[0]))
                rhs = U*(F+F.inv()-2*E)*((U.inv()*theta(ZERO)-theta(p))*r
                                              -2*theta(p)*s.Matrix(p))
                assert 2*ell(ZERO)*D == rhs
                words += 1
                nonzero += int(D != s.zeros(4, 1))
    assert words == 240 and bad_old == 24 and nonzero
    print(f"(1): {words} хвостов, {nonzero} ненулевых, {bases} достроек с det=1.")
    print(f"Без поправки у {bad_old} пар все миноры чётные.")


def angular():
    # G с двумя световыми осями. u и Y не предполагаются медленными.
    B = s.Matrix([[1, 1, 1, 0], [1, -1, 2, 1], [0, 0, 1, 2], [0, 0, 0, -1]])
    G = B.T*ETA*B
    assert G[0, 0] == G[1, 1] == 0 and G.det() < 0
    H = G.inv()
    x = sum(((3*i+j+1)*skew(i, j) for i, j in combinations(AX, 2)), s.zeros(4))
    X = x*G
    assert X.T*G+G*X == s.zeros(4)

    @lru_cache(None)
    def u(x):
        return (8+sum((i+1)*(a*a+abs(a)) for i, a in enumerate(x)))**2

    @lru_cache(None)
    def Y(x):
        b = sum((i+3)*a for i, a in enumerate(x))
        return s.Matrix([b**2+2*x[0]-x[1], b**3+5, x[1]*x[3]-b, b+7*x[2]])

    total = 0
    for i, j in permutations(AX, 2):
        for n in range(1, 7):
            for extra in [None]+[d for d in AX if d not in (i, j)]:
                cols = list(UNIT)
                cols[j] = plus(UNIT[j], scale(n, UNIT[i]))
                if extra is not None:
                    cols[extra] = plus(UNIT[extra], UNIT[i])
                dual = frame(cols).inv()
                r, R = cols[i], dual[i, :]
                left = right = 0
                for k in AX:
                    if k == i:
                        continue
                    v, V = cols[k], dual[k, :]
                    curvature = (V*x*R.T)[0]

                    def cost(a, z):
                        val = X*s.Matrix(a)
                        return ((R*val)[0]*(V*Y(z))[0]-(V*val)[0]*(R*Y(z))[0])

                    # Поляризуем четыре стороны по одной положительной букве.
                    # На каждой паре знаков два возможных положения ребра в квадрате.
                    for sign, t, opposite in product(SIGNS, SIGNS, (0, 1)):
                        z = plus(scale((1-sign)//2, r), scale(-opposite*t, v))
                        nu = sign*(1-2*opposite)
                        mid = tuple(s.Rational(1, 2)*a-b for a, b in zip(r, z))
                        # Два порядка, коэффициент 16/32. Вместе дают единицу.
                        left += sign*t*nu*(-2*curvature*u(z)-cost(mid, z))
                    # Отдельно — предполагаемая формула (8) со сдвигами.
                    for end, direction in product((0, 1), SIGNS):
                        z = plus(scale(end, r), scale(direction, v))
                        right += -2*direction*u(z)*curvature
                        right -= s.Rational(direction*(1-2*end), 2)*cost(r, z)
                        right += cost(v, z)
                assert left == right and left != 0
                total += 1
    print(f"(8): {total} точных угловых строк на форме с двумя световыми осями.")


def corner():
    # Плюсовые направления, их дополнения и ранг выделения Ω.
    bases = sums = 0
    for q in product((0, 1), repeat=4):
        if not any(q):
            continue
        minus = [i for i in AX if q[i]]
        for a, b in ([(i, None) for i in AX if not q[i]] + list(combinations(minus, 2))):
            cols = list(UNIT)
            target = b if b is not None else minus[0]
            if b is not None:
                cols[a] = plus(cols[a], cols[b])
            for i in AX:
                if i != a and q[i] == 0:
                    cols[i] = plus(cols[i], UNIT[target])
            rows = []
            for d in [None]+[i for i in AX if i != a]:
                sub = cols[:]
                if d is not None:
                    sub[d] = plus(sub[d], cols[a])
                mat = frame(sub)
                assert mat.det() == 1
                assert all(sum(sub[i][j]*q[j] for j in AX) % 2 == int(i != a) for i in AX)
                rows.append(mat.inv()[a, :])
                bases += 1
            assert s.Matrix.vstack(*rows).rank() == 4
            sums += 1
    # При любой длине m суммируем сдвиги, не степени константы.
    for m in range(2, 65):
        assert sum((-1)**l for l in range(m)) == m % 2
    print(f"Чётность: {bases} базисов на 15 углах, наборов двойственных строк ранга 4 — {sums}.")


def y_jet():
    """Непосредственная первая вариация блока (8) в (-1,-1,-1,-1)."""
    theta0 = s.Matrix([[1, 1, 1, 0], [1, -1, 2, 1], [0, 0, 1, 2], [0, 0, 0, -1]])
    G = theta0.T*ETA*theta0
    generators = [skew(i, j)*G for i, j in combinations(AX, 2)]

    def row_jet(i, cols, X):
        # Вектор на входе jet: 4 независимые амплитуды ξ_l Y по блокам.
        dual = frame(cols).inv()
        R, r = dual[i, :], s.Matrix(UNIT[i])
        jet = s.zeros(4)
        for j in AX:
            if i == j:
                continue
            v, V = s.Matrix(cols[j]), dual[j, :]
            chi = (-1)**sum(v)
            A = (R*X*r)[0]*V-(V*X*r)[0]*R
            B = (R*X*v)[0]*V-(V*X*v)[0]*R
            jet -= 2*chi*(v*A+r*B)
        return jet

    ranks = []
    for i in AX:
        stacked = []
        for j in AX:
            if j == i:
                continue
            for d in [None]+[k for k in AX if k not in (i,j)]:
                base = list(UNIT)
                if d is not None:
                    base[d] = plus(base[d], UNIT[i])
                dual = frame(base).inv()
                for X in generators:
                    jets = []
                    for n in range(1, 5):
                        cols = base[:]
                        cols[j] = plus(UNIT[j], scale(n, UNIT[i]))
                        jets.append(row_jet(i, cols, X))
                    delta = jets[0]-jets[1]-jets[2]+jets[3]
                    R, r, V = dual[i, :], s.Matrix(UNIT[i]), dual[j, :]
                    A = (R*X*r)[0]*V-(V*X*r)[0]*R
                    assert delta == 16*r*A
                    stacked.append(A)
        ranks.append(s.Matrix.vstack(*stacked).rank())
    assert ranks == [4]*4
    print(f"Отрицательная чётность: ранги по осям {ranks}, полный ранг {sum(ranks)}.")

    def response(i, cols, q):
        dual = frame(cols).inv()
        R = dual[i, :]
        weights = [(-1)**sum(c*b for c,b in zip(v,q)) for v in cols]
        op = []
        for X in generators:
            row = s.zeros(1, 4)
            for j in AX:
                v, V = s.Matrix(cols[j]), dual[j, :]
                row += 2*weights[j]*(1+weights[i])*((R*X*v)[0]*V-(V*X*v)[0]*R)
            op.append(row)
        return s.Matrix.vstack(*op)

    for q in product((0,1), repeat=4):
        if not any(q) or all(q):
            block = s.Matrix.vstack(*(response(i, UNIT, q) for i in AX))
            assert block.rank() == (0 if all(q) else 4)
            continue
        i, d = q.index(0), q.index(1)
        base = list(UNIT)
        for k in AX:
            if k != i and not q[k]:
                base[k] = plus(base[k], UNIT[d])
        other = base[:]
        other[d] = plus(other[d], UNIT[i])
        assert s.Matrix.vstack(response(i, base, q), response(i, other, q)).rank() == 4
    print("Сохранённые углы: при 15 знаках ранг Y равен 4, при четырёх минусах 0.")


def composite():
    # Чистая смена рамки с полюсом в Кэли на составном направлении.
    J = skew(1, 2)
    K = 2*J
    S = (E-J).inv()*(E+J)
    assert S.T*ETA*S == ETA and (E+S*S).det() == 0
    assert (E+S).det() != 0 and (E+S.inv()).det() != 0
    for a, b in combinations(AX, 2):
        X = skew(a, b)*ETA
        for A, C in ((S, E), (E, S)):
            dK = (E-K/2)*A.inv()*X*A*(E+K/2)
            assert dK.T*ETA+ETA*dK == s.zeros(4)
            dR = (E-K/2).inv()*dK*(E-K/2).inv()
            assert A*dR*C == X*A*S*C
    print("Составное ребро: det(I+S²)=0. Все 6 левых проб реализуются при обоих порядках.")


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Требуется режим Python с проверками assert")
    path_change()
    angular()
    corner()
    composite()
    y_jet()
