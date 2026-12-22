"""From the research worktree build the pinned local D0 imports in a
temporary tree. Do not reuse D0 oleans and do not modify Lean caches.
"""
import hashlib
import os
from pathlib import Path
import re
import subprocess
import sys
import tempfile

sys.path.insert(0, "tools")
import gr_team

here=Path(__file__).resolve().parent
head="a1242e6338b8087dc5ffcf5eb1dbdb6517fb5dcd"
libraries=gr_team.lean_paths(head)
lean=subprocess.check_output(["elan","which","lean"],text=True).strip()
if "version 4.30.0," not in subprocess.check_output([lean,"--version"],text=True):
    raise ValueError("Use the Lean version of the reference worktree")
deps={}


def visit(name):
    if name in deps:
        return
    path=Path(*name.split(".")).with_suffix(".lean")
    source=subprocess.check_output(["git","show",head+":03_FORMALIZATION/"+str(path)])
    for dep in re.findall(r"^import (D0[.\w]+)",source.decode(),re.M):
        visit(dep)
    deps[name]=(path,source)


for imp in re.findall(r"^import (D0[.\w]+)",(here/"Interfaces.lean").read_text(),re.M):
    visit(imp)
with tempfile.TemporaryDirectory(prefix="d0-m1-proof-") as tmp:
    for name,(path,source) in deps.items():
        dest=Path(tmp)/path
        dest.parent.mkdir(parents=True,exist_ok=True)
        dest.write_bytes(source)
        print("Source",name,hashlib.sha256(source).hexdigest(),flush=True)
        subprocess.run([lean,"-j2","-M4096","-o",str(path.with_suffix(".olean")),str(path)],
                       cwd=tmp,env=dict(os.environ,LEAN_PATH=tmp+os.pathsep+libraries),check=True)
    subprocess.run([lean,"-j2","-M4096","-DwarningAsError=true","--stdin"],
                   input=(here/"Interfaces.lean").read_bytes(),
                   cwd=tmp,env=dict(os.environ,LEAN_PATH=tmp+os.pathsep+libraries),check=True)
print("Verified D0 imports",len(deps))
