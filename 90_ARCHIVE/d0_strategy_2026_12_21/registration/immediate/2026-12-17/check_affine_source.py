"""Finite and continuum tests for two actual scalar inputs.
All 162 directions of a generic first jet, no large physical compiler.
"""
from itertools import permutations, combinations
import numpy as np
from check_ruler_loop import eta, p, z, eye, mul, need

axes = range(4)
ordered = list(permutations(axes, 2))
pairs = list(combinations(axes, 2))
bases = np.array([mul(eta, np.outer(eye[i], eye[j])-np.outer(eye[j], eye[i]))
                  for i, j in pairs])
a0 = p**2+p**4
D0 = 1-z+z*z*a0*(1-a0)
K, L = 3., 12.
b0 = 2*p**3*p*np.sqrt(p)/(np.sqrt(5)*L*K**4)
gain_factor = 8*b0*z*z*(2*a0-1)/D0


def decode(v):
    e = v[:16].reshape(4, 4)
    links = np.einsum("sij,jkl->sikl", v[16:64].reshape(2, 4, 6), bases)
    return e, links, v[64:66], v[66:].reshape(2, 12, 4)


def fixture():
    rng = np.random.default_rng(8261)
    point = .085*rng.normal(size=162)
    point[:16] += eye.ravel()
    derivatives = .1*rng.normal(size=(4, 162))
    derivatives[:, 64:66] = [[.1, .12], [.03, -.01], [-.02, .014], [.01, .02]]
    return point, derivatives


def odds(psi):
    return ((np.sqrt(p)+psi)/(np.sqrt(p)-psi))**2


def edges(state, slopes, h, x):
    e, _, psi, _ = decode(state+np.einsum("i,ij->j", x, slopes))
    out = np.zeros((2, 4, 5, 5), dtype=state.dtype)
    for i in axes:
        rho = odds(psi+h*slopes[i, 64:66])/odds(psi)
        omega = decode(state+np.einsum("i,ij->j", x+.5*h*eye[i], slopes))[1]
        for s in range(2):
            c = .5*h*omega[s, i]
            out[s, i, :4, :4] = rho[s]*np.linalg.solve(eye-c, eye+c)
            out[s, i, :4, 4] = h*e[:, i]
            out[s, i, 4, 4] = 1
    return out


def finite(state, slopes, h):
    e, _, _, y = decode(state)
    dual = mul(eta, np.linalg.inv(e).T)
    root = edges(state, slopes, h, np.zeros(4))
    adj = [edges(state, slopes, h, h*vec) for vec in eye]
    cost = 0.
    for s in range(2):
        for index, (i, j) in enumerate(ordered):
            w = mul(root[s, i], adj[i][s, j], np.linalg.inv(adj[j][s, i]),
                    np.linalg.inv(root[s, j]))
            d = w-np.linalg.inv(w)
            cols = e.copy()
            cols[:, i] = mul(d[:4, :4], dual[:, j:j+1]).ravel()
            val = np.linalg.det(cols) + np.sum(y[s, index]*d[:4, 4])
            dq = b0*val
            # Exact S(a+dq)-S(a). No subtraction of nearly equal logs.
            cost -= np.log1p(z*z*dq*(1-2*a0-dq)/D0)
    # This is the density for ONE cell: divide the action by h^4.
    return cost/(h*h*gain_factor)


def continuum(state, slopes):
    e, omega, psi, y = decode(state)
    inv = np.linalg.inv(e)
    dual = mul(eta, inv.T)
    de = [decode(dx)[0] for dx in slopes]
    da = [decode(dx)[1] for dx in slopes]
    w = 4*np.sqrt(p)*slopes[:, 64:66]/(p-psi**2)
    result = 0.
    for s in range(2):
        for index, (i, j) in enumerate(ordered):
            om = omega[s]
            curvature = (da[i][s, j]-da[j][s, i]+mul(om[i], om[j])-mul(om[j], om[i]))
            torsion = (de[i][:, j]-de[j][:, i]+
                       mul(om[i]+w[i, s]*eye, e[:, j:j+1]).ravel()-
                       mul(om[j]+w[j, s]*eye, e[:, i:i+1]).ravel())
            result += np.linalg.det(e)*mul(inv[i:i+1], curvature, dual[:, j:j+1])[0, 0]
            result += np.sum(y[s, index]*torsion)
    return result/4


def all_directions():
    state, slopes = fixture()
    need(abs(2*a0-1-p**6) < 1.e-14 and gain_factor > 0, "gain")
    def derivative(fn):
        out = []
        for i in range(len(state)):
            v = state.astype(complex)
            v[i] += 1.e-18j
            out.append(fn(v).imag/1.e-18)
        return np.asarray(out)
    ref = derivative(lambda x: continuum(x, slopes))
    need(np.min(np.abs(ref)) > 1.e-8, "all free inputs active off shell")
    errors = []
    for h in (1/16, 1/32, 1/64, 1/128):
        d = derivative(lambda x: finite(x, slopes, h))
        err = np.abs(d-ref)
        blocks = [np.max(err[l:u]) for l, u in ((0,16), (16,64), (64,66), (66,162))]
        errors.append(np.sum(err))
        print("h", h, "l1", "%.6g" % errors[-1], "max errors (16,48,2,96)",
              " ".join("%.5g" % b for b in blocks))
    need(all(.43 < b/a < .57 for a, b in zip(errors, errors[1:])), "first variations")
    need(errors[-1]/np.linalg.norm(ref, 1) < .02, "relative error")
    print("162 raw slopes, final relative l1", "%.6g" % (errors[-1]/np.linalg.norm(ref, 1)))


def crosscheck_reduction():
    # A periodic, fully off-shell family. Total-divergence terms integrate to
    # zero. The uneliminated calculation uses the actual affine torsion rows.
    rng = np.random.default_rng(746)
    base = .1*rng.normal(size=42)
    base[:16] += eye.ravel()
    f, g, trial = .065*rng.normal(size=(3,42))
    def chart(u, t):
        x = u+(f+(u-base)*trial)*np.sin(t)+g*np.cos(t)
        return x[:16].reshape(4,4), np.einsum("mn,nij->mij",
                  x[16:40].reshape(4,6), bases), x[40:]
    def measure(u, t):
        e, om, phi = chart(u, t)
        inv = np.linalg.inv(e)
        gt = mul(inv, eta, inv.T)
        dual = mul(eta, inv.T)
        E = np.linalg.det(e)
        w0 = (f+(u-base)*trial)[40:]*np.cos(t)-g[40:]*np.sin(t)
        w = np.outer(w0, eye[0])
        converted, ys = [], []
        for v in w:
            raised = np.einsum("ij,j->i", gt, v)
            W = np.einsum("ij,j->i", dual, v)
            C = [mul(np.outer(e[:, i], W)-np.outer(W, e[:, i]), eta)
                 for i in axes]
            converted.append(om+np.array(C))
            ys.append([2*E*(raised[j]*inv[i]-raised[i]*inv[j]) for i,j in ordered])
        return e, np.array(converted), np.array(ys), om, w

    def densities(u, t):
        # A local stencil used only for the time derivative of connections,
        # independent of the four-edge finite-clock calculation above.
        dt = 2.e-4
        e, converted, ys, om, w = measure(u, t)
        stencil = [measure(u, t+k*dt) for k in (-2,-1,1,2)]
        def partial(i):
            return sum(c*x[i] for c,x in zip([1,-8,8,-1],stencil))/(12*dt)
        de, dc, dom = partial(0), partial(1), partial(3)
        E = np.linalg.det(e)
        inv = np.linalg.inv(e)
        dual = mul(eta, inv.T)
        def rotation(omega, dot):
            result = 0.
            for i,j in pairs:
                curv = (int(i==0)*dot[j]-int(j==0)*dot[i]+
                        mul(omega[i],omega[j])-mul(omega[j],omega[i]))
                result += E*mul(inv[i:i+1],curv,dual[:,j:j+1])[0,0]
            return result
        target = rotation(om,dom)-1.5*E*np.trace(mul(w,inv,eta,inv.T,w.T))
        actual = 0.
        for s in range(2):
            A = converted[s]
            actual += rotation(A, dc[s])/2
            for index, (i,j) in enumerate(ordered):
                tvec = (int(i==0)*de[:,j]-int(j==0)*de[:,i]+
                        mul(A[i]+eye*w[s,i],e[:,j:j+1]).ravel()-
                        mul(A[j]+eye*w[s,j],e[:,i:i+1]).ravel())
                actual += np.sum(ys[s,index]*tvec)/4
        return np.asarray([target, actual])

    def period(u):
        return sum(densities(u, t) for t in np.arange(32)*2*np.pi/32)/32
    answers = [period(base)]
    for j in range(42):
        u = base.astype(complex)
        u[j] += 1.e-19j
        answers.append(period(u).imag/1.e-19)
    answers = np.asarray(answers)
    err = np.max(abs(answers[:,0]-answers[:,1]))
    need(np.min(abs(answers[:,0])) > 1.e-9, "42 nonzero independent responses")
    need(err < 1.e-9, "full response on the off-shell section")
    print("periodic reduction, value and 42 derivatives: max absolute", "%.6g" % err)



def single_node():
    """An isolated variation: no continuation of the probe to neighbours.
    Direct ratios and actual D(q); each oriented incident face counted once.
    """
    state, slopes = fixture()
    dim = len(state)
    tiny = 1.e-18
    probes = state+1j*tiny*np.eye(dim)
    # Interior Euler density. L depends affinely on the first spatial jet.
    ref = np.array([continuum(x, slopes).imag/tiny for x in probes])
    for mu in axes:
        v = state+1j*tiny*slopes[mu]
        base = continuum(v, slopes)
        for k in range(66):
            ds = slopes.copy()
            ds[mu, k] += 1
            ref[k] -= (continuum(v, ds)-base).imag/tiny

    def times(left, *args):
        for right in args:
            left = np.einsum("...ij,...jk->...ik", left, right)
        return left

    # Matched plus and minus cells, with real inverse links and the same Y.
    # Hold the tested midpoint at 0. Variables are the *unscaled* Cayley
    # entries of its stored positive link, not connection per unit length.
    def raw_links(h):
        def sample(x):
            return state+h*np.einsum("i,ij->j", x, slopes)
        def mat(x, i, s, sign):
            end = x+sign*eye[i]
            v = sample(x)
            w = sample(end)
            mid = (x+end)/2
            raw = h*sample(mid)[16:64].reshape(2,4,6)[s,i]
            a = raw[None,:].astype(complex)
            if np.all(mid == 0):
                a = a+1j*tiny*np.eye(6)
            c = .5*sign*np.einsum("nj,jkl->nkl",a,bases)
            lin = (odds(w[64+s])/odds(v[64+s]))*np.linalg.solve(eye-c,eye+c)
            t = np.zeros((len(a),5,5),dtype=complex)
            t[:,:4,:4] = lin
            t[:,:4,4] = .5*sign*h*(v[:16].reshape(4,4)[:,i]+
                                    np.einsum("nij,j->ni",lin,w[:16].reshape(4,4)[:,i]))
            t[:,4,4] = 1
            return t
        out = np.zeros((2,4,6))
        for sign in (-1,1):
            for s in range(2):
                for ix,(i,j) in enumerate(ordered):
                    for direction,other in ((i,j),(j,i)):
                        for corner in (0,1):
                            x = -sign*(.5*eye[direction]+corner*eye[other])
                            m = times(mat(x,i,s,sign), mat(x+sign*eye[i],j,s,sign))
                            n = times(mat(x,j,s,sign), mat(x+sign*eye[j],i,s,sign))
                            d = times(m,np.linalg.inv(n))-times(n,np.linalg.inv(m))
                            e, _, _, y = decode(sample(x))
                            inv = np.linalg.inv(e)
                            signed = np.linalg.det(e)*np.einsum(
                                "i,nij,jk,k->n",inv[i],d[:,:4,:4],eta,inv[j])
                            dq = b0*(signed+np.einsum("ni,i->n",d[:,:4,4],y[s,ix]))
                            out[s,direction] -= np.log1p(z*z*dq*(1-2*a0-dq)/D0).imag/tiny
        return out.ravel()/(2*h*h*gain_factor)

    raw_errors = []
    for h in (1/16,1/32,1/64,1/128):
        resid = raw_links(h)-ref[16:64]/h
        raw_errors.append(np.linalg.norm(resid,1))
        print("unscaled link h", h, "absolute l1", "%.6g" % raw_errors[-1])
    need(all(.43 < b/a < .57 for a,b in zip(raw_errors,raw_errors[1:])),
         "unscaled independent link convergence")
    def local(h):
        def sample(x):
            if np.all(x == 0):
                return probes
            return (state+h*np.einsum("i,ij->j", x, slopes))[None,:]
        def mat(x, i, s):
            v = sample(x)
            w = sample(x+eye[i])
            r = odds(w[:,64+s])/odds(v[:,64+s])
            a = .5*h*np.einsum("nj,jkl->nkl", v[:,16:64].reshape(-1,2,4,6)[:,s,i], bases)
            block = np.zeros((len(r),5,5), dtype=complex)
            block[:,:4,:4] = r[:,None,None]*np.linalg.solve(eye-a, eye+a)
            block[:,:4,4] = h*v[:,:16].reshape(-1,4,4)[:,:,i]
            block[:,4,4] = 1
            return block
        out = np.zeros(dim)
        for s in range(2):
            for ix, (i,j) in enumerate(ordered):
                for x in (np.zeros(4), -eye[i], -eye[j], -eye[i]-eye[j]):
                    m = times(mat(x,i,s),mat(x+eye[i],j,s))
                    n = times(mat(x,j,s),mat(x+eye[j],i,s))
                    d = times(m,np.linalg.inv(n))-times(n,np.linalg.inv(m))
                    raw = sample(x)
                    inv = np.linalg.inv(raw[:,:16].reshape(-1,4,4))
                    y = raw[:,66:].reshape(-1,2,12,4)[:,s,ix]
                    signed = np.einsum("ni,nij,jk,nk->n",inv[:,i],d[:,:4,:4],eta,
                                       inv[:,j])/np.linalg.det(inv)
                    dq = b0*(signed+np.einsum("ni,ni->n",y,d[:,:4,4]))
                    out -= np.log1p(z*z*dq*(1-2*a0-dq)/D0).imag/tiny
        return out/(h*h*gain_factor)

    err = []
    for h in (1/16,1/32,1/64,1/128):
        d = local(h)
        err.append(np.linalg.norm(d-ref, 1))
        print("single vertex h", h, "l1 error", "%.6g" % err[-1])
    need(all(.35 < b/a < .60 for a,b in zip(err,err[1:])), "node Euler convergence")
    need(err[-1] < .02*np.linalg.norm(ref, 1), "node scale")
    print("isolated 162 variations, final relative l1", "%.6g" % (err[-1]/np.linalg.norm(ref,1)))


if __name__ == "__main__":
    all_directions()
    crosscheck_reduction()
    single_node()
    print("GR_closed=false")
