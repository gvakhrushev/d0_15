"""Independent integer check of (Ск21–26,35) on actual ±1 corrections.

No saved table, fitted coefficient or import from the existing checker.
Optional --compare also compares raw sector differences with the existing code.
"""
from decimal import Decimal as D, getcontext
from fractions import Fraction as Q
from functools import lru_cache
from itertools import permutations, product
from math import gcd, isqrt
from pathlib import Path
import sys

getcontext().prec = 105
origin = (0, 0, 0, 0)
time0 = D('1.21')
gap = D(5).sqrt() - 2
eta = (1, -1, -1, -1)
pairs = tuple((i, j) for i in range(4) for j in range(i+1, 4))


def shift(x, r, k):
    return x[:r] + (x[r]+k,) + x[r+1:]


def mm(a, b):
    cols = tuple(zip(*b))
    return tuple(tuple(sum(x*y for x, y in zip(row, col)) for col in cols)
                 for row in a)


def compact(a):
    g = gcd(*(v for row in a for v in row))
    return tuple(tuple(x//g for x in row) for row in a)


def adj(a):
    # Cofactors of a 4 x 4 matrix by literal 3 x 3 signed volumes.
    def volume(i, j):
        (u,v,w),(x,y,z),(r,s,t) = (row[:i]+row[i+1:] for row in a[:j]+a[j+1:])
        return (-1)**(i+j)*(u*(y*t-z*s)-v*(x*t-z*r)+w*(x*s-y*r))
    b = tuple(tuple(volume(i,j) for j in range(4)) for i in range(4))
    det = sum(a[0][i]*b[i][0] for i in range(4))
    assert det > 0
    return b, det


def clock(n, slopes, check=None, edge_profiles=None, *, experiment=None, observe=None):
    m, T = n**6, isqrt(n**25)
    assert T % m == 0 and n == isqrt(n)**2

    @lru_cache(None)
    def data(x):
        # All recorded values become integers here. Coordinates use half steps.
        t = time0 + D(x[0])/(2*n)
        a = (t.ln()/3).exp()
        y = [0]*74
        y[0], y[5], y[10], y[15] = 1, a, a, a
        for b, slope in enumerate(slopes):
            y[64+b] = (slope*t.ln()).exp()
            y[66+4*b] = 4*slope/t
            for i in (1, 2, 3):
                y[15+24*b+7*i] = a*(D(1)/3+slope)/(n*t)
        return tuple(round(m*v) for v in y)

    @lru_cache(None)
    def edge(c, l, r, first, last, s):
        a = [[2*m*int(i == j) for j in range(4)] for i in range(4)]
        for h,(i,j) in zip(c, pairs):
            a[j][i] = -s*h
            a[i][j] = eta[i]*eta[j]*s*h
        b, d = adj(tuple(map(tuple, a)))
        # (2M I - sK)^(-1)(2M I + sK) = 4M inv(...) - I.
        A = tuple(tuple(r*(4*m*b[i][j]-d*int(i == j)) for j in range(4))
                  for i in range(4))
        den = d*l
        trans = tuple(s*(den*x + sum(u*v for u,v in zip(row, last)))
                      for x, row in zip(first,A))
        return compact(tuple(tuple(2*m*n*v for v in row)+(v0,)
                             for row,v0 in zip(A,trans))+((0,0,0,0,2*m*n*den),))

    @lru_cache(None)
    def inlet(e, y):
        b,d = adj(tuple(e[k:k+4] for k in range(0,16,4)))
        z = tuple(tuple(m*eta[i]*row[i] for row in b) for i in range(4))
        return b, d, z+(tuple(sum(x*v for x,v in zip(y,row)) for row in b),)

    @lru_cache(None)
    def volume(col, edges, r, t):
        b,d,z = col
        w = mm(mm(edges[0],edges[1]),mm(edges[2],edges[3]))
        den = w[-1][-1]*d
        top = mm(w[:4],z)
        v = tuple(tuple((2*T*x+den)//(2*den) for x in row) for row in top)
        assert max(abs(x) for row in v for x in row) < 8*T
        return sum(b[r][i]*v[i][t] - b[t][i]*v[i][r] for i in range(4))

    @lru_cache(None)
    def loops(x):
        ans = []
        for r,t in permutations(range(4),2):
            for s,u in product((-1,1),repeat=2):
                y, steps = x, []
                for i,h in ((r,s),(t,u),(r,-s),(t,-u)):
                    dest = shift(y,i,2*h)
                    steps.append((y,shift(y,i,h),dest,i,h))
                    y = dest
                assert y == x
                ans.append((tuple(steps),r,s,t,u))
        return ans

    def cell(loop, b, access):
        steps,r,s,t,u = loop
        old = access(steps[0][0])
        z = inlet(old[:16],old[66+4*b:70+4*b])
        moves = []
        for x,mid,y,i,h in steps:
            a,c = access(x),access(y)
            k = 16+24*b+6*i
            moves.append(edge(access(mid)[k:k+6],a[64+b],c[64+b],
                              a[i:16:4],c[i:16:4],h))
        return s*u*volume(z,tuple(moves),r,t)

    if experiment is not None:
        return experiment(n,m,T,loops,cell)
    if slopes == 'tilted':
        return tilted_test(n,m,T,loops,cell,check)
    if edge_profiles is not None:
        return test_edges(n,m,T,edge_profiles,loops,cell)

    # Brute-force dependence by incidence. Do not assume which orientations
    # of a plaquette survive a perturbation at its vertex or edge midpoint.
    points = [x for x in product((-2,0,2),repeat=4) if x.count(0) >= 2]
    influence = {k:[] for k in [origin]+[shift(origin,i,1) for i in range(4)]}
    central = {}
    terms = {}
    for x in points:
        central[x] = [0,0]
        for loop in loops(x):
            for b in (0,1):
                terms[loop,b] = cell(loop,b,data)
                central[x][b] += terms[loop,b]
            touched = set(t for step in loop[0] for t in step[:2])
            for site in touched.intersection(influence):
                influence[site].append((x,loop))

    scale = Q(n*n,32*T*m**3)
    mingap = min(x-y for x,y in central.values())
    assert mingap > 0
    before = scale*(central[origin][0]-central[origin][1])
    assert abs(before-Q(3,2)*Q(slopes[1]**2-slopes[0]**2)/Q(time0)) < Q(10,n*n)
    refs = None
    if check:
        c, markers = check
        refs = c.issued_differences(n,data,markers,widths=(m,T),separate=True)
    rows = []
    for i in range(74):
        site = shift(origin,((i-16)//6)%4,1) if 16 <= i < 64 else origin
        for col, side in enumerate((-1,1)):
            raw = list(data(site))
            raw[i] += side
            new = tuple(raw)

            def changed(a):
                return new if a == site else data(a)

            modified = {}
            for x,loop in influence[site]:
                out = modified.setdefault(x,list(central[x]))
                for b in (0,1):
                    out[b] += cell(loop,b,changed)-terms[loop,b]
            if observe is not None:
                observe(i,side,data,changed,central,modified)
            mingap = min(mingap,min(u-v for u,v in modified.values()))
            assert mingap > 0
            a,b = (sum(row[j]-central[x][j] for x,row in modified.items())
                   for j in (0,1))
            extra = sum(abs(u-v)-abs(central[x][0]-central[x][1])
                        for x,(u,v) in modified.items())
            assert extra == a-b
            if refs is not None:
                assert tuple(int(x) for x in refs[i][col]) == (
                    2*(2*T//m)**3*a,2*(2*T//m)**3*b)
            factor = -side*m*scale
            rows.append((i,side,(a+b)*factor,extra*factor))
    return rows, scale*mingap


def test_edges(n,m,T,A,loops,cell):
    """Compute the actual 12 aggregates at each start, including neighbours
    where the leading coefficient of the one-edge correction is zero."""
    @lru_cache(None)
    def read(x):
        y = [0]*74
        for i in (0,5,10,15,64,65):
            y[i] = m
        for b in (0,1):
            for j,(r,t) in enumerate(pairs):
                if x[t]%2 == 0 or x[r]%2:
                    continue
                z = A[6*b+j]*(x[r]//2)
                k = z//4 if ((x[t]-1)//2)%2 == 0 else z//2-z//4
                assert abs(4*k-z) <= 3
                y[16+24*b+6*t+j] = -eta[r]*k
        return tuple(y)

    def vec(x, access):
        out = [0]*12
        for loop in loops(x):
            j = pairs.index(tuple(sorted((loop[1],loop[3]))))
            for b in (0,1):
                out[6*b+j] += cell(loop,b,access)
        return tuple(Q(v,4*m**2*T) for v in out)  # divide X by h^2/(8M)

    err = Q()
    for idx in range(12):
        b,j = divmod(idx,6)
        r,t = pairs[j]
        site = shift(origin,t,1)
        for side in (-1,1):
            raw = list(read(site))
            raw[16+24*b+6*t+j] -= side*eta[r]
            def changed(x):
                return tuple(raw) if x == site else read(x)
            jumps = []
            for end in (0,2):
                for u in range(4):
                    for d in ((0,) if u==t else (-2,2)):
                        x = shift(shift(origin,t,end),u,d)
                        v = vec(x,changed)
                        goal = list(A)
                        if r==u:
                            goal[idx] -= side*d//2
                            jumps.append(-side*d//2)
                        err = max(err,max(abs(z-q) for z,q in zip(v,goal)))
            assert sorted(jumps)==[-1,-1,1,1]
    assert err < Q(10000,m)
    return float(err)


def tilted_test(n,m,T,loops,cell,ref):
    """One non-diagonal Bianchi I centre for both families of linear tests."""
    u = D(15).sqrt()/60

    @lru_cache(None)
    def read(x):
        t = 1+D(x[0])/(2*n)
        a,b = t.sqrt().sqrt(),t.sqrt()
        out = [0]*74
        out[0] = 1
        for k,w in enumerate((u,7*u)):
            out[64+k],out[66+4*k] = (w*t.ln()).exp(),4*w/t
            for i in range(1,4):
                for j in range(1,4):
                    e = a*int(i==j)+(b-a)/3
                    out[4*i+j] = e
                    out[16+24*k+6*i+j-1] = ((D(1)/4+w)*e+b/12)/(n*t)
        return tuple(round(y*m) for y in out)

    # Index i is the spatial direction of the varied connection.
    # Resolve its response *before* summing over its three partner planes.
    worst,metric_err = Q(),Q()
    for k in range(2):
        for i,j in permutations((1,2,3),2):
            mid = shift(origin,i,1)
            for s in (-1,1):
                val = list(read(mid))
                val[16+24*k+6*i+j-1] += s
                def change(x):
                    return tuple(val) if x==mid else read(x)

                for r in range(4):
                    if r==i:
                        continue
                    total = 0
                    for a,d in product((0,2),(-2,0,2)):
                        x = shift(shift(origin,i,a),r,d)
                        for word in loops(x):
                            if {word[1],word[3]} == {r,i}:
                                total += cell(word,k,change)-cell(word,k,read)
                    got = Q(s*n*total,32*T*m**2)
                    want = Q(int(r==j)-int(r==0),24)
                    worst = max(worst,abs(got-want))
    assert worst < Q(5,n**2)
    if ref:
        c,markers = ref
        y = c.issued_differences(n,read,markers,widths=(m,T),separate=True)
        assert len(y)==74 and all(len(row)==2 for row in y)
        for k,row in enumerate(y):
            for sign,(a,b) in zip((-1,1),row):
                f = Q(-sign*n**8,32*(2*T)**4)
                assert abs(f*(int(a)+int(b))) < Q(9,8*isqrt(n))
                if k == 0:
                    metric_err = max(metric_err,abs(f*(int(a)-int(b))-Q(3,10)))
        assert metric_err < Q(5,n*n)
    print('tilted n=%d; 36 plane coefficients x 2 signs; error %.4g%s' %
          (n,float(worst),'; 148 below threshold; e00 difference error %.4g' %
           float(metric_err) if ref else ''))


def checks(ref):
    for n in (64,256,1024,4096):
        clock(n,'tilted',ref)
    for n in (16,64,256):
        err = max(clock(n,None,edge_profiles=A) for A in (
            tuple(range(-6,6)),(0,)*12,(9,-5,-3,1,7,2)*2))
        print('edge n=%3d; 3 profiles x 12 edges x 2 signs; max error after 8M/h^2: %.4g' %
              (n,err))
    if ref:
        c,markers = ref
        n = 4096
        T,m = n**12*isqrt(n), n**6
        def data(kind):
            @lru_cache(None)
            def rec(x):
                t = time0 + D(x[0])/(2*n)
                a = (t.ln()/3).exp() if kind=='expanding' else 1
                raw = [0]*74
                raw[0] = raw[64] = raw[65] = 1
                for i in (1,2,3):
                    c1 = kind == 'milne'+str(i)
                    raw[5*i] = t if c1 else a
                    for b in (0,1):
                        raw[15+24*b+7*i] = (D(1) if c1 else a/(3*t) if kind=='expanding' else 0)/n
                return tuple(round(v*m) for v in raw)
            return rec
        for kind in ('flat','milne1','milne2','milne3','wave','broken','expanding'):
            rec = c.mixed_wave(n,4,-3,int(kind=='broken'),centres=True) if kind in (
                'wave','broken') else data(kind)
            out = c.issued_differences(n,rec,markers,widths=(m,T))
            assert len(out)==74 and all(len(row)==2 for row in out)
            above = [(k,s) for k,row in enumerate(out) for s,z in zip((-1,1),row)
                     if abs(Q(int(z)*n**8,32*(2*T)**4)) > Q(9,8*isqrt(n))]
            if kind=='wave':
                assert all(x==0 for row in out for x in row)
            assert bool(above) == (kind in ('broken','expanding'))
            print('control n=%d %s above: %s' % (n,kind,above))


def show(n, kind, slopes, ref):
    rows,mindiff = clock(n,slopes,ref)
    assert len(rows) == 148
    # Test the actual signed price. Its 00 limit is t G_00 minus
    # t times the sum of the weighted stress components.
    for weighted in (False,True):
        delta = gap if weighted else D(0)
        target = (D(1)/3-D(3)/2*sum((1+sgn*delta)*v*v
                                   for sgn,v in zip((1,-1),slopes)))/time0
        def value(a):
            return D(a.numerator)/a.denominator
        price = [(i,s,value(f)+delta*value(g)) for i,s,f,g in rows]
        err = max(abs(v-target) for i,s,v in price if i == 0)
        assert err < D(5)/(n*n), (err, target, price[:2])
        threshold = D(9)/(8*isqrt(n))
        bad = [(i,s) for i,s,v in price if abs(v)>threshold]
        assert all(abs(abs(v)-threshold)>D('1e-10') for i,s,v in price)
        assert not bad if kind == ('sorted' if weighted else 'count') else len(bad)>0
        print('%5d %-6s %-6s % .9f % .9f % .9f %.3g %.6f %s' % (
            n,kind,('sorted' if weighted else 'count'),price[0][2],price[1][2],
            target,err,float(mindiff),bad))


if __name__ == '__main__':
    ref = None
    if '--compare' in sys.argv:
        import contextlib,io
        src = Path(__file__).resolve().parents[3]
        sys.path.insert(0,str(src/'d0_gr_2026-11-18'/'followups'/'2026-12-18'))
        import check_gr_execution as c
        with contextlib.redirect_stdout(io.StringIO()):
            ref = c,c.literal_retention()
    checks(ref)
    print('    n centre price       00(-)        00(+)       limit     max_err gap_min above_9/(8 sqrt n)')
    for n in (1024,4096,16384):
        for label,s in [('count',D(1)),('sorted',1/(1-24*gap/25).sqrt())]:
            show(n,label,(s/15,7*s/15),ref)
    if ref:
        print('All raw integer differences agree with issued_differences, both sectors and both signs.')
