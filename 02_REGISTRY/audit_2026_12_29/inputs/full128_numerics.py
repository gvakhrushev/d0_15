"""Independent alternative evaluation. All original inputs, mathematical expressions and
thresholds remain in place. Only summation of the long scalar and Gram products differs.
It is not the unmodified replay, which failed. Run separately from the pinned repo.
"""
import sys, math, json, importlib.util
from pathlib import Path
import numpy as np
if not __debug__:raise RuntimeError('run without -O')
src=Path('02_REGISTRY/research/sources/d0_primary_full128_information_source_2026-10-20').resolve()
sys.path.insert(0,str(src))
import check_primary_full128_information_source as checker
cert=src.parents[1]/'certificates'/'a4d_primary_full128_information_source_check.py'
spec=importlib.util.spec_from_file_location('stock',cert)
stock=importlib.util.module_from_spec(spec)
spec.loader.exec_module(stock)
stock.verify_inputs()
print('Version',np.__version__,'BLAS',np.show_config(mode='dicts')['Build Dependencies']['blas']['name'],flush=True)
old=np.vdot
counters={'long_vdot':0,'long_matmul':0}
def stable_vdot(a,b):
    if a.size<10000:return old(a,b)
    counters['long_vdot']+=1
    terms=a.conjugate().ravel()*b.ravel()
    if np.iscomplexobj(terms):
        return complex(math.fsum(terms.real),math.fsum(terms.imag))
    return math.fsum(terms)
class StableGram(np.ndarray):
    def __matmul__(a,b):
        a0,b0=np.asarray(a),np.asarray(b)
        if a0.shape!=(33,524288) or b0.shape!=(524288,33):return a0@b0
        counters['long_matmul']+=1
        step=1024
        partials=np.stack([a0[:,j:j+step] @ b0[j:j+step,:] for j in range(0,a0.shape[1],step)])
        return np.array([math.fsum(row) for row in partials.reshape(len(partials),-1).T]).reshape(33,33)
fixture=checker.PrimaryFixture
original=fixture.compressed_vectors
def changed(self,*a,**kw):
    v,d,*rest=original(self,*a,**kw)
    return (v.view(StableGram),None if d is None else d.view(StableGram),*rest)
np.vdot=stable_vdot
fixture.compressed_vectors=changed
try:
    output=checker.run()
finally:
    fixture.compressed_vectors=original
    np.vdot=old
    print('summation changes',counters)
stock.verify_inputs()
saved=json.loads((src/'PRIMARY_FULL128_INFORMATION.json').read_text())
assert output['status']=='PASS'
for key in ('carrier','regularization','scope','finite_difference_step','primary_checker_source_sha256'):
    assert output[key]==saved[key],key
def directions(record):return [(c['wave_amplitude'],c['variation']) for c in record['cases']]
assert directions(output)==directions(saved)
assert len(output['cases'])==7
for key in ('Rayleigh_jet','pointer_entropy_eta_jet_nats','coherent_entropy_eta_jet_nats','primitive_port_cost_jet'):
    rec=output['cases']
    print(key,'sum(roles)-uniform',sum(r[key] for r in rec[1:5])-rec[0][key], 'uniform',rec[0][key],
           'max abs deviation from saved',max(abs(r[key]-s[key]) for r,s in zip(rec,saved['cases'])))
print('ALTERNATIVE NUMERICAL CONTROL PASSED with same inputs and thresholds')
