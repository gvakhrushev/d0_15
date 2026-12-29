#!/usr/bin/env python3
"""Две формулы обратной альфы и их разность. Точные числа a + b*phi. Стандартная библиотека. Измеренные значения не используются. Запуск: python3 -B check.py"""
import math
from fractions import Fraction as F
class Q:
    """a + b*phi с дробными a, b."""
    def __init__(s, a, b=0): s.a, s.b = F(a), F(b)
    def __add__(s, o): return Q(s.a+o.a, s.b+o.b)
    def __sub__(s, o): return Q(s.a-o.a, s.b-o.b)
    def __mul__(s, o): return Q(s.a*o.a+s.b*o.b, s.a*o.b+s.b*o.a+s.b*o.b)
    def __eq__(s, o): return s.a == o.a and s.b == o.b
    def sign(s):
        x, y = 2*s.a+s.b, s.b                       # 2*число = x + y*sqrt5
        if x >= 0 and y >= 0: return int(x > 0 or y > 0)
        if x <= 0 and y <= 0: return -1
        return (1 if x > 0 else -1)*(1 if x*x > 5*y*y else -1)
    def __repr__(s): return f'{s.a} + ({s.b})*phi'
def pw(n):
    r = Q(1)
    for _ in range(n): r = r*Q(-1, 1)               # 1/phi = phi - 1
    return r
val = lambda q: float((q.a*2+q.b)/2)+float(q.b)/2*math.sqrt(5)
top = Q(359)*pw(2)-pw(5); alg = Q(F(12288, 5))*pw(6)+Q(F(1, 3))*pw(3); D = top-alg
print('1) top =', top, '; alg =', alg); print('   разность =', D, '; совпала с Книгой 02:', D == Q(F(-156109, 5), F(289442, 15)), '; знак', D.sign(), '; меньше phi^-16 по модулю:', (D+pw(16)).sign() == 1)
# сколько разных выражений того же вида подходит так же близко к top
near = set(); allv = set(); lim = val(pw(16)); t = val(top); fr = sorted({F(a, b) for a in range(1, 7) for b in range(1, 7)}); phi = (1+math.sqrt(5))/2
for a in range(13):
    for r in fr:
        for j in range(1, 13):
            x = 2**a*float(r)*phi**-j
            if abs(x-t) > 7: continue
            for r2 in [F(0)]+fr:
                for i in range(1, 7):
                    for sg in (1, -1):
                        v = round(x+sg*float(r2)*phi**-i, 10); allv.add(v)
                        if abs(v-t) < lim: near.add(v)
print(f'2) выражения 2^a*r*phi^-j +- r2*phi^-i, a <= 12, дроби до 6/6, j <= 12, i <= 6: разных чисел рядом с top (до 7) {len(allv)}, из них ближе phi^-16: {len(near)}, ожидается при случайном разбросе {len(allv)*2*lim/14:.1f}')
d = abs(val(D)); need = 11*math.log(2)/(3*math.pi**2)
print(f'3) рост веса за деление шага, нужный для конечной массы SU(2): {need:.4f}; |разность| = {d:.6f}, квадрат = {d*d:.3e}')
for name, x in (('|разность|', d), ('квадрат', d*d)): print(f'   если прибавлять {name}: масса за одно деление умножается на {2*math.exp(-3*math.pi**2/11*x):.4f}')
print(f'4) сдвиг обратной связи от одного заряженного поля: спин 1/2 {2/(3*math.pi)*math.log(2):.4f} за деление пополам, {2/(3*math.pi)*math.log(phi):.4f} за шаг phi; скаляр {1/(6*math.pi)*math.log(2):.4f}. Разность формул меньше наименьшего в {1/(6*math.pi)*math.log(phi)/d:.0f} раз')
