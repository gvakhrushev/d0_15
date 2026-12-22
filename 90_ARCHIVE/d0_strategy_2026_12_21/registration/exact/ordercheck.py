"""All Boolean choices on the occupied inputs used in the order argument."""
from fractions import Fraction
from pathlib import Path
from itertools import product
import runpy

core = runpy.run_path(str(Path(__file__).resolve().parent / "2026-12-18/check_gr_execution.py"))
service,need = core["service_word"],core["need"]
responses = {}
for ruler in (0,1):
    for wrong in (0,1):
        for change in (0,1):
            word,_ = service(ruler,change,0,0,0,wrong)
            for switched in (0,1):
                gates = [word[switched],word[1-switched],*word[2:]]
                hits=[]
                for start in range(64):
                    mid=int(gates[0][start])
                    end=mid
                    for command in gates[1:]:
                        end=int(command[end])
                    if end==start:
                        # First condition reads S, second reads S', H and b.
                        address = ((mid>>3)&1) + 2*((mid>>1)&1) + 4*(mid&1)
                        hits.append(((start>>3)&1,address))
                need(len(hits)==(64 if not wrong and not change else 0),"two actual orders")
                if hits:
                    responses[switched,ruler]=hits

def gain(first, second, entries):
    return Fraction(sum((1+((first>>x)&1))*(1+((second>>y)&1)) for x,y in entries),64)

# The old addresses and orientation are not changed by the first
# two elementary commands. Trace both contacts to their physical slots.
visits={(r,k):[] for r in (0,1) for k in (0,2,13)}
for ruler,q0,q1,pick in product((0,1),repeat=4):
    base=ruler & (q0 ^ (pick & q1))
    word,_=service(ruler,base,q0,q1,pick,0)
    for start in range(64):
        path=[start]
        for gate in word:
            path.append(int(gate[path[-1]]))
        need(path[-1]==start and (path[13]&14)==(start&14),
             "restored H, K and S before final L")
        need((path[2]&6)==(start&6) and (path[2]&8)==(path[1]&8),
             "S before and after change of b")
        j=path[1]
        addr=((j>>3)&1)+2*((j>>1)&1)+4*(j&1)
        for slot in (0,2,13):
            visits[ruler,slot].append(((path[slot]>>3)&1,addr))
need(all(len(v)==512 for v in visits.values()),"full service fibres")
visits={k:list(v) for k,v in visits.items()}
crossed, minimal, literal = 0, None, 0
checked, nonzero = 0, 0
for first in range(4):
    for second in range(256):
        measured = [gain(first,second,responses[t,r]) for t in range(2) for r in range(2)]
        a,b,c,d = measured
        need(a==c==d, "the exchanged schedule neutralizes the ruler")
        dm=(first&1)-((first>>1)&1)
        dn=sum(((second>>(2+4*j))&1)-((second>>(3+4*j))&1) for j in range(2))
        need(a-b==Fraction(dm*dn,8),"complete occupied law")
        raw=(c-a)*64+(d-b)*64
        need(raw==64*(a-b) and (raw==0)==(2*a/(a+b)==1), "old swap iff equal weights")
        slots = {(r,k):gain(first,second,entries)/8 for (r,k),entries in visits.items()}
        for (r,k),g in slots.items():
            need(g==(a if r==0 or k==2 else b),"all orders including a full reset")
        # The angular price sees an interval bounded using all signed
        # determinants of the four issuers (absolute value <= 16 L^4).
        # A factor 256 L^4 is one complete group of old names.
        for jp,jm in product((0,2,13),repeat=2):
            gp,gm=slots[1,jp],slots[1,jm]
            iff=(jp==2)!=(jm==2)
            need((gp!=gm)==(a!=b and iff),"necessary and sufficient contrast")
            if gp!=gm:
                need(max(a,gp,gm)<=3 and abs(gp-gm)>=Fraction(1,8),"integer jump")
                gap=7*abs(gp-gm)-(a+min(gp,gm))/8
                need(gap>=Fraction(1,8), "full field cannot mask the setting")
                minimal=gap if minimal is None else min(minimal,gap)
                crossed+=1
        need((a==b==1)==(first==second==0),"absence of every additional partner")
        literal+=int(a==b==1)
        checked+=1
        nonzero+=int(raw!=0)
print("All occupied masks (S and S',H,b), unequal normalized source",checked,nonzero)
need(checked==1024 and crossed==4*nonzero and literal==1,"all normalized laws")
print("Slot assignments, strictly excluded, least certified separation, literal",
      9*checked,crossed,minimal,literal)

# Book 00: actual first and second Q U P on the same path.
# Four real transfers, four letters at each position, two full lists.
# Move the unique disagreement to the actual successor of slot zero.
from itertools import product as cartesian

def first_loss_replay():
    alphabet=range(4)
    words=list(cartesian(alphabet,repeat=4))
    slots=(0,1,2,3)
    for change,axis in cartesian((0,1),(1,2)):
        def move(x):
            # g0 and g1 are the same involution. The old polarity
            # correction occurs in g3. Their product is xor change.
            return (x[3]^change,x[0]^2,x[1]^2,x[2])
        def open_pair(x,y):
            return x[1:]==y[1:] and x[0]^y[0] in (0,axis)
        R=J=triple=first=second=0
        for x,y in cartesian(words,words):
            a=open_pair(x,y)
            u=move(x)
            b=open_pair(u,y)
            c=open_pair(move(u),y)
            R+=a
            J+=a and b
            triple+=a and b and c
            first+=a and not b
            second+=a and b and not c
            if a and b and c:
                need(u==x,"third pass forces a real closure")
        expected = 8*(not change)
        need((R,J,triple)==(512,8*(not change or axis==1),expected),
             "all 65536 full inputs and the possible second escape")
        need(first==R-J and second==J-triple and first+second==R-expected,
             "second loss is not a second term of the one-step action")
        print("First and next actual losses",change,axis,R,J,triple,first,second)

    # If the link can differ at EVERY site, the period-two exception is real.
    two=(0,1,0,1)
    other=tuple(x^1 for x in two)
    shifted=lambda x: tuple(x[(i-1)%4] for i in slots)
    need(two!=other and shifted(two)==other and shifted(other)==two,
         "nonlocal counterexample to a blind three-pass rule")

    # Now use the entire original 16-step permutation on 64 names.
    # Only chains compatible with the first full name can possibly
    # contribute to two hits. All letters, incl. r and z, are occupied.
    counts=[0,0,0]
    for control in cartesian((0,1),repeat=6):
        word,change=service(*control)
        bad=control[-1]
        for back in (False,True):
            # Relabel positions by the direction of traversal.
            route=word[::-1] if back else word
            for x in range(64):
                chain=[x]
                for op in route[:-1]:
                    chain.append(int(op[chain[-1]]))
                def send(a):
                    return [int(route[i-1][a[i-1]]) for i in range(len(a))]
                once=send(chain)
                twice=send(once)
                need(once[1:]==chain[1:] and once[0] == (x ^ change ^ (bad<<5)),
                     "actual neighbour reached through the occupied program")
                for axis,partner in cartesian((1,4),(0,1)):
                    y=[x ^ (axis*partner)]+chain[1:]
                    def test(a):
                        return a[1:]==y[1:] and (a[0]^y[0]) in (0,axis)
                    need(test(chain),"actual input already admitted")
                    loss1=not test(once)
                    loss2=not loss1 and not test(twice)
                    need(loss1==(bad or (change and axis==4)) and
                         loss2==(not bad and change and axis==1),
                         "correction arrives at the first or the second contact")
                    counts[0 if loss1 else (1 if loss2 else 2)] += 1
    need(counts==[20480,4096,8192],"all forward and reverse windows counted")
    print("Old word, first loss, second loss, retained",*counts)

first_loss_replay()

def measured_weights():
    # Condition only the arrival-time diagnostic on a real changed
    # b. Each row still uses all 256 old names and both senses of b.
    samples={}
    for a in (0,1):
        gates,change=service(a,1,0,1,0,0)
        need(change==1,"fixed corrected address for each ruler")
        for mode in ("service","absorbed","neutral","direct","reverse"):
            raw=[0,0]
            for x in range(256):
                chain=[x]
                for gate in gates[:-1]:
                    old=chain[-1]
                    chain.append(int(gate[old%64])+64*(old//64))
                def transfer(A):
                    return [int(gates[i-1][A[i-1]%64])+64*(A[i-1]//64)
                            for i in range(len(A))]
                def pass_now(A):
                    w=chain[0]
                    H,S,R,T,V=[(w>>j)&1 for j in (1,3,4,6,7)]
                    pulse=S^((chain[1]>>3)&1)
                    l={"neutral":not H*V,"direct":pulse==0,"reverse":pulse==H}
                    choose = (mode=="service" if mode in ("service","absorbed") else
                              (not S or (not R and not T and l[mode])))
                    return (A[1:]==chain[1:] and
                            (A[0]^chain[0]) in (0,4 if choose else 1))
                after=transfer(chain)
                later=transfer(after)
                first=not pass_now(after)
                second=(not first) and not pass_now(later)
                need(first+second==1,"the very same physical signal in two transitions")
                raw[0]+=first
                raw[1]+=second
            samples[mode,a]=raw
    for mode,answer in (("service",1),("absorbed",None),("neutral",1),
                        ("direct",Fraction(20,19)),("reverse",Fraction(18,19))):
        d,e=[Fraction(samples[mode,a][0],sum(samples[mode,a])) for a in (0,1)]
        value=2*d/(d+e) if d+e else None
        need(value==answer,"instantaneous fractions select the measured Einstein weight")
        print("Observed first and second",mode,*samples[mode,0],*samples[mode,1],
              "weight",str(value) if value is not None else "undefined")

measured_weights()
# The old ruler and the history of two yeses followed by no.
# This is independent of the numerical wave generator. It proves the
# intertwining equations on a full binary instance. The paper covers
# the full unequal alphabet, the format guard and arbitrary list lengths.
def recorded_word_check():
    import numpy as np
    from itertools import permutations
    bits=[1<<i for i in range(8)]
    b,s,a,h,r,v,z,m=bits
    X=np.arange(4096,dtype=np.int64)
    c=X//256
    bad=(X&m)!=0
    ruler=(X&a)!=0
    theta=(X&(r|v))!=0
    partner=X^b^(s*theta)
    need(np.array_equal(partner[partner],X) and np.all(partner!=X),
         "same full readout with a single negative partner")
    # One fixed true version. d=0 on both arms. The two claims
    # change at c=0 and c=f, including on the wrong version.
    f0=1+bad.astype(int)
    f1=3-f0
    correction=(c==0)^(c==np.where(ruler,f1,f0))
    answer=X^(b*correction)^(z*bad)
    def add(bit,cond):
        return X^(bit*cond)
    control=(((X&h)!=0),ruler,~ruler)
    def block(k):
        gate=add(s,((X&b)!=0)&control[k])
        F=add(b,c//4==k//4)
        G=add(h if k==0 else a,c%4==k%4)
        J=add(b,((X&s)!=0)&((k==0)^(k==f0)))
        square=[gate,F,gate,G,gate,F,gate,G]
        return [*square,J,*square,J]
    def programme(order):
        seq=[g for k in order for g in block(k)]
        seq.extend((add(b,ruler&(c==1)),add(b,ruler&(c==2)),add(z,bad)))
        full=X
        for g in seq:
            need(np.array_equal(g[g],X),"full reversible action")
            full=g[full]
        need(np.array_equal(full,answer),"same old correction on every name")
        return seq[1:]+seq[:1]
    def switch(k):
        return correction & (theta != control[k])
    def intertwiner(k):
        # The seed name has b=S=z=0. Its unshifted version,
        # correction, and delayed/instantaneous class determine
        # whether it can be paired. No mapping reads the history outcome.
        q0,q1=switch(0),switch(k)
        seed=X&~(b|s|z)
        tab=X.copy()
        for flag in (False,True):
            buf=(X==seed)&(~bad)&correction
            old=X[buf&(q0==flag)]
            new=X[buf&(q1==flag)]
            need(len(old)==len(new)>0,"equal-size corrected strata")
            tab[old]=new
        out=tab[seed]|(X&(s|b|z))
        out^=s*(((X&b)!=0)&(theta!=theta[out]))
        out^=s*(bad&((X&z)!=0)&(q0!=q1))
        need(np.array_equal(np.sort(out),X) and
             np.array_equal(partner[out],out[partner]) and
             np.array_equal(X&(b|z|m),out&(b|z|m)) and
             np.array_equal(correction,correction[out]),
             "pairing preserves P, the verdict, b, z and correction")
        return out

    reference=programme((0,1,2))
    observed={}
    for order in permutations((0,1,2)):
        k=order[0]
        current=programme(order)
        sigma=intertwiner(k)
        change=sigma
        for old,new in zip(reference,current):
            # Placewise conjugacy of every transfer and its inverse.
            # Each old and new elementary permutation is its own inverse.
            after=new[change[old]]
            need(np.array_equal(after[old],new[change]) and
                 np.array_equal(change[old],new[after]),
                 "both arrows between actual adjacent places")
            change=after
        need(np.array_equal(change,sigma),"same map on the actual return")
        chain=[X]
        for g in current[:-1]:
            chain.append(g[chain[-1]])
        def forward(A):
            return [current[i-1][A[i-1]] for i in range(len(A))]
        def read(A,B):
            eq=np.all(np.array(A[1:])==np.array(B[1:]),axis=0)
            return eq&((A[0]==B[0])|(A[0]==partner[B[0]]))
        once=forward(chain)
        later=forward(once)
        raw=np.zeros(2,dtype=int)
        passed=0
        for sig in (X,partner):
            B=[sig]+chain[1:]
            nd=read(chain,B)&read(once,B)
            passed+=int(nd.sum())
            event=nd&~read(later,B)
            need(np.all(~bad[event]) and np.all(correction[event]),
                 "no bad version or missing correction produces this signal")
            raw+=np.bincount(ruler[event].astype(int),minlength=2)
        need(passed==3840 and int(raw.sum())==256,
             "both unlabelled counts independent of the entire order")
        expected=((128,128),(64,192),(192,64))[k]
        need(tuple(raw)==expected and
             2*Fraction(int(raw[1]),int(raw.sum()))==(1,Fraction(3,2),Fraction(1,2))[k],
             "a single retained ruler label recovers the other coefficient")
        observed[k]=tuple(map(int,raw))
    print("All-word conjugacy, slot names, gates, orders, labelled P P Q",
          len(X),len(reference),6,observed)

recorded_word_check()
