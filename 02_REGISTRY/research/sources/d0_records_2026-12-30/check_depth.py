"""Finite D0 inputs, exact integer capacity and negative controls."""
from check_layers import slots, stage, inside, threshold, raw, both, residue, site, require
from check_paid import read, cut
from collections import Counter

def certificate():
    q=slots(site(6))*(site(14)+1)
    require(2**692 <= q < 2**693)
    require(4*((2**136+1)*slots(site(6))+1)*(site(14)+1)<=site(15))
    for bits in (0,136):
        missed=(2**136+1-2**bits)*q
        require(missed.bit_length()-1 == (828 if bits==0 else 692))
    L=inside(9)+1
    sizes=[(slots(n)-1).bit_length() for n in (inside(8),stage(9),L)]
    require(sizes==[3325,4434,6650])
    fib=[0,1]
    for _ in range(23):fib.append(sum(fib[-2:]))
    memory=fib[24]*fib[23]
    require(memory==1328767776 and 2**30<memory<=2**31)
    print("Finite test H=22, switch=1, exact states",memory)
    print("Register bounds in bits",sizes,"log2 floor of omitted counts",828,692)

    # Near the ninth old cell a displaced jump produces the same
    # two visible streams. Check the model's reachable reading against
    # 256 such rivals using the actual adjacent-residue tower.
    s="B"*10
    t="B"*7+"ABB"
    u="B"+t[:9]
    initial=raw(0,s,t)
    wanted=raw(0,s,u)
    inp=residue(stage(9),initial)
    a,b=both(9,inp)
    require((a,b)==(s[:9],t[:9]))
    actual=raw(residue(2,inp),a[1:],(a[0]+b)[:8])
    require(residue(inside(8),wanted)==actual)
    require(both(10,wanted)==(s,u))
    seen=set()
    for offset in range(1,257):
        j=inside(8)-offset
        y=wanted+slots(j)
        value=residue(L,y)
        require(value<slots(L) and residue(2,value)==0)
        require(both(9,value)==(s[:9],u[:9]))
        require(residue(inside(9)+1,value)>=slots(inside(9)))
        require(both(10,y)==(s,u))
        hidden=residue(inside(8),value)
        require(hidden==actual+slots(j))
        seen.add(hidden)
    require(len(seen)==256 and actual not in seen)
    print("Different finite hidden outputs with the same two streams",len(seen))

    # Sharp deadline for preserving the m-th old letter.
    for m in range(1,25):
        for price in (0,1,2,10):
            h=2*m+3+price
            stream="B"*(m+3)
            pos="B"*m+"AAA"
            require(cut(h-1-2-price,stream)==cut(h-1-2-price,pos))
            require(cut(h-2-price,stream)!=cut(h-2-price,pos))
            x=(0,stream,stream)
            y=(0,stream,pos)
            word="S"+"F"*m
            require(read(x,price,h-1-2,word)==read(y,price,h-1-2,word))
            require(read(x,price,h-2,word)!=read(y,price,h-2,word))
    print("Boundary before and at required price",96)

def cell():
    # Exhaust every integer at level 18. Each mark and each
    # pair of first letters occurs. Their multiplicities can differ.
    counts=Counter()
    for x in range(slots(18)):
        low=residue(2,x)
        counts[(low,)+both(1,x)]+=1
    require(len(counts)==256*4)
    require(min(counts.values())>0 and min(counts.values())<max(counts.values()))
    print("Stage 18",sum(counts.values()),"cells",len(counts),
          "min,max occupancy",min(counts.values()),max(counts.values()))

if __name__=="__main__":
    certificate()
    cell()
