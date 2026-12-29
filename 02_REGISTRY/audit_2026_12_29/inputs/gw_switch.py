"""Sharp finite robustness thresholds on 315 events. Python >=3.11 standard library.
Run from the pinned checkout with its GWTC-v25 cache: python -B /path/gw_switch.py.
Recheck combinatorics from the bundled interval endpoints: add --verify (no raw data).
All decimals in the source JSON are treated as exact catalogue values, not true masses.
"""
from fractions import Fraction as F
from io import StringIO
from pathlib import Path
from math import isqrt
import hashlib,json,csv,sys

if not __debug__:
    raise SystemExit("Run without -O or PYTHONOPTIMIZE. Verification needs assertions.")

E=Path(__file__).resolve().parent
cache=Path('05_EXPERIMENTS/_EXTERNAL_DATA_CACHE/gwosc/GWTC-v25.json')
csvfile=E/'gw-switch-bounds.csv'
sha='781bb3c1811dddc342f093c9f8ee803a78e7f21e894410d6ac328907fa28371a'
# Bind the historical endpoints independently of the report under test.
bounds_sha='75d3fba10727a02e1b97cc5f68bfd387a9b2ab9500d40ec8133955ad7e1fbb10'
def unique(pairs):
    result=dict(pairs)
    assert len(result)==len(pairs), 'duplicate JSON key'
    return result

T=10**40
ks=('0','1/2','5/8','2/3')
def floor(x):return x.numerator//x.denominator
def ceil(x):return -floor(-x)
def roots(v):
    assert v>=0
    n=isqrt(floor(T*T*v))
    assert n*n <= T*T*v < (n+1)**2
    return F(n,T),F(n+1,T)
def score_bounds(p,q,y):
    # p and q in [0,1]. (p-y)^2-(q-y)^2=(p-q)(p+q-2y).
    a=(p[0]-q[1],p[1]-q[0])
    b=(p[0]+q[0]-2*y,p[1]+q[1]-2*y)
    c=[i*j for i in a for j in b]
    return floor(T*min(c)),ceil(T*max(c))
def inputs():
    raw=cache.read_bytes()
    assert hashlib.sha256(raw).hexdigest()==sha
    entries=json.loads(raw,parse_float=F,parse_int=F,object_pairs_hook=unique)['events']
    assert len(entries)==492
    with open('05_EXPERIMENTS/GWOSC/ligo_current_mass_defect_results.csv',newline='') as f:
        rows=csv.DictReader(f,strict=True)
        assert rows.fieldnames.count('event_id')==1
        clean=[u['event_id'] for u in rows]
    assert len(clean)==len(set(clean))==315
    g0,g1=roots(F(5))
    out=[]
    for name in sorted(clean):
        row=entries[name]
        a,b,x,f,m=[F(row[k]) for k in ('mass_1_source','mass_2_source','chi_eff','final_mass_source','total_mass_source')]
        assert min(a,b)>=3 and f>0 and f<=min(a+b,m) and abs(x)<=1
        y,z=1-f/(a+b),1-f/m
        eta=a*b/(a+b)**2
        assert 0<eta<=F(1,4)
        def pred(l,u):
            def disc(k):return 1-eta*(F(3,8)+x/8+x*x/3+k*(4*eta-1))
            assert 0<disc(l)<=disc(u)<=1
            return 1-roots(disc(u))[1],1-roots(disc(l))[0]
        p=pred((g0-1)/2,(g1-1)/2)
        for k in ks:
            q=pred(F(k),F(k))
            lo,hi=score_bounds(p,q,y)
            l2,h2=score_bounds(p,q,z)
            out.append((name,k,lo,hi,l2,h2))
    with StringIO(newline='') as f:
        w=csv.writer(f)
        w.writerow(['event','k','A_lo','A_hi','B_lo','B_hi'])
        w.writerows(out)
        raw=f.getvalue().encode('utf-8')
    assert hashlib.sha256(raw).hexdigest()==bounds_sha, 'unexpected event endpoints'
    csvfile.write_bytes(raw)
def subset(a,b,names):
    # Start with positive total. A sign change requires removing more than that
    # amount. Bound every r-1 element set with the sorted upper gains, then
    # exhibit one r element set with sufficient lower gains.
    start=sum(x for x,y in a),sum(y for x,y in a)
    assert start[0]>0
    gain=[(l-v,u-w) for (l,u),(w,v) in zip(a,b,strict=True)]
    descending=sorted(range(len(a)),key=lambda i:(-gain[i][0],i))
    upper=sorted((v for u,v in gain),reverse=True)
    achieved=0
    for t,i in enumerate(descending,1):
        achieved+=gain[i][0]
        if achieved>start[1]:
            prev=start[0]-sum(max(0,v) for v in upper[:t-1])
            crossed=achieved-start[1]
            assert prev>0 and crossed>0
            return dict(minimum=t,previous_margin_lo=prev,opposite_margin_lo=crossed,
                        witness=[names[j] for j in descending[:t]])
    raise AssertionError('not resolved')
def check():
    raw=csvfile.read_bytes()
    assert hashlib.sha256(raw).hexdigest()==bounds_sha, 'unexpected event endpoints'
    t=list(csv.reader(StringIO(raw.decode('utf-8'),newline='')))[1:]
    names=sorted({v[0] for v in t})
    assert len(names)==315 and len(t)==1260
    result={}
    for k in ks:
        data=[v for v in t if v[1]==k]
        assert [v[0] for v in data]==names
        a=[(int(v[2]),int(v[3])) for v in data]
        b=[(int(v[4]),int(v[5])) for v in data]
        assert all(0<=v-u<=12 for u,v in a+b)
        def total(s):return [sum(x) for x in zip(*s)]
        def inv(s):return [(-v,-u) for u,v in s]
        origA,origB=total(a),total(b)
        if origA[1]<0:a,b=inv(a),inv(b)
        l,u=total(a)
        c,d=total(b)
        assert 0<l<=u and c<=d<0
        # d_i(y) is affine. y=(1-lambda)y_A+lambda*y_B,
        # exact critical lambda=abs(sum d_A)/(abs(sum d_A)+abs(sum d_B)).
        lm=F(l,l-c);um=F(u,u-d)
        assert 0<lm<=um<1
        x,y=floor(lm*10**10),ceil(um*10**10)
        assert y-x<=2
        zero=[(0,0)]*315
        result[k]=dict(sum_A=origA,sum_B=origB,lambda_times_1e10=[x,y],
            replace_A=subset(a,b,names),replace_B=subset(inv(b),inv(a),names),
            drop_A=subset(a,zero,names),drop_B=subset(inv(b),zero,names))
    return dict(sha256=sha,n=len(names),scale=T,bounds_sha256=bounds_sha,controls=result)

if __name__=='__main__':
    target=E/'gw-switch.json'
    if sys.argv[1:]==['--verify']:
        res=check()
        saved=json.loads(target.read_text(),object_pairs_hook=unique)
        # Equality of Python values alone accepts true as 1 and rounded floats as integers.
        assert json.dumps(saved,sort_keys=True)==json.dumps(res,sort_keys=True)
    else:
        assert len(sys.argv)==1
        inputs()
        res=check()
        target.write_text(json.dumps(res,indent=2)+'\n')
    for k,r in res['controls'].items():
        print(k,r['lambda_times_1e10'],{m:r[m]['minimum'] for m in ('replace_A','replace_B','drop_A','drop_B')})
        print('Example',r['replace_A']['witness'][:6])
