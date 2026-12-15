"""KK. A retained historical contrast and summable independent current sources."""
from fractions import Fraction as F
from itertools import product
from math import sqrt

from check_complete_path_codes import f, need, one
from check_coherent_copy import transport


def retained():
    d, y, x, n = 4, 8, 16, 32
    born = [f.birth(m)[0] for m in (d, y, x)]
    S, B, D = f.source(n)[0], f.cx(n, x, d)[0], f.cx(n, d, y)[0]
    G = f.golden(n, x)[0]
    Y = f.serial(born)
    for i, U in enumerate(([S,S,B,D,D,B,S,S], [S,S,B,S,S,B,D,D])):
        word = born+[G]+U+[G]+U+[D, D]
        issue, layers = transport(word, 0)
        need(issue is None and layers[-1] == layers[len(born)], "KH7")
        X = f.serial(word)
        need(f.join(X.adj(), X) == f.eye(4), "honest old word")
        cold = f.join(Y.adj(), X)
        target = f.ap(6) if not i else one
        need(cold.cols == [{k: target} for k in range(4)], "KK2 every column")
        need(f.join(cold.adj(), cold).cols ==
             [{k: (f.ap(12) if not i else one)} for k in range(4)], "KK2 squares")
        need(f.serial(U) != f.eye(n) or i == 0, "nontrivial switch")


def determinant():
    # Integrate the rational derivative along the historical chord.
    # The two endpoint values bound the slope, with no subtraction of logs.
    for z, h, old in product((F(1, 2), F(99, 100)), (1, 20, 300, 3000),
                             (F(1), F(1, 10))):
        a, b = F(1, 17), F(1)
        s = F(1, 2**h)
        w = 4*z*old*s/(1-z+z*old*s)
        for x in (a, (a+b)/2, b):
            chord = 4*z*s*(b-a)/(1-z+z*x*s)
            need(chord/w >= (1-z)*(b-a)/old, "KK4 relative lower bound")
        need(w > 0, "positive past")


def quartet():
    for i in (1, 2, 8, 20, 32):
        u = 2.**(-i)
        for q in (.39, .42, .47, .5):
            # Independent logarithmic derivatives with odd positive terms.
            f0, d = 0., [0.]*4
            for w in product((0, 1), repeat=4):
                k = sum(w)
                row = u if k % 2 else 1/3 if k == 2 else 1
                term = row*sqrt(q**k * (1-q)**(4-k))
                f0 += term
                for j in range(4):
                    d[j] += term/2*(w[j]/q-(1-w[j])/(1-q))
            need(f0 >= 1-1e-14 and max(map(abs, d))/f0 <= 10*u, "KK6")
    for n, m in product(range(5), (1, 8, 256)):
        tail = sum(F(1, 2**j) for j in range(n+1, n+m+1))
        need(tail <= F(1, 2**n), "KK7 uniform over future duration")


def lifts():
    # X = old x current with max norm. A(x,y)=k*y, R(z)=(b*z,z/k).
    for k, b, t in product((F(1, 100), F(-1), F(100)), (0, 2),
                           (0, 1, -1, 1000)):
        for delta in (F(1, 10), F(1, 1000), F(0)):
            error = abs(t)+abs(t*delta-k)
            norm = max(abs(b), abs(1/k))
            need((2+delta)*norm*error >= 1, "KK1")
    # The conclusion fails if the decoder reads the historical variable.
    e, bad_a = (1, 0), (1, 0)
    error = sum(abs(x-y) for x, y in zip(e, bad_a))
    need(bad_a[0] != 0 and 2*error < 1, "old annihilation is essential")


if __name__ == "__main__":
    retained()
    determinant()
    quartet()
    lifts()
    print("KK: full old columns, positive gain, independent derivative bounds, free lifts")
