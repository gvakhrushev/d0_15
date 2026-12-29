"""Direct finite checks of operator conventions, limits, modes. Standard library only."""
import math,json
from collections import Counter
from itertools import product
from fractions import Fraction as F
if not __debug__:raise RuntimeError("No -O")

# Four binary site coordinates and independent four-bit occupancies at L=2.
# At this level U^{-1}=U. Thus d+d* uses 2(U-I) both on creation and on removal.
def one(x,form,convention):
    for j in range(4):
        bit=1<<j
        sign=(-1)**((form&(bit-1)).bit_count())
        if convention=='Hodge':
            yield (x^bit,form^bit),2*sign
            yield (x,form^bit),-2*sign
        else:
            yield (x^bit,form^bit),sign
def square(state,convention):
    row=Counter()
    for target,v in one(*state,convention):
        for final,w in one(*target,convention):row[final]+=v*w
    return {k:v for k,v in row.items() if v!=0}
states=list(product(range(16),repeat=2))
for s in states:
    x,f=s
    row=square(s,'Hodge')
    assert row=={s:32,**{(x^(1<<j),f):-8 for j in range(4)}}
    assert square(s,'Hopping')=={s:4}
    # Check the integer Walsh eigenbasis on every site and every occupancy.
    for k in range(16):
        def chi(y):return (-1)**((y&k).bit_count())
        assert sum(a*chi(y) for (y,g),a in row.items() if g==f)==16*k.bit_count()*chi(x)
out=dict(squares_checked=len(states)*2,hodge_square=Counter(16*v.bit_count() for v,f in states),
         hopping_square={4:256})
# Fixed samples, diffusive scaling, and the two extreme scalings.
def scaled(L,u):
    return u**2*math.fsum(math.exp(-4*L*L*u*math.sin(math.pi*k/L)**2) for k in range(L))**4
asymptote=1/(16*math.pi**2)
tests={}
for L in [8,16,32,64,128,256,512,1024,2048]:
    tests[L]={name:scaled(L,u) for name,u in (
        ('L^-3',L**-3),('0.01 L^-2',.01/L**2),('L^-2',L**-2),('L^-1',1/L))}
    assert tests[L]['L^-3']<=1/L**2
def integral(c):
    # series for I_0(2c), c<=1
    return (math.sqrt(c)*math.exp(-2*c)*sum(c**(2*j)/math.factorial(j)**2 for j in range(32)))**4
for c,name in ((.01,'0.01 L^-2'),(1,'L^-2')):
    assert abs(tests[2048][name]-integral(c))<1e-14
assert abs(tests[2048]['L^-1']-asymptote)<1e-6
out['limits']=dict(fixed_L_endpoint=0,iterated_thermal=asymptote,
                   at_c_one=integral(1),at_c_0_01=integral(.01),data=tests)

# Integer Laplacian of K(9,11,13), exact independent eigenbasis via differences.
parts=(9,11,13); colors=[i for i,n in enumerate(parts) for _ in range(n)]
sites=range(len(colors))
def lap(v):return [sum(v[i]-v[j] for j in sites if colors[i]!=colors[j]) for i in sites]
vectors=[(0,[1]*33)]
for g,n in enumerate(parts):
    for u in range(1,n):
        a=sum(parts[:g])
        vectors.append((33-n,[int(i==a)-int(i==a+u) for i in sites]))
for i in (1,2):vectors.append((33,[parts[i]*int(c==0)-parts[0]*int(c==i) for c in colors]))
for k,v in vectors:
    assert lap(v)==[k*x for x in v]
    if k==20:assert all(sum(v[j] for j in sites if colors[j]==i)==0 for i in range(3))
assert len(vectors)==33 and sum(k for k,v in vectors)==718
spectrum=Counter(k for k,v in vectors)
assert spectrum=={0:1,20:12,22:10,24:8,33:2}
def proxy(k):
    p=sum(F(m,k*k+x) for x,m in spectrum.items())
    t=-2*k*k*sum(F(m,(k*k+x)**2) for x,m in spectrum.items())/p
    return [str(p),str(t)]
assert proxy(1)==['163196/68425','-29795504237/33500058900']
assert proxy(2)==['19857/13468','-119488232/200575557']
out['K']=dict(spectrum=spectrum,proxy_1=proxy(1),proxy_2=proxy(2),
              full_E0=str(F(718,33)),positive_E0=str(F(718,32)),degree_means_on_fiedler_zero=True)
print(json.dumps(out,indent=2))
