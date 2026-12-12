#!/usr/bin/env python3
"""Deterministic and adaptive interruption tests on actual record prefixes."""
from fractions import Fraction as F
from math import ceil, floor
from math import comb
import json

import check_count_heads as heads
from check_count_heads import joint, I, one, N, fp, b, check, log, entropy, band, prior

for name, pin in {
    'COUNT_HEADS_RU.md':'3b49cb4c1346e0431d486f30116512297fe2891d',
    'check_count_heads.py':'cf7bdb7e7a63b741d03d76b20b7967a4572dd50a',
    '../../../../A4D_RETAINED_HISTORY_READOUT_AND_NORMALIZER.md':
        'efe9023de8f9b06fc69dbafd88eeb71962524fcf',
    '../../../../A4D_GOLDEN_COST_CUT_CLOCK_MARKED_PROSPECTIVE_GATE_2026_10_22.md':
        '190c2eeba25bd2cc81ff8464c3c3d08433924e80',
}.items():
    check(prior.blob(prior.HERE/name)==pin,'changed input '+name)


def bit(t):
    check(0<t.lo<=t.hi<F(1,2),'interior rare outcome')
    return I(entropy((I(t.lo),1-I(t.lo))).lo,entropy((I(t.hi),1-I(t.hi))).hi)


def contrast(t):
    h = bit(t)
    L = log((1-t)/t)
    return L/2-h/(1-t),L/2+h/t


def endpoints(t,n):
    return [band(I(t.lo),n)[0],band(I(t.hi),n)[1]]


def last_label():
    t = I('.001887','.001889')
    lo,hi = contrast(t)
    check(lo.lo>6 and hi.hi<22,'integer price contrast')
    slope = b*log((1-t)/t)
    check(slope.lo>F('19.54') and slope.hi<F('19.55'),'entropy chord')
    delta = t.hi-t.lo
    check(t.lo-15*delta>F('.00185') and 14*t.hi+15*delta<F('.027'),
          'unequal contrasts cannot cancel modulo one')
    examples = {}
    for k in (-27,25):
        _,laws = joint.laws(k)
        out = []
        for p in laws:
            q0 = p[1]/(p[0]+p[1])
            q1 = p[3]/(p[2]+p[3])
            gap = q1-q0
            check(gap.lo>F('1e-17') and gap.hi<F('1e-16'),'positive mixture variance')
            out.append(band(gap,24))
        examples[str(k)] = out
    return dict(slope= endpoints(slope,6),next_probability_difference=examples,
                integer_contrast=[7,21],reaction_over_difference_above='.45')


def residues(q):
    # Exact fourth-root filter on the binomial count of double matches.
    x,y,r = 1-q,q,1-2*q
    n = N
    while n>1:
        check(n%2==0,'power-of-two sample')
        x,y,r = x*x-y*y,2*x*y,r*r
        n //= 2
    a = [(one+(-1)**j*r+2*z)/4 for j,z in enumerate([x,y,-x,-y])]
    e = I(-heads.fail,heads.fail)
    for h in a:
        check(h.lo>heads.fail,'four occupied residues')
    return [(a[j+2]+e)/(a[j]+a[j+2]+e) for j in range(2)]


def count():
    q = joint.control_law**2
    ts = residues(q)
    slack = F('.00126')
    sets = []
    for t in ts:
        lo,hi = contrast(t)
        sets.append(range(ceil(lo.lo-slack),floor(hi.hi+slack)+1))
    check(sets==[range(4,14),range(5,17)],'all integer parts')
    # Subdivide the one-dimensional binomial parameter to avoid losing
    # cancellation between the conditional entropy and the price.
    width = (q.hi-q.lo)/16
    pieces = []
    for a in range(16):
        t,u = residues(I(q.lo+a*width,q.lo+(a+1)*width))
        pieces.append((t,u,b*(bit(t)-bit(u))))
    gaps = {}
    for i in sets[0]:
        for j in sets[1]:
            vs = [t*i-u*j-diff for t,u,diff in pieces]
            val = I(min(x.lo for x in vs),max(x.hi for x in vs))
            check(-F(1,2)<val.lo<=val.hi<F(1,2),'nearest integer zero')
            gap = val if val.lo>0 else -val
            gaps[i,j]=gap
    best = gaps.pop((10,5))
    check(best.lo>slack and best.hi<min(g.lo for g in gaps.values()),'uniform reaction')
    changes = {}
    for k in (-27,25):
        _,laws = joint.laws(k)
        (t,u),(v,w) = [residues(p[3]+p[7]) for p in laws]
        offset = b*((bit(v)-bit(t))-(bit(w)-bit(u)))
        deltas = {(i,j):i*(v-t)-j*(w-u)-offset for i in sets[0] for j in sets[1]}
        winner = deltas.pop((11,14))
        check((winner*(1 if k==-27 else -1)).lo>F('1.88e-11')
              and joint.absmax(winner)<F('1.9e-11'),'nearest reaction change')
        check(all(a.lo>F('5e-10') or a.hi<-F('5e-10') for a in deltas.values()),
              'no fixed integer prices cancel the field contrast')
        changes[str(k)] = dict(least_change_at_11_14=endpoints(winner,19),
                               change_at_10_5=endpoints(deltas[10,5],19))
    return dict(next_bit_given_low_bit=[endpoints(t,11) for t in ts],
                integer_ranges=[[s.start,s.stop-1] for s in sets],
                checks=len(gaps)+1,nearest=[10,5],distance=endpoints(best,11),
                changes=changes)


def stopping():
    v = joint.control_law
    check((8*fp.p**6).hi<F('.446') and (2*fp.p**2).hi<1,'adaptive split')
    modal = (one-v)**2/2
    refund = 3+log(modal)/2
    check(refund.lo>F('2.27'),'modal normalization')
    for o in joint.offsets:
        check([(j*joint.num+o)//joint.SCALE for j in range(4)]==[0,19,39,58],
              'ledger increments')
    x = 2*v*(1-v)
    check(x.lo>F('.00376') and x.hi<F('.00378'),'noninteger stop')
    return dict(extension_weight_below='.446',modal_rebate_above='2.27',
                carry_stop_contrast=endpoints(x,10))


def consistent():
    # Billed separately is a witness of attainability, not a hypothesis of the bound.
    ev = joint.ev
    ev.chronological()
    ev.repeats()
    rho = F(10001,9999)
    t = joint.v/(1-joint.v)
    offset = F('.001')
    check((b*ev.L-ev.limit(t/rho)-offset).lo>6
          and (b*ev.L+ev.limit(one/(t*rho))+offset).hi<22,'integer adjacent levels')
    check(ev.limit_at(1/rho).hi+offset<3,'integer same level')
    a = joint.control_law
    w = a**2
    check(56*(a.hi+w.hi)<F('.107') and 56*w.hi/a.lo<F('.107')
          and 2+28*(a.hi+w.hi)<3 and (fp.p**132).hi<F('1e-27')
          and 6*F('1e-27')/w.lo<F('1e-18'),'history-independent average digits')
    check(15-2*2>=11 and 2*4<=11,'matching and completion to eleven')
    ratio = 2**15*comb(30,15)*t**4
    gap = 4*(b*ev.L-19)-offset-2*(rho-1)-ev.limit(ratio/rho)
    check(gap.lo>F('.085'),'fifteen with adaptive integer charges')
    return dict(last_consistent_depth=14,history_reset_required=False,
                gap_over_group_bound=endpoints(gap,8))


if __name__=='__main__':
    heads.compiler()
    print(json.dumps(dict(draft_input='a1861f4cad8e56de5c70496f86c030dcb9b73b02',
                          last=last_label(),count=count(),adaptive=stopping(),depth=consistent(),
                          physical_stop_law_forced=False,GR_closed=False),
                     indent=2,sort_keys=True))
