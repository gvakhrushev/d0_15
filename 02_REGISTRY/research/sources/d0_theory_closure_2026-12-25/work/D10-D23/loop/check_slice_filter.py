"""Д18. Символ от четырёх сторон и двух концов, частота 1/3 и веса среза."""
from itertools import permutations, product
import sympy as sp

from check_local_price import word


I = range(4)
axes = sp.eye(4)
u = sp.symbols("u0:4", nonzero=True)  # exp(-i k / 2)
c = [(a + 1/a)/2 for a in u]
cosine = [(a**2 + 1/a**2)/2 for a in u]
isin = [(1/a**2 - a**2)/2 for a in u]
ihalf = [(1/a - a)/2 for a in u]


def phase(x):
    return sp.prod(t**int(2*a) for a, t in zip(x, u))


def symbol():
    # Для каждой плоскости собираем коэффициенты U r_j, X_j и X_j G r_l
    # сначала без свёртки с матрицами. Складываем в том числе обе ориентации.
    count = 0
    for i, j in permutations(I, 2):
        a = b = 0
        w = [0]*4
        for s, t in product((-1, 1), repeat=2):
            count += 1
            for axis, sign, mid, ends in word(i, j, s, t):
                if axis != j:
                    continue
                a += s*t*sign*sum(phase(x) for x in ends)/2
                b += s*t*sign*phase(mid)
                for l in I:
                    w[l] -= s*t*sign*phase(mid)*mid[l]
        assert sp.expand(a + 4*isin[i]*c[j]**2) == 0
        assert sp.expand(b + 4*isin[i]*c[j]) == 0
        assert sp.expand(w[i] + 4*cosine[i]*c[j]) == 0
        assert sp.expand(w[j] + 2*isin[i]*ihalf[j]) == 0
        assert all(w[l] == 0 for l in I if l not in (i, j))
    assert count == 48
    print("Fourier coefficients from 48 signed words, both ends of each side: exact.")


def wedge(a, b):
    return a*b.T-b*a.T


def angular(g, z, C, s):
    """Строки до деления. Множители 2 c_j заменены на 2 там, где c_j != 0."""
    x = g*sp.diag(*C)*z
    R = z.dot(s)
    H = sum((C[i]*wedge(axes[:, i], g[:, i]) for i in I), sp.zeros(4))
    total = sp.zeros(4)
    equations = []
    for j in I:
        reg = wedge(axes[:, j], x)-z[j]*H
        end = wedge(z[j]*s - R*axes[:, j], g[:, j])
        if C[j] == -1:
            equations.append(end)
            total += end
        else:
            eq = reg + s[j]*end/(2*(1+C[j]))
            equations.append(eq)
            total += s[j]*eq
    d = (sp.diag(*C)+axes)/2
    assert (2*total-2*wedge(s, g*d*z)+R*H).applyfunc(sp.expand) == sp.zeros(4)
    return equations, (s.dot(d*z)-d.trace()*R).expand()


def main():
    symbol()
    g = sp.zeros(4)
    for i in I:
        for j in range(i, 4):
            g[i, j] = g[j, i] = sp.Symbol(f"g{i}{j}")
    z = sp.Matrix(sp.symbols("z0:4"))
    C = [sp.Integer(-1), sp.Integer(0), sp.Rational(3, 5), sp.Integer(1)]
    s = sp.Matrix([0, 1, -sp.Rational(4, 5), 0])
    angular(g, z, C, s)
    # Особая временная строка нужна даже при sin(k_0) = 0.
    g0 = sp.diag(1, -3, -3, -3)
    eq, _ = angular(g0, axes[:, 0], C, s)
    assert eq[0] != sp.zeros(4)
    print("Weighted identity with a time pole, a zero cosine and a general metric: exact.")
    x, y, w = sp.symbols("x y w")
    t = (3+x+x**2+3*x**3)*(1+y)*(1+w)/32
    assert t.subs({x: 1, y: 1, w: 1}) == 1
    assert len(sp.Poly(t, x, y, w).terms()) == 16
    assert all(sp.expand(t.subs(f, -1)) == 0 for f in (x, y, w))
    C = [sp.Rational(1, 3)]*4
    for signs in product((-1, 1), repeat=4):
        s = sp.Matrix(signs)*sp.sqrt(8)/3
        z = g0.inv()*s
        assert z.dot(s) == 0 and z != sp.zeros(4, 1)
        eq, scalar = angular(g0, z, C, s)
        assert scalar == 0 and all(d == sp.zeros(4) for d in eq)
        test = {a: C[i]+sp.I*s[i] for i, a in enumerate((x, y, w), 1)}
        assert sp.expand(t.subs(test)) == 0
        assert sp.expand(((1+x)*(1+y)*(1+w)/8).subs(test)) != 0
    print("All 16 signs at cos=1/3 survive the equations and the 8-site mean.")
    print("The positive 16-site mean kills that mode and all three spatial poles.")


if __name__ == "__main__":
    main()
