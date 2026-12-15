"""KL. One physical conditional sign, separate derivatives and counted heads."""
from fractions import Fraction as Q
from itertools import product
from math import sqrt
from random import Random

from check_complete_path_codes import f, need, one, neg
from check_coherent_copy import transport

WORDS = list(product((0, 1), repeat=4))


def switches():
    d, y, x, tail, n = 4, 8, 16, 32, 64
    born = [f.birth(m)[0] for m in (d, y, x, tail)]
    S, B, D = f.source(n)[0], f.cx(n, x, d)[0], f.cx(n, d, y)[0]
    for s, word in enumerate(([S,S,B,D,D,B,S,S], [S,S,B,S,S,B,D,D])):
        u = f.serial(word)
        need(u.cols == [{k: neg(one) if s and k & x else one}
                        for k in range(n)], "HY2 exact sign, all columns")
        issue, layers = transport(born + word, 0)
        need(issue is None and layers[-1] == layers[len(born)], "KH7")


def slopes(q, mass):
    # The t's are frozen at q. Differentiate the square-root factors.
    def tests(j):
        val, d = 0, [0]*4
        for w, t in zip(WORDS, mass):
            t = t if j is None else (1-2*w[j])*t
            val += t
            for i in range(4):
                d[i] += t*(w[i]-q)/(2*q*(1-q))
        return val, d
    return [tests(j) for j in (None, 0, 1, 2, 3)]


def counts():
    rand = Random(334)
    for q in (Q(3, 8), Q(2, 5), Q(5, 12)):
        for k in range(5):
            need((k-2)*(k-4*q)-(4*q-1)*(2-k) ==
                 (k-1)*(k-2) >= 0, "integer support KL3")
        for _ in range(20):
            m = [rand.randint(1, 1000) for _ in WORDS]
            base, *signed = slopes(q, m)
            v, dv = base
            means = [Q(sum(t*w[i] for t,w in zip(m, WORDS)), v)
                     for i in range(4)]
            for i, (r, dr) in enumerate(signed):
                need(r == v*(1-2*means[i]), "one sign")
                need(2*q*(1-q)*dv[i] == v*(means[i]-q), "KL2 diagonal")
            combined = -sum(sum(d) for _,d in signed)*q*(1-q)
            need(combined == sum(t*(sum(w)-2)*(sum(w)-4*q)
                                  for t,w in zip(m, WORDS)), "KL2 sum")
            need(combined >= v*(4*q-1)*(2-sum(means)), "KL3")
        even = [q**(sum(w)//2)*(1-q)**(2-sum(w)//2)
                * {0: 1, 2: Q(1, 3), 4: 1}.get(sum(w), 0) for w in WORDS]
        (v, d), (r, dr), *_ = slopes(q, even)
        need(v == 1 and not any(d), "KK exact loss")
        need(r == 1-2*q and dr == [-1]+[Q(-1, 3)]*3, "KL6 all four")
        need(dr[0] != sum(dr)/4, "no averaging of independent slots")
        # Mean q with all heads tied. No assumption of exchangeable perturbations.
        for j in range(4):
            x = [Q(int(w == (1,)*4))*q + Q(int(w == (0,)*4))*(1-q)
                 for w in WORDS]
            x[1 << j] += Q(1, 120)
            (v, d), *variants = slopes(q, x)
            need(max(abs(2*q*(1-q)*u/v) for u in d) < Q(1,100), "KL4 centre")
            need(max(-sum(t)/v for r,t in variants) >= Q(11,75), "KL5")
        x = [Q(int(sum(w) == 2))*(i+1) for i,w in enumerate(WORDS)]
        need(all(r*sum(t) >= 0 for r,t in slopes(q, x)), "loss hypothesis needed")


def prices():
    p = (sqrt(5)-1)/2
    a = sqrt(p)
    for q, n in product((p**2, .4, 5/12), (64, 100, 1024)):
        for law in ("KK", "KJ", "RAW"):
            eps = p**8/sqrt(n)
            mass = []
            for w in WORDS:
                k = sum(w)
                if law == "RAW":
                    b = a**(4-k)*p**k
                else:
                    c = 1/3 if k == 2 else 1
                    if k % 2:
                        c = 2.**(-n) if law == "KK" else eps**2
                    if law == "KJ":
                        c += eps*((w==(1,1,0,0))-(w==(0,0,1,1)))
                    b = c/a**k
                mass.append(b*a**k*sqrt(q**k*(1-q)**(4-k)))
            _, (r, dr), *_ = slopes(q, mass)
            need(r > 0 and max(dr) < 0, "common word on the three laws")
            if law == "RAW":
                u, v = sqrt(1-q), p*sqrt(q)
                need(abs(r-a**4*(u-v)*(u+v)**3)<1e-14, "KL7")
            else:
                need(abs(r-(1-2*q)) < 1/24 and
                     max(abs(v+t) for v,t in zip(dr, (1,1/3,1/3,1/3))) < 1/24,
                     "KL6 with small perturbations")


if __name__ == "__main__":
    switches()
    counts()
    prices()
    print("KL: exact switch, integer bound, all four source coefficients, RAW/KK/KJ")
