"""Replay the new physical and accounting tests and the two-ruler calibration."""
from pathlib import Path
import runpy

c=runpy.run_path(str(Path(__file__).resolve().parent / "2026-12-18/check_gr_execution.py"))
for name in ("predictive_gap", "full_prompt_trial", "actual_turn_price",
             "projection_price", "terminal_capacity"):
    c[name]()

import numpy as np
a,need,close,issued_source=(c[k] for k in ("a","need","close","issued_source"))


def witness_calibration(markers, laws):
    """The two issues use a common linear profile in both rulers. Test
    148 individual changes and both simultaneous probes on the old signs.
    The comparison with literal admissions also survives the joint test.
    """
    from fractions import Fraction as F
    def common(X):
        values=np.zeros((len(X),74))
        values[:,:16]=np.eye(4).ravel()
        values[:,64:66]=a*np.tanh(np.log1p(.25*X[:,:1])/4)
        return values
    for n in (8,16,32):
        c=issued_source(n,common,markers,split_old=True,raw_counts=True)
        need(np.count_nonzero(c)==4,"exactly two independent rows with both signs")
        for i in (0,1):
            need(tuple(c[i,66+4*i])==(96*n**40,-96*n**40),
                 "exact delay difference on the actual stencil")
        for sign in (1,-1):
            d=np.zeros(74,dtype=int)
            d[66],d[70]=1,sign
            joint=issued_source(n,common,markers,{(0,)*4:d},split_old=True)
            response=[F(-float(v)*n**3) for v in joint]
            need(response==[F(3,16),sign*F(3,16)],"two simultaneous physical corrections")
            measured=[]
            for pair in laws:
                weights=tuple(F(float(t)).limit_denominator(64) for t in pair)
                close(np.array(weights,dtype=float),pair,"exact paid weights")
                result=sum(t*u for t,u in zip(weights,response))
                need(result==F(3,16)*(weights[0]+sign*weights[1]),
                     "same center, one literal normalization")
                measured.append(result)
            need(measured==([F(3,8)]*3 if sign==1 else [F(0),F(3,152),-F(3,136)]),
                 "independent unit and exchange comparisons")
            print("Two real corrections",n,sign,"three relative prices",
                  [str(u) for u in measured],flush=True)

witness_calibration(c["literal_retention"](),c["admission_contacts"]())
