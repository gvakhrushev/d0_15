#!/usr/bin/env python3
"""Сверка с целочисленным кодом самого репозитория (d0_closure_checks.stencil, (Ск21-23,35)):
1) квадратичная форма lattice_spectrum против 74 двусторонних откликов на случайных малых полях;
2) шахматная запись: все 148 знаковых сравнений у чётного и нечётного центра.
Запуск: python3 repo_crosscheck.py ПУТЬ_К_d0_closure_checks.py"""
if not __debug__:
    raise SystemExit("Для проверки нужны assert. Запустите без -O и PYTHONOPTIMIZE.")

import sys, importlib.util, random
import numpy as np
from mpmath import mp, mpf
sys.path.insert(0,'.')
from lattice_spectrum import Fast
spec=importlib.util.spec_from_file_location('chk',sys.argv[1]); C=importlib.util.module_from_spec(spec); spec.loader.exec_module(C)
mp.dps=70; orig=C.data; D=range(4)
def patched(fn):
    def data(kind,point,n):
        return fn(tuple(point),n)
    C.data=data
def flat():
    return np.array([[mpf(int(i==j)) for j in D] for i in D],dtype=object),[mpf(1)]*2,np.zeros((2,4),dtype=object),np.zeros((4,4,4),dtype=object)
# ---- 1. случайные поля: перехватываем prepared, чтобы задать K прямо
def linear_test(n=64,eps=mpf('1e-4'),seed=3):
    M=n**6; R=random.Random(seed); store={}
    def val(key):
        if key not in store: store[key]=R.randint(-99,99)
        return store[key]
    def node(x):
        v=[]
        for j in range(26):
            r=val((x,j)); b=1 if (j<16 and j%5==0) or 16<=j<18 else 0
            s=n if j>=18 else 1             # y входит как h*y
            v.append(int(b*M+int(eps*r*M/100)*s))
        return tuple(v)
    def edge(x,r,a): return tuple(int(eps*val((x,r,a,m))*M/100) for m in range(6))
    old=C.prepared; C.prepared=lambda kind,nn:(node,edge)
    vals,*_=C.stencil('random',n); C.prepared=old
    F=Fast(); pred=np.zeros(74)
    e=float(eps)/100
    for d,K in zip(F.d,F.c):
        # K_ij(d), d=p_i-p_j
        for i in range(74):
            pi=np.zeros(4)
            if i>=26: pi[(i-26)%24//6]=.5
            pj=pi-d
            node_ok=np.allclose(pj,np.round(pj)); half=[r for r in D if abs(pj[r]*2%2-1)<1e-9]
            for j in range(74):
                c=K[i,j]
                if abs(c)<1e-14: continue
                if j<26: assert node_ok; u=store.get((tuple(int(z) for z in np.round(pj)),j),0)
                else:
                    a=(j-26)//24; r=(j-26)%24//6; m=(j-26)%6; assert half==[r]
                    lo=pj.copy(); lo[r]-=.5; u=store.get((tuple(int(z) for z in np.round(lo)),r,a,m),0)
                pred[i]+=c.real*u*e
    sc=np.array([n**2]*16+[n**2]*2+[n]*8+[n**2]*48,float)   # плотность = raw/h^2; y: ещё множитель h
    got=vals.mean(1); err=abs(got-pred*sc)/ (abs(pred*sc).max())
    print(f'n={n}, eps={mp.nstr(eps,2)}: max|отклик|={abs(got).max():.4g}, наибольшее отн. расхождение с формой H = {err.max():.2e} (ожидается O(eps))')
# ---- 2. шахматная запись
def checker(n,eps,shift=0,mode='e'):
    def fn(p,nn):
        e,l,y,w=flat()
        if all(z==int(z) for z in p):
            s=(-1)**(int(sum(p))+shift)
        else: s=0
        A=[[0,1,0,0],[1,-1,1,0],[0,1,0,1],[1,0,0,1]]
        for i in D:
            for j in D: e[i,j]+=eps*s*A[i][j]
        if mode=='el': l=[mp.exp(eps*s),mp.exp(-eps*s/2)]
        return e,l,y,w
    patched(fn); v,dens,ward,rel=C.stencil('checker',n); C.data=orig
    return abs(v).max(),abs(v[:26]).max(),abs(v[26:]).max()
if __name__=='__main__':
    linear_test()
    for n in (16,64,256):
        for eps in ('0.001','0.1'):
            r=[checker(n,mpf(eps),s) for s in (0,1)]
            print(f'шахматный репер n={n} eps={eps}: max|148 откликов| (чёт,нечёт) =',*[f'{x[0]:.3g}' for x in r],f' допуск 9/(8 sqrt n)={9/8/n**.5:.4f}',flush=True)
    r=checker(64,mpf('0.1'),0,'el'); print('шахматные репер и мерки n=64 eps=0.1: узлы',r[1],'рёбра',r[2])
