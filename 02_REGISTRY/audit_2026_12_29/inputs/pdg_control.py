"""Independent audit of the PDG strict passport. No project imports.
Reads the frozen mass-width file using the column definitions in its header.
"""
from pathlib import Path
from fractions import Fraction as Q
from hashlib import sha256
import json,math,statistics
if not __debug__:raise RuntimeError("No -O")
root=Path('05_EXPERIMENTS/PDG')
p=json.loads((root/'pdg_strict_protocol.json').read_text())
m=json.loads((root/'pdg_dataset_manifest.json').read_text())
data=Path(m['expected_data_path']).read_bytes()
assert sha256(data).hexdigest()==m['sha256']
def holdout(i):
    seed=p['holdout']['seed']
    return int(sha256(f"{seed}:{abs(i)}".encode()).hexdigest()[:12],16)/16**12 < p['holdout']['fraction']
masses={};duplicates=[]
for line in data.decode().splitlines():
    if line.startswith('*') or not line.strip():continue
    field=line[33:51].strip()
    if not field or float(field)<=0:continue
    for pid in line[:32].split():
        i=abs(int(pid));value=float(field)*1000
        if i in masses:duplicates.append(i)
        masses.setdefault(i,value)
fixed=[1,2,3,4,5,6,11,13,15,23,24,25]
assert all(.5<=masses[i]<=200000 for i in fixed)
# Exact block verification, using rational bounds on the irrational base.
def tiling(lo,hi,order):
    assert lo<=hi
    assert lo**3*Q(2)**-4 < Q(1,2) and hi**3*Q(2)**-4 < Q(1,2)
    assert lo**3*Q(2)**16 > 200000
    assert order[0]==(0,0) and order[-1]==(0,-1)
    for k,n in order:
        assert -16<=3+k<=16 and -16<=-4-n<=15-n<=16
    moves=set()
    for (k,n),(l,m) in zip(order,order[1:]):
        d=l-k;u=n-m
        bottom=min(lo**d,hi**d)*Q(2)**u
        top=max(lo**d,hi**d)*Q(2)**u
        assert 1<bottom<=top<Q(105,100)**2
        moves.add((d,u))
    return sorted(moves)
lo=Q(16180339887498,10**13);hi=lo+Q(1,10**13)
assert lo**2-lo<1<hi**2-hi and lo>1
phi=(1+math.sqrt(5))/2
one=[(0,0),(3,2),(6,4),(9,6),(12,8),(2,1),(5,3),(8,5),(11,7),(1,0),(4,2),(7,4),(10,6),(0,-1)]
two=[(0,0),(7,4),(2,1),(9,5),(4,2),(11,6),(6,3),(1,0),(8,4),(3,1),(10,5),(5,2),(0,-1)]
primary=tiling(lo,hi,one)
secondary=tiling(Q(3,2),Q(3,2),two)
def bound(a,b,moves,maximum):
    x=max(max(a**d,b**d)*Q(2)**u for d,u in moves)
    assert x<maximum**2
    return math.sqrt(float(x))-1
out=dict(records_unique=len(masses),duplicates=duplicates,holdout=sum(map(holdout,masses)),
         fundamental_holdout=list(filter(holdout,fixed)),sha256=m['sha256'],
         fixed_ids=fixed,coverage=dict(domain_MeV=[.5,200000],
             phi=bound(lo,hi,primary,Q(103,100)),three_halves=bound(Q(3,2),Q(3,2),secondary,Q(104,100)),
             phi_moves=primary,other_moves=secondary))
assert len(masses)==317 and out['holdout']==55
def diagnose(q,ks):
    # Same target-dependent nearest logarithm selection, with q specified as a control.
    basis=[(n*math.log10(2)+k*math.log10(q)+math.log10(c),
        abs(n)+abs(k)+r,abs(n),abs(k),c,n,k)
        for n in range(-16,17) for k in range(-16,17) for r,c in enumerate(ks,1)]
    residuals={};phases=[]
    for i in fixed:
        t=math.log10(masses[i])
        b=min(basis,key=lambda item:(abs(t-item[0]),*item[1:]))
        pred=10**b[0]
        residuals[i]=abs(pred-masses[i])/masses[i]
        z=math.log(masses[i]/.51099895,q)-b[5]*math.log(2,q)-math.log(b[4],q)
        phases.append(z%1)
        # the integer exponent k disappears under reduction mod 1
        alt=(math.log(masses[i]/pred,q)-math.log(.51099895,q))%1
        assert abs(z%1-alt)<1e-12
    summary={'candidates':len(basis),'median':statistics.median(residuals.values()),
       'maximum':max(residuals.values()),'relative_errors':residuals}
    for name,g in [('train',False),('holdout',True)]:
        vals=[e for i,e in residuals.items() if holdout(i)==g]
        summary[name]={'n':len(vals),'median':statistics.median(vals) if vals else None}
    if q==phi:
        scores=[]
        for k in range(13,18):
            a=phi**(-2)+(phi-1.5)**2-phi**(-k)
            dist=[abs((z-a+.5)%1-.5) for z in phases]
            scores.append((statistics.mean(dist),max(dist),k))
        summary.update(mean_min=min(scores)[2],max_min=min(scores,key=lambda z:(z[1],z[0]))[2],
            delta8=scores,center=(-math.log(.51099895,q))%1)
    return summary
fib=[1,2,3,5,8,13,21,34,55,89,144]
for q,label in ((phi,'phi'),(1.5,'three_halves')):
    out[label]=diagnose(q,fib)
    out[label+'_one']=diagnose(q,[1])
a=out['phi']
assert abs(a['median']-.0009030952)<5e-11 and (a['mean_min'],a['max_min'])==(17,13)
print(json.dumps(out,indent=2))
