"""A finite lower bound using only the distribution of the stopping time.

All probability lower bounds in the certificate use positive quantities
and downward rounding. No Monte Carlo, postselection or working-address tags.
"""
from decimal import Decimal, ROUND_FLOOR, localcontext
from functools import lru_cache
from math import comb
from check_paid_futures import L,program,tables,enable

if not __debug__:
    raise SystemExit("Run without -O")

def split_rule(word):
    # Check the decomposition on the actual 6912 priced arrows.
    layers=tables(word,True)
    for t,(op,layer) in enumerate(zip(word,layers)):
        for f,out in enumerate(layer):
            for i,choices in enumerate(out):
                b=(i>>4)^(t%2)
                for j,fee,k,I,J in choices:
                    next_b=(j>>4)^((t+1)%2)
                    d,r=I-2-b,J-2-next_b
                    assert d in (0,1) and r in (0,1)
                    assert next_b==(b if f else 1-b)
                    env=2+f*b
                    work=fee-env
                    g=int(op[0]=="G")
                    assert work<=2+g
                    if d==1 and k-1-f==2*g:
                        assert r==1 and work==2+g
                if d==1:
                    assert any(k-1-f==2*int(op[0]=="G") for _,_,k,_,_ in choices)
    # Input |00> v v contains working parity one. A formal term attains
    # the maximum for each possible medium history at all times.
    assert sum(op[0]=="G" for op in word)==32
    # Independent gross calculation at all nodes for the first nine decisions.
    nodes=[({i:0 for i in range(4)},0,0)]
    g=0
    for n in range(1,10):
        g+=int(word[n-1][0]=="G")
        nxt=[]
        for prices,b,z in nodes:
            cap,stay,flip=enable(layers[n-1],prices)
            assert cap==4*n+g+z+b
            nxt.extend(((stay,1-b,z),(flip,b,z+b)))
        nodes=nxt

def counts(m,k,r):
    # Exactly 2*r stays. The other m-2*r symbols are flips.
    if r==0:
        return int(k==0)
    if k<0 or m-k<2*r:
        return 0
    return comb(k+r-1,r-1)*comb(m-k-r,r)

def small_control():
    from collections import Counter
    for m in range(1,13):
        total=Counter()
        for bits in range(1<<m):
            b=z=stays=0
            for t in range(m):
                if bits & (1<<t):
                    z+=b
                else:
                    b=1-b
                    stays+=1
            if b==0:
                total[z,stays//2]+=1
        for k in range(m+1):
            for r in range(m//2+1):
                assert total[k,r]==counts(m,k,r)

def down_pow(x,n):
    assert n>=0 and x>0
    out=Decimal(1)
    while n:
        if n&1:
            out*=x
        x*=x
        n//=2
    return out

@lru_cache(None)
def lower(m,k):
    # Choose 131 adjacent nonnegative summands. The rough 382/1000
    # merely centres the interval. No estimate depends on maximality.
    assert k>=1
    left,right=1,(m-k)//2
    while left<right:
        t=(left+right)//2
        if 1000*(k+t)*(m-k-2*t)*(m-k-2*t-1)>382*t*(t+1)*(m-k-t):
            left=t+1
        else:
            right=t
    start,end=left-65,left+65
    assert 1<=start<end<=(m-k)//2
    with localcontext() as ctx:
        ctx.prec=48
        ctx.rounding=ROUND_FLOOR
        p=Decimal("0.6180339887498948")
        assert p*p+p<1
        term=Decimal(counts(m,k,start))*down_pow(p,2*m-2*start)
        total=term
        # Exact ratio of consecutive multiplicities; p^(-2)=2+p.
        for r in range(start,end):
            num=(k+r)*(m-k-2*r)*(m-k-2*r-1)
            den=r*(r+1)*(m-k-r)
            term=term*num*(2+p)/den
            total+=term
        last=Decimal(counts(m,k,end))*down_pow(p,2*m-2*end)
        assert abs(term/last-1)<Decimal("1e-12")
        return total

def window(word,budget,centre,certificate):
    letters=[int(op[0]=="G") for op in word]
    masses=[]
    phases=[]
    for n in range(centre-38,centre+39):
        g=(n//L)*sum(letters)+sum(letters[:n%L])
        k=budget-4*n-g
        for x in (k,k+1):
            masses.append(lower(n-1,x))
        phases.append(n%L)
    assert set(phases)==set(range(L)) and len(phases)==L+1
    assert min(masses)>Decimal(certificate)
    return min(masses)

if __name__=="__main__":
    small_control()
    print("Split gross frame, K. Two independent fixed-budget checks, no pooling of results.")
    for budget,centre,certificate in ((12000,2602,"1e-16"),(120000,26019,"1.4e-4")):
        minima=[]
        for u in (3,6):
            for version in (1,2,3):
                word=program(u,version)
                if budget==12000:
                    split_rule(word)
                minima.append(window(word,budget,centre,certificate))
        print("B=%d, deadlines %d..%d, 6 words x 77 deadlines x 2 adjacent masses > %s"%
              (budget,centre-38,centre+38,certificate))
    print("Orders are exponents of p, with probabilities p for stay and p^2 for flip.")
    print("Conditional K support and gross cap. No empirical sampling or physical stock assumed.")
