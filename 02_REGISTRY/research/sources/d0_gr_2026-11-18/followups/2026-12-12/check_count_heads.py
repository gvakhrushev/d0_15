#!/usr/bin/env python3
"""Coherent two-count readout before the 3N real NC1. No logical regrouping."""
from fractions import Fraction as F
from itertools import product
import json

import check_joint_history as joint
from check_joint_history import I, check, band, fp, prior, absmax, ln, log, entropy, ell, N

for name, pin in {
    'check_joint_history.py':'e5947ef663a64eedd8131ad4f24319cd0dedddae',
    'JOINT_HISTORY_RU.md':'7b8aa279f4b47c33e1c593521ca5f6c7227ee649',
    '../2026-11-19/metric/SEED_NC1_RECORD_CLOCK_RU.md':'9fa9c65ef11a5eb6d3ec352737b336c691b51049',
}.items():
    check(prior.blob(prior.HERE/name)==pin, 'changed input '+name)

g = 42219672400831
powers = [-570392981675532, -1269044412624511, -1283384208769947, 7169898072718,
          987432870823104, -490131486375193, 1387644181056840, 693822090528420,
          346911045264210, 1157303444418850, -405196199577320, 781249821998085,
          -1242085013245394, -1604890428409442, 181402707582024, 90701353791012,
          -938497244891239]
d = 2*len(powers)
b = F(3,2)
one = I(1)
err = F('1.4e-10')
fail = d*err**2
check(len(powers)==N.bit_length() and g%2==1,'word layout')


def compiler():
    # Signed exponent on the new target. A control parity conjugates
    # the rotation, including on the second input column of the target.
    for x,y,z in product(range(2),repeat=3):
        r,s,t = (-1)**(x^y),(-1)**(y^z),(-1)**(x^z)
        for sign in (-1,1):
            check(1+sign*(r+s)+t==4*int(r==s==sign),'local count')
    guard = absmax(fp.sincos(g,fp.p)[0])
    check(guard < F('5e-15'),'small offset')
    c = I(0)  # cos(pi/2)
    letters,cx,negative = 0,0,0
    for j,m in enumerate(powers):
        if j==0:
            c = ((1+c)/2).sqrt()
        t,c = ((1-c)/2).sqrt(),((1+c)/2).sqrt()
        sm,cm = fp.sincos(abs(m),fp.p)
        delta = absmax((sm if m>0 else -sm)*c-cm*t)
        check(delta<F('5e-16') and guard+4*N*delta<err,'angle modulo pi')
        for h in range(2**j):
            # Compact form of sum 2^(l+1)(-1)^h_l
            signed = 2*((2**j-1)-h)-2*h
            check(-2*(2**j-1)+signed==-4*h,'past count correction')
        for sign in (-1,1):
            # g-1 on a fresh v, then the constant and each nonconstant term.
            runs = [(g-1,1),(m*(N-2*(2**j-1)),1),(sign*m,2*N),(m,N)]
            runs += [(m*2**(l+1),1) for l in range(j)]
            letters += sum(abs(length)*times for length,times in runs)
            negative += sum(times for length,times in runs if length<0)
            cx += 12*N+2*j
    check(fail<F('7e-19'),'error for entire transcript')
    return dict(count_heads=d,extra_births=2*d,offset=g,powers=powers,
                G=letters+d,negative_runs=negative,CX=cx+6*negative+2*d,SourceI=4*negative,
                wrong_count_upper='7e-19')


def integer_model():
    eta = I(joint.width)/joint.v
    B = b*2*N*log((1+eta)/(1-eta))
    # Rounding of prefix reference log costs with <= .005 evaluation error
    # before nearest integer. This yields integer differences even on tiny branches.
    W = B+F('1.01')
    check(W.hi<F('1.45') and ell.hi*W.hi<1,'nonnegative gain')
    check(4-W.hi>2 and 4-2*W.hi>1,'bit length and net cost')
    return dict(osc_K_upper='1.45',net_lower='1.10',integer_payment_lower=3)


def pair(k):
    _,(P,Q) = joint.laws(k)
    shift = max(absmax(q/p-1) for p,q in zip(P,Q))
    R = N*shift/(1-N*shift)
    check(0<R<F('.021'),'likelihood span')
    chi = sum((q-p)*(q-p)/p for p,q in zip(P,Q))
    kl = sum(q*ln(q/p) for p,q in zip(P,Q))
    check(chi.lo>0 and kl.lo>0 and N*chi.hi<1,'distinct positive inputs')
    main = ((d*N*chi/(1-N*chi)).sqrt()/N+b*kl)/ell
    residual = 2*R*I((3*N+d)*fail).sqrt()/(N*ell)
    total = main+residual
    check(total.hi<F('4.4e-10'),'honest chronological normalizer')
    # Each full record has a correct transcript with conditional probability >=1-fail.
    # Entropy overhead <= h(fail)+fail*d log(2), both settings in [0,overhead].
    overhead = (entropy((I(fail),1-I(fail)))+fail*d*log(I(2)))/(2*N)
    check(overhead.hi<F('1e-21'),'entropy overhead')
    check((1-fail)*P[0].lo>max(v.hi for v in P[2:4])
          and (1-fail)*Q[0].lo>max(v.hi for v in Q[2:4]),'gap to changing pattern')
    for law in (P,Q):
        for x in range(2):
            check(max(law[4*x+i].hi for i in (1,2,3))<(1-fail)*law[0].lo,
                  'changed count has a different pair type')
    margin = I(-total.hi,total.hi)
    avg = (entropy(Q)-entropy(P))/2+margin+I(-overhead.hi,overhead.hi)
    modal = -log(Q[0]/P[0])/2+margin
    sign = 1 if k==25 else -1
    check((sign*modal).lo>F('1.5e-10') and (sign*avg).lo>F('3.25e-9'),
          'both full price signs')
    def outer(x):
        return [band(I(x.lo),16)[0],band(I(x.hi),16)[1]]
    return dict(ideal_projection_bound=band(main,18),
                noisy_projection_correction=band(residual,19),
                abs_T_change_per_launch_upper='4.4e-10',
                mean_per_launch=outer(avg),minimum_per_launch=outer(modal))


def clock():
    heat = joint.clock()
    p = fp.p
    # NC1 passive head/tail on the two nonzero normalized outcomes.
    c = p.sqrt()
    amp0 = c*(c*(c*c-p*p)+p*(2*c*p))
    amp1 = p*c
    fp.same(amp0,p,'passive zero')
    fp.same(amp1**2,p**3,'passive one')
    fp.same(amp0**2+amp1**2,p,'all flag outcomes')
    return dict(root_rank=8,terminal_rank='2^34 * 8^(N+1)',multiplier='p^34',
                J_change_below=heat['J_pair_upper'],heat_change_below=heat['heat_pair_upper'])


if __name__=='__main__':
    print(json.dumps(dict(draft_input='520d513b2a529883d948be73842e17db234fa36d',
                          runs=N,extra_primitives=compiler(),price_example=integer_model(),
                          k_minus27=pair(-27),k_plus25=pair(25),clock=clock(),
                          actual_task_forced=False,GR_closed=False),indent=2,sort_keys=True))
