"""Exact controls on the actual D0 tower, no floating point."""
from check_port import slots,stage,inside,threshold,raw,both,require,residue

def site(p):return threshold(p//2) if p%2==0 else inside(p//2+1)
def advance(v,m):
    z=residue(2,v)
    s,t=both(m,v)
    return raw(z,s[1:],(s[0]+t)[:m-1])
def tiny():
    out=[]
    for v in (87617,109072):
        w=v
        rawvals={18:v}
        for i in range(17,-1,-1):
            w%=slots(i)
            rawvals[i]=w
        require(all(residue(i,v)==x for i,x in rawvals.items()))
        require(rawvals[7]==4096 and rawvals[6]==rawvals[2]==0)
        require(both(4,v)==("AAAA","BAAA"))
        out.append(advance(v,4))
    require(out==[18974736,18974736])
    print("Input coordinate at 18: 87617, 109072. Same output:",out[0])
    # A new test of the 18th coordinate distinguishes the inputs.
    require(residue(18,87617)!=residue(18,109072))

def positions():
    require(15**14<4096**5 and 15**37*2**27<262144**10)
    require(site(6)==26640768401)
    fixed=slots(site(6))
    for p in range(28):
        i,j,k=site(p),site(p+1),site(p+2)
        require(i<j and (j+2)**2<=(i+2)**3 and k+2<=2*(i+2)**2)
        require((i+3)**4<=(j+2)**3 and p*(i+1)<=4*j)
    for s in range(8):
        k=8+s
        d=1<<(136*(1<<s))
        bounds=[]
        for p in (2*k-4,2*k-3):
            low,target=site(p+2),site(p+3)
            count=(fixed*(d+1)+1)*4
            require(count*(low+1)<=target)
            cap=(target//(4*(low+1))-1)//fixed
            bounds.append(cap.bit_length()-1)
        print("A after",k,"B. Exponent",d.bit_length()-1,"room",bounds)

def family(n,back):
    m=n+2
    g="B"*m
    u=g[:n]+"A"+g[n+1:]
    s,t=(g,u) if back else (u,g)
    p=2*n-1 if back else 2*n
    source=raw(0,s,t)
    baseline=raw(0,g,g)
    low,high=site(p-1),site(p)
    sent=set()
    hidden=set()
    # Include the extremes of the interval certified in Lean.
    for j in {high-1,high-2,(high*7)//8,(3*high+3)//4}:
        require(low<j<high)
        v=source+slots(j)
        require(v<slots(stage(m)) and both(m,v)==(s,t))
        require(residue(low,v)==residue(low,baseline))
        require(residue(j+1,v)==residue(j,v)+slots(j))
        require(residue(high,v)==residue(high+1,v))
        hidden.add(residue(high,v))
        sent.add(advance(v,m))
    require(len(hidden)==4 and len(sent)==1)
    return len(hidden)
if __name__=="__main__":
    tiny()
    positions()
    print("Replayed moved jumps",sum(family(n,b) for n in (5,6,7,8) for b in (False,True)))
