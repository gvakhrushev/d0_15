"""D0 #461. The language of outcomes under one finite funding rule.

Run from the repository root, without optimization. Exact integer tests
for the 76-stage clocks. --fields also composes with the conditional
two-return calculation, on the original 18-stage calibrated model.
No stock law is assumed to follow from the verification axioms.
"""
from collections import defaultdict
from fractions import Fraction
import sys

from check_paid_existence import literal76, transitions

if not __debug__:
    raise SystemExit("Run without -O")

L=76
BUDGET=12000
ROUNDS=24
ROOM=20*ROUNDS

def program(u, version):
    if version in (1,2):
        return literal76(u,version==2)
    # #458, D0-prefix-check.py lines 848-876 on bfe2adc1, reroute=True.
    base=literal76(u,False)
    return base[:66]+[("G",2,0)]*2+[("C",8,2),("C",1,2)]+base[-6:]

def tables(word, separate):
    assert len(word)==L
    colour=first=[bin(i).count("1")%2 for i in range(32)]
    layers=[]
    gross=edges=0
    for t,op in enumerate(word):
        new=[None]*32
        layer=[[] for _ in range(2)]
        for i,d in enumerate(colour):
            # The actual input colour includes the time-dependent frame.
            left=(i>>4)^(t%2)
            rows=[[],[]]
            for j,k in transitions(op,i):
                e=d^(k&1)
                assert new[j] in (None,e)
                new[j]=e
                right=(j>>4)^((t+1)%2)
                h=left*(left^d) if separate else 0
                g=right*(right^e) if separate else 0
                I,J=2+d+2*h,2+e+2*g
                bill=(k+I+J)//2
                assert 2*bill-I-J==k and 3<=bill<=6
                gross+=bill
                edges+=1
                rows[(i^j)>>4].append((j,bill,k,I,J))
            assert len(rows[0])==len(rows[1])
            for a,b in zip(*rows):
                assert a[0]^b[0]==16 and abs(a[1]-b[1])<=1
            for f in (0,1):
                layer[f].append(rows[f])
        assert None not in new
        colour=new
        layers.append(layer)
    assert colour==first and edges==6912 and gross==(28992 if separate else 25536)
    return layers

def triple_paths(layers,first,i,flips):
    # Keep every working path, including terms that might cancel.
    states=[(i,(),0,0,0)]
    for dt,flip in enumerate(flips):
        out=[]
        for old,work,cost,k,info in states:
            for new,fee,power,left,right in layers[first+dt][flip][old]:
                out.append((new,work+(new%16,),cost+fee,k+power,
                            info+left+(right if dt==2 else 0)))
        states=out
    return states

def opportunities(word,layers):
    # Greedily pack disjoint triples. Check all eligible triples,
    # even the overlapping ones, on every old input and both ports.
    starts=[]
    for i in range(L-2):
        if word[i+1][0]=="G":
            continue
        for x in range(32):
            stay=triple_paths(layers,i,x,(0,0,0))
            extra=triple_paths(layers,i,x,(1,0,1))
            assert len(stay)==len(extra)>0
            for a,b in zip(stay,extra):
                assert a[:2]==b[:2] and b[2]==a[2]+1
                assert b[3]==a[3]+2 and a[4]==b[4]
        if not starts or starts[-1]+3<=i:
            starts.append(i)
    assert len(starts)>=20
    # Negative control. Two flips on adjacent stages need not cost one more.
    pair=[]
    for f in (0,1):
        pair.append([(j,c+d) for i,c,*_ in layers[0][f][0] for j,d,*_ in layers[1][f][i]])
    assert [j for j,d in pair[0]]==[j for j,d in pair[1]]
    assert any(y[1]-x[1]!=1 for x,y in zip(*pair))
    return starts

def forward(layer,prices,flip):
    # This is a declared maximum over the formal work paths, not
    # an experiment measuring the work address. Environment alone is split.
    ans={}
    for i,fee in prices.items():
        for j,c,*_ in layer[flip][i]:
            ans[j]=max(ans.get(j,-1),fee+c)
    return ans

def enable(layer,prices):
    stay=forward(layer,prices,0)
    turn=forward(layer,prices,1)
    a,b=max(stay.values()),max(turn.values())
    assert abs(a-b)<=1 and 3<=min(a,b)-max(prices.values())<=6
    return max(a,b),stay,turn

def reserve(word):
    g=[op[0]=="G" for op in word]
    return [int(g[t-1] and g[t]) for t in range(L)]

def capacity(layers,starts):
    # |00> v v, medium initially 0. No intermediate work measurement.
    prices={i:0 for i in range(4)}
    alternate=prices.copy()
    early={L*lap+i+dt for lap in range(ROUNDS) for i in starts[:20] for dt in (0,2)}
    assert len(early)==2*ROOM
    first_budget=[0]
    completed=0
    for t in range(BUDGET//3+2):
        layer=layers[t%L]
        cost,stay,_=enable(layer,prices)
        assert 2<=cost-first_budget[-1]<=6
        first_budget.append(cost)
        prices=stay
        if t<ROUNDS*L:
            threshold,plain,changed=enable(layer,alternate)
            assert threshold<=BUDGET
            alternate=changed if t in early else plain
            if t in early and (t-2) in early and t%L-2 in starts[:20]:
                completed+=1
                assert alternate=={i:v+completed for i,v in prices.items()}
            # Verify the transfer only at a whole-triple boundary.
        if cost>BUDGET:
            break
    assert completed==ROOM
    N=len(first_budget)-2
    assert N>=1901 and first_budget[N]<=BUDGET<first_budget[N+1]
    return first_budget,N

def balance(layers):
    # P_{ij}=p^k exactly in Z[p] with p^2=1-p. These are matrix
    # moduli, not a physical measurement of the intervening work address.
    weights={1:(0,1),2:(1,-1),3:(-1,2),4:(2,-3)}
    for layer in layers:
        src=[[0,0] for _ in range(32)]
        dst=[[0,0] for _ in range(32)]
        for split in layer:
            for i,choices in enumerate(split):
                for j,fee,k,_,_ in choices:
                    assert fee>0
                    for u in (0,1):
                        src[i][u]+=weights[k][u]
                        dst[j][u]+=weights[k][u]
        assert src==dst==[[1,0]]*32

def fund(layers,starts,word,u):
    import math
    cost,N=capacity(layers,starts)
    r=reserve(word)
    assert r[0]==0 and sum(r)==2*u+2
    assert all(6*t+1<=BUDGET for t in range(1,2*L+1))
    # Compare 77 consecutive last-command decisions under one budget.
    # At a fixed deadline k is the number of selected triples before it.
    changed=set()
    log10=[]
    for n in range(N-L,N+1):
        assert n-1>=ROUNDS*L
        k=BUDGET-cost[n]
        assert 0<=k<6*(N+1-n)<=6*(L+1)<ROOM
        # The first 24 laps are in the interior, even for either shift.
        # After them the maximum for the last command rises by exactly k.
        assert 6*ROUNDS*L+1<BUDGET and cost[n-1]+k+1<=BUDGET-1
        def pair(extra):
            return tuple(cost[n]+k+i+extra<=BUDGET for i in range(2))
        assert pair(0)==(True,False)
        # Positive and negative controls. Last word before the deadline
        # has not been lost earlier. Both signs use the SAME funding rule.
        dr=r[n%L]
        if dr:
            assert pair(dr)==(False,False) and pair(-dr)==(True,True)
            changed.add(n%L)
        else:
            assert pair(dr)==pair(0)
        # The probability is for a particular observed K history, including
        # the last stay. It is positive but can be far below float range.
        log10.append((n+2*k)*math.log10((math.sqrt(5)-1)/2))
        # A smooth binding variation must touch from below on both sides.
        # A linear perturbation of the tight cost instantly forbids one side.
        for x in (Fraction(1,1000),Fraction(-1,1000)):
            assert cost[n]+k-n*x*x<=BUDGET
            assert (cost[n]+k+n*x<=BUDGET)==(x<0)
    assert changed=={i for i in range(L) if r[i]}
    return N,BUDGET-cost[N-L],BUDGET-cost[N],len(changed),min(log10),max(log10)

def literal():
    print("K, gross cap 12000, clocks of 76. 77 adjacent last-command tests per case.")
    print("u version frame triples N slack(first,last) changed_phases log10(P) min:max")
    for u in (3,6):
        for version in (1,2,3):
            word=program(u,version)
            for mode in (False,True):
                layers=tables(word,mode)
                balance(layers)
                starts=opportunities(word,layers)
                n,hi,lo,d,m,M=fund(layers,starts,word,u)
                print(u,version,"split" if mode else "joint",len(starts),n,
                      (hi,lo),d,"%.2f:%.2f"%(m,M))
    print("All 32 source and destination sums exact at all 76 stages.")
    print("Every medium word of at most two laps is funded under both schedules.")
    print("All nonzero reserve phases distinguished at the common finite boundary.")

def open_clock():
    # The complete one-period work is placed on the last seam by a
    # work-only change of frame at the internal stages. The missing
    # identification of the two ends is the only change to the clock.
    import numpy as np
    from check_paid_trace import c,mm,close,step
    coef,B,C=c.thermal_coefficients()
    L=c.PERIOD
    q=c.anchor
    W=c.second_word(q)[0]
    n=len(W)
    assert n==32 and L==18
    D=2*n*(L+1)
    G=np.array([[c.a,-c.p],[c.p,c.a]])
    I=np.eye(n)
    P=np.kron(np.diag([1.,0.]),I)
    for x in (q,q+.02):
        U=c.second_word(x)[0]
        last=np.kron(G,U)
        frame=np.kron(np.eye(2),U)
        close(mm(frame.T,last),np.kron(G,I),"last seam disappears")
        close(mm(frame.T,P,frame),P,"same active cut")
        leak=mm(np.eye(2*n)-P,last,P)
        close(mm(leak.T,leak),c.p**2*P,"F block")
    # With all work removed, also factor the orthogonal medium
    # out of the heat by successive frame rotations (NOT out of F).
    # The terminal T* T block is zero. Use G12 before assuming unitarity.
    chain=np.eye(L+1,k=-1)
    diff=np.eye(L+1)-chain
    lap=mm(diff.T,diff)
    assert lap[-1,-1]==1 and lap[0,0]==2
    vals=np.linalg.eigvalsh(lap)
    modes=np.linalg.eigvalsh(np.eye(33)-B+(vals[:,None,None]-2)*np.diag(C))
    Z=359*D+2*(2*n)*np.sum(np.exp(-c.BETA*modes))
    J=-n*L*np.log1p(-c.z*c.p*c.p)
    assert 359*D < Z < 425*D and J>0
    v=c.second_word(q+1j*step)[0]
    cyclic=np.log(c.thermal_sum(v,coef)).imag/(step*c.BETA)
    assert abs(cyclic)>1.e-48
    print("Open 18-stage chain: D=%d, Z=%.12g J=%.12g, work derivative exactly zero by conjugation."%
          (D,Z,J))
    print("Closed #334 anchor dB/dq=%.12g, fixed cut."%cyclic,flush=True)
    return coef

def compare_fields(coef):
    # New comparator: all open work derivatives are zero, not the
    # old comparison on the closed clock. Use the existing gain only
    # on the closed side. Never divide by zero on the open side.
    import numpy as np
    from check_paid_trace import c,mm
    scene=c.scene
    state,gradient=scene.fixture()
    weights=c.scaled_weights(scene.HORIZON,c.p,scene.c0)
    info=scene.lattice()
    assert scene.independent_euler(1.21)<1.e-12
    def off(x):
        return state+mm(x,gradient)
    def solution(x):
        return scene.field(1.21+np.einsum("ni,i->n",x,scene.P[0]))
    for label,sample in (("off",off),("solution",solution)):
        for width in (128,256,512):
            h=1/width
            original=c.source(h,sample,info,weights,coef,inspect=False)
            assert len(original)==74 and np.all(np.isfinite(original))
            delta=np.max(abs(original))
            assert delta>0
            print("%-8s h=1/%d closed max abs of 74 rows %.12g / open work term 0"%
                  (label,width,delta),flush=True)

if __name__=="__main__":
    literal()
    coef=open_clock()
    if "--fields" in sys.argv:
        compare_fields(coef)
    print("Conditional funding test only. The open clock has no usable work gain. GR_closed=false.")
