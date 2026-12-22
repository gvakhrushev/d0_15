"""D0 #461. Recheck of the old comparison on its own reachable inputs.

Run from the repository root, without -O. Uses the pinned #334 block and
its two tape cells, not a new preparation of either working direction.
--fields compares all 74 components through the original scene on three meshes.
"""
import math
import sys
import numpy as np
from check_paid_trace import c, mm, close, step

if not __debug__:
    raise SystemExit("Run without -O")

p, a = c.p, c.a
L, q0 = c.PERIOD, c.anchor
assert L == 18
G = np.array([[a, -p], [p, a]])
H = [np.diag([1., 0.]), np.diag([0., 1.])]
I = np.eye(4)
T = (G.T[::-1], G.T)
wire = sum(np.kron(np.kron(H[i], I), np.kron(T[i], T[i])) for i in (0, 1))
v = np.array([a, p])
initial = np.kron(np.eye(8)[:, 0], np.kron(v, v))
indices = [0, 1, 4, 5]
J = I[:2, :2]
BASIS = [np.kron(h, I) for h in H]

def col(A, x):
    return np.einsum("ij,j->i", A, x)

def density(Y):
    return mm(Y, Y.T)

def turn(V):
    return mm(wire, np.kron(V, I))

def block(q):
    # Reconstruct M and the actual forward calibration. Compare to #334.
    o = I[0]
    y = np.array([1-2*q, 2*np.sqrt(q*(1-q)), 0., 0.])
    P, E = np.outer(o, o), np.outer(y, y)
    Z = I-2*P
    port = np.kron(G, I)
    def compare(Q):
        return mm(port.T, np.kron(H[0], Z)-np.kron(H[1], I-2*Q), port)
    M, M0 = compare(E), compare(P)
    N = mm(M0.T, M)
    ref, single, expected = c.second_word(q)
    close(N, expected, "Sk8 including all work names")
    close(turn(N), ref, "complete calibrated tape word")
    close(turn(M), single, "unreturned comparison")
    return M, M0, N, [P, E, mm(Z, E, Z)]

def change(signs=(1, 1), angle=0.):
    # Neutral response B. It may rotate both unused working names in port 1.
    R = np.eye(8, dtype=np.result_type(float, angle))
    for b, sign in enumerate(signs):
        R[4*b:4*b+2, 4*b:4*b+2] *= sign
    co, si = np.cos(angle), np.sin(angle)
    R[6:, 6:] = [[co, -si], [si, co]]
    return R

def machine(q, signs=(1, 1), angle=0.):
    M, M0, _, _ = block(q)
    return turn(mm(change(signs, angle), M0.T, M))

def report(Y, b, effects):
    # The reported quantities are joint masses, without division by a rare event.
    A = density(Y)
    return np.array([np.trace(mm(BASIS[1-b], A))]+[
        np.trace(mm(np.kron(H[b], f), A)) for f in effects])

def histories(word):
    # No intermediate work measurement. At the last cut read the port,
    # optionally the event that the two tape cells disagree.
    state = initial
    for n in range(3):
        if n:
            state = col(word, state)
        for b in range(2):
            if n == 0 and b:
                continue
            Y = mm(BASIS[b], state.reshape(8, 4))
            yield (n, b, False), Y
            if n == 2 and b == 1:
                Z = Y.copy()
                Z[:, (0, 3)] = 0
                yield (n, b, True), Z

def drift(q, B, depth):
    M, M0, _, effects = block(q)
    R = mm(B, M0.T)
    word, idle = turn(mm(R, M)), turn(mm(R, M0))
    bad = np.zeros(depth+1)
    for (_, b, _), Y in histories(word):
        old = report(Y, b, effects)
        for m in range(1, depth+1):
            Y = col(idle, Y.ravel()).reshape(8, 4)
            bad[m] = max(bad[m], np.max(np.abs(report(Y, b, effects)-old)))
    return bad

def witness(q, signs):
    B = change(signs, .37)
    M, M0, N, effects = block(q)
    R = mm(B, M0.T)
    V = mm(R, M)
    close(mm(V.T, V), np.eye(8), "orthogonal actual transfer")
    close(drift(q, B, 10), np.zeros(11), "all neutral durations")
    # Pull back mathematically and compare the resulting old questions.
    records = dict(histories(turn(V)))
    for (n, b, flag), Y in records.items():
        old = report(Y, b, effects)
        earlier = mm(B.T, Y)
        close(report(earlier, b, effects), old, "one step back")
        close(mm(BASIS[1-b], earlier), 0., "same status at the predecessor")
        if n:
            X = col(turn(V), initial) if n == 2 else initial
            Z = mm(BASIS[b], N, X.reshape(8, 4), np.kron(T[b], T[b]).T)
            if flag:
                Z[:, (0, 3)] = 0
            close(density(Z), density(earlier), "M, M0 with both copies")
    # Explicit directions from the reached states. The 2x2 block acts on
    # the work plane, not on the port. No hypothetical basis probes.
    D = (N[4:6, 4:6]-p*p*J)/p
    x = 2*(1-2*q)**2-1
    close(D[0, 0], x, "plane cosine")
    A0, A1 = p*J+p*p*D, p*p*J+p*D
    pi = 2*p**3*(1-x)
    w = a*p*(D-J)[:, 0]/math.sqrt(pi)
    close(np.linalg.norm(w), 1., "first flip")
    Z = records[2, 1, True]
    second = col(signs[0]*A0-signs[1]*A1, w)
    predicted = 2*p**3*pi*np.outer(second, second)
    close(density(Z)[4:6, 4:6], predicted, "two unequal tape names")
    target = 4*p**3*pi*((p-p*p)**2*(1-x) if signs[0]==signs[1] else (1+x))
    close(np.trace(predicted), target, "absolute mass of the tape event")
    gram = abs(np.dot(second, w))/np.linalg.norm(second)
    assert 0 < gram < 1 and 0 < target < 1
    assert abs(np.linalg.det(np.column_stack((J[0], A0[:, 0])))) > 1.e-9
    return target, report(Z, 1, effects)

def controls():
    # At this angle the two masses agree, but the work questions still separate.
    xc = -2*p**3/(p*p+p**4)
    qc = (1+math.sqrt((1+xc)/2))/2
    for q in (q0, qc, .75, .90):
        results = [witness(q, signs) for signs in ((1,1), (-1,-1), (1,-1), (-1,1))]
        for i in (0, 2):
            close(results[i][1], results[i+1][1], "common sign invisible")
        prob, diff = results[0][0], results[2][0]
        if q == qc:
            close(prob, diff, "equal masses at exceptional angle")
        dist = np.max(abs(results[0][1]-results[2][1]))
        assert dist > 1.e-6
        print("q=%.12g, joint unequal mass ++ %.12g +- %.12g, old effect gap %.7g"%
              (q, prob, diff, dist))
    # Identity R would output M without the required return. B=M0.
    M, M0, N, _ = block(q0)
    assert drift(q0, M0, 1)[1] > .1
    # Correct initial rechecks alone leave room for a hidden four-cycle.
    # This separate width-8 control uses the same ports, G and two tape bits.
    def pad(V):
        A = np.eye(16)
        names = [0,1,2,3,8,9,10,11]
        A[np.ix_(names,names)] = V
        return A
    move = np.eye(8)[:, [0,2,3,4,1,5,6,7]]
    B = np.kron(np.eye(2), move)
    W = mm(B, pad(N))
    # For the first two paid steps each new component on name 1 goes
    # to 2, then 3. All are invisible to questions supported on 0 and 1.
    # Check on the full state, including coherent tape terms.
    wire8 = sum(np.kron(np.kron(H[i], np.eye(8)), np.kron(T[i], T[i])) for i in (0,1))
    input8 = np.kron(np.eye(16)[:,0], np.kron(v,v))
    word = mm(wire8,np.kron(W,I))
    errors = np.zeros(4)
    for n in range(3):
        if n:
            input8 = col(word, input8)
        for b in range(2):
            Y = np.zeros((16,4))
            k = 8*b
            Y[k:k+8] = input8.reshape(16,4)[k:k+8]
            for cols in ((0,1,2,3),(1,2)):
                y = Y[:,cols]
                A = density(y)[k:k+2,k:k+2]
                for j in range(1,4):
                    # Deterministic neutral port. Its tape factor is orthogonal.
                    y = mm(B,y)
                    errors[j] = max(errors[j], np.max(abs(density(y)[k:k+2,k:k+2]-A)))
    assert errors[1] < 1.e-14 and errors[2] > .001
    print("Width-8 control, errors after one and two neutral calls %.5g %.5g"%
          (errors[1], errors[2]))

def entrance():
    # Each archive excursion is the actually rejected column of the same
    # unitary. Hidden invariant states may exist outside its reachable support.
    for r in (1, 2, 5):
        U = np.zeros((r+2,r+2))
        U[1:r+1,:r] = np.eye(r)
        U[0,r] = U[-1,-1] = 1.
        close(mm(U,U.T),np.eye(r+2),"closed delay")
        state = U[:,0]
        for i in range(1,r+1):
            state = col(U,state)
            assert state[0] == int(i==r)
        assert U[-1,-1]==1
    # On the actual golden block the norm of the rejected part after n
    # further observed failures gives p^n, even for an entangled tape.
    W = machine(q0)
    y = p*col(W,initial)
    total = 0.
    for n in range(1,21):
        step_work = col(W,y)
        hit = -p*step_work
        y = a*step_work
        total += np.dot(hit,hit)
        close(np.dot(y,y)/p**2,p**n,"conditional delay")
        close(total+np.dot(y,y),p**2,"no discarded mass")
    print("Closed golden block: delayed mass at 20 steps %.12g, input rejection %.12g"%
          (np.dot(y,y)/p**2,total+np.dot(y,y)))

def price(word, coef):
    # Both Hodge degrees and the same medium cut. No change of rank.
    return np.log(c.thermal_sum(word, coef))/c.BETA - L*len(word)*np.log1p(-c.z*p*p)

def slope(q, signs, angle, coef):
    word = machine(q, signs, angle)
    moved = machine(q+1j*step, signs, angle)
    Z = c.thermal_sum(word, coef)
    leading = 8*coef[L]*L*math.cos(L*c.ALPHA)*signs[1]*16*p*(2*a)**2*(2*q-1)/(c.BETA*Z)
    full = price(moved, coef).imag/step
    close(full/leading, 1., "sign in first harmonic")
    return full

def dark(q, coef):
    # The same B on the reached plane. A change outside it is invisible to
    # every history from the original state, including all neutral checks.
    theta = math.pi/2
    W = machine(q, (1,1), theta)
    s = slope(q, (1,1), theta, coef)
    z = price(machine(q, (1,1), theta+1j*step), coef).imag/step
    assert abs(z)>1.e-47 and abs(s)>1.e-47
    rate = -s/z
    compensated = machine(q+1j*step, (1,1), theta+1j*step*rate)
    residual = abs(price(compensated, coef).imag/step/s)
    assert residual < 1.e-11
    active = [4*i+j for i in indices for j in range(4)]
    close(W[:,active], machine(q)[:,active], "same reachable work and tapes")
    close(compensated[:,active].imag/step, machine(q+1j*step)[:,active].imag/step,
          "same derivative on every reachable input")
    close(drift(q,change((1,1),theta),10), np.zeros(11), "hidden rotation")
    return s,z,rate,residual

def neutral_split(q, signs, coef):
    # The reference is used only to express a derivative of the original
    # action. It is not subtracted from that action. The cold part moves.
    t = .37
    active = machine(q,signs,t)
    neutral = turn(change(signs,t))
    Z, Z0 = c.thermal_sum(active,coef), c.thermal_sum(neutral,coef)
    # Read the derivative on the reached plane, with all tape cells.
    ix = [4*i+j for i in indices for j in range(4)]
    def hot(W):
        return W[np.ix_(ix,ix)]
    theta = t+1j*step
    moving = machine(q+1j*step,signs,theta)
    idle = turn(change(signs,theta))
    base = price(idle,coef).imag/step
    total = price(moving,coef).imag/step
    part = (c.thermal_sum(hot(moving),coef)-c.thermal_sum(hot(idle),coef)).imag/step
    ds = part/(c.BETA*Z)
    close(ds/slope(q,signs,t,coef),1.,"occupied-plane derivative")
    close((total-(Z0/Z)*base)/ds,1.,"same full price, neutral plus active")
    independent = price(machine(q,signs,theta),coef).imag/step
    assert abs(independent)>1.e-47
    close((total-independent)/ds,1.,"independent internal row")
    return ds

def fields(coef):
    scene = c.scene
    weights = c.scaled_weights(scene.HORIZON,p,scene.c0)
    info = scene.lattice()
    state, gradient = scene.fixture()
    assert scene.independent_euler(1.21)<1.e-12
    def off(x):
        return state+mm(x,gradient)
    def solution(x):
        return scene.field(1.21+np.einsum("ni,i->n",x,scene.P[0]))
    caught = []
    def capture(frame,event,arg):
        if frame.f_code is c.calibrated_source.__code__ and event=="return":
            d = frame.f_locals
            caught.append((d["q"],d["vectors"].copy(),d["gamma"],d["slope"]))
    pairs = ((1,1),(1,-1),(-1,1),(-1,-1))
    for label, sample in (("off",off), ("solution",solution)):
        for width in (128,256,512):
            h = 1/width
            old = sys.getprofile()
            try:
                sys.setprofile(capture)
                original = c.source(h,sample,info,weights,coef,inspect=False)
            finally:
                sys.setprofile(old)
            assert len(caught)==1
            q, vectors, gamma, ref = caught.pop()
            assert len(vectors)==74 and gamma>0
            largest = 0.
            gains = []
            for signs in pairs:
                t = .37
                ds = neutral_split(q,signs,coef)
                # Actual gain, never the derivative of the gain.
                g = gamma*abs(ds/ref)
                gains.append(g)
                W = machine(q,signs,t)
                V = machine(q+1j*step,signs,t).imag/step
                # Independently vary the internal basis on every row. A pure
                # simultaneous conjugation of work and tape frame has zero trace.
                rng = np.random.default_rng(7418)
                values = []
                for dq in vectors:
                    Q = rng.normal(size=(4,4))
                    A = np.kron(np.kron(np.eye(2),Q-Q.T), I)
                    delta = dq*(V+mm(A,W)-mm(W,A))
                    raw = price(W+1j*step*delta,coef).imag/step
                    values.append(np.sign(ds)*raw/(g*h**4))
                err = np.max(abs(np.array(values)-original))
                assert err < 1.e-10
                largest = max(largest,err)
            s,z,rate,residual = dark(q,coef)
            # Draw the dark angle from q itself. No division by the
            # vanishing total gain. The coefficient is that of the truncated heat.
            assert max(abs(original))>0 and residual<1.e-11
            print("%-8s h=1/%d gain %.8g..%.8g max error over 4 x 74 %.4g, "
                  "hidden slope ratio %.4g"%(label,width,min(gains),max(gains),
                                             largest,residual),flush=True)

def port_only():
    # Keep the port, discard both tape readings. There is one exceptional
    # angle where a reflection passes all these unlabelled checks.
    xc = -2*p**3/(p*p+p**4)
    qc = (1+math.sqrt((1+xc)/2))/2
    for q in (q0, qc, .75, .90):
        M, M0, N, effects = block(q)
        D = (N[4:6,4:6]-p*p*J)/p
        x,s = D[0,0],D[1,0]
        pi = 2*p**3*(1-x)
        w = N[4:6,0]/math.sqrt(pi)
        perp = np.array([-w[1],w[0]])
        off = pi*s*(2*p**3+(p*p+p**4)*x)
        for signs in ((1,1),(1,-1),(-1,1),(-1,-1)):
            Y = dict(histories(machine(q, signs)))[2,1,False]
            m = density(Y)[4:6,4:6]
            close(np.dot(perp,col(m,w)),off,"unmarked second port")
        B = np.eye(8)
        B[4:6,4:6] = 2*np.outer(w,w)-J
        assert np.linalg.norm(B-np.eye(8))>1.9
        active, neutral = turn(mm(B,M0.T,M)), turn(B)
        error = [0.,0.]
        for (_,b,flag), Y in histories(active):
            old = report(Y,b,effects)
            for _ in range(10):
                Y = col(neutral,Y.ravel()).reshape(8,4)
                diff = np.max(abs(report(Y,b,effects)-old))
                error[int(flag)] = max(error[int(flag)],diff)
        if q == qc:
            assert abs(off)<1.e-13 and error[0]<1.e-12
        else:
            assert abs(off)>1.e-6 and error[0]>1.e-6
        assert error[1]>1.e-6
        print("q=%.12g off diagonal %.9g, reflection errors unmarked %.5g unequal %.5g"%
              (q,off,*error))

if __name__=="__main__" and "--ports" in sys.argv:
    port_only()
    raise SystemExit(0)

if __name__=="__main__":
    print("Real #334 work, d=4, one pair of tape cells, 0..10 neutral repetitions.")
    controls()
    entrance()
    coeff = c.thermal_coefficients()[0]
    print("At the anchor q=%.12g, Z=%.12g, J=%.12g"%
          (q0,c.thermal_sum(machine(q0),coeff),-32*L*np.log1p(-c.z*p*p)))
    for signs in ((1,1),(1,-1),(-1,1),(-1,-1)):
        print("Neutral split, signs",signs,"active dB/dq %.12g"%neutral_split(q0,signs,coeff))
    print("Moving complement, dB/dq %.12g, dB/dt %.12g, dt/dq %.12g, residual ratio %.3g"%
          dark(q0,coeff),flush=True)
    if "--fields" in sys.argv:
        fields(coeff)
    print("Conditional return. The right to recheck and the physical price remain open. GR_closed=false.")
