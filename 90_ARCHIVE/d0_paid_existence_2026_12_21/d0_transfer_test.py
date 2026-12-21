"""Discussion check for D0 §7, with no change to the repository.

Run from a d0_15 checkout of 272e1f98bd60535fbf66b3cd06dc951111e3432e
with Python, NumPy, SciPy and mpmath. This is a diagnostic on the calibrated
18-stage model. Add --fields to check the 74 rows on all three meshes.
This is not an implementation of an extra physical experiment.
The dotted variables are derivatives with respect to a real parameter.
"""
from pathlib import Path
import hashlib
import math
import sys

import numpy as np
from scipy.linalg import block_diag

script = Path("02_REGISTRY/research/sources/d0_gr_2026-11-18/followups/"
              "2026-12-18/check_gr_execution.py").resolve()
data = script.read_bytes()
if hashlib.sha1(b"blob %d\0" % len(data) + data).hexdigest() != "4eb786f5523d33964099763f8dac1ef77fd9862a":
    raise RuntimeError("Unexpected version of check_gr_execution.py")
sys.path.insert(0, str(script.parent))
import check_gr_execution as c

p, L, theta, beta = c.p, c.PERIOD, c.ALPHA, c.BETA
q = c.anchor
step = 1.e-20
W = c.second_word(q)[0]
T = c.second_word(q+1j*step)[0].imag / step
n = len(W)
I = np.eye(n)
def check(a, b, why, tol=2.e-11):
    if not np.allclose(a, b, atol=tol, rtol=tol):
        raise ArithmeticError((why, a, b))

def power_of(mat, j):
    res = np.eye(len(mat))
    for _ in range(j):
        res = c.product(res, mat)
    return res

check(c.product(W.T,W), I, "orthogonal centre")
check(c.product(T.T,W) + c.product(W.T,T), 0, "orthogonal tangent")
coef = c.thermal_coefficients()[0]
harmonics = list(range(1, len(coef)//L + 1))
harmonics = [j for j in harmonics if j*L < len(coef)]
weights = np.array([coef[j*L]*math.cos(j*L*theta) for j in harmonics])
# Split outcomes have actual masses u and 1-u after a period.
v = (1-(p-p*p)**L)/2
u = 1-v
rotation = np.array([[math.cos(L*theta), -math.sin(L*theta)],
                     [math.sin(L*theta),  math.cos(L*theta)]])
def direct(A, B):
    # Independent coherent derivative on both ports. The fixed splitter
    # leaves the determinant constant. The hidden sector is inside the trace.
    V = c.product(np.kron(rotation, I), block_diag(W+1j*step*A, W+1j*step*B))
    Z = (359+2*coef[0])*L*2*n
    for j in harmonics:
        Z += 4*L*coef[j*L]*np.trace(power_of(V,j))
    return np.log(Z).imag / (step*beta)

def contrast(a, b, paths):
    # Each column is a particular old name. Paths are mixed as probabilities.
    # Dot products are bilinear, the analytic continuation of real squares.
    def read(sign):
        probe = p*a+sign*p*p*b
        return sum(mass*np.sum(np.sum(probe*out,axis=0)**2)
                   for mass,out in paths)
    return (read(1)-read(-1))/(4*p**3)

# One old entangled input, with its reference kept. Identify vectors with
# matrices via vec, with the old record as first and reference as second leg.
s = (n-1).bit_length()
assert 2**s == n
omega = np.ones(1)
for _ in range(s):
    omega = np.kron(omega,[c.a,p])
gamma = (p*c.a)**s
check(omega*omega[::-1],gamma,"complementary weights")
def dual_contrast(a,b,paths):
    x = a*omega[::-1][None,:]
    y = b*omega[None,:]
    def observe(sign):
        effect = p*x + sign*p*p*y
        return sum(mass*np.sum(effect*(out*omega[None,:]))**2 for mass,out in paths)
    return (observe(1)-observe(-1))/(4*p**3*gamma)

def moments(A, B, R):
    # One perturbation at the first seam on the work and archive inputs.
    # R is the derivative of the comparison word at this centre.
    work, archive = W+1j*step*A, W+1j*step*B
    ref = W+1j*step*R
    paths = {1: [(u, work)], 2: [(u*u, c.product(work,work)), (v*v, c.product(archive,work))]}
    ans = []
    for j in harmonics:
        edits = {}
        for k in (1,2):
            power = k-j
            x = power_of(ref if power>=0 else ref.T, abs(power))
            y = power_of(ref,k)
            mass = sum(m for m,_ in paths[k])
            obs = contrast(x, y, paths[k])
            predicted = contrast(x, y, [(mass,y)])
            check(obs.real, predicted.real, "same central density contrast")
            paired = dual_contrast(x,y,paths[k])
            paired_ref = dual_contrast(x,y,[(mass,y)])
            check(paired.real,paired_ref.real,"central paired contrast")
            edits[k] = (paired-paired_ref).imag/step
            check(edits[k],(obs-predicted).imag/step,"paired vs all names")
        ans.append((edits[2]-2*u*edits[1])/(v*v))
    return np.array(ans)

g = direct(T,T)
slope = np.array([j*np.trace(c.product(power_of(W,j-1),T))
                  for j in harmonics])
check(slope[0], 64*p*p*(2*q-1), "Sk12a")
orders = np.array(harmonics)
def test(label, A, B, dq, known=None):
    R = dq*T
    for X in (A,B,R):
        check(c.product(W.T,X) + c.product(X.T,W), 0, "admissible first-order matrix perturbation")
    m = moments(A,B,R)
    # Separate matrix check for every harmonic, even the tiny ones.
    check(m, [np.trace(c.product(power_of(W,j-1),A+B-2*R))
              for j in harmonics], label+" moments")
    inferred = dq + np.dot(weights,orders*m)/(2*np.dot(weights,slope))
    raw = moments(A,B,np.zeros_like(T))
    recovered = np.dot(weights,orders*raw)/(2*np.dot(weights,slope))
    check(recovered,inferred,label+" without any reference derivative")
    actual = direct(A,B)/g
    check(inferred, actual, label+" full price derivative")
    if known is not None:
        check(actual, known, label+" control")
    print(f"{label:18s} target={dq:+.2f}  first={np.linalg.norm(A):.6g}  "
          f"m1={m[0]:+.8f}  m2={m[1]:+.8f}  "
          f"return={recovered:+.12g}  direct={actual:+.12g}")
    return m

print(f"L={L}, dim W={n}, q={q:.12g}, u={u:.12g}, dB/dq={g:.12g}")
print(f"One entangled preparation, s={s}, gamma={gamma:.12g}, paired and column checks")
print("first = norm of the direct work change, return and direct = dB/(dB/dq)")
O = np.zeros_like(W)
test("common", T,T,1.,1.)
test("work only", T,O,1.,.5)
test("archive only", O,T,0.,.5)
test("opposed", T,-T,0.,0.)
test("mixed", .4*T,-.8*T,.4,-.2)
# An archive tangent perpendicular to harmonic one can enter harmonic two.
K1 = W-W.T
K2 = c.product(W,W)-c.product(W,W).T
K = K2-K1*(np.sum(K1*K2)/np.sum(K1*K1))
m = test("blind first", O,c.product(W,K),0.)
check(m[0],0,"first moment cancellation")
if abs(m[1])<1.:
    raise ArithmeticError("lost second moment")
# The ratio of the second harmonic to the first bounds the relevant scale,
# which is below the precision of a double-precision leading cancellation.
x = (beta/(22*L))**L
tail = 2*3**L * x*(2-x)/(1-x)**2
print(f"abs(c2/c1)={abs(weights[1]/weights[0]):.4g}, analytic tail bound={tail:.4g}")
print("Small values in the blind-first row are rounding noise. Inspect m2.")
# The algebraic zero of tr(WK) must not be represented by 1e-15 if
# the next coefficient is 1e-53. Rebuild the centre in high precision.
# The four heat weights remain those of the degree-72 repository replay.
from mpmath import mp
mp.dps = 105

def tensor(A, B):
    out = mp.zeros(A.rows*B.rows,A.cols*B.cols)
    for i in range(A.rows):
        for j in range(A.cols):
            if A[i,j]:
                out[i*B.rows:(i+1)*B.rows,j*B.cols:(j+1)*B.cols] = A[i,j]*B
    return out

def fro(A, B):
    return mp.fsum(A[i,j]*B[i,j] for i in range(n) for j in range(n))

def precision_check():
    r = (mp.sqrt(5)-1)/2
    a = mp.sqrt(r)
    q0 = r**2+r**4
    G = mp.matrix([[a,-r],[r,a]])
    X = mp.matrix([[0,1],[1,0]])
    port = tensor(G,mp.eye(4))
    P = mp.diag([1,0,0,0])
    b = mp.sqrt(q0*(1-q0))
    ray = mp.matrix([1-2*q0,2*b,0,0])
    dray = mp.matrix([-2,(1-2*q0)/b,0,0])
    E = ray*ray.T
    dE = dray*ray.T+ray*dray.T
    block = mp.eye(8)
    block[4:,4:] = (2*P-mp.eye(4))*(2*E-mp.eye(4))
    delta = mp.zeros(8)
    delta[4:,4:] = (2*P-mp.eye(4))*(2*dE)
    H = mp.diag([1]*4+[0]*4)
    wire = tensor(H,tensor(X*G.T,X*G.T))+tensor(mp.eye(8)-H,tensor(G.T,G.T))
    U = wire*tensor(port.T*block*port,mp.eye(4))
    dU = wire*tensor(port.T*delta*port,mp.eye(4))
    check(np.array(U.tolist(),float),W,"high precision centre")
    check(np.array(dU.tolist(),float),T,"high precision tangent")
    S = U-U.T
    S2 = U**2-(U**2).T
    skew = S2-S*(fro(S,S2)/fro(S,S))
    d = U*skew
    # With no work change the two-lap path through the archive alone
    # changes. Divide out its probability v^2. Use both signs separately.
    out, change = U**2, d*U
    def diff(effect):
        return 2*mp.fsum(mp.fsum(effect[i,j]*out[i,j] for i in range(n)) *
                         mp.fsum(effect[i,j]*change[i,j] for i in range(n))
                         for j in range(n))
    omega1 = [a**(s-bin(i).count("1")) * r**(bin(i).count("1")) for i in range(n)]
    omega2 = list(reversed(omega1))
    def paired_diff(X,sign):
        f = lambda i,j: (r*X[i,j]*omega2[j]+r**2*sign*out[i,j]*omega1[j])*omega1[j]
        return (2*mp.fsum(f(i,j)*out[i,j] for i in range(n) for j in range(n)) *
                mp.fsum(f(i,j)*change[i,j] for i in range(n) for j in range(n)))
    measured = []
    paired = []
    traced = []
    base = []
    for j in harmonics:
        x = (U if j<=2 else U.T)**abs(2-j)
        measured.append((diff(r*x+r*r*out)-diff(r*x-r*r*out))/(4*r**3))
        paired.append((paired_diff(x,1)-paired_diff(x,-1))/(4*r**3*(r*a)**s))
        traced.append(fro((U**(j-1)).T,d))
        base.append(j*fro((U**(j-1)).T,dU))
    if abs(traced[0])>mp.mpf('1e-96') or abs(traced[1]+fro(skew,skew)/2)>mp.mpf('1e-96'):
        raise ArithmeticError("projection test")
    def response(values):
        return mp.fsum(float(cj)*j*z for cj,j,z in zip(weights,harmonics,values))/(
            2*mp.fsum(float(cj)*z for cj,z in zip(weights,base)))
    result = response(paired)
    if abs(result - response(measured)) > mp.mpf("1e-94"):
        raise ArithmeticError("paired vs all names at 105-digit precision")
    if not (mp.mpf("1e-54") < abs(result) < mp.mpf("1e-50")
            and abs(result-response(traced)) < mp.mpf("1e-94")):
        raise ArithmeticError("blind first harmonic recovery")
    print("105-digit matrices, degree-72 heat weights at double precision")
    print("blind first: m1",mp.nstr(traced[0],4),"m2",mp.nstr(traced[1],12),
          "normalized response",mp.nstr(result,12))
    print("absolute difference between returns and trace",mp.nstr(abs(result-response(traced)),4))

precision_check()
# Negative control with exactly the same one-name probabilities.
# Dephase the retained copy in its computational basis. Even the
# central k=j=1 contrast can change.
weight = omega**2
pure = dual_contrast(I,W,[(u,W)])
classical = u*np.dot(weight,np.diag(W))
check(pure,u*np.trace(W),"calibrated full address weights")
if abs(pure-classical)<.01:
    raise ArithmeticError("coherence control")
print("central contrast/(4 p^3 gamma), coherent vs dephased:",pure,classical)
def check_fields():
    # Observe the inputs of the unchanged D0 comparison. No replacement of
    # the source, price, expected values or tests. Rescale each input to unit
    # dq before multiplying by its true small field derivative.
    global W, T, slope, g
    collected = []
    def observer(frame,event,arg):
        if frame.f_code is c.calibrated_source.__code__ and event=="return":
            it = frame.f_locals
            collected.append((it["q"],it["vectors"].copy(),it["gamma"],it["slope"]))
    scene = c.scene
    scene_weights = c.scaled_weights(scene.HORIZON,p,scene.c0)
    info = scene.lattice()
    state, gradient = scene.fixture()
    time = 1.21
    if not scene.independent_euler(time) < 1.e-12:
        raise ArithmeticError("matter solution")
    for label, sample in (("off",lambda x: state+c.product(x,gradient)),
                          ("solution",lambda x: scene.field(time+np.einsum("ni,i->n",x,scene.P[0])))):
        for width in (128,256,512):
            h = 1/width
            prev = sys.getprofile()
            try:
                sys.setprofile(observer)
                original = c.source(h,sample,info,scene_weights,coef,inspect=False)
            finally:
                sys.setprofile(prev)
            if len(collected)!=1:
                raise ArithmeticError("expected one calibration per centre")
            centre, vectors, gain, leading = collected.pop()
            W = c.second_word(centre)[0]
            T = c.second_word(centre+1j*step)[0].imag/step
            if len(W)!=n or len(vectors)!=74:
                raise ArithmeticError("calibration shape")
            g = direct(T,T)
            check(g/leading,1,"heat slope")
            slope = np.array([j*np.trace(c.product(power_of(W,j-1),T)) for j in harmonics])
            rng = np.random.default_rng(7418)
            rows = []
            direct_rows = []
            for dq in vectors:
                R = rng.normal(size=W.shape)
                R = c.product(W,R-R.T)
                m = moments(T-R,T+R,T)
                raw = moments(T-R,T+R,np.zeros_like(T))
                ratio = np.dot(weights,orders*raw)/(2*np.dot(weights,slope))
                check(ratio,1+np.dot(weights,orders*m)/(2*np.dot(weights,slope)),
                      "fixed and moving comparison agree")
                check(ratio,1,"relative motion at all harmonics")
                factor = dq*np.sign(leading)/(gain*h**4)
                rows.append(factor*g*ratio)
                direct_rows.append(factor*direct(T-R,T+R))
            for data in (rows,direct_rows):
                check(data,original,"74 independent field rows",tol=1.e-10)
            err = np.max(abs(original-np.array(rows)))
            err2 = np.max(abs(original-np.array(direct_rows)))
            print(f"field {label:9s} h=1/{width}  max abs over 74: "
                  f"paired={err:.5g} direct={err2:.5g}",flush=True)

if "--fields" in sys.argv[1:]:
    check_fields()

print("OK. Four harmonics of the degree-72 model checked. GR_closed=false.")
