#!/usr/bin/env python3
"""Что видят вместе: (1) принятая цена (форма H(k) около плоской записи), (2) прямое чтение метрики
из Книги 03 §03.27.5 (E по каждой мерке и две волны, шаг разностей rho=h), (3) сравнение двух половин
одного шага e_r(x) и B e_r(x+r). Линейный порядок, все 74 направления, 16 углов зоны k in {0,pi}^4.
Запуск: python3 joint_kernel.py"""
import numpy as np, itertools
from lattice_spectrum import Fast,Be,Bl,By,BK
eta=np.diag([1.,-1,-1,-1]); I=np.eye(4); D=range(4); N=74
def direct(k):
    k=np.asarray(k,float); ph=lambda z:np.exp(1j*(k@z)); rows=[]; half=[]
    for a in range(2):
        def dB(z,i,s):
            return s*BK[a,i]*ph(z+s*I[i]/2)+Bl[a]*(ph(z+s*I[i])-ph(z))*np.eye(4)[None]
        def dS(z,i,s): return s*(Be[:,:,i]*(ph(z)+ph(z+s*I[i]))+dB(z,i,s)[:,:,i])/2
        x=np.zeros(4)
        def q(i,j,s,d):
            dD=dS(x,i,d)+dS(x+d*I[i],j,d*s)+d*s*dB(x,i,d)[:,:,j]
            return 2*dD@eta@(d*I[i]+d*s*I[j])
        p={(i,j,s):(q(i,j,s,1)+q(i,j,s,-1))/2 for i in D for j in range(i+1,4) for s in (1,-1)}
        b=lambda i,j:(p[i,j,1]+p[i,j,-1])/2
        g=np.zeros((N,4,4),complex); g[:,0,0]=(b(0,1)+b(0,2)-b(1,2))/2
        for i in (1,2,3): g[:,i,i]=b(0,i)-g[:,0,0]
        for i in D:
            for j in range(i+1,4): g[:,i,j]=g[:,j,i]=(p[i,j,1]-g[:,i,i]-g[:,j,j])/2
        S=-np.outer(np.sin(k),np.sin(k)); S[range(4),range(4)]=-4*np.sin(k/2)**2      # вторые разности
        R=.5*(np.einsum('nad,bc->nabcd',g,S)+np.einsum('nbc,ad->nabcd',g,S)-np.einsum('nac,bd->nabcd',g,S)-np.einsum('nbd,ac->nabcd',g,S))
        Ric=np.einsum('ac,nabcd->nbd',eta,R); sc=np.einsum('bd,nbd->n',eta,Ric); E=Ric-eta*sc[:,None,None]/2
        rows+=[E[:,i,j] for i in D for j in range(i,4)]+[np.einsum('ab,ab',eta,S)*Bl[a][:,0,0]]
        for r in D: half+=list((Be[:,:,r]*(1-ph(I[r]))-dB(x,r,1)[:,:,r]).T)
    return np.array(rows),np.array(half)
if __name__=='__main__':
    F=Fast(); nul=lambda M:N-np.linalg.matrix_rank(M,tol=1e-9)
    grp=[('e',range(0,16)),('l',range(16,18)),('y',range(18,26)),('K',range(26,74))]
    print('угол : нулевых направлений из 74 | цена | цена+чтение §03.27.5 | +половины шага | из них без y и K')
    for z in itertools.product((0,1),repeat=4):
        k=np.pi*np.array(z); H=np.conj(F(k)); d,hf=direct(k); A=np.vstack([H,d]); B=np.vstack([H,d,hf])
        fix=np.eye(N)[18:]
        print(z,nul(H),nul(A),nul(B),nul(np.vstack([B,fix])),' | цена и чтение только по e,l:',nul(np.vstack([H,fix])),nul(np.vstack([A,fix])))
    k=np.array([1.3,.4,-.7,.9]); H=np.conj(F(k)); d,hf=direct(k); print('общий импульс',nul(H),nul(np.vstack([H,d])),nul(np.vstack([H,d,hf])))
