from sympy import eye
from itertools import combinations

initial = [
    (-1, -1, 0, 0, 0, 0),
    (-1, -1, 0, 1, 0, 0),
    (-1, -1, -1, 0, 0, 0),
    (-1, -1, 0, 0, -1, 0),
    (-1, -1, -1, 0, 0, 1),
    (-1, -1, 0, 0, -1, -1),
    (-1, -1, -1, 0, 1, 1),
    (-1, -1, -1, 1, 1, 1),
]
E = list(combinations(range(4), 2))
Gs = []
for data in initial:
    G = -eye(4)
    for x, (a, b) in zip(data, E):
        G[a, b] = G[b, a] = x
    Gs.append(G)
if __name__ == "__main__":
    for i, G in enumerate(Gs):
        H = G.inv()
        print(
            i,
            G.det(),
            "sing",
            set((H[a, a], G[a, b] * H[a, b], H[b, b]) for a, b in E if G[a, b]),
            "orth",
            set((H[a, a], abs(H[a, b]), H[b, b]) for a, b in E if not G[a, b]),
        )
