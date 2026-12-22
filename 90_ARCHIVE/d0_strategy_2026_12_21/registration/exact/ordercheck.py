"""All Boolean choices on the occupied inputs used in the order argument."""
from fractions import Fraction
from pathlib import Path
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
        checked+=1
        nonzero+=int(raw!=0)
print("All occupied masks (S and S',H,b), unequal normalized source",checked,nonzero)
