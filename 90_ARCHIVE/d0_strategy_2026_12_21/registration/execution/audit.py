"""Check the integrity of the replay package, its reported intervals and
explicit field solutions. This quick check does not run the matrix or Lean
replays and does not infer admission of a physical comparison.
"""
from pathlib import Path
from hashlib import sha256
from fractions import Fraction as F
import ast
import re

base = Path(__file__).resolve().parent


def require(condition, message):
    if not condition:
        raise ValueError(message)


def read(name):
    return (base / name).read_text(encoding="utf-8")


def check_integrity():
    paths = set()
    for line in read("SHA256SUMS").splitlines():
        h, name = line.split("  ", 1)
        path = (base / name).resolve()
        require(base in path.parents and path.is_file() and path not in paths, name)
        require(sha256(path.read_bytes()).hexdigest() == h, name)
        paths.add(path)
    for key in ("PROOF_RU.md", "matrix.log", "D0GRExecution.lean", "Checked.lean",
                "2026-12-18/check_gr_execution.py", "integration.log", "lean.log",
                "interfaces.log", "Interfaces.lean", "check_interfaces.py", "RESULT_RU.md"):
        require((base / key) in paths, key)
    for line in read("INPUTS.txt").splitlines():
        if not line.startswith(("after ", "dependency ")):
            continue
        _, digest, original = line.split()
        source = Path(original)
        target = source.name if source.suffix != ".py" else str(Path(source.parent.name) / source.name)
        require(sha256((base / target).read_bytes()).hexdigest() == digest, target)
    print("Files verified", len(paths))


def check_evidence():
    proof = read("PROOF_RU.md")
    require(re.findall(r"\\tag\{Ск(\d+)\}", proof) == list(map(str, range(720, 742))),
            "numbered equations")
    require("GR_closed=false" in proof and "firewall STOP" in read("firewall.log")
            and "exit=2" in read("firewall.log"), "scientific status")
    mod = read("D0GRExecution.lean")
    lines = read("lean-audit.txt").splitlines()[1:]
    require(len(lines) == 400 and read("Checked.lean").startswith(mod), "Lean source and report")
    names = {x.split()[0].split(".")[-1] for x in lines}
    require(len(names) == 400 and len({x for x in names if x.startswith("arity_")}) == 24
            and len({x for x in names if x.startswith("relabel_")}) == 21,
            "audited names")
    require({"recheck_paid_support", "coverage_two_body", "coverage_fixed_fields",
             "coverage_cut_difference", "coverage_law", "coverage_return",
             "coverage_one_handoff","arity_exchange","arity_no_pairs","arity_trace_equal",
             "arity_trace_defect","arity_stationary","arity_fields","arity_projected_span",
             "arity_kept_line","arity_one_line_price","arity_line_product",
             "arity_idle_trace","arity_short_multiple","arity_three_swaps","arity_broken_port",
             "relabel_agreement", "relabel_turn_units", "relabel_fixed_entry", "relabel_single_channel",
             "relabel_isolate", "relabel_lift", "relabel_no_descent", "relabel_field_gap",
             "relabel_diagonal_tangent", "relabel_old_swap"} <= names, "named results")
    require(all({a.rstrip(",") for a in row.split()[1:]}
                <= {"propext", "Classical.choice", "Quot.sound"} for row in lines),
            "axiom set")
    first, second = [[s for s in read(log).splitlines() if s.startswith(("coverage ", "recheck ", "arity"))]
                     for log in ("matrix.log", "integration.log")]
    extra = [r for r in second if r.startswith("recheck real 74 rows,")]
    new = [r for r in second if r.startswith("arity refined 74 rows")]
    require(first == [r for r in second if r not in extra + new] and len(first) == 59,
            "standalone and integrated results")
    require(len(extra) == 3, "integration on three refining grids")
    for n, row in zip((128,256,512), extra):
        step, err, f, g = row.split("unequal frame ")[1].replace("[","").replace("]","").split()
        require(F(step)*n == 1 and 0 <= F(err) < F("3e-10") and min(F(f),F(g)) > F(".01"),
                "independent equations before reduction")

    require(len(new)==6, "both scalings on three grids")
    for i,row in enumerate(new):
        h,x,y,f,g=map(F,row.split("residuals ")[1].split())
        require(h*(128,256,512)[i//2]==1 and (x,y)==((769,961),(123,155))[i%2],
                "both marked weights and all grids")
        require(min(f,g)>F("0.01") and abs(f-g)<F("3e-10"),"two separated frame responses")
    law=[row.split("limit ")[1].split() for row in first if row.startswith("arity, full k=15")]
    require(len(law)==3, "three ratio intervals")
    for row,expected in zip(law,((4992,960,960,999999986,1000000014),
                                (23839,5952,0,800208058,800208063),
                                (22878,5952,0,793548327,793548333))):
        b,m,n,lo,hi=expected
        require(list(map(int,row[:3]))==[b,m,n],"actual joint multiplicities")
        l,r,ratio=map(F,row[3:])
        require(F(lo,10**9)<l<r<F(hi,10**9) and ratio==F(b+n,b+m),"Sk683 and Sk684")
    require(F(31**2+2*30*31-30)==2791 and 16*31**2>11760,"low part and one-port bound")
    require(10*20**2+8*(10**2+12**2)==2*31*8*12==5952,"rank of the rewired part")
    require(all("961 961 5952 1920 5952 192" in row for row in first
                if row.startswith("arity pair permutations")),"two pair permutations")
    require(sum(row.startswith("arity pair permutations") for row in first)==2,"wiring replay count")

    def get(label):
        out = [s[len(label):].strip() for s in first if s.startswith(label)]
        require(len(out) == 1, label)
        return out[0]

    a = get("arity spectator, minimum displaced, actual, one vertical before/current/loss").split()
    require(list(map(int,a[:4]))==[192,620,930,930],"missing blank coordinates")
    p,q,f = map(F,a[4:])
    require(abs(p+q-1)<F("1e-14") and abs(q-p**2)<F("1e-14") and abs(f-(p-q))<F("1e-14"),
            "change in the blank response on one vertical")
    require(get("coverage exact 234, F101 root, local dimensions, joint, missing, diagonal")
            == "22 [94, 94, 94] 2974 26817 11760", "exact rank witness")
    require((22**2+22-1) % 101 == 0, "golden polynomial residue")
    d = 31**3
    l = 31**2+2*33*31-33
    sizes = [8,10,12]
    require(d-l == 26817 and sum(v*(30-v)**2 for v in sizes) == 11760, "Sk655 and Sk658")
    require(F(d-l) / (d-l+l*F("2.15")**2) > F(".661"), "Sk665")
    require(F(1,9)/F(".618") < F(".18"), "Sk666")
    a,b,c,f = map(F,get("coverage fixed 234, 42 ticks, restored full ratios, extreme and two comparisons").split())
    require(F("10.0171508") < a < b < F("10.0171527"), "Sk662 first")
    require(F(".35064925") < c < f < F(".35064929"), "Sk662 second")
    xy, ends = get("coverage both orientations, full angular enclosures").split(" ratio ")
    lo,hi = map(F,ends.split())
    require(F(".6086954359") < lo < hi < F(".6086954361"), "Sk645")
    table = ast.literal_eval(xy)
    require(len(table) == 3 and all(0 < u < v for u,v in table), "positive bounds")
    a0,a1,high = map(F,get("coverage true length 120, eight coefficients, limit constants and ratio").split())
    require(abs(a0/a1-F(14,23)) < F("1e-13") and abs(high-F(14,23)) < F(".000001"),
            "asymptotic coefficient and the separate eight-term check")
    print("Standalone and integrated logs agree. Rank, intervals, weights and status checked.")


def check_characters():
    # Rebuild the integer witness from traces on the actual three zones.
    from itertools import permutations

    def coefficients(x,y,z):
        return (x*x*y,x*x*z,y*y*x,y*y*z,z*z*x,z*z*y,x*y*z)
    rows = [coefficients(6,10,12),coefficients(8,8,12),coefficients(8,10,10)]
    factors = ((3,-8,-13),(7,1,-9),(-6,-10,-14),(9,13,9),(1,7,-14),(5,-8,-9))
    short = [[(sum(ci*rij for ci,rij in zip(c,col))+14)%29-14
              for col in zip(*rows)] for c in factors]
    require(all(w[-1]==0 and sum(abs(x) for x in w)<=24 for w in short),
            "three conjugation traces and the range of the short combinations")
    det = 0
    for perm in permutations(range(6)):
        term = (-1)**sum(a>b for i,a in enumerate(perm) for b in perm[i+1:])
        for row,idx in zip(short,perm):
            term *= row[idx]
        det += term
    require(det==29**4 and (720*(-6))%29==1,"full independent certificate")
    require([d for d in range(1,32) if 29**3%d==0 and 29**3//d<=961]==[29],
            "trace of a renamed free wire")
    require(10*(6+12)**2+6*(100+144)==29*162+6,"impossible product action on the spare wire")
    require("Ск675г" in read("D0_GR_CLOSURE_CONTRACT_RU.md"), "consumer of the integer certificate")
    for w in short:
        require("&".join(map(str,w[:-1])) in read("D0_GR_CLOSURE_CONTRACT_RU.md"),"displayed certificate row")
    print("Three zone transpositions, short integer certificate and crossed code checked.")


def check_relabel():
    # Link the new certificate to both runs, and check the three short
    # integer exclusions independently of the Lean trace proof.
    def rows(log):
        return [r for r in read(log).splitlines() if r.startswith("relabel ")]
    data=rows("matrix.log")
    require(data==rows("integration.log") and len(data)==3, "same new certificate in both runs")
    require(data[0].endswith("493 2176 24 0"), "isolation certificate")
    require(data[1].endswith("1 30 30 708 192 19685 19525 19549"), "five atoms and swap traces")
    require(data[2].split()[-2]=='6' and F('4.64625608e-9')<F(data[2].split()[-1])<F('4.64625610e-9'),
            "coherent question, no independent hidden-state injection")
    def char(x,y,z):
        return y*(x+z)**2+x*(y*y+z*z)
    require(char(8,10,12)==31*192 and sum([1,30,30,708,192])==31**2,"pair widths")
    require([29**3-char(*u) for u in [(6,10,12),(8,8,12),(8,10,10)]]==[19685,19525,19549],
            "agreement block characters")
    require(all(19525%x or 19525//x>769 for x in range(1,32,2)),
            "the middle exchange already fails on agreement")
    require(all(s%31 for s in (120,160,180)),"strict trace bound")
    require([[m for m in range(75) if (29**3-128*m)%x==0] for x in (27,29,31)]
            == [[22,49],[0,29,58],[29,60]],"odd trace divisors")
    rem={a-b for a in (0,8,14,22) for b in (0,1,5,6)}
    require(rem.isdisjoint({18,-2,-4}) and 7 not in {4*i+9*j+6*k
            for i in (0,1) for j in (0,1) for k in (0,1)}, "remaining trace residues")
    require(F(192,708+192)==F(16,75), "trace on the occupied pair")
    require(960%31==30 and 6<31,"old input exchange")
    require(F(8*192,25*(2*769+192))==F(768,21625)
            and F(192,2*(5*769+4*192))==F(96,4613),"uniform two-way field gaps")
    require(F(192,2*769+192)==F(96,865),"irreducible error under common rescaling")
    # Swapping which meter acts on H gives both signs on the same
    # future profile. Half its diameter is the optimal worst-case loss.
    for b in (738,769):
        chi={F(192*(k-j),2*b+192*(j+k)) for j in (0,1) for k in (0,1)}
        r=F(96,b+96)
        require(chi=={-r,F(0),r} and (max(chi)-min(chi))/2==r, "diameter of the profile")
        require(r==(F(16,139) if b==738 else F(96,865)), "presence and universal limits")
    require(F(8,25)*F(16,139)==F(128,3475), "predicted Einstein error")
    cap=F("0.800209")
    require((1-cap)/(1+cap)==F(199791,1800209), "finite profile error bound")
    print("Worst-case errors given a complete future profile checked.")
    print("Agreement character, quotient, common-normalization obstruction and two-way gaps checked.")

def check_universal_finite():
    # Independent angular brackets are allowed on the two works. Keep
    # the restored error at both ends of every affine subtraction.
    a0,b0=F(800208058,10**9),F(800208063,10**9)
    a1,b1=F(793548327,10**9),F(793548333,10**9)
    d0=(F('0.0004120013713')-F('5.7322606e-33'))/961
    d1=(F('0.0004120013720')-F('5.7322604e-33'))/961
    E=8*F('9.84e-14')
    require(2*(F(769,961)+F(31,30)) < 4, "uniform cost of restoring one evaluation")
    B0=(31*(d0-b1*d1)-2*E)/(b0-a1)
    B1=(31*(d1-a1*d0)+2*E)/(a0-b1)
    require(F('.0004120008')<B0<B1<F('.0004120021'),"larger bracket at 769")
    A0,A1=a0*B0,b0*B1
    for r in [1,768]:
        p=A0-(769-r)*d1-E
        q=A1-(769-r)*d0+E
        x=B0-(769-r)*d1-E
        y=B1-(769-r)*d0+E
        require(0 < p < q and 0 < x < y, "two positive scaled angular brackets")
        require(p>F('.00517')*y and q<F('.80001')*x,
                "affine endpoints for the universal 42-tick bound")
    require(F('.00517')<a0<b0<F('.800209'),"extreme visible rank")
    print("Full 42-tick ratio separated for all shared visible ranks 1 through 769.")



def check_execution():
    from math import factorial as fac, isqrt
    from itertools import permutations, product
    proof = read("PROOF_RU.md")
    extra = re.findall(r"\\tag\{Ск(\d+[а-я]′?)\}", proof)
    require(extra == ["723а"] + ["731"+c for c in "абвгдеж"]
            + ["734"+c for c in ("а","а′","б","в","г","д","е","ж","з","и","к")], "operational comparisons")
    names={s.split()[0].split(".")[-1] for s in read("lean-audit.txt").splitlines()[1:]}
    expected=set("amplitude unitary_rule fixed_rank square moment slots tail repeat no_prefix_min "
                 "open_lift path_cost local_optimum envelope global_optimum trace_transport "
                 "one_port distinct_program full_program no_affine quartic integer_norm common_scale rank_vs_field".split())
    require({n[len("execution_"):] for n in names if n.startswith("execution_")}==expected,
            "execution theorem names")
    src=read("Interfaces.lean")
    repeat=src[src.index("theorem execution_repeat"):src.index("end D0GRExecution")].strip()
    require(repeat in read("D0GRExecution.lean"), "same two-comparison implication")
    imp=read("interfaces.log")
    require(len(re.findall(r"^Source D0\.[\w.]+ [0-9a-f]{64}$",imp,re.M))==19
            and imp.endswith("Verified D0 imports 19\n"), "import closure")
    require(imp.count("warning:")==2 and "FiniteSelector.lean:16:" in imp
            and "M1Predicate.lean:77:" in imp, "upstream warnings")
    results=re.findall(r"^'D0GRBinding\.(\w+)' depends on axioms: \[(.*)\]$",imp,re.M)
    require({name for name,_ in results}==
            {"binding_class_exact","binding_no_unique_ratio","binding_prospective"}
            and len(results)==3 and all(set(a.split(", ")) <= {"Quot.sound","Classical.choice","propext"}
                                        for _,a in results), "actual D0 interfaces")
    require(not any(t in read("Interfaces.lean") for t in ["sorry","admit","axiom "]), "interface source")
    def saved(log):
        return [r for r in read(log).splitlines() if r.startswith("execution ")]
    lines = saved("matrix.log")
    require(len(lines)==9 and lines==saved("integration.log"), "same execution-level results")
    def row(prefix):
        rows=[r[len(prefix):].split() for r in lines if r.startswith(prefix)]
        require(len(rows)==1,prefix)
        return rows[0]

    # A normalized golden bracket, using exact rational enclosures.
    B=10**30
    t=isqrt(5*B*B)
    p,P=F(t-B,2*B),F(t+1-B,2*B)
    b0,b1=2*(1-P),F(764,1000)
    require(p*(p+1)<1<P*(P+1) and b1>2*(1-p)>b0>0, "golden clock")
    # A projective interchange of the two rulers reverses the
    # transposition expectation. Include the actual reference state.
    for fixed in range(4):
        sums=[]
        for i,j in [(1,2),(2,3),(1,3)]:
            tr=list(range(4))
            tr[i],tr[j]=j,i
            def image(idxs):
                vals=[tr[x] for x in idxs]
                sign=(-1)**sum(x>y for n,x in enumerate(vals) for y in vals[n+1:])
                return tuple(sorted(vals)),sign
            require(image(())==((),1) and image(range(4))==(tuple(range(4)),-1),
                    "opposite signs of the two calibration addresses")
            other=tuple(x for x in range(4) if x!=fixed)
            a,sa=image([fixed])
            b,sb=image(other)
            value=(sa*p if a==(fixed,) else 0)+(sb*(1-p) if b==other else 0)
            require(value==(2*p-1 if fixed in a else 0), "golden reference expectation")
            sums.append(value)
        require(min(sums)>=0 and max(sums)>0, "incompatible projective phase")
    n=(9,11,13)
    c=[F(1,35-q) for q in n]
    T=sum(n[i]*n[j]*c[i]*c[j] for i,j in permutations(range(3),2))+sum(m*w*w for m,w in zip(n,c))
    theta=sum(n[i]*n[j]*c[i]**2*c[j]**2 for i,j in permutations(range(3),2))
    a0=b0**4*p*theta/6
    logged=row("execution square 0/10, ordered vertex factor, lower heat")
    require(T<F("1.33") and theta==F(26497,11778624)==F(logged[0])
            and a0>F("0.0000789") and abs(a0-F(logged[1]))<F("1e-19"), "signed square")
    def R(i):
        # Keep h=2,...,16 and bound the tail by one geometric series.
        h=sum(b1**a/fac(a) for a in range(2,17))+(b1**17/fac(17))/(1-b1/18)
        j=(b1/22)**(2*i)/(fac(i-1)*fac(i))
        return 4*T*h*j/(1-(b1/22)**2/(i*(i+1)))
    r1,r2,r3=map(R,[1,2,3])
    require(r1<F(".002453") and r2<F("1.49e-6") and r3<F("3e-10"), "uniform tails")
    q=F(1,31)
    D=31**3
    a=(1-q**2)*(1-q**20)
    b=(1+q**2)*(1+q**20)
    loss=b*(r2+2*D*r3)
    lo=a*a0-loss
    hi=b*r1+loss
    require(a*a0>F(".0000788") and b*r1<F(".002456") and b*r2<F("1.5e-6")
            and 2*D*b*r3<F(".000018") and lo>F(".000059") and hi<F(".0025"), "heat order")
    logged=list(map(F,row("execution all tails, unit rank bounds")))
    def near(u,v):
        require(len(u)==len(v) and all(abs(x-y)<=abs(x)*F('3e-16') for x,y in zip(u,v)),
                "rounded log values")
    near([r1,r2,r3,lo,hi],logged)
    c0=2*F(".000059")*(1-q)/(3*b1*425*8*31**18)
    c1=2*F(".0025")/(b0*359*8*31**18)
    near([c0,c1,2*5952*c1],list(map(F,row("execution full price per rank, two toggles"))))
    require(F("2e-35")<c0<c1<F("3.27e-33") and 2*5952*c1<F("4e-29"),"complete price")
    gap=5952*F("3.27e-33")
    lower=12*64*31**41*F(1,2**20)*p**2
    require(5952*c0>F("1.1904e-31") and gap<F("1.947e-29") and gap/lower<F("5e-87"),
            "global yield versus the biased local optimum")
    require((1-q)*(1+q*q)*(1-q**21)*a0-(1+q)*(1+q*q)*(1+q**21)*r2>F(".000074")
            and (1+q)*(1+q*q)*(1+q**21)*(r1+r2)<F(".00255"), "balanced schedule")
    require(row("execution visible choices, unequal intermediate choices")==["15","30"],
            "comparison on the complete set of nonzero visible responses")
    for w,(left,right) in (("XXYYXYXY",("412.00151588","412.00151647")),
                           ("XXYXYYXY",("412.00137135","412.00137193"))):
        u,v,mid,constant=map(F,row("execution balanced pure "+w))
        require(F(left)<10**6*u<10**6*mid<10**6*v<F(right) and constant>0,"pure slope")
    u,v,r,s,lo,hi=map(F,row("execution balanced angular slopes, ratio"))
    near([u/s,v/r],[lo,hi])
    require(F(".8002081706")<lo<hi<F(".8002081747"),"two four-plus-four derivatives")
    for f,g in product((0,1),repeat=2):
        w="XXY"+("XY","YX")[f]+("XY","YX")[g]+"Y"
        odd=[i+1 for i,z in enumerate(w) if z=="Y" and w[:i].count("X")%2]
        require(w.count("X")==w.count("Y")==4 and len(odd)%2==int(f==g)
                and odd=={(0,0):[5],(0,1):[5,6],(1,0):[],(1,1):[6]}[f,g], "balanced word")

    def charge(aa,bb,ab,ba):
        x=961*(aa+ba)+769*(bb+ab)
        y=961*(aa+ab)+769*(bb+ba)
        require(x-y==(ab-ba)*(769-961),"integer orientation balance")
        return x,y
    for j,programs,lo,hi in [(3,(1,1,1,0),".92865103",".92865104"),
                             (4,(1,1,1,1),".999999997","1.000000003")]:
        x,y=charge(*programs)
        X,Y,l,r,limit=map(F,row("execution fixed program count, full weights, 42-tick ratio, limit "+str(j)))
        require((x,y)==(X,Y) and F(lo)<l<r<F(hi) and limit==F(x,y),"paid programs on the entire clock")
    x,y=charge(1,1,1,0)
    w=F(x+y,9*(x+4*y))
    require((F(3*x,x+y),F(3*y,x+y))==(F(2499,1730),F(2691,1730)) and w==F(1730,39789)
            and F(1,3)-F(3*(x+49*y),225*(x+y))==-F(256,21625)
            and F(1,3)-F(15,2)*w==F(32,4421), "both Einstein residuals on the three-program bank")
    rows=[r for r in read("integration.log").splitlines() if r.startswith("program refined 74 rows")]
    require(len(rows)==3,"all programmed refinement levels")
    for n,r in zip((128,256,512),rows):
        h,i,j,e0,e1=map(F,r.split("residuals ")[1].split())
        require(n*h==1 and (i,j)==(833,897) and min(e0,e1)>F(".01") and abs(e0-e1)<F("3e-10"),
                "full programmed variations in both frame codes")
    check_resolution()
    print("Program memory, heat tails, absolute and relative costs and calibrated field tests verified.")



def check_resolution():
    # Check all finite separation claims against rational bounds; no
    # subtraction of nearly equal machine-precision total prices.
    from math import factorial as fac
    from itertools import product
    p=F("0.618")
    b,b0=F("0.764"),F("0.7639")
    phi=F("1.618034")
    C=F("2.891")
    require(p*p+p<1 and (1-b0/2)**2+(1-b0/2)>1 and (1-b/2)**2+(1-b/2)<1,
            "golden bracket in rate calculation")
    require(phi**2>phi+1 and C>phi and (C-phi)**2>phi,"fourth-root conjugate bound")
    for k,threshold,two,one in [(15,F("7.68e-130"),53,70),
                                (35,F("7.04e-275"),132,149),
                                (120,F("6.35e-969"),508,525)]:
        l=k+2
        rho=(b/22)**2
        t=F(33,359)/(31**(k+19)*b0)*rho**l/fac(l)**2
        U=t*l/(1-rho/(l*(l+1)))
        V=t*l*l/(1-rho/l**2)
        require(0<U<threshold, "bounded finite replacement")
        for minimum,required in ((two,F("1e-31")),(one,F(1))):
            require(8*U*C**(4*(minimum-1))<required<=8*U*C**(4*minimum),
                    "unit count from arithmetic separation")
        if k==15:
            cap=2*U/F("1e-31")
            require(cap<F("1.536e-98") and V<F("1.306e-128"),
                    "complete rank-to-field comparison and first derivative")
            require(F(1,4)/C**(4*42)>cap,"one golden gate per step is insufficient")
            H=2**42
            require(p**168/(84**2*H**4)>F("2.91e-90")>cap and p**84/(260*H**2)>cap,
                    "positive classical history and logarithm bounds")
            require(H/p**84<2**130,"logarithmic rank bound")
            size=sum(64*31**i*2**(int(i>=33)+int(i>=38)) for i in range(43))
            K=F(2,3)*b0**44/22**42/fac(43)
            g=31**5*K*F(".0003")/(b*425*size)
            eps=(2*b)**128/fac(128)
            tail=eps*2*b/129
            a=F(66,359)
            price=a*tail/b0
            slope=a*(eps+a*tail)
            require(g>F("7.54e-179") and price<F("2.74e-195")
                    and slope<F("1.77e-193") and slope/g<F("2.35e-15"),"degree-128 error")
            require(F(".800208058")*F(".0004120008")>F(".0003"),
                    "restored angular slope exceeds the reference lower bound")
    # Verify an integer quartic norm by the determinant of multiplication.
    # The columns are in ascending order in the basis 1,a,a^2,a^3.
    def det(mat):
        if not mat:
            return 1
        return sum((-1)**j*x*det([r[:j]+r[j+1:] for r in mat[1:]]) for j,x in enumerate(mat[0]))
    for A,B,C,D in product(range(-2,3),repeat=4):
        u=A*A+C*C-2*B*D+D*D
        v=2*A*C-C*C-B*B+2*B*D-2*D*D
        cols=[[A,B,C,D]]
        for _ in range(3):
            a,b,c,d=cols[-1]
            cols.append([d,a,b-d,c])
        N=u*u-u*v-v*v
        require(det(cols)==N and bool(N)==any([A,B,C,D]),"quartic norm of a golden word")
    print("Moment cutoff, price comparison, golden-letter separation and finite gradient bound verified.")



def check_fields():
    d = 31**3
    l = 2974

    def residuals(x,y):
        u,v = F(3*x,x+y), F(3*y,x+y)
        require(u+v == 3, "coframe unit")
        require(F(3,2)*(1+49)/225 == F(1,3), "target solution")
        b = F(1,3)/(u+4*v)
        require((u+4*v)*b == F(1,3), "other solution")
        return F(1,3)-(u+49*v)/225, F(1,3)-F(15,2)*b

    require(residuals(769,961)==(-F(768,21625),F(96,4613)),"Sk689 full reference")
    require(residuals(123,155)==(-F(128,3475),F(16,743)),"Sk689 presence test")
    require(residuals(d,l) == (F(214536,819125), -F(26817,83374)), "Sk663")
    require(residuals(14,23) == (-F(72,925),F(9,212)), "Sk650")
    require(residuals(d,d-5760) == (F(4608,134555),-F(576,25183)), "Sk616")
    require(F(8*(31-10),12*(31-8)) == F(14,23), "different weights at equal ranks")
    require(F(8**3+10**3+12**3,30*(8**2+10**2+12**2)) == F(27,77), "Sk659")
    print("Exact field residuals in both directions checked. GR_closed=false")


if __name__ == "__main__":
    check_integrity()
    check_evidence()
    check_characters()
    check_relabel()
    check_universal_finite()
    check_execution()
    check_fields()
