"""Reconstruct the four starts of frame_rows.py for its second metric.
Run with --extract inside B518/scripts, then without flags anywhere (only python-flint).
"""
if not __debug__:
    raise SystemExit("Run without -O or PYTHONOPTIMIZE")
from pathlib import Path
import sys,hashlib,itertools,json,math
from flint import arb,arb_mat,ctx
d=Path(__file__).resolve().parent
p=d/'frame-inputs.json'
if '--extract' in sys.argv:
    assert hashlib.sha256(Path('frame_rows.py').read_bytes()).hexdigest()=='078a707c4658e3cbbcfe4064244b0f49b1f5054ec9634cb8a9eb5a8a7a8e7415'
    sys.path.insert(0,str(Path.cwd()))
    from frame_rows import np,sv,inner,full,minimize,metric,part1
    from scipy.optimize import brentq
    rng=np.random.default_rng(4)
    part1(rng)
    for n in range(2):
        g=metric(.5*rng.normal(size=16),[1,-1,-1,-1])
        sols=[minimize(lambda x:sv(inner(g,2.6*np.tanh(x))),rng.normal(size=4),method='Nelder-Mead',
            options=dict(maxiter=900,xatol=1e-11,fatol=1e-13)) for _ in range(4)]
    minima=[]
    for sol in sols:
        k=2.6*np.tanh(sol.x)
        row=dict(k=k.tolist(),inner=float(sol.fun),full=float(sv(full(g,k))),success=bool(sol.success))
        print(row,flush=True);minima.append(row)
    gap=float(abs(g-g.T).max());assert gap<1e-14
    G=(g+g.T)/2
    entries=[dict(near='reference',k=[2.243,-2.542,-.683,1.064])]
    for i,r in enumerate(minima):
        if all(np.linalg.norm(np.array(e['k'])-r['k'])>1e-2 for e in entries):
            entries.append(dict(near='trial-'+str(i+1),k=r['k']))
    for e in entries:
        best=None
        for ax in range(4):
            k=np.array(e['k'])
            def f(x):k[ax]=x;return np.linalg.det(inner(G,k))
            orig=k[ax]
            for w in (1e-7,1e-5,1e-3,1e-2):
                if f(orig-w)*f(orig+w)<0:
                    z=brentq(f,orig-w,orig+w,xtol=1e-15)
                    f(z);err=abs(z-orig)
                    if best is None or best['delta']>err:
                        best=dict(axis=ax,delta=float(err),freq=k.tolist(),sigma=float(sv(full(G,k))))
                    break
        print(e['near'],best,flush=True)
        e['bracket']=best
    p.write_text(json.dumps(dict(raw=g.tolist(),gap=gap,g=G.tolist(),minima=minima,seeds=entries),indent=2)+'\n')
    sys.exit()

ctx.prec=256
src=json.loads(p.read_text())
assert src['gap']==0.0 and src['raw']==src['g']
J=range(4);A=range(28)
g=arb_mat(src['g'])
assert g==g.transpose()
def lead(M,n):
    return arb_mat([[M[i,j] for j in range(n)] for i in range(n)]).det()
def sign(x):
    assert x>0 or x<0,x
    return 1 if x>0 else -1
ps=[1]+[sign(lead(g,n)) for n in range(1,5)]
assert sum(x==y for x,y in zip(ps,ps[1:]))==1
P=list(itertools.combinations(J,2))
W={(r,i,j):{} for r in J for i in J for j in J}
for r in J:
    for t,(i,j) in enumerate(P):
        W[r,i,j][6*r+t]=1;W[r,j,i][6*r+t]=-1
v={}
for r,i,t in W:
    v[r,i,t]={a:c*g[m,t] for m in J for a,c in W[r,i,m].items()}
X=arb_mat(28,28)
for r,t,m in itertools.product(J,repeat=3):
    for a,x in v[r,r,m].items():
        for b,y in W[t,m,t].items():X[a,b]+=x*y
    for a,x in v[t,r,m].items():
        for b,y in W[r,m,t].items():X[a,b]-=x*y
def inside(k):
    Q=arb_mat(28,28)
    for r,t in itertools.permutations(J,2):
        for j,u in ((t,k[t].cos()*2),(r,-(k[r]/2).tan()*k[t].sin())):
            for a,x in v[r,r,j].items():Q[a,24+t]+=x*u
            for a,x in v[r,t,j].items():Q[a,24+r]-=x*u
    return (X+X.transpose())/2+(Q+Q.transpose())/4
def outside(k):
    s=[x.sin() for x in k];C=[(x/2).cos()**2 for x in k]
    R=arb_mat(16,28)
    for n,m,t in itertools.product(J,repeat=3):
        for a,x in W[t,n,t].items():R[4*n+m,a]+=s[m]*x
        for a,x in W[m,n,t].items():R[4*n+m,a]-=s[t]*x
    out=arb_mat(17,28)
    for n,m in itertools.product(J,repeat=2):
        i=4*n+m
        for a in A:out[i,a]=R[i,a]*2
        out[i,24+n]+=C[n]*s[m]
        if m==n:
            for a in A:out[i,a]-=sum(R[5*t,a] for t in J)
            for t in J:out[i,24+t]-=C[n]*s[t]
    for t in J:out[16,24+t]=-s[t]*(sum(C)-C[t])
    h=max(J,key=lambda i:float(abs(s[i])))
    assert abs(s[h])>arb('1e-9') and all(abs(s[h])>abs(s[t]) for t in J if t!=h)
    return out/abs(s[h])
def test(row):
    t=row['bracket'];axis=t['axis'];rs=t['freq']
    freq=[arb(x) for x in rs]
    w=arb(2)**(-40)
    def move(d):
        f=freq.copy();f[axis]+=d;return f
    assert all(abs(x)+w<arb('2.6') for x in freq)
    lo,hi=inside(move(-w)).det(),inside(move(w)).det()
    assert sign(lo)==-sign(hi)
    box=move(arb(0,w))
    F=arb_mat(inside(box).tolist()+outside(box).tolist())
    M=arb_mat([[x.mid() for x in r] for r in F.tolist()])
    assert (M.nrows(),M.ncols())==(45,28)
    err=sum(abs(x).upper()**2 for r in (F-M).tolist() for x in r).sqrt().upper()
    assert err<arb('1e-8')
    # Prove a lower bound using all leading minors, and an upper bound
    # using a negative determinant (some eigenvalue below the threshold).
    H=M.transpose()*M
    def shift(t):
        B=arb_mat(H)
        for i in A:B[i,i]-=t*t
        return B
    trial=round(1e6*t['sigma'])
    L=arb(trial-1)/10**6;U=arb(trial+1)/10**6
    shifted=shift(L)
    assert all(lead(shifted,i)>0 for i in range(1,29))
    assert shift(U).det()<0
    assert L>0
    b=dict(case=row['near'],frequency=rs,axis=axis,radius='2^(-40)',det_left=lo.str(12),det_right=hi.str(12),
        frobenius_error_upper=str(err),lo=(L-err).str(16),hi=(U+err).str(16),
        lower_micro=trial-2,upper_micro=trial+2)
    print(row['near'],b['det_left'],b['det_right'],b['lo'],b['hi'],flush=True)
    return b
bounds=[test(row) for row in src['seeds']]
assert len(bounds)==4
for x,y in itertools.combinations(bounds,2):
    assert any(abs(arb(u)-v)>arb('1e-3') for u,v in zip(x['frequency'],y['frequency']))
    assert x['lower_micro']>y['upper_micro'] or y['lower_micro']>x['upper_micro']
(d/'frame-bounds.json').write_text(json.dumps(dict(metric_minor_signs=ps,bounds=bounds),indent=2)+'\n')

if '--compare' in sys.argv:
    sys.path.insert(0,str(Path.cwd()))
    from frame_rows import np,inner,outer
    for row in src['seeds']:
        k=np.array(row['bracket']['freq'])
        vec=[arb(q) for q in k.tolist()]
        def raw(M):return np.array([[float(x) for x in r] for r in M.tolist()])
        g0=np.array(src['g'])
        delta=max(np.max(abs(raw(inside(vec))-inner(g0,k))),np.max(abs(raw(outside(vec))-outer(k)/max(abs(np.sin(k))))))
        print('Agreement on entries at center',row['near'],delta)
        assert delta<1e-13
