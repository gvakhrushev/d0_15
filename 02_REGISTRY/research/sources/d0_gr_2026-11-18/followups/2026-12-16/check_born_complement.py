"""Complement of KG1 on a canonical port v. A common letter rotates by m theta."""
from itertools import product

from check_whole_word_cost import Z, P, one, zero, need

labels = (3, 5, 6, 9, 10, 12, 17, 18)
pairs = ((0, 2), (1, 3), (0, 3), (1, 2), (4, 6), (5, 3), (4, 3), (5, 6))


def cycle(support):
    """Both port columns of every control block. SourceI^2 = Z on odd Spin."""
    n = 512
    gray = [j ^ (j >> 1) for j in range(n)]
    tags = 2*n-1   # 9 controls, port, then the affine constant
    blocks = []
    for g, h in zip(gray, gray[1:]+[0]):
        need(tags & n and tags & (n-1) == (n-1) ^ g, "admissible G")
        k = -sum((-1)**bin(g & x).count("1") for x in support)
        edge = g ^ h
        need(k and edge and not edge & (edge-1), "nonzero block and one CX")
        tags ^= (k % 2)*(2*n) ^ edge
        blocks.append((k, edge))
    need(tags == 2*n-1, "H at end of cycle")
    result = []
    for x in range(n):
        # Accumulated operator G^a X^f Z^z (-1)^s. A negative block is Z G^|k| Z.
        a = f = z = s = 0
        for k, edge in blocks:
            if k < 0:
                a, z, s = -a, z ^ 1, s ^ f
            a += abs(k)
            if k < 0:
                a, z, s = -a, z ^ 1, s ^ f
            if x & edge:
                a, f = -a, f ^ 1
        need((a, f, z, s) == (-512*(x in support), 0, 0, 0), "local columns")
        result.append(a)
    return result, (sum(abs(k) for k, _ in blocks), n, 4*sum(k < 0 for k, _ in blocks))


def tables():
    # Plain G^512 preserves the affine tag. No copying or inverse preparation.
    counts, rows = (512, 0, 0), []
    for i, label in enumerate(labels):
        accept = {16*label+x for x in range(16) if (x == 15) ^ (i % 4 >= 2)}
        row, cost = cycle(accept)
        need(cost == (960 if i % 4 >= 2 else 512, 512, 1024), "branch inventory")
        rows.append(row)
        counts = tuple(a+b for a, b in zip(counts, cost))
    need(counts == (6400, 4096, 8192), "fixed word")
    return rows


def multiply(v, w):
    # cos(t)+i sqrt(p) s(t) for even multiples of theta.
    c, s = v
    d, t = w
    return c*d-P[1]*s*t, c*t+s*d


def components(m):
    base = P[3], Z(2)*P[1]   # 2 theta
    c, s = one, zero
    n = abs(256*m)
    while n:
        if n % 2:
            c, s = multiply((c, s), base)
        n //= 2
        if n:
            base = multiply(base, base)
    if m < 0:
        s = zero-s
    need(c*c+P[1]*s*s == one, "rotation")
    return c, s


def miss(m):
    c, s = components(m)
    # R(512 m theta) (sqrt(p), p) = (sqrt(p)(c-p s), p(c+s)).
    a, x = c-P[1]*s, P[1]*(c+s)
    need(P[1]*a*a+x*x == one, "rotated column")
    return x*x


def aligned(m):
    c, s = components(m)
    return c, P[1]*s*s


def stationary():
    # Signed slots, 2 | m. Centre probes at m +/- 2. Compare sin^2 on the
    # rejected block and the exact all-column multiplier at zero.
    need(aligned(0) == (one, zero), "identity on rejected columns")
    k = aligned(1)[1]
    need(Z(937) < Z(1000)*k < Z(938), "accepted effect")
    l = aligned(2)[1]
    need(l == aligned(-2)[1] and Z(232862) < Z(10**6)*l < Z(232863),
         "paired rejection")
    n = 10
    attained = {sum(w) for w in product((-1, 1), repeat=n)}
    need(attained == set(range(-n, n+1, 2)), "same-size schedule")
    h = P[7]*Z(4)
    for m in range(-8, 9, 2):
        v = aligned(m)[1]
        u, w = (aligned(m+j)[1] for j in (2, -2))
        need((u == w) == (m == 0) == (v == zero), "stationary setting")
        delta = P[3]*(one-h)*(u-w)
        need(delta*delta == Z(16)*P[6]*(one-h)*(one-h)*v*(one-v)*l*(one-l),
             "squared secant")
    # Same perturbation on both sides of a field comparison changes its gain.
    x, y = P[7]*Z(6), P[7]*Z(2)
    need(k*x+l*(one-x) - (k*y+l*(one-y)) == (k-l)*(x-y)
         and zero < k-l < k and Z(2)*(k*x+l*(one-x)) < one, "mixed axes")
    candidates = {m: miss(m) for m in range(-9, 10, 2)}
    need(min(candidates, key=candidates.get) == -9, "born optimum")
    print("Aligned centre and probes, changed mixed gain, nine signed slots verified")


def check():
    rows = tables()
    lower = {0: 381966, 1: 368922, -1: 837841, 2: 847646, -2: 26227, -9: 843}
    f = {m: miss(m) for m in lower}
    for m, a in lower.items():
        need(Z(a) < Z(10**6)*f[m] < Z(a+1), "sin²((1+512m) theta)")
    need(f[0] == P[2], "canonical port")
    for w in product(range(2), repeat=7):
        chi = (w[0]-w[1])*(w[2]-w[3]) + (w[4]-w[5])*(w[6]-w[3])
        local = [12*w[i]+3*w[j] for i, j in pairs]
        H = P[7]*Z(4+chi)
        mass = {0: zero, 512: zero}
        for u in range(32):
            hit = sum((u == label)*((w[i] & w[j]) ^ (n % 4 >= 2))
                      for n, (label, (i, j)) in enumerate(zip(labels, pairs)))
            k = 512+sum(row[16*u+x] for row, x in zip(rows, local))
            need(k == 512*(1-hit), "complement exponent")
            mass[k] += P[5+bin(u).count("1")]
        need((mass[0], mass[512]) == (H, one-H), "selector mixture")
        for m, t in f.items():
            q = mass[0]*f[0]+mass[512]*t
            need(q == P[2]*H+t*(one-H) and zero < q < one, "Born mixture")
            need((q < P[2]) == (m in (1, -2, -9)), "sign")
    print("4096 controls, G/CX/SourceI = 6400/4096/8192, millionths =", lower)


if __name__ == "__main__":
    check()
    stationary()
