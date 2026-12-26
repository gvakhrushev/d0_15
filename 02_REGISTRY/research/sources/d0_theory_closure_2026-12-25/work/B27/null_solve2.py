from null_solve import *
c1, c5, c2 = sp.symbols('c1 c5 c2'); k = sp.symbols('k0:3'); J = {j: sum(k[r]*B[r][j] for r in range(3)) for j in range(4)}
def red(r):   # J_1 = J_3 = 0 (J лежит в ядре N): исключаем b2_1, b2_3
    s2 = {sp.Symbol(f'b2_{j}'): sp.solve(J[j], sp.Symbol(f'b2_{j}'))[0] for j in (1, 3)}; return sp.factor(r.subs(s2))
print('средний уровень, место 1:'); mid = [red(r) for t, E, r in trow(([0]*3, [c2*q for q in k], [0]*3), sm, tm, sp_, tp) if t == 0]; print(*[q for q in mid if q != 0], sep='\n')
print('мелкий уровень, место 1, соседи 0 и c5 k:'); f1 = [red(r) for t, E, r in trow(([0]*3, [c1*q for q in k], [c5*q for q in k]), sm, tm, sp_, tp) if t == 0]; print(*[q for q in f1 if q != 0], sep='\n')
