"""Exchange a single AB/BA command before the same assignment words.
Test both actual signed differences on the pinned integer clock.
All word masses are exact pairs a+b*p where p^2=1-p.
"""
import argparse
from collections import Counter
import contextlib
from fractions import Fraction as Q
from hashlib import sha256
import io
from itertools import product
import json
from math import comb
from pathlib import Path
import sys

from check_constant import centre
from check_limits import state
from check_phi import positive, power, window
from check_wave import KERNEL, require

ZERO, ONE = (0, 0), (1, 0)


def add(u, v):
    return u[0]+v[0], u[1]+v[1]


def times(u, v):
    a,b = u
    c,d = v
    return a*c+b*d, a*d+b*c-b*d


def scale(i, u):
    return i*u[0], i*u[1]


def sub(u, v):
    return add(u,scale(-1,v))


def gt(u, v):
    a,b = sub(u,v)
    return positive(2*a-b,b)


def wsum(terms):
    result=ZERO
    for v in terms:
        result=add(result,v)
    return result


def joint(t):
    # Integer multiplicities of (signed fixed result, signed feedback result).
    # They are not empirical frequencies. At zero A selects + on both rules.
    law=Counter({(0,0):1})
    for k in range(t):
        new=Counter()
        for (x,y),c in law.items():
            for a in (-1,1):
                new[x+a,y+(a if y<=0 else -a)]+=c
        law=new
        require(sum(law.values())==2**(k+1),"both signs available")
    mult=Counter({t-2*b:comb(t,b) for b in range(t+1)})
    for i in (0,1):
        m=Counter()
        for d,c in law.items():
            m[d[i]]+=c
        require(m==mult,"trace over all assignments, both ends")
    return law


def both(t,law,served):
    require(t%2==0 and 0 in served,"two nonempty continuations")
    rows=[(abs(x),abs(y),scale(c,power(t+(t-x)//2))) for (x,y),c in law.items()]
    def prob(predicate):
        return wsum(w for x,y,w in rows if predicate(x,y))
    require(prob(lambda x,y:True)==ONE,"all histories retained")
    base=prob(lambda x,y:y==0)
    require(not gt(power(2),base),"uniform p-squared bound")
    for b in range(1,t+1):
        tail=prob(lambda x,y:y>=b)
        require(not gt(power(2*b),tail) and not gt(tail,power(b-1)),"two tails")
    s=prob(lambda x,y:x in served)
    f=prob(lambda x,y:y in served)
    q=prob(lambda x,y:(x in served)!=(y in served))
    raw=times(scale(2,power(3)),q)
    require(not gt(times(scale(2,power(3)),sub(f,s)),raw),"one exchange bound")
    diff=scale(2,times(f,sub(ONE,f)))
    bal=times(times(s,s),power(max(served)))
    require(not gt(bal,scale(4**t,power(3*t))),"fixed small responses")
    require(all(law[z,0]>0 for z in range(0,t+1,2)),"AA and BA witnesses")
    all_pass=served==set(range(0,t+1,2))
    require((raw==ZERO)==(diff==ZERO)==all_pass,"agreement without conditioning")
    for b in range(1,t+1):
        if b>max(served):
            require(not gt(scale(2,power(2*(b+1))),diff),"finite disagreement bound")
    return {"balanced":base,"fixed":s,"feedback":f,"pair_difference":diff,"swap_mass":raw}


def exhaustive(t):
    law=joint(t)
    fresh=Counter()
    images=set()
    for w in product((1,-1),repeat=t):
        imagesign=[]
        for a in w:
            imagesign.append(-a if sum(imagesign)>0 else a)
        fresh[sum(w),sum(imagesign)]+=1
        images.add(tuple(imagesign))
    require(fresh==law and len(images)==2**t,"full triangular assignment")
    for k in range(2**(t//2)):
        served={0}|{2*(i+1) for i in range(t//2) if k>>i&1}
        both(t,law,served)
    return {"letters":t,"words":len(images),"passed_zero_filters":2**(t//2)}


def omissions():
    # A shear on an old register changes the omitted question.
    trials=changed=0
    for n in range(1,6):
        for j in range(n):
            for S in range(1,2**n):
                if not (S>>j)&1:
                    continue
                mask=S^(1<<j)
                def rel(x):
                    return x^(mask if (x>>j)&1 else 0)
                for x,y in product(range(2**n),repeat=2):
                    require(rel(rel(x))==x and rel(x^y)==(rel(x)^rel(y)),"whole record")
                    new=(rel(x)^rel(y))&~(1<<j)==0
                    old=(x^y)&~(1<<j)==0
                    require(new==(x^y in (0,S)),"exact omitted answer")
                    if mask:
                        require(not new or x==y or bin((x^y)).count("1")>1,"not an atomic question")
                    trials+=1
                    changed+=new!=old
    return {"trials":trials,"changed":changed}


def measure(d0,markers,j,mode):
    n,M,T,N,g,G,U,_=window(j,1)
    t=2*(j+1)
    if mode=="tight":
        # A 1/16 window has volume factor 9/8. At beta=2/3 the
        # scalar maximum tends to 5/6. The single comparisons pass.
        N=(n//16)**4
        G=g*N
        require(Q(16*G,U)==Q(9,8),"boundary aperture")
    if mode in ("tight","extra"):
        beta=Q(2,3) if mode=="tight" else Q(1)
        data=lambda x: centre(n,x[0],beta)
    else:
        data=state(n,Q(1,4),Q(-1,8),Q(15,128),Q(1))
    require(max(map(abs,data((0,)*4)))+t<=8*M,"opposed pairs already fit")
    def probe(z):
        x=d0.issued_differences(n,data,markers,jump=z,widths=(M,T))
        require(len(x)==74 and all(len(r)==2 for r in x),"both signs")
        v=[u for row in x for u in row]
        require(all(type(u) is int and u%32==0 for u in v),"literal comparisons")
        return v
    unit=probe(1)
    require(max(map(abs,unit))<=16*G,"one-step control")
    entries={z:probe(z) for z in range(0,t+1,2)}
    require(not any(entries[0]),"zero displacement at unchanged field")
    error=max(abs(u-z*v) for z,row in entries.items() for u,v in zip(row,unit))
    norm=max(map(abs,unit))
    require(error*n<=U,"uniform estimate on these two samples")
    good={z for z,row in entries.items() if max(map(abs,row))<=16*G}
    reason={z:[i for i,u in enumerate(row) if abs(u)>16*G] for z,row in entries.items() if z not in good}
    if mode=="extra":
        require(good==set(range(0,min(8,t)+1,2)),"barrier on shifted histories")
        require(all(129 in why for why in reason.values()),"scalar 64 positive at every refusal")
        require(abs(Q(norm,U)-Q(15,8))<Q(1,n),"peak at the centre")
    elif mode=="tight":
        require(good=={0} and all(129 in why for why in reason.values()),"only balance")
        require(abs(Q(norm,U)-Q(5,6))<Q(1,n),"boundary peak")
    else:
        require(not reason,"all word assignments recovered")
    readings=both(t,joint(t),good)
    # Absolute value of every component on both ends, before max.
    digest=sha256(json.dumps([unit,list(entries.items())],separators=(",",":")).encode()).hexdigest()
    return {"n":n,"profile":mode,"letters":t,"accepted_abs_sums":sorted(good),
            "full_words":2**t,"max_unit":str(Q(norm,U)),"linearity_error":str(Q(error,U)),
            "scalar_plus_all_A":str(Q(entries[t][129],U)),
            "refusal_indices":reason,"digest":digest,"mass":readings}


def replay(root):
    sys.path.insert(0,str((root/KERNEL).parent))
    import check_gr_execution as d0
    require(Path(d0.__file__).resolve()==root/KERNEL,"pinned kernel")
    with contextlib.redirect_stdout(io.StringIO()):
        markers=d0.literal_retention()
    samples=[measure(d0,markers,j,m) for j in range(3,9) for m in ("extra","wave","tight")]
    tails=[]
    # Apply the already proved cutoff as a finite filter. No additional
    # grid calculations are claimed at these word lengths.
    for t in (32,64,128):
        law=joint(t)
        for upper in (0,8):
            mass=both(t,law,set(range(0,upper+1,2)))
            target=times(scale(2,power(3)),sub(ONE,power(upper+1)))
            error=times(scale(2,power(3)),add(mass["fixed"],
                scale(4**(t//2),power(3*(t//2)))))
            require(not gt(sub(target,mass["swap_mass"]),error) and
                    not gt(sub(mass["swap_mass"],target),error),"exact limiting bracket")
            tails.append({"t":t,"upper":upper,"mass":mass,"limit":target})
    return {"units":"a+b*p, p=(sqrt(5)-1)/2","whole_record":omissions(),
            "cutoff_only":tails,
            "small":[exhaustive(t) for t in range(0,13,2)],"signed_centers":samples}


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repo",type=Path,default=Path(__file__).resolve().parents[2])
    print(json.dumps(replay(parser.parse_args().repo.resolve()),indent=2,sort_keys=True))
