"""Exact common positive paths, distinct rotations and a finite central twist."""
from check_whole_word_cost import Z, p, P, zero, one, need


def half(z):
    need(z.a % 2 == z.b % 2 == 0, "half is not in Z[p]")
    return Z(z.a // 2, z.b // 2)


def rotation(n):
    # y = cos(n theta)/sqrt(p), x = sin(n theta).
    need(n > 0 and n % 2 == 1, "odd multiplier")
    y, x = one, p
    for _ in range((n - 1) // 2):
        y, x = P[3]*y - Z(2)*p*x, P[3]*x + Z(2)*P[2]*y
    need(zero < x and zero < y and x*x + p*y*y == one, "acute unit pair")
    u, w, v = P[2]*y, P[5]*y, P[3]*x
    need(u*w + v*v == P[6] and w == P[3]*u, "h=6 and one frame")
    c = one - Z(2)*x*x
    for _ in range(9):
        c = Z(2)*c*c - one
    return u, w, v, half(one - c)


def common_cut():
    r = P[2] + Z(2)*P[5]
    k = 7 + 5*((19 - 1)//2)
    pk = inv = one
    f, g = 1, 0
    for _ in range(k):
        pk, inv = pk*p, inv*(one + p)
        f, g = f+g, f
    need(pk*inv == one and pk*(Z(f) + Z(g)*p) == one, "Fibonacci cut")
    # In each length class, use consecutive ranges +D, -D, +X, -X.
    # Equality of the first two counts summed fixes each individual D/X label.
    layout = None
    effects = []
    baseline = {}
    for n, lower in ((1, 937), (19, 5)):
        u, w, v, effect = rotation(n)
        need(Z(lower) < Z(1000)*effect < Z(lower+1), "512-fold effect")
        effects.append(effect)
        for role, direct in enumerate((u, w)):
            parts = [half(z) for z in (r+direct, r-direct, one-r+v, one-r-v)]
            counts = [z*inv for z in parts]
            need(all(zero < z and c.a >= 0 and c.b >= 0 and pk*c == z
                     for z, c in zip(parts, counts)), "positive KI5 ranges")
            a, b, c, d = counts
            need(a+b+c+d == Z(f, g), "complete partition")
            need(pk*(a-b) == direct and pk*(c-d) == v, "signed output")
            need(pk*(a+b) == r and pk*(c+d) == one-r, "positive visits")
            if layout is None:
                layout = (a+b, c+d)
            need(layout == (a+b, c+d), "identical addresses at both lengths")
            if n == 1:
                baseline[role] = a, c
            else:
                old_a, old_c = baseline[role]
                need(a != old_a and c != old_c, "a sign range changes on both axes")
    gold, other = effects
    need(Z(4)*other < one < Z(4)*gold, "visibility")
    print("K =", k, "leaf counts =", (f, g), "common direct counts =", layout[0])
    print("kappa(1) in (937,938)/1000, kappa(19) in (5,6)/1000")


def twist():
    # Q8 elements (-1)^s i^a j^b use bits a,b,s.  A unit of the truncated
    # free algebra over F2 has bits X,Y,XX,XY,YX,YY plus implicit constant 1.
    def left(q, h):
        a, b, c, d = q & 1, (q >> 1) & 1, h & 1, (h >> 1) & 1
        return q ^ h ^ (((a*c + b*d + b*c) % 2) << 2)

    def step(letter, state, alternate):
        q, g = state
        h = (letter + 1) ^ (4 if alternate and letter == 0 else 0)
        return left(h, q), g ^ (1 << letter) ^ ((g & 3) << (2+2*letter))

    def tau(state):
        q, g = state
        return q ^ ((g & 1) << 2), g

    for q in range(8):
        for g in range(64):
            s = (q, g)
            need(tau(tau(s)) == s, "involution")
            for e in (0, 1):
                need(tau(step(e, s, False)) == step(e, tau(s), True), "intertwining")
    # The odd Spin sign over a fixed axis ceases to be constant over memory.
    need(tau((0, 0))[0] == 0 and tau((0, 1))[0] == 4, "active input moves")
    print("Central twist checked on 512 basis addresses and both generators")


def classify():
    # u = -p + J, J^2=-p. Four possible reductions b in x=a+bp,
    # |x|<=1, 1<=x'<1+p. The proof excludes all other b before this check.
    cells = [(a, b) for a in range(-1, 3) for b in (-1, 0)
             if not Z(a, b) < Z(-1) and not one < Z(a, b)
             and not Z(a-b, -b) < one and Z(a-b, -b) < one+p]
    need(cells == [(1, 0)], "fundamental interval")
    x, y = one, zero
    angles = {}
    for n in range(1, 21):
        x, y = zero-p*(x+y), x-p*y
        need(x*x+p*y*y == one, "unit group")
        need((x.a % 2, x.b % 2, y.a % 2, y.b % 2) ==
             ((0, 1, 1, 0) if n % 2 else (1, 0, 0, 0)), "parity")
        angles[n] = abs_z(y), abs_z(x)
    def compose(a, b):
        y, x = a
        Y, X = b
        return p*y*Y-x*X, y*X+x*Y
    c, t = compose(angles[5], angles[5])
    y, x = angles[9]
    need((c*y-t*x, c*x+p*t*y) == (one, p), "mixed exact G")
    need(angles[19] == (rotation(19)[0]*(one+p)*(one+p),
                        rotation(19)[2]*(one+p)*(one+p)*(one+p)), "angle convention")
    # In F_11, p=3 and 3+9=1. The index-3 x is 4-5p=-11.
    def mod(v):
        return (v.a+3*v.b) % 11
    for n, (y, x) in angles.items():
        need((mod(x)*mod(y) == 0) == (n % 3 == 0), "monomial reduction")
    print("Unit strip, parity, mixed product and monomial reduction checked")


def abs_z(z):
    return zero-z if z < zero else z


if __name__ == "__main__":
    classify()
    common_cut()
    twist()
