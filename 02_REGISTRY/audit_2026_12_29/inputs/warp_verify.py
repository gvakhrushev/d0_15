"""Check a uniform relative lower bound for the #232 first-slow system.
Python standard library only. All identities are over the integers. Input:
the exact 136 x 99 polynomial array from warp_extract.py and the witness
from warp_dual.py. No assumptions on the unknown 98-vector as t varies.
"""
from pathlib import Path
import json,hashlib,sys
if not __debug__:raise SystemExit('Run without -O')
E=Path(__file__).resolve().parent
raw=(E/'warp-system.json').read_bytes()
assert hashlib.sha256(raw).hexdigest()=='a5e528dda36d52c045b0e8b4faa844c5fe1496e1af3292f381a5b1f2a2880163'
A=json.loads(raw)
assert A['dimensions']==[136,99] and A['entry_scale']=='50'
# Dense coefficient lists, lowest power first. D = 4 + 3t^2 > 0 for real t.
def product(p,q):
    z=[0]*(len(p)+len(q)-1)
    for i,c in enumerate(p):
        for j,d in enumerate(q):z[i+j]+=c*d
    return z
D=[4,0,3];D3=product(D,product(D,D))
B={}
for i,j,c in A['nonzero']:
    assert 0<=i<136 and 0<=j<99 and (i,j) not in B and len(c)<=9
    assert all(type(a)==int for a in c)
    # Reconstruct the unique quadratic quotient, then verify ALL coefficients.
    v=c+[0]*(9-len(c));a=v[0]//64;b=v[1]//64;d=(v[2]-144*a)//64
    assert product(D3,[a,b,d])==v
    B[i,j]=[a,b,d]
assert len(B)==2366
# B = 50 D [M | b]. Its source entries have uniform upper bounds
# 6 |t| for |t| <= 1 and 6 t^2 for |t| >= 1.
rhs={tuple(p) for (i,j),p in B.items() if j==98}
assert (0,0,-6) in rhs and (0,2,1) in rhs and (0,-2,1) in rhs
assert all(a==0 and abs(b)+abs(c)<=6 for a,b,c in rhs)
def dot(w):
    h=len(w[0]);assert len(w)==136 and all(len(p)==h for p in w)
    z=[[0]*(h+2) for _ in range(99)]
    for (i,j),p in B.items():
        for d,c in enumerate(product(w[i],p)):z[j][d]+=c
    return z
# The small-t witness is given directly, with zero-based row numbers.
r=[0,-1,1,1,-1,-2]
u=r*4+[-a for a in r]*4+[0]*48+[0]*12+[2,-2,0,2,-2,4,0,-4]+[0]*20
w=[[a] for a in u]
assert sum(map(abs,u))==64 and sum(a!=0 for a in u)==46
assert dot(w)==[[0,0,0]]*98+[[0,16,0]]
assert 6*64==24*16
# A degree-five row vector covers the entire large-t tail.
def unique(pairs):
    result=dict(pairs)
    assert len(result)==len(pairs), 'duplicate JSON key'
    return result
data=json.loads((Path(sys.argv[1]) if len(sys.argv)>1 else E/'warp-dual.json').read_text(),
                object_pairs_hook=unique)
v=[[0]*6 for i in range(136)]
for i,row in data['rows']:
    assert type(i)==int and 0<=i<136 and not any(v[i]) and len(row)==6 and any(row)
    assert all(type(a)==int for a in row)
    v[i]=row
k=data['scale'];assert type(k)==int and k>0
assert type(data['power'])==int and data['power']==7
assert dot(v)==[[0]*8]*98+[[0]*7+[k]]
S=sum(abs(a) for row in v for a in row)
assert S<34*k and 6*34==204
# Reject one changed source coefficient and one changed correction coefficient.
for j in (98,0):
    ij=(1,j)
    old=B.get(ij);B[ij]=list(old or [0,0,0]);B[ij][1]+=1
    z=dot(w)
    assert z[j][1]==(15 if j==98 else -1)
    if old is None:del B[ij]
    else:B[ij]=old
assert dot(w)==[[0,0,0]]*98+[[0,16,0]]
print('B = 50 D [M | b]. All 2366 nonzero entries factored; D = 4+3t^2.')
print('Small witness: 46 rows, norm 64, w B = (0,...,0,16t).')
print('Large witness: S =',S,'< 34 *',k,'; v B = (0,...,0,k t^7).')
print('All 98 unknowns cancel. Two one-coefficient negative controls detected.')
print('Relative lower bound 1/24 for 0<|t|<=1, 1/204 for |t|>=1. Compatible at t=0.')
