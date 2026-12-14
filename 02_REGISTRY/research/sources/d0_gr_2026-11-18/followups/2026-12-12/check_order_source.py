#!/usr/bin/env python3
"""Signed order tests on a single physical preparation. No independent field copies."""
import json
from itertools import product
from fractions import Fraction as F
from math import factorial
import check_count_heads as heads
from check_count_heads import I, one, fp, check, band, ln, log, entropy, ell, prior, joint

for name,pin in {
    'COUNT_HEADS_RU.md':'3b49cb4c1346e0431d486f30116512297fe2891d',
    'check_count_heads.py':'cf7bdb7e7a63b741d03d76b20b7967a4572dd50a',
    'MINIMUM_RU.md':'8f57508ab7cd2a5ac51d96c1d084db95b6b61d3c',
    'MASK_RETURN_RU.md':'9da0ca4eb01119f2ff666ccefebf73b5b1e56829',
    'FIELD_PREPARATION_RU.md':'58b78d1be4a1cb4cc60946b34db656ccadc93f1b',
    '../2026-11-19/conditional/CYLINDERS_RU.md':'db54e400a39b3e2935d5823bfaf9aa2951b05ebd',
    '../../../../../../01_BOOKS/BOOK_03_FINITE_ACTION_OPERATORS_AND_SCENE_DYNAMICS.md':
        '75eb70d55e221c5837bd9cbb0068a6d2d024f8e4',
}.items():
    check(prior.blob(prior.HERE/name)==pin,'changed input '+name)

p = fp.p
b = 2*p**3
tau = b/(1-b)
mask_n = 18
epsilon = p**(3*mask_n)
per_type = 2**19
K = 3*per_type
d = 3*per_type.bit_length()
g = heads.g
powers = [2695026866813341,10494910976415598,5247455488207799,-6523669798905028,
          7518272567800850,-7020971183352939,-5143195515920906,-2571597757960453,
          346911045264210,-10606651944621259,-6936035896555066,7312089518975831,
          5288754683732352,-8135730125387188,6712242404559770,3356121202279885,
          -10734756790357858,-5367378395178929,-1050979273345028,10254617830580850]


def outer(x,n=16):
    return [band(I(x.lo),n)[0],band(I(x.hi),n)[1]]


def half_walk(flag):
    # Meet in the middle on three live wires, with every old port and spin allowed.
    # A backwards step is only a reachability computation.
    forms = {i:tuple(bin(i & w).count('1')%2 for w in range(8)) for i in range(1,8)}
    e = tuple(0 if flag is None else 2*forms[2][w]*(forms[1][w]^flag) for w in range(8))
    step = 1 if flag is None else -1
    last = {((1,2,4),e)}
    seen = {next(iter(last)):0}
    for j in range(1,7):
        now = set()
        for f,a in last:
            now.add((f,tuple((u+step*z)%4 for u,z in zip(a,forms[f[2]]))))
            for i,h in product(range(3),repeat=2):
                if i==h:
                    continue
                m = list(f)
                m[i] ^= f[h]
                now.add((tuple(m),a))
        last = now-seen.keys()
        seen.update(dict.fromkeys(last,j))
    return seen


def phases():
    src = prior.native.SOURCE_I_LOCAL
    v = p.sqrt()
    forward = half_walk(None)
    for flag in (0,1):
        back = half_walk(flag)
        check(min(forward[x]+back[x] for x in forward.keys() & back.keys())==12,
              'shortest joint phase word on three wires')
        # Reduction to three nonzero linear forms when all other bits vanish.
        options = [(a,c,u) for a,c,u in product(range(4), repeat=3)
                   if all((a*r+c*x+u*(r^x)-2*x*(r^flag))%4==0
                          for r,x in product(range(2),repeat=2))]
        best = min(options,key=sum)
        check(sum(best)==5 and best==((3,1,1) if flag else (1,1,3)),'minimum phase count')
        ops = []
        counts = (3,3,1,1) if flag else (3,1,3,1)
        for control,copies in zip((0,1,0,1),counts):
            ops.extend(['S']*copies+[(control,2)])
        check(len(ops)==12,'routed phase')
        for r,x,o,h in product(range(2),range(2),range(2),range(4)):
            data = [r,x,o]
            spin,phase = h,1
            for op in ops:
                if op=='S':
                    col = 4*data[2]+spin
                    row, = [i for i in range(8) if src[i,col]]
                    phase *= src[row,col]
                    data[2],spin = divmod(row,4)
                else:
                    a,c = op
                    data[c] ^= data[a]
            check((data,spin,phase)==([r,x,o],h,(-1)**(x*(r^flag))),'all phase columns')
        for r in (0,1):
            z = (-1)**(r^flag)
            # G^(-1) diag(1,z) v including coherent subtraction.
            a,c = v*v+z*p*p, v*p*(z-1)
            fp.same(a*a+c*c,one,'unit mass')
            fp.same(c*c,2*b*(r^flag),'golden dark port')
    check(b.lo>p.hi**2 and b.hi<F(1,2),'oriented entropy arc')
    return dict(minimum_SourceI_alone=5,minimum_phase_length=12,
                used_SourceI=8,used_CX=4,verified_columns=64,
                positive_and_negative_phase_equal_length=True,
                dark_on_agreement=True,bright=band(2*b,18))


def orders():
    # 4*t1*t2 = 1 - chi1 - chi2 + chi12.
    vals = []
    for a,c in product(range(2),repeat=2):
        x,y = (-1)**a,(-1)**c
        row = [-x,-y,x*y]
        check(sum(row)==4*a*c-1,'signed comparison')
        vals.append(sum(1+r for r in row)//2)
    check(vals==[1,1,1,3],'minimal integer load')
    check([3-u for u in vals]==[2,2,2,0],'reverse equal cost')
    hit = [fp.gain_product(1,l)[1] for l in (2,1)]
    delta = 4*per_type*epsilon*(hit[1]-hit[0])
    check(delta.lo>0,'physical change')
    return delta


def count_heads():
    # One count per character. 4(m - h) = 2(L - 2^j + 1 - sum signs + prefix).
    c = I(0)
    guard = joint.absmax(fp.sincos(g,p)[0])
    err = F('2e-10')
    check(len(powers)==per_type.bit_length() and g%2==1,'count length and support')
    cx,ng,neg = 0,0,0
    for j,m in enumerate(powers):
        if j==0:
            c = ((1+c)/2).sqrt()
        t,c = ((1-c)/2).sqrt(),((1+c)/2).sqrt()
        s,a = fp.sincos(abs(m),p)
        delta = joint.absmax((s if m>0 else -s)*c-a*t)
        check(guard+4*per_type*delta<err,'all count angles')
        for count,h in product((0,per_type//2,per_type),(0,2**j-1)):
            check(2*(per_type-2**j+1-(per_type-2*count)+(2**j-1-2*h))
                  ==4*(count-h),'offset')
        groups = [(g-1,1),(2*m*(per_type-2**j+1),1),(-2*m,per_type)]
        groups += [(2*m*2**l,1) for l in range(j)]
        ng += 3*sum(abs(a)*n for a,n in groups)
        neg += 3*sum(n for a,n in groups if a<0)
        cx += 3*(2*per_type+2*j)
    fail = d*err**2
    check(fail<F('2.5e-18'),'count error')
    # Excludes common field preparation, release and the final clock tail.
    # K mask banks, probes, inverse on each, then all NC1.
    parity_cx = 2*per_type*(3*(mask_n-1)+2*(1+1+2))
    return fail,dict(counts=3,report_heads=K,count_heads=d,
                     births=(mask_n+2)*K+2*d,
                     CX=parity_cx+10*K+cx+6*neg+2*(K+d),
                     SourceI=12*K+4*neg,G=2*K+d+ng,offset=g,powers=powers,
                     any_count_error_below='2.5e-18')


def bounds(fail):
    delta = orders()
    y = K*epsilon
    check(y.hi<F('8.2e-6'),'small collective signal')
    # Bound the density of the mixture relative to the common product at epsilon=0.
    lo,hi = 1-y,one/(1-y)
    R = hi/lo-1
    w = K*tau*epsilon**2
    E = w/(1-w)
    X = 4*E/lo
    T = ((d*X).sqrt()+2*R*I((K+d)*fail).sqrt()+F(3,2)*X)/ell
    W = F('1.01')+F(3,2)*log(hi/lo)
    check(W.hi<F('1.011') and ell.hi*W.hi<1 and 4-2*W.hi>1,
          'actual integer prefix model')
    # Modal word remains all zeros even when the most likely count can err.
    check((tau*(1+epsilon)/(1-tau*epsilon)).hi<1-fail,'unique modal word')
    # Exact relative entropy remainder for the average; logarithmic remainder
    # for the all-zero mixture. Count overhead is conditional on raw records.
    count_error = entropy((I(fail),1-I(fail)))+fail*d*log(I(2))
    avg_err = T+(E/ell+count_error)/2
    z = tau*y
    log_error = z*z/(2*(1-tau*epsilon))+z*z/2
    modal_err = T+log_error/ell
    av = b*log((1-b)/b)*delta/2
    mode = tau*delta/(2*ell)
    check((av-avg_err).lo>0 and (mode-modal_err).lo>0,'both signs for any common bill')
    check((2*b-1).hi<0,'reference counterfactual')
    return dict(scaled_polynomial_change=band(delta,18),mixture_chi_square_below=outer(X,21)[1],
                normalization_below=outer(T,17)[1],integer_range_below='1.011',
                mean_change=outer(av+I(-avg_err.hi,avg_err.hi)),
                modal_change=outer(mode+I(-modal_err.hi,modal_err.hi)),
                reverse_negates_both_intervals=True)


def clock():
    beta = 2*p**2
    heat = 264*(beta/11)**32/(359*beta*factorial(32)*(1-beta/363))
    check(heat.hi<F('1e-68'),'two clock degrees')
    z = F(1,2**20)
    check(8*z/(1-z)<1 and (p**5).hi<F('.1'),'all prestates')
    return dict(root_rank=8,terminal_rank='8*2^'+str(K+d),
                J_change_below='10^(-'+str((K+d)//5)+')',heat_change_below='1e-68')


if __name__=='__main__':
    fail,inventory = count_heads()
    print(json.dumps(dict(draft_input='a0c0b2a35e6a1e9bcb6393cd5f9e7984a800fcb8',
                          comparison=phases(),order_measurements=inventory,
                          shared_field=bounds(fail),clock=clock(),
                          signed_task_forced=False,GR_closed=False),indent=2,sort_keys=True))
