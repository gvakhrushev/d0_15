"""Stress (C1) on existing histories, without assuming diagonal transitions."""
from itertools import product
from fractions import Fraction
import numpy as np


def matmul(x,y):
    # Use explicit index contraction, including when the inner dimension is zero.
    z = np.einsum('ij,jk->ik',x,y,optimize=False)
    assert np.isfinite(z).all()
    return z


def check_windows():
    rng = np.random.default_rng(608250)
    trials = tight = 0
    regimes = ("exact", "loss", "mix", "mixed-loss", "weak-mix")
    for d, regime, keep_names in product((2,4,7,11),regimes,(False,True)):
        ident = np.eye(d,dtype=complex)

        def rotation():
            a = rng.normal(size=(d,d))+1j*rng.normal(size=(d,d))
            return np.linalg.qr(a)[0]

        for _ in range(7):
            # Columns are absolute correct-history amplitudes by initial name.
            x = ident.copy()
            nominal = np.arange(d)
            active = np.ones(d,dtype=bool)
            for t in range(6):
                gate = rng.permutation(d)
                U = ident[gate.argsort(),:]
                if regime=="exact":
                    T=U
                elif regime=="loss":
                    T=U*rng.random(d)
                elif regime=="mix":
                    T=rotation()
                elif regime=="mixed-loss":
                    T=matmul(rotation()*rng.random(d),rotation())
                else:
                    T=(1-1e-4)*U+1e-4*rotation()
                assert np.linalg.norm(T,2) < 1+1e-12
                # Projectors are in the physical coordinates, not the initial labels.
                following = rng.integers(0,2,size=d).astype(bool)
                if t==5:
                    following[:]=True
                now = active[nominal]
                nominal = gate[nominal]
                then = following[nominal]
                wait = now & ~then
                stay = now & then
                R = matmul(x[:,now],x[:,now].conj().T)
                assert np.linalg.eigvalsh(np.diag(active.astype(float))-R)[0]>-1e-11
                before = np.sum(abs(x)**2,axis=0)
                y = matmul(T,x)
                # Retain only histories with the right timing. Optionally also the
                # prescribed names on active returns. Never normalize inside a run.
                y *= (following[:,None]==then[None,:])
                if keep_names:
                    y[:,then] *= (np.arange(d)[:,None]==nominal[then][None,:])
                error = 1-np.sum(abs(y)**2,axis=0)
                assert (error>=1-before-1e-12).all()
                x,active_old,active = y,active,following
                L = T*(~following[:,None])*active_old[None,:]
                F = matmul(L.conj().T,L)
                spectrum = np.linalg.eigvalsh(F)
                for z in (2**-20,0.5,0.9):
                    unit=-np.log1p(-z)
                    got=-np.sum(np.log1p(-z*spectrum))
                    assert abs(got+np.linalg.slogdet(ident-z*F)[1])<2e-12
                    discrepancy=(got-wait.sum()*unit)/unit
                    lower=-z/(1-z)/unit*error[wait].sum()
                    upper=error[stay].sum()
                    assert lower-1e-10 <= discrepancy <= upper+1e-10
                    if regime=="exact":
                        assert abs(discrepancy)<1e-10 and abs(error).max()<1e-10
                        tight+=1
                    trials+=1
    print('C1: windows d=2,4,7,11, 5 regimes, times with/without name filter,',
          trials,'comparisons,',tight,'exact')


def conditions():
    # Coherent input unchanged with an extensive missing norm on its complement.
    for d in (2,16,512,16384):
        a=Fraction(1,2)
        diagonal=a+(1-a)/d
        off=(1-a)/d
        assert diagonal+(d-1)*off==1
        norm=diagonal**2+(d-1)*off**2
        assert d*(1-norm)==(d-1)*(1-a*a)
        err=(d-1)*off**2/norm
        assert err==(1-a)**2*(d-1)/(d**2*(a*a+(1-a*a)/d))
        assert err<=Fraction(1,d)
        print('C2: d=%d, preserved uniform input, missing trace %s, conditional error %.8g' %
              (d,d*(1-norm),float(err)))
    # Same full transfer and same number of active names, different individual times.
    I=np.eye(2)
    swap=I[::-1]
    P=np.diag([1,0])
    assert np.array_equal(swap@swap,I) and np.array_equal(P@swap@P,np.zeros((2,2)))
    assert np.array_equal(P@I@P,P)
    print('two swaps: same final delivery, first-time test on name 0 is different')
    # Extra active modes are priced even if the experiment never encounters them.
    T=np.array([[1,0],[0,1]])
    assert (T @ np.array([1,0])==np.array([1,0])).all()
    assert np.trace(T.T @ (np.eye(2)-P) @ T)==1
    print('one unseen extra active input changes the archive rank by 1')
    # A many-to-one reset before T, not implementable by a contraction
    # on the original two unit vectors without losing probability.
    P3=np.diag([1,1,0])
    T3=np.eye(3)[[0,2,1]]
    G=np.diag([2,0,0])
    F=P3@T3.T@(np.eye(3)-P3)@T3@P3
    assert np.trace(P3@T3@G@T3.T)==2 and np.trace(F)==1
    assert np.linalg.eigvalsh(P3-G)[0]<0
    print('reset to the same name: ranks 2 and 2, occupied mass 2, delayed rank 1')


if __name__=='__main__':
    check_windows()
    conditions()
