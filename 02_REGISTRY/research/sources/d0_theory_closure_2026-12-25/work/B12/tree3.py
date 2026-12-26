# косой репер со световой диагональю: наименьшая сумма квадратов разностей на L следующих записях, все 16 половин; для сравнения плоский репер
import sys,chain; from chain import *; from skew import frame; from multiprocessing import Pool; import tree2
def init(e): 
    f=Fr(e,[np.linalg.inv(e)@np.diag([1.,0,0,0])@e]); chain.F=f; tree2.F=f; tree2.SEL=FULL
def one(a): return tree2.cost(*a)
def bound(k0,L,p):
    k0=np.array(k0,float); kk=[k0/2+np.pi*n for n in FULL]; res={k.tobytes():r for k,r in zip(kk,p.map(one,[(k,L-1) for k in kk],chunksize=1))}; old=tree2.cost
    tree2.cost=lambda k,l: res[np.array(k,float).tobytes()] if l==L-1 and np.array(k,float).tobytes() in res else old(k,l)
    b,Q=old(k0,L); tree2.cost=old; F=tree2.F; N=F.ker(k0); V=N@np.linalg.lstsq(N[IX],b,rcond=1e-9)[0]; E=V.conj().T@F.E(k0,0)@V; w,v=np.linalg.eigh(Q); T=v/np.sqrt(np.maximum(w,1e-14)); e=np.linalg.eigvalsh(T.conj().T@(E+E.conj().T)@T/2); return b.shape[1],e[0],e[-1]
if __name__=='__main__':
    e=frame(np.random.default_rng(3),np.array((1,1,1,1.))); print('косой репер, ось (1,1,1,1): частота, L, размер, наименьшая и наибольшая энергия при сумме квадратов разностей 1')
    for nm,fr,ks in (('косой',e,((2.,)*4,(2.4,)*4)),('плоский',np.eye(4),((2.,2,1.5,1.5),))):
        init(fr)
        with Pool(6,init,(fr,)) as p:
            for k in ks:
                for L in (1,2,3): print(nm,k,L,'%d %.3e %.3e'%bound(k,L,p),flush=True)
