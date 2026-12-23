"""Exact finite controls for the two cuts and the old delivery.

Only the standard library is needed. This checks the whole periodic work
segment. The conjugacy proof in D0OpenClock.lean also applies to births,
old history and an arbitrary fixed exterior to that segment.
"""
from itertools import product
import json

def require(ok, why):
    if not ok:
        raise ValueError(why)

def shared():
    old = list(product((0, 1), repeat=2))
    result = []
    for same in (False, True):
        target = [(a, a if same else c) for a, c in old]
        # Try every deterministic encoder and every possible two-output decoder.
        ways = 0
        for sending in product(range(2), repeat=len(old)):
            for answers in product(old, repeat=2):
                ways += [answers[b] for b in sending] == target
        direct = [(a, a) for a, _ in old] == target
        require((ways > 0) == direct == same, "one old connector")
        result.append({"same_name": same, "correct_encoders_and_decoders": ways,
                       "full_late_archive": True})
    return result


def clock(flip):
    # AA=0, AB=1, BA=2, BB=3. A and B have resolution lengths 1 and 2.
    # A controlled interchange of AB and BA leaves both rejected pairs fixed.
    L = 3
    alphabet = list(product(range(4), repeat=L))
    number = {a:i for i,a in enumerate(alphabet)}
    N = len(alphabet)
    exposure = range(N*N)
    move = (0,2,1,3) if flip else (0,1,2,3)
    turn = [number[x[1:] + (move[x[0]],)] for x in alphabet]
    require(sorted(turn) == list(range(N)), "forward is a permutation")
    length = [sum((2,3,3,4)[v] for v in x) for x in alphabet]
    require(all(length[turn[t]] == length[t] for t in range(N)), "literal masses unchanged")
    reverse = [turn.index(i) for i in range(N)]
    # First rail moves. Second rail stays. Both runs close and are paid.
    gates = ([turn]*L + [reverse]*L)*2
    identity = list(exposure)
    w = identity
    passes = []
    spectrum = {c:[] for c in ("joint","open")}
    moved = []
    for j, g in enumerate(gates):
        previous = w
        w = [g[a//N]*N+a%N for a in previous]
        require(sorted(w) == identity, "every column, including refusals")
        # U_j W_j = W_{j+1} I on every column. No floating spectrum is used.
        require(all(g[previous[v]//N] == w[v]//N and
                    previous[v]%N == w[v]%N for v in exposure), "intertwining")
        joint = lambda tick, row: tick % L == 0 or row//N == row%N
        moved.append(sum(joint(j+1,x) != joint(j+1,w[x]) for x in exposure))
        for cut in spectrum:
            def active(tick,row):
                return cut == "open" or joint(tick,row)
            # A partial permutation gives an exact 0/1 Gram spectrum.
            hits=[g[x//N]*N+x%N for x in exposure if active(j,x)
                  and not active(j+1,g[x//N]*N+x%N)]
            require(len(hits) == len(set(hits)), "no off-diagonal overlap")
            spectrum[cut].append(len(hits))
        if (j+1) % (2*L) == 0:
            passes.append(w == identity)
    require(passes == [True,True] and w == identity, "old exterior fixed at both ends")
    fixed = sum(t==i for i,t in enumerate(turn))
    before = 2*(2*(N*N-N)+(2*L-4)*(N-fixed))
    require(sum(spectrum["joint"]) == before, "independent loss count")
    require(sum(spectrum["open"]) == 0, "no delay on the open work segment")
    return {"swap_AB_BA":flip, "alphabet":N, "fixed":fixed,
            "columns_per_step":N*N, "steps":len(gates), "closed_runs":passes,
            "conjugate_heat":True, "loss_by_step":spectrum,
            "joint_membership_changes":moved,
            "loss_multiplicity_33":{k:33*sum(v) for k,v in spectrum.items()}}


def replay():
    v0, v1 = clock(False), clock(True)
    delta = {k:v1["loss_multiplicity_33"][k] - v0["loss_multiplicity_33"][k]
             for k in ("joint","open")}
    require(delta == {"joint":264, "open":0}, "signed coefficient of j(1)")
    return {"two_requests":shared(), "controls":[v0,v1], "contrast_in_j1":delta}

if __name__ == "__main__":
    print(json.dumps(replay(),indent=2,sort_keys=True))
