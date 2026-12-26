# одна световая диагональ (t,t,t,t): общий вид одного соотношения для одиночной волны в переменной u = C Y; тензор энергии
from diag2 import *
def Yn(k,p): N=chain.F.ker(np.array(k,float)); return (N@np.linalg.lstsq(N[IX],p,rcond=1e-9)[0])[17:21]
if __name__=='__main__':
    rng=np.random.default_rng(3); l=np.array((1,1,1,1.)); e=frame(rng,l); gi=np.linalg.inv(e.T@ETA@e)
    ms=[rng.normal(size=(4,4)) for _ in range(5)]; chain.F=Fr(e,ms); kset.__defaults__[0].clear(); 
    for t in (.6,1.3,2.,2.7): 
        ph,g=split(t*l); N=chain.F.ker(t*l); V=N@np.linalg.lstsq(N[IX],ph,rcond=1e-9)[0]; Q=[]
        for i,m in enumerate(ms): G=e.T@ETA@e@m; dg=gi@(G+G.T)@gi; Q.append(V.conj().T@chain.F.E(t*l,i)@V/(l@dg@l))
        print(t,'форма ~ l l P: разброс %.1e'%max(np.linalg.norm(q-Q[0]) for q in Q),'P',np.linalg.eigvalsh(Q[0])/np.sin(t)**2)
        w,u=np.linalg.eigh(Q[0]); Y=Yn(t*l,ph)@u; print('   Y у трёх волн',np.round(np.abs(Y).max(0),4))
