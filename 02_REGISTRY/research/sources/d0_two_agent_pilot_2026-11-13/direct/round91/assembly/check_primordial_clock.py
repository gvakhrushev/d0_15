"""Full pre-supplier return, both Hodge degrees and the A90 two-row test."""
import json
import mpmath as mp
import numpy as np

mp.mp.dps = 65
p = (mp.sqrt(5)-1)/2
a = mp.sqrt(p)
beta = 2*p*p
zeta = mp.mpf(2)**-20
ell = -mp.log(p)
true_v = np.array([float(a), float(p)])
gold = np.array([[float(a),-float(p)],[float(p),float(a)]])
z = np.diag([1.,-1.])
x = np.eye(2)[::-1]
cnot = np.eye(4)[:,[0,1,3,2]]


def multiply(first, *remaining):
    result = first
    for operand in remaining:
        indices = "...i,ij->...j" if operand.ndim == 2 else "...i,i->..."
        result = np.einsum(indices,result,operand)
    return result


def close(x, y, label):
    if not np.allclose(x, y, atol=3e-12, rtol=1e-13):
        raise ArithmeticError(label)


def tap_test():
    # Test routed controlled L_i on all dirty old port and spin columns.
    li = np.array([[0.,-1,0,0],[1,0,0,0],[0,0,0,-1],[0,0,1,0]])
    source = np.zeros((8,8))
    source[:4,:4], source[4:,4:] = np.eye(4),li
    # port and target exchange, old source pair left in place.
    swap = np.eye(4)[:,[0,2,1,3]]
    routed = np.kron(swap,np.eye(4))
    zz = multiply(routed, np.kron(np.eye(2), multiply(source, source)), routed)
    close(zz, np.kron(z,np.eye(8)),"restored old spin and port")
    initial = np.kron(np.eye(2), true_v[:,None])
    final = multiply(cnot, np.kron(np.eye(2), z), initial)
    compressed = multiply(initial.T, final)
    close(multiply(final.T, final),np.eye(2),"tag not isometric")
    close(compressed,np.diag([float(p**3),0]),"live tag projection")
    close(multiply(true_v, gold, gold, true_v), float(p**3),"unconditional spectator")
    return final,compressed


def check_pre_root():
    # Full old logical input, plus a real Golden pre-herald and NC1 tail.
    # Order is prior record k, tail, old data. Native NC1 is CX-G-CX on tail.
    nc1 = multiply(cnot, np.kron(np.eye(2), gold), cnot)
    before = np.kron(multiply(nc1, np.kron(true_v, true_v)[:, None]),np.eye(2))
    ref = np.kron(np.kron(true_v,true_v)[:,None],np.eye(2))
    _,cold_tag = tap_test()
    cold = []
    bare = []
    for live in (gold,gold.T,z):
        arms = np.zeros((8,8))
        arms[:4,:4],arms[4:,4:] = np.eye(4),np.kron(np.eye(2),live)
        full = multiply(arms, before)
        proj0 = np.kron(np.diag([1,0]),np.eye(4))
        cold.append(multiply(ref.T, np.kron(cold_tag, np.eye(4)), full))
        bare.append(multiply(ref.T, full))
        close(cold[-1],float(p**3)*(multiply(ref.T, proj0, before)),"all columns at primordial cut")
        close(multiply(before.T, np.eye(8) - proj0, before),float(p**2)*np.eye(2),"paid ready")
    for other in cold[1:]:
        close(cold[0],other,"root before vs after supplier")
    if np.linalg.norm(bare[0]-bare[-1])<.1:
        raise ValueError("degenerate pre-supplier comparison")
    return round(float(cold[0][0,0]),12)


def heat_bound(n):
    t = beta/22
    return 264*mp.exp(t)*t**(n+1)/(359*beta*mp.factorial(n+1))


def damping(r,n):
    return r*mp.log1p(zeta*p**(6*n)/(1-zeta))


def clock_growing(stages):
    # G5 passive closure to the old root AND to every birth complement.
    dims = [u.shape[1] for u in stages]
    starts = np.cumsum([0]+dims)
    injections = [np.eye(dims[i]) if dims[i]==dims[i+1]
                  else np.kron(np.eye(dims[i]),true_v[:,None]) for i in range(len(dims)-1)]
    passive = np.eye(dims[-1])
    ret = []
    for i in reversed(range(len(dims))):
        new = np.eye(dims[i]) if i==0 else np.eye(dims[i])-multiply(injections[i - 1], injections[i - 1].T)
        ret.append(multiply(new, passive.T))
        if i:
            passive = multiply(passive, injections[i - 1])
    time = np.zeros((starts[-1],starts[-1]))
    for i,u in enumerate(stages[:-1]):
        time[starts[i+1]:starts[i+2],starts[i]:starts[i+1]] = u
    time[:,starts[-2]:] += multiply(np.vstack(ret[::-1]), stages[-1])
    close(multiply(time.T, time),np.eye(len(time)),"unitary full clock")
    return time


def low_moments(pairs):
    # The compared words have the same two births; the last 2m steps are identical.
    ts = []
    for g in (np.eye(2),gold):
        birth = np.kron(np.eye(2),true_v[:,None])
        stages = [true_v[:,None],g,birth,multiply(cnot, np.kron(gold, np.eye(2)))]
        stages += [cnot,cnot]*pairs
        ts.append(clock_growing(stages))
    power = [np.eye(len(t)) for t in ts]
    for _ in range(2*pairs):
        power = [multiply(u, t) for u,t in zip(power,ts)]
        close(np.trace(power[0]),np.trace(power[1]),"short cycles see distinct prefixes")
    return len(ts[0])


def main():
    cold = check_pre_root()
    width = low_moments(4)
    g = mp.mpf('8.79435165e-9')
    d = mp.mpf('0.000810895363744')
    # Illustrative, not an assertion about the realised readiness of a factory.
    examples = []
    for alpha in (mp.mpf(1),mp.mpf('1e-30'),mp.mpf('1e-100')):
        gamma = p*p*alpha*g/2
        n = 2
        while heat_bound(n)/(2*d*gamma)>mp.mpf('1e-4'):
            n += 2
        t = 0
        while damping(8,t)/(2*d*alpha*g/2)>mp.mpf('1e-4'):
            t += 1
        examples.append({"illustrative_ready":mp.nstr(alpha,5),"neutral_CX_pairs":n//2,
                         "unguarded_independent_G2_births_for_J_rank_8":t,
                         "heat_per_normalized_row_below":mp.nstr(heat_bound(n)/(2*d*gamma),7)})
    print(json.dumps({"literal_live_tag_passive_overlap":"0",
          "fail_tag_passive_overlap":"p^3","pre_supplier_test_return_scalar":cold,
          "full_growing_clock_fixture_dimension":width,
          "any_root_exact_J_secant_under_causal_stop":"0",
          "tail_examples_for_normalized_1e-4":examples,
          "physical_C_closed":False,"GR_closed":False},indent=2))


if __name__ == "__main__":
    main()
