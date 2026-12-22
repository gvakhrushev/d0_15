"""Проверка двух способов передать L и d. Python 3.9+, стандартная библиотека.

Расчёт для условного адресованного цикла СкМ140–150. В тестовых длительностях
4 и 6 вход f уже вычислен. Реальное вычисление f в эти числа не включено.
Доказательство для всех чётных сроков приведено в сопровождающем тексте.
"""
from itertools import product
from collections import Counter
from fractions import Fraction as Q
from math import factorial
from decimal import Decimal as Dec, getcontext

getcontext().prec = 140
B = range(2)
R = range(4)


def receipt(x, old, a, b):
    L, U, V = x == old, x == a, x == b
    d = int(L != U and L == V)
    return 2*L+d


def one_period(f, ready, split):
    ops = (["L", "d", "C"] if split else ["both", "C"])*2
    T = len(ops)
    def step(state):
        j,r,s = state
        op = ops[j]
        if op == "C":
            if ready:
                r,s = s,r
        else:
            r ^= f & {"L":2, "d":1, "both":3}[op]
        return (j+1)%T, r, s
    full = set(product(range(T), R, R))
    assert {step(v) for v in full} == full
    for r,s in product(R,R):
        v = 0,r,s
        for _ in ops:
            v = step(v)
        u = f if ready else 0
        assert v == (0,r^u,s^u)
    lengths = []
    while full:
        start = next(iter(full))
        w = start
        n=0
        while w in full:
            full.remove(w)
            n+=1
            w=step(w)
        assert w == start
        lengths.append(n)
    assert Counter(lengths) == ({T:16} if not (ready and f) else {2*T:8})


def logical():
    for f,ready,split in product(R,B,B):
        one_period(f,ready,split)
    # Класс 11: последовательные изменения дают ложную нечётность.
    masks = {0,1,2,3}
    parity = lambda m: ((m>>1) ^ m) & 1
    assert {m for m in masks if parity(m&3)==0} == {0,3}
    # Профили при позднем выборе. Одно и то же место x=0.
    profiles=set()
    for old,r in product((0,1),R):
        f0,f1=receipt(0,old,2,3),receipt(0,old,0,1)
        profiles.add((r^f0,r^f1))
    assert len(profiles)==8
    # На полной подаче четырёх старых имён, с повторами классов.
    # Q8 задан условными именами ±1, ±2, ±3, ±4 = ±1, ±i, ±j, ±k.
    names = [a*s for a in range(1,5) for s in (-1,1)]
    def mul(q,t):
        sign = 1 if q*t>0 else -1
        i,j = abs(q),abs(t)
        if i==1 or j==1:
            return sign*i*j
        if i==j:
            return -sign
        return sign*(9-i-j)*(1 if (j-i)%3==1 else -1)
    count=Counter()
    for A,C,D,old in product(names,repeat=4):
        inv=A if abs(A)==1 else -A
        a,b=mul(mul(C,inv),D),mul(mul(D,inv),C)
        fs = [receipt(x,old,a,b) for x in names]
        k = sum(f & 1 for f in fs)
        assert k == (0 if a==b or old==a else 2 if old==b else 1)
        assert sum(f!=0 for f in fs)==1+int(k>0)
        for f,r in product(set(fs),R):
            mid=r^(f&2)
            assert mid^(f&1)==r^f
        count[k]+=1
    assert count=={0:2752,1:1152,2:192}
    print("Agreement on all r,s and both readiness values. Late profiles:", len(profiles))
    print("Q8 quadruples k=0,1,2:", *(count[k] for k in range(3)))


# Ненормированные матрицы A(q)=I-Δ_0 на 4 классах
# {σ}, {остальные 8}, V11, V13. Коэффициенты — целые после умножения на scale.
# Тёмные оси возвращены в нулевую степень по переменной q.
scale=3432
N=32
beta=Dec(3)-Dec(5).sqrt()
c=Q(8,81*2**20)
rho=Dec(c.numerator)/Dec(c.denominator)
a=(1-2*rho+(1-4*rho).sqrt())/2
r=rho/a


def fourier():
    zone=[9,9,11,13]
    size=[1,8,11,13]
    d=[scale//(35-z) for z in zone]
    M=[[] for _ in zone]
    for i,j in product(range(4),repeat=2):
        if zone[i]!=zone[j]:
            M[i].append((j,0,d[i]*size[j]))
        elif i==j:
            if i:
                M[i].append((i,0,2*d[i]))
            else:
                M[i].extend(((0,-1,d[i]),(0,1,d[i])))
    assert all(sum(x[2] for x in row)==scale for row in M)
    P=[{(i,0):1} for i in range(4)]
    for m in range(N+1):
        coeff=[Q(0) for _ in range(N+1)]
        for q in range(m+1):
            trace=sum(P[i].get((i,q),0) for i in range(4))
            if not q:
                trace+=sum(w*(2*d[j])**m for j,w in ((0,7),(2,10),(3,12)))
            assert trace>=0
            coeff[q]+=Q(trace,scale**m * factorial(m))
        # Отдельно сохраняем массив для вычисления по β.
        yield m,coeff
        P2=[]
        for row in M:
            result={}
            for j,deg,v in row:
                for (k,l),value in P[j].items():
                    key=k,l+deg
                    result[key]=result.get(key,0)+v*value
            P2.append(result)
        P=P2


def dec(x):
    return Dec(x.numerator)/Dec(x.denominator)

def prices():
    cf=dict(fourier())
    assert cf[0][0]==33
    for m in range(N-1):
        for q in range(m+1):
            assert (q+1)*(q+2)*cf[m+2][q+2] <= cf[m][q]/26**2
    w=[sum(dec(cf[m][q])*beta**m for m in range(N+1)) for q in range(N+1)]
    def Z(n):
        return 359*n+2*n*(-beta).exp()*(w[0]+2*sum(w[n::n]))
    def J(n):
        return -n*a.ln()-2*(1-(-r)**n).ln()
    def gain(T):
        dz=8*T*(-beta).exp()*sum(w[T::2*T])
        dj=2*((1+r**T)/(1-r**T)).ln()
        assert abs(dz-(2*Z(T)-Z(2*T)))<Dec("1e-65")
        assert abs(dj-(2*J(T)-J(2*T)))<Dec("1e-65")
        assert 0<dj and 0<dz
        # Хвост до округления Decimal. ||A(1)|| <= 1 в симметричной рамке.
        tail=8*T*33*3*beta**(N+1)/factorial(N+1)
        assert tail<dz*Dec("1e-12")
        print("T=%d  dJ=%.9e  dZ=%.9e  heat tail <%.3e"%(T,dj,dz,tail))
        return dj,dz
    j4,z4=gain(4)
    j6,z6=gain(6)
    assert all(J(n+2)>J(n) and Z(n+2)>Z(n) for n in (4,6,8,10))
    assert j6/j4<r*r and z6/z4< (beta/26)**2/20
    print("ratios dJ, dZ: %.9e %.9e"%(j6/j4,z6/z4))
    print("bounds: %.9e %.9e"%(r*r,(beta/26)**2/20))
    for T in (4,6):
        # Одна и та же подача всех 8 владельцев, один готовый y на каждого.
        # N=1 или 2. Полная сумма Z под общим логарифмом.
        def totals(nonzero):
            short=16*(8-nonzero)
            long=8*nonzero
            price=short*J(T)+long*J(2*T)
            heat=short*Z(T)+long*Z(2*T)
            return price,heat,price+heat.ln()/beta
        p1,p2=totals(1),totals(2)
        assert all(x>y for x,y in zip(p1,p2))
        if T==6:
            assert all(x>y for x,y in zip(p1,prev1))
            assert all(x>y for x,y in zip(p2,prev2))
        print("T=%d  B(N=2)-B(N=1)=%.9e"%(T,p2[2]-p1[2]))
        prev1,prev2=p1,p2


if __name__=="__main__":
    logical()
    prices()
    print("OK")
