"""Separate diagnostic variants. Keeps the failed inputs as regression cases.
Not an update to the official certificates, their expected outputs, or ledger.
Run from pinned checkout with Python 3.11+ and SymPy 1.14.
"""
if not __debug__:
    raise SystemExit("Run without -O or PYTHONOPTIMIZE")
import io,sys,hashlib,tempfile,difflib,subprocess
from pathlib import Path
sources=[
('affine_translation_curvature_action_completion','93801883650f3e90ee5d99cce28fa6e32c163f662a374e8626c9bd205f5ce1f7',
's = sp.Matrix([-2, 0, 4, 1])',
'''old_s = sp.Matrix([-2, 0, 4, 1])
check("ORIGINAL_LORENTZ_SQUARES_COLLIDE",
      (t.T * ETA * t)[0] == (old_s.T * ETA * old_s)[0] == -13)
check("ORIGINAL_ORBIT_RETAINED",
      t + M_LOX*M_LOX.inv()*(old_s-t) == old_s)
s = sp.Matrix([-2, 0, 4, 2])''','SINGLE-PLAQUETTE-AFFINE-TRANSLATION-SCALAR-NOGO-IN-CONTINUOUS-CLASS'),
('affine_relative_solder_action_completion','77ae9416944b70ec530a2b714e59eadd21e4000ee3f1d8687cf8fbc8f94bef97',
'delta_selector == sp.Rational(2, 3) * (lam - 1),',
'''sp.Poly(delta_selector - sp.Rational(2, 3) * (lam - 1),
            lam, domain=sp.QQ).is_zero,''','AFFINE-RELATIVE-SOLDER-COMPLETION-OVERQUOTIENTS-EDGE-DIAGONAL'),
('checkerboard_nonlinear_lift_obstruction','df07c0caaab739c90ec856f40c196a4ac1865d67179287ff3c8c86d581b6fc30',
'''    check("SECOND_ORDER_SOURCE_PATTERN_" + tag,
          source == (alpha**2 + beta**2) * EXPECTED_PATTERN)''',
'''    check("SECTOR_AXES_" + tag, signs[0] == -1 and signs.count(-1) == 2)
    j = signs.index(-1, 1)
    perm = list(range(4))
    perm[j], perm[1] = perm[1], perm[j]
    P = I4[:, perm]
    expected = (alpha**2 + beta**2) * EXPECTED_PATTERN.reshape(4, 4)
    def discrepancy(template):
        return [i for i, term in enumerate(source - template.reshape(16, 1))
                if not sp.Poly(term, alpha, beta, domain=sp.QQ).is_zero]
    check("ORIGINAL_AXIS_CONTROL_" + tag,
          discrepancy(expected) == {1: [], 2: [1,2,4,5,8,10],
                                    3: [1,3,4,5,12,15]}[j])
    check("SECOND_ORDER_SOURCE_PATTERN_" + tag,
          discrepancy(P * expected * P.T) == [])''','RESULT: every real physical quotient-null plane')]
here=Path(__file__).resolve().parent
with tempfile.TemporaryDirectory() as td:
    diff=''
    for name,h,old,new,tag in sources:
        p=Path('02_REGISTRY/research/certificates')/('a4d_'+name+'_check.py')
        s=p.read_text()
        assert hashlib.sha256(p.read_bytes()).hexdigest()==h and s.count(old)==1
        t=s.replace(old,new)
        diff+=''.join(difflib.unified_diff(s.splitlines(True),t.splitlines(True),'a/'+str(p),'b/'+str(p)))
        q=Path(td)/p.name
        q.write_text(t)
        print('diagnostic variant',name,'base',h,'trial',hashlib.sha256(q.read_bytes()).hexdigest(),flush=True)
        res=subprocess.run([sys.executable,'-I','-B',q.name],cwd=td,capture_output=True,text=True)
        print(res.stdout,end='')
        if res.stderr:print(res.stderr,end='')
        assert res.returncode==0 and tag in res.stdout and p.read_text()==s
    (here/'symbolic-variants.diff').write_text(diff)
    print('3/3 diagnostic variants completed. Original verdicts unchanged.')
