#!/usr/bin/env python3
"""Exact sufficient statistic and finite power-of-two readout of the total."""
from fractions import Fraction as F
import json
from check_common_cost import ln, ell, log, entropy
import check_count_heads as heads
from check_count_heads import I, one, N, fp, b, check, band, prior, joint

for f,pin in {
    'COUNT_HEADS_RU.md':'3b49cb4c1346e0431d486f30116512297fe2891d',
    'check_count_heads.py':'cf7bdb7e7a63b741d03d76b20b7967a4572dd50a',
}.items():
    check(prior.blob(prior.HERE/f)==pin,'changed input '+f)

S = 10**65


def power(v):
    for _ in range(16):
        v = v*v
    check(N==2**16,'sample')
    return v


def residues(p):
    base = [p[0]+p[4],2*(p[1]+p[5]),p[3]+p[7]]
    check(all(p[4*x+1].lo==p[4*x+2].lo and p[4*x+1].hi==p[4*x+2].hi for x in (0,1)),
          'equal single matches')
    def rounded(up):
        def rnd(x):
            return -((-x)//1) if up else x//1
        a = [rnd((v.hi if up else v.lo)*S) for v in base]+[0]*253
        for _ in range(16):
            out = [0]*256
            for i,x in enumerate(a):
                if x:
                    for j,y in enumerate(a):
                        out[(i+j)%256] += x*y
            a = [rnd(F(z,S)) for z in out]
        return a
    p8 = [I(F(x,S),F(y,S)) for x,y in zip(rounded(False),rounded(True))]
    check(sum(p8).lo<=1<=sum(p8).hi and min(x.lo for x in p8)>0,'outward cyclic law')
    return {8:p8,7:[x+y for x,y in zip(p8[:128],p8[128:])]}


def word():
    # 2K = 2N + sum sigma + sum tau. Use m'_j=2m_j for the first 8 powers.
    heads.compiler()
    cx,ng,neg = 0,0,0
    for j,m in enumerate(heads.powers[:8]):
        r = [(heads.g-1,1),(2*m*(2*N-(2**j-1)),1),(2*m,2*N)]
        r += [(2*m*2**l,1) for l in range(j)]
        ng += sum(abs(a)*n for a,n in r)
        neg += sum(n for a,n in r if a<0)
        cx += 8*N+2*j
    eps = F('2.7e-10')
    check(F('5e-15')+8*N*F('5e-16')<eps,'bit error')
    fail = 8*eps**2
    check(fail<F('6e-19'),'noise budget')
    return fail,dict(G=ng+8,negative_runs=neg,SourceI=4*neg,CX=cx+6*neg+16,births=16)


def pair(k,fail):
    p,q = joint.laws(k)[1]
    a = ln(q[1]*p[0]/(p[1]*q[0]))
    c = ln(q[3]*p[0]/(p[3]*q[0]))-2*a
    check(c.lo>F('2.96e-14') and N*c.hi<F('.013')*min(abs(a.lo),abs(a.hi))
          and a.lo*a.hi>0,'distinct likelihood classes')
    P,Q = residues(p),residues(q)
    chi = sum((y-x)*(y-x)/x for x,y in zip(p,q))
    kl = sum(y*ln(y/x) for x,y in zip(p,q))
    V = power(1+chi)-1
    M = -log(q[0]/p[0])/2
    H = (entropy(q)-entropy(p))/2
    R = max(joint.absmax(y/x-1) for x,y in zip(p,q))
    R = N*R/(1-N*R)
    noise = 2*R*I(fail).sqrt()
    out = {}
    for d in (7,8):
        proj = sum((y-x)*(y-x)/x for x,y in zip(P[d],Q[d]))
        err = (V-proj).sqrt()
        low = (err-noise)*I(3*N).sqrt()/(N*ell)
        if low.hi<0:
            low = I(0)
        high = ((d*V).sqrt()+(err+noise)*I(3*N+d).sqrt())/(N*ell)+b*kl/ell
        out[d] = dict(ideal_L2_residual=band(err,22),certificate_lower=band(low,21),
                      certificate_upper=band(high,21))
        if d==7:
            check(low.lo>joint.absmax(M),'seven-bit residual')
        else:
            sign = 1 if k==25 else -1
            h_extra = (entropy((I(fail),1-I(fail)))+fail*d*log(I(2)))/(2*N)
            check(h_extra.hi<F('1e-21') and high.hi<F('2.13e-10')
                  and (sign*M-high).lo>F('3.77e-10') and (sign*H-high-h_extra).lo>F('3.48e-9'),
                  'eight bits preserve both signs')
    return dict(single=band(a,22),double_correction=band(c,22),projection=out)


if __name__=='__main__':
    fail,inventory = word()
    total = (N+1)*(N+2)//2
    check(2**31<total<2**32,'exact capacity')
    print(json.dumps(dict(draft_input='c5f668e76d891b150f52ff968d68694f5eaf2ed0',
                          exact_classes=total,exact_bits=32,extra_primitives_8=inventory,
                          k_minus27=pair(-27,fail),k_plus25=pair(25,fail),
                          physical_minimum_proved=False,GR_closed=False),indent=2,sort_keys=True))
