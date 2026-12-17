"""One raw bank, three response blocks. See D0_GR_ONE_BANK_RU.md.

Exact algebra for the frozen A11 graph, polar substitution, audit, adjoint,
nonproduct raw probe and protected selector. Separate high-precision test on
the existing two-cell geometry. Does not emit the full physical clock.
"""
from collections import Counter
from fractions import Fraction as F
from itertools import product
from math import lcm, prod
import json

from check_blind_comparison import (K, ONE, P, ZERO, here, mp, chart, need,
                                    moments, det_action, report_polynomial)


def real(value):
    # For cancellation use the rational norm divided by the large conjugate.
    a,b = value.a, value.b
    p = (mp.sqrt(5)-1)/2
    def decimal(x):
        return mp.mpf(x.numerator)/x.denominator
    if a*b < 0:
        return decimal(a*a-a*b-b*b)/(decimal(a)-decimal(b)*(1+p))
    return decimal(a)+decimal(b)*p


def selector():
    # JU30: one protected name; no appeal to an external uniform selector.
    w = 22*P**30*(7+6*P+P**2)
    law = [(8, 7), (9, 6), (10, 1)]
    need(w.b and w.sign() > 0 and (1-320*w).sign() > 0, "two independent weights")
    need(sum(c*k*P**(20+k) for k, c in law) == w, "pin one")
    need(sum(c*(22-k)*P**(21+k) for k, c in law) == w, "pin zero")
    table = report_polynomial(-1)
    a = (1-(1-2*P**3)**8)**94
    gain = 4*P**6*a*table[1, 0]
    lam = table[0, 1]/table[1, 0]
    need(gain.sign() > 0 and lam.sign() < 0, "ZQ1")
    # Include both signs, reciprocal p and the true A12 orientation.
    coeff = [gain, gain*lam, gain*lam*(1+P), -gain*K(F(7, 5))]
    groups = []
    for t in coeff:
        v = t.b/w.b
        groups.append((t.a-v*w.a, v))
    D = lcm(*(i.denominator for row in groups for i in row))
    weights = [(int(D*u), int(D*v)) for u, v in groups]
    count = 1+sum(abs(u)+abs(v) for u, v in weights)
    n, power = 1, w
    while 320**n < count or (4*count*power-1).sign() > 0:
        n, power = n+1, power*w
    for i, (u, v) in enumerate(weights):
        need(K(u)+v*w == D*coeff[i], "protected coefficient")
    # Each nonconstant score can be sampled as a product of <= 3 signs.
    for means in product((F(-1, 4), F(3, 8)), repeat=3):
        for orientation in (-1, 1):
            prob = sum(prod((1+s*x)/2 for s, x in zip(bits, means))
                       for bits in product((-1, 1), repeat=3)
                       if prod(bits) == orientation)
            need(2*prob-1 == orientation*prod(means), "three isolated answers")
    print("protected Q(p) test, four coefficient groups, depth", n)
    return lam, gain


def raw_lift():
    # Real amplitude table: rows r,s1,s2,unused; columns 1,0,15,unused.
    # Squared initial norm need not be 1: all increments below are divided
    # by the same norm, including the unused coordinate.
    A = [[F(6+i*5-j*(i+1), 40) for j in range(4)] for i in range(4)]
    norm2 = lambda B: sum(z*z for row in B for z in row)
    n = norm2(A)
    def obs(B):
        return ([sum(2*B[0][i]*B[j][i] for i in range(4))/n for j in (1, 2)] +
                [sum(2*B[i][0]*B[i][j] for i in range(4))/n for j in (1, 2)])
    need(A[0][0]*A[3][3] != A[0][3]*A[3][0], "entangled input")
    for sign in (-1, 1):
        inc = [F(sign*j, 10000) for j in (1, -2, 4, -3)]
        B = [row.copy() for row in A]
        for j in (1, 2):
            B[j][3] += n*inc[j-1]/(2*A[0][3])
            B[3][j] += n*inc[j+1]/(2*A[3][0])
        # d is killed by all probes. Only need its final squared amplitude.
        d2 = A[3][3]**2 + n - norm2(B)
        need(d2 > 0 and norm2(B)-A[3][3]**2+d2 == n, "exact normalization")
        need([x-y for x, y in zip(obs(B), obs(A))] == inc, "finite inverse")
    for corr in (F(1, 8), F(-1, 8)):
        law = {(a,b): (1+a*F(1, 5)+b*F(-1, 4)+a*b*corr)/4
               for a,b in product((-1, 1), repeat=2)}
        need(min(law.values()) > 0 and sum(law.values()) == 1, "interior")
        need([sum(z*v for (a,b),v in law.items() for z in [(a,b)[j]])
              for j in (0, 1)] == [F(1, 5), F(-1, 4)], "marginals")
        need(sum(a*b*v for (a,b),v in law.items()) == corr, "surviving free row")
    # A11 with flat links and a spacelike difference, scaled u and Psi.
    t = F(1, 100)
    v = lambda i: -(1+i*t)**4
    need(v(2)-4*v(1)+6*v(0)-4*v(-1)+v(-2) == -24*t**4, "two-block obstruction")


def mixed_face():
    # The original null basis has spacelike coordinates 2 and 3.
    # Exact rational polar rotation of I+tJ and full second quantization.
    import sys
    sys.path.insert(0, str(here.parents[2]/"d0_two_agent_pilot_2026-11-13/direct/round11"))
    from source_operator_dag import exterior_plain, ETA, masks
    for i in (-3, -1, 1, 2):
        b = F(i,100)
        c, s = (1-b*b)/(1+b*b), 2*b/(1+b*b)
        t = s/c
        need(c*c+s*s == 1 and s*s*(1+t*t) == t*t, "polar fixture")
        P4 = [[1,0,0,0], [0,1,0,0], [0,0,c,-s], [0,0,s,c]]
        U = exterior_plain(P4)
        # Differential dΛ(J) on every exterior degree using the
        # independent derivative of the two-dimensional rotation.
        # On a basis containing both or neither spatial axis it is zero.
        trace = 0
        for a in range(16):
            if bool(a & 4) == bool(a & 8):
                continue
            j = a ^ 12
            sign = 1 if a & 4 else -1
            need(ETA[2][2] == ETA[3][3] == -1 and
                 len(masks(j)) == len(masks(a)), "spacelike plane")
            trace += sign*U[a][j]
        need(trace == -8*s, "full trace in mixed coframe difference")


def exact_graph(lam, g):
    path = here.parents[2]/"d0_two_agent_pilot_2026-11-13/direct/round11"
    dag = json.loads((path/"SOURCE_TENSOR_DAG.json").read_text())
    nodes, links = dag["nodes"], dag["link_nodes"]
    # Remove the R2 subexpressions and feed their output directly from
    # the 16 links with 16 polar unknowns each. Keep all minors, multiplications and signs.
    cuts = {i for entry in links.values() for row in entry["R2"] for i in row}
    need(len(cuts) == 16*16 and len(dag["faces"]) == 6, "all distinct links")
    variables = {i:n["name"] for i,n in enumerate(nodes) if n["op"] == "var"}
    need(len(variables) == 282, "282 raw coordinates")
    V, formulas = {}, {}
    def leaf(v):
        V[len(V)] = v
        return len(V)-1
    def gate(op, i, j):
        k = leaf(V[i]+V[j] if op == "+" else V[i]*V[j])
        formulas[k] = (op, i, j)
        return k
    raw = {i:leaf(K(F((i*31)%53-24, 101))) for i in variables}
    for i,name in variables.items():
        s = name.split("/")
        if s[0] == "X":
            V[raw[i]] = V[raw[i]]/1000
        if s[0] == "u":
            V[raw[i]] = K(F(3,5)*dag["constants"]["eta"][int(s[1])][int(s[2])])+V[raw[i]]/100
    index = dict(raw)
    eta = dag["constants"]["eta"]
    idx = range(4)
    # The true section U and a genuinely off-group M=U B. All rational.
    # B diagonal with b_0=b_1 commutes with the null-frame eta.
    polar = []
    for pos, entry in enumerate(links.values()):
        u = F(61+pos, 67)
        U = [u,1/u,F(1),F(1)]
        B = [F(31,30),F(31,30),F(39,40),F(51,50)]
        for i,j in product(idx, repeat=2):
            v = K(U[i] if i == j else 0)
            V[raw[entry["raw"][i][j]]] = v*B[j]
            index[entry["R2"][i][j]] = leaf(v)
        polar.append((entry, U, B))
    def load_node(i):
        if i in index:
            return index[i]
        node = nodes[i]
        if node["op"] == "const":
            k = leaf(K(F(node["a"]), F(node["b"])))
            formulas[k] = ("const", None, None)
        else:
            args = list(map(load_node, node["args"]))
            k = args[0]
            for j in args[1:]:
                k = gate("+" if node["op"] == "add" else "*", k, j)
        index[i] = k
        return k
    f, q = map(load_node, dag["roots"].values())
    need(V[f].sign() and V[q].sign(), "both action legs")
    # Rows are linear functionals of (dx,dx'). Normalize here by taking k=1
    # in unscaled coordinates. Scaling is a diagonal change of variables.
    N = len(V)
    direction = [K(F((i*7)%29-14, 91)) for i in range(N)]
    adj = [ZERO]*N
    adj[f], adj[q] = ONE, lam
    dup = [ZERO]*N
    for k,(op,i,j) in formulas.items():
        if op == "const":
            direction[k] = ZERO
        elif op == "+":
            direction[k] = direction[i]+direction[j]
        else:
            direction[k] = direction[i]*V[j]+V[i]*direction[j]
    for k in reversed(formulas):
        op,i,j = formulas[k]
        if op == "const":
            continue
        adj[i] += adj[k]*(V[j] if op == "*" else ONE)
        if op == "*":
            dup[j] += adj[k]*V[i]
            adj[j] += adj[k]*V[i]
        else:
            adj[j] += adj[k]
    rootslope = direction[f]+lam*direction[q]
    need(rootslope == sum(adj[k]*direction[k] for k in V if k not in formulas),
         "reverse-mode contraction")
    # Check both sets of independently varied columns, not just dx'=dx.
    left, right = [ZERO]*N, [ZERO]*N
    left[f], left[q] = ONE, lam
    for k,(op,i,j) in formulas.items():
        left[k] -= adj[k]
        if op != "const":
            left[i] += adj[k]*(V[j] if op == "*" else ONE)
            if op == "*":
                right[j] += adj[k]*V[i]
            else:
                left[j] += adj[k]
    for k in V:
        need(right[k] == dup[k] and left[k]+dup[k] ==
             (ZERO if k in formulas else adj[k]), "all duplicate and gate rows")
    # For diagonal B, write H=eta U^-1 dU and D=eta U^-1 dM.
    # H+H^T=0, D-D^T+H^T B-B H=0. Pull back the entire dual.
    # Present a new direction on M; use a separate forward differentiation.
    pi = [1,0,2,3]
    sign = [1,1,-1,-1]
    loads = {k:adj[k] for k in raw.values()}
    extra = []
    for entry,U,B in polar:
        m = [[raw[j] for j in row] for row in entry["raw"]]
        z = [[index[j] for j in row] for row in entry["R2"]]
        def factor(i):
            return U[pi[i]]*sign[i]
        H = [[direction[m[pi[i]][j]]/factor(i) for j in idx] for i in idx]
        for i,j in product(idx,repeat=2):
            need(eta[i][pi[i]] == sign[i], "null frame")
            a = adj[z[pi[i]][j]]*factor(i)
            b = adj[z[pi[j]][i]]*factor(j)
            v = (a-b)/(B[i]+B[j])
            loads[m[pi[i]][j]] += v/factor(i)
            direction[z[pi[i]][j]] = factor(i)*(H[i][j]-H[j][i])/(B[i]+B[j])
            # sym and skew adjoints satisfy two equations for this pair.
            sym = -a+B[i]*v
            need(sym == -b-B[j]*v, "independent polar normal equations")
            # Separate U and U' also in the symmetric equations. Columns
            # from the second factor go to the duplicate, not the first.
            ucol, mcol = z[pi[i]][j], m[pi[i]][j]
            left[ucol] += (sym/2-B[i]*v)/factor(i)
            right[ucol] += (sym/2)/factor(i)
            right[mcol] += v/factor(i)
            extra.extend([sym, v, a, b])
            ui, uj = V[z[i][i]], V[z[j][j]]
            need(ui*eta[i][j]*uj==K(eta[i][j]), "polar sym primal")
            need(ui*eta[i][j]*V[m[j][j]] == uj*eta[j][i]*V[m[i][i]],
                 "polar skew primal")
    for j,load in loads.items():
        left[j] -= load
    for j in V:
        # With coefficient -right[j] for the (t'_j-t_j) row.
        need(left[j]+right[j]==ZERO, "all independent primal columns")
    need(all((2**128-2*x.absolute()).sign()>0 for x in right),
         "all duplicate adjoints interior")
    for k,(op,i,j) in formulas.items():
        if op == "+":
            direction[k] = direction[i]+direction[j]
        elif op == "*":
            direction[k] = direction[i]*V[j]+V[i]*direction[j]
    need(direction[f]+lam*direction[q] == sum(loads[k]*direction[k] for k in loads),
         "all the way back to raw bank")
    need(len(formulas)+len(raw)+len(cuts)==N, "every gate accounted")
    # Compile the complete score dictionary for one open stencil. In this
    # test each independent slot uses the same scale. Use unhalved equations
    # off the diagonal and U_i^T eta U'_i-eta_ii on each diagonal.
    L, k = 2**32, 2**128
    need(all((L-2*x.absolute()).sign()>0 for x in V.values()),"forecast margin")
    need(all((k-32*x.absolute()).sign()>0 for arr in
             (adj,dup,loads.values(),extra) for x in arr),"dual scaling margin")
    terms = Counter()
    def add(weight,n=1):
        if weight != ZERO:
            terms[K.of(weight).absolute()] += n
    add(K(L))
    add(lam*L)
    add(K(k*L),2*N)  # duplicate row
    for name in variables.values():
        add(K(k*L))
        add(K(k*{"M":32*2049, "u":16*2049, "X":1}[name.split("/")[0]]))
    for op_id,(op,i,j) in formulas.items():
        add(K(k*L))
        if op=="const":
            add(k*V[op_id])
        elif op=="+":
            add(K(k*L),2)
        else:
            add(K(k*L*L))
    # Each of the four diagonal entries has 4 terms, 6 symmetric
    # and 6 skew off-diagonal equations each have 8. 4 constants total
    # counting the two nonzero off-diagonal entries separately.
    add(K(k*L*L),len(polar)*(4*4+12*8))
    add(K(k),len(polar)*2)
    add(K(2*k),len(polar))
    w = 22*P**30*(7+6*P+P**2)
    blocks = []
    # Divide ALL coefficients by the common ZQ modulation at compile time.
    # No charge is conditioned on a success in the new dictionary.
    for coeff,num in terms.items():
        t = (coeff*g)/g
        v = t.b/w.b
        blocks.append((t.a-v*w.a,v,num,t))
    den = lcm(*(z.denominator for a,b,_,_ in blocks for z in (a,b)))
    n0,n1 = 0,0
    for a,b,num,t in blocks:
        n0 += num*abs(int(den*a))
        n1 += num*abs(int(den*b))
        need(K(int(den*a))+int(den*b)*w == den*t,"complete signed dictionary")
    count = 1+n0+n1
    n = (count.bit_length()-1)//9
    while 320**n<count or (4*count*w**n-1).sign()>0:
        n += 1
    need(320**n>=count and (1-4*count*w**n).sign()>=0,"dictionary fits")
    q0 = w**n*(1+(K(n0)+n1*w)/2)
    actual = w**n*den/2
    qstar = q0+actual*(V[f]+lam*V[q])
    z = K(F(1,2**20))
    need(qstar.sign()>0 and (1-4*qstar).sign()>0,"price strip")
    gamma = 4*z*z*(1-2*qstar)*actual/((1-z*qstar)*(1-z+z*qstar))
    need(gamma.sign()>0 and real(gamma)>0 and real(q0)>0,"positive log gain")
    need(abs(real(qstar)/real(q0)-1)<mp.mpf("1e-28"),"baseline dominates")
    need(abs(real(gamma)/(4*real(z)**2*real(actual)/(1-real(z)))-1)
         < mp.mpf("1e-28"),"log sensitivity")
    print("A11 stencil dictionary, terms",sum(terms.values()),"depth",n,
          "q0",mp.nstr(real(q0),10),"price gain",mp.nstr(real(gamma),10))
    print("A11 exact, 282 raw, 256 projected,",len(formulas),
          "constant/binary gates,",4*N,"independent score rows")
    return q0,actual


def field_test(lam, scales):
    # Recompute the existing collar at working precision. The source module's
    # 115-digit constants are sufficient for its independent trace comparison.
    mp.dps = 360
    h, base = chart.build()
    eta = chart.ETA
    l = real(lam)
    idx = range(4)
    pairs = list(chart.PAIRS)
    zero = [mp.mpf(i % 7-3)/10000 for i in range(42)]
    center = chart.fields(zero,h,base)
    B = mp.diag([1+mp.mpf(j+1)/100 for j in idx])
    eps = mp.mpf("1e-42")
    def raw(nodes):
        e, U = nodes[1]["e"], nodes[1]["U"]
        return eta*e.T**-1, [A*B for A in U], nodes[0]["v"][:,0]*h
    u, M, matter = raw(center)
    # Build the post-elimination load by elementary ambient directions;
    # never refit it at either finite endpoint.
    def action(nodes):
        return sum(h**4*(a+l*b) for a,b,_ in (moments(nodes,j) for j in range(2)))
    def probe(i):
        nodes = chart.fields(zero,h,base)
        if i < 16:
            nodes[1]["e"][divmod(i,4)] += 1j*eps
        elif i < 40:
            r, n = divmod(i-16,6)
            X = mp.matrix(4)
            a,b = pairs[n]
            X[a,b], X[b,a] = 1j*eps, -1j*eps
            nodes[1]["U"][r] *= chart.cayley(eta*X)
        else:
            nodes[0]["v"][i-40,0] += 1j*eps/h
            nodes[1]["v"][i-40,0] -= 1j*eps/h
        return mp.im(action(nodes))/eps
    weights = list(map(probe,range(42)))
    e = center[1]["e"]
    def shift(t):
        du, new, mat = t
        de = -e*(du-u).T*(u.T**-1)
        values = [de[i,j] for i,j in product(idx,repeat=2)]
        for r,V in enumerate(new):
            D = eta*chart.v_inv(center[1]["U"][r])*(V-M[r])
            values.extend((D[i,j]-D[j,i])/(B[i,i]+B[j,j]) for i,j in pairs)
        values.extend([mat[k]-matter[k] for k in (0,1)])
        return mp.fdot(weights,values)
    # Use the measured scale of the one-stencil dictionary for this separate
    # sensitivity diagnostic. The two-cell collar is not that circuit.
    q0,attenuation = map(real,scales)
    z,r = mp.mpf(2)**-20,4
    q = q0+attenuation*action(center)
    gain = r*z*z*(1-2*q)*attenuation/((1-z*q)*(1-z+z*q))
    def price(nodes):
        t = q+attenuation*shift(raw(nodes))
        return 1000-r*mp.log((1-z*t)*(1-z+z*t))
    worst = 0
    dt = mp.mpf("1e-30")
    for i in range(42):
        def endpoint(delta):
            x = zero.copy()
            x[i] += delta
            return chart.fields(x,h,base)
        ref = mp.im(det_action(endpoint(eps*1j),1,l))/eps
        need(abs(ref)>mp.mpf("1e-55"),"nonzero independent field")
        value = -(price(endpoint(dt))-price(endpoint(-dt)))/(2*dt*gain)
        worst = max(worst,abs(value/ref-1))
    need(worst<mp.mpf("1e-49"),"42 fixed-control log secants")
    # All 10 symmetric directions per link are real, independent raw rows.
    for r in idx:
        for i,j in product(idx,repeat=2):
            if j<i:
                continue
            A = mp.matrix(4)
            A[i,j] = A[j,i] = mp.mpf(1)/500
            new = M.copy()
            new[r] += center[1]["U"][r]*eta*A
            need(abs(shift((u,new,matter)))<mp.mpf("1e-280"), "raw link normal")
    print("16+24+2 fixed-control real price, 40 normal probes, diagnostic gain",
          mp.nstr(gain,8),"max relative error",mp.nstr(worst,6))


if __name__ == "__main__":
    ratio, modulation = selector()
    raw_lift()
    mixed_face()
    scales = exact_graph(ratio, modulation)
    field_test(ratio, scales)
    print("one-bank stationary reduction only; GR_closed=false")
