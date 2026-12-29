"""Second calculation of all 36 closed checks left at TIME by KernelAudit.
From a clean git checkout run python3 -B path/to/native_exact.py [output.csv].
No floating point. This is a mathematical cross-check, not a Lean proof.
"""
import csv, itertools as it, re, subprocess, sys, math
from fractions import Fraction as F
from pathlib import Path
import numpy as np
import sympy as S
base = Path(__file__).resolve().parent
src = Path("03_FORMALIZATION/D0")
sha = "1cc7a6992de75eafaacb1e1072604421b3f9aca2"
if not __debug__: raise ValueError("Assertions required")
assert subprocess.check_output(["git","rev-parse","HEAD"],text=True).strip()==sha
subprocess.run(["git","diff","--exit-code",sha,"--",str(src)],check=True)
cases=[r for r in csv.DictReader((base/"kernel.csv").open(encoding="utf-8-sig")) if r["status"]=="TIME"]
assert len(cases)==36
rows={}
def done(test,msg):
    r,=[r for r in cases if r["axiom"].split("._native")[0].split(".")[-1]==test]
    assert test not in rows
    rows[test] = dict(axiom=r["axiom"],status="EXACT_CROSSCHECK",test=msg,source=r["source"])
    print(test,msg)
def read(n):return (src/(n+".lean")).read_text()
def body(text,name):
    return text.split("def "+name+" ",1)[1].split(":=",1)[1].strip().split("\n\n",1)[0]
def q(t):
    return F(re.sub(r'\((-?\d+) : ℚ\)',r'\1',t.strip()).replace(" ",""))
def same(x,y):
    assert np.array_equal(x,y), (x,y)
def zmat(a,b):
    # Integral realification of complex matrices. Faithful representation.
    return np.block([[a,-b],[b,a]])
def algebra():
    brown = read('Algebra/SedenionBrownS3')
    def matrix(name,convert):
        block=body(brown,name)
        raw=re.findall(r'!\[([0-9tfraulse, \-]+)\]',block)
        a=np.array([[convert(t.strip()) for t in row.split(',')] for row in raw],dtype=object)
        assert a.shape==(16,16)
        return a
    idx=matrix('mulIndex',int)
    sign=matrix('mulNeg',{'true':-1,'false':1}.__getitem__)
    r=range(16)
    assert all(idx[i,j]==i^j for i,j in it.product(r,repeat=2))
    # 2*psi is integral in Z[sqrt 3]. epsilon is integral already.
    eps=lambda i: {i:(1 if i<8 else -1,0)}
    def psi(i):
        if i in (0,8):return {i:(2,0)}
        return {i:(-1,0),i^8:(0,-1 if i<8 else 1)}
    for fn,den in ((eps,1),(psi,2)):
        for i,j in it.product(r,repeat=2):
            out=np.zeros((16,2),dtype=object)
            for a,(p,t) in fn(i).items():
                for b,(u,v) in fn(j).items():
                    out[idx[a,b],0]+=sign[a,b]*(p*u+3*t*v)
                    out[idx[a,b],1]+=sign[a,b]*(p*v+t*u)
            for k in r:
                assert tuple(out[k])==tuple(den*sign[i,j]*c for c in fn(idx[i,j]).get(k,(0,0)))
        done(("epsilon" if den==1 else "psi")+"_basis_multiplicative", "256 products, 16 coordinates in Q(sqrt(3))")
    I=np.eye(16,dtype=object)
    L=[I[:,list(idx[i])]*sign[i] for i in range(1,9)]
    for i,j in it.product(range(8),repeat=2):
        same(L[i]@L[j]+L[j]@L[i],(-2*(i==j))*I)
    done("clifford8_relations","64 anticommutators 16x16")
    for m in range(1,256):
        P=I
        for j in range(8):
            if (m>>j)&1:P=P@L[j]
        assert np.trace(P)==0
    done("clifford_monomial_tr_zero","255 nonempty products")
    A,D=[[zmat(s*L[i],L[i+4]) for i in range(4)] for s in (-1,1)]
    I2=np.eye(32,dtype=object)
    for u,v,s,label in ((A,A,0,'aa'),(A,D,4,'a_adag'),(D,D,0,'adag_adag')):
        for i,j in it.product(range(4),repeat=2):
            same(u[i]@v[j]+v[j]@u[i],(s*(i==j))*I2)
        done("witt_car_"+label,"16 anticommutators 16x16 over Z[i]")
    P=I2
    for i in range(4):P=P@A[i]@D[i]
    assert P[0,0]==64
    same(P@P,256*P)
    done('vac_proj0_nonzero','P00=64, P^2=256P')
    B=D[1]@A[2]
    H=D[2]@A[2]-D[1]@A[1]
    assert np.any(B!=0)
    same(H@B-B@H,-8*B)
    done('clifford_single_gauge_sector_owner','[T3,B]=-8B, B nonzero')
def determinants():
    text=read('Claims/IcosianE8GramFinite')
    for name,n,label in [('a8Chain',9,'a8_chain_not_unimodular'),('e8Gram',1,'e8_gram_unimodular')]:
        mat=S.Matrix([[int(x) for x in row.split(',')] for row in body(text,name).split('!![')[1].split(']')[0].split(';')])
        assert mat.shape==(8,8) and mat.det()==n
        done(label,'det='+str(n))
    text=read('Geometry/A4DStarTranslationCartanHodgeNoGo')
    mat=S.Matrix([[q(t) for t in row.split(',')] for row in re.findall(r'!\[([^\[\]]+)\]',body(text,'firstCartanHodgeAugmentedMinor'))])
    assert mat.shape==(7,7) and mat.det()!=0
    done('firstCartanHodge_augmented_minor_det_ne_zero','det='+str(mat.det()))
def fock():
    I=np.eye(16,dtype=object)
    P=np.diag([(-1)**i.bit_count() for i in range(16)]).astype(object)
    A=[0*I for _ in range(4)]
    for i,x in it.product(range(4),range(16)):
        bit=1<<i
        if x&bit:A[i][x-bit,x]=(-1)**(x&(bit-1)).bit_count()
    E={}
    for i,j in it.product(range(4),repeat=2):
        E[i,j]=A[i].T@A[j]
        same(A[i]@A[j].T+A[j].T@A[i],(i==j)*I)
        X=P@(A[i]-A[i].T)
        Y=A[j]+A[j].T
        same(X@Y,Y@X)
    done("car_mixed_anticommutator_int","16 CAR identities on 16 Fock states")
    done("dressedSkew_commutes_majorana","16 commutators on 16 Fock states")
    for s,r,t,u in it.product(range(4),repeat=4):
        same(E[s,r]@E[t,u]-E[t,u]@E[s,r],(r==t)*E[s,u]-(u==s)*E[t,r])
    done("carEnd_lie_int","256 Lie brackets on 16 Fock states")
def graph():
    n=33
    z=np.repeat([0,1,2],[9,11,13])
    Adj=np.not_equal.outer(z,z).astype(np.int64)
    d=Adj.sum(axis=1)
    same(d,np.repeat([24,22,20],[9,11,13]))
    Lap=np.diag(d)-Adj
    # All operations integral, all entries < 2e6 before products and
    # sums have length <= 1287. Bounds fit in 64 bits.
    cnt=0
    for a,b in it.product(range(n),repeat=2):
        if z[a]!=z[b]:continue
        pi=list(range(n))
        pi[a],pi[b]=pi[b],pi[a]
        for op in (Adj,Lap):same(op[np.ix_(pi,pi)],op)
        cnt+=1
    for name in ('adj31','lap'):done(name+'_equivariant',str(cnt)+' ordered within-zone swaps, all 1089 entries')
    # F=13 PiF and Q=1287 times the block mean.
    F0=13*np.eye(n,dtype=np.int64)
    F0[:20,:20]=0
    F0[20:,20:]-=1
    Q=(1-Adj)*(1287//(n-d))[:,None]
    for a,b,name in ((F0,Q,'PiF_mul_Q_eq_zero'),(Q,F0,'Q_mul_PiF_eq_zero'),(Lap,F0,'Lq_mul_PiF_entry'),(F0,F0,'PiF_mul_self_entry')):
        same(a@b,(0 if 'zero' in name else 20 if a is Lap else 13)*F0)
        done(name,"all 1089 entries, integer numerators")
    from collections import Counter
    boundary=Counter()
    for a,b,c in it.product(range(9),range(9,20),range(20,33)):
        boundary[b,c]+=1
        boundary[a,c]-=1
        boundary[a,b]+=1
    assert len(boundary)==359
    for a,b in zip(*np.where(np.triu(Adj))):
        assert boundary[a,b]=={(0,1):13,(0,2):-11,(1,2):9}[z[a],z[b]]
    done('sceneBoundary2_mulVec_one','1287 triangle boundaries on 359 oriented edges')
    g=math.lcm(20,22,24)
    T=(g//d)[:,None]*Adj
    same(d@T,g*d)
    done("fullStationaryWeight_stationary","degree row fixed, denominator "+str(g))
    same(T.sum(axis=1),np.full(n,g))
    done("fullTransport_row_stochastic","33 sums, nonnegative entries")
    assert np.all(T>=0)
    same(d[:,None]*T,(d[:,None]*T).T)
    done("edge_reversal_detailed_balance","all 1089 vertex pairs")
    s,t=np.where(Adj)
    I=np.eye(n,dtype=np.int64)
    assert len(t)==718
    Js,Jt=I[s],I[t]
    C=(g//d)[:,None]*Jt.T
    same(C@Jt,g*I)
    done("endpoint_average_left_inverse","C1*Jt=I on 718 histories")
    same(C@Js,T)
    done("one_step_history_forgetting_eq_fullTransport","C1*Js=T on 718 histories")

def regular():
    s=read("Claims/Q8DedekindMinimality").split("def Q8 : FinGrp 8 where")[1].split('e := 0')[0]
    T=np.array([[int(v) for v in row.split(',')] for row in re.findall(r'!\[([\d, ]+)\]',s)])
    assert T.shape==(8,8)
    E=np.eye(8,dtype=object)
    mat=[E[:,t] for t in T]
    for a,b in it.product(range(8),repeat=2):
        same(mat[T[a,b]],mat[a]@mat[b])
    done("regular_multiplicative","64 products of 8x8 Q8 matrices")
def entries(text,name,dim):
    lst=body(text,name).splitlines()
    assert lst[0].startswith("fun ") or lst[0].startswith("match ")
    fields=[v.strip() for v in lst if v.strip().startswith('|')]
    assert fields[-1]=='| '+', '.join(['_']*dim)+' => 0'
    seen=set()
    for v in fields[:-1]:
        idx,val=v[2:].split(' => ')
        ij=tuple(map(int,idx.split(', ')))
        assert len(ij)==dim and ij not in seen
        seen.add(ij)
        yield ij,val
def cokernel():
    text=read("Gravity/A4DQ0PhysicalCokernel")
    def qi(name,n,m):
        reA,imA=S.zeros(n,m),S.zeros(n,m)
        for ij,val in entries(text,name,2):
            p=re.fullmatch(r'qi \((.+)\) \((.+)\)',re.sub(r'\((-?\d+) : ℚ\)',r'\1',val))
            assert p, val
            reA[ij],imA[ij]=map(q,p.groups())
        return reA,imA
    def get(name):
        d=dict(entries(text,name,1))
        v=[int(d[(i,)]) for i in range(23)]
        assert len(set(v))==23
        return v
    def product(x,y):
        a,b=x;c,d=y
        return a*c-b*d,a*d+b*c
    for s in ("5","7"):
        p=qi("p"+s,24,34)
        inv=qi("binv"+s,23,23)
        rec=qi("reconstruct"+s,24,23)
        ir,ic=get("rows"+s),get("cols"+s)
        sel=tuple(x.extract(ir,range(34)) for x in p)
        block=tuple(x.extract(ir,ic) for x in p)
        ident=S.eye(23),S.zeros(23)
        assert product(block,inv)==ident
        done("block"+s+"_mul_inv","23x23 right inverse over Q[i]")
        assert product(inv,block)==ident
        done("inv_mul_block"+s,"23x23 left inverse over Q[i]")
        assert product(rec,sel)==p
        done("reconstruct_rows"+s,"24x34 reconstruction over Q[i]")
def schur():
    text=read("Gravity/A4DSchurEinsteinDirectIdentification")
    a,b=S.zeros(24),S.zeros(24)
    C=[S.zeros(24,10) for _ in range(4)]
    for x,name in [(a,'a0'),(b,'a0Inv')]:
        for ij,val in entries(text,name,2):x[ij]=q(val)
    for (i,j,r),val in entries(text,'cCoeff',3):C[r][i,j]=q(val)
    assert a*b==b*a==S.eye(24)
    k=S.Matrix(S.symbols('k0:4'))
    pairs=list(it.combinations_with_replacement(range(4),2))
    triples=list(it.combinations_with_replacement(range(4),3))
    for name,x in [('symPair',pairs),('symTriple',triples)]:
        vals=re.findall(r'\| (\d+) => \(([\d, ]+)\)',body(text,name))
        assert [(int(i),tuple(map(int,t.split(',')))) for i,t in vals]==list(enumerate(x))
    # Independent polynomial construction using contractions. k has lower indices.
    eta=S.diag(1,-1,-1,-1)
    k2=(k.T*eta*k)[0]
    up=eta*k
    R=sum((k[i]*C[i] for i in range(4)),S.zeros(24,10))
    sch=-R.T*b*R
    errors=0; sign_ctrl=0; nofactor=0; lower=0
    for j,(x,y) in enumerate(pairs):
        h=S.zeros(4)
        h[x,y]=h[y,x]=1
        v=h*up
        tr=(eta*h).trace()
        e=(k*v.T+v*k.T-k2*h-k*k.T*tr-eta*((up.T*v)[0]-k2*tr))/2
        raised=eta*e*eta
        for i,(u,w) in enumerate(pairs):
            z=1 if u==w else 2
            diff=S.Poly(sch[i,j]+z*raised[u,w]/2,*k)
            assert diff.is_zero, (i,j,diff)
            if (i,j)==(1,1):
                lower=S.expand(sch[i,j]+z*e[u,w]/2).coeff(k[2],2)
                nofactor=S.expand(sch[i,j]+raised[u,w]/2).coeff(k[2],2)
            if (i,j)==(0,4):
                sign_ctrl=S.expand(-sch[i,j]+z*raised[u,w]/2).coeff(k[2],2)
        for cubic in k.T*raised:
            assert S.Poly(cubic,*k).is_zero
    assert sign_ctrl and lower and nofactor
    done("schurCoeff_eq_neg_half_einstein","1000 quadratic coefficients, three controls "+str((lower,nofactor,sign_ctrl)))
    done("bianchiCoeff_zero","800 cubic coefficients via k^T G^up")
if __name__=="__main__":
    algebra()
    determinants()
    graph()
    fock()
    regular()
    cokernel()
    schur()
    assert len(rows)==len(cases)
    index={r["axiom"]:r for r in rows.values()}
    dest=Path(sys.argv[1]) if len(sys.argv)>1 else base/"native-exact.csv"
    with dest.open('w',encoding='utf-8-sig',newline='') as f:
        w=csv.DictWriter(f,fieldnames=['axiom','status','test','source'])
        w.writeheader()
        w.writerows(index[r["axiom"]] for r in cases)
    print("Exact cross-checks:",len(rows))
