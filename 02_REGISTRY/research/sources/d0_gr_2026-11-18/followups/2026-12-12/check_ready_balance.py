#!/usr/bin/env python3
"""Neutralization of independently varying preparatory masses at the A90 base."""
from fractions import Fraction as F
from itertools import product
import json
from check_accepted_order import prior, p, x, ell, I, one, fp, log, outer, check

for name,pin in {
    'ACCEPTED_ORDER_RU.md':'79b389f3d99db0913910b846e0f4d705a42efbdb',
    'check_accepted_order.py':'a3b1392da21e42d740bc84a03ef3a974861b0386',
}.items():
    check(prior.blob(prior.HERE/name)==pin,'changed source '+name)


def binary():
    # Integer coordinates of 1, p in the real golden field, p²=1-p.
    masses = [(1,0)]
    result = []
    for r in (0,1,2):
        events = {}
        for m in range(1<<len(masses)):
            mass = tuple(sum(a[j] for i,a in enumerate(masses) if m>>i & 1) for j in (0,1))
            events.setdefault(mass,[]).append(m)
        balanced = []
        for a,b,c in product(events,repeat=3):
            if a!=c and all(a[j]+c[j]==2*b[j] for j in (0,1)):
                v = c[0]-a[0]+p*(c[1]-a[1])
                if v.lo>0:
                    balanced.append((a,b,c,v))
        if r<2:
            check(not balanced,'no nontrivial binary calibration')
        else:
            check(len(balanced)==8,'full list')
            best = [(a,b,c) for a,b,c,v in balanced if v.lo>F('.76')]
            for a,b,c,v in balanced:
                if (a,b,c) in best:
                    fp.same(v,2*p**2,'optimal contrast')
                else:
                    check(v.hi<F('.48'),'separated')
            check([q for q in best if q[0]==(0,0)]==[((0,0),(1,-1),(2,-2))],
                  'one optimal probability triple with zero marked on ready O=0')
        result.append(len(balanced))
        masses = [v for a,b in masses for v in [(b,a-b),(a-b,2*b-a)]]
    return dict(distinct_increasing_progressions=result,peak_contrast=outer(2*p**2),
                fail='00',ready_zero=[],ready_one=['00','10','11'])


def event(flagbits,ready,answer,A,B):
    hit = int(A==0 and B==0)
    good = int(flagbits==ready)
    return hit-good*(1-answer)*hit+good*answer*A


def compiler():
    # All masks visited by reflected Gray code; independent Z frame for every negative group.
    # Direct and negated full columns compiled with their own coefficients, no free inverter.
    words = 0
    for k in range(3,7):
        # k counts flags including O. Extra A,B make k+2. Character dot order immaterial.
        size = 1<<(k+2)
        n = next(j for j in range(1,4) if fp.sincos(size*j,p)[1].lo>0)
        for ready in range(1<<(k-1)):
            truth = [event(j>>3,ready,(j>>2)&1,(j>>1)&1,j&1) for j in range(size)]
            check(all(a in (0,1) for a in truth),'literal binary selection')
            # Independent evaluation of the three addressed rotations.
            d = [0]*size
            mask = phase = z = 0
            for used,pattern,sign in [(3,0,1),(size-1,8*ready,-1),(size-2,8*ready+6,1)]:
                bits = [1<<i for i in range(k+2) if (used>>i)&1]
                m = 1<<len(bits)
                for j in range(1,m+1):
                    negative = sign*prior.chi(mask,pattern)<0
                    if negative:
                        phase ^= mask
                        z ^= 1
                    d[mask] += (-1)**z*n*(size//m)
                    if negative:
                        phase ^= mask
                        z ^= 1
                    mask ^= bits[(j & -j).bit_length()-1] if j!=m else bits[-1]
                check(mask==phase==z==0,'true return')
            check([sum(a*prior.chi(t,j) for t,a in enumerate(d)) for j in range(size)]==
                  [n*size*a for a in truth],'all signs and all column angles')
            D = size//4
            check(sum(truth)==D+1 and sum(abs(w) for w in d)==10*n*(D-1),
                  'optimal direct G count after combining rotations')
            reverse = [n*size-d[0]]+[-w for w in d[1:]]
            check(sum(abs(w) for w in reverse)==12*n*(D-1),'common-angle complement')
            # All signed punctured spectra at width 3. Larger widths use the chord inequality.
            if k==3:
                for j in range(1<<(D-1)):
                    a = [(-1)**(j>>l & 1) for l in range(D-1)]
                    spec = [abs(sum(a[l]*prior.chi(l,u) for l in range(D-1))) for u in range(D)]
                    low = sum(max(6,4*z) for z in spec)
                    check(low>=10*(D-1) and (low>10*(D-1) or spec.count(D-1)==1),
                          'punctured spectrum equality case')
            words += 1
    probs = [p,p**2]
    for ready,O in product(range(2),repeat=2):
        val = sum((event(ready,1,O,A,B)*probs[A]*probs[B] for A,B in product(range(2),repeat=2)),I(0))
        fp.same(val,p**2*(1+ready*(2*O-1)),'conditional hit probability')
    return dict(complete_words_checked=words,flags_including_O=[3,4,5,6],single_ready_pattern=True)


def signed_minimum():
    # Smallest nontrivial four-row test, independent of the proof for arbitrary k.
    D = 4
    M = 4*D
    picked = [event(j>>3,1,(j>>2)&1,(j>>1)&1,j&1) for j in range(M)]
    costs = []
    for mark in (1,0):
        support = [j for j in range(M) if picked[j]==mark]
        chars = [[prior.chi(u,j) for j in support] for u in range(M)]
        best = min(sum(abs(sum(a*c for a,c in zip(word,row))) for row in chars)
                   for word in product((1,-1),repeat=len(support)))
        check(best==(10 if mark else 12)*(D-1),'arbitrary signs exact minimum')
        costs.append(best)
    return dict(k=2,G_for_n1=costs)


def jets():
    t = I(0,F('.383'))
    q = p**2+x*t
    B = log((1-q)/q)
    check(q.hi<F('.473') and B.lo>F('.22'),'unique mode')
    # D=1 is admissible, via e.g. equal charge overhead 2.
    i0 = I((1+p**2).lo,(1+q).hi)-q*(1-B/2)
    i1 = I((1+p**2).lo,(1+q).hi)+(1-q)*(1-B/2)
    check(0<i0.lo and i0.hi<2 and 0<i1.lo and i1.hi<3,'feasible 3,4')
    av2 = x**2/(ell*q*(1-q))
    mode2 = F(3,2)*av2+x**2/(2*ell*(1-q)**2)
    av3 = x**3*(2*q-1)/(ell*q**2*(1-q)**2)
    mode3 = F(3,2)*av3+x**3/(ell*(1-q)**3)
    check((4*x*x/ell).lo>F('.46') and (x*(1-F(3,2)*B+one/(2*ell*(1-q)))).lo>F('.27'),
          'positive registered derivatives')
    # Passive compression for the additional v controls leaves their actual squared weights.
    rho = I(F(1,2),1)
    A = 1-rho*t
    den = 1+x*t*(1-t)
    v = p*(1+x*t)/den
    v1 = p*x*t*(2+x*t)/den**2
    v2 = (2*x*v-2*x*(1-2*t)*v1)/den
    v3 = (6*x*v1-3*x*(1-2*t)*v2)/den
    f = A*A*v
    f1 = A*A*v1-2*rho*A*v
    f2 = A*A*v2-4*rho*A*v1+2*rho**2*v
    f3 = A*A*v3-6*rho*A*v2+6*rho**2*v1
    z = I(F(1,2**20))
    m = z*I(0,1)/(1-z+z*I(0,1)*f)
    check(f1.hi<0,'J positive derivative')
    j2 = -8*m*(f2-m*f1**2)
    j3 = -8*m*(f3-3*m*f1*f2+2*m**2*f1**3)
    for v in (av2+j2,mode2+j2,av3+j3,mode3+j3):
        check(max(v.hi,-v.lo)<2,'higher derivatives')
    return dict(q=outer(q),mean_slope_over_t_above='.46',minimum_slope_above='.27',
                absolute_second_and_third_derivatives_below=2)


def secants():
    d = fp.sincos(158<<20,p)[0]/32
    g = x*5497642024880/65536/(1<<51)
    e = 2*(4*p*fp.sincos(448,p)[0])**2
    lam = -(1099527356400+824647876594*p)/68720525311
    rows = [F(16,25)-2*lam*e,F(-12,25)-4*lam*e]
    r = d*g*sum(rows)*F(625,32768)
    check(r.hi<F('1.56e-13') and (p**2*(1+r)).hi<F('.383'),'actual A90 domain')
    # Dividing by t* F'(t*) (r_+ + r_-) and bounding heat by the same true pair.
    heat = 64*r/((1<<200)*F('.46'))
    asymmetric = r/F('.46')+heat
    symmetric = 2*p**2*r**2/(6*F('.46'))+heat
    check(asymmetric.hi<F('3.4e-13') and symmetric.hi<F('7e-27'),'two-sided bounds')
    # Additional independent v with required bit 0 versus 1.
    fp.same(p+p**2,one,'mean readiness exactly half')
    fp.same(p-p**2,x,'unbalanced constant shift')
    for row in rows+[sum(rows)]:
        u = d*g*row
        fp.same((p*(1+u)-p**2*(1-u)),x+u,'old drift')
        fp.same((1+p*u)-(1-p**2*u),u,'balanced drift')
    return dict(max_relative_step=outer(r,23)[1],
                same_readiness_relative_error=outer(symmetric,31)[1],
                unequal_readiness_relative_error=outer(asymmetric,23)[1],
                uncompensated_intercept_per_half_readiness=outer(x),
                balanced_intercept=0,mean_factor_from_extra_flag='1/2')


if __name__=='__main__':
    print(json.dumps(dict(draft_input='1378d94c8324e722d5bb17ad66237fad323a7440',
                          controls=binary(),words=compiler(),signed_test=signed_minimum(),
                          gain=jets(),A90=secants(),
                          physical_selection_proved=False,GR_closed=False),indent=2,sort_keys=True))
