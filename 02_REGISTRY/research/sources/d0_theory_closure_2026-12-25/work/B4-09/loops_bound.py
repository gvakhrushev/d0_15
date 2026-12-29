"""К SMOOTH_RU.md. Наименьшая W в разложении M' = W* A + A* W, где M строки одного уровня, M' их производная по реперу, A есть M вместе с линейными обходами. Для сравнения то же без обходов.
Запуск: loops_bound.py make ПАПКА РЕПЕР НАПРАВЛЕНИЕ  (пять массивов K{репер}{направление}{0..4}.npz, центр 0), затем loops_bound.py ПАПКА РЕПЕР НАПРАВЛЕНИЕ."""
import sys, os, itertools, warnings
import numpy as np
from four_chain import REP, stencil
from smooth_inverse import S as SS, SG, HALF, PI
warnings.filterwarnings('ignore'); STEP = (0, 4e-3, -4e-3, 2e-3, -2e-3)
if sys.argv[1] == 'make':
    D, r, q = sys.argv[2], int(sys.argv[3]), int(sys.argv[4]); rg = np.random.default_rng(100 + q); E = REP[r](); F = E @ rg.normal(size=(4, 4)); F /= np.linalg.norm(F, 2)
    for i, d in enumerate(STEP):
        o = f'{D}/K{r}{q}{i}.npz'
        if not os.path.exists(o): np.savez(o, E=E + d * F, F=F, J=stencil(E + d * F)[1])
    sys.exit()
D, r, q = sys.argv[1:4]; tag = f'репер {r}, направление {q}:'; J0, *J = [np.load(f'{D}/K{r}{q if i else 0}{i}.npz')['J'] for i in range(5)]; dJ = (4 * (J[2] - J[3]) / 4e-3 - (J[0] - J[1]) / 8e-3) / 3
def mat(J,k): M=np.tensordot(np.exp(-1j*k@SS.T),J,1); f=np.exp(1j*k@HALF.T); return M*f[:,None]*f.conj()[:,:,None]*SG[:,None]
def loops(k):
    t=2j*np.sin(k/2); O=np.zeros((len(k),36,45),complex); i=0
    for r in range(4):
        for u in range(r):
            for p in range(6): O[:,i,17+6*u+p]=t[:,r]; O[:,i,17+6*r+p]=-t[:,u]; i+=1
    return O
def W(k,aug):
    M,Dm=mat(J0,k),mat(dJ,k); M=(M+M.conj().swapaxes(1,2))/2; Dm=(Dm+Dm.conj().swapaxes(1,2))/2; Q=M@M
    if aug: O=loops(k); Q=Q+O.conj().swapaxes(1,2)@O
    s,u=np.linalg.eigh(Q); s=np.sqrt(abs(s)); D=u.conj().swapaxes(1,2)@Dm@u; q=s<1e-7*s[:,-1:]; kk=q[:,:,None]&q[:,None]; h=s[:,:,None]**2+s[:,None]**2; z=np.where(kk,0,D*s[:,:,None]/np.where(kk,1,h)); return np.linalg.norm(z,2,axis=(1,2)),abs(np.where(kk,D,0)).max((1,2))
rg=np.random.default_rng(4); k=rg.uniform(-PI,PI,(4000,4))
for a in (0,1): z,w=W(k,a); print(tag,'с обходами' if a else 'без обходов','медиана %.1f 99%% %.0f наиб %.0f ядро %.0e'%(np.median(z),np.quantile(z,.99),z.max(),w.max()),flush=True)
res=[]
for c in itertools.product('0px',repeat=4):
    if c in (tuple('0000'),): continue
    u=rg.uniform(.4,2.7,(16,4))*rg.choice([-1,1],(16,4)); k=np.where(np.array(c)=='p',PI,np.where(np.array(c)=='0',0,u)); d=rg.normal(size=(16,4)); d/=np.linalg.norm(d,axis=1)[:,None]; res.append((''.join(c),[W(k+x*d,1)[0].max() for x in (.1,.03,.01,.003)],[W(k+x*d,0)[0].max() for x in (.1,.03,.01,.003)]))
for j,n in ((1,'с обходами'),(2,'без')): print(n,'наиб по множествам на 4 расстояниях',np.max([r[j] for r in res],0).round(0),'худшие',sorted(((r[j][-1].round(0),r[0]) for r in res),reverse=True)[:5])
