import sys; sys.path.insert(0,'.')
import numpy as np
from lattice_spectrum import *
from disp3 import A,S,F
def Seff(k):
    H=S.T@F(k)@S; a=H[:17,:17];b=H[:17,17:];c=H[17:,17:]
    return a-b@np.linalg.solve(c,b.conj().T)
def broken(k):
    """единственное направление репера вне точного ядра с малым собственным числом: из 4 диффео"""
    X=Seff(k)[:16,:16]; w,v=np.linalg.eigh(X); o=np.argsort(abs(w)); return w[o],v[:,o]
def gauge(k):
    # ожидаемые диффео  de_r = 2i tan(k_r/2) xi^i  и лоренцевы
    G=[]
    for i in D:
        M=np.zeros((4,4),complex); M[i,:]=np.tan(k/2); G.append(M.ravel())
    return np.array(G).T
if __name__=='__main__':
    np.set_printoptions(linewidth=170,precision=4)
    n=np.array([.9,.6,-.4,.5])
    for q in (.4,.2,.1,.05):
        k=q*n; w,v=broken(k); X=Seff(k); d=v[:,9]
        G=gauge(k); r=G.conj().T@X[:16,:16]@G; mix=G.conj().T@X[:16,16]
        print(q,'c-число нарушенного',w[9],'след G+XG',np.linalg.eigvalsh(r),' смешивание G+X_Sigma',abs(mix), 'X_SS',X[16,16].real)
