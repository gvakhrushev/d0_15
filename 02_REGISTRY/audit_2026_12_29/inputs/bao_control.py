"""Retrospective shape sensitivity. Read only the official hash-pinned DESI tables.
No import of D0's data parser, distance routine, quadrature or score."""
import hashlib,json
from pathlib import Path
import numpy as np
from scipy.optimize import minimize_scalar
if not __debug__:raise RuntimeError('Run without -O')
D=Path('05_EXPERIMENTS/_EXTERNAL_DATA_CACHE/desi_bao')
def official(kind,expected):
    p=D/('desi_gaussian_bao_ALL_GCcomb_'+kind+'.txt')
    assert hashlib.sha256(p.read_bytes()).hexdigest()==expected
    return p
f=official('mean','9ac154ab583ce759c0f7eef3c978c7c70a6ead2d18774caceadf1a350a640585')
g=official('cov','252a143274c8a07c78694c119617d36594f6d7965d00319ca611c6ffb886e509')
z,y,k=np.loadtxt(f,dtype=str,skiprows=1).T
z=z.astype(float);y=y.astype(float)
cov=np.loadtxt(g)
assert cov.shape==(13,13) and np.all(cov.T==cov) and min(np.linalg.eigvalsh(cov))>0
W=np.linalg.inv(cov)
assert np.max(abs(cov[z[:,None]!=z[None,:]]))==0
phi=(1+np.sqrt(5))/2;delta=(np.sqrt(5)-2)/2;half=np.sqrt(10)/40
om0=0.31559480312316
def windows(t,shift=0):
    a,b=np.log1p(phi*(np.array([.5-half,.5+half])+shift))
    def correction(w):
        x=np.log1p(w)
        return delta/np.sqrt(5)*(np.exp(-.5*((x-a)/delta)**2)-(.5+half)*np.exp(-.5*phi*((x-b)/delta)**2))
    return correction(t)-correction(0)*np.exp(-(phi**5*t)**2)
def shape(om,amp,shift=0,order=96):
    xx,ww=quadrature[order]
    def d(t):return np.exp(-amp*windows(t,shift))/np.sqrt(1+om*((1+t)**3-1))
    radial=d(z)
    t=z[:,None]*(xx+1)/2
    integral=z*np.sum(d(t)*ww,axis=1)/2
    return np.select([k=='DV_over_rs',k=='DM_over_rs',k=='DH_over_rs'],[
        np.cbrt(z*integral**2*radial),integral,radial],default=np.nan)
quadrature={n:np.polynomial.legendre.leggauss(n) for n in [96,128]}
all_rows=np.ones(len(z),bool)
def score(om,amp,train=all_rows,shift=0):
    v=shape(om,amp,shift)
    assert np.all(np.isfinite(v))
    a=v[train];u=y[train];P=W[np.ix_(train,train)]
    scale=float((u@P@a)/(a@P@a))
    assert scale>0
    resid=y-scale*v
    parts={str(t):float(resid[z==t]@W[np.ix_(z==t,z==t)]@resid[z==t]) for t in sorted(set(z))}
    evalonly=sum(value for key,value in parts.items() if not train[z==float(key)][0])
    return {'scale':scale,'matter_fraction':float(om),'shape_score':sum(parts.values())-evalonly,
        'heldout':evalonly,'parts':parts}
def fit(amp,mask,free):
    if not free:return score(om0,amp,mask)
    r=minimize_scalar(lambda a:score(a,amp,mask)['shape_score'],method='bounded',bounds=(.05,.65),options={'xatol':1e-12})
    assert r.success and .051<r.x<.649
    return score(r.x,amp,mask)
results={}
for amp,title in [(0,'flat'),(1,'two_windows')]:
    assert np.max(abs(shape(om0,amp)-shape(om0,amp,order=128)))<1e-12
    for free in (False,True):
        obj=fit(amp,all_rows,free)
        leave={str(x):fit(amp,z!=x,free) for x in sorted(set(z))}
        obj['group_test_scores']={key:t['heldout'] for key,t in leave.items()}
        obj['group_test_total']=sum(obj['group_test_scores'].values())
        obj['group_train_scores']={key:t['shape_score'] for key,t in leave.items()}
        obj['group_train_matter']={key:t['matter_fraction'] for key,t in leave.items()}
        results[title+('_free' if free else '_fixed')]=obj
for name,val in [('flat_fixed',14.413197418),('two_windows_fixed',4.25411208)]:
    assert abs(results[name]['shape_score']-val)<1e-8
for shift,chi in [(-half,9.806711566),(half,10.560009752)]:
    assert abs(score(om0,1,shift=shift)['shape_score']-chi)<1e-8
for case in ('fixed','free'):
    f=results['flat_'+case];t=results['two_windows_'+case]
    results['difference_'+case]={b:{key:t[b][key]-f[b][key] for key in f[b]}
        for b in ('parts','group_train_scores','group_test_scores')}
# A continuously adjustable amplitude is a sensitivity control, never a prediction.
r=minimize_scalar(lambda a:score(om0,a)['shape_score'],bounds=(-2,3),method='bounded')
assert r.success and -1.99<r.x<2.99
results['profile_amplitude_control']={'a':float(r.x),'score':float(r.fun)}
print(json.dumps(results,indent=2,allow_nan=False))
