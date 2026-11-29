"""Exact full Walsh probabilities and protected marked preparation. Python + NumPy/mpmath."""
from collections import Counter
from fractions import Fraction as F
from itertools import product
from functools import lru_cache
from pathlib import Path
import json
import math
import runpy

import mpmath as mp
import numpy as np


A90 = runpy.run_path(str(Path(__file__).resolve().parents[2] /
                        "round90/preparation/check_common_julia_preparation.py"))
mp.mp.dps = 70
ELL = mp.log((1+mp.sqrt(5))/2)


def require(ok, label):
    if not ok:
        raise ValueError(label)


def dec(r):
    return mp.mpf(r.numerator)/r.denominator


def hpart(r):
    x = dec(r)
    return -x*mp.log(x)/ELL if r else mp.mpf(0)


@lru_cache(None)
def digits(role):
    block = A90["creator"](role[1]) if role[0]=="c" else A90["link"](*role[1:])
    return Counter(map(int,A90["julia_digits"](block,A90["INT_GRID"]).ravel()))


def thresholds(den):
    grid = A90["INT_GRID"]
    scale = A90["SCALE"]
    roles = Counter()
    for t,_,x,y in product(range(4), repeat=4):
        roles.update([("c",i) for i in (0,1,2,3)])
        roles.update([("l",F(0),F(0))]*3+[("l",*A90["profile"](t,x,y,den))])
    counts = Counter()
    for role,amount in roles.items():
        for value, mult in digits(role).items():
            counts[value]+=amount*mult
    physical_dim=A90["ADDRESS_DIM"]
    require(sum(counts.values())==physical_dim,"complete old input")
    deficit=grid**2-sum(n*v*v for v,n in counts.items())
    d=A90["four_squares"](deficit)
    require(sum(z*z for z in d)==deficit,"actual four-square remainder")
    out=Counter({scale*v:n for v,n in counts.items()})
    out[0]-=4*scale*scale
    for v in d:
        out[v]+=scale*scale
    require(min(out.values())>=0 and sum(out.values())==physical_dim and
            sum(n*u*u for u,n in out.items())==(scale*grid)**2,"real signed threshold table incl padding")
    return out


def walsh_magnitude(j, stop):
    period=1<<(j+1)
    rem=stop%period
    return min(rem,period-rem)


def original_rows(den):
    counts = thresholds(den)
    ticket = 1<<(A90["INT_GRID"]-1).bit_length()
    k=(2*ticket).bit_length()-1
    dim=A90["ADDRESS_DIM"]
    masses=[F(sum(n*u*u for u,n in counts.items()),dim*ticket*ticket)]
    for j in range(k):
        masses.append(F(sum(n*walsh_magnitude(j,ticket-u)**2 for u,n in counts.items()),dim*ticket*ticket))
    sizes=[1]+[1<<(k-j-1) for j in range(k)]
    require(sum(n*r for n,r in zip(sizes,masses))==1 and masses[0]==F(625,32768),
            "all Walsh events and scalar readiness")
    require(masses[-1]==1-2*F(sum(n*abs(u) for u,n in counts.items()),dim*ticket)+masses[0],
            "last-bit unsigned-amplitude readout")
    pop=[F(0)]+[1+F(k-j-1,2) for j in range(k)]
    length=k+sum(n*w*r for n,w,r in zip(sizes,pop,masses))
    entropy=sum(n*hpart(r) for n,r in zip(sizes,masses))
    return dict(k=k,largest_mask=str(masses[-1]), nonzero_labels=sum(n for n,r in zip(sizes,masses) if r),
                mean_length=str(length),entropy=mp.nstr(entropy,14),price=mp.nstr(dec(length)-entropy,14)),masses,sizes


def test_prefix_transform():
    for width in range(1,6):
        q=1<<width
        for stop in range(q+1):
            for u in range(1,q):
                j=(u & -u).bit_length()-1
                direct=sum((-1)**(bin(u&z).count("1")) for z in range(stop))
                require(abs(direct)==walsh_magnitude(j,stop),"exact Walsh triangle")


def bitcount(x):
    return bin(x).count("1")


def first_orbit(x, width, modulus):
    shift=x<<1
    return (shift^modulus) if shift & (1<<width) else shift


def field_product(x,y,width,modulus):
    ans=0
    while y:
        if y&1:
            ans^=x
        x=first_orbit(x,width,modulus)
        y>>=1
    return ans


def field_power(x,power,width,modulus):
    out=1
    while power:
        if power&1:
            out=field_product(out,x,width,modulus)
        x=field_product(x,x,width,modulus)
        power>>=1
    return out


def native_key_network():
    width=22
    size=1<<width
    factors=(3,23,89,683)
    require(math.prod(factors)==size-1 and
            all(all(p%j for j in range(2,math.isqrt(p)+1)) for p in factors),"group order factorization")
    for low in range(3,1<<width,2):
        mod=size|low
        if (field_power(2,size-1,width,mod)==1 and
            all(field_power(2,(size-1)//p,width,mod)!=1 for p in factors)):
            break
    counts=[]
    for bit in range(width):
        scalar=field_power(2,1<<bit,width,mod)
        columns=[field_product(scalar,1<<j,width,mod) for j in range(width)]
        rows=[sum(((col>>u)&1)<<j for j,col in enumerate(columns)) for u in range(width)]
        switches=[]
        def add(a,b):
            rows[b]^=rows[a]
            switches.append((a,b))
        for j in range(width):
            if not rows[j] & (1<<j):
                index=next(i for i in range(j+1,width) if rows[i] & (1<<j))
                add(j,index)
                add(index,j)
                add(j,index)
            for i in range(width):
                if i!=j and rows[i] & (1<<j):
                    add(j,i)
        require(rows==[1<<j for j in range(width)],"Gaussian synthesis")
        for j in range(width):
            x=1<<j
            for a,b in reversed(switches):
                x^=((x>>a)&1)<<b
            require(x==columns[j],"physical controlled XOR network")
        counts.append(len(switches))
    return {"width":width,"primitive_modulus":hex(mod),"group_order_primes":factors,
            "controlled_CX_per_key_bit":counts,"Toffolis_total_for_ticket_permutation":sum(counts)}


def logbits_entropy(k, s):
    q=1<<k
    return hpart(s)+(q-1)*hpart((1-s)/(q-1))


def raw_port_matrices():
    C,T,n=5,8,32
    mats=np.zeros((2,n,n),dtype=np.int64)
    for j in range(0,n,2):
        mats[0,j:j+2,j:j+2]=[[3,-4],[4,3]]
        mats[1,j:j+2,j:j+2]=[[4,3],[3,-4]]
    q=2*T
    h=np.array([[(-1)**bitcount(u&x) for x in range(q)] for u in range(q)])
    signs=np.where(np.arange(q)<T-mats[...,None],-1,1)
    fourier=np.einsum("ub,ajib->uaji",h,signs)
    require(np.array_equal(fourier[0],2*mats), "the joint zero-WORK instrument")
    return C,T,n,mats,fourier


def twirled_port():
    C,T,n,mats,raw=raw_port_matrices()
    q=2*T
    orbit=[1]
    for _ in range(q-2):
        orbit.append(first_orbit(orbit[-1],4,0b10011))
    require(sorted(orbit)==list(range(1,q)) and first_orbit(orbit[-1],4,0b10011)==1,
            "paid primitive binary-field permutation")
    characters=np.array([[(-1)**bitcount(i&v) for i in range(n)] for v in range(n)])
    # Integer effects before the shared factor (2*T*n)^-2. Protect role as a real control.
    gram=np.einsum("uaji,uajk->uaik",raw,raw)
    ident=np.tile(np.eye(n,dtype=np.int64),(2,1,1))
    require(np.array_equal(gram[0],4*C*C*ident),"scalar on every zero-WORK old-H address")
    fail=gram[1:].sum(axis=0)
    averaged=np.einsum("vi,aik,vk->aik",characters,fail,characters)
    require(np.array_equal(averaged,(4*T*T*n*n-4*C*C*n)*ident),"old-H pad clears every off-diagonal")
    # Every nonzero u has the same sum from the real cyclic permutation on all nonzero frequencies.
    # Every old label has the same sum from actual XOR by the independent second key.
    for i in range(q-1):
        reordered=np.roll(np.array(orbit),i)
        require(np.array_equal(gram[reordered].sum(axis=0),fail),"wrong nonzero raw fibre")
    for v in range(n):
        require(sorted(v^b for b in range(n))==list(range(n)),"one-time mask is a physical permutation")
    ready=F(C*C,n*T*T)
    prob0=ready/n
    failprob=(1-ready)/((q-1)*n)
    require(n*prob0+(q-1)*n*failprob==1,"complete protected effects")
    # An old port with relative phases, a coherent superposition of both tables, and a 3-dimensional RIGHT.
    a=np.arange(2*n*3).reshape(2,n,3)
    old=np.sin(a+.2)
    old/=np.linalg.norm(old)
    first=np.einsum("aji,air->ajr",raw[0],old)/(2*T*n)
    ideal=np.einsum("aji,air->ajr",mats,old)/C
    require(np.max(abs(first-float(prob0)**.5*ideal))<1e-14,"actual shared load on reference")
    rawlaw=np.einsum("uaji,vi,air->uvajr",raw,characters,old)/(2*T*n)
    rawlaw=np.einsum("uvajr,uvajr->uv",rawlaw,rawlaw)
    # Reading both saved keys later permits inference of a raw outcome. Condition on the key, no field data erased.
    recovered=rawlaw[orbit][:,np.arange(n)^3]
    require(abs(recovered.sum()-(1-float(ready)))<2e-14 and
            np.ptp(rawlaw[1:])>.001,"hidden key actually distinguishes some raw probabilities")
    return {"roles":2,"n":n,"conditional_success_given_key_factory":str(prob0),
            "each_mark_with_nonzero_WORK_and_any_old_label":str(failprob),
            "scalar_full_effects_checked":n*q,"initial_key_readiness":str(F(q-1,q)),
            "conditional_old_H_uniform":True}


def binary_confirmation(masses,sizes):
    mass0=F(1)
    registered=F(0)
    coherent=mp.mpf(0)
    def coh(q):
        u=mp.sqrt(q*(1-q))
        return mp.sqrt(1+2*u)*(1+(mp.sqrt(3)-1)*u)
    for p,n in zip(masses[1:],sizes[1:]):
        r=n*p/mass0
        require(0<=r<=1,"actual conditional low-to-high NC1 label")
        registered+=mass0*(1+2*r*(1-r))+(1-mass0)*F(3,2)
        coherent+=dec(mass0)*coh(dec(r))+(1-dec(mass0))*coh(mp.mpf('.5'))
        mass0-=n*p
    require(mass0==masses[0],"end of real registration route")
    return registered,coherent


def interval_fraction(r):
    return mp.iv.mpf(r.numerator)/r.denominator


def original_price_difference(a,b,sizes,k):
    mp.iv.dps=48
    ell=mp.iv.log((mp.iv.sqrt(5)+1)/2)
    result=mp.iv.mpf(0)
    for i,(pa,pb,n) in enumerate(zip(a,b,sizes)):
        pop=F(0) if i==0 else 1+F(k-i,2)
        result+=n*interval_fraction((pb-pa)*pop)
        for sign,r in ((-1,pa),(1,pb)):
            if r:
                x=interval_fraction(r)
                result+=sign*n*x*mp.iv.log(x)/ell
    require(result>mp.iv.mpf('.00014838069') and result<mp.iv.mpf('.00014838071'),
            "strict complete-price difference on original fields")
    return "[0.00014838069,0.00014838071]"


def one_fixed_pulse():
    p=A90["P"]
    lam=-(1099527356400+824647876594*p)/68720525311
    g=2*p**3*mp.mpf(".5")/65536*mp.mpf(5497642024880)/(1<<51)
    d=mp.sin((1<<20)*158*A90["THETA"])/32
    b=2*p**3*(1-mp.mpf(5)/16)
    eta=p**3*mp.mpf(5)/256
    e0=2*(4*p*mp.sin(448*A90["THETA"]))**2
    results={}
    def f(q):
        return 1+q+(q*mp.log(q)+(1-q)*mp.log1p(-q))/ELL
    for pulse in ((1,0),(0,1),(1,1)):
        vals=[]
        for denom in (100,128):
            price=mp.mpf(0)
            for j,energy in enumerate((e0,2*e0)):
                center,east,north=A90["fields"](denom)[j]
                r=dec(16*(center[0]-east[0]+center[1]-north[1]))
                pm=b+eta*energy
                for m,prob in ((0,1-pm),(1,pm)):
                    v=r-2*lam*(m-b)/eta
                    q=mp.mpf(".5")+g*d*v*pulse[j]
                    require(abs(q-mp.mpf(".5"))<mp.mpf("1e-6"),"common direct positive neighbourhood")
                    price+=prob*f(q)/2
            vals.append(price)
        delta=vals[1]-vals[0]
        led=(g*d/2)*(pulse[0]*mp.mpf("-.14")+pulse[1]*mp.mpf(".105"))
        residual=(g*d/2)*(pulse[0]*mp.mpf(".14")+pulse[1]*mp.mpf(".105"))*mp.mpf(".000017")
        require(abs(delta-led)<residual,"actual fixed positive pulse, no subtraction of pulses")
        results["".join(map(str,pulse))]=mp.nstr(delta,13)
    require(mp.mpf(results["11"]) < -mp.mpf("1.24e-13"),"unmasked common source after one pulse")
    return results


def reveal_future(pa,pb):
    ready=pa[0]
    def increment(hi):
        q=hi/(1-ready)
        return 1+dec(hi)-(1-dec(ready))*(hpart(q)+hpart(1-q))
    change=increment(pb[-1])-increment(pa[-1])
    require(change>dec(pb[-1]-pa[-1])>0,"an accessible later truthful readout")
    return {"literal_extra_one_delta":str(pb[-1]-pa[-1]),
            "complete_extra_code_minus_CQ_delta":mp.nstr(change,14)}


def main():
    test_prefix_transform()
    a,pa,sizes=original_rows(100)
    b,pb,_=original_rows(128)
    require(a["largest_mask"]!=b["largest_mask"],"real H.1 preparation label distinguishes the profiles")
    k=a["k"]
    q=1<<k
    ready=pa[0]
    length=k+(1-ready)*F(k*q,2*(q-1))
    ent=logbits_entropy(k,ready)
    tv=sum(n*abs(x-y) for n,x,y in zip(sizes,pa,pb))/2
    require(tv>F(1,10**8),"different original records")
    ca,ha=binary_confirmation(pa,sizes)
    cb,hb=binary_confirmation(pb,sizes)
    cn,hn=binary_confirmation([ready]+[(1-ready)/(q-1)]*k,sizes)
    vals={"staged_low_to_high_confirmation":{
              "registered_actual_decimal":mp.nstr(dec(ca),14),"registered_actual_dyadic":mp.nstr(dec(cb),14),
              "registered_delta":mp.nstr(dec(cb-ca),14),"coherent_delta_when_enabled":mp.nstr(hb-ha,14),
              "new_registered_common":mp.nstr(dec(cn),14),"new_coherent_common_when_enabled":mp.nstr(hn,14)},
          "original_A90_decimal":a,"original_A90_dyadic":b,"original_total_variation":str(tv),
          "original_price_delta_dyadic_minus_decimal_interval":original_price_difference(pa,pb,sizes,k),
          "new_fixed_positive_pulse_price_differences_divided_by_full_readiness": one_fixed_pulse(),
          "cost_of_one_future_truthful_receipt":reveal_future(pa,pb),
          "new_full_WORK_conditional_on_key":{"n_real_bits":k,"prob0":str(ready),
                  "mean_length":str(length),"entropy":mp.nstr(ent,14),
                  "registered_cost_minus_entropy":mp.nstr(dec(length)-ent,14),
                  "actual_key_success":str(F(q-1,q))},
          "actual_22_bit_native_key_permutation":native_key_network(),
          "real_old_port_test":twirled_port(),"full_Book03_price_identified":False}
    print(json.dumps(vals,sort_keys=True,indent=2))


if __name__=="__main__":
    main()
