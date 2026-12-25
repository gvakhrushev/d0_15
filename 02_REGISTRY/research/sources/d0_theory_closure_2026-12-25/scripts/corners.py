import sys; sys.path.insert(0,'.')
import numpy as np, itertools
from concurrent.futures import ProcessPoolExecutor
from lattice_spectrum import hess,Fast
def job(z): return z,int((np.abs(np.linalg.eigvalsh(hess(np.pi*np.array(z,float),signs=[(1,1)])))<1e-10).sum())
if __name__=='__main__':
    F=Fast(); g=np.array([1,-1,-1,-1])
    with ProcessPoolExecutor(4) as ex: r=dict(ex.map(job,itertools.product((0,1),repeat=4)))
    gen=int((np.abs(np.linalg.eigvalsh(hess(np.array([1.3,.4,-.7,.9]),signs=[(1,1)])))<1e-10).sum())
    print('угол зоны (в pi) : нулевых направлений из 74 | принятая сумма 4 знаков | только s=u=+ | sum g_mm z_m')
    for z in r: print(z,int((np.abs(np.linalg.eigvalsh(F(np.pi*np.array(z))))<1e-10).sum()),r[z],int((g*np.array(z)).sum()))
    print('общий импульс, s=u=+ :',gen,'; принятая:',int((np.abs(np.linalg.eigvalsh(F(np.array([1.3,.4,-.7,.9]))))<1e-10).sum()))
