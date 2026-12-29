"""Read at failure in the unmodified checker. No tolerance or input is changed."""
import math, sys, traceback
from pathlib import Path
import numpy as np
src=Path('02_REGISTRY/research/sources/d0_primary_full128_information_source_2026-10-20').resolve()
sys.path.insert(0,str(src))
import check_primary_full128_information_source as checker
print("NumPy",np.__version__,np.show_config(mode="dicts")['Build Dependencies']['blas']['name'], flush=True)
try:
    checker.run()
except ArithmeticError as e:
    print(e)
    for fr,line in traceback.walk_tb(e.__traceback__):
        if fr.f_code.co_name=='run' and len(fr.f_locals.get('results',[]))>=5:
            rec=fr.f_locals['results']
            for k in ('Rayleigh_jet','pointer_entropy_eta_jet_nats','coherent_entropy_eta_jet_nats','primitive_port_cost_jet'):
                print(k, 'sum(roles)-uniform',sum(r[k] for r in rec[1:5])-rec[0][k], 'uniform',rec[0][k])
        if fr.f_code.co_name!="evaluate":continue
        t=fr.f_locals
        a=t['flat']
        print('variation',t['variation'],'parameter',t['parameter'],'shape',a.shape,'dtype',a.dtype)
        print('trace(V@V.T)-1',float(np.trace(t['gram']))-1)
        print('np.sum(V**2)-1',float(np.sum(a*a))-1)
        print('fsum(V**2)-1',math.fsum((a*a).flat)-1)
        print('fsum of row dot products -1',math.fsum(v.dot(v) for v in a)-1)
    raise
print("PASS unmodified arithmetic with this build")
