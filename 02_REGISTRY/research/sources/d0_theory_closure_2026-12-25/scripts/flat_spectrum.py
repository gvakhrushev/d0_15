#!/usr/bin/env python3
"""Повторная проверка B4-06б другим кодом: вторая вариация счёта около плоской записи при нулевом импульсе.
Нули определителей только при фазе 0 и pi. И пропущенный случай её теоремы 1: стоячее колебание с периодом 3."""
from finite_loops import *
N=7; ep=1e-30; dl=2e-5
def fields(vecs):  # список (a, амплитуда, k, фаза)
    e=np.tile(np.eye(4),(N,1,1)).astype(complex); P=np.zeros(N,complex); y=np.zeros((N,4),complex); om=np.zeros((N,4,4,4),complex); n=np.arange(N)
    for a,A,k,f in vecs:
        w=A*np.cos(k*n+f)
        if a<16: e[:,a//4,a%4]+=w
        elif a==16: P+=w
        elif a<21: y[:,a-17]+=w
        else:
            r,p=divmod(a-21,6); w=A*np.cos(k*(n+(.5 if r==0 else 0))+f); om[:,r]+=w[:,None,None]*GEN[p]
    return e,P,y,om
def S(v): return sum(x.sum() for x in dens(*fields(v),1.0).values())
def ent(q):
    a,b,k=q; r=[]
    for f in (0,-np.pi/2):
        r.append((S([(b,dl,k,0),(a,1j*ep,k,f)]).imag-S([(b,-dl,k,0),(a,1j*ep,k,f)]).imag)/(2*dl*ep)*2/N)
    return r[0]-1j*r[1]
FREE=[i for i in range(45) if i not in (0,4,8,12,1,2,3,6,7,11)]; ANTI=list(range(16,45))
for j in (1, 2):
    k = 2*np.pi*j/N; H = np.zeros((45, 45), complex)
    for block in (FREE, ANTI):
        for a in block:
            for b in block:
                if H[a, b] == 0: H[a, b] = ent((a, b, k))
    s, c = np.sin(k/2), np.cos(k/2)
    print('фаза 2pi*%d/%d' % (j, N), '| разность мерок: det/(sin^2 cos^14) = %.5e' % (np.linalg.det(H[np.ix_(ANTI, ANTI)]).real/(s**2*c**14)), '| репер и сумма: det/(sin^14 cos^26) = %.5e' % (np.linalg.det(H[np.ix_(FREE, FREE)]).real/(s**14*c**26)), flush=True)
t = 2*np.pi/3; n = np.arange(60)
print('стоячее колебание с периодом в три ячейки: новая запись на старых местах отличается от старой меньше 1e-12:', abs(np.cos(2*t*n)-np.cos(t*n)).max() < 1e-12)
