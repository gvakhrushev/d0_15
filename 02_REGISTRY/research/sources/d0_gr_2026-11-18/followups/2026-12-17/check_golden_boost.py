"""Exact golden boost on all four-bit words and separate control of the two readings.

No programmed Lorentz matrix in the pulse simulation. Only G, G inverse,
and XORs. Keep every flag until the single marked matrix element is read.
Unmarked branches are included in the Gram and inverse checks.
"""
from functools import lru_cache
from itertools import product as choices
import sympy as sy
from check_affine_vacuum import wedge, eta
from check_archive_tick import power, minus
from check_tag_selection import (
    A, P, I, Z, D, ID, inner, product, mul, add, scale, check, adjoint, linear,
)

AP = mul(A, P)
ONE = -1   # a separate prepared control bit, held fixed in these columns
PS = power(P, 2)
SQRT5 = add(I, scale(2, P))
SLOTS = (1, 2, 4, 8, 0)
OTHER = (14, 13, 11, 7, 15)


def prod(*args):
    x = I
    for y in args:
        x = mul(x, y)
    return x


def turn(n):
    a, b = I, Z
    p = P if n > 0 else scale(-1, P)
    for _ in range(abs(n)):
        a, b = minus(mul(a, A), mul(b, p)), add(mul(a, p), mul(b, A))
    check(add(mul(a, a), mul(b, b)) == I, "golden powers")
    return a, b


def xor(terms, dest):
    return [("X", k, dest) for k in terms]


def rot(n, dest):
    return [("G", 1 if n > 0 else -1, dest)]*abs(n)


def phase(f, g, bit):
    # f,g are affine Boolean functions of intact data controls.
    return (xor(f, bit)+rot(1, bit)+xor(f+g, bit)+rot(1, bit+1)
            +xor([ONE]+g, bit+1))


def inverse(word):
    return [(key, c if key == "X" else -c, d) for key, c, d in reversed(word)]


def parity_check(word):
    # Propagate the address parity polynomial on the entire circuit,
    # including arbitrary initial values of every flag and of ONE.
    missing = set()
    for key, i, j in word:
        if key == "X":
            check(i != j, "different control and target")
            if j not in missing:
                missing.symmetric_difference_update([i])
        else:
            check(j not in missing, "ZC8 target coefficient one")
    check(missing <= {ONE}, "preserve every working parity coefficient")


def run(word, x):
    for key, k, j in word:
        bit = 1 << j
        if key == "X":
            x = {v ^ (bit if k == ONE or v & (1 << k) else 0): w for v, w in x.items()}
        else:
            y = {}
            for v, w in x.items():
                y[v] = add(y.get(v, Z), mul(A, w))
                y[v ^ bit] = add(y.get(v ^ bit, Z), scale(-k if v & bit else k, mul(P, w)))
            x = {v: w for v, w in y.items() if w != Z}
    return x


def measure(word, count=D):
    parity_check(word)
    cols = [run(word, x) for x in ID[:count]]
    for i, x in enumerate(cols):
        check(run(inverse(word), x) == ID[i], "full inverse including failures")
        for j, y in enumerate(cols):
            check(inner(x, y) == (I if i == j else Z), "full Gram")
    return [{v: a for v, a in col.items() if v < count} for col in cols]


@lru_cache(None)
def common(j, n):
    # b=4 and c=5 are two distinct uses of one setting.
    ops = rot(n, 4)+rot(n, 5)+phase([4], [ONE, 0, j], 6)
    if j > 1:
        ops += phase([4, 5], list(range(1, j)), 8)
    ops += xor([4, 5], 0)+xor([4, 5], j)+rot(-1, 4)+rot(-1, 5)
    mat = measure(ops)
    u, v = turn(n)
    d = minus(mul(u, u), prod(P, v, v))
    m = add(mul(u, u), prod(P, v, v))
    r = scale(2, prod(A, u, v))
    check(minus(mul(m, m), mul(r, r)) == mul(d, d), "Lorentz identity")
    f = prod(P, AP, AP if j > 1 else I)
    for i in range(16):
        x = (i ^ (i >> j)) & 1
        expected = {i: mul(f, m if x else d)}
        if x and r != Z:
            s = (-1)**sum((i >> k) & 1 for k in range(1, j))
            expected[i ^ 1 ^ (1 << j)] = scale(s, mul(f, r))
        check(mat[i] == expected, "exterior lift including scalar and higher sectors")
    if abs(n) == 1:
        check(d == PS and m == prod(SQRT5, d) and r == scale(2*n, d),
              "no external boost parameter")
    return mat


@lru_cache(None)
def correct(n):
    ops = rot(n, 0)
    for j in range(1, 5):
        ops += rot(1, j)+xor([ONE, 0], j)
    ops += rot(-n, 0)
    c = measure(ops, 1)[0][0]
    u, v = turn(n)
    check(c == add(prod(power(P, 4), u, u), prod(PS, v, v)), "four flags")
    d = minus(mul(u, u), prod(P, v, v))
    loss = prod(power(add(I, P), 2), power(v, 4))
    check(mul(c, d) == prod(power(P, 4), minus(I, loss)), "quartic compensation")
    return c, minus(I, loss)


@lru_cache(None)
def sign_gate(j):
    k = j % 3+1
    mat = measure(phase([j], [k], 4))
    for i, x in enumerate(mat):
        check(x == {i: scale(-1 if i & (1 << j) and i & (1 << k) else 1, AP)},
              "joint central sign with one flag pair")
    return mat


def chain(*gates):
    out = ID
    for gate in reversed(gates):
        out = product(gate, out)
    return out


def gamma(i, x):
    bit = 1 << i
    s = (-1)**bin(x & (bit-1)).count("1")
    return x ^ bit, -s if i and x & bit else s


def volume():
    out = []
    for x in range(D):
        v, s = x, 1
        for j in (3, 2, 1, 0):
            v, r = gamma(j, v)
            s *= r
        out.append({v: scale(s, I)})
    check(product(out, out) == linear((scale(-1, I), ID)), "J squared")
    return out


J = volume()


def sector(mat, top):
    if top:
        mat = chain(adjoint(J), mat, J)
    check(all(set(mat[i]) <= set(SLOTS) for i in SLOTS), "closed homogeneous sector")
    return [mat[i] if i in SLOTS else {} for i in range(D)]


def managed(j, n, top):
    # Two arbitrary powers n, two phases, two scalar corrections.
    f, c = correct(n)
    r = sign_gate(j)
    b = common(j, n)
    other = common(j, -n if top else n)
    full = linear((mul(f, f), chain(b, r, other, r)))
    k = 16 if j == 1 else 19
    inactive = prod(power(P, k), c, c)
    check(sector(full, not top) == sector(linear((inactive, ID)), False), "idle ruler")
    target = linear((prod(f, f, AP, AP), chain(b, b)))
    check(sector(full, top) == sector(target, False), "selected ruler")
    if n:
        check(sector(full, top) != sector(full, not top), "nontrivial relative turn")
    return full, k, c


def arms(top, n):
    factors = []
    exponent, control = 0, I
    for conjugate, i in choices((False, True), (1, 2, 3)):
        j = i % 3+1 if conjugate else i
        q, k, rho = managed(j, n, top)
        if conjugate:
            q = chain(common(i, 1), q, common(i, -1))
            k += 9 if i == 1 else 12
        exponent += k
        control = prod(control, rho, rho)
        factors.append(q)
    check(exponent == 141, "constant per ruler")
    out = chain(*factors)
    check(sector(out, not top) == sector(linear((prod(power(P, exponent), control), ID)), False),
          "complete inactive word")
    return out, control


def geometry():
    u = sy.eye(4)
    u[0, 0] = u[1, 1] = sy.sqrt(5)
    u[0, 1] = u[1, 0] = 2
    t = sy.eye(4)[:, [0, 3, 1, 2]]
    lift = wedge(u)
    # Construct the exterior action independently from the four creators.
    for col in range(D):
        for row in range(D):
            if not (col ^ (col >> 1)) & 1:
                expected = int(row == col)
            else:
                expected = sy.sqrt(5)*int(row == col)+2*int(row == col ^ 3)
            check(lift[row, col] == expected, "creator action of golden boost")
    z = sy.symbols("x:10")
    c = sy.zeros(4)
    k = 0
    for i in range(4):
        for j in range(i, 4):
            c[i, j] = c[j, i] = z[k]
            k += 1
    eq, _ = sy.linear_eq_to_matrix(list(u.T*c*u-c)+list(t.T*c*t-c), z)
    check(eq.rank() == 9 and u.T*eta*u == t.T*eta*t == eta, "unique invariant form")
    bases = [sy.eye(4)[:, j] for j in (1, 2, 3)]
    e = sy.eye(4)[:, 0]
    gen = [e*v.T+v*e.T for v in bases]
    tmp = []
    for j, v in enumerate(bases):
        b = sy.eye(4)+(sy.sqrt(5)-1)*(e*e.T+v*v.T)+2*gen[j]
        w = bases[(j+1) % 3]
        other = gen[(j+1) % 3]
        ad = sy.simplify(b*other*b.inv())
        check(ad == sy.sqrt(5)*other+2*(v*w.T-w*v.T), "actual angular derivative")
        tmp.append(ad)
    idx = [(0, 1), (0, 2), (0, 3), (1, 2), (2, 3), (3, 1)]
    a = sy.Matrix([[g[i, j] for g in gen+tmp] for i, j in idx])
    check(abs(a.det()) == 8, "six columns per address")
    check(sy.diag(a, a).rank() == 12 and a.col_join(a).rank() == 6,
          "twelve versus six locked directions")
    check(sy.expand((sy.sqrt(5)+2)*(sy.sqrt(5)-2)) == 1, "inverse roots")
    print("symmetric forms 10 -> 1, raw directions per link 12 vs 6 without the relative sign")


if __name__ == "__main__":
    geometry()
    for j, n in choices((1, 2, 3), (0, -4, 4, -1, 1)):
        check(product(common(j, n), J) == product(J, common(j, n)), "same two frames")
    for n in (0, 4):
        x, s = arms(False, n)
        y, t = arms(True, -n)
        both = product(x, y)
        check(sector(both, False) == sector(linear((prod(power(P, 141), t), x)), False)
              and sector(both, True) == sector(linear((prod(power(P, 141), s), y)), True),
              "both actual angle words")
        if not n:
            z = linear((power(P, 282), ID))
            check(all(sector(both, b) == sector(z, b) for b in (False, True)),
                  "absolute flat attenuation")
    print("PASS exact golden words on sixteen inputs, Gram, inverse, parity, common scalar p^282.")
