"""Баланс оплаты из Книги 06 §06.43 на случайных историях: левая и правая части."""
import numpy as np
R=np.random.default_rng(3); worst=0
for trial in range(200):
    S=int(R.integers(1,4)); N=[int(R.integers(2,4))]; H=[((i,),1.) for i in range(N[0])]
    w=R.dirichlet(np.ones(N[0])); H=[((i,),(),w[i]) for i in range(N[0])]  # (names),(edges)
    for s in range(S):
        n2=int(R.integers(2,5)); new=[]
        for (nm,ed,pw) in H:
            q=R.dirichlet(np.ones(n2))
            for k in range(n2): new.append((nm+(k,),ed+((nm[-1],k),),pw*q[k]))
        H=new; N.append(n2)
    P=np.array([h[2] for h in H]); nu=R.dirichlet(np.ones(N[0]))*.97
    lhs=np.log(P)-np.array([np.log(nu[h[0][0]]) for h in H]); mu0=np.array([sum(p for h,p in zip(H,P) if h[0][0]==i) for i in range(N[0])]); rhs=(mu0*np.log(mu0/nu)).sum()
    for s in range(S):
        E={}; I={}; K={}; HP={}; HE={}
        for h,p in zip(H,P):
            e=h[1][s]; E[e]=E.get(e,0)+p; I[e[0]]=I.get(e[0],0)+p; K[e[1]]=K.get(e[1],0)+p; pre=h[1][:s]+(h[0][0],); HP[pre]=HP.get(pre,0)+p; HE[pre,e]=HE.get((pre,e),0)+p
        r=dict(zip(E,R.dirichlet(np.ones(len(E)))*.98)); si={i:min(1,I[i]*1.1) for i in I}; uk={k:min(1,K[k]*1.05) for k in K}
        lhs-=np.array([np.log(r[h[1][s]]**2/(si[h[1][s][0]]*uk[h[1][s][1]])) for h in H])
        rhs+=sum(p*np.log(p/HP[a]/(E[e]/I[e[0]])) for (a,e),p in HE.items())+2*sum(E[e]*np.log(E[e]/r[e]) for e in E)-sum(E[e]*np.log(E[e]/K[e[1]]) for e in E)+sum(E[e]*np.log(si[e[0]]*uk[e[1]]/I[e[0]]/K[e[1]]) for e in E)
    worst=max(worst,abs((P*lhs).sum()-rhs))
print('200 случайных деревьев историй, наибольшее расхождение частей',worst)
