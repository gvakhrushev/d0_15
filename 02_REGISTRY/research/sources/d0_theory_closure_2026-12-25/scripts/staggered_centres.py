#!/usr/bin/env python3
"""Запись C в случайных центрах и с произвольными аддитивными A=sum f_i(x_i), в том числе зависящими от времени."""
import sys, random
from mpmath import mp, mpf
import staggered as s
R=random.Random(5); m=s.load(1); n=64
for i in range(6):
    c=[mpf(R.randint(-50,50))/100 for _ in range(4)]; w=[mpf(R.randint(1,30))/10 for _ in range(4)]; t=(i%2)
    A=lambda x:mpf('0.1')*(mp.sin(w[1]*(x[1]+c[1]))+mp.exp(-w[2]*(x[2]+c[2])**2)+mp.cos(w[3]*(x[3]+c[3]))+t*mp.sin(w[0]*(x[0]+c[0])))
    m['data']=s.famB(A,i//2%2); v,*_=m['stencil']('C',n); print('центр',i,'зависит от времени' if t else 'статическая','A=%.4f'%A([0,0,0,0]),'max|148| = %.3g'%abs(v).max(),'допуск %.3g'%(9/8/n**.5),flush=True)
