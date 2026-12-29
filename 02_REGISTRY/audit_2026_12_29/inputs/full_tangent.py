"""Verify the mean of the second-order coframe source on the whole flat kernel.
Reads only the three pairs of physical vectors via the separate mixed_modes control.
No upstream Hessian, gauge routines, Fourier transform or differentiation used.
All matrix entries and contractions are Python integers. Exact rank over Q.
"""
if not __debug__:
    raise SystemExit("Run without -O or PYTHONOPTIMIZE")
import contextlib,io,itertools,json,math
import numpy as np
from sympy import Matrix
with contextlib.redirect_stdout(io.StringIO()):
    from mixed_modes import M,pairs,eta,sign,comp,R,Z,I

def qmap(X):
    result=Z(*X.shape)
    for a,b in pairs:
        i,j=comp(a,b)
        result[...,a,b]=-sign((i,j,a,b))*eta[j]*X[...,i,j]
        result[...,b,a]=-result[...,a,b]
    return result

def build(sig):
    # h,A on the forty basis directions at an origin. For each edge of
    # a loop include its relative character and sign under inversion.
    h=Z(40,4,4)
    h[:16]=np.eye(16,dtype=object).reshape(16,4,4)
    A=Z(40,4,4,4)
    gauge=Z(40,10)
    for r in R:
        for j,(a,b) in enumerate(pairs):
            k=16+6*r+j
            A[k,r,a,b]=1
            A[k,r,b,a]=-eta[a]*eta[b]
            gauge[k,j]=1-sig[r]
            gauge[4*r:4*r+4,j]=A[k,r,:,r]
        gauge[4*r:4*r+4,6:]=(sig[r]-1)*I

    Q=Z(40,40) # f(x)=x^T Q x is twice the quadratic action per site
    B=Z(40,40,4,4) # x^T B x is twice its quadratic *coframe Euler source*
    for r,s in pairs:
        a,b=comp(r,s)
        ori=sign((r,s,a,b))
        edge=[A[:,r],sig[r]*A[:,s],-sig[s]*A[:,r],-A[:,s]]
        L=ori*qmap(sum(edge))
        # First leg indexed by basis i, second by basis j. The quadratic
        # coefficient of 2*skew(plaquette) is a sum of commutators.
        K=ori*qmap(sum(U[:,None]@V[None,:]-V[None,:]@U[:,None] for U,V in itertools.combinations(edge,2)))
        B[:,:,a,:]+=K[:,:,:,b]+2*(L@h[:,b,:].T).transpose(0,2,1)
        B[:,:,b,:]+=K[:,:,a,:]+2*(L.transpose(0,2,1)@h[:,a,:].T).transpose(0,2,1)
        Q+=K[:,:,a,b]+2*(L[:,:,b]@h[:,a,:].T+L[:,a,:]@h[:,b,:].T)
    # Hessian of the ordinary quadratic action
    assert not ((Q+Q.T)%2).any()
    H=(Q+Q.T)//2
    phys=[v for k,v in M if k==sig]
    n=len(phys)
    if sig==(1,1,1,1):
        basis=np.eye(40,dtype=object)[:,:16]
        assert not H[:16].any()
    else:
        basis=np.column_stack([gauge]+phys)
    d=basis.shape[1]
    assert not (H@basis).any()
    assert Matrix(basis.tolist()).rank()==d==40-Matrix(H.tolist()).rank()
    # The three doubled physical pairs contribute 4 times the ordinary
    # coefficients. Check every one of the sixteen mean Euler components.
    wanted=Z(d,d,4,4)
    if n:
        assert n==2 and d==12
        j=sig.index(-1,1)
        for k in [10,11]:
            wanted[k,k]=32*np.outer(I[j]-I[0],I[j]+I[0])
    for i,j in itertools.product(R,repeat=2):
        C=basis.T@B[:,:,i,j]@basis
        assert (C+C.T==wanted[:,:,i,j]).all()
    return {'character':sig,'kernel':d,'selected':n,'rank':40-d,
            'quadratic_pairs':d*(d+1)//2,'components_checked':16}

data=[build(s) for s in itertools.product([1,-1],repeat=4)]
totals={k:sum(z[k] for z in data) for k in ('kernel','selected','rank','quadratic_pairs')}
assert totals['kernel']==172 and totals['selected']==6 and totals['rank']==468
# Different characters give no mixed contribution at zero momentum.
chi=np.array([[math.prod(w for j,w in enumerate(sig) if x>>j&1) for x in range(16)]
            for sig in (z['character'] for z in data)],dtype=object)
assert (chi@chi.T==16*np.eye(16,dtype=object)).all()
totals['cross_sector_pairs']=172*173//2-totals['quadratic_pairs']
print(json.dumps({'per_sector':data,'total':totals,
                  'mean_00_physical_unit':[-2]*6,'other_166_in_radical':True},indent=2))
