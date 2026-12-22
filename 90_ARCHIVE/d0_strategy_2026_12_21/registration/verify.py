"""Verify published copies and the three original paths without changing a checkout."""
import argparse
from hashlib import sha256
import io
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import zipfile

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
MANIFEST = json.loads((HERE / "manifest.json").read_text())
RESEARCH = "02_REGISTRY/research/"
CLOCK = RESEARCH + "sources/d0_gr_2026-11-18/followups/2026-12-18/"
PATHS = (RESEARCH + "D0_GR_CLOSURE_CONTRACT_RU.md", CLOCK + "D0GRExecution.lean",
         CLOCK + "check_gr_execution.py")


def require(ok, label):
    if not ok:
        raise ValueError(label)


def sha(b):
    return sha256(b).hexdigest()


def verify_patch(base, diff, contents=None, *, show=None):
    with tempfile.TemporaryDirectory(prefix="d0-verify-registration-") as td:
        env = dict(os.environ, GIT_INDEX_FILE=str(Path(td) / "index"))
        def git(*args, data=None):
            return subprocess.check_output(["git", "--no-replace-objects", *args],
                                           env=env, cwd=ROOT, input=data)
        git("read-tree", base)
        git("apply", "--cached", "--whitespace=error", "-", data=diff)
        names = git("diff", "--cached", "--name-only", base, "--").decode().splitlines()
        require(set(names) == set(PATHS), names)
        for name in names:
            b = git("show", ":" + name)
            if name.endswith(".py"):
                compile(b, name, "exec")
            if contents is not None and name != PATHS[0]:
                k = "2026-12-18/" + Path(name).name
                if k not in contents:
                    k = Path(name).name
                require(b == contents[k], ("source mismatch", name))
        if show is not None:
            return git("show", ":" + show)
        return sha(git("show", ":" + PATHS[0]))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--review", choices=("text", "lean", "python"),
                      help="print a verified review.patch file from the archived proposal")
    mode.add_argument("--files-only", action="store_true", help="omit Git base checks")
    args = parser.parse_args()
    if args.review:
        # This commit in the main history has the same three blobs as a1242e63.
        # A checkout of main need not have the unmerged PR ref.
        base = "577a4b71df99dde8bda5fde6aa5de067d0a886d2"
        path = dict(zip(("text", "lean", "python"), PATHS))[args.review]
        data = (HERE / "corrections.zip").read_bytes()
        require(sha(data) == MANIFEST["corrections"]["zip_sha256"], "corrections")
        with zipfile.ZipFile(io.BytesIO(data)) as archive:
            diff = archive.read("review.patch")
        require(sha(diff) == "936648b5f700c092bfc93813c4fe62612d04b6809816fe1346031735528c51c8",
                "review.patch")
        sys.stdout.buffer.write(verify_patch(base, diff, show=path))
        return
    for name, meta in MANIFEST.items():
        extra = name == "corrections"
        path = HERE / "corrections.zip" if extra else HERE / name / "replay.zip"
        b = path.read_bytes()
        require(sha(b) == meta["zip_sha256"], name)
        with zipfile.ZipFile(io.BytesIO(b)) as z:
            members = z.namelist()
            require(len(set(members)) == len(members), "duplicate file")
            require(all(not Path(k).is_absolute() and ".." not in Path(k).parts
                        for k in members), "unexpected path")
            files = {k: z.read(k) for k in members}
        sums = files.pop("SHA256SUMS")
        actual = "".join(sha(files[k]) + "  " + k + "\n" for k in sorted(files)).encode()
        require(sums == actual, (name, "member hash"))
        if extra:
            keys = sorted(files)
        else:
            keys = [meta["patch"]]
            require(meta["patch_sha256"] == sha(files[keys[0]]), name)
            for k, item in files.items():
                f = path.parent / k
                if f.is_file() and f.suffix in (".py", ".lean", ".json"):
                    expected = item.rstrip() + b"\n" if k == "Interfaces.lean" else item
                    require(f.read_bytes() == expected, ("copy", name, k))
        print(name, "files", len(files), "base", meta["base"])
        if not args.files_only:
            for k in keys:
                label = verify_patch(meta["base"], files[k], None if extra else files)
                print(" ", k, "restored contract sha256", label)
    print("Archives verified. Scientific acceptance unchanged. GR_closed=false")


if __name__ == "__main__":
    main()
