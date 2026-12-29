"""Finite signs for TRACE_RU.md, independent of the limiting argument."""
from functools import lru_cache
from itertools import permutations, product

from sympy import Matrix, Rational as Q, diag, expand, symbols, zeros

N = 4
GRID = list(product(range(N), repeat=3))
ETA = diag(-1, -1, -1, 1)
PERMS = list(permutations(range(3)))


def eps(i, j, k):
    return 1 if (j-i) % 3 == 1 else -1


def shift(x, i, s):
    return tuple((v+s) % N if j == i else v for j, v in enumerate(x))


def diff(f, x, i):
    return (f(shift(x, i, 1))-f(shift(x, i, -1)))/2


def dc(f, x, i, k):
    def avg(y):
        return (2*f(y)+f(shift(y, k, -1))+f(shift(y, k, 1)))/4
    return diff(avg, x, i)


def pair(X, Y):
    return sum(a*b for a, b in zip(X, Y))


def skew(Y):
    return Y-Y.T


@lru_cache(None)
def d(x):
    a, b, c = x
    return Matrix(4, 3, lambda i, j:
                  ((a+i+1)*(b+j+1)**2+(c+2)*(i-j)+3*i*a*c+2*j*b*c) % 13-6)


@lru_cache(None)
def T(x):
    a, b, c = x
    return skew(Matrix(4, 4, lambda i, j:
                       ((b+i+j)**2+(c+a+j)*(i+2)+7*c*a*i+2*b*i*j) % 11))*ETA


@lru_cache(None)
def z(x):
    a, b, c = x
    return Matrix([(a*j+b+2)**2 % 7+(j*c+a*b+2*a*c) % 5 for j in range(3)])


@lru_cache(None)
def minor(x, i):
    ii = [0, 1, 2, 3]
    E = d(x).row_join(zeros(4, 1))
    rows = [k for k in ii if k not in (i, 3)]
    B = zeros(4)
    for j in ii:
        for k in ii[j+1:]:
            cols = [l for l in ii if l not in (j, k)]
            B[j, k] = (-1)**(i+3+j+k)*E.extract(cols, rows).det()
    return skew(B)


def test_grid():
    rot = shiftrot = raw = 0
    y = comm = curl = 0
    for x in GRID:
        for i in range(3):
            B = minor(x, i)
            rot -= pair(diff(lambda r: minor(r, i), x, i), T(x)*ETA)
            shiftrot += pair(B, diff(T, x, i)*ETA)
            # Плоскости i3, знаки и оба порядка. Учитывается su/32,
            # здесь всё умножено на 4 как в (1).
            for s, u in product((-1, 1), repeat=2):
                Q1 = u*(T(shift(x, i, s))-T(x))
                raw += Q(s*u, 8)*pair(B, (Q1-(-Q1))*ETA)
        for i, j, k in PERMS:
            e = eps(i, j, k)
            def vj(r):
                return d(r)[:3, j]

            vk = d(x)[:3, k]
            y += e*z(x).dot(vk.cross(dc(vj, x, i, j)))
            C = dc(lambda r: z(r).cross(vj(r)), x, i, k)
            Dy = z(x).cross(dc(vj, x, i, k))
            comm += e*vk.dot(C-Dy)
            curl += e*vk.dot(Dy)
    assert rot == raw == shiftrot != 0
    assert y == comm+curl and all((y, comm, curl))
    print(f"Passive rotation: 4*raw = 4*moved = {rot}")
    print(f"Spatial reading: {y} = {comm} + ({curl})")


def test_trace():
    g, q1, q2, b1, b2 = symbols("g q1 q2 b1 b2")
    z0 = Matrix([0, b1, b2, 0])
    W = [zeros(4) for _ in range(4)]
    for i, (a, b, c) in enumerate(((g, 0, q2+b2/2), (0, g, -q1-b1/2),
                                    (q2, -q1, g)), start=1):
        W[i][2, 3], W[i][1, 3], W[i][1, 2] = a, -b, c
        W[i] = skew(W[i])
    norm = ((q1+b1/4)**2+(q2+b2/4)**2+3*(b1**2+b2**2)/16)
    trace = 2*(g**2-norm)
    # Квадратичная часть (Ск35) непосредственно из двух порядков
    # матриц внутри каждой петли. Одна мерка, det(e)=1.
    L2 = 0
    eye = diag(1, 1, 1, 1)
    for i, j in permutations(range(4), 2):
        for s, u in product((-1, 1), repeat=2):
            prefix, product2 = zeros(4), zeros(4)
            v = zeros(4, 1)
            for r, sign in ((i, s), (j, u), (i, -s), (j, -u)):
                X = sign*W[r]
                product2 += prefix*ETA*X
                v += sign*(prefix+X/2)*ETA*eye[:, r]
                prefix += X
            T2 = product2+v*z0.T
            L2 += s*u*(T2[i, j]-T2[j, i])/32
    assert expand(2*(L2+L2)-trace) == 0
    print("Two equal measures: 2*(L2_0 + L2_15) = 2*(a-b)")


if __name__ == "__main__":
    test_grid()
    test_trace()
