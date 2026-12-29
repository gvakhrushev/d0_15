"""B44. Same nonzero raw counts, same first meter, two different G/T on one metric."""
from fractions import Fraction as Q
from functools import lru_cache
from itertools import product
from math import isqrt

import sympy as sp

from check_anti import GEN, I, MARKERS, NINE, PERM, R, WORDS, reverse, keys, move, old, root, verdict


a = Q(1, 8)
eta = sp.diag(1, -1, -1, -1)


def first_derivatives():
    # K variation X: f(base)=f(edge)-ah*p0, delta tau=-eps*h*sqrt(f)*X*p.
    data = [[[0, 0, 0] for _ in GEN] for _ in R]
    for i, s, j, t in WORDS:
        J = I[:, j]*I[:, i].T-I[:, i]*I[:, j].T
        pos = sp.zeros(4, 1)
        for k, eps in ((i, s), (j, t), (i, -s), (j, -t)):
            p = pos+eps*I[:, k]/2
            for l, X in enumerate(GEN):
                T = s*t*eps*(J*X*eta).trace()
                z = data[k][l]
                z[0] += T
                z[1] -= p[0]*T
                z[2] += 2*s*t*eps*(J*X*p)[0]
            pos += eps*I[:, k]
    for k, row in enumerate(data):
        for l, (c, v, w) in enumerate(row):
            assert c == v+w == 0
            assert abs(v) == (16 if k == l+1 else 0)
    print("meter 1: 24 link derivatives zero, 3 nontrivial angular/shift cancellations")


def square(vertical, alpha, beta, gamma):
    # Plane (i,j). Corners A,B,C,D in positive order. The two j edges
    # have signs beta,gamma at A,B. j is always spatial.
    e0, e1 = sp.eye(2)[:, 0], sp.eye(2)[:, 1]
    Id = sp.eye(2)
    J = e1*e0.T-e0*e1.T
    H = sp.diag(1 if vertical else -1, -1)
    X = sp.Matrix([[0, 1], [1 if vertical else -1, 0]])
    d, f, g, u = sp.symbols("d f g u")
    if not vertical:
        g, u = f, d
    A = alpha*Id
    B, C = sp.diag(1, beta), sp.diag(1, gamma)
    # Four oriented factors, then four different cyclic starts.
    link = [A, C, A, B]
    v = [e0, e1, -e0, -e1]
    F, weight = [f, g, g, f], [d, u, u, d]
    angles = [0]*4
    for start in range(4):
        T = Id
        tau = sp.zeros(2, 1)
        for step in range(4):
            k = (start+step)%4
            tau += T*(F[k]*Id+F[(k+1)%4]*link[k])*v[k]/2
            T = T*link[k]
        assert T == sp.diag(1, beta*gamma)
        assert tau == -T*tau  # reverse loop at the same start
        for probe in range(4):
            W = Id
            for step in range(4):
                k = (start+step)%4
                M = link[k]
                if k == probe:
                    M = X*M if k < 2 else -M*X
                W = W*M
            # Changing cyclic start does not change the oriented area sign.
            angles[probe] += weight[start]*(J*W*H).trace()
    assert not any(sp.expand(t) for t in angles)


def second_derivatives():
    for beta, gamma in ((1, -1), (-1, 1), (-1, -1)):
        square(True, 1, beta, gamma)
        for alpha in (1, -1):
            square(False, alpha, beta, gamma)
    print("meter 2: all local square types, four starts and four varied edges, same reversed shifts")


def D(x, i):
    if i == 0 or (x[0]+x[i]+x[(i+1)%3+1])%3 == 0:
        return I
    T = I.copy()
    T[i, i] = T[i%3+1, i%3+1] = -1
    return T


def U(x):
    return PERM**(sum(x)%3)


def storage():
    for x in product(range(3), repeat=4):
        k = tuple(4*z for z in x)
        assert U(k) == U(x)
        for i in R:
            T = I
            for r in R:
                T = T*D(move(k, i, r), i)
            assert T == D(x, i)
            if i:
                j = i%3+1
                assert D(x, i) == D(move(x, j, 1), i)
                assert (D(x, j)[j, j], D(move(x, j, 1), j)[j, j]) != (1, 1)
                assert (D(x, j)[j, j], D(move(x, i, 1), j)[j, j]) != (1, 1)
                assert (D(x, j)[j, j], D(move(x, 0, 1), j)[j, j]) != (1, 1)
                assert (D(x, i)*D(x, i)) == I
    x = (0, 0, 0, 0)
    T = I
    col = I[:, 1]
    acc = sp.zeros(4, 1)
    for r in R:
        d = D(move(x, 1, r), 1)
        acc += T*(I+d)*col/8
        T = T*d
    assert col-acc == col/2
    print("all phases: linear storage, affine shortfall / h = r1/2 at zero")


@lru_cache(None)
def cayley(values):
    T = sp.Matrix(4, 4, values)
    assert T**3 == I and (I+T).det() == 4
    return tuple(keys([T]))


def sample(n, p, center):
    # p=2s, so ell2=f^(p/2). The raw input uses half-edge coordinates.
    m = n**6
    @lru_cache(None)
    def read(raw):
        x = tuple(q+b//2 for q, b in zip(center, raw))
        f = 1+a*Q(x[0], n)
        E = root(f, m)*U(x)
        ks = []
        for sector in (0, 1):
            for i in R:
                T = U(x)*(D(x, i) if sector else I)*U(move(x, i, 1)).T
                ks.extend(t*m for t in cayley(tuple(T)))
        letters = list(map(int, E))+ks+[root(1/f, m), root(f**p, m), -root(4*a*a/f**3, m)]+7*[0]
        assert len(letters) == 74 and max(map(abs, letters)) < 8*m-1
        return tuple(letters)
    return read


def compare(n, center):
    m, t = n**6, n**12*isqrt(n)
    cap = 16*192*3*(16*t)**3*(n//16)**4
    issued = []
    cols = []
    for p in (-1, 2):
        read = sample(n, p, center)
        db = {}
        received = old.issued_differences(n, read, MARKERS, widths=(m, t), separate=True, delivery=db)
        rows = [[tuple(block) for block in pair] for pair in received]
        assert len(rows) == 74 and all(len(pair) == 2 for pair in rows)
        assert all(abs(sum(b)) <= cap for pair in rows for b in pair)
        assert all(b[1] == 0 for pair in rows[64:] for b in pair)
        assert any(b[1] for pair in rows for b in pair)
        issued.append(rows)
        cols.append({key: sp.Matrix(val)/int(val[-1,-1]) for key, val in db.items()})
    assert issued[0] == issued[1]
    assert all(cols[0][k] == cols[1][k] for k in cols[0] if k[0] == 0)
    assert all(cols[0][k] != cols[1][k] for k in cols[0] if k[0] == 1)
    print(f"n={n}, center={center}: 148 equal by sector, all pass, nonzero counts. Open 01 differs")


def continuum():
    # Ricci from all Christoffel symbols, one nonconstant coordinate.
    t, s = sp.symbols("t s", real=True)
    f = 1+sp.Rational(a)*t
    g, gi = f*eta, eta/f

    def d(i, expr):
        return sp.diff(expr, t) if i == 0 else 0

    @lru_cache(None)
    def gamma(k, i, j):
        return sum(gi[k, l]*(d(i, g[l, j])+d(j, g[i, l])-d(l, g[i, j])) for l in R)/2

    def ric(i, j):
        u = sum(d(k, gamma(k, i, j))-d(j, gamma(k, k, i)) for k in R)
        v = sum(gamma(k, k, l)*gamma(l, i, j)-gamma(k, j, l)*gamma(l, k, i)
                for k, l in product(R, repeat=2))
        return sp.cancel(u+v)

    Ric = sp.Matrix(4, 4, ric)
    assert (Ric-sp.diag(3*a*a/(2*f**2), 0, 0, 0)).applyfunc(sp.cancel) == sp.zeros(4)
    phis = -sp.log(f)/2, s*sp.log(f)
    P = sp.zeros(4)
    for phi in phis:
        assert sp.cancel(d(0, f*d(0, phi))) == 0
        v = sp.Matrix([d(i, phi) for i in R])
        P += v*v.T
    G = Ric-g*(gi*Ric).trace()/2
    T = 3*(P-g*(gi*P).trace()/2)
    gain = 2/(1+4*s*s)
    assert (G-gain*T).applyfunc(sp.cancel) == sp.zeros(4)
    assert all(v > 0 for v in G.subs(t, 0).diagonal())
    assert [gain.subs(s, v) for v in (Q(-1, 2), 1, 0)] == [1, Q(2, 5), 2]
    print("Both scalar equations, all 16 G=kappa*T, kappa=2/(1+4*s^2). Cases 1, 2/5, 2")


def open_tests(n):
    # Both powers p=2s. Recover the actual delivered columns on the 27 phase types.
    m = n**6
    center = (0,)*4
    selected = (0, -1, 3, -1), (2, -1, 3, -1)
    assert all(w in NINE for w in selected)
    signed_words = [w for w in WORDS if w < reverse(w)]
    assert len(signed_words) == 24
    assert len({min(w, reverse(w)) for w in NINE}) == 9
    signatures = []
    for p in (-1, 2):
        read = sample(n, p, center)

        @lru_cache(None)
        def endpoint(z):
            b = read((2*z, 0, 0, 0))
            # U is a permutation. Recover the actual product of both rounded widths.
            return sp.Rational(max(b[:16])*b[65], m*m)

        def evaluate(x, word):
            i, a1, j, a2 = word
            T = I
            for axis, eps in ((i, a1), (j, a2)):
                # Transposes of the diagonal D are identical to D.
                T = T*D(x if eps > 0 else move(x, axis, -1), axis)
                x = move(x, axis, eps)
            return T, T*(endpoint(x[0])/endpoint(0))

        @lru_cache(None)
        def reader(y):
            return verdict(n, sp.Matrix(y), k=6)

        bits = []
        for phase in product(range(3), repeat=3):
            x = (0, *phase)
            for w in signed_words:
                T, M = evaluate(x, w)
                L, P = evaluate(x, reverse(w))
                for i in R:
                    answer = reader(tuple((M+P-2*I)[:, i]))
                    assert answer == ([] if T[i, i] == L[i, i] == 1 else [i ^ 1])
                    bits.append(bool(answer))
        signatures.append(bits)

        def response(w):
            return (evaluate(center, w)[1]+evaluate(center, reverse(w))[1]-2*I)[:, 1]
        c = response(selected[0])-response(selected[1])
        assert c == (endpoint(1)-endpoint(-1))*I[:, 1]/endpoint(0)
        assert verdict(n, c, verify=True, k=1) == ([] if p == -1 else [0])
        assert abs(n*c[1]-a*(1+p)) < sp.Rational(1, n)
    assert signatures[0] == signatures[1] and 0 < sum(bits) < len(bits)
    print(f"n={n}, 27 phases, 96 individual bits equal. Refusals {sum(bits)}/{len(bits)}")
    print("Difference S(-0,-3)-S(-2,-3) on r1: pass versus refusal at y0 in both signs, k=1")


if __name__ == '__main__':
    continuum()
    first_derivatives()
    second_derivatives()
    storage()
    compare(64, (2, 1, 3, -1))
    compare(4096, (0, 0, 0, 0))
    open_tests(4096)
