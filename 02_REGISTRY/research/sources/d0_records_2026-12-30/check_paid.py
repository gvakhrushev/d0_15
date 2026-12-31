"""Independent finite controls for the two-button records. No real arithmetic."""
from itertools import product
from collections import defaultdict

A,B = "A","B"
H=4
forms=("","S","FS","SS")
def cost(a):
    return 1 if a==A else 2
def cut(h,s):
    out=""
    while h>0:
        out+=s[0]
        h-=cost(s[0])
        s=s[1:]
    return out
def words(alphabet,n):
    return tuple("".join(z) for z in product(alphabet,repeat=n))

def read(x,rate,h,word,fault="ok"):
    z,s,t=x
    tape=[s[0] if h else None]
    for c in word:
        if h:
            p=rate if c=="S" else cost(s[0])
            if c=="F":
                if z and s.startswith("BAB") and fault=="F-": p-=1
                if z and s.startswith("AAB") and fault=="F+": p+=1
                a=A if z and fault=="FS" else s[0]
                s,t=s[1]+"A"*H if z and fault=="F" else s[1:]+A,a+t
                z=0
            else:
                if z and t.startswith(B) and fault=="S-": p-=1
                if z and t.startswith(B) and fault=="S+": p+=1
                if z and fault=="S":
                    def twist(u): return u[0]+(B if u[1]==A else A)+u[2:]
                    s,t=twist(t),twist(s)
                else: z,s,t=0,t,"A"*H if z and fault=="SS" else s
            h=max(0,h-p)
        tape.append(s[0] if h else None)
    return tuple(tape)

def results(x,rate,fault="ok"):
    d={p or "F":read(x,rate,H,p+"F"*H,fault) for p in forms}
    for c,p in (("S",rate),("F",cost(x[1][0]))):
        d[c+"-"]=read(x,rate,min(p,H),c,fault)[-1] is None
        d[c+"+"]=p>=H or read(x,rate,p+1,c,fault)[-1] is not None
    return d

def controls():
    # z=0 means mark 0. z=1 represents all other 255 marks.
    # All faulty first moves reset z to 0, except an involutive S that preserves both new heads.
    # Every listed dependency reads at most H initial letters per stream.
    initial=tuple(product(range(2),words("AB",H),words("AB",H)))
    for f,rate in zip(("F","S","FS","SS","F-","F+","S-","S+"),(1,1,1,1,3,3,3,2)):
        bad=defaultdict(list)
        for x in initial:
            good=results(x,rate)
            for k,t in results(x,rate,f).items():
                if good[k]!=t: bad[k].append(x)
        assert set(bad)=={f},(f,bad.keys())
        print("omitted",f,"rate",rate,"witness",bad[f][0],"number of failing preparations",len(bad[f]))
    # A representative at mark 0 cannot exclude a hidden change at mark 1.
    for x in initial:
        if not x[0]: assert results(x,1,"F")==results(x,1)
    y=(1,"AAAB","AAAA")
    assert read(y,1,H,"FFF","F")!=read(y,1,H,"FFF")
    for rate in range(H+2):
        # Arbitrarily many free switches are settled by the Lean theorem.
        # Finite cross-check uses every word of length <= H+2.
        allwords=[w for l in range(H+3) for w in words("FS",l)]
        seen={}
        reverse={}
        for x in initial:
            key=cut(H,x[1]),cut(H-rate,x[2])
            tr=tuple(read(x,rate,H,w)[-1] for w in allwords)
            assert seen.setdefault(key,tr)==tr
            assert reverse.setdefault(tr,key)==key
        fib=[0,1]
        for _ in range(H+1): fib.append(sum(fib[-2:]))
        assert len(seen)==len(reverse)==fib[H+2]*fib[max(0,H-rate)+2]
        print("H",H,"rate",rate,"independent full profiles",len(seen))

if __name__=="__main__":
    controls()
