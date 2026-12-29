#!/usr/bin/env python3
"""Первый вопрос и доступ читателя.
1) доступ: на малых записях любой взгляд читателя; верный ответ возможен только если ошибочные адреса лежат в S,
   где взгляд различает новую букву c
2) доля открытых адресов против |dK|: какой остаётся закон при росте n
3) вопрос о порядке (линейный по петле): R(w)+b*Holst + y.(кручение), исключение w и y: остаётся -6 k |dPhi|^2, k>0
4) вопрос "важен ли порядок" (чётный по петле): R(w)^2, пустая запись слепа к g"""
import itertools, random
from fractions import Fraction as F
import sympy as sp
R=random.Random(11)
def part1(trials=20000):
    bad=both=0
    for _ in range(trials):
        m=R.randint(1,4); E={r for r in range(m) if R.random()<.4}
        Y=[(r,a,c) for r in range(m) for a in (0,1) for c in (0,1)]            # выход: прочее слово r, показание на старом месте a, на новом c
        truth=lambda y: y[2] if y[0] in E else y[1]                           # в ошибочных адресах буквы обменяны
        k=R.randint(1,len(Y)); lab={y:(R.randrange(k),y[1]) for y in Y}         # любой взгляд, видящий a
        ok=all(truth(u)==truth(v) for u in Y for v in Y if lab[u]==lab[v])
        S={r for r in range(m) if all(lab[(r,a,0)]!=lab[(r,a,1)] for a in (0,1))}
        if ok and not E<=S: bad+=1
        both+=ok and bool(E)
    return bad,both
print('1) нарушений:',*part1()[:1],' случаев, где взгляд скрыл бы ошибку:',part1()[1])
print('2) |dK|/|X| порядка E*n^-8; доля открытых адресов s и допуск на невязку s*n^8:')
for name,s in (('s=1/100',lambda n:1e-2),('s=n^-8',lambda n:n**-8.),('s=n^-12',lambda n:n**-12.)): print('  ',name,[f'{s(n)*n**8:.1e}' for n in (4,16,64)])
eta=[1,-1,-1,-1]; D=range(4)
def elim(beta,gam,cy):
    P=list(itertools.combinations(D,2)); c={(p,k):sp.Symbol(f'c{p[0]}{p[1]}{k}') for p in P for k in D}
    C=lambda a,b,k: 0 if a==b else c[((a,b),k)] if a<b else -c[((b,a),k)]
    y=sp.symbols('y0:4'); v=sp.symbols('v0:4')
    # квадратичная часть R^{ab}_{rt}: C^a_{e|r}C^{eb}_{|t}-(r<->t); свёртка r=a,t=b и её двойственная
    quad=lambda a,b,r,t: sum(eta[e]*(C(a,e,r)*C(e,b,t)-C(a,e,t)*C(e,b,r)) for e in D)
    Rq=sum(eta[a]*eta[b]*quad(a,b,a,b) for a in D for b in D if a!=b)
    Ho=sum(int(sp.LeviCivita(a,b,r,t))*quad(a,b,r,t) for a,b,r,t in itertools.permutations(D))/2
    t=[sum(C(a,b,b)*eta[b] for b in D) for a in D]
    ax=[eta[d]*sum(int(sp.LeviCivita(a,b,k,d))*C(a,b,k) for a in D for b in D for k in D if len({a,b,k,d})==4) for d in D]
    L=sp.expand(Rq+beta*Ho+cy*sum(eta[a]*y[a]*(t[a]+3*v[a]) for a in D)+gam*sum(eta[a]*y[a]*ax[a] for a in D))
    U=list(c.values())+list(y); sol=sp.solve([sp.diff(L,u) for u in U],U,dict=True)
    if not sol: return None
    return sp.factor(sp.simplify(L.subs(sol[0])))
v=sp.symbols('v0:4'); q=v[0]**2-v[1]**2-v[2]**2-v[3]**2
for b,g,cy in ((0,0,1),(0,0,7),(F(1,2),0,1),(3,0,2),(F(1,2),F(1,5),1),(2,-1,3)):
    L=elim(sp.Rational(b),sp.Rational(g),sp.Rational(cy)); print('3) Holst',b,' y*осевая',g,' множитель y',cy,': остаток /|dPhi|^2 =',sp.simplify(L/q))
print('   общий вид коэффициента: 6 c^2 (1+b^2)/(c^2 - 4 b c g - 4 g^2), b Холст, g осевая часть, c множитель y; при b=g=0 ровно 6')
