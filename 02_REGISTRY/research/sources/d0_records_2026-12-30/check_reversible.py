"""Finite independent controls for D0Reversible and D0Clock.
Uses only the Python standard library and earlier checks in this review.
'A' is true in raw space and emits a zero. 'B' emits 10.
Finite strings in this file are completed by infinitely many A's.
"""
from collections import defaultdict
from check_exchange import raw,require,encode,bill
from check_inventory import slots,step

def children():
    old,k=None,2
    paths=0
    for n in range(8):
        mid=6 if n==0 else (old+2)**3
        top=step(k)
        require(k<=mid<top-1)
        require(slots(k)+slots(mid)<=slots(mid+1))
        require(slots(k)+slots(mid)+slots(top-1)<=slots(top))
        for v in range(256) if not n else (0,1,slots(k)//2,slots(k)-1):
            reached=set()
            for b in "AB":
                for extra in (False,True):
                    inner=v+extra*slots(mid)
                    code=inner+(b=="B")*slots(top-1)
                    require(code<slots(top) and (code>=slots(top-1))==(b=="B"))
                    require(code%slots(top-1)==inner<slots(mid+1))
                    require(inner%slots(mid)==v)
                    reached.add(code)
                    paths+=1
                    if n<2:
                        cur=code
                        for j in reversed(range(k,top)):
                            cur%=slots(j)
                            if j==mid+1:require(cur==inner)
                        require(cur==v)
            require(len(reached)==4)
        old,k=k,top
    print("Four lifts for every lower input at stage 0 and selected inputs at stages 1..7:",paths)
    for size in range(2,14):
        code=["0"*i+("1" if i<size-1 else "") for i in range(size)]
        require(all(len(c)>0 for c in code))
        for s in raw(size-1):
            bits=s.replace("A","1").replace("B","0")
            require(sum(bits.startswith(c) for c in code)==1)

def parts(h):
    if h<=0:return ("",)
    return tuple(b+s for b,c in (("A",1),("B",2)) for s in parts(h-c))

def flip(c):return "B" if c=="A" else "A"
def update(law,s,t):
    lead,s=s[0],s[1:]
    if law=="erase":return s,t
    if law=="save":return s,lead+t
    return s,flip(t[0])+lead+t[1:]

def test(h):
    words=parts(h)
    f,g=1,2
    for _ in range(h):f,g=g,f+g
    require(len(words)==f)
    for law in ("erase","save","phase"):
        by_end=defaultdict(set)
        for u in words:
            charge=bill(u)
            require(h<=charge<=h+1)
            flag=bool(h and encode(u)[h-1]=="1")
            require((charge>h)==flag)
            for t0 in raw(3):
                s,t=u+"BAAA",t0+"AAA"
                start=s.rstrip("A"),t.rstrip("A")
                remain=h
                for i,c in enumerate(u):
                    require(remain>0 and s[0]==c)
                    future=encode(s)
                    previous="0"+encode(t)
                    s,t=update(law,s,t)
                    remain-=bill(c)
                    if law=="save":
                        front=future[:bill(c)]
                        require(encode(s)==future[bill(c):])
                        require("0"+encode(t)==front[::-1]+previous)
                require(remain<=0 and s=="BAAA")
                by_end[s.rstrip("A"),t.rstrip("A")].add((start,flag,t0[0]))
        if law=="erase":
            require(all(len(group)==f for group in by_end.values()))
        else:
            for group in by_end.values():
                require(len({p[1] for p in group})==len(group)<=2)
                if law=="phase":require(len({p[2] for p in group})==len(group))
    if h>=2:
        x="A"*(h-1)+"BAAA"
        y="A"*(h-2)+"BAAA"
        def run(s,t):
            budget=h
            while budget>0:
                budget-=bill(s[0])
                s,t=update("save",s,t)
            return s,t
        require(x!=y and run(x,"BAA")==run(y,"ABAA"))
    print("Budget",h,"visible profiles",f,"erasing / reversible worst fibers",f,1 if h<2 else 2)

if __name__=="__main__":
    children()
    for h in range(15):test(h)
