"""Pinned Track 18 heat formulas. No edits or changes to the original sample.
Compare a fixed and growing cutoff, with an exact integral error certificate.
"""
if not __debug__:
    raise SystemExit("Run without -O or PYTHONOPTIMIZE")
import sys,math,json,runpy,subprocess
from pathlib import Path
p=Path('04_CERTIFICATES/vp_track18_noncomm_propinquity_heattrace.py')
assert subprocess.check_output(['git','rev-parse','HEAD']).decode().strip()=='d14a951819a725520564b857144cb695578c2fcd'
s=runpy.run_path(str(p))
Z,S,Z0=s['heat_car'],s['heat_1d'],s['heat_car_no_zero']
rows=[]
for t in (.01,.005,.002,.0005,.0001,1e-5,1e-6,1e-8):
 k=40
 val=(4*math.pi*t)**2*Z(k,t)
 ks=math.ceil(1/math.sqrt(t))
 growing=(4*math.pi*t)**2*Z(ks,t)
 bound=200*math.exp(-1/(4*t))+1e-11
 ok=abs(val-16)<bound
 assert (t not in (.01,.005,.002)) or ok
 actual=math.sqrt(t)*S(k,t)
 target=math.erf(2*math.pi*k*math.sqrt(t))/(2*math.sqrt(math.pi))
 # For decreasing g, left and right rectangles bound its integral.
 assert abs(actual-target)<=math.sqrt(t)+1e-14
 rows.append(dict(t=t,K=k,scaled=val,original_numerical_bound=bound,within_bound=ok,
      scaled_growing=growing,Kgrowing=ks,sqrt_t_heat=actual,truncated_integral=target))
assert not rows[-1]['within_bound'] and rows[-1]['scaled']<.0001
# The product computation removes every axis hyperplane. Compare a single removed origin.
t=.01; K=40
r={'one_origin_removed':Z(K,t)-16,'all_coordinate_hyperplanes_removed':Z0(K,t)}
assert r['one_origin_removed']>r['all_coordinate_hyperplanes_removed']
print(json.dumps({'rows':rows,'zero_removal_t_0.01':r},indent=2))
