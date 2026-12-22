"""D0 discussion. Run in the d0_15 checkout with Python + NumPy, SciPy, SymPy.
No edits to the checkout. Numeric derivatives are of the calibrated finite clock
with the same 72-degree heat expansion as the source program, not a new clock law.
"""
import sys
import math
import hashlib
from pathlib import Path
from fractions import Fraction as F
import numpy as np
import sympy as s
from scipy.linalg import block_diag

owner = Path("02_REGISTRY/research/sources/d0_gr_2026-11-18/followups/2026-12-18/check_gr_execution.py").resolve()
data=owner.read_bytes()
if hashlib.sha1(b"blob %d\0" % len(data) + data).hexdigest() != "7c141ee6de3a9291862a58d3b21a8e6425cea981":
    raise SystemExit("Unexpected version of the source calculation")
sys.path.insert(0,str(owner.parent))
import check_gr_execution as c
if not __debug__:
    raise SystemExit("Assertions required")

# A, B already imply C and D as polynomial identities.
x,y=s.symbols("x y")
A, B = x+y-1, x*y+1
assert s.expand(x*A-B)==x**2-x-1
assert s.expand(y*A-B)==y**2-y-1
phi = (1+s.sqrt(5))/2
p = phi-1
delta = (p-p**2)/2
for val in (p+p**2-1, 2*delta-p**3, 4*delta**2+8*delta-1,
            2*(p**2+p**4)-1-p**6, phi**3*2*delta-1):
    assert s.simplify(val)==0

# Exact general matrix identity behind the two-path overlap.
t = s.symbols('t',positive=True)
a0,b0,a1,b1=s.symbols('a0 b0 a1 b1',real=True)
# Coefficients for the two work paths after two physical steps.
def normreduce(e):
    return s.rem(s.expand(e),t*t+t-1,t)
assert normreduce((t*a0-t**2*b0)*(t*a1-t**2*b1)
                  +t**3*(a0+b0)*(a1+b1)-t*a0*a1-t**2*b0*b1)==0
# Pure state readout after the mixer. Classical dephasing keeps both diagonals.
coh=t**3
assert normreduce(t**2+2*t**3+t**4-1)==0
assert normreduce(2*t*t**2-2*coh)==0
print("Exact: C=x*A-B, D=y*A-B (zero-form equations), golden contrast and path cancellation")

def check(m,n,msg,atol=3.e-12):
    if not np.allclose(m,n,atol=atol,rtol=0.):
        raise ArithmeticError(msg)
mm = c.product
p,a = c.p,c.a
assert all((x^(x^y))==y for x in (0,1) for y in (0,1))
assert all((x^y)^(y^z)==(x^z) for x in (0,1) for y in (0,1) for z in (0,1))
G = np.array([[a,-p],[p,a]])
Z = np.diag([1.,-1.])
I = np.eye(2)
for v0,v1 in ((G,G),(G,-G),(G,mm(G,Z)),(G,I)):
    U = mm(np.kron(G,I),block_diag(v0,v1),np.kron(G,I))
    P,Q=U[:2,:2],U[2:,:2]
    W=mm(v0.T,v1)
    states=[]
    for i in range(2):
        D = np.outer(P[:,i],P[:,i])+np.outer(Q[:,i],Q[:,i])
        check(D,p*np.outer(v0[:,i],v0[:,i])+p*p*np.outer(v1[:,i],v1[:,i]),"unread port")
        states.append(D)
    overlap=np.trace(mm(*states))
    check(overlap,p**3*(W[0,1]**2+W[1,0]**2),"overlap")
    print("Overlap",round(abs(overlap),9),"new archive masses",np.round(np.diag(mm(Q.T,Q)),9))

q=c.anchor
coef=c.thermal_coefficients()[0]
tiny=1.e-20
def thermal_derivative(W0, W1, L):
    # A single real variation on the seam, all medium and memory inputs kept.
    co,si=math.cos(L*c.ALPHA),math.sin(L*c.ALPHA)
    n=len(W0)
    turn=mm(np.kron([[co,-si],[si,co]],np.eye(n)),block_diag(W0,W1))
    z0=(359+2*coef[0])*L*2*n
    P=np.eye(2*n)
    for j in range(L,len(coef),L):
        P=mm(P,turn)
        z0 += 4*L*coef[j]*np.trace(P)
    # Fixed splitter and cut, hence the determinant has zero derivative.
    return np.log(z0).imag/(c.BETA*tiny)

def probe(bits):
    W,_,N=c.second_word(q,bits)
    moved,_,N1=c.second_word(q+.03,bits)
    dim=2**(2*bits)
    wire=mm(W,np.kron(N.T,np.eye(dim)))
    check(moved,mm(wire,np.kron(N1,np.eye(dim))),"same registration")
    # One side alone may change on the seam. K acts trivially on both tapes.
    K=mm(W.T,moved)
    check(K,np.kron(mm(N.T,N1),np.eye(dim)),"same tape algebra")
    # Two Pauli generators on each bit generate all matrix units on the pair.
    worst=0.
    for i in range(2*bits):
        for single in (Z,I[::-1]):
            M=np.kron(np.eye(8*(2**i)),np.kron(single,np.eye(2**(2*bits-1-i))))
            out=mm(wire,M,wire.T)
            for motion in (W,moved):
                diff=mm(motion.T,out,motion)-M
                worst=max(worst,float(np.max(abs(diff))))
                check(diff,0,"old tape tests")
    if bits==2:
        # Only the low bit is rewritten before the cyclic swap. The older
        # high bit on each tape is available directly in the low output bit.
        for first in (False,True):
            for single in (Z,I[::-1]):
                before=np.kron(single,I)
                after=np.kron(I,single)
                lift=lambda B: np.kron(np.eye(8),np.kron(B,np.eye(4)) if first else np.kron(np.eye(4),B))
                for motion in (W,moved):
                    check(mm(motion.T,lift(after),motion),lift(before),"direct old bits")
    L=18+6*(bits-1)
    Wt=c.second_word(q+1j*tiny,bits)[0]
    dW=Wt.imag/tiny
    X=mm(W.T,dW)
    check(X,-X.T,"real relative tangent")
    rate=p**3*np.sum(X*X)
    def loss(t):
        H=mm(W.T,c.second_word(q+t,bits)[0])
        np.fill_diagonal(H,0.)
        return p**3*np.sum(H*H)
    finite=(loss(1.e-5)+loss(-1.e-5))/(2.e-10)
    check(finite/rate,1,"quadratic loss",5.e-8)
    both=thermal_derivative(Wt,Wt,L)
    archive=thermal_derivative(W,Wt,L)
    opposite=thermal_derivative(Wt,Wt.conj(),L)
    assert abs(both)>0 and rate>0
    check(archive/both,.5,"archive sensitivity")
    check(opposite/both,0.,"relative cancellation")
    print(f"bits/tape={bits} L={L} dim={len(W)} maximum tape test error={worst:.3g}")
    print(f"full-name quadratic loss: exact derivative {rate:.10g}, symmetric estimate {finite:.10g}")
    print(f"dB/dq={both:.12g}, archive alone={archive:.12g}, ratio={archive/both:.12g}, opposite ratio={opposite/both:.3g}")
    # Two laps from the active input. V_{0,1} -> V_{0,1} W exp(tX) W^T.
    # The sole unknown medium choice seen by work is at the second seam.
    # X is a rotation on old logical names only. Every b,tape question survives.
    Po=np.kron(I,np.kron(np.diag([1.,0.,0.,0.]),np.eye(dim)))
    base=mm(W,W)
    alpha=.23
    u=(1+p**(3*L))/2
    v=1-u
    assert 0<v<1
    for k,l in ((0,1),(1,2)):
        J=np.zeros((4,4))
        J[k,l],J[l,k]=-1.,1.
        H=np.kron(I,np.kron(J,np.eye(dim)))
        R=np.eye(len(H))+math.sin(alpha)*H+(1-math.cos(alpha))*mm(H,H)
        K=mm(W,R,W.T)
        alt=mm(W,K,W)
        check(mm(K.T,K),np.eye(len(K)),"isometry on alternate input")
        rel=mm(base.T,alt)
        check(rel,R,"old coordinates of the path difference")
        # Check all questions by block factorization, also non-diagonal b,tape observables.
        T=rel.reshape(2,4,dim,2,4,dim).transpose(1,0,2,4,3,5).reshape(4,2*dim,4,2*dim)
        check(T,np.einsum("ij,kl->ikjl",T[:,0,:,0],np.eye(2*dim)),"old status and tapes")
        loss_o=np.sum(mm(np.eye(len(H))-Po,rel,Po)**2)
        check(loss_o,2*dim*math.sin(alpha)**2 if k==0 else 0.,"old empty predicate")
        # One old input o and one old input e1, same status and tape layout.
        a0,a1=0,dim
        overlap=u*v*(rel[a0,a1]**2+rel[a1,a0]**2)
        check(overlap,2*u*v*math.sin(alpha)**2 if k==0 else 0.,"two-lap overlap")
        dAlt=mm(W,W,H,W.T)
        price=thermal_derivative(W,W+1j*tiny*dAlt,L)
        power=np.eye(len(W))
        moments=[]
        for j in range(1,1+72//L):
            power=mm(power,W)
            moments.append(float(np.trace(mm(power,H))))
            # All allowed skew generators on o-perp at once, separately in b and r.
            for b in range(2):
                for r in range(dim):
                    idx=[(4*b+d)*dim+r for d in (1,2,3)]
                    block=power[np.ix_(idx,idx)]
                    check(block,block.T,"compressed block symmetry")
        if k==1:
            check(moments,0.,"invisible skew perturbation")
            check(price/both,0.,"price unchanged at first order")
        else:
            assert abs(price/both)>1.e-6 and overlap>0
            check(moments[0],32*p**2*(1-2*q)*math.sqrt(q*(1-q)),"leading moment")
            check(price/both,-math.sqrt(q*(1-q))/4,"first harmonic dominates")
            check(np.trace(dW),64*p*p*(2*q-1),"leading tangent of common motion")
        print(f"J{k}{l} tapes+status exact, old o leakage^2={loss_o:.7g}, overlap={overlap:.7g}, dB={price:.12g}, dB/common={price/both:.12g}")


    # Negative control on the occupied history for *all* laps, not just two.
    # Each pair of corresponding cells starts symmetric. The seam below is
    # the identity on their joint symmetric space, even for entangled histories.
    n=2**bits
    swaps=[]
    for bit in range(bits):
        indices=np.arange(dim)
        diff=((indices>>bit) ^ (indices>>(bit+bits))) & 1
        swaps.append(np.eye(dim)[:,indices ^ ((diff<<bit) | (diff<<(bit+bits)))])
    plus=np.eye(dim)
    for swap in swaps:
        plus=mm(plus,(np.eye(dim)+swap)/2)
    minus=(np.eye(dim)-swaps[0])/2
    J=np.zeros((4,4))
    J[0,1],J[1,0]=-1.,1.
    H=np.kron(I,np.kron(J,minus))
    S=np.kron(np.eye(8),plus)
    check(mm(S,S),S,"projection")
    cell=np.array([a,p])
    tape=np.ones(1)
    for _ in range(bits):
        tape=np.kron(tape,cell)
    check(mm(plus,np.kron(tape,tape)[:,None]),np.kron(tape,tape)[:,None],"actual initial tapes")
    for ww in (W,moved):
        check(mm(S,ww),mm(ww,S),"symmetric pairs invariant")
    check(mm(H,S),0.,"invisible to all occupied returns")
    E=np.eye(len(H))+math.sin(alpha)*H+(1-math.cos(alpha))*mm(H,H)
    check(mm(E.T,E),np.eye(len(H)),"real rotation")
    check(mm(E,S),S,"occupied data unchanged")
    for i,swap in enumerate(swaps):
        idx=np.arange(dim)
        same=np.diag((((idx>>i)^(idx>>(i+bits)))&1)==0)
        for rel in (swap,same):
            Y=np.kron(np.eye(8),rel)
            check(mm(Y,H),mm(H,Y),"unchanged swap and equality at the seam")
    archived_change=mm(W,H)
    hidden=thermal_derivative(W,W+1j*tiny*archived_change,L)
    check(np.trace(archived_change),8*p**3*(1-2*q)*math.sqrt(q*(1-q)),"invisible first moment")
    check(hidden/both,-p*math.sqrt(q*(1-q))/16.,"hidden response vs first harmonic")
    assert abs(hidden/both)>.019
    scale=-both/hidden
    cancelled=thermal_derivative(Wt,Wt+1j*tiny*scale*archived_change,L)
    check(cancelled/both,0.,"cancelling full price without changing occupied results")
    print(f"hidden rotation: symmetric dimension {int(np.trace(S))}/{len(W)}, dB={hidden:.12g}, dB/common={hidden/both:.12g}, scale={scale:.12g}, combined/common={cancelled/both:.4g}")

    # The same two v inputs and three internal blank bits. Each circuit
    # uses four controlled flips. Both retain two ways to compare parity.
    # In one circuit the second line can also answer (01 or 10).
    # Use the cell which meets the archive rotation on the NEXT seam.
    # Register one cell only, leaving all other slots untouched.
    receiving=next(i for i,swap in enumerate(swaps)
        if np.allclose(mm(W.T,H,W),np.kron(I,np.kron(J,(np.eye(dim)-swap)/2)),atol=2e-12,rtol=0.))
    xi=np.kron(tape,tape)
    for separate in (False,True):
        registers=np.zeros((dim,8))
        for r in range(dim):
            l1=((r//n)>>receiving)&1
            l2=(r>>receiving)&1
            a0,b0,c0=0,0,0
            a0^=l1
            a0^=l2
            b0^=l1
            if separate:
                c0^=l2
            else:
                b0^=l2
            assert a0==(b0^c0)==(l1^l2)
            registers[r,4*a0+2*b0+c0]=xi[r]
        check(np.sum(registers[0:dim,4:]**2),2*p**3,"same parity distribution")
        local=(np.eye(dim)-swaps[receiving])/2
        mass=np.sum(mm(local,registers)**2)
        check(mass,p**3 if separate else 0.,"stored orientation and antisymmetric weight")
        # The overlap with both blank cells after the original G^T resets.
        # Registers are retained throughout. Other cells factor out.
        cleared=float(np.sum(mm(xi[None,:],registers)**2))
        expected=q*q+(0. if separate else (2*p**3)**2)
        check(cleared,expected,"blank reset with a prior registration")
        check(q,p**2+p**4,"Sk14 anchor")
        if separate:
            assert cleared < 1-mass
        print(f"both blanks correct before copying the status={cleared:.12g}")
        # Unobserved history with real intermediate registrations, starting active.
        # Common external registers are also available to the reader.
        images=[]
        for m in (0,1):
            inp=np.zeros((len(W),8))
            inp[m*dim:(m+1)*dim,:]=registers
            old=mm(W,W,inp)
            alt=mm(W,E,W,inp)
            images.append((old.ravel(),alt.ravel()))
        def inner(x,y):
            return np.sum(x*y)
        ovlp=sum(wx*wy*inner(x,y)**2 for wx,x in zip((u,v),images[0]) for wy,y in zip((u,v),images[1]))
        check(ovlp,2*u*v*(mass*math.sin(alpha))**2,"registered two-lap witness")
        if separate:
            assert ovlp>1e-4
        print(f"ordered={separate} parity one={2*p**3:.10g} antisymmetric weight={mass:.10g} two-lap old label overlap={ovlp:.10g}")
    # All higher harmonics of the original clock cannot change the sign.
    # Analytic bound using Sk12, not a test against a numerical zero.
    lam=(F(1,27)/(L+1))**L  # chi=p^2/11 < 1/27
    remainder=len(W)*lam*(2-lam)/(1-lam)**2
    lower=F(1,2*3**L)*F(1,25)  # first hidden moment > .04 in absolute value
    assert remainder<lower*F(1,10**33)
    print(f"tail / lower bound on first hidden moment < {float(remainder/lower):.5g}")

for bits in (1,2):
    probe(bits)
print("GR_closed=false")
