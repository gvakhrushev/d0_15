"""C1. Что остаётся от 74 строк в первом порядке по частоте.

Используется собственный многочлен контуров из fourier.py. Внутренние
строки решаются как целая матрица 28 × 28, обе мерки по отдельности.
"""
import sympy as sp
from fourier import A, B, D, G, a, b, hessian, v, w


def gradient(name):
    return sp.Matrix(sp.symbols(name+'0 '+name+'1'))


def check():
    h = hessian()
    unit = {w: 1, v: 1}
    internal = h[17:, 17:].subs(unit)
    assert internal.rank() == 28
    print('internal block at zero:', internal.shape, 'det =', sp.factor(internal.det(method='domain-ge')))
    # w=exp(i k0/2), v=exp(i k1/2). Коэффициенты при i k_r.
    jet = [h.diff(u).subs(unit)/2 for u in (w, v)]
    for j in jet:
        assert (j+j.T).is_zero_matrix
    horiz = gradient('curl')
    P, L, S = gradient('trace'), gradient('diff'), gradient('shear')
    phi = [gradient('p'), gradient('q')]
    solve = internal.inv(method='DM')
    fields = []
    density = 0
    for f in phi:
        right = sp.zeros(28, 1)
        for r in range(2):
            df = sp.zeros(17, 1)
            if r == 1:
                df[0], df[4] = horiz[0], horiz[1]
            df[10], df[15] = (P[r]-L[r])/2, (P[r]+L[r])/2
            df[11], df[14] = S[r]/2, -S[r]/2
            df[16] = f[r]
            right += jet[r][17:, :17]*df
        fields.append((-solve*right).applyfunc(sp.factor))
        density += (fields[-1].dot(right))/2
    # После переноса d с полной связи на дополнительные миноры имеем
    # -dr∧omega_LC плюс кинетическую часть, всё разделено на det E.
    def form(t):
        return t.dot(G.inv()*t)

    lc = -G*horiz/G.det()
    kinetic = (-form(P)+form(L)-form(S))/4+3*(form(phi[0])+form(phi[1]))/2
    expected_density = P[1]*lc[0]-P[0]*lc[1]+kinetic
    assert sp.cancel(density-expected_density) == 0
    print('stationary density = -dr∧omega_LC/det(E) + kinetic: exact')
    idx = [b(i, 0, 1)-17 for i in (0, 1)]
    avg = (fields[0]+fields[1])/2
    lock = sp.Matrix([avg[i] for i in idx])
    jac = lock.jacobian(horiz)
    assert sp.factor(jac.det()) != 0
    sol = sp.solve(list(lock), list(horiz), dict=True)[0]
    print('longitudinal curl determined by mean link: det =', sp.factor(jac.det()))
    fields = [x.subs(sol).applyfunc(sp.cancel) for x in fields]
    for x, f in zip(fields, phi):
        assert (G*x[24:26, :]+4*f).applyfunc(sp.cancel).is_zero_matrix
        assert x[26:, :].is_zero_matrix
    print('both z = -4 G^(-1) grad(phi), z transverse = 0')
    avg = (fields[0]+fields[1])/2

    def flux(indices, vals, xi):
        prob = sp.zeros(1, 17)
        for i, value in zip(indices, vals):
            prob[i] = value
        return sp.Matrix([(prob*j[:17, 17:]*xi)[0] for j in jet]).applyfunc(sp.factor)

    # Вектор потока в строке, до переноса производной на пробу.
    rows = [('trace', flux([0, 5], [1, 1], avg), P/2),
            ('difference', flux([15, 10], [1, -1], avg), -L/2),
            ('shear', flux([a(2, 3), a(3, 2)], [1, -1], avg), S/2)]
    rows += [('field '+str(i), flux([16], [1], x), -3*f) for i, (x, f) in enumerate(zip(fields, phi))]
    for label, value, expected in rows:
        assert (G*value-expected).applyfunc(sp.cancel).is_zero_matrix
        print(label, ': G*flux =', expected.T.tolist()[0])
    print('no independent equations dropped in internal solve')


if __name__ == '__main__':
    check()
