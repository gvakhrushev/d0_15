"""Full gates and six recorded outcomes. Identities and counterexamples for LB320-328."""
import numpy as np

rng = np.random.default_rng(320)
p = (np.sqrt(5.)-1)/2
q0, a, c = 2*p**3, 2*p**4, p**5/4
eye = np.eye
norm = np.linalg.norm


def check(ok, label):
    if not ok:
        raise AssertionError(label)


def near(x, y, tol=2.e-11):
    check(norm(x-y) < tol, f"matrix residual {norm(x-y)}")


def rot(n):
    return np.linalg.qr(rng.standard_normal((n,n)))[0]


def root(A):
    w, v = np.linalg.eigh(A)
    check(w.min() > .09, "open margin")
    return (v*np.sqrt(w))@v.T


def blockdiag(A, B):
    n, m = len(A), len(B)
    return np.block([[A, np.zeros((n,m))], [np.zeros((m,n)), B]])


def arrow(g):
    X = np.zeros((len(g)+1,)*2)
    X[0, 1:] = X[1:, 0] = g
    return X


def physical(n, q, g):
    # W is unitary on the entire workspace, including initially unused columns.
    # Rotate all those columns independently of the old compression.
    E = q*eye(n) + c*arrow(g)
    s, t = root(E), root(eye(n)-E)
    W = blockdiag(rot(n), rot(n)) @ np.block([[s,-t],[t,s]]) @ blockdiag(eye(n),rot(n))
    near(W.T@W, eye(2*n))
    return W


def records(W):
    # Input J privately labels the class, H=empty + marked on public wires.
    d, n = len(W), len(W)//2
    H = eye(d)[:, :n]
    e, m = H[:, :1], H[:, 1:]
    emb = [e@e.T, m@m.T, eye(d)-H@H.T]
    B = H@H.T
    # Explicit reversible copy b->b xor a and W inverse on *both* values of b.
    copy = np.block([[eye(d)-B,B],[B,eye(d)-B]])
    chan = np.kron(eye(2),W.T)@copy@np.kron(eye(2),W)
    near(chan.T@chan, eye(2*d))
    obs = np.zeros((2,3,n,n))
    for i in range(2):
        col = chan[:,:d]@emb[i]@H
        for bit, out in enumerate(np.split(col,2)):
            for j in range(3):
                k = j ^ i if j<2 else 2
                obs[bit,k] += out.T@emb[j]@out
    return obs


def complete_clock(n, q, g):
    W = physical(n,q,g)
    O = records(W)
    E = q*eye(n)+c*arrow(g)
    R = c*c*arrow(g)@arrow(g)
    C = W.T[:,:n]@W[:n]
    near(C[:n,:n], E)
    near(O.sum(axis=(0,1)), eye(n))
    for b, t in enumerate([1-q,q]):
        near(O[b,0], t*t*eye(n))
        near(O[b,1], R)
        near(O[b,2], t*(1-t)*eye(n)-R)
    seq = np.array([O[1,0],O[1,2],O[1,1],O[0,1],O[0,2],O[0,0]])
    for total, target in zip(seq.cumsum(axis=0),
                             (q*q*eye(n),q*eye(n)-R,q*eye(n),q*eye(n)+R,
                              (2*q-q*q)*eye(n),eye(n)), strict=True):
        near(total,target)
    near(O[1,0]+O[1,2]+O[0,1], q*eye(n))
    # Every binary reclassification of wrong/outside independent of a has this property.
    for wrong in range(4):
        out = O[1,0]+O[1 ^ (wrong & 1),1]+O[1 ^ (wrong >> 1),2]
        near(out, q*eye(n))
    # Any wrong public test accepting the old class silently on the no-copy run.
    angle = rng.uniform(.2,.9)
    for start, other in ((0,1),(1,0)):
        u = np.cos(angle)*eye(2*n)[:,other]+np.sin(angle)*eye(2*n)[:,n]
        col = eye(2*n)[:,start]
        near((u@C@col)**2,(u@(eye(2*n)-C)@col)**2)
    # Clock in the common prefix frame. Both reception and archive are paid.
    # Both letters stay in the register; take the indicator of XOR on
    # the entire private bit x a x 2n including both inactive old classes.
    H=eye(2*n)[:,:n]
    B=H@H.T
    CP=np.block([[eye(2*n)-B,B],[B,eye(2*n)-B]])
    D0=np.kron(eye(2),W)
    W2=np.kron(eye(2),D0.T@CP@D0)
    P=eye(8*n)[:,[0]+[4*n+j for j in range(1,n)]]
    mask = [b ^ int(j<n and (int(j>0)!=i))
            for i in range(2) for b in range(2) for j in range(2*n)]
    fail=np.diag(mask)
    active = W2.T@(eye(8*n)-fail)@W2
    z=2.**-20
    def j(r):
        return -np.log1p(-z*r)
    # Nontrivial hidden complement orthogonal to the principal planes.
    Z=np.linalg.qr(np.column_stack([P,active@P]),mode="complete")[0][:,2*n:]
    vals,vecs=np.linalg.eigh(Z.T@active@Z)
    near(vals[-n:],np.ones(n))
    D=Z@vecs[:,-n:]
    def price(start):
        zero = np.zeros((8*n,0))
        cuts = [P,start,W2.T[:,np.diag(fail)==0],zero,eye(8*n),P]
        total = 0.
        for x,y in zip(cuts,cuts[1:]):
            total += j(np.linalg.eigvalsh(x.T@(eye(8*n)-y@y.T)@x)).sum()
        return total
    A=P.T@active@P
    near(A,(1-q)*eye(n))
    healthy=price(np.column_stack([P,D]))
    delta = healthy-n*j(q)-(11*n)*j(1)
    near(delta,0.,1.e-16)
    # Mixing one dark and one bright axis costs j(1/2), independent
    # of the signal but not an integer before angular stationarity.
    tilt=D.copy()
    tilt[:,0]=(D[:,0]+Z@vecs[:,0])/np.sqrt(2.)
    near(price(np.column_stack([P,tilt]))-healthy,j(.5),1.e-16)
    near(price(P),n*j(q)+11*n*j(1),1.e-16)
    # Same-rank masking. Include all principal partners before opening the port.
    hidden = np.linalg.qr(np.column_stack([P,active@P]))[0]
    near(price(hidden),12*n*j(1),1.e-16)
    K=(active@P-P@(P.T@active@P))/np.sqrt(q*(1-q))
    near(K.T@K,eye(n))
    # No eigenvector choices in a secant: vary only q in the common frame.
    L1=active-((1-q)*P@P.T+q*K@K.T+
               np.sqrt(q*(1-q))*(P@K.T+K@P.T))
    def charge(qp, X):
        C=L1+(np.sqrt(1-qp)*P+np.sqrt(qp)*K)@(np.sqrt(1-qp)*P+np.sqrt(qp)*K).T
        return j(np.linalg.eigvalsh(X.T@(eye(8*n)-C)@X)).sum()
    for rank in (0,n-1,n,3*n,7*n-1,7*n):
        B0=np.linalg.qr(P,mode="complete")[0][:,n:]@rot(7*n)
        X=np.column_stack([P,B0[:,:rank]])
        Q=B0[:,rank:]
        t=Q.T@active@Q
        N=Q.T@K
        near(charge(q,X), (rank-3*n)*j(1)+j(np.linalg.eigvalsh(t)).sum(),1.e-16)
        gain=np.sum(np.linalg.solve(eye(len(t))-z*t,N)*N)
        eps=.0005
        slope=(charge(q+eps,X)-charge(q-eps,X))/(2*eps*z)
        near(slope,gain,3.e-9)
        measured=norm(Q.T@active@P)**2/(q*(1-q))
        check(measured-1.e-10<=gain<=measured/(1-z)+1.e-10,"gain from returns")
    one=np.column_stack([P,K[:,:-1],D[:,0]])
    near(price(one),j(q)+(12*n-1)*j(1),1.e-16)
    return W, healthy


def lossy():
    # No inverse, two channels in a common environment. Wrong class means
    # anything outside the prescribed old support, including the third outcome.
    n=4
    u=rot(11)[:,:n]
    v=rot(16)[:,:11]
    proj=eye(11)[:,:5]
    A=v@proj@proj.T@u
    C=v@u
    B=C-A
    K=eye(16)-C@C.T
    near(B.T@K@B,A.T@K@A)
    near(A.T@A+B.T@B,eye(n))
    # A common contraction with a separate failure flag; compare zeros only
    # on the successful channel but include the entire bit marginal.
    R=rot(16)[:8,:]
    Y=R@C
    Q=eye(8)-Y@np.linalg.solve(Y.T@Y,Y.T)
    near((R@B).T@Q@(R@B),(R@A).T@Q@(R@A))
    D=rot(16)
    Kbad=D.T@K@D
    err=B.T@Kbad@B-A.T@Kbad@A
    near(err,C.T@Kbad@C-C.T@Kbad@A-A.T@Kbad@C)
    check(norm(err)>.02,"missing silent calibration")
    # Retaining the branch as a readable input of the public test breaks cancellation.
    check(norm(B.T@K@B)>.02,"private hint control")


def chart():
    # Off shell: two independent histories, two tables, a free arithmetic
    # slot. A separate example checks a signed l. Vary entanglement too.
    m=3
    alpha,k=p,.025
    Z=.31
    # v=(Z,u,sqrt(...)), compare each diagonal reading with its own partner.
    # Choose u=0; the visible Z row stays nonzero. Here W is a bilinear
    # operator on reductions, distinct from the circuit above.
    v=np.array([Z,0.,np.sqrt(1-Z**2)])
    X=np.outer(v,v)
    x=X.ravel()
    def value(x,y):
        x,y=x.reshape(m,m),y.reshape(m,m)
        r=(x@y.T+y@x.T)/2
        s=(x.T@y+y.T@x)/2
        return alpha*(x*y).sum()+k*((r*s).sum()+r[0,0]*s[0,0]+r[1,1]*s[1,1])
    def derivative(da,db):
        step=2.e-5
        def f(t):
            u=x+t*da
            w=x+t*db
            return value(u/norm(u),w/norm(w))
        return (f(step)-f(-step))/(2*step)
    dv=np.array([1.,0.,-Z/v[2]])
    dx=np.outer(dv,v)+np.outer(v,dv)
    near(derivative(dx.ravel(),dx.ravel()), k*4*Z**3,1.e-9)
    check(abs(derivative(dx.ravel(),dx.ravel()))>1.e-3,"physical row")
    for _ in range(16):
        t=rng.normal(size=x.shape)
        t-=x*(x@t)
        near(derivative(t,-t),0.,1.e-10)
        Q=eye(m)-X
        d=(Q@rng.normal(size=(m,m))@Q).ravel()
        near(derivative(d,d),0.,1.e-10)
        T=np.outer(dv,v)-np.outer(v,dv)
        near(derivative(T.ravel(),T.ravel()),0.,1.e-10)
    # An actual local block W(Z,u)=(Z+u)^2 plus u*l, stationary for all Z
    # at u=0, l=−2Z. Its unrestricted field differential is 2Z.
    for Z in np.linspace(-1,1,11):
        l=-2*Z
        B=np.array([[2.,1.],[1.,0.]])
        near(B@np.array([0.,l])+np.array([2*Z,0.]),np.zeros(2))
        near(B@np.array([[0.,1.],[1.,-2.]]),eye(2))


def spectral():
    # Nonadditive spectral price. Joint angular rows by independent differences.
    d,r=14,4
    I=eye(d)
    H=I[:,:r]@I[:r]
    L=I[:,2*r:2*r+3]@I[2*r:2*r+3]
    K=I[:,r:2*r]@I[r:2*r]
    def issue(s):
        cols=np.sqrt(1-s)*I[:,:r]+np.sqrt(s)*I[:,r:2*r]
        return cols@cols.T+L
    def data(cuts,C):
        ps=cuts+[C,np.zeros_like(C),I,H]
        mats=[P@(I-R)@P for P,R in zip(ps,ps[1:])]
        eig=[np.linalg.eigh(X) for X in mats]
        den=sum(np.exp(2*w).sum() for w,_ in eig)
        M=[(V*(np.exp(2*w)/den))@V.T for w,V in eig]
        sig=sum(np.trace(m@(x-x@x)) for m,x in zip(M,mats))
        return np.log(den)/2,sig,M,den
    def diag(indices):
        return np.diag([float(i in indices) for i in range(d)])
    def random_d(k):
        A=rot(d-r)[:,:k]
        return blockdiag(np.zeros((r,r)),A@A.T)
    q=.43
    C=issue(q)
    dt=1.e-5
    for size in range(5):
        for stationary in (True,False):
            extras=[diag([6,7,9,11]),diag([5,8,10]),diag(list(range(4,4+size))+[8])]
            if not stationary:
                extras=[random_d(k) for k in [4,3,1+size]]
            cuts=[H]+[H+D for D in extras]
            _,sig,M,den=data(cuts,C)
            g=(data(cuts,issue(q+dt))[0]-data(cuts,issue(q-dt))[0])/(2*dt)
            Q=I-cuts[-1]
            T=Q@C@Q
            w,V=np.linalg.eigh(T)
            mt=(V*(np.exp(2*w)/den))@V.T
            gain=np.trace(mt@Q@K@Q)
            near(g,gain,1.e-9)
            A=q*K+L
            rows=[]
            for j in range(1,len(cuts)):
                D=extras[j-1]
                Y=cuts[j-1]@M[j-1]@cuts[j-1]
                J=-D@Y+Y@D
                if j+1<len(cuts):
                    X=cuts[j]@M[j]@cuts[j]
                    R=cuts[j+1]
                    J+=R@X-X@R
                else:
                    X=Q@mt@Q
                    J+=X@A-A@X
                J=(I-H)@J@(I-H)
                rows.append(norm(J,ord='nuc'))
                V=rot(d-r)
                Z=blockdiag(np.zeros((r,r)),V-V.T)
                def cost_at(s):
                    turns=cuts.copy()
                    R=np.linalg.solve(I-s*Z/2,I+s*Z/2)
                    turns[j]=R@cuts[j]@R.T
                    return data(turns,C)[0]
                near((cost_at(dt)-cost_at(-dt))/(2*dt),np.trace(Z@J),1.e-9)
            err=sig-q*(1-q)*gain
            check(-1.e-12<=err<=sum((len(rows)-j)*v/4 for j,v in enumerate(rows))+1.e-12,
                  "full price bound")
            if stationary:
                near(np.array(rows),np.zeros(len(rows)))
                near(err,0.)
                near(gain,(r-size)*np.exp(2*q)/den)
                check((sig>1.e-9)==(size<r),"one live order test")


def run():
    spectral()
    lossy()
    chart()
    for n in [3,5,8]:
        for q in [.28,q0,.64]:
            g=rng.normal(size=n-1)
            g[-1]=0.
            g*=.72/norm(g)
            W,price=complete_clock(n,q,g)
            _,p2=complete_clock(n,q,-g)
            near(price,p2,1.e-16)
            # A public fixed phase test between empty and mark before class
            # registration can distinguish the two programs on the same q and R.
            u=np.r_[1.,g/norm(g)]/np.sqrt(2.)
            d=(u@(W.T[:,:n]@W[:n])[:n,0])**2-(q-c*norm(g))**2/2
            near(d,2*q*c*norm(g))
            check(abs(d)>.001,"fixed cross-class phase")
        complete_clock(n,.5,np.zeros(n-1))
    check(2*c*c*(2*p+p*p+1.1)/a<.01,"uniform error constant")
    print("six outcomes, four rules, loss, archive, off-shell rows and negative controls verified")


if __name__=="__main__":
    run()
