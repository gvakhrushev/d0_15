"""Short replay of the two distinct information assumptions in section 7.7a.
Uses the same execution and equations as the long replay. Run with Python -B.
"""
from fractions import Fraction as F
from math import factorial, isqrt
from pathlib import Path
import sys

import numpy as np
from scipy.linalg import block_diag
from scipy.spatial.distance import pdist

sys.path.insert(0, str(Path(__file__).resolve().parent / "2026-12-18"))
import check_gr_execution as gr
from check_gr_execution import p, a, product, close, need


def certify_intervals():
    # Evaluate cos(2k theta) by the Chebyshev recurrence in Z[p].
    # The very small differences are bounded analytically from both
    # sides, never obtained by subtracting two machine logarithms.
    den = 10**180
    low = F(isqrt(5*den**2)-den, 2*den)
    high = low+F(1, 2*den)
    need(F(618, 1000) < low < high < F(619, 1000), "positive root")
    def cos_interval(k):
        old, now = (1, 0), (-1, 2)
        for _ in range(1, k):
            u, v = now
            old, now = now, (4*v-2*u-old[0], 4*u-6*v-old[1])
        return sorted([now[0]+now[1]*x for x in (low, high)])
    def tail(L, j, gap, c):
        r = (F(35, 1000)/(j*L+1))**L
        return 64*r/((1-r)*gap*c)
    L = 114
    gap2 = (16*low-8)*(2-2*high**4)+(16-24*high)*(2-2*high**2)
    need(gap2 > 1, "second moment differs at d=4")
    need(tail(L, 2, gap2, F(1, 2*3**(2*L))) < F(1, 10**300),
         "different spectral prices at 114 stages")
    L = 132
    c4, d4 = cos_interval(2)
    # cos(6 theta)-cos(2 theta)=4x(x^2-1), x=2p-1.
    x, y = 2*low-1, 2*high-1
    lower = 8*d4**4*(1-c4**2)**2*4*x*(1-y*y)
    upper = 8*c4**4*(1-d4**2)**2*4*y*(1-x*x)
    need(c4 < d4 < 0 and F(196, 1000)<lower<upper<F(197, 1000),
         "exact first moment difference")
    ang = cos_interval(L//2)
    need(F(99, 100) < ang[0] < ang[1] < 1, "clock sign")
    r = tail(L, 1, lower, ang[0])
    need(r < F(1, 10**469), "remaining windings of the shorter clock")
    # 13 exp(-beta)>13/3, 33 is sufficient for the upper coefficient.
    # 2L*32 temporal dimensions, both Hodge degrees.
    small = 8*ang[0]*lower*(1-r)*F(13,3)*(low*low/11)**L
    large = 8*ang[1]*upper*(1+r)*33*(high*high/11)**L
    small /= factorial(L)*425*64*2*high**2
    large /= factorial(L)*359*64*2*low**2
    need(F(1, 10**421) < small < large < F(1, 10**419),
         "strict full price difference, shorter clock")
    print("Certified by integer inequalities: 114-stage second gap survives; "
          "132-stage old-order difference has magnitude strictly between 1e-421 and 1e-419")


def old_comparison(axis):
    """The common 100-command comparison of gr.twin_literal()."""
    G = np.array([[a, -p], [p, a]])
    t, l, s = 8, 4, 1
    def inv(i):
        return [(0, i), (-1, i), (0, i)]
    def pulse(i, j):
        return [(-1, i), (j, i), (-1, i), (s, i)]+inv(i)+[(j, i)]+inv(i)+[(s, i)]
    def plane(i):
        rot = np.eye(4)
        ids = [0, i//4]
        rot[np.ix_(ids, ids)] = np.linalg.matrix_power(G, 4)
        return rot
    other = t+l-axis
    order = [axis, other, other, axis]*2
    word = [(-1, s)]+sum((pulse(i, t+l-i) for i in order), [])+inv(s)
    W = product(plane(other), plane(axis))
    C = product(W.T, np.diag([-1., 1., 1., -1.]), W)
    P = np.diag([-1., 1., 1., 1.])
    frame = np.kron(G, np.eye(4))
    N = product(frame.T, block_diag(np.eye(4), product(P, C, P, C)), frame)
    return word, N


def shorter_word_comparison(word, N):
    """Remove both commuting conjugations from Pa3 and its inverse.
    Count each active and archive arrow of both new words afresh.
    """
    G = np.array([[a, -p], [p, a]])
    base = np.kron(np.eye(8), np.kron(G[:, :1], G[:, :1]))
    sym = gr.paired_links(4)[-1]
    seed = np.array([bin(i).count("1") % 2 for i in range(64)])
    trials, traces, lists = [], [], []
    for flag in (False, True):
        M, _, _, ops = gr.paired_receipt_letters(4, N, flag, False, word, True)
        # H starts after 8+100+3 instructions. The left and right
        # reversible masks commute through a G on a different wire.
        start = 8+len(word)+3
        drop = {start+i for i in (6, 8, 12, 16)}
        zprime = np.eye(32)[[x ^ (4 if x & 2 else 0) for x in range(32)]]
        for j in drop:
            close(ops[j], zprime, "only the commuting masks are removed")
        selected = [A for j, A in enumerate(ops) if j not in drop]
        lists.append(selected)
        columns = [base[:, :1]]
        for _ in range(10):
            columns.append(product(M, columns[-1]))
        carrier = np.hstack(columns)
        U = np.eye(len(M))
        past, check = [sym], [carrier]
        color = seed.copy()
        gross = count = 0
        for A in selected:
            U = product(A, U)
            past.append(product(U, sym))
            check.append(product(U, carrier))
            joint = np.kron(G, A)
            i, j = np.nonzero(joint)
            power = np.rint(2*np.log(abs(joint[i, j]))/np.log(p)).astype(int)
            close(p**(.5*power), abs(joint[i,j]), "integer half exponents")
            new = np.full_like(color, -1)
            new[i] = color[j] ^ (power%2)
            need(np.all(new >= 0) and np.all((new[i]^color[j]) == power%2),
                 "exactly the same colors on both ports")
            units = power+4+new[i]+color[j]
            need(np.all(units%2 == 0) and min(units)>0, "positive integer work")
            count += len(units)
            gross += int(sum(units)//2)
            color = new
        close(color, seed, "same seam")
        close(U, M, "unchanged monodromy")
        need((len(selected), count, gross) == (132, 22016, 79232), "literal recalculated cost")
        data = np.stack(check).reshape(len(check), -1)
        min_gap = min(pdist(data, "chebyshev"))
        need(min_gap > .07, "each contiguous deletion changes a required coherent return")
        traces.append(np.trace(U))
        trials.append(np.stack(past))
    close(trials[0], trials[1], "identical vectors on all symmetric inputs at every step")
    changed = [i+1 for i, (u,v) in enumerate(zip(*lists)) if np.any(u!=v)]
    need(changed == [110], "one actual changed operation")
    print("132 stages, 22016 arrows, gross 79232; only operation 110 differs; traces", list(map(float,traces)))
    return np.array(traces)


def all_live_names():
    """Full root access by ordinary readings of one occupied pair.
    The extra work rotation is compiled in the same comparison, on
    the two previously named addresses 2 and 3. There is no padding.
    """
    G = np.array([[a, -p], [p, a]])
    L = 138
    need(F(64*4*3**(2*L),1)*(F(35,1000)/(2*L+1))**L < F(1,10**300),
         "second harmonic remains separated at 138")
    base, N = old_comparison(4)
    def turn(inverse):
        return [(0,4),(-1,4),(0,4)] if inverse else [(-1,4)]
    def address(inverse):
        return sum((turn(i^inverse)+[(c,4)] for i,c in zip((0,1,0,1),(8,1,8,1))), [])
    word = base[:1]+address(False)+base[1:-3]+address(True)+base[-3:]
    R = np.eye(4)
    R[2:,2:] = np.linalg.matrix_power(G,4)
    change = np.kron(np.eye(2),R)
    Nnew = product(change.T,N,change)
    need(min(abs(Nnew[:,0])) > .06, "all work/status names genuinely present")
    gr.sharp_literal(word,Nnew,4)
    # The verifier reads actual outputs; it never initializes a spare
    # input. No basis other than the name basis is used in either call.
    entry = np.zeros(32)
    entry[:4] = [p,a*p,a*p,p*p]
    seen = []
    for flag in (False,True):
        U = gr.sharp_writer(Nnew,flag)
        first = product(U,entry[:,None])[:,0]**2
        second = product(U**2, first[:,None])[:,0]
        need(min(second) > .0027, "all 32 paid names have positive mass on the real start")
        need(min((U[:,3]**2)*first[3]) > 1.e-6, "the single previous name (0,o,11) suffices")
        seen.append(second)
        # Both port labels also have positive weight, and after
        # the two inspections their columns span the full stage.
        env = np.linalg.matrix_power(G,L)
        ports = product(env**2, (env[:,0:1])**2)[:,0]
        need(min(ports)>.001 and min(np.kron(ports,second))>0, "both actual entry sectors")
        close(product(U.T,U),np.eye(32),"unitary work on all live columns")
        # The active test is fixed at every stage, together with the
        # whole live space. All future depth formulas reduce to G^j.
        E = P = np.diag([1.,0.])
        X = P-E
        reject = np.eye(2)-P
        for rotation in (G,env):
            test = product(rotation.T,reject,rotation)
            C = product(X,test,X)
            close(np.trace(C-product(C,C)),0.,"epsilon on all work copies")
        for j in (1,2,3,L-1,L,L+1,2*L,2*L+1):
            A = np.linalg.matrix_power(G,j)
            sign = product(P,A.T,2*P-np.eye(2),A,P)
            close(sign, np.cos(2*j*gr.ALPHA)*P, "effect of the future admission on every old name")
            close(2*a*a*p*p*np.sum((sign-sign[0,0]*P)**2),0.,"tag at positive depth")
        close(product(P,G.T,reject,G,P),p*p*P,"same absolute return effect")
    close(seen[0],seen[1],"same entire distribution at both inspections")
    print("All names: 32/32 work, both ports; least second mass",min(seen[0]),
          "port weights",ports.tolist(),"both admission defects vanish")


def full_probe_limit():
    """Which extra question excludes the two unequal sources?
    One allowed reading on the work, no change of basis on z or tapes.
    Compute *unconditional* masses from the one h in the field block.
    """
    G = np.array([[a,-p],[p,a]])
    h = np.zeros(64)
    h[:4] = np.kron(G[:,0],G[:,0])
    U = gr.paper_record(0.,0.,1,True)[0]
    trials = [U]+[gr.twin_block(0.,0.,c)[0] for c in (False,True)]
    # A returned sign of a working answer differs from a sign of an
    # environment admission. The environment cancels on the former.
    lam = 4*p**3*(1-(1-2*(p**2+p**4))**2)
    e_raw = 8*p**3*lam*(1-lam)
    close(np.trace(U),4*p*8-4*lam/p,"reference first trace from the fresh verdict")
    for V in trials:
        z = product(V, h[:, None])[:, 0]
        close(np.sum(z[32:]**2),lam,"actual raw verdict on the old start")
        for mask in ((np.arange(64) >= 32), ((np.arange(64) & 1) == 0), ((np.arange(64) & 2) == 0)):
            y = product(V.T, ((1.-2.*mask)*z)[:, None])[:, 0]
            close(np.sum(y*y),1.,"both successful raw action branches")
            close(np.sum(h*y),1-2*lam,"old record expectation of the returned answer")
            v_err = y-h*(np.sum(h*y))
            close(2*a*a*p*p*(np.sum(v_err**2)),e_raw,"golden error of this question")
            # Direct reconstruction of the component of v_perp after
            # admitting both copies. No appeal to the reduced formula.
            out = a*p*(np.kron(h,y)-np.kron(y,h))
            close(np.sum(out**2),e_raw,"projection of the two actual replicas")
    need(0.10428 < e_raw < 0.10429,"requiring all tag errors zero rejects Sk10")
    print("Working answer, Sk10 and Pa4, raw status 1",lam,"nonzero tag error",e_raw)
    grid = np.array([[1.]])
    for _ in range(3):
        grid = np.kron(grid,np.vstack([np.eye(2),G.T]))
    joint = []
    third = []
    for V in trials:
        first = product(V,h[:,None])[:,0]
        # Each row of the grid is one allowed outcome of an experiment.
        # Comparing rows never sums over mutually exclusive settings.
        paths = []
        for j in (0,1):
            k = (8*j+np.arange(8))*4+3*(1-j)
            amplitude = product(grid,first[k,None])[:,0]
            sec = product(V[:,k],grid.T)*amplitude[None,:]
            paths.append(sec**2)
        Y = np.column_stack(paths)
        need(np.min(Y.max(axis=1)) > 1.e-5, "fully reachable on the two common calls")
        joint.append(Y)
        third.append(V**2)
    for i in (1,2):
        close(joint[0],joint[i],"all intermediate masses in the chosen two-call protocol")
        # Maximal joint discrepancy for a single old record, follow-up
        # question and allowed setting, before dividing by any mass.
        gap = np.max(abs(third[i]-third[0])*joint[0].max(axis=1)[None,:])
        need(gap > 1.e-4, "the follow-up sharp question is genuinely stronger")
        print("Two calls on 64 names: same masses, max difference at next read against Sk10",float(gap))


if __name__ == "__main__":
    certify_intervals()
    all_live_names()
    full_probe_limit()
    orders = []
    for axis in (4, 8):
        word, N = old_comparison(axis)
        gr.sharp_literal(word, N, axis)
        orders.append(shorter_word_comparison(word, N))
    gap = orders[0]-orders[1]
    close(gap, [-.19699807002002556, .19699807002002556], "opposite old-order differences")
    coefs = gr.thermal_coefficients(96)[0]
    for n in (1, 2):
        gr.sharp_access(n)
    gr.sharp_field(np.zeros(2), coefs, report=True)
    gr.repeated_centres(np.zeros(2), coefs, report=True)
    for control in (False, True):
        weights, _ = gr.twin_slope(np.zeros(2), coefs, control, check=True)
        residual = 1/3 - 1.5*np.dot(weights, (np.array([1.,7.])/15)**2)
        close(residual, 8*(weights[0]-1)/25, "same physical metric probe")
        print("tau^2 E00 on the old solution:", float(residual))
    gr.reserve_derivative(np.zeros(2), gr.reserve_check(), report=True)
    print("Finite checks complete. Physical status unchanged. GR_closed=false.")
