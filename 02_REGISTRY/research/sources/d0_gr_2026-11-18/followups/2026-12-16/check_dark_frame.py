"""KR5 positive paths and the coherent terminal zero are checked separately."""
from decimal import Decimal as D, getcontext
from functools import lru_cache
from check_whole_word_cost import Z, p, P, one, zero, need

E, W, R, B, T = (1 << i for i in range(5))
A = [('G', E)]*4
ZE = [('S', E)]*2
BACK = ZE + A + ZE
prefix = [('born', E), ('born', W)]+A
word = (prefix+[('born', i) for i in (R, B, T)]+
        [('CX', (E, R)), ('CX', (E, B))]+ZE+BACK+
        [('G', W), ('CX', (R, T)), ('G', T), ('CX', (R, T))])
N = len(word)
last = ('CX', (B, W))  # only on r=0


def cx(x, gate):
    return x ^ (gate[1] if x & gate[0] else 0)


def label(x):
    if not x & R:
        return 0
    return 1 if not x & T else 2+int(bool(x & B))  # 0,10,11(b=0),11(b=1)


def run(initial, gates):
    # Amplitudes a+b sqrt(p), a,b in Z[p]. Each odd Spin pair sees S^2=-I.
    vec = {initial: (one, zero)}
    for op, i in gates:
        out = {}
        def put(u, s, a, b):
            c, d = out.get((u, s), (zero, zero))
            out[u, s] = c+a, d+b
        for (x, s), (a, b) in vec.items():
            if op == 'S' and x & i:
                sign = Z(1-2*s)
                put(x, 1-s, sign*a, sign*b)
            elif op in ('born', 'G'):
                need(op != 'born' or not x & i, "fresh")
                put(x, s, p*b, a)
                cross = zero-p if x & i else p
                put(x ^ i, s, cross*a, cross*b)
            else:
                put(cx(x, i) if op == 'CX' else x, s, a, b)
        vec = {x: v for x, v in out.items() if v != (zero, zero)}
    return vec


def coherent():
    q = P[2]+P[3]*(Z(45)*p-Z(28))*(Z(45)*p-Z(28))
    need(Z(390351) < Z(10**6)*q < Z(390352), "physical q")
    for spin in (0, 1):
        for e in (0, E):
            need(run((e, spin), A+BACK) == {(e, spin): (one, zero)}, "inverse bank")
        prob = [zero, zero]
        wave = run((0, spin), word)
        after = {(x if x & R else cx(x, last[1]), s): v
                 for (x, s), v in wave.items()}
        need(len(wave) == len(after) and wave != after, "nontrivial final CX on 0")
        for (x, s), (a, b) in after.items():
            need(label(x) < 2 and s == spin and a*b == zero, "11 zero on both inputs")
            prob[label(x)] += a*a+p*b*b
        need(prob == [one-q, q], "coherent readout")
    return q


def edges(i):
    j, x, d = i
    if j > N or (j == N and x & R):
        return []
    op, bit = word[j] if j < N else last
    if op in ('born', 'G'):
        return ([(n, (j+1, x, 1-d)) for n in ((2,) if d else (3, 4))]+
                [(n, (j+1, x ^ bit, d)) for n in (2, 3)])
    y = cx(x, bit) if op == 'CX' else x
    return [(n, (j+1, y, d)) for n in (1, 2)]


# Exact h in the basis (1, sqrt(1-q), sqrt(q)), scaled by tau*p^3.
tau = Z(2)*P[3]
den = tau*P[3]
unit = (den, zero, zero)
end = ((zero, den, zero), (zero, zero, den),
       (one, P[3]-one, P[3]*(tau-one)), (zero, P[3], P[3]*(tau-one)))


@lru_cache(None)
def harmonic(i):
    out = edges(i)
    if not out:
        return end[label(i[1])]
    need(sum((P[n] for n, _ in out), zero) == one, "positive column")
    return tuple(sum((P[n]*harmonic(t)[k] for n, t in out), zero) for k in range(3))


def columns():
    # rho=P_+(r=1|e)=P_+(b=1|e), independently. P_+(t_out=1)=tau.
    need(tau == Z(2)*p*P[2], "tail XOR")
    for rho in (p, P[2]):
        need(rho*(one-rho) == P[3], "copy law")
        masses = one-rho, rho*(one-tau), P[3]*tau, rho*rho*tau
        need(tuple(sum((a*h[k] for a, h in zip(masses, end)), zero)
                   for k in range(3)) == unit, "two column equations")
    # The two dark masses have different ratios. Their determinant is nonzero.
    need(P[3]*tau*tau*(P[2]-P[4]) > zero, "unique solution")
    # h11(1)=sqrt(q)+(sqrt(1-q)-sqrt(q))/tau >= sqrt(q),
    # h11(0)=h11(1)+(1-sqrt(1-q))/den. The first decreases on [p²,1/2].
    # At p² it is < 1 iff sqrt(p) < tau+(1-tau)p.
    top = tau+(one-tau)*p
    # For h11(0), 1-sqrt(p) > (1-p)/2. Also 1-sqrt(1-q)<3/10.
    need(top*top > p and Z(2)*den < one, "h11(1)<1 and h11(0)>1")
    need(Z(2)*P[2] < one and tau < one, "interval")
    need(Z(3) < Z(10)*den*((one+p)*(one+p)*(one+p)-one), "h < phi^3")


getcontext().prec = 50
phi = (1+D(5).sqrt())/2
logphi = phi.ln()


def dec(x):
    return D(x.a)+D(x.b)/phi


@lru_cache(None)
def credit(j, d, alpha):
    a, b = 1, 0
    for _ in range(j):
        a, b = 13*a+8*b, 8*a+5*b
    return D(3*d+6*j)-D((a, b)[alpha]).ln()/logphi


def close(x, y):
    need(abs(x-y) < D('1e-39'), "numeric equality")


def verify(q, report=False):
    @lru_cache(None)
    def h(i):
        a, b, c = map(dec, harmonic(i))
        return (a+b*(1-q).sqrt()+c*q.sqrt())/dec(den)

    @lru_cache(None)
    def shift(i):
        need(h(i) > 0, "positive frame")
        return -2*h(i).ln()/logphi

    layers = {(0, 0, 0): 0}
    best, lengths = {}, {}
    min_credit = min_gross = D(0)
    for j in range(N+2):
        after, tags = {}, {}
        for i, length in layers.items():
            _, x, d = i
            if j <= len(prefix):
                need(harmonic(i) == unit, "unchanged prefix on every column")
            if j == len(prefix):
                need(len(layers) == 4, "both e and w")
            if j == N or (j < N and word[j][0] == 'born'):
                width = sum(op == 'born' for op, _ in word[:j])
                need(d == (width+bin(x).count('1')) % 2, "H")
            # The smaller KR6 credit is always on alpha=0.
            info = credit(j, d, 0)
            min_credit = min(min_credit, info+shift(i))
            out = edges(i)
            if not out:
                code = label(x)
                key = code, d
                lengths[key] = min(lengths.get(key, length), length)
                for alpha in (0, 1):
                    price = length-credit(j, d, alpha)-shift(i)/2
                    best[code] = min(best.get(code, (price, d, alpha)), (price, d, alpha))
                continue
            col = D(0)
            for n, t in out:
                _, y, e = t
                need(tags.setdefault(y, e) == e, "consistent tag")
                after[t] = min(after.get(t, length+n), length+n)
                gross = n+info+(shift(i)+shift(t))/2
                min_gross = min(min_gross, gross)
                new = dec(P[n])*h(t)/h(i)
                close(((info+shift(i)-gross)*logphi).exp(), new)
                need(new > 0, "positive reweighted leaf")
                col += new
                # Delta I = -2 log_phi h. The original KR6 factors cancel
                # on each arrow for each boundary pair alpha,beta.
                ratio = ((shift(t)-shift(i))*logphi/2).exp()
                close(new*ratio, dec(P[n]))
            close(col, D(1))
        layers = after
    need(set(best) == set(range(4)), "positive paths include both dark classes")
    need(best[1][1:] == (1, 1) and all(best[1][0] < best[b][0] for b in (0, 2, 3)),
         "10 wins, type 1, alpha 1")
    need(lengths == {(0, 0): 41, (0, 1): 42, (1, 0): 41, (1, 1): 41,
                     (2, 0): 41, (2, 1): 42, (3, 0): 41, (3, 1): 42}, "KR5 minima")
    # At c=0 neither the new vertex credits nor all gross costs are nonnegative.
    # If free, a common c=6 added to all baseline credits suffices on the interval.
    need(-6 < min_credit < 0 and -6 < min_gross < 0, "absolute-price control")
    if not report:
        return
    print("min I and gross cost at c=0", float(min_credit), float(min_gross))
    print("q", q, "lengths", sorted(lengths.items()))
    print("minima 0,10,11(0),11(1)", [float(best[j][0]) for j in range(4)])


if __name__ == "__main__":
    columns()
    verify(dec(P[2]))
    verify(D("0.5"))
    verify(dec(coherent()), report=True)
