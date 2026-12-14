#!/usr/bin/env python3
"""A coherent random field on the rank-eight three-record clock. No sampling."""
from fractions import Fraction as F
from itertools import product
import json
from math import factorial

import sympy as sy
from check_paired import I, check, prior
from check_common_cost import ct, ln, log

for file, pin in {
    'check_common_cost.py': 'd344e5a8a3b2c4c29ac6e11e7d72c400a4fd3a8d',
    'check_three_record.py': 'a8df801301eb9d6b6e9aa25e48eb5baed0b57cae',
    'THREE_RECORD_RU.md': '224510e67dc2f0ac95b98c791721000ccd8aca4e',
    'PASSIVE_TAG_RU.md': '72363231eab8e13ec402122582051138911400c4',
    '../../../d0_two_agent_pilot_2026-11-13/direct/round86/assembly/NULL_SINGLE_INPUT_RU.md':
        'e8a2029ff4858bc0619f750abbad02efca1f3c8c',
    '../../../d0_two_agent_pilot_2026-11-13/direct/round87/assembly/DYADIC_WRITER_RU.md':
        'fd2f4fe8b142dd0af0ef0cab2028d9768ce3966f',
    '../../../d0_two_agent_pilot_2026-11-13/direct/round88/assembly/RETURNED_SOURCE_RU.md':
        'b0dfcb43d7a9dd88239898a32b8c18e71f29c3e2',
}.items():
    check(prior.blob(prior.HERE / file) == pin, 'changed input '+file)

p, w, r, A, z = ct.p, ct.w, ct.r, ct.A, ct.z
sincos = ct.old.base.sincos
bits, wx = ct.bits, [w, 1-w]
shift = 1160


def same(a, b, label):
    d = a-b
    check(-F('1e-58') < d.lo <= 0 <= d.hi < F('1e-58'), label)


def enclosure(x, places=16):
    scale = 10**places
    l, u = x.lo*scale//1-1, -((-x.hi*scale)//1)+1
    check(u-l <= 4, 'wide interval')
    def show(i):
        j = abs(i)
        return ('-' if i < 0 else '')+str(j//scale)+'.'+str(j % scale).zfill(places)
    return ct.band(x, show(l), show(u))


def inverse(word):
    return [(-x if isinstance(x, int) else x) for x in reversed(word)]


def echo():
    # H, R1, B1, R2, B2. Positive/negative integers are signed runs of G.
    word = [145]
    for bank in [['a','b'], ['c','d'], ['h']]:
        word = word+bank+inverse(word)+bank[::-1]
    for row in product(range(2), repeat=5):
        controls = dict(zip('habcd', row))
        h, a, b, c, d = row
        for sign in [1,-1]:
            angle, parity = 0, 0  # R(angle theta) X^parity
            for op in (word if sign == 1 else inverse(word)):
                if isinstance(op, int):
                    angle += op
                elif controls[op]:
                    angle, parity = -angle, 1-parity
            check((angle,parity) == (sign*shift*h*(a^b)*(c^d),0), 'wrong echo')
    return {'control_columns_each_way': 32,
            'CX': sum(isinstance(i,str) for i in word),
            'absolute_G': sum(abs(i) for i in word if isinstance(i,int))}


def slots(l):
    word = 'ZZGG'*l+'GZGZ'*(2-l)
    out = []
    for mask in range(2):
        a,b = I(1-mask),I(mask)
        for c in word:
            if c == 'Z':
                b = -b
            else:
                a,b = p.sqrt()*a-p*b, p*a+p.sqrt()*b
        out.append([a,b])
        same(out[-1][1-mask]**2,sincos(2*l,p)[0]**2,'wrong probability')
    return out


def gain_product(l1,l2):
    # Actual Born probabilities of all masked rows. R determined by stored sources.
    col = [slots(l1),slots(l2)]
    prob = [I(0),I(0)]
    for a,b,c,d in product(range(2),repeat=4):
        prob[(a^b)*(c^d)] += wx[a]*wx[c]*(col[0][a][b]*col[1][c][d])**2
    same(sum(prob),I(1),'mask mass')
    same(prob[1],sincos(2*l1,p)[0]**2*sincos(2*l2,p)[0]**2,'not independent')
    return prob


def path(turns, x, y, b):
    s,c = sincos(turns,p)
    rot = ((c,-s),(s,c))
    return rot[y][x]*rot[y][b]


def records(l1,l2):
    prob = gain_product(l1,l2)
    h, cost, total, wrong, cross = [I(0) for _ in range(5)]
    for x,y,b in bits:
        # Keep signed products and compute squared norms before passive contraction.
        m, u = path(2,x,y,b), path(2+shift,x,y,b)
        cross += wx[x]*((1-r)*m*m+r*m*u)
        j = (x^y)+(b^y)
        c = w**2*p**13*(p if not b else p*p.sqrt())*(p**3 if y else 1)
        amps = [c*(1-x)*((1-A)*m+A*t) for t in [m,u]]
        masses = [wx[x]*((1-r)*m**2+r*t**2) for t in [m,u]]
        mass = sum(t*v for t,v in zip(prob,masses))
        amp = sum(t*v for t,v in zip(prob,amps))
        check(mass.lo>0,'dark leaf')
        total += mass
        cost += mass*(3+x+y+b+log(mass))
        h += amp**2/mass
        wrong += sum(t*v**2/d for t,v,d in zip(prob,amps,masses))
        if x == 0:
            a0,a1 = ct.g(1,0)[j],ct.g(1,shift)[j]
            v = a1/a0
            ratio = (1-A+A*(prob[0]+prob[1]*v))**2/(1-r+r*(prob[0]+prob[1]*v**2))
            same(amp**2/mass,c**2/w*ratio,'compressed formula')
    same(total,I(1),'leaf masses')
    same(cross,1-r*sincos(shift,p)[0]**2,'coherence kernel')
    leak = 2*prob[0]*prob[1]*(1-cross)
    j = -56*ln(I(1-z))-8*ln(1-z+z*h)
    return prob[1], h, wrong, leak, j, cost


def actual_face():
    eta = sy.Matrix([[0,1,0,0],[1,0,0,0],[0,0,-1,0],[0,0,0,-1]])
    eye = sy.eye(4)
    n2 = eye[:,1]*eye[:,2].T+eye[:,2]*eye[:,0].T
    n3 = eye[:,1]*eye[:,3].T+eye[:,3]*eye[:,0].T
    k,l,t,nu = sy.symbols('k l t nu', real=True)
    # Change only the c link by exp(t N2); u0 is displaced along e_+.
    K = (k+t)*n2+l*n3
    C = eye+K+K*K/2
    L = (C-eta*C.T*eta)/2
    e,u = eye[:,0],nu*eta[:,2]
    dB = (e*u.T-u*e.T)*eta
    cross = sy.expand(sy.trace(dB*L).diff(t)/2)
    check((e.T*eta*e)[0] == 0 and L == K, 'null direction')
    check(cross == nu, 'wrong 02 coupling')
    return str(cross)


def return_bank():
    # Rank on the occupied field subspace before and after the field-only inverse.
    P = gain_product(1,1)[1]
    gamma = 1-r*sincos(shift,p)[0]**2
    det2 = P*(1-P)*(1-gamma**2)
    check(det2.lo>0,'inverse could purify this field alone')
    # Three different angles give three independent features, even on a short arc.
    rows = []
    for j in range(3):
        s,c = sincos(2*j*shift,p)
        rows.append((I(1),c,s))
    d = ((rows[1][1]-1)*rows[2][2]-(rows[2][1]-1)*rows[1][2])
    check((d**2).lo>0,'rank three witness')
    # A physical three-CX transfer to a separate birth leaves the passive bra unchanged.
    v = (p.sqrt(),p)
    for a,b in product(range(2),repeat=2):
        i,j = a,b
        j ^= i
        i ^= j
        j ^= i
        check((i,j)==(b,a),'swap columns')
        same(v[i]*v[j],v[a]*v[b],'passive row of transfer')
    return {'second_input_rank':2,'two_group_density_determinant':enclosure(det2,19),
            'three_angle_feature_rank':3,'CX_per_archived_wire':3}


def split():
    # Polarized quadratic and cubic on a non-diagonal chart, exact polynomial identities.
    x,y,a,b,c,d,e = sy.symbols('x y a b c d e')
    J = x*x*y**3-3*x*y+2*x*x
    P = a*b*c*d*e-(a+b)*(c+d+e)/2+2*a*b
    diag = {a:x,b:x,c:y,d:y,e:y}
    check(sy.expand(P.subs(diag)-J)==0,'polarization')
    for block,v in [([a,b],x),([c,d,e],y)]:
        for i in block:
            check(sy.expand(len(block)*P.diff(i).subs(diag)-J.diff(v))==0,'lift')
            for j in block:
                if i != j:
                    check(sy.expand(P.diff(i)-P.diff(j)-(j-i)*P.diff(i,j))==0,'split')
                    check(sy.expand(P.diff(i,j).subs(diag)*len(block)*(len(block)-1)
                                    -J.diff(v,v))==0,'mixed derivative')
    # A null diagonal can hide split inputs. A rational rotation exposes x*y.
    null = (a+b)*(c+d)/4
    arms = {a:1,b:-1,c:0,d:0}
    check(all(null.diff(i).subs(arms)==0 for i in arms),'null control')
    mixed = a*b-c*d
    check(sy.expand(mixed.subs({a:x,b:x,c:y,d:y})-(x+y)*(x-y))==0,'basis')
    check(abs(mixed.diff(a).subs(arms)-mixed.diff(b).subs(arms))==2,'missing split')
    return True


if __name__ == '__main__':
    a,b = records(1,2),records(1,1)
    beta = 2*p*p
    tail = 264*(beta/11)**32/(359*beta*factorial(32)*(1-beta/363))
    check(tail.hi < F('1e-68'), 'clock')
    full = b[4]-a[4]+I(-tail.hi,tail.hi)
    check(full.lo>0 and (b[5]-a[5]).lo>0,'joint signs')
    check((b[2]-b[1]).lo>0 and b[3].lo>0,'negative controls')
    print(json.dumps({
        'draft_input':'c48f8b5b45f0f7e31b60b5439e367f18b0b0b351',
        'echo_one_way':echo(), 'split_and_null_control':split(),
        'A86_face_02_cross_before_weights':actual_face(),
        'paid_archive_variant':return_bank(),
        'n':ct.old.base.N, 'k':1, 'N':32, 'rank_root_leaf':[8,64],
        'l_before_after':[[1,2],[1,1]],'both_active':[enclosure(a[0]),enclosure(b[0])],
        'H_plus_J_difference':enclosure(full,25),
        'length_minus_entropy_difference':enclosure(b[5]-a[5]),
        'incorrect_mean_h_minus_actual_after':enclosure(b[2]-b[1],23),
        'field_bank_leakage_after':enclosure(b[3],19),
        'physical_price_selected':False, 'GR_closed':False
    },indent=2,sort_keys=True))
