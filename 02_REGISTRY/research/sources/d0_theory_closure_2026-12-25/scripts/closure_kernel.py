#!/usr/bin/env python3
"""Что остаётся невидимым, если добавить к двум диагоналям ещё сравнение мест прихода двух доставок
D_w - D_wbar (оба столбца уже записаны до возврата, контракт §7.7ж.6, строка 3420) и двух половин шага.
Углы зоны, линейный порядок, 74 направления. Запуск: python3 closure_kernel.py"""
import numpy as np, itertools
from concurrent.futures import ProcessPoolExecutor
from lattice_spectrum import Be,Bl,By,BK
from joint_kernel import direct
from two_stars import two
I=np.eye(4); D=range(4); nul=lambda M:74-np.linalg.matrix_rank(M,tol=1e-9)
def closure(k,signs=((1,1),)):
    ph=lambda z:np.exp(1j*(k@z)); rows=[]
    for a in range(2):
        dB=lambda z,i,s:s*BK[a,i]*ph(z+s*I[i]/2)+Bl[a]*(ph(z+s*I[i])-ph(z))*np.eye(4)[None]
        dS=lambda z,i,s:s*(Be[:,:,i]*(ph(z)+ph(z+s*I[i]))+dB(z,i,s)[:,:,i])/2
        x=np.zeros(4)
        w=lambda i,s,j,u:dS(x,i,s)+dS(x+s*I[i],j,u)+u*dB(x,i,s)[:,:,j]
        for r,t in itertools.combinations(D,2):
            for s,u in signs: rows+=list((w(r,s,t,u)-w(t,u,r,s)).T)
    return np.array(rows)
def job(z):
    k=np.pi*np.array(z,float); return z,two(k),direct(k),closure(k)
if __name__=='__main__':
    fix=np.eye(74)[18:]
    print('угол | S+ и S- | +места прихода | +половины | +чтение §03.27.5 || то же только по e,l')
    with ProcessPoolExecutor(4) as ex:
        for z,(p,m),(d,hf),c in ex.map(job,itertools.product((0,1),repeat=4)):
            seq=[np.vstack([p,m])]
            for X in (c,hf,d): seq.append(np.vstack([seq[-1],X]))
            last=seq[-1]; u,s,v=np.linalg.svd(last); N=v[np.linalg.matrix_rank(last,tol=1e-9):]
            grp={g:round(float((abs(N[:,a:b])**2).sum()),2) for g,a,b in (('e',0,16),('l',16,18),('y',18,26),('K',26,74))}
            print(z,*[nul(X) for X in seq],'||',*[nul(np.vstack([X,fix])) for X in seq],' состав остатка',grp,flush=True)
