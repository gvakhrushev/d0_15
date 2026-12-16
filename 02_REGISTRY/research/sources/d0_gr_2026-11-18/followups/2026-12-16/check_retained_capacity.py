"""KO. Full conditional first-halt trees and a countercheck at elementary cuts."""
from check_complete_path_codes import a, add, f, ge, mul, need, neg, one, p, total, zero
from check_coherent_copy import program, transport
from check_single_sign_branches import G, table


def sub(x, y):
    return add(x, neg(y))


def bounds():
    c = add(a, p)
    need(sub(mul(c, c), f.ap(-2)) == mul(p, sub(add(a, a), one)) and
         ge(add(p, p), one) and add(p, p) != one, "KO3 strict")
    data = [(one, one)]
    for k in range(1, 8):
        nxt = []
        for prob, root in data:
            for z in (a, p):
                nxt.append((mul(prob, mul(z, z)), mul(root, z)))
        data = nxt
        need(total(t for t, _ in data) == one, "all reports")
        need(all(ge(f.ap(2*k), t) and t == mul(r, r) for t, r in data), "KO4")
        need(total(r for _, r in data) == power(c, k), "KO3 equality")
    # Smallest nontrivial fixed terminal. Success is exactly p^2+p^4,
    # and the conditional Born law is not the original golden split.
    s = add(f.ap(4), f.ap(8))
    need(s != one and mul(p, s) != f.ap(4), "absolute loss, conditional bias")

    # KO13. The two forward X calls implement the sign on port 1.
    U = f.golden(8, 4)[0]
    X = f.source(8)[0]
    inverse = f.serial([X, X, U, X, X])
    need(inverse == U.adj() and f.join(inverse, U) == f.eye(8), "forward undo")
    def absolute(B):
        return f.plain([{i: z if z in (a, p) else neg(z) for i, z in col.items()}
                        for col in B.cols], len(B.dst))
    need(f.join(absolute(inverse), absolute(U)).cols ==
         [{i: one, i ^ 4: add(mul(a, p), mul(a, p))} for i in range(8)],
         "same outer frames impossible")


def power(z, n):
    out = one
    for _ in range(n):
        out = mul(out, z)
    return out


def weights(B, d, e):
    """Signed Spin image of the coarse tree from its leaf table."""
    tableG, live = table(G)
    need(live, "all G splits")
    u, v, w, t = tableG
    need((u, v, w, t) == (f.ap(10), neg(f.ap(8)), f.ap(8), f.ap(4)), "JV6")
    cols = []
    for j, col in enumerate(B.cols):
        ans = {}
        need(len(col) in (1, 2), "one gate")
        for i, z in col.items():
            r = z if z in (one, a, p) else neg(z)
            if len(col) == 1:
                need(r == one and d[j] == e[i], "monomial grade")
                m = sub(p, mul(p, p))
            elif r == a:
                need(d[j] != e[i], "grade flip")
                m = (u, t)[d[j]]
            else:
                need(r == p and d[j] == e[i], "cross term")
                m = w
            ans[i] = m if z == r else neg(m)
        cols.append(ans)
    return f.plain(cols, len(e))


def ledger(B, d, e, src, dst):
    W = weights(B, d, e)
    # Inductively sum both children of every split. No enumeration of
    # exponentially many identical scalar factors or truncation of leaves.
    for m in set(src):
        need(m >= 3, "the tree fits")
        for r in (1, 3):
            need(power(add(p, mul(p, p)), m-r) == one, "mass after extension")
    A = f.Map([-i for i in src], [-i for i in dst],
              [{i: mul(z, f.ap(-2*dst[i])) for i, z in col.items()} for col in W.cols])
    need(A.unit() == B, "exact scalar sewing, including dirty columns")
    return A, W


def clock(word):
    issue, layers = transport(word, 0)
    need(issue is None, "grade exists")
    info = [[3+6*j+3*d for d in layer] for j, layer in enumerate(layers)]
    paid = [ledger(B, layers[j], layers[j+1], info[j], info[j+1])
            for j, B in enumerate(word)]
    A = f.serial([pair[0] for pair in paid])
    raw = f.serial([pair[1] for pair in paid])
    output = f.serial(word)
    need(A.unit() == output, "KF2 on entire paid execution")
    need(f.join(output.adj(), output) == f.eye(4), "absolute success")
    need(all(mul(z, f.ap(2*info[-1][i])) == raw.cols[j][i]
             for j, col in enumerate(A.cols) for i, z in col.items()), "remove terminal")
    need(f.join(raw.adj(), raw) != f.eye(4), "elementary endpoint loss")

    # Coarse and elementary readout disagree even up to common normalization
    # on the same first birth. Determinants test collinearity.
    x = paid[0][1].cols[0]
    need(mul(x[0], p) != mul(x[4], a), "KO refinement control")
    n = len(info[-1])
    h = [m+6 for m in info[-1]]
    ledger(f.eye(n), layers[-1], layers[-1], info[-1], h)
    need(ge(one, add(f.ap(12), f.ap(12))), "contractive sinks")
    # P is the active image until the comparison, then the passive image.
    active = [f.eye(4)]
    passive = f.eye(4)
    for B in word[:-1]:
        active.append(f.join(B, active[-1]))
        if len(B.src) != len(B.dst):
            passive = f.join(B, passive)
    cut = f.stack(*(active+[passive]))
    cut.dst.extend([0]*(2*n))
    dim = len(cut.dst)
    steps = word+[f.eye(n)]
    T = f.plain([], dim)
    pos = 0
    for B in steps:
        pos += len(B.src)
        T.cols.extend({pos+i: z for i, z in col.items()} for col in B.cols)
    T.cols.extend({dim-n+i: f.ap(6)} for _ in range(2) for i in range(n))
    T.src = [0]*len(T.cols)
    need(len(T.src) == dim, "all stages")
    moved = f.join(T, cut)
    need(f.join(moved.adj(), moved) == f.eye(len(cut.src)), "isometry on P")
    leakage = f.complement(f.join(cut.adj(), moved).adj())
    ref = f.complement(f.join(passive.adj(), output).adj())
    expected = f.stack(f.plain([{} for _ in range(4*(len(word)-1))], 4*(len(word)-1)),
                       ref, f.eye(4))
    need(any(ref.cols) and leakage == expected, "RAW plus final full leakage")
    print("KO: steps, dimension, endpoint credits", len(word), dim, sorted(set(info[-1])))


if __name__ == "__main__":
    bounds()
    clock(program(4)[1]+[f.cx(64, 4, 8)[0]]*2)
    # A second superficially similar circuit fails the endpoint hypothesis.
    need(transport(program(16)[1], 0)[0] is not None, "reject wrong control")
