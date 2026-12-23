"""Two independent tests of the active origin bit and the necessary signed flow.

Small tables: search actual exchanges and both switch inputs, without the
cardinality test as the decision rule. Large clocks: use the pinned integer
determinants and the proved formulas. All inequalities use integer arithmetic.
"""
import argparse
import contextlib
from fractions import Fraction as Q
from hashlib import sha256
import io
from itertools import permutations, product
import json
from math import isqrt
from pathlib import Path
import sys

from check_constant import centre
from check_limits import state
from check_relays import succeeds
from check_wave import KERNEL, require


def power(r):
    # a+b*p, p^2=1-p.
    a, b = 1, 0
    for _ in range(r):
        a, b = b, a-b
    return a, b


def positive(x, y):
    # x + y sqrt(5) > 0, with exact ties.
    if y == 0:
        return x > 0
    if y > 0:
        return x >= 0 or 5*y*y > x*x
    return x > 0 and x*x > 5*y*y


def quota(N, r):
    a, b = power(r)
    # Twice N*p^r = x + y sqrt(5).
    x, y = N*(2*a-b), N*b
    if y == 0:
        q = (x+1)//2
    else:
        z = isqrt(5*y*y)
        q = (x+(z if y > 0 else -z-1))//2+1
    require(positive(x-2*(q-1), y) and not positive(x-2*q, y), "integer ceiling")
    require(1 <= q <= N, "nonempty prefix")
    return q


def small(n):
    I = frozenset(range(n))
    sets = [frozenset(x for x in I if (a >> x) & 1) for a in range(2**n)]
    exchanges = [p for p in permutations(range(n)) if all(p[p[i]] == i for i in I)]
    image = {(p,A):frozenset(p[i] for i in A) for p,A in product(exchanges,sets)}
    good = {(x,y):any(succeeds(x,y,b) for b in (False,True))
            for x,y in product((False,True),repeat=2)}
    require(good == {(True,True):True, (False,False):True,
                     (True,False):False, (False,True):False}, "physical return at second switch")
    blocked, both, impossible, budgets, records, reach = 0, 0, 0, 0, 0, 0
    # B is chosen before the contact. Only the localized problem has the
    # exact formula below. Do not use the desired test to select programs.
    for B in sets:
        possible = {}
        for A in sets:
            possible[A] = {(image[p,A],image[p,B]==B) for p in exchanges}
        for X,Y in product(sets,repeat=2):
            if X-B != Y-B:
                continue
            trials = set()
            for (A,ap),(C,cp) in product(possible[X],possible[Y]):
                bad = frozenset(i for i in I if not good[i in A,i in C])
                J = len(A-B)-len(X-B)-len(C-B)+len(Y-B)
                trials.add((bad,J,ap and cp))
            for Z in sets:
                events = [(j,h) for bad,j,h in trials if bad <= Z]
                records += 1
                D = abs(len(X)-len(Y))
                require(bool(events) == (D <= len(Z)), "full first return")
                require(any(h for j,h in events) == (D <= len(Z & B)), "origin before undo")
                if events:
                    # Partition the actual late positions into equally sized
                    # groups, then minimize the number of distinct origins
                    # over all physically successful paired assignments.
                    for g in range(1,len(Z)+1):
                        if len(Z) % g:
                            continue
                        org = {v:i//g for i,v in enumerate(sorted(Z))}
                        impact = min(len({org[i] for i in bad})
                                     for bad,_,_ in trials if bad <= Z)
                        require(impact == (D+g-1)//g, "sharp number of affected starts")
                        reach += 1
                    least = min(abs(j) for j,h in events)
                    require(least == max(0,D-len(Z & B)), "least net transport")
                    require(all(not h or j == 0 for j,h in events), "preserved class")
                    if least:
                        blocked += 1
                    else:
                        both += 1
                else:
                    impossible += 1
                for d in range(n+1):
                    require(any(abs(j)<=d for j,h in events) ==
                            (D <= min(len(Z),len(Z & B)+d)), "allowance for transport")
                    budgets += 1
    require(records==12**n, "all internal and external labels")
    require(records==both+blocked+impossible, "all decisions")
    return {"slots":n,"localized":records,"free_only":blocked,"both":both,
            "neither":impossible,"allowances":budgets,"reach_cases":reach}


def footprint(d0):
    # Independent enumeration of the possible base points of a unit
    # plaquette through the changed node or through its outgoing link.
    zero = (0,0,0,0)
    unit = [tuple(int(i==j) for i in range(4)) for j in range(4)]
    def step(x,d,s):
        return tuple(t+s*v for t,v in zip(x,unit[d]))
    node = set()
    edge = [set() for _ in range(4)]
    require(set(d0.scene.old.ordered) == set(permutations(range(4),2)), "all faces")
    for r,t in d0.scene.old.ordered:
        for x in product((-1,0,1),repeat=4):
            for s,u in product((-1,1),repeat=2):
                a,b = step(x,r,s),step(x,t,u)
                loop = [x,a,step(a,t,u),b,x]
                if zero in loop:
                    node.add(x)
                for y,z in zip(loop,loop[1:]):
                    if y == zero or z == zero:
                        for i,v in enumerate(unit):
                            if {y,z} == {zero,v}:
                                edge[i].add(x)
    require(len(node)==33 and all(len(e)==14 and e <= node for e in edge),
            "node and link support")
    return {"node":len(node),"links":[len(e) for e in edge]}


def tower():
    by_depth = []
    for j in range(1,11):
        a,b = 0,0
        for word in product((1,2),repeat=j):
            x,y = power(sum(word))
            a,b = a+x,b+y
            children = [power(sum(word)+d) for d in (1,2)]
            require((x,y)==tuple(map(sum,zip(*children))), "mass under both extensions")
        require((a,b)==(1,0),"whole tree")
        # AB and BA are equally weighted valid tags. No invalid names
        # are thrown out of the raw tree or identified with valid tags.
        require(power(1+2) == power(2+1), "two orders")
        by_depth.append([j,2**j,a,b])
    return by_depth


def window(j, s):
    n=4**j
    M=n**6
    T=s*M**2
    N=(n//8)**4
    G0=576*(16*T)**3
    G=G0*N
    U=32*(2*T)**4//n**8
    require(U==512*s**4*n**40 and G==576*s**3*n**40, "gain and slots")
    require(Q(16*G,U)==Q(18,s), "whole-window threshold")
    require(Q(1,16*T)*s==Q(1,16*M*M), "last fraction")
    # Exact allocation for any of the 2^j golden words. Only the number
    # of B letters is relevant for the capacity.
    B=[quota(N,r) for r in range(j,2*j+1)]
    require(min(B)>=33 and max(B)<=N, "one complete stencil")
    require(all(x>=y for x,y in zip(B,B[1:])), "monotone word capacities")
    return n,M,T,N,G0,G,U,B


def signature(d0,markers,j,s,mode,time=0):
    n,M,T,N,g,G,U,B=window(j,s)
    if mode == "extra":
        old=lambda x: centre(n,2*time+x[0],Q(1))
    elif mode == "wave":
        old=state(n,Q(1,4),Q(-1,8),Q(15,128),Q(1))
    else:
        raise ValueError(mode)
    values=d0.issued_differences(n,old,markers,widths=(M,T))
    require(len(values)==74 and all(len(r)==2 for r in values),"all independent coordinates")
    raw = [z for pair in values for z in pair]
    require(all(type(z) is int and z%32==0 for z in raw), "both polarities before cancellation")
    H=[abs(z)//16 for z in raw]
    # Per polarity there are G/2 final places and H/2 disagreements.
    openFail=sum(h>G for h in H)
    failed=[sum(h>g*b for h in H) for b in B]
    require(all(t>=openFail for t in failed),"restriction is monotone")
    for b,refusals in zip(B,failed):
        sizes=[max(0,h-g*b) if h<=G else None for h in H]
        require(sum(d!=0 for d in sizes)==refusals,"same refusal via minimum flow")
        require(all(d is None or d<=g*(N-b) for d in sizes),"space for exact flow")
    if mode=="extra":
        require(values[64]==values[65],"same current on both scalar rows")
        if not time:
            require(abs(Q(values[64][1],U)+Q(15,8)) < Q(1,n),"continuum scalar")
        if s==1:
            require(openFail==0, "unblocked counterexample")
            for r,b in enumerate(B,j):
                for z in values[64]:
                    require((abs(z)>16*g*b)==(r>=5), "sharp integer transition on these windows")
    if mode=="wave":
        require(not openFail and not any(failed), "retained two-scalar wave")
    scalar=H[129]
    needed=(scalar+g-1)//g
    require((needed<=N)==(scalar<=G),"feasibility from number of affected starts")
    require(g*(needed-1)<scalar<=g*needed,"minimal reach")
    if mode=="extra" and s==1 and not time:
        require(abs(Q(needed,N)-Q(5,48))<=Q(1,18*n)+Q(1,N),
                "actual affected fraction in the limit")
        require(all((needed>b)==(j+i>=5) for i,b in enumerate(B)),
                "the same transition counted by actual starts")
    # A persistent rank interval in the documented sorted assignment.
    # Its uniform conditional share is 1/16. This statement concerns
    # the order chosen in the paper, not arbitrary relay programs.
    if mode=="extra" and s==1:
        require(G//16 < scalar < G//8, "a fixed tail for the paired order")
    return {"n":n,"s":s,"profile":mode,"peak":str(Q(max(map(abs,raw)),U)),
            "row64_plus":str(Q(raw[129],U)), "open_refusals":openFail,
            "starts":N, "minimum_affected_64":needed if needed<=N else None,
            "refusals_by_B_count":failed,"starts_by_B_count":B,
            "outside64_A":None if scalar>G else str(Q(16*max(0,scalar-g*B[0]),U)),
            "digest":sha256((",".join(map(str,raw))+"\n").encode()).hexdigest()}


def single_relay(j):
    n=4**j
    H=2**(5+80*j)
    L=16*n**12
    G=18*H
    stop=(L-1)*G
    require(H==32*n**40 and G==576*n**40, "copies")
    edges=[0,H,2*H,stop,stop+H,stop+G]
    def move(i):
        if H<=i<2*H:
            return stop+i-H
        if stop<=i<stop+H:
            return H+i-stop
        return i
    # All maps are translations on these intervals. The endpoints
    # determine the entire image, including every paid tag.
    for a,b in zip(edges,edges[1:]):
        require(a<b and move(b-1)-move(a)==b-1-a,"piecewise translation")
        for i in (a,b-1):
            require(move(move(i))==i and move(i)%H==i%H,"inversion, retained tag")
    decisions=[]
    for l,r,z in product((0,1),repeat=3):
        allowed=True
        for i in edges[:-1]:
            if z and i>=stop:
                continue
            left,right = move(i)<(1+l)*H, move(i)<(1+r)*H
            allowed &= succeeds(left,right,not left)
        require(allowed == (l==r or z==1),"one relay before the version")
        decisions.append(int(allowed))
    require(move(H+1)>stop and H+1<=stop, "temporary membership change")
    require(H>1 and G>=H,"free passes but the one-place block fails")
    return {"k":j,"tag_bits":5+80*j,"answers":decisions,"normalized_flow_min":str(Q(H-1,H))}


def replay(root):
    sys.path.insert(0,str((root/KERNEL).parent))
    import check_gr_execution as d0
    require(Path(d0.__file__).resolve()==root/KERNEL,"expected pinned kernel")
    with contextlib.redirect_stdout(io.StringIO()):
        markers=d0.literal_retention()
    checks = [small(n) for n in range(1,5)]
    centers=[]
    for j in range(3,9):
        for mode in ("extra","wave"):
            centers.append(signature(d0,markers,j,1,mode))
        if j in (3,4,5):
            centers.append(signature(d0,markers,j,2**j,"extra"))
    # All free nodes for the two smallest windows. The profile is
    # independent of the three spatial coordinates.
    windows=[]
    for j in (3,4):
        n=4**j
        rows=[signature(d0,markers,j,1,"extra",m) for m in range(-n//16+1,n//16-1)]
        free=n//8-2
        require(len(rows)==free,"free time nodes")
        windows.append({"n":n,"free":free**4,"tested":148*free**4,
                        "open_refusals":sum(z["open_refusals"] for z in rows)*free**3,
                        "refused_by_B_count":[sum(z["refusals_by_B_count"][b] for z in rows)*free**3
                                              for b in range(j+1)],
                        "digest":sha256("".join(z["digest"] for z in rows).encode()).hexdigest()})
    return {"tower":tower(),"contact_search":checks,"plaquettes":footprint(d0),
            "common_relay":[single_relay(j) for j in (0,3,5,8)],
            "signed_centers":centers,"windows":windows}


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repo",type=Path,default=Path(__file__).resolve().parents[2])
    arguments=parser.parse_args()
    print(json.dumps(replay(arguments.repo.resolve()),sort_keys=True,indent=2))
