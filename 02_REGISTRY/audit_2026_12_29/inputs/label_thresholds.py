"""Independent check of the information needed by a one-shot noisy record.
No third-party modules, no D0 imports. All widths are divided by r^h, r=(sqrt(5)-1)/2.
Input letters have cost 1 and 2. Code words have no consecutive 1. h is fixed.
"""
if not __debug__:
    raise SystemExit("Run without -O or PYTHONOPTIMIZE")
import itertools,csv
from pathlib import Path
def sub(u,v):return (u[0]-v[0],u[1]-v[1])
def sign(u):
    a,b=u
    # 2*(a + b*r) = (2*a - b) + b*sqrt(5)
    d=2*a-b
    if d>=0 and b>=0:return int(d!=0 or b!=0)
    if d<=0 and b<=0:return -1
    return (1 if d>0 else -1)*(1 if d*d>5*b*b else -1)
def compare(a,b):return sign(sub(a,b))
Z=(0,0)
def limits(h):
    # Lexicographic golden words, no recurrence for their number used here.
    edges=[Z]
    for w in itertools.product((0,1),repeat=h):
        if any(x and y for x,y in zip(w,w[1:])):continue
        a,b=edges[-1]
        # A final 1 forces one extra zero. All other prefixes are complete.
        edges.append((a,b+1) if w and w[-1] else (a+1,b))
    x,y=edges[-1]
    for _ in range(h):x,y=y,x-y
    assert (x,y)==(1,0)
    return edges
def possible(E,T,closed):
    # Max overlap at an expanded left edge. In the open case, use an
    # infinitesimal displacement to its right (supremum from below).
    i=0;peak=0
    for j in range(len(E)-1):
        while i<j and compare(sub(E[j],E[i+1]),T)>=int(closed): i+=1
        peak=max(peak,j-i+1)
    return peak
def threshold(E,K):
    # Minimum total width of K-1 internal cells strictly between an outer pair.
    candidate=None
    for start in range(1,len(E)-K):
        w=sub(E[start+K-1],E[start])
        if candidate is None or compare(w,candidate)<0:candidate=w
    return candidate
results=[]
for h in range(13):
    E=limits(h);n=len(E)-1
    assert possible(E,E[-1],True)==n
    if n==1:assert h==0
    prev=None
    for K in range(1,n):
        T=threshold(E,K)
        assert T is not None
        if K==1:assert T==Z
        else:
            assert compare(T,prev)>0 and possible(E,T,False)==K
        assert possible(E,T,True)==K+1
        if K==2:assert h>=2 and T==(0,1)
        prev=T
        results.append(dict(h=h,leaves=n,labels=K,a=T[0],b=T[1],overlap_at_threshold=K+1))
with (Path(__file__).resolve().parent/'label-thresholds.csv').open('w',encoding='utf-8-sig',newline='') as f:
    w=csv.DictWriter(f,fieldnames=list(results[0]));w.writeheader();w.writerows(results)
print('h=0..12. Verified',len(results),'finite thresholds. In units of r^h, 2*epsilon must be strictly less than a+b*r.')
for h in (2,3,4,8,12):
    print('h',h,[(t['labels'],t['a'],t['b']) for t in results if t['h']==h and t['labels']<=6])
