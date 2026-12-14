"""Exact checks of 7hy. Physical price selection is outside this test."""
from collections import Counter
from itertools import product
from pathlib import Path
import sys

import sympy as sp

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[2] / "d0_native_execution_domain_2026-10-24"))
sys.path.insert(0, str(HERE.parent / "2026-12-12"))
import native_execution as native
import check_early_work as early


def require(test, label):
    if not test:
        raise ValueError(label)


def equal(x, y, label):
    require(sp.cancel(sp.expand(x - y)) == 0, label)


def same(x, y, label):
    require(x.shape == y.shape if hasattr(x, "shape") else len(x) == len(y), label)
    for first, second in zip(x, y):
        equal(first, second, label)


def grammar():
    # Native wires x, t, d, y and the two Spin coordinates.
    s = native.Gate("SourceI", (2, 4, 5))
    b, t, d = (native.Gate("CX", wires) for wires in ((0, 2), (1, 2), (2, 3)))
    first = [(s,s,b,d,d,b,s,s), (s,s,b,s,s,b,d,d)]
    second = [
        tuple(g for jump in (t,b,t,b) for g in (s,s,d,jump)),
        (s,s,s,t,s,d,d,b,s,s,s,t,s,d,d,b),
    ]
    bare = native.Execution(6, (), (), (), native.G_CX_SOURCE_I, 2, (4, 5))
    lookup = {}
    for gate in (s, b, t, d):
        matrix = native.gate_matrix(bare, gate)
        for col in range(64):
            steps = [(i, int(matrix[i,col])) for i in range(64) if matrix[i,col]]
            require(len(steps) == 1, "monomial transition")
            lookup[gate,col] = steps[0]
    baseline, counts = {}, {}
    for u,v in product(range(2), repeat=2):
        word = first[u] + second[v]
        apparatus = native.Execution(6, (), (), word, native.G_CX_SOURCE_I, 2, (4, 5))
        native.validate_execution(apparatus, max_qubits=6, max_expanded_stages=24)
        require(Counter(word) == Counter({s:12, d:6, b:4, t:2}), "inventory")
        for col in range(64):
            x, arm = col >> 5, (col >> 4) & 1
            row, sign, exponent, changes = col, 1, 0, []
            for gate in word:
                old = row
                if gate == s:
                    exponent += (row >> 3) & 1
                row, factor = lookup[gate,row]
                changes.append(row != old)
                sign *= factor
                require(row >> 4 == col >> 4, "protected controls")
            require(row == col and sign == (-1)**(u*x + v*arm*x), "Spin signs")
            # Left multiplication by i^exponent on every memory class.
            require(exponent % 4 == (2*(u*x + v*arm*x)) % 4, "formal class")
            require(changes == baseline.setdefault(col, changes), "per-tick activity")
            counts[u,v,col] = exponent
    require(counts[1,0,32]-counts[0,0,32] == 2, "unequal active S charge")
    print("HY1-5: 256 Spin columns, central class and all 24 activity positions")


def polarize():
    p, a, g = native.P, native.A, native.G_LOCAL
    mixer = sp.diag(1, -1) * g * sp.diag(1, -1)
    same(mixer, g.T, "paid inverse")
    # One birth and two G outputs. The path bits are not measured.
    bits = list(product(range(2), repeat=3))
    h = sp.Matrix([[(-1)**sum(i*j for i, j in zip(k,b)) for b in bits] for k in bits])
    require(h*h.T == 8*sp.eye(8), "Walsh")
    paths, states = sp.zeros(8, 2), sp.zeros(8, 2)
    for j, (i, x, y) in enumerate(bits):
        paths[j, y] = (a, p)[i]*g[x, i]*g[y, x]
    for j, k in enumerate(bits):
        z = [sp.diag(1, (-1)**bit) for bit in k]
        states[j, :] = (z[2]*g*z[1]*g*z[0]*sp.Matrix([a,p])).T
    states = states.applyfunc(sp.expand)
    paths = paths.applyfunc(sp.expand)
    same(states, h*paths, "all masks")
    for r in range(2):
        x, v = states[:, r], paths[:, r]
        diag = [z*z for z in x]
        recovered = sp.zeros(8)
        for k,l in product(range(8), repeat=2):
            output = mixer*sp.Matrix([a*x[k], p*x[l]])
            recovered[k,l] = sp.expand((diag[k]+diag[l]-sp.expand(output[1]**2)*(2+sp.sqrt(5)))/2)
        same(recovered, x*x.T, "HY8")
        same(h.T*recovered*h/64, v*v.T, "HY10")
    same((states*states.T).diagonal(), sp.ones(1, 8), "unit mass")
    print("HY6-11: one birth and two G, all mask pairs and both sectors")


def control():
    p = native.P
    same([2*p**3*(1-p+p**2)], [4*p**5], "HY12")
    # Square-root dependence of the scale error on the dark probability.
    s = sp.symbols("s", positive=True)
    dot = (s*s + 1 - 2*(1-(p-p**2))*(p*s*s + p**2))/(2*s)
    forward = p**3*(s*s+1-2*s*dot)/(p*s*s+p**2)
    backward = p**3*(1+s**-2-2*dot/s)/(p+p**2*s**-2)
    equal(forward, 4*p**5, "forward")
    equal(backward, forward, "backward")
    scale = p*s*s+p**2/s**2
    equal(scale.diff(s).subs(s,1), 2*(p-p**2), "first-order drift")
    dark = p**3*(s-1/s)**2 / scale
    equal(dark.diff(s,2).subs(s,1), 8*p**3, "second-order darkness")
    psi = early.act(early.angle_word(), early.basis(32, 0))
    require(psi[0][0] == early.Z and any(x[0] != early.Z for x in psi[1:]), "HQ5")
    for x in range(32):
        coefficient = sum((-1)**bin(k & x).count("1") for k in range(32))
        require(coefficient == 0 or psi[x][0] == early.Z, "HY17")
    print("HY12-17: anchor, quadratic dark control and zero mean of 32 masks")


def records():
    p, a, g = native.P, native.A, native.G_LOCAL
    v, flip = sp.Matrix([a,p]), sp.Matrix([[0,1],[1,0]])
    # Real terminal PW1: CX(r,t); G_t; CX(r,t).
    c = native.Gate("CX", (0,1))
    word = native.Execution(2, (), (), (c, native.Gate("G", (1,)), c))
    encoder = native.word_matrix(word)
    Q, Z, Q2, f = sp.symbols("Q Z Q2 f", positive=True)
    sectors = []
    for e in (0,1):
        out = encoder*sp.kronecker_product((-1)**e * flip**e * v, v)
        mass = [sp.expand(z*z) for z in out]
        u, w = (p,p**2) if e == 0 else (p**2,p)
        same(mass, [u*p**6, u*4*p**3, w, 0], "NPS2 event and tail")
        sectors.append(mass)
        t = g.T * sp.Matrix([a, (-1)**e*p])
        same([t[1]**2], [4*p**3*e], "HY18")
    q = sp.expand((1-Q)*sectors[0][2] + Q*sectors[1][2])
    equal(q, p**2+p**3*Q, "LC3")
    code = p*(1-4*p**3*Q)+p**2*4*p**3*Q
    equal(-code.diff(Q)/code, 4*p**3*(p-p**2)/code, "HY19")
    # All eight names, no rejected mass. 001 and 010 have equal prior.
    prior = [p**(3+sum(b)) for b in product(range(2), repeat=3)]
    equal(sum(prior), 1, "every name retained")
    for law, sign in ((q,-1), (1-q,1)):
        u, w = Z*prior[1]*law, Z*prior[2]*law.subs(Q,Q2)
        equal(u/w, law/law.subs(Q,Q2), "equal weight posterior ratios")
        equal(-u.diff(Q)/u, sign*p**3/law, "oriented field source")
        equal(-(u*f).diff(Q)/(u*f), sign*p**3/law, "common multiplication")
    equal(q.diff(Q)+(1-q).diff(Q), 0, "summed response")
    equal((f*q)/(f*q+f*(1-q)), q, "name-dependent charge hidden in conditional law")
    require(sp.simplify(prior[1]*f/prior[2]-1) != 0, "charge visible in joint law")
    print("HY18-25: exact PW1, posterior ratios, both orientations and hidden charge")


def refinement():
    # Reconstruct the actual SC6 acceptance count before averaging the shared SITE.
    p = native.P
    yp, ym, f, z, xp, xm, material = sp.symbols("yp ym f z xp xm material")
    variables = (yp, ym, f, z, xp, xm, material)
    for bits in product(range(2), repeat=7):
        b1,b2,b3,b4,b5,b6,b7 = bits
        count = sum((b1*b3, b2*b4, 1-b1*b4, 1-b2*b3,
                     b5*b7, b6*b4, 1-b5*b4, 1-b6*b7))
        require(count == 4+(b1-b2)*(b3-b4)+(b5-b6)*(b7-b4), "eight actual clauses")
    # Multi-affine polynomials are fixed by those 128 vertices.
    count = 4+(yp-ym)*(f-z)+(xp-xm)*(material-z)
    require(all(sp.degree(count, v) <= 1 for v in variables), "separate affinity")
    K, Qdot, Fdot = sp.symbols('K Qdot Fdot', positive=True)
    x, y = sp.symbols("x y")
    z0 = sp.Rational(1, 2**20)
    energy, u = p**2*(1+x), p+p**2*y
    ell, beta = 4*energy*(1-energy), 4*u**2*(1-u**2)
    coef = ell+(1-ell)*beta
    report = z0*(coef+beta)-z0**2*coef*beta
    ry = sp.expand(report.diff(y).subs({x:0, y:0}))
    rx = sp.expand(report.diff(x).subs({x:0, y:0}))
    require(ry > 0 and rx > 0, "fixed SC1 slopes")
    s, D, chi, zeta, w = sp.symbols("s D chi zeta w", positive=True)
    # HX10. Ricci components in the orthonormal frame, in units (s/N)^2.
    r = (3+5*w)/4
    equal(-((5*w-2*r)-2*(r+1)), 5, "temporal Ricci")
    equal(5*w-2*r+2*r, 5*w, "longitudinal Ricci")
    equal(-(r+1)+r+1, 0, "transverse Ricci")
    c2 = 5*s**2/D
    equal(c2*D, 5*s**2, "two field normalization")
    qx = c2*((1+chi*zeta)**2-w)
    equal(qx.diff(chi).subs(chi,0), 2*c2*zeta, "HY30 material derivative")
    for head, slope in ((p, -p**3), (p**2, p**3)):
        d = head + 4*K*slope
        joint = []
        for b in (0,1):
            atom = material if b else 1-material
            probability = atom*(head+slope*K*count.subs(material,b))
            joint.append(probability)
            # The leading derivative is read at delta=eps=0 after division by alpha*eps.
            common = {yp:z, ym:z, xp:z, xm:z, f:z, material:z}
            lead = (probability.diff(f)*rx*Fdot - probability.diff(material)*ry*Qdot)
            equal(lead.subs(common), -(2*b-1)*d*ry*Qdot, "HY31 for every r,b")
        equal(sum(joint), head + slope*K*count, "NPS2 margin")
        vr = sp.symbols("vr", positive=True)
        # The atom weights are linear in vr so use independent symbolic conditional masses.
        A, B = sp.symbols("A B", positive=True)
        masses = [(1-vr)*A, vr*B]
        total = sum(masses)
        full = sum(term.diff(vr)**2/term for term in masses)
        coarse = total.diff(vr)**2/total
        extra = sum(term*(term.diff(vr)/term-total.diff(vr)/total)**2 for term in masses)
        equal(full, coarse+extra, "HY27 conditional information")
    print("HY26-32: 128 flag patterns, fixed SC1 slopes, HX10 and all four refined responses")


def compatibility():
    # Sharp name test diagonalizes D. A second sharp nontrivial test
    # forces each diagonal pair equal. For an unsharp comparison the
    # sharp bound is attained with a classical marker and sqrt weights.
    x, y, b, L = sp.symbols("x y b L", real=True)
    F = sp.ones(2)/2
    D = sp.diag(x,y)
    same(F*F,F,"balanced projection")
    same(D*F-F*D, (x-y)*sp.Matrix([[0,1],[-1,0]])/2, "HY33-34 commutant")
    e, f = sp.symbols("e f", positive=True)
    vis = 0
    for s,t in ((e,f),(1-e,1-f)):
        root = sp.diag(sp.sqrt(s),sp.sqrt(t))
        M = root*F*root
        same(M+root*(sp.eye(2)-F)*root,sp.diag(s,t),"both joint effects")
        vis += 2*M[0,1]
    loss = ((sp.sqrt(e)-sp.sqrt(f))**2+(sp.sqrt(1-e)-sp.sqrt(1-f))**2)/2
    equal(1-vis,loss,"HY36 sharp contrast")
    # Real v birth and complementary rotation G on the conditional pair.
    p, a = native.P, native.A
    G = native.G_LOCAL
    plus, minus = sp.Matrix([a,p]), sp.Matrix([a,-p])
    mix = G.T*sp.diag(1,0)*G
    equal(((plus.T*mix*plus)[0]-(minus.T*mix*minus)[0]),-4*p**3,
          "contrast for two known phases")
    equal(mix[0,1]**2,p**3,"nonmaximal exact G already mixes names")
    same((D*mix-mix*D)[0:1,1:], sp.Matrix([[-a*p*(x-y)]]),"exact second test")
    # Data processing for any retained detail and an additional bit.
    i, q = sp.symbols("i q", positive=True)
    weighted = (1-q)*((1-e)*x+e*y)+q*((1-f)*b+f*L)
    equal(weighted.diff(q),((1-f)*b+f*L)-((1-e)*x+e*y),"HY35 arbitrary prices")
    equal((1-e)*i+e*i,i,"HY46 pre-record invariant")
    # Denominator term in the material conditional probability vanishes
    # at leading order after factoring alpha*epsilon.
    k, A, delta, r, B, C = sp.symbols("k A delta r B C", positive=True)
    tdot = ((-r*k + A*delta*B)*r - A*C*A*delta*B)/r**2
    equal(tdot.subs(delta,0),-k,"HY38 conditional leading term")
    print("HY33-38: joint effects, optimal contrast and conditional refinement")


def bank_return():
    p, a = native.P, native.A
    u, d = (a+p)/2, (a-p)/2
    Q = sp.symbols("Q", positive=True)
    t = sp.sqrt(Q*(1-Q))
    E = sp.Matrix([[Q,t],[t,1-Q]])
    P, I = sp.diag(1,0), sp.eye(2)
    same(E*E,E,"HY40 projector")
    same(P*E*P,Q*P,"compression")
    W = I-2*E
    same(W*W,I,"reflection")
    for sign, law in ((1,p-p**3*Q), (-1,p**2+p**3*Q)):
        out = (u*W+sign*d*I)[:,0]
        h = u*(1-2*Q)+sign*d
        equal(out[0]**2,h*h,"HY39 return")
        equal(out[1]**2,4*u*u*Q*(1-Q),"HY39 failure")
        equal(out.dot(out),law,"no head lost")
        equal((h*h).diff(Q),-4*u*h,"pass slope")
        equal((out[1]**2).diff(Q),4*u**2*(1-2*Q),"fail slope")
    # Actual routed inverse on a WORK wire, then port, leaves Spin alone.
    gates = tuple(native.Gate("G",(k,)) for k in (0,1))
    forward = native.Execution(4,(),(),gates,native.G_CX_SOURCE_I,0,(2,3))
    back = native.inverse_word(forward,max_qubits=4,max_expanded_stages=16)
    require(len(back)==16,"inverse length")
    inverse = native.Execution(4,(),(),back,native.G_CX_SOURCE_I,0,(2,3))
    native.validate_execution(inverse,max_qubits=4,max_expanded_stages=16)
    same(native.word_matrix(inverse)*native.word_matrix(forward),sp.eye(16),
         "port/WORK/Spin inverse on every column")
    R = sp.Rational
    require(R(3,5)<p<R(5,8) and R(3,4)<a<R(4,5),"golden intervals")
    require(6*R(5,8)**7<R(3,8)<p/(a+p)<R(1,2),"both heads regular")
    require(1-16*R(5,8)**7>R(2,5),"HY41 worst count")
    require(R(2,5)*u-d>R(9,50),"HY42 both signs")
    B,C,D,l,m,n = sp.symbols("B C D l m n",positive=True)
    gram = sp.Matrix([[1,l,m],[l,1,n],[m,n,1]])
    v = sp.Matrix([B,C,D])
    equal(sum(v)**2-(v.T*gram*v)[0],2*(B*C*(1-l)+B*D*(1-m)+C*D*(1-n)),
          "HY43 arbitrary marker overlaps")
    # Orthogonal histories, full normalized LC4 target and unread marker.
    r = B+C
    rot = sp.Matrix([[sp.sqrt(B),sp.sqrt(C)],[-sp.sqrt(C),sp.sqrt(B)]])/sp.sqrt(r)
    same(rot*rot.T,I,"conditional recovery unitary")
    amplitudes = rot*sp.diag(sp.sqrt(B),sp.sqrt(C))
    same(amplitudes*sp.ones(2,1), sp.Matrix([sp.sqrt(r),0]),"coherent return")
    equal(r-amplitudes[0,:].dot(amplitudes[0,:]),2*B*C/r,"HY45 archived gap")
    x = sp.Matrix([sp.sqrt(Q),sp.sqrt(1-Q)])
    L = P*x*x.T-x*x.T*P
    same(L.T,-L,"legal real direction")
    equal(2*(x.T*P*L*x)[0],2*Q*(1-Q),"HY44 full derivative")
    rho = sp.diag(B,C)/r
    same(P*rho-rho*P,sp.zeros(2),"stationary mixed obstruction")
    equal((P*rho).trace()*(1-(P*rho).trace()),B*C/r**2,"no certain outcome")
    z = sp.Matrix([1,sp.I])/sp.sqrt(2)
    J = sp.Matrix([[0,-1],[1,0]])
    equal((z.conjugate().T*(P*J-J*P)*z)[0],0,"complex obstruction")
    equal((z.conjugate().T*P*z)[0],sp.Rational(1,2),"uncertain in real class")
    print("HY39-45: original pointer, routed return, marker loss and recovery")


def ledger():
    q, x, y, C, D, h0, h1, ell = sp.symbols("q x y C D h0 h1 ell",positive=True)
    entropy = -((1-q)*sp.log(1-q)+q*sp.log(q))/ell
    # Independent charge per leaf on a joint two-head tree.
    H = lambda a: -a*sp.log(a)/ell
    Hbin = lambda a: H(a)+H(1-a)
    ent = H((1-q)*(1-x))+H((1-q)*x)+H(q*(1-y))+H(q*y)
    # Expand as formal logs on the positive interior q,x,y in (0,1).
    equal(sp.expand_log(ent-entropy-(1-q)*Hbin(x)-q*Hbin(y),force=True),0,
          "joint entropy")
    price = (1-q)*C+q*D-entropy-(1-q)*h0-q*h1
    equal(price.diff(q),D-h1-C+h0+(sp.log(q)-sp.log(1-q))/ell,
          "HY47 slope incl complete record")
    p = native.P
    equal(p**2/(1-p**2),p,"slope threshold for original code")
    # Chi-square bound via sqrt coordinates, no minimum atom required.
    equal((x-y)**2-(x*x-y*y)**2/(2*(x*x+y*y)),
          (x-y)**4/(2*(x*x+y*y)),"HY48 entropy correction")
    equal(2*(x*x+y*y)-(x+y)**2,(x-y)**2,"HY48 second moments")
    # One and the same receipt before registration and after either head.
    Q, r, s = sp.symbols("Q r s",positive=True)
    mix = lambda t,v,w: (1-t)*v+t*w
    equal(mix(q,x,y)-mix(Q,x,y),(q-Q)*(y-x),"HY49 two cuts")
    equal(mix(q,x,y)-mix(Q,r,s),
          (q-Q)*(y-x)+(1-Q)*(x-r)+Q*(y-s),"HY50 weighted error")
    both = (1-q)*Hbin(x)+q*Hbin(x)
    common = (1-q)*(1+C)+q*(2+C)-entropy-both
    equal(common.diff(q),1+(sp.log(q)-sp.log(1-q))/ell,"unchanged LC8")
    # A charge for the conjunction of receipt and head survives.
    surcharge = q*x
    equal((common+surcharge).diff(q)-common.diff(q),x,"extra interaction")
    # The entropy modulus used for the change in mixing weights is concave.
    equal(Hbin(q).diff(q,2),-1/(q*(1-q)*ell),"HY50 concavity")
    print("HY46-50: full record, both cuts, stability and omitted charge control")


if __name__ == "__main__":
    grammar()
    polarize()
    control()
    records()
    refinement()
    compatibility()
    bank_return()
    ledger()
