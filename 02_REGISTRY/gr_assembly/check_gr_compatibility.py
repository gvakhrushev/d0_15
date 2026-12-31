"""Read all 74 consistency conditions on one stored §7 record, over rationals.

The geometric tests use one record, without any field variation or price.
The additional polarity account uses the two original proposals (П9) at
all 74 coordinates. Its counts are formed before comparing with the old
source. Both order responses are also recovered with one vote omitted.
The recorded examples are not an argument for necessity.
Run from the repository root with python3 -B.
"""
from fractions import Fraction as Q
from functools import lru_cache
from itertools import combinations, permutations, product
from math import gcd, isqrt
from pathlib import Path
import sys

import sympy as sp

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "research" / "sources" /
                       "d0_gr_2026-11-18" / "followups" / "2026-12-18"))
import check_gr_execution as execution

axes = range(4)
measures = range(2)
signs = (-1, 1)
zero = (0, 0, 0, 0)
eta = sp.diag(1, -1, -1, -1)
identity = sp.eye(4)
basis = [sp.Matrix(t).applyfunc(int) for t in execution.scene.old.bases]


def require(test, message):
    if not test:
        raise AssertionError(message)


def move(x, r, s):
    return tuple(a + s * (j == r) for j, a in enumerate(x))


def cayley(k):
    return (identity - k / 2).inv() * (identity + k / 2)


def relative(e, v):
    """C_i when e is the i-th column and v is already a frame vector."""
    return (e * v.T - v * e.T) * eta


def compare(n, read, widths=None, *, closed=False):
    """Extract four arrays from one common record. Nodes have even addresses.
    Read only the six coefficients belonging to each actual midpoint.
    """
    h = sp.Rational(1, n)
    m = n**6 if widths is None else widths

    @lru_cache(None)
    def integers(x):
        word = tuple(read(x))
        require(len(word) == 74 and all(int(j) == j for j in word), "old integers")
        return tuple(map(int, word))

    @lru_cache(None)
    def node(x):
        w = integers(x)
        e = sp.Matrix(4, 4, w[:16]) / m
        ell = tuple(sp.Rational(k, m) for k in w[64:66])
        y = tuple(sp.Matrix(w[66+4*a:70+4*a]) / m for a in measures)
        require(e.det() > 0 and min(ell) > 0, "common chart")
        return e, ell, y

    @lru_cache(None)
    def link(x, i, s):
        y = move(x, i, 2*s)
        e, l, v = node(x)
        f, p, u = node(y)
        row = integers(move(x, i, s))
        affine = []
        angle = sp.zeros(4)
        for a in measures:
            j = 16 + 24*a + 6*i
            k = s * sum((r*b for r, b in zip(row[j:j+6], basis)), sp.zeros(4)) / m
            require(k.T * eta + eta * k == sp.zeros(4), "Lorentz generators")
            shift = relative((e[:, i] + f[:, i]) / 2, (v[a] + u[a]) / 8)
            angle += (k - s * h * shift) / 2
            b = (p[a] / l[a]) * cayley(k)
            delta = s * h * (e[:, i] + b * f[:, i]) / 2
            g = sp.eye(5)
            g[:4, :4] = b
            g[:4, 4] = delta
            affine.append(g)
        return y, (*affine, cayley(angle))

    z = zero
    e, ell, v = node(z)
    volume, dual = e.det(), eta * e.inv().T
    w = sp.zeros(4, 2)
    dv = [sp.zeros(4, 2) for _ in axes]
    currents, unit = [], []
    for a in measures:
        total = 0
        for i in axes:
            for s in signs:
                f, p, u = node(move(z, i, 2*s))
                w[i, a] += s * (p[a] - ell[a]) / ((p[a] + ell[a]) * h)
                dv[i][:,a] += s * link(z, i, s)[1][2]*u[a]/(8*h)
                total += s * f.det() * (f.inv() * u[a])[i] / (8*h*volume)
        currents.append(total)
        unit.extend(e.T * eta * v[a] / 4 - w[:, a])

    origin = []
    angular = sp.zeros(4)
    curvature, deliveries, affine = {}, {}, {}
    price = 0
    for i, j in combinations(axes, 2):
        deliveries[i, j], deliveries[j, i] = sp.zeros(4), sp.zeros(4)
        flux = [sp.zeros(5), sp.zeros(5), sp.zeros(4)]
        for s, t in product(signs, repeat=2):
            x = z
            loops = [sp.eye(5), sp.eye(5), sp.eye(4)]
            for r, sign in ((i, s), (j, t), (i, -s), (j, -t)):
                x, edges = link(x, r, sign)
                loops = [a*b for a, b in zip(loops, edges)]
            require(x == z, "closed sequence of receipts")
            deliveries[i, j] += (s*t) * loops[2]
            deliveries[j, i] += (s*t) * loops[2].inv()
            for c, r in enumerate(loops):
                flux[c] += (s*t) * (r - r.inv()) / (8*h*h)
        for a in measures:
            origin.extend(flux[a][:4, 4])
            affine[a,i,j], affine[a,j,i] = flux[a], -flux[a]
            price += sp.trace(two_slots(e, v[a], i, j)*flux[a])
        require(flux[2].T * eta + eta * flux[2] == sp.zeros(4), "skew flux")
        curvature[i, j], curvature[j, i] = flux[2], -flux[2]
        angular[:, j] += flux[2] * dual[:, i]
        angular[:, i] -= flux[2] * dual[:, j]

    require(any(any(b) for b in curvature.values()), "nonzero curvature in replay")
    unadjusted = dict(curvature)
    correction, by_origin = sp.zeros(4), sp.zeros(4)
    for a in measures:
        field = dual * w[:, a]
        c = [relative(e[:, i], field) for i in axes]
        change = sum((c[i] * dual[:, i] for i in axes), sp.zeros(4, 1))
        require(change == -3*field, "relative change from four old issues")
        correction += change * w[:, a].T
        by_origin -= 3*v[a]*w[:, a].T/4
        length = (field.T * eta * field)[0]
        for i, j in curvature:
            source = (3*(w[j, a]*c[i] - w[i, a]*c[j])
                                  - length * bivector(e[:, i], e[:, j])) / 2
            curvature[i, j] -= source
            deliveries[i, j] -= 4*h*h*source
    first, second = triple_receipts(e, deliveries, h)
    triple = triple_sum(e, first, second)
    p_old = cut_accounts(e, deliveries, h)
    tensor = cyclic_response(e, curvature)
    r, pieces = pair_split(e, curvature, tensor)
    return_of_pair(e, v, affine, price, currents, r, pieces, n, closed)
    reuse_on_record(e, v, w, dv, unadjusted, currents, tensor, h, closed)
    active_places(e, w, dv, unadjusted, currents, tensor, h, closed)
    direct_names(e,triple,tensor)
    resid = oriented(e, curvature, tensor, exact_sum=closed)
    print(n, 'sum vs difference', float(max(map(abs, resid))), float(max(map(abs, tensor))))
    cyclic, mark, mismatch = compare_openings(p_old, e, curvature, tensor)
    print(n, "raw cut", float(mark), "difference in paired answers", float(mismatch))
    if closed:
        realize(e, curvature, cyclic)
    p = e.inv() * (angular - correction)
    require(tensor == p - sp.trace(p)*identity/2, "same 16 answers on this record")
    difference = list(angular - correction)
    blocks = [origin, unit, currents, difference]
    require(list(map(len, blocks)) == [48, 8, 2, 16], "all rows")
    require(all(val.is_Rational for row in blocks for val in row), "exact arithmetic")
    return blocks, angular, correction, tensor, angular-by_origin


def volume(z, x, y, t):
    return sp.Matrix.hstack(z, x, y, t).det(method="domain-ge")


def bivector(u, v):
    return (u*v.T - v*u.T) * eta


def cyclic_response(e, curvature):
    """Sum of the three signed two-order differences on each omitted face.
    Use the order z, F_ij e^r, e_r, e_k in the old four-list determinant.
    """
    dual = eta * e.inv().T
    def pair(i, j, k, z):
        return sum(volume(z, curvature[i, j] * dual[:, r], e[:, r], e[:, k])
                   for r in axes) / 2

    result = sp.zeros(4)
    for m in axes:
        i, j, k = (r for r in axes if r != m)
        for l in axes:
            z = e[:, l]
            result[m, l] = (-1)**m * (pair(i, j, k, z) + pair(j, k, i, z)
                                       + pair(k, i, j, z)) / e.det()
    return result


def left_product(a):
    r, i, j, k = a
    return sp.Matrix([[r, -i, -j, -k], [i, r, -k, j],
                      [j, k, r, -i], [k, -j, i, r]])


@lru_cache(None)
def signed_operators():
    """(В4) on the eight pairs of opposite answers. Rows and columns
    are the two outer polarities and the four quaternion names.
    A minus is the opposed name. No spin or metric data are inputs.
    """
    q = sp.zeros(4)
    k = sp.Matrix.vstack(sp.Matrix.hstack(q, -identity),
                         sp.Matrix.hstack(identity, q))
    out = sp.Matrix.vstack(sp.Matrix.hstack(q, identity),
                           sp.Matrix.hstack(identity, q))
    g = [out]
    for i in (2, 3, 1):
        a = left_product(identity[:, i])
        g.append(sp.diag(a, -a))
    require(g[1]*g[2]*g[3]*k == out and k*out*g[1]*g[2]*g[3] == sp.eye(8),
            "pure denial and unique final question")
    for i, j in product(axes, repeat=2):
        require(g[i]*g[j]+g[j]*g[i] == 2*eta[i,j]*sp.eye(8), "pairs at every origin")
        require(k*g[i] == -g[i]*k, "pass the final question")
    return k, g


def gamma(v):
    return sum((a*g for a, g in zip(v, signed_operators()[1])), sp.zeros(8))


def turn(f):
    """Recover the part fixed by the six angular responses alone."""
    g = signed_operators()[1]
    return sum((eta[i, i]*gamma(f[:, i])*g[i] for i in axes), sp.zeros(8))/4


def short_words():
    """Quantitative form of (В5а) on signed lists. Either a common
    old question or a signed start generates all readings in two uses.
    """
    k, g = signed_operators()
    letters = [k] + g[1:]
    words = [sp.eye(8)] + letters + [s*t for s,t in combinations(letters, 2)]
    x = sp.Matrix(sp.symbols("x:8"))
    z = sp.diag(1,-1,-1,-1)
    right = [z * left_product(-identity[:,i]) * z for i in (1,2,3)]
    q = sp.Matrix.hstack(*(sp.diag(s,s)*x for s in right))
    d = sp.Matrix.hstack(*(w*x for w in words))
    require((d*d.T-x.dot(x)*sp.eye(8)-q*q.T).expand()==sp.zeros(8), "two-use lower bound")
    require((q.T*q-x.dot(x)*sp.eye(3)).expand()==sp.zeros(3), "two-use upper bound")
    print("all signed sums recoverable with two further uses")


def from_rows():
    """All words act on BOTH conditional answers. Verify recovery from
    either signed row with no choice of test vector or total trace.
    """
    k, g = signed_operators()
    to_rows = sp.Matrix.vstack(
        sp.Matrix.hstack(identity, identity),
        sp.Matrix.hstack(identity, -identity))
    for i in range(8):
        for b in (0, 4):
            projected = sp.Matrix.hstack(*((to_rows*m)[b:b+4, i] for m in g))
            require(projected.T*projected == identity, "one actual row recovers all four letters")
    cross = sp.Matrix.vstack(sp.Matrix.hstack(sp.zeros(4),identity),
                             sp.Matrix.hstack(identity,sp.zeros(4)))
    change = sp.diag(identity,-identity)
    require(to_rows*g[0] == change*to_rows and
            to_rows*k == change*cross*to_rows, "the two switches and the last question")
    for i in (1,2,3):
        a = left_product(identity[:,(2,3,1)[i-1]])
        require(to_rows*g[i] == sp.diag(a,a)*cross*to_rows, "the opposite row")


def arbitrary_action():
    """An unconstrained operation on old names. Angular and final
    answers extract the same six coefficients, including the signs.
    Entry by entry this also applies to blocks acting on other records.
    """
    k, g = signed_operators()
    t = sp.Matrix(8, 8, sp.symbols("t:64"))
    f = sp.Matrix(4, 4, lambda j,i: eta[j,j]*sp.trace(g[j]*(t*g[i]-g[i]*t))/8)
    require((f.T*eta+eta*f).expand() == sp.zeros(4), "the measured angle is skew")
    for i, j in product(axes, repeat=2):
        before = sp.trace(g[j]*(k*t*g[i]-g[i]*k*t))/8
        formula = -sum(eta[r,r]*volume(identity[:,j],f[:,r],identity[:,r],identity[:,i])
                       for r in axes)/2
        require((before-formula).expand()==0, "no angular corrections invisible on old rows")
    print("all 64 entries of the continued comparison checked")


def verify_turn():
    short_words()
    from_rows()
    arbitrary_action()
    k, g = signed_operators()
    f = sum((x*m for x,m in zip(sp.symbols("f:6"),basis)), sp.zeros(4))
    u, z = (sp.Matrix(sp.symbols(name+":4")) for name in ("u","z"))
    b, v, w = turn(f), gamma(u), gamma(z)
    require((b*v-v*b-gamma(f*u)).expand() == sp.zeros(8), "issue acting on a vector")
    expected = sum(eta[i,i]*volume(z,f[:,i],identity[:,i],u) for i in axes)/2
    exchange = k*b*v-v*k*b
    require((w*exchange+exchange*w+2*expected*sp.eye(8)).expand() == sp.zeros(8),
            "the oriented four questions before taking a cyclic sum")
    for ix in range(8):
        names = sp.Matrix.hstack(*(m[:,ix] for m in g))
        require(names.T*names == identity, "four distinct absolute names")
    print("one old case suffices for the angular comparison")


@lru_cache(None)
def old_rows():
    """Change from the two polarities to the two conditional rows.
    The same matrix, divided by two, returns to the polarity basis.
    """
    t = sp.Matrix.vstack(sp.Matrix.hstack(identity, identity),
                         sp.Matrix.hstack(identity, -identity))
    fixed = sp.Matrix.vstack(identity, identity)
    depends = sp.Matrix.vstack(identity, -identity)
    return t, fixed, depends


def discharged(matrix):
    """Use only the nonconstant old continuation g,-g.
    A receipt after settling the claim is independent of the other row.
    """
    t, closed, opened = old_rows()
    op = t*matrix*t/2
    after = op*opened
    before = op*closed
    d0 = closed*after[:4,:]-before
    d1 = closed*after[4:,:]+before
    return d0, d1


def old_test(left, v, w):
    """L=(gamma(v)+J gamma(w))/2, one placement and one old use.
    Reconstruct all EIGHT independent numbers from the single test.
    """
    d0, _ = discharged(left)
    a, b = d0[4:,:]-d0[:4,:], -d0[:4,:]
    for g in axes:
        columns = sp.Matrix.hstack(identity[:,g],
            *(left_product(identity[:,r])[:,g] for r in (2,3,1)))
        u = columns.T*a[:,g]
        r = columns.T*b[:,g]
        recovered = sp.Matrix([u[0],*r[1:],-r[0],*u[1:]])
        require((recovered-sp.Matrix.vstack(v,w)).expand()==sp.zeros(8,1),
                "one old substitution recovers both tensors")


def old_trace(left, z):
    """Trace against a letter using ONLY two actual discharge errors.
    The other entries may have changed arbitrarily.
    """
    a, b = discharged(left)
    diag = a[4:,:]+b[:4,:]
    off = b[4:,:]-a[:4,:]
    q = left_product(sp.Matrix([0,z[3],z[1],z[2]]))
    return sp.trace(z[0]*diag+q*off)/16


def old_errors():
    k, g = signed_operators()
    v, w = (sp.Matrix(sp.symbols(name+":4")) for name in ("v","w"))
    old_test((gamma(v)+k*gamma(w))/2, v, w)
    t = sp.Matrix(8, 8, sp.symbols("p:64"))
    for l in axes:
        require((old_trace(t,identity[:,l])-sp.trace(g[l]*t)/8).expand()==0,
                "two substituted readings recover the angular trace")
    print("one placement of the last question recovers the old field comparison")


def retained_memory(e):
    """No hypotheses on the intermediate response, even on its ability
    to carry settled claims. Compare two linear maps on the full space
    of 384 unknown coefficients on six pairs.
    """
    k, _ = signed_operators()
    letters = [gamma(e[:,i]) for i in axes]
    theta = {}
    for i,j in combinations(axes,2):
        theta[i,j] = sp.Matrix(8, 8, sp.symbols(f"t{i}{j}_:64"))
        theta[j,i] = -theta[i,j]
    by_substitution, by_angle = sp.zeros(4), sp.zeros(4)
    for m in axes:
        i,j,r = (l for l in axes if l!=m)
        tri = ((i,j,r), (j,r,i), (r,i,j))
        left = sum((k*theta[a,b]*letters[c] for a,b,c in tri), sp.zeros(8))
        right = sum((letters[c]*k*theta[a,b] for a,b,c in tri), sp.zeros(8))
        for l in axes:
            by_substitution[m,l] = (-1)**m*2*old_trace(left,e[:,l])/e.det()
            by_angle[m,l] = (-1)**m*sp.trace(letters[l]*(left-right))/(8*e.det())
    metric = e.T*eta*e
    diff = metric*(by_substitution-by_angle)
    require((diff+diff.T).expand()==sp.zeros(4), "no unmeasured symmetric source")
    print("arbitrary extension on six pairs, same lowered symmetric source")


def oriented(e, curvature, tensor, exact_sum=False):
    """Keep the two possible placements of the final old question.
    Compare both combinations on every vector, not only under a trace.
    """
    k, _ = signed_operators()
    v = [gamma(e[:,i]) for i in axes]
    receipt = {p:k*turn(f) for p, f in curvature.items()}
    mismatch = sp.zeros(4)
    resid = []
    for m in axes:
        i,j,r = (l for l in axes if l!=m)
        tri = ((i,j,r), (j,r,i), (r,i,j))
        left = sum((receipt[a,b]*v[c] for a,b,c in tri), sp.zeros(8))
        right = sum((v[c]*receipt[a,b] for a,b,c in tri), sp.zeros(8))
        residual = sum((curvature[a,b]*e[:,c] for a,b,c in tri), sp.zeros(4,1))
        resid.extend(list(residual))
        require((left+right-k*gamma(residual)).expand() == sp.zeros(8),
                "sum and the unmarked identity")
        diff = left-right
        vec = -(-1)**m*e.det()*eta*e.inv().T*tensor[m,:].T
        old_test(left,vec,residual)
        require((diff-gamma(vec)).expand() == sp.zeros(8), "difference on the whole old space")
        for l in axes:
            # Only one signed origin and the same tested letter each time.
            mismatch[m,l] = -(-1)**m*(v[l]*diff+diff*v[l])[0,0]/(2*e.det())
        if exact_sum:
            require(left == -right, "actual cancellation of the sum")
    require((mismatch-tensor).expand()==sp.zeros(4), "all sixteen old signed readings")
    return resid


def triple_receipts(e, deliveries, h):
    """One open position in (Ск20), before presenting a fourth name.
    Both orientations are retained. No determinant, gamma matrices or
    knowledge of the answer for the fourth position is used here.
    """
    dual = eta*e.inv().T
    left, right = {}, {}
    for i,j in permutations(axes,2):
        first, second = sp.zeros(4,1), sp.zeros(4,1)
        for r in axes:
            given = eta*(deliveries[i,j]*dual[:,r])
            first += left_product(e[:,r])*given
            second += left_product(given)*e[:,r]
        left[i,j], right[i,j] = first/(32*h*h), second/(32*h*h)
    return left, right


def triple_sum(e, left, right):
    out = sp.zeros(4)
    for m in axes:
        i,j,k = (a for a in axes if a!=m)
        for a,b,c in ((i,j,k),(j,k,i),(k,i,j)):
            l = left[a,b]-left[b,a]
            r = right[a,b]-right[b,a]
            require((l[0], r[0]) == (0,0), "no real term in the two old changes")
            out[:,m] += left_product(l)*e[:,c]-left_product(e[:,c])*r
    return out


def direct_names(e, y, tensor):
    """The missing names with their signs, before the fourth use."""
    for m in axes:
        expected = -(-1)**m*(e.T*y[:,m]).T/e.det()
        require((expected-tensor[m,:]).expand() == sp.zeros(1,4),
                "same source from the issued signs before any fourth use")


def pending_calibration():
    """The three-name proof before adding the independent fourth.
    The old quaternion answer commutes with settling either premise.
    """
    k, g = signed_operators()
    t, closed, _ = old_rows()
    a,c,d = (sp.Matrix(sp.symbols(s+":4")) for s in ("a","c","d"))
    y = (left_product(c)*left_product(eta*a)*d-left_product(d)*left_product(eta*a)*c)/2
    third = k*(gamma(d)*gamma(a)*gamma(c)-gamma(c)*gamma(a)*gamma(d))/2
    require((third-gamma(eta*y)).expand()==sp.zeros(8), "the three old signed lists")
    # gamma takes 1,j,k,i, while the stored quaternion components use 1,i,j,k.
    answer = left_product(sp.Matrix([y[0],y[3],y[1],y[2]]))
    old = sp.diag(answer,answer)
    require((t*third*sp.eye(8)[:,4:])[:4,:].expand() == answer.expand(),
            "old answer after opening the other row")
    for b in (0,4):
        put = closed*sp.eye(8)[b:b+4,:]
        require(put*old == old*put, "a settled answer can be used again on either row")
    for i,z in enumerate(g):
        # In row coordinates the two conversions are C_0 and -swap.
        turn_row = g[0] if i == 0 else -g[0]*k
        settled = t*turn_row*third*t/2
        letter = left_product(identity[:,(0,2,3,1)[i]])
        use = sp.diag(letter.T,letter.T)*settled
        # Real overlap with the old name in BOTH rows, for both
        # orientations of the conditional. Other names do not contribute.
        for row,op in product((0,4),repeat=2):
            v = use[row:row+4,op:op+4]
            expected = 2*y[i]*identity if row==op else sp.zeros(4)
            require((v+v.T-expected).expand()==sp.zeros(4), "same name after conversion")
    print("the free fourth question and its settled use give the same oriented score")


def cut_accounts(e, deliveries, h):
    """One ordered match before taking the two differences. The four words
    start at the same old address. No curvature, inverse tensor formula or
    field equation as an input. The choice of which two roles deliver is
    still recorded here.
    """
    dual = eta * e.inv().T
    tables = {(i, i): sp.zeros(4) for i in axes}
    for (i, j), d in deliveries.items():
        trial = sp.zeros(4)
        for r in axes:
            # Row k, column l compares e_k with (d e^r) * star(e_l) * e_r.
            # Right multiplication by q is C L(star q) C with C conjugation.
            trial += e.T * left_product(d*dual[:, r]) * eta * left_product(eta*e[:, r]) * e
        tables[i, j] = trial / (32*h*h)
    return {(i, j, k, l): tables[i, j][k, l] for i, j, k, l in product(axes, repeat=4)}


def shift(s):
    return s[1:] + s[:1]


def unmarked(c):
    """Move the old cut in the signed comparison, with a fixed gain.
    The same rule is used on all inputs, including nonzero discrepancies.
    """
    return {w: sum(c[w[k:]+w[:k]] for k in axes)/12 for w in c}


def compare_openings(p, e, curvature, tensor):
    c = two_pairs(p)
    require(read_angle(e, c) == curvature, "all old angles without inverse fitting")
    require(c == four_readings(e, curvature), "direct match and four-list determinant")
    diff = {s: p[s]-p[shift(s)] for s in p}
    closed = unmarked(c)
    repaired = two_pairs(closed)
    require(all(closed[s] == closed[shift(s)] for s in p), "no preferred opening")
    require(two_pairs(unmarked(repaired)) == repaired, "one projection suffices")
    for i, j, k, l in c:
        defect = sum(diff[a, b, t, l] - diff[b, a, t, l]
                     for a, b, t in ((i, j, k), (j, k, i), (k, i, j)))
        require(defect == cycle3(c, i, j, k, l), "same third test at two cuts")
        require(cycle3(repaired, i, j, k, l) == 0, "the unmarked count is cyclic")
        if i < j < k:
            m = 6-i-j-k
            require(defect == (-1)**m * e.det() * tensor[m, l], "all 16 cut differences")
    require((repaired == c) == (not any(tensor)), "what was lost by unmarking")
    require((not any(cycle3(c, *s) for s in c)) == (repaired == c), "exact equivalence")
    return closed, max(map(abs, diff.values())), max(abs(c[s]-repaired[s]) for s in c)


def from_issues():
    """The two independent computations use (В3) at the signed name and
    the angular moment in (В9). Keep every old polarity before summing."""
    def skew(letter):
        return sum((c*b for c, b in zip(sp.symbols(letter + ":6"), basis)), sp.zeros(4))

    # The observation is made at a general frame vector and arbitrary test.
    f, omega = skew("f"), skew("g")
    u = sp.Matrix(sp.symbols("u:4"))
    z = sp.Matrix(sp.symbols("z:4"))
    total, direct = 0, 0
    for i in axes:
        b = identity[:, i]
        direct += eta[i, i] * volume(z, f*b, b, u) / 2
        for s in signs:
            a = s*b
            x, y = u + omega*a, f*a
            first = left_product(y)*left_product(eta*a)*x
            last = left_product(x)*left_product(eta*a)*y
            require((z.dot(first-last) - 2*volume(a, y, x, z)).expand() == 0, "two orders")
            total += eta[i, i] * z.dot(first-last) / 8
    require((total - direct).expand() == 0, "eight actual starts and both signs")
    print("old question identity checked on the full pair and single-step coefficients")

# The same six questions used as arguments of the next comparison.
planes = ((2, 3), (3, 1), (1, 2), (0, 1), (0, 2), (0, 3))
dual_pair = sp.Matrix.vstack(sp.zeros(3).row_join(-sp.eye(3)),
                             sp.eye(3).row_join(sp.zeros(3)))
pair_sign = sp.diag(1, 1, 1, -1, -1, -1)


def pair_table(e, angles):
    """Read the coefficient of each old name. Inputs are frame pairs,
    while the recorded addresses are in coordinate pairs.
    """
    b = e.inv()

    def entry(i, j):
        u, v = planes[i]
        k, l = planes[j]
        return b[u, k]*b[v, l] - b[u, l]*b[v, k]

    coefficient = sp.Matrix(6, 6, lambda i, j: (angles[planes[j]]*eta)[planes[i]])
    return coefficient*sp.Matrix(6, 6, entry)


def squared(matrix):
    return sp.Add(*(a*a for a in matrix))


def pair_split(e, angles, tensor):
    """Keep the undropped skew part even at finite resolution."""
    r = pair_table(e, angles)
    t = e*tensor*e.inv()
    plus = (r + pair_sign*r.T*pair_sign)/2
    sym = (t + eta*t.T*eta)/2
    alt = t - sym
    a, b, d = plus[:3,:3], plus[:3,3:], plus[3:,3:]
    h = (a-d)/2
    s = (b-b.T)/2
    v = sp.Matrix([s[1,2]-s[2,1], s[2,0]-s[0,2], s[0,1]-s[1,0]])
    check = sp.Matrix.vstack(sp.Matrix([sp.trace(a)]).row_join(-v.T),
                             v.row_join(2*h + sp.trace(d)*sp.eye(3)))
    require((sym-check).expand() == sp.zeros(4), "the symmetric part on all pairs")
    j = dual_pair
    fault = plus*j - j*plus
    pieces = sp.trace(r)**2, squared(fault)/2, squared(alt)
    require((squared(t)-sum(pieces)).expand() == 0, "price, placement and extra skew")
    return r, pieces


def return_of_pair(e, v, affine, price, currents, r, pieces, n, closed):
    """Old cost BEFORE dropping the end term. Record forward and back
    through the same two paths and the original fifth coordinate.
    """
    count = {}
    for i, j in planes:
        old = sum((affine[a,i,j][:4,:4] + affine[a,i,j][:4,4]*v[a].T*eta
                   for a in measures), sp.zeros(4))/2
        count[i,j] = (old-eta*old.T*eta)/2
    raw = pair_table(e, count)
    require(e.det()*sp.trace(raw) == price, "price on the two actual affine orders")
    boundary = 3*sum(currents)/2
    displacement = sp.trace(raw) - sp.trace(r) + boundary
    require(abs(displacement)*n*n < 1, "keep the two original boundary currents")
    require(all(0 <= x < sp.Rational(1, n**4) for x in pieces), "three squared errors")
    if closed:
        require(raw == r and any(r) and not any(pieces) and displacement == 0,
                "same curved vacuum and nonzero old pairs")
    print(n, "pairs", *(float(x) for x in pieces), "price over volume", float(price/e.det()),
          "boundary", float(boundary), "remainder", float(displacement))


def pair_orders():
    """Prove the two possible placements and the two order tests using
    old words only. The matrix below is unrestricted on all six pairs.
    """
    j = dual_pair
    k, g = signed_operators()
    tau = sp.diag(identity, -identity)
    q = [g[i]*g[l] for i,l in planes[:3]]
    require([g[i]*g[l] for i,l in planes[3:]] == [k*x for x in q],
            "pair and complement from the old closing operation")
    for i in range(3):
        require(k*g[i+1] == g[0]*q[i] and tau*k*g[i+1] == -k*q[i],
                "track the row when replacing an issued zero by the old objection")
    require(j*j == -sp.eye(6), "opposite twice")
    r = sp.Matrix(6, 6, sp.symbols("pair:36"))
    projected = (r-j*r*j)/2
    disputed = (r+j*r*j)/2
    require((projected*j-j*projected).expand() == sp.zeros(6), "the same use of J")
    require((disputed*j+j*disputed).expand() == sp.zeros(6), "the two different uses")
    fixed = sp.diag(1,-1,-1)
    cycle = sp.eye(3)[:,[1,2,0]]
    a, b = sp.diag(fixed, fixed), sp.diag(cycle, cycle)
    word = (sp.eye(8) + sum(q, sp.zeros(8)))/2
    require(all(word*x*word.T == q[(i+1)%3] and q[0]*x*q[0].T == fixed[i,i]*x
                for i,x in enumerate(q)), "old changes of names without changing a sign by hand")
    mean = sp.zeros(6)
    first, second = sp.zeros(6), sp.zeros(6)
    for p in range(3):
        # Include identity and 3 conjugates, then any of the 3 cycles.
        for labels in [[], [a], [b, a, b, b], [b, b, a, b]]:
            use = labels + [b]*p
            term = projected
            for letter in use:
                if letter == a:
                    first += term*a.T
                else:
                    second += term*b.T
                term = letter*term*letter.T
            mean += term/12
    centre = (sp.trace(r)*sp.eye(6)-sp.trace(j*r)*j)/6
    require((mean-centre).expand() == sp.zeros(6), "the two signed return coefficients")
    split = disputed + centre + (first*a-a*first + second*b-b*second)/12
    require((r-split).expand() == sp.zeros(6), "two fixed order comparisons and the exact remainder")
    print("two earlier orders and the two possible places for J on every pair")


def pair_density():
    """The scalar channel and the measured endpoint term with two
    arbitrary initial values and independent first changes, including
    every value of the angular response. One addend per measure.
    """
    w = sp.Matrix(sp.symbols("v:4"))
    y = eta*w
    u = sp.Matrix(4, 4, sp.symbols("d:16"))
    c = [relative(identity[:,i], y) for i in axes]
    delta = {}
    for i, l in planes:
        gradient = relative(identity[:,l], u[:,i])-relative(identity[:,i], u[:,l])
        before = c[i]*c[l]-c[l]*c[i]+gradient
        source = (3*(w[l]*c[i]-w[i]*c[l])-w.dot(y)*relative(identity[:,i],identity[:,l]))/2
        delta[i,l] = before/2 + source
    r = pair_table(identity, delta)
    require((sp.trace(r)+3*sp.trace(u)/2).expand() == 0, "end term in the original price")
    # Prior dual test: old delivery in a nonorthonormal basis,
    # completely free affine column, no angular symmetry required.
    e = sp.Matrix(4,4,[3,2,1,-2, -1,2,0,1, 2,-2,3,-4, 0,-1,0,1])
    require(e.det()>0, "oriented frame")
    total, affine = 0, {}
    old = sp.Matrix(sp.symbols("y:4"))
    for i, l in planes:
        h = sp.Matrix(5,5,sp.symbols(f"b{i}{l}_:25"))
        total += sp.trace(two_slots(e,old,i,l)*h)
        slot = h[:4,:4]+h[:4,4]*old.T*eta
        affine[i,l] = (slot-eta*slot.T*eta)/4
    require((total-e.det()*sp.trace(pair_table(e, affine))).expand() == 0,
            "all old changes of the fifth coordinate")


def order_moves(k):
    """The part on the original places obtained from exchanging
    two moves. The unmatched part is returned separately, even if small.
    """
    d = k.rows
    matched = sp.zeros(d)
    moves = []
    for i,j in product(range(d), repeat=2):
        c = k[i,j]
        if c == 0 or i == j == d-1:
            continue
        r = d-1 if i == j else next(s for s in range(d) if s not in (i,j))
        a, b = sp.zeros(d), sp.zeros(d)
        a[r,j], b[i,r] = 1, c
        matched += b*a-a*b
        v = Q(int(c.p), int(c.q))
        moves.extend(((r,j,Q(1)),(i,r,v),(r,j,-Q(1)),(i,r,-v)))
    rest = k-matched
    require(rest == sp.diag(*([0]*(d-1)+[k.trace()])), "the exact remainder on all old places")
    return moves, matched, rest


def perform(word, row, n, period):
    x = list(row)
    for i,j,c in word:
        require(i != j, "a distinct old source of the increment")
        x[i] = (x[i] + round(c*x[j]/n) + period//2) % period - period//2
    return tuple(x)


def check_moves(k, n):
    steps, matched, rest = order_moves(k)
    grid = n**6
    def once(row):
        end = perform(steps,row,n,16*grid)
        undo = [(i,j,-c) for i,j,c in reversed(steps)]
        require(perform(undo,end,n,16*grid) == row, "inverse on the whole word, including ties")
        return end
    for sign in (-1,1):
        once(tuple(sign*(8*grid-1-i) for i in range(k.rows)))
        once(tuple(sign*n//2 for _ in range(k.rows)))
    error = 0
    for i in range(k.rows):
        row = tuple(int(i==j)*grid//2 for j in range(k.rows))
        delta = 2*(sp.Matrix(once(row))-sp.Matrix(row))*n*n/grid
        error = max(error, max(map(abs,delta+rest[:,i]-k[:,i])))
    return error


def finite_occupation(k):
    """Check the actual counts in the finite bound. Use a small alphabet
    for an exhaustive check of arithmetic only. The old curved record is
    separately checked on its original grid.
    """
    steps, _, rest = order_moves(k)
    require(rest == sp.zeros(3) and any(k), "a curved, trace-free three-place return")
    period, n = 16, 4
    names = list(product(range(-period//2, period//2),repeat=3))
    answers = [perform(steps,x,n,period) for x in names]
    require(set(answers) == set(names) and answers != names, "lossless non-identity on all names")
    m = sp.zeros(3)
    before = after = spill = err = Q(0)
    def level(x):
        return 1-Q(sum(t*t for t in x),16)
    for x,y in zip(names,answers):
        a,b = level(x),level(y)
        w,v = max(a,0),max(b,0)
        crossing = v*v-w*w+2*w*(a-b)
        require(0 <= crossing <= (a-b)**2, "both sides of the cutoff")
        before += w*w
        after += v*v
        spill += crossing
        if w:
            u = sp.Matrix(x)/4
            m += w*u*u.T
            err += w*(a-b-2*(k*u).dot(u)/(n*n))
    require(m == m[0,0]*sp.eye(3) and m[0,0] > 0, "isotropy of the old questions")
    require(before == after and spill > 0 and
            before-after+spill-2*err == 4*m[0,0]*k.trace()/(n*n), "exact accounting of the return")
    print("finite old answers",len(answers),"moved",sum(x!=y for x,y in zip(names,answers)),
          "correction",spill)


def old_columns(e, w, angles, i, j):
    """Vary the old beginning modulo the direction of the first step."""
    indices = [r for r in axes if r != i]
    change = e.inv()*sp.Matrix.hstack(*(angles[i,r]*e[:,j] for r in indices))
    return change[indices,:] + w.row(i).dot(w.row(j))*sp.eye(3)


def active_places(e, w, dv, angles, currents, tensor, h, closed):
    form = e.T*eta*e
    source = form*(tensor-sp.trace(tensor)*identity/2)
    probes = {(i,j): old_columns(e,w,angles,i,j) for i,j in product(axes, repeat=2)}
    require(all(k.trace() == source[j,i] for (i,j),k in probes.items()),
            "the three old names and both calibrations")
    drift = [-e.inv()*sp.Matrix.hstack(*(dv[i][:,a] for i in axes)) for a in measures]
    error = max(abs(k.trace()+currents[a]) for a,k in enumerate(drift))
    peak = max(abs(k.trace()) for k in probes.values())
    require(error == 0 and peak < h*h, "same wave and angular readings on the record")
    matrices = list(probes.values())+drift
    n = int(1/h)
    rounding = max(check_moves(k,n) for k in matrices)
    require(rounding < h/3, "the two orders on the original grid")
    if closed:
        require(peak == 0 and all(k.trace()==0 for k in drift), "all old returns")
        finite_occupation(probes[0,0])
    print("occupied",n,"geometry",float(peak),"waves",float(error),
          "order error",float(rounding))


def four_uses():
    """Conditional signs of the two simultaneous ratios at three old
    places. Their exponents are obtained from the four ratios of the
    square, with the common multiplier removed.
    """
    rows = tuple(product(signs, signs))*3
    lifts = sp.Matrix(rows)/2
    require(lifts.T*lifts == 3*sp.eye(2) and lifts.T*sp.ones(12, 1) == sp.zeros(2, 1),
            "the four old readings on three remaining names")
    for pos in measures:
        for other in signs:
            minus, plus = [i for i, word in enumerate(rows[:4]) if word[1-pos] == other]
            require(lifts[plus,:]-lifts[minus,:] == sp.eye(2)[pos,:],
                    "same ratio on both presentations of the other sign")
    return lifts


def formula_on_uses(angles, old, origin, derivative, q):
    """Full computation of the bracket, including the change of units
    of a normalized slot. No field equations supplied to this function.
    The two measurements and both old angle lists stay separate.
    """
    lifts = four_uses()
    w, v = old*lifts.T, origin*lifts.T
    roles = range(4, 16)
    extra = sp.diag(eta, -sp.eye(12))
    links = [sp.SparseMatrix(sp.diag(c, sp.zeros(12))) for c in q]
    rates = {}
    for r in roles:
        c = sp.MutableSparseMatrix(16, 16, {})
        c[:4,r], c[r,:4] = v[:,r-4], v[:,r-4].T*eta
        links.append(c)
        for i in axes:
            p = derivative[i]*lifts[r-4,:].T
            d = sp.MutableSparseMatrix(16, 16, {})
            d[:4,r], d[r,:4] = p, p.T*eta
            rates[i,r] = d
    require(all(c.T*extra + extra*c == sp.zeros(16) for c in links),
            "only the old metric and the normalized labels")
    ric = sp.zeros(16)
    torsion = {}
    for i,j in combinations(range(16),2):
        if j < 4:
            curve = sp.diag(angles[i,j], sp.zeros(12))
            bracket = sp.zeros(16, 1)
        else:
            curve = links[i]*links[j]-links[j]*links[i]
            bracket = sp.zeros(16, 1)
            if i < 4:
                bracket[j] = -w[i,j-4]
                curve += rates[i,j]+w[i,j-4]*links[j]
        torsion[i,j] = links[i][:,j] - links[j][:,i] - bracket
        ric[:,j] += curve[i,:].T
        ric[:,i] -= curve[j,:].T
    return ric.expand(), torsion


def old_use_equations():
    """Calculate the action before internal substitution on the old
    48 angular data, 8 independent origins and both measured ratios.
    """
    def values(name, n, m):
        return sp.Matrix(n, m, sp.symbols(name+":"+str(n*m)))
    w, v = values("w", 4, 2), values("v", 4, 2)
    dv = [values("d%d_"%i, 4, 2) for i in axes]
    lifts = four_uses()
    source = sp.trace(v.T*(2*w-eta*v))
    full = sp.Integer(0)
    raw = sp.Integer(0)
    for a in measures:
        angles = {}
        blocks = values("r%d_"%a, 6, 6)
        q = values("q%d_"%a, 4, 6)
        def angle(row):
            return sum((x*k for x,k in zip(row,basis)),sp.zeros(4))
        current = [angle(q[i,:]) for i in axes]
        for j,(u,t) in enumerate(planes):
            angles[u,t] = angle(blocks[j,:])
            angles[t,u] = -angles[u,t]
        ric = sp.Matrix(4, 4, lambda s,t: sum(angles[i,t][i,s] for i in axes if i!=t))
        rho, torsion = formula_on_uses(angles,w,v,dv,current)
        require((rho[:4,:4]-ric+3*eta*v*w.T).expand() == sp.zeros(4),
                "all prior angles with the same use of the two independent ratios")
        require(rho[:4,4:] == sp.zeros(4,12) and rho[4:,:4] == sp.zeros(12,4),
                "mixed readings")
        for i,j in combinations(axes,2):
            require(torsion[i,j][:4,:] == current[i][:,j]-current[j][:,i],
                    "all old directions")
        for r in range(12):
            col = lifts[r,:].T
            own = v*col
            flux = sum(((dv[i]+current[i]*v)*col)[i] for i in axes)
            expected = flux+((w*col-eta*own).T*own)[0]
            require((rho[4+r,4+r]-expected).expand() == 0,
                    "each of the two earlier current readings")
            require(all(rho[4+r,t] == 0 for t in range(4,16) if t!=4+r),
                    "no independent equations between different copies")
            for i in axes:
                u = torsion[i,4+r]
                require((u[4+r]-((w-eta*v)*col)[i]).expand()==0,
                        "independent first changes of both origins")
        full += sp.trace(sp.diag(eta,-sp.eye(12))*rho)
        raw += sp.trace(eta*ric)
    require((full-raw+6*source).expand()==0, "the same full density before elimination")
    print("same two independent connections, both origins and prior density in four readings")


def reuse_on_record(e, old_v, w, dv, angles, currents, tensor, h, closed):
    """One return of an already used answer. The other column changes
    when the old order is crossed. A whole return and a return on the
    first column alone are computed independently at the same addresses.
    """
    lifts = four_uses()
    v = sp.Matrix.hstack(*old_v)/4
    dual = e.inv()
    tags = range(12)
    z = v*lifts.T
    changes = [p*lifts.T for p in dv]
    raw = e.T*eta*v
    ratios = w*lifts.T
    form = e.T*eta*e
    # Keep all 16 ordered pairs, including the six antisymmetric tests.
    crosses = sp.zeros(4)
    exposed, carried, errors = [], [], []

    def read(k, extra):
        full = sp.trace(k) + sum(extra)
        # The two shears in reverse undo each other on the full input.
        # After the intermediate use of the old answer alone:
        det = (identity+h*h*k).det(method="domain-ge")
        for x in extra:
            det *= 1 + h*h*x
        value = (det-1)/(h*h)
        exposed.append(abs(value))
        carried.append(abs(full))
        # Vary only one place each time, as on the old four-list test.
        terms = sum((1+h*h*x)-1 for x in extra)
        for j in axes:
            one = sp.eye(4)
            one[:,j] += h*h*k[:,j]
            terms += one.det(method="domain-ge")-1
        require(terms == h*h*full, "exact one-place count")
        bound = 16*max(map(abs, [*k,*extra]))
        require(bound*h*h < 1, "finite step in the determinant bound")
        require(abs(value-full)*(1-bound*h*h) <= h*h*bound**2,
                "account for every higher power of the returned comparison")
        errors.append(abs(value-full))
        return full

    for i,j in product(axes, repeat=2):
        k = sp.zeros(4)
        for l in axes:
            if l != i:
                k[:,l] = dual*angles[i,l]*e[:,j]
        extra = [((changes[i][:,r]+ratios[i,r]*z[:,r]).T*eta*e[:,j])[0] for r in tags]
        crosses[j,i] = read(k, extra)
    via_old = form*(tensor-sp.trace(tensor)*identity/2)
    require(crosses == via_old+3*(raw-w)*w.T, "old tensor before eliminating the origins")
    turns = []
    for r in tags:
        k = -dual*sp.Matrix.hstack(*(changes[i][:,r]+ratios[i,r]*z[:,r] for i in axes))
        extra = [-z[:,r].dot(eta*z[:,s]) if r != s else 0 for s in tags]
        turns.append(read(k, extra))
    require(turns == 3*turns[:4], "all old positions")
    if raw == w:
        require(turns[0] == -turns[3] and turns[1] == -turns[2], "two opposite readings")
    original = -lifts.T*sp.Matrix(turns)/3
    delta = max(map(abs, original-sp.Matrix(currents)))
    require(delta < 5*h*h, "both currents at the same step")
    peak, net = max(exposed), max(carried)
    if closed:
        require(net == delta == 0 and peak == 16*h*h, "the exact mixed vacuum, including degree four")
    else:
        require(0 < net < h*h and 4*h*h < peak < 5*h*h and max(errors) < 5*h*h,
                "separate old insertions before simultaneous use")
    print("same answer", int(1/h), "returned", float(peak), "linear", float(net),
          "currents", float(delta))


def all_components():
    """Check the cyclic sign identity on all 36 independent skew coefficients.
    No torsion symmetry, field equation or on-shell sample is used.
    """
    e = identity
    require(all(b.rank()==2 for b in basis), "rank two of each old plane")
    require(len(basis) == 6 and sp.Matrix.hstack(
        *(b.reshape(16, 1) for b in basis)).rank() == 6, "six independent angle tests")
    require(all(b.T*eta + eta*b == sp.zeros(4) for b in basis), "all six skew")
    coeff = sp.symbols("r:36")
    f = {}
    for c, (i, j) in enumerate(combinations(axes, 2)):
        f[i, j] = sum((val*b for val, b in zip(coeff[6*c:6*c+6], basis)), sp.zeros(4))
        f[j, i] = -f[i, j]
    ric = sp.Matrix(4, 4, lambda a, j: sum(f[i, j][i, a] for i in axes if i != j))
    r = eta * ric
    expected = -r + sp.trace(r)*e/2
    require((cyclic_response(e, f)-expected).expand() == sp.zeros(4), "all curvature terms")
    oriented(e, f, expected)
    pair_split(e, f, expected)
    w = sp.Matrix(sp.symbols("w:4"))
    v = eta*w
    q = w.dot(v)
    c = [relative(e[:, i], v) for i in axes]
    matter = {(i, j): (3*(w[j]*c[i]-w[i]*c[j]) - q*bivector(e[:, i], e[:, j])) / 2
              for i in axes for j in axes if i != j}
    expected = -3*v*w.T + 3*q*e/2
    require((cyclic_response(e, matter)-expected).expand() == sp.zeros(4), "all unit terms")
    oriented(e, matter, expected, exact_sum=True)
    r, _ = pair_split(e, matter, expected)
    require((r - pair_sign*r.T*pair_sign).expand() == sp.zeros(6) and
            sp.trace(dual_pair*r).expand() == 0, "pair symmetry and first identity for both units")
    print("cyclic identity checked in all 16 entries")


def four_readings(e, curvature):
    """For two delivery directions i,j and two old questions k,l, return
    the SAME determinant that occurs in the cyclic response. Work first
    in coordinates of e, with the two indices of the bivector upstairs.
    """
    vol = e.det()
    inv = e.inv()
    planes = {}
    for i, j in curvature:
        plane = inv * curvature[i, j] * eta * inv.T
        require(plane + plane.T == sp.zeros(4), "skew pair")
        planes[i, j] = plane

    def row(i, j, k, l):
        if i == j or k == l:
            return sp.Integer(0)
        a, b = (r for r in axes if r not in (k, l))
        return vol * sp.LeviCivita(l, a, b, k) * planes[i, j][a, b]
    return {word: row(*word) for word in product(axes, repeat=4)}


def read_angle(e, responses):
    recovered = {}
    for i, j in combinations(axes, 2):
        plane = sp.zeros(4)
        for a, b in combinations(axes, 2):
            k, l = (r for r in axes if r not in (a, b))
            plane[a, b] = sp.LeviCivita(l, a, b, k) * responses[i, j, k, l] / e.det()
            plane[b, a] = -plane[a, b]
        recovered[i, j] = e * plane * e.T * eta
        recovered[j, i] = -recovered[i, j]
    return recovered


def cycle3(c, i, j, k, l):
    return c[i, j, k, l] + c[j, k, i, l] + c[k, i, j, l]


def two_pairs(p):
    return {(i, j, k, l): p[i, j, k, l] - p[j, i, k, l]
            - p[i, j, l, k] + p[j, i, l, k] for i, j, k, l in p}


def realize(e, curvature, cyclic):
    """Converse on the curved vacuum record. The tables *depend* on
    its old measured angles. These permutations verify representability,
    not the physical obligation to provide the four-word comparison.
    """
    c = four_readings(e, curvature)
    require(read_angle(e, c) == curvature and any(c.values()), "all old angles returned")
    p = {}
    for i, j, k, l in c:
        require(c[i, j, k, l] == c[k, l, i, j], "exchanging pairs")
        require(cycle3(c, i, j, k, l) == 0, "six words")
        p[i, j, k, l] = (c[i, j, k, l] + c[j, k, l, i]) / 6
    require(two_pairs(p) == c and p == cyclic, "old response before solving for any angle")
    p = cyclic
    den = int(sp.ilcm(*(v.q for v in p.values())))
    shift = max(0, -int(den * min(p.values())))
    # Rational multiplicities are implemented by identical copies of blocks.
    copies = {s: shift + int(den*p[s]) for s in p}
    require(min(copies.values()) >= 0, "no negative number of names")
    states = list(product(axes, range(5)))
    count = {word: 0 for word in c}
    for s, m in copies.items():
        if not m:
            continue
        # Compose on columns: a product acts from the right.
        actions = [{(r, b): ((r+1) % 4, (b + (i != s[3-r])) % 5) for r, b in states}
                   for i in axes]
        require(all(len(set(t.values())) == len(states) for t in actions), "permutations")
        for word in count:
            i, j, k, l = (actions[t] for t in word)
            count[word] += m * sum(i[j[k[l[x]]]] == x for x in states)
    require(all(count[s] == 20*m for s, m in copies.items()), "all beginnings counted")
    projected = {s: sp.Rational(v, 20*den) for s, v in two_pairs(count).items()}
    require(read_angle(e, projected) == curvature, "old angle from four-word returns")
    print("curved vacuum", 20*sum(copies.values()), "states, gain", 20*den,
          "and all six angles on each pair recovered")

    require(all(p[w] == p[w[::-1]] for w in p), "clockwise and counterclockwise")
    # No independent choice for the other orientation. One old polarity
    # changes at a whole turn and is the required opposite assertion.
    states2 = list(product(axes, range(5), (0, 1)))
    for directions in product(signs, repeat=4):
        for r in axes:
            turns, phase = divmod(r + sum(directions), 4)
            require((phase == r and turns % 2 == 1) == (abs(sum(directions)) == 4),
                    "the other fourteen signed words give no opposite-polarity return")
    count2 = {word: 0 for word in c}
    for s, m in copies.items():
        if not m:
            continue
        steps = [{(r, b, a): ((r+1) % 4, (b + (i != s[3-r])) % 5, a ^ (r == 3))
                  for r, b, a in states2} for i in axes]
        inverse = [{y: x for x, y in t.items()} for t in steps]
        turn = {(r, b, a): (r, b, a ^ 1) for r, b, a in states2}
        for t, back in zip(steps, inverse):
            require(all(back[t[x]] == x and turn[t[x]] == t[turn[x]] for x in states2),
                    "old opposition and inverse")
        for word in count2:
            for orientation in (steps, inverse):
                i, j, k, l = (orientation[t] for t in word)
                count2[word] += m * sum(i[j[k[l[x]]]] == turn[x] for x in states2)
    require(all(count2[s] == 80*m for s, m in copies.items()), "both signs on the old polarity")
    projected2 = {s: sp.Rational(v, 80*den) for s, v in two_pairs(count2).items()}
    require(read_angle(e, projected2) == curvature, "all signed angles")
    print("both orientations", 40*sum(copies.values()), "states, gain", 80*den,
          "and all components from the opposite old assertion")


# Signs at a *fixed* four-tuple of old addresses. Each axis has L
# thresholds. Only the 24 permutations of distinct axes can contribute.
arrangements = tuple((a, (-1)**sum(a[i] > a[j] for i, j in combinations(axes, 2)))
                     for a in permutations(axes))


@lru_cache(8192)
def transitions(left, right, length):
    """How many old, nonzero responses switch from + to - or from - to +?
    For a column with the opposite issue sign both threshold lists are
    reversed together. This does not affect the joint count at the same index.
    No determinants or differences of final totals enter this calculation.
    """
    def pairs(x, y):
        # Each input is the signed count, not a number of positive signs.
        # On one old threshold line the two positive segments are nested.
        a, b = (length+x)//2, (length+y)//2
        common = min(a, b)
        return common, a-common, b-common, length-max(a, b)

    line = tuple(tuple(pairs(x, y) for x, y in zip(col, other))
                 for col, other in zip(left, right))
    up = down = 0
    for order, orientation in arrangements:
        # Exact joint counts of (old sign, new sign), in the order
        # (++), (+-), (-+), (--). Multiply the old and new signs separately.
        pp, pn, np, nn = (1, 0, 0, 0) if orientation == 1 else (0, 0, 0, 1)
        for i, j in enumerate(order):
            a, b, c, d = line[i][j]
            pp, pn, np, nn = (pp*a+pn*b+np*c+nn*d, pp*b+pn*a+np*d+nn*c,
                              pp*c+pn*d+np*a+nn*b, pp*d+pn*c+np*b+nn*a)
        require(pp+pn+np+nn == length**4, "each four-tuple counted once")
        up, down = up+np, down+pn
    return up, down


@lru_cache(None)
def mixed_directions():
    """A signed combination of the old names (1,i,j,k). Two or four
    one-quantum edits are controlled by one assertion, at a single site.
    No rotation or real scalar multiplication of a physical register.
    """
    vector = left_product([1, 1, 1, 1])
    pairs = tuple(combinations(axes, 2))
    angular = sp.Matrix(6, 6, lambda r, c:
                        vector.extract(pairs[r], pairs[c]).det()/2)
    units = sp.Matrix([[1, 1], [1, -1]])
    t = sp.diag(*([vector]*4 + [angular]*8 + [units, vector, vector]))
    sizes = [4]*64 + [2]*2 + [4]*8
    require(t.T*t == sp.diag(*sizes) and set(t) <= {0, 1, -1}, "old directions and norms")
    require(t*sp.diag(*(sp.Rational(1, k) for k in sizes))*t.T == sp.eye(74),
            "no equation suppressed")
    columns = tuple(tuple(map(int, t[:, j])) for j in range(74))
    for j, col in enumerate(columns):
        loc = lambda i: () if i not in range(16, 64) else ((i-16)//6,)
        require(all(loc(i) == loc(j) for i, v in enumerate(col) if v), "local edit")
        # Binary change of coordinates: retain one pivot, add its value
        # to all other changed positions. Each fixed complement admits
        # the two versions; no new initial memory is used.
        s = sum(v != 0 for v in col)
        require(s == sizes[j], "extent")
        mask = (1 << s) - 1
        def recode(x):
            return (x ^ (mask-1)) if x & 1 else x
        for x in range(mask+1):
            require(recode(recode(x)) == x and recode(x ^ mask) == recode(x) ^ 1,
                    "one distinguished letter")
            for y in range(mask+1):
                require(recode(x ^ y) == recode(x) ^ recode(y), "old register law")
    return columns, tuple(sizes)


def place(link, displacement):
    result = sp.zeros(5)
    result[:4,:4] = link
    result[:4,4] = displacement
    return result


def two_slots(e, y, i, j):
    """The two old receipts read against one orientation (Ск56).
    The 5 by 5 outer product includes the old displacement column.
    """
    b = e.inv()
    test = sp.Matrix.vstack(eta,y.T)*b.T
    previous = b.row_join(sp.zeros(4,1))
    return e.det()*(test[:,j]*previous[i,:]-test[:,i]*previous[j,:])/4


def at_edge(support, step, deriv):
    """All uses of a changed edge, from their two sides.
    support[i,j] is the area of the two remaining old questions.
    deriv[i,j] differentiates that same area in direction i.
    """
    out = []
    for j in axes:
        current = sp.zeros(5)
        for i in axes:
            if i!=j:
                shape = support[i,j]
                current -= deriv[i,j]+step[i]*shape-shape*step[i]
        out.append(current.expand())
    return out


def old_jet(w, y, dy, omega):
    """One local frame, not necessarily on shell. At the point e=I
    and the derivative of e is zero for the torsion-free reference.
    omega is the difference from that reference, not fixed in advance.
    """
    step = [place(omega[i]+w[i]*identity,identity[:,i]) for i in axes]
    shape, deriv = {}, {}
    for i,j in permutations(axes,2):
        shape[i,j] = two_slots(identity,y,i,j)
        # derivative of the bottom row. At the chosen point de=0.
        deriv[i,j] = two_slots(identity,dy[:,i],i,j)-two_slots(identity,sp.zeros(4,1),i,j)
    currents = at_edge(shape,step,deriv)
    torsion = {(i,j):step[i][:4,:4]*identity[:,j]-step[j][:4,:4]*identity[:,i]
               for i,j in permutations(axes,2)}
    return currents, torsion


def free_slots():
    """Prior to eliminating any internal variables. The six old planes
    on each of four edges and all four old origin components are free.
    """
    a = sp.symbols("a:24")
    x = [sum((v*b for v,b in zip(a[6*i:6*i+6],basis)),sp.zeros(4)) for i in axes]
    y, w = [sp.Matrix(sp.symbols(s+":4")) for s in ("y","w")]
    dy = sp.Matrix(4,4,sp.symbols("dy:16"))
    current,torsion = old_jet(w,y,dy,x)
    angle = sp.Matrix([sp.trace(c[:4,:4]*b) for c in current for b in basis])
    origin = sp.Matrix([sum(torsion[i,j][i] for i in axes if i!=j)/4 for j in axes])
    both = sp.Matrix.vstack(angle,origin)
    # Exact linear response as a function of 24 independent angles
    # and four origins. Verify the unique solution for arbitrary w.
    coefficients = both.jacobian([*a,*y])
    require(not coefficients.free_symbols and coefficients.det()!=0, "all 28 independent")
    change = [relative(identity[:,i],eta*w) for i in axes]
    solved = coefficients.inv()*(coefficients*sp.Matrix([*a,*y])-both)
    require((solved[24:,:]-4*eta*w).expand()==sp.zeros(4,1), "old origin")
    for i in axes:
        ans = sum((v*b for v,b in zip(solved[6*i:6*i+6],basis)),sp.zeros(4))
        require((ans-change[i]).expand()==sp.zeros(4), "old connection")
        require((sp.trace(current[i][:4,:4])+3*y[i]/4).expand()==0, "scale current")
    print("two copies of 28 old comparisons, all independent, and the two scale equations")


def direct_scale():
    """Read the contribution of the two positions of one old name,
    before using any scalar field equation. All ten independent entries
    of the Hessian are free. The relative factor is determined here.
    """
    w = sp.Matrix(sp.symbols("w:4"))
    v = eta*w
    h = sp.zeros(4)
    for i,j in product(axes,repeat=2):
        h[i,j] = sp.Symbol(f"h{min(i,j)}{max(i,j)}")
    c = [relative(identity[:,i],v) for i in axes]
    current, torsion = old_jet(w,4*v,4*eta*h,c)
    require(all(t.expand()==sp.zeros(4,1) for t in torsion.values()), "actual displaced point")
    require(all(sp.trace(j[:4,:4]*b).expand()==0 for j in current for b in basis),
            "actual held edge questions")
    # Read the old angle before taking its response. The gradient part
    # of the change in the connection is kept, including its derivative.
    f = {(i,j):relative(identity[:,j],eta*h[:,i])-relative(identity[:,i],eta*h[:,j])
               +c[i]*c[j]-c[j]*c[i] for i,j in permutations(axes,2)}
    first = cyclic_response(identity,f)/2
    second = sp.Matrix.vstack(*(t[4,:4] for t in current))
    derivative = eta*h-sp.trace(eta*h)*identity
    scale = w.dot(v)*identity
    outer = v*w.T
    require((first-derivative+outer+scale/2).expand()==sp.zeros(4), "first position")
    require((second+derivative-4*outer+scale).expand()==sp.zeros(4), "second position")
    require((first+second-3*outer+3*scale/2).expand()==sp.zeros(4),
            "relative factor from old displacements and turns")
    print("all ten second derivatives cancel before using either scale equation")

@lru_cache(None)
def measure_pair():
    """Read both old places directly, before variation or elimination.
    At the point e=I and its first derivative vanishes. The independent
    angle Q and all four derivatives of v are arbitrary.
    """
    coeffs=sp.symbols("q:24")
    q=[sum((t*b for t,b in zip(coeffs[6*i:6*i+6],basis)),sp.zeros(4)) for i in axes]
    w=sp.Matrix(sp.symbols("w:4"))
    v=sp.Matrix(sp.symbols("r:4"))
    dv=sp.Matrix(4,4,sp.symbols("s:16"))
    c=[relative(identity[:,i],v) for i in axes]
    omega=[q[i]+c[i] for i in axes]
    _,torsion=old_jet(w,4*v,4*dv,omega)
    total=0
    for i,j in combinations(axes,2):
        def angle(k):
            return k[i]*k[j]-k[j]*k[i]
        change=(angle(omega)-angle(q)+relative(identity[:,j],dv[:,i])
                -relative(identity[:,i],dv[:,j]))
        p=two_slots(identity,4*v,i,j)
        total+=sp.trace(p[:4,:4]*change)+(p[4,:4]*torsion[i,j])[0]
    trace=sp.trace((2*gamma(eta*w)-gamma(v))*gamma(v))/8
    require((total+sp.Rational(3,2)*(trace+sp.trace(dv))).expand()==0,
            "both uses of the measure and the old boundary term")


def three_letters(g,i,j,k):
    if len({i,j,k})<3:
        return sp.zeros(8)
    return g[i]*g[j]*g[k]


def direction_coefficients(q,g):
    return sp.Matrix([[(b*z).trace()/8 for b in g] for z in q])


def polar_turn():
    """Recover the full, possibly nonsymmetric Ricci contraction."""
    _,g=signed_operators()
    dual=[eta[i,i]*g[i] for i in axes]
    a=sp.symbols("c:36")
    f={}
    for l,(i,j) in enumerate(combinations(axes,2)):
        f[i,j]=sum((x*b for x,b in zip(a[6*l:6*l+6],basis)),sp.zeros(4))
        f[j,i]=-f[i,j]
    pre={k:turn(v) for k,v in f.items()}
    hit=[sum((three_letters(dual,m,i,j)*pre[i,j] for i,j in combinations(axes,2)),
             sp.zeros(8)) for m in axes]
    seen=direction_coefficients(hit,g)
    ric=sp.Matrix(4,4,lambda z,j:sum(f[i,j][i,z] for i in axes if i!=j))
    G=eta*ric-sp.trace(eta*ric)*identity/2
    require((2*seen-G).expand()==sp.zeros(4), "open angular response before imposing torsion")
    for i,j,k in product(axes,repeat=3):
        place=sum((sp.LeviCivita(i,j,k,l)*signed_operators()[0]*g[l] for l in axes),sp.zeros(8))
        require(three_letters(dual,i,j,k)==place, "three old questions and the closing sign")
    return hit,g,dual,f


def before_removal():
    """Match the four projections against the independent variations."""
    hit,g,dual,f=polar_turn()
    v=sp.Matrix(sp.symbols("v:4"))
    w=sp.Matrix(sp.symbols("w:4"))
    u=gamma(v)
    y=2*gamma(eta*w)-u
    coeff=sp.Rational(3,2)
    before=[hit[m]-coeff*y*dual[m]*u for m in axes]
    frame=-direction_coefficients(before,g)
    # Differentiate with respect to the frame at fixed Q and covector nu.
    # Here b is the inverse through first order, not a formula for a finite step.
    s=sp.symbols("s")
    nu=eta*v
    for m,l in product(axes,repeat=2):
        e=identity+s*identity[:,l]*identity[:,m].T
        b=identity-s*identity[:,l]*identity[:,m].T  # inverse to first order
        ric=sum((b[i,:]*f[i,j]*eta*b[j,:].T)[0] for i,j in permutations(axes,2))
        lag=e.det()*(ric/4+coeff*(nu.T*b*eta*b.T*(nu-2*w))[0])
        require((sp.diff(lag,s).subs(s,0)-frame[m,l]).expand()==0,
                "the 16 original frame positions")
    a=sp.symbols("z:24")
    q=[sum((v*b for v,b in zip(a[6*i:6*i+6],basis)),sp.zeros(4)) for i in axes]
    conn=[turn(k) for k in q]
    def comm(i,c):
        return conn[i]*c-c*conn[i]

    omega=[q[i]+relative(identity[:,i],v) for i in axes]
    dv=sp.Matrix(4,4,sp.symbols("vchange:16"))
    current,_=old_jet(w,4*v,4*dv,omega)
    flow=sum((dual[i]*gamma(dv[:,i])+comm(i,dual[i]*u) for i in axes),sp.zeros(8))
    require((sp.trace(flow)/8-sp.trace(dv)).expand()==0, "old scalar source")
    for i in axes:
        missing=dual[i]*(u-y)
        require((sp.trace(missing)/8-2*(v[i]-eta[i,i]*w[i])).expand()==0,
                "four independent displacements")
    operators=[turn(b) for b in basis]
    for m in axes:
        acc=sp.zeros(8)
        for k in axes:
            excess=sum((comm(j,three_letters(dual,m,j,k)) for j in axes),sp.zeros(8))
            acc += excess*g[k]+g[k]*excess
        for b,z in zip(basis,operators):
            original=sp.trace(current[m][:4,:4]*b)
            shown=-sp.trace(acc*z)/16
            require((original-shown).expand()==0, "24 angular responses before elimination")
    print("an arbitrary prior insertion, all 74 independent readings before elimination")


def freedom_of_translation():
    """Only the two old quaternion actions need to be intertwined.
    This test is on an arbitrary induced old block. No action on an
    unobserved state or on an intermediate cut has to be chosen.
    """
    J,g=signed_operators()
    z=sp.Matrix(8,8,sp.symbols("t:64"))
    i=g[2]*g[3]
    j=g[3]*g[1]
    old=(i,j,i*j)
    d=(z-sum((r*z*r for r in old),sp.zeros(8)))/4
    require(i*i==j*j==-sp.eye(8) and i*j==-j*i,"two old actions")
    require(all((d*r-r*d).expand()==sp.zeros(8) for r in old),"commutes with old names")
    require(d.trace().expand()==z.trace(),"not every action disappears")
    top=(J*d).trace().expand()
    require(top!=0,"a possible fourth-order term is retained")
    for a,b in combinations(axes,2):
        require((g[a]*g[b]*d).trace().expand()==0,"all six previous angular responses")
    for a,b,c in permutations(axes,3):
        t=g[a]*g[b]*g[c]
        for l in axes:
            p=(g[l]*t*d).trace()
            require((p+(t*g[l]*d).trace()).expand()==0,
                    "the two placements remove the last alternating term")
            if l in (a,b,c):
                require(p.expand()==0,"no change in trace-symmetric frame part")
            for k in axes:
                b01=g[l]*g[k]-g[k]*g[l]
                extra=d*t-t*d
                require(((extra*g[c]+g[c]*extra)*b01).trace().expand()==0,
                        "no change in the 24 angular rows")
    print("two previous actions fix all measured responses in arbitrary memory blocks")


def tied(k):
    """Unnormalized rational action on signed tables and its denominator."""
    s=turn(k)
    z=s*s
    p=sp.eye(8)+s+(z-sp.eye(8)*z.trace()/8)/2
    d=sp.simplify((identity-k/2).det())
    return p,d


def test_lift():
    a=sp.symbols("a:6")
    q=sum((y*x for y,x in zip(a,basis)),sp.zeros(4))
    spin,d=tied(q)
    adj,t=tied(-q)
    require(d==t and (spin*adj-sp.eye(8)*d).expand()==sp.zeros(8),"two senses of a delivery")
    for i in axes:
        require((spin*gamma((identity-q/2)[:,i])-gamma((identity+q/2)[:,i])*spin).expand()==sp.zeros(8),
                "four previous questions before choosing a direction")
    print("all four signed questions transported on an arbitrary old edge")


def at_placement(frame, slopes, ordinary):
    """The two uses of K0 and the restoration through the two measures.
    Calibrate the joint changes first by the actual frame at the site.
    """
    j,_=signed_operators()
    h=frame.T*eta

    def name(o):
        return o[:4,0]+o[:4,4]

    def pair(xs):
        corrections=[]
        for t in xs[:4]:
            left=name(t*j)
            right=name(j*t)
            require(left==-right, "the two placements of the older question")
            corrections.extend((left-right)/2)
        a,b=(name(t) for t in xs[4:])
        return (max(map(abs, corrections)), max(map(abs, a-b)))

    results=[pair(ordinary)]
    for r in range(3):
        outputs=[sum((h[k,r+a]*t for (p,a,k),t in slopes.items() if p==i),
                     sp.zeros(8)) for i in range(6)]
        results.append(pair(outputs))
    return results


def one_placement():
    """An equality at the end of a delivered use vs two placements
    inside it. Check arbitrary words of three names before contraction.
    """
    j,letters=signed_operators()
    coord=sp.Matrix.hstack(*(identity[:,k] for k in (0,2,3,1)))
    for i,k,b in product(axes,repeat=3):
        x,y,z=(coord[:,l] for l in (i,k,b))
        u=left_product(y)*left_product(x).T*z
        v=left_product(z)*left_product(x).T*y
        cross=(u-v)/2
        first=-j*letters[k]*letters[i]*letters[b]
        second=-j*letters[b]*letters[i]*letters[k]
        t=(first-second)/2
        require(t==gamma(eta*coord.T*cross), "before the last placement")
        m=left_product(cross)
        require((t*j)[:4,:4]+(t*j)[:4,4:]==m and
                (j*t)[:4,:4]+(j*t)[:4,4:]==-m, "all four accepted names")
        finished=sp.diag(m,m)
        require(finished*j==j*finished, "the same application after delivery")
        if u!=v:
            require(v==-u, "opposition of the two orders")
            change=letters[0] if u[0] else -sp.diag(identity,-identity)
            require(change*t==finished and change*j==-j*change, "the last translation")
    # Original rotations q1,q2,q3. Both possible relative signs
    # independently in the two uses of an old origin.
    q=[left_product(coord[:,k]) for k in axes]
    for s,t in product(signs,repeat=2):
        block=sp.Matrix.vstack(sp.Matrix.hstack(q[1],-s*q[2]),
                               sp.Matrix.hstack(q[2],-t*q[3]))
        require(abs(block.det())==4,
                "independent changes on both measures")


def four_answers(h, pieces, slopes, ordinary):
    """Start with the accepted old name 1. Each occurrence is retained
    at its actual last site, including the central use of Y. The three
    reversals use axes j and j+1 on the two original scales, respectively.
    The position of acceptance is transported through each word.
    """
    def used(w):
        # In the original (constant, dependent) basis, the accepted
        # occurrence alone is (g,g)/2, then summing its two possible
        # destinations gives twice the constant component.
        return (w[:4,0]+w[:4,4])

    totals = [sp.zeros(4,1) for _ in range(6)]
    side = [[sp.zeros(4,1) for _ in range(6)] for _ in range(3)]
    slopes_seen = {}
    for (i,a,site), w in pieces.items():
        u = used(w)
        # Check the derived relation to the old test by the other
        # column of w. This column is not used to form the sums.
        other = w[4:,4]-w[4:,0]
        require(other == (-u if i<4 else u), "transport of the admitted case")
        totals[i] += u
        for k,c in enumerate(site):
            if not c:
                continue
            require(abs(c)==2, "no change beyond one occurrence of a direction")
            t=(i,a,k)
            slopes_seen[t]=slopes_seen.get(t,sp.zeros(4,1))+h*(c//2)*u
            if c>0 and 0<=k-a<3:
                side[k-a][i]+=2*h*u
    for t,w in slopes.items():
        require(used(w)==slopes_seen.get(t,sp.zeros(4,1)), "single slopes on the same occurrences")
    for i,w in enumerate(ordinary):
        require(used(w)==totals[i], "one constant name through both old uses")
    return ((max(abs(c) for v in totals for c in v),)
            +tuple(max(abs(c) for v in row for c in v) for row in side))


def pending_twice(n,read):
    """Apply (В94) and (В95) at the old addresses using two-sided
    differences of the rational action (В101). No smooth derivative is
    supplied by the caller, including the slopes of the two measures.
    """
    h=sp.Rational(1,n)
    m=n**6
    J,_=signed_operators()
    full=sp.eye(8)
    zero8=sp.zeros(8)
    @lru_cache(None)
    def site(x):
        w=read(x)
        e=sp.Matrix(4,4,w[:16])/m
        units=[sp.Rational(w[64+a],m) for a in measures]
        v=[sp.Matrix(w[66+4*a:70+4*a])/(4*m) for a in measures]
        dual=eta*e.inv().T
        return e,units,v,e.det(),[gamma(dual[:,i]) for i in axes]

    @lru_cache(None)
    def angle(x,i,s,a):
        y=move(x,i,2*s)
        e,_,v,_,_=site(x)
        f,_,u,_,_=site(y)
        row=read(move(x,i,s))
        pos=16+24*a+6*i
        k=sum((c*b for c,b in zip(row[pos:pos+6],basis)),sp.zeros(4))/m
        r=relative((e[:,i]+f[:,i])/2,(v[a]+u[a])/2)
        return s*(k-h*r)

    @lru_cache(None)
    def link(x,i,s,a):
        u,d=tied(angle(x,i,s,a))
        return u*2/(1+d) if s==1 else u*(1+d)/(2*d)

    pieces={}
    slopes={}
    ordinary=[zero8 for _ in range(6)]

    def put(i,a,x,b):
        key=(i,a,x)
        pieces[key]=pieces.get(key,zero8)+b

    # An independent coefficient on each of the four gradients, and
    # one common value at the centre. All columns act on the old names.
    e,ell,v,det,high=site(zero)
    letters=[gamma(e[:,i]) for i in axes]
    frame=[zero8 for _ in axes]
    currents=[]
    units=[]
    angles=[]
    for a in measures:
        w=sp.Matrix([sum(s*(site(move(zero,i,2*s))[1][a]-ell[a])/
                    ((site(move(zero,i,2*s))[1][a]+ell[a])*h) for s in signs) for i in axes])
        U=gamma(v[a])
        Y=2*gamma(eta*e.inv().T*w)-U
        c=[turn((angle(zero,i,1,a)-angle(zero,i,-1,a))/(2*h)) for i in axes]
        def test(x):
            return full-sum((sp.Rational(t,2)*h*b for t,b in zip(x,c)),sp.zeros(8))

        flow=sp.zeros(8)
        under=[zero8 for _ in axes]
        hinge=[[zero8 for _ in axes] for _ in axes]
        for j in axes:
            first=sp.zeros(8)
            grad=sp.zeros(8)
            for s in signs:
                t=link(zero,j,s,a)
                x=move(zero,j,2*s)
                first+=s*t*test(x)/(2*h)
                grad+=t/2
                f,_,u,volume,other=site(x)
                d=s*t*volume*other[j]*gamma(u[a])/(2*h*det)
                put(4+a,a,x,d-s*high[j]*Y*t/(2*h))
                flow+=d*test(x)
                under[j]=under[j]+s*h*d
                for k in axes:
                    if k==j:
                        continue
                    value=sp.zeros(8)
                    slope=sp.zeros(8)
                    average=sp.zeros(8)
                    edge=[]
                    for r in signs:
                        deliver=link(x,k,r,a)
                        edge.append((move(x,k,2*r),r*deliver/(2*h)))
                        value+=r*deliver*test(move(x,k,2*r))/(2*h)
                        slope+=r*deliver/(2*h)
                        average+=deliver/2
                    for i,l in permutations([i for i in axes if i not in (j,k)]):
                        d=s*sp.LeviCivita(i,j,k,l)*t*J*gamma(f[:,l])/(2*h*det)
                        for z,b in edge:
                            put(i,a,z,d*b)
                        frame[i]=frame[i]+d*value
                        hinge[i][j]=hinge[i][j]+s*h*d*slope
                        hinge[i][k]=hinge[i][k]+d*average
            flow-=high[j]*Y*first
            under[j]=under[j]-high[j]*Y*grad
            centre=sp.Rational(3,2)*Y*high[j]*U
            put(j,a,zero,-centre)
            frame[j]=frame[j]-centre
        for i,k in product(axes,repeat=2):
            slopes[i,a,k]=hinge[i][k]
            ordinary[i]=ordinary[i]+hinge[i][k]*c[k]
        ordinary[4+a]=flow
        for k in axes:
            slopes[4+a,a,k]=under[k]
            ordinary[4+a]=ordinary[4+a]+under[k]*c[k]
        currents.append(3*flow.trace()/8)
        for i in axes:
            units.append(sp.Rational(3,2)*under[i].trace()/8)
            slot=sum((hinge[i][k]*letters[k]+letters[k]*hinge[i][k] for k in axes),sp.zeros(8))
            angles.extend(-(slot*turn(b)).trace()/16 for b in basis)
    for i in axes:
        ordinary[i]=ordinary[i]+frame[i]
    parts=angles,units,currents,list(-direction_coefficients(frame,letters))
    return parts,four_answers(h,pieces,slopes,ordinary),at_placement(e,slopes,ordinary)


def rejected_reading():
    """A single rejected branch, tested solely for whether the final
    conditional dependence changes. No prescribed accepted output.
    """
    J,g=signed_operators()
    t=sp.Matrix.vstack(sp.Matrix.hstack(identity,identity),
                       sp.Matrix.hstack(identity,-identity))
    u=sp.Matrix(sp.symbols("u:4"))
    c=gamma(u)
    d=sp.symbols("d")
    for r in axes:
        # H0 stays fixed. H1 changes by one old signed name.
        h=t.T*sp.Matrix.vstack(sp.zeros(4,1),identity[:,r])/2
        for operator in (c,J*c,g[0]*c):
            a=t*operator*h
            err=a[4:,:]-a[:4,:]
            require((err.dot(err)-u.dot(u)).expand()==0,"old branch detects all four components")
        a=t*(d*h)
        err=a[4:,:]-a[:4,:]
        require((err.dot(err)-d*d).expand()==0,"scalar needs no free final branch")
    # A settled-use test is weaker than erasing the dependence.
    for operator in (c,J*c):
        bad=discharged(operator)[0]
        for r in axes:
            x,y=bad[:4,r]/2,(bad[4:,r]-bad[:4,r])/2
            require((x.dot(x)+y.dot(y)-u.dot(u)).expand()==0,
                    "substitution already tests the two odd responses")
    for i in axes:
        bad=discharged(g[i]*c)[0]
        for r in axes:
            x=bad[:4,r]/2
            # The zeroth old direction determines the three other
            # components. One transverse direction then fixes the last.
            if not i:
                require((x.dot(x)-u[1:,:].dot(u[1:,:])).expand()==0,
                        "three components of the onset")
            else:
                x=x.subs({a:0 for a in u[1:]})
                require((x.dot(x)-u[0]**2).expand()==0,
                        "the remaining component of the onset")
    require(discharged(d*sp.eye(8))[0]==sp.zeros(8,4),
            "the trace by itself is not tested by substitution")
    print("one rejected old name and one difference of the final rows")


def passive_frames():
    """A finite set of passive changes of frame. Its linear span contains
    every matrix unit. The admissible executions are never enumerated.
    """
    cyclic = identity[:, [0, 2, 3, 1]]
    rotations = [cyclic**k*sp.diag(1, s, t, s*t)
                 for s, t in product(signs, repeat=2) for k in range(3)]
    boost = sp.diag(sp.Matrix([[5, 4], [4, 5]])/3, 1, 1)
    frames = set()
    for a in rotations:
        for b in rotations:
            frames.add(sp.ImmutableMatrix(a*boost*b))
        frames.add(sp.ImmutableMatrix(a))
    for m in frames:
        require(m.T*eta*m == eta and m.det() == 1 and m[0, 0] > 0, "passive frame")
    full = sp.Matrix([list(m) for m in frames])
    require(full.rank() == 16, "every nonzero vector generates the entire rational space")
    require(sp.Matrix([list(eta*m.T*eta) for m in frames]).rank() == 16,
            "the same property for inverse changes")
    print(len(frames), "passive frames, both spans have dimension 16")


def signs_by_earlier_names():
    """Three old axes predict the missing sign at every one of the
    four positions. Use the two Q8 words, not a determinant or the
    table of orientation signs in the independent threshold check.
    """
    unit = [identity[:,i] for i in axes]
    words = []
    for order in permutations(axes):
        a,c,d,b = (unit[i] for i in order)
        p = left_product(c)*left_product(eta*a)*d
        q = left_product(d)*left_product(eta*a)*c
        require(p==-q and (p==b or p==-b), "missing signed role")
        words.append((order, int(p.dot(b))))
    return words


@lru_cache(8192)
def three_old(old, i):
    """Original signed counts of the replies of the three other
    names, issued before observing the change of the disputed place.
    The missing place is never read here.
    """
    previous = [0]*4
    j,k,l = [t for t in axes if t!=i]
    for p,s in signs_by_earlier_names():
        previous[p[i]] += s*old[j][p[j]]*old[k][p[k]]*old[l][p[l]]
    return tuple(previous)


@lru_cache(8192)
def count_earlier(old, new, length):
    """All ordinary probes change at most one of the original columns
    and the delivered column. Reuse the same three old names in each
    first difference. Include all double changes separately.
    """
    delta = {i:tuple(y-x for x,y in zip(old[i],new[i]))
             for i in axes if old[i]!=new[i]}
    require(len(delta)<=2, "no third changed column in a single proposal")
    first = sum(x*b for i,d in delta.items() for x,b in zip(d,three_old(old,i)))
    double = exposed = 0
    if len(delta)==2:
        i,j = delta
        k,l = [r for r in axes if r not in delta]
        for p,s in signs_by_earlier_names():
            together = delta[i][p[i]]*delta[j][p[j]]
            double += s*together*old[k][p[k]]*old[l][p[l]]
            exposed += abs(together)*length**2
    require(abs(double)<=exposed, "all double changes charged independently")
    return first,double,exposed


def before_angle(coefficient, k, b, t):
    """The old K without one vote suffices for the oriented difference
    in W/h^2. The function receives neither of the two complete orders.
    """
    d = (identity-k/2).inv()
    adj = (identity-t**2*(d*b)**2/4).inv()
    tangent = d*b*d
    return sp.trace(coefficient*adj*tangent), sp.trace(coefficient*tangent)


def before_unit(direct, inverse, unit, t):
    """The original positive unit with one old sign still omitted."""
    return direct-inverse/(unit**2-t**2), direct-inverse/unit**2



def old_cuts(n, read):
    """Cut each earlier occurrence once. Values are in units of W_h/h^2.
    No re-execution of a neighbouring field in this calculation.
    """
    m = n**6
    h = sp.Rational(1,n)
    @lru_cache(None)
    def node(site,a):
        row = read(site)
        e = sp.Matrix(4,4,row[:16])/m
        unit = sp.Rational(row[64+a],m)
        y = sp.Matrix(row[66+4*a:70+4*a])/m
        return e,unit,y

    @lru_cache(None)
    def angle(site,i,a):
        j = 16+24*a+6*i
        k = sum((v*b for v,b in zip(read(site)[j:j+6],basis)),sp.zeros(4))/m
        return k,cayley(k)

    @lru_cache(None)
    def connection(site,i,s,a):
        finish = move(site,i,2*s)
        e,l,_ = node(site,a)
        f,p,_ = node(finish,a)
        _,r = angle(move(site,i,s),i,a)
        if s==-1:
            r = eta*r.T*eta
        u, v = sp.eye(5), sp.eye(5)
        u[:4,4], v[:4,4] = s*h*e[:,i]/2, s*h*f[:,i]/2
        mat = u*sp.diag(p*r/l,1)*v
        return finish,mat,u,v

    frame = sp.zeros(4)
    local = [sp.zeros(4) for _ in measures]
    remote = [sp.zeros(4) for _ in measures]
    origin = [sp.zeros(4,1) for _ in measures]
    direct, inverse = [0,0], [0,0]
    hinge = {(a,i):sp.zeros(4) for a,i in product(measures,axes)}
    # A square is visited from its four old corners in each direction.
    for a in measures:
        for i,j in combinations(axes,2):
            k,l = (r for r in axes if r not in (i,j))
            orientation = sp.LeviCivita(i,j,k,l)
            for sa,sb in product((0,1), repeat=2):
                first = move(move(zero,i,-2*sa),j,-2*sb)
                turns = ((i,1),(j,1),(i,-1),(j,-1))
                for sense in (1,-1):
                    letters = turns if sense == 1 else tuple((r,-s) for r,s in reversed(turns))
                    sites,edges = [],[]
                    x = first
                    for r,s in letters:
                        sites.append(x)
                        parts = connection(x,r,s,a)
                        edges.append(parts)
                        x = parts[0]
                    require(x==first and sites.count(zero)==1, "old square")
                    for start in axes:
                        x = sites[start]
                        e,scale,y = node(x,a)
                        initial = two_slots(e,y,i,j)
                        order = [(start+d)%4 for d in axes]
                        pre = [sp.eye(5)]
                        rest = [sp.eye(5)]*5
                        for d in axes:
                            pre.append(pre[d]*edges[order[d]][1])
                        for d in reversed(axes):
                            rest[d] = edges[order[d]][1]*rest[d+1]
                        loop = pre[-1]
                        # The two slots not travelling in this square and
                        # the origin questions of this very same holder.
                        if x==zero:
                            data = loop[:4,:4]*eta+loop[:4,4]*y.T
                            minor = 0
                            for (r,t,u,v),sig in arrangements:
                                factor = sense*orientation*sig/32
                                value = factor*data[r,t]
                                minor += value*e[u,k]*e[v,l]
                                local[a][u,k] += value*e[v,l]
                                local[a][v,l] += value*e[u,k]
                                origin[a][t] += factor*loop[r,4]*e[u,k]*e[v,l]
                            require(minor==sense*sp.trace(initial*loop)/8, "old two-column identity")

                        # Each actual scaling ratio: the start or one
                        # other vertex of the loop, never a free baseline.
                        for d in range(1,4):
                            t = order[d]
                            z = sites[t]
                            f,p,_ = node(z,a)
                            r,s = letters[order[d-1]]
                            u,b = letters[t]
                            piece = (s*f[:,r]+b*f[:,u])*h/2
                            at_start = pre[d][:4,:4]*piece
                            amount = sense*(initial[4,:4]*at_start)[0]/8
                            if x==zero:
                                inverse[a] += scale*amount
                            elif z==zero:
                                direct[a] += amount/p
                        # The four edges cut once each. Take a changed
                        # edge in its original direction on both passes.
                        for d,t in enumerate(order):
                            x = sites[t]
                            z,wire,u,v = edges[t]
                            if x!=zero and z!=zero:
                                continue
                            r,s = letters[t]
                            outside = sense*rest[d+1]*initial*pre[d]/8
                            require(sp.trace(outside*wire)==sense*sp.trace(initial*loop)/8,
                                    "same receipt on both cuts")
                            row = outside[4,:4]
                            if z==zero:
                                row = row*wire[:4,:4]
                            remote[a][:,r] += s*h*row.T/2
                            if move(x,r,s)==move(zero,r,1):
                                coeff = node(z,a)[1]/node(x,a)[1]*(v*outside*u)[:4,:4]
                                hinge[a,r] += coeff if s==1 else eta*coeff.T*eta
        frame += local[a]+remote[a]
    weights = {(k,s):1 for k,s in product(range(74),signs)}
    first_order, probes, omitted = {}, {}, {}
    t0 = sp.Rational(1,2*m)
    for r,t in product(axes,repeat=2):
        first_order[4*r+t] = frame[r,t]
        for s in signs:
            probes[4*r+t,s] = s*frame[r,t]/m
    for a in measures:
        x = node(zero,a)[1]
        first_order[64+a] = direct[a]-inverse[a]/x**2
        for u in axes:
            first_order[66+4*a+u] = origin[a][u]
        for s in signs:
            for u in axes:
                probes[66+4*a+u,s] = s*origin[a][u]/m
            z = x+sp.Rational(s,m)
            weights[64+a,s] = z/x
            value = direct[a]*(z-x)+inverse[a]*(1/z-1/x)
            require(value==(direct[a]*(z+x)-inverse[a]*(1/z+1/x))*(z-x)/(z+x),
                    "opposite readings of the unit")
            probes[64+a,s] = value
            omitted[64+a,s] = before_unit(direct[a],inverse[a],x+s*t0,t0)
            for i in axes:
                k,r = angle(move(zero,i,1),i,a)
                back = (identity-k/2).inv()
                old = hinge[a,i]*r
                for l,b in enumerate(basis):
                    name = 16+24*a+6*i+l
                    x0 = eta*back.T*eta*b*back
                    if s == 1:
                        for direction in (x0, b):
                            require(direction.T*eta+eta*direction == sp.zeros(4), "old plane")
                        # An inversion of order on the same plane tests
                        # the same skew part, without any infinite limit.
                        o = cayley(b)
                        require(o-eta*o.T*eta == 2*b/(1-sp.trace(b*b)/8), "reverse one plane")
                        first_order[name] = sp.trace(old*x0)
                        require(2*first_order[name] == sp.trace((old-eta*old.T*eta)*x0),
                                "swapping the two old ends")
                    # A sign of value -s is the one in the centre.
                    # Remove it before either proposed value is used.
                    omitted[name,s] = before_angle(hinge[a,i],k+s*t0*b,b,t0)
                    weights[name,s] = (identity-s*back*b/(2*m)).det()
                    require(weights[name,s]>0, "positive old denominator")
                    z = cayley(k+s*b/m)
                    middle = (r+z)/2
                    turn = middle.inv()*(z-r)
                    require(turn.T*eta+eta*turn==sp.zeros(4), "orientation of the old turn")
                    value = sp.trace(hinge[a,i]*middle*turn)
                    require(value==sp.trace(hinge[a,i]*(z-r)), "edge midpoint")
                    probes[name,s] = value
    require(len(probes)==148, "both sides of every old comparison")
    # In (В64) the odd numerator uses only the two issued sides.
    # The denominator is from the same old ratio or Cayley entry.
    step = sp.Rational(1,m)
    for k in range(74):
        odd = sum(s*weights[k,s]*probes[k,s] for s in signs)
        require(odd == 2*step*first_order[k], "odd part of the numerator")
    peak = n**8*max(abs(val) for val in probes.values())
    bend = n**8*max(abs(v-s*step*first_order[k]) for (k,s),v in probes.items())
    require(n**4*bend < 1, "both one-sided remainders at recorded levels")
    print(n, "before rounding, 148 cuts", float(peak), "n^4 times remainder", float(n**4*bend),
          flush=True)
    error = 0
    prior = {}
    for (k,s),v in probes.items():
        if k < 16 or k >= 66:
            exact = one = first_order[k]
        else:
            exact,one = omitted[k,s]
        require(v == 2*s*t0*exact, "withheld order, both outcomes")
        prior[k,s] = one
        error = max(error,n**12*abs(exact-one))
    require(error < 1, "symmetric remainder at the retained centres")
    print(n, "omitted sign, n^10 times normalized nonlinearity", float(error), flush=True)
    return probes,prior


def four_addresses(n, read, *, mixed=False, step=1, cuts=None, observe_pair=None):
    """Replay (Ск21–24) with the old occupied thresholds paired by
    number. Compare the net with the separate source implementation of
    (Ск26,43в). No derivative, postselected offset or thermal input.
    """
    import numpy as np
    m, T = n**6, n**12*isqrt(n)
    require(isqrt(n)**2 == n, "T at the original scale")
    length = 16*T
    if cuts is not None:
        require(not mixed and step == 1, "ordinary earlier receipts")
    directions = mixed_directions()[0] if mixed else tuple(
        tuple(int(i == j) for i in range(74)) for j in range(74))
    markers = execution.late_marker_table()
    identity = np.eye(4, dtype=object)
    form = np.diag([1, -1, -1, -1]).astype(object)
    generators = np.array(execution.scene.old.bases, dtype=int).astype(object)

    @lru_cache(None)
    def edge(start, finish, coeffs, i, s, a):
        k = sum((s*v*g for v, g in zip(coeffs, generators)), 0*identity)
        adj, den = execution.adjugate4(tuple((2*m*identity-k).flat))
        num = finish[64+a]*(adj @ (2*m*identity+k))
        den *= start[64+a]
        e = np.array(start[:16], dtype=object).reshape(4, 4)
        f = np.array(finish[:16], dtype=object).reshape(4, 4)
        g = np.zeros((5, 5), dtype=object)
        g[:4, :4] = 2*n*m*num
        g[:4, 4] = s*(den*e[:, i]+num@f[:, i])
        g[4, 4] = 2*n*m*den
        return g//gcd(*g.flat)

    @lru_cache(None)
    def initial(row, a):
        adj, den = execution.adjugate4(row[:16])
        require(den > 0, "volume")
        vals = np.array(row[66+4*a:70+4*a], dtype=object)
        z = np.vstack([m*form@adj.T, vals@adj.T])
        cols = tuple(tuple(2*(T//m)*row[4*j+i] for j in axes) for i in axes)
        return cols, z, den, adj

    @lru_cache(4096)
    def thres(x, r, s, t, u, a, k, inc):
        site = zero if k not in range(16, 64) else move(zero, ((k-16)//6) % 4, 1)

        def issued(y):
            row = tuple(read(y))
            if not inc or y != site:
                return row
            if mixed:
                return tuple(val+inc*w for val, w in zip(row, directions[k]))
            return row[:k] + (row[k]+inc,) + row[k+1:]

        # Use the literal outgoing edges and the actual second path backwards.
        y = x
        g = np.eye(5, dtype=object)
        for i, step in ((r, s), (t, u), (r, -s), (t, -u)):
            j = 16+24*a+6*i
            coeffs = issued(move(y, i, step))[j:j+6]
            z = move(y, i, 2*step)
            g = g @ edge(issued(y), issued(z), coeffs, i, step, a)
            y = z
        require(y == x, "same old base point")
        cols, z, den, adj = initial(issued(x), a)
        den *= g[4, 4]
        before = g[:4]@z
        v = (2*T*before+den)//(2*den)
        residue = 0
        both = []
        for i in (r, t):
            j, sig = markers[(r, s), (t, u), i]
            if cuts is not None:
                miss = den*v[:,j]-T*before[:,j]
                require(2*max(map(abs,miss))<=den,"retained threshold difference")
                residue += sig*int(adj[i,:]@miss)
            received = tuple(2*sig*val for val in v[:, j])
            data = cols[:i] + (received,) + cols[i+1:]
            require(all(abs(val) < length for col in data for val in col), "old threshold range")
            both.append(data)
        return both, Q(residue,32*m**3*T*int(den)) if cuts is not None else 0

    def affected(k):
        link = 16 <= k < 64
        i = ((k-16)//6) % 4 if link else None
        support = measures if k < 16 or (mixed and k in (64, 65)) else ((k-16)//24,) if link else (
            k-64,) if k < 66 else ((k-66)//4,)
        for r, t in permutations(axes, 2):
            if link and i not in (r, t):
                continue
            for s, u, a in product(signs, signs, support):
                if not link:
                    yield from ((move(move(zero, r, -2*s*b), t, -2*u*c), r, s, t, u, a)
                                for b, c in product(measures, repeat=2))
                else:
                    j, v, w = (t, s, u) if i == r else (r, u, s)
                    yield from ((move(move(zero, i, 1-v), j, -2*w*c), r, s, t, u, a)
                                for c in measures)

    if mixed or step != 1:
        before = []
        for k, col in enumerate(directions):
            key = zero if k not in range(16, 64) else move(zero, ((k-16)//6)%4, 1)
            before.append([execution.issued_differences(
                n, read, markers, {key: tuple(step*inc*x for x in col)}, widths=(m, T))
                for inc in signs])
    else:
        before = execution.issued_differences(n, read, markers, widths=(m, T))
    rows = {}
    other = pair = early = 0
    if cuts is not None:
        cuts,prior = cuts
        gain = 32*(2*T)**4//n**8
    for k in range(74):
        for inc, difference in zip(signs, before[k]):
            up = down = 0
            earlier = double = exposed = 0
            rounding = 0
            for item in affected(k):
                a0, r0 = thres(*item, -1, 0)
                a1, r1 = thres(*item, k, step*inc)
                rounding += r1-r0
                for left, right in zip(a0, a1):
                    if left != right:
                        if cuts is not None:
                            single,mixed_term,unit = count_earlier(left,right,length)
                            earlier += single
                            double += mixed_term
                            exposed += unit
                        pos, neg = transitions(left, right, length)
                        if observe_pair is not None:
                            observe_pair(k, inc, left, right, length, pos, neg)
                        up, down = up + pos, down + neg
            require(2*(up-down) == difference, "same signed count for every probe")
            if cuts is not None:
                require(difference==earlier+double, "three previous names, all signs")
                require(k<16 or exposed==0, "only the frame has a possible cross term")
                other = max(other, Q(int(exposed),gain))
                pair = max(pair, Q(int(abs(double)),gain))
                early = max(early, abs(sp.Rational(int(difference),gain)-inc*n**2*prior[k,inc]))
                require(cuts[k,inc]+rounding==Q(int(difference),32*(2*T)**4),
                        f"same old receipt after all cuts, coordinate {k} side {inc}")
            rows[k, inc] = up, down
    if cuts is not None:
        require(n**4*other < 512 and n**4*pair < 1, "two positions on the observed records")
        require(n**4*isqrt(n)*early < 32, "old prediction at the recorded levels")
        require(n!=16384 or (early == 0 and pair == 0), "the old curved record")
        print(n, "n^4 times all double changes", float(n**4*other),
              "n^4 times signed double",float(n**4*pair),
              "n^4.5 times old prediction error",float(n**4*isqrt(n)*early),flush=True)
    return rows


def twice_old(n, read, direct, gain):
    """Two different old signs of a common polarity in §7.7б.
    The chosen marks may be opposed one at a time or together.
    The four hypotheses have counts at 0, 1, 1 and 2 quanta.
    """
    twice = four_addresses(n, read, step=2)
    both = 0
    worst = defect = gap = peak = Q(0)
    # Lower bound for 16G/L' in every admissible window containing
    # the stencil with N_D >= (n/16)^4. Not a construction of that window.
    T = n**12*isqrt(n)
    bound = Q(73728*(n//16)**4*n**8, T)
    require(bound == Q(9, 8*isqrt(n)), "unit of the original last places")
    for k, sign in product(range(74), signs):
        ua, va = direct[k, sign]
        ub, vb = twice[k, sign]
        first, second = Q(2*(ua-va), gain), Q(2*(ub-vb), gain)
        bend = abs(second-2*first)
        # Aligned counts can be translated as a whole. At a fixed
        # threshold occurrence neither of the two directions may be dropped.
        raw = Q(2*(ub+vb), gain)
        cancelled = Q(4*min(ub,vb), gain)
        require(raw-cancelled == abs(second), "two orders of the same old sign")
        require(2*abs(first) <= abs(second)+bend <= raw+bend, "four responses")
        both += int(min(ub,vb)>0)
        worst = max(worst, abs(second))
        gap = max(gap, abs(second)+bend)
        defect = max(defect, bend)
        peak = max(peak, raw)
    require(both == (144 if n == 16384 else 148), "both orientations of the pair")
    require(n**4*defect < 1 and gap < 2*bound, "second difference at recorded levels")
    require(peak > 1 and (n != 16384 or gap == 0), "separate signed responses")
    print("double", n, "two changes", both, "max raw", float(peak), "max net", float(worst),
          "n^4 times bend", float(n**4*defect), "budget fraction", float(gap/(2*bound)),
          flush=True)


def joint_checks(n, read):
    """Use the same nonlinear program for joint changes. Recover
    both signs separately. A finite step is not a derivative.
    """
    direct = four_addresses(n, read, cuts=old_cuts(n,read))
    combined = four_addresses(n, read, mixed=True)
    gain = 32*(2*(n**12*isqrt(n)))**4//n**8
    twice_old(n, read, direct, gain)
    mixed, sizes = mixed_directions()

    def response(values, k, sig):
        up, down = values[k, sig]
        return Q(2*sig*(up-down), gain)

    for sig in signs:
        joint = [response(combined, j, sig)/size for j, size in enumerate(sizes)]
        delta = [sum(col[i]*v for col, v in zip(mixed, joint)) - response(direct, i, sig)
                 for i in range(74)]
        peak = max(map(abs, delta))
        require(peak*n**4 < 1, "joint increments on the old preparations")
        print("joint", n, sig, "max discrepancy", float(peak), "n^4 times", float(n**4*peak),
              flush=True)
    return direct


def two_uses_of_polarity():
    """Continue the same old question, with the first reference fixed,
    or ask about the latest change. No selection of an initial polarity.
    """
    def applied(start, changes):
        return tuple(b ^ d for b,d in zip(start,changes))
    def count(origin, end):
        return int(origin[0] == end[0])-int(origin[1] == end[1])
    out = {}
    for origin, change in product(product(range(2),repeat=2), repeat=2):
        middle = applied(origin,change)
        back = applied(middle,change)
        require(back == origin, "two applications to the same old labels")
        first = count(origin,middle)-count(origin,origin)
        fixed = count(origin,back)-count(origin,middle)
        new = count(middle,back)-count(middle,middle)
        require(fixed == -first and new == first, "keep the earlier account separate")
        status = tuple(1-d for d in change)
        use = (first,fixed,new)
        require(out.setdefault(status,use) == use, "every possible old polarity")
    return out


def old_reference(rows, gain, n):
    counts = two_uses_of_polarity()
    peak = 0
    for up,down in rows.values():
        # In the code 'up' is from the old negative sign to the
        # changed positive sign. Divide out the common multiplicities.
        before, retained, again = [
            2*(up*p+down*q) for p,q in zip(counts[0,1],counts[1,0])]
        require(before == 2*(down-up) == again and 2*before == again-retained,
                "return to the first reading on each signed list")
        peak = max(peak, Q(abs(again-retained),gain))
    print("two references",n,"difference",float(peak))
    return peak


def old_renamings():
    """Use the same four rows, including the row for agreement.
    Three places after one loss and four for the change of a unit.
    """
    base = [(0,0,0),(1,1,0),(0,1,1),(1,0,1)]
    cycle = [(c,d,a) for a,c,d in base]
    three = sp.eye(4)[:,[base.index(x) for x in cycle]][1:,1:]
    changes = [sp.eye(4)[:,[k ^ r for k in axes]] for r in axes]
    flips = [sp.eye(4)] + [sp.diag(*[(-1)**x[i] for x in base]) for i in range(3)]
    for d in (3,4):
        turns = [three**i for i in range(3)] if d == 3 else changes
        words = [p*g[4-d:,4-d:] for p in turns for g in flips]
        k = sp.Matrix(d,d,sp.symbols("slot:"+str(d*d)))
        whole = sp.zeros(d)
        for word in words:
            require(word.T*word == sp.eye(d), "old permutation with signs")
            whole += word*k*word.T
        require(len(words) == 4*d and whole == 4*sp.trace(k)*sp.eye(d),
                "every entry, before the field equations")
    print("opposing roles",len(turns)*len(flips),"or",3*len(flips),"at one old case")


def old_partners():
    """Count old questions with two incompatible affirmations.
    Re-use the distinguishable sign of (П4), retaining the shift of z.
    Check all pairs of late submissions and both actual orders.
    """
    out = {}
    for theta,b,z,f0,f1 in product(range(2), repeat=5):
        single = []
        for s,toggle in enumerate((f0,f1)):
            def turn(x):
                q,c = x
                return (q^s^theta, c^toggle)
            timeline = [(z,b)]
            for _ in range(6):
                timeline.append(turn(timeline[-1]))
            require(timeline[2] == timeline[0], "two rounds of the old name")
            for reads in ((0,1),(1,4),(0,2,5),range(7)):
                # At each possible issue compare with either prior name.
                old = {other for other in range(2) if any(timeline[i][1] == other
                                                           for i in reads)}
                both = {other for other in product(range(2),repeat=2)
                        if any(timeline[i] == other for i in reads)}
                require((len(old) == 1) == (not toggle), "old partner independent of z")
                require((len(both) == 1) == (not toggle and s == theta),
                        "full answer also reads the version sign")
            require(len({timeline[i] for i in (0,2,4,6)}) == 1, "even laps erase the difference")
            single.append(int(len(old)==1))
        key = 1-f0,1-f1
        require(out.setdefault(key,tuple(single)) == tuple(single),
                "all histories, one old question")
    require(all(k==v for k,v in out.items()), "one or two partners")
    return out


def independent_turns():
    """Check the count with simultaneous occupied slots.
    The four local commands are different on the old alphabets.
    """
    names = tuple(product(range(2),repeat=2))
    def flip(x):
        a,b = x
        return a,1-b
    def swap(x):
        a,b = x
        return b,a
    def partial(x):
        a,b = x
        return a,b^a
    def neutral(x):
        return x
    def compose(f,x):
        for g in f:
            x = g(x)
        return x
    for size in (3,4,5):
        start = (flip,swap,partial,swap)[:size-1]
        for u in (neutral,partial,flip):
            gates = start + (lambda x: u(compose(start[::-1],x)),)
            fixed = sum(u(x)==x for x in names)
            require(all(compose(gates,x) == u(x) for x in names), "same slot return")
            counts = [0]*(2*size)
            one = full = occupied = 0
            for xs in product(names,repeat=size):
                def positions(word):
                    return tuple(compose(gates[:j],x) for j,x in enumerate(word))
                initial = positions(xs)
                steps = [initial]
                for _ in range(2*size):
                    final = tuple(g(x) for g,x in zip(gates,steps[-1]))
                    steps.append(final[-1:]+final[:-1])
                require(steps[size] == positions(tuple(u(x) for x in xs)),
                        "all old inputs together at the same slots")
                require(steps[-1] == initial,"order of the whole declaration")
                one += int(len(set(steps)) == 1)
                full += int(len(set(steps[::size])) == 1)
                for step in range(1,len(steps)):
                    counts[step-1] += int(len({steps[i] for i in range(0,len(steps),step)}) == 1)
                occupied += 1
            require(one == fixed and full == fixed**size and occupied == len(names)**size,
                    "unknown receipt time, then unknown lap")
            for s,actual in enumerate(counts,1):
                d = gcd(s,size)
                expected = fixed if (s//d)%2 else len(names)
                require(actual == expected**d, "all times along the same old proof")
    print("independent slots", "all time gaps", "all old names and signs")


def second_application():
    """The same second use on two unrevised complete executions.
    The first switch can actually change the table used at the turn.
    """
    def opening(m,pair,h):
        return pair[::-1] if h[m] else pair
    def use(x,q):
        pair,h = x
        return pair[h[q]]
    def step(x,m,table):
        pair,h = x
        work = opening(m,pair,h)
        b = table[work[0]]
        changed = tuple(c^(i!=b) for i,c in enumerate(h))
        return opening(m,work,changed),changed
    words = tuple(product(range(2),repeat=2))
    cases = tuple(product(words,repeat=2))
    votes = {}
    n = different = 0
    for m,b in product(range(2),repeat=2):
        for t0,t1 in product(words,repeat=2):
            for x in cases:
                n += 1
                pair,h = x
                beta = opening(m,pair,h)[0]
                a0,a1 = t0[beta],t1[beta]
                left,right = (step(x,m,t) for t in (t0,t1))
                require(step(left,m,t0) == step(right,m,t1) == x, "both complete words")
                replay0,replay1 = step(step(left,m,t0),m,t0),step(step(right,m,t1),m,t1)
                require(replay0==left and replay1==right, "from the actual terminal")
                exchange = pair[::-1],tuple(1-j for j in h)
                require(step(left,m,t1)==step(right,m,t0)==(x if a0==a1 else exchange),
                        "match both old preparations")
                require(all(use(left,q)==use(right,q) for q in (0,1)),
                        "an application to its own moving pair")
                require(all((replay0[1][q]==replay1[1][q])==(a0==a1) for q in (0,1)),
                        "an independent ordered pair of conclusions")
                if h[0]==h[1]:
                    continue
                different += int(a0!=a1)
                # Apply once, on a fresh pair ordered before the trial.
                # Each side can even use a different argument.
                r0,r1 = replay0[1][1],replay1[1][0]
                require((r0,r1)==(h[a0],h[a1]), "the result is now constant")
                sign = (int(r0 == h[b]),int(r1 == h[b]))
                target = int(a0==b),int(a1==b)
                require(sign == target and votes.setdefault(target,sign)==sign,
                        "recover each sign with either old convention")
    for u,v,x,y in product(range(3),repeat=4):
        if u!=v and x!=y and (u==x or v==y):
            require(u!=y and v!=x, "a single anchor, arbitrary third answers")
    print("one further application",n,"records",different,"opposite constants")
    return votes


def no_second(rows,gain,n):
    same = old_partners()
    require(second_application() == same,
            "full two-pass record and old possible partners agree on every signed row")
    peak = 0
    for up,down in rows.values():
        first,later = [2*(up*p+down*q) for p,q in zip(same[0,1],same[1,0])]
        # The unchanged rows cancel. These are separate possible
        # answers before subtraction, not simultaneous yes/no readings.
        require(later-first == 2*(up-down), "counts on the original old claims")
        peak = max(peak,Q(abs(later-first),gain))
    print("one possible partner and one new application",n,"max difference / gain",float(peak))
    return peak


@lru_cache(None)
def common_facts():
    """Find the facts that can be established in both representations
    on the actual *incoming* cases, including both constant arguments.
    Neither binary answer is prescribed as affirmative.
    """
    bit = range(2)
    forms = list(product(bit,repeat=2))
    def pairs(b):
        return [(i,forms.index(tuple(h[q]^(q!=b) for q in bit)))
                for i,h in enumerate(forms) if h[0]!=h[1]]
    def nonconstant(size):
        for w in product(bit,repeat=size):
            if len(set(w))==2:
                yield w
    def same(f,e):
        return all(f[x]==f[y] for x,y in e)
    usable = {}
    for b,c in product(bit,repeat=2):
        edges = pairs(b)+pairs(c)
        facts = [f for f in nonconstant(4) if same(f,edges)]
        usable[b,c] = int(bool(facts))
        require(len(facts)==2*int(b==c),"common use of the two retained answers")
        if not facts:
            require({(h[b],h[c]) for h in forms}==set(forms),"both answers recover every rule")
            require(all(not same(f,t) for f in nonconstant(4)
                        for t in combinations(edges,3)),"three contractions of one old statement")
            require(all(not same(f,(u,v)) for f in nonconstant(4)
                        if f[0]!=f[3] and f[1]!=f[2]
                        for u in pairs(b) for v in pairs(c)),"one test from each proof with opposition")
    # A relation may have several partners on both sides.
    choices = list(product(forms,repeat=2))
    def where(test):
        return sum(1<<j for j,(x,y) in enumerate(choices) if test(x,y))
    rows = [where(lambda x,y:x[i]) for i in bit]
    equality = [[where(lambda x,y:x[i]==y[j]) for j in bit] for i in bit]
    changing = where(lambda x,y:y[0]!=y[1])
    def splits(r,m):
        return r&m!=0 and r&~m!=0
    def old(r,i,j):
        return splits(r,rows[i]) and not splits(r,equality[i][j])
    total = transfer = 0
    for r in range(1<<len(choices)):
        total += 1
        if not splits(r,changing):
            continue
        facts = [(i,j) for i,j in forms if old(r,i,j)]
        for (b,c),(B,C) in product(facts,repeat=2):
            transfer += 1
            require(not usable[b,B] or usable[c,C],"unoriented implication on both uses")
    print("common facts",total,"relations",transfer,"transfers")
    return {(s,t):tuple(sum(usable[b,b^(1-k)] for b in bit) for k in (s,t))
            for s,t in forms}


def old_facts(rows,gain,n):
    counts = common_facts()
    peak = 0
    for up,down in rows.values():
        origin,end = [up*p+down*q for p,q in zip(counts[0,1],counts[1,0])]
        require(end-origin==2*(up-down),"signed price from old statements alone")
        peak = max(peak,Q(abs(end-origin),gain))
    print("two applications before any later coding",n,"max / gain",float(peak))
    return peak


def old_implication():
    """One absent pair of old answers, on one earlier prefix.
    Use both actual preparations, and vary all borrowed letters.
    """
    bit = range(2)
    words = tuple(product(bit,repeat=2))
    states = tuple(product(bit,bit,words,bit))
    def last(m,table,x):
        a,c,h,s = x
        work = (c,a) if h[m] else (a,c)
        b = table[s][work[0]]
        k = tuple(v^(i!=b) for i,v in enumerate(h))
        u,v = work[::-1] if k[m] else work
        return (u,v,k,s),work
    n = links = 0
    for m,table in product(bit,product(words,repeat=2)):
        graph,seen = set(),{}
        restorable = True
        for x in states:
            (u,v,k,s),work = last(m,table,x)
            a,c,h,_ = x
            y = (u,v,k,s)
            require(last(m,table,y)[0]==x, "fixed prefix and full restoration")
            require(u!=v or a==u, "both equal-letter cases")
            for q in bit:
                require((u,v)[k[q]]==(a,c)[h[q]^(q!=m)],
                        "all uses of the combined expression can mask the old choice")
            origin = work[k[m]]
            require((origin==a)==(a==c or table[s][work[0]]==m),
                    "same origin for both incoming arguments")
            graph.add((a,u))
            restorable &= seen.setdefault((u,k,s),a)==a
            n += 1
        require(graph in ({(0,0),(1,1)},set(words)), "the two exact truth profiles")
        possible = any(any(f) and not all(g) and all(not f[a] or g[u] for a,u in graph)
                       for f,g in product(words,repeat=2))
        require(possible==restorable==(len(graph)==2)==all(b==m for t in table for b in t),
                "one implication, even with different antecedent and consequent")
        links += possible
        for s,work,i in product(bit,((0,1),(1,0)),bit):
            b = table[s][work[0]]
            h = tuple(i^(j!=b) for j in bit)
            a,c = work[::-1] if h[m] else work
            y,pair = last(m,table,(a,c,h,s))
            require(pair==work and h[0]!=h[1] and y[2]==(i,i) and y[0]==work[i],
                    "two real constant continuations on the same ordered pair")
    print("old implication", n,"full openings",links,"tables with one missing case")


def shifted_copy(n, read, rows, gain):
    """A different occupied word at the same smooth centre. Vary all
    components again with the same thresholds, signs and physical gain.
    """
    def offset(x):
        k = sum((j+1)*v for j,v in enumerate(x))
        return tuple(q+1-2*((k+i+i//5)%2) for i,q in enumerate(read(x)))
    widths = n**6,n**12*isqrt(n)
    changes = execution.issued_differences(n,offset,execution.late_marker_table(),widths=widths)
    size = 0
    for k in range(74):
        for sig, diff in zip(signs,changes[k]):
            left,right = rows[k,sig]
            size = max(size,abs(2*(left-right)-diff))
    ratio = Q(n**4*size,gain)
    print(n, "n^4 times discrepancy on two independent copies", float(ratio))
    return ratio


def pair_capacity():
    """The sign attached to a pair can reverse independently of all
    other signs. Restore as many *different* pairs as possible.
    """
    trials = total = 0
    for n in range(1,8):
        for a in range(n+1):
            k = min(a,n-a)
            for b in range(n+1):
                keep = 0
                for pick in combinations(range(n),b):
                    total += 1
                    h = sum((i in pick)!=(i+k in pick) for i in range(k))
                    keep = max(keep,h)
                require(k-keep==max(0,k-min(b,n-b)), "one-way loss on different pairs")
                trials += 1
    print("unoriented pairs",trials,"size classes",total,"assignments")


def loss_envelope(rows, gain, n):
    """Use the two original sides around the same setting.
    The unused part of the window need not be computed or set to zero.
    Work in the original signed-count units, with the common multiplicity
    removed as for the other checks. An integer offset x gives the initial
    signed excess over half the places. It can have either orientation.
    """
    low = high = error = 0
    mixed = 0
    for i in range(74):
        b,c = [2*(rows[i,s][0]-rows[i,s][1]) for s in signs]
        peak = max(abs(b),abs(c))
        def deficit(x):
            return max(0, abs(x+b)-abs(x), abs(x+c)-abs(x))
        # On x>=0 the envelope is nonincreasing, on x<=0
        # nondecreasing. Both rays stabilize by |x|=peak.
        floor = min(deficit(peak),deficit(-peak))
        require(2*floor==abs(b)+abs(c)-abs(b+c), "all possible centre counts")
        for x in (-peak,peak,0,-b,-c):
            require(floor<=deficit(x)<=peak==deficit(0), "loss without naming either answer")
        require(0<=peak-floor<=abs(b+c), "signed responses from unoriented pairs")
        low,high = max(low,floor),max(high,peak)
        error = max(error,peak-floor)
        mixed += int(b*c<0)
    require(error*n**4 < gain, "two-sided error on the stored records")
    print("unoriented",n,"rows with distinct signs",mixed,"lower",float(Q(low,gain)),
          "upper",float(Q(high,gain)),"n^4 times worst uncertainty",float(Q(n**4*error,gain)))
    return Q(high,gain)


def one_old_proof(p,t):
    """A single reusable assertion and the intrinsic domain where
    it actually changes. Take the order only to name one endpoint.
    """
    r = {x:min(x,y) for x,y in p.items()}
    proof = {x:int(r[x]<r[t[x]]) for x in p}
    domain = {x for x in p if proof[x]!=proof[t[x]]}
    require(all(proof[x]==proof[y] for x,y in p.items()),"repeated assertion")
    require(domain=={x for x in p if p[x]!=t[x]},"all contested arguments")
    require(all(proof[t[p[x]]]==proof[x]^(x in domain) for x in p),
            "the complete correction is an internal answer")
    return proof,domain


def check_renewal():
    """Check all commuting first uses up to six arguments with
    a fixed free opposition, and every relabelling of the second use.
    """
    cases = moved = reads = 0
    for n in (2,4,6):
        space = tuple(range(n))
        t = tuple(x^1 for x in space)
        relabel = list(permutations(space))
        for u in relabel:
            if any(u[u[x]]!=x or u[t[x]]!=t[u[x]] for x in space):
                continue
            cases += 1
            p = dict(enumerate(u))
            v,d = one_old_proof(p,t)
            q = {x:t[p[x]] for x in space}
            _,active = one_old_proof(q,t)
            old = set(space)-active
            alt = set(space)-d
            require(not old & alt,"disjoint old returns")
            grounds = {min(x,t[x],u[x],q[x]) for x in space}
            parts = set()
            for r in product(range(2),repeat=n):
                if any(r[x]!=r[u[x]] for x in space):
                    continue
                reads += 1
                mark = tuple(r[x]^r[t[x]] for x in space)
                base = tuple(r[x]^(mark[x]&v[x]) for x in space)
                require(all(b[x]==b[t[x]]==b[u[x]]==b[q[x]] for b in (mark,base)
                            for x in space),"facts common to the two uses")
                require(not any(mark[x] for x in alt),"no opposed use here")
                require((mark,base) not in parts,"all answers reconstructed from the two parts")
                parts.add((mark,base))
            require(len(parts)==2**(len(grounds)+len(grounds & d)),
                    "every ground and support has an old proof")
            best,dual = n,n
            for f in relabel:
                moved += 1
                loss = sum(f[x] not in active for x in d)
                gain = sum(f[x] in active for x in alt)
                require(loss-gain==len(old)-len(alt),"all new proof assignments")
                if all(f[t[x]]==t[f[x]] and f[f[x]]==x for x in space):
                    best = min(best,loss)
                    dual = min(dual,sum(f[u[x]]!=q[f[x]] for x in space))
            require(best==max(0,len(old)-len(alt)) and dual==abs(len(old)-len(alt)),
                    "an involution commuting with the dispute attains both bounds")
    print("one assertion",cases,"actions",reads,"old readings",moved,"correspondences")


@lru_cache(None)
def repeated_meaning():
    """Two independently filled correction letters. Keep the whole
    version, both old starts and both input polarities. Compare against
    reversing just one assertion after the actual complete lap.
    """
    bit = range(2)
    data = tuple(product(range(4),range(4),bit))
    def turn(t,table,x):
        claim,z,b = x
        return claim,z^claim^t,b^table[claim]
    def flip(x):
        claim,z,b = x
        return claim,z^1,b
    def classes(p):
        representative = {x:min(x,y) for x,y in p.items()}
        require(all(p[y]==x for x,y in p.items()),"full involution")
        roots = set(representative.values())
        count = sum(x==y for x,y in p.items())
        require(2*len(roots)==len(p)+count, "all reusable questions, no bit dropped")
        return representative,len(roots)
    delta = {}
    checks = 0
    for t,table in product(range(4),product(bit,repeat=4)):
        p = {x:turn(t,table,x) for x in data}
        q = {x:turn(t^1,table,x) for x in data}
        rp,d = classes(p)
        rq,g = classes(q)
        tmap = {x:flip(x) for x in data}
        _,first = one_old_proof(p,tmap)
        _,second = one_old_proof(q,tmap)
        require(len(first)-len(second)==2*(d-g),"one old proof gives the class difference")
        def change_version(x):
            return x[0]^1,x[1],x[2]
        lost = sum(change_version(x) not in second for x in first)
        acquired = sum(change_version(x) not in first for x in second)
        require(lost-acquired==2*(d-g),"reversing the supposition at a fixed start")
        for x in data:
            checks += 1
            require((x in first and change_version(x) not in second)==
                    (x[0]==(t^1) and table[t^1]==1 and table[t]==0),
                    "loss under a change of version on the old start")
            require(q[x]==flip(p[x]) and flip(p[flip(x)])==p[x],
                    "one and two negations give different comparisons")
            require((rp[x]==rp[flip(x)])==(x[0]==(t^1) and table[t^1]==0),
                    "all old statements agree exactly here")
            require((rq[x]==rq[flip(x)])==(x[0]==t and table[t]==0),
                    "the reverse question")
        # Each fixed version has four old starts and two polarities.
        key = table[t],table[t^1]
        require(delta.setdefault(key,g-d)==g-d==4*(key[0]-key[1]),
                "all completions of the other two rows")
    result = {}
    for a,b in product(bit,repeat=2):
        for holder,miss,other in product(range(9),repeat=3):
            if holder in (miss,other):
                continue
            # c ranges over the original zero and eight signed names.
            def change(c,s,opposite):
                return (c==(holder if s else opposite))^(c==holder)
            z = sum(delta[change(c,a,miss),change(c,b,other)] for c in range(9))
            require(z==8*(b-a),"all nine previous questions, before any price")
            result[a,b] = Q(z,8)
    print("full laps",checks,"repeated or opposed on the complete input")
    return result


def repeated_response(rows,gain,n):
    count = repeated_meaning()
    width = 0
    for up,down in rows.values():
        delta = up*count[0,1]+down*count[1,0]
        require(2*delta==2*(up-down),"same normalized response from reusable questions")
        width = max(width,abs(delta)/gain)
    print("full difference",n,"largest class change / gain",float(width))
    return 2*width


def memory_phase():
    """No assumptions on whether the two memory changes are reversible.
    Test separate histories and an alternating mark independently.
    """
    n = variants = possible = 0
    for size in (1,2,3):
        states = tuple(range(size))
        maps = tuple(product(states,repeat=size))
        words = tuple(product(range(2),repeat=size))
        for f,g in product(maps,repeat=2):
            variants += 1
            answers = any(all(a[i]!=b[i] and a[i]==b[f[i]] and b[i]==a[g[i]]
                              for i in states) for a,b in product(words,repeat=2))
            phase = any(all(a[f[i]]==a[g[i]]!=a[i] for i in states) for a in words)
            require(answers==phase,"two readings require the same alternating mark")
            possible += answers
            n += size
    print("two histories",variants,"changes of memory",n,"starts",possible,"with a phase")


def diagonal_repeats():
    """Two implications on one old ground and the separate delayed test.
    Reconstruct previous_letter on its own two real 256-word releases.
    Use pairs of integers for a + b p, p^2 = 1 - p, 0 < p < 1.
    """
    import numpy as np

    def plus(x, y):
        return x[0]+y[0], x[1]+y[1]

    def minus(x, y):
        return x[0]-y[0], x[1]-y[1]

    def times(x, y):
        a, b = x
        c, d = y
        return a*c+b*d, a*d+b*c-b*d

    def twice(x):
        return plus(x, x)

    def dot(row, v):
        return plus(times(row[0], v[0]), times(row[1], v[1]))

    nil, unit, p = (0, 0), (1, 0), (0, 1)
    mu = (p, times(p, p))
    require(plus(*mu) == unit, "old stationary weights")
    powers = [unit]
    for _ in range(16):
        powers.append(times(powers[-1], p))
    law = [powers[8+bin(i).count("1")] for i in range(256)]
    words = np.arange(65536)
    start = (words >> 2) & 3
    active = np.logical_and.reduce([np.isin((words >> d) & 3, (1, 2)) for d in (2, 4, 6)])
    choice = (words >> 1) & 1
    old = (words >> 8) & 1
    diagonal = (words & ~1) | old
    totals = []
    bits = np.array([bin(i).count("1") for i in range(512)])
    for m in (0, 1):
        for inside, incorrect, claim in ((1, 0, 1), (0, 1, 1), (1, 1, 1), (1, 1, 0)):
            def change(v):
                mark = ((v >> (6-2*m)) & 3) == 2
                real = active & (start == 1) & mark & inside
                return v ^ (257 * real * ((v ^ (v >> 8)) & 1))

            entered = change(words)
            correct = ((entered >> 8) == 11) == claim
            turned = start ^ (3*(active & ~correct))
            b = m ^ (choice*incorrect)
            returned = change(entered ^ ((active & (turned == 1))*(3 << (4+2*b))))
            require(np.array_equal(returned[returned], words), "reversing on the entire output")
            new = (returned >> 8) & 1
            post = (returned & ~1) | new
            prior = returned[diagonal]
            diff = new != old
            require(np.array_equal(diff, ((prior >> 8) & 1) != new), "first old entry on both diagonals")
            fixed = active & (start == 1) & (((words >> (6-2*m)) & 3) == 1)
            require(np.array_equal(diff[fixed], prior[fixed] != post[fixed]), "both diagonal endpoints")
            require(np.all((prior[fixed] ^ post[fixed]) == diff[fixed] * 257), "only the old names")
            require(np.array_equal(returned >> 9, words >> 9), "same original prefix")
            require(np.array_equal(bits[returned & 511], bits[words & 511]),
                    "equal full preparation weights")
            # Fixed working address (one or all other 255), two independent
            # orientations at both h slots, the companion is then forced.
            expected = inside*incorrect*4*(1 if claim else 255)
            require(int(diff.sum()) == expected, "count on working addresses, including both orientations")
            total_old, total_disagreement = nil, nil
            for pair in new.reshape(128, 2, 256):
                table = []
                for row in pair:
                    weights = [nil, nil]
                    for j, x in enumerate(row):
                        weights[x] = plus(weights[x], law[j])
                    require(plus(*weights) == unit, "all auxiliary inputs included")
                    table.append(weights)
                r = table[0][1], table[1][0]
                t = plus(*r)
                require([times(mu[1-i], t) for i in (0, 1)] == list(r), "stationary transition")
                parallel = dot(mu, [twice(times(*row)) for row in table])
                serial = dot(mu, [dot(table[i], [row[1-i] for row in table]) for i in (0, 1)])
                require(parallel == serial, "on the same premise and on reusing the conclusion")
                loss = nil
                for i in (0, 1):
                    # 1/p = 1+p, 1/p^2 = 2+p
                    atten = minus(unit, times(r[i], (2-i, 1)))
                    old2 = times(p, mu[1-i])
                    loss = plus(loss, minus(old2, times(old2, times(atten, atten))))
                require(parallel == twice(times(mu[1], loss)), "the original two delay powers")
                require((loss == nil) == (r == (nil, nil)), "logical and diagnostic tests agree")
                total_old = plus(total_old, loss)
                total_disagreement = plus(total_disagreement, parallel)
            totals.append((int(diff.sum()), total_old, total_disagreement))
    require(totals[:4] == totals[4:], "both directions before and after substitution")
    print("old inputs, delay loss, fresh disagreement over Z[p]", totals[:4])


def square_signs():
    """For the same true old input and marks, change the unused
    letter independently. Locate the original by that substitution.
    """
    bits = (0,1)
    words = tuple(product(bits,repeat=2))
    masks = tuple(product(bits,repeat=4))

    def square(table):
        a,b,c,d = table
        return a^b^c^d

    def label(rows,cols):
        return tuple(i^j for i in rows for j in cols)

    def add(x,y):
        return tuple(a^b for a,b in zip(x,y))

    possible = {label(x,y) for x,y in product(words,repeat=2)}
    for table in masks:
        # A genuine implication is directed, with no inverse assumed.
        # Subsets of length two are the four possible predicates.
        linked = False
        for p,q,r,s in product(words,repeat=4):
            if p[0]==p[1]:
                continue
            path = (p,q,r,s,p)
            if all(not path[k][x] or path[k+1][x^table[i]]
                   for k,i in enumerate((0,2,3,1)) for x in bits):
                linked = True
                break
        require(linked==(table in possible)==(square(table)==0),
                "all one-way consequences around the four actual uses")
        for change in masks:
            require((add(table,change) in possible)==(square(change)==square(table)),
                    "exact dependence on the two choices together")
    for hit,old in product(bits,bits):
        table = []
        for later,sign in product(bits,bits):
            b = hit*later*sign
            out = []
            for new in bits:
                # h=(0,1). The first W takes nothing from the arbitrary letter.
                names = (old,new)
                h = tuple(i^(i!=b) for i in bits)
                issued = names[::-1] if h[0] else names
                require(h==(b,b) and issued[h[0]]==old, "internal use of the second name")
                out.append(issued)
            stable = [i for i in bits if out[0][i]==out[1][i]]
            require(stable==[b], "position found from the free substitution alone")
            table.extend(stable)
        require(square(table)==hit, "all four inputs are truthful")
    # Whole tables, arbitrary independent choices on every row and column.
    # For each row choice choose the better sign in each column separately.
    for used,sign in product(product(bits,repeat=5),product(bits,repeat=4)):
        cost = min(sum(min(count,len(used)-count)
                       for bit in sign
                       for count in [sum((a&bit)^f for a,f in zip(used,row))])
                   for row in product(bits,repeat=len(used)))
        least = min(map(used.count,bits))*min(map(sign.count,bits))
        require(cost==least, "disjoint rectangles count the exact number of exceptions")


def issued_positions(n,read,actual,g,gain,length):
    """Number of mixed substitutions that cannot be covered by
    any two independent renamings. Use each true positive position
    and each true negative position once as a marker. No extra price.
    """
    worst = Q(0)
    total = (length-1)*g
    for k in range(74):
        site = zero if k not in range(16,64) else move(zero,((k-16)//6)%4,1)
        ones = 8*n**6+int(read(site)[k])
        zeros = 16*n**6-ones
        delta = abs(int(actual[k,-1]))//32
        tail = max(delta-g,0)
        require(2*tail < total and min(ones,zeros)>0, "two actual full blocks")
        exceptions = min(tail,total-tail)*min(ones,zeros)
        estimate = Q(32*exceptions,min(ones,zeros)*gain)
        require(estimate==max(0,Q(abs(int(actual[k,-1]))-32*g,gain)),
                "gain from genuine cases in a single order")
        worst = max(worst,estimate)
    return worst


def truthful_pair(left, right, m):
    """The live entry has order 1. 'left' is used only in the early code."""
    b = m ^ (1-left)
    answer = int(b==right)
    h = (0,1)
    close = tuple(v^(i!=answer) for i,v in enumerate(h))
    require(close==(answer,answer), "discharge at the true order")
    require((close[m]==h[m])==(left==right), "old origin at one genuine comparison")
    return int(b==m)-right, int(close[m]!=h[m])


def equal_places():
    """Actual ordering of the unmatched ranks, including the equality boundary."""
    for length, g in ((2,1),(3,2),(5,3),(7,4)):
        size = length*g
        for a,b in product(range(size+1),repeat=2):
            # The unmatched part is prescribed, not selected by the test.
            common = [1]*min(a,b)+[0]*(size-max(a,b))
            left = common+[1]*(a-min(a,b))+[0]*max(0,b-a)
            right = common+[1]*(b-min(a,b))+[0]*max(0,a-b)
            require(len(left)==len(right)==size and sum(left)==a and sum(right)==b,
                    "the two permutations")
            signed = lost = 0
            for v,(l,r) in enumerate(zip(left,right)):
                u = v//g
                if u+1==length:
                    continue
                for m in range(2):
                    y = (u+m)%length
                    change,missing = truthful_pair(l,r,int(y==u+1))
                    signed += change
                    lost += missing
                if v==size-g-1:
                    require(truthful_pair(l,r,0)[1]==(abs(a-b)>g),
                            "two equal marks at the last interior place")
            require(lost==abs(signed)==2*max(abs(a-b)-g,0) and
                    abs(2*(a-b)-signed)<=2*g, "old signs at truthful starts")


def authentic(n,read,actual,*,defect=False):
    """In units of qD2. Check both changed signs in every block.
    For the proof use only the decrease, where the preceding word
    has real digit 1. The other side stays in the full response.
    """
    m,T = n**6,n**12*isqrt(n)
    gain = 32*(2*T)**4//n**8
    # A window including all contributing starts. Only N_D matters here.
    size = max(n//16,3)**4
    g = 288*(16*T)**3*size
    length = 16*T
    limit = Q(32*g,gain)
    maximum = residue = Q(0)
    failures = set()
    for k,inc in product(range(74),signs):
        site = zero if k not in range(16,64) else move(zero,((k-16)//6)%4,1)
        block = int(read(site)[k])
        pos,neg = 8*m+block,8*m-block
        require(min(pos,neg)>0 and pos+neg==16*m, "both genuine entries present")
        change = int(actual[k,inc])
        require(change%32==0, "integral after the common multiplicities")
        # k^0-k^1, using the same numbering as the early code.
        delta = -inc*change//32
        require(abs(delta)<=length*g,"the actual signed counts fit")
        v = length*g-g-1
        left,right = int(delta>0),int(delta<0)
        if v < length*g-abs(delta):
            # Either value of a matched pair gives the same conclusion.
            for a in (0,1):
                require(truthful_pair(a,a,0)==(0,0), "matched position")
        elif inc<0:
            require(truthful_pair(left,right,0)==(left-right,1),
                    "truth of b changes the old first name on equal marks")
            failures.add(k)
        signed = 2*(left-right)*max(abs(delta)-g,0)
        require(abs(32*delta-16*signed)<=32*g, "both signs in the price")
        peak = Q(abs(change),gain)
        maximum = max(maximum,peak)
        residue = max(residue,Q(16*abs(signed),gain))
        if inc<0:
            require((k in failures)==(peak>limit), "single truthful application")
    require(residue==max(maximum-limit,0), "all 148 comparisons")
    square_cost = issued_positions(n,read,actual,g,gain,length)
    reference = max(Q(abs(int(actual[k,-1])),gain) for k in range(74))
    require(square_cost==max(reference-limit,0),
            "the two genuine marked occurrences on all negative sides")
    require(failures==({1,5} if defect else set()), "genuine order on the occupied signs")
    print("same marks",n,"deliberate change",defect,"true rows",sorted(failures),
          "max",float(maximum),"after last place",float(residue),flush=True)
    return maximum


def trace_control():
    n = 16384
    read = execution.mixed_wave(n,21,-125,1,centres=True)
    table = execution.issued_differences(n,read,execution.late_marker_table(),
                                         widths=(n**6,n**12*isqrt(n)))
    values = {(k,i):v for k,row in enumerate(table) for i,v in zip(signs,row)}
    gain = 32*(2*n**12*isqrt(n))**4//n**8
    for k,sign in ((1,-1),(5,1)):
        minus,plus = values[k,-1],values[k,1]
        require((plus-minus)*sign==4*gain and abs(minus)<2*gain<abs(plus),
                "one-sided differences at the joint widths")
    maximum = authentic(n,read,values,defect=True)
    require(len(values)==148 and 0<maximum-2<Q(3,10**26),
            "the original joint-width trace check")


def signed_checks():
    diagonal_repeats()
    square_signs()
    equal_places()
    trace_control()
    old_implication()
    pair_capacity()
    memory_phase()
    check_renewal()
    # Recorded probes only. Use exactly the original widths (П9).
    for n in (16384, 16, 64, 256, 1024):
        vacuum = n == 16384
        if vacuum:
            read = execution.mixed_wave(n, 21, -125, 0, centres=True)
        else:
            point = (n//16+1, n//16-1, -n//16)
            read = execution.material_wave(n, [Q(1, 5), -Q(1, 7)], point)
        parts,accepted,placed = pending_twice(n, read)
        top=max(s for p in placed for s in p)
        require(top==0 if vacuum else 0<n*n*top<1,
                "three calibrated changes and the one old name")
        print(n, "placed", [(float(x),float(y)) for x,y in placed])
        if vacuum:
            require(accepted==(0,0,sp.Rational(2,n),0), "one side at finite resolution")
        else:
            require(0 < n*n*accepted[0] < 1 and 1 < n*max(accepted[1:]) < 2,
                    "one common sign and three shared reversals")
        print(n, "accepted", *(float(t) for t in accepted))
        require([len(block) for block in parts] == [48, 8, 2, 16], "all old directions")
        maxima = [max(map(abs, block)) for block in parts]
        require((not any(maxima)) if vacuum else 0 < n*n*max(maxima) < 1,
                "two tests of the same temporary name")
        print(n, "two uses", *(float(t) for t in maxima))
        rows = joint_checks(n, read)
        require(set(rows) == set(product(range(74), signs)), "the original 148 probes")
        for (k, inc), (up, down) in rows.items():
            if vacuum and k in (64, 65):
                require(up == down == 0, "the two constant units")
            else:
                require(min(up, down) > 0, "both directions of change")
            if vacuum:
                require(up == down, "the exact curved vacuum")
        T = n**12*isqrt(n)
        gain = 32*(2*T)**4//n**8
        delta = max(Q(2*abs(up-down), gain) for up, down in rows.values())
        gross = max(Q(2*(up+down), gain) for up, down in rows.values())
        require(1 < shifted_copy(n,read,rows,gain) < 3, "independent rounding on all 148 probes")
        responses = {key:2*(up-down) for key,(up,down) in rows.items()}
        require(authentic(n,read,responses)==delta, "one genuine order and two equal marks")
        require(loss_envelope(rows,gain,n)==delta, "both actual sides on each comparison")
        require(old_facts(rows,gain,n)==delta, "all 148 responses from common consequences")
        require(repeated_response(rows,gain,n)==delta, "class change for the same step")
        require(no_second(rows,gain,n) == delta, "partners give the same 148 variations")
        require(old_reference(rows,gain,n) == 2*delta, "the original gain, all 148 submissions")
        require(gross > 1 and (vacuum or 0 < delta < Q(1, n**2)), "separate normalized source")
        print(n, "signed transitions, both", sum(min(a, b)>0 for a, b in rows.values()),
              "unbalanced", sum(a!=b for a, b in rows.values()),
              "max net / gain", float(delta), "max total / gain", float(gross))


def replay():
    passive_frames()
    pair_orders()
    old_renamings()
    pair_density()
    old_use_equations()
    measure_pair()
    before_removal()
    freedom_of_translation()
    test_lift()
    rejected_reading()
    one_placement()
    free_slots()
    direct_scale()
    verify_turn()
    pending_calibration()
    old_errors()
    retained_memory(identity)
    from_issues()
    all_components()
    independent_turns()
    signed_checks()
    for n in (16, 32, 64, 128):
        point = (n//16+1, n//16-1, -n//16)
        read = execution.material_wave(n, [Q(1, 5), -Q(1, 7)], point, False)
        blocks, angle, corr, tensor, previous = compare(n, read)
        maxima = tuple(max(map(abs, vec)) for vec in blocks)
        require(max(maxima)*n*n < 1 and max(maxima) > 0, "finite resolution on the two fields")
        require(max(map(abs, angle)) > Q(1, 6) and max(map(abs, corr)) > Q(1, 6),
                "two separately nonzero contributions")
        require(max(map(abs, tensor))*n*n < 1, "cyclic response")
        require(max(map(abs, previous))*n*n < 1, "same limit from the old origin")
        print(n, "matter", *(float(x) for x in maxima), "angles and units",
              float(max(map(abs, angle))), float(max(map(abs, corr))),
              "cyclic", float(max(map(abs, tensor))), "using old origin", float(max(map(abs, previous))))
    vac = execution.mixed_wave(16384, 21, -125, 0, centres=True)
    blocks, angle, corr, tensor, previous = compare(16384, vac, closed=True)
    require(not any(x for block in blocks for x in block) and not any(tensor) and not any(previous), "curved vacuum")
    print("curved vacuum", [max(map(abs, vec)) for vec in blocks])


if __name__ == "__main__":
    replay()
