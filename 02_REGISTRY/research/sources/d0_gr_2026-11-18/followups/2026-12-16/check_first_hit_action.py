"""KM. Full Gram blocks on an exact two-report native clock fixture."""
from check_complete_path_codes import f, need, one, mul, add, zero, neg, ge
from check_coherent_copy import effect


def body(n, r, t):
    e = 4
    # The small pre-sign bank is the port's canonical v, with A = I.
    return [f.cx(n, e, r)[0]] + [f.source(n)[0]]*2 + [
        f.cx(n, r, t)[0], f.golden(n, t)[0], f.cx(n, r, t)[0]]


def gram(x):
    return f.join(x.adj(), x)


def scalar(x):
    return [{j: x} if x != zero else {} for j in range(4)]


def minus(x, y):
    need(x.src == y.src and x.dst == y.dst, "typed difference")
    z = [dict(c) for c in x.cols]
    for c, t in zip(z, y.cols):
        for k, u in t.items():
            f.scatter(c, k, neg(u))
    return f.plain(z, len(x.dst))


def restrict(x, mask, bit):
    return f.plain([{k: v for k,v in col.items() if bool(k & mask) == bit}
                    for col in x.cols], len(x.dst))


def main():
    word = [f.birth(m)[0] for m in (4, 8, 16)] + body(32, 8, 16)
    first = len(word)
    word += [f.birth(32)[0]] + [f.cx(64, x, y)[0]
                                for x,y in ((4,32), (32,4), (4,32))]
    word += [f.birth(m)[0] for m in (64,128)] + body(256, 64, 128)
    last = len(word)
    word += [f.cx(256, 4, 128)[0]]*2
    sizes = [len(g.src) for g in word]
    passive = [g if g.src != g.dst else f.eye(len(g.src)) for g in word[:-1]]
    R = f.direct_return(sizes, passive)
    T = f.clock(word, R)
    alt = f.clock(word, f.join(R, f.golden(256, 64)[0]))
    need(T != alt, "different full clock wraps")
    q = add(f.ap(4), f.ap(10))
    survival = add(one, neg(q))
    need(ge(q, f.ap(4)) and q != f.ap(4)
         and ge(one, add(q,q)) and add(q,q) != one, "strict KM1")
    X = [f.eye(4)]
    for g in word:
        X.append(f.join(g, X[-1]))
    need(all(gram(y) == f.eye(4) for y in X), "full initial Spin")
    for i, r, t in ((first,8,16),(last,64,128)):
        need(effect(X[i], r).cols == scalar(q), "correct 10 probability")
        need(all(k & (r+t) != r+t for c in X[i].cols for k in c), "no 11")
    for b, mass in ((False,survival),(True,q)):
        y = restrict(X[last], 8, b)
        need(gram(y).cols == scalar(mass) and
             effect(y, 64).cols == scalar(mul(mass, q)), "joint law")

    # Work in unnormalised columns U_i. Check U_i^* F U_i = m_i F_i,
    # U_i^* U_i = m_i I. There is no inversion of a tiny survival mass.
    for task in ("OR", "XOR", "split"):
        active = []
        for i in range(last):
            if i < first or task == "XOR":
                active.append([(X[i], one)])
            else:
                active.append([(restrict(X[i], 8, False), survival)])
                if task == "split":
                    active[-1].append((restrict(X[i], 8, True), q))
        active.append([])
        seen = []
        for i, group in enumerate(active[:-1]):
            for y, mass in group:
                need(gram(y).cols == scalar(mass), "prefix Gram")
                offset = sum(sizes[:i])
                u = f.plain([{offset+k:v for k,v in c.items()} for c in y.cols],
                            sum(sizes))
                out = f.join(T, u)
                need(out == f.join(alt, u), "both wraps give the same TP")
                target = f.join(word[i], y)
                offset += sizes[i]
                expected = f.plain([{offset+k:v for k,v in c.items()}
                                    for c in target.cols], sum(sizes))
                need(out == expected, "full staged comparison")
                if i+1 == first and task in ("OR", "split"):
                    retained = restrict(target, 8, False)
                    need(retained == active[i+1][0][0], "surviving image")
                    leak = minus(target, retained)
                    if task == "split":
                        need(leak == active[i+1][1][0], "recorded other image")
                        leak = minus(leak, leak)
                elif i+1 == last:
                    leak = target
                else:
                    need(any(target == t for t,m in active[i+1]), "transport")
                    leak = minus(target, target)
                for t,m in active[i+1]:
                    need(f.join(t.adj(), leak).cols == scalar(zero), "in Q")
                x = one if i+1 == last else q if i+1 == first and task=="OR" else zero
                need(gram(leak).cols == scalar(mul(mass,x)), "KM3 leakage")
                if x != zero:
                    for index, old in seen:
                        if index == i:
                            need(f.join(old.adj(), leak).cols == scalar(zero),
                                 "distinct source columns")
                    seen.append((i, leak))
        need(len(seen) == (1 if task == "XOR" else 2), "KM8 multiplicities")
    print("KM: two paid reports, all four input columns, two wraps, OR/XOR/split")


if __name__ == "__main__":
    main()
