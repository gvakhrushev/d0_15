"""C1. Вторая вариация от контуров, в базисе столбцов E.

Генератор на ребре в этом базисе имеет вид Xg, X кососимметрична.
Угловые частоты кодируются формальными w_r = exp(i k_r/2).
У монома две буквы в местах p,q, показатель фазы равен 2(q-p).
"""
from collections import defaultdict
from itertools import combinations, permutations, product
import sympy as sp

A, B, D, w, v = sp.symbols('A B D w v')
G = sp.Matrix([[A, B], [B, D]])
g = sp.diag(-G, 1, -1)
axes = range(4)
planes = list(combinations(axes, 2))
o = (0, 0, 0, 0)
a = lambda i, j: 4*i+j
phi = 16
b = lambda r, i, j: 17+6*r+planes.index((i, j))
z = lambda i: 41+i
scalar = [0, 1, 4, 5, 10, 15, phi, b(0, 0, 1), b(1, 0, 1),
          b(2, 0, 2), b(2, 1, 2), b(3, 0, 3), b(3, 1, 3), z(0), z(1)]
basis = sp.diag(*([1]*9+[-1, -1]+[1]*4))


def vector(t):
    return [a(i, t) for i in (0, 1)] + [a(t, i) for i in (0, 1)] + [
        b(r, i, t) for r in (0, 1) for i in (0, 1)] + [b(5-t, 2, 3), z(t), b(t, 0, 1)]


tensor = [a(2, 3), a(3, 2), b(0, 2, 3), b(1, 2, 3),
          b(2, 0, 3), b(2, 1, 3), b(3, 0, 2), b(3, 1, 2)]


def hessian(metric=g):
    """Ск35, без общего det E. Нет ни обратных метрик, ни обращения символа."""
    sums = defaultdict(int)

    def pair(i, p, j, q, value):
        # Коэффициент удвоен, чтобы полусуммы и середины остались целыми.
        if value:
            u0, u1 = q[0]-p[0], q[1]-p[1]
            sums[i, j, u0, u1] += value
            sums[j, i, -u0, -u1] += value

    for r, t in permutations(axes, 2):
        for s, u in product((-1, 1), repeat=2):
            p = o
            previous = []
            for d, sign in ((r, s), (t, u), (r, -s), (t, -u)):
                mid = tuple(p[i]+sign*(d == i) for i in axes)
                q = tuple(2*m-x for x, m in zip(p, mid))
                # Индексы строки и столбца X, номер буквы, знак.
                entries = [(i, j, b(d, min(i, j), max(i, j)), sign if i < j else -sign)
                           for i, j in permutations(axes, 2)]
                for l, n, weight in ((r, t, s*u), (t, r, -s*u)):
                    # Нулевой перенос начала по контуру равен нулю.
                    # Первая вариация переноса, умноженная на z в начале.
                    for pt, side in ((p, -1), (q, 1)):
                        pair(a(l, d), pt, z(n), o, weight*sign)
                        pair(phi, pt, z(n), o, -weight*side*mid[l])
                    for i, j, key, coef in entries:
                        c = weight*coef
                        if i == l:
                            pair(key, mid, z(n), o, -c*sum(metric[j, m]*mid[m] for m in axes))
                        # det(1+a)(1+a)^(-1) X (1+a)^(-t)
                        if (i, j) == (l, n):
                            for m in axes:
                                pair(a(m, m), o, key, mid, 2*c)
                        if j == n:
                            pair(a(l, i), o, key, mid, -2*c)
                        if i == l:
                            pair(a(n, j), o, key, mid, -2*c)
                        # Упорядоченное произведение X_early g X_late.
                        # XgX на одном ребре симметрично и выпадает.
                        if j == n:
                            for row, col, prev, eps, pt in previous:
                                if row == l:
                                    pair(prev, pt, key, mid, 2*c*eps*metric[col, i])
                previous.extend(item+(mid,) for item in entries)
                p = q
            assert p == o
    h = sp.zeros(45)
    for (i, j, x, y), val in sums.items():
        if val:
            h[i, j] += sp.Rational(1, 64)*val*w**x*v**y
    return h.applyfunc(sp.expand)


def block(h, ids):
    return h.extract(ids, ids)


def scalar_equations():
    """Сверяем скомпонованные уравнения, в порядке a,h,φ,K,x₂,x₃,z."""
    sn = sp.Matrix([(t**2-t**-2)/2 for t in (w, v)])  # i sin k
    co = sp.diag(*[(t**2+t**-2)/2 for t in (w, v)])
    c, d = [(t+1/t)/2 for t in (w, v)]
    m, n = [(t-1/t)/2 for t in (w, v)]
    F = G*sp.Matrix([[0, d], [-c, 0]])/2
    L = G*sp.Matrix([[-m*sn[1], 2*d*co[0, 0]], [-2*c*co[1, 1], n*sn[0]]])/8
    f = sp.diag(2+d**2, 2+c**2)*sn
    xx = sp.symbols('x:15')
    a0, a1, a2, a3, h2, h3, p = xx[:7]
    lnk, u, t, y = (sp.Matrix(xx[i:i+2]) for i in (7, 9, 11, 13))
    diff = t-u
    R = sp.Matrix([[a0, a1], [a2, a3]])
    rot = sp.Matrix([[0, 1], [-1, 0]])
    s1 = sp.Matrix([sn[1], -sn[0]])
    curl = rot*R*s1
    ripple = rot*R*sp.diag(c**2, d**2)*s1
    flux = sn[0]*d*lnk[1]-sn[1]*c*lnk[0]
    eq = list(-rot.T*(diff*s1.T/2+y*s1.T*sp.diag(c**2, d**2)/4))
    eq += [flux/2+sn.dot(t)/2+sn.dot(y)/4, flux/2-sn.dot(u)/2+sn.dot(y)/4, f.dot(y)/4]
    eq += list(-sp.Matrix([-sn[1]*c, sn[0]*d])*(h2+h3)/2+F.T*diff+L.T*y)
    shared = curl/2+G*co*y/4+F*lnk
    eq += list(shared-sn*h3/2+G*t/2)
    eq += list(shared-sn*h2/2-G*u/2)
    eq += list(ripple/4-sn*(h2+h3)/4-f*p/4+co*G*diff/4+L*lnk)
    return sp.Matrix(eq).jacobian(xx).applyfunc(sp.expand)


def compare(h):
    blocks = [scalar, vector(2), vector(3), tensor]
    assert sorted(sum(blocks, [])) == list(range(45))
    for x, y in permutations(blocks, 2):
        assert h.extract(x, y).is_zero_matrix
    # Для разности двух мерок координат e нет. Для суммы все они сохранены.
    even, odd = [len(i) for i in blocks], [sum(j >= 16 for j in i) for i in blocks]
    print('blocks (+), (-):', even, odd, 'total', sum(even)+sum(odd))
    assert sum(even)+sum(odd) == 74
    calc = (basis*block(h, scalar)*basis).applyfunc(sp.expand)
    test = scalar_equations()
    signs = []
    for i in range(15):
        sig = [k for k in (-1, 1) if (calc.row(i)-k*test.row(i)).applyfunc(sp.expand).is_zero_matrix]
        assert len(sig) == 1, (i, calc.row(i), test.row(i))
        signs += sig
    print('scalar entries checked:', len(calc), 'nonzero:', sum(x != 0 for x in calc))
    print('row factors after 1/32, X2 sign in basis:', signs)
    return test



def basis_change(L):
    """Бесконечно малая замена двух поперечных направлений."""
    parts = sp.symbols('l:45')
    R = sp.Matrix(4, 4, parts[:16])
    Z = sp.Matrix(parts[41:])
    X = [sp.zeros(4) for _ in axes]
    for r in axes:
        for i, j in planes:
            X[r][i, j] = parts[b(r, i, j)]
            X[r][j, i] = -X[r][i, j]
    result = list(R*L-L*R)+[0]
    for r in axes:
        mat = sum((L[q, r]*X[q] for q in axes), sp.zeros(4))-L*X[r]-X[r]*L.T
        result.extend(mat[i, j] for i, j in planes)
    result += list(-L*Z)
    return sp.Matrix(result).jacobian(parts)


def verify_frame():
    H, J, N = sp.symbols('H J N')
    metric = sp.diag(-G, sp.Matrix([[H, J], [J, N]]))
    ht = hessian(metric)
    assert ht.subs({H: 1, J: 0, N: -1}) == hessian()
    for i, j in product((2, 3), repeat=2):
        L = sp.zeros(4)
        L[i, j] = 1
        U = basis_change(L)
        change = L.T*metric+metric*L
        dh = change[2, 2]*ht.diff(H)+change[2, 3]*ht.diff(J)+change[3, 3]*ht.diff(N)
        assert (dh+U.T*ht+ht*U).applyfunc(sp.expand).is_zero_matrix
    for i, j in planes:
        T = sp.zeros(4)
        T[i, j], T[j, i] = 1, -1
        gauge = sp.Matrix(list(T*metric)+[0]*29)
        for r, phase in enumerate((w, v)):
            gauge[b(r, i, j)] = 1/phase-phase
        assert (ht*gauge).applyfunc(sp.expand).is_zero_matrix
    print('GL(2) transverse infinitesimal changes: 4/4, local frame null vectors: 6/6')


def verify_odd(h, mat):
    """Полуразность. Определители и редукция до 2 × 2 без выборки частот."""
    c = [(p+1/p)/2 for p in (w, v)]
    d = [(p*p+p**-2)/2 for p in (w, v)]
    S = [(p*p-p**-2)/(2*sp.I) for p in (w, v)]
    t = [(p-1/p)/(2*sp.I) for p in (w, v)]
    q = B*(d[0]-d[1])/2
    for ids, sig in ((vector(2), 1), (vector(3), -1), (tensor, 0)):
        m = [i for i in ids if i >= phi]
        factors = [1/c[(i-17)//6] if 17 <= i < 29 else 1 for i in m]
        scale = sp.diag(*factors)
        sub = (2*scale*block(h, m)*scale).applyfunc(sp.cancel)
        if sig:
            assert sp.cancel(sub[5, 6]-q) == 0
            sol = (-sub[:6, :6].inv()*sub[:6, 6]).applyfunc(sp.cancel)
            expected = sp.Matrix([sig*(-B-2*q/3), sig*A, -sig*D, sig*(B-2*q/3),
                                  2*q/3, -sig*8*q/3])
            assert (sol-expected).applyfunc(sp.cancel).is_zero_matrix
            target = sig*(3*G.det()-4*q**2)/2
        else:
            target = 4*G.det()
        assert sp.cancel(sub.det(method='domain-ge')-target) == 0
    print('odd: both vector determinants & last-column solves, tensor determinant: exact')
    F = mat[9:11, 7:9]
    L = mat[13:15, 7:9]
    diagonal = sp.diag(*d)
    U = sp.Matrix([[d[0]/2, -t[1]*S[0]/(4*c[1])],
                   [-t[0]*S[1]/(4*c[0]), d[1]/2]])
    P = G.inv()*U*G
    assert (F.T*P-L.T).applyfunc(sp.cancel).is_zero_matrix
    z0, z1, field = sp.symbols('z0 z1 field')
    zz = sp.Matrix([z0, z1])
    X = -P*zz
    K = ((F.inv()*G).applyfunc(sp.cancel)*(P-diagonal)*zz/4)
    f = sp.Matrix([S[0]*(2+c[1]**2), S[1]*(2+c[0]**2)])
    T = P.T*G*(P-diagonal)-diagonal*G*P
    r = mat[6:, 6:]*sp.Matrix([field]+list(K)+list(-X/2)+list(X/2)+list(zz))
    assert (4*r[0]-sp.I*f.dot(zz)).expand() == 0
    assert r[1:7, :].jacobian(zz).applyfunc(sp.cancel).is_zero_matrix
    diff = (4*r[7:, :]-T*zz+sp.I*f*field).jacobian([z0, z1, field])
    assert all(sp.expand(sp.together(e).as_numer_denom()[0]) == 0 for e in diff)
    axis = T.subs(v, 1)
    resonance = (1-d[0])**2*B**2/G.det()-3
    assert sp.cancel(4*axis[1, 1]-D*resonance) == 0
    assert sp.cancel(4*axis[0, 1]-B*resonance-B*(1-d[0])*(d[0]+2)) == 0
    print('odd: scalar Schur reduction, both components and axis formula: exact')

    # Сингулярная точка на оси у разрешённой метрики, повтор периода.
    root = (1+sp.I*sp.sqrt(3))/2
    odd = mat[6:, 6:].subs({A: 1, B: 2, D: 7, v: 1, w: root}).applyfunc(sp.simplify)
    assert odd.rank() == 8
    r0 = odd.nullspace()[0]
    assert r0[0] != 0 and r0[8] != 0
    print('odd: G=(1,2,7), k=(2π/3,0), rank', odd.rank(), 'of 9, phi/z1 =', sp.expand_complex(r0[0]/r0[8]))


def verify_even(mat):
    """Проверка строк без имён и комбинации J, включая знаки и углы."""
    s = sp.Matrix([(t**2-t**-2)/(2*sp.I) for t in (w, v)])
    c = [(t+1/t)/2 for t in (w, v)]
    angle = (w-1/w)/(sp.I*(w+1/w))
    delta = c[0]**2-c[1]**2
    A0 = (mat[9, :]+mat[11, :])/2
    A1 = (mat[10, :]+mat[12, :])/2
    comb = s[0]*(c[1]**2*A1-2*mat[14, :])-s[1]*(c[0]**2*A0-2*mat[13, :])
    J = sp.I*s[0]*s[1]*delta/2
    assert (comb[:, :7]-sp.Matrix([[J, 0, 0, J, J/2, J/2, J]])).applyfunc(sp.expand).is_zero_matrix
    name = sp.Matrix([s[1]*(2+c[0]**2), -s[0]*(2+c[1]**2)])*s.T
    mode = sp.Matrix(list(name)+[0, 0, -sp.trace(name)]+[0]*8)
    assert (mat*mode).applyfunc(sp.expand).is_zero_matrix
    for value, amp, z0, z1, weight in ((1, B/4, 0, 1, 1), (w, (A-D)/8, 1, -1, c[0]**2)):
        hh = sp.I*angle*amp
        r = sp.Matrix([0]*4+[hh, hh]+[0]*3+[weight*z0/4, weight*z1/4,
                      -weight*z0/4, -weight*z1/4, z0, z1])
        assert (mat[:9, :].subs(v, value)*r).applyfunc(sp.cancel).is_zero_matrix
        if value == 1:
            assert sp.cancel(comb.subs(v, value).dot(r)/s[0]-3*D/8) == 0
    print('J + (h2+h3)/2 and V: exact, first nine rows on axis & diagonal: exact, axis remainder +3 G11/8')
    check = mat.subs({w: sp.I, v: sp.I})
    assert check[:, 8].is_zero_matrix
    assert (2*(w-1/w)/(2*sp.I)).subs(w, sp.I) == 2
    assert check[:, 6].is_zero_matrix
    print('k=(π,π), K1=1: all rows zero, |plaquette|=2, clover=0. Pure phi also null.')


def verify_long(mat):
    """Точная проверка неравенства из Т §4, включая ненулевое поле."""
    for a0, a1, l0, l1, expected in ((3, 4, 1, 1, sp.Rational(84, 7225)),
                                      (2, 6, -3, 9, sp.Rational(1536, 34225))):
        # tan(k_r/2) = 1/a_r, |k| < 1 проверяется сверху частичной суммой arctan.
        t = [sp.Rational(1, m) for m in (a0, a1)]
        assert 4*sum((b-b**3/3+b**5/5)**2 for b in t) < 1
        p, q = (2*b/(1+b*b) for b in t)
        x, y = (1/(1+b*b) for b in t)
        perp = sp.Matrix([q, -p])
        vec = sp.diag(2+x, 2+y)*perp
        L = sp.diag(l0, l1)*sp.Matrix.hstack(perp, vec).adjugate()
        positive = L.T*L
        assert positive.det() > 0 and positive[0, 1] != 0 and positive[0, 0] != positive[1, 1]
        mode = vec*sp.Matrix([[p, q]])
        phi0 = -sp.trace(mode)
        trial = sp.Matrix(list(mode)+[0, 0, phi0]+[0]*8)
        sub = {A: positive[0, 0], B: positive[0, 1], D: positive[1, 1],
               w: (a0+sp.I)/sp.sqrt(a0*a0+1), v: (a1+sp.I)/sp.sqrt(a1*a1+1)}
        assert (mat.subs(sub)*trial).applyfunc(sp.simplify).is_zero_matrix
        dg = positive*mode+mode.T*positive
        assert q*q*dg[0, 0]-p*p*dg[1, 1] == 0 and dg[0, 0]*dg[1, 1] != 0
        assert sp.trace(mode)+phi0 == 0 and phi0 == expected
        if a0 == 2:
            assert L.det() > 0 and max(map(abs, L)) < 8 and max(map(abs, L.inv())) < 8
            print('threshold check: max |E| =', max(map(abs, L)), 'max |inv(E)| =', max(map(abs, L.inv())))
        d = sp.ilcm(*(b.q for b in positive))
        print(f'T lemma 1: G*{d} =', (d*positive).tolist(), 'det G =', positive.det())
        print(f's=({p},{q}), T=M=rows=0, phi =', phi0, 'M0*M1 != 0')
        # Сохранённая пара диагональных компонент, k заменено на k/2.
        mh = ((1-y)*p*p-(1-x)*q*q)
        assert mh != 0
        print('T lemma 2: inner difference 0 at k,', mh, 'at k/2')


def verify_alias():
    """Доли через сохранность, с отдельной предельной системой на диагонали."""
    x, y = sp.symbols('x y', positive=True)
    eps = list(product((1, -1), repeat=2))
    # Фактор sin(k_i/2) снят по каждой строке и колонке матрицы имён.
    def shape(r, t, u, v):
        return sp.Matrix([t*(2+u), -r*(2+v)])*sp.Matrix([[r, t]])

    cols = [list(shape(i, j, (1+i*x)/2, (1+j*y)/2)) for i, j in eps]
    Q = sp.Matrix(cols).T
    assert Q.det().factor() != 0
    parent = shape(2*x, 2*y, x**2, y**2)
    roots = (Q.inv()*sp.Matrix(list(parent))).applyfunc(sp.factor)
    rho = []
    for a, (i, j), col in zip(roots, eps, cols):
        expected = (sp.Rational(4, 5)*(i*x+j*y)+2*i*j*x*y-4)/(8*i*j*x*y)
        assert sp.cancel(a*(col[0]+col[3])/sp.trace(parent)-expected) == 0
        rho.append(expected)
    assert sp.cancel(sum(rho)-1) == 0
    assert sp.cancel(rho[1]+rho[2]-sp.Rational(1, 2)-1/(x*y)) == 0
    print('off lines: alias determinant', sp.factor(Q.det()), 'sum rho=1, mixed sum=1/2+1/(xy)')
    # Каждая колонка есть (phi, Δ*a00, a00-a01, a10-a11), нормировка phi=1.
    diag = []
    for i, j in eps:
        f, g = (5+i*x)/2, (5+j*x)/2
        if i == j:
            U, V = 2*i*x*f/(1-x*x), -2*i*x*g/(1-x*x)
        else:
            U, V = -2*f/(i*x), -2*g/(i*x)
        diag.append([1, -4*i*x*f if i == j else 0, U, V])
    M = sp.Matrix(diag).T
    t = (2*x*x-1)*(2+x*x)/(2*x*x*(1-x*x))
    sol = sp.Matrix([r.subs(y, x) for r in rho])
    assert (M*sol-sp.Matrix([1, -(2+x*x), t, -t])).applyfunc(sp.cancel).is_zero_matrix
    assert sp.factor(M.det()) == -400
    print('diagonal limit: det = -400, same rho')
    # Ось. Вторая и третья строки берутся из a11 и sin(k1) a10 / sin(k0).
    ax = sp.Matrix([[1, (5+j)/(i*x-j), i*j*(5+j)/(x*(i*x-j))] for i, j in eps]).T
    r = sp.Matrix([1, 3/(x*x-1), 3/(x*x-1)])
    weights = sp.Matrix([7, 3, 7, 3])/20
    assert (ax*weights-r).applyfunc(sp.cancel).is_zero_matrix
    assert (x*x*ax[2, :]-ax[1, :]-sp.Matrix([[6, -4, 6, -4]])).applyfunc(sp.cancel).is_zero_matrix
    print('axis: masses 7/10, 3/10, min sum of squares =', weights.dot(weights))
    # Условие продолжения волны с ненулевым z.
    u = sp.symbols('u')
    b0, b1 = 1-4*u, 3-4*u
    r1 = (b0+b1)/(4*u*(1-u))-b0/u-b1/(1-u)
    r2 = u*b0-(1-u)*b1-4*u*(1-u)*(b0+b1)/(1-2*u)
    assert sp.cancel(r1) == sp.cancel(r2+3+8*u*(1-u)) == 0
    a0, a1 = (1+x)*(1-2*x), -(1-x)*(1+2*x)
    assert sp.expand(((1+x)/2-x*x)*a0+((1-x)/2-x*x)*a1) == 0
    assert sp.cancel(a0/(1+x)-a1/(1-x)-2*(a0+a1)/x) == 6
    print('z transport: axis obstruction 3+8u(1-u); diagonal obstruction 6 (scaled)')


if __name__ == '__main__':
    h = hessian()
    m = compare(h)
    verify_frame()
    verify_odd(h, m)
    verify_even(m)
    verify_long(m)
    verify_alias()
