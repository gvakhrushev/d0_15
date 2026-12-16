"""Independent accepted (k) and rejected (m) powers from the canonical port."""
from functools import lru_cache
from check_born_complement import miss, multiply
from check_whole_word_cost import Z, P, p, one, zero, need


N, H = 174, Z(4)*P[7]
TWO, FOUR = Z(2), Z(4)
y = lru_cache(None)(miss)


def sin2_probe():
    c, s = P[3], TWO*p  # exp(2 i theta) = c + i sqrt(p) s
    for _ in range(10):
        c, s = multiply((c, s), (c, s))
    need(c*c+p*s*s == one and s != zero, "nonzero probe")
    return p*s*s  # sin²(2048 theta)


L = sin2_probe()


@lru_cache(None)
def probe(j):
    # The center and both neighbors use exactly N signed copies.
    for r in (j-2, j, j+2):
        signs = [1]*((N+r)//2) + [-1]*((N-r)//2)
        need(len(signs) == N and sum(signs) == r, "signed slots")
    v, delta = y(j), y(j+2)-y(j-2)
    u = v*(one-v)
    need(zero < v < one and delta*delta == FOUR*L*u, "squared centered probe")
    # 4u <= 1 implies 2u <= sqrt(u).
    need(one-FOUR*u == (one-TWO*v)*(one-TWO*v), "square bound")
    return v, u, max(delta, zero-delta)


def compare(k, m, gain_floor, cost_floor):
    y0, u0, d0 = probe(m)
    y1, u1, d1 = probe(k)
    B = y1-y0
    Q = (one-H)*y0 + H*y1
    need(zero < B and FOUR*H < one and TWO*Q < one, "orientation and collar")
    # This identity gives y0 <= 2/3 even without the positive orientation.
    need(TWO-Z(3)*y0 == TWO*(one-TWO*Q)+(one-FOUR*H)*y0+FOUR*H*y1
         and Z(3)*y0 < TWO, "lower branch")
    # B(1-B) <= u0+u1 <= (sqrt(u0)+sqrt(u1))/2. The coefficient
    # 1/2 is sharp on [0,1], e.g. y0=0, y1=1/2.
    need(u0+u1 == B*(one-B)+TWO*y0*(one-y1), "response defect")
    # Cost is the sum of absolute Q differences divided by B.
    # The factor p³ cancels if both differences and gain are in q units.
    d = (one-H)*d0 + H*d1
    target = FOUR*H*B*(one-B)
    need(not d*d < L*target*target, "normalized cost >= 4 H |sin(2048 theta)| (1-B)")
    need(Z(80000)*y0 < one and Z(10000)*(one-y1 if k == 66 else y1) < one,
         "conditional probabilities")
    need(Z(gain_floor) < Z(10**9)*B < Z(gain_floor+1), "gain interval")
    need(Z(cost_floor)*B < Z(10**6)*d < Z(cost_floor+1)*B, "normalized probes")
    print("k,m =", k, m, "floor(1e9 B) =", gain_floor,
          "floor(1e6 normalized cost) =", cost_floor)


if __name__ == "__main__":
    compare(66, -90, 999959392, 6210)
    compare(172, -90, 65463, 106908277)
