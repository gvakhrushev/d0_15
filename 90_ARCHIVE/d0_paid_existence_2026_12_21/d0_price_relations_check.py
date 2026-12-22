"""Research check for D0: visible returns, the unseen swap and the full clock.
Run with python3 -B -W error d0_price_relations_check.py (numpy, mpmath).
The checker is independent of the checkout. No git or network access is used.
Work gates and cost convention: §42 D0-prefix-check.py, literal_two_tapes,
92c9d844619e6a99820135362484e864ea385709, with a new 6-CX insertion.
Clock recurrence: check_gr_execution.py, blob 4eb786f5523d33964099763f8dac1ef77fd9862a.
"""
from collections import Counter
from fractions import Fraction as F
from math import sqrt
import numpy as np
import mpmath as mp

if not __debug__:
    raise SystemExit("Run without -O")
mp.mp.dps=85

# Exact Z[a] arithmetic, a > 0 and a**4 + a**2 = 1.
Z=(0,0,0,0)
E=(1,0,0,0)
A=(0,1,0,0)
P=(0,0,1,0)
def add(*vs):
    return tuple(map(sum,zip(*vs)))
def times(s,v):
    return tuple(s*x for x in v)
def mul(x,y):
    c=[0]*7
    for i,u in enumerate(x):
        for j,v in enumerate(y):
            c[i+j]+=u*v
    for i in (6,5,4):
        c[i-4]+=c[i]
        c[i-2]-=c[i]
    return tuple(c[:4])
p=(mp.sqrt(5)-1)/2
a=mp.sqrt(p)
def value(x):
    with mp.workdps(160):
        alpha=mp.sqrt((mp.sqrt(5)-1)/2)
        return mp.fsum(c*alpha**i for i,c in enumerate(x))
def gt(x,b):
    # Exact x0+x2*p > b, p**2+p = 1.
    c,y,t,z=x
    assert y==z==0
    if t==0:
        return c>b
    r=(F(b)-c)/t
    return (r<0 or r*r+r<1) if t>0 else (r>0 and r*r+r>1)

def sequence(u,exchange):
    word=[]
    def letters(target,s):
        word.extend((k,target,0) for k in s)
    def cx(ctrl,tgt):
        word.append(("C",tgt,ctrl))
    # Masks: medium 16, status b=8, logical m=4, first r=2, second s=1.
    letters(8,"GX")
    for _ in range(2):
        letters(4,"GGXX"*u+"GXGX"*(6-u))
        cx(8,4)
    letters(8,"XXGX")
    for bit in (2,1):
        letters(bit,"XGX")
    # P0=(b+s,r+s,s); the 3rd gate changes target. P0 is involutive.
    cx(1,8)
    cx(1,2)
    cx(2,1 if exchange else 8)
    cx(2,8)
    cx(1,2)
    cx(1,8)
    for bit in (2,1):
        letters(8,"X")
        cx(8,bit)
        letters(8,"X")
    return word

def run(word):
    """Every stage, all 32 names and both medium transitions. No sampled path."""
    start=[bin(i).count("1")%2 for i in range(32)]
    colour=start[:]
    W=[[E if x==y else Z for y in range(16)] for x in range(16)]
    stats=Counter()
    prefixes=[]
    bills=[]
    for gate,bit,ctrl in word:
        D=[[Z]*16 for _ in range(16)]
        after=[None]*32
        bill=Counter()
        for i in range(32):
            move=(gate=="X" or (gate=="C" and i&ctrl))
            arrows=[(i^bit if move else i,0,E)]
            if gate=="G":
                arrows=[(i,1,A),(i^bit,2,times(-1 if i&bit else 1,P))]
            for j,k,amp in arrows:
                if i<16:
                    D[j]=[add(d,mul(amp,w)) for d,w in zip(D[j],W[i])]
                for dest,power in ((j,k+1),(j^16,k+2)):
                    col=colour[i]^(power&1)
                    assert after[dest] in (None,col)
                    after[dest]=col
                    gross=(power+4+colour[i]+col)//2
                    assert 2*gross-(2+colour[i])-(2+col)==power
                    bill[gross]+=1
        assert None not in after
        stats.update(bill)
        bills.append(bill)
        colour,W=after,D
        prefixes.append(W)
    assert colour==start
    return prefixes,stats,bills

def sw(i):
    return (i&12)+((i&1)<<1)+((i&2)>>1)
def symmetric_image(M):
    # Columns on |00>, |11>, |01>+|10>, no approximation.
    return [(row[i],row[i+3],add(row[i+1],row[i+2]))
            for row in M for i in range(0,16,4)]

def literal(u):
    w0,w1=sequence(u,False),sequence(u,True)
    diffs=[t+1 for t,(x,y) in enumerate(zip(w0,w1)) if x!=y]
    assert len(w0)==len(w1)==74 and len(diffs)==1
    m,b0,bs0=run(w0)
    n,b1,bs1=run(w1)
    assert b0==b1 and bs0==bs1
    assert all(symmetric_image(R)==symmetric_image(T) for R,T in zip(m,n))
    M,N=m[-1],n[-1]
    assert all(N[i][j]==M[sw(i)][j]==M[i][sw(j)] for i in range(16) for j in range(16))
    assert M!=N
    verify_arrays(M,N,u)
    x,y=E,Z
    for _ in range(u):
        x,y=add(mul(A,x),times(-1,mul(P,y))),add(mul(P,x),mul(A,y))
    q=mul(y,y)
    c=mul(add(E,times(-2,q)),add(E,times(-2,q)))
    p2=mul(P,P)
    p3=mul(P,p2)
    w=times(4,mul(p3,add(E,times(-1,c))))
    t0=add(*(M[i][i] for i in range(16)))
    t1=add(*(N[i][i] for i in range(16)))
    assert t0==add(times(8,P),times(-16,mul(p2,add(E,times(-1,c)))))
    assert add(t1,times(-1,t0))==times(2,w)
    assert gt(q,F(51,100)) and not gt(q,F(9,10)) and gt(w,F(1,4))
    print("u",u,"L",len(w0),"differing step",diffs,"arrows",sum(b0.values()),
          "gross",sum(k*v for k,v in b0.items()),"histogram",dict(sorted(b0.items())))
    print("q",mp.nstr(value(q),14),"w",mp.nstr(value(w),14),
          "traces",mp.nstr(value(t0),14),mp.nstr(value(t1),14),
          "gap=2w",mp.nstr(2*value(w),14))
    return value(q),value(w),value(t0),value(t1)

# Independent numerical check of the actual return experiments.
# Use explicit contraction to avoid false BLAS warnings on Accelerate.
def mm(first,*rest):
    for y in rest:
        first=np.einsum("ij,jk->ik",first,y)
    return first
def near(x,y,tol=3e-13):
    assert np.max(np.abs(np.asarray(x)-y))<tol

I=np.eye(2)
X=I[::-1]
G=np.array([[float(a),-float(p)],[float(p),float(a)]])
B=np.kron(G.T,G.T)
B8=np.kron(I,B)
swap=np.eye(4)[:,[0,2,1,3]]
cx=np.eye(4)[:,[0,1,3,2]]
F0=np.eye(8)[:,[3,2,1,0,4,5,6,7]]
# Coordinates (status, logical plane, first letter, second letter).
def local(M):
    return np.einsum("iajb,kl->ikajlb",M.reshape(2,4,2,4),I).reshape(16,16)
def nominal(q):
    cs=1-2*q
    sn=2*sqrt(q*(1-q))
    D=np.array([[2*cs*cs-1,2*cs*sn],[-2*cs*sn,2*cs*cs-1]])
    N=mm(np.kron(G.T,I),np.kron(np.diag([1.,0]),I)+np.kron(np.diag([0.,1]),D),np.kron(G,I))
    return N
def verify_arrays(M,N,u):
    D=np.eye(2)
    for _ in range(4*u):
        D=mm(G,D)
    mon=mm(np.kron(G.T,I),np.kron(np.diag([1.,0]),I)+np.kron(np.diag([0.,1]),D),np.kron(G,I))
    expected=mm(local(F0),local(B8),np.kron(mon,np.eye(4)))
    for measured,target in ((M,expected),(N,mm(np.kron(np.eye(4),swap),expected))):
        near(np.array([[float(value(x)) for x in row] for row in measured]),target)

def inspect(q,writer,sign=1):
    N=nominal(q)
    c=(1-2*q)**2
    w=float(4*p**3)*(1-c)
    base=np.eye(4)[:,0:1]
    fresh=np.kron(G[:,0:1],G[:,0:1])
    first=mm(local(writer),local(B8),np.kron(N,np.eye(4)),np.kron(base,fresh))
    near(first,sign*mm(local(F0),np.kron(mm(N,base),np.eye(4)[:,0:1])))
    errors=[]
    conditional=[]
    for recode in (np.eye(4),cx):
        total=0.
        branch=[]
        for s in (0,1):
            # The old answer s is actually registered. Neither branch discarded.
            mask=np.zeros(4); mask[3*s]=1.
            old=mm(np.kron(np.eye(4),np.diag(mask)),first)
            mass=np.sum(old*old)
            near(mass,w if s==0 else 1-w)
            pre=mm(np.kron(N,recode),old)
            # Do not read the new status. Its reduced density is full rank.
            M=pre.reshape(2,8)
            rho=mm(M,M.T)/mass
            near(np.linalg.det(rho),c*w)
            assert np.linalg.eigvalsh(rho)[0]>=c*w-1e-14
            out=mm(local(writer),local(B8),pre)
            # The verification suffix acts only after the next return.
            old_out=mm(np.kron(np.eye(4),recode.T),local(B8.T),local(F0.T),out)
            error=np.sum(old_out.reshape(4,4)[:,[1,2]]**2)
            total+=error
            branch.append(error/mass)
        conditional.append(branch)
        errors.append(total)
    R=mm(B8.T,F0.T,writer,B8)
    bound=sqrt(2*sum(errors)/(min(w,1-w)*c*w))/float(p**2)
    assert np.linalg.norm(R-sign*np.eye(8))<=bound+1.e-12
    return errors,conditional

def tests(q):
    # The full blocks for both literal words.
    w0=mm(local(F0),local(B8),np.kron(nominal(q),np.eye(4)))
    w1=mm(np.kron(np.eye(4),swap),w0)
    w=float(4*p**3)*(1-(1-2*q)**2)
    near(np.trace(w1-w0),2*w)
    plain=inspect(q,F0)
    flip=inspect(q,mm(F0,np.kron(I,swap)))
    near(plain[0],[0,0])
    near(flip[0],[0,1-w])
    near(flip[1],[[0,0],[0,1]])
    # The coherent swap also gives identical prefixes for any number of
    # undisturbed laps. The intervening CX comparison breaks this symmetry.
    # Replay the §42 pair with equal answers on fresh inputs.
    C=np.eye(4)[:,[0,3,2,1]]
    U=mm(C,np.kron(mm(G,G),I),C,np.kron(mm(G.T,G.T),I))
    mixed=inspect(q,mm(F0,np.kron(I,U)))
    assert mixed[0][0]>1.e-4
    # Rotation confined to the antisymmetric pair, leaving the old status
    # unconstrained outside registered data. The first question misses it.
    eta=np.array([0.,1.,-1.,0.])/sqrt(2)
    anti=np.outer(eta,eta)
    t=.23
    T=np.array([[np.cos(t),-np.sin(t)],[np.sin(t),np.cos(t)]])
    rot=mm(F0,np.kron(I,np.eye(4)-anti)+np.kron(T,anti))
    er=inspect(q,rot)
    near(er[0],[0,(1-w)*np.sin(t/2)**2])
    # Each question separately is insufficient. This reflection passes only
    # the recoded check, and is allowed in the real comparison class.
    v=np.kron(G[:,0],G[:,0])
    d=np.array([v[2],0.,-v[0],0.])
    refl=np.eye(4)-2*np.outer(d,d)/np.sum(d*d)
    other=mm(F0,B8,np.kron(I,refl),B8.T)
    eo=inspect(q,other)
    assert eo[0][0]>1.e-4
    near(eo[0][1],0)
    # The output sign is an independent calibration for an isolated word.
    near(inspect(q,-F0,sign=-1)[0],[0.,0.])
    near(inspect_unanchored_minus(q),0.)
    print("q=%.10f swap errors (no comparison, CX)=(0, %.10g); given old 11=(0,1)"%(q,flip[0][1]))
    print("  hidden rotation %.10g, other reflection %.10g, published §42 pair %.10g"%
          (er[0][1],eo[0][0],mixed[0][0]))

def inspect_unanchored_minus(q):
    W=mm(local(F0),local(B8),np.kron(nominal(q),np.eye(4)))
    assert abs(np.trace(W))>.01
    # Equal transition probabilities for each fixed number of uses.
    return np.max(abs(W*W-(-W)*(-W)))

# Full calibrated log partition, determinant identical. Direct coefficients
# for the 33 original modes, using symmetric Laurent recurrence up to 125.
# Non-cancellation for the infinite sum is proved by a separate rational bound.
def thermal(L=74,degree=125):
    m=np.array([9.,11.,13.])
    cc=1/(35-m)
    xx=np.sqrt(m*cc)
    D=np.outer(xx,xx)-np.diag(xx**2)
    beta=float(2*p**2)
    main=np.zeros((degree+2,3,3))
    other=np.zeros((degree+2,3))
    main[0]=np.eye(3)
    other[0,:]=1.
    coef=np.zeros(degree+1)
    def both(x):
        adj=x[1:].copy()
        adj[0]+=x[1]
        adj[1:]+=x[:-2]
        return adj
    for j in range(degree+1):
        coef+=np.trace(main[:-1],axis1=1,axis2=2)+np.einsum("ri,i->r",other[:-1],m-1)
        if j==degree:
            break
        main[:-1]=beta/(j+1)*(np.einsum("ik,rkj->rij",D,main[:-1])+cc[None,:,None]*both(main))
        other[:-1]=beta/(j+1)*cc*both(other)
    coef*=np.exp(-beta)
    assert coef[L]>0
    # Check the whole heat sum at three phases without using the recurrence.
    types=np.repeat(np.arange(3),m.astype(int))
    rates=cc[types]
    block=(types[:,None]!=types[None,:])*np.sqrt(np.outer(rates,rates))
    for cosx in (1.,.173,-1.):
        eig=np.linalg.eigvalsh(np.eye(33)-block-2*cosx*np.diag(rates))
        near(np.sum(np.exp(-beta*eig)),
             coef[0]+2*np.sum(coef[1:]*np.cos(np.arange(1,degree+1)*np.arccos(cosx))))
    # Sk12: a_{jL}/a_L <= Lam**(j-1), cos >= 1/(2*3**L) in modulus.
    Lam=(F(1,27)/(L+1))**L
    first=F(1,4*3**L) # |2w|>1/2
    ratio=32*Lam/(1-Lam)/first
    assert ratio<F(1,10**170)
    print("a_L %.12g, infinite tail / |leading difference| < %.3g"%(coef[L],float(ratio)))
    return mp.mpf(float(coef[0])),mp.mpf(float(coef[L]))

def price(L,heat,q,w,t0,t1):
    # The absolute difference is tiny: never subtract two rounded logs.
    beta=2*p**2
    common=(359+2*heat[0])*2*L*16
    factor=8*L*heat[1]*mp.cos(L*mp.asin(p))
    delta=mp.log1p(factor*(t1-t0)/(common+factor*t0))/beta
    # Ratio of first-harmonic derivative terms for the smooth q family.
    g0=4*p**2
    g1=2*p**4+2*p**2
    assert mp.almosteq(g1/g0,1-p/2)
    assert mp.almosteq(t1-t0,2*w)
    print("B(swap)-B(identity), leading log1p",mp.nstr(delta,12),
          "first trace slope ratio",mp.nstr(g1/g0,12))

def three_records(q,L=86):
    # A path label is the working status h; the letter on each tape is 1-h.
    # Three actual recorded outcomes from one preparation. Subnormalized
    # vectors retain the complete weight of each history including the first.
    N=nominal(q)
    K=N.reshape(2,2,2,2)
    c=(1-2*q)**2
    w=float(4*p**3)*(1-c)
    mu=min(w,1-w)*4*w*w*float(p**6)*c*(1-c)
    # Four two-outcome histories already span the work support before
    # the last fresh pair. Later old tests use the same local turn.
    before=[]
    for h1 in (0,1):
        for h2 in (0,1):
            m2=mm(K[h2,:,h1,:],K[h1,:,0,0:1])
            before.append(np.kron(I[:,h2:h2+1],m2))
    fresh_input=np.column_stack(before)
    near(abs(np.linalg.det(fresh_input)),4*w*w*float(p**6)*c*(1-c))
    assert np.linalg.matrix_rank(fresh_input)==4
    vectors=[]
    for h1 in (0,1):
        m1=K[h1,:,0,0:1]
        for h3 in (0,1):
            cols=[]
            for h2 in (0,1):
                m3=mm(K[h3,:,h2,:],K[h2,:,h1,:],m1)
                cols.append(m3[:,0])
                vectors.append((1-h1,np.kron(I[:,h3:h3+1],m3)))
            area=abs(np.linalg.det(np.column_stack(cols)))
            near(area,np.sum(m1*m1)*2*w*float(p**3)*sqrt(c*(1-c)))
    spaces=[]
    for recode in (np.eye(4),cx):
        cols=[np.kron(v,recode[:,3*r:3*r+1]) for r,v in vectors]
        Z0=np.column_stack(cols)
        cov=mm(Z0,Z0.T)
        near(np.trace(cov),1.)
        Q=mm(recode,np.diag([1.,0.,0.,1.]),recode.T)
        proj=np.kron(np.eye(4),Q)
        near(mm(cov,proj),cov)
        eig=np.linalg.eigvalsh(cov)
        assert np.count_nonzero(eig>1e-10)==8 and eig[8]>=mu-1e-14
        spaces.append((Z0,proj))
    # Compare both actual pair tests for a non-permutation reversible
    # equality detector. On the equality plane its output bit is 0.
    rotated=mm(np.kron(G,I),cx)
    cls=np.kron(np.eye(4),np.diag([1.,0.,1.,0.]))
    rotated_cols=np.column_stack([np.kron(wk,rotated[:,3*r:3*r+1]) for r,wk in vectors])
    near(mm(cls,rotated_cols),rotated_cols)
    assert np.linalg.matrix_rank(rotated_cols)==8
    # All four joint answers are distinct. The fresh vector links all four.
    tags=[tuple(int(proj[z,z]) for _,proj in spaces) for z in range(4)]
    assert len(set(tags))==4
    v=np.kron(G[:,0],G[:,0])
    J=np.kron(np.eye(4),v[:,None])
    # A real rotation on the same logical plane as Sk8, controlled by
    # an antisymmetric tape pair at the seam, as in the earlier discussion.
    eta=np.array([0.,1.,-1.,0.])/sqrt(2)
    t=.23
    hrot=np.array([[np.cos(t),-np.sin(t)],[np.sin(t),np.cos(t)]])
    motion=np.eye(16)+np.kron(np.kron(I,hrot-I),np.outer(eta,eta))
    near(mm(motion,J),J)
    def errors(R):
        return [np.sum(mm(np.eye(16)-proj,R,cols)**2) for cols,proj in spaces]
    near(errors(motion),[0,(1-w)*np.sin(t/2)**2])
    # The original hidden rotation is on the archive input only.
    prob_archive=(1-float(p)**(3*3*L))/2
    print("  three returns: certified mu=%.10g, minimum occupied eigenvalue=%.10g, archive-only logical rotation error=%.10g"%
          (mu,eig[8],prob_archive*errors(motion)[1]))
    # Full coupling on work x names, constrained only on the fresh input.
    # Householder reflection in J^perp checks the finite stability estimate.
    x=np.arange(1.,17.).reshape((-1,1))
    x=x-mm(J,J.T,x)
    H=np.eye(16)-2*mm(x,x.T)/np.sum(x*x)
    near(mm(H,J),J)
    near(mm(H.T,H),np.eye(16))
    assert np.linalg.norm(H-np.eye(16))<=sqrt(2*sum(errors(H))/mu)/float(p**2)

def covered_probes():
    # Exact single-bit coverage in Z[a]. Every word is length 6. The
    # weights enter only our average of separate checks, never their gates.
    z,e=Z,E
    g=[[A,times(-1,P)],[P,A]]
    x=[[z,e],[e,z]]
    unit=[[e,z],[z,e]]
    def mult(U,V):
        return [[add(*(mul(U[i][k],V[k][j]) for k in range(2)))
                 for j in range(2)] for i in range(2)]
    powers=[unit]
    for _ in range(6):
        powers.append(mult(g,powers[-1]))
    c4=powers[4][0][0]
    assert gt(times(-1,c4),0)
    denom=times(4,add(E,times(-1,c4)))
    terms=[]
    for r in (0,1):
        for j in (0,1,2):
            letters=[g]*(2*j+r)+[x]*r
            while len(letters)<6:
                letters.extend([x,x])
            assert len(letters)==6
            U=unit
            for op in letters:
                U=mult(op,U)
            t=E if j!=1 else times(-2,c4)
            terms.append((U,t))
    assert add(*(t for _,t in terms))==denom
    # Numerator for entry k,l of the average applied to |i><j|.
    for i in range(2):
        for j in range(2):
            for k in range(2):
                for l in range(2):
                    y=add(*(mul(t,mul(U[k][i],U[l][j])) for U,t in terms))
                    assert times(2,y)==(denom if i==j and k==l else Z)
    print("exact 6-tick comparisons: four matrix units -> Tr(.) I/2")
    return [(np.array([[float(value(q)) for q in row] for row in U]),float(value(t)/value(denom)))
            for U,t in terms]

def cover_dim32(terms):
    # Apply the average successively to five bits of an entangled input.
    x=np.arange(32,dtype=float).reshape(32,1)-7
    x/=np.linalg.norm(x)
    rho=mm(x,x.T)
    for j in range(5):
        acc=np.zeros_like(rho)
        for op,wt in terms:
            C=np.kron(np.kron(np.eye(2**j),op),np.eye(2**(4-j)))
            acc+=wt*mm(C,rho,C.T)
        rho=acc
    near(rho,np.eye(32)/32)
    hidden=np.kron(np.diag([0.]*6+[1.,0.]),np.kron(np.array([[0.,-1.],[1.,0.]]),I))
    near(np.trace(mm(hidden,rho,hidden.T)),np.sum(hidden*hidden)/32.)
    print("extra direction after addressed comparisons: mean quadratic loss %.10g"%
          np.trace(mm(hidden,rho,hidden.T)))

def extra_work():
    # Scoped limitation if the logical input has two additional directions.
    # Reuse Sk8 with d=4, only the original 2-plane occupied. The other
    # sector can change the full trace while every test on the plane agrees.
    q=float(p**2+p**4)
    N2=nominal(q).reshape(2,2,2,2)
    N4=np.zeros((2,4,2,4))
    N4[:,:2,:,:2]=N2
    N4[:,2:,:,2:]=np.eye(4).reshape(2,2,2,2)
    Z=np.diag([1.,0.])
    wire=np.kron(np.kron(Z,np.eye(4)),np.kron(mm(X,G.T),mm(X,G.T)))
    wire+=np.kron(np.kron(I-Z,np.eye(4)),B)
    W=mm(wire,np.kron(N4.reshape(8,8),np.eye(4)))
    hidden=np.kron(I-Z,np.diag([0.,0.,1.,0.]))
    J=np.array([[0.,-1.],[1.,0.]])
    H=np.kron(hidden,np.kron(J,I))
    real=np.kron(np.kron(I,np.diag([1.,1.,0.,0.])),np.eye(4))
    near(mm(W.T,W),np.eye(32))
    near(mm(W,real),mm(real,W))
    near(mm(H,real),0.)
    near(np.trace(mm(W,H)),float(4*a*p))
    print("extra logical direction invisible on whole occupied plane, trace tangent %.12g"%np.trace(mm(W,H)))

def path_test():
    # Exhaustive small K paths check only the unbiased transport in Sk5b.
    # The actual large L estimates use the exact two-state formula.
    f=float(p)
    transition=np.array([[f,f*f],[f*f,f]])
    n=3
    for L in (2,5,8):
        x=f**(3*n*L)
        pi=np.array([(1+x)/2,(1-x)/2])
        visits=np.zeros((L,2))
        total=0.
        weight2=0.
        for k in range(2**L):
            path=[(k>>j)&1 for j in range(L)]
            mass=pi[path[0]]
            ratio=.5/mass
            for i,j in zip(path,path[1:]):
                mass*=transition[i,j]
            total+=mass
            weight2+=mass*ratio**2
            for i,status in enumerate(path):
                visits[i,status]+=mass*ratio
        near(visits,.5)
        near(total,1.)
        near(weight2,1/(1-x*x))
    print("K paths: exact reweighting of initial port only, mean visits (1/2,1/2) at every stage")

if __name__=="__main__":
    heat=thermal()
    for u in (3,6):
        q,w,t0,t1=literal(u)
        price(74,heat,q,w,t0,t1)
        tests(float(q))
        three_records(float(q))
    tests(float(p**2+p**4))
    three_records(float(p**2+p**4),30)
    path_test()
    extra_work()
    cover_dim32(covered_probes())
    print("GR_closed=false")
