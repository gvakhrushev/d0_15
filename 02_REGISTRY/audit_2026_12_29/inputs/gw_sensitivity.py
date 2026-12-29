"""Second GW check. Inspect outcome-dependent selection and nearby coefficients.
Post hoc, no asymptotic p-values or inference on detector strain. No clipping.
"""
import numpy as np, csv,json,hashlib,math
from pathlib import Path
from collections import Counter
if not __debug__:raise RuntimeError('Run without -O')
file=Path('05_EXPERIMENTS/_EXTERNAL_DATA_CACHE/gwosc/GWTC-v25.json')
data=file.read_bytes()
rows=[];raw=json.loads(data)["events"]
for key,r in sorted(raw.items()):
 m1,m2,mf,spin=(r[k] for k in ('mass_1_source','mass_2_source','final_mass_source','chi_eff'))
 if None in (m1,m2,mf,spin) or (r['far'] is None and r['p_astro'] is None):continue
 assert min(m1,m2,mf)>0 and abs(spin)<=1
 rows.append((key,r['catalog.shortName'],m1,m2,spin,mf))
def fit(rows,total=False):
 cols=list(zip(*rows))
 releases=np.array(cols[1])
 a,b,x,final=(np.array(v,float) for v in cols[2:])
 eta=a*b/(a+b)**2
 if total:
  assert all(raw[r[0]]['total_mass_source_unit']=='M_sun' for r in rows)
  M=np.array([raw[r[0]]['total_mass_source'] for r in rows],float)
  assert np.all(np.isfinite(M)) and min(M)>0
 else:M=a+b
 y=1-final/M
 basis=np.column_stack([eta,eta*(4*eta-1),eta*x,eta*x**2])
 def form(k):return basis@np.array([3/8,k,1/8,1/3])
 def metrics(z,test):
  d=z[test]-y[test]
  return {'rmse':float(np.sqrt(np.mean(d*d))),'mae':float(np.mean(abs(d)))}
 def report(z):
  valid=(z>=0)&(z<1)
  missed=[rows[i][0] for i in np.where(~valid)[0]]
  if missed:return {'invalid':missed}
  loss=1-np.sqrt(1-z)
  return dict(invalid=[],**metrics(loss,np.ones(len(y),bool)),
    per_release={r:metrics(loss,releases==r) for r in sorted(set(releases))})
 results={'D0':report(form((math.sqrt(5)-1)/2))}
 for p,q in [(0,1),(1,2),(2,3),(3,5),(5,8),(8,13),(13,21)]:
  results[f'{p}/{q}']=report(form(p/q))
 # Fit all four coefficients by ordinary least squares in xi using training releases only.
 fitted=np.full_like(eta,np.nan)
 coeff={}
 for r in sorted(set(releases)):
  train=releases!=r
  z=1-(1-y[train])**2
  beta,_,rank,_=np.linalg.lstsq(basis[train],z,rcond=None)
  assert rank==4
  coeff[r]=list(map(float,beta))
  fitted[~train]=basis[~train]@beta
 assert np.isfinite(fitted).all()
 results['four_weights']=report(fitted)
 return dict(n=len(rows),changed=int((np.abs(M-a-b)>1e-8).sum()),negative=int((y<0).sum()),releases=dict(Counter(releases)),comparison=results,coefficients=coeff)
base=[v for v in rows if min(v[2:4])>=3]
clean=[v for v in base if v[5]<=v[2]+v[3]]
with open('05_EXPERIMENTS/GWOSC/ligo_current_mass_defect_results.csv') as f:
 truth=list(csv.DictReader(f))
assert len(rows)==324 and len(clean)==315
assert {r['event_id'] for r in truth}=={r[0] for r in clean}
p0=(math.sqrt(5)-1)/2
# A universal domain obstruction if every positive mass ratio and every nominal spin are allowed.
# min_{|x|<=1} (3/8+x/8+x^2/3) = 93/256 at x=-3/16.
assert abs(3/8-3/128+3/256-93/256)<1e-14
crit=(1-93/(256*p0))/4
assert 0<crit<.25
wide=fit(base)
out={'sha256':hashlib.sha256(data).hexdigest(),'complete':fit(rows),'mass_cut_only':wide,
     'mass_cut_catalog_total':fit(base,True),'clean_catalog_total':fit(clean,True),
     'negative_rows_details':{v[0]:{k:raw[v[0]][k] for k in ('mass_1_source','mass_2_source','total_mass_source','final_mass_source')} for v in base if v[5]>v[2]+v[3]},
     'excluded_by_visible_answer':[v[0]for v in base if v[5]>v[2]+v[3]],
     'clean':fit(clean) if len(clean)!=len(base) else wide,'eta_min_all_spins':crit}
print(json.dumps(out,indent=2))
