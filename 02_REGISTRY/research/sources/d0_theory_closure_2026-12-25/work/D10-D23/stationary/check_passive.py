"""Exact checks for stationary passive projections. Python standard library."""
from fractions import Fraction as F
from itertools import combinations, product


A = range(3)
N = range(4)
PAIRS = list(combinations(N, 2))
IJ = list(product(N, repeat=2))


def mat(f):
    return tuple(tuple(f(i, j) for j in N) for i in N)


def basis(r, a):
    return mat(lambda i, j: int(i == r and j == a))


def add(x, y, c=1):
    return mat(lambda i, j: x[i][j]+c*y[i][j])


def dot(x, y):
    return mat(lambda i, j: sum(x[i][k]*y[k][j] for k in N))


def tr(x):
    return sum(x[i][i] for i in N)


def transpose(x):
    return mat(lambda i, j: x[j][i])


I = mat(lambda i, j: int(i == j))
O = mat(lambda i, j: 0)
G = mat(lambda i, j: I[i][j]*(1 if i == 3 else -1))
SPACE = mat(lambda i, j: I[i][j]*(i < 3))
TIME = basis(3, 3)
SKEW = [add(basis(i, j), basis(j, i), -1) for i, j in PAIRS]


def rank(a):
    a = [list(map(F, row)) for row in a]
    n = 0
    for k in range(len(a[0])):
        pivots = [i for i in range(n, len(a)) if a[i][k]]
        if not pivots:
            continue
        p = pivots[0]
        a[n], a[p] = a[p], a[n]
        for i in range(n+1, len(a)):
            c = a[i][k]/a[n][k]
            if c:
                a[i] = [v-c*w for v, w in zip(a[i], a[n])]
        n += 1
    return n


def e_phi(s, C, X, z):
    L = sum(s[i]*X[j][i][j] for i, j in IJ)
    sz = sum(s[i]*z[i] for i in N)
    phi = sum((C[i]-sum(C))*s[i]*z[i] for i in N)
    e = mat(lambda r, a:
            2*(-I[r][a]*L+s[r]*sum(X[j][a][j] for j in N)
               + sum(s[i]*X[r][i][a] for i in N))
            + s[r]*C[a]*z[a] - I[r][a]*C[r]*sz)
    assert tr(e) == -4*L+phi
    for r in N:
        assert sum(e[r][a]*s[a] for a in N) == s[r]*(phi+(sum(C)-C[r])*sz)
    return e, phi


def boost(X, z, g, C, tangent, s):
    # Mixed block from C2, W_i denotes the edge cosine times X_i.
    answer = []
    for i, m in product(A, repeat=2):
        b = add(basis(m, 3), basis(3, m), -1)
        bg = dot(b, g)
        row = 0
        for j in N:
            row += 2*(dot(bg, X[j])[i][j]-dot(dot(X[j], g), b)[i][j])
            row += (2*C[j]-1)*(bg[i][j]*z[j]-bg[j][j]*z[i])
            row -= F(tangent[i], 2)*s[j]*(bg[i][i]*z[j]-bg[j][i]*z[i])
        answer.append(row)
    y3 = sum(dot(X[i], g)[i][3] - (2*C[i]-1)*dot(X[3], g)[i][i]
             for i in N)
    return answer + [y3]


def principal(X, z):
    e, phi = e_phi(I[0], (1,)*4, X, z)
    return ([e[i][j] for i, j in IJ]+[phi]
            + boost(X, z, G, (1,)*4, (0,)*4, I[0]))


def field(t):
    # t = (p,q1,q2,z1,z2, six longitudinal entries)
    p, q1, q2, y1, y2 = t[:5]
    z = (0, y1, y2, 0)
    assert y1 % 2 == y2 % 2 == 0
    a, b = q1+y1//2, q2+y2//2

    def sub(x, y, w):
        return ((0, 0, 0, 0), (0, 0, w, -y), (0, -w, 0, x), (0, y, -x, 0))

    X0 = mat(lambda i, j: sum(d*M[i][j] for d, M in zip(t[5:], SKEW)))
    return [X0, sub(p, 0, b), sub(0, p, -a), sub(q2, -q1, p)], z


def quadratic(X, z, D):
    V = [dot(x, D) for x in X]
    return (sum((V[i][i][k]*X[j][k][j]-V[j][i][k]*X[i][k][j])
                for i, j in IJ for k in N)
            + sum(V[i][i][j]*z[j] for i, j in IJ))


def full_row(X, z, H):
    # Independent computation of the full variation on a constant square.
    def l(a):
        return add(add(dot(H, a), dot(a, dot(dot(G, transpose(H)), G))),
                   a, -tr(H))

    def comm(a, b):
        return add(dot(a, b), dot(b, a), -1)

    w = [dot(x, G) for x in X]
    v = [l(x) for x in w]
    shift = [add(v[i], comm(w[i], H)) for i in N]
    ans = sum((shift[i][i][j]-shift[j][i][i])*z[j] for i, j in IJ)
    for i, j in PAIRS:
        curv = add(add(comm(v[i], w[j]), comm(w[i], v[j])),
                   l(comm(w[i], w[j])), -1)
        ans += curv[i][j]*G[j][j]-curv[j][i]*G[i][i]
    return ans


def variation_D(H):
    return add(add(dot(transpose(H), G), dot(G, H)), G, -tr(H))


def defect_tensor(t):
    # Coefficient of the full variation and the trace-reversed Ricci defect.
    gamma, q1, q2, y1, y2 = t[:5]
    p, z = (gamma, 0, 0), (0, y1, y2)
    v = (0, q1+F(y1, 4), q2+F(y2, 4))
    M = [[2*v[i]*v[j]+F(3, 8)*z[i]*z[j] for j in A] for i in A]
    R = sum(M[i][i] for i in A)
    w = [p[(i+1) % 3]*v[(i+2) % 3]-p[(i+2) % 3]*v[(i+1) % 3] for i in A]

    def tensor(i, j):
        if i == 3 and j == 3:
            return R-6*gamma**2
        if i == 3:
            return -4*w[j]
        if j == 3:
            return 4*w[i]
        return (2*gamma**2+R)*I[i][j]-4*p[i]*p[j]-2*M[i][j]

    def ric(i, j):
        if i == 3 and j == 3:
            return -2*gamma**2
        if 3 in (i, j):
            return 2*w[min(i, j)]
        return M[i][j]+2*p[i]*p[j]-2*gamma**2*I[i][j]

    answer = mat(tensor)
    einstein = mat(lambda i, j: F(answer[i][j], 2)*G[j][j])
    assert add(einstein, G, -F(tr(dot(einstein, G)), 2)) == mat(ric)
    return answer


def low():
    columns = []
    for m, B in product(N, SKEW):
        columns.append(principal([B if i == m else O for i in N], (0,)*4))
    for v in I:
        columns.append(principal([O]*4, v))
    assert rank(list(zip(*columns))) == 20
    directions = [tuple(2*int(i == j) for j in range(11)) for i in range(11)]
    fields = [field(t) for m, t in enumerate(directions) if m < 5 or PAIRS[m-5][1] < 3]
    assert all(not any(principal(*f)) for f in fields)
    assert rank([[x[i][j] for x in X for i, j in PAIRS] + list(z)
                 for X, z in fields]) == 8
    print("principal   rank=20  kernel=8  longitudinal=3  passive=5")
    tests = directions + [tuple(x+y for x, y in zip(a, b))
                          for a, b in combinations(directions, 2)]
    for t in tests:
        X, z = field(t)
        p, q1, q2, y1, y2 = t[:5]
        R = 2*(q1*q1+q2*q2)+q1*y1+q2*y2+F(y1*y1+y2*y2, 2)
        assert quadratic(X, z, variation_D(SPACE)) == 2*p*p+R
        assert quadratic(X, z, variation_D(TIME)) == -6*p*p+R
        tensor = defect_tensor(t)
        bare, _ = field(t[:5]+(0,)*6)
        for i, j in IJ:
            H = basis(i, j)
            D = variation_D(H)
            q = quadratic(X, z, D)
            assert q == tensor[i][j]
            assert q == quadratic(bare, z, D)
            assert q == full_row(X, z, H)
    print("quadratic   66 polarizations x 16 entries  spatial=2p^2+R  time=-6p^2+R")
    plane = defect_tensor((0, 0, 0, -2, 0))
    assert plane == mat(lambda i, j: 2*I[i][j]*(1-2*(i == 1)))
    print("tensor      all Ricci components  plane trace / 2 = 2")


def rows():
    # The identities hold polynomially. Test every coefficient at a generic
    # rational phase with nonzero shift and a nonorthogonal spatial frame.
    tan = (F(1, 2), F(-2, 3), F(3, 5), F(0))
    C = tuple(1/(1+t*t) for t in tan)
    s = tuple(2*t*c for t, c in zip(tan, C))
    e = ((1, -2, 3, 0), (0, 2, 1, 0), (0, 0, 1, 0), (2, 1, -3, 4))
    g = dot(dot(transpose(e), G), e)
    for m, B in product(N, SKEW):
        X = [B if i == m else O for i in N]
        e_phi(s, C, X, (0,)*4)
    for v in I:
        e_phi(s, C, [O]*4, v)
    Bcols = []
    for x in range(10):
        X = [O]*4
        if x < 9:
            m, r = divmod(x, 3)
            X[m] = add(basis(r, 3), basis(3, r), -1)
        Bcols.append(boost(X, I[3] if x == 9 else (0,)*4, g, C, tan, s))
    assert rank(list(zip(*Bcols))) == 10
    print("shifted     e and scalar contractions=28  boosts + passive y rank=10")
    # Every failing root has a pi coordinate. A child can have pi only
    # where its parent had zero. No other coordinate can become zero.
    states = set(product("0Px", repeat=3)) - {("0",)*3}
    for depth in range(4):
        failed = {k for k in states if "P" in k}
        if not failed:
            break
        states = {u for k in failed for u in product(
            *("0P" if c == "0" else "x" for c in k))}
    assert depth == 3 and not failed
    print("aliases     nonzero root  maximum refinement depth=3")
    checked = 0
    # Nonzero corners after a single refinement. Discard the boost
    # equations with vanishing cosine. W on such an edge is itself zero.
    for corner in product((0, 1), repeat=3):
        if not any(corner):
            continue
        for parity in product((0, 1), repeat=3):
            good = [i for i in A if corner[i] or not parity[i]]
            assert good
            # tan(k_i/2) for the good edges. Other rows are discarded.
            t = tuple((1-2*parity[i])*corner[i] for i in A)+(0,)
            sine = t
            cosine2 = tuple(F(1, 2) if corner[i] else 1-parity[i] for i in A)+(1,)
            assert any(sine)
            cols = []
            for i, m in product(good, A):
                X = [O]*4
                X[i] = add(basis(m, 3), basis(3, m), -1)
                cols.append(boost(X, (0,)*4, g, cosine2, t, sine))
            cols.append(boost([O]*4, I[3], g, cosine2, t, sine))
            rows_kept = [r for r in range(10) if r == 9 or r//3 in good]
            system = [[col[r] for col in cols] for r in rows_kept]
            # With just this subset of rows one cannot recover every boost.
            # The blind columns are U_i^m with edge i good but m not good.
            active = list(product(good, A))
            for n, (_, m) in enumerate(active):
                assert any(row[n] for row in system) == (m in good)
            assert rank([row[:-1] for row in system]) == len(good)**2
            assert rank(system) == len(good)**2 + 1
            checked += 1
    assert checked == 56
    print("passive     7 corners x 8 children  z3 at depth=1  ranks=2,5,10")


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("run without -O")
    rows()
    low()
