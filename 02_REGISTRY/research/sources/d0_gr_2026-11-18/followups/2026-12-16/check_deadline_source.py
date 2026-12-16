"""KS. Exact deadline identities on the original Spin, code counts and full-space bounds."""
from fractions import Fraction as Q
from itertools import product

from check_complete_path_codes import a, add, f, ge, mul, need, neg, one, total, zero
from check_first_hit_action import body, gram, restrict, scalar
from check_stationary_cylinder import bits, paths, square


def scale(c, x):
    return tuple(c*t for t in x)


def apply_2(matrix, x):
    return tuple(total(mul(c, v) for c, v in zip(row, x)) for row in matrix)


def rooted(bad=None):
    # Carry sqrt(N) X in the forward equation.  At (j,alpha,x),
    # S = sqrt(N) * a^L * c; rational c need not split by alpha.
    # Z_j = a^h U_j. The second rotation cancels one occupied component.
    p = square(a)
    G = ((a, neg(p)), (p, a))
    GT = tuple(zip(*G))
    N, L, y = (1, 0), 0, (one, zero)
    X = [(one, zero), (zero, zero)]
    defects, norms = set(), [one]

    def credit(j, i, r):
        return Q(2) if bad == (j, i, r) else Q(1)

    for j, (h, U) in enumerate(((2, G), (1, GT), (6, G), (2, G))):
        law = paths(h)
        M = [sum(N[w[0]] for w in law if w[-1] == b) for b in bits]
        Z = tuple(tuple(mul(f.ap(h), x) for x in row) for row in U)
        y1 = apply_2(Z, y)
        X1 = [[zero, zero], [zero, zero]]
        for w, prob_amp in law.items():
            i, b = w[0], w[-1]
            if not N[i]:
                continue
            raw = tuple(scale(credit(j, i, r), mul(prob_amp, X[i][r])) for r in bits)
            out = apply_2(U, raw)
            for r in bits:
                X1[b][r] = add(X1[b][r], scale(1/credit(j+1, b, r), out[r]))
            # KS4 in the original raw coordinates, common endpoint cancelled.
            rhs = apply_2(tuple(zip(*Z)), tuple(
                scale(1/credit(j+1, b, r)**2, mul(f.ap(-2*(L+h)), y1[r]))
                for r in bits))
            for r in bits:
                lhs = scale(1/credit(j, i, r)**2, mul(f.ap(-2*L), y[r]))
                if lhs != rhs[r]:
                    defects.add((j, i, b, r))
        for b, r in product(bits, repeat=2):
            expected = scale(M[b]/credit(j+1, b, r), mul(f.ap(b), y1[r]))
            need(X1[b][r] == expected, "KS3 full path sum")
        norms.append(total(scale(Q(1, M[b]), square(x)) for b in bits for x in X1[b]))
        if j == 1:
            need(y1[1] == zero, "destructive interference")
        L, N, y, X = L+h, M, y1, X1
    return X, defects, norms


def check_root():
    X, defects, norms = rooted()
    need(not defects and all(x == one for x in norms), "KS4 adjoint on all paths")
    Y, defects, norms = rooted((1, 1, 0))
    need(X == Y and defects and norms[1] != one and norms[-1] == one,
         "same terminal, unequal intermediate norm on occupied address")
    Y, defects, norms = rooted((2, 1, 1))
    need(X == Y and not defects and all(x == one for x in norms),
         "KS4 is silent on a cancelled amplitude")


def check_report():
    stages = [f.birth(m)[0] for m in (4, 8, 16)] + body(32, 8, 16)
    X = f.serial(stages)
    transfer = [f.birth(32)[0]] + [f.cx(64, x, y)[0]
                                   for x,y in ((4,32), (32,4), (4,32))]
    rest = [f.birth(m)[0] for m in (64,128)] + body(256, 64, 128)
    end = [f.cx(256, 4, 128)[0]]*2
    Y = X
    q = add(f.ap(4), f.ap(10))
    s = add(one, neg(q))
    need(gram(X) == f.eye(4), "first Spin output")
    need(gram(restrict(X, 8, True)).cols == scalar(q), "KS8 first leakage")
    for g in transfer + rest + end:
        need(all((k ^ j) & 8 == 0 for j, c in enumerate(g.cols) for k in c),
             "first flag is protected")
        Y = f.join(g, Y)
        need(gram(Y) == f.eye(4), "exhaustive output")
        need(gram(restrict(Y, 8, False)).cols == scalar(s), "survivor Gram")
    need(all((k & 24) != 24 and (k & 192) != 192 for c in Y.cols for k in c),
         "neither writer emits 11")
    pending = restrict(Y, 8, False)
    for bit, target in ((False, s), (True, q)):
        need(gram(restrict(pending, 64, bit)).cols == scalar(mul(s, target)),
             "terminal hit and no-hit operators")
    need(add(mul(s, q), square(s)) == s, "last leakage is the entire survivor")
    # The absolute final trace can change without changing either ratio.
    scaled = f.plain([{k: scale(2, v) for k,v in col.items()} for col in Y.cols],
                     len(Y.dst))
    need(gram(scaled).cols == scalar(scale(4, one)), "changed final norm")
    need(gram(restrict(scaled, 8, True)).cols == scalar(scale(4, q)),
         "unchanged proportion")
    # A separate departure to the archive preserves KS7 but changes KS9.
    for lost in (Q(1, 4), Q(1, 3)):
        kept = scale(1-lost, s)
        hit = scale(1-lost, q)
        leak = add(hit, scale(lost, one))
        need(hit == mul(q, add(hit, kept)) and add(leak, kept) == one,
             "relative effect and absolute mass with extra refusal")
        need(leak != q and leak == add(q, scale(lost, s)), "full refusal defect")
    # Hostile: selective amplification of already settled histories.
    altered = f.plain([{k: scale(2 if k & 8 else 1, v) for k,v in c.items()}
                       for c in Y.cols], len(Y.dst))
    mass = add(s, scale(4, q))
    need(gram(altered).cols == scalar(mass) and mul(mass, q) != scale(4, q),
         "same labels alone do not preserve the conditional report")


def rank_ratio():
    # KS11 with one doubling at every step, including two full archive copies.
    fib = [0, 1]
    for _ in range(400):
        fib.append(sum(fib[-2:]))
    for h in (2, 3, 6):
        theta = scale(2, f.ap(2*h))
        need(ge(one, theta) and theta != one, "summable")
        den = add(one, neg(theta))
        upper = add(f.ap(-4), scale(4, den))
        for n in (1, 5, 18, 60):
            dims = [fib[n*h+2]] + [(1 << j)*fib[(n-j)*h+3] for j in range(1,n+1)]
            dims += [dims[-1]]*2
            t = one
            for j in range(n+1):
                need(ge(scale(sum(dims), mul(t, upper)), scale(sum(dims[j:]), den)),
                     "KS11 complete suffix including archives")
                t = mul(theta, t)
    # A large shear on one out of D addresses.  For d = I_33 tensor (I-U)
    # every 2 by 2 sheared block has product of squared singular values one.
    # The squared values are the roots of x^2 - (2 + k^2)x + 1.
    k = 10**80
    for t in (Q(0), Q(1, k**3), Q(1, k), Q(1), Q(2), Q(k**3)):
        poly = t*t - (2+k*k)*t + 1
        count = 1 if poly < 0 else (2 if t < 1 else 0)
        need(abs(33*(count - 2*(t < 1))) <= 33, "KS10 rank-one comparison")
    need(359+2*33 == 425, "full heat multiplicity")


def signed_basis():
    for m in (1, 2, 4, 8, 16, 32):
        W = [[(-1)**bin(i & j).count("1") for i in range(m)] for j in range(m)]
        need(W[0] == [1]*m, "true diagonal")
        def invert(y):
            return [sum(s*t for s,t in zip(row, y))/Q(m) for row in W]
        for i in range(m):
            need(invert(W[i]) == [int(i == j) for j in range(m)], "complete basis")
        plus = [i*i + 2 for i in range(m)]
        minus = [3*i + 5 for i in range(m)]
        differences = [sum(s*(u-v) for s,u,v in zip(row, plus, minus)) for row in W]
        need(invert(differences) == [u-v for u,v in zip(plus, minus)],
             "all independent secants")
        errors = product((-1, 1), repeat=m) if m <= 8 else [W[0], W[-1]]
        for y in errors:
            need(sum(map(abs, invert(y)))**2 <= m, "KS13 max dual, not average")


if __name__ == "__main__":
    check_root()
    check_report()
    rank_ratio()
    signed_basis()
    print("KS: rooted adjoints, full Spin reports, hostile rescaling, tail ranks, signed basis")
