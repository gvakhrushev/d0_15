"""Validate multiplicity and threshold comparisons with Arb enclosures at central masses.
No Gaussian/random-sample assumption. Rounds avoided by certifying inequalities.
Requires core13.py and core13_interval.py to have been run.
"""
if not __debug__:
    raise SystemExit("Run without -O or PYTHONOPTIMIZE")
from pathlib import Path
import json,itertools as it,contextlib,io
from functools import lru_cache
with contextlib.redirect_stdout(io.StringIO()):
    import core13_interval as c
from flint import arb
target=json.loads(Path(__file__).with_name('core13.json').read_text())
original=tuple(tuple(i) for i in c.spec['shell_defs'].values())
assert original==((1,2,3,10,11),(4,5,8,9),(2,3,12,13))
@lru_cache(None)
def fit(g):
    r=c.radius([c.central[i][0] for i in g])
    assert r>0
    return r
phi=c.phi
u=fit(original[0])/(fit(original[1])*phi**2)-1
v=fit(original[2])/(fit(original[1])*phi**4)-1
assert u>abs(v)
def check(g,base):
    A,B,C=map(fit,g)
    r=A/(B*phi**2)
    s=C/(B*phi**4)
    good=r>arb("0.5") and r<arb("1.5") and s>arb("0.5") and s<arb("1.5")
    bad=r<arb("0.5") or r>arb("1.5") or s<arb("0.5") or s>arb("1.5")
    assert good!=bad
    close=(abs(r-1)<u or g[:2]==original[:2]) and abs(s-1)<u
    far=abs(r-1)>u or abs(s-1)>u
    assert close!=far
    base[0]+=1;base[1]+=int(good);base[2]+=int(close)
    if close: base[3]+=int(g[:2]==original[:2])
def unrestricted():
    U=set(range(1,14))-{1,7}
    for pair in it.combinations(sorted(U),2):
        p=set(pair)
        for a in it.combinations(sorted(U-p),2):
            rest=U-p-set(a)
            for t in it.combinations(sorted(rest),2):
                for b in it.combinations(sorted(rest-set(t)),4):
                    yield tuple(sorted((1,)+pair+a)),b,tuple(sorted(pair+t))
def restricted():
    pools=([2,3,8,11,12],[4,6,10],[5,9,13])
    for a,b,d in it.product(*map(it.permutations,pools)):
        perm=dict(zip(it.chain(*pools),a+b+d));perm[1]=1
        yield tuple(tuple(sorted(perm[i] for i in g)) for g in original)
for label,pop in [('unrestricted',unrestricted()),('within_class',restricted())]:
    s=[0]*4
    for g in pop:check(g,s)
    print(label,'tested, accepted, at least as close, tied',s,flush=True)
    assert s[:3]==[target[label][item] for item in ['count','pass_window','at_least_as_close']]
