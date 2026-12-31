"""Finite D0 experiment with known transition graph and anonymous outcomes.
The checker never reads the signal or charge tables. The simulator reuses
one raw command at every step; successive hidden modes may differ.
"""
from itertools import product
from collections import deque
from functools import lru_cache
from finite_lab import require,words

def price(s):
    return len(s)+s.count("B")

@lru_cache(None)
def level(k):
    return 2 if k==0 else (level(k-1)+2)**2+2

def address(z,p):
    require(0<=z<256)
    v=z
    for i,c in enumerate(p):
        t=level(i+1)-1
        if c=="B":v+=(t+2)**4
        require(v<(t+3)**4)
    return v

def unpack(n,v):
    # Only on images of address. After the adjacent remainder the
    # representative fits below every intervening modulus.
    a=[]
    for i in range(n-1,-1,-1):
        t=level(i+1)-1
        q,v=divmod(v,(t+2)**4)
        require(q<=1 and v<(level(i)+2)**4)
        a.append("AB"[q])
    return v,"".join(reversed(a))

def routes(graph):
    starts,adj=graph
    found={}
    todo=deque((starts[i],a) for i,a in enumerate("AB"))
    while todo:
        q,p=todo.popleft()
        if q in found:continue
        found[q]=p
        for j,b in enumerate("AB"):todo.append((adj[q][j],p+b))
    return found

def covers(graph,reps):
    starts,adj=graph
    for state,p in reps.items():
        if not p:return False
        q=starts[int(p[0]=="B")]
        for c in p[1:]:q=adj[q][int(c=="B")]
        if q!=state:return False
    return (all(q in reps and len(reps[q])==1 for q in starts) and
            all(t in reps and len(reps[t])<=len(p)+1 for q,p in reps.items() for t in adj[q]))

def schedule(graphs,r):
    visits=[]
    for z,g in enumerate(graphs):
        reps=routes(g)
        require(covers(g,reps))
        for p in reps.values():
            require(price(p)<2*len(g[1]))
            visits.append((z,p))
    runs=[]
    for z,p in visits:
        for w in words(r+1):
            if w=="B"+"A"*r:continue
            y=("A" if w[0]=="B" else "B")+"A"*r
            runs.append((z,p,w,y))
        runs.append((z,p+"A","A","B"))
    require(len(runs)==len(visits)*2**(r+1))
    return runs

def audit(k,r,runs,read):
    # Preparation reads are cached here. No outcome name has a fixed meaning.
    book={}
    def get(z,w,h,j):
        key=(z,w,h,j)
        if key not in book:book[key]=read(*key)
        return book[key]
    a={h:{c:{get(z,c+s,h,1) for s in words(r+1) for z in range(k)}
            for c in "AB"} for h in (1,2,3)}
    ok=(len(a[1]["A"]|a[1]["B"])==1 and not (a[2]["A"] & a[2]["B"])
        and len(a[3]["A"]|a[3]["B"])<=2 and len(a[2]["A"])>=2 and len(a[3]["B"])>=2)
    err=None if ok else "calibration"
    for z,p,l,t in runs:
        x,y=p+l+t,p+t+l
        h=price(p)+1
        require(sorted(x)==sorted(y) and price(x)==price(y))
        if get(z,x,h,len(p))==get(z,y,h,len(p)) and err is None:err=(z,x,y,h,len(p))
    return err,len(book)

def machine(graphs,r,signal,fee,rename=False):
    def read(z,w,h,j):
        b=h
        z,w=unpack(len(w),address(z,w))
        # Any continuation suffices. Include B tails as well as A tails.
        s=w+("B" if (h+z+j)%2 else "A")*((j+2)*(r+2))
        for _ in range(j):
            if not b:break
            b=max(0,b-fee(z,s[:r+2]))
            starts,adj=graphs[z]
            q=starts[int(s[0]=="B")]
            out=[]
            for i in range(1,len(s)-r):
                out.append(signal(z,q,s[i:i+1+r]))
                q=adj[q][int(s[i]=="B")]
            s="".join(out)
            z=(z+1)%len(graphs)
        result=s[0] if b else "-"
        return ("AB-".index(result)+h)%3 if rename else result
    return read

def charge(z,s):return price(s[0])
def honest(z,q,s):return s[0]
def rival(z,q,s):return s[0] if q else ("B" if s[0]=="A" else "A")
def counter(m):
    return (m-1,m-1),tuple((q,max(0,q-1)) for q in range(m))

def fixed(m,k,r):
    graphs=[counter(m)]*k
    runs=schedule(graphs,r)
    for phi in (honest,rival):
        t=machine(graphs,r,phi,charge,True)
        error,count=audit(k,r,runs,t)
        require((error is None)==(phi==honest) and count<=3*k*2**(r+2)+2*len(runs))
        if phi==rival:
            require(error[3]==2*m+1)
            if m==3 and k==1:
                require(error==(0,"ABBAAB","ABBABA",7,4))
                require(t(0,"ABBAAB",6,3)!=machine(graphs,r,honest,charge,True)(0,"ABBAAB",6,3))
            print("m,k,r",m,k,r,"pairs",len(runs),"queries",count,"collision",error)
    # One corrupt price entry under a single mode.
    bad=lambda z,s:3 if z==k-1 and s=="A"*(r+2) else charge(z,s)
    require(audit(k,r,runs,machine(graphs,r,honest,bad))[0]=="calibration")

def exhaustive():
    total=0
    for a,b,c,d,e,f in product((0,1),repeat=6):
        graph=((a,b),((c,d),(e,f)))
        reach=routes(graph)
        runs=schedule([graph],1)
        for tab in product("AB",repeat=8):
            values=dict(zip(product((0,1),words(2)),tab))
            signal=lambda z,q,s:values[q,s]
            wanted=all(values[q,s]==s[0] for q in reach for s in words(2))
            result,_=audit(1,1,runs,machine([graph],1,signal,charge))
            require((result is None)==wanted,graph,tab,result)
            total+=1
    require(total==16384)
    print("exhaustive two-state diagrams and gates",total)

if __name__=="__main__":
    for m in range(1,8):fixed(m,1,0)
    fixed(3,256,0)
    fixed(3,3,2)
    exhaustive()
