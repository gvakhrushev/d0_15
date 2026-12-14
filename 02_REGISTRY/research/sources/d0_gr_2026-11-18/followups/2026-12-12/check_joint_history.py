#!/usr/bin/env python3
"""A common integer ledger, uniform two-law limits and the joint RC3 estimate."""
from fractions import Fraction as F
from math import factorial
import json
import check_event_order as ev
from check_common_cost import ln, log, entropy
from check_paired import I, check, prior

for name,pin in {
    'check_event_order.py':'dfa78fb781f484e47f673756087d852939506527',
    'EVENT_ORDER_RU.md':'d6f650dec39eda59507014ed63d4cecd00b95bb3',
    '../2026-11-19/metric/LOCAL_GIBBS_RECORDS_RU.md':'91be5393b465e21fa1f95cc38643fd50a91ec3f1',
}.items():
    check(prior.blob(prior.HERE/name)==pin,'changed input '+name)

N = 65536
SCALE = 2**20
num = 20494805
den = F(num,SCALE)
offsets = (0,21670)
v, ell, band, fp = ev.v,ev.hc.ell,ev.mark,ev.fp
one = I(1)
b = F(3,2)
width = F(1,10**9)
control_law = I(v.lo-width,v.hi+width)
L = ev.L
power = 1378591624


def absmax(t):
    return max(abs(t.lo),abs(t.hi))


def ledger():
    bias = fp.p**132
    eps = I(width)/v
    err = b*L-den
    check(0<err.lo<err.hi<F(1,2*SCALE),'dyadic calibration')
    W = (one+2*N*absmax(err)+3*N*log((1+eps)/(1-eps))+
         b*N*log((1+bias)/(1-bias)))
    check(W.hi<F('1.451') and W.hi*ell.hi<1,'all conditional questions')
    # The continuation average K changes by no more than its range.
    # For the common next outcome the change is suppressed by the rare probability.
    for t,c in ((control_law,21),(1-control_law,2)):
        x = -log(t)
        delta = (1-t)*W
        check((x-delta).lo>F('.001') and (x+delta).hi<c-1,'net threshold at Y,b')
    # The count is independent of X including through subsequent Y and b.
    w = ev.hc.w0
    h = entropy((w,1-w))
    for t in (w,1-w):
        g = log(t)/2+b*h
        check(g.lo>1 and g.hi<2,'net threshold at X')
    for off in offsets:
        check((num*2*N+off)//SCALE==2561850 and off//SCALE==0,'same extremes')
        for k in range(2*N):
            check(((k+1)*num+off)//SCALE-(k*num+off)//SCALE in (19,20),'integer step')
    return dict(range_K_upper='1.451',resolution=SCALE,numerator=num,
                maximum_increment_total=2561850,minimum_increment_total=0)


def carry():
    # Binomial mass divided by its mass at the mode. Work outwards to avoid underflow.
    n = 2*N-1
    j,last = 247,1000
    weights = {j:one}
    for k in range(j,last):
        weights[k+1] = weights[k]*((n-k)*v)/((k+1)*(1-v))
    for k in range(j,0,-1):
        weights[k-1] = weights[k]*(k*(1-v))/((n-k+1)*v)
    q = (n-last)*v/((last+1)*(1-v))
    check(q.hi<F('.25'),'tail ratio')
    tail = I(0,(weights[last]*q/(1-q)).hi)
    total = sum(weights.values())+tail
    out = {}
    for off in offsets:
        hits = sum(w for k,w in weights.items()
                   if ((k+1)*num+off)//SCALE-(k*num+off)//SCALE == 20)
        slope = b*L-19-(hits+tail)/total
        check(slope.lo>F('.00227') if off else slope.hi<F('-.000085'),'normalization sign')
        out[str(off)]=band(slope,18)
    return out


def clock():
    # Passive h and terminal ranks for an identical product of the measured runs.
    beta = 2*fp.p**2
    heat = 264*(beta/11)**32/(359*beta*factorial(32)*(1-beta/363))
    check(heat.hi<F('1e-68'),'two Hodge degrees')
    r,A,p = fp.r,fp.A,fp.p
    cs = (1-A)**2/(1-r)+A**2/r
    h = p**26*ev.hc.w0**3*(p**2+p**3*(1+p**6)+p**8)*cs
    check(h.hi<F('1e-5'),'one-run compression upper')
    z = F(1,2**20)
    check(8*z/(1-z)<1,'log bound')
    return dict(heat_pair_upper='1e-68',one_h_upper='1e-5',
                J_pair_upper='10^(-'+str(5*N)+')',root_rank=8,leaf_rank='8^(N+1)')


def laws(k):
    # Same monomial on the same two field preparations. No retuning of the charges.
    s,c = fp.sincos(power+k+1,fp.p)
    rare = c**2
    check(0<absmax(rare-v)<width and (rare-v).lo*(rare-v).hi>0,'angle')
    out=[]
    for i,j in ((1,2),(1,1)):
        hit = ev.hc.r*fp.gain_product(i,j)[1]
        a = [ev.wx[x]*(hit*rare**(R+P)*(1-rare)**(2-R-P)+
                    (1-hit)*v**(R+P)*(1-v)**(2-R-P)) for x,R,P in ev.hc.labels]
        fp.same(sum(a),one,'all occupied leaves')
        check(a[0].lo>max(t.hi for t in a[1:]),'most probable 010')
        out.append(a)
    return rare,out


def pair(k):
    rare,(P,Q) = laws(k)
    def KL(a,b):
        return sum(p*ln(p/q) for p,q in zip(a,b))
    d,e = KL(P,Q),KL(Q,P)
    check(min(d.lo,e.lo)>0,'different inputs')
    upper = max((2*d/N).sqrt().hi,(2*e/N).sqrt().hi)/ell.lo
    # Uniform correction from T, before unspecified external payments.
    shift = I(-upper,upper)
    mean = (entropy(Q)-entropy(P))/2+shift
    modal = -log(Q[0]/P[0])/2+shift
    sign = 1 if k==25 else -1
    check((sign*mean).lo>F('3.5e-9'),'mean sign')
    check((sign*modal).lo>F('4.8e-10'),'modal sign')
    check(upper<F('8e-11'),'uniform dual limit')
    # One fixed order disclosing the two counts, then the original detail.
    # Centered gains on this prefix alone have variance <= its binary depth.
    depth = 2*N.bit_length()
    chi = sum((q-p)*(q-p)/p for p,q in zip(P,Q))
    check(0<chi.lo and N*chi.hi<1,'one-run chi-square')
    # (1+chi)^N-1 <= N chi/(1-N chi)
    short = ((depth*N*chi/(1-N*chi)).sqrt()/N+b*e)/ell
    check(depth==34 and short.hi<F('4.4e-10'),'two counts only')
    check((sign*(-log(Q[0]/P[0])/2)-short).lo>F('1.5e-10')
          and (sign*((entropy(Q)-entropy(P))/2)-short).lo>F('3.25e-9'),
          'two counts only retain both signs')
    t = F(17,20)
    mutual = 2*(-t-ln(I(1-t)))/(b*t-1)
    check(mutual.hi<F('7.616') and (10**17*(d+e)).lo>mutual.hi,'shared price ceiling')
    # A: one match per launch, both orders. B: replace the first m by two misses.
    # Sum over X in each. Conditional charges then average against the same law
    # at either preparation, even if the table depends on every position.
    check(ev.hc.labels[:3]==[(0,0,0),(0,0,1),(0,1,0)],'label order')
    M = F('.501')
    low_odds = F('.0018')
    for law in (P,Q):
        for x in range(2):
            q = law[4*x+1]/law[4*x]
            check(ev.wx[x].hi<M and low_odds<q.lo<q.hi<1,'cohort masses')
            fp.same(law[4*x+1],law[4*x+2],'either single match')
    stop = 45_000_000
    delta = sign*ln(Q[1]*P[0]/(Q[0]*P[1]))
    check((2/M)**5*low_odds>1 and ((2/M)**5*low_odds)**8>100
          and M**8<F(1,100) and stop//5>=8,'two mass ratios')
    check((b*(stop//5)*delta).lo>F('2.02'),'incompatible common price')
    def outer(t,places):
        return [band(I(t.lo),places)[0],band(I(t.hi),places)[1]]
    return dict(active_rare=band(rare,20),KL_sum_per_run_nats=band(d+e,23),
                abs_T_change_per_run_below='8e-11',
                count_order_depth=depth,count_order_T_bound=band(short,18),
                joint_mean_change_per_run=outer(mean,16),joint_modal_change_per_run=outer(modal,16),
                abs_log_odds_change_nats=band(delta,18),
                KL_exclusion_from_N=10**17,no_identical_table_from_N=stop)


if __name__=='__main__':
    print(json.dumps(dict(draft_input='609f5932cfadb3905abaa15aa90463a50e1a1dd9',
                          product_runs=N,integer_example=ledger(),normalized_center_T_slopes=carry(),
                          signed_G_shift=power,k_minus27=pair(-27),k_plus25=pair(25),
                          fixed_clock=clock(),physical_pricing_forced=False,GR_closed=False),
                     indent=2,sort_keys=True))
