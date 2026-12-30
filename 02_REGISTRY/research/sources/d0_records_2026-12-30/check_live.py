"""Blind comparison using only the actual output of a finite program."""
from check_exchange import MOVES, require, raw, bill, upto, orbit
from itertools import product

def read(a,d,h):
    return a if d<h else "-"

def schedules():
    keep=[]
    masks=set()
    for fees in product(range(4),repeat=4):
        for exits in product("AB",repeat=4):
            a,b,c=([read(x,d,h) for x,d in zip(exits,fees)] for h in (1,2,3))
            # h = 1, the A branch at h = 2, separation of sides at h = 2,
            # split of B at h = 3, total number of outcomes at h = 3.
            checks=(len(set(a))==1,b[0]!=b[1],set(b[:2]).isdisjoint(b[2:]),c[2]!=c[3],len(set(c))<=2)
            if all(checks):
                keep.append((fees,exits))
            elif sum(checks)==4:
                masks.add(checks.index(False))
    require(set(f for f,_ in keep)=={(1,1,2,2)},keep)
    require(len(keep)==4 and masks==set(range(5)),len(keep),masks)
    print("Capped fees and successors, 4096 assignments:",len(keep),"survivors, fees",(1,1,2,2))

def advance(mode,s):
    require(len(s)>=2,"short input")
    if mode=="repack":
        if s[0]=="B":return 1,"A"+s[1:]
        if s[1]=="A":return 2,s[2:]
        return 1,s[1:]
    if mode=="tile" and s.startswith("BB"):
        return 3,"A"+s[2:]
    d=bill(s[0])
    if mode=="free" and s[0]=="A":d=0
    if mode=="fast" and s[0]=="B":d=1
    return d,s[1:]

def rep(mode,s):
    if isinstance(mode,int):
        a,b=(("AAAA","BB"),("AAAB","BAB"),("AAB","BB"))[mode]
        return s[0]+orbit(s[1:],((a,b),(b,a)))
    return s

def profile(mode,s,h):
    if isinstance(mode,int):
        # Conjugation with the involution at every actual step.
        code=rep(mode,s)
        def step(t):
            a=rep(mode,t)
            return bill(t[0]),rep(mode,a[1:])
        require(rep(mode,code)==s)
    else:
        step=lambda t:advance(mode,t)
    out=""
    while h>0:
        require(len(s)>1,s,out,h)
        d,t=step(s)
        out+=s[0]
        s=t
        h-=d
        require(len(out)<100,"possible free loop")
    if isinstance(mode,int):require(code.startswith(out),code,out)
    return out

def model(mode):
    heads={n:{z:set() for z in "AB"} for n in (1,2,3)}
    for s in raw(6):
        for n in heads:
            p=profile(mode,s+"B"*20,n)
            heads[n][s[0]].add((p+"-")[1])
    a,b,c=(heads[h] for h in (1,2,3))
    return (len(a["A"]|a["B"])==1,b["A"].isdisjoint(b["B"]),
            len(c["B"])>=2,len(c["A"]|c["B"])<=2)

def replay(mode):
    bad=set()
    trials=0
    for a in "AB":
        for u in upto(4):
            H=bill(a+u)+1
            for i,(p,q) in enumerate(MOVES):
                for t in raw(4):
                    l=profile(mode,a+u+p+t+"B"*30,H)
                    r=profile(mode,a+u+q+t+"B"*30,H)
                    trials+=1
                    if l==r:bad.add(i)
                    if mode=="tile":
                        j=len(u)+1
                        require((l+"-"*H)[j]=="A" and (r+"-"*H)[j]!="A",mode,a,u,p,q,l,r)
    return trials,bad

if __name__=="__main__":
    schedules()
    for k,m in enumerate(["free","fast","repack","tile","true",0,1,2]):
        fail=[j for j,v in enumerate(model(m)) if not v]
        trials,bad=replay(m)
        require(fail==([k] if k<4 else []),m,fail)
        require(bad==({m} if isinstance(m,int) else set()),m,bad)
        print(m,"failed calibrations",fail,"missed interventions",sorted(bad),"cases",trials)
