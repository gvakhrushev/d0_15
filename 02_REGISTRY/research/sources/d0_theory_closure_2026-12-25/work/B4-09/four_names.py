# -*- coding: utf-8 -*-
"""Теорема 12: ядро условий на связь и правила для y у полей от одной координаты, три и четыре имени."""
import itertools,numpy as np,sys
np.seterr(all='ignore')
def setup(q,sizes):
    names=[(a,b) for a in range(q) for b in range(q)]; eta=np.array([[float(p==(r[1],r[0])) for r in names] for p in names])
    return eta,names,[[i for i,(a,b) in enumerate(names) if a in s and b in s] for m in sizes for s in itertools.combinations(range(q),m)]
def frame_for(kap,k,sets,rng,amp):
    N=len(k); e=np.eye(N)+amp*rng.normal(size=(N,N))
    for m in range(N):
        A=[kap]; b=[k[m]]
        for S in sets:
            if m in S: A.append(np.where(np.isin(range(N),S),kap,0)); b.append((len(S)-2)/(N-2)*k[m])
        A=np.array(A); e[:,m]+=np.linalg.pinv(A,rcond=1e-10)@(np.array(b)-A@e[:,m])
    return e
def alg(e,kap,k,sets):
    N=len(k); return max([abs(e.T@kap-k).max()]+[abs(e[np.ix_(S,S)].T@kap[S]-(len(S)-2)/(N-2)*k[S]).max() for S in sets])
def system(e,kap,eta,sets,withalg=True):
    N=len(kap); B=np.eye(N*N).reshape(N*N,N,N); M=eta@B; s=(M+M.swapaxes(1,2))/2; a=(M-M.swapaxes(1,2))/2; de=B@e; dk=-np.einsum('zba,b->za',B,kap); out=[]
    for S in sets:
        iu=np.triu_indices(len(S),1); O=[i for i in range(N) if i not in S]
        # sum_o w_{Ao,C} e_Cm e_on - (m<->n), развернуто
        eS=e[:,S]; eO=e[np.ix_(O,S)]; bo=kap[O]@eO; t1=np.einsum('zac,cm->zam',s[:,S],eS); t2=np.einsum('zoc,cm,on->zmn',s[:,O],eS,eO,optimize=True); t3=np.einsum('zao,on->zan',a[:,S][:,:,O],eO); kS=kap@eS
        f=np.einsum('zam,n->zamn',t1,bo)-np.einsum('a,zmn->zamn',kap[S],t2)-np.einsum('zan,m->zamn',t3,kS); f=f-f.swapaxes(2,3); out.append(f[:,:,iu[0],iu[1]].reshape(N*N,-1))
        if withalg: out.append(np.einsum('zam,a->zm',de[:,S][:,:,S],kap[S])+np.einsum('am,za->zm',e[np.ix_(S,S)],dk[:,S]))
    return np.concatenate(out,1).T
rng=np.random.default_rng(2)
for q,sizes in ((3,(2,)),(4,(2,3))):
    eta,names,sets=setup(q,sizes); N=q*q; UP=np.array([a<b for a,b in names])
    for t,mode in enumerate(('общий','общий','общий','часть k','часть k','световой','световой','световой блочный')):
        k=np.ones(N); kap=rng.normal(size=N)
        if mode=='часть k': k=(rng.random(N)<.6)*1.
        if 'световой' in mode: kap=UP*rng.uniform(.5,1.5,N); k=UP*1.
        for tr in range(200):
            e=frame_for(kap,k,sets,rng,.5)
            if mode=='световой блочный': m=UP[:,None]==UP[None]; dg=np.array([a==b for a,b in names]); m=m&(dg[:,None]==dg[None]); m[np.ix_(dg,dg)]=np.eye(q); e=e*m
            if min([np.linalg.det(e)]+[np.linalg.det(e[np.ix_(S,S)]) for S in sets])>1e-3: break
        M=system(e,kap,eta,sets); u,sv,V=np.linalg.svd(M,full_matrices=True); r=(sv>1e-8*sv[0]).sum(); Z=V[r:]
        bo=[]; 
        for i,(a,b) in enumerate(names):
            if a<b: X=np.zeros((N,N)); j=names.index((b,a)); X[i,i]=1; X[j,j]=-1; bo.append(X.ravel())
        vs=np.array([np.outer(np.eye(N)[i],kap).ravel() for i in range(N)]); W=np.concatenate([np.array(bo),vs]); K=W[:, :]; 
        # пересечение span(W) с ядром
        inter=len(W)-np.linalg.matrix_rank(M@W.T,1e-8*sv[0]); 
        print(q,mode,'алг %.0e'%alg(e,kap,k,sets),'dets>0',tr<199,'ядро',N*N-r,'из них повороты и сдвиги',inter,'щель %.0e'%(sv[r-1]/sv[0]))
