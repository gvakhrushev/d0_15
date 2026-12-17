"""Exact root saturation on ZC12c, m=2,4. No external packages.

L=3 is the archive part after W and its inverse have cancelled. Every
column carries an implicit identity on Spin. Sparse real arithmetic in
Q[a], a^4=1-a^2, p=a^2. Only the hostile similarity needs a denominator.
"""
from fractions import Fraction as F


def check(ok, label):
    if not ok:
        raise ArithmeticError(label)


Z, I, A, P = [tuple(int(i == j) for j in range(4)) for i in (-1, 0, 1, 2)]
L = 3


def add(*xs):
    return tuple(map(sum, zip(*xs)))


def scale(k, x):
    return tuple(k*c for c in x)


def mul(x, y):
    terms = [0]*7
    for i, u in enumerate(x):
        for j, v in enumerate(y):
            terms[i+j] += u*v
    for k in (6, 5, 4):
        terms[k-4] += terms[k]
        terms[k-2] -= terms[k]
    return tuple(terms[:4])


H = mul(P, mul(P, P))
H2 = mul(H, H)
SECOND = add(scale(2, H2), scale(-1, I))


def combine(*terms):
    out = {}
    for c, v in terms:
        for i, x in v.items():
            out[i] = add(out.get(i, Z), mul(c, x))
    return {i: x for i, x in out.items() if x != Z}


def inner(x, y):
    return add(Z, *(mul(v, y[i]) for i, v in x.items() if i in y))


def adjoint(t):
    out = [{} for _ in t]
    for i, col in enumerate(t):
        for j, value in col.items():
            out[j][i] = value
    return out


def orbit(t, n, x):
    values = [x]
    for _ in range(n):
        x = combine(*((v, t[i]) for i, v in x.items()))
        values.append(x)
    return values


def clock(m):
    # Actual two oriented rotations and parity-preserving wiring.
    def idx(l, j, b):
        return (l*m+j)*2+b

    t = [{} for _ in range(2*m*L)]
    for i, col in enumerate(t):
        l, r = divmod(i, 2*m)
        j, b = divmod(r, 2)
        for d in ((b,) if l == 2 else (0, 1)):
            if l == 2:
                target, entry, k = idx(0, (j+1) % m, d), I, 0
            else:
                sign = -1 if l == 1 and j else 1
                target = idx(l+1, j, d)
                entry = A if b == d else scale(sign*(d-b), P)
                k = 1+(b != d)
            gross2 = k+2+(b ^ (l == 1))+2+(d ^ (l == 0))
            check(gross2 > 0 and gross2 % 2 == 0, "ZC7 gross")
            check(mul(entry, entry) == (I, P, mul(P, P))[k], "ZC7 weight")
            col[target] = entry
    return t


def saturation(t, n):
    # n=L*m; A0=T^n. Verify the identity with A0* computed independently.
    x = {0: I}
    path = orbit(t, 2*n, x)
    y, z = path[n], path[2*n]
    back = orbit(adjoint(t), n, x)[-1]
    residual = combine((I, y), (I, back), (scale(-2, H), x))
    rec = combine((I, z), (scale(-2, H), y), (I, x))
    slack = [inner(residual, residual), add(I, scale(-1, inner(y, y))),
             add(I, scale(-1, inner(back, back)))]
    lhs = scale(2, add(I, inner(x, z), scale(-4, mul(H, inner(x, y))),
                       scale(2, H2)))
    check(lhs == add(*slack), "two-return identity")
    return [p.get(0, Z) for p in path], slack, rec, path


def monitored(t, n):
    """Absolute first hits. Delete only the component just recorded."""
    x, first = {0: I}, []
    for _ in range(2*n):
        x = orbit(t, 1, x)[-1]
        first.append(x.pop(0, Z))
    return first


def verify_defect(t, n):
    x = {0: I}
    y = orbit(t, n, x)[-1]
    z = orbit(adjoint(t), n, x)[-1]
    c = y.pop(0, Z)
    check(z.pop(0, Z) == c, "adjoint on root")
    s = add(I, scale(-1, mul(c, c)))
    k = inner(z, y)
    eps = add(mul(s, s), scale(-1, mul(k, k)))
    for u, v in ((y, z), (z, y)):
        uu, vv = inner(u, u), inner(v, v)
        loss = add(s, scale(-1, uu))
        slack = add(mul(uu, vv), scale(-1, mul(k, k)))
        check(eps == add(mul(s, loss),
                         mul(uu, add(s, scale(-1, vv))), slack),
              "loss on both families plus Gram determinant")
    return k, eps


def verify(m):
    t, n = clock(m), L*m
    moments, slack, rec, path = saturation(t, n)
    check(moments == [{0: I, n: H, 2*n: SECOND}.get(k, Z)
                      for k in range(2*n+1)], "including off-phase returns")
    check(slack == [Z]*3 and not rec, "saturation and recurrence")
    for i in range(2*n):
        for j in range(2*n):
            check(inner(path[i], path[j]) == moments[abs(i-j)], "orbit Gram")
    check(I != H and I != scale(-1, H), "Gram blocks invertible")

    first = monitored(t, n)
    gap = add(I, scale(-1, H2))
    check(first == [{n: H, 2*n: scale(-1, gap)}.get(k, Z)
                    for k in range(1, 2*n+1)], "absolute first returns")
    check(verify_defect(t, n) == (first[-1], Z), "two-hit saturation")
    check(add(scale(2*n, I), scale(-n, H2), scale(-2*n, mul(gap, gap))) ==
          scale(n, mul(H2, add(scale(3, I), scale(-2, H2)))), "JL11 gap")
    # Phase of the final return can be reversed by flipping the column
    # of the nonroot partner one step after the root layer.
    flip = [dict(col) for col in t]
    flip[1] = {j: scale(-1, x) for j, x in flip[1].items()}
    changed = monitored(flip, n)
    check(first[:-1] == changed[:-1] and first[-1] == scale(-1, changed[-1]),
          "equal first-hit laws do not fix the signed return")
    check(verify_defect(flip, n) == (changed[-1], Z), "both saturate")
    # One missing direction: PTP is contractive, and the whole first
    # moment list survives. The second seam crossing detects the loss.
    compressed = [{j: v for j, v in col.items() if 1 not in (i, j)}
                  for i, col in enumerate(t)]
    c, s, r, _ = saturation(compressed, n)
    gap = add(I, scale(-1, H2))
    check(verify_defect(compressed, n) == (Z, mul(gap, gap)), "loss without second hit")
    check(c[:-1] == moments[:-1] and c[-1] == H2 != SECOND, "one-moment fake")
    check(s == [Z, gap, gap] and r == {0: gap}, "strict compression defect")

    # D fixes the root, multiplies parity one by 2. DTD^-1 has the
    # same returns for all k but its forward norm excess cancels two
    # positive terms. The recurrence alone cannot certify isometry.
    fake = [{j: scale(F(1+j%2, 1+i%2), v) for j, v in col.items()}
            for i, col in enumerate(t)]
    c, s, r, orbit_fake = saturation(fake, n)
    check(c == moments and not r, "similarity preserves two moments")
    check(s == [scale(k, gap) for k in (F(9, 4), -3, F(3, 4))], "not contractive")
    check(inner(orbit_fake[n], orbit_fake[n]) != I, "orbit Gram changed")

    # Two equally enlarged contractions: an unseen copy of the L-cycle,
    # or L zero columns. Same returns; traces of the Lth powers differ.
    d = len(t)
    dark = t+[{d+(i+1) % L: I} for i in range(L)]
    lost = t+[{} for _ in range(L)]
    for ext in (dark, lost):
        c, s, r, trail = saturation(ext, n)
        check(c == moments and s == slack and not r and trail == path, "dark sector")
    def trace_l(u):
        return add(*(orbit(u, L, {j: I})[-1].get(j, Z) for j in range(len(u))))
    check(trace_l(dark) == add(trace_l(lost), scale(L, I)), "hidden trace difference")
    print("m =", m, "root saturation and Gram dimension", 2*n,
          "per Spin; compression, similarity and hidden-cycle controls verified")


if __name__ == "__main__":
    check(add(P, mul(P, P)) == I and mul(A, A) == P, "Golden ring")
    for m in (2, 4):
        verify(m)
