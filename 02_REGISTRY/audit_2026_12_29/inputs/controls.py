"""Independent audit calculations. Run from the main source tree with Python 3.11+.
All checks use the standard library. Decimal math only for observation comparisons.
"""
from fractions import Fraction as F
from decimal import Decimal as D, getcontext
from itertools import combinations_with_replacement, permutations, product
from collections import defaultdict, Counter
from pathlib import Path
from math import factorial
import csv, json

if not __debug__:
    raise RuntimeError("Run without -O")
getcontext().prec = 55
out = {}

# A total decoder for a required bit exists exactly when the records
# separate the two answer classes. Two extra nuisance states per bit.
q = (0,0,1,1)
def factors(record):
    return any(tuple(d[r] for r in record)==q for d in product(range(2),repeat=3))
records = list(product(range(3),repeat=4))
def separates(r):
    return all(r[i]!=r[j] or q[i]==q[j] for i in range(4) for j in range(4))
assert all(factors(r)==separates(r) for r in records)
out['decoder'] = {'record_maps':len(records), 'admits_decoder':sum(map(factors, records))}

# No uniqueness of an admissible answer law without fixing the predicate.
# Both orderings are deterministic on the same two names.
assert [min((0,1),key=lambda x:(x-u)**2) for u in (0,1)] == [0,1]
# D4 is a noncommutative eight-element candidate. Reflection generates a
# subgroup which is not normal. This checks why the extra requirement matters.
def d4(x,y):
    a,b=x; c,d=y
    return ((a+(-1)**b*c)%4,(b+d)%2)
rot,flip=(1,0),(0,1)
conj = d4(d4(rot,flip),(3,0))
assert d4(rot,flip)!=d4(flip,rot) and conj not in ((0,0),flip)
out['D4_conjugated_reflection']=conj

# Graph controls inside the stated complete tripartite domain only.
def edges(a,b,c):return a*b+b*c+a*c
parts=(9,11,13)
pairs=edges(*parts)
sol = [v for v in combinations_with_replacement(range(1,34),3) if sum(v)==33 and edges(*v)==359]
assert sol==[parts]
assert pairs==359 and 9*11*13==1287
l2=sum(m*(33-m)**2 for m in parts)
assert (l2,l2-2*pairs)==(15708,14990)
# Random walk quotient on the 3 parts. Its eigenvalue 1 is simple.
# Product of the other two eigenvalues = det P = 2abc/((a+b)(b+c)(c+a)).
detP=F(2*9*11*13,22*24*20)
assert detP==F(39,160)
assert 1-4*detP==F(1,40)
out['scene']={'parts':sol,'walks':l2,'edges':pairs,'discriminant':str(1-4*detP)}

# Capacity necessary and sufficient: exhaust permutations of a *second* assignment.
# An answer can change on the last G positions and nowhere else.
tested=0
for m in range(1,8):
    words=defaultdict(list)
    for word in product((0,1),repeat=m):words[sum(word)].append(word)
    for a,b in product(range(m+1),repeat=2):
        for G in range(m+1):
            feasible=bool({x[:m-G] for x in words[a]} & {y[:m-G] for y in words[b]})
            assert feasible==(abs(a-b)<=G)
            tested+=1
out['capacity_cases']=tested
# Same sign convention on all 74 test pairs, never divide by a bare count.
assert 26==16+2+8 and 48==2*24 and 26+48-(24+8)==42
tally=[]
for j in (2,3,4,5,6,7):
    n=4**j; T=n**12*2**j; nd=(n//16)**4; h=F(1,n)
    q=3; D2=3432
    def threshold(width):
        G=576*q*D2*(16*width)**3*nd
        return F(16*G*n**8,32*q*D2*(2*width)**4)
    th=threshold(T)
    assert th==F(9,8*2**j)
    assert threshold(n**12)==F(9,8)
    assert 74*nd*h**4==F(74,16**4)
    assert F(n**60,T**5)==F(1,2**(5*j))
    signed = [(i,sgn) for i in range(74) for sgn in (-1,1)]
    # A known single-coordinate defect on an otherwise zero table.
    # Equality is allowed at n=36, outside the chosen sequence.
    violated = [(i,s) for i,s in signed if abs(s*F(3,16)*(i==66))>th]
    assert violated==([(66,-1),(66,1)] if n>36 else [])
    tally.append({'n':n,'threshold':str(th),'total_weight':str(74*nd*h**4),'flags':violated})
out['row_threshold_arithmetic_only']=tally

# A bounded identification of the full source is needed even when a normalized
# discrepancy tends to zero. Here projection=h, lift=1/h, paid=0, source=1.
for n in (2,16,128):
    h=F(1,n); lift=1/h
    assert lift*h==1 and abs(0-h)*lift==1
out['lift_amplified_error']=1

# Independent rational moments. These are truncation checks, not field equations.
def moment(w,p):
    return 2*sum(c*j**p for j,c in enumerate(w,1))
d1=[F(4,5),F(-1,5),F(4,105),F(-1,280)]
d2=[F(8,5),F(-1,5),F(8,315),F(-1,560)]
assert [moment(d1,p) for p in (1,3,5,7)]==[1,0,0,0]
assert [moment(d2,p) for p in (0,2,4,6,8)]==[F(205,72),2,0,0,0]
assert moment(d1,9)/factorial(9)==-F(1,630)
assert moment(d2,10)/factorial(10)==-F(1,3150)
assert moment([F(1)],2)==2
assert moment([F(3,2),-F(3,20),F(1,90)],8)==72
out['raw_scaling']={'r1_quadratic_error':0,'r3_x8_scaled_error_at_0':72,
                     'r4_first':'-1/630','r4_second':'-1/3150'}

# Independent mismatch in the affine example as printed on main.
def lor(v): return v[0]**2-sum(x*x for x in v[1:])
def eucl(v):return sum(x*x for x in v)
t,s=[1,2,-1,3],[-2,0,4,1]
assert (eucl(t),eucl(s),lor(t),lor(s))==(15,21,-13,-13)
out['affine_negative_control']={'euclidean_sq':[eucl(t),eucl(s)],'lorentz':[lor(t),lor(s)]}

# CODATA, JUNO and NuFIT comparison at the exact editions named in the report.
phi=(1+D(5).sqrt())/2
delta=(D(5).sqrt()-2)/2
pi=D('3.141592653589793238462643383279502884197169399375105820975')
me=D('9.1093837139e-31'); c=D(299792458); planck=D('6.62607015e-34')
length=planck/(38*me*c)
depth=8*phi**99*(1+delta/13)
g=c**3*(length/depth)**2*2*pi/planck
gdiff=(g-D('6.67430e-11'))/D('0.00015e-11')
assert D('-28.46')==round(gdiff,2)
x=D(12)/5
sine=sum((-1)**i*x**(2*i+1)/factorial(2*i+1) for i in range(50))
base=359*phi**-2-phi**-5
sinpart=phi**-17*phi.ln()*sine
alpha=base+phi**-17+sinpart
assert round(alpha,12)==D('137.035999150979')
s12=D(1)/3-2*delta**2;s13=phi**-5/4;s23=D('0.5')+delta/2
assert D('0.487')<s23<D('0.584')
out['measured']={'G':g, 'G_offset_reference_units':gdiff,
     'G_percent':100*(g/D('6.67430e-11')-1),
     'inverse_alpha':alpha, 'sin2theta12':s12,'sin2theta13':s13,'sin2theta23':s23,
     'JUNO_offset':(s12-D('0.3036'))/D('0.0064'),
     'NuFIT13_offset':(s13-D('0.02248'))/D('0.00055')}
for year,ref in ((2018,D('137.035999084')),(2022,D('137.035999177'))):
    # Sensitivity only. Do not treat a fitted detector as a prediction.
    out['measured'][f'alpha_{year}']={'gap_in_u':(alpha-ref)/D('0.000000021'),
                                       'sine_multiplier_to_fit':1+(ref-alpha)/sinpart}

# Re-evaluate the surviving V10 table, without calling the repository implementation.
path=Path('05_EXPERIMENTS/GWOSC_LIGO/MERS_V10/mers_v10_population_alpha_sweep_raw.csv')
R=defaultdict(dict)
with path.open() as f:
    for row in csv.DictReader(f):
        a=D(row['alpha']); e=row['event']
        assert e not in R[a]
        R[a][e]=D(row['score'])
assert len(R)==261 and all(set(R[a])==set(R[D(1)]) for a in R) and len(R[D(1)])==6
score={a:sum(values.values())/6 for a,values in R.items()}
rank=1+sum(z>score[1] for z in score.values())
assert rank==152 and max(score,key=score.get)==D('0.605')
hold=[]
for e in R[1]:
    best=max(R,key=lambda k:sum(s for ev,s in R[k].items() if ev!=e))
    hold.append(R[best][e]-R[1][e])
assert sum(z>0 for z in hold)==2 and round(sum(hold)/6,8)==D('-0.32346980')
out['archived_GW_scores']={'rank':rank,'grid':len(R),'best':max(score,key=score.get),
                            'positive_on_holdout':sum(z>0 for z in hold),'average_on_holdout':sum(hold)/6}
print(json.dumps(out,ensure_ascii=False,indent=2,default=str))
