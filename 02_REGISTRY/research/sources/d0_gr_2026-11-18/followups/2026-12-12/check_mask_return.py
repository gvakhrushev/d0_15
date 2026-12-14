#!/usr/bin/env python3
"""Native on-register phase correction and common residual space. No new births."""
from itertools import product
import json
import sympy as sy

from check_field_preparation import prior, check, p, enclosure, sincos, shift

for file, pin in {
    'check_field_preparation.py': '88ba4130a0f74ff00c10c505af18aeac33f3bfb9',
    'FIELD_PREPARATION_RU.md': '58b78d1be4a1cb4cc60946b34db656ccadc93f1b',
    '../../../d0_two_agent_pilot_2026-11-13/direct/round88/writer/BELL_PARITY_RU.md':
        'c898e7f24182756635b00a659387d9af9ae8a5a9',
    '../../../d0_two_agent_pilot_2026-11-13/direct/round90/vertex/ROLE_SYNDROME_RU.md':
        '3ecd9f65775741d1d4a1f0a93c85bab5f1c10399',
}.items():
    check(prior.blob(prior.HERE/file)==pin,'changed input '+file)


def native_correction():
    # Register order R B C dirty-PORT Spin1 Spin2. Actual 8-by-8 source on last three.
    src = prior.native.SOURCE_I_LOCAL
    calls = []
    def swap(i,j):
        calls.extend([(i,j),(j,i),(i,j)])
    def route(i,k):
        swap(i,3)
        calls.extend(['SourceI']*k)
        swap(i,3)
    route(0,1)
    route(1,1)
    calls.append((0,1))
    route(1,3)
    calls.append((0,1))
    check(len(calls)==25,'CZ cost')
    swap(1,2)
    for r,b,c,o,spin in product(range(2),range(2),range(2),range(2),range(4)):
        line = [r,b,c,o]
        h,sign = spin,1
        for op in calls:
            if op == 'SourceI':
                col = 4*line[3]+h
                nz = [(i,src[i,col]) for i in range(8) if src[i,col]]
                check(len(nz)==1,'not a signed permutation')
                i,e = nz[0]
                line[3],h = divmod(i,4)
                sign *= e
            else:
                a,t = op
                line[t] ^= line[a]
        check((line,h,sign)==([r,c,b,o],spin,(-1)**(r*b)), 'native column')
    return {'all_columns':64,'CX':len(calls)-calls.count('SourceI'),
            'SourceI':calls.count('SourceI'),'extra_births':0}


def masked_transform():
    # Arbitrary amplitudes f0,f1 of one component of the remaining quantum systems.
    c,s,f0,f1 = sy.symbols('c s f0 f1')
    U = sy.Matrix([[c,-s],[s,c]])
    f = (f0,f1)
    target = sy.Matrix([c**2*f0+s**2*f1,c*s*(f1-f0)])
    for r in range(2):
        out = U.T*sy.diag(f[r],f[1-r])*U[:,r]
        raw = sy.Matrix([out[r],out[1-r]])
        corr = sy.diag(1,(-1)**r)*raw
        check((corr-target).applyfunc(sy.expand)==sy.zeros(2,1),'phase correction')
        check((raw-target).applyfunc(sy.expand)==sy.zeros(2,1) if not r else
              sy.expand(raw[1]+target[1])==0 and sy.expand(raw[1]-target[1])!=0,
              'missing phase should fail for mask 1')
    # Two blocks, no assumption of factorized output as a function of logical bits.
    d,t = sy.symbols('d t')
    z = sy.symbols('z0:4')
    M = sy.Matrix([[c**2,s**2],[-c*s,c*s]])
    N = sy.Matrix([[d**2,t**2],[-d*t,d*t]])
    K = sy.kronecker_product(M,N)
    V = sy.Matrix(z)
    expected = sy.Matrix([
        c*c*d*d*z[0]+c*c*t*t*z[1]+s*s*d*d*z[2]+s*s*t*t*z[3],
        d*t*(c*c*(z[1]-z[0])+s*s*(z[3]-z[2])),
        c*s*(d*d*(z[2]-z[0])+t*t*(z[3]-z[1])),
        c*s*d*t*(z[3]-z[2]-z[1]+z[0])])
    check((K*V-expected).applyfunc(sy.expand)==sy.zeros(4,1),'mixed response')
    gram = (K.T*K).subs({c**2:1-s**2,d**2:1-t**2})
    target = sy.diag((1-s*s)*(1-t*t),(1-s*s)*t*t,s*s*(1-t*t),s*s*t*t)
    check((gram-target).applyfunc(sy.expand)==sy.zeros(4),'two-block norm')
    return True


def common_span():
    # Response on two independently chosen slots, f=t1*t2, same setting grid as before.
    s1,c1 = sincos(2,p)
    s2,c2 = sincos(4,p)
    gap = s1**2*s2*c2-s2**2*s1*c1
    check((gap**2).lo>0,'one bit span')
    # The 4 columns are the tensor square of the two one-bit vectors.
    check((sincos(shift,p)[0]**2).lo>0,'equal signal rays')
    return {'determinant_of_four_residual_vectors':enclosure(gap**4,17),
            'fixed_single_input_rank':2,'common_dimension':4,'archive_bits_needed':2}


if __name__=='__main__':
    print(json.dumps({'draft_input':'33a4afe47b1714eed9c7e80524dc25725d1e4530',
                      'word_per_block':native_correction(),
                      'phase_and_two_block_gram':masked_transform(),
                      'mixed_monomial':common_span(),
                      'GR_closed':False},indent=2,sort_keys=True))
