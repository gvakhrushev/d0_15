"""Численная часть §§21–24. Python 3.9+, только стандартная библиотека.

Номера 0 и 1 обозначают противоположные точки a и b.
i=0 задаёт x_i=a, k=0. i=1 задаёт x_i=b, k=2.
Разности всегда вычисляются в порядке k=2 минус k=0.
Все решения о знаке принимаются в рациональной арифметике.
"""
from fractions import Fraction as Q
from math import factorial, isqrt
from itertools import product
from functools import lru_cache

N, D = 22, 3432
scale = 10**26
s = isqrt(5 * scale**2)
lo, hi = 3 - Q(s + 1, scale), 3 - Q(s, scale)
assert 0 < lo < hi < 1
tail = 3 * hi**(N+1) / factorial(N+1)   # e^β < 3
exp_lo = sum(lo**m / factorial(m) for m in range(N+1))
exp_hi = sum(hi**m / factorial(m) for m in range(N+1)) + tail
emin, emax = 1 / exp_hi, 1 / exp_lo


def states(stop):
    # При stop=True отказ имеет собственную ветвь 0 -> 1 и обе установки r.
    return [(t, h, r) for t, h, r in product(range(4), range(2), range(2))
            if stop or t > 1 or (t == 1 and h == 0)]


def matrix(stop, i, mode, cut=0, dark=0, full=False):
    # Диагональное подобие приводит пространственное ребро из строки x к весу c_x.
    if full:
        zones, counts = [9]*9 + [11]*11 + [13]*13, [1]*33
    elif dark:
        zones, counts = [dark], [1]
    else:
        zones, counts = [9, 9, 9, 11, 13], [1, 1, 7, 11, 13]
    basis = [(t,h,r,x) for t,h,r in states(stop) for x in range(len(zones))]
    index = {k:j for j,k in enumerate(basis)}
    A = [{} for _ in basis]
    for j,(t,h,r,x) in enumerate(basis):
        c = D//(35-zones[x])
        assert c*(35-zones[x]) == D
        for y,n in enumerate(zones):
            if n != zones[x]:
                A[j][index[t,h,r,y]] = counts[y]*c
        if t == 3 or (t,h) == (1,1):
            A[j][j] = c
            continue
        if (cut & 1 and t == 1) or (cut & 2 and t == 2 and x < 2 and not dark):
            continue
        sign = 1
        if t == 1:
            h = int(not dark and x == i)
        if t == 2 and not dark and mode != "count":
            if x == h:
                r ^= 1
            elif x == 1-h:
                sign = {"plain": 1, "phase": (-1)**r, "minus": -1}[mode]
        k = index[t+1,h,r,x]
        assert k not in A[j] and j not in A[k]
        A[j][k] = A[k][j] = sign*c
    assert max(sum(map(abs, row.values())) for row in A) <= D
    return A


def traces(A, n=N):
    P = [{j:1} for j in range(len(A))]
    for m in range(n+1):
        yield Q(sum(row.get(j,0) for j,row in enumerate(P)), D**m)
        if m == n:
            return
        product_rows = []
        for row in A:
            nxt = {}
            for j,v in row.items():
                for k,w in P[j].items():
                    nxt[k] = nxt.get(k,0) + v*w
            product_rows.append(nxt)
        P = product_rows


@lru_cache(None)
def complement(stop):
    parts = [list(traces(matrix(stop,0,"count",dark=n))) for n in (9,11,13)]
    return [6*a+10*b+12*c for a,b,c in zip(*parts)]


def moments(stop, i, mode):
    t = traces(matrix(stop,i,mode))
    return [a+b for a,b in zip(t,complement(stop))]


def series_bounds(t, dim):
    lower, upper = -dim*tail, dim*tail
    for m,x in enumerate(t):
        u,v = x*lo**m/factorial(m), x*hi**m/factorial(m)
        lower += min(u,v)
        upper += max(u,v)
    return lower, upper


def price_bounds(t0,t2,d):
    # Тепло обеих степеней Ходжа. Вклад в J совпадает при двух i.
    tl,th = series_bounds(t0,33*d)
    Zmin,Zmax = 359*d+2*emin*tl,359*d+2*emax*th
    diff = [y-x for x,y in zip(t0,t2)]
    dl,dh = series_bounds(diff,66*d)
    assert dl*dh>0
    dz = [2*t*v for t in (dl,dh) for v in (emin,emax)]
    ratios = [u/v for u in dz for v in (Zmin,Zmax)]
    xl,xh = min(ratios),max(ratios)
    # x/(1+x) <= log(1+x) <= x
    assert -1 < xl < xh
    action = [u/v for u in (xl/(1+xl),xh) for v in (lo,hi)]
    return (min(dz),max(dz)), (min(action),max(action))


def show(label, pair):
    # Направленное округление границ, единица последнего знака 10^(-21).
    l,h = pair
    q = 10**21
    print(label, (l*q)//1, -((-h*q)//1), "x 10^(-21)")


def robustness(stop):
    # Положительный счёт всех путей с W и хотя бы одним C в паре a,b.
    # Оси r удвоены, переход на r тождественен. Дополнение сокращается.
    cols = [traces(matrix(stop,0,"count",cut)) for cut in range(4)]
    weights = [a-b-c+d for a,b,c,d in zip(*cols)]
    assert min(weights)>=0
    err = 2*sum(weights[m]*hi**m/factorial(m) for m in range(8,N+1))
    return err+66*len(states(stop))*tail

def check_intertwiner(stop):
    # R = обмен a,b, умноженный на ненормированную матрицу Адамара по r.
    # Проверяем R A_0 = A_2 R и P_0 R = R P_0 непосредственно на всех осях.
    states_x = [(t,h,r,x) for t,h,r in states(stop) for x in range(33)]
    ix = {v:j for j,v in enumerate(states_x)}
    R=[]
    for t,h,r,x in states_x:
        y = 1-x if x < 2 else x
        R.append({ix[t,h,s,y]: (-1)**(r*s) for s in range(2)})
    A,B=(matrix(stop,i,"phase",full=True) for i in range(2))
    def rowmul(row,M):
        u={}
        for k,v in row.items():
            for j,w in M[k].items():
                u[j]=u.get(j,0)+v*w
        return {j:v for j,v in u.items() if v}
    for j,u in enumerate(R):
        assert rowmul(u,R)=={j:2}
        assert rowmul(u,A)==rowmul(B[j],R)
        assert all(states_x[k][:2] == states_x[j][:2] for k in u)


def check_F():
    # Матрицы 81F в исходном базисе, без диагонализации.
    for mode in ("plain","phase","minus"):
        outputs=[]
        for i in (0,1):
            mats=[]
            for t in (1,2):
                d=2 if t==1 else 4
                total = [[0]*d for _ in range(4)]
                for x,j in product(range(9),range(d)):
                    h,r=divmod(j,2)
                    if t==1:
                        row,sign=2*int(x==i)+r,1
                    else:
                        row=2*h+(r^(x==h))
                        sign=1
                        if x==1-h:
                            sign={"plain":1, "phase":(-1)**r, "minus":-1}[mode]
                    total[row][j]+=sign
                mat=[[81*int(a==b)-sum(w[a]*w[b] for w in total)
                      for b in range(d)] for a in range(d)]
                mats.append(mat)
            outputs.append(mats)
        assert outputs[0]==outputs[1]
        assert outputs[0][0]==[[16,0],[0,16]]
        if mode=="plain":
            assert outputs[0][1]==[[16,-16,0,0],[-16,16,0,0],
                                   [0,0,16,-16],[0,0,-16,16]]


def main():
    check_F()
    for stop in (True,False):
        check_intertwiner(stop)
        print("Gate with rejection" if stop else "Fresh record")
        d = len(states(stop))
        assert d == (16 if stop else 10)
        t0,t2 = (moments(stop,i,"plain") for i in range(2))
        diff = [v-u for u,v in zip(t0,t2)]
        assert not any(diff[:6]) and diff[6] < 0 and diff[7] < 0
        print("m=6,7:", diff[6], diff[7])
        if stop:
            assert diff[6] == -Q(1327957,175171696128)
            assert diff[7] == -Q(41218072721,3607135566667776)
        dz,db = price_bounds(t0,t2,d)
        show("plain dZ",dz)
        show("plain dB",db)
        assert db[1] < 0
        lead = sum((-diff[m])*lo**m/factorial(m) for m in (6,7))
        rest = robustness(stop)
        print("leading magnitude >", (lead*10**12)//1, "x 10^(-12)")
        print("remaining magnitude <", -((-rest*10**12)//1), "x 10^(-12)")
        assert lead > rest
        if stop:
            assert lead>Q(243,10**11) and rest<Q(69,10**11)
            # Независимая проверка без сжатия на начальных степенях.
            for i,t in enumerate((t0,t2)):
                assert list(traces(matrix(stop,i,"plain",full=True),7)) == t[:8]
        phase0,phase2=(moments(stop,i,"phase") for i in range(2))
        neg0,neg2=(moments(stop,i,"minus") for i in range(2))
        assert phase0==phase2
        assert all(y-x==-u for x,y,u in zip(neg0,neg2,diff))
        dz,db=price_bounds(neg0,neg2,d)
        show("minus dB",db)
        assert db[0]>0
    print("OK")


if __name__ == "__main__":
    main()
