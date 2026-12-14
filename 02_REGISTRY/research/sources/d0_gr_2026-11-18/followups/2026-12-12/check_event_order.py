#!/usr/bin/env python3
"""Information preserved through logical regrouping. All 1,016 covers and 14/15 boundary."""
from fractions import Fraction as F
from math import comb
from functools import lru_cache
import json
import check_history_capacity as hc
from check_paired import I, check, prior
from check_common_cost import log, entropy

for name, pin in {
    'check_history_capacity.py':'d486ca2fd1d86a46166a57192bdaec7711ecc392',
    'HISTORY_CAPACITY_RU.md':'fba1f4e726d90681c6a5c849165609aec2af0de1',
    '../2026-11-19/metric/EVENT_GAIN_SELECTION_RU.md':'653595f0e558037b6b79b78e839ca0d2ccea4f37',
}.items():
    check(prior.blob(prior.HERE/name)==pin,'changed input '+name)
fp, pp = hc.fp, hc.pp
v, L, wx = hc.v, hc.L, hc.wx
one, b = I(1), F(3,2)
a0,a1=hc.a,hc.b
qq = hc.qrange
mark = fp.enclosure


@lru_cache(None)
def limit_at(x):
    check(x>0,'positive ratio')
    return (1+I(x))*log(1+1/x)


def limit(x):
    # H(x)=(1+x)log_phi(1+1/x) decreases for all x>0.
    return I(limit_at(x.hi).lo,limit_at(x.lo).hi)


def prices(B):
    return [6+x+(B-8-x)*R+P*(7+2*x if R else B-8-x)
            for x,R,P in hc.labels]


def single_cover():
    # Use one enclosure for all strings in a multiplicity class.
    w = I(hc.weights[1].lo,hc.weights[0].hi)
    p = [w*(qq**(R+P))*((one-qq)**(2-R-P)) for x,R,P in hc.labels]
    logs = [log(t) for t in p]
    segments = []
    for j in range(8):
        for mask in range(1,256):
            if mask & (1<<j):
                continue
            ids = [i for i in range(8) if mask & (1<<i)]
            mass = sum(p[i] for i in ids)
            segments.append((j,ids,mass,limit(mass/p[j])))
    check(len(segments)==1016,'subset covers')
    # Necessary inequalities. In the last one j=4 is x=1, R=P=0.
    check((limit(p[3]/p[7])-b*(logs[7]-logs[3])).hi < 3, 'rare pair')
    for j in (1,2,5,6):
        check((limit(p[3]/p[j])-b*(logs[j]-logs[3])).hi < -6, 'middle pair')
    M = (1,2,5,6)
    mass = sum(p[i] for i in M)
    upper = limit(mass/p[4])-b*(logs[4]-I(min(logs[i].lo for i in M),
                                          max(logs[i].hi for i in M)))
    check(upper.hi<-9,'B=18 must fail')
    # All gaps are affine in B; both endpoint tables suffice.
    for B in (19,29):
        K = [u+b*z for u,z in zip(prices(B),logs)]
        least = min((cap - sum(p[i]*(K[j]-K[i]) for i in ids)/mass).lo
                    for j,ids,mass,cap in segments)
        check(least>F('.06'),'all event gains nonnegative')
    return {'covers':len(segments),'scaled_slack_above':'.06','minimum_range':19}


def chronological():
    h = I(entropy((a0,one-a0)).lo,entropy((a1,one-a1)).hi)
    l = I(pp.ell(a1).lo,pp.ell(a0).hi)
    w = hc.w0
    h0 = entropy((w,one-w))
    for B in list(range(19,30))+[-18,-19]:
        if B > 0:
            # Delta_X=M00+2M11=1-2 E Q+3 E Q^2.
            delta = one-2*qq+3*qq**2
            hc.info_test(one-w,pp.ell(one-w),h0,delta,2,3)
            work = [c-(3+x+(x if R else 1-x)+((x if R else 1-x) if P else
                    (1-x if R else x))) for (x,R,P),c in zip(hc.labels,prices(B))]
            check(max(work)-min(work)==B,'wrong work range')
        else:
            hc.info_test(one-w,pp.ell(one-w),h0,I(0),3,3)
        for x in (0,1):
            d,e = (B-8-x,7+2*x) if B>0 else (-B,-B)
            for delta in (d,e):
                hc.info_test(qq,l,h,delta,2,2+delta)
            hc.info_test(qq,l,h,d+(e*qq-b*h)-(d*qq-b*h),2,2+d)


def best(B,z,weights):
    return sum(weights[x]*((one-z)*(B-8-x)+z*(7+2*x)) for x in (0,1))


def thresholds():
    arc = hc.thresholds(qq,(one-qq)**2,I(pp.ell(a1).lo,pp.ell(a0).hi))
    at = hc.thresholds(v,(one-v)**2,L)
    out = {}
    for name,B in [('mean',21),('modal',27),('pressure',28)]:
        check((arc[name]-best(B,qq,hc.weights)).lo > F('.02'),'lower bound')
        check((arc[name]-best(B+1,qq,hc.weights)).hi < F('-.45'),'upper bound')
        out[name] = dict(last_safe=B,center_worst=mark(at[name]-best(B,v,wx)),
                         next=mark(at[name]-best(B+1,v,wx)))
    return out


def repeats():
    # Compare all products with the probability of ONE specified ideal string.
    delta = F(1,10**4)
    eta = F(1,10**6)
    check((one-hc.fp.p**132).lo**15*(1-eta)**30>1-delta and
          (one+hc.fp.p**132).hi**15*(1+eta)**30<1+delta, 'product enclosure')
    check(v.lo*eta>F('1e-9') and (1-v.hi)*eta>F('1e-9'),'per-bit error')
    R = F(1+delta,1-delta)
    offset = F('.001')
    check((b*log(R)).hi<offset,'log likelihood error')
    check(limit_at(1/R).hi+offset<3,'same score layer')
    t = v/(one-v)
    d = b*L-19
    check(F('.5453')<d.lo<d.hi<F('.5454'),'difference from integer')
    # A high price fails already on two individual strings.
    check((5*(20-b*L)-offset-limit(one/(R*t**5))).lo>F('.19'),'D>=20')
    # Lower prices violate the comparisons with groups centered at n matches.
    out = {}
    for n,h,price in [(6,1,17),(7,2,18),(15,4,19)]:
        x = 2**n*comb(2*n,n)*t**h
        excess = h*(b*L-price)-offset-limit(x/R)
        check(excess.lo>F('.08'),'group forces failure')
        out[n] = dict(price_at_most=price,atom_matches=n-h,group_matches=n,
                      group_size=2**n*comb(2*n,n),ideal_ratio=mark(x,9),
                      gap_above='.08')
    # Attainment. Inflated mass budgets dominate every layer for every j.
    check(t.hi<F('.001892'),'geometric tail bound')
    for n,D in [(6,18),(14,19)]:
        slope, radius = F('.5454')+19-D,F('.001892')
        cap = R*(2**n)*comb(2*n,n)
        total=F(0)
        weighted=F(0)
        for g in range(2*n,0,-1):
            mass = cap*radius**g
            total += mass
            weighted += mass*(g*slope+offset)
            gap = limit_at(total)-weighted/total
            check(gap.lo>F('.012'),'fractional upper envelope')
    return {'obstructions':out,'last_compatible_repeat_count':14,
            'attainable_at_6':[18,19],'only_contrast_at_7_to_14':19,
            'uniform_slack_above':'.012','largest_match_count':28}


def same_execution():
    power = 8*172323953
    sin,cos = fp.sincos(power-26,fp.p)
    signal = cos**2
    check((sin*cos).lo>0 and 0<(v-signal).lo<(v-signal).hi<F('1e-9'),'small real shift')
    values = []
    for i,j in ((1,2),(1,1)):
        active = hc.r*fp.gain_product(i,j)[1]
        law = [wx[x]*(active*signal**(R+P)*(one-signal)**(2-R-P)+
                    (one-active)*v**(R+P)*(one-v)**(2-R-P)) for x,R,P in hc.labels]
        fp.same(sum(law),one,'leaf law')
        check(law[0].lo>max(p.hi for p in law[1:]),'modal label')
        H = entropy(law)
        avg = sum((7+19*(R+P))*m for (x,R,P),m in zip(hc.labels,law))
        T = avg-b*H
        values.append({'mean':avg-H,'modal':T-log(law[0])/2,'pressure':T})
    diff = {k:14*(values[1][k]-values[0][k]) for k in values[0]}
    check(diff['mean'].hi<0 and diff['modal'].hi<0<diff['pressure'].lo,'opposite orientations')
    return {'signed_G_shift':power,'rare_probability':mark(signal,20),
            'fourteen_changes':{k:mark(v,20) for k,v in diff.items()}}


if __name__=='__main__':
    chronological()
    print(json.dumps(dict(draft_input='75e94cf4e8af9fb312f07a9ecb5fef196d63f049',
                           one=single_cover(),bounds=thresholds(),repetition=repeats(),
                           example=same_execution(),physical_event_invariance_forced=False,
                           GR_closed=False),indent=2,sort_keys=True))
