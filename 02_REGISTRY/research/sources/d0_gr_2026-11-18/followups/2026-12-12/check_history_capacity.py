#!/usr/bin/env python3
"""Three actual prefixes. Price oscillation above the physical bits and the modal path."""
from fractions import Fraction as F
from itertools import product
from functools import lru_cache
import json

import check_prefix_quantum as pq
import check_field_preparation as fp
from check_paired import I, check, prior
from check_common_cost import log, ell, entropy

for file, pin in {
    "check_prefix_quantum.py":"08c56190270598ef89639ce1026cea957518ce27",
    "PREFIX_QUANTUM_RU.md":"b4c8f7f483bc96eac66a68f4659316cf08d6766f",
    "check_field_preparation.py":"88ba4130a0f74ff00c10c505af18aeac33f3bfb9",
    "MASK_RETURN_RU.md":"9da0ca4eb01119f2ff666ccefebf73b5b1e56829",
    "../../../../../../01_BOOKS/BOOK_03_FINITE_ACTION_OPERATORS_AND_SCENE_DYNAMICS.md":
        "75eb70d55e221c5837bd9cbb0068a6d2d024f8e4",
    "../../../../A4D_NATIVE_FULL128_GLOBAL_MODAL_HISTORY_MDLCLOCK_AND_SOURCE_2026_10_19.md":
        "fefb31349ab635fb8ea512c282f1bd9e0bb14674",
}.items():
    check(prior.blob(prior.HERE/file)==pin, 'changed input '+file)

half = F(1,2)
pp = pq.pp
sin, cos = fp.sincos(26,fp.p)
v = cos**2
check((sin*cos).hi < 0, 'orientation at -26')
pq.floor_proof(v)
L = pp.ell(v)
r,wx = fp.r,fp.wx
labels = list(product(range(2),repeat=3))  # x,R,P
band = fp.enclosure
a,b = I(".001887"),I(".001889")
check(a.hi < v.lo < v.hi < b.lo, "common arc")
qrange = I(a.lo,b.hi)
w0 = I(half,wx[0].hi)
weights = [w0,1-w0]


def info_test(q,l,h,delta,c0,c1):
    # Conditional gain for branch 1 with probability q and effective price gap delta.
    gains = (h-q*(delta-half*l), h+(1-q)*(delta-half*l))
    for g,c in zip(gains,(c0,c1)):
        check(g.lo>0 and g.hi<c-1, 'violates conditional threshold')
    return min(min(g.lo,c-1-g.hi) for g,c in zip(gains,(c0,c1)))


def extremizer(B,x):
    sign = 2*x-1
    return B+sign-7, min(21,B-sign),7


@lru_cache(None)
def certify(B):
    # Posterior probabilities of the second match stay in the same arc by averaging.
    h = I(entropy((a,1-a)).lo,entropy((b,1-b)).hi)
    l = I(pp.ell(b).lo,pp.ell(a).hi)
    gaps,prices,work = [],[],[]
    for x in range(2):
        A,d,e = extremizer(B,x)
        check(7<=A<=21 and 7<=d<=21 and 7<=e<=21, 'invalid contrasts')
        for D in (e,d):
            gaps.append(info_test(qrange,l,h,D,2,2+D))
        eff = A+(qrange*e-F(3,2)*h)-(qrange*d-F(3,2)*h)
        gaps.append(info_test(qrange,l,h,eff,2,2+A))
        for R,P in product(range(2),repeat=2):
            y = x if R else 1-x
            out = y if P else 1-y
            cost = (2+x,2+A*R,2+P*(e if R else d))
            check(all(c>=1+t for c,t in zip(cost,(x,y,out))),'physical bit')
            prices.append(sum(cost))
            work.append(sum(cost)-3-x-y-out)
    check(max(work)-min(work)==B,'budget')
    # Same future laws. Delta_X=1+2 Pr(R=1)+(d1-d0)Pr(01).
    h0 = I(entropy((w0,1-w0)).lo,entropy((w0,1-w0)).hi)
    gaps.append(info_test(1-w0,pp.ell(1-w0),h0,I(1,1+2*b.hi),2,3))
    check(min(gaps)>F('0.001'),'uniform strict margin on all edges')
    return prices


def contrast(B,mid,ws):
    return sum(ws[x]*(B+2*x-1+(1-2*mid)*(min(21,B-(2*x-1))-7))
               for x in (0,1))/2


def thresholds(mid,mode,log_odds):
    return {"mean":log_odds,"modal":F(3,2)*log_odds-half*(1-mid)/(ell*mode),
            "pressure":F(3,2)*log_odds}


def sharp_bounds():
    out = {}
    reference = thresholds(v,(1-v)**2,L)
    box = thresholds(qrange,(1-qrange)**2,I(pp.ell(b).lo,pp.ell(a).hi))
    for name,B in (("mean",16),("modal",23),("pressure",25)):
        good = box[name]-contrast(B,qrange,weights)
        bad = box[name]-contrast(B+1,qrange,weights)
        check(good.lo>F(".028") and bad.hi<-F(".42"),'sign on the arc')
        out[name] = {'last_safe':B,'center_worst':band(reference[name]-contrast(B,v,wx)),
                     'center_next':band(reference[name]-contrast(B+1,v,wx)),
                     'arc_safe_above':'0.028','arc_next_below':'-0.42'}
    return out


def actual_rows():
    # Shift of an H-controlled t1*t2 on the same four settings, not an interpolated gate.
    power = 8*186946
    s,c = fp.sincos(power-26,fp.p)
    u1 = c**2
    check((s*c).lo>0 and a.hi<u1.lo<u1.hi<v.lo,'nonzero same-arc shift')
    rows = []
    for i,j in ((1,2),(1,1)):
        hit = fp.gain_product(i,j)[1]
        Q = [r*hit,1-r*hit]
        m = [wx[x]*sum(prob*t**(R+P)*(1-t)**(2-R-P)
                       for t,prob in zip([u1,v],Q)) for x,R,P in labels]
        fp.same(sum(m),I(1),'all leaves')
        check(m[0].lo>max(z.hi for z in m[1:]),'unique mode')
        rows.append((m,entropy(m)))
    return power,u1,rows


def physical(B,rows):
    prices = certify(B)
    vals = []
    for m,h in rows:
        cost = sum(t*c for t,c in zip(m,prices))
        T = cost-F(3,2)*h
        individual = [T-half*log(t) for t in m]
        check(individual[0].hi<min(t.lo for t in individual[1:]),'wrong minimizer')
        fp.same(sum(u*t for u,t in zip(individual,m)),cost-h,'mean action')
        vals.append(dict(mean=cost-h,pressure=T,modal=individual[0]))
    return {name:vals[1][name]-vals[0][name] for name in vals[0]}


if __name__=='__main__':
    check(all(certify(B) for B in range(15,27)), 'attainment')
    bounds = sharp_bounds()
    power,u1,rows = actual_rows()
    for name,item in bounds.items():
        B = item['last_safe']
        lo = physical(B,rows)[name]
        hi = physical(B+1,rows)[name]
        check(lo.lo>0 and hi.hi<0, 'finite witness')
        item['pair_at_last_safe'] = band(lo,20)
        item['pair_at_next'] = band(hi,20)
    print(json.dumps(dict(draft_input='966f84c1aa3d05800894ad14a050e8fe5c88fd8a',
        n=44,k=-27,minimum_work_range=15,verified_ranges=[15,26],
        t1_t2_power=power,rare_signal=band(u1),rare_base=band(v),
        modal_leaf_XYB=[0,1,0],thresholds=bounds,
        selected_physical_work=False,GR_closed=False),indent=2,sort_keys=True))
