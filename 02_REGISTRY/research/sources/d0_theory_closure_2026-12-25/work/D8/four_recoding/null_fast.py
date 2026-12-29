from null_diff import Er, T, U2, sm
from null_eq import S, b, c, d, f, fac, p, r, x, y
from null_mix import Qln, Qwn, lr, qr

n, g, RR, h, L = S.symbols("n g RR h L")
subs = {c: n * L - 1, f: (g - (d / b - n) ** 2 - d / (4 * r * r)) / p**2, T: L * p * p}


def norm(z):
    return fac(z.subs(subs))


def coeff(q):
    num, den = fac(q * x).as_numer_denom()
    assert not den.has(x, y), den
    return [fac(S.Poly(num, x, y).coeff_monomial(x**i * y ** (2 - i)) / den) for i in range(3)]


Qparts = [sm(Qwn), -U2 * sm(Qln), sm(lr) * Er * x, -U2 * sm(qr) * Er * x]
parts = [[norm(q) for q in coeff(v)] for v in Qparts]
qs = [fac(sum(x)) for x in zip(*parts)]
if __name__ == "__main__":
    for i, s0 in enumerate(qs):
        print(i, S.count_ops(s0), s0)
        print("e=.75", fac(s0.subs(r, S.sqrt(3) / 2)))
        print("e gen", fac(s0.subs(L, 8 * r**4 * b / (4 * r * r * d * d - 1))))
