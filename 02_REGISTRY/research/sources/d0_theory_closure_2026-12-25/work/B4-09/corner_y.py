"""К TO_EQUATIONS_RU.md. Видны ли y и связь полуразности строками цепи; L = 0, 1, 2 означает один, два и три уровня. Печатается медиана/наибольшее усиление. Запуск: corner_y.py FILE."""
import sys
import numpy as np, chain_gain as cg
z=np.load(sys.argv[1]); C,E=z['C'],z['E']; rg=np.random.default_rng(1)
def seen(k,E,half):
    O=np.zeros((len(k),4 if not half else 28,45),complex)
    if half:
        for i in range(24): O[:,i,17+i]=1
        for i in range(4): O[:,24+i,41+i]=1
    else:
        for i in range(4): O[:,i,41+i]=1
    return O
def gain(k,L,half,cols=None,eta=1e-13):
    O=seen(k,E,half)
    if cols=='w': O=O[:,:24]
    if cols=='y': O=O[:,24:]
    return np.sqrt(np.linalg.eigvalsh(O@cg.inv(cg.form(k,C,L,eta,half),eta)@O.conj().swapaxes(1,2))[:,-1])
k=rg.uniform(-np.pi,np.pi,(80,3)); k=k[np.linalg.norm(k,axis=1)>.5]; u=k[:30].copy(); u0=u.copy(); u0[:,0]=0; up=u.copy(); up[:,0]=np.pi; n=.01*u/np.linalg.norm(u,axis=1)[:,None]
S={'любые':k,'k0=0':u0,'k0=pi':up,'рядом с (pi,pi,pi)':np.pi-abs(n),'рядом с (pi,pi,0)':np.array([np.pi,np.pi,0])-n,'рядом с (pi,0,0)':np.array([np.pi,0,0])-n}
for nm,q in S.items():
    for half,cols in ((0,None),(1,'w'),(1,'y')):
        print(nm,'полуразность, '+{'w': 'связь', 'y': 'y'}[cols] if half else 'полусумма, y',' '.join('L%d %.1e/%.1e'%(L,np.median(g),g.max()) for L in (0,1,2) for g in [gain(q[:30],L,half,cols)]),flush=True)
