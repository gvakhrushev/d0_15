"""A posteriori primal and dual bounds on the minimum in scripts/axis.py.
Use --extract in the B518 scripts directory after running lattice_spectrum.py.
Without arguments use the saved 45x45 binary64 matrices. No NumPy for verification.
The optional dyadic sensitivity analysis studies a separate idealized input.
"""
if not __debug__:
    raise SystemExit("Run without -O or PYTHONOPTIMIZE")
import os,sys,json,hashlib,contextlib,io
from pathlib import Path
from flint import ctx,acb,acb_mat,arb
ctx.prec=512
here=Path(__file__).resolve().parent
asrc=here/'axis-inputs.json'
if '--extract' in sys.argv:
    import numpy as np
    for f,h in [
        ('axis.py','4263d5edbad5a261dd05a1be0cfb5a641c1b7d101991c679396f77f89c8208c0'),
        ('disp3.py','a5b6b7df0213065443b426836c623f908de03a35fc3ddebc93a2ab44b84dc7ea'),
        ('lattice_spectrum.py','df6eb30da423887441cdc4abc7e934db3d4f8906f0709e794d5384822a87e980')]:
        assert hashlib.sha256(Path(f).read_bytes()).hexdigest()==h
    sys.path.insert(0,str(Path.cwd()))
    with contextlib.redirect_stdout(io.StringIO()):
        from disp3 import S,F
    ds,cs=F.d,F.c
    assert ds.shape==(120,4) and not np.any((ds*2)%1)
    scaled=np.rint(32*cs.real).astype(int)
    delta=np.abs(cs-scaled/32).max()
    assert delta<1e-14
    terms=[[int(i),int(j),int(k),int(scaled[i,j,k])] for i,j,k in zip(*np.nonzero(scaled))]
    src={'np':np.__version__,'max_dyadic_change':float(delta),'twice_shifts':(2*ds).astype(int).tolist(),'terms':terms,'cases':[]}
    for sp in ([1,0,0],[1,1,0],[.6,-.4,.5]):
        s=np.array(sp)/np.linalg.norm(sp)
        for q in (.2,.1):
            k=q*np.array([1,*s])
            H=S.T@F(k)@S
            a=H[:,[j for j in range(45) if j!=16]]
            b=-H[:,16]
            U,sv,Vh=np.linalg.svd(a,full_matrices=False)
            c=U.conj().T@b
            f=lambda mu:np.linalg.norm(sv*c/(sv**2+mu))
            data=dict(q=str(q),d=sp,H=[[[complex(z).real,complex(z).imag] for z in row] for row in H],bounds=[])
            for cap in (1e1,1e6):
                lo,hi=1e-14,1e3
                if f(lo**2)>cap:
                    for _ in range(200):
                        m=(lo*hi)**.5
                        if f(m*m)>cap:lo=m
                        else:hi=m
                    mu=hi**2
                else:mu=lo**2
                x=Vh.conj().T@(sv*c/(sv**2+mu))
                entry=dict(cap=int(cap),mu=float(mu),value=float(np.linalg.norm(a@x-b)/q**4),length=float(np.linalg.norm(x)))
                data['bounds'].append(entry)
                print(sp,q,entry,flush=True)
            src['cases'].append(data)
    asrc.write_text(json.dumps(src,separators=(',',':'))+'\n')
    print('Saved 6 matrices, dyadic sensitivity',len(terms),'terms',delta,flush=True)
    sys.exit()
src=json.loads(asrc.read_text())
assert len(src['cases'])==6 and __debug__
def norm(v):
    # All uses require only an upper bound, including the positive dual quotient.
    return sum((abs(v[i,0]).upper()**2 for i in range(v.nrows())),arb(0)).sqrt().upper()
def star(x):return x.conjugate().transpose()
def certify(H,mu,cap,q):
    H=acb_mat(H)
    cols=[i for i in range(45) if i!=16]
    a=acb_mat([[H[i,j] for j in cols] for i in range(45)])
    b=acb_mat([[-H[i,16]] for i in range(45)])
    M=star(a)*a
    for i in range(44):M[i,i]+=mu
    C=arb(cap)
    # We never need an enclosure for the inverse, only a finite trial vector.
    y=M.solve(star(a)*b,algorithm='approx')
    x=acb_mat([[acb(y[i,0].real.mid(),y[i,0].imag.mid())] for i in range(44)])
    # Any dual vector is legal. Use the unscaled residual to obtain a sharp bound.
    u=b-a*x
    z=norm(x)
    if not z<C:x=x*(C*(1-arb('1e-32'))/z)
    assert norm(x)<=C
    upper=norm(a*x-b)/q**4
    assert upper.is_finite()
    if norm(u)>0:
        lower=((star(u)*b)[0,0].real-C*norm(star(a)*u))/norm(u)/q**4
    else:lower=arb(0)
    if not lower>0:lower=arb(0)
    assert not upper<lower
    return {'feasible_length':norm(x).str(16),'lo':lower.str(20),'hi':upper.str(20),
            'lo_est':float(lower.lower()),'hi_est':float(upper.upper())}
def dyadic(data):
    q=arb(data['q'])
    ds=[arb(str(x)) for x in data['d']]
    dnorm=sum(x*x for x in ds).sqrt()
    v=[q]+[q*x/dnorm for x in ds]
    z=[acb(0,sum(x*y for x,y in zip(v,d))/2).exp() for d in src['twice_shifts']]
    idx=list(range(16))+[16,16]+list(range(17,21))*2+list(range(21,45))*2
    assert len(idx)==74
    w=[arb(1)]*16+[1/arb(2).sqrt()]*58
    out=[[acb(0) for _ in range(45)] for _ in range(45)]
    for i,j,k,c in src['terms']:
        out[idx[j]][idx[k]]+=z[i]*c*w[j]*w[k]/32
    a=acb_mat(out)
    assert all((a[i,j]-a[j,i].conjugate()).contains(0) for i in range(45) for j in range(45))
    return out
results=[]
for data in src['cases']:
    matrices={'binary':[[acb(*v) for v in row] for row in data['H']],'dyadic':dyadic(data)}
    q=arb(data['q'])
    for T in data['bounds']:
        cell={'direction':data['d'],'q':data['q'],**T}
        for mode,H in matrices.items():
            ans=certify(H,arb(T['mu']),T['cap'],q)
            cell[mode]=ans
            if T['cap']==10 and data['d'][1]!=0:
                assert ans['hi_est']-ans['lo_est']<1e-8
            if mode=='dyadic' and T['cap']>10:
                cell['small_mu']=certify(H,arb('1e-50'),T['cap'],q)
        results.append(cell)
        print(data['d'],data['q'],T['cap'],'%.5g'%T['value'],*(('%.12g/%.12g'%(cell[k]['lo_est'],cell[k]['hi_est'])) for k in cell if k in ['binary','dyadic','small_mu']),flush=True)
(here/'axis-bounds.json').write_text(json.dumps(results,indent=2)+'\n')
