"""Focused replay of occupied-history selection and the field test."""
from pathlib import Path
import runpy
import numpy as np

ctx=runpy.run_path(str(Path(__file__).parent/"2026-12-18/check_gr_execution.py"))
ctx["occupied_rigid_questions"]()
ctx["occupied_mark_test"]()
ctx["occupied_clock_algebra"]()
ctx["occupied_clock_truth"]()
for name in ("mark","clock","transmitted"):
    slopes=ctx["occupied_"+name+"_slopes"](np.zeros(2))
    print(name,"weights",slopes.tolist(),"Einstein 00 residual",((slopes[:,0]-1)*8/25).tolist())
