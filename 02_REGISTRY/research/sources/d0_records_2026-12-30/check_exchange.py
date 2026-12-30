"""Independent, finite countermodel checks for the anonymous exchange test.
The Lean proof quantifies over the full archive.
"""
from collections import Counter
from itertools import product,combinations
from functools import lru_cache
from dataclasses import dataclass
from typing import Callable

MOVES=(("AA","B"),("AB","BA"),("AAB","BAA"))
def require(condition,*witness):
    if not condition:
        raise ValueError(witness)

@lru_cache(None)
def encode(s):
    return "".join("0" if a=="A" else "10" for a in s)
@lru_cache(None)
def bill(s):
    return len(encode(s))
def raw(n):
    return tuple(map("".join, product("AB", repeat=n)))
def upto(n):
    return tuple(s for k in range(n+1) for s in raw(k))
def weighted(n):
    if n==0:
        return ("",)
    if n<0:
        return ()
    return tuple(a+t for a in "AB" for t in weighted(n-bill(a)))
def switches(n):
    return tuple((p,q) if p[0]=='A' else (q,p)
                 for k in range(2,n+1) for p,q in combinations(weighted(k),2)
                 if p[0]!=q[0])

def orbit(s,pairs):
    for u,v in pairs:
        if s.startswith(u):
            return v+s[len(u):]
    return s
def wrong(s,i):
    # Codes differ at the first tick only.
    p,q=(("AAA","BA"),("AAAB","BAB"),("AAB","BB"))[i]
    if i==0:
        return orbit(s,[(p,q)])
    return orbit(s,[(p,q),(q,p)])

def first_probe_change():
    # Minimal separation certificate with three alternatives.
    # Allow any of the three possible two-tick receipts for each one.
    V=sorted({encode(s)[:2] for s in raw(2)})
    triples=[(p,q,z) for p,q,z in product(V,repeat=3) if p[0]!=z[0] and q[0]!=z[0] and p!=q]
    require(triples==[('00','01','10'),('01','00','10')],triples)
    print("Two-tick witnesses for AAA, AB, BA:",triples)
    # Four-tick endpoint. Reduce words to a common continuation from t=4.
    words=weighted(4)
    require(words==("AAAA","AAB","ABA","BAA","BB"),words)
    for m in MOVES:
        require(bill(m[0])==bill(m[1]),m)
    short=switches(3)
    require(set(short)=={MOVES[0],MOVES[1],('AAA','BA')},short)
    # All possible Boolean assignments for the first output symbol.
    for size in (3,4):
        graph=[(i,j) for i,x in enumerate(words) for j,y in enumerate(words)
               if x[0]=='A' and y[0]=='B' and any(x==l+t and y==r+t
                   for l,r in switches(size) for t in weighted(4-bill(l)))]
        branches=[]
        for table in product("01",repeat=len(words)):
            if any(table[i]==table[j] for i,j in graph):
                continue
            # At t=2, AAAA must differ from ABA, and AAB from ABA.
            # Two distinct continuations cannot both start with 1.
            if table[2]=='1' and (table[0]=='1' or table[1]=='1'):
                continue
            branches.append("".join(table))
        print("Window",size,"root edges",graph,"possible first-bit tables under listed constraints",branches)
        require("00011" in branches and (("01010" in branches)==(size==3)),size,branches)
    # Enumerate which branch receipts can pass an independent equality challenge.
    # Prices can be arbitrary on rows, before any assumption of stationarity.
    # Rows are the two A and two B alternatives for the actual successor.
    schedules=[]
    for fees in product(range(4),repeat=4):
        if fees[0]>1 or fees[1]>1 or fees[2]>2 or fees[3]>2:
            continue # established separately by the root test
        trials=[(a,b,fee) for ((a,b),fee) in zip(product("AB",repeat=2),fees)]
        if all(len({a+(b if d<n else '-') for a,b,d in trials})<=n+1 for n in (1,2)):
            schedules.append(fees)
    require(schedules==[(1,1,2,2)],schedules)
    print("Admissible fees for AA, AB, BA, BB under both short receipts:",schedules)

@dataclass(frozen=True)
class Rule:
    name:str
    charge:Callable[[str],int]
    suffix:Callable[[str],str]
def inspect(rule,pairs):
    # All prefixes through five letters, all 64 tails of six letters, both paid heads.
    msg={1:set(),2:set()}
    visits=set()
    for s in raw(9):
        a=rule.suffix(s)[0]
        visits.add(s[0]+a)
        for n in msg:
            msg[n].add(s[0]+(a if rule.charge(s)<n else '-'))
    bad=Counter()
    events=0
    for a in "AB":
        for u in upto(5):
            H=bill(a+u)+1
            for l,r in pairs:
                for v in raw(6):
                    x=a+u+l+v
                    y=a+u+r+v
                    k=max(0,H-max(rule.charge(x),rule.charge(y)))
                    p=encode(rule.suffix(x))
                    q=encode(rule.suffix(y))
                    require(min(len(p),len(q))>=k,"tail too short",p,q,k)
                    events+=1
                    if p[:k]==q[:k]:
                        bad[l,r]+=1
    return [n for n,x in msg.items() if len(x)>n+1],sorted(set(('AB','BA','BB'))-visits),dict(bad),events

def regimes():
    std=lambda s:bill(s[0])
    advance=lambda s:s[1:]
    rows=[(Rule('ordinary',std,advance),[],[],[]),
          (Rule('stall A',lambda s:0 if s[0]=='A' else 2,lambda s:s if s[0]=='A' else advance(s)),[],['AB'],[]),
          (Rule('stall B',lambda s:0 if s[0]=='B' else 1,lambda s:s if s[0]=='B' else advance(s)),[],['BA'],[]),
          (Rule('unpaid A',lambda s:0 if s[0]=='A' else 2,advance),[1],[],[]),
          (Rule('early B',lambda s:1,advance),[2],[],[]),
          (Rule('one coded tick',lambda s:1,lambda s:('A' if s[0]=='B' else '')+s[1:]),[],['BB'],[])]
    for i in range(3):
        rows.append((Rule(f'omit {i}',std,lambda s,i=i:wrong(advance(s),i)),[],[],[MOVES[i]]))
    for rule,receipt,pair,drop in rows:
        bad,absent,collisions,events=inspect(rule,MOVES)
        require((bad,absent,set(collisions))==(receipt,pair,set(drop)),rule.name,bad,absent,collisions)
        print(rule.name,"| failed receipts",bad,"missing pairs",absent,"collisions",collisions,"/",events)
    short=inspect(rows[-1][0],switches(3))
    require(not any(short[:3]),short)
    print("All same-cost replacements of width <=3 miss AAB <-> BB involution:",short[3])

if __name__=="__main__":
    first_probe_change()
    regimes()
