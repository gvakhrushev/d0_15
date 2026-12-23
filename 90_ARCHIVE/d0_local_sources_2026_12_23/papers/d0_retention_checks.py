#!/usr/bin/env python3
"""D0. Полная запись и ранняя различимость. Python 3.10+ и NumPy.
Без параметров выполняется также расчёт 4 сеток. --logic для короткой проверки.
Формулы решётки из d0_certificate_checks.py по Ск21–23,35–40,43х, ревизия 364fb78.
Код проверяет конечные утверждения. Он не реализует полную модель часов.
"""
from fractions import Fraction as F
from math import isqrt
from functools import lru_cache
from itertools import product, permutations, combinations
import argparse
import numpy as np


D = range(4)
ID = np.eye(4, dtype=object)
ETA = np.diag(np.array([1,-1,-1,-1],dtype=object))
O = (0,0,0,0)
BASIS = list(combinations(D,2))


def need(ok, what):
    if not ok:
        raise ArithmeticError(what)


def adjdet(a):
    # Faddeev–LeVerrier, integer matrices of size 4 only.
    b = ID
    for k in (1,2,3):
        q = a @ b
        b = q - (q.trace()//k)*ID
    adj = -b
    det = (a[0,:] @ adj[:,0])
    need(det > 0 and np.array_equal(a @ adj, det*ID), 'adjugate or domain')
    return adj, det


def offset(point, r, sign):
    v = list(point)
    v[r] += sign
    return tuple(v)



def data(kind, point, n):
    x=np.array([F(v)/n for v in point],dtype=object)
    connection=np.full((4,4,4),F(0),dtype=object)
    aux=np.full((2,4),F(0),dtype=object)
    need(kind=='branch','branch only')
    # T_proper=(1+x0/4)^4.  e=r^3 I, ell=r^-2.
    r=1+x[0]/4
    rho=r**3
    ell=[r**(-2)]*2
    grad=[F(3,4)/r]+[F(0)]*3
    aux[:,0]= -2/r**4
    need(rho>0 and min(ell)>0,'chart')
    for r,i,j in product(D,repeat=3):
        connection[r,i,j]=int(i==r)*grad[j]-ETA[r,j]*ETA[i,i]*grad[i]
    return ID*rho,ell,aux,connection


def prepared(kind,n):
    M=n**6
    def quant(v):
        need(isinstance(v,(int,F)), 'nonrational input')
        q=int((v*M+F(1,2))//1)
        need(abs(q) < 8*M-1,'raw window')
        return q

    @lru_cache(None)
    def node(x):
        e,ell,y,_ = data(kind,x,n)
        return tuple(quant(v) for v in [*e.flat,*ell,*y.flat])

    @lru_cache(None)
    def edge(x,r,a):
        mid = list(x)
        mid[r] += F(1,2)
        e,_,y,omega = data(kind,mid,n)
        er = e[:,r]
        corr = (np.outer(er,y[a])-np.outer(y[a],er)) @ ETA / 4
        K=(omega[r]+corr)/n
        need(np.array_equal(K.T @ ETA,-ETA @ K),'Lorentz algebra')
        return tuple(quant(K[i,j]) for i,j in BASIS)

    return node,edge


def stencil(kind,n):
    M,T=n**6,n**12*isqrt(n)
    need(T*T==n**25,'T must be exact')
    node,edge=prepared(kind,n)

    @lru_cache(None)
    def info(values,a):
        E=np.array(values[:16],dtype=object).reshape(4,4)
        Y=np.array(values[18+4*a:22+4*a],dtype=object)
        adj,det=adjdet(E)
        Z=np.vstack((M*ETA,Y)) @ adj.T
        return E,values[16+a],adj,det,Z

    @lru_cache(None)
    def transfer(start,end,k,r,s,a):
        E,ell,*_=info(start,a)
        F,f,*_=info(end,a)
        K=np.zeros((4,4),dtype=object)
        for (i,j),v in zip(BASIS,k):
            K[i,j]=v
            K[j,i]=-ETA[i,i]*ETA[j,j]*v
        adj,det=adjdet((2*M)*ID-s*K)
        B=f*(adj @ ((2*M)*ID+s*K))
        den=ell*det
        G=np.zeros((5,5),dtype=object)
        G[:4,:4]=(2*M*n)*B
        G[:4,4]=s*(den*E[:,r]+B @ F[:,r])
        G[4,4]=2*M*n*den
        return G

    # Each loop is visited once for each ordered pair and sign choice.
    # Enumerate exactly those with origin at one of their four corners.
    by_input=[[] for _ in range(74)]
    loops=[]
    for a,(r,t),(s,u) in product(range(2),permutations(D,2),product((-1,1),repeat=2)):
        for p,q in product(range(2),repeat=2):
            x=offset(offset(O,r,-p*s),t,-q*u)
            here=x
            steps=[]
            touched=set(range(16))
            touched.add(16+a)
            if here==O:
                touched.update(range(18+4*a,22+4*a))
            for axis,sign in ((r,s),(t,u),(r,-s),(t,-u)):
                there=offset(here,axis,sign)
                low=here if sign>0 else there
                first=26+24*a+6*axis
                if low==O:
                    touched.update(range(first,first+6))
                steps.append((here,there,low,axis,sign,first))
                here=there
            need(here==x,'open square')
            for j in touched:
                by_input[j].append(len(loops))
            loops.append((a,r,t,s*u,x,steps))

    def local_term(index,j=-1,bump=0):
        a,r,t,orient,x,steps=loops[index]
        def vertex(v):
            values=node(v)
            if v==O and 0<=j<26:
                return values[:j]+(values[j]+bump,)+values[j+1:]
            return values
        H=None
        for start,end,low,axis,sign,first in steps:
            k=edge(low,axis,a)
            if low==O and first<=j<first+6:
                m=j-first
                k=k[:m]+(k[m]+bump,)+k[m+1:]
            G=transfer(vertex(start),vertex(end),k,axis,sign,a)
            H=G if H is None else H @ G
        _,_,adj,det,Z=info(vertex(x),a)
        den=H[4,4]*det
        def term(i,k):
            raw=H[:4,:] @ Z[:,k]
            rounded=(2*T*raw+den)//(2*den)
            need(all(abs(v)<8*T for v in rounded),'threshold window')
            return adj[i,:] @ rounded
        return orient*(term(r,t)-term(t,r))

    center=[local_term(i) for i in range(len(loops))]
    need(len(loops)==384 and all(by_input),'incomplete support')
    diff=[]
    for j in range(74):
        row=[]
        for sign in (-1,1):
            delta=sum(local_term(i,j,sign)-center[i] for i in by_input[j])
            row.append(int(delta)*sign)
        diff.append(row)
    # W = h^2/32 times the sum over integer terms divided by M^3 T.
    # Divide a signed difference by h^4 / M to get a density.
    denom=32*M*M*T
    vals=[[F(v*n*n,denom) for v in row] for row in diff]
    price = sum(v for v,loop in zip(center,loops) if loop[4]==O)
    norm = 32*M**3*T
    dens = F(int(price)*n*n,norm)

    return np.array(vals,dtype=object),dens


def table_word(tables, s):
    # Ordered control tuple (bit 0, bit 1). 10 is plus, 01 minus.
    return tables[(0,1,2,0)[s]]


def gate(tables, state, theta=0):
    x,b,s,z=state
    t=table_word(tables,s)[x]
    return x,b^t^1,s,z^theta^s


def lost(a,b):
    # Number of ORDERED pairs. n11 is the intersection of yes sets.
    n=len(a)
    k,j=sum(a),sum(b)
    t=sum(x*y for x,y in zip(a,b))
    return 2*(t*(j-t)+(k-t)*(n-k-j+t))


def universal():
    # Exhaust every ordered triple on 1..4 labels, including degenerate cases.
    trials=entries=0
    for n in range(1,5):
        inputs=set(product(range(n),range(2),range(4),range(4)))
        words=list(product((0,1),repeat=n))
        for tables in product(words,repeat=3):
            trials+=1
            out=set()
            for state in inputs:
                x,b,s,z=state
                w=gate(tables,state)
                out.add(w)
                q=w[1]
                need(gate(tables,w)==state,'involution')
                need((w[3]==z)==(s==0),'version')
                t=table_word(tables,s)[x]
                need(q==(b==t),'Sc18')
                need(q^t^tables[0][x]==int(b==tables[0][x]),'old readout')
                entries+=1
            need(out==inputs,'full occupancy')
            for w in tables[1:]:
                direct=sum(tables[0][i]!=tables[0][j] and w[i]==w[j]
                           for i,j in product(range(n),repeat=2))
                need(direct==lost(tables[0],w),'count')
    print('All binary triples, n=1..4:',trials,'state checks:',entries)
    n=16
    tabs=tuple(tuple(int(i<a) for i in range(n)) for a in (8,10,6))
    for theta,b in product(range(4),range(2)):
        for s in range(4):
            q=[gate(tabs,(x,b,s,0),theta)[1] for x in range(n)]
            orig=[int(b==tabs[0][x]) for x in range(n)]
            need(lost(orig,q)==(32 if s in (1,2) else 0),'16-place reference')
            # No extra stored history is used in recovery.
            for x,z in product(range(n),range(4)):
                w=gate(tabs,(x,b,s,z),theta)
                need(gate(tabs,w,theta)==(x,b,s,z),'late check')
                need((w[3]==z)==(s==theta),'both signs version test')
    print('N=16: each polarity, m_plus=m_minus=32/256, m_11=0')


def components(q,views):
    # A positive bit of views[x] denotes an available later transcript.
    remaining=set(range(len(q)))
    result=[]
    while remaining:
        start=remaining.pop()
        block={start}
        queue=[start]
        while queue:
            i=queue.pop()
            close={j for j in remaining if q[i]==q[j] and (views[i]&views[j])}
            remaining-=close
            block|=close
            queue.extend(close)
        result.append(block)
    return result


def view_tests():
    # Independently solve the functional equations for a late decoder.
    cases=hits=0
    for n in range(1,5):
        words=list(product((0,1),repeat=n))
        for q in words:
            for views in product((1,2,3),repeat=n):
                blocks=components(q,views)
                worst=0
                for m in words:
                    cases+=1
                    decoder={}
                    valid=True
                    for i in range(n):
                        for h in range(2):
                            if views[i]&(1<<h):
                                if decoder.setdefault((q[i],h),m[i])!=m[i]:
                                    valid=False
                    agrees=all(len({m[i] for i in c})==1 for c in blocks)
                    need(valid==agrees,'component criterion')
                    if valid:
                        hits+=1
                        worst=max(worst,lost(m,q))
                bound=0
                for bit in (0,1):
                    sizes=[len(c) for c in blocks if q[next(iter(c))]==bit]
                    tot=sum(sizes)
                    sums={0}
                    for size in sizes:
                        sums|={x+size for x in sums}
                    bound+=max(2*x*(tot-x) for x in sums)
                need(worst==bound,'sharp bound')
    print('Late-view instances:',cases,'decodable:',hits)
    # One common answer without any single common transcript in either cell.
    q=(0,0,0,1,1,1)
    views=(1,3,2,1,3,2)
    need(len(components(q,views))==2,'connected path')
    need((views[0]&views[1]&views[2])==0,'no universal transcript')
    # A common accepting witness need not exist for a saturated permutation.
    for n in range(2,7):
        for perm in permutations(range(n)):
            availability=[1<<i for i in perm]
            need(len(components([0]*n,availability))==n,'unique matching')
    print('Chain test and matching tests through 6 names: OK')



def two_holders():
    # Up to two contacts. Candidate list Y and the two contact flags
    # are part of the second holder's view. M is requested from the view.
    checked=witnesses=0
    for n in range(5,8):
        for perm in permutations(range(n)):
            first=[perm[i] for i in range(n)]
            second=[perm[perm[i]] for i in range(n)]
            accepted=[]
            all_fail=[]
            for x in range(n):
                y=first[x]
                # When a match is compulsory, y already identifies x.
                need(perm.index(y)==x,'matched witness')
                accepted.append(1<<y)
                all_fail.append(((1<<n)-1)&~((1<<y)|(1<<second[x])))
            need(len(components([0]*n,accepted))==n,'matched address')
            # If old checks are owed for EVERY all-refusal input and only
            # y and the flags supplement Q, even distinct names overlap.
            need(all(a&b for a in all_fail for b in all_fail),'common failure')
            for y in range(n):
                exceptions=sum(not (mask & (1<<y)) for mask in all_fail)
                need(exceptions<=2,'one fixed second word, two contacts')
                witnesses+=1
            checked+=1
    print('Two consecutive contacts, all permutations for n=5..7:',checked)
    print('Fixed second words:',witnesses)
    # Strictly more than one half cannot be weakened to one half.
    views=[3,3,12,12]
    q=[0,0,0,0]
    m=[0,0,1,1]
    need(all(bin(v).count('1')==2 for v in views) and
         len(components(q,views))==2 and lost(m,q)==8,'half boundary')
    # Both lists consist of the same fully occupied 4-register words.
    n=16
    tabs=tuple(tuple(int(i<a) for i in range(n)) for a in (8,10,6))
    states=list(product(range(n),range(2),range(4),range(4)))
    hits=0
    for x in states:
        w=gate(tabs,x)
        v=gate(tabs,w)
        need(x==v,'reversal')
        for y in states:
            if y==w:
                need(gate(tabs,y)==x,'first accepted input')
                hits+=1
            if y==v:
                need(y==x,'second accepted input')
                hits+=1
    need(hits==2*len(states),'total legal matches')
    print('Both lists fully occupied:',len(states)**2,'pairs,',hits,'matches at two stages')


def fixed_witness():
    # For every exception set, try each pair of binary tables. On its
    # complement an old answer must be a function of Q. A comparison
    # with a fixed bit changes this condition by an invertible recoding.
    cases=valid=0
    for n in range(1,7):
        words=list(product((0,1),repeat=n))
        for exc in words:
            r=sum(exc)
            worst=0
            for q,m in product(words,repeat=2):
                cases+=1
                d={}
                if any(not exc[i] and d.setdefault(q[i],m[i])!=m[i] for i in range(n)):
                    continue
                valid+=1
                loss=lost(m,q)
                f=sum(min(sum(a==j and b==v for a,b in zip(q,m)) for v in (0,1))
                      for j in (0,1))
                need(f<=r and loss<=2*f*(n-f),'fixed witness bound')
                worst=max(worst,loss)
            t=min(r,n//2)
            need(worst==2*t*(n-t),'attained maximum')
    print('One-word bound, n=1..6:',cases,'admissible:',valid)

def arith(n, replay):
    # One multiplicity unit for q*D2. This only tests integrality and ratios.
    L=16*n**12*isqrt(n)
    ND=(n//8)**4
    G=576*L**3*ND
    N=L*G//2
    tau=F(18,isqrt(n))
    need(tau*L==288*n**12 and 2*N==L*G,'normalization')
    need(2<=N//(2*L)==G//4,'two contacts within allowance')
    need(tau*L*F(4,N)==F(1,4*n**42),'two contacts scaling')
    # Exact balanced synthetic tables, independent of the physical centre.
    unit=F(5,768*n**12)
    need((unit*N).denominator==1 and unit*L==F(5*isqrt(n),48),'balanced')
    def shifted(dm,dp,label):
        need(0<dm<F(1,2) and -F(1,2)<dp<0,'interior')
        for d in (dm,dp):
            a=N//2
            k=abs(d)*N
            need(k.denominator==1,'integer shift')
            need(2*a*k==abs(d)*N*N,'pair count')
        lower=min(dm,-dp)
        print('%s n=%d  L*min|delta|=%.12g   min|delta|=%.11g   N digits=%d' %
              (label,n,float(L*lower),float(lower),len(str(N))),flush=True)
    shifted(unit,-unit,'exact toy')
    if replay:
        q,_=stencil('branch',n)
        for j in [16,17]:
            minus,plus=q[j]
            need(max(abs(x+F(15,8)) for x in (minus,plus))<F(1,5000),'physical secants')
            # Only these offsets are taken from the physical calculation.
            # The balanced synthetic centre is not a parameter read from D0.
            dm=-minus/(tau*L)
            dp=plus/(tau*L)
            shifted(dm,dp,'Sc35 ell=%d'%(0 if j==16 else 15))
            need((min(dm,-dp)*L>1)==(n>=256),'conditional exclusion')


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--logic',action='store_true',help='omit lattice calculations')
    args=parser.parse_args()
    universal()
    view_tests()
    two_holders()
    fixed_witness()
    for n in (64,256,1024,4096):
        arith(n,not args.logic)
