"""Two candidate tariffs for a relaxed test (not the exact calibration).
A tiny program checks the weighted (Ск25) combinatorics. The field test
uses the separately issued integer transport on actual 74-coordinate data.
"""
from collections import Counter
from decimal import Decimal as D, getcontext
from functools import lru_cache
from itertools import product
from math import isqrt
from pathlib import Path
import contextlib
import io
import sys

getcontext().prec = 105
p = (D(5).sqrt()-1)/2
z = D(2)**-20


def j(x):
    return -(1-z*x).ln()


hi,lo = j(p*p),j(p**4)
delta = (hi-lo)/(hi+lo)
gain = (hi+lo)/(2*j(1))
assert 1/D(5).sqrt()<delta<D('0.448')


def correct(x):
    return x//4 in (1,2) and x%4 in (1,2)


def sector(x):
    return 0 if x//4==1 else 15


def mask(x,alpha):
    return x^12 if alpha and correct(x) else x


def trial(alpha,setting,s,full):
    """d=2, K involutive, X flips one sector. Inspect physical slot o=1."""
    words = list(product(range(16),repeat=3))
    N = len(words)
    index = {w:i for i,w in enumerate(words)}

    def perm(v):
        x,y,w = v
        if correct(y) and sector(y)==setting:
            y ^= 3
        return mask(w,alpha),mask(x,alpha),y

    direct = [index[perm(w)] for w in words]
    inverse = [None]*N
    for i,v in enumerate(direct):
        inverse[v] = i
    assert sorted(inverse)==list(range(N))
    count,formula,fixed = Counter(),Counter(),Counter()
    seen = 0
    for ib,B in enumerate(words):
        R = int(correct(B[1]))
        tag = R*int(sector(B[1])==s)
        if direct[ib]==ib:
            assert mask(B[0],alpha)==B[1]
            fixed[sector(B[1]) if R else -1] += 1
        # Two V, each with forward and backward passes.
        formula[R+tag] += 4*((N-1)+int(direct[ib]!=ib))
        for f,g in ((direct,inverse),(inverse,direct)):
            # Only inv(B) and inv^2(B) can be active at steps 1,2.
            hits = {g[ib],g[g[ib]]}
            candidates = [(i,1) for i in hits]
            candidates.append((next(i for i in range(3) if i not in hits),N-len(hits)))
            for ia,num in candidates:
                bits = (0,int(f[ia]!=ib),int(f[f[ia]]!=ib),0)
                extra = []
                for x,y in zip(bits,bits[1:]):
                    departure,arrival = R-tag*x,tag*y
                    assert departure in (0,1) and arrival in (0,1)
                    extra.append(departure+arrival)
                    if x==0 and y==1:
                        count[extra[-1]] += 2*num
                # Every active-to-active segment, including internal matches.
                for a in range(3):
                    for b in range(a+1,4):
                        if not bits[a] and not bits[b]:
                            assert sum(extra[a:b])==(b-a)*R
                seen += num
    assert seen==2*N*N and count==formula
    if full:
        # Independent ungrouped count by chunks of all starting pairs.
        import numpy as np
        all_rows = Counter()
        for permute in (direct,inverse):
            dest = np.asarray(permute)
            A = np.arange(N)[None,:]
            for i in range(0,N,128):
                B = np.arange(i,i+128)[:,None]
                word = (B//16)%16
                ok = np.isin(word,[5,6,9,10]).astype(int)
                paid = ok*(1+((word//4==1) if s==0 else (word//4==2)))
                left = dest[A]!=B
                right = dest[dest[A]]!=B
                for entry in (left, ~left & right):
                    values = np.broadcast_to(paid,entry.shape)[entry]
                    for fee,num in enumerate(np.bincount(values)):
                        all_rows[fee] += 2*int(num)
        assert all_rows==formula
    return count,fixed


def small(full):
    print('d=2, 3 stations, 16777216 ordered pairs per pass, 2 directions, both V')
    for alpha in (0,1):
        initial = {}
        for setting in (None,0,15):
            columns = []
            for s in (0,15):
                c,fixed = trial(alpha,setting,s,full)
                if setting is None:
                    initial[s] = c
                diff = [c[r]-initial[s][r] for r in range(3)]
                assert diff==([0,0,0] if setting is None else
                              [0,0,8] if setting==s else [0,8,0])
                columns.append(diff)
            print('mask',alpha,'swap',setting,'fixed [invalid,0,15]',
                  [fixed[i] for i in (-1,0,15)],'delay increments at fees [0,1,2]',columns)
    print('common gain / ideal = %.12f; delta=%.12f' % (gain,delta))
    if full:
        print('ungrouped P to Q counts agree for every pair in all 12 tests')


def field():
    sys.path.insert(0,str(Path(__file__).resolve().parents[3] /
                          'd0_gr_2026-11-18/followups/2026-12-18'))
    import check_gr_execution as c
    with contextlib.redirect_stdout(io.StringIO()):
        markers = c.literal_retention()
    print('n centre | max error of signed archive density e00 | above-threshold counts for (-,0,+)')
    for n in (1024,4096,16384):
        M,T = n**6,isqrt(n**25)
        for centre in (-1,0,1):
            scale = 1/(1-D(24)*centre*delta/25).sqrt()
            @lru_cache(None)
            def read(x):
                t = D('1.21')+D(x[0])/(2*n)
                a = (t.ln()/3).exp()
                record = [0]*74
                record[0],record[5],record[10],record[15]=1,a,a,a
                for b,k in enumerate((1,7)):
                    u = scale*k/15
                    record[64+b] = (u*t.ln()).exp()
                    record[66+4*b] = 4*u/t
                    for i in range(1,4):
                        record[15+24*b+7*i] = a*(D(1)/3+u)/(n*t)
                return tuple(round(M*v) for v in record)
            rows=c.issued_differences(n,read,markers,widths=(M,T),separate=True)
            assert len(rows)==74 and all(len(row)==2 for row in rows)
            biggest,fail = D(0),[]
            for rule in (-1,0,1):
                d = rule*delta
                exact = (1-(1-D(24)*d/25)*scale**2)/(3*D('1.21'))
                above = []
                for i,row in enumerate(rows):
                    for sign,(x,y) in zip((-1,1),row):
                        a,b = D(int(x)),D(int(y))
                        R = -sign*n**8*((a+b)+d*(a-b))/(32*(2*T)**4)
                        if i==0:
                            biggest=max(biggest,abs(R-exact))
                        margin = abs(R)-D(9)/(8*isqrt(n))
                        assert abs(margin)>D('1e-8')
                        if margin>0:
                            above.append((i,sign))
                assert bool(above)==(centre!=rule)
                fail.append(len(above))
            assert biggest<D(8)/(n*n)
            print('%5d %2d | %.4g | %s' % (n,centre,biggest,fail))
    print('unweighted matter centre: limiting signed densities e00 at t=1.21 are +/-%.12f' %
          (D(8)*delta/(25*D('1.21'))))


if __name__=='__main__':
    small('--full' in sys.argv)
    if '--full' in sys.argv:
        field()
