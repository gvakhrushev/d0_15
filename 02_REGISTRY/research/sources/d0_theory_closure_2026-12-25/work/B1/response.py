"""Test local scale covariance and a competing valuation on unchanged clocks."""
from fractions import Fraction as Q
from math import isqrt
from decimal import Decimal as D
from probe import clock, origin, time0, gap, adj


def rational(value):
    return D(value.numerator)/D(value.denominator)


def scan(n,alternate):
    m,T=n**6,isqrt(n**25)
    fac=Q(n*n,32*T*m**3)
    k=(1-D(24)*gap/25)**(-D('0.5')) if alternate else D(1)
    slopes=(k/15,7*k/15)
    lo,hi=Q(23,100),Q(24,100)
    assert rational(lo)<gap<rational(hi)
    sites=set()
    seen=set()
    central={}
    stored=[]
    def watch(index,side,before,after,old,changed):
        def test(raw,ab):
            # Work in units h^4. Check the active branch by rational bounds.
            _,det = adj(tuple(raw[j:j+4] for j in range(0,16,4)))
            b2=Q(det,isqrt(n)*m**4)
            w=fac*(ab[0]+ab[1])
            diff=fac*(ab[0]-ab[1])
            assert diff>0
            if alternate:
                assert 2*w*w > (hi*diff)**2+b2 and 2*diff**2 > b2
            else:
                assert 4*w*w < (lo*diff)**2+b2
            return w,diff,b2
        if not seen:
            stored.append(before(origin))
            for x,ab in old.items():
                central[x]=test(before(x),ab)
        seen.add((index,side))
        for x,ab in changed.items():
            sites.add((index,side,x))
            test(after(x),ab)
    rows,_=clock(n,slopes,observe=watch)
    assert len(seen)==len(rows)==148
    w,diff,b2=central[origin]
    raw=stored[0]
    threshold=Q(9,8*isqrt(n))
    trace,miss,miss_new,miss_weak,vals=[],[],[],[],{}
    for side in (-1,1):
        total=2*w
        for i,s,base,change in rows:
            if s!=side:
                continue
            if i<16 or i>=64:
                total+=(1 if i<16 else -1)*Q(raw[i],m)*base
            inc=gap*rational(change) if alternate else D(0)
            price=rational(base)+inc
            weak=rational(base)+inc/64
            if abs(weak)>rational(threshold):
                miss_weak.append((i,s))
            if abs(base)>threshold:
                miss.append((i,s))
            if abs(price)>rational(threshold):
                miss_new.append((i,s))
            if i==0:
                vals[side]=rational(base),price,weak
        trace.append(abs(total))
    err=max(trace)
    assert err < Q(100,n**4)
    assert not miss_new
    assert set(miss)==({(i,s) for i in (0,5,10,15) for s in (-1,1)} if alternate else set())
    assert miss_weak==miss
    for a,b,c in vals.values():
        assert abs(a-(1-k*k)/(3*time0))<D(5)/(n*n)
        assert abs(b)<D(5)/(n*n)
        assert abs(c-(1-k*k)*63/(192*time0))<D(5)/(n*n)
    print('n=%d %-9s gate ends %d scale error %.4g W/h^4 %.7g b/h^4 %.7g e00 (% .9f,% .9f,% .9f) fail %d/%d/%d' %
          (n,'alternate' if alternate else 'old',len(sites),float(err),float(w),
           rational(b2).sqrt(),*vals[1],len(miss),len(miss_new),len(miss_weak)))


if __name__=='__main__':
    for n in (4**8,4**10,4**12):
        for alternate in (False,True):
            scan(n,alternate)
