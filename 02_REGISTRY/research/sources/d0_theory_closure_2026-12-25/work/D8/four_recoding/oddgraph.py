from math import gcd


def field(m):
    M = 2**m - 1
    for poly in range(M + 2, 2 * (M + 1), 2):
        x = 1
        v = []
        for k in range(M):
            v.append(x)
            x *= 2
            if x > M:
                x ^= poly
            if x == 1:
                break
        if len(v) == M:
            return poly, v, {w: i for i, w in enumerate(v)}


def candidates(n, d, b):
    poly, pow2, log = field(n)
    M = 2**n - 1

    def g(i):
        x = pow2[i] ^ pow2[-i] ^ b
        return pow2[(d * log[x]) % M] if x else 0

    gv = [g(i) for i in range(M)]
    cycles = [list(range(1, (M + 1) // 2))]
    for j in range(1, M):
        if gcd(j, M) > 1:
            continue
        new = []
        for ls in cycles:
            ks = {}
            for i in ls:
                ks.setdefault(gv[(i * j) % M], []).append(i)
            new.extend(a for a in ks.values() if len(a) > 1)
        if not new:
            break
        cycles = new
    else:
        return poly, cycles
    return poly, []


if __name__ == "__main__":
    for n, d, b in [(8, 5, 0), (8, 3, 0), (8, 3, 1), (12, 3, 1)]:
        G, C = candidates(n, d, b)
        print(n, d, b, G, len(C), C[:5], flush=True)
