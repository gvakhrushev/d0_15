"""Independent scale elimination, baryon arithmetic and exact charges.
Run from pinned main with Python 3.11+. The data table is CODATA 2022.
https://physics.nist.gov/cuu/Constants/Table/allascii.txt
https://physics.nist.gov/cuu/pdf/all.pdf#page=3
"""
from decimal import Decimal as D, getcontext
from fractions import Fraction as F
from itertools import product
from pathlib import Path
from math import comb
import json,re
if not __debug__:raise RuntimeError("No -O")
getcontext().prec=60
def dec(x):
    y=F(x)
    return D(y.numerator)/D(y.denominator)
src=Path('03_FORMALIZATION/D0/Matter/Book04CoefficientOrigin.lean').read_text()
def cells(name):
    block=src.split('def '+name,1)[1].split('\n\n',1)[0]
    rows=re.findall(r'\.operatorOrigin, \.?(\w+) => ([0-9 /]+)',block)
    return {s:F(v.replace(' ','')) for s,v in rows}
coef=cells('chargedLeptonRatioCoefficient')
exp=cells('chargedLeptonDepthExponent')
assert exp==dict(electron=0,muon=F(1,4),tau=F(1,3))
assert coef['electron']==1
assert cells('chargedLeptonBridgeFactor')=={'_':1}
m,t=coef['muon'],coef['tau']
assert (m,t)==(F('3.8814328681047283'),F('10.3183483253993735'))
meas={'muon':('206.7682827','0.0000046'),'tau':('3477.23','0.23'),
      'proton':('1836.152673426','0.000000032'),'neutron':('1838.68366200','0.00000074')}
mu,um=map(F,meas['muon']);tau,ut=map(F,meas['tau'])
am,at=(mu/m)**4,(tau/t)**3
assert (F(230)/m)**4<60**4<300**3<(F(3100)/t)**3
assert mu+1000*um<230 and tau-1000*ut>3100
def interval(x,u,c,p):
    return [dec(((x+s*u)/c)**p) for s in (-1,1)]
log_gap=(dec(at/am)).ln()
scale=dict(ref=meas,r_mu=dec(m),r_tau=dec(t),
           A_mu=dec(am),A_tau=dec(at),A_ratio=dec(am/at),
           ratio_min=dec(((mu-um)/m)**4/((tau+ut)/t)**3),
           ratio_max=dec(((mu+um)/m)**4/((tau-ut)/t)**3),
           A_mu_one_u=interval(mu,um,m,4),A_tau_one_u=interval(tau,ut,t,3),
           tau_from_mu=dec(t)*dec(am)**(D(1)/3),mu_from_tau=dec(m)*dec(at)**(D(1)/4),
           minimum_multiplicative_gap=(log_gap/7).exp())
# A balance of the two log residuals gives their best maximum at log(A)=(3*log am+4*log at)/7.
# Correct coefficients of log am and log at follow by solving (X−m)/4 = (t−X)/3.
best=(3*dec(am).ln()+4*dec(at).ln())/7
assert abs((best-dec(am).ln())/4-log_gap/7)<D('1e-55')
assert abs((dec(at).ln()-best)/3-log_gap/7)<D('1e-55')
# Nothing is retuned. A different period reading is an additional hypothesis.
for power in (-1,2):
    ratio=(mu**power/m)**4/(tau**power/t)**3
    scale['ratio_at_power_'+str(power)]=dec(ratio)
root=D(5).sqrt();phi=(1+root)/2;delta=(root-2)/2
depth=phi**35*(1+delta/phi-phi**2*delta**3)
scale['if_depth_equals_A']={'depth':depth,'muon':dec(m)*depth**(D(1)/4),'tau':dec(t)*depth**(D(1)/3)}
core=D(2640)+D(1)/72+D(1)/1710720+D(2)/3+delta
assert F(3960,13)+F(3960,13*20*11)==306
pro=core-306
neu=pro+2*D(10).sqrt()+delta
pred={'proton':38*pro.sqrt(),'neutron':38*neu.sqrt(),'muon':D(209)-root}
gaps={}
for name,x in pred.items():
    y,u=map(D,meas[name])
    gaps[name]={'calculated':x,'reference':y,'u_ref':u,'signed_delta':x-y,
                'in_reference_uncertainties':(x-y)/u,'ppm':(x-y)*10**6/y}
gaps['Q_beta_over_e']={'from_model':pred['neutron']-pred['proton']-1,
                        'from_table':D(meas['neutron'][0])-D(meas['proton'][0])-1}
# Cubic coefficients checked polynomially via sparse dictionaries in (a,t,s).
def tensor(rs):
    o={}
    for w,r in zip((6,3,3,2,1,1),rs):
        for x,y,z in product(range(3),repeat=3):
            key=tuple((x,y,z).count(i) for i in range(3))
            o[key]=o.get(key,0)+w*r[x]*r[y]*r[z]
    return {''.join(map(str,k)):v for k,v in o.items() if v}
A=((6,3,3,2,1,1),(3,0,0,1,0,0),(2,1,1,0,0,0))
six=[(1,0,0),(-1,1,0),(-1,-1,0),(-3,0,0),(3,0,1),(3,0,-1)]
five=[*six[:4],(6,0,0),(0,0,0)]
for system in (five,six):
    assert all(sum(w*c for w,c in zip(r,col))==0 for r in A for col in zip(*system))
assert tensor(six)=={'102':18,'120':-18} and tensor(five)=={'300':162,'120':-18}
Y=(1,-4,2,-3,6,0);alt=(1,-3,1,-3,5,1)
for row in (Y,alt):
    assert all(sum(a*b for a,b in zip(r,row))==0 for r in A)
    assert sum(a*b**3 for a,b in zip(A[0],row))==0
assert len({v for y in Y if y for v in (y,-y)})==10
assert comb(5,3)==10
out=dict(scale=scale,ratios=gaps,core=core,lambda_p=pro,lambda_n=neu,
         charges=dict(six=tensor(six),five=tensor(five),rows_times_six=[Y,alt]))
# Fixed PDG 2025 reference edition. Purely conditional readings, no fitting.
z,uz,w,uw,h,uh=map(D,('91.1880','0.0020','80.3692','0.0133','125.20','0.11'))
rw=D('0.7767227212877189').sqrt()
rh=D(2).sqrt()
out['gauge_GeV']=dict(from_Z_W=z*rw,from_Z_H=z*rh,reference=[z,uz,w,uw,h,uh],
    W_gap_in_u_W=(z*rw-w)/uw,H_gap_in_u_H=(z*rh-h)/uh,
    W_one_u_residual=[(z-uz)*rw-(w+uw),(z+uz)*rw-(w-uw)],
    H_one_u_residual=[(z-uz)*rh-(h+uh),(z+uz)*rh-(h-uh)],
    if_sqrt_depth_Z=38*D('0.51099895069')*depth.sqrt()/1000)
print(json.dumps(out,ensure_ascii=False,indent=2,default=str))
