"""A local price depending on measured internal variables (INTERNAL_RU.md).
All decisions about the extra term use exact rational arithmetic.
"""
from decimal import Decimal as D
from fractions import Fraction as Q
from functools import lru_cache
from itertools import product
from math import isqrt
from probe import adj, clock, eta, origin, shift, time0

hood=(origin,)+tuple(shift(origin,i,s) for i,s in product(range(4),(-2,2)))


def real(v):
    return D(v.numerator)/D(v.denominator)


def switch(z):
    if 4*z<=1:
        return Q(0)
    if 2*z>=1:
        return Q(1)
    t=4*z-1
    return t**3*(10-15*t+6*t*t)


def local(n,m,x,get):
    data=get(x)
    b,d=adj(tuple(data[i:i+4] for i in range(0,16,4)))
    E=Q(d,m**4)
    def ratio(v):
        a=get(v)
        return Q(a[65],a[64])
    def diff(i):
        plus,minus=ratio(shift(x,i,2)),ratio(shift(x,i,-2))
        # Exactly odd under sector exchange, even on the rounded data.
        result=n*(plus-minus)/(plus+minus)
        assert result==-n*(1/plus-1/minus)/(1/plus+1/minus)
        return result
    w=[diff(i) for i in range(4)]
    # y_B-y_A in the frame and e^{-t} w.
    y=[Q(data[70+i]-data[66+i],m) for i in range(4)]
    W=[sum(Q(m*b[i][j],d)*w[i] for i in range(4)) for j in range(4)]
    uw=-sum(u*v for u,v in zip(y,W))/4
    ss=2*uw+sum(eta[i]*(W[i]*W[i]+y[i]*y[i]/16) for i in range(4))
    gate=E*ss**2/(E*(ss**2+uw**2)+Q(1,n))
    scaled=-Q(9,2)*E*uw*switch(gate)
    return scaled,gate


def experiment(n,m,T,loops,cell,branch,ref):
    if branch=='new':
        k=D(5)/D(52).sqrt()
        v=(-10*k/15,2*k/15)
    elif branch=='old':
        k=D(1)
        v=(-k/15,-7*k/15)
    else:
        raise ValueError(branch)
    u=k/15,7*k/15

    @lru_cache(None)
    def read(x):
        t=time0+D(x[0])/(2*n)
        a=(t.ln()/3).exp()
        y=[0]*74
        y[0],y[5],y[10],y[15]=1,a,a,a
        for sector in (0,1):
            y[64+sector]=(u[sector]*t.ln()).exp()
            y[66+4*sector]=-4*v[sector]/t
            for i in (1,2,3):
                y[15+24*sector+7*i]=a*(D(1)/3-v[sector])/(n*t)
        return tuple(round(q*m) for q in y)

    def extra(x,get):
        value,z=local(n,m,x,get)
        assert (2*z>1 if branch=='new' else 4*z<1)
        return value

    @lru_cache(None)
    def basis(x):
        return extra(x,read)

    # Exact incidence of each of the old loop readings.
    starts=[x for x in product((-2,0,2),repeat=4) if x.count(0)>=2]
    inc={x:[] for x in (origin,)+tuple(shift(origin,i,1) for i in range(4))}
    old={}
    for x in starts:
        for word in loops(x):
            old[word]=sum(cell(word,b,read) for b in (0,1))
            used={a for step in word[0] for a in step[:2]}
            for point in used.intersection(inc):
                inc[point].append(word)
    expected={}
    if ref:
        c,markers=ref
        values=c.issued_differences(n,read,markers,widths=(m,T))
        expected={(i,s):int(z) for i,row in enumerate(values) for s,z in zip((-1,1),row)}
    limit=Q(9,8*isqrt(n))
    original,modified=[],[]
    witness={}
    extra_sites=0
    for i,s in product(range(74),(-1,1)):
        site=shift(origin,((i-16)//6)%4,1) if 16<=i<64 else origin
        row=list(read(site))
        row[i]+=s
        def get(x):
            return tuple(row) if x==site else read(x)
        total=sum(sum(cell(word,b,get) for b in (0,1))-old[word] for word in inc[site])
        if ref:
            assert expected[i,s]==2*(2*T//m)**3*total
        base=-s*Q(n*n*total,32*T*m**2)
        ext=Q(0)
        # No connection variable appears in the correction.
        if site==origin:
            for x in (hood if 64<=i<=65 else (origin,)):
                ext+=extra(x,get)-basis(x)
                extra_sites+=1
        new=base-s*m*ext
        if branch=='old':
            assert new==base
        original.append((i,s,base))
        modified.append((i,s,new))
        if i in (66,70):
            witness[i,s]=base
    assert len(original)==len(modified)==148 and extra_sites==84
    failed={i for i,s,value in original if abs(value)>limit}
    bad={(i,s) for i,s,value in original if abs(value)>limit}
    assert bad==set(product(failed,(-1,1)))
    assert failed==({5,10,15,66,70} if branch=='new' else set())
    worst=max(abs(value) for i,s,value in modified)
    assert worst<limit
    for (i,s),value in witness.items():
        target=(D(9)*k/20 if i==70 else -D(9)*k/20) if branch=='new' else 0
        assert abs(real(value)-target)<D(6)/n**2
    print('n=%4d %3s signed y0 %.9f y15 %.9f rejected %2d/0 max new %.8g' %
          (n,branch,real(witness[66,1]),real(witness[70,1]),len(bad),real(worst)))


def isolated(n,m,T,loops,cell):
    # Smooth starting fields, exact on the only three levels needed by the loop.
    c=1-Q(1,n*n)
    @lru_cache(None)
    def read(x):
        t=Q(x[0],2*n)
        y=[0]*74
        for i in (0,5,10,15):
            y[i]=c/(1+t)
        y[64]=1
        y[65]=1+t
        y[70]=-4
        return tuple(round(m*q) for q in y)
    old,z=local(n,m,origin,read)
    assert 2*z>1
    for s in (-1,1):
        a=list(read(origin))
        a[70]+=s
        def changed(x):
            return tuple(a) if x==origin else read(x)
        for word in loops(origin):
            for b in (0,1):
                assert cell(word,b,changed)==cell(word,b,read)
        new,z=local(n,m,origin,changed)
        assert 2*z>1 and -m*(new-old)==-s*Q(9,8)*c**3
    print('n=%4d single y15 change, all 96 loop contributions unchanged, magnitude %.12f' %
          (n,real(Q(9,8)*c**3)))


def run(ref):
    for n in (4,16,64,256):
        clock(n,(),experiment=isolated)
    for n in (64,256,1024,4096):
        for branch in ('old','new'):
            clock(n,(),experiment=lambda *args: experiment(*args,branch,ref))
    if ref:
        print('every integer baseline compared with issued_differences')


if __name__=='__main__':
    import sys
    ref=None
    if '--compare' in sys.argv:
        import io,contextlib
        from pathlib import Path
        here=Path(__file__).resolve().parents[3]
        sys.path.insert(0,str(here/'d0_gr_2026-11-18/followups/2026-12-18'))
        import check_gr_execution as c
        with contextlib.redirect_stdout(io.StringIO()):
            ref=c,c.literal_retention()
    run(ref)
