"""Exact offset and two branches. Pairs (c,s) stand for c+i sqrt(p) s."""
from check_whole_word_cost import Z, P, p, zero, one, need
from check_born_complement import multiply


def half(x):
    need(x.a % 2 == x.b % 2 == 0, "integral half")
    return Z(x.a//2, x.b//2)


def phase(n):
    # exp(2 i n theta), theta = arcsin(p).
    base = P[3], Z(2)*p
    c, s = one, zero
    for _ in range(abs(n)):
        c, s = multiply((c, s), base)
    return (c, s) if n >= 0 else (c, zero-s)


def bounds(x, lo, scale=10**6):
    need(Z(lo) < Z(scale)*x < Z(lo+1), "strict rational interval")


def check():
    H = Z(4)*P[7]
    w, v = phase(512)
    k = half(one-w)
    a, b = one-H+H*w, H*v
    D = one-Z(4)*k*H*(one-H)
    need(zero < H and Z(4)*H < one and a*a+p*b*b == D, "radius")
    # R=sqrt(D), lambda=(1-R)/2. The radical is bounded by squaring.
    N, r = 10**9, 744541078
    need(Z(r*r) < Z(N*N)*D < Z((r+1)**2), "positive root")
    K = k*(one-Z(2)*H)
    # The continuous lower and upper roots have B=+K/R and -K/R.
    need(zero < K and Z(912641**2)*D < Z(10**12)*K*K < Z(912642**2)*D,
         "lower root gain")

    # Adding a signed slot preserves all reachable sums, with multiplicity.
    counts = {0: 1}
    for _ in range(20):
        after = {}
        for m, count in counts.items():
            for sign in (-1, 1):
                after[m+sign] = after.get(m+sign, 0)+count
        counts = after
    need(set(counts) == set(range(-20, 21, 2)) and sum(counts.values()) == 2**20,
         "signed slots")
    C, S, Q, B = {}, {}, {}, {}
    for m in counts:
        t = phase(1+m)
        u = multiply(t, (w, v))
        C[m], S[m] = multiply(t, (a, b))
        q0, q1 = half(one-t[0]), half(one-u[0])
        Q[m], B[m] = half(one-C[m]), q1-q0
        need(Q[m] == (one-H)*q0+H*q1, "mixture")
        c, s = C[m], S[m]
        need(c*c+p*s*s == D and zero < p*s*s, "radius and nonstationarity")
        need(Z(2)*D*B[m] == Z(2)*K*c+p*v*s, "gain identity")
        # S_real²=4(Q-lambda)(1-lambda-Q). Gap to the nearer branch is
        # S_real²/(2(R+|C|)), with R in (r/N,(r+1)/N).
        need(Z(4)*(Q[m]*(one-Q[m])-k*H*(one-H)) == p*s*s, "gap product")
        abs_c = max(c, zero-c)
        need(zero < Q[m] < one and Z(N)*abs_c < Z(r), "strict interior")
        gap2 = Z(r)-Z(N)*abs_c
        need(gap2*(Z(r)+Z(N)*abs_c) < Z(N*N)*p*s*s <
             (gap2+one)*(Z(r+1)+Z(N)*abs_c), "branch gap bracket")

    centers = range(-18, 19, 2)
    sin4 = phase(2)[1]
    need(zero < sin4, "probe orientation")
    for m in centers:
        delta = Q[m+2]-Q[m-2]
        need(delta == p*S[m]*sin4, "pure setting difference")
        need((P[2]+P[3]*Q[m+2])-(P[2]+P[3]*Q[m-2]) == P[3]*delta,
             "physical readout scale")

    need(all(Q[18] < Q[m] for m in counts if m != 18), "nearest lower root")
    bounds(Q[18], 129406)
    bounds(B[18], 877808)
    bounds(Q[20]-Q[16], 32384)
    need(Z(3353400) < Z(r)-Z(N)*C[18] and Z(r+1)-Z(N)*C[18] < Z(3353600),
         "lower gap")
    # Smallest absolute probe is on the opposite branch with reverse gain.
    need(all(S[-8]*S[-8] < S[m]*S[m] for m in centers if m != -8), "upper trap")
    need(Z(23800) < Z(r)+Z(N)*C[-8] and Z(r+1)+Z(N)*C[-8] < Z(24000),
         "upper gap")
    bounds(Q[-8], 872258)
    bounds(B[-8], -910015)
    bounds(Q[-6]-Q[-10], -2739)
    need(C[-8] < zero and Z(10**6)*p*S[-8]*S[-8] < Z(36), "|S| < .006")
    need(zero < C[0] and B[0] < zero, "lower half alone does not fix gain")
    print("20 slots, d=2. Minimum Q at 18, least absolute probe at -8.")


if __name__ == "__main__":
    check()
