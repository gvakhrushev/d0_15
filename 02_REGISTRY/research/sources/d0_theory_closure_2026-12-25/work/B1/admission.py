"""One aggregate yes/no result per setting. See ADMISSION_RU.md.
The finite readout is compared to issued_differences for both signs of all rows.
"""
import contextlib
from decimal import Decimal as D
from fractions import Fraction as Q
from functools import lru_cache
import io
from itertools import permutations, product
from math import isqrt
from pathlib import Path
import sys

from calibration import (derivative, eta, generators, inverse, multiply, pairs,
                         tensor, vec)
from readout import coordinate, literal, mixed


def dot(x,y):
    return sum(a*b for a,b in zip(x,y))


def basis(i,d):
    return [int(j==i) for j in range(d)]


def ct(x):
    return [dot(v,x) for v in zip(*C)]


C=[[eta[k]*(int(t==4*a+j and i==k)-int(t==4*a+i and j==k))
    for t in range(8)] for a in (0,1) for i,j,k in tensor]
A=[[derivative(vec((j,)),i) for j in range(48)] for i in range(48)]
inv=inverse(A)


def sign_class(z):
    # The characters of diag(1,b,c,bc), b,c = ±1.
    i,j,k=tensor[z%24]
    return i^j^k


def outer_indices():
    # A boost and a spatial pair. Under signed spatial permutations, k is
    # time, spatial inside the pair, or spatial outside it.
    return [24*a+tensor.index(p+(k,)) for a in (0,1)
            for p in ((0,1),(1,2)) for k in (0,1,3)]


def inner_vectors():
    # 12 orthogonal columns with entries ±1. Reuse columns in different
    # character spaces, whose outputs can never contribute to the same row.
    residues={(i*i)%11 for i in range(1,11)}
    H=[[1 if not i or not j or ((i-j)%11 in residues) else -1
        for j in range(12)] for i in range(12)]
    assert all(dot(u,v)==12*(i==j) for i,u in enumerate(H) for j,v in enumerate(H))
    group=[[i for i in range(48) if sign_class(i)==v] for v in range(4)]
    assert all(len(g)==12 for g in group)
    pos=[group[sign_class(i)].index(i) for i in range(48)]
    X=[[row[j] for j in pos] for row in H]
    for g in group:
        for i,j in product(g,repeat=2):
            assert sum(x[i]*x[j] for x in X)==12*(i==j)
    return X


def anchors():
    x=[Q(0)]*48
    for a in (0,1):
        x[24*a+tensor.index((0,1,1))]=Q(1+a,4)
    return x


def structural():
    # R = B + Cv. Check the full mixed and vv blocks by polarization.
    for i in range(8):
        test=tuple([-v for v in (row[i] for row in C)]+basis(i,8)+[0]*8)
        assert not any(derivative(test,j) for j in range(48))
        assert [derivative(test,j+48) for j in range(8)]==[
            3*eta[i%4]*(i==j) for j in range(8)]
        assert [derivative(test,j+56) for j in range(8)]==[
            3*eta[i%4]*(i==j) for j in range(8)]
    covered=set()
    for t in outer_indices():
        a,r=divmod(t,24)
        i,j,k=tensor[r]
        for p in permutations((1,2,3)):
            v=(0,)+p
            u=tuple(sorted((v[i],v[j])))+(v[k],)
            covered.add(24*a+tensor.index(u))
    assert covered==set(range(48))
    inner_vectors()
    # Nonzero coordinates under each infinitesimal generator on dual B.
    adj=[]
    for r in range(48):
        sets=[{i for i in range(48) if r in g[i]} for g in generators]
        adj.append(sets)
        i,j,k=tensor[r%24]
        for pair,locations in zip(pairs,sets):
            assert len(locations)==int(len({i,j}&set(pair))==1)+int(k in pair)
            assert len({tensor[t%24][-1] for t in locations})==len(locations)
        counts=[sum(len(v) for p,v in zip(pairs,sets) if u in p) for u in range(4)]
        assert counts==[3+2*(u==k) for u in range(4)]
    # Once k is fixed, the two mixed tests force both signed anchors.
    x=anchors()
    roots=[i for i,v in enumerate(x) if v]
    targets=[i for i in range(48) if tensor[i%24][-1]==1]
    allowed=[]
    for i,j in permutations(targets,2):
        for a,b in product((-1,1),repeat=2):
            y=[0]*48
            y[i],y[j]=Q(a,4),Q(b,2)
            if ct(y)==ct(x):
                allowed.append((i,j,a,b))
    assert allowed==[(*roots,1,1)]
    fixed=set(roots)
    while True:
        new=fixed.union(*(v for i in fixed for v in adj[i]))
        if new==fixed:
            break
        fixed=new
    assert len(fixed)==48
    print('12 orthogonal tests in each of 4 blocks, 12 outer orbits cover',len(covered))
    print('two edge tests, allowed anchor images',allowed,'forced coordinates',len(fixed))


def controls(n):
    root=isqrt(isqrt(n))
    assert root**4==n
    d=Q(1,root)
    X0,Y0=[0]*48,[0]*8
    for sign in (-1,1):
        yield 'unit',X0,[1+sign*d]+[0]*7,sign<0
    for x in inner_vectors():
        yield 'inner',[(1-d)*a for a in x],Y0,True
    for i in outer_indices():
        yield 'outer',[(1+d)*a for a in basis(i,48)],Y0,False
    for sign in (-1,1):
        yield 'mixed',anchors(),[sign*(1-d/n)]*8,True


def constant(n,X,Y):
    rho=Q(9,8*isqrt(n))
    v=[rho*eta[i%4]*(4*y-z/n)/3 for i,(y,z) in enumerate(zip(Y,ct(X)))]
    R=[rho*u/n for u in multiply(inv,X)]
    B=[u-a for u,a in zip(R,multiply(C,v))]
    row=[0]*74
    row[0]=row[5]=row[10]=row[15]=1
    row[64]=row[65]=1
    for j,t in enumerate(B):
        _,i,_,k=coordinate(j)
        row[16+j]=-eta[i]*eta[k]*t/n
    for j,u in enumerate(v):
        row[66+j]=-4*u
    out=tuple(round(n**6*a) for a in row)
    return lambda x:out


def weak_wave(n,a):
    # ell, not log(ell), is specified by this rational formula.
    rho=Q(9,8*isqrt(n))
    L=2**((n.bit_length()-1)//16)
    @lru_cache(None)
    def read(x):
        row=[0]*74
        row[0]=row[5]=row[10]=row[15]=1
        row[64]=row[65]=1
        t=Q(x[0],2*n)
        row[64+a]+=rho*(t/2+L*t*t/(4*(1+(L*t)**2)))
        return tuple(round(n**6*z) for z in row)
    return read


def run(n,ref):
    rho=Q(9,8*isqrt(n))
    counts={}
    errs=[Q(0),Q(0)]
    margins=[]
    def test(name,read,yes):
        raw=literal(n,read,ref)
        peak=max(map(abs,raw.values()))/rho
        assert (peak<=1)==yes,(n,name,float(peak),yes)
        counts[name]=counts.get(name,0)+1
        return raw,peak
    _,hx=test('HX10',mixed(n,rate=1/(2*D(n)**D('0.125'))),True)
    for a in (0,1):
        _,wave=test('wave',weak_wave(n,a),True)
    for name,x,y,yes in controls(n):
        raw,peak=test(name,constant(n,x,y),yes)
        for sign in (-1,1):
            for i,val in enumerate(x):
                _,j,_,k=coordinate(i)
                errs[0]=max(errs[0],abs(raw[16+i,sign]-eta[j]*eta[k]*rho*val))
            for i,val in enumerate(y):
                errs[1]=max(errs[1],abs(raw[66+i,sign]-rho*val))
        if name=='mixed':
            margins.append((1-peak)*n*isqrt(isqrt(n)))
    assert len(margins)==2 and min(margins)>Q(1,2)
    assert sum(counts.values())==31
    print('n=%d 31 settings, HX10 and scalar peak/threshold %.6g %.6g'%(
          n,float(hx),float(wave)))
    print('  %s, largest absolute K and y errors %.6g %.6g, mixed margin ratio %.9g'%(
          counts,float(errs[0]),float(errs[1]),float(min(margins))))


if __name__=='__main__':
    structural()
    here=Path(__file__).resolve().parents[3]
    sys.path.insert(0,str(here/'d0_gr_2026-11-18/followups/2026-12-18'))
    import check_gr_execution as c
    with contextlib.redirect_stdout(io.StringIO()):
        checker=c,c.literal_retention()
    for level in (256,4096,65536):
        run(level,checker)
