"""One-port synthesis. Signed one-based indices; -j means Z R_j Z."""
from collections import deque
from itertools import product
from math import gcd

from check_whole_word_cost import Z, P, p, zero, one, need


def angle(letters, word):
    m = b = 0
    for j in word:
        x, y = letters[abs(j)-1]
        s = 1 if j > 0 else -1
        m, b = m+s*x, b+s*y
    return m, b % 4


def compile_port(letters):
    """Prefer the exact gate, then its negative. Reject invalid alphabets."""
    g = 0
    for m, b in letters:
        if not m or (m+b) % 2 != 1:
            raise ValueError("zero exponent or incompatible parity")
        g = gcd(g, m)
    if g != 1:
        raise ValueError("exponents do not generate Z")
    j = max(range(len(letters)), key=lambda i: abs(letters[i][0]))
    a, b = letters[j]
    M = abs(a)

    def residue(x, y):
        q, r = divmod(x, M)
        return r, (y-q*b*(1 if a > 0 else -1)) % 4

    start, goal = (0, 0), residue(1, 0)
    queue, pred = deque([start]), {start: None}
    while queue and goal not in pred:
        x, y = queue.popleft()
        for i, (u, v) in enumerate(letters, 1):
            for s in (1, -1):
                z = residue(x+s*u, y+s*v)
                if z not in pred:
                    pred[z] = ((x, y), s*i)
                    queue.append(z)
    target = 0 if goal in pred else 2
    z = residue(1, target)
    need(z in pred and len(pred) <= 4*M, "quotient")
    word = []
    while z != start:
        z, step = pred[z]
        word.append(step)
    word.reverse()
    x, _ = angle(letters, word)
    q, rem = divmod(1-x, a)
    need(rem == 0, "integral lift")
    word.extend([(j+1) if q > 0 else -(j+1)]*abs(q))
    need(angle(letters, word) == (1, target), "lifted angle")
    need(len(word) % 2 == 1 and len(word) <= 8*M, "odd length bound")
    return word


def multiply(c, s, odd, y, x):
    # Odd powers of a=sqrt(p) sit on the cosine if odd, on the sine otherwise.
    # Multiply by a*y + i*x and swap the stored parity.
    if odd:
        return p*c*y-s*x, c*x+s*y
    return c*y-s*x, c*x+p*s*y


def rotation(m, b):
    c, s, odd = one, zero, False
    for _ in range(abs(m)):
        c, s = multiply(c, s, odd, one, p if m > 0 else zero-p)
        odd = not odd
    for _ in range(b % 4):
        c, s, odd = zero-s, c, not odd
    need(odd and zero < c and zero < s and p*c*c+s*s == one, "acute unit pair")
    for u in (P[2]*c, P[5]*c):
        v = P[3]*s
        d = one-u-v
        need(not d < zero and d.a % 2 == d.b % 2 == 0, "h=6 signed tree")
    return c, s


def example(letters, target):
    word = compile_port(letters)
    blocks = [rotation(*g) for g in letters]
    c, s = one, zero
    # H on inputs 0,1 up to the common background tag. Z preserves H.
    tags = (0, 1)
    for k, j in enumerate(word):
        y, x = blocks[abs(j)-1]
        c, s = multiply(c, s, k % 2, y, x if j > 0 else zero-x)
        direct = (1-tags[0], 1-tags[1])
        need(direct == tags[::-1], "cross and direct tags")
        tags = direct
    need(tags == (1, 0), "one G tag change")
    need((c, s) == ((one, p) if target == 0 else (zero-one, zero-p)), "rotation")
    print(letters, word, "phase mod 4", target)


def sanity():
    # Independent residue test. A solution mod 4 lifts by multiples of 4
    # because the first coordinates have gcd 1.
    pool = [(m, b) for m in range(-6, 7) if m
            for b in range(4) if (m+b) % 2]
    for pair in product(pool, repeat=2):
        (m, b), (n, d) = pair
        try:
            word = compile_port(pair)
        except ValueError:
            need(gcd(m, n) != 1, "unexpected rejection")
            continue
        exact = any((m*i+n*j) % 4 == 1 and (b*i+d*j) % 4 == 0
                    for i, j in product(range(4), repeat=2))
        need(gcd(m, n) == 1 and angle(pair, word) == (1, 0 if exact else 2),
             "exact priority")
    print(len(pool)**2, "ordered pairs including noncoprime inputs")


if __name__ == "__main__":
    example([(-9, 0), (11, 0)], 0)
    example([(-3, 2), (5, 2)], 2)
    example([(-2, 1), (5, 2)], 0)
    example([(-10, 1), (-3, 2)], 0)
    example([(-6, 3), (-10, 1), (15, 2)], 0)
    try:
        compile_port([(-9, 0), (-3, 2)])
    except ValueError as err:
        need("generate" in str(err), "gcd rejection")
    else:
        raise ArithmeticError("accepted gcd 3")
    sanity()
