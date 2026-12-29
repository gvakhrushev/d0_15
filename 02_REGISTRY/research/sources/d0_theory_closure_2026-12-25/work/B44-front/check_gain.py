"""A4/B3. Коэффициент из двух независимых мерок и проверки на свету."""

import sys
from fractions import Fraction as Q
from functools import lru_cache
from itertools import permutations, product
from math import isqrt
from pathlib import Path

import sympy as s

owner = Path("02_REGISTRY/research/sources/d0_gr_2026-11-18/followups/2026-12-18")
root = next(
    p for p in (*Path(__file__).resolve().parents, Path.cwd())
    if (p / owner / "check_gr_execution.py").is_file()
)
sys.path.insert(0, str(root / owner))
import check_gr_execution as recorder  # noqa: E402

axes = range(4)
eta = s.diag(1, -1, -1, -1)
unit = s.eye(4)
basis = [s.Matrix(m.astype(int).tolist()) for m in recorder.scene.old.bases]
null = s.Matrix([1, 1, 0, 0])
slopes = ((2, 4), (4, 2), (2, -4))


def vector_part(i, w):
    col = unit[:, i]
    return col * w.T - eta * w * col.T * eta


def elimination(markers):
    """Одна мерка. Точный член без производных по всем 48 словесным адресам."""
    z = s.Matrix(s.symbols("b:24 y:4 w:4"))
    B = [sum((z[6*i+k] * gen for k, gen in enumerate(basis)), s.zeros(4))
         for i in axes]
    w, y = z[28:, :], z[24:28, :]
    Z = eta.col_join(y.T)
    total = 0
    F = {(i, j): s.Symbol(f"F{i}{j}") for i in axes for j in axes if i < j}
    for i, j in permutations(axes, 2):
        commutator = B[i] * B[j] - B[j] * B[i]
        # Независимая добавка кривизны на каждой неупорядоченной паре.
        E = unit[:, i] * unit[j, :]
        commutator += F[min(i, j), max(i, j)]*(E-E.T)*eta
        torsion = (B[i] + w[i]*unit)[:, j] - (B[j] + w[j]*unit)[:, i]
        output = commutator.row_join(torsion) * Z
        for a, b in product((-1, 1), repeat=2):
            for column in (i, j):
                pos, sign = markers[(i, a), (j, b), column]
                total += a*b*sign*output[column, pos]
    L = s.expand(total)/32
    assert all(L.diff(x) == s.Rational(1, 2) for x in F.values())
    H = s.hessian(L, tuple(z))
    core, mixed = H[:28, :28], H[:28, 28:]
    assert core.rank() == 28
    lift = -core.inv() * mixed
    assert lift[24:, :] == 4*eta
    for i in axes:
        generated = sum(((lift*w)[6*i+k]*gen for k, gen in enumerate(basis)), s.zeros(4))
        assert generated == vector_part(i, w)
    reduced = H[28:, 28:] + mixed.T*lift
    assert reduced == -3*eta
    print("48 слов на мерку. R/4, rank(B,y)=28, y=4 eta w, гессиан по w равен -3 eta")


def geometry():
    """Счёт Кристоффеля и Риччи при произвольной конформной степени q."""
    u = s.Symbol("u", real=True)
    a, q, c = s.symbols("a q c", real=True)
    f = 1 + a*u
    scale = f**(2*q)
    g, gi = scale * eta, eta / scale

    def d(i, expr):
        return null[i] * expr.diff(u)

    @lru_cache(None)
    def gamma(k, i, j):
        return s.simplify(gi[k, k] * (d(i, g[k, j])+d(j, g[k, i])-d(k, g[i, j])) / 2)

    def ric(i, j):
        return s.factor(sum(
            d(k, gamma(k, i, j)) - d(j, gamma(k, i, k))
            + sum(gamma(k, k, l)*gamma(l, i, j)-gamma(k, j, l)*gamma(l, i, k)
                  for l in axes) for k in axes))

    W = s.Matrix([d(i, c*s.log(f)) for i in axes])
    assert s.simplify(sum(d(i, scale**2*(gi*W)[i]) for i in axes)) == 0
    assert (W.T*gi*W)[0] == 0
    R = s.Matrix([[ric(i, j) for j in axes] for i in axes])
    assert s.simplify(s.trace(gi*R)) == 0
    assert (R-2*q*(q+1)*(a/f)**2*null*null.T).applyfunc(s.simplify).is_zero_matrix
    print("Ric=G=2 q(q+1) (a/f)^2 du^2, оба волновых уравнения выполнены, R=0")


def scaled_power(coef, f, power):
    """Округление модуля coef*f**power к целому, при половине вверх."""
    assert f > 0 and coef >= 0
    power = Q(power)
    b = power.denominator
    raw = coef**b * f**power.numerator
    r = int(s.integer_nthroot(raw.numerator // raw.denominator, b)[0])
    return r + int((2*r+1)**b*raw.denominator <= 2**b*raw.numerator)


def sample(n, q, c, a):
    """Буквы в точках сетки и серединах, сеточные адреса в полушагах."""
    m = n**6
    coeff = [int(s.trace(gen.T*vector_part(i, null))/2) for i in axes for gen in basis]

    for i in axes:
        M = sum((coeff[6*i+j]*gen for j, gen in enumerate(basis)), s.zeros(4))
        assert M == vector_part(i, null)

    @lru_cache(None)
    def at(z):
        f = 1 + a*Q(z, 2*n)
        E = scaled_power(m, f, q)
        data = [E * (i == j) for i, j in product(axes, repeat=2)]
        for b in c:
            k = scaled_power(m*abs(q+b)*a/n, f, -1)
            data.extend(k * (1 if q+b >= 0 else -1) * x for x in coeff)
        data.extend(scaled_power(m, f, b) for b in c)
        for b in c:
            y = (1 if b >= 0 else -1)*scaled_power(4*m*abs(b)*a, f, -1-q)
            data.extend([y, -y, 0, 0])
        assert len(data) == 74 and max(map(abs, data)) < 8*m-1
        return tuple(data)

    return lambda x: at(x[0]+x[1])


def transfers(n, read):
    m = n**6

    @lru_cache(None)
    def edge(a, z, i, b):
        step = b * int(i in (0, 1))
        data = read((z+step, 0))
        k = 16 + 24*a + 6*i
        t = sum((v*data[k+j] for j, v in enumerate(basis)), s.zeros(4))
        rot = (2*m*unit-b*t).inv() * (2*m*unit+b*t)
        x, y = read((z, 0)), read((z+2*step, 0))
        return rot * s.Rational(y[0]*y[64+a], x[0]*x[64+a])

    def word(a, path):
        z, out = 0, unit
        for i, b in path:
            out = out * edge(a, z, i, b)
            z += 2*b*int(i in (0, 1))
        return out

    return word


def probe(n, markers, q, c, a, wanted, weights=(1, 1)):
    read = sample(n, q, c, a)
    m, t = n**6, n**12*isqrt(n)
    den = 32*(2*t)**4 // n**8
    slots = 16 * 192 * 3 * (16*t)**3 * (n//16)**4
    assert Q(slots, den) == Q(9, 8*isqrt(n))
    rows = recorder.issued_differences(n, read, markers, widths=(m, t), separate=True)
    assert len(rows) == 74 and all(len(pair) == 2 for pair in rows)
    assert all(isinstance(v, int) and v % 16 == 0 for pair in rows for lr in pair for v in lr)
    faults, changed = [], []
    discrepancy = (3*sum(b*b for b in c) - 2*q*(q+1))*a*a
    errors = []
    for idx, pair in enumerate(rows):
        for b, (left, right) in zip((-1, 1), pair):
            if abs(left + right) > slots:
                faults.append((idx, b))
            if weights != (1, 1):
                # Изменённый вопрос. Один общий множитель 2/(w0+w15).
                if 2*abs(weights[0]*left + weights[1]*right) > slots*sum(weights):
                    changed.append((idx, b))
            if idx == 0:
                errors.append(abs(Q(b*(left+right), den)-discrepancy))
    assert faults == list(product(wanted, (-1, 1))) and not changed
    assert max(errors)*n*n < 2
    energy = 3*sum(b*b for b in c)
    assert energy > 0
    if weights != (1, 1):
        other = 6*sum(r*b*b for r, b in zip(weights, c))/sum(weights)
        assert other == 2*q*(q+1) and other != energy
    coarse, fine = transfers(n, read), transfers(4*n, sample(4*n, q, c, a))
    peak = 0
    for r, (i, j), b, d in product((0, 1), permutations(axes, 2), (-1, 1), (-1, 1)):
        defect = coarse(r, ((i, b), (j, d))) + coarse(r, ((j, -d), (i, -b))) - 2*unit
        peak = max(peak, *(abs(v) for v in defect))
    storage = 0
    for r, i, b in product((0, 1), axes, (-1, 1)):
        path = ((i, b),)
        storage = max(storage, *(abs(v) for v in coarse(r, path)-fine(r, path*4)))
    assert 0 < peak*n*n < 10 and peak*n*isqrt(n) < 1
    assert storage*n**3 < 1
    extra = "  при весах 7:2 отказов нет" if weights != (1, 1) else ""
    slope = ",".join(map(str, c))
    print(f"n={n} q={q} slopes=({slope}) G/T={2*q*(q+1)/energy} отказы в каждом знаке={wanted}"
          f" D00={discrepancy} +/- 2h^2{extra}")


def identify():
    rows = s.Matrix([[a*a, 2*a*b, b*b] for a, b in slopes])
    L = rows.inv() * s.Matrix([60, 60, 60])
    assert L == s.Matrix([3, 0, 3])
    for i in range(3):
        rival = L + rows.inv()[:, i]
        out = rows*(rival-L)
        assert out == s.eye(3)[:, i]
        assert rival[0] > 0 and rival[0]*rival[2] > rival[1]**2
    print(f"Три световые пробы. det={rows.det()}, L=3I. При удалении любой есть положительный соперник.")


def main():
    markers = recorder.late_marker_table()
    elimination(markers)
    geometry()
    for n in (256, 1024):
        for pair in slopes:
            probe(n, markers, Q(5), tuple(map(Q, pair)), Q(1, 8), [])
        probe(n, markers, Q(4), (Q(2), Q(4)), Q(1, 8), [0, 1, 4, 5], (7, 2))
        probe(n, markers, Q(-1, 2), (Q(1, 6), Q(1, 6)), Q(1), [0, 1, 4, 5])
    identify()
    print("Обе мерки в центре. max |S| < 10h^2 < h^(3/2), ошибка хранения прямых переносов < h^3")


if __name__ == "__main__":
    main()
