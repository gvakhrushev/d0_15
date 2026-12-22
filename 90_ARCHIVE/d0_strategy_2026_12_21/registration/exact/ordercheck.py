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
