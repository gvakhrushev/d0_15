"""Enclose all Core13 radii over the Cartesian product of the quoted mass intervals.
Independent interval calculation in real arithmetic using python-flint (Arb).
It includes all exact ties for the nearest lattice coordinate and all
representations of tied lattice values, even if the legacy rule breaks them.
"""
if not __debug__:
    raise SystemExit("Run without -O or PYTHONOPTIMIZE")
import json, itertools as it, hashlib, sys
from pathlib import Path
from flint import arb,ctx
ctx.prec=172
folder=Path('05_EXPERIMENTS/PDG')
raw=(folder/'data/mass_width_2025.mcd').read_bytes()
assert hashlib.sha256(raw).hexdigest()=='7073c02222f08c19f5c40e422c5a54e9f9a75622b9e10b1b64096144e262d4b5'
spec=json.loads((folder/'core13_geometry_protocol.json').read_text())
order=[0]+spec['legacy_core_pdgids'][1:]
assert order==[0,5,1,15,24,13,3,4,23,11,2,6,25]
boxes={};nominal={}
for line in raw.decode().splitlines():
    if not line.strip() or line.startswith('*'):continue
    for pid in map(int,line[:32].split()):
        if pid not in order:continue
        m,pos,neg=[arb(line[i:j].strip())*1000 for i,j in [(33,51),(52,60),(61,69)]]
        assert pos>0 and neg<0 and pid not in boxes
        nominal[pid]=m
        boxes[pid]=(m+neg).union(m+pos)
assert len(boxes)==12
phi=(1+arb(5).sqrt())/2
delta=phi-arb(3)/2
offset=(arb(2)**23*(2*arb.pi())**3*phi**(arb(233)/4)/arb("0.51099895")).log_base(10)/delta
classes={}
for n,k,c in it.product(range(-16,17),range(-16,17),(1,2,3,5,8,13,21,34,55,89,144)):
    key=(n+(c&-c).bit_length()-1,k,c//(c&-c))
    classes.setdefault(key,set()).add(abs(n))
g=sorted([(arb(2)**i*phi**j*odd,ns) for (i,j,odd),ns in classes.items()],key=lambda p:float(p[0]))
assert all(g[i][0]<g[i+1][0] for i in range(len(g)-1))
# Sorted boundaries of the cells for distance in log mass. The entire input
# range is strictly inside the outermost cells.
b=[(a[0]*c[0]).sqrt() for a,c in zip(g,g[1:])]
def H(m):return offset+m.log_base(10)/delta
def reduce(m):
    h=H(m)
    return h-13*round(float(h-6)/13)
ref=reduce(boxes[3])
assert ref>0 and ref<13
lo13=arb(13)/2
def cells(idx,query=None):
    pid=order[idx-1]
    if pid==0:
        assert abs(ref)<lo13
        return [(0,arb(0))]
    mass=boxes[pid] if query is None else query
    assert b[0]<mass and mass<b[-1]
    # This same branch works throughout the full interval. No dependence
    # of the lifted coordinates on the exact strange mass within its box.
    assert abs(reduce(mass)-ref)<lo13
    ans=[]
    for j in range(1,len(g)-1):
        if mass<b[j-1] or mass>b[j]:continue
        interval=mass.intersection(b[j-1].union(b[j]))
        y=reduce(interval)
        assert abs(y-ref)<lo13
        ans.extend((abs(n),y) for n in sorted(g[j][1]))
    assert ans
    return ans
by_id={i:cells(i) for i in range(1,14)}
def radius(data):
    # The fitted centre solves 2 * sum(w w^T) * h = sum(w |w|^2) for centred w.
    n=len(data)
    mx=arb(sum(x for x,y in data))/n
    my=sum(y for x,y in data)/n
    v=[(arb(x)-mx,y-my) for x,y in data]
    # Eliminate x first. Evaluate the Schur complement as a sum of squares
    # since the C circle is much more sensitive than the other two.
    xx=sum(x*x for x,y in v);xy=sum(x*y for x,y in v)
    assert xx>0
    squares=[x*x+y*y for x,y in v]
    offset=xy/xx
    residual=[y-offset*x for x,y in v]
    yy=sum(t*t for t in residual)
    if not yy>0:return None
    hy=sum(t*s for t,s in zip(residual,squares))/(2*yy)
    hx=sum(x*s for (x,y),s in zip(v,squares))/(2*xx)-offset*hy
    r2=sum(squares)/n+hx*hx+hy*hy
    if not r2>0:return None
    return r2.sqrt()
def hull(vs):
    a=min(v.lower() for v in vs)
    b=max(v.upper() for v in vs)
    return a.union(b)
def split(data):
    i=max(range(len(data)),key=lambda k:float(data[k][1].rad()))
    x,y=data[i]
    for end in (y.lower(),y.upper()):
        yield data[:i]+((x,end.union(y.mid())),)+data[i+1:]
def enclose(v):return [str(v.lower()),str(v.upper())]
report={'precision':ctx.prec}
central={i:cells(i,nominal.get(order[i-1])) for i in by_id}
assert all(len(a)==1 for a in central.values())
def bound(group,grid,threshold):
    todo=[(t,0) for t in it.product(*(grid[i] for i in spec["shell_defs"][group]))]
    n=0
    rs=[]
    while todo:
        t,d=todo.pop();r=radius(t)
        n+=1
        if r is None or r.rad()>threshold:
            assert d<25 and n<500000,(group,d,n)
            todo.extend((p,d+1) for p in split(t))
        else:rs.append(r)
    return hull(rs),n
# A and B do not need conditioning on C.
A,na=bound('A',by_id,arb("0.06"))
B,nb=bound('B',by_id,arb("0.006"))
r1=A/(phi**2*B)
assert r1>arb("0.5") and r1<arb("1.5")
report['AB']={'A':enclose(A),'B':enclose(B),'ratio':enclose(r1),'steps':[na,nb]}
print('A/B accepted',report['AB'],flush=True)
# Split C by x coordinates, then enclose all y choices within each pair.
pairs=[]
for x2,x3 in it.product(*[sorted({x for x,y in by_id[i]}) for i in (2,3)]):
    subset=dict(by_id)
    for i,m in [(2,x2),(3,x3)]:
        subset[i]=[(x,y) for x,y in by_id[i] if x==m]
    C,n=bound("C",subset,arb("0.50"))
    r=C/(phi**4*B)
    good=r>arb("0.5") and r<arb("1.5")
    bad=r<arb("0.5") or r>arb("1.5")
    pairs.append(dict(x2=x2,x3=x3,r=enclose(r),good=good,bad=bad,steps=n))
    print(x2,x3,n,float(r.lower()),float(r.upper()),good,bad,flush=True)
report['pairs']=pairs
# Include all possible cells in every individual mass test, other masses nominal.
single=[]
for i in spec['shell_defs']['C']:
    test=dict(central);test[i]=by_id[i]
    C,n=bound("C",test,arb("0.35"))
    r=C/(phi**4*B)
    single.append(dict(index=i,steps=n,ratio=enclose(r)))
    assert r>arb("0.5") and r<arb("1.5"), (i,r)
report['one_input']=single
def witness(m_b,m_d,m_t="172560",m_h="125200"):
    choices=dict(central)
    for pid,mass in [(5,m_b),(1,m_d),(6,m_t),(25,m_h)]:
        if not mass:continue
        assert boxes[pid].contains(arb(mass))
        idx=order.index(pid)+1
        choices[idx]=cells(idx,arb(mass))
        assert len(choices[idx])==1
    R=[radius([choices[i][0] for i in spec['shell_defs'][key]]) for key in "ABC"]
    ratio=R[0]/(R[1]*phi**2),R[2]/(R[1]*phi**4)
    return dict(b=m_b,d=m_d,t=m_t,H=m_h,absexp=[choices[i][0][0] for i in (2,3)],radii=list(map(enclose,R)),ratios=list(map(enclose,ratio)),
                passed=all(v>arb('0.5') and v<arb('1.5') for v in ratio))
report['witnesses']=[witness(b,d) for b,d in it.product(["4183","4184"],["4.70","4.65"])]
assert [w['passed'] for w in report['witnesses']]==[True,True,True,False]
print('2-input witness',[(w['absexp'],[round(float(arb(t[0])),6) for t in w['ratios']],w['passed'])for w in report['witnesses']])
assert len(pairs)==12
assert {(p['x2'],p['x3']) for p in pairs if not p['good']}=={(16,9),(16,11)}
assert {(p['x2'],p['x3']) for p in pairs if p['bad']}=={(16,11)}
report['mixed_cell']=[witness('4184','4.769'),witness('4184','4.769','172850','125300')]
assert [item['passed'] for item in report['mixed_cell']]==[False,True]
print("Cell (16,9) has both outcomes", [w["ratios"][1][0] for w in report["mixed_cell"]])
report['coverage']={i:sorted(set(x for x,_ in choices)) for i,choices in by_id.items()}
Path(__file__).with_suffix('.json').write_text(json.dumps(report,indent=2)+'\n')
