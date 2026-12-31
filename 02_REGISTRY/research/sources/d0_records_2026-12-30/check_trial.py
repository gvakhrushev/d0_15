"""Independent exhaustive verification of finite reverse comparisons.
Cell responses below are recomputed from raw integer archive preparations.
"""
from itertools import product,combinations
from check_port import raw,both,require,bill

def word(p):return "".join(p)
letters=list(product("AB",repeat=2))
def answer(s,j,h):
    return s[j] if sum(map(bill,s[:j]))<h else None
def flip(c,enabled):return ({"A":"B","B":"A"}[c] if enabled else c)

def schedule(start,step):
    seen={}
    queue=[(a,"","",q) for a,q in zip("AB",start)]
    for a,s,t,q in queue:
        if q in seen:continue
        seen[q]=(a,s,t)
        for i,(x,y) in enumerate(letters):
            queue.append((a,s+x,t+y,step[4*q+i]))
    return seen

def visit(start,step,mask,u,v):
    # Last pair at the end of the requested window. The right tail
    # is independent and has no influence on that tested position.
    width=len(u)
    s,t=both(width,raw(19,u,v+"A"))
    require(s==u and t==v+"A")
    a=s[0]
    q=start["AB".index(a)]
    old=flip(a,mask>>"AB".index(a)&1)
    for x,y in zip(s[1:],t):
        i=letters.index((x,y))
        old+=flip(y,mask>>(2+4*q+i)&1)
        q=step[4*q+i]
    # Read at the second port using an actual new preparation.
    new=raw(31,s[1:]+"A",old)
    return both(width,new)[1]

def log(start,step,mask,seen):
    inputs=[visit(start,step,mask,a,"") for a in "AB"]
    short=(bill(inputs[0])<2)
    hits=[short,inputs[0]!=inputs[1]]
    for q,(a,s,t) in seen.items():
        j=len(t)
        for x,y in letters:
            received=visit(start,step,mask,a+s+x,t+y)
            left=answer(received[1:],j,2*j+1)
            right=answer(t+y,j,2*j+1)
            require(left is not None and right==y)
            hits.append(left==right)
    require(len(hits)==2+4*len(seen))
    return all(hits)

def layouts():
    n=0
    for graph in product(range(2),repeat=10):
        start,step=graph[:2],graph[2:]
        seen=schedule(start,step)
        require(len(seen)<=2 and max(len(t) for a,s,t in seen.values())<=1)
        require(log(start,step,0,seen))
        for i in range(10):
            ok=log(start,step,1<<i,seen)
            require(ok==(i>=2 and (i-2)//4 not in seen))
            n+=1
    print("Two-state graphs",2**10,"single changes",n)

def exact():
    # Include a common prepared reference at vertex 6. Every possible
    # pair of distinct vertices is allowed, even across different rows.
    edges=list(combinations(range(7),2))
    zero=(1<<64)-1
    keep=[sum(1<<mask for mask in range(64) if (mask>>i&1)==(mask>>j&1)) for i,j in edges]
    def survivors(rows):
        bits=zero
        for k in rows:bits&=keep[k]
        return bin(bits).count("1")
    for size in range(7):
        n=ok=0
        for tests in combinations(range(21),size):
            n+=1
            ok+=survivors(tests)==1
        require(ok==(0 if size<6 else 7**5))
        print("Pair tests",size,"schedules",n,"complete",ok)
    # One state. Restrict to the six actual tests (calibration,
    # opposite pair, four old returns).
    require([i for i in range(64) if log([0,0],[0]*4,i,{0:("A","","")})]==[0])

def worst():
    count=0
    for n in range(6):
        for w in product("AB",repeat=2*n+2):
            s=word(w)
            seen=0
            altered=""
            for c in s:
                altered+=flip(c,seen>=n)
                seen+=c=="B"
            for j in range(2*n+1):
                require(answer(s,j,2*n)==answer(altered,j,2*n))
            count+=1
        p="B"*(n+1)
        require(answer(p,n,2*n+1)!=answer(p[:-1]+"A",n,2*n+1))
    print("Deadline controls",count)
if __name__=="__main__":
    layouts()
    exact()
    worst()
