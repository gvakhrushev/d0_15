"""#461, addendum to the threshold test. No floating point acceptance.
The balance experiment uses a possible budget continuation, separate
from the coherent experiment where an actual charge label is appended.
"""
from check_paid_existence import literal76, transitions
from check_paid_trace import E,Z,A,P,mul,add,times,normsq,exact

if not __debug__:
    raise SystemExit("Run without -O")

def power(v,n):
    z=E
    for _ in range(n):
        z=mul(z,v)
    return z

def columns(op,colours):
    new=[None]*32
    matrix=[]
    for i,d in enumerate(colours):
        col={}
        for j,k in transitions(op,i):
            e=d^(k%2)
            assert new[j] in (None,e)
            new[j]=e
            bill=(k+4+d+e)//2
            assert 2*bill-4-d-e==k
            sign=-1 if i&16 and not j&16 else 1
            if op[0]=="G" and i&op[1] and not j&op[1]:
                sign=-sign
            col[j,bill]=times(sign,power(A,k))
        assert normsq(col.values())==E
        matrix.append(col)
    return matrix,new

def dot(col,other):
    return add(*(mul(a,other.get(i,Z)) for i,a in col.items()))

def labelled_step(word):
    # At tick 4 the work gate G acts on m. The medium outcome 0 was
    # actually retained at each of the first three K steps, weight p^3.
    d=[bin(i).count("1")%2 for i in range(32)]
    for op in word[:4]:
        matrix,d=columns(op,d)
    assert word[3]==("G",4,0)
    assert dot(matrix[0],matrix[4])==mul(A,P)
    for i in range(16):
        if i&4:
            continue
        sign=(-1)**bin(i).count("1")
        assert dot(matrix[i],matrix[i+4])==times(sign,mul(A,P))
    x=[P,mul(A,P),mul(A,P),mul(P,P)]
    prefix=exact.run(word)[0][2]
    psi=[add(*(mul(a,b) for a,b in zip(row[:4],x))) for row in prefix]
    assert normsq(psi)==E
    same,marked={},{}
    for amplitude,col in zip(psi,matrix[:16]):
        for (j,toll),u in col.items():
            contrib=mul(amplitude,u)
            same[j]=add(same.get(j,Z),contrib)
            marked[j,toll]=add(marked.get((j,toll),Z),contrib)
    assert normsq(same.values())==E
    observed=normsq(marked.values())
    assert observed==add(E,times(-2,power(P,12))) and observed!=E
    return observed

def top_support(word):
    # Conditional bookkeeping test. Use both costs on precisely the same
    # graph of arrows and compare the maximum remaining budget, without
    # recording which path reached it. No path probability is assigned.
    L=len(word)
    d=[bin(i).count("1")%2 for i in range(32)]
    g=[op[0]=="G" for op in word]
    r=[int(g[t-1] and g[t]) for t in range(L)]+[0]
    assert r[0]==r[L]==0
    old=other={i:5*L for i in range(4)}
    detected=[]
    for t,op in enumerate(word):
        matrix,d=columns(op,d)
        def remaining(values,fee):
            out={}
            for i,a in values.items():
                for j,bill in matrix[i]:
                    b=a-bill-fee
                    assert b>=0
                    out[j]=max(out.get(j,0),b)
            return out
        old=remaining(old,0)
        other=remaining(other,r[t+1]-r[t])
        assert old.keys()==other.keys()
        assert all(old[i]-other[i]==r[t+1] for i in old)
        top=max(old.values())
        def pair(available):
            return top<=available,top+1<=available
        assert pair(top)==(True,False)
        if pair(max(other.values()))!=pair(top):
            detected.append(t+1)
        # Both signs of a possible integer displacement are tested.
        for shift in (-2,-1,0,1,2):
            assert (pair(top-shift)==pair(top))==(shift==0)
    assert detected==[t for t,v in enumerate(r) if v]
    assert detected[0]==3 and max(old.values())==max(other.values())
    return len(detected)

for u in (3,6):
    for mixed in (False,True):
        word=literal76(u,mixed)
        raw=labelled_step(word)
        count=top_support(word)
        assert count==2*u+2
        print("u=%d insertion=%s tick 4 norm^2 = %s = %.13f, changed deadlines %d of 76"%
              (u,"II" if mixed else "I",raw,float(exact.value(raw)),count))
print("Exact charge-tag overlap for columns 0 and 4 is a*p. Bare norm^2=1, tagged norm^2=1-2*p^12.")
print("Threshold check on the same support of charged terms. First change 3, last deadline unchanged.")
print("No simultaneous physical recording of interfering paths assumed. GR_closed=false.")
