#!/usr/bin/env python3
"""A91 literal acceptance, one fresh readout and actual A90 steps. No assigned readiness."""
from fractions import Fraction as F
from itertools import product
import json
from sympy.polys.matrices import DomainMatrix
from check_order_source import I, one, check, fp, prior, p, ell, log, outer

native = prior.native
direct = '../../../d0_two_agent_pilot_2026-11-13/direct/'
for path, oid in {
    'MINIMUM_RU.md':'8f57508ab7cd2a5ac51d96c1d084db95b6b61d3c',
    'check_minimum.py':'7b78a76a007a95cc7ded6f2c3b9e64283b011cd8',
    'check_order_source.py':'59ebbf185d3cd6358675deb610900ce2ee5d025e',
    'PREFIX_PRICE_RU.md':'2c92928d399e7652e9626db3015a6e68ac3a80d8',
    'HISTORY_CAPACITY_RU.md':'fba1f4e726d90681c6a5c849165609aec2af0de1',
    'A90_TRANSFER_RU.md':'0a6dbbc3fb39b76c2559f54620114552ec2ed683',
    '../2026-11-19/metric/SEED_NC1_RECORD_CLOCK_RU.md':'9fa9c65ef11a5eb6d3ec352737b336c691b51049',
    '../2026-11-19/metric/LOCAL_GIBBS_RECORDS_RU.md':'91be5393b465e21fa1f95cc38643fd50a91ec3f1',
    '../../../d0_native_joint_field_minimum_2026-10-20/inputs/GOLDEN_EXACT_DETECTOR.md':
        '92b9003d783c24b1883a2a21f8b30625078afff7',
    direct+'round89/assembly/TWO_EDGES_ONE_WAVE_RU.md':'221dc49c4d9a8fcef939e30d0afed85e2347f867',
    direct+'round90/geometry/NAME_FREE_GEOMETRY_RU.md':'f3aa55e2ae4f2531faea3ecb81359e5a1fcd4066',
    direct+'round90/preparation/COMMON_JULIA_PREPARATION_RU.md':'295e5145bce8252db483c0d700992e8f8dd16b7b',
    direct+'round91/clock/PREPARED_COLD_RU.md':'9d4eb802abd6fa06be91c4f6bf61f37eb0a0c9e5',
    direct+'round91/clock/check_prepared_cold.py':'d37cebc81478b657f08398b2ddd3067b95c71386',
}.items():
    check(prior.blob(prior.HERE/path)==oid, 'changed source '+path)


def literal(k, mark, n):
    # Edges of the binary reflected Gray cycle, in the supplied basis.
    def cycle(basis):
        m = 1 << len(basis)
        for j in range(1,m):
            yield basis[(j & -j).bit_length()-1]
        yield basis[-1]

    size = 1 << k
    bits = [1 << j for j in range(k)]
    support = [i for i in bits if i & mark]
    steps = []
    if not support:
        for i in cycle(bits):
            steps.extend(['G']*n+[i])
    else:
        pivot = support[0]
        basis = [i ^ pivot for i in support[1:]]+[i for i in bits if not i & mark]

        def tour(splice):
            for j, edge in enumerate(cycle(basis)):
                steps.extend(['G']*n)
                if edge & pivot:
                    steps.append(pivot)
                    if j==0 and splice:
                        steps.append('Z')
                        tour(False)
                        steps.append('Z')
                    edge ^= pivot
                steps.append(edge)
        tour(True)
        if len(support)==1:
            steps.extend([pivot,'Z'])
            tour(False)
            steps.extend(['Z',pivot])
    # Validate actual prefix phase, not only the signed angles.
    mask = phase = z = 0
    d = [0]*size
    for a in steps:
        if a=='G':
            d[mask] += (-1)**z
        elif a=='Z':
            phase ^= mask
            z ^= 1
        else:
            check(a in bits,'single CX')
            mask ^= a
    check(mask==phase==z==0 and d==[n*prior.chi(s,mark) for s in range(size)],
          'full map including control phases')
    cost = len(steps)+steps.count('Z')
    if mark==size-1:
        # Norm 2M-2 requires four Z or two separate parity tours.
        low = min((2*size-2)*n+size+8,(2*size-2)*n+2*size-2+4,
                  (2*size+2)*n+size+4)
    else:
        low = (2*size-2)*n+size+4
    check(cost<low,'strict polarity')
    return cost


def cores():
    data = {}
    for k in range(3,9):
        M = 1 << k
        n0 = next(n for n in (1,2,3) if fp.sincos(M*n,p)[1].lo>0)
        check(all(fp.sincos(M*j,p)[1].hi<0 for j in range(1,n0)), 'first arc')
        for mark,n in product(range(M),range(1,4)):
            literal(k,mark,n)
        data[k] = dict(first_n=n0,all_ones_witness=literal(k,M-1,n0))
    check(literal(3,5,1)==24,'old mark')
    return dict(exhaustive_pattern_widths=data,words=3*sum(2**k for k in range(3,9)))


def readout():
    # U, fresh head, fresh tail, dirty PORT, two Spin bits.
    def cx(a,b):
        return native.Gate('CX',(a,b))
    def g(a):
        return native.Gate('G',(a,))
    swap = [cx(0,3),cx(3,0),cx(0,3)]
    z = [native.Gate('SourceI',(3,4,5))]*2
    gates = swap+z+[g(3)]+z+swap+[cx(0,1),g(0),cx(1,2),g(2),cx(1,2)]
    layout = native.Execution(6,(),(),tuple(gates),native.G_CX_SOURCE_I,3,(4,5))
    check(len(gates)==16,'physical length')
    fk = native.GOLDEN_FIELD
    a, u = fk.from_sympy(native.A), fk.from_sympy(native.P)
    mat = DomainMatrix.eye((64,64),fk)
    for gate in gates:
        mat = DomainMatrix.from_Matrix(native.gate_matrix(layout,gate)).convert_to(fk).matmul(mat)
    cols = mat.to_dense().to_list()
    G = ((a,-u),(u,a))
    for j in range(64):
        U,Y,T = j>>5,(j>>4)&1,(j>>3)&1
        expected = [fk.zero]*64
        for w,r,t in product(range(2),repeat=3):
            y = Y ^ w
            i = 32*r+16*y+8*t+(j&7)
            expected[i] += G[U][w]*G[r][w]*G[t^y][T^y]
        check(expected==[row[j] for row in cols], 'all routed columns')
    v = (a,u)
    for w,y in product(range(2),repeat=2):
        tail = [sum((G[t^y][i^y]*v[i] for i in range(2)),fk.zero) for t in range(2)]
        norm = sum((h*h for h in tail),fk.zero)
        overlap = sum((h*h0 for h,h0 in zip(tail,v)),fk.zero)
        check(norm==fk.one and overlap**2==u,'tail')
        check(v[y^w]**2==[u,u**2][y^w], 'head')
        check(sum((v[i]*G[i][w] for i in range(2)),fk.zero)==[fk.one,fk.zero][w],
              'passive annihilation')
    return dict(extra_births=2,stages=len(gates),columns=64,PORT_Spin_preserved=True,
                gates={op:sum(a.op==op for a in gates) for op in ('CX','G','SourceI')},
                root_rank=8,terminal_rank=16)

x = p**3
window = I(0,F(1,100))
q = p**2+x*window
L = log((1-q)/q)
h = I((1+p**2).lo,(1+q).hi)  # monotone on this interval, tangent at p²


def tables():
    rows = {}
    for D in range(-2,6):
        i0 = h-q*(D-L/2)
        i1 = h+(1-q)*(D-L/2)
        if D in (-2,5):
            check((i1 if D<0 else i0).hi<0,'outside admissible range')
            continue
        check(min(i0.lo,i1.lo)>0,'nonnegative gain')
        c0 = 1+int(i0.hi)+1
        check(1+i0.lo>c0-1 and c0+D>=2 and c0+D-i1.hi>1,'least integer table')
        mean = x*(D-L)
        mode = x*(D-F(3,2)*L+one/(2*ell*(1-q)))
        check((mean.hi<F('-.23') if D<=0 else mean.lo>F('.23')) or D==1,'mean sign')
        check(mode.hi<F('-.18') if D<0 else mode.lo>F('.042'),'modal sign')
        rows[D] = dict(min_charges=[c0,c0+D],I0=outer(i0,6),I1=outer(i1,6),
                       mean_sign='+' if D>=1 else '-',minimum_sign='+' if D>=0 else '-')
        if D!=-1:
            check((c0+q*D-(3-q)).lo>0, 'strict average cost selection')
    check([r['min_charges'] for r in rows.values()]==
          [[3,2],[3,3],[3,4],[2,4],[2,5],[2,6]],'lower envelope')
    # Same U, same final one-CX meter, different paid head input Gv.
    q2 = 4*x+(1-8*x)*window
    # H(q2) <= H(q2.hi) is false on the decreasing side. Use a direct interval.
    h2 = -q2*log(q2)-(1-q2)*log(1-q2)
    upper = log((1-q2)/q2)/2+h2/q2
    check(upper.hi < -2,'upper contrast after extra rotation')
    check((L/2-h/(1-q)).lo>-2,'original real contrast')
    return dict(q=outer(q),table=rows,sign_domain='0 < t <= 0.01',
                mean_derivative_D1_zero_at_origin=True,calibrated_q_after_one_more_G=outer(q2),
                upper_real_contrast_after_one_more_G=outer(upper,6)[1])


def cold():
    # h_cold/kappa² = A² F, evaluated by quotient recurrence for F.
    # F(1+x*t-x*t²) = p²*(1+p*t) + p³*(1-p²*t) = p*(1+x*t).
    t = window
    fp.same(p**2+p**3,p,'cold origin')
    fp.same(p**3-p**5,p*x,'cold numerator')
    fp.same(p-p**2,x,'cold denominator')
    rho = I(F(1,2),1)
    A = 1-rho*t
    den,den1,den2 = 1+x*t*(1-t),x*(1-2*t),-2*x
    f = p*(1+x*t)/den
    f1 = (p*x-den1*f)/den
    f2 = (-2*den1*f1-den2*f)/den
    f3 = (-3*den1*f2-3*den2*f1)/den
    v = A*A*f
    v1 = A*A*f1-2*rho*A*f
    v2 = A*A*f2-4*rho*A*f1+2*rho**2*f
    v3 = A*A*f3-6*rho*A*f2+6*rho**2*f1
    check(v1.hi<0,'strict deterministic return')
    z = F(1,2**20)
    l = I(z)/(1-z+z*I(0,1)*v)  # divided out kappa²
    m = l*I(0,1)
    j1 = -8*l*v1
    j3 = -8*l*(v3-3*m*v1*v2+2*m**2*v1**3)
    check(0<j1.lo and j1.hi<F('1e-4') and max(-j3.lo,j3.hi)<F('1e-3'),
          'J jets on both signs of the marked rotation')
    return dict(J_first_over_archive_squared=outer(j1),J_third_over_archive_squared=outer(j3))


def transfer():
    # Pulse on 20 geometric address controls; number of factory flags not set to 20.
    e = 2*(4*p*fp.sincos(448,p)[0])**2
    lam = -(1099527356400+824647876594*p)/68720525311
    g = x*5497642024880/65536/(1<<51)
    step = fp.sincos(158<<20,p)[0]/32
    rows = [F(16,25)-2*lam*e,F(-12,25)-4*lam*e]
    rows.append(sum(rows))
    for y,target in zip(rows,('.968661107838','.177322215675','1.145983323513')):
        check(y.lo>0 and max(y.hi-F(target),F(target)-y.lo)<F('2e-12'),'physical rows')
    check(step.lo>0 and (step*g*rows[-1]).hi<F('9e-12'),'actual symmetric endpoints')
    check(F(625,65536)*(1+F('9e-12'))<window.hi,'all manufacturing probabilities')
    check((4*x*x/ell).lo>F('.46'),'slope per t with the actual code')
    av3 = x**3*(2*q-1)/(ell*q**2*(1-q)**2)
    mode3 = F(3,2)*av3+x**3/(ell*(1-q)**3)
    check(max(-av3.lo,av3.hi,-mode3.lo,mode3.hi)<1,'registered third derivative')
    # For H, 32*2^(-N)*|delta_t|² is used only at nonzero delta_t.
    # 51 separate |+> slots, each retaining the two literal X-cycle flags.
    N0 = 1 << (2*51)
    beta = 2*p**2
    check((beta/11).hi<F(1,10) and (I(264)/(359*beta*(1-beta/11))).hi<2,
          'two Hodge degrees')
    check((2*3**32)**2<100*(N0//2),'heat below squared signal')
    # Delta_t = 2 t0 r. All six contrasts, both actions, and +J with weight one.
    # Conservative lower bound .04 t0 on the absolute central derivative.
    tmax = window.hi
    r = step*g*rows[-1]
    secant = 2*tmax*r**2/(6*F('.04'))
    heat = 64*r/(F('.04')*(1<<200))
    check((secant+heat).hi<F('6e-24'),'relative bound includes heat')
    return dict(actual_step=outer(step),half_gain_per_ready_input=outer(g/2,20),
                source_and_sum=[outer(y) for y in rows],relative_step_below=outer(r,20)[1],
                relative_secant_error_below=outer(secant+heat,28)[1],
                literal_minimum_square_stages=N0,readiness_not_assigned=True)


if __name__=='__main__':
    print(json.dumps(dict(draft_input='5182ae61b5591552f281b4e6d02f20a982a366b4',
                          pilot='e9cb61f5be6c67919282c2392d57d5ca57f393dc',
                          cores=cores(),transducer=readout(),charges=tables(),feedback=cold(),
                          physical_secants=transfer(),native_selection_proved=False,
                          GR_closed=False),indent=2,sort_keys=True))
