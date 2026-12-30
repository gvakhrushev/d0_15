"""Independent re-read of the GBT table, ESPRESSO and DESI radial inputs.
The sensitivity calculation freezes the original drift observable and
exclusion threshold. The delete-one and ellipsoid controls are retrospective.
"""
if not __debug__:
    raise SystemExit("Run without -O or PYTHONOPTIMIZE")
import json,csv,hashlib,tarfile,math,re
from pathlib import Path
from fractions import Fraction as F
from decimal import Decimal as D
from statistics import NormalDist
source=Path('05_EXPERIMENTS/REDSHIFT_DRIFT')
m=json.loads((source/'d0_rd_01_manifest.json').read_text())
def verify(path,expected):
    assert hashlib.sha256(Path(path).read_bytes()).hexdigest()==expected
    return Path(path)
def tex(which,name):
    f=m['sources'][which]
    with tarfile.open(verify(f['local_path'],f['sha256'])) as t:
        return t.extractfile(name).read().decode()
rows=list(csv.DictReader(verify(m['data_local_path'],m['data_sha256']).open()))
main=[r for r in rows if r['role']=='primary']
assert len(main)==11
low=tex(0,'ms-emulapj.tex')
hi=tex(1,'ESPRESSO_DRIFT_3.tex')
gbt=[s for s in low.splitlines() if s.startswith(r'{\bf ') and '&' in s]
assert len(gbt)==10
def val(s):
    t=s.replace('$-$','-').replace('$','').replace(r'\times10^{','e').replace('}','').replace('\\','').strip()
    ms=re.fullmatch(r'([-+0-9.]+)\(([0-9.]+)\)(e-?\d+)?',t)
    assert ms,t
    return tuple(D(x+(ms.group(3) or '')) for x in ms.groups()[:2])
for row,raw in zip(main,gbt):
    seq=[s.strip() for s in raw.split('&')]
    key=seq[0][5:-1].replace('$-$','-').replace(' ','_')
    assert row['object']==key,(key,row['object'])
    datum=[D(seq[1].split('(')[0]),D(seq[5]),*val(seq[6]),*val(seq[7])]
    assert datum==[D(row[k]) for k in ('z','baseline_days','dotz_per_year','sigma_dotz_per_year','dv_mps_per_year','sigma_dv_mps_per_year')]
mjds=[D(s) for s in re.findall(r'&\s*(\d{5}\.\d+)\s*&',hi)]
baseline=max(mjds)-min(mjds)
for r in rows[10:]:
    assert ('z='+r['z']) in hi
    # Diagnostic: store the mismatch. The original table remains the reference.
    assert D(r['baseline_days'])-baseline==D('0.00000017')
    plain=hi.replace(' ','')
    assert (r['dv_mps_per_year']+r'\pm'+r['sigma_dv_mps_per_year']) in plain
    assert (str((D(r['dotz_per_year'])*10**8).normalize())+r'\pm'+str((D(r['sigma_dotz_per_year'])*10**8).normalize())) in plain
def direct(table):
    w=[F(t['sigma_dv_mps_per_year'])**-2 for t in table]
    mean=sum(v*F(t['dv_mps_per_year']) for t,v in zip(table,w))/sum(w)
    sigma=math.sqrt(1/sum(w))
    upper=float(mean)+NormalDist().inv_cdf(.999)*sigma
    prob=NormalDist().cdf(float(mean)/sigma)
    return dict(n=len(w),A=float(mean),sigma=sigma,prob=prob,bound=upper,
        yr_per_tick=(299792458*math.log((1+math.sqrt(5))/2)/upper if upper>0 else None),
        weights={r['object']:float(t/sum(w)) for t,r in zip(w,table)})
drop={v['object']:direct([r for r in main if r is not v]) for v in main}
reference=json.loads((source/'d0_rd_01_verdict.json').read_text())
fit=direct(main)
assert abs(fit['A']-reference['leg_b_continuous_si_bridge']['joint_unrestricted_A_mps_per_year'])<1e-12
sep=min((math.sqrt(5)-1)/2*(1+float(r['z']))*365.25/float(r['baseline_days'])/(abs(float(r['dotz_per_year']))+5*float(r['sigma_dotz_per_year'])) for r in main)
assert abs(sep-reference['leg_a_literal_discrete_tick']['minimum_separation_factor'])<1e-8
# D_H/rd, independent radial subset via the covariance (not marginal precision).
dirpath=Path("05_EXPERIMENTS/_EXTERNAL_DATA_CACHE/desi_bao")
def bao(key,digest):
    f=verify(dirpath/('desi_gaussian_bao_ALL_GCcomb_'+key+'.txt'),digest)
    return [r.split() for r in f.read_text().splitlines() if r and not r.startswith('#')]
entries=bao('mean','9ac154ab583ce759c0f7eef3c978c7c70a6ead2d18774caceadf1a350a640585')
cov=bao('cov','252a143274c8a07c78694c119617d36594f6d7965d00319ca611c6ffb886e509')
I=[i for i,(_,_,key) in enumerate(entries) if key=='DH_over_rs']
assert len(I)==6 and all(F(cov[i][j])==0 for i in I for j in I if i!=j)
V={F(entries[i][0]):((1+F(entries[i][0]))*F(entries[i][1]),(1+F(entries[i][0]))**2*F(cov[i][i])) for i in I}
W=sum(1/v for x,v in V.values())
C=sum(x/v for x,v in V.values())/W
chi=sum((x-C)**2/v for x,v in V.values())
x,a=V[F('0.934')];y,b=V[F('2.33')]
assert (x,y,a,b)==(F('1.934')*F('17.64149464'),F('3.33')*F('8.631545674846294'),
                     F('1.934')**2*F('0.0404183878'),F('3.33')**2*F('0.0102136194'))
c=F('1.09')
assert x>c*y and (x-c*y)**2>25*(a+c*c*b)
assert x-y>F('2.58') and (x-y-F('2.58'))*400>F('36.2')*F('30.5')
assert 25*(a+b)<F('2.58')**2
s=F(25,2)
# Finite rational upper bound on the chi6 tail, using a lower sum for exp.
upper=(1+s+s*s/2)/sum(s**i/math.factorial(i) for i in range(33))
assert upper<F('0.000342')
radial=dict(radial_transformed=[dict(z=float(z),x=float(u),error=math.sqrt(v)) for z,(u,v) in V.items()],
            C=float(C),chi2=float(chi),tail6_at25=math.exp(-s)*float(1+s+s*s/2),tail_verified_upper=float(upper))
assert 132.013<chi<132.014
source_check={}
for label,years in [('stored',D(main[-1]['baseline_days'])/D('365.25')),('extreme_MJD',baseline/D('365.25')),('epoch_means',D('1.96'))]:
 r=main[-1]
 f=(math.sqrt(5)-1)/2*(1+float(r['z']))/float(years)/(abs(float(r['dotz_per_year']))+5*float(r['sigma_dotz_per_year']))
 assert f>sep
 source_check[label]=dict(years=float(years),factor=f)
out=dict(ESPRESSO=source_check,GBT_rows=len(gbt),MJD_span=str(baseline),joint=fit,GBT=direct(main[:-1]),drop=drop,
         literal_min=sep,radial=radial)
print('Joint',fit['A'],fit['sigma'],fit['prob'],fit['yr_per_tick'])
print('After deletion',[(a,round(b['A'],4),round(b['prob'],6)) for a,b in drop.items()])
print('Weights',sorted(fit['weights'].items(),key=lambda x:-x[1])[:3])
print(radial)
Path(__file__).with_suffix('.json').write_text(json.dumps(out,indent=2)+'\n')
