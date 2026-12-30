"""Post-hoc sensitivity on the unchanged clean GWOSC selection. Python 3.11, numpy.
Run from the pinned main tree. This is no independent new detector data set.
"""
if not __debug__:
    raise SystemExit("Run without -O or PYTHONOPTIMIZE")
import csv, json, math
from pathlib import Path
import numpy as np
p=Path('05_EXPERIMENTS/GWOSC/ligo_current_mass_defect_results.csv')
rows=list(csv.DictReader(p.open()))
assert len(rows)==len(set(r['event_name'] for r in rows))==315
def col(k):
    return np.array([float(r[k]) for r in rows])
m1,m2,x=[col(k) for k in ('m1_source','m2_source','chi_eff')]
eta=m1*m2/(m1+m2)**2
obs=1-col('final_mass_source')/(m1+m2)
labels=np.array([r['catalog'] for r in rows])
p0=(math.sqrt(5)-1)/2
def predict(c):
    xi=eta*(3/8+c*(4*eta-1)+x/8+x**2/3)
    assert np.all((0<=xi)&(xi<1))
    return 1-np.sqrt(1-xi)
d0,half,spin=predict(p0),predict(0.5),predict(0)
assert max(abs(d0-col('loss_frac_d0')))<1e-11
assert max(abs(obs-col('loss_frac_obs')))<1e-11
def scores(y,pred):
    d=pred-y
    return {'rmse':float(np.sqrt(np.mean(d**2))),'mae':float(np.mean(abs(d))),
            'bias':float(np.mean(d))}
controls={'D0':d0, 'no_term':spin,'half':half}
# Leave one entire catalogue release out. Same regressors for all folds, no refit on held-out rows.
# A common baseline is fit on the other releases only. The regressor basis is exploratory.
features=np.column_stack([np.ones_like(x),eta,x])
linear=np.full_like(x,np.nan)
average=np.full_like(x,np.nan)
# Additional control for the specific coefficient, fitted using only the other releases.
# 0 <= k <= 1. Fit on the training domain. No clipping or dropping invalid predictions.
from scipy.optimize import minimize_scalar
base=3/8+x/8+x**2/3
def coef_fit(mask):
    bound=min(1., np.min(base[mask & (eta<.25)]/(1-4*eta[mask & (eta<.25)])))
    def fun(k):
        z=eta[mask]*(base[mask]+k*(4*eta[mask]-1))
        return np.mean((1-np.sqrt(1-z)-obs[mask])**2)
    opt=minimize_scalar(fun, bounds=(0.,bound),method="bounded",options={"xatol":1.e-12})
    assert opt.success
    return float(opt.x)
fitted=np.full_like(x,np.nan)
folds={}
for label in sorted(set(labels)):
    test=(labels==label)
    assert test.sum()>0 and np.isfinite(linear[test]).sum()==0
    beta,_,rank,_=np.linalg.lstsq(features[~test],obs[~test],rcond=None)
    assert rank==3
    average[test]=obs[~test].mean()
    linear[test]=features[test]@beta
    k=coef_fit(~test)
    evaluated=eta[test]*(base[test]+k*(4*eta[test]-1))
    failed=int(np.sum((evaluated<0)|(evaluated>=1)))
    if not failed:
        fitted[test]=1-np.sqrt(1-evaluated)
    folds[label]={'n':int(test.sum()),'k':k,'invalid_k':failed,
                  'fitted_rmse':None if failed else scores(obs[test],fitted[test])['rmse'],'coefficients':beta.tolist(),
        'rmse':{name:scores(obs[test],z[test])['rmse'] for name,z in
        dict(controls,linear=linear,mean=average).items()}}
assert np.isfinite(linear).all()
res={'n':len(rows),'releases':folds,
    'pooled_out_of_release':{name:scores(obs,z) for name,z in
        dict(controls,linear=linear,mean=average).items()}}
res["fitted_coefficient_out_of_release"]=scores(obs,fitted) if np.isfinite(fitted).all() else None
# Algebraic domain at zero spin: xi >= 0 iff eta >= (1 - 3/(8p))/4.
critical=(1-3/(8*p0))/4
q=(1-2*critical-math.sqrt(1-4*critical))/(2*critical)
eta0=30*3/(30+3)**2
xi0=eta0*(3/8+p0*(4*eta0-1))
assert xi0<0 and 0.1<q and np.isclose(q/(1+q)**2,critical)
res['zero_spin']={'eta_min':critical,'min_smaller_to_larger_mass_ratio':q,'xi_at_30_3':xi0}
print(json.dumps(res,indent=2))
