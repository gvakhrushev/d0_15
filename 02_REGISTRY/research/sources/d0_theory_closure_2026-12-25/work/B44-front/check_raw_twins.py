"""Two different scalar stresses with exactly equal 148 numerical changes."""
from fractions import Fraction as Q
from math import factorial, isqrt

import sympy as sp

from check_anti import GEN, I, MARKERS, NINE, R, ROT, WORDS, keys, old, verdict

eta = sp.diag(1, -1, -1, -1)
E = sp.Matrix([[2, 0, 0, 0], [-1, -2, 0, 0], [1, 0, 0, -2], [1, 0, -2, 0]])
E /= 2
B = E.inv()
G = E.T*eta*E
bad = keys(ROT)
assert B == E and E.det() == 1 and G[0, 0] == Q(1, 4) and G.inv()[0, 0] == 1
assert all(T**4 == T and (I+T).det() == 4 for T in ROT)


def identities(rot):
    """All left-link derivatives group by the one geometric edge varied."""
    A = [sp.zeros(4) for _ in R]
    y = sp.zeros(4, 1)
    W = {}
    lm, lp = sp.symbols("lm lp") if rot == ROT else (1, 1)
    for i, s, j, t in WORDS:
        H = s*t*B.T*(I[:, j]*I[:, i].T-I[:, i]*I[:, j].T)*B
        U, u, z, occurrences = I, sp.zeros(4, 1), 0, []
        for k, a in ((i, s), (j, t), (i, -s), (j, -t)):
            V, q = U*rot[k]**a, z+a*(k == 0)
            occurrences.append((k, a, U if a > 0 else V))
            u += a*((1, lp, lm)[z]*U+(1, lp, lm)[q]*V)*E[:, k]/2
            U, z = V, q
        assert not z and U == sp.diag(*U.diagonal())
        W[i, s, j, t] = (U, u)
        y += H*u
        for k, a, P in occurrences:
            A[k] += a*P.T*U*eta*H*P
    assert all((D*X).trace() == 0 for D in A for X in GEN)
    assert y.expand() == sp.zeros(4, 1)
    if rot == ROT:
        for i, s, j, t in WORDS:
            if i == 0:
                assert W[i, s, j, t] == W[j, t, i, s]
        assert W[0, 1, 1, 1][1] == sp.Matrix([0, 0, lp+Q(1, 2), Q(-1, 2)])
    print("flat" if rot != ROT else "rotated", "16 frame, 24 link, 1 scale, 4 y derivatives vanish")


def floor_exp(m, t):
    """A certified enclosure for this small stencil, |t|<=1."""
    assert abs(t) <= 1
    w = sum((t**k / factorial(k) for k in range(9)), Q(0))
    radius = 3*abs(t)**9 / factorial(9)
    v = ((w-radius)*m)//1
    assert v == ((w+radius)*m)//1
    return v


def reader(n, slope):
    m = n**6
    core = [int(z*m) for z in E]+[0]*24+[v*m for v in bad]+[m]
    def at(x):
        return tuple(core+[floor_exp(m, Q(slope*x[0], 2*n))]+[0]*8)
    return at


def compare(n):
    m, t = n**6, n**12*isqrt(n)
    cap = 16*192*3*(16*t)**3*(n//16)**4
    issued, cols = [], []
    for slope in (0, 1):
        read = reader(n, slope)
        db = {}
        received = old.issued_differences(n, read, MARKERS, widths=(m, t), separate=True, delivery=db)
        rows = [[tuple(block) for block in pair] for pair in received]
        assert len(rows) == 74 and all(len(pair) == 2 for pair in rows)
        assert all(abs(sum(block)) <= cap for pair in rows for block in pair)
        assert all(v == 0 for pair in rows[64:] for block in pair for v in block)
        assert all(block[0] == 0 for pair in rows for block in pair)
        assert any(block[1] for pair in rows for block in pair)
        issued.append(rows)
        cols.append({key: sp.Matrix(val)/int(val[-1,-1]) for key, val in db.items()})
        def u(z):
            return sp.Rational(read((2*z, 0, 0, 0))[65], m)
        def S(w):
            i, a, j, b = w
            T = B*ROT[i]**a*ROT[j]**b*E
            z = a*(i == 0)+b*(j == 0)
            return (u(z)*T+u(-z)*T.inv())/u(0)-2*I
        x, y = (0, -1, 3, -1), (1, -1, 3, 1)
        assert x in NINE and y in NINE
        c = (S(x)-S(y))*I[:, 1]
        assert c == sp.Matrix([0, 0, u(1)-1, 1-u(-1)])
        assert verdict(n, c, verify=True, k=2) == ([] if not slope else [2, 3])
    assert issued[0] == issued[1]
    assert all(cols[0][k] == cols[1][k] for k in cols[0] if k[0] == 0)
    assert all(cols[0][k] != cols[1][k] for k in cols[0] if k[0] == 1)
    print(f"n={n} raw 148 identical by meter, nontrivial, all pass. Open 01 separates")
    print("one list from S(-0,-3)-S(-1,+3): pass versus refusal at y2,y3, k=2")


def affine():
    # For the positive spatial axis 1, ell is constant along the edge.
    T = ROT[1]
    parent = (I+T)*E[:, 1]/2
    kids = sum((T**k for k in R), sp.zeros(4))*parent/4
    assert parent-kids == sp.Matrix([0, -1, 2, -1])/8
    print("linear storage exact for real letters; affine loss / h = (0,-1,2,-1)/8")


if __name__ == '__main__':
    identities([I]*4)
    identities(ROT)
    affine()
    compare(4096)
