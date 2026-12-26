from null_rows import *
def lin(f, d): return sp.expand(sp.diff(f, d).subs(d, 0))
B = [sp.Matrix([sp.symbols(f'b{t}_0:4')]) for t in range(3)]; al, be = sp.symbols('alpha beta'); n = sp.Matrix([[al, 0, be, 0]]); b = B+[n]
x_, sm, tm, sp_, tp = sp.symbols('x s0 t0 s1 t1'); 
def trow(lams, sL, tL, sR, tR):
    """строки T_t на среднем из трёх мест: lams = (слева, здесь, справа), рёбра L (до) и R (после)"""
    lam = {-1: lams[0], 0: lams[0], 1: lams[1], 2: lams[2], 3: lams[2]}; s = {-1: 0, 0: sL, 1: sR, 2: 0}; th = {-1: 0, 0: tL, 1: tR, 2: 0}; d, T, U, L = rows(b, lam, s, th); R = []
    for t in range(3):
        for E in BAS:
            T2 = {k: list(v) for k, v in T.items()}; T2[1][t] = [(I+d*E)*T[1][t][0], T[1][t][1]*(I-d*E)]; R.append((t, E, lin(L([0, 1, 2], T2, U), d)))
    return R
if __name__ == '__main__':
    c1, c2, k = sp.symbols('c1 c2')+(sp.symbols('k0:3'),)
    print('нечётное место между двумя чистыми, lam = c k_t'); R = trow(([0]*3, [c2*q for q in k], [0]*3), sm, tm, sp_, tp)
    for t, E, r in R:
        if t == 0 and r != 0: print(sp.factor(r))
