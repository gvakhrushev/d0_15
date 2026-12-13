"""Independent controls for §7ic, metric limit. Run python3 -B or python3 -OB.

The controls combine symbolic identities and bounded numerical models. No physical selection is assumed.
"""
from itertools import product
from math import exp, log

import numpy as np
import sympy as sp


def need(condition, label):
    if not condition:
        raise ArithmeticError(label)


def cartan():
    # Orthonormal frame at one point, (++ signs on the pair of contractions
    # come from evaluating the frame and its inverse, not raising both indices).
    f = sp.symbols("f", real=True)
    eta = (1, -1, -1, -1)
    for sign in (-1, 1):
        z = np.zeros((4, 4, 4), dtype=object)
        z[1, 2, 3], z[2, 1, 3] = f, -f
        z[2, 3, 1], z[3, 2, 1] = sign*f, -sign*f
        for a in range(4):
            need(sum(z[a, b, b] for b in range(4)) == 0, "annihilate ID13")
        # R^{ab}_{ab} at quadratic order, including the Lorentz lowering.
        twice = sum(eta[k]*(z[a, k, a]*z[k, b, b]-z[a, k, b]*z[k, b, a])
                    for a, b, k in product(range(4), repeat=3))
        need(sp.expand(twice - 2*sign*f**2) == 0, "ID15")
    print("ID13-17  both polarities of real Lorentz curvature, zero first contraction")


def profiles():
    b, x, scale, rho = sp.symbols("b x scale rho", positive=True)
    plus, minus = scale*(1+b*x), scale*(1-b*x)
    s = rho*plus + (1-rho)*minus
    difference = (plus-minus)/s
    need(sp.simplify(difference.diff(x)-2*b*scale**2/s**2) == 0, "ID23")
    need(sp.simplify((scale/s).diff(x).subs(rho, sp.Rational(3, 4))) != 0,
         "wrong zero-density connection")
    a, c, d, e, g, h, k = sp.symbols("a c d e g h k")
    cross = (a-c)*(d-e)+(g-h)*(k-e)
    for z in (plus, minus):
        # Scalar probabilities are multiplied by sqrt(z) in all seven calls.
        call = {t: sp.sqrt(z)*t for t in (a, c, d, e, g, h, k)}
        need(sp.simplify(cross.xreplace(call)-z*cross) == 0, "joint SITE profile")
    ell, amp = sp.symbols("ell amp", positive=True)
    price = s*ell/amp**2
    need(sp.simplify(price.diff(amp)*(-amp*plus/(2*s))-plus*ell/amp**2) == 0,
         "ID10")
    print("ID10,23  radial readout, common SITE product, changed connection")


def block_weights(c, a, eta, d):
    z = eta*c @ a @ c
    resolvent = np.linalg.inv(d*np.eye(len(c))+z)
    B = z @ resolvent
    return B, resolvent


def matrices():
    rng = np.random.default_rng(4438)
    n, d, eta = 6, .81, .17
    for rank in (1, 3, 6):
        l = rng.standard_normal((n, rank)) + 1j*rng.standard_normal((n, rank))
        if rank == 3:
            l[-1] = 0
        a = l @ l.conj().T
        a /= np.linalg.norm(a, 2)
        t = np.exp(rng.uniform(-2., -.2, n))
        c = np.diag(t)
        B, D = block_weights(c, a, eta, d)
        w = np.trace(B).real
        pi = np.diag(B).real/w
        tilted = np.diag(a).real*t**2
        tilted /= tilted.sum()
        need(np.linalg.norm(pi-tilted, 1) <= eta*max(t)**2/d + 1e-13, "ID6")
        V = np.diag(w*pi)-abs(B)**2
        need(min(np.linalg.eigvalsh(V)) > -1e-13, "ID8 positivity")
        z = rng.normal(size=n)
        dc = np.diag(t*z)
        dz = eta*(dc @ a @ c + c @ a @ dc)
        db = d*D @ dz @ D
        need(np.linalg.norm(db.diagonal().real-2*V @ z) < 1e-13, "ID8 derivative")
        dpi = (db.diagonal().real - pi*np.trace(db).real)/w
        need(np.linalg.norm(dpi, 1) <= 2*max(abs(z))+1e-13, "ID9 sensitivity")
        k = rng.normal(size=(n, n)) + 1j*rng.normal(size=(n, n))
        k = k-k.conj().T
        dc = k @ c - c @ k
        dj = -eta*np.trace(D @ (dc @ a @ c+c @ a @ dc)).real
        ratio = max(t)/min(t)
        need(abs(dj)/w <= np.linalg.norm(k, 2)*(ratio-1/ratio)+1e-13, "basis ID21")
        da = rng.normal(size=(n, n))
        da += da.T.copy()
        dj = -eta*np.trace(D @ c @ da @ c).real
        bound = ((1+eta*max(t)**2/d)*ratio**2
                 *np.linalg.norm(da, "nuc")/np.trace(a).real)
        need(abs(dj)/w <= bound+1e-13, "old ID21")
    print("ID6,8,9,21  noncommuting past, singular and inactive blocks")


def limit():
    # Analytic integrated form for two fixed profiles on a flat frame.
    # With f(x)=sin(x) on a period, q=1+(2*rho-1)*b*f,
    # g=df/q^2. Choose xi along a single generator, so its square vanishes.
    # Normalizing the integrated connection contrast as in ID23 gives
    # I_+=(1-rho)*dI/L, I_-=-rho*dI/L. Their s-weighted sum is zero.
    c0 = .917
    rho = .75
    di = -.5*c0*log(rho/(1-rho))
    response = np.array([1-rho, -rho])*di
    errors = []
    for L in (4, 8, 16, 32, 64):
        m = L**3
        gamma = L/m
        moment = response/L
        corner = c0-gamma*moment
        # Work relative to c0^M without losing the tiny signal.
        logt = m*np.log1p(-gamma*moment/c0)
        rel = np.exp(2*logt)
        eta = 2.**-20
        d = 1-eta
        s0 = eta*exp(2*m*log(c0))/d
        scaled_B = rel/(1+s0*rel)
        weight = scaled_B/corner
        weight /= weight.sum()
        errors.append(abs(weight[0]-rho))
        need(abs(weight @ response) < .01/L, "aggregate connection response")
        need(abs(.5*response.sum()) > .1, "frozen weights falsely pass")
        need(max(abs(moment)) < .5/L, "vanishing moments")
        need(abs(L*(moment[0]-moment[1])-di) < 1e-15, "finite log-odds shift")
    need(all(x > y for x, y in zip(errors, errors[1:])), "weight convergence")
    need(errors[-1] < 2e-6, "ID20-23")
    print("ID20-23  two active programmes, true versus frozen weights",
          round(float(weight[0]), 7), "versus 0.5")


def growing_history():
    # The normalization after each step prevents underflow while retaining
    # the exact relative history. Off-diagonal old coherence is retained.
    past = np.array([[1., .5], [.5, 1.]])/2
    previous = np.diag(past).copy()
    original = previous.copy()
    sums = 0.
    responses = []
    c0 = .917
    for k in range(1, 25):
        target = .75 if k % 2 else .5
        diff = -.5*c0*log(target*previous[1]/((1-target)*previous[0]))
        # Values of the two linear connection probes at fixed s = (.75,.25).
        u = np.array([.25, -.75])*diff
        count = 2000*k**2
        logt = count*np.log1p(-u/(count*c0))
        t = np.exp(logt)
        c = np.diag(t)
        past = c @ past @ c
        past /= np.trace(past)
        actual = np.diag(past).copy()
        predicted = previous*t**2
        predicted /= sum(predicted)
        need(np.linalg.norm(actual-predicted, 1) < 2e-14, "ID24")
        need(abs(actual[0]-target) < .1/count, "changing tilt")
        need(max(t)/min(t) <= exp((max(u)-min(u))/c0+2), "ID25")
        need(abs(past[0, 1]) > .1, "do not erase coherence")
        sums += 2*(logt[0]-logt[1])
        odds = log(actual[0]*original[1]/(actual[1]*original[0]))
        need(abs(odds-sums) < 1e-13, "ID26")
        b = actual/(c0-u/count)
        b /= b.sum()
        responses.append(b @ np.array([.25, -.75]))
        previous = actual
    need(abs(responses[-2]) < 1e-5 and abs(responses[-1]+.25) < 1e-5,
         "single-history limit obstruction")
    print("ID24-26  joint history, alternating connection responses and cumulative odds")


def alternative():
    # Test the principal symbol on all Lorentz pairs at a non-diagonal frame.
    axes = range(4)
    pairs = [(a, b, nu) for a,b,nu in product(axes, repeat=3) if a < b]
    frame = sp.Matrix([[2,1,0,1],[0,1,2,0],[1,0,3,0],[0,0,0,1]])
    inv = frame.inv()
    b = sp.Matrix(4, len(pairs),
                  lambda mu,k: inv[mu,pairs[k][0]]*inv[pairs[k][2],pairs[k][1]]
                  - inv[mu,pairs[k][1]]*inv[pairs[k][2],pairs[k][0]])
    right = b.T*(b*b.T).inv()
    need(b*right == sp.eye(4), "ID27 full symbol")
    for i,j,l in [(1,2,3),(2,3,1)]:
        z = sp.Matrix([frame[l,nu] if (a,c)==(i,j) else 0 for a,c,nu in pairs])
        need(b*z == sp.zeros(4,1), "ID49 no differentiated coefficient")
    x,y = sp.symbols("x y", real=True)
    f = (x+y**2)**2
    def px(g):
        return g.diff(x)+y*g
    def py(g):
        return g.diff(y)+3*x*g
    need(sp.expand(px(py(f/2))-py(px(f/2))-f) == 0, "ID29 non-flat lift")
    row = sp.Matrix([list(range(24))])
    n = row*(sp.eye(24)-right*b)
    need(n*right == sp.zeros(1,4) and not n.is_zero_matrix, "ID29 algebraic")
    v = (sp.eye(24)-right*b)*n.T*f/(n*n.T)[0]
    need(b*v == sp.zeros(4,1) and sp.expand((row*v)[0]-f)==0, "ID29 local lift")
    h = 2+x
    z = x**2*(1-x)**2*(y+x)
    g = sp.cancel((h*z).diff(x)/h)
    need(sp.integrate(sp.cancel(h*g),(x,0,1)) == 0, "ID30 moment")
    need(sp.integrate(h*f,(x,0,1)).subs(y,1) > 0, "ID28 positive obstruction")
    print("ID27-31  full spin symbol, both obstructions and the weighted primitive")


def price():
    q, r, alpha = sp.symbols("q r alpha", positive=True)
    hx, hz, kl = sp.symbols("H_X H_Z D", real=True)
    ax, dx = sp.symbols("a_X E_Zd_X")
    w = sp.Symbol("W")
    work = w-(ax+(1+alpha)*(hz+kl)+dx)
    difference = w-hz-(ax+alpha*hx)
    need(sp.expand(difference-alpha*(hz-hx)-(1+alpha)*kl-dx-work)==0, "ID32")
    need(sp.expand(difference.subs({w:r+hz,ax:r-alpha*hx}))==0,
         "compensated absolute work")
    ent = -q*sp.log(q)-(1-q)*sp.log(1-q)
    need(sp.simplify(ent.diff(q,2)+1/(q*(1-q)))==0, "ID33 concave entropy")
    print("ID32-34  absolute work, entropy and exact cancellation")


def readout():
    # e=scale*I, m=4, P=I. Determine a varying profile from weak probes only.
    x = sp.Symbol("x", real=True)
    scale = 2+x
    true = scale**2/4
    trace = sum((int(i == 0)-1)*scale.diff(x)/scale for i in range(4))
    need(sp.simplify(trace-3*(1/scale).diff(x)*scale)==0, "ID36")
    basis = [sp.Integer(1),x,x**2]
    tests = [scale**3*x**5*(1-x)**5, scale**3*x**6*(1-x)**5]
    def weak(r,z):
        return sp.integrate(sp.cancel(4*r*z.diff(x)/scale**2), (x,0,1))
    for z in tests:
        need(weak(true,z)==0 and weak(basis[0],z)!=0, "ID37 compatible profile")
        t = x+3*x**2
        defect = sp.cancel(4*true*(t/true).diff(x)*z/scale**2)
        need(sp.simplify(weak(t,z)+sp.integrate(defect,(x,0,1)))==0, "ID38")
    mat = sp.Matrix([[weak(t,z) for t in basis] for z in tests]+[[1,0,0]])
    target = sp.Matrix([1,1,sp.Rational(1,4)])
    need(mat.det()!=0 and mat.inv()*sp.Matrix([0,0,1])==target, "ID39 recovery")
    print("ID36-39  weak profile reconstruction including the absolute unit")


def recovery():
    r = np.array([[1.,.3],[1.,-.3]])
    w = np.array([.5,.5])
    s = w @ r
    slopes = r[:,1]-r[:,0]*s[1]/s[0]
    need(abs(w@slopes)<1e-15 and w@abs(slopes)>.29, "ID47 independent rows")
    # A coupled affine example with an invisible copy.
    a = sp.Matrix([[0,sp.Rational(1,2),0],[sp.Rational(1,3),0,0],[0,0,0]])
    bias = sp.Matrix([sp.Rational(1,8),sp.Rational(1,2),0])
    masses = sp.diag(sp.Rational(2,3),sp.Rational(1,3),0)
    eps = sp.Rational(1,100)
    unit = sp.ones(3,1)
    center = (masses*(sp.eye(3)-a)+eps*sp.eye(3)/3).inv()*(masses*bias+eps*unit/6)
    need(all(0 < v < 1 for v in center), "ID44 admissible centers")
    mismatch = masses*(a*center+bias-center)
    need(mismatch == (center-unit/2)*eps/3 and sum(abs(v) for v in mismatch)<=eps,
         "ID45 no division by zero shares")
    print("ID40-47  common diagonal counterexample and coupled recovery with a zero share")


def calibration():
    x,y,a,u,v = sp.symbols("x y a u v", real=True)
    eta = (1,-1,-1,-1)
    z = np.zeros((4,4,4),dtype=object)
    z[1,2,3],z[2,1,3],z[2,3,1],z[3,2,1] = u,-u,v,-v
    q = sum(eta[k]*(z[i,k,i]*z[k,j,j]-z[i,k,j]*z[k,j,i])
            for i,j,k in product(range(4),repeat=3))/2
    need(sp.expand(q-u*v)==0 and sp.cancel(q.subs({u:a,v:x/a})-x)==0, "ID49-50")
    target = np.array([.07,-.09,.12])
    b = np.zeros_like(target)
    def error(c):
        return .1*np.sin(1+np.roll(c,1))
    for _ in range(20):
        b = target-error(b)
    need(np.linalg.norm(b+error(b)-target,np.inf)<1e-14, "ID51-52 calibrated shifts")
    # Equal moments need not imply equal prices. Vary hidden cost on a fiber.
    h = sp.Matrix([x*y,x**2*y**2])
    value = u+2*v+u*v
    full = value.subs({u:h[0],v:h[1]})+x**2
    lift = sp.Matrix([value]).jacobian([u,v]).subs({u:h[0],v:h[1]})*h.jacobian([x,y])
    residual = sp.Matrix([full]).jacobian([x,y])-lift
    need(residual.applyfunc(sp.expand)==sp.Matrix([[2*x,0]]), "ID53 absolute work")
    tangent = sp.Matrix([x,-y])
    need((h.jacobian([x,y])*tangent).applyfunc(sp.expand).is_zero_matrix and
         (residual*tangent)[0].expand()==2*x**2, "ID54 nonzero work on kernel")
    print("ID48-55  independent rotations, calibrated section and hidden work")


if __name__ == "__main__":
    cartan()
    profiles()
    matrices()
    limit()
    growing_history()
    alternative()
    price()
    readout()
    recovery()
    calibration()
    print("Physical selection and unrestricted GR remain open. GR_closed=false")
