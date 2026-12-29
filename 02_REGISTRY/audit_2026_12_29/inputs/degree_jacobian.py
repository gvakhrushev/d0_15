"""From pinned main checkout, no edit to the repository. Run Python without -O.
Only the internal timer changes in the in-memory diagnostic. The mathematical
post-check works on actual expressions and is independent of the FD rank test.
Optional argument = path to write the JSON of exact matrices and determinants.
"""
if not __debug__:
    raise SystemExit("Run without -O or PYTHONOPTIMIZE. Verification needs assertions.")

from pathlib import Path
import functools,hashlib,subprocess,sys,json,time
import sympy as s
sha='1cc7a6992de75eafaacb1e1072604421b3f9aca2'
cert='02_REGISTRY/research/certificates/a4d_resolved_curved_stationary_e2_stationarity_deg_reduce_check.py'
orig=subprocess.check_output(['git','show',sha+':'+cert])
assert hashlib.sha256(orig).hexdigest()=='97e8a881e0c16e0179433e5eb64cf65153415285160db32b7cdb305a424c379f'
assert orig.count(b'\nWALL_SEC = 480 ')==1
program=orig.replace(b'\nWALL_SEC = 480 ',b'\nWALL_SEC = 1200 ')
ns={'__name__':'__main__','__file__':cert}
print(sha,cert,'timer 480 -> 1200 only',flush=True)
began=time.monotonic()
exec(compile(program,cert,'exec'),ns)
print('ORIGINAL_CHECKS_DONE',round(time.monotonic()-began,3),flush=True)

# Exact first derivatives by evaluation in Q plus a square-zero ideal of dimension 14.
X=ns['frees']
pt=ns['PROBE']
z=(s.S.Zero,)*len(X)
assert set(X)==set(pt) and len(X)==14
@functools.lru_cache(maxsize=None)
def dual(f):
    if f in pt:
        return pt[f],tuple(s.Integer(x==f) for x in X)
    if f.is_Rational:
        return f,z
    if f.is_Add:
        args=[dual(x) for x in f.args]
        return sum(v for v,_ in args),tuple(map(sum,zip(*(g for _,g in args))))
    if f.is_Mul:
        v,g=s.S.One,z
        for item in f.args:
            w,h=dual(item)
            g=tuple(a*w+b*v for a,b in zip(g,h))
            v*=w
        return v,g
    if f.is_Pow and f.exp.is_Integer:
        v,g=dual(f.base)
        n=int(f.exp)
        if n==0: return s.S.One,z
        if n<0: assert v!=0
        c=n*v**(n-1)
        return v**n,tuple(c*a for a in g)
    raise TypeError(f)

rows=[*ns['internal'],*ns['transverse']]
selected=list(ns['selected_internal'])
assert selected==list(range(8)) and len(rows)==20
def matrix(terms):
    jets=[dual(v) for v in terms]
    assert all(x.is_Rational and x!=0 for x,_ in jets)
    return s.Matrix([list(g) for _,g in jets])
den=[ns['S_den']**2]*14
for role,H,label in ns['TRANSVERSE_DIRS']:
    t=ns['dS_transverse'](ns['role'],ns['As'],ns['Theta'],role,H)
    num,d=s.fraction(s.together(t))
    assert dual(num)==dual(rows[len(den)]['raw'])
    den.append(d)
assert all(dual(d)[0]!=0 for d in den)
R=matrix([a['raw']/d for a,d in zip(rows,den)])
P=matrix([a['raw'] for a in rows])
Q=matrix([a['red'] for a in rows])
F=ns['Jac_int'].col_join(ns['Jac_tr'])
assert R[:14,:].is_symmetric()
assert Q!=P and R!=F and all(dual(a['red'])[0]==v for a,v in zip(rows,ns['red_int_vals']+ns['red_tr_vals']))
assert dual(ns['S'])[1]==tuple(dual(q['raw']/d)[0] for q,d in zip(rows[:14],den))
result={'revision':sha,'input':cert,'point':{str(x):str(pt[x]) for x in X},
        'selected_internal':selected,'matrices':{}}
for name,M in [('forward_step_1_50',F),('rational_exact',R),('cleared_exact',P),('reduced_exact',Q)]:
    O=M.extract(selected+list(range(14,20)),list(range(14)))
    d=O.det(method='domain-ge')
    ranks=[sub.rank() for sub in (M[:14,:],M[14:,:],O,M)]
    print(name,'internal, transverse, 8+6, all ranks',ranks,'det(8+6) != 0',bool(d!=0),flush=True)
    if not d:
        print('SINGULAR 8+6',name,'null space',O.nullspace(),flush=True)
    assert (d==0)==(ranks[2]<14)
    result['matrices'][name]={'rows':[[str(x) for x in row] for row in M.tolist()],
        'rank_internal_transverse_selected_all':ranks,'determinant_8p6':str(d)}
print('FD_NE_RATIONAL',sum(int(a!=b) for a,b in zip(F,R)))
print('first difference',next((i,j,str(F[i,j]),str(R[i,j])) for i in range(20) for j in range(14) if F[i,j]!=R[i,j]))
if len(sys.argv)>1:
    Path(sys.argv[1]).write_text(json.dumps(result,indent=1)+'\n')
print('EXACT_POSTCHECK_DONE',round(time.monotonic()-began,3),flush=True)
