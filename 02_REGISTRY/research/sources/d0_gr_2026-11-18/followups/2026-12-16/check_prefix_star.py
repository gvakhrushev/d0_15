"""Exact golden prefix doses and finite inversion of the source price."""
from sympy import QQ, sqrt

F = QQ.algebraic_field((sqrt(5)-1)/2)
p, O, I = F.unit, F.zero, F.one
z = I/(2**20)


def need(test, where):
    if not test:
        raise ArithmeticError(where)


def positive(x):
    b, a = ([0, 0]+x.to_list())[-2:]
    a = 2*a-b                        # 2x = a + b sqrt(5)
    return (a >= 0 or 5*b*b > a*a) if b > 0 else a > 0 and a*a > 5*b*b


def angle(M):
    # cos Mθ and (sin Mθ)/sqrt(p), with sin θ=p.
    c, s = p**3, 2*p
    n = 2
    while n < M:
        c, s = c*c-p*s*s, 2*c*s
        n *= 2
    need(n == M and c*c+p*s*s == I, "unit rotation")
    return c, s


M = 1024
c, s = angle(M)
K = p*angle(512)[1]**2
C, L = (p-p**2)*p*s*s, 2*p**2*c*s
need(positive(c*s) and positive(16*p*c*c*s*s-I) and positive(c*c-p*s*s), "angle")
need(positive(C) and positive(L-4*C) and positive(K) and positive(I-K), "dose")
need(positive(1000000*K-937931) and positive(937932-1000000*K), "visibility")
need(positive(4*p*c*c*s*s*10**12-845310**2) and positive(845311**2-4*p*c*c*s*s*10**12), "sine")
u, v = angle(256)
x, y = u, v
for _ in range(3):
    need(positive(p*y*y-x*x) or positive(-x*y), "smaller common multiple excluded")
    x, y = x*u-p*y*v, x*v+y*u
need((x, y) == (c, s), "first common multiple")
need((p*(c+s))**2 == p**2+C+L and (p*(c-s))**2 == p**2+C-L, "SAM")


def invert(mass):
    # T3-shaped fixture q_i=p²+K p^10 (4+u_i), with a known u_0=0.
    u = [F((j+4) % 5-2) for j in range(len(mass))]
    gain = K*p**10
    q0 = p**2+4*gain
    q = [q0+gain*v for v in u]
    base = p*q0+p**2*sum((m*x for m, x in zip(mass, q)), O)
    D = I-z*base
    R = []
    for m, x in zip(mass, q):
        shift, slope = m*C, m*L
        need(positive(16*len(mass)*(slope-shift)-I), "uniform inverse scale")
        def endpoint(sign):
            yes = (p*(c+sign*s))**2
            no = p*(c-sign*p*s)**2
            need(yes+no == I, "both outputs")
            probe = base-m*(p*q0+p**2*x)+m*(no*q0+yes*x)
            need(probe == base+(shift+sign*slope)*(x-q0), "single prefix")
            return I-z*probe
        dm, dp = endpoint(-1), endpoint(1)
        need(positive(dm) and positive(dp), "positive price factors")
        # B±=-r log D±+const, hence exp((B+−B−)/r)=D−/D+.
        T = (dm-dp)/(dm+dp)
        need((I+T)*dp == (I-T)*dm, "tanh half price difference")
        R.append(T/(slope+shift*T))
        need(R[-1]*D == z*(x-q0), "normalized response")
    scale = I+p**2*sum((m*v for m, v in zip(mass, R)), O)
    need(scale*D == I-z*q0, "common denominator")
    need([(I-z*q0)*v/(scale*z*gain) for v in R] == u, "recover every component")


def cost(w):
    return len(w)+w.count("1")


def check():
    leaves = [""]
    for d in range(1, 43):
        depth = max(map(len, leaves))
        need(M % (2 << depth) == 0, "common supported power")
        # Keep all unused suffixes and sum their actual product masses.
        sums = dict.fromkeys(leaves, O)
        for j in range(1 << depth):
            b = format(j, "0%db" % depth) if depth else ""
            w, = [w for w in leaves if b.startswith(w)]
            sums[w] += p**cost(b)
        mass = list(sums.values())
        need(mass == [p**cost(w) for w in leaves] and sum(mass, O) == I, "retained suffixes")
        need(all(positive(d*m-p**2) and positive(I-d*m*p**2) for m in mass), "mass bounds")
        if d in (1, 5, 42):
            invert(mass)
        w = min(leaves, key=lambda x: (cost(x), len(x), x))
        leaves.remove(w)
        leaves += [w+"0", w+"1"]
    need(depth == 7, "42-leaf depth")
    print("d=1..42, common M=1024, exact source inversion at d=1,5,42")


if __name__ == "__main__":
    check()
